"""Maintainer only. Run with --game <1.00 root> --encoder <approved executable>.

Rebuild art/ from the original shield PNGs. Only the pre-tiled payloads and
their manifest are needed by the overlay builder.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from edition_paths import RUNTIME as HERE
import texbank

MASTERS = HERE.parents[2] / "art" / "emblems"
ENCODER_SHA256 = "0b45ededa2cd2ef99e90bdbbc4c201ed96e1cf6497ce188c8a6aedca91f7fa3c"
# BC7 mode 6, both endpoints RGBA zero, all selectors zero.
TRANSPARENT = b"\x40" + bytes(15)


def tile_order(width, height):
    """Yield linear BC7 block indices in PS4 thin tile order, including padding."""
    cols, rows = width // 4, height // 4
    for y in range(0, rows, 8):
        for x in range(0, cols, 8):
            for i in range(64):
                dx = (i & 1) | ((i >> 1) & 2) | ((i >> 2) & 4)
                dy = ((i >> 1) & 1) | ((i >> 2) & 2) | ((i >> 3) & 4)
                yield (y + dy) * cols + x + dx if y + dy < rows and x + dx < cols else None


def tile(linear, width, height):
    if len(linear) != width * height:
        raise ValueError("wrong BC7 image size")
    blocks = []
    for index in tile_order(width, height):
        if index is None:
            blocks.append(TRANSPARENT)
        else:
            blocks.append(linear[index * 16:index * 16 + 16])
    return b"".join(blocks)


def detile(tiled, width, height):
    linear = bytearray(width * height)
    for i, index in enumerate(tile_order(width, height)):
        if index is not None:
            linear[index * 16:index * 16 + 16] = tiled[i * 16:i * 16 + 16]
    return bytes(linear)


def centered(dds, width, height, mips):
    """Frame a square shield in the wide canvas without stretching it."""
    if (dds[:4] != b"DDS " or dds[84:88] != b"DX10"
            or struct.unpack_from("<II", dds, 12) != (height, height)
            or struct.unpack_from("<I", dds, 28)[0] != mips
            or struct.unpack_from("<I", dds, 128)[0] != 98
            or len(dds) != 148 + height * height or mips != 1
            or width < height or (width - height) % 8):
        raise ValueError("expected a square BC7_UNORM DDS at the requested size")
    margin = TRANSPARENT * ((width - height) // 8)
    stride = height * 4
    return b"".join(margin + dds[i:i + stride] + margin
                    for i in range(148, len(dds), stride))


def generate(game, encoder, output):
    if hashlib.sha256(encoder.read_bytes()).hexdigest() != ENCODER_SHA256:
        raise ValueError("unrecognized encoder")
    recipe = json.loads((HERE / "recipe.json").read_text(encoding="utf-8"))
    teams = {team["id"]: team["abbr"] for team in recipe["teams"]}
    payloads = {}
    groups = {}
    for path, expected in recipe["base"].items():
        if not path.endswith(".TEX"):
            continue
        data = (game / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"wrong base bank: {path}")
        entries = texbank.parse(data)
        for small in (False, True):
            if small and path + "_SMALL" not in recipe["base"]:
                continue
            for key, art in texbank.slots(entries, small).values():
                if not art.master:
                    # BC1 selector 3 interpolates RGB565 endpoints to (128,128,255).
                    # Constant blocks have the same order in every tile.
                    block = struct.pack("<HHI", 0x8c3f, 0x7bff, 0xffffffff)
                    pixels = block * (art.width * art.height // 16)
                    payloads[key] = pixels.ljust(texbank.RECORD, b"\0")
                    continue
                i = texbank.CLUBS.index(art.club)
                src = MASTERS / f"{i}-{teams[i]}-{art.master}.png"
                groups.setdefault((art.height, art.mips), {})[key] = (src, art.width)

    for (height, mips), targets in sorted(groups.items()):
        with tempfile.TemporaryDirectory() as tmp:
            sources = sorted({str(src) for src, _ in targets.values()})
            subprocess.run([str(encoder), "-nologo", "-nogpu",
                            "-f", "BC7_UNORM", "-m", str(mips), "-w", str(height),
                            "-h", str(height), "-o", tmp, *sources], check=True)
            for key, (source, width) in targets.items():
                dds = (Path(tmp) / (source.stem + ".dds")).read_bytes()
                linear = centered(dds, width, height, mips)
                pixels = tile(linear, width, height)
                if detile(pixels, width, height) != linear:
                    raise ValueError(f"tile verification failed: {key}")
                payloads[key] = pixels

    output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, pixels in sorted(payloads.items()):
        (output / name).write_bytes(pixels)
        manifest[name] = hashlib.sha256(pixels).hexdigest()
    (output / "manifest.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--encoder", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=HERE / "art")
    args = parser.parse_args()
    generate(args.game, args.encoder.resolve(), args.out)
