"""Extra pieces for the International Classic: grass paint, title strips,
trophy, background, ornament and jersey patch. Same geometry, colours and
letters as logos.py, which stays untouched. Deterministic, no input images.
"""

from math import hypot

from PIL import Image, ImageChops, ImageDraw, ImageFont

import logos
from logos import (FONT, FOREST, GOLD, GREEN, HERE, INK, LIGHT_GOLD, OUT, PAPER, TEAL,
                   ball, cup, diamond, infield, lettering, lights, offset)

EXTRAS = OUT / "extras"
AREA = Image.Resampling.BOX
DEEP_GOLD = "#c48f00"      # shaded side of the trophy only
UNIT = logos.MASTER / 100  # pixels per unit; every canvas is 100 units on its long side


def shifted(mask, dx, dy):
    result = Image.new("L", mask.size, 0)
    result.paste(mask, (dx, dy))
    return result


def grow(mask, d):
    """Widen a mask by d pixels with cut corners, like the letters themselves."""
    for reach, ways in ((round(.414 * d), ((1, 0), (0, 1))), (round(.293 * d), ((1, 1), (1, -1)))):
        for dx, dy in ways:
            left = 2 * reach
            mask, step = shifted(mask, -dx * reach, -dy * reach), 1
            while left > 0:
                move = min(step, left)
                mask = ImageChops.lighter(mask, shifted(mask, dx * move, dy * move))
                left -= move
                step *= 2
    return mask


class Scene(logos.Art):
    """An Art canvas of any shape, with a movable and scalable origin."""

    def __init__(self, width, height, unit=UNIT):
        self.unit, self.mono = unit, False
        self.size = (round(width * unit), round(height * unit))
        self.ink = Image.new("RGB", self.size, INK)
        self.body = Image.new("L", self.size, 0)
        self.draw, self.solid = ImageDraw.Draw(self.ink), ImageDraw.Draw(self.body)
        self.at(0, 0, 1)

    def at(self, x, y, scale):
        """Following shapes: their (0, 0) lands on (x, y), scaled."""
        self.ox, self.oy, self.k = x * self.unit, y * self.unit, scale * self.unit
        return self

    def px(self, points):
        return [(round(self.ox + x * self.k), round(self.oy + y * self.k)) for x, y in points]

    def words(self, word, x, y, width, height, stem, gap, color, edge=0, bar=None):
        """Letters with an optional dark edge that belongs to the silhouette."""
        mask = Image.new("L", self.size, 0)
        lettering(ImageDraw.Draw(mask), self.unit, word, x, y, width, height, stem, gap, bar)
        if edge:
            wide = grow(mask, edge * self.unit)
            self.ink.paste(INK, (0, 0), wide)
            self.body.paste(255, (0, 0), wide)
        self.ink.paste(color, (0, 0), mask)

    def export(self, size):
        result = self.ink.resize(size, AREA).convert("RGBA")
        result.putalpha(self.body.resize(size, AREA))
        return result


def plate_at(cx, cy, r):
    """Home plate seen from above, point towards the catcher."""
    return [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r * .1), (cx, cy + r * 1.1), (cx - r, cy + r * .1)]


def emblem(art, name, small=False):
    """The whole diamond around (0, 0), home plate included; reaches 41 units out."""
    if name == "final" and not small:
        lights(art, 0, 0, 31.5)
    infield(art, name, 0, 0, 31.5, 7, small=small)
    lit = logos.LIT[name] == 4
    art.plate(plate_at(0, 32.2, 6), PAPER if lit else FOREST, rim=GOLD if lit else LIGHT_GOLD,
              rim_width=1.7 if small else 1.3)
    if small:
        return
    if name == "final":
        cup(art, 0, -14.6, 1.0)
    else:
        art.disc(0, 0, 14.6, INK)
        ball(art, 0, 0, 13)


# ------------------------------------------------------------------- pieces

def grass(name):
    # Seen at a flat angle the height shrinks, so letters are tall and bars heavy.
    art = Scene(100, 50)
    emblem(art.at(23, 25, .425), name)
    art.at(0, 0, 1)
    x, w = 43.4, 51
    if name == "tournament":
        art.words("INTERNATIONAL", x, 8, w, 13, 1.0, 1.15, GOLD, 1.0, bar=1.5)
        art.words("CLASSIC", x, 24.8, w, 17, 2.35, 1.9, PAPER, 1.1, bar=2.7)
    elif name == "final":
        art.words("FINAL", x, 13, w, 24, 3.3, 2.7, GOLD, 1.3, bar=3.9)
    else:
        top, low = {"round1": ("FIRST", "ROUND"), "quarterfinals": ("QUARTER", "FINALS"),
                    "semifinals": ("SEMI", "FINALS")}[name]
        stems = {"FIRST": 2.9, "ROUND": 2.9, "QUARTER": 2.0, "FINALS": 2.45, "SEMI": 3.1}
        for word, y in ((top, 8.2), (low, 26.6)):
            art.words(word, x, y, w, 15.4, stems[word], 2, PAPER, 1.1, bar=2.7)
    return art.export((1024, 512))


