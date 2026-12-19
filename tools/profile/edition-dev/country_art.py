"""Read original kit panels from a pinned tree and compose the retail texture slots."""
import io
import string
import subprocess
import zipfile

from PIL import Image

from cuba_art import fabric

SHEET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789ÁÉÍÓÚÑÜÀÈÌÒÙÂÊÎÔÛÄËÏÖÃÕÇÅŠŽČĀĒĪŌŪÝŸ-'."
SIZES = {"jersey": (2048, 1024), "sleeves": (1024, 1024), "pants": (2048, 2048),
         "cap": (1024, 1024), "helmet": (1024, 1024), "helmet2": (1024, 1024),
         "socks": (512, 512), "socks_stirrup": (512, 512), "letters": (2000, 2048)}
RESAMPLE = Image.Resampling.LANCZOS


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref+"^{commit}").decode().strip()


def panels(repo, commit, code, side):
    prefix = f"designs/{code}/{side}/"
    files = git(repo, "archive", "--format=zip", commit, "--", prefix)
    result = {}
    with zipfile.ZipFile(io.BytesIO(files)) as archive:
        for key, size in SIZES.items():
            im = Image.open(io.BytesIO(archive.read(prefix + key + ".png")))
            if im.size != size or im.mode != ("RGBA" if key == "letters" else "RGB"):
                raise ValueError(f"{code}/{side}: bad {key} panel")
            im.load()
            result[key] = im
    return result


def cell(sheet, char):
    # Lowercase ñ requests the whole compound in the extra legacy slot.
    # Uppercase Ñ below requests just the detached tilde.
    i = SHEET.index(char.upper())
    x, y = (i % 10)*200, (i // 10)*256
    tile = sheet.crop((x, y, x+200, y+256))
    if char in "ÁÑÜÂ":
        tile = tile.crop((0, 0, 200, 54))
    bounds = tile.getbbox()
    if not bounds:
        raise ValueError(f"empty glyph {char}")
    return tile.crop(bounds)


def boxes(code, side, kind):
    """Independent optical bounds within the measured retail sampling cells."""
    small = kind.startswith("helmet")
    if "numbers" in kind:
        second = 2034 if code == "NED" and side == "HOME" else 2022 if code == "CAN" else 0
        for dx in ([0, second] if second and not small else [0]):
            for i in range(10):
                w = 64 if i == 1 else 130
                x = round(108 + i*201.25) + dx
                if small:
                    yield str(i), round(x/4), 33, w//4, 54
                else:
                    yield str(i), x, 131, w, 211
        return
    for i, ch in enumerate(string.ascii_uppercase):
        if small:
            yield ch, 21+38*i, 31, 12 if ch == "I" else 29, 54
        else:
            yield ch, 43+76*i, 145, 19 if ch == "I" else 52, 111
    if small:
        return
    yield "'", 2025, 110, 18, 25
    yield "-", 2090, 161, 34, 15
    # The alternate alphabet in the New York bank precedes the period.
    if code == "MEX":
        centers = (2162,2251,2327,2404,2492,2570,2642,2731,2818,2906,2992,3071)
        yield ".", 3230, 178, 16, 16
        yield "ñ", 3152, 114, 55, 130
    else:
        centers = (2263,2355,2430,2507,2597,2673,2741,2832,2919,3007,3097,3172)
        yield ".", 2174, 192, 16, 16
    for ch, x in zip("AEIOULDCRSNT", centers):
        tall = ch in "ILDT"
        yield ch, x, 148 if tall else 160, 17 if ch in "IL" else 48, 101 if tall else 80
    for mark, x in zip("ÁÑÜÂ", (3273,3372,3468,3565)):
        yield mark, x, 79, 42 if mark == "Á" else 51, 27


def atlas(sheet, code, side, kind, bg):
    size = (512 if "numbers" in kind else 1024, 64) if kind.startswith("helmet") else (4096, 256)
    result = Image.new("RGBA", size, (*bg, 0))
    for char, x, y, w, h in boxes(code, side, kind):
        mark = cell(sheet, char).resize((w,h), RESAMPLE)
        result.alpha_composite(mark, (x-w//2, y-h//2))
    return result


def dominant(im):
    return max(im.getcolors(im.width*im.height), key=lambda pair: pair[0])[1][:3]


def components(code, side, inputs, helmet_sheet):
    sheet = inputs["letters"]
    colors = sorted(cell(sheet, "8").getcolors(65536), reverse=True)
    inks = [rgb[:3] for count, rgb in colors if rgb[3] == 255]
    ink, rim = inks[0], inks[-1]
    body = dominant(inputs["jersey"])
    crown = inputs["cap"].getpixel((0, 0))
    brim = inputs["cap"].getpixel((200, 902))
    pants = dominant(inputs["pants"])
    maps = {}
    for key in ("jersey", "sleeves", "pants"):
        im = inputs[key]
        maps[key+"-color"] = fabric(im, dominant(im))
    maps["cap-color"] = inputs["cap"]
    for name, key in (("helmet", "helmet"), ("helmetnew", "helmet2")):
        maps[name+"-color"] = inputs[key]
        maps[name+"-roughness"] = Image.new("RGB", (512,512), "#edf3f6")
    maps["highsocks-color"] = inputs["socks"]
    maps["stirrupsocks-color"] = inputs["socks_stirrup"]
    maps["stirrupsockslow-color"] = inputs["socks_stirrup"]
    maps["longsleeves-color"] = Image.new("RGB", (8,4), crown)
    maps["tshirt-color"] = Image.new("RGBA", (512,256), (*crown, 0))
    jacket = Image.new("RGB", (1024,1024), crown)
    badge = inputs["cap"].crop((187,533,427,773)).resize((116,116), RESAMPLE)
    jacket.paste(badge, (291,131))
    maps["jacket-color"] = jacket
    for target in ("numbers", "letters"):
        maps[target+"-color"] = atlas(sheet, code, side, target, rim)
    # The approved road lettering has the light fill on every team. The home
    # lettering is often exactly the color of the shell, even on home kits.
    helmet_rim = [c[:3] for _, c in sorted(cell(helmet_sheet, "8").getcolors(65536), reverse=True)
                  if c[3] == 255][-1]
    for target in ("helmetnumbers", "helmetletters"):
        maps[target+"-color"] = atlas(helmet_sheet, code, side, target, helmet_rim)
    maps["sleeveadlogos-color"] = Image.new("RGBA", (1024,2048))
    for key in list(maps):
        if key.endswith("-color") and key[:-6] not in (
                "highsocks", "stirrupsocks", "stirrupsockslow", "helmet", "helmetnew", "longsleeves"):
            neutral = (128,128,0,0) if key.startswith("helmet") else (128,128,255,0)
            maps[key[:-6]+"-normal"] = Image.new("RGBA", maps[key].size, neutral)
    # Main, secondary, cloth and number inks. Retain the player's remaining
    # material values, unused cells and padding on the local installation.
    palette = [crown,brim,body,ink,ink,ink,ink,rim,crown,crown,brim,None,
               crown,brim,None,crown] + [None]*8 + [crown,brim,pants,None]
    return maps, [bytes(c).hex() if c is not None else None for c in palette]
