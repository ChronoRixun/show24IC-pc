"""Draw the International Classic country emblems from geometric shapes."""

import argparse
import os
from math import cos, pi, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


CODES = ("CUB", "JPN", "MEX", "VEN", "DOM", "PUR", "USA", "KOR",
         "TPE", "NED", "ITA", "CAN", "AUS", "PAN", "COL", "ISR")
DIAMETERS = {512: 410, 256: 204, 128: 104, 64: 48, 32: 26}
FONT_NAME = "DejaVuSansCondensed-Bold.ttf"
SAMPLES = 4

PAPER = "#fff8e8"
WHITE = "#fffdf6"
FOREST = "#062720"
GOLD = "#fac200"
LIGHT_GOLD = "#ffe989"
TEAL = "#46ccc1"
GREEN = "#106b4a"
RED = "#cf142b"
BLUE = "#003893"
NAVY = "#00247d"

OUTLINE = ((9, 0), (91, 0), (100, 9), (100, 72), (90, 86),
           (66, 100), (34, 100), (10, 86), (0, 72), (0, 9))
RIM = ((10, 1.6), (90, 1.6), (98.4, 10), (98.4, 71.5), (89, 85),
       (65.5, 98.4), (34.5, 98.4), (11, 85), (1.6, 71.5), (1.6, 10))
INSET = ((10.8, 3.5), (89.2, 3.5), (96.5, 10.8), (96.5, 71), (87.5, 83.5),
         (65, 96.5), (35, 96.5), (12.5, 83.5), (3.5, 71), (3.5, 10.8))


class Canvas:
    """Draw using a fixed coordinate space at any raster size."""

    def __init__(self, image, width, height):
        self.draw = ImageDraw.Draw(image)
        self.sx = image.width / width
        self.sy = image.height / height

    def point(self, x, y):
        return round(x * self.sx), round(y * self.sy)

    def box(self, x0, y0, x1, y1, color):
        left, top = self.point(x0, y0)
        right, bottom = self.point(x1, y1)
        self.draw.rectangle((left, top, right - 1, bottom - 1), fill=color)

    def poly(self, points, color):
        self.draw.polygon([self.point(x, y) for x, y in points], fill=color)

    def line(self, points, color, width):
        self.draw.line([self.point(x, y) for x, y in points],
                       fill=color, width=max(1, round(width * self.sy)))

    def disc(self, x, y, radius, color):
        self.draw.ellipse((self.point(x - radius, y - radius),
                           self.point(x + radius, y + radius)), fill=color)

    def star(self, x, y, radius, color, points=5):
        self.poly([
            (x + r * sin(i * pi / points), y - r * cos(i * pi / points))
            for i in range(2 * points)
            for r in (radius if i % 2 == 0 else radius * 0.44,)
        ], color)

    def horizontal(self, colors):
        for i, color in enumerate(colors):
            self.box(0, i * 100 / len(colors), 160, (i + 1) * 100 / len(colors), color)

    def vertical(self, colors):
        for i, color in enumerate(colors):
            self.box(i * 160 / len(colors), 0, (i + 1) * 160 / len(colors), 100, color)


def caribbean_flag(canvas, stripe, triangle):
    canvas.horizontal((stripe, WHITE, stripe, WHITE, stripe))
    canvas.poly(((0, 0), (89, 50), (0, 100)), triangle)
    canvas.star(31, 50, 19, WHITE)


def cuba(canvas, size):
    caribbean_flag(canvas, BLUE, RED)


def japan(canvas, size):
    canvas.disc(80, 50, 30, "#bc002d")


def mexico(canvas, size):
    # Woven diamond from the IC cap. Broad, flat steps survive the small tile.
    canvas.box(0,0,160,100,"#006847")
    for direction in (1,-1):
        def band(points,col):
            canvas.poly([(x,50+direction*(y-50)) for x,y in points],col)
        band([(61,5),(99,5),(99,15),(112,15),(112,26),(125,26),
              (125,39),(106,39),(106,32),(94,32),(94,24),(66,24),
              (66,32),(54,32),(54,39),(35,39),(35,26),(48,26),
              (48,15),(61,15)],"#ffffff")
    for x in (20,140):
        canvas.poly([(x,29),(x+17,50),(x,71),(x-17,50)],"#ffffff")
        canvas.poly([(x,35),(x+12,50),(x,65),(x-12,50)],"#ce1126")
    canvas.poly([(80,30),(99,50),(80,70),(61,50)],GOLD)


