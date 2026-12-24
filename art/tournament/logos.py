"""Draw the five International Classic tournament logos from plain geometry.

The idea: a tournament is one trip around the bases. Every logo is an infield
diamond standing on a wide home plate that carries the words.
First Round reaches first base, Quarterfinals second, Semifinals third, and in
the Final the whole diamond and home plate turn gold.

Deterministic, no input images; the letters are drawn here as polygons.
DejaVu is only used for the captions on sheet.png.
"""

import os
from math import cos, hypot, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FONT = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "DejaVuSansCondensed-Bold.ttf"

# Palette of the team shields.
PAPER, FOREST, INK = "#fff8e8", "#062720", "#031c17"
GOLD, LIGHT_GOLD = "#fac200", "#ffe989"
TEAL, GREEN = "#46ccc1", "#106b4a"

MASTER = 4096          # drawing size; every output is an exact area average of it
NAMES = ("tournament", "round1", "quarterfinals", "semifinals", "final")
WORDS = {"round1": "FIRST ROUND", "quarterfinals": "QUARTERFINALS",
         "semifinals": "SEMIFINALS", "final": "FINAL"}
LIT = {"tournament": 4, "round1": 1, "quarterfinals": 2, "semifinals": 3, "final": 4}


# ---------------------------------------------------------------- geometry

def offset(points, d):
    """Grow (d > 0) or shrink a convex, clockwise-on-screen polygon by d."""
    n, lines = len(points), []
    for i in range(n):
        (x0, y0), (x1, y1) = points[i], points[(i + 1) % n]
        length = hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / length, -(x1 - x0) / length
        lines.append((nx, ny, nx * x0 + ny * y0 + d))
    result = []
    for i in range(n):
        a, b, c = lines[i - 1]
        p, q, r = lines[i]
        det = a * q - b * p
        result.append(((c * q - b * r) / det, (a * r - c * p) / det))
    return result


def diamond(cx, cy, r):
    return [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]


class Art:
    """Colour layer plus silhouette, both in a 100 x 100 space."""

    def __init__(self, mono=False):
        self.k = MASTER / 100
        self.mono = mono
        self.ink = Image.new("RGB", (MASTER, MASTER), INK)
        self.body = Image.new("L", (MASTER, MASTER), 0)
        self.draw = ImageDraw.Draw(self.ink)
        self.solid = ImageDraw.Draw(self.body)

    def px(self, points):
        return [(round(x * self.k), round(y * self.k)) for x, y in points]

    def poly(self, points, color):
        self.draw.polygon(self.px(points), fill=color)

    def disc(self, x, y, r, color):
        self.draw.ellipse(self.px([(x - r, y - r), (x + r, y + r)]), fill=color)

    def outline(self, points, width=1.9):
        """Dark keyline that is part of the silhouette."""
        grown = self.px(offset(points, width))
        self.draw.polygon(grown, fill=INK)
        self.solid.polygon(grown, fill=255)

    def plate(self, points, fill, rim=LIGHT_GOLD, rim_width=1.5, keyline=1.9):
        self.outline(points, keyline)
        self.poly(points, rim)
        self.poly(offset(points, -rim_width), fill)

    def text(self, word, x, y, width, height, stem, gap, color, bar=None):
        mask = Image.new("L", (MASTER, MASTER), 0)
        lettering(ImageDraw.Draw(mask), self.k, word, x, y, width, height, stem, gap, bar)
        self.ink.paste(color, (0, 0), mask)

    def image(self, size):
        if self.mono:
            # One colour: light areas become white, dark ones stay open.
            light = self.ink.convert("L").point(lambda v: 255 if v > 130 else 0)
            alpha = Image.composite(light, Image.new("L", light.size, 0), self.body)
            result = Image.new("RGBA", (size, size), "white")
            result.putalpha(alpha.resize((size, size), Image.Resampling.BOX))
            return result
        # Colour and coverage are averaged apart, so edges never pick up a halo.
        result = self.ink.resize((size, size), Image.Resampling.BOX).convert("RGBA")
        result.putalpha(self.body.resize((size, size), Image.Resampling.BOX))
        return result


