import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check  # noqa: E402  (tools/check.py)


class CheckTests(unittest.TestCase):
    def test_a_failure_is_named_and_the_rest_still_runs(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            failed = check.failures([
                ("bad", [sys.executable, "-c", "raise SystemExit(3)"]),
                ("missing", ["no-such-program-anywhere"]),
                ("good", [sys.executable, "-c", "pass"]),
            ])
        self.assertEqual(failed, ["bad", "missing"])
        self.assertIn("== good", out.getvalue())
