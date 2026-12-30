"""Fractal trees in quarter blocks: any size, and one more shoot for every session of a run.

A species turns the number of sessions and a seed into shapes, in its own coordinates (y up, the soil at 0). draw()
scales them to a size in characters and leaves out what is too small to see there. Every shoot has random numbers
of its own, so the tree of n + 1 sessions is the tree of n with something added, and every seed gives another tree.

This module only draws. Which tree a task has, and where there is room for it, is in tasktree.py.
"""
from __future__ import annotations

import math
import random

TAU = math.tau

# Colours are xterm-256 numbers, dark to light. Tones differ in brightness, not only in hue.
RAMPS = {
    "bark": (59, 94, 137, 180),
    "grey": (238, 242, 246, 251),
    "green": (22, 65, 71, 114, 157),
    "pine": (23, 29, 72, 115, 158),
    "willow": (58, 64, 107, 149, 192),
    "pink": (96, 132, 175, 218, 225),
    "gold": (94, 136, 178, 221, 229),
    "rust": (94, 130, 172, 215, 223),
    "blue": (24, 31, 74, 117, 159),
    "white": (102, 146, 189, 231, 231),
    "clay": (95, 131, 173, 216),
    "glaze": (24, 25, 67, 110),
    "slate": (236, 239, 243, 248),
    "moss": (22, 64, 107, 149),
}


def rnd(seed, *key) -> random.Random:
    return random.Random("/".join(map(str, (seed, *key))))


def easing(x: float, k: float) -> float:
    return 1 - math.exp(-x / k)


class Scene:
    """Shapes in drawing order. Each is (kind, box, data)."""

    def __init__(self, dot=0.0):
        self.shapes, self.dot, self.lights = [], dot, []

    def room(self, x, y, dots):
        """Whether a detail at x, y stays `dots` dots away from the others; small pictures get fewer."""
        if any((x - u) ** 2 + (y - v) ** 2 < (dots * self.dot) ** 2 for u, v in self.lights):
            return False
        self.lights.append((x, y))
        return True

    def disc(self, x, y, r, ramp, tone, ry=None, minpx=0.0):
        ry = r if ry is None else ry
        self.shapes.append(("disc", (x - r, y - ry, x + r, y + ry), (x, y, r, ry, ramp, tone, minpx)))

    def limb(self, pts, r0, r1, ramp="bark", tone=2, power=1.0, minpx=0.55, keep=False):
        """A tapering line through `pts`, lit from the upper left. `minpx`: its least radius in dots."""
        n = max(1, len(pts) - 1)
        if not keep and max(r0, r1) < self.dot * .62 and ramp in ("bark", "grey"):
            return                      # a twig too thin for this size
        for i in range(n):
            (xa, ya), (xb, yb) = pts[i], pts[min(i + 1, len(pts) - 1)]
            ra = r0 + (r1 - r0) * (i / n) ** power
            rb = r0 + (r1 - r0) * ((i + 1) / n) ** power
            r = max(ra, rb)
            self.shapes.append(("seg", (min(xa, xb) - r, min(ya, yb) - r, max(xa, xb) + r, max(ya, yb) + r),
                                (xa, ya, xb, yb, ra, rb, ramp, tone, minpx)))

    def poly(self, pts, ramp, tone, tone2=None):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        self.shapes.append(("poly", (min(xs), min(ys), max(xs), max(ys)), (pts, ramp, tone, tone2)))

    def puff(self, x, y, rx, ry, ramp, seed, lumps=7, bright=0.0):
        """A cloud of leaves: smaller copies of itself around a flat ellipse, lit from above."""
        rng = rnd(seed, "puff")
        parts = [(0.0, 0.0, 0.74)]
        for i in range(lumps):
            a = math.pi * (i + 0.5) / lumps + rng.uniform(-.16, .16)
            parts.append((math.cos(a) * .66, math.sin(a) * .5 - .1, rng.uniform(.30, .46)))
        box = (x - rx * 1.15, y - ry * 1.1, x + rx * 1.15, y + ry * 1.15)
        self.shapes.append(("puff", box, (x, y, rx, ry, ramp, parts, bright, rng.random() * 99)))

    def box(self, skip=()):
        b = [s[1] for s in self.shapes if s[0] not in skip]
        return min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)


def pot(s: Scene, w: float, ramp="clay", kind="tray", x=0.0):
    """The soil line is y = 0. `w` is half the width."""
    h = w * (.42 if kind == "tray" else .95)
    foot = w * .09
    if kind == "tray":
        s.poly([(x - w * .7, -h - foot), (x - w * .45, -h - foot), (x - w * .45, -h), (x - w * .7, -h)], ramp, 0)
        s.poly([(x + w * .7, -h - foot), (x + w * .45, -h - foot), (x + w * .45, -h), (x + w * .7, -h)], ramp, 0)
        s.poly([(x - w * .92, -h * .3), (x + w * .92, -h * .3), (x + w * .76, -h), (x - w * .76, -h)], ramp, 2, 1)
    else:
        s.poly([(x - w * .8, -h * .3), (x + w * .8, -h * .3), (x + w * .52, -h), (x - w * .52, -h)], ramp, 2, 1)
    s.poly([(x - w, 0), (x + w, 0), (x + w, -h * .32), (x - w, -h * .32)], ramp, 3, 2)
    s.disc(x, 0, w * .8, "moss", 1, ry=w * .1)
    s.disc(x - w * .35, w * .01, w * .3, "moss", 2, ry=w * .09)


