"""What the figures are drawn with: colours, scales, marks, tooltips, and the CSS and JS.

A figure is one <figure class="fig">, plain HTML and SVG with every position in per cent, so
it fits a phone and a wide page without being drawn again, and its text is ordinary text. Text
doesn't shrink with the figure, so a label carries the width it needs (`from_px`): CSS hides it in a
narrower plot. The pages that show figures carry CSS and JS once; without JavaScript only
the tooltips are missing. Standard library only.
"""
from __future__ import annotations

import html
import json
import math

# -- look ---------------------------------------------------------------------------
# Dark, in Catppuccin Mocha (https://catppuccin.com/palette): the post's own colours.
BASE, CRUST = "#1e1e2e", "#11111b"
SURFACE0, SURFACE1, SURFACE2 = "#313244", "#45475a", "#585b70"
OVERLAY0, OVERLAY1 = "#6c7086", "#7f849c"
SUBTEXT0, SUBTEXT1, TEXT = "#a6adc8", "#bac2de", "#cdd6f4"
RED = "#f38ba8"
FONT = 'Inter, system-ui, "Segoe UI", sans-serif'

# A model keeps its colour in every figure. Neighbours differ in brightness as well as in hue,
# because hue alone is hard to tell apart with red-green colour weakness: in a simulation of
# it (OKLab ΔE, deutan and protan) Bonsai, Qwen 35B and Glimmer are at least 17 apart. SPARE is for
# the next model (13 or more from these three).
BLUE, PEACH, PINK, MINT, SPARE = "#89b4fa", "#fab387", "#c73a78", "#d0fae6", "#e0ff71"
DARK_BLUE = "#4c6fb3"       # Bonsai's old setup: the same model, so the same hue

# Parts of a whole, from dark to light, for the same reason
PURPLE, SAGE, ROSE, CREAM, GREY = "#7a56b8", "#6f9a75", "#eba0ac", "#f9e2af", "#6c7086"
PASSED, MOSTLY, HALF, POORLY = "#4d6656", "#3a4945", "#292c3b", "#15151f"       # hidden tests: brighter is better


def esc(text) -> str:
    return html.escape(str(text), quote=True)


def ink(color: str) -> str:
    """Dark or light text, whichever is easier to read on this colour."""
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return CRUST if 0.2126 * r ** 2.2 + 0.7152 * g ** 2.2 + 0.0722 * b ** 2.2 > 0.2 else "#ffffff"


def tip(title: str, facts: dict | None = None) -> str:
    """The attributes of a mark with a tooltip: a title and lines of name and value."""
    rows = [[k, str(v)] for k, v in (facts or {}).items() if v not in (None, "")]
    return f' tabindex="0" data-tip="{esc(json.dumps([title, rows], ensure_ascii=False, separators=(",", ":")))}"'


# -- room for text ---------------------------------------------------------------------
STEP, WIDEST = 20, 800        # the widths CSS knows, in px; the widest plot is a little narrower than 800


def text_px(text: str, size: float = 12, bold: bool = False) -> float:
    """About how wide a text is in Inter, rather too wide than too narrow."""
    em = sum(0.31 if c in "ijlI.,:;'|!()· " else 0.4 if c in "frt-/" else 0.9 if c in "mwMW%—" else 0.7 if c.isupper() else 0.62 for c in text)
    return em * size * (1.06 if bold else 1)


def from_px(px: float) -> str:
    """The class of something that only shows where its plot (outside plots: its figure) is at least
    this wide."""
    return f"from{max(math.ceil(px / STEP), 0) * STEP}" if px <= WIDEST else "never"


def below_px(px: float) -> str:
    """The class of what stands in for it in a narrower plot."""
    return f"below{max(math.ceil(px / STEP), 0) * STEP}" if px <= WIDEST else ""


def fitting(labels: list[tuple[float, float]], gap: float = 6) -> list[float]:
    """For labels of (left end in per cent, width in px), the plot width from which each has room
    next to the ones that already show in a narrower plot."""
    need = [math.inf] * len(labels)
    for width in range(STEP, WIDEST + 1, STEP):
        for i, (x, w) in enumerate(labels):
            left = min(x * width / 100, width - w)
            if need[i] > width and all(need[j] > width or left + w + gap <= (other := min(ox * width / 100, width - ow)) or left >= other + ow + gap
                                       for j, (ox, ow) in enumerate(labels) if j != i):
                need[i] = width
    return need


# -- scales -------------------------------------------------------------------------
class Scale:
    """Values to per cent of a plot's width or height."""

    def __init__(self, lo: float, hi: float, log: bool = False):
        self.f = math.log if log else float
        self.lo, self.hi = self.f(lo), self.f(hi)

    def __call__(self, v: float) -> float:
        return round(100 * (self.f(v) - self.lo) / (self.hi - self.lo), 2)


# -- pieces -------------------------------------------------------------------------
def figure(name: str, title: str, sub: str, body: str, legend: str = "", lead: str = "", number: int = 0,
           legend_cls: str = "") -> str:
    """`lead` stands above the legend: the big numbers of `numbers`. `number` is the figure's faint id."""
    key = f'<div class="legend {legend_cls}">{legend}</div>' if legend else ""
    nr = f'<a class="nr" href="#{name}" aria-label="Figure {number}">#{number}</a>' if number else ""
    return (f'<figure class="fig" id="{name}">{nr}<h3>{esc(title)}</h3><p class="sub">{esc(sub)}</p>{lead}{key}'
            f'{body}</figure>\n')