def venezuela(canvas, size):
    canvas.horizontal(("#ffcc00", NAVY, RED))
    angles = (-53, 0, 53) if size == 32 else (-70, -50, -30, -10, 10, 30, 50, 70)
    for degrees in angles:
        angle = radians(degrees)
        x, y = 80 + 40 * sin(angle), 62 - 20 * cos(angle)
        if size == 32:
            canvas.disc(x, y, 4.2, WHITE)
        else:
            canvas.star(x, y, 5.3, WHITE)


def dominican_republic(canvas, size):
    canvas.box(0, 0, 71, 41, NAVY)
    canvas.box(89, 0, 160, 41, "#ce1126")
    canvas.box(0, 59, 71, 100, "#ce1126")
    canvas.box(89, 59, 160, 100, NAVY)


def puerto_rico(canvas, size):
    caribbean_flag(canvas, "#ed0000", "#0050a4")


def usa(canvas, size):
    count = 7 if size == 32 else 13
    canvas.horizontal(tuple("#b31942" if i % 2 == 0 else WHITE for i in range(count)))
    canvas.box(0, 0, 68, 55, "#283763")
    if size == 32:
        for y in (16, 38):
            for x in (20, 47):
                canvas.disc(x, y, 3.8, WHITE)
    elif size == 64:
        for y in (12, 27, 42):
            for x in (14, 34, 54):
                canvas.star(x, y, 4.8, WHITE)
    else:
        for row in range(9):
            for col in range(6 - row % 2):
                canvas.star((col + 0.5 + 0.5 * (row % 2)) * 68 / 6,
                            (row + 0.5) * 55 / 9, 2.8, WHITE)


def korea(canvas, size):
    red, blue = "#cd2e3a", "#0047a0"
    angle = radians(30)

    def rotated(x, y):
        return 80 + x * cos(angle) - y * sin(angle), 50 + x * sin(angle) + y * cos(angle)

    radius = 31
    canvas.disc(80, 50, radius, blue)
    canvas.poly([rotated(radius * cos(i * pi / 64), -radius * sin(i * pi / 64))
                 for i in range(65)], red)
    canvas.disc(*rotated(-radius / 2, 0), radius / 2, red)
    canvas.disc(*rotated(radius / 2, 0), radius / 2, blue)

    ink = "#141b20"
    trigrams = ((36, 24, -55, (0, 0, 0)), (124, 24, 55, (1, 0, 1)),
                (36, 76, 55, (0, 1, 0)), (124, 76, -55, (1, 1, 1)))
    for x, y, tilt, bars in trigrams:
        angle = radians(tilt)
        if size == 32:
            bars = (0,)
        for i, split in enumerate(bars):
            offset = (i - (len(bars) - 1) / 2) * 5.5
            ends = ((-10, -2), (2, 10)) if split else ((-10, 10),)
            for a, b in ends:
                canvas.line([(x + u * cos(angle) - offset * sin(angle),
                              y + u * sin(angle) + offset * cos(angle))
                             for u in (a, b)], ink, 5 if size == 32 else 3.4)


def chinese_taipei(canvas, size):
    # Three facets of an ascending stroke sit on a cobalt field.
    canvas.box(0, 0, 160, 100, "#143d8d")
    canvas.poly(((24, 77), (49, 77), (98, 22), (73, 22)), "#73adf0")
    canvas.poly(((51, 77), (80, 77), (129, 22), (100, 22)), WHITE)
    canvas.poly(((82, 77), (112, 77), (137, 49), (107, 49)), "#ef3a52")


def netherlands(canvas, size):
    canvas.horizontal(("#ae1c28", WHITE, "#21468b"))


def italy(canvas, size):
    canvas.vertical(("#009246", WHITE, "#ce2b37"))


def canada(canvas, size):
    red = "#d80621"
    canvas.box(0, 0, 38, 100, red)
    canvas.box(122, 0, 160, 100, red)
    half = [(80, 12), (88, 32), (94, 29), (93, 47), (105, 42),
            (103, 50), (115, 49), (111, 59), (114, 62), (93, 74),
            (95, 80), (83, 78), (83, 89)]
    if size == 32:
        half = [(80, 15), (91, 43), (109, 39), (105, 55), (116, 57),
                (91, 76), (83, 76), (83, 87)]
    canvas.poly(half + [(160 - x, y) for x, y in reversed(half[1:])], red)


