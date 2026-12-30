"""The eval collection: where it is, its problems and runs, and helpers every eval command uses.

    evals/problems/<name>/problem.json   what to do (repo + commit, prompt, checks)
    evals/runs/<run-id>/                 one run: run.json, report.md, changes.patch,
                                         logs/, plan/, checks/  (all path-free text)
    evals/runs/<run-id>/repo/            the working copy with its own git history
    evals/{problems,suites,runs,passes,benches}/legacy/
                                         what came before the current version of the problems:
                                         read like the others, but outside every pass
"""
from __future__ import annotations

import fnmatch
import getpass
import hashlib
import json
import os
import re
import socket
import subprocess
from pathlib import Path, PurePosixPath

from bonsai import gitsafe, machine, runners, ui
from bonsai.proc import pid_alive
from . import scoring


DONE = ("complete", "timeout", "stopped")      # the statuses of a finished run: it has a result


class EvalError(RuntimeError):
    pass


class NoSandbox(EvalError):
    """The check sandbox does not work on this machine: no run can be checked."""


# Build output the checks leave behind: never part of a run's changes
# Build output the agent didn't write on purpose, e.g. the debug-symbol bundles
# macOS compilers leave next to binaries built with -g. Kept out of commits and
# out of the changed files, patch and commit log.
BUILD_NOISE = ("*.dSYM/", ".DS_Store")
BUILD_NOISE_FILES = ("*.dSYM", ".DS_Store", "__pycache__", "*.pyc")   # never copied from a source folder
NOISE_PATHSPEC = [":(exclude).bonsai", ":(exclude,glob)**/*.dSYM/**", ":(exclude,glob)**/.DS_Store"]


