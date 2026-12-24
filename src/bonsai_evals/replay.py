"""What `bonsai watch -v` shows of a suite: the steps of its pass's earlier problems, from the logs that
every run keeps, and the results of its benchmarks. `bonsai watch --dir evals/passes/<suite>/<pass>`
shows a whole pass, also long after it ended.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from bonsai import ui, watch
from bonsai.config import Settings
from . import listing, names, suites
from .collection import LEGACY_DIR, has_process, read_benches, read_info, read_runs, seconds
from .suiteview import result_text


@dataclass
class Replay:
    """One pass of a suite, printed line by line; what was printed once isn't printed again."""
    root: Path                  # the evals folder
    suite: str
    pass_: str
    only: bool = field(default=False, compare=False)                # don't go on with another suite after it
    printed: set = field(default_factory=set, compare=False)        # runs and benchmarks, by path
    followed: set = field(default_factory=set, compare=False)       # runs whose steps were shown live: only
                                                                    # the result is new

    def catch_up(self, verbose: bool, but: Path | None = None) -> None:
        """Print what has ended since the last time. `but`: the run that goes on, which the caller follows."""
        found = [(path, info) for path, info in read_runs(self.root) + read_benches(self.root)
                 if (info.get("suite"), info.get("suite_run")) == (self.suite, self.pass_)]
        for path, info in sorted(found, key=lambda x: str(x[1].get("started") or "")):
            if but and path.resolve() == but:
                self.followed.add(path)
            elif path not in self.printed and info.get("status") != "running" and not (
                    path.is_dir() and has_process(path, info)):         # its checks aren't done
                self.printed.add(path)
                self._print(path, info, verbose)

    def show_lines(self, settings: Settings) -> None:
        """The pass without the steps, as `bonsai eval list` shows it."""
        listing.show(suites.parse(self.root, self.suite, settings, suites.find_pass(self.root, self.suite, self.pass_)))

    def heading(self, info: dict, right: str = "") -> None:
        name = "benchmark" if info.get("kind") == "bench" else info.get("problem", "?")
        ui.say("")
        ui.say(ui.rule(f"{ui.style(name, 'leaf', 'bold')}  {ui.muted(names.setup(info, quant=False))}",
                       ui.muted(right or str(info.get("started") or "")[:16].replace("T", " "))))

    def _print(self, path: Path, info: dict, verbose: bool) -> None:
        bench = info.get("kind") == "bench"
        if path not in self.followed:
            self.heading(info)
            logs = [] if bench else sorted((path / "logs").glob("iter-*.jsonl"), key=watch.session_number)
            if logs:
                watch.history(logs, path, "<repo>", False, verbose, None)
            for r in info.get("results") or []:
                what = f"{ui.tokens(r.get('prompt_tokens') or r.get('target_tokens'))} prompt"
                ui.say(f"    {what} {ui.DOT} " + (ui.error_text(ui.shorten(str(r["error"]), 60)) if r.get("error") else
                       f"{r.get('prefill_tps') or 0:.0f} prefill {ui.DOT} {r.get('decode_tps') or 0:.1f} decode t/s"))
        if bench:
            return
        took = ui.muted(f"  {ui.duration(seconds(info))}") if seconds(info) else ""
        ui.say("")
        ui.say(f"  {ui.bold(info.get('problem', '?'))}  {result_text(info)}{took}")


def of_run(run: dict) -> Replay | None:
    """The pass that a run going on now (runners.py) belongs to, if any."""
    if run.get("pass"):                 # a benchmark names it: it has no run folder
        return of_folder(Path(run["pass"]))
    rdir = Path(run["project"]).parent
    try:
        info = read_info(rdir)
    except (OSError, ValueError):
        return None
    runs = rdir.parent.parent if rdir.parent.name == LEGACY_DIR else rdir.parent
    return Replay(runs.parent, info["suite"], info["suite_run"]) if info.get("suite") and info.get("suite_run") else None


def of_folder(folder: Path) -> Replay | None:
    """The pass whose folder (or .json record) this is: evals/passes/<suite>/<pass>."""
    record = folder if folder.suffix == ".json" else folder.with_name(folder.name + ".json")
    try:
        found = json.loads(record.read_text())
        suite, pass_ = found["suite"], found["id"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    passes = record.parent.parent
    passes = passes.parent if passes.name == LEGACY_DIR else passes
    return Replay(passes.parent, suite, pass_) if passes.name == "passes" else None