def australia(canvas, size):
    canvas.box(0, 0, 160, 100, "#071e59")
    canvas.poly(((0, 0), (12, 0), (80, 42), (80, 50), (68, 50), (0, 8)), WHITE)
    canvas.poly(((0, 42), (68, 0), (80, 0), (80, 8), (12, 50), (0, 50)), WHITE)
    canvas.line(((0, 0), (80, 50)), RED, 4)
    canvas.line(((0, 50), (80, 0)), RED, 4)
    canvas.box(34, 0, 46, 50, WHITE)
    canvas.box(0, 19, 80, 31, WHITE)
    canvas.box(37, 0, 43, 50, RED)
    canvas.box(0, 22, 80, 28, RED)
    canvas.star(40, 76, 13, WHITE, points=5 if size == 32 else 7)
    constellation = ((120, 23, 8), (101, 48, 8), (141, 43, 8),
                     (130, 61, 5), (120, 81, 9))
    if size == 32:
        constellation = ((121, 26, 5), (141, 49, 5), (121, 78, 5))
    for x, y, radius in constellation:
        if size == 32:
            canvas.disc(x, y, radius, WHITE)
        else:
            canvas.star(x, y, radius, WHITE, points=5 if x == 130 else 7)


def panama(canvas, size):
    canvas.box(80, 0, 160, 50, "#da121a")
    canvas.box(0, 50, 80, 100, BLUE)
    canvas.star(40, 25, 16, BLUE)
    canvas.star(120, 75, 16, "#da121a")


def colombia(canvas, size):
    canvas.horizontal(("#fcd116", "#fcd116", BLUE, "#ce1126"))


def israel(canvas, size):
    blue = "#1748aa"
    canvas.box(0, 9, 160, 23, blue)
    canvas.box(0, 77, 160, 91, blue)
    for angle in (0, pi):
        points = [(80 + 25 * sin(angle + i * 2 * pi / 3),
                   50 - 25 * cos(angle + i * 2 * pi / 3)) for i in range(3)]
        canvas.line(points + points[:1], blue, 5 if size == 32 else 3.8)


FLAG_DRAWINGS = (cuba, japan, mexico, venezuela, dominican_republic, puerto_rico,
                 usa, korea, chinese_taipei, netherlands, italy, canada, australia,
                 panama, colombia, israel)


def centered_code(code, font_path, pixels, compact):
    # Fit by ink bounds so narrow codes sit on the same centerline as wide ones.
    font = ImageFont.truetype(str(font_path), pixels, layout_engine=ImageFont.Layout.BASIC)
    left, top, right, bottom = font.getbbox(code)
    glyphs = Image.new("L", (right - left, bottom - top))
    ImageDraw.Draw(glyphs).text((-left, -top), code, font=font, fill=255)
    glyphs = glyphs.crop(glyphs.getbbox())
    height = round(pixels * (0.245 if compact else 0.207))
    width = min(round(pixels * 0.74), round(height * glyphs.width / glyphs.height))
    return glyphs.resize((width, height), Image.Resampling.LANCZOS)