def key(label: str, color: str, shape: str = "", model: str = "") -> str:
    """One entry of a legend; pointing at a model's entry dims the other models."""
    mark = f'<i class="{shape}" style="--c:{color}"></i>{esc(label)}'
    if model:
        return f'<button type="button" class="k" data-m="{model}">{mark}</button>'
    return f'<span class="k">{mark}</span>'


def numbers(caption: str, values: list[tuple[str, str, str, str]]) -> str:
    """Big numbers in the models' colours, (number, name, colour, key) each: what a figure says, before
    its marks are read. They replace the legend: pointing at one dims the other models."""
    # in one line: `--n` is its width in em, and the CSS makes the type smaller where that is too much
    em = sum(max(text_px(number, 26, bold=True), text_px(name, 13)) + 22 for number, name, *_ in values) / 13
    out = f'<div class="numbers" style="--n:{em:.1f}"><p>{esc(caption)}</p>'
    for number, name, color, k in values:
        inside = f'<b style="color:{color}">{esc(number)}</b>{esc(name)}'
        out += f'<button type="button" class="k" data-m="{k}">{inside}</button>' if k else f'<span class="k">{inside}</span>'
    return out + "</div>"


def dot(x: float, color: str, about: str, y: float | None = None, shape: str = "", model: str = "") -> str:
    """A dot at x and y per cent; shape: any of `hollow`, `sq`, `small`."""
    top = "" if y is None else f";top:{y}%"
    m = f' data-m="{model}"' if model else ""
    return f'<b class="dot {shape}"{m} style="left:{x}%{top};--c:{color}"{about}></b>'


def words(x: float, text: str, y: float | None = None, cls: str = "", about: str = "") -> str:
    """Text at x and y per cent; cls places it: `l` left of the point, `r` right, `a` above, `b` below."""
    top = "" if y is None else f";top:{y}%"
    return f'<span class="w {cls}" style="left:{x}%{top}"{about}>{esc(text)}</span>'


def link(x1: float, x2: float) -> str:
    """The line between two marks of one lane."""
    lo, hi = sorted((x1, x2))
    return f'<i class="link" style="left:{lo}%;width:{round(hi - lo, 2)}%"></i>'


def grid(scale: Scale, ticks: list[tuple[float, str]]) -> str:
    return "".join(f'<i class="v" style="left:{scale(v)}%"></i>' for v, _ in ticks)


def thinned(ticks: list[tuple[float, str]]) -> list[tuple[float, str, str]]:
    """Ticks of (per cent, label) with the class that hides every second label, then three of four,
    where there's no room for them all."""
    def room(every: int) -> float:
        kept = ticks[::every]
        return max(((text_px(a) + text_px(b)) / 2 + 8) / max(y - x, 0.1) * 100 for (x, a), (y, b) in zip(kept, kept[1:])) if kept[1:] else 0
    return [(x, t, from_px(room(1)) if i % 2 else from_px(room(2)) if i % 4 else "") for i, (x, t) in enumerate(ticks)]


def tick_labels(scale: Scale, ticks: list[tuple[float, str]]) -> str:
    """Labels for as many ticks as there's room for; one at the right edge stays inside a phone."""
    return "".join(f'<span class="{cls}{" edge" if x > 97 else ""}" style="left:{x}%">{esc(t)}</span>'
                   for x, t, cls in thinned([(scale(v), t) for v, t in ticks]))


# -- plots with a row per thing --------------------------------------------------------
def rows(groups: list[tuple[str, list]], panels: list[tuple]) -> str:
    """Rows with a name on the left and one or more panels.

    groups: (heading, [(name, [cell, …])]), a cell per panel; panels: (title, scale, ticks, what the
    axis shows), the title being text or a piece of HTML (`numbers`). Every group has its axis.
    A cell is HTML: lanes, or a bar. A row can start with a line of HTML in place of (name, cells): it
    is put in as it is. The panels stand below each other on a narrow screen; next to each other their
    rows line up, whatever wraps."""
    out = []
    for i, (title, scale, ticks, label) in enumerate(panels):
        lines = grid(scale, ticks)
        axis = (f'<div class="row axis"><span class="name"></span><div class="plot">{tick_labels(scale, ticks)}'
                + (f'<em class="al">{esc(label)}</em>' if label else "") + "</div></div>")
        part = [f'<div class="ptitle">{title if title.startswith("<") else esc(title)}</div>'] if title else []
        for heading, items in groups:
            if heading:
                part.append(f"<h4>{esc(heading)}</h4>")
            for n, item in enumerate(items):
                part.append(item if isinstance(item, str) else
                            f'<div class="row{"" if n % 2 else " z"}"><span class="name">{esc(item[0])}</span>'
                            f'<div class="plot">{lines}{item[1][i]}</div></div>')
            part.append(axis)
        out.append(f'<div class="panel" style="--k:{len(part)}">{"".join(part)}</div>')
    return f'<div class="rows n{len(panels)}">{"".join(out)}</div>'


def lane(marks: str, model: str = "") -> str:
    """One model's line within a row, so that models never hide each other."""
    return f'<div class="lane" data-m="{model}">{marks}</div>'


def bar_room(text: str, share: float, size: float = 12) -> float:
    """How wide a plot must be for this text in a bar that takes this share of it."""
    return (text_px(text, size, bold=True) + 6) / max(share, 0.0001)


def bar(x0: float, x1: float, color: str, about: str = "", text: str = "", cls: str = "", model: str = "", size: float = 12) -> str:
    """A bar from x0 to x1 per cent; its text, `size` px large, shows where it fits."""
    m = f' data-m="{model}"' if model else ""
    room = from_px(bar_room(text, (x1 - x0) / 100, size)) if text else "never"
    inside = f'<span class="{room}">{esc(text)}</span>' if room != "never" else ""
    return (f'<b class="bar {cls}"{m} style="left:{round(x0, 2)}%;width:{round(x1 - x0, 2)}%;--c:{color};color:{ink(color)}"'
            f'{about}>{inside}</b>')


