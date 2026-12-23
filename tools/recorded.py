"""The recorded run the example pictures show: Bonsai on the `fast` profile adding JSON Pointer to
parson.c, in six sessions, on an M1 Pro with 16 GB. bonsai's own code renders it, so the pictures
have the real numbers in today's format."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "evals/runs/legacy/2026-12-21-0153-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast"
RECORDS = [json.loads(line) for line in (RUN / "logs/iterations.jsonl").read_text().splitlines()]
WINDOW = json.loads((RUN / "run.json").read_text())["context"]

os.environ.setdefault("FORCE_COLOR", "1")
sys.path.insert(0, str(ROOT / "src"))