def shield(team, size, font_path, *, field=False):
    pixels = DIAMETERS[size] * SAMPLES
    dimensions = (pixels, pixels)
    ink = Image.new("RGB", dimensions, "#031c17")
    canvas = Canvas(ink, 100, 100)
    canvas.poly(RIM, LIGHT_GOLD)
    canvas.poly(INSET, FOREST)

    # Render the flag in the upper panel and clip it to the inner shield.
    if CODES[team] == "MEX":
        # Inset the full 4:7 rectangle below the shield's beveled corners.
        left, top = canvas.point(8, 7)
        right, bottom = canvas.point(92, 55)
    else:
        left, top = canvas.point(3.5, 3.5)
        right, bottom = canvas.point(96.5, 57)
    flag = Image.new("RGB", (right - left, bottom - top), WHITE)
    panel = Canvas(flag, 160, 100)
    if field and CODES[team] == "MEX":
        panel.vertical(("#006847", "#ffffff", "#ce1126"))
    else:
        FLAG_DRAWINGS[team](panel, size)
    inner_mask = Image.new("L", dimensions)
    Canvas(inner_mask, 100, 100).poly(INSET, 255)
    ink.paste(flag, (left, top), inner_mask.crop((left, top, right, bottom)))
    canvas.box(3.5, 57, 96.5, 59.1, GOLD)

    # Two small inlaid accents echo the reference tiles' paired color bars.
    if size >= 64:
        canvas.box(43, 91, 52, 92.5, TEAL)
        canvas.box(52, 91, 57, 92.5, GOLD)
    glyphs = centered_code(CODES[team], font_path, pixels, size == 32)
    code_x, code_y = canvas.point(50, 76)
    ink.paste(PAPER, (code_x - glyphs.width // 2, code_y - glyphs.height // 2), glyphs)

    silhouette = Image.new("L", dimensions)
    Canvas(silhouette, 100, 100).poly(OUTLINE, 255)
    ink.putalpha(silhouette)
    # Area sampling keeps the transparent margin exact. The RGBA result stores
    # unassociated color, including on fractional-coverage edge pixels.
    return ink.resize((DIAMETERS[size],) * 2, Image.Resampling.BOX)


def tile_background():
    size = 128
    image = Image.new("RGBA", (size, size), FOREST)
    for y in range(size):
        for x in range(size):
            glow = max(0, 1 - ((x - 67) ** 2 + (y - 29) ** 2) ** 0.5 / 112)
            texture = 2 if (x + y) % 9 == 0 else 0
            image.putpixel((x, y), (round(4 + glow * 11), round(29 + glow * 37) + texture,
                                   round(24 + glow * 25) + texture, 255))

    canvas = Canvas(image, 128, 128)
    canvas.poly(((0, 104), (28, 128), (4, 128), (0, 124)), "#10574a")
    canvas.poly(((101, 0), (128, 0), (128, 21)), "#145c4d")
    canvas.line(((108, 0), (128, 16)), "#398975", 1)
    canvas.line(((0, 113), (17, 128)), "#398975", 1)
    return image


def render(team, size, font_path, *, field=False):
    badge = shield(team, size, font_path, field=field)
    canvas = tile_background() if size == 128 else Image.new("RGBA", (size, size))
    margin = (size - badge.width) // 2
    canvas.alpha_composite(badge, (margin, margin))
    return canvas


def contact_sheet(samples, font_path):
    cell_width, cell_height = 176, 146
    panel_width = cell_width * 4 + 24
    panel_height = cell_height * 4 + 66
    sheet = Image.new("RGBA", (panel_width * 2, panel_height), FOREST)
    header = ImageFont.truetype(str(font_path), 21)
    labels = ImageFont.truetype(str(font_path), 12)
    for side, (title, bg, fg) in enumerate((
        ("Light background", "#f0eee5", FOREST),
        ("Dark background", "#13232a", PAPER),
    )):
        panel = Image.new("RGBA", (panel_width, panel_height), bg)
        draw = ImageDraw.Draw(panel)
        draw.text((16, 14), title, font=header, fill=fg)
        draw.text((16, 41), "128 px tile  /  32 px emblem", font=labels, fill=fg)
        for team, (tile, icon) in enumerate(samples):
            row, col = divmod(team, 4)
            x, y = 12 + col * cell_width, 64 + row * cell_height
            panel.alpha_composite(tile, (x, y))
            panel.alpha_composite(icon, (x + 136, y + 48))
        sheet.alpha_composite(panel, (side * panel_width, 0))
    return sheet


def main():
    default_font = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / FONT_NAME
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, default=default_font,
                        help=f"path to {FONT_NAME}")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent,
                        help="directory for the generated PNGs")
    args = parser.parse_args()
    if not args.font.is_file():
        parser.error(f"pass --font with the path to {FONT_NAME}")
    args.output.mkdir(parents=True, exist_ok=True)

    samples = []
    for team, code in enumerate(CODES):
        thumbnails = {}
        for size in DIAMETERS:
            image = render(team, size, args.font)
            image.save(args.output / f"{team}-{code}-{size}.png")
            if code == "MEX" and size != 128:
                render(team, size, args.font, field=True).save(args.output / f"field-{team}-{code}-{size}.png")
            if size in (128, 32):
                thumbnails[size] = image
        samples.append((thumbnails[128], thumbnails[32]))
    contact_sheet(samples, args.font).save(args.output / "contact-sheet.png")


if __name__ == "__main__":
    main()
