#!/usr/bin/env python3
"""Build the write-up, docs/blog/post.md, into one static page (stdlib only).

    python3 tools/blog.py              # build/blog/index.html, to read before pushing
    python3 tools/blog.py --figures    # first copy the post's figures from build/figures/site

The Pages build (tools/gendocs.py) calls build() to publish the page at /blog/, so a
change to post.md goes live with the next push to main. docs/blog/ holds the post and
the figures it shows: img/NN-name.png and .svg, and specs/NN-name.vl.json, which the page
embeds to swap each picture for its interactive chart. After new eval runs, redraw the
figures (`python3 tools/figures/figures.py --images`), then run this with --figures.

post.md starts with `# Title` and a comment with the dates:
`<!-- published: 2026-12-20 | updated: 2026-12-21 -->` (updated is optional).
A line `[Figure 09: anything]` places figure 09. The rest is a small part of Markdown:
## headings, paragraphs, `- ` lists, **bold**, *italics*, `code` and [links](url).
Straight quotes become curly ones.
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "blog"
FIGURES = ROOT / "build" / "figures" / "site"
REPO = "https://github.com/tchekov/bonsai-mac"
FIGURE_LINE = re.compile(r"^\[Figure (\d\d): ([^\]]+)\]$")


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
    """Blocks are separated by blank lines; figure(number) gives a figure's HTML."""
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
def figure_numbers(md: str) -> list[str]:
    return [m.group(1) for m in map(FIGURE_LINE.match, md.splitlines()) if m]


def figure_html(src: Path, num: str, eager: bool) -> str:
    """The picture, shown at once and without JavaScript; the page's script swaps in the chart."""
    spec_path = next(src.glob(f"specs/{num}-*.vl.json"), None)
    if spec_path is None:
        raise SystemExit(f"{src}/specs: no figure {num} (python3 tools/blog.py --figures copies it)")
    stem = spec_path.name[:-len(".vl.json")]
    spec = json.loads(spec_path.read_text())
    sub = spec["title"].get("subtitle", "")
    sub = " ".join(sub) if isinstance(sub, list) else sub
    svg = (src / "img" / f"{stem}.svg").read_text()
    w, h = re.search(r'width="(\d+)" height="(\d+)"', svg).groups()
    alt = html.escape(f"{spec['title']['text']}. {sub}", quote=True)
    data = json.dumps(spec, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    lazy = "" if eager else 'loading="lazy" '
    return (f'<figure id="fig-{num}" data-spec="spec-{num}" data-w="{w}" style="--w:{int(w) + 2}px">'
            f'<div class="chart"><a href="img/{stem}.svg" title="Open the full-size figure">'
            f'<img src="img/{stem}.png" width="{w}" height="{h}" alt="{alt}" {lazy}decoding="async">'
            f'</a></div><script type="application/json" id="spec-{num}">{data}</script></figure>')


def human(day: datetime.date) -> str:
    return f"{day.day} {day:%B %Y}"


def render(src: Path) -> str:
    md = (src / "post.md").read_text()
    m = re.match(r"# (.+)\n", md)
    if not m:
        raise SystemExit(f"{src}/post.md: the first line must be '# Title'")
    title = m.group(1).strip()
    md = md[m.end():]
    dates = re.search(r"<!--\s*published:\s*(\S+?)\s*(?:\|\s*updated:\s*(\S+?)\s*)?-->", md)
    if not dates:
        raise SystemExit(f"{src}/post.md: no <!-- published: YYYY-MM-DD --> line")
    published = datetime.date.fromisoformat(dates.group(1))
    updated = datetime.date.fromisoformat(dates.group(2)) if dates.group(2) else None
    md = md[:dates.start()] + md[dates.end():]

    first = figure_numbers(md)[:1]
    body = markdown(md, lambda num: figure_html(src, num, eager=[num] == first))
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
            .replace("{body}", body))


def build(out: Path, src: Path = SRC) -> int:
    """Write out/index.html and out/img/ with the figures the post shows; returns their number."""
    page = render(src)
    nums = figure_numbers((src / "post.md").read_text())
    (out / "img").mkdir(parents=True, exist_ok=True)
    for num in nums:
        for f in src.glob(f"img/{num}-*.*"):
            shutil.copy(f, out / "img" / f.name)
    (out / "index.html").write_text(page)
    return len(nums)