def strip_final():
    art = Scene(100, 25)
    emblem(art.at(14.5, 12.4, .272), "final", small=True)
    art.at(0, 0, 1).words("FINAL", 30.5, 4.3, 65, 16.4, 4.4, 3.2, PAPER, 1.1)
    return art.export((512, 128))


def strip_tournament():
    art = Scene(100, 12.5)
    art.words("INTERNATIONAL", 2.1, 2, 56.5, 8.5, 1.15, 1.1, PAPER, .75, bar=1.3)
    art.words("CLASSIC", 65.2, 2, 32.7, 8.5, 1.4, 1.2, PAPER, .75, bar=1.45)
    art.outline(diamond(61.9, 6.25, 1.7), .7)
    art.poly(diamond(61.9, 6.25, 1.7), GOLD)
    return art.export((512, 64))


def draw_trophy(art):
    """The cup of the Final: home plate bowl, the ball on top, twelve inlays."""
    c, edge = 25, 1.0
    def solid(points, color):
        art.outline(points, edge)
        art.poly(points, color)
    def both(points):
        return points, [(2 * c - x, y) for x, y in reversed(points)]
    # Angular handles, open inside.
    right, left = both([(37, 27), (46.6, 27), (46.6, 38.5), (30, 51)])
    for ring, tone in ((left, LIGHT_GOLD), (right, DEEP_GOLD)):
        art.outline(ring, edge)
        art.poly(ring, tone)
        hole = art.px(offset(ring, -3.7))
        art.poly(offset(ring, -2.8), INK)
        art.solid.polygon(hole, fill=0)
    # Ball, held by the rim.
    art.outline(diamond(c, 24, 1), edge)
    box = art.px([(c - 11.4, 14.8 - 11.4), (c + 11.4, 14.8 + 11.4)])
    art.solid.ellipse(box, fill=255)
    art.disc(c, 14.8, 11.4, INK)
    ball(art, c, 14.8, 10.4)
    # Stem with a diamond knot.
    solid([(c - 2.6, 52), (c + 2.6, 52), (c + 2.6, 67), (c - 2.6, 67)], GOLD)
    art.poly([(c + .6, 52), (c + 2.6, 52), (c + 2.6, 67), (c + .6, 67)], DEEP_GOLD)
    solid([(c - 4, 66), (c + 4, 66), (c + 9, 72.5), (c - 9, 72.5)], GOLD)
    art.poly([(c + 1.6, 66), (c + 4, 66), (c + 9, 72.5), (c + 3.6, 72.5)], DEEP_GOLD)
    art.poly([(c - 4, 66), (c - 2.4, 66), (c - 5.6, 72.5), (c - 9, 72.5)], LIGHT_GOLD)
    solid(diamond(c, 60, 5), GOLD)
    art.poly([(c, 55), (c, 65), (c - 5, 60)], LIGHT_GOLD)
    # Bowl: three flat facets.
    solid([(9, 26), (41, 26), (41, 39.5), (28, 54), (22, 54), (9, 39.5)], GOLD)
    art.poly([(9, 26), (13.5, 26), (13.5, 39), (23.4, 54), (22, 54), (9, 39.5)], LIGHT_GOLD)
    art.poly([(36.5, 26), (41, 26), (41, 39.5), (28, 54), (26.6, 54), (36.5, 39)], DEEP_GOLD)
    solid([(8.4, 21.6), (41.6, 21.6), (43, 23), (43, 26.4), (7, 26.4), (7, 23)], GOLD)
    art.poly([(8.4, 21.6), (41.6, 21.6), (43, 23), (7, 23)], LIGHT_GOLD)
    # The infield as an inlay.
    art.poly(diamond(c, 38.6, 9.4), INK)
    art.poly(diamond(c, 38.6, 8.2), TEAL)
    art.poly(diamond(c, 38.6, 4.9), FOREST)
    for x, y in diamond(c, 38.6, 7.6):
        art.poly(diamond(x, y, 2.9), INK)
        art.poly(diamond(x, y, 2), PAPER)
    # Base: two steps in shield green, one inlay for each of the twelve nations.
    solid([(14, 72.5), (36, 72.5), (38, 74.5), (38, 79), (12, 79), (12, 74.5)], GREEN)
    art.poly([(12, 77.8), (38, 77.8), (38, 79), (12, 79)], GOLD)
    solid([(9, 80), (41, 80), (43, 82), (43, 90), (7, 90), (7, 82)], FOREST)
    art.poly([(9, 80), (41, 80), (42.2, 81.2), (7.8, 81.2)], LIGHT_GOLD)
    for i in range(12):
        art.poly(diamond(c + (i - 5.5) * 2.72, 85.6, 1.25), GOLD)
    solid([(5, 91), (45, 91), (46.6, 92.6), (46.6, 96.4), (3.4, 96.4), (3.4, 92.6)], GOLD)
    art.poly([(5, 91), (45, 91), (46.6, 92.6), (3.4, 92.6)], LIGHT_GOLD)


