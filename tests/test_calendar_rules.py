"""The calendar-rules problem: its stored results, its prompt, and that its files belong together."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import only_if_changed

PROBLEM = Path(__file__).resolve().parents[1] / "evals" / "problems" / "calendar-rules"
CHECK, SOURCE = PROBLEM / "check", PROBLEM / "source"
NAMES = ("run", "variants", "make_cases")       # other problems have modules of these names too
_others = {name: sys.modules.pop(name) for name in NAMES if name in sys.modules}
_path, _before = list(sys.path), sys.dont_write_bytecode
sys.path.insert(0, str(CHECK))
sys.dont_write_bytecode = True
try:
    import by_hand
    import make_cases
    import model
    import run as checks
    import variants
finally:
    sys.dont_write_bytecode = _before
    sys.path[:] = _path
    for _name in NAMES:
        sys.modules.pop(_name, None)
    sys.modules.update(_others)


load_tests = only_if_changed("calendar-rules")


class CalendarRulesTests(unittest.TestCase):
    def test_the_stored_cases_are_the_generators(self):
        for feature in checks.FEATURES:
            made = [make_cases.fill_in(c) for c in by_hand.CASES[feature]] + make_cases.random_cases(feature, range(by_hand.RANDOM[feature]))
            self.assertEqual(checks.load_cases(feature), made, feature)

    def test_every_milestone_counts_without_the_earlier_features(self):
        for feature in checks.FEATURES:
            alone = [c for c in checks.load_cases(feature) if not c.get("needs")]
            self.assertGreaterEqual(len(alone), 20, feature)

    def test_the_prompts_examples_are_right(self):
        prompt = (PROBLEM / "PROMPT.md").read_text(encoding="utf-8")
        examples = re.findall(r"\$ calcurse -D (\S+) (.*)\n((?:\d{4}-.*\n)+)", prompt)
        self.assertEqual(len(examples), 2)
        for folder, args, output in examples:
            files = {name: (SOURCE / folder / name).read_text(encoding="utf-8") for name in ("apts", "todo")}
            self.assertEqual(model.run(files, args.split())[:2], (0, output))
        self.assertIn((SOURCE / "example" / "apts").read_text(encoding="utf-8"), prompt)

    def test_the_probes_expect_what_the_model_says(self):
        for feature, (apts, args, want) in checks.PROBES.items():
            self.assertEqual(model.run({"apts": checks.text(apts), "todo": ""}, args)[:2], (0, checks.text(want)), feature)

    def test_exports_are_compared_by_content(self):
        a = "BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:1\nSUMMARY:a\nEND:VEVENT\nBEGIN:VEVENT\nUID:2\nEND:VEVENT\nEND:VCALENDAR\n"
        b = "BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:2\nEND:VEVENT\nBEGIN:VEVENT\nSUMMARY:a\nUID:1\nEND:VEVENT\nEND:VCALENDAR\n"
        self.assertEqual(checks.ical(a), checks.ical(b))
        self.assertNotEqual(checks.ical(a), checks.ical(b.replace("UID:2", "UID:1")))

    def test_every_mistake_still_fits_the_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = variants.solution((CHECK / "reference.patch").read_text(encoding="utf-8"), Path(tmp).resolve() / "right") / "src"
            for variant in variants.VARIANTS:
                self.assertIn(variant[0], checks.FEATURES)
                text = (src / variant[2]).read_text(encoding="utf-8")
                self.assertNotEqual(variants.with_mistake(text, variant), text, variant[1])


if __name__ == "__main__":
    unittest.main()
