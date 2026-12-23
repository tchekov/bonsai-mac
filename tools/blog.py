#!/usr/bin/env python3
"""Build the write-up, docs/blog/post.md, into one static page (stdlib only).

    python3 tools/blog.py              # build/blog/index.html, to read before pushing
    python3 tools/blog.py --figures    # first draw the post's figures again from evals/

The Pages build (tools/gendocs.py) calls build() to publish the page at /blog/, so a
change to post.md goes live with the next push to main. docs/blog/ holds the post and its
own copies of the figures it shows, figures/NAME.html, drawn by tools/figures/figures.py:
new eval runs and new models change the post only when someone runs this with --figures.

post.md starts with `# Title` and a comment with the dates and the figures' models:
`<!-- published: 2026-12-20 | updated: 2026-12-21 | models: bonsai, qwen-35b -->`
(updated is optional, and so is `round: v2` for another round of evals than figures.py's
default). A line `[Figure scoreboard: anything]` places the figure of that name. The rest is
a small part of Markdown: ## headings, paragraphs, `- ` lists, **bold**, *italics*, `code`
and [links](url). Straight quotes become curly ones.
"""
from __future__ import annotations

import argparse
import datetime
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))
import draw  # noqa: E402
import figures  # noqa: E402

SRC = ROOT / "docs" / "blog"
REPO = "https://github.com/tchekov/bonsai-mac"
FIGURE_LINE = re.compile(r"^\[Figure ([a-z-]+): ([^\]]+)\]$")


# -- Markdown, the part the post uses -------------------------------------------------
def smart(text: str) -> str:
    """Curly quotes and apostrophes, on text without tags."""
    text = re.sub(r'(^|[\s(\[—–-])"', "\\1“", text)
    text = text.replace('"', "”")
    text = re.sub(r"(^|[\s(\[—–-])'", "\\1‘", text)
    return text.replace("'", "’")


def inline(text: str) -> str:
    """Escape, then code spans, links, bold and italics; quotes curl outside code and URLs."""
    keep: list[str] = []

    def hold(s: str) -> str:
        keep.append(s)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{html.escape(m.group(1), quote=False)}</code>"), text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                  lambda m: hold(f'<a href="{html.escape(m.group(2))}">') + m.group(1) + hold("</a>"), text)
    text = smart(html.escape(text, quote=False))
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<.*?>", "", text).lower()).strip("-")


def markdown(md: str, figure) -> str:
    """Blocks are separated by blank lines; figure(name) gives a figure's HTML."""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.strip().splitlines()
        first = lines[0]
        if FIGURE_LINE.match(first) and len(lines) == 1:
            out.append(figure(FIGURE_LINE.match(first).group(1)))
        elif first.startswith("## "):
            text = inline(" ".join(lines)[3:].strip())
            out.append(f'<h2 id="{slug(text)}">{text}</h2>')
        elif all(re.match(r"[-*] ", ln) or ln.startswith("  ") for ln in lines):
            items, cur = [], []
            for ln in lines:
                if re.match(r"[-*] ", ln) and cur:
                    items.append(cur)
                    cur = []
                cur.append(re.sub(r"^[-*] ", "", ln).strip())
            items.append(cur)
            out.append("<ul>\n" + "\n".join(f"<li>{inline(' '.join(i))}</li>" for i in items) + "\n</ul>")
        else:
            out.append(f"<p>{inline(' '.join(ln.strip() for ln in lines))}</p>")
    return "\n".join(out)


# -- the page --------------------------------------------------------------------------
def figure_names(md: str) -> list[str]:
    return [m.group(1) for m in map(FIGURE_LINE.match, md.splitlines()) if m]


def figure_html(src: Path, name: str) -> str:
    path = src / "figures" / f"{name}.html"
    if not path.is_file():
        raise SystemExit(f"{path} is missing: python3 tools/blog.py --figures draws it")
    return path.read_text().strip()


def header(md: str) -> dict[str, str]:
    """The fields of the comment under the title."""
    m = re.search(r"<!--\s*(published:.*?)\s*-->", md)
    if not m:
        raise SystemExit("post.md: no <!-- published: YYYY-MM-DD --> line")
    return {k.strip(): v.strip() for k, v in (part.split(":", 1) for part in m.group(1).split("|"))}


def human(day: datetime.date) -> str:
    return f"{day.day} {day:%B %Y}"


def render(src: Path) -> str:
    md = (src / "post.md").read_text()
    m = re.match(r"# (.+)\n", md)
    if not m:
        raise SystemExit(f"{src}/post.md: the first line must be '# Title'")
    title = m.group(1).strip()
    md = md[m.end():]
    about = header(md)
    published = datetime.date.fromisoformat(about["published"])
    updated = datetime.date.fromisoformat(about["updated"]) if about.get("updated") else None
    md = re.sub(r"<!--.*?-->", "", md, count=1)

    body = markdown(md, lambda name: figure_html(src, name))
    i = body.find('<h2 id="appendix')        # the appendix gets its own, quieter styling
    if i >= 0:
        body = body[:i] + '<section class="appendix">' + body[i:] + "</section>"
    lede = html.unescape(re.sub(r"<.*?>", "", body.split("</p>")[0])).strip()
    desc = html.escape(lede[:200].rsplit(" ", 1)[0] + "…", quote=True)
    pub = f'<time datetime="{published}">{human(published)}</time>'
    upd = f'<time datetime="{updated}">{human(updated)}</time>' if updated else ""
    byline = pub + (f" · updated {upd}" if upd else "")
    footer = f"Published {pub}" + (f", updated {upd}" if upd else "")
    modified = f'\n<meta property="article:modified_time" content="{updated}">' if updated else ""
    return (PAGE.replace("{title}", html.escape(title)).replace("{title_attr}", html.escape(title, quote=True))
            .replace("{desc}", desc).replace("{published}", str(published)).replace("{modified}", modified)
            .replace("{byline}", byline).replace("{footer}", footer).replace("{repo}", REPO)
            .replace("{figure_css}", draw.css("fonts")).replace("{figure_js}", draw.JS).replace("{body}", body))


