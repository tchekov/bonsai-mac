#!/usr/bin/env python3
"""Bring the results in evals/ into the one form and place that bonsai 0.8 reads.

Until 0.8 bonsai could read every form a record ever had. Now each record is rewritten once:

- Every run says which model, quantization, profile, harness and version of the problems it
  used, and every run and benchmark names its pass. `qwen4` is `qwen-35b`, `muse` is `glimmer`,
  and the problem `ledger-import-vague` is `ledger-import`.
- What a run did is matched to a suite's line by the line's own words
  (`hello --mode single -m qwen-35b -p fast`), without the options of older versions.
- Runs on an earlier major version of the problems, retired suites' passes and benchmarks and
  everything in dev/ move to legacy/. Working copies (repo/, snapshots/), which git doesn't
  track, move along, also after runs that git has moved or renamed already.
- The logs name the programs that used the most memory. Other than bonsai's own and macOS's
  video programs they become "other programs": the repo is public.

    python3 tools/migrate_evals.py
    python3 tools/migrate_evals.py --apply

The first only shows what would change. The second does it; then `git add -A evals` and commit.
Nothing is written while an eval or `bonsai task` is running, while an interrupted run on older
problems can still be continued, or when two things would end up in the same place. An interrupted
run on the current problems keeps its folder's name, because its agent's session belongs to that
folder; run this again when it has ended. Running it twice changes nothing the second time. The
rest of logs/, plan/ and checks/ stays as it was.

With --apply, every report is also written again from saved data, in the layout of this version
of bonsai. That works at any time, also when there is nothing left to convert.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bonsai import runners  # noqa: E402
from bonsai.machine import VIDEO_PROGRAMS, machine_tag_of  # noqa: E402
from bonsai.models import CATEGORIES, MODELS, RENAMED_MODELS  # noqa: E402
from bonsai_evals import collection, interrupted, suitereport  # noqa: E402

LEGACY = collection.LEGACY_DIR
RENAMED = {**RENAMED_MODELS, "ledger-import-vague": "ledger-import"}
# An old id as a word of an id or text: qwen4, qwen4-fast, -p qwen4:fast, 16g-muse; not Qwen4
# (the model's name), nor llama.cpp's architecture muse-glimmer.
OLD_ID = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(RENAMED) + r")(?![A-Za-z0-9_])(?!-glimmer)")
MEMORY_USERS = re.compile(r'(?<="memory_users_gb": )\{[^{}]*\}')
KNOWN_PROGRAMS = {"llama-server", "WindowServer", *VIDEO_PROGRAMS}
NOT_IDS = {"model_name", "error", "summary", "title", "message", "output", "prompt"}   # keys whose text stays

# What a local record from before 0.7 left out. They are facts about those runs, so they don't
# follow bonsai's current settings.
NAMES = {"bonsai": "Ternary Bonsai 2.5 27B", "qwen-35b": "Qwen4 35B-A3B"}
QUANTS = {"bonsai": "Q2_0", "bonsai-pq2": "PQ2_0", "bonsai-ptq1": "PTQ1_0", "qwen-35b": "UD-IQ2_XXS"}


def major(version: str) -> int:
    return int(version.split(".")[0])


def renamed(text: str) -> str:
    return OLD_ID.sub(lambda m: RENAMED[m.group(1)], text)


def renamed_ids(value):
    if isinstance(value, dict):
        return {k: v if k in NOT_IDS else renamed_ids(v) for k, v in value.items()}
    if isinstance(value, list):
        return [renamed_ids(v) for v in value]
    return renamed(value) if isinstance(value, str) else value


def without_names(m: re.Match) -> str:
    """The programs of a memory_users_gb, with the maintainer's own as one sum."""
    users: dict = {}
    for name, gb in json.loads(m.group()).items():
        name = name if name in KNOWN_PROGRAMS else "other programs"
        users[name] = round(users.get(name, 0) + gb, 2)
    return json.dumps(users)


