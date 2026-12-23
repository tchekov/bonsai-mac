"""The uplink problem: its stored day files, its rules, and that its files belong together."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import only_if_changed

PROBLEM = Path(__file__).resolve().parents[1] / "evals" / "problems" / "uplink"
CHECK, SOURCE = PROBLEM / "check", PROBLEM / "source"
NAMES = ("run", "variants")         # other problems have modules of these names too
_others = {name: sys.modules.pop(name) for name in NAMES if name in sys.modules}
_path, _before = list(sys.path), sys.dont_write_bytecode
sys.path.insert(0, str(CHECK))
sys.dont_write_bytecode = True
try:
    import make_days
    import run as checks
    import variants
finally:
    sys.dont_write_bytecode = _before
    sys.path[:] = _path
    for _name in NAMES:
        sys.modules.pop(_name, None)
    sys.modules.update(_others)
measure = checks.measure

READING = "00:03:17;S07;412;1834;1;0058213;2c;+11.4;3.982"


def day(*readings: str) -> bytes:
    return "".join(line + "\n" for line in ("GWLOG;G12;2031-04-07", *readings)).encode()


load_tests = only_if_changed("uplink")


class UplinkTests(unittest.TestCase):
    def test_the_stored_files_are_the_generators_and_valid(self):
        for folder, files in ((SOURCE / "samples", make_days.samples()), (CHECK / "size", make_days.size_files()),
                              (CHECK / "rules", make_days.rule_files())):
            self.assertEqual({p.name for p in checks.day_files(folder)}, set(files))
            for name, text in files.items():
                self.assertEqual((folder / name).read_bytes(), text.encode(), name)
                self.assertIsNone(measure.invalid(measure.split(text.encode())), name)

    def test_the_agent_can_reread_the_prompt(self):
        self.assertEqual((SOURCE / "TASK.md").read_bytes(), (PROBLEM / "PROMPT.md").read_bytes())

    def test_the_prompt_and_the_tool_name_the_same_levels(self):
        row = next(line for line in (PROBLEM / "PROMPT.md").read_text().splitlines() if "at most |" in line)
        self.assertEqual(tuple(float(x) for x in row.split("|")[2:-1]), measure.LEVELS)

    def test_the_check_value_of_the_prompts_example(self):
        self.assertEqual(make_days.check_value("00:03:17;S07;412;1834;1;0058213"), "2c")

    def test_the_level_is_decided_in_whole_numbers(self):
        self.assertEqual([measure.level(size, 100) for size in (105, 106, 1200, 1201)], [8, 7, 1, 0])

    def test_every_rule_about_the_unpacked_file(self):
        want = day(READING, READING)
        self.assertEqual(measure.broken_rule(want, want), "")
        self.assertEqual(measure.broken_rule(want, want.replace(b"+11.4", b"+11.7").replace(b"3.982", b"3.962")), "")
        for old, new, rule in ((b"+11.4", b"+11.8", "rule 4, line 2: temp"), (b"3.982", b"4.003", "rule 4, line 2: volt"),
                               (b";2c;", b";2d;", "rule 3, line 2: field 7"), (b"G12", b"G13", "rule 2, line 1"),
                               (b"+11.4", b"11.40", "rule 2, line 2"), (b"+11.4", b"-00.0", "rule 2, line 2")):
            self.assertIn(rule, measure.broken_rule(want, want.replace(old, new)))
        self.assertIn("1 readings instead of 2", measure.broken_rule(want, day(READING)))
        self.assertIn("rule 2", measure.broken_rule(want, want[:-1]))
        self.assertIn("rule 2", measure.broken_rule(want, b""))

    def test_what_a_crash_says_is_the_same_every_time(self):
        said = "codec(4711,0x1f2e3d) malloc: *** error for object 0x600001: not allocated\n/tmp/a/T/codec-8bbc06.o: x"
        self.assertEqual(checks.steady(said, Path("/tmp/a")), "codec(…,0x…) malloc: *** error for object 0x…: not allocated\ncodec.o: x")

    def test_no_codec_is_copied_while_another_runs(self):
        events = []

        class Recorder(checks.Computer):
            def __init__(self, *args):
                events.append("copied")
                super().__init__(*args)

            def call(self, what):
                events.append(what)
                return "", self.source.read_bytes()

        with tempfile.TemporaryDirectory(prefix="uplink-") as name, mock.patch.object(checks, "Computer", Recorder):
            tmp = Path(name).resolve()
            variants.reference(tmp / "built")
            rows = checks.measured(tmp, tmp / "built", checks.day_files(SOURCE / "samples"))
        self.assertEqual([row[4] for row in rows], [""] * 6)
        self.assertEqual(events, ["copied"] * 12 + ["pack"] * 12 + ["copied"] * 6 + ["unpack"] * 6)

    def test_every_mistake_still_fits_the_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = variants.reference(Path(tmp) / "repo").read_text()
        for variant in variants.VARIANTS:
            self.assertEqual(variants.with_mistake(text, variant) == text, variant[0] == "nothing wrong")

    @unittest.skipUnless(shutil.which("clang") and shutil.which("make") and shutil.which("nm"), "no clang, make or nm")
    def test_the_check_scores_the_reference_and_a_crash(self):
        with tempfile.TemporaryDirectory(prefix="uplink-") as name:
            tmp = Path(name).resolve()
            for n, (mistake, want) in enumerate((("nothing wrong", "level 8 of 8: 0.923 "),
                                                 ("crashes without readings", "level 7 of 8: 0.923 "))):
                source = variants.reference(tmp / f"repo{n}")
                variant = next(v for v in variants.VARIANTS if v[0] == mistake)
                source.write_text(variants.with_mistake(source.read_text(), variant))
                (tmp / f"run{n}").mkdir()
                self.assertIn(want, variants.level_output(tmp / f"repo{n}", tmp / f"run{n}").splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