def part_labels(parts: list[tuple[str, float]]) -> tuple[str, float]:
    """The names of a stacked bar's parts, (name, share) each, as a row to stand above it, and
    the width a plot needs for them. The last one ends where the bar does."""
    at, starts = 0.0, []
    for _, share in parts:
        starts.append(at)
        at += share
    widths = [text_px(name) + 8 for name, _ in parts]
    room = [w / max(share, 0.001) for w, (_, share) in zip(widths[:-2], parts)]
    room.append(sum(widths[-2:]) / max(1 - starts[-2], 0.001))
    names = "".join(words(100 * x, name, cls="start") for x, (name, _) in zip(starts[:-1], parts)) + words(100, parts[-1][0], cls="stop")
    return names, max(room)


# -- plots with two axes ----------------------------------------------------------------
class Plot:
    """A plot with two axes. Marks are added in the order they are drawn."""

    def __init__(self, x: Scale, y: Scale, xticks: list, yticks: list, height: int, ylabel: str = "", xlabel: str = "",
                 cls: str = "", rules: bool = True):
        self.x, self.y = x, y
        self.height, self.ylabel, self.xlabel, self.cls = height, ylabel, xlabel, cls
        self.shapes: list[str] = []
        self.marks: list[str] = []
        self.dots: list[tuple[float, float, str]] = []       # x and y in per cent, model
        self.above = 0       # lines of labels above the plot
        self.axes = [f'<span class="tx {hide}" style="left:{at}%">{esc(t)}</span>'
                     for at, t, hide in thinned([(x(v), t) for v, t in xticks])]
        self.axes += [f'<span class="ty" style="top:{100 - y(v)}%">{esc(t)}</span>' for v, t in yticks]
        self.back = "".join(f'<i class="h" style="top:{100 - y(v)}%"></i>' for v, _ in yticks) if rules else ""

    def at(self, x: float, y: float) -> tuple[float, float]:
        return self.x(x), round(100 - self.y(y), 2)

    def line(self, points: list[tuple[float, float]], color: str, area: bool = False, step: bool = False, cls: str = "",
             model: str = "") -> None:
        if not points:
            return
        xy = [self.at(*p) for p in points]
        path = f"M{xy[0][0]} {xy[0][1]}"
        for px, py in xy[1:]:
            path += f"H{px}V{py}" if step else f"L{px} {py}"
        if area:
            self.shapes.append(f'<path class="area" style="fill:{color}" d="{path}V100H{xy[0][0]}Z"/>')
        m = f' data-m="{model}"' if model else ""
        self.shapes.append(f'<path class="{cls}"{m} style="stroke:{color}" d="{path}"/>')

    def dot(self, x: float, y: float, color: str, about: str = "", shape: str = "", model: str = "") -> None:
        px, py = self.at(x, y)
        self.dots.append((px, py, model))
        self.marks.append(dot(px, color, about, py, shape, model))

    def sign(self, x: float, y: float, text: str, about: str) -> None:
        px, py = self.at(x, y)
        self.marks.append(f'<b class="sign" style="left:{px}%;top:{py}%"{about}>{text}</b>')

    def text(self, x: float, y: float, text: str, cls: str = "", about: str = "") -> None:
        px, py = self.at(x, y)
        self.marks.append(words(px, text, py, cls, about))

    def bar(self, x0: float, x1: float, y0: float, y1: float, color: str, about: str = "", model: str = "") -> None:
        (l, b), (r, t) = self.at(x0, y0), self.at(x1, y1)
        m = f' data-m="{model}"' if model else ""
        self.marks.append(f'<b class="col"{m} style="left:{l}%;width:{round(r - l, 2)}%;top:{t}%;height:{round(b - t, 2)}%;'
                          f'--c:{color}"{about}></b>')

    def stripe(self, x0: float, x1: float) -> None:
        self.back += f'<i class="stripe" style="left:{self.x(x0)}%;width:{round(self.x(x1) - self.x(x0), 2)}%"></i>'

    def upright(self, x: float, label: str = "", row: int = 0) -> None:
        """A dashed line at x, its label on a line of its own above the plot, on the side with room."""
        self.back += f'<i class="up" style="left:{self.x(x)}%;top:{-8 - 17 * row}px"></i>'
        if label:
            self.above = max(self.above, row + 1)
            side = " left" if (100 - self.x(x)) * 2.4 + 28 < text_px(label) else ""       # in a plot of 240 px, the narrowest
            self.marks.append(f'<span class="flag{side}" style="left:{self.x(x)}%;top:{-12 - 17 * row}px">{esc(label)}</span>')

    def level(self, y: float, label: str = "", cls: str = "") -> None:
        """A dashed line at y, its label to the right of the plot."""
        top = round(100 - self.y(y), 2)
        self.back += f'<i class="h dash {cls}" style="top:{top}%"></i>'
        if label:
            self.marks.append(words(100, label, top, "at " + cls))

    def name_dots(self, names: dict[str, tuple[str, str]], taken: list[tuple[float, float, float, float]] = ()) -> bool:
        """Writes each model's name, (name, colour) by key, next to one of its dots, where it covers
        no dot and no other name on a phone, a small and a wide page. If one has no such place, it
        writes none and returns False: the figure then needs a legend. `taken` are places of
        other texts: x and y in per cent, and px to the left and right of there."""
        widths, h, placed = (250, 480, 740), self.height / 100, []

        def free(x: float, y: float, dx: float, dy: float, w: float) -> bool:
            for wide in widths:
                left, top = x * wide / 100 + dx, y * h + dy
                if left < 0 or left + w > wide + 26 or top < 4 or top > self.height - 8:
                    return False
                for ox, oy, _ in self.dots:
                    if left - 8 < ox * wide / 100 < left + w + 8 and abs(oy * h - top) < 15:
                        return False
                for px, py, before, after in [*taken, *placed]:
                    if left < px * wide / 100 + after + 6 and left + w > px * wide / 100 + before - 6 and abs(py * h - top) < 16:
                        return False
            return True

        out = []
        for k, (name, color) in names.items():
            mine, w = [d for d in self.dots if d[2] == k], text_px(name, 12, bold=True)
            if not mine:
                continue
            spots = [(x, y, dx, dy, cls) for dx, dy, cls in ((11, 0, "r"), (-w - 11, 0, "l"), (-w / 2, -17, "a"), (-w / 2, 17, "b"))
                     for x, y, _ in mine if free(x, y, dx, dy, w)]
            if not spots:
                return False
            # in the middle of its dots rather than at the edge
            cx, cy = (sum(d[i] for d in mine) / len(mine) for i in (0, 1))
            x, y, dx, dy, cls = min(spots, key=lambda s: abs(s[0] - cx) + abs(s[1] - cy))
            placed.append((x, y + dy / h, dx, dx + w))
            out.append(f'<button type="button" class="k w name {cls}" data-m="{k}" style="left:{x}%;top:{y}%;color:{color}">{esc(name)}</button>')
        self.marks += out
        return True

    def html(self) -> str:
        yl = f'<div class="yl">{esc(self.ylabel)}</div>' if self.ylabel else ""
        xl = f'<div class="xl">{esc(self.xlabel)}</div>' if self.xlabel else ""
        svg = (f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{"".join(self.shapes)}</svg>'
               if self.shapes else "")
        top = f"margin-top:{14 + 17 * self.above}px;" if self.above else ""
        return (f'<div class="xyb {self.cls}">{yl}<div class="xy" style="{top}height:{self.height}px">{self.back}{svg}'
                f'{"".join(self.marks)}{"".join(self.axes)}</div>{xl}</div>')