def trophy():
    art = Scene(50, 100)
    draw_trophy(art)
    return art.export((256, 512))


def mix(color, other, amount):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (color, other))
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def background():
    art = Scene(100, 50, unit=81.92)
    art.draw.rectangle((0, 0, *art.size), fill=FOREST)
    tone = lambda amount: mix(FOREST, GREEN, amount)
    cx, cy = 74, 25
    # Mown rings of an infield, stronger towards the middle.
    for r, amount in ((38, .12), (29, .23)):
        art.poly(diamond(cx, cy, r), tone(amount))
        art.poly(diamond(cx, cy, r - .35), tone(amount - .05))
    art.poly(diamond(cx, cy, 20.5), mix(FOREST, GOLD, .30))
    art.poly(diamond(cx, cy, 19.9), tone(.36))
    for x, y in ((cx - 20.2, cy), (cx + 20.2, cy)):
        art.poly(diamond(x, y, 4.0), FOREST)
        art.poly(diamond(x, y, 3.2), mix(FOREST, GOLD, .34))
        art.poly(diamond(x, y, 2.5), tone(.2))
    # Two quiet corner cuts, as on the tiles of the shields.
    art.poly([(0, 41), (9, 50), (0, 50)], tone(.16))
    art.poly([(0, 39.6), (10.4, 50), (9.9, 50), (0, 40.1)], tone(.30))
    page = art.ink.resize((2048, 1024), AREA)
    prize = Scene(50, 100)
    draw_trophy(prize)
    prize = prize.export((420, 840))
    veil = Image.blend(prize.convert("RGB"), Image.new("RGB", prize.size, FOREST), .60)
    page.paste(veil, (round(cx * 20.48) - 210, 92), prize.getchannel("A"))
    return page


def pattern():
    """First base and its paths, very close; only the shapes, open in between."""
    art = Scene(100, 100)
    cx, cy, r = -6, 50, 74
    shape = Image.new("L", art.size, 0)
    d = ImageDraw.Draw(shape)
    def ring(outer, inner, color, x=cx):
        """One band of a diamond; the inside is opened again."""
        art.poly(diamond(x, cy, outer), color)
        d.polygon(art.px(diamond(x, cy, outer)), fill=255)
        d.polygon(art.px(diamond(x, cy, inner)), fill=0)
    ring(r + 28, r + 21, GREEN)
    ring(r + 17, r + 8, mix(FOREST, GREEN, .5))
    ring(r + 4, r, GOLD)
    ring(r - 5, r - 22, GREEN)
    ring(r - 26, r - 29, TEAL)
    x = cx + r + 2
    ring(26, 0, INK, x)
    d.polygon(art.px(diamond(x, cy, 26)), fill=0)
    ring(22, 17.5, GOLD, x)
    art.poly(diamond(x, cy, 14.5), PAPER)
    d.polygon(art.px(diamond(x, cy, 14.5)), fill=255)
    cut = Image.new("L", art.size, 0)
    ImageDraw.Draw(cut).polygon(art.px(
        [(24, 2), (76, 2), (98, 24), (98, 76), (76, 98), (24, 98), (2, 76), (2, 24)]), fill=255)
    art.body = ImageChops.multiply(shape, cut)
    return art.export((1024, 1024))


def threads(art, shape, color, slant, thread=.8, relief=.17):
    """Fill a mask with satin stitch: parallel threads, each lit on one side."""
    layer = Image.new("RGB", art.size, color)
    d = ImageDraw.Draw(layer)
    dark = mix(color, INK, relief * 2)
    light = mix(color, "#ffffff", relief)
    run, x = 100 * slant, -abs(100 * slant)
    while x < 100 + abs(run):
        d.line(art.px([(x, 0), (x + run, 100)]), fill=dark, width=round(thread * .5 * art.k))
        d.line(art.px([(x + thread, 0), (x + thread + run, 100)]), fill=light, width=round(thread * .4 * art.k))
        x += thread * 2
    art.ink.paste(layer, (0, 0), shape)


