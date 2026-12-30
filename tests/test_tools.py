"""tools/termshot.py: colored terminal output → SVG screenshot."""
import importlib.util
from pathlib import Path

from helpers import IsolatedTest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TermshotTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.ts = load("termshot")

    def test_parse_colours_and_bold(self):
        runs = self.ts.parse_line("a\x1b[38;5;114;1mOK\x1b[0m b\x1b[K")
        self.assertEqual(runs, [("a", None, False), ("OK", "#87d787", True), (" b", None, False)])

    def test_static_svg_draws_blocks_as_rects(self):
        svg = self.ts.static_svg(["\x1b[38;5;114m▄█▀\x1b[0m x < y", ""], "title", 40)
        self.assertEqual(svg.count("<rect x="), 3)       # three block cells, plus the background rect
        self.assertIn("x &lt; y", svg)
        self.assertIn(">title</text>", svg)

    def test_animation_types_the_command_then_shows_lines(self):
        svg = self.ts.animated_svg(["one", "two", ""], "", 40, typed="bonsai", delay=0.5, hold=2)
        self.assertIn("@keyframes typing", svg)
        self.assertIn("steps(6,end)", svg)                      # one step per character
        self.assertEqual(svg.count('class="l"'), 2)             # the output lines fade in
        self.assertIn("prefers-reduced-motion:reduce", svg)     # then, and in print, the finished picture
        self.assertIn("animation-duration:4.02s", svg)          # 0.42 typing + 0.6 + 2 × 0.5 + 2 hold

    def test_pictures_of_a_run(self):
        """A recorded run replayed by bonsai's own code still has every session and the end."""
        import subprocess
        import sys
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "example_run.py"), str(self.tmp)],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        run = (self.tmp / "run.svg").read_text()
        for text in ("#06", "T5 done", "… 16 more lines", "plan complete", "prefers-reduced-motion:reduce"):
            self.assertIn(text, run)
        self.assertGreater(run.count('<use href="#r'), 100)         # text that is still being written
        self.assertIn("T2 done", (self.tmp / "session.svg").read_text())
        self.assertIn("3 of 6 tasks done", (self.tmp / "view.svg").read_text())

    def test_command_capture(self):
        out = self.tmp / "o.svg"
        self.ts.main([str(out), "--", "printf", "\\033[38;5;167mred\\033[0m\\n"])
        self.assertIn('fill="#d75f5f">red</text>', out.read_text())
