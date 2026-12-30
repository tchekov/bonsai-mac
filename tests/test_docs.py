import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENDOCS = ROOT / "tools" / "gendocs.py"


class DocsTests(unittest.TestCase):
    """What the Pages workflow publishes: the docs, the write-up and, from the results in evals/, the figures."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "html"
        cls.res = subprocess.run([sys.executable, str(GENDOCS), "--figures", "--out", str(cls.out)],
                                 capture_output=True, text=True, cwd=ROOT)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_docs_build(self):
        """Fails on a [[reference]] or a link to something that no longer exists."""
        self.assertEqual(self.res.returncode, 0, self.res.stdout + self.res.stderr)
        self.assertIn('<figure class="fig" id="scoreboard">', (self.out / "figures" / "index.html").read_text())

    def test_other_files_are_not_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "notes.txt").write_text("mine")
            res = subprocess.run([sys.executable, str(GENDOCS), "--out", tmp], capture_output=True, text=True)
            self.assertIn("other files", res.stderr)
            self.assertTrue((Path(tmp) / "notes.txt").exists())

    def test_search_index_covers_pages_and_code(self):
        text = (self.out / "search-index.js").read_text()
        index = json.loads(text[text.index("=") + 1:].strip().rstrip(";"))
        urls = {e[2] for e in index}
        self.assertIn("api-task.html#run_task", urls)                  # functions
        self.assertIn("api-models.html#PRISMML_SHA256", urls)            # constants
        self.assertIn("api-evals.run.html#run", urls)                  # modules in the evals package
        self.assertIn("security.html#guards", urls)                    # learning-page sections
        self.assertFalse([e for e in index if len(e) != 5 or not e[0] or "<code>" in e[3]])      # plain text
        js = (self.out / "search.js").read_text()
        self.assertIn('t.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&")', js)   # regex escaping survived

    def test_blog_built_from_post_md(self):
        """The write-up is built from docs/blog/post.md, with every figure it places."""
        page = (self.out / "blog" / "index.html").read_text()
        post = (ROOT / "docs" / "blog" / "post.md").read_text()
        figures = [ln for ln in post.splitlines() if ln.startswith("[Figure ")]
        self.assertTrue(figures)
        self.assertEqual(page.count("<figure "), len(figures))
        for src in re.findall(r'url\("(fonts/[^"]+)"\)', page):
            self.assertTrue((self.out / "blog" / src).is_file(), src)


    @unittest.skipUnless(any((ROOT / "evals" / "runs" / "legacy").glob("*/logs/iter-01.jsonl")), "a clone without the runs' logs")
    def test_the_posts_figures_are_up_to_date(self):
        """The copies in docs/blog/figures are what figures.py draws now. If this fails after a change to
        tools/figures/, `python3 tools/blog.py --figures` draws them again and says what changed."""
        sys.path.insert(0, str(ROOT / "tools"))
        import blog
        drawn = blog.drawn_now()
        for name, text in drawn.items():
            self.assertTrue(text == (ROOT / "docs" / "blog" / "figures" / f"{name}.html").read_text(),
                            f"{name} is outdated: python3 tools/blog.py --figures")
        self.assertEqual({p.stem for p in (ROOT / "docs" / "blog" / "figures").glob("*.html")}, set(drawn))


class BlogMarkdownTests(unittest.TestCase):
    """tools/blog.py reads the part of Markdown the post uses, without dependencies."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "tools"))
        import blog
        cls.blog = blog

    def test_inline(self):
        self.assertEqual(self.blog.inline('Qwen4\'s "fast" profile & `a<b` **wins**, *mostly*'),
                         "Qwen4’s “fast” profile &amp; <code>a&lt;b</code> <strong>wins</strong>, <em>mostly</em>")
        self.assertEqual(self.blog.inline("[the repo](https://example.org/a_b's)"),
                         '<a href="https://example.org/a_b&#x27;s">the repo</a>')

    def test_new_numbers_are_told_from_a_new_look(self):
        old = '<h3>A</h3><b class="dot" style="left:5%" data-tip="[1]"></b><b style="color:red">8 h</b>'
        self.assertEqual(self.blog.numbers(old), self.blog.numbers(old.replace("5%", "6%").replace("red", "blue").replace("A", "B")))
        self.assertNotEqual(self.blog.numbers(old), self.blog.numbers(old.replace("8 h", "9 h")))

    def test_blocks(self):
        out = self.blog.markdown("## What it's for\n\nOne\nparagraph.\n\n- a\n- b\n  more\n\n[Figure score-board: x]",
                                 lambda name: f"<figure {name}>")
        self.assertEqual(out, '<h2 id="what-it-s-for">What it’s for</h2>\n<p>One paragraph.</p>\n'
                              "<ul>\n<li>a</li>\n<li>b more</li>\n</ul>\n<figure score-board>")


if __name__ == "__main__":
    unittest.main()
