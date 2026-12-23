#!/usr/bin/env python3
"""Print an example of the end of a `bonsai task` run for the README: the sessions table, the trends
and the "plan complete" summary of a recorded run (recorded.py)."""
import atexit
import os
import shutil
import tempfile
import time
from pathlib import Path

from recorded import RECORDS, RUN, WINDOW

HOME = Path(tempfile.mkdtemp(prefix="bonsai-example-"))
atexit.register(shutil.rmtree, HOME, True)
os.environ["HOME"] = str(HOME)            # paths print as ~/code/parson

from bonsai import task  # noqa: E402
from bonsai.plan import Plan  # noqa: E402


def main() -> None:
    plan = Plan(HOME / "code" / "parson")
    shutil.copytree(RUN / "plan", plan.dir)
    plan.logs.mkdir()
    shutil.copy(RUN / "logs/iterations.jsonl", plan.logs)
    seconds = sum(record["seconds"] for record in RECORDS)
    task._final(plan, time.monotonic() - seconds, len(RECORDS), 0, "plan complete", WINDOW)


if __name__ == "__main__":
    main()