# --------------------------------------------------------------------------- drawing

def noise(x, y, z=0.0):
    """Cheap and smooth, from -1 to 1."""
    return (math.sin(x * 1.7 + z) * math.cos(y * 2.3 - z) + math.sin(x * 3.9 - y * 3.1 + z * 2) * .6) / 1.6


def paint(scene: Scene, frame, w: int, h: int, detail: float):
    """The scene as h rows of w samples: a colour number or 0. `frame`: x0, y0, x1, y1 of the
    picture. `detail`: samples per dot, so that thin lines stay one dot wide."""
    x0, y0, x1, y1 = frame
    sx, sy = w / (x1 - x0), h / (y1 - y0)
    px = detail / sy
    out = [[0] * w for _ in range(h)]
    for kind, (bx0, by0, bx1, by1), d in scene.shapes:
        grow = px * 1.2
        ca, cb = max(0, int((bx0 - grow - x0) * sx)), min(w, int((bx1 + grow - x0) * sx) + 1)
        ra, rb = max(0, int((y1 - by1 - grow) * sy)), min(h, int((y1 - by0 + grow) * sy) + 1)
        for r in range(ra, rb):
            y = y1 - (r + .5) / sy
            row = out[r]
            for c in range(ca, cb):
                x = x0 + (c + .5) / sx
                if kind == "seg":
                    xa, ya, xb, yb, r0, r1, ramp, tone, minpx = d
                    dx, dy = xb - xa, yb - ya
                    q = dx * dx + dy * dy
                    t = 0.0 if q == 0 else max(0.0, min(1.0, ((x - xa) * dx + (y - ya) * dy) / q))
                    ex, ey = x - xa - dx * t, y - ya - dy * t
                    rr = r0 + (r1 - r0) * t
                    wide = max(rr, px * minpx)
                    if ex * ex + ey * ey <= wide * wide:
                        lit = (ex * -.8 + ey * .6) / wide if rr > px * .9 else 0
                        k = tone + (1 if lit > .35 else -1 if lit < -.35 else 0)
                        ks = RAMPS[ramp]
                        row[c] = ks[max(0, min(len(ks) - 1, k))]
                elif kind == "disc":
                    cx, cy, rx, ry, ramp, tone, minpx = d
                    rx, ry = max(rx, px * minpx), max(ry, px * minpx)
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                        row[c] = RAMPS[ramp][tone]
                elif kind == "puff":
                    cx, cy, rx, ry, ramp, parts, bright, z = d
                    u, v = (x - cx) / rx, (y - cy) / ry
                    best = None
                    for pu, pv, pr in parts:
                        q = ((u - pu) / pr) ** 2 + ((v - pv) / (pr * 1.15)) ** 2
                        if q <= 1 and v > -.52 + .10 * noise(u * 4, 0, z):
                            lit = (v - pv) / pr * .55 - (u - pu) / pr * .22 + v * .75
                            best = lit if best is None else max(best, lit)
                    if best is not None:
                        ks = RAMPS[ramp]
                        k = 1.75 + best * 1.75 + bright + noise(u * 5, v * 4, z) * .55
                        row[c] = ks[max(0, min(len(ks) - 1, int(k)))]
                else:
                    pts, ramp, tone, tone2 = d
                    inside = False
                    j = len(pts) - 1
                    for i in range(len(pts)):
                        (xi, yi), (xj, yj) = pts[i], pts[j]
                        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                            inside = not inside
                        j = i
                    if inside:
                        k = tone
                        if tone2 is not None and x > bx0 + (bx1 - bx0) * .66:
                            k = tone2
                        row[c] = RAMPS[ramp][k]
    return out


QUAD = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"