def build(out: Path, src: Path = SRC) -> int:
    """Write out/index.html and out/fonts/; returns the number of figures in the post."""
    page = render(src)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(figures.FONTS, out / "fonts", dirs_exist_ok=True)
    (out / "index.html").write_text(page)
    return len(figure_names((src / "post.md").read_text()))


def draw_figures(src: Path = SRC) -> list[str]:
    """Draw the figures the post shows, for its models, in place of the ones in docs/blog."""
    md = (src / "post.md").read_text()
    about, names = header(md), figure_names(md)
    unknown = [n for n in names if n not in figures.FIGURES]
    if unknown:
        raise SystemExit(f"post.md: no figure {', '.join(unknown)}; there are {', '.join(figures.FIGURES)}")
    models = figures.pick_models(about.get("models", ",".join(figures.MODELS)))
    data = figures.Data(figures.Tables(), models, about.get("round", figures.ROUND))
    drawn = {name: figures.FIGURES[name](data) for name in names}
    empty = [name for name, text in drawn.items() if not text]
    if empty:
        raise SystemExit(f"nothing to show in {', '.join(empty)} for {', '.join(models)}")
    (src / "figures").mkdir(exist_ok=True)
    for old in (src / "figures").glob("*.html"):
        old.unlink()
    for name, text in drawn.items():
        (src / "figures" / f"{name}.html").write_text(text)
    return names


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="bonsai-mac">
<meta property="og:type" content="article">
<meta property="og:title" content="{title_attr}">
<meta property="og:description" content="{desc}">
<meta property="article:published_time" content="{published}">{modified}
<meta name="theme-color" content="#1e1e2e">
<style>{figure_css}
/* Catppuccin Mocha, like the figures and the docs: base page, mantle cards, surface0 lines, blue accent. */
:root { color-scheme: dark; --bg:#1e1e2e; --fg:#cdd6f4; --muted:#a6adc8; --faint:#7f849c; --line:#313244;
        --card:#181825; --code:#313244; --link:#89b4fa; }
* { box-sizing: border-box; }
html { font-size: 18px; -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--fg); line-height: 1.7;
       font-family: Inter, system-ui, -apple-system, "Segoe UI", sans-serif; font-feature-settings: "cv11", "ss01"; }
::selection { background: rgba(137,180,250,.3); }
a { color: var(--link); text-decoration: none; }
a:hover { text-decoration: underline; }
article { max-width: 42rem; margin: 0 auto; padding: 3.5rem 1.25rem 5rem; }
.kicker { font-size: .8rem; letter-spacing: .02em; color: var(--faint); margin: 0 0 1.2rem; }
.kicker a { color: var(--faint); }
h1 { font-size: 2.1rem; font-weight: 650; line-height: 1.18; letter-spacing: -.015em; margin: 0 0 .8rem; }
.byline { color: var(--muted); font-size: .9rem; margin: 0 0 2.4rem; }
h2 { font-size: 1.3rem; font-weight: 600; line-height: 1.3; margin: 2.8rem 0 .6rem; }
p, ul { margin: 0 0 1.1rem; }
li { margin: 0 0 .3rem; }
code { font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: .86em;
       background: var(--code); padding: .1em .35em; border-radius: 4px; }
strong { font-weight: 600; }
/* A figure is wider than the text where the window has room */
article .fig { --fw: min(860px, 100vw - 2.5rem, 100% + 8rem); width: var(--fw);
               margin: 2rem 0 2rem calc((100% - var(--fw)) / 2); border: 1px solid var(--line); --card: #181825; }
.appendix { margin-top: 3.5rem; padding-top: .4rem; border-top: 1px solid var(--line); font-size: .9rem; color: var(--muted); }
.appendix h2 { color: var(--fg); font-size: 1.1rem; margin-top: 1.6rem; }
.appendix strong { color: var(--fg); }
footer { margin-top: 3rem; padding-top: 1.2rem; border-top: 1px solid var(--line); color: var(--faint); font-size: .85rem; }
footer a { color: var(--muted); }
@media (max-width: 40rem) { html { font-size: 16.5px; } article { padding-top: 2rem; } h1 { font-size: 1.7rem; } }
</style></head>
<body><article>
<p class="kicker"><a href="{repo}">bonsai-mac</a></p>
<header><h1>{title}</h1>
<p class="byline">{byline}</p></header>
{body}
<footer>{footer}. Point at a mark in a figure, or tap it, for the numbers behind it.
Code, eval results and docs: <a href="{repo}">github.com/tchekov/bonsai-mac</a>.</footer>
</article>
<script>{figure_js}</script>
</body></html>
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--figures", action="store_true",
                    help="first draw the post's figures again from evals/ into docs/blog/figures")
    ap.add_argument("--out", type=Path, default=ROOT / "build" / "blog")
    a = ap.parse_args(argv)
    if a.figures:
        subprocess.run([sys.executable, str(ROOT / "tools" / "figures" / "extract.py")], check=True)
        print(f"drew {', '.join(draw_figures())} into docs/blog/figures")
    n = build(a.out)
    print(f"wrote {a.out / 'index.html'} with {n} figures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