def model_fields(info: dict) -> dict:
    """model, model_name, quant and profile of a local record from before 0.7, which named the
    file only where it wasn't the model's own, and the model as part of the profile's name."""
    profile = info.get("profile") or ""
    file = info.get("weights") or ("qwen-35b" if "qwen-35b" in profile else "bonsai")
    if not info.get("weights") and file == "bonsai" and str(info.get("llama_server")).startswith("prismml"):
        file = "bonsai-ptq1"            # with PrismML's llama.cpp came their packing of the file
    file = re.sub("-mtp$", "", file)
    model = "bonsai" if file.startswith("bonsai") else file
    short = profile[len(model) + 1:] if profile.startswith(model + "-") else ""
    return {"model": model, "model_name": NAMES.get(model, model), "quant": QUANTS.get(file),
            "profile": short if short in CATEGORIES else profile}


def line(text: str, harness: str) -> str:
    """The suite line a record belongs to, as suites.Entry.key writes it now."""
    text = re.sub(r" --harness \w+", "", text)
    text = re.sub(rf" -p ({'|'.join(MODELS)})-({'|'.join(CATEGORIES)})\b", r" -p \1:\2", text)
    text = re.sub(r" -p ([\w.-]+):", r" -m \1 -p ", text).replace(" -p (default)", "").replace("--variant", "--effort")
    return text + (" --harness kilo" if harness == "kilo" else "")


def read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def dumps(path: Path, data: dict) -> str:
    # as bonsai writes them: run.json in UTF-8, pass and benchmark records in ASCII
    return json.dumps(data, indent=2, ensure_ascii=path.name != "run.json") + "\n"


def results(root: Path, kind: str):
    """(path, came from dev/ or legacy/) of everything in runs/, or in a suite's folder in passes/
    or benches/."""
    for base in (root / kind, root / kind / "dev", root / kind / LEGACY):
        for path in sorted(base.iterdir()) if base.is_dir() else []:
            if not path.is_dir() or path.is_symlink() or path.name in ("dev", LEGACY) and base.name == kind:
                continue
            for item in [path] if kind == "runs" else sorted(path.iterdir()):
                if item.name != ".DS_Store":
                    yield item, base.name != kind


