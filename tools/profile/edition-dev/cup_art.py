"""Maintainer only. Rebuild tools/profile/edition/cup/ from the tournament drawings in art/tournament/.

cup_art.py --game <1.00 root> --encoder <approved executable> [--preview <folder>]
Only the pre-tiled payloads and their manifest are needed by the overlay builder.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from PIL import Image, ImageDraw

from edition_paths import RUNTIME
import cup
import texart
import texbank
import trophy_shape
import trophy_surface

DRAWINGS = RUNTIME.parents[2] / "art" / "tournament"
DXGI = {texbank.BC1: "BC1_UNORM", texbank.BC3: "BC3_UNORM", texbank.BC7: "BC7_UNORM"}
# The values around the original drawings: no relief, the same surface everywhere.
SOLID = {"blank": (6, 39, 32, 0), "patch-flat": (128, 128, 128, 0), "sign-flat": (128, 128, 0, 0),
         "sign-rough": (132, 130, 132, 255), "sign-ao": (247, 247, 247, 255), "cup-gold": (*trophy_surface.COLORS["gold"], 255)}
FLAT = struct.pack("<HHI", 0x8c3f, 0x7bff, 0xffffffff)  # (128,128,255), as in texart.py


def entry(width, height, fmt, mips):
    levels, at = [], 0
    for mip in range(mips):
        w, h = max(1, width >> mip), max(1, height >> mip)
        pw, ph = (w + 31) & ~31, (h + 31) & ~31
        size = pw * ph // (2 if fmt == texbank.BC1 else 1)
        levels.append(texbank.Level(at, size, w, h, pw, ph))
        at += size
    return texbank.Entry(0, width, height, mips, fmt, at, b"", 0, 0, tuple(levels))


def frame(name, width, height):
    """The drawing inside its frame: whole, centred, never stretched."""
    if name == "cup-color":
        return trophy_surface.color(width).convert("RGBA")
    if name == "cup-rough":
        return trophy_surface.roughness(width).convert("RGBA")
    if name in SOLID:
        return Image.new("RGBA", (width, height), SOLID[name])
    if name == "sign":
        # Opaque, on our dark green, with a thin gold line around it.
        board = Image.new("RGBA", (width, height), (6, 39, 32, 255))
        line, inner = max(1, width // 64), width * 82 // 100
        ImageDraw.Draw(board).rectangle((line * 2, line * 2, width - 1 - line * 2, height - 1 - line * 2),
                                        outline=(250, 194, 0, 255), width=line)
        logo = frame("final", inner, inner)
        board.alpha_composite(logo, ((width - inner) // 2, (height - inner) // 2))
        return board
    small = DRAWINGS / f"{name}-small.png"
    source = Image.open(small if small.exists() and min(width, height) <= 128 else DRAWINGS / f"{name}.png").convert("RGBA")
    if source.width * height == source.height * width:
        fitted = source
    else:
        fitted = source.crop(source.getchannel("A").getbbox())
    scale = min(width / fitted.width, height / fitted.height) * (1 if fitted is source else 0.94)
    if name == "round1" and max(width, height) <= 128:
        scale *= 0.72  # the bracket shows this slot larger than the other rounds, it would touch the team bars
    size = max(1, round(fitted.width * scale)), max(1, round(fitted.height * scale))
    # Premultiplied, so that the invisible background does not bleed into the edges.
    picture = fitted.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (width, height), (6, 39, 32, 0))
    canvas.paste(picture, ((width - size[0]) // 2, (height - size[1]) // 2))
    return canvas


def generate(game, encoder, output, preview, cache):
    if hashlib.sha256(encoder.read_bytes()).hexdigest() != texart.ENCODER_SHA256:
        raise ValueError("unrecognized encoder")
    keys = set()
    for path in cup.BANKS:
        if path in cup.TEXTS or path in cup.BANDS or path == cup.OSD2 or path == cup.SHAPE:
            continue
        small = path.endswith("_SMALL")
        bank = path[:-6] if small else path
        keys.update((key, small) for key in cup.slots(bank, (game / bank).read_bytes(), small).values())
    payloads = {}
    formats = {suffix: fmt for fmt, suffix in cup.FORMATS.items()}
    with tempfile.TemporaryDirectory() as tmp:
        for key, small in sorted(keys):
            name, width, height, mips, suffix = re.fullmatch(r"(.+)_(\d+)x(\d+)_(\d+)\.(bc\d)", key).groups()
            width, height, mips, fmt = int(width), int(height), int(mips), formats[suffix]
            target = entry(width, height, fmt, mips)
            if name == "flat":
                pixels = FLAT * (target.size // 8)
            elif name == "cup-metal":
                pixels = trophy_surface.metal(target)
            else:
                png = Path(tmp) / f"{key}.png"
                frame(name, width, height).save(png)
                if preview:
                    preview.mkdir(parents=True, exist_ok=True)
                    frame(name, width, height).save(preview / f"{key}.png")
                # The encoder needs minutes for the large ones: keep its results by content.
                kept = cache / (hashlib.sha256(png.read_bytes()).hexdigest() + f"-{mips}-{suffix}.dds")
                if not kept.exists():
                    subprocess.run([str(encoder), "-nologo", "-nogpu", "-y", "-dx10", "-sepalpha", "-f", DXGI[fmt],
                                    "-m", str(mips), "-o", tmp, str(png)], check=True, stdout=subprocess.DEVNULL)
                    cache.mkdir(parents=True, exist_ok=True)
                    kept.write_bytes((Path(tmp) / f"{key}.dds").read_bytes())
                    print("encoded", key, flush=True)
                pixels = texart.tile_dds(kept.read_bytes(), target)
            payloads[key] = pixels.ljust(texbank.RECORD, b"\0") if small else pixels
    payloads["cup.shape"] = trophy_shape.tables(cup.POINTS, cup.CORNERS)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, pixels in sorted(payloads.items()):
        (output / name).write_bytes(pixels)
        manifest[name] = hashlib.sha256(pixels).hexdigest()
    (output / "manifest.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
    print(len(manifest), "payloads,", sum(map(len, payloads.values())), "bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--encoder", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=RUNTIME / "cup")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    generate(args.game, args.encoder.resolve(), args.out, args.preview, args.cache)
