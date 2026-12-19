"""Offline Cuba artwork. Draw original panels and export the source maps for either kit."""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

SHIELD = Path(__file__).resolve().parents[3] / "art/emblems/0-CUB-512.png"
IVORY, ROYAL, DARK, RED, WHITE = "#fff7e4", "#104abb", "#062555", "#e22137", "#fffefa"
ICE = "#e1e9f0"

# Island Cut. Each contour is on a 60 x 100 grid. Slash separates counters.
FORMS = {
    "A":"0,100 12,0 48,0 60,100 42,100 40,78 20,78 17,100/22,60 38,60 33,17 27,17",
    "B":"0,0 46,0 59,13 59,41 50,49 60,58 60,87 47,100 0,100/18,17 37,17 41,21 41,36 37,40 18,40/18,58 37,58 42,63 42,78 37,83 18,83",
    "C":"12,0 48,0 60,12 60,32 41,32 41,21 37,17 23,17 18,22 18,78 23,83 37,83 41,79 41,68 60,68 60,88 48,100 12,100 0,88 0,12",
    "D":"0,0 43,0 60,17 60,83 43,100 0,100/18,17 35,17 42,24 42,76 35,83 18,83",
    "E":"0,0 60,0 60,17 18,17 18,41 50,41 50,58 18,58 18,83 60,83 60,100 0,100",
    "F":"0,0 60,0 60,17 18,17 18,41 50,41 50,58 18,58 18,100 0,100",
    "G":"12,0 48,0 60,12 60,29 42,29 42,21 38,17 22,17 18,21 18,79 22,83 42,83 42,60 30,60 30,44 60,44 60,100 12,100 0,88 0,12",
    "H":"0,0 18,0 18,40 42,40 42,0 60,0 60,100 42,100 42,58 18,58 18,100 0,100",
    "I":"0,0 60,0 60,100 0,100",
    "J":"17,0 60,0 60,86 46,100 12,100 0,88 0,67 18,67 18,78 23,83 36,83 42,77 42,17 17,17",
    "K":"0,0 18,0 18,41 40,0 60,0 34,47 60,100 39,100 18,56 18,100 0,100",
    "L":"0,0 18,0 18,83 60,83 60,100 0,100",
    "M":"0,100 0,0 18,0 30,42 42,0 60,0 60,100 44,100 44,46 34,78 26,78 16,46 16,100",
    "N":"0,0 17,0 43,57 43,0 60,0 60,100 43,100 17,43 17,100 0,100",
    "O":"12,0 48,0 60,12 60,88 48,100 12,100 0,88 0,12/23,17 37,17 42,22 42,78 37,83 23,83 18,78 18,22",
    "P":"0,100 0,0 47,0 60,13 60,49 47,62 18,62 18,100/18,17 37,17 42,22 42,40 37,45 18,45",
    "Q":"12,0 48,0 60,12 60,78 53,85 60,100 41,100 38,94 12,94 0,82 0,12/23,17 37,17 42,22 42,63 38,56 23,56 33,77 23,77 18,72 18,22",
    "R":"0,0 47,0 60,13 60,49 47,62 60,100 40,100 28,63 18,63 18,100 0,100/18,17 37,17 42,22 42,40 37,45 18,45",
    "S":"12,0 48,0 60,12 60,29 42,29 42,21 38,17 22,17 18,21 18,35 23,40 48,40 60,52 60,88 48,100 12,100 0,88 0,71 18,71 18,79 22,83 38,83 42,79 42,62 37,57 12,57 0,45 0,12",
    "T":"0,0 60,0 60,18 39,18 39,100 21,100 21,18 0,18",
    "U":"0,0 18,0 18,77 24,83 36,83 42,77 42,0 60,0 60,86 46,100 14,100 0,86",
    "V":"0,0 18,0 30,73 42,0 60,0 42,100 18,100",
    "W":"0,0 15,0 19,60 26,24 34,24 41,60 45,0 60,0 50,100 36,100 30,64 24,100 10,100",
    "X":"0,0 19,0 30,31 41,0 60,0 41,49 60,100 41,100 30,68 19,100 0,100 19,49",
    "Y":"0,0 19,0 30,37 41,0 60,0 39,58 39,100 21,100 21,58",
    "Z":"0,0 60,0 60,17 20,83 60,83 60,100 0,100 0,83 40,17 0,17",
    "0":"14,0 46,0 60,14 60,86 46,100 14,100 0,86 0,14/22,17 38,17 42,21 42,79 38,83 22,83 18,79 18,21",
    "1":"0,15 30,0 60,0 60,100 20,100 20,25 0,32",
    "2":"0,12 12,0 48,0 60,12 60,44 18,74 18,83 60,83 60,100 0,100 0,65 42,35 42,21 38,17 22,17 18,21 18,30 0,30",
    "3":"0,0 60,0 60,18 36,40 48,40 60,52 60,87 47,100 12,100 0,88 0,71 18,71 18,79 22,83 38,83 42,79 42,61 37,56 15,56 15,41 40,17 0,17",
    "4":"0,56 35,0 54,0 54,57 60,57 60,73 54,73 54,100 36,100 36,73 0,73/16,57 36,57 36,25",
    "5":"0,0 60,0 60,17 18,17 18,39 47,39 60,52 60,87 47,100 13,100 0,87 0,71 18,71 18,79 22,83 38,83 42,79 42,60 38,56 0,56",
    "6":"0,14 14,0 53,0 53,17 23,17 18,22 18,39 48,39 60,51 60,87 47,100 13,100 0,87/18,56 38,56 42,60 42,79 38,83 22,83 18,79",
    "7":"0,0 60,0 60,20 25,100 5,100 41,17 0,17",
    "8":"0,13 13,0 47,0 60,13 60,40 51,49 60,58 60,87 47,100 13,100 0,87 0,58 9,49 0,40/22,17 38,17 42,21 42,37 38,41 22,41 18,37 18,21/22,57 38,57 42,61 42,79 38,83 22,83 18,79 18,61",
    "9":"0,13 13,0 47,0 60,13 60,86 46,100 7,100 7,83 37,83 42,78 42,61 12,61 0,49/22,17 38,17 42,21 42,44 22,44 18,40 18,21",
    "'":"10,0 60,0 60,58 16,100 0,100 10,55",
    "-":"0,0 60,0 60,100 0,100",
    ".":"0,0 60,0 60,100 0,100",
    "/":"37,0 60,0 22,100 0,100",
    "~":"0,42 15,13 41,49 60,8 60,57 44,91 17,57 0,94",
    ":":"0,0 20,0 20,100 0,100/40,0 40,100 60,100 60,0",
    "^":"0,70 24,0 36,0 60,70 60,100 49,100 30,45 11,100 0,100",
}