def find_root(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        for root in ((d,) if d.name == "evals" else ()) + (d / "evals",):
            if (root / "problems").is_dir():
                return root
    raise EvalError("no evals/ directory found here or above; pass --evals DIR")


LEGACY_DIR = "legacy"   # in problems/, suites/, runs/, passes/ and benches/: from before the current version


def problem_names(root: Path, legacy: bool = False) -> list[str]:
    """The problems to run, or with `legacy` the retired ones: still found by name, not listed."""
    d = root / "problems" / LEGACY_DIR if legacy else root / "problems"
    return sorted(p.name for p in d.iterdir() if (p / "problem.json").exists()) if d.is_dir() else []


def is_problem(root: Path, name: str) -> bool:
    return name in problem_names(root) or name in problem_names(root, legacy=True)


def problems_version(root: Path) -> str:
    """The version of the problems as one collection: the newest entry of problems/CHANGELOG.md
    (`## 1.1 (2026-12-22)`), or "" for a collection without one."""
    try:
        text = (root / "problems" / "CHANGELOG.md").read_text()
    except OSError:
        return ""
    m = re.search(r"^## (\d+\.\d+)\b", text, re.M)
    return m.group(1) if m else ""


def problem_dir(root: Path, name: str) -> Path:
    """problems/<name>, or problems/legacy/<name> for a retired problem: its runs can still be checked."""
    pdir, retired = root / "problems" / name, root / "problems" / LEGACY_DIR / name
    return retired if not (pdir / "problem.json").exists() and retired.is_dir() else pdir


PROBLEM_NAME = re.compile(r"[a-z0-9][a-z0-9-]*")


def is_allowed(path: str, patterns: list[str]) -> bool:
    """Is `path` one of a problem's `allowed_files`? Entries are paths in the working copy or
    glob patterns (`shop/*.py`, `tests/test_*.py`); `path` may be absolute or relative, so each
    entry is matched against as many trailing parts of it as the entry has."""
    parts = Path(path).parts
    for pattern in patterns:
        n = len(PurePosixPath(pattern).parts)
        if len(parts) >= n and fnmatch.fnmatchcase("/".join(parts[-n:]), pattern):
            return True
    return False


def checks_fingerprint(root: Path, name: str) -> str:
    """Twelve characters that change with a problem's checks: their commands in problem.json and
    every file of the problem but its prompt and source. The version alone (problems_version) only
    changes if someone raises it."""
    pdir, spec = load_problem(root, name)
    h = hashlib.sha256(json.dumps([spec.get("working"), spec.get("checks")], sort_keys=True).encode())
    for path in sorted(pdir.rglob("*")):
        rel = path.relative_to(pdir)
        if (path.is_file() and rel.parts[0] != "source" and "__pycache__" not in rel.parts
                and rel.as_posix() not in ("problem.json", spec.get("prompt"))
                and path.name not in (".DS_Store", "README.md")):
            h.update(f"\0{rel.as_posix()}\0".encode() + path.read_bytes())
    return h.hexdigest()[:12]


def load_problem(root: Path, name: str) -> tuple[Path, dict]:
    if not PROBLEM_NAME.fullmatch(name or ""):      # it becomes part of a folder name
        raise EvalError(f"'{name}' is not a problem name (lowercase letters, digits and dashes)")
    pdir = problem_dir(root, name)
    try:
        spec = json.loads((pdir / "problem.json").read_text())
    except FileNotFoundError:
        names = ", ".join(problem_names(root))
        raise EvalError(f"unknown problem '{name}' (available: {names or 'none'})") from None
    except ValueError as exc:
        raise EvalError(f"{pdir / 'problem.json'}: {exc}") from None
    wrong = scoring.problems_with(spec.get("checks") or []) or _wrong_ports(spec.get("local_ports"))
    if wrong:
        raise EvalError(f"{pdir / 'problem.json'}: {wrong}")
    return pdir, spec


MAX_LOCAL_PORTS = 16


def _wrong_ports(ports) -> str:
    """What is wrong with a problem's `local_ports` ('' if nothing). The sandboxes open them, so
    it is a short list of numbers, never a range or "all"."""
    if ports is None:
        return ""
    if not isinstance(ports, list) or not all(type(p) is int and 1024 <= p <= 65535 for p in ports):
        return "local_ports must be a list of port numbers from 1024 to 65535"
    if len(ports) > MAX_LOCAL_PORTS:
        return f"local_ports names {len(ports)} ports; {MAX_LOCAL_PORTS} at most"
    return ""


def read_info(rdir: Path) -> dict:
    """A run's run.json."""
    return json.loads((rdir / "run.json").read_text())


def is_live(rdir: Path, live: set[Path] | None = None) -> bool:
    """Is a process still working on this run? Every eval run keeps a runner entry
    for its working copy while it runs (see runners.py)."""
    try:
        project = (rdir / "repo").resolve()
    except OSError:
        project = rdir / "repo"
    live = runners.live_projects() if live is None else live
    return project in live


def effective_info(rdir: Path, info: dict | None = None, live: set[Path] | None = None) -> dict:
    """run.json's info, with a leftover `running` marked failed or interrupted: its process is gone,
    since nothing registers the working copy any more. (A run is only ever `running`
    while its process lives; a killed process cannot correct its own run.json.)"""
    info = read_info(rdir) if info is None else info
    # Before it registers its working copy (model load, sandbox checks), a run records its pid.
    if info.get("status") == "running" and not is_live(rdir, live) and not has_process(rdir, info):
        # A suite's run says in "continue" that it can go on (interrupted.py): it isn't lost.
        info = {**info, "status": "interrupted" if info.get("continue") else "failed", "stale": True}
    return info


def has_process(rdir: Path, info: dict) -> bool:
    """Is the process of this run still there? The run keeps its pid until its checks are done."""
    pid = info.get("pid")
    return isinstance(pid, int) and pid_alive(pid, (rdir / "run.json").stat().st_mtime)


def unchecked(rdir: Path, info: dict) -> bool:
    """Has this run ended without its checks, though they can still run? (bonsai was stopped, or the
    Mac restarted, while they ran.)"""
    return "checks" not in info and (rdir / "repo" / ".git").is_dir()


WORK_FOLDERS = ("repo", "snapshots")    # in a run folder: what git doesn't track and nobody shares


def run_dirs(root: Path, legacy: bool = False) -> list[Path]:
    """Every run folder with a run.json, newest first: those in runs/, or with `legacy` those in
    runs/legacy/. Run ids start with the date and time they started (YYYY-MM-DD-HHMM), so their
    names sort by age."""
    d = root / "runs" / LEGACY_DIR if legacy else root / "runs"
    return sorted((p for p in d.iterdir() if (p / "run.json").exists()), key=lambda p: p.name,
                  reverse=True) if d.is_dir() else []


def read_runs(root: Path, legacy: bool | None = None) -> list[tuple[Path, dict]]:
    """(folder, effective info) of every run, newest first: those in runs/ and runs/legacy/, or with
    `legacy` False or True only the ones or the others. Runs with an unreadable run.json are left out."""
    dirs = [d for old in (False, True) if legacy in (None, old) for d in run_dirs(root, old)]
    live, found = runners.live_projects(), []
    for rdir in sorted(dirs, key=lambda p: p.name, reverse=True):
        try:
            found.append((rdir, effective_info(rdir, live=live)))
        except (OSError, ValueError):
            continue
    return found


def read_benches(root: Path, legacy: bool | None = None) -> list[tuple[Path, dict]]:
    """(file, record) of every benchmark, by suite and age; `legacy` as for read_runs."""
    found = []
    folders = [root / "benches" / (LEGACY_DIR if old else "") for old in (False, True) if legacy in (None, old)]
    for path in [p for folder in folders for p in sorted(folder.glob("*/*.json"))]:
        try:
            info = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(info, dict) and info.get("kind") == "bench":
            found.append((path, info))
    return found


def seconds(info: dict) -> float:
    """How long a run worked: its sessions' time, or the run's when there are none."""
    return (info.get("metrics") or {}).get("seconds") or info.get("seconds") or 0


def run_path(root: Path, rid: str) -> Path:
    """The folder of the run `rid`, in runs/ or runs/legacy/."""
    rdir, old = root / "runs" / rid, root / "runs" / LEGACY_DIR / rid
    return old if not rdir.is_dir() and old.is_dir() else rdir


def _match(root: Path, ref: str) -> list[Path]:
    """The runs `ref` names: a run folder, a run id, or any part of run ids (newest first).
    A run in runs/legacy/ only when no run in runs/ matches."""
    p = Path(ref)
    if p.is_dir() and (p / "run.json").exists():
        return [p.resolve()]
    for d in (root / "runs", root / "runs" / LEGACY_DIR):
        if (d / ref / "run.json").exists():
            return [d / ref]
    return ([d for d in run_dirs(root) if ref in d.name]
            or [d for d in run_dirs(root, legacy=True) if ref in d.name])


def resolve_run(root: Path, ref: str) -> Path:
    matches = _match(root, ref)
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise EvalError(f"no run matches '{ref}'; see `bonsai eval list`")
    raise EvalError(f"'{ref}' matches {len(matches)} runs: {', '.join(m.name for m in matches[:5])}")


def resolve_runs(root: Path, refs: list[str]) -> list[Path]:
    """Every run any of `refs` matches, each once, newest first."""
    found, missing = {}, []
    for ref in refs:
        matches = _match(root, ref)
        if not matches:
            missing.append(ref)
        for m in matches:
            found[m.resolve()] = m
    if missing:
        raise EvalError(f"no run matches {', '.join(repr(m) for m in missing)}; see `bonsai eval list`")
    return sorted(found.values(), key=lambda p: p.name, reverse=True)


STAMP = re.compile(r"\d{4}-\d{2}-\d{2}(-\d{4})?")


def short_ref(name: str, names: list[str]) -> str:
    """The shortest way to name a run: its date and time if no other run shares them, else its id.
    (The rest of a run id repeats its problem, mode and model.)"""
    m = STAMP.match(name)
    if m and sum(1 for n in names if m.group(0) in n) == 1:
        return m.group(0)
    return name


def git(repo: Path, *args: str, check: bool = True) -> str:
    """git in a working copy; with gitsafe's overrides, since the agent can write its .git/."""
    res = gitsafe.run(repo, *args)
    if check and res.returncode != 0:
        raise EvalError(f"git {' '.join(args)}: {res.stderr.strip()}")
    return res.stdout


def require_clean_git(repo: Path) -> None:
    """The working copy was cloned with no such settings and its own .git, so any change came from the agent."""
    planted = sorted(gitsafe.risky_config(repo))
    if planted:
        raise EvalError(f"the agent set git options that run programs ({', '.join(planted)}) in "
                        f"{ui.home_path(repo)}; bonsai does not run git there. Inspect .git/config")
    where = gitsafe.git_dir(repo)
    if where and Path(where).resolve() != (repo / ".git").resolve():
        raise EvalError(f"{ui.home_path(repo)}/.git now points to {where}; bonsai does not run git there")


def scrub(text: str, repo: Path) -> str:
    """Remove machine-specific absolute paths from text that gets committed."""
    for real, alias in ((str(repo.resolve()), "<repo>"), (str(repo), "<repo>"),
                        (str(Path.home()), "~")):
        text = text.replace(real, alias)
    return text


def personal() -> list[tuple[str, re.Pattern, str]]:
    """(kind, pattern, replacement) for what names you or your Mac: the home folder,
    the per-user temp folder under /var/folders (its name is unique to your account on
    this Mac), and the user and computer names as whole words (`ls -l` output carries
    the user name), or in a home folder written with dashes, as some agents name their
    scratch folders (`-Users-anna-code`)."""
    out = [("home folder", re.compile(re.escape(str(Path.home()))), "~"),
           ("temp folder", re.compile(r"/var/folders/[\w+-]{2}/[\w+-]+"), "/var/folders/<tmp>")]
    host = socket.gethostname()
    hosts = {host, host.split(".")[0]}
    if machine.is_mac():
        for key in ("ComputerName", "LocalHostName"):
            try:
                hosts.add(subprocess.run(["scutil", "--get", key], capture_output=True, text=True,
                                         timeout=5).stdout.strip())
            except (OSError, subprocess.SubprocessError):
                pass
    # A network can give the Mac its name in another spelling, and a second "MBP-von-Anna" there becomes
    # "MBP-von-Anna-2". So the name may have changed since a log was written.
    hosts = {re.sub(r"-\d+$", "", h) for h in hosts}
    generic = {"localhost", "mac", "macbook", "admin", "user", "root", "runner", "staff"}
    words = [(getpass.getuser(), "user name", "<user>")] + [(h, "computer name", "<computer>") for h in sorted(hosts)]
    for word, kind, alias in sorted(words, key=lambda w: -len(w[0])):   # the longest first: "MBP-von-Anna" before "anna"
        if len(word) >= 4 and word.lower() not in generic:
            name = re.escape(word)
            if kind == "computer name":
                name = r"[\s_-]?".join(re.escape(part) for part in re.split(r"[\s_-]+", word) if part) + r"(?:-\d+)?"
            out.append((kind, re.compile(rf"(?<![\w-]){name}(?![\w-])|(?<=-home-){name}(?!\w)|(?<=-users-){name}(?!\w)",
                                         re.I), alias))
    return out


def run_files(rdir: Path) -> list[Path]:
    """A run's own files: everything but its working copy (repo/), the copies of it (snapshots/)
    and links."""
    return sorted(p for p in rdir.rglob("*") if p.is_file() and not p.is_symlink()
                  and p.relative_to(rdir).parts[0] not in WORK_FOLDERS)


def keep_from_git(rdir: Path) -> None:
    """Until a run has ended, git ignores its folder: its log is written as it happens, with the user
    name in it, so a `git add` during the run would publish that. After a crash it stays ignored."""
    (rdir / ".gitignore").write_text("# This run hasn't ended: its files still name you. bonsai deletes this file at the end.\n*\n")


def release_to_git(rdir: Path) -> None:
    """The run has ended. Its files lose what names you, then git may have them."""
    scrub_personal([rdir])
    (rdir / ".gitignore").unlink(missing_ok=True)


def scrub_personal(paths: list[Path], patterns: list | None = None) -> int:
    """Replace the home folder, user and computer names in these run folders or files
    with ~, <user> and <computer>; returns the number of files changed."""
    patterns = personal() if patterns is None else patterns
    changed = 0
    for path in paths:
        for f in run_files(path) if path.is_dir() else [path]:
            try:
                text = f.read_text()
            except (OSError, UnicodeDecodeError):
                continue
            new = text
            for _, rx, alias in patterns:
                new = rx.sub(alias, new)
            if new != text:
                f.write_text(new)
                changed += 1
    return changed


def _tracked(root: Path, folders: list[Path]) -> int:
    """How many of these run folders have files committed in the enclosing git repository."""
    try:
        res = subprocess.run(["git", "-C", str(root), "ls-files", "--", *[str(f) for f in folders]],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return 0
    files = {Path(line) for line in res.stdout.splitlines()}
    parents = {p for f in files for p in f.parents}
    return sum(1 for f in folders if Path(os.path.relpath(f.resolve(), root.resolve())) in parents)


_LEVEL = re.compile(r"(easy to medium|medium to large|easy-medium|medium-hard|easy|medium|hard)\s*[:,]\s*", re.I)


def level(spec: dict, short: bool = False) -> tuple[str, str]:
    """How hard a problem is, and what it asks, from its description: 'hard: port …' is ("hard", "port …").
    `short`, for a list: without what follows a semicolon or stands in brackets."""
    text = spec.get("description") or ""
    if short:
        text = re.sub(r"\s*\([^)]*\)", "", text.split("; ")[0])
    m = _LEVEL.match(text)
    return (m.group(1).lower().replace(" to ", "-"), text[m.end():]) if m else ("", text)


def write_page(path: Path, text: str) -> None:
    """A generated page, replaced in one step: two runs can end at once."""
    if path.exists() and path.read_text() == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    tmp.write_text(text)
    os.replace(tmp, path)


def _write_info(rdir: Path, info: dict) -> None:
    (rdir / "run.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")
