#!/usr/bin/env python3
"""Rename the short model ids in evals/: qwen4 is qwen-35b, muse is glimmer.

0.8 names a model by its name, without a version, and with its size only where a
reader needs it (bonsai stays). This rewrites what evals/ recorded under the old ids:

- run, benchmark and pass records (run.json, benches/*/*.json, passes/*/*.json): their
  model, profile, weights, ids, suite, suite_run and suite_entry;
- the folders and files named after them: runs (…-pi-qwen4-fast), passes
  (…-16g-muse), benchmarks, and the suites 16g-qwen4 and 16g-muse with their passes
  and benchmarks;
- suite files (-m qwen4, "model": "qwen4", profiles such as fast-qwen4), report.md,
  analysis.md and the other markdown under evals/.

Raw logs (logs/, plan/, checks/, a run's working copy) keep the old ids, and so do
model_name ("Qwen4 35B-A3B" is the model's own name) and error messages.

    python3 tools/rename_models.py            # what would change (nothing is written)
    python3 tools/rename_models.py --apply    # do it; then `git add -A evals`

--apply refuses while an eval run or `bonsai task` is going on. Running it twice changes
nothing the second time, so runs recorded under the old ids later can be renamed the same way.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bonsai.config import RENAMED_MODELS as RENAMED  # noqa: E402
# An old id as a word of an id or text: qwen4, qwen4-fast, fast-qwen4, -p qwen4:fast, 16g-muse;
# not Qwen4 (the model's name), qwen4x, nor llama.cpp's architecture muse-glimmer.
TOKEN = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(RENAMED) + r")(?![A-Za-z0-9_])(?!-glimmer)")
KEEP = {"model_name", "error", "summary", "title", "message", "output", "prompt"}   # not ids
RAW = {"logs", "plan", "checks", "repo", "snapshots", "problems"}     # folders left as they are
TREES = ("runs", "passes", "benches", "suites")


def renamed(text: str) -> str:
    return TOKEN.sub(lambda m: RENAMED[m.group(1)], text)


def renamed_record(value, key: str = ""):
    """The record with the old ids in its strings renamed (KEEP's values as they were)."""
    if isinstance(value, dict):
        return {k: (v if k in KEEP else renamed_record(v, k)) for k, v in value.items()}
    if isinstance(value, list):
        return [renamed_record(v, key) for v in value]
    if isinstance(value, str):
        return renamed(value)
    return value


def merge(old: Path, new: Path) -> None:
    """Rename `old`; where git has renamed the folder already, move what git doesn't track (a
    run's working copy) after it."""
    if not new.exists():
        old.rename(new)
        return
    if not (old.is_dir() and new.is_dir()):
        sys.exit(f"{new} exists already; stopped there")
    for path in old.iterdir():
        if path.name == ".DS_Store":
            path.unlink()
        elif (new / path.name).exists():
            sys.exit(f"{new / path.name} exists already; stopped there")
        else:
            path.rename(new / path.name)
    old.rmdir()


def is_run_dir(path: Path, evals: Path) -> bool:
    rel = path.relative_to(evals).parts
    return rel[0] == "runs" and (len(rel) == 2 and rel[1] not in ("dev", "legacy") or len(rel) == 3
                                 and rel[1] in ("dev", "legacy"))


class Plan:
    def __init__(self, evals: Path):
        self.evals = evals
        self.moves: list[tuple[Path, Path]] = []
        self.writes: dict[Path, str] = {}       # by the path before the moves

    def scan(self) -> None:
        for tree in TREES:
            if (self.evals / tree).is_dir():
                self._walk(self.evals / tree)

    def _walk(self, folder: Path) -> None:
        for path in sorted(folder.iterdir()):
            if path.name in RAW or path.is_symlink():
                continue
            new_name = renamed(path.name)
            if new_name != path.name:
                self.moves.append((path, path.with_name(new_name)))
            if path.is_dir():
                if is_run_dir(path, self.evals):
                    self._run(path)
                else:
                    self._walk(path)
            else:
                self._file(path)

    def _run(self, rdir: Path) -> None:
        """A run's own files: run.json and its markdown, not its logs or working copy."""
        for path in sorted(rdir.iterdir()):
            if path.is_file() and (path.name == "run.json" or path.suffix == ".md"):
                self._file(path)

    def _file(self, path: Path) -> None:
        if path.suffix == ".json":
            try:
                data = json.loads(path.read_text())
            except (OSError, ValueError):
                return
            new = renamed_record(data)
            if new != data:
                # as bonsai writes them: run.json in UTF-8, pass and benchmark records in ASCII
                self.writes[path] = json.dumps(new, indent=2, ensure_ascii=path.name != "run.json") + "\n"
        elif path.suffix in (".md", ".txt"):
            text = path.read_text(errors="replace")
            new = renamed(text)
            if new != text:
                self.writes[path] = new

    def _after_moves(self, path: Path) -> Path:
        """Where `path` is once the moves are done (a parent may move too)."""
        parts = path.relative_to(self.evals).parts
        return self.evals.joinpath(*(renamed(p) if self._moved(parts[:i + 1]) else p
                                     for i, p in enumerate(parts)))

    def _moved(self, parts: tuple) -> bool:
        return any(old.relative_to(self.evals).parts == parts for old, _ in self.moves)

    def show(self) -> None:
        for old, new in self.moves:
            print(f"rename  {old.relative_to(self.evals.parent)}  ->  {new.name}")
        print(f"{len(self.moves)} renames, {len(self.writes)} files rewritten")

    def apply(self) -> None:
        targets = {path: self._after_moves(path) for path in self.writes}
        for old, new in sorted(self.moves, key=lambda m: -len(m[0].parts)):   # the deepest first
            merge(old, new)
        for path, text in self.writes.items():
            targets[path].write_text(text)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--apply", action="store_true", help="make the changes (without it: show them)")
    ap.add_argument("--evals", type=Path, default=ROOT / "evals", help="the evals folder (default: this checkout's)")
    a = ap.parse_args(argv)
    evals = a.evals.resolve()
    from bonsai import runners
    if a.apply and runners.live_projects():
        sys.exit("an eval run or `bonsai task` is going on: let it finish first (nothing was changed)")
    plan = Plan(evals)
    plan.scan()
    plan.show()
    if not a.apply:
        print("nothing written; --apply does it")
        return 0
    plan.apply()
    from bonsai_evals import summary
    summary.write(evals)
    print("done; runs/README.md rewritten. Check with `git status`, then `git add -A evals`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
