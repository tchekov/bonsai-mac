"""The waterbook problem: its stored results, and that its files belong together."""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from helpers import only_if_changed

CHECK = Path(__file__).resolve().parents[1] / "evals" / "problems" / "waterbook" / "check"
sys.path.insert(0, str(CHECK))
sys.dont_write_bytecode, _before = True, sys.dont_write_bytecode
try:
    import make_cases
    import run as checks
    import variants
finally:
    sys.dont_write_bytecode = _before
    sys.path.remove(str(CHECK))


load_tests = only_if_changed("waterbook")


class WaterbookTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("sqlite3"), "no sqlite3")
    def test_the_original_prints_the_stored_results_on_this_machines_sqlite(self):
        res = subprocess.run([sys.executable, "-B", str(CHECK / "run.py"), "original"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("84 passed, 0 failed", res.stdout)

    def test_every_directory_keeps_the_prompts_rules(self):
        for report in checks.REPORTS:
            for case in checks.load_cases(report):
                self.assertEqual(make_cases.keeps_the_rules(case["files"]), "", f"{report}: {case['name']}")
        self.assertIn("plot_no", make_cases.keeps_the_rules({"plots": ["\tx\t1\t"]}))

    def test_the_samples_are_the_generators(self):
        for name, files in make_cases.samples().items():
            for part, header in checks.HEADERS.items():
                want = "".join(line + "\n" for line in [header, *files.get(part, [])])
                path = CHECK.parent / "source" / "samples" / name / f"{part}.tsv"
                self.assertEqual(path.read_bytes().decode(), want, path)

    def test_every_mistake_still_fits_the_reference(self):
        for variant in variants.VARIANTS:
            self.assertIn(variant[0], checks.REPORTS)
            self.assertNotEqual(variants.with_mistake(variant), (CHECK / "reference.patch").read_text())


if __name__ == "__main__":
    unittest.main()