def copy_figures(src: Path = SRC, figures: Path = FIGURES) -> list[str]:
    """Replace docs/blog's figures with the ones the post shows from a figures.py build."""
    nums = figure_numbers((src / "post.md").read_text())
    missing = [n for n in nums if not list(figures.glob(f"img/{n}-*.png"))]
    if missing:
        raise SystemExit(f"{figures}/img: no figure {', '.join(missing)}; "
                         "run python3 tools/figures/figures.py --images first")
    for sub in ("img", "specs"):
        (src / sub).mkdir(exist_ok=True)
        for old in (src / sub).iterdir():
            old.unlink()
    copied = []
    for num in nums:
        for f in [*figures.glob(f"img/{num}-*.png"), *figures.glob(f"img/{num}-*.svg"),
                  *figures.glob(f"specs/{num}-*.vl.json")]:
            shutil.copy(f, src / f.parent.name / f.name)
            copied.append(f.name)
    return copied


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
<script defer src="https://cdn.jsdelivr.net/npm/vega@6"></script>
<script defer src="https://cdn.jsdelivr.net/npm/vega-lite@6"></script>
<script defer src="https://cdn.jsdelivr.net/npm/vega-embed@7"></script>
<style>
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
figure { --fw: min(var(--w), 100vw - 2.5rem, 100% + 8rem); width: var(--fw);
         margin: 2rem 0 2rem calc((100% - var(--fw)) / 2); }
figure .chart { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; background: #1e1e2e; }
figure .chart > a { display: block; }
figure img { display: block; width: 100%; height: auto; }
figure .vega-embed { display: block; padding-right: 0 !important; }
figure .vega-embed svg.marks { display: block; }
figure .vega-embed details { top: 8px !important; right: 8px !important; }
figure .vega-embed summary { opacity: .45; background: #313244 !important; border-color: #45475a !important; box-shadow: none !important; color: #cdd6f4; }
figure .vega-embed summary svg { fill: #cdd6f4 !important; stroke: none; }
figure .vega-embed:hover summary { opacity: 1; }
#vg-tooltip-element.vg-tooltip { font-family: Inter, system-ui, -apple-system, "Segoe UI", sans-serif; font-size: 12px;
  background: rgba(24,24,37,.96); color: #cdd6f4; border: 1px solid #45475a; border-radius: 8px; box-shadow: 0 6px 20px rgba(0,0,0,.4); }
#vg-tooltip-element.vg-tooltip td.key { color: #a6adc8; }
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
<footer>{footer}. Hover over a figure for the numbers behind it;
its ⋯ menu saves it as SVG or PNG.
Code, eval results and docs: <a href="{repo}">github.com/tchekov/bonsai-mac</a>.</footer>
</article>
<script>
// Swap each picture for its interactive Vega-Lite chart once it nears the screen. A chart keeps its
// natural size, which depends on the fonts at hand, so the figure takes the chart's width; where that
// doesn't fit (narrow phones) the picture stays, scaled to the screen.
addEventListener("DOMContentLoaded", () => {
  if (typeof vegaEmbed !== "function") return;
  const draw = (fig) => {
    const box = fig.querySelector(".chart");
    if (box.clientWidth < +fig.dataset.w) return;
    const spec = JSON.parse(document.getElementById(fig.dataset.spec).textContent);
    const live = document.createElement("div");
    vegaEmbed(live, spec, {renderer: "svg", tooltip: {theme: "dark"}, scaleFactor: {png: 2},
                          actions: {export: true, source: false, compiled: false, editor: true}})
      .then(() => {
        const w = Math.ceil(+live.querySelector("svg").getAttribute("width"));
        const was = fig.style.getPropertyValue("--w");
        fig.style.setProperty("--w", (w + 2) + "px");
        if (box.clientWidth < w) { fig.style.setProperty("--w", was); return; }
        box.replaceChildren(live);
      }).catch(() => {});
  };
  const io = new IntersectionObserver((seen) => {
    for (const e of seen) if (e.isIntersecting) { io.unobserve(e.target); draw(e.target); }
  }, {rootMargin: "800px 0px"});
  for (const fig of document.querySelectorAll("figure[data-spec]")) io.observe(fig);
});
</script>
</body></html>
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--figures", action="store_true",
                    help="first copy the post's figures from build/figures/site into docs/blog")
    ap.add_argument("--out", type=Path, default=ROOT / "build" / "blog")
    a = ap.parse_args(argv)
    if a.figures:
        print(f"copied {len(copy_figures())} files into docs/blog/img and docs/blog/specs")
    n = build(a.out)
    print(f"wrote {a.out / 'index.html'} with {n} figures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
