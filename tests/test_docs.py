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
    """docs/html is built from docs/src and the code (`python3 tools/gendocs.py`), not kept in git."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "html"
        cls.res = subprocess.run([sys.executable, str(GENDOCS), "--out", str(cls.out)],
                                 capture_output=True, text=True, cwd=ROOT)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_docs_build(self):
        """Fails on a [[reference]] to something that no longer exists or a link to a missing page."""
        self.assertEqual(self.res.returncode, 0, self.res.stdout + self.res.stderr)

    def test_search_index_covers_pages_and_code(self):
        text = (self.out / "search-index.js").read_text()
        index = json.loads(text[text.index("=") + 1:].strip().rstrip(";"))
        urls = {e[2] for e in index}
        self.assertIn("api-task.html#run_task", urls)                  # functions
        self.assertIn("api-config.html#MODEL_SHA256", urls)            # constants
        self.assertIn("api-evals.run.html#run", urls)                  # modules in the evals package
        self.assertIn("security.html#guards", urls)                    # learning-page sections
        leftovers = [e[2] for e in index if len(e) != 5 or not e[0]
                     or any(tag in e[3] for tag in ('class="', "<div", "<span", "<code>"))]
        self.assertEqual(leftovers, [])                                  # plain text, no HTML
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

    def test_blocks(self):
        out = self.blog.markdown("## What it's for\n\nOne\nparagraph.\n\n- a\n- b\n  more\n\n[Figure score-board: x]",
                                 lambda name: f"<figure {name}>")
        self.assertEqual(out, '<h2 id="what-it-s-for">What it’s for</h2>\n<p>One paragraph.</p>\n'
                              "<ul>\n<li>a</li>\n<li>b more</li>\n</ul>\n<figure score-board>")

    def test_header(self):
        about = self.blog.header("# T\n<!-- published: 2026-12-20 | models: bonsai, qwen-35b -->\n")
        self.assertEqual(about, {"published": "2026-12-20", "models": "bonsai, qwen-35b"})


if __name__ == "__main__":
    unittest.main()