class Plan:
    def __init__(self, root: Path):
        self.root = root
        self.moves: dict[Path, Path] = {}
        self.texts: dict[Path, str] = {}            # by the path after the moves
        self.lines: dict[str, list] = {}            # suite -> its lines, without comments
        self.passes: dict[tuple, dict] = {}         # (suite, id) -> its record
        self.first_pass: dict[str, str] = {}        # suite -> the id of its runs from before passes had one
        self.waiting: set[Path] = set()             # interrupted runs that keep their folder's name
        self.stop: list[str] = []                   # why --apply won't
        self.notes: list[str] = []
        self.version = major(collection.problems_version(root) or "0")
        self.retired = {p.stem for p in (root / "suites" / LEGACY).glob("*.txt")} \
            - {p.stem for p in (root / "suites").glob("*.txt")}
        self.suites()
        self.records()
        self.pass_records()
        self.leftovers()
        self.markdown()
        self.logs()
        self.conflicts()

    # -- where things go

    def move(self, path: Path, new: Path) -> Path:
        if new != path:
            self.moves[path] = new
        return new

    def put(self, path: Path, new: Path, text: str) -> None:
        """`text` for the file that is at `path` now and will be at `new`."""
        if not path.exists() or path.read_text(errors="replace") != text:
            self.texts[new] = text

    def place(self, item: Path, old: bool, name: str = "") -> Path:
        """Where a file or folder of a suite in passes/ or benches/ belongs."""
        kind, suite = item.relative_to(self.root).parts[0], renamed(item.parent.name)
        base = self.root / kind / LEGACY if old or suite in self.retired else self.root / kind
        return base / suite / (name or renamed(item.name))

    # -- the kinds of files

    def suites(self) -> None:
        for path in [*(self.root / "suites").glob("*.txt"), *(self.root / "suites" / LEGACY).glob("*.txt")]:
            text = renamed(path.read_text())
            text = re.sub(r"(?m)^([^#\n]*?) --harness pi\b", r"\1", text)
            new = self.move(path, path.with_name(renamed(path.name)))
            self.put(path, new, text)
            lines = [t.split("#")[0].strip() for t in text.splitlines()]
            self.lines.setdefault(new.stem, [t for t in lines if t])
        self.retired = {renamed(name) for name in self.retired}

    def records(self) -> None:
        """run.json and the benchmarks' files."""
        found = []
        for item, old in results(self.root, "runs"):
            info = renamed_ids(read(item / "run.json"))
            if not info:
                continue
            info.setdefault("harness", "kilo")      # until there was a choice
            info.setdefault("problems", "1.0")
            old = old or major(info["problems"]) < self.version
            waiting = interrupted.waiting(collection.effective_info(item))
            if waiting and not old:
                self.waiting.add(item)
            new = self.root / "runs" / (LEGACY if old else "") / (item.name if item in self.waiting else renamed(item.name))
            info["id"] = new.name
            if self.move(item, new) != item and waiting:
                self.stop.append(f"{item.name} was interrupted and its suite can still continue it. Let the suite finish "
                                 f"it, or end it with: bonsai eval check {item.name}")
            found.append((item / "run.json", new / "run.json", info))
        for item, old in results(self.root, "benches"):
            info = renamed_ids(read(item))
            if info:
                info.setdefault("kind", "bench")
                found.append((item, self.move(item, self.place(item, old)), info))
        for path, new, info in found:
            if info.get("local", bool(info.get("profile"))) and "model_name" not in info:
                info.update(model_fields(info))
            for r in info.get("results") or []:
                r["profile"] = info["profile"]
            if path.name == "run.json":
                info.setdefault("local", bool(info.get("profile")))
            if info.get("machine"):
                info.setdefault("machine_tag", machine_tag_of(info["machine"]))
            if info.get("suite"):
                info["suite_entry"] = line(info.get("suite_entry", ""), info.get("harness", ""))
                self.note_pass(info)
        for path, new, info in found:
            if info.get("suite") and info.get("suite_run", LEGACY) == LEGACY:
                info["suite_run"] = self.first_pass[info["suite"]]
            if info != read(path):
                self.put(path, new, dumps(path, info))

    def note_pass(self, info: dict) -> None:
        """Remember what a record says about its pass, for passes without a record of their own.
        Before passes had ids, everything a suite had run was one pass: it gets the id it would
        have today."""
        suite, pid, started = info["suite"], info.get("suite_run", LEGACY), info.get("started") or ""
        p = self.passes.setdefault((suite, pid), {"started": started, "finished": "", "machine": info.get("machine_tag")})
        p["started"] = min(p["started"], started)
        p["finished"] = max(p["finished"], info.get("finished") or "")
        if pid == LEGACY:
            self.first_pass[suite] = f"{p['started'][:16].replace('T', '-').replace(':', '')}-{p['machine']}"

    def pass_records(self) -> None:
        for item, old in results(self.root, "passes"):
            suite = renamed(item.parent.name)
            name = self.first_pass.get(suite, "") if item.stem == LEGACY else ""
            new = self.move(item, self.place(item, old, name and name + item.suffix))
            before = read(item) if item.suffix == ".json" else {}
            if before:
                data = renamed_ids({k: v for k, v in before.items() if k != "harness"})
                self.passes.pop((suite, data.get("id")), None)
                data["id"] = new.stem
                if not data.get("model"):
                    data.update(self.model(suite, new.stem))
                self.put(item, new, dumps(item, data) if data != before else item.read_text())
        for (suite, pid), p in self.passes.items():         # what is left has no record
            pid = self.first_pass[suite] if pid == LEGACY else pid
            path = self.place(self.root / "passes" / suite / f"{pid}.json", False)
            if suite in self.lines:
                lines = [t for t in self.lines[suite] if not t.startswith(("profile ", "price "))]
                self.put(path, path, dumps(path, {
                    "id": pid, "suite": suite, "started": p["started"], "finished": p["finished"], "status": "complete",
                    "entries": len(lines), **self.model(suite, pid)}))

    def model(self, suite: str, pid: str) -> dict:
        """The model the suite's lines without -m ran on in this pass, if it has such lines
        (suites.Suite.follows_model): the pass id names it since 0.7, and before there was only Bonsai."""
        lines = self.lines.get(suite, [])
        own = {t.split()[1] for t in lines if t.startswith("profile ")}
        profiles = [(t.split(" -p ")[1:] or ["?"])[0].split(" ")[0] for t in lines
                    if " -m " not in t and not t.startswith(("profile ", "price "))]
        return {"model": next((m for m in MODELS if pid.endswith("-" + m)), "bonsai")} if set(profiles) - own else {}

    def leftovers(self) -> None:
        """Folders with only a working copy: git moved or renamed the run and left it behind."""
        runs = self.root / "runs"
        for item, _ in results(self.root, "runs"):
            if (item / "run.json").exists() or not collection.STAMP.match(item.name):
                continue
            homes = [runs / LEGACY / renamed(item.name), runs / renamed(item.name)]
            home = next((h for h in homes if h != item and ((h / "run.json").exists() or h in self.moves.values())), None)
            if home:
                self.move(item, home)
            else:
                self.notes.append(f"{item.relative_to(self.root)} has no run.json: left as it is "
                                  "(`bonsai eval clean` deletes it)")

    def markdown(self) -> None:
        """Reports and analyses: model ids, and the folders things moved from."""
        reports = [p for item, _ in results(self.root, "runs") if item not in self.waiting for p in item.glob("*.md")]
        for path in [*reports, *(self.root / "passes").rglob("*.md")]:
            text = re.sub(r"\b(runs|passes|benches)/dev/", rf"\1/{LEGACY}/", renamed(path.read_text(errors="replace")))
            for suite, pid in self.first_pass.items():
                text = text.replace(f"{suite}/{LEGACY}/", f"{suite}/{pid}/")
                if path.parent.name == LEGACY and path.parent.parent.name == suite:
                    text = text.replace(f"`{LEGACY}`", f"`{pid}`")
            self.put(path, self.after(path), text)

    def logs(self) -> None:
        for item, _ in results(self.root, "runs"):
            path = item / "logs" / "iterations.jsonl"
            if path.is_file() and not path.is_symlink():
                self.put(path, self.after(path), MEMORY_USERS.sub(without_names, path.read_text(errors="replace")))

    def after(self, path: Path) -> Path:
        for old in (path, *path.parents):
            if old in self.moves:
                return self.moves[old] / path.relative_to(old)
        return path

    # -- doing it

    def conflicts(self) -> None:
        taken = set()
        for old, new in self.moves.items():
            for name in [f.name for f in old.iterdir() if f.name != ".DS_Store"] if old.is_dir() else [""]:
                target = new / name
                if target in taken or (target.exists() and new not in self.moves):
                    self.stop.append(f"{(old / name).relative_to(self.root)} would replace {target.relative_to(self.root)}")
                taken.add(target)

    def show(self) -> None:
        where = lambda p: f"{p.parent.relative_to(self.root)}/"     # noqa: E731
        for (old, new), n in Counter((where(old), where(new)) for old, new in self.moves.items()).items():
            print(f"move {n:3}  {old}  ->  {new}" if old != new else f"rename {n}  in {old}")
        print(f"{len(self.moves)} to move or rename, {len(self.texts)} files to rewrite")
        for text in self.notes:
            print("note: " + text)

    def apply(self) -> None:
        for old, new in self.moves.items():
            new.parent.mkdir(parents=True, exist_ok=True)
            if old.is_dir() and new.is_dir():
                for item in old.iterdir():
                    if item.name != ".DS_Store":
                        item.rename(new / item.name)
                remove_if_empty(old)
            else:
                old.rename(new)
        for path, text in self.texts.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        (self.root / "runs" / "dev" / "README.md").unlink(missing_ok=True)      # generated; legacy/ has its own
        for folder in sorted({p for old in self.moves for p in (old.parent, old.parent.parent)}, reverse=True):
            if folder != self.root:
                remove_if_empty(folder)


def remove_if_empty(folder: Path) -> None:
    if folder.is_dir() and all(f.name == ".DS_Store" for f in folder.iterdir()):
        for f in folder.iterdir():
            f.unlink()
        folder.rmdir()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--apply", action="store_true", help="make the changes (without it: show them)")
    ap.add_argument("--evals", type=Path, default=ROOT / "evals", help="the evals folder (default: this checkout's)")
    a = ap.parse_args(argv)
    root = a.evals.resolve()
    plan = Plan(root)
    plan.show()
    if runners.live_projects():
        plan.stop.insert(0, "an eval or `bonsai task` is running: let it finish first")
    for text in plan.stop:
        print("stop: " + text)
    if not a.apply:
        print("nothing written; --apply does it")
    elif plan.stop:
        print("nothing written")
    else:
        plan.apply()
        suitereport.write_all(root)
        print("done; look at `git status`, then: git add -A evals")
    return 1 if plan.stop else 0


if __name__ == "__main__":
    sys.exit(main())