def glyph(letter, w, h):
    mask = Image.new("L", (w * 3, h * 3))
    pen = ImageDraw.Draw(mask)
    for i, path in enumerate(FORMS[letter].split("/")):
        coords = [tuple(map(int, pair.split(","))) for pair in path.split()]
        pen.polygon([(x*w/20, y*h*.03) for x, y in coords], 255 if not i or letter == ":" else 0)
    return mask.resize((w, h), Image.Resampling.LANCZOS)


def word(text, height, width, gap):
    sizes = [round(width * (.38 if ch in "I1" else 1)) for ch in text]
    mask = Image.new("L", (sum(sizes) + gap * (len(text)-1), height))
    x = 0
    for ch, w in zip(text, sizes):
        if ch != " ":
            mask.paste(glyph(ch, w, height), (x, 0))
        x += w + gap
    return mask


def place(im, mask, center, color, trim=None, line=0):
    x, y = center
    if line:
        pad = ImageOps.expand(mask, line).filter(ImageFilter.MaxFilter(line*2 + 1))
        im.paste(trim, (x-pad.width//2, y-pad.height//2), pad)
    im.paste(color, (x-mask.width//2, y-mask.height//2), mask)


def badge(im, center, diameter):
    graphic = Image.open(SHIELD).convert("RGBA")
    graphic = graphic.crop(graphic.getbbox()).resize((diameter, diameter), Image.Resampling.LANCZOS)
    x, y = center
    im.paste(graphic.convert("RGB"), (x-diameter//2, y-diameter//2), graphic.getchannel("A"))


def alphabet(numbers, helmet, ink, edge):
    # The renderer advances by cells. Narrow glyphs must stay centered.
    size = ((512 if numbers else 1024), 64) if helmet else (4096, 256)
    layer = Image.new("RGBA", size, edge+"00")
    chars = "0123456789" if numbers else "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for i, ch in enumerate(chars):
        if numbers:
            x = round(105 + i*201.5)
            w, h, y, line = (44 if ch == "1" else 114), 202, 131, 8
            if helmet:
                x, w, h, y, line = round(x/4), round(w/4), 50, 33, 2
        elif helmet:
            x, w, h, y, line = round(20 + i*38), (9 if ch == "I" else 24), 50, 31, 2
        else:
            x, w, h, y, line = round(43 + i*76), (14 if ch == "I" else 44), 104, 145, 3
        place(layer, glyph(ch, w, h), (x, y), ink, edge, line)
    if not helmet and not numbers:
        for ch,x,y,w,h in [("'",2025,109,14,22),("-",2093,161,28,12),(".",2174,192,12,12),
                            ("/",3273,79,29,24),("~",3372,80,46,21),(":",3468,80,37,22),("^",3565,80,44,22)]:
            place(layer, glyph(ch,w,h), (x,y), ink, edge, 2)
        for ch,x in zip("AEIOULDCRSNT", (2263,2355,2430,2507,2597,2673,2741,2832,2919,3007,3097,3172)):
            tall = ch in "ILDT"
            mark = glyph(ch, 14 if ch in "IL" else 43, 95 if tall else 73)
            place(layer, mark, (x, 149 if tall else 160), ink, edge, 3)
    return layer


def fabric(im, base):
    # On garment color maps alpha follows cloth coverage, not opacity.
    layer = im.convert("RGBA")
    delta = ImageChops.difference(im, Image.new("RGB", im.size, base))
    r, g, b = delta.split()
    layer.putalpha(ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda x: 0 if x > 9 else 255))
    return layer


def make(option, away, revised=True, record=None):
    classic = option == "A"
    base = (DARK if classic else RED) if away else IVORY
    shoulder = ROYAL if classic else DARK
    ink = WHITE if away else ROYAL
    edge = RED if classic else DARK
    accent = RED if classic or not away else WHITE
    light = ICE if away else IVORY
    maps = {}
    jersey = Image.new("RGB", (2048, 1024), base)
    pen = ImageDraw.Draw(jersey)
    for x, half, depth in [(512, 185, 166), (1536, 196, 81)]:
        if classic:
            for direction in (-1, 1):
                def wing(off, color):
                    pen.polygon([(x+direction*a, b+off) for a,b in
                                 [(116,-32),(494,-32),(494,230),(388,213),(296,116),(160,53)]], color)
                wing(18, accent)
                wing(11, base)
                wing(0, shoulder)
        pen.line([(x-half,0),(x-half+36,int(depth*.53)),(x-79,depth-16),(x,depth),
                  (x+79,depth-16),(x+half-36,int(depth*.53)),(x+half,0)],
                 RED if away and classic else shoulder, 42, joint="curve")
    if classic:
        # Leave a gap between U and B for the placket.
        for dx in (-31,31):
            if revised:
                pen.line((512+dx,169,512+dx,286),ROYAL,3)
                pen.line((512+dx,498,512+dx,1024),ROYAL,3)
            else:
                pen.line((512+dx,169,512+dx,1024),ROYAL,3)
        for x, label in [(363,"CU"),(661,"BA")]:
            center=(x+(15 if label=="CU" else -15),392) if revised else (x,357)
            letters=word(label,178,111,18)
            place(jersey,letters,center,ink,edge,7)
            if record is not None:
                mask=Image.new("L",jersey.size)
                place(mask,letters,center,255,255,7)
                record.append(mask)
        for x in (1014,1034):
            pen.line((x,300,x,1024),ROYAL,10)
    else:
        # Rising sash with a split trailing edge and a pair of speed stripes.
        for off, color in [(0,DARK),(23,WHITE),(33,ROYAL),(53,WHITE),(61,DARK)]:
            pen.polygon([(0,290+off),(1024,126+off),(1024,389),(0,553)],color)
        # Rear name field stays clear below the shoulder line.
        pen.rectangle((1024,0,2047,1023),base)
        pen.polygon([(1024,0),(2047,0),(2047,95),(1536,156),(1024,95)],DARK)
        pen.line((1024,112,1536,173,2047,112),ROYAL,12)
        for i,ch in enumerate("CUBA"):
            mask = ImageOps.expand(glyph(ch,107,147),16)
            mask = mask.transform(mask.size,Image.Transform.AFFINE,(1,.12,-10,.16,1,-11),
                                  resample=Image.Resampling.BICUBIC)
            place(jersey,mask,((300,432,592,724)[i],395-i*22),WHITE)
    # Separate UV island used by all modeled buttons.
    pen.rectangle((958,0,1090,128),base)
    maps["jersey-color"] = fabric(jersey,base)
    sleeves = Image.new("RGB",(1024,1024),base if classic else DARK)
    pen = ImageDraw.Draw(sleeves)
    for y in (0,363):
        if classic:
            pen.polygon([(0,y),(728,y),(728,y+104),(500,y+90),(364,y+62),(228,y+90),(0,y+104)],ROYAL)
            pen.rectangle((0,y+329,728,y+346),ROYAL)
            pen.rectangle((0,y+347,728,y+357),RED)
        else:
            for offset, color, thick in [(0,ROYAL,53),(58,accent,9),(74,WHITE,5)]:
                pen.line((0,y+257+offset,364,y+211+offset,728,y+257+offset),color,thick)
        badge(sleeves,(364,y+184 if classic else y+143),153 if classic else 142)
    maps["sleeves-color"] = fabric(sleeves,base if classic else DARK)
    pants = Image.new("RGB",(2048,2048),light)
    pen = ImageDraw.Draw(pants)
    pen.rectangle((0,0,2047,154),ROYAL if classic else DARK)
    for x in (526,1521):
        pen.rectangle((x-19,280,x+19,2047),ROYAL if classic else DARK)
        pen.rectangle((x-6,280,x+6,2047),RED)
        if not classic:
            pen.rectangle((x-36,280,x-26,2047),ROYAL)
            pen.rectangle((x+26,280,x+36,2047),ROYAL)
    maps["pants-color"] = fabric(pants,light)
    cap = Image.new("RGB",(1024,1024),ROYAL if classic else DARK)
    pen = ImageDraw.Draw(cap)
    if not classic:
        pen.rectangle((0,810,860,1023),RED)
    pen.ellipse((34,44,126,134),RED if classic else WHITE)
    badge(cap,(307,661),184)
    maps["cap-color"] = cap
    for name, center, size in [("helmet",(292,215),163),("helmetnew",(536,144),131)]:
        helmet = Image.new("RGB",(1024,1024),ROYAL if classic else DARK)
        badge(helmet,center,size)
        maps[name+"-color"] = helmet
        maps[name+"-roughness"] = Image.new("RGB",(512,512),"#edf3f6")
    for part in ("highsocks","stirrupsocks","stirrupsockslow"):
        sock = Image.new("RGB",(512,512),ROYAL if classic else DARK)
        pen = ImageDraw.Draw(sock)
        for y,color,thick in [(85,WHITE,8),(100,RED,19),(127,WHITE,8)]:
            pen.rectangle((0,y,511,y+thick),color)
        if part!="highsocks":
            y = 280 if part.endswith("low") else 170
            for x in (0,256,512):
                pen.rounded_rectangle((x-84,y,x+84,670),84,WHITE)
        maps[part+"-color"] = sock
    maps["longsleeves-color"] = Image.new("RGB",(8,4),ROYAL)
    maps["tshirt-color"] = Image.new("RGBA",(512,256),DARK+"00")
    jacket = Image.new("RGB",(1024,1024),DARK)
    badge(jacket,(351,190),111)
    maps["jacket-color"] = jacket
    for helmet in (False,True):
        for nums in (False,True):
            key = ("helmet" if helmet else "") + ("numbers" if nums else "letters")
            maps[key+"-color"] = alphabet(nums,helmet,WHITE if helmet else ink,
                                          RED if helmet else edge)
    for part in ("jersey","sleeves","numbers","letters","tshirt","pants","cap","jacket",
                 "helmetnumbers","helmetletters"):
        # Helmet type uses the two XY components. Other maps carry full XYZ.
        neutral = (128,128,0,0) if part.startswith("helmet") else (128,128,255,0)
        maps[part+"-normal"] = Image.new("RGBA",maps[part+"-color"].size,neutral)
    return maps


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    args = parser.parse_args()
    for option in ("A","B"):
        for side in ("HOME","AWAY"):
            folder = args.out / option / side
            folder.mkdir(parents=True,exist_ok=True)
            for key, image in make(option,side == "AWAY").items():
                image.save(folder / (key + ".png"))