# -- CSS and JS --------------------------------------------------------------------------
CSS = f"""
@font-face {{ font-family: Inter; src: url("{{fonts}}/inter.woff2") format("woff2"); font-weight: 100 900; font-display: swap; }}
.fig, .fig *, #tip {{ box-sizing: border-box; }}
.fig {{ --card: {BASE}; position: relative; container: fig room / inline-size; margin: 0 0 28px; background: var(--card); color: {TEXT}; border-radius: 14px;
       padding: 24px 28px 26px; font: 13px/1.45 {FONT}; }}
.fig .plot, .fig .xy {{ container: room / inline-size; }}
.fig .nr {{ position: absolute; top: 27px; right: 28px; font-size: 12px; line-height: 1.5; color: {OVERLAY0}; text-decoration: none; }}
.fig .nr:hover, .fig .nr:focus-visible {{ color: {TEXT}; text-decoration: none; }}
.fig h3 {{ padding-right: 36px; font-size: 18px; line-height: 1.3; font-weight: 600; margin: 0; letter-spacing: -.01em; }}
.fig p.sub {{ color: {SUBTEXT0}; font-size: 14px; margin: 4px 0 14px; max-width: 64ch; text-wrap: pretty; }}
.fig h4 {{ font-size: 13px; font-weight: 600; margin: 14px 0 4px; }}
.fig small {{ font-size: 11.5px; }}
.fig .legend {{ display: flex; flex-wrap: wrap; gap: 6px 16px; margin-bottom: 16px; }}
.fig .k {{ all: unset; display: inline-flex; align-items: center; gap: 7px; font-size: 13px; color: {SUBTEXT1}; white-space: nowrap; }}
.fig button.k {{ cursor: pointer; }}
.fig button.k:focus-visible {{ outline: 2px solid {OVERLAY0}; outline-offset: 3px; border-radius: 4px; }}
.fig .k i, .fig th i, .fig .mname i {{ display: inline-block; flex: none; width: 10px; height: 10px; border-radius: 50%; background: var(--c); }}
.fig .k i.t, .fig .k i.some, .fig .k i.all {{ border-radius: 2px; }}
.fig .k i.sq {{ border-radius: 3px; width: 11px; height: 11px; }}
.fig .k i.edge {{ box-shadow: inset 0 0 0 1px {SURFACE1}; }}
.fig .k i.sign {{ background: none; width: auto; height: auto; border-radius: 0; font: 600 12px/1 {FONT}; color: var(--c); }}
.fig .numbers {{ display: flex; flex-wrap: wrap; gap: 0 1.7em; margin: 0 0 16px; font-size: max(10px, min(13px, 100cqw / var(--n))); }}
.fig .numbers p {{ flex-basis: 100%; margin: 0 0 1px; font-size: 13px; color: {SUBTEXT0}; }}
.fig .numbers .k {{ display: block; font-size: 1em; }}
.fig .numbers .k b {{ display: block; font-size: 2em; line-height: 1.2; font-weight: 600; letter-spacing: -.01em; }}
.fig .ptitle .numbers {{ margin-bottom: 8px; }}
.fig .mname {{ display: flex; align-items: center; gap: 7px; font-weight: 600; margin: 0 0 8px; }}
.fig .mname span {{ font-weight: 400; color: {SUBTEXT0}; }}

.fig .panel + .panel {{ margin-top: 26px; }}
.fig .rows h4, .fig .ptitle {{ margin-left: 122px; }}
.fig .rows h4 {{ margin-top: 10px; }}
.fig .ptitle {{ color: {SUBTEXT0}; container: room / inline-size; }}
@container fig (min-width: 700px) {{
  .fig .rows.n2 {{ display: grid; gap: 0 26px; grid-template-columns: calc(50% + 48px) minmax(0, 1fr); }}
  .fig .rows.n2 .panel {{ display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: subgrid; grid-row: span var(--k); margin: 0; }}
  .fig .rows.n2 .panel + .panel .name {{ display: none; }}
  .fig .rows.n2 .panel + .panel .row {{ grid-template-columns: minmax(0, 1fr); }}
  .fig .rows.n2 .panel + .panel h4 {{ visibility: hidden; }}
  .fig .rows.n2 .panel + .panel .ptitle {{ margin-left: 0; }}
}}
.fig .row {{ display: grid; grid-template-columns: 110px minmax(0, 1fr); gap: 12px; align-items: center; }}
.fig .name {{ text-align: right; color: {SUBTEXT1}; line-height: 1.2; }}
.fig .plot {{ position: relative; padding: 5px 0; }}
.fig .row.z .plot {{ background: #232334; }}
.fig .lane {{ position: relative; height: 11px; }}
.fig .tall .lane {{ height: 17px; }}
.fig .plot .bar {{ top: 4px; bottom: 4px; }}
.fig .lane .bar {{ top: 2px; bottom: 2px; border: 0; }}
.fig .v {{ position: absolute; top: 0; bottom: 0; width: 1px; background: {SURFACE0}; }}
.fig .axis .plot {{ height: 22px; padding: 0; }}
.fig .axis .plot:has(.al) {{ height: 40px; }}
.fig .axis .plot span {{ position: absolute; top: 3px; transform: translateX(-50%); font-size: 12px; color: {SUBTEXT0}; white-space: nowrap; }}
.fig .al {{ all: unset; position: absolute; top: 20px; left: 0; right: 0; text-align: center; font-size: 12px; color: {OVERLAY1}; }}
.fig .bars .row:not(.axis) .plot {{ height: 32px; background: none; }}
.fig .row.labels .plot {{ height: 18px !important; }}
.fig .bars.thin .row:not(.axis) .plot {{ height: 22px; }}
.fig .bars.thin .bar {{ top: 3px; bottom: 3px; }}

.fig .dot {{ position: absolute; top: 50%; width: 11px; height: 11px; margin: -5.5px 0 0 -5.5px; border-radius: 50%;
            background: var(--c); box-shadow: 0 0 0 1.5px var(--card); }}
.fig .dot::after, .fig b.sign::after {{ content: ""; position: absolute; inset: -6px; border-radius: 50%; }}
.fig .dot.hollow {{ background: var(--card); border: 2px solid var(--c); }}
.fig .dot.sq {{ border-radius: 3px; }}
.fig .dot.small {{ width: 9px; height: 9px; margin: -4.5px 0 0 -4.5px; }}
.fig b.sign {{ position: absolute; transform: translate(-50%, -50%); font-size: 11px; line-height: 1; color: {TEXT};
              text-shadow: 0 0 2px var(--card), 0 0 2px var(--card), 0 0 3px var(--card); }}
.fig .link {{ position: absolute; top: 50%; height: 3px; margin-top: -1.5px; background: {SURFACE2}; }}
.fig .w {{ position: absolute; font-size: 12px; line-height: 1.2; color: {SUBTEXT0}; white-space: nowrap; top: 50%; transform: translate(-50%, -50%); }}
.fig .w.start {{ transform: translate(1px, -50%); }}
.fig .w.stop {{ transform: translate(calc(-100% - 1px), -50%); }}
.fig .w.at {{ transform: translate(8px, -50%); }}
.fig .w.name {{ font-weight: 600; text-shadow: 0 0 2px var(--card), 0 0 2px var(--card), 0 0 3px var(--card); }}
.fig .w.l {{ transform: translate(calc(-100% - 10px), -50%); }}
.fig .w.r {{ transform: translate(10px, -50%); }}
.fig .w.a {{ transform: translate(-50%, calc(-100% - 8px)); }}
.fig .w.b {{ transform: translate(-50%, 9px); }}
.fig .w.in {{ transform: translate(3px, 2px); font-size: 11px; color: {OVERLAY1}; }}
.fig .w.end {{ left: auto !important; right: 0; transform: translateY(-50%); font-weight: 600; font-size: 11.5px; }}
.fig .w.note {{ transform: translate(-100%, 28px); text-align: right; white-space: normal; width: 200px; text-wrap: balance; }}
.fig .w.strong {{ color: {TEXT}; }}
.fig .bar {{ position: absolute; border-radius: 3px; background: var(--c); font-size: 12px; font-weight: 600; display: flex;
            align-items: center; justify-content: center; overflow: hidden; white-space: nowrap; border-right: 2px solid var(--card); }}
.fig .bar.flat {{ border: 0; }}
.fig .bar.sub {{ border-right-width: 1px; border-radius: 0; font-size: 10.5px; }}
.fig .bar.day {{ border-right-width: 1px; }}
.fig .bar.whole {{ top: 0; bottom: 0; opacity: .24; border: 0; border-radius: 0; }}
.fig .bar.faint {{ opacity: .45; }}
.fig .bar.away, .fig .k i.away {{ background: none; border: 1.5px dashed var(--c); }}
.fig .bar.away {{ margin-left: 3px; }}
.fig .limit {{ position: absolute; top: -4px; bottom: -4px; border-left: 1.5px dashed {TEXT}; }}

.fig .xy {{ position: relative; margin: 6px 40px 28px 34px; border-bottom: 1px solid {SURFACE1}; }}
.fig .xyb.map .xy {{ margin-top: 26px; }}
.fig .xyb.wide .xy {{ margin-right: 0; }}
.fig .xyb.names .xy {{ margin-right: 78px; }}
.fig .xyb.lines .xy {{ margin-top: 21px; margin-right: 56px; }}
.fig .xyb.lines .w.in {{ transform: translateY(-16px); }}
.fig .xy svg {{ position: absolute; width: 100%; height: 100%; overflow: hidden; }}
.fig .xy path {{ fill: none; stroke-width: 2; stroke-linejoin: round; vector-effect: non-scaling-stroke; }}
.fig .xy path.thin {{ stroke-width: 1; }}
.fig .xy path.area {{ stroke: none; opacity: .16; }}
.fig .h {{ position: absolute; left: 0; right: 0; height: 1px; background: {SURFACE0}; }}
.fig .h.dash {{ height: 0; background: none; border-top: 1.5px dashed {OVERLAY0}; }}
.fig .h.dash.full {{ border-top: 1.5px solid {SUBTEXT0}; }}
.fig .w.full {{ color: {TEXT}; }}
.fig .up {{ position: absolute; bottom: 0; border-left: 1.5px dashed {OVERLAY0}; }}
.fig .flag {{ position: absolute; transform: translate(5px, -50%); font-size: 12px; line-height: 1; color: {SUBTEXT0}; white-space: nowrap; background: var(--card); padding: 1px 3px 1px 0; }}
.fig .flag.left {{ transform: translate(calc(-100% - 5px), -50%); padding: 1px 0 1px 3px; }}
.fig .stripe {{ position: absolute; top: 0; bottom: 0; background: #ffffff0b; }}
.fig .col {{ position: absolute; background: var(--c); border-radius: 2px; box-shadow: inset 0 -1px 0 var(--card); }}
.fig .tx, .fig .ty {{ position: absolute; font-size: 12px; color: {SUBTEXT0}; white-space: nowrap; }}
.fig .tx {{ bottom: -24px; transform: translateX(-50%); }}
.fig .ty {{ left: -8px; transform: translate(-100%, -50%); }}
.fig .yl, .fig .xl {{ font-size: 12px; color: {SUBTEXT0}; }}
.fig .yl {{ margin-bottom: 12px; }}
.fig .xl {{ text-align: center; }}

.fig table {{ border-collapse: separate; border-spacing: 3px; width: 100%; table-layout: fixed; }}
.fig td {{ padding: 0; }}
.fig th {{ font-weight: 600; padding: 2px 0; }}
.fig th i {{ margin-right: 6px; width: 8px; height: 8px; }}
.fig th.g {{ color: {SUBTEXT0}; font-weight: 400; }}
.fig th.r {{ text-align: right; font-weight: 400; color: {SUBTEXT1}; padding-right: 8px; line-height: 1.2; }}
.fig .none {{ text-align: center; color: {SURFACE2}; }}
.fig .boards {{ display: grid; gap: 18px; }}
.fig .boards th.r, .fig .boards th.r0 {{ width: 84px; }}
.fig .cs {{ display: flex; gap: 3px; }}
.fig .c {{ position: relative; flex: 1; min-width: 0; container-type: inline-size; height: 46px; border-radius: 5px; background: var(--c); display: flex;
          flex-direction: column; justify-content: center; align-items: center; line-height: 1.3; }}
.fig .c.edge {{ box-shadow: inset 0 0 0 1px {SURFACE1}; }}
.fig .c b, .fig .c span {{ white-space: nowrap; font-size: min(var(--max), 100cqw / var(--n)); }}      /* --n: the text's width in em */
.fig .c b {{ font-weight: 600; --max: 14px; }}
.fig .c small {{ font-weight: 400; font-size: .82em; color: {SUBTEXT0}; }}
.fig .c span {{ --max: 11.5px; color: {SUBTEXT0}; }}
.fig em {{ font-style: normal; font-size: 10px; line-height: 13px; font-weight: 600; color: {TEXT}; background: {SURFACE2}; border-radius: 3px; padding: 0 4px; }}
.fig .c em {{ position: absolute; top: -4px; right: -3px; }}
.fig .ck {{ flex: 1; height: 19px; border-radius: 3px; background: #2b3a38; color: #8fb39a; text-align: center; font-size: 11px; line-height: 19px; }}
.fig .ck.no {{ background: {RED}; color: {CRUST}; font-weight: 700; }}
.fig table.checks {{ border-spacing: 0 3px; }}
.fig table.checks .cs {{ gap: 2px; }}
.fig table.checks td, .fig table.checks th:not(.r, .g, .r0) {{ padding-left: 16px; }}
.fig table.checks .mhead {{ border-bottom: 2px solid var(--c); padding-bottom: 5px; margin-bottom: 4px; white-space: nowrap; }}
.fig table.checks .mhead b {{ display: block; font-size: 26px; line-height: 1.25; font-weight: 600; color: var(--c); }}
.fig table.checks .mhead b small {{ font-size: 14px; font-weight: 400; color: {SUBTEXT0}; }}
.fig table.checks th.g {{ text-align: right; color: {TEXT}; font-weight: 600; padding: 8px 0 0; }}
.fig table.checks th.r {{ padding: 0; }}
.fig table.checks col:first-child {{ width: 190px; }}

.fig .pairs {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 26px 40px; margin-top: 18px; }}
.fig .pairs h4 {{ margin: 0 0 -18px; }}
.fig .pair p {{ display: flex; justify-content: space-between; margin: 0 0 7px; color: {SUBTEXT0}; }}
.fig .pair p b {{ display: block; font-size: 26px; line-height: 1.2; font-weight: 600; }}
.fig .pair p span:nth-child(2) {{ text-align: center; }}
.fig .pair p span:nth-child(3) {{ text-align: right; }}
.fig .pair div {{ display: flex; gap: 3px; }}
.fig .pair div i {{ flex: 1; height: 20px; border-radius: 4px; background: var(--c); }}
.fig .pair div i:hover, .fig .pair div i:focus-visible {{ filter: brightness(1.2); }}
.fig .beside {{ display: grid; grid-template-columns: 230px minmax(0, 1fr); gap: 0 14px; align-items: start; }}
.fig .beside + .beside {{ margin-top: 10px; }}
.fig .beside .numbers {{ gap: 0 18px; }}
.fig .beside .numbers p {{ color: {TEXT}; margin-bottom: 4px; }}
.fig .beside .xy {{ margin-right: 0; margin-bottom: 8px; }}
.fig .beside .xl {{ text-align: left; margin-left: 34px; }}

.fig .cols {{ display: grid; gap: 20px 32px; }}
.fig h4.next {{ margin: 20px 0 0; font-size: 14px; }}
.fig h4.next + .sub {{ font-size: 13px; margin: 2px 0 8px; }}
.fig .cols.some {{ grid-template-columns: repeat(auto-fit, minmax(min(236px, 100%), 1fr)); gap: 20px 18px; }}
.fig .cols.some h4 {{ margin: 0; }}
.fig .cols.two {{ grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); gap: 14px 24px; margin-top: 18px; }}
.fig .cols.two h4 {{ margin: 0 0 12px; }}
.fig .cols.two h4 span {{ margin-left: 8px; font-weight: 400; color: {SUBTEXT0}; }}
.fig .waffle {{ display: grid; grid-template-columns: repeat(10, 1fr); gap: 3px; max-width: 220px; }}
.fig .waffle i {{ aspect-ratio: 1; border-radius: 2px; background: var(--c); }}
.fig .parts {{ margin: 10px 0 0; display: grid; grid-template-columns: auto auto 1fr; gap: 2px 8px; align-items: center; color: {SUBTEXT0}; }}
.fig .parts b {{ color: {TEXT}; font-weight: 600; font-size: 16px; line-height: 1.3; text-align: right; }}
.fig .parts i {{ width: 11px; height: 11px; border-radius: 3px; background: var(--c); }}
.fig .tests {{ display: grid; gap: 10px 18px; align-items: start; }}
.fig .tests .name {{ line-height: 1; padding-top: 1px; }}
.fig .times {{ display: grid; grid-template-columns: 20px minmax(0, 1fr); font-size: 11.5px; line-height: 9px; color: {OVERLAY1}; }}
.fig .sqs {{ display: flex; flex-wrap: wrap; gap: 2px; }}
.fig .sqs i {{ width: 8px; height: 8px; border-radius: 1.5px; background: var(--c); opacity: .38; }}
.fig .sqs i.some, .fig .k i.some {{ background: none; box-shadow: inset 0 0 0 1.6px {TEXT}; opacity: 1; }}
.fig .sqs i.all, .fig .k i.all {{ background: {TEXT}; opacity: 1; }}
.fig .strip {{ display: grid; grid-template-columns: 30px minmax(0, 1fr); align-items: center; margin-bottom: 5px; color: {SUBTEXT0}; }}
.fig .strip div {{ display: flex; gap: .18%; }}
.fig .strip i {{ flex: 0 0 calc(100% / var(--n) - .18%); height: 14px; border-radius: 2px; background: var(--c); }}
.fig .mname:not(:first-child) {{ margin-top: 18px; }}
.fig .cols .mname, .fig .tests .mname {{ margin-top: 0; }}
.fig .quotes {{ margin-top: 20px; }}
.fig blockquote {{ all: unset; display: block; margin: 0 0 6px; font-size: 14px; }}

.fig [data-m] {{ transition: opacity .12s; }}
.fig.focus [data-m]:not(.on):not(button) {{ opacity: .13; }}
.fig [tabindex] {{ cursor: default; }}
.fig [tabindex]:focus {{ outline: none; }}
.fig .dot:hover, .fig .dot:focus-visible {{ box-shadow: 0 0 0 2px {TEXT}; z-index: 2; }}
.fig .c:hover, .fig .c:focus-visible, .fig .ck:focus-visible, .fig .bar:focus-visible, .fig .col:focus-visible {{ box-shadow: inset 0 0 0 1.5px {SUBTEXT0}; }}
.fig .bar:hover, .fig .col:hover, .fig .strip i:hover, .fig .sqs i:hover {{ filter: brightness(1.15); }}
#tip {{ position: fixed; z-index: 9; left: 0; top: 0; pointer-events: none; background: {CRUST}; color: {TEXT}; border: 1px solid {SURFACE1};
       border-radius: 8px; padding: 8px 11px; font: 12.5px/1.45 {FONT}; box-shadow: 0 6px 20px #0008; opacity: 0; width: max-content; max-width: min(340px, 100vw - 16px); }}
#tip b {{ display: block; font-weight: 600; text-wrap: balance; }}
#tip dl {{ display: grid; grid-template-columns: max-content minmax(0, max-content); gap: 1px 14px; margin: 3px 0 0; }}
#tip dl:empty {{ display: none; }}
#tip dt {{ color: {SUBTEXT0}; }}
#tip dd {{ margin: 0; overflow-wrap: anywhere; }}
@container fig (max-width: 599.9px) {{
  .fig .row {{ grid-template-columns: 82px minmax(0, 1fr); gap: 8px; }}
  .fig .rows h4, .fig .rows .ptitle {{ margin-left: 90px; }}
  .fig .name, .fig th.r {{ font-size: 12px; }}
  .fig .axis .plot .edge {{ transform: translateX(calc(-100% + 10px)); }}
  .fig .w.note {{ transform: translate(-100%, 46px); width: 118px; }}
  .fig .pairs {{ gap: 22px 20px; }}
  .fig .pair div {{ gap: 2px; }}
  .fig .pair div i {{ height: 15px; border-radius: 2px; }}
  .fig .pair p {{ font-size: 12px; }}
  .fig .pair p b {{ font-size: 23px; }}
  .fig .beside {{ grid-template-columns: minmax(0, 1fr); }}
  .fig .beside + .beside {{ margin-top: 22px; }}
  .fig table.checks col:first-child {{ width: 104px; }}
  .fig table.checks th.r {{ font-size: 11px; }}
  .fig table.checks td, .fig table.checks th:not(.r, .g, .r0) {{ padding-left: 10px; }}
  .fig table.checks .mhead {{ font-size: 12px; }}
  .fig table.checks .mhead b {{ font-size: 16px; }}
  .fig table.checks .mhead b small {{ font-size: 11px; }}
  .fig .cols.keep {{ gap: 14px; }}
  .fig .cols.four {{ grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }}
  .fig .cols.quotes {{ grid-template-columns: minmax(0, 1fr) !important; }}
  .fig .xyb:not(.names, .wide, .lines) .xy {{ margin-right: 30px; margin-left: 28px; }}
  .fig .tests {{ gap: 10px; }}
  .fig .tests .mname {{ gap: 4px; font-size: 12px; }}
  .fig .sqs i {{ width: 6px; height: 6px; border-radius: 1px; }}
  .fig .sqs i.some {{ box-shadow: inset 0 0 0 1.3px {TEXT}; }}
}}
@container fig (max-width: 329.9px) {{
  .fig table.checks col:first-child {{ width: 92px; }}
  .fig table.checks td, .fig table.checks th:not(.r, .g, .r0) {{ padding-left: 6px; }}
  .fig .tests {{ gap: 10px 5px; }}
}}
@container fig (max-width: 479.9px) {{ .fig .pair .how {{ display: none; }} }}
@media (max-width: 600px) {{ .fig {{ padding: 18px 14px 20px; border-radius: 10px; }} .fig .nr {{ top: 21px; right: 14px; }} }}
@media (prefers-reduced-motion: reduce) {{ .fig [data-m] {{ transition: none; }} }}
.fig .never {{ display: none; }}
"""