def cells(scene: Scene, cols: int, rows: int, frame, fill=.42):
    """Shapes become characters: rows of (character, foreground, background); 0 is no colour."""
    ax = 3 if cols * rows < 1200 else 2 if cols * rows < 4000 else 1
    ay = ax * 2                                      # samples per dot; a cell has 2 x 2 dots, and they are tall
    pic = paint(scene, frame, cols * 2 * ax, rows * 2 * ay, ay * .75)
    out = []
    for r in range(rows):
        line = []
        for c in range(cols):
            got = []
            for q in range(4):
                gx, gy = (c * 2 + q % 2) * ax, (r * 2 + q // 2) * ay
                n = {}
                for yy in range(gy, gy + ay):
                    for v in pic[yy][gx:gx + ax]:
                        if v:
                            n[v] = n.get(v, 0) + 1
                got.append(max(n, key=n.get) if sum(n.values()) >= fill * ax * ay else 0)
            on = [v for v in got if v]
            if not on:
                line.append((" ", 0, 0))
                continue
            rank = sorted(set(on), key=lambda v: (-on.count(v), v))
            if 0 in got or len(rank) == 1:
                line.append((QUAD[sum(1 << i for i, v in enumerate(got) if v)], rank[0], 0))
            else:
                a, b = rank[:2]
                mask = sum(1 << i for i, v in enumerate(got) if v == a or v != b and near(v, a, b))
                line.append((QUAD[mask], a, b if mask != 15 else 0))
        out.append(line)
    return out


def rgb(n):
    if n >= 232:
        return (8 + 10 * (n - 232),) * 3
    n -= 16
    lv = (0, 95, 135, 175, 215, 255)
    return lv[n // 36], lv[n // 6 % 6], lv[n % 6]


def near(v, a, b):
    d = [sum((p - q) ** 2 for p, q in zip(rgb(v), rgb(o))) for o in (a, b)]
    return d[0] <= d[1]


def fit(box, cols, rows, ratio=2.0):
    """The frame with the shape of the terminal area around `box`, standing on its lower edge."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    need = max(w / cols, h / (rows * ratio))
    fw, fh = need * cols, need * rows * ratio
    mid = (x0 + x1) / 2
    return mid - fw / 2, y0, mid + fw / 2, y0 + fh


# --------------------------------------------------------------------------- styles

def curve(x, y, a, length, bend, steps=8, lift=0.0):
    """Points of a branch: it starts towards `a`, turns by `bend` in all, and by `lift` upwards."""
    pts = [(x, y)]
    for i in range(steps):
        a += bend / steps
        a += (math.pi / 2 - a) * lift / steps
        x += math.cos(a) * length / steps
        y += math.sin(a) * length / steps
        pts.append((x, y))
    return pts, a


def along(pts, t):
    f = max(0.0, min(1.0, t)) * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    (xa, ya), (xb, yb) = pts[i], pts[i + 1]
    return xa + (xb - xa) * (f - i), ya + (yb - ya) * (f - i), math.atan2(yb - ya, xb - xa)


def blossom(s, x, y, r, ramp="pink"):
    if s.room(x, y * .5, 3.4):
        s.disc(x, y, r, ramp, 3, minpx=.6)


def tips_fractal(s, x, y, a, length, r, depth, q, leaf, spread=.45, ratio=.72, wood="bark", keep=False):
    pts, a2 = curve(x, y, a, length, q.uniform(-.25, .25), 4)
    s.limb(pts, r, r * .7, wood, 2, minpx=.5, keep=keep)
    x, y = pts[-1]
    if depth == 0:
        leaf(x, y, a2)
        return
    for sd in (-1, 1):
        tips_fractal(s, x, y, a2 + sd * spread * q.uniform(.75, 1.25), length * ratio * q.uniform(.88, 1.1),
                     r * .7, depth - 1, q, leaf, spread, ratio, wood)


def crowned(s, n, seed, trunk_x, prim, pads, top, thick, side0, ramp, state, flat=.5, sweep=0):
    """The branches and leaf pads of `pine` and `windswept`. sweep: every pad is drawn out to that side."""
    order = []
    for k, (y, sd, born) in enumerate(prim):
        mine = [p for p in pads if p[0] == k]
        r = rnd(seed, "prim", k)
        low = 1 - y / (top + .5)
        reach = (.34 + .30 * len(mine) ** .72) * (.62 + .62 * low) * r.uniform(.78, 1.22)
        if sweep:
            reach *= 1.25 if sd == sweep else .55
        pts, _ = curve(trunk_x(y), y, math.pi / 2 - sd * r.uniform(1.0, 1.25), reach, -sd * r.uniform(.25, .5), 7)
        if sweep and sd != sweep:
            pts, _ = curve(trunk_x(y), y, math.pi / 2 - sd * .9, reach, sweep * 1.4, 7)
        s.limb(pts, thick * (.28 + .30 * low), .018, power=.8, keep=n < 12)
        for _, place, b in mine:
            q = rnd(seed, "pad", k, place)
            t = 1 - place * .80 / max(2.6, len(mine) - .2)
            x, yy, a = along(pts, t)
            size = (.235 + .085 * easing(n - b, 9)) * (1 - .03 * place) * q.uniform(.9, 1.12)
            up = .06 + q.uniform(-.01, .03)
            if place:                                # a side branch, so that the pads stand apart
                rise = (.21 if place % 2 else -.10) * q.uniform(.8, 1.2)
                twig = [(x, yy), (x + sd * .05, yy + rise * .5), (x + sd * .07, yy + rise)]
                s.limb(twig, thick * .16, .012)
                yy += rise
            order.append((x + (sd or 1) * .05, yy + up, size * 1.12, size * flat * 1.1, ("pad", k, place)))
    return order


def leafy(s, order, seed, ramp, state, lumps=7, bloom="pink"):
    order.sort(key=lambda p: p[1])
    for x, y, rx, ry, key in order:
        q = rnd(seed, "leaf", *key)
        if state == "stuck" and q.random() < .62:
            for _ in range(3):
                pts, _ = curve(x, y - ry * .5, q.uniform(.5, 2.6), rx * .9, q.uniform(-.6, .6), 4)
                s.limb(pts, .018, .008)
            continue
        s.puff(x, y, rx, ry, ramp, f"{seed}{key}", lumps)
        if state == "finished":
            for _ in range(5):
                u = q.uniform(-.8, .8)
                blossom(s, x + rx * u, y + ry * q.uniform(-.3, .75) * (1 - u * u * .6), .035, bloom)


def shoots(n, side0, slow, step, first=.40, one_side=0):
    """Which branch each session grows: a new one up the trunk, or one more pad on the least grown."""
    prim, pads = [], []
    for i in range(n + 1):
        if i == 0 or len(prim) < 1.6 + i / slow:
            k = len(prim)
            sd = side0 * (1 if k % 2 else -1) if not one_side else one_side * (-1 if k % 4 == 1 else 1)
            prim.append((first + step * k * (1 - .02 * k), sd, i))
            pads.append((k, 0, i))
        else:
            load = [sum(1 for p in pads if p[0] == k) * (1 + .20 * k) + k * .1 for k in range(len(prim))]
            k = load.index(min(load))
            pads.append((k, sum(1 for p in pads if p[0] == k), i))
    return prim, pads


def pine(n, seed, state, dot=0.0, area=9e9):
    """Leaf pads on a curved trunk, the classic bonsai. A session adds a pad; pads grow with age."""
    s, rng = Scene(dot), rnd(seed, "cloud")
    side0, amp, ph = rng.choice((-1, 1)), rng.uniform(.10, .26), rng.uniform(-.5, .5)
    prim, pads = shoots(n, side0, rng.uniform(5.4, 7.4), rng.uniform(.25, .33), rng.uniform(.32, .52))
    slant, top = rng.uniform(-.16, .16), prim[-1][0] + rng.uniform(.30, .44)

    def tx(y):
        return side0 * amp * (math.sin(y * 2.5 + ph) / (1 + .25 * y * y / 2) - math.sin(ph)) + slant * y
    thick = .080 + .052 * math.sqrt(n / 5)
    pot(s, .42 + .17 * math.sqrt(n / 5), "clay")
    for a in (-1, -.4, .5, 1.1):
        s.limb([(tx(.12), .1), (a * thick * 1.9, 0)], thick * .5, thick * .3)
    order = crowned(s, n, seed, tx, prim, pads, top, thick, side0, "green", state)
    s.limb([(tx(top * i / 26), top * i / 26) for i in range(27)], thick, .03, power=.8, keep=True)
    crown = .28 + .10 * easing(n, 9)
    order.append((tx(top), top + .06, crown * 1.1, crown * .70, ("crown",)))
    if n > 5:
        order.append((tx(top) - side0 * .24, top - .1, crown * .8, crown * .42, ("crown2",)))
    if n > 16:
        order.append((tx(top) + side0 * .26, top - .07, crown * .75, crown * .42, ("crown3",)))
    leafy(s, order, seed, "green", state)
    return s


def windswept(n, seed, state, dot=0.0, area=9e9):
    """Bent by the wind: the trunk leans, every branch flees to one side, and leaves fly off."""
    s, rng = Scene(dot), rnd(seed, "wind")
    sd, lean = rng.choice((-1, 1)), rng.uniform(.30, .42)
    prim, pads = shoots(n, sd, 6.5, rng.uniform(.20, .27), rng.uniform(.38, .56), one_side=sd)
    top = prim[-1][0] + .26

    def tx(y):
        return sd * (lean * y + .16 * y * y / (1 + .35 * y) - .20)
    thick = .080 + .050 * math.sqrt(n / 5)
    pot(s, .46 + .17 * math.sqrt(n / 5), "glaze")
    for a in (-2.6, -1.3, .8):
        s.limb([(tx(.13), .12), (tx(0) + sd * a * thick, 0)], thick * .5, thick * .3)
    order = crowned(s, n, seed, tx, prim, pads, top, thick, sd, "rust", state, .34, sweep=sd)
    s.limb([(tx(top * i / 26), top * i / 26) for i in range(27)], thick, .025, power=.85, keep=True)
    crown = .26 + .09 * easing(n, 9)
    order.append((tx(top) + sd * .16, top + .04, crown * 1.35, crown * .46, ("crown",)))
    if n > 8:
        order.append((tx(top) + sd * .42, top - .08, crown * 1.1, crown * .36, ("crown2",)))
    leafy(s, order, seed, "rust", state, 5, "white")
    right = max(sd * p[0] + p[2] for p in order)
    for i in range(min(12, 2 + n // 4)):              # leaves in the wind
        q = rnd(seed, "fly", i)
        s.disc(sd * right * q.uniform(.75, 1.12), top * q.uniform(.12, .55), .028, "rust", 3, minpx=.55)
    return s


def cherry(n, seed, state, dot=0.0, area=9e9):
    """The textbook fractal: every branch forks in two, down to the blossom. A session forks one more."""
    s, rng = Scene(dot), rnd(seed, "lace")
    lean = rng.uniform(-.12, .12)
    nodes = {1: (0.0, 0.0, math.pi / 2 + lean, .80, None)}   # children of i: 2i and 2i + 1
    tips, out = [1], []
    for i in range(n + 1):
        tip = max(tips, key=lambda t: nodes[t][3] * rnd(seed, "pick", t).uniform(.92, 1.08))
        tips.remove(tip)
        x, y, a, ln, _ = nodes[tip]
        q = rnd(seed, "node", tip)
        pts, a2 = curve(x, y, a, ln, q.uniform(-.4, .4), 6, .34)
        out.append((tip, pts, ln))
        x, y = pts[-1]
        wide = q.uniform(.40, .56)
        big = q.choice((0, 1))
        for sd in (0, 1):
            k = tip * 2 + sd
            turn = (wide if sd else -wide) * (.85 if sd == big else 1.15)
            nodes[k] = (x, y, a2 + turn, ln * (.86 if sd == big else .80) * q.uniform(.95, 1.05), tip)
            tips.append(k)
    pot(s, .34 + .17 * math.sqrt(n / 5), "glaze")
    load = {}
    for t in tips:
        k = t
        while k:
            load[k] = load.get(k, 0) + 1
            k //= 2
    unit = .024
    foot = unit * load[1] ** .56 * 1.2
    for a in (-1, 1):
        s.limb([(a * foot * 1.7, .02), (0, foot * 1.5)], foot * .3, foot * .6)
    puffs = []
    for t in sorted(tips):
        x, y, a, ln, _ = nodes[t]
        q = rnd(seed, "tip", t)
        ends = []
        tips_fractal(s, x, y, a, ln * .46, unit, 2, q, lambda lx, ly, la: ends.append((lx, ly)),
                     keep=n < 4 or state == "stuck" and area > 500)
        puffs.append((t, ends, ln, q))
    for tip, pts, ln in out:
        r = unit * load[tip] ** .56
        s.limb(pts, r * (1.15 if tip == 1 else 1), unit * max(load[tip * 2], load[tip * 2 + 1]) ** .56,
               keep=load[tip] > n * .16 or n < 9 or state == "stuck" and area > 500)
    for t, ends, ln, q in sorted(puffs, key=lambda p: p[1][0][1]):
        for lx, ly in ends:
            if state == "stuck" and q.random() < .85:
                continue
            r = (.13 + .12 * ln) * q.uniform(.8, 1.2)
            s.puff(lx, ly, r, r * .82, "pink", f"{seed}{t}{lx:.3f}", 5, .35)
            if state == "finished":
                blossom(s, lx + r * .2, ly + r * .2, .03, "white")
    if state == "finished":                             # petals fall only when the run has finished
        top = max(p[1][0][1] for p in puffs)
        far = max(abs(p[1][0][0]) for p in puffs) + .15
        for i in range(min(16 + n, 5 + int(area / 22))):
            q = rnd(seed, "petal", i)
            x, y = q.uniform(-far, far), top * q.uniform(.06, .80)
            if s.room(x, y * .6, 2.5):
                s.disc(x, y, .024, "pink", q.choice((3, 3, 4)), minpx=.62)
        for i in range(9):                            # some lie on the soil
            q = rnd(seed, "fallen", i)
            s.disc(q.uniform(-.3, .3) * math.sqrt(n / 5 + .4), .015, .024, "pink", 3, minpx=.6)
    return s


def squares(n, seed, state, dot=0.0, area=9e9):
    """The Pythagoras tree: on every square stand two smaller ones. A session adds six."""
    s, rng = Scene(dot), rnd(seed, "pyth")
    base = rng.uniform(.66, .74)
    pot(s, .92, "slate")
    queue, done = [(-.5, 0.0, .5, 0.0, 0, "r")], []
    for i in range(1 + 6 * (n + 1)):
        queue.sort(key=lambda q: (-round((q[2] - q[0]) ** 2 + (q[3] - q[1]) ** 2, 4), q[5]))
        xa, ya, xb, yb, d, key = queue.pop(0)
        dx, dy = xb - xa, yb - ya
        tall = 1.7 if d == 0 else 1.12
        p3, p4 = (xb - dy * tall, yb + dx * tall), (xa - dy * tall, ya + dx * tall)
        q = rnd(seed, key)
        t = base if d % 2 == 0 else math.pi / 2 - base
        t += q.uniform(-.09, .09)
        ux, uy = p3[0] - p4[0], p3[1] - p4[1]
        c, sn = math.cos(t), math.sin(t)
        px, py = p4[0] + (ux * c - uy * sn) * c, p4[1] + (uy * c + ux * sn) * c
        done.append(([(xa, ya), (xb, yb), p3, p4], (p4, (px, py), p3), d, key))
        queue += [(p4[0], p4[1], px, py, d + 1, key + "l"), (px, py, p3[0], p3[1], d + 1, key + "r")]
    looks = [("bark", 2), ("bark", 2), ("bark", 3), ("rust", 2), ("gold", 2), ("gold", 3), ("gold", 4)]
    if n > 3:
        looks = [("bark", 2), ("bark", 2), ("bark", 3), ("rust", 1), ("rust", 2), ("gold", 2), ("gold", 3), ("gold", 4)]
    for sq, tri, d, key in done:
        u = rnd(seed, "tone", key).random()
        ramp, tone = looks[min(len(looks) - 1, d)]
        if state == "stuck" and d > 3:
            ramp, tone = "grey", 0 if u < .5 else 1
        elif state == "finished" and d > 4 and u < .4:
            ramp, tone = "white", 3
        s.poly(sq, ramp, tone, max(0, tone - 1) if d < 3 else None)
        s.poly(list(tri), ramp, max(0, tone - 1))
    return s


GAP = .13               # curls that are closer look crowded
_CURLS: dict = {}        # of a seed: its curls so far. Finding room for one takes time, so it is done once


def spiral(n, seed, state, dot=0.0, area=9e9):
    """Branches that roll up into spirals, after Klimt's Tree of Life. A session adds a spiral."""
    s, rng = Scene(dot), rnd(seed, "curl")
    first = rng.choice((-1, 1))

    def roll(x, y, a, size, sd, stem=.55):
        """A stem that bends the other way a little, then 1.6 turns that close up."""
        pts = [(x, y)]
        for i in range(12):
            a -= sd * .055
            x, y = x + math.cos(a) * size * stem / 12, y + math.sin(a) * size * stem / 12
            pts.append((x, y))
        steps, turns = 44, 1.65 if size > .85 else 1.2
        for i in range(steps):
            r = size * .30 * (1 - .80 * i / steps)
            da = TAU * turns / steps
            a += sd * da
            x, y = x + math.cos(a) * r * da, y + math.sin(a) * r * da
            pts.append((x, y))
        return pts
    curls, near_by = _CURLS.setdefault(seed, ([], {}))       # the points that are taken, by where they are

    def take(pts):
        for u, v in pts[len(curls) % 2::2]:
            near_by.setdefault((u // GAP, v // GAP), []).append((u, v))

    def gap(pts):
        """How far `pts` stay away from what is there, up to GAP."""
        return min((math.dist((u, v), other) for u, v in pts for i in (-1, 0, 1) for j in (-1, 0, 1)
                    for other in near_by.get((u // GAP + i, v // GAP + j), ())), default=GAP)
    if not curls:
        stem = roll(0, 0, math.pi / 2 + first * .12, 1.3, -first, 1.0)
        take(stem)
        curls.append((stem, 1.3, -first, 0))
    for i in range(len(curls), n + 2):
        best = None
        for c in range(48):
            q = rnd(seed, "cand", i, c)
            p = q.randrange(len(curls))
            pts, size, sd, lvl = curls[p]
            at = q.randint(5 if p else 8, 20)
            x, y = pts[at]
            a = math.atan2(y - pts[at - 1][1], x - pts[at - 1][0])
            sz = max(.56, min(size, 1.15) * q.uniform(.62, 1.0))
            turn = q.choice((-1, 1))
            new = roll(x, y, a + turn * q.uniform(.3, .8), sz, turn if q.random() < .7 else -turn)
            deep = min(v for _, v in new) < .42
            score = sz * .5 + min(GAP, gap(new[9::4])) * 7 - 3 * deep - .13 * abs(new[-1][0]) - .10 * new[-1][1]
            if best is None or score > best[0]:
                best = score, new, sz, turn, lvl + 1
        _, new, sz, sd, lvl = best
        take(new)
        curls.append((new, sz, sd, lvl))
    fits = max(4, int(area / 26))                     # what a small picture can't show as a spiral ...
    curls = curls[:min(n, fits) + 2]
    pot(s, .42 + .12 * math.sqrt(n / 5), "slate")
    base = .055 + .024 * math.sqrt(n)
    for a in (-1, 1):
        s.limb([(a * base * 2.2, 0), (0, base * 1.6)], base * .4, base * .6, "gold", 1)
    for i, (pts, size, sd, lvl) in sorted(enumerate(curls), key=lambda c: -c[1][3]):
        if size * .30 < 4.6 * dot:                    # no room to roll up twice: one turn
            pts = pts[:36] if size * .30 > 2.2 * dot else pts[:32]
        r = base if i == 0 else base * .62 * (size / 1.15) ** 1.3 / (1 + .25 * lvl)
        bare = state == "stuck" and rnd(seed, "eye", i).random() < .7
        s.limb(pts, r, .012, "grey" if bare else "gold", 2 if lvl % 2 == 0 else 1, power=.42, minpx=.5, keep=True)
        if not bare:
            won = state == "finished"
            s.disc(*curls[i][0][-1], size * (.10 if won else .055), "pink" if won else ("blue", "white", "blue")[i % 3],
                   3, minpx=1.0 if won else .75)
        if state == "finished":
            for at in (4, 8, 12) if area > 700 else (8,):
                (x, y), (u, v) = pts[at], pts[at + 1]
                k = math.hypot(u - x, v - y) or 1
                s.disc(x - (v - y) / k * sd * .09, y + (u - x) / k * sd * .09, .035, "white", 3, minpx=.6)
    for i in range(n - fits if state != "stuck" else 0):                         # ... hangs beside a stem as a light
        for c in range(12):
            q = rnd(seed, "light", i, c)
            pts, size, sd, lvl = curls[q.randrange(len(curls))]
            x, y = pts[q.randint(4, 13)]
            x, y = x + q.uniform(-3, 3) * dot, y + q.uniform(-.2, 2.2) * dot
            if y > .3 and s.room(x, y * .6, 3):
                s.disc(x, y, .02, "blue" if i % 3 else "white", 3, minpx=.6)
                break
    return s


def willow(n, seed, state, dot=0.0, area=9e9):
    """A weeping willow. A session adds a limb with its curtain; older strands hang lower."""
    s, rng = Scene(dot), rnd(seed, "willow")
    lean = rng.choice((-1, 1)) * rng.uniform(.08, .32)
    h = 1.0 + .70 * easing(n, 14)
    trunk, _ = curve(0, 0, math.pi / 2 + lean, h, -lean * 2.6, 12)
    thick = .065 + .034 * math.sqrt(n / 4)
    pot(s, .40 + .15 * math.sqrt(n / 5), "glaze")
    for a in (-1, 1):
        s.limb([(a * thick * 2.1, 0), (0, thick * 1.8)], thick * .4, thick * .6, "grey")
    limbs = []
    for i in range(n + 2):
        q = rnd(seed, "limb", i)
        sd = 1 if (i % 2) ^ (lean > 0) else -1
        t = 1 - .42 * ((i * .618) % 1) * easing(i, 4)
        x, y, _ = along(trunk, t)
        out = (i * .755) % 1                          # 0: steep and short, 1: far out
        reach = (.40 + .42 * easing(n - i, 12) + .30 * easing(n, 20)) * (.55 + .55 * out)
        pts, _ = curve(x, y, math.pi / 2 - sd * (.12 + .75 * out), reach, -sd * (1.9 - .5 * out), 9)
        limbs.append((out, i, pts, q))
    for out, i, pts, q in limbs:
        s.limb(pts, thick * .40, .015, "grey", 1, power=.7)
    s.limb(trunk, thick, thick * .5, "grey", 2)
    for out, i, pts, q in sorted(limbs, key=lambda m: (m[1] % 3 == 1, m[0])):
        dark = i % 3 == 2
        for k in range(7):
            t = .06 + .94 * k / 6
            x, y, _ = along(pts, t)
            if state == "stuck" and q.random() < .72:
                continue
            drop = min(y - .12, (.40 + .75 * easing(n - i, 10)) * q.uniform(.55, 1.1) * (.6 + .4 * t))
            sway = q.uniform(-.04, .04) + (.08 if pts[-1][0] > pts[0][0] else -.08)
            line = [(x + sway * math.sin(j / 9 * 2.6), y + .02 - drop * j / 9) for j in range(10)]
            tone = q.choice((1, 2, 2, 3)) - dark
            for j in range(9):                        # lighter at the top, where the sun is
                k2 = max(0, min(4, tone + (1 if j < 2 else 0)))
                s.limb(line[j:j + 2], .034 - .0025 * j, .032 - .0025 * j, "willow", k2, minpx=.5)
            for j in range(2, 10, 2):
                lx, ly = line[j]
                s.disc(lx + q.choice((-.035, .035)), ly, .020, "willow", min(4, max(0, tone + 1)), ry=.04)
            if state == "finished":
                blossom(s, *line[q.randrange(3, 9)], .04, "white")
    return s


def cut_up(units, cuts, seed):
    """Sierpinski, one cut at a time: the largest triangle left becomes three, around a hole.
    A unit is (apex x, apex y, half width, height, layer). Returns the triangles and the holes."""
    solid = [(w, f"{i}", (x, y, w, h, layer), 0) for i, (x, y, w, h, layer) in enumerate(units)]
    holes = []
    for _ in range(cuts):
        solid.sort(key=lambda t: (t[3], -t[0] * rnd(seed, "cut", t[1]).uniform(.6, 1.4)))
        w, key, (x, y, _, h, layer), depth = solid.pop(0)
        w, h = w / 2, h / 2
        holes.append((x, y - h, w, h, layer, depth))
        for i, (u, v) in enumerate(((x, y), (x - w, y - h), (x + w, y - h))):
            solid.append((w, key + "abc"[i], (u, v, w, h, layer), depth + 1))
    return solid, holes


def sierpinski_tree(s, seed, state, units, cuts, dot):
    """Draws the units, the back ones first and darker. The first hole of a unit is open, so that the
    trunk and the sky show; the smaller ones are in shade."""
    solid, holes = cut_up(units, cuts, seed)
    for layer in sorted({u[4] for u in units}):
        front = 1 if layer >= 0 else 0
        for x, y, w, h, l, depth in holes:
            if l == layer and depth:
                s.poly([(x - w, y), (x + w, y), (x, y - h)], "pine", 0 if depth == 1 else front)
        for w, key, (x, y, _, h, l), depth in solid:
            if l != layer:
                continue
            a, b, c = (x, y), (x - w, y - h), (x + w, y - h)
            if state == "stuck" and rnd(seed, "gone", key).random() < .5:
                s.poly([a, b, c], "grey", 0)
                continue
            s.poly([a, b, c], "pine", 2 + front)
            if w > 5 * dot:                           # a block is large enough for a lit and a shaded side
                s.poly([a, (x + w * .15, y - h), c], "pine", 1 + front)
            if h > 9 * dot or w > 7 * dot:
                k = min(.045 / h, .25)
                s.poly([(x - w * (1 - k), y - h * (1 - k)), (x + w * (1 - k), y - h * (1 - k)), c, b], "pine", 1)


def fir(n, seed, state, dot=0.0, area=9e9):
    """Tiers of Sierpinski triangles on a trunk. It starts as a few plain blocks. A session cuts the
    largest triangle into three, and now and then the tree gets another tier."""
    s, rng = Scene(dot), rnd(seed, "fir")
    tiers = 3 + (n > 6 and area > 200) + (n > 22 and area > 500)
    units, y, broad = [], 0.0, rng.uniform(.86, 1.14)
    for k in range(tiers):
        q = rnd(seed, "tier", k)
        units.append((0.0, y, (.40 + .20 * k) * broad * q.uniform(.90, 1.10), .56 + .07 * k, tiers - k))
        y -= (.43 + .06 * k) * q.uniform(.93, 1.08)
    low = units[-1][1] - units[-1][3]
    lift = .24 - low
    units = [(x, y + lift, w, h, l) for x, y, w, h, l in units]
    pot(s, .24 + .03 * tiers, "clay", "pot")
    s.limb([(0, 0), (0, lift - .1)], .05 + .014 * tiers, .025, keep=True)
    sierpinski_tree(s, seed, state, units, min(int(1.25 * n) - 1, 3 + int(area / 22)), dot)
    ends = [(x + sd * w * .95, y - h + .045) for x, y, w, h, _ in units for sd in (-1, 1)]
    fir_lights(s, ends if state == "finished" or area > 200 else [], lift, state, seed)
    return s


def fir_lights(s, ends, top, state, seed):
    """A few candles while it grows; all of them and a big star when it's finished."""
    if state == "stuck":
        return
    done = state == "finished"
    for i, (x, y) in enumerate(ends):
        if done or rnd(seed, "light", i).random() < .4:
            s.disc(x, y, .034 if done else .024, "gold", 4 if done and i % 2 else 3, minpx=.9 if done else .7)
    if done:
        s.disc(0, top + .05, .085, "gold", 3, minpx=1.6)
    s.disc(0, top + .05 if done else top + .02, .05 if done else .03, "gold", 4, minpx=1.0)


def stump(n, seed, state, dot=0.0, area=9e9):
    """What is left of a run in which no task was done, whatever grew there: a cut trunk with one new shoot."""
    s, q = Scene(dot), rnd(seed, "stump")
    w, h, sd = .30, q.uniform(.34, .50), q.choice((-1, 1))
    pot(s, .62)
    s.poly([(-w * 1.35, 0), (w * 1.35, 0), (w, h), (-w, h)], "bark", 2, 1)
    s.disc(0, h, w, "bark", 3, ry=w * .34)
    s.disc(0, h, w * .5, "bark", 1, ry=w * .14)
    s.limb([(sd * w, h * .4), (sd * w * 1.6, h * 1.1), (sd * w * 1.7, h * 1.7)], .03, .02, "green", 2, keep=True)
    s.disc(sd * w * 1.75, h * 1.85, .10, "green", 3, ry=.07, minpx=.7)
    return s


SPECIES = {make.__name__: make for make in (pine, cherry, fir, willow, windswept, squares, spiral)}


def frame_for(scene: Scene, n: int, cols: int, rows: int):
    """A young tree leaves room to grow, but the smaller the picture, the less."""
    x0, y0, x1, y1 = fit(scene.box(), cols, rows)
    room = 1.03 + .55 * math.exp(-(n - 1) / 5) * min(1.0, rows / 24)
    mid = (x0 + x1) / 2
    return mid - (x1 - x0) / 2 * room, y0, mid + (x1 - x0) / 2 * room, y0 + (y1 - y0) * room


def draw(species: str, n: int, cols: int, rows: int, seed: str, state: str = "growing"):
    """The tree of `n` sessions as rows of (character, foreground, background). `state`: "growing", "finished"
    (it blossoms, or its lights are on), "stuck" (it has lost leaves) or "stump" (the same for every species)."""
    n, make, area = max(1, n), stump if state == "stump" else SPECIES[species], cols * rows
    x0, _, x1, _ = frame_for(make(n, seed, state, 0.0, area), n, cols, rows)
    scene = make(n, seed, state, (x1 - x0) / cols / 2, area)     # now it knows how large a dot is
    return cells(scene, cols, rows, frame_for(scene, n, cols, rows))
