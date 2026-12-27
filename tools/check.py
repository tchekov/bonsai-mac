#!/usr/bin/env python3
"""Run every check that a commit has to pass (stdlib only).

    python3 tools/check.py

It runs all of them even if one fails, and names the ones that did. The tests build the docs
too, so a dead [[reference]] in docs/src fails here.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    ("ruff", ["ruff", "check", "--select", "F,E9,PLE", "--target-version", "py39", "src", "tests", "tools"]),
    ("the tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests"]),
]


def failures(checks: list[tuple[str, list[str]]]) -> list[str]:
    """Run each check and return the names of those that failed or whose program is missing."""
    failed = []
    for name, command in checks:
        print(f"== {name}", flush=True)
        if not shutil.which(command[0]):
            print(f"{command[0]} isn't installed: brew install {command[0]}")
            failed.append(name)
        elif subprocess.run(command, cwd=ROOT).returncode != 0:
            failed.append(name)
    return failed


if __name__ == "__main__":
    failed = failures(CHECKS)
    print(f"\nFailed: {', '.join(failed)}" if failed else "\nAll checks passed.")
    sys.exit(1 if failed else 0)