# What `from_px` and `below_px` name
CSS += "".join(f"@container room (max-width: {w - 0.1}px) {{ .fig .from{w} {{ display: none; }} }}\n"
               f"@container room (min-width: {w}px) {{ .fig .below{w} {{ display: none; }} }}\n" for w in range(STEP, WIDEST + 1, STEP))
# The scoreboard's two tables stand next to each other where a cell gets about 80 px: with more
# models that takes a wider page
CSS += "".join(f"""@container fig (min-width: {120 + 2 * 80 * n}px) {{
  .fig .boards.m{n} {{ grid-template-columns: calc(50% + 46px) minmax(0, 1fr); gap: 12px; }}
  .fig .boards.m{n} th.r, .fig .boards.m{n} th.r0 {{ width: 104px; }}
  .fig .boards.m{n} .second th.r, .fig .boards.m{n} .second th.r0 {{ display: none; }}
}}
""" for n in range(1, 7))

JS = """
{
  // One tooltip for all marks: on hover, on keyboard focus and on a tap
  const box = document.createElement("div");
  box.id = "tip";
  document.body.append(box);
  const hide = () => { box.style.opacity = 0; };
  const show = (e) => {
    const mark = e.target.closest?.("[data-tip]");
    if (!mark) return hide();
    const [title, facts] = JSON.parse(mark.dataset.tip);
    const head = document.createElement("b"), list = document.createElement("dl");
    head.textContent = title;
    for (const [name, value] of facts) {
      const dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = name;
      dd.textContent = value;
      list.append(dt, dd);
    }
    box.replaceChildren(head, list);
    const at = mark.getBoundingClientRect(), w = box.offsetWidth, h = box.offsetHeight;
    box.style.left = Math.max(8, Math.min(innerWidth - w - 8, at.left + at.width / 2 - w / 2)) + "px";
    box.style.top = (at.top - h - 10 < 8 ? at.bottom + 10 : at.top - h - 10) + "px";
    box.style.opacity = 1;
  };
  for (const kind of ["pointerover", "focusin", "click"]) document.addEventListener(kind, show);
  addEventListener("scroll", hide, {passive: true});
  // A model's name in a legend dims the other models of that figure
  for (const name of document.querySelectorAll(".fig button.k")) {
    const fig = name.closest(".fig");
    const only = (on) => {
      fig.classList.toggle("focus", on);
      for (const el of fig.querySelectorAll("[data-m]")) el.classList.toggle("on", on && el.dataset.m === name.dataset.m);
    };
    name.addEventListener("pointerenter", () => only(true));
    name.addEventListener("focus", () => only(true));
    name.addEventListener("pointerleave", () => only(false));
    name.addEventListener("blur", () => only(false));
  }
}
"""


def css(fonts: str) -> str:
    """The figures' CSS; `fonts` is the path from the page to the folder with inter.woff2."""
    return CSS.replace("{fonts}", fonts)