# ----------------------------------------------------------------- letters
# Chamfered block capitals that share the cut corners of the team shields.

RELATIVE = {"M": 1.32, "N": 1.08, "A": 1.12, "Q": 1.04, "O": 1.02, "L": .86,
            "F": .9, "E": .92, "T": .96, " ": .42}


def letter(ch, w, h, s, b):
    """Return (polygon, ink) steps; ink False cuts out. s = stem, b = bar."""
    c = min(w * .32, h * .22)
    ci = max(0, c - .586 * (s + b) / 2)
    m = h * .5
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    octagon = [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)]
    hole = [(s + ci, b), (w - s - ci, b), (w - s, b + ci), (w - s, h - b - ci),
            (w - s - ci, h - b), (s + ci, h - b), (s, h - b - ci), (s, b + ci)]
    if ch == "I":
        return [(box(0, 0, w, h), True)]
    if ch == "L":
        return [(box(0, 0, s, h), True), (box(0, h - b, w, h), True)]
    if ch == "T":
        return [(box(0, 0, w, b), True), (box((w - s) / 2, 0, (w + s) / 2, h), True)]
    if ch in "EF":
        parts = [(box(0, 0, s, h), True), (box(0, 0, w, b), True),
                 (box(0, m - b / 2, w * .86, m + b / 2), True)]
        return parts + ([(box(0, h - b, w, h), True)] if ch == "E" else [])
    if ch == "O":
        return [(octagon, True), (hole, False)]
    if ch == "Q":
        t = s * .75
        return [(octagon, True), (hole, False),
                ([(w * .50, h * .66), (w * .50 + t * 1.3, h * .66), (w + t * .5, h * 1.06),
                  (w - t * .9, h * 1.06)], True)]
    if ch == "C":
        return [(octagon, True), (hole, False), (box(w - s - .01, h * .36, w + 1, h * .64), False)]
    if ch == "D":
        return [([(0, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (0, h)], True),
                ([(s, b), (w - s - ci, b), (w - s, b + ci), (w - s, h - b - ci),
                  (w - s - ci, h - b), (s, h - b)], False)]
    if ch == "U":
        return [([(0, 0), (w, 0), (w, h - c), (w - c, h), (c, h), (0, h - c)], True),
                ([(s, -1), (w - s, -1), (w - s, h - b - ci), (w - s - ci, h - b),
                  (s + ci, h - b), (s, h - b - ci)], False)]
    if ch == "S":
        top, low = m - b / 2, m + b / 2
        cut = [(s + ci, b), (w - s - ci, b), (w - s, b + ci), (w - s, h * .33), (w + 1, h * .33),
               (w + 1, top + c + 1), (w, top + c), (w - c, top), (s + ci, top), (s, top - ci), (s, b + ci)]
        return [(octagon, True), (cut, False), ([(w - x, h - y) for x, y in cut], False)]
    if ch == "R":
        j = h * .56
        k = c * .62
        return [([(0, 0), (w - c, 0), (w, c), (w, j - k), (w - k, j), (w, j + k), (w, h), (0, h)], True),
                ([(s, b), (w - s - ci, b), (w - s, b + ci), (w - s, j - b / 2 - ci),
                  (w - s - ci, j - b / 2), (s, j - b / 2)], False),
                ([(s, j + b / 2), (w - s - ci, j + b / 2), (w - s, j + b / 2 + ci),
                  (w - s, h + 1), (s, h + 1)], False)]
    if ch == "A":
        # Deep shoulders keep it apart from R; upright legs keep the counter open.
        k, y = min(w * .36, h * .3), h * .56
        ki = min(max(0, k - .586 * (s + b) / 2), w / 2 - s - .01)
        return [([(0, h), (0, k * 1.25), (k, 0), (w - k, 0), (w, k * 1.25), (w, h)], True),
                ([(s, y), (s, b + ki * 1.25), (s + ki, b), (w - s - ki, b), (w - s, b + ki * 1.25),
                  (w - s, y)], False),
                (box(s, y + b, w - s, h + 1), False)]
    if ch == "N":
        d = s * 1.18
        return [(box(0, 0, s, h), True), (box(w - s, 0, w, h), True),
                ([(0, 0), (d, 0), (w, h), (w - d, h)], True)]
    if ch == "M":
        d, v = s * 1.15, h * .74
        return [(box(0, 0, s, h), True), (box(w - s, 0, w, h), True),
                ([(0, 0), (d, 0), (w / 2, v - s * 1.3), (w - d, 0), (w, 0), (w / 2 + d * .35, v),
                  (w / 2 - d * .35, v)], True)]
    raise ValueError(ch)


def lettering(draw, k, word, x, y, width, height, stem, gap, bar=None):
    """Set a word to an exact width; stems keep their weight."""
    free = width - gap * (len(word) - 1) - stem * word.count("I")
    unit = free / sum(RELATIVE.get(ch, 1) for ch in word if ch != "I")
    for ch in word:
        w = stem if ch == "I" else unit * RELATIVE.get(ch, 1)
        if ch != " ":
            # Each letter gets its own tile so that cut-outs never reach a neighbour.
            pad = 2
            tile = Image.new("L", (round((w + 2 * pad) * k), round((height + 2 * pad) * k)), 0)
            td = ImageDraw.Draw(tile)
            for points, on in letter(ch, w, height, stem, bar or stem * .92):
                td.polygon([(round((px + pad) * k), round((py + pad) * k)) for px, py in points],
                           fill=255 if on else 0)
            draw.bitmap((round((x - pad) * k), round((y - pad) * k)), tile, fill=255)
        x += w + gap


# ------------------------------------------------------------------- parts

def ball(art, cx, cy, r, stitches=True, tilt=28):
    """A baseball with exactly twelve stitches, one for each nation."""
    art.disc(cx, cy, r, PAPER)
    disc = Image.new("L", (MASTER, MASTER), 0)
    ImageDraw.Draw(disc).ellipse(art.px([(cx - r, cy - r), (cx + r, cy + r)]), fill=255)
    layer = Image.new("L", (MASTER, MASTER), 0)
    d = ImageDraw.Draw(layer)
    away, arc = 1.42 * r, .98 * r
    turn = radians(tilt)
    place = lambda u, v: (cx + u * cos(turn) - v * sin(turn), cy + u * sin(turn) + v * cos(turn))
    weight = r * .085
    for side in (-1, 1):
        path = [place(side * (away - arc * cos(a)), arc * sin(a))
                for a in (radians(i) for i in range(-60, 61, 2))]
        d.line(art.px(path), fill=255, width=round(weight * art.k), joint="curve")
        if not stitches:
            continue
        for i in range(6):
            a = radians(-31 + 14 * i)
            for wing in (-1, 1):
                reach = arc + wing * r * .19
                b = a - radians(7.5)
                pts = [place(side * (away - arc * cos(a)), arc * sin(a)),
                       place(side * (away - reach * cos(b)), reach * sin(b))]
                d.line(art.px(pts), fill=255, width=round(weight * art.k))
    art.ink.paste(GREEN, (0, 0), Image.composite(layer, Image.new("L", layer.size, 0), disc))


def infield(art, name, cx, cy, r, base, small=False):
    """Diamond whose quarters and bases light up in running order."""
    lit = LIT[name]
    rim = 2.0 if small else 1.5
    shape = diamond(cx, cy, r)
    art.plate(shape, FOREST, rim_width=rim)
    inner = r - rim * 1.414 - (2.0 if small else 1.7)
    top, right, bottom, left = diamond(cx, cy, inner)
    quarters = ((bottom, right), (right, top), (top, left), (left, bottom))
    # The main mark has its own field; as a one-colour print the field stays open.
    field = TEAL if name == "tournament" and not art.mono else GREEN
    for i, (a, b) in enumerate(quarters):
        on = i < lit and name != "tournament"
        # Shrink each quarter a little: the gaps draw the two base-to-base lines.
        tri = offset([(cx, cy), b, a], -.55 if not small else -.8)
        art.poly(tri, GOLD if on else field)
    for i, (x, y) in enumerate(((cx + r, cy), (cx, cy - r), (cx - r, cy))):
        art.plate(diamond(x, y, base), PAPER if i < lit else FOREST, rim_width=rim * .85,
                  rim=GOLD if i < lit else LIGHT_GOLD)


def cup(art, cx, top, s):
    """Trophy: a home plate shaped bowl on a stepped foot."""
    p = lambda pts: [(cx + x * s, top + y * s) for x, y in pts]
    bowl = p([(-10, 0), (10, 0), (10, 10), (0, 20.5), (-10, 10)])
    stem = p([(-2, 17), (2, 17), (2, 25), (-2, 25)])
    foot = p([(-5, 24), (5, 24), (8, 29), (-8, 29)])
    grip = [(4, 1.8), (17, 1.8), (17, 9.4), (4, 17)]
    for h in (p(grip), p([(-x, y) for x, y in reversed(grip)])):
        for d, color in ((1.5, INK), (0, PAPER), (-2.3, INK), (-3.6, GOLD)):
            art.poly(offset(h, d * s), color)
    for shape in (stem, foot, bowl):
        art.poly(offset(shape, 1.5 * s), INK)
    for shape in (stem, foot, bowl):
        art.poly(shape, PAPER)
    art.poly(p(diamond(0, 8.2, 5)), GREEN)


def lights(art, cx, cy, r):
    """Rockets going up behind both upper sides of the diamond."""
    n = .70711
    pins = []
    for side in (-1, 1):
        for t, length in ((.265, 13), (.5, 22.5), (.735, 13)):
            x, y = cx + side * r * (1 - t), cy - r * t
            quad = [(x + side * n * (u - v), y - n * (u + v))
                    for u, v in ((0, 1.25), (length, 1.25), (length, -1.25), (0, -1.25))]
            if side == -1:
                quad.reverse()
            pins.append((quad, (x + side * n * length, y - n * length)))
    for quad, tip in pins:
        art.outline(quad, 1.5)
        art.poly(quad, LIGHT_GOLD)
        art.outline(diamond(*tip, 4.3), 1.5)
        art.poly(diamond(*tip, 4.3), GOLD)
        art.poly(diamond(*tip, 1.9), PAPER)


def home(y0, y1, inset=2.4, flat=.60, cut=5):
    """Wide home plate with the shields' cut corners."""
    mid = y0 + (y1 - y0) * flat
    a, b = inset, 100 - inset
    return [(a + cut, y0), (b - cut, y0), (b, y0 + cut), (b, mid), (b - 7, mid + (y1 - mid) * .42),
            (66, y1), (34, y1), (a + 7, mid + (y1 - mid) * .42), (a, mid), (a, y0 + cut)]


# ------------------------------------------------------------------- logos

def full(name, mono=False):
    art = Art(mono)
    if name == "tournament":
        infield(art, name, 50, 39.5, 29, 7)
        art.disc(50, 34.5, 14.8, INK)
        ball(art, 50, 34.5, 13.2)
        art.plate(home(52.5, 97.6, flat=.68), FOREST)
        art.text("INTERNATIONAL", 8, 58.2, 84, 10.8, 1.9, 1.4, GOLD)
        art.text("CLASSIC", 13.5, 71.6, 73, 17, 3.7, 2.5, PAPER)
        return art
    gold = name == "final"
    if gold:
        lights(art, 50, 42, 31.5)
    infield(art, name, 50, 42, 31.5, 7)
    if gold:
        cup(art, 50, 28.6, .99)
    else:
        art.disc(50, 40, 13.4, INK)
        ball(art, 50, 40, 11.8)
    art.plate(home(62.5, 97.6), GOLD if gold else FOREST, rim=PAPER if gold else LIGHT_GOLD)
    x, width, stem, gap = {"round1": (9, 82, 2.5, 1.6), "quarterfinals": (7.6, 84.8, 1.95, 1.4),
                           "semifinals": (9, 82, 2.5, 1.7), "final": (15, 70, 4.2, 3.4)}[name]
    art.text(WORDS[name], x, 69, width, 16.6, stem, gap, FOREST if gold else PAPER)
    art.poly([(43, 90.6), (52, 90.6), (52, 92.6), (43, 92.6)], FOREST if gold else TEAL)
    art.poly([(52, 90.6), (57, 90.6), (57, 92.6), (52, 92.6)], PAPER if gold else GOLD)
    return art


def small(name):
    """Fewer parts and short words, for about 100 px and below."""
    art = Art()
    if name == "round1":        # two lines of text need a little more room
        infield(art, name, 50, 37.6, 26.5, 7.4, small=True)
    else:
        infield(art, name, 50, 40.5, 29.5, 7.6, small=True)
    gold = name == "final"
    plate = dict(rim_width=2, keyline=2.2)
    if name == "tournament":
        art.disc(50, 35, 14.6, INK)
        ball(art, 50, 35, 12.6, stitches=False)
        art.plate(home(54, 97, flat=.7, inset=2.8), FOREST, **plate)
        art.text("CLASSIC", 9, 61.5, 82, 23.5, 4.4, 2.6, PAPER)
        return art
    if name == "round1":
        art.plate(home(49.5, 97, flat=.8, inset=2.8), FOREST, **plate)
        art.text("FIRST", 13.5, 55, 73, 15, 4.2, 3, PAPER)
        art.text("ROUND", 13.5, 73, 73, 15, 4.2, 3, PAPER)
        return art
    art.plate(home(54, 97, flat=.7, inset=2.8), GOLD if gold else FOREST,
              rim=PAPER if gold else LIGHT_GOLD, **plate)
    if gold:
        art.text("FINAL", 11, 61.5, 78, 24.5, 5.6, 3.4, FOREST)
    else:
        art.text({"quarterfinals": "QF", "semifinals": "SF"}[name], 27, 60.5, 46, 27.5, 7, 4.5, PAPER)
    return art


# ------------------------------------------------------------------- sheet

def sheet(big, little, white):
    W = 2000
    page = Image.new("RGB", (W, 1700), "#dcdcdc")
    d = ImageDraw.Draw(page)
    font = ImageFont.truetype(str(FONT), 34)
    names = ("Tournament", "First Round", "Quarterfinals", "Semifinals", "Final")
    col = W // 5
    def row(images, size, top, left=0, step=col):
        for i, im in enumerate(images):
            im = im if im.width == size else im.resize((size, size), Image.Resampling.LANCZOS)
            page.paste(im, (left + i * step + (step - size) // 2, top), im)
    row([big[n].image(1024) for n in NAMES], 360, 40)
    for i, label in enumerate(names):
        d.text((i * col + col // 2, 440), label, font=font, fill="#222222", anchor="mm")
    d.rectangle((0, 500, W, 940), fill="#3f1526")
    row([big[n].image(1024) for n in NAMES], 360, 540)
    d.rectangle((0, 940, 1000, 1700), fill="#3f5a2c")
    for im, left in ((big["tournament"].image(1024), 25), (white, 515)):
        im = im.resize((460, 460), Image.Resampling.LANCZOS)
        page.paste(im, (left, 1090), im)
    for y, bg in ((940, "#dcdcdc"), (1320, "#3f1526")):
        d.rectangle((1000, y, W, y + 380), fill=bg)
        row([big[n].image(128) for n in NAMES], 128, y + 60, 1000, 200)
        row([little[n].image(64) for n in NAMES], 64, y + 250, 1000, 200)
    return page


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    big = {n: full(n) for n in NAMES}
    little = {n: small(n) for n in NAMES}
    for n in NAMES:
        for size in (1024, 512, 256, 128):
            big[n].image(size).save(OUT / f"{n}-{size}.png")
        for size in (256, 128, 64):
            little[n].image(size).save(OUT / f"{n}-small-{size}.png")
    white = full("tournament", mono=True).image(1024)
    white.save(OUT / "tournament-white.png")
    sheet(big, little, white).save(HERE / "sheet.png")


if __name__ == "__main__":
    main()
