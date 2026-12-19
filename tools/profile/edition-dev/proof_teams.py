"""Inspect decoded uniform files on local fit geometry. Keep outputs in private work."""
import argparse
import csv
import json
from pathlib import Path
import string
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw

import country_art
from cuba_art import word
from edition_paths import RUNTIME
import texbank

sys.path.insert(0, str(RUNTIME / "uniforms"))
import build_teams as kits

AA = Image.Resampling.LANCZOS


def decode(entry, raw, level):
    """Use coordinate addressing independent of the encoder's tile iterator."""
    w, h = level.width, level.height
    bc = {7: 3, 13: 1, 22: 7}[entry.format_id]
    step = 8 if bc == 1 else 16
    y, x = np.indices(((h+3)//4, (w+3)//4), dtype=np.int32)
    block = (y//8 * (level.padded_width//32) + x//8)*64
    for i in range(3):
        block += (((x >> i & 1) + 2*(y >> i & 1)) << (2*i))
    view = np.frombuffer(raw, np.uint8, level.size, level.offset).reshape(-1, step)
    return Image.frombytes("RGBA", (w,h), view[block].tobytes(), "bcn", (bc, "BC"+str(bc)))


def type_samples(maps, code, side, kind):
    atlas = maps[kind+"-color"]
    cells = {}
    for letter,x,y,w,h in country_art.boxes(code, side, kind):
        sample = atlas.crop((x-w//2, y-h//2, x-w//2+w, y-h//2+h))
        bounds = sample.getchannel("A").point(lambda a: 255 if a > 96 else 0).getbbox()
        if bounds is None:
            raise ValueError(f"{code} {side} empty {kind} {letter}")
        cells.setdefault(letter, sample.crop(bounds))
    return cells


def compose(cells, text, max_width, height, digits=False):
    extra = round(height*.33)
    parts = []
    for ch in text.upper():
        if ch == " ":
            parts.append(Image.new("RGBA",(height//3, height+extra)))
            continue
        base,*marks = unicodedata.normalize("NFD",ch)
        glyph = cells[base]
        scale = height / (211 if digits else 111)
        w, h = round(glyph.width*scale), round(glyph.height*scale)
        part = Image.new("RGBA",(max(w, height//3 if marks else w),height+extra))
        part.alpha_composite(glyph.resize((w,h),AA), ((part.width-w)//2,extra+(
            0 if base == "'" else (height-h)//2 if base == "-" else height-h)))
        for mark in marks:
            symbol = cells[{"\u0301":"Á","\u0303":"Ñ","\u0308":"Ü","\u0302":"Â"}[mark]]
            part.alpha_composite(symbol.resize((min(part.width,height//2),extra-3),AA),
                                 (max(0,(part.width-height//2)//2),0))
        parts.append(part)
    gap = max(2,round(height*(.075 if digits else .105)))
    line = Image.new("RGBA",(sum(p.width for p in parts)+gap*(len(parts)-1), height+extra))
    x = 0
    for part in parts:
        line.alpha_composite(part,(x,0))
        x += part.width + gap
    if line.width > max_width:
        line = line.resize((max_width,line.height),AA)
    return line


def wear(maps, left, number, cells, digits):
    base = maps["jersey-color"].convert("RGB")
    for text, atlas, width, h, x,y in [(left,cells,601,94,1536,248),
                                      (number,digits,320 if len(number)==2 else 165,306,1536,514),
                                      (number,digits,151 if len(number)==2 else 78,140,698,578)]:
        line = compose(atlas,text,width,h,atlas is digits)
        base.paste(line,(x-line.width//2, y+h//2-line.height),line)
    return dict(maps, **{"jersey-color":base})


def validate_type(cells, digits, helmet, players):
    """Check the complete printable roster and one/two-cell placement envelopes."""
    for ch in string.ascii_uppercase+"-'.":
        if ch not in cells:
            raise ValueError(f"missing {ch}")
    for player in players:
        label = compose(cells,player["last"],601,94)
        if label.width > 601 or not label.getbbox():
            raise ValueError("surname fit")
        if not (1 <= len(player["no"]) <= 2 and player["no"].isdigit()):
            raise ValueError("invalid number")
    for width, height, source in ((151,140,digits),(320,306,digits),(74,54,helmet)):
        samples = {}
        for digit in string.digits:
            glyph = source[digit]
            w = round(glyph.width * height / glyph.height)
            samples[digit] = glyph.resize((min(w,width//2-1),height),AA).getchannel("A")
        for label in list(string.digits)+[f"{n:02}" for n in range(100)]:
            masks = [samples[d] for d in label]
            if sum(mask.width for mask in masks)+len(masks)-1 > width:
                raise ValueError(f"number overflow {label}")
            if any(mask.getextrema()[1] < 192 for mask in masks):
                raise ValueError(f"empty digit in {label}")


def project(geo, maps, part):
    u,v,k = geo["uv"].T
    colors = np.zeros((len(k),3),np.float32)
    for i,name in enumerate(("jersey","sleeves","pants",part)):
        mask = np.rint(k) == i
        if not mask.any():
            continue
        im = np.asarray(maps[name+"-color"].convert("RGB"))
        colors[mask] = im[(v[mask]*len(im)).astype(int).clip(0,len(im)-1),
                          (u[mask]*im.shape[1]).astype(int).clip(0,im.shape[1]-1)]
    colors = np.clip(colors*geo["shade"][:,None]+geo["spec"][:,None],0,255)
    pixels = np.zeros((int(geo["h"]),int(geo["w"]),4),dtype=np.uint8)
    pixels[geo["y"],geo["x"],:3] = colors
    pixels[geo["y"],geo["x"],3] = 255
    return Image.fromarray(pixels)


def caption(im, title, x, y, height, color="white"):
    mask = word(title,height,round(.61*height),max(2,height//7))
    im.paste(color,(x,y),mask)


def render(out, geo, code, team, both):
    im = Image.new("RGB",(2880,1850),"#0b2037")
    draw = ImageDraw.Draw(im)
    caption(im,"INTERNATIONAL CLASSIC    /    "+team["name"].upper(),48,36,52)
    caption(im,code,2580,24,77,"#fadd64")
    for j,(maps,side) in enumerate(zip(both,kits.SIDES)):
        y = 122+850*j
        draw.rectangle((0,y,2880,y+844),fill="#dee6ea" if not j else "#adbdca")
        caption(im,side,40,y+30,32,"#112740")
        for i,key in enumerate(("front","back","cap","helmet","helmetnew")):
            image = project(geo[key],maps,key)
            if i < 2:
                target = image.resize((927,764),AA)
                pos = (18+i*935,y+80)
            else:
                image.thumbnail((312,274),AA)
                target = image
                pos = (1885+(i-2)*327,y+36)
            im.paste(target,pos,target)
        for i,title in enumerate(("CAP","HELMET I","HELMET II")):
            caption(im,title,1980+i*318,y+325,22,"#112740")
        for i,key in enumerate(("highsocks","stirrupsocks","stirrupsockslow")):
            sock = maps[key+"-color"].convert("RGB").resize((236,236),AA)
            im.paste(sock,(1896+240*i,y+404))
        sleeve = maps["sleeves-color"].convert("RGB")
        for i,x in enumerate((364,364) if code=="CUB" else (486,242)):
            cy = (184+363*i) if code=="CUB" else (157+364*i)
            patch = sleeve.crop((x-104,cy-104,x+104,cy+104))
            im.paste(patch.resize((160,160),AA),(2640,y+400+166*i))
        caption(im,"SOCKS    /    STIRRUPS",1900,y+666,21,"#112740")
        caption(im,"SLEEVES",2664,y+750,19,"#112740")
        # A strip of the actual helmet atlas without any resampling.
        backing = Image.new("RGB",(512,64),maps["helmet-color"].getpixel((0,0))[:3])
        digits = maps["helmetnumbers-color"]
        backing.paste(digits,(0,0),digits)
        im.paste(backing,(1896,y+722))
        caption(im,"DIGITS",2432,y+743,20,"#112740")
    caption(im,"OFFLINE FIT   /   SIMULATED PLAYER PLACEMENT",42,1822,17)
    im.save(out / "built" / (code+".png"),compress_level=3)


def check(args, code, team, players, geo):
    rgb_errors = {}
    both = []
    sample = max(players, key=lambda player:len(player["last"]))
    for j,side in enumerate(kits.SIDES):
        maps = {}
        for path,spec in team["banks"].items():
            if "/"+side+"/" not in path:
                continue
            entries = texbank.parse((args.pack / path).read_bytes())
            for name,e in entries.items():
                if e.format_id == 2:
                    continue
                raw = e.pixels()
                if kits.digest(raw) != spec["art"][name]:
                    raise ValueError(f"{code} {name}: wrong readback")
                for n,level in enumerate(e.levels):
                    result = decode(e, raw, level)
                    if name.endswith(("-normal","-roughness")) or name=="sleeveadlogos-color":
                        if any(hi-lo>1 for lo,hi in result.getextrema()):
                            raise ValueError(f"{code} {name}: nonuniform material at {n}")
                        if name=="sleeveadlogos-color" and result.getchannel("A").getbbox():
                            raise ValueError("visible advertisement")
                    if n == 0:
                        maps[name] = result
        if code != "CUB":
            panels = country_art.panels(args.designs,team["commit"],code,side)
            road = country_art.panels(args.designs,team["commit"],code,"AWAY")
            source, _ = country_art.components(code,side,panels,road["letters"])
        else:
            source = {p.stem:Image.open(p) for p in
                      (RUNTIME.parents[2]/"art/uniforms/CUB/A"/side).glob("*.png")}
        for key,read in maps.items():
            expected = source[key].convert("RGBA")
            diff = np.abs(np.float32(expected)-np.float32(read))
            mae = diff.mean(axis=(0,1))
            rgb_errors[side,key] = float(max(mae))
            if max(mae) > 12:
                raise ValueError(f"{code} {side} {key}: excessive channel error {mae}")
        cells = type_samples(maps,code,side,"letters")
        digits = type_samples(maps,code,side,"numbers")
        helmet = type_samples(maps,code,side,"helmetnumbers")
        type_samples(maps,code,side,"helmetletters")
        validate_type(cells,digits,helmet,players)
        number = sample["no"] if len(sample["no"])==2 else "28"
        both.append(wear(maps,sample["last"],number,cells,digits))
    render(args.out,geo,code,team,both)
    return [code,len(players),sample["last"],len(sample["last"]),round(max(rgb_errors.values()),3)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("pack","designs","fit","out"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--team",action="append")
    parser.add_argument("--bundle",type=Path,default=kits.HERE / "teams")
    args=parser.parse_args()
    (args.out/"built").mkdir(exist_ok=True,parents=True)
    geo={k:dict(np.load(args.fit/(k+".npz"))) for k in ("front","back","helmet","helmetnew","cap")}
    manifest=json.loads((args.bundle/"manifest.json").read_bytes())
    roster=json.loads((RUNTIME/"rosters-r2.json").read_bytes())
    summary=[]
    for item in roster["teams"]:
        code=item["code"]
        if args.team and code not in args.team:
            continue
        summary.append(check(args,code,manifest["teams"][code],item["players"],geo))
        print(code,summary[-1][-1],flush=True)
    if not args.team:
        with (args.out/"names.csv").open("w",encoding="utf-8",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(["code","players","longest","characters","worst_mean_channel_error"])
            writer.writerows(summary)
        overview=Image.new("RGB",(3200,4*516),"#0b2037")
        for i,code in enumerate(kits.CODES):
            card=Image.open(args.out/"built"/(code+".png"))
            overview.paste(card.resize((798,513),AA),(i%4*800,i//4*516))
        overview.save(args.out/"built/overview.png")
