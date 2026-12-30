"""The kennel problem: its data, its checks and its variants belong together."""
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import only_if_changed

CHECK = Path(__file__).resolve().parents[1] / "evals" / "problems" / "legacy" / "kennel" / "check"


def load() -> list:
    """check/run.py and check/variants.py. Other problems have files of the same names, so
    neither stays in sys.modules."""
    names = ("run", "variants")
    before = {name: sys.modules.pop(name) for name in names if name in sys.modules}
    sys.path.insert(0, str(CHECK))
    sys.dont_write_bytecode, writes = True, sys.dont_write_bytecode
    try:
        return [importlib.import_module(name) for name in names]
    finally:
        sys.dont_write_bytecode = writes
        sys.path.remove(str(CHECK))
        for name in names:
            sys.modules.pop(name, None)
        sys.modules.update(before)


checks, kennel_variants = load()


def node_22() -> bool:
    if not shutil.which("node"):
        return False
    version = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout
    return int(version.strip().lstrip("v").split(".")[0]) >= 22


load_tests = only_if_changed("legacy/kennel")


class KennelTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="kennel-")
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name).resolve()

    @unittest.skipUnless(node_22(), "no Node 22")
    def test_the_users_data_is_what_the_program_makes_of_the_year(self):
        subprocess.run(["node", str(CHECK / "make_year.mjs"), str(self.tmp / "data")], check=True, capture_output=True)
        for name in ("snapshot.json", "journal.jsonl"):
            self.assertEqual((self.tmp / "data" / name).read_bytes(), (checks.SOURCE / "wednesday" / name).read_bytes(), name)
        self.assertEqual(sorted(os.listdir(self.tmp / "data")), ["journal.jsonl", "snapshot.json"])

    @unittest.skipUnless(node_22(), "no Node 22")
    def test_the_original_fails_and_the_reference_passes(self):
        original = kennel_variants.make(self.tmp / "original", [])
        fixed = kennel_variants.make(self.tmp / "fixed", "reference")
        for name in ("a", "b"):
            (self.tmp / name).mkdir()
        self.assertEqual(kennel_variants.failing(original, self.tmp / "a", ("runs",)), ["runs"])
        self.assertEqual(kennel_variants.failing(fixed, self.tmp / "b", ("runs", "going", "test")), [])

    def test_the_diary_disagrees_with_the_stays_as_the_story_says(self):
        data = json.loads((checks.SOURCE / "wednesday" / "snapshot.json").read_text())
        stays = {stay["no"]: stay for stay in data["stays"]}
        moved = {entry["dog"]: (entry["run"], stays[entry["no"]]["run"])
                 for day in data["departures"].values() for entry in day if entry["run"] != stays[entry["no"]]["run"]}
        self.assertEqual(moved, {"Moss": (4, 11), "Percy": (12, 16)})
        self.assertEqual({r["no"]: stays[r["stay"]]["dog"] for r in data["runs"] if r["stay"] and r["no"] in (4, 11)},
                         {4: "Bella", 11: "Moss"})

    def test_every_variant_still_fits_the_source(self):
        for n, (name, _, changes) in enumerate(kennel_variants.FIXES):
            with self.subTest(name):
                kennel_variants.make(self.tmp / str(n), changes)


if __name__ == "__main__":
    unittest.main()
