"""Maintainer-only compression of the two authored A kits. The player needs no encoder."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zlib

import texart
import texbank

BUNDLE = texart.HERE / "uniforms"
sys.path.insert(0, str(BUNDLE))
import build_cuba as kit

ART = texart.MASTERS.parent / "uniforms" / "CUB" / "A"
FORMATS = {texbank.BC3: "BC3_UNORM", texbank.BC7: "BC7_UNORM", texbank.BC1: "BC1_UNORM"}


def encode(game, encoder, out):
    if kit.digest(encoder.read_bytes()) != texart.ENCODER_SHA256:
        raise ValueError("unexpected encoder hash")
    sources = kit.sources(game)
    manifest = {}
    storage = out / "art"
    storage.mkdir(parents=True, exist_ok=True)
    cache = {}
    for bank in kit.BANKS:
        slots = manifest[bank] = {}
        for name, entry in texbank.parse(sources[bank]).items():
            if name == "colorpalette":
                continue
            src = ART / Path(bank).parent.name / (name + ".png")
            key = (kit.digest(src.read_bytes()), entry.format_id, entry.levels)
            if key not in cache:
                with tempfile.TemporaryDirectory() as tmp:
                    # Garment alpha is independent of color. Filter it separately.
                    command = [str(encoder), "-nologo", "-nogpu", "-dx10", "-sepalpha",
                               "-f", FORMATS[entry.format_id], "-m", str(entry.mips), "-o", tmp]
                    if entry.format_id == texbank.BC7:
                        command.extend(["-bc", "q"])
                    subprocess.run(command + [str(src)], check=True)
                    dds = (Path(tmp) / (src.stem + ".dds")).read_bytes()
                    pixels = texart.tile_dds(dds, entry)
                sha = kit.digest(pixels)
                (storage / (sha + ".z")).write_bytes(zlib.compress(pixels, 9))
                cache[key] = sha
            slots[name] = cache[key]
    (out / "uniforms.json").write_bytes((json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--encoder", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=BUNDLE)
    args = parser.parse_args()
    encode(args.game, args.encoder.resolve(), args.out)
