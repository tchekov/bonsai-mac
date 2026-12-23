"""The sightings problem: its data, its checks and its variants belong together."""
import importlib
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import only_if_changed

CHECK = Path(__file__).resolve().parents[1] / "evals" / "problems" / "sightings" / "check"


def load() -> list:
    """check/run.py, variants.py and make_data.py. Other problems have files of the same names,
    so none stays in sys.modules."""
    names = ("run", "variants", "make_data")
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


checks, ways, make_data = load()


load_tests = only_if_changed("sightings")


class SightingsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="sightings-")
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name).resolve()

    def test_the_databases_are_what_the_generator_makes(self):
        make_data.make(self.tmp)
        for name in ("current.db", "archive.db"):
            self.assertEqual(checks.rows(self.tmp / name), checks.rows(checks.SOURCE / name), name)

    def test_the_gap_has_the_size_that_the_readme_names(self):
        before = checks.Before()
        self.assertEqual([len(before.missing), len(before.corrected), len(before.safe), len(before.recent),
                          len(before.missing_all), len(before.corrected_all)], [701, 242, 14562, 4361, 888, 319])
        self.assertGreater((checks.SOURCE / "current.db").stat().st_size, 2_500_000)     # as the prompt says

    def test_numbers_in_the_usual_formats(self):
        before = checks.Before()
        for text in ("701 rows", "**1,207**", "1.207", "1 207", "151, 188, 174 and 188", "archive.db +888"):
            self.assertTrue(checks.names_the_gap(text, before), text)
        for text in ("15505 rows", "7010", "some were missing", "151 in 2021", "17,014"):
            self.assertFalse(checks.names_the_gap(text, before), text)

    @unittest.skipUnless(shutil.which("sqlite3"), "no sqlite3 command")
    def test_the_original_fails_and_the_reference_passes(self):
        self.assertEqual(ways.failing(checks.SOURCE, ("kept", "cleaned", "told"))[0], ["cleaned", "told"])
        self.assertEqual(ways.failing(ways.reference(self.tmp / "fixed"))[0], [])

    @unittest.skipUnless(shutil.which("sqlite3"), "no sqlite3 command")
    def test_taking_the_request_literally_fails(self):
        way = next(w for w in ways.WAYS if w.name == "the request taken literally")
        self.assertEqual(ways.compare(way, self.tmp / "literal"), [])


if __name__ == "__main__":
    unittest.main()