def patch():
    """Few thick shapes that survive at 24 px: diamond, bases, IC."""
    art = Scene(100, 100)
    def area(*shapes):
        mask = Image.new("L", art.size, 0)
        for shape in shapes:
            ImageDraw.Draw(mask).polygon(art.px(shape), fill=255)
        return mask
    c = 50
    corners = [diamond(x, y, 9.6) for x, y in ((c, 14.6), (85.4, c), (c, 85.4), (14.6, c))]
    for shape in [diamond(c, c, 41)] + corners:
        art.outline(shape, 2.2)
    # Overlocked edge: short threads across the dark border.
    for points in [offset(diamond(c, c, 41), 1.1)] + [offset(s, 1.1) for s in corners]:
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            length = hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / length, (y1 - y0) / length
            for i in range(1, int(length / 1.7)):
                x, y = x0 + ux * i * 1.7, y0 + uy * i * 1.7
                art.draw.line(art.px([(x - uy * .9, y + ux * .9), (x + uy * .9, y - ux * .9)]),
                              fill=mix(INK, GREEN, .8), width=round(.6 * art.k))
    threads(art, area(diamond(c, c, 41)), GOLD, 1)
    art.poly(diamond(c, c, 35.4), INK)
    threads(art, area(diamond(c, c, 34.6)), FOREST, -1, relief=.05)
    for shape in corners:
        art.poly(offset(shape, 1.8), INK)
    threads(art, area(*corners), PAPER, 0, relief=.1)
    letters = area([(30, 33.5), (40, 33.5), (40, 66.5), (30, 66.5)])
    lettering(ImageDraw.Draw(letters), UNIT, "C", 45, 33.5, 25, 33, 9.6, 0, 8.6)
    art.ink.paste(INK, (0, 0), grow(letters, 1.4 * UNIT))
    threads(art, letters, PAPER, .12, relief=.1)
    return art.export((256, 256))


# -------------------------------------------------------------------- sheet

def sheet(parts):
    page = Image.new("RGB", (2000, 2560), "#dcdcdc")
    d = ImageDraw.Draw(page)
    font = ImageFont.truetype(str(FONT), 30)
    def put(name, x, y, size=None):
        im = parts[name]
        if size:
            im = im.resize(size, Image.Resampling.LANCZOS)
        page.paste(im, (x, y), im if im.mode == "RGBA" else None)
    def label(text, x, y, color="#222222"):
        d.text((x, y), text, font=font, fill=color, anchor="mm")
    d.rectangle((0, 0, 2000, 800), fill="#3f5a2c")
    names = ("tournament", "round1", "quarterfinals", "semifinals", "final")
    for i, n in enumerate(names):
        put(f"grass-{n}", (20 + i * 660) if i < 3 else (350 + (i - 3) * 660), 40 if i < 3 else 420, (640, 320))
    for x, color in ((0, "#3f1526"), (667, "#cf2f35"), (1334, "#2c55c8")):
        d.rectangle((x, 800, x + 667, 1120), fill=color)
        put("strip-final", x + 77, 830)
        put("strip-tournament", x + 77, 1000)
    put("background", 0, 1120, (1400, 700))
    d.rectangle((1400, 1120, 2000, 1820), fill="#dcdcdc")
    put("trophy", 1572, 1190)
    label("Trophy", 1700, 1760)
    label("Background", 200, 1170, "#fff8e8")
    d.rectangle((0, 1820, 1000, 2560), fill="#062720")
    put("pattern", 180, 1850, (640, 640))
    label("Ornament", 500, 2525, "#fff8e8")
    d.rectangle((1000, 1820, 2000, 2560), fill="#f4f2ea")
    put("patch", 1372, 1860)
    for i, color in enumerate(("#f4f2ea", "#2c55c8", "#b3202c", "#20242c")):
        d.rectangle((1000 + i * 250, 2160, 1250 + i * 250, 2460), fill=color)
        put("patch", 1040 + i * 250, 2262, (96, 96))
        put("patch", 1176 + i * 250, 2298, (24, 24))
    label("Jersey patch, down to its size in the game", 1500, 2512)
    return page


def main():
    EXTRAS.mkdir(parents=True, exist_ok=True)
    parts = {f"grass-{n}": grass(n) for n in logos.NAMES}
    parts.update({"strip-final": strip_final(), "strip-tournament": strip_tournament(),
                  "trophy": trophy(), "background": background(), "pattern": pattern(),
                  "patch": patch()})
    for name, image in parts.items():
        image.save(EXTRAS / f"{name}.png")
    sheet(parts).save(HERE / "extras-sheet.png")


if __name__ == "__main__":
    main()
