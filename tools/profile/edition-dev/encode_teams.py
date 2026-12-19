"""Compile team artwork from an immutable design revision, never the working tree."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import country_art
import texart
import texbank
from encode_cuba import BUNDLE, FORMATS
import build_teams as kits
import build_cuba as cuba


def compress(im, entry, encoder):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "input.png"
        im.save(path, compress_level=1)
        command = [str(encoder), "-nologo", "-nogpu", "-dx10", "-sepalpha",
                   "-f", FORMATS[entry.format_id], "-m", str(entry.mips), "-o", folder]
        if entry.format_id == texbank.BC7:
            command.extend(["-bc", "q"])
        subprocess.run(command + [str(path)], check=True, stdout=subprocess.DEVNULL,
                       env=dict(os.environ, OMP_NUM_THREADS="4"))
        raw = texart.tile_dds(path.with_suffix(".dds").read_bytes(), entry)
    block = texbank.compress(raw)
    if texbank.decompress(block, len(raw)) != raw:
        raise ValueError("failed to verify compressed payload")
    return kits.digest(raw), block


def compile_team(game, repo, commit, code, name, pair, encoder, bundle, cache):
    banks = {}
    blocks = {}
    cuba_art = json.loads((BUNDLE / "uniforms.json").read_bytes())
    if code != "CUB":
        road = country_art.panels(repo, commit, code, "AWAY")
    for side, row in pair.items():
        if code != "CUB":
            panels = road if side == "AWAY" else country_art.panels(repo, commit, code, side)
            maps, palette = country_art.components(code, side, panels, road["letters"])
        directory = kits.directory(row)
        for file in sorted((game / directory).glob("*.TEX")):
            path = directory + "/" + file.name
            data = file.read_bytes()
            spec = banks[path] = {"sha256": kits.digest(data), "art": {}}
            if code == "CUB":
                spec["art"] = cuba_art[path]
                continue
            for key, entry in texbank.parse(data).items():
                if key == "colorpalette":
                    spec["palette"] = palette
                    continue
                im = maps[key]
                if im.size != (entry.width, entry.height):
                    raise ValueError(f"{code} {side} {key}: wrong panel size")
                fingerprint = (im.mode, kits.digest(im.tobytes()), entry.format_id, entry.levels)
                if fingerprint not in cache:
                    cache[fingerprint] = compress(im, entry, encoder)
                sha, block = cache[fingerprint]
                spec["art"][key] = sha
                blocks[sha] = block
    team = dict(ids={s: r["id"] for s, r in pair.items()}, name=name, banks=banks)
    if code != "CUB":
        target = bundle / (code + ".zip")
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for sha, block in sorted(blocks.items()):
                member = zipfile.ZipInfo(sha)
                member.create_system = 0
                archive.writestr(member, block, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        team.update(commit=commit, archive=kits.digest(target.read_bytes()))
    return team


def generate(game, repo, ref, encoder, bundle, selected):
    if kits.digest(encoder.read_bytes()) != texart.ENCODER_SHA256:
        raise ValueError("unrecognized encoder")
    commit = country_art.resolve(repo, ref)
    catalog = json.loads((game / kits.CATALOG).read_bytes())
    recipe = json.loads((texart.HERE / "recipe.json").read_bytes())
    base = {path: kits.digest((game / path).read_bytes()) for path in (kits.CATALOG, kits.RULES)}
    if base != {path: sha for path, sha in json.loads((BUNDLE / "base.json").read_bytes()).items()
                if path in base}:
        raise ValueError("expected original 1.00 catalogues")
    bundle.mkdir(parents=True, exist_ok=True)
    index = bundle / "manifest.json"
    manifest = json.loads(index.read_bytes()) if selected else {"base": base, "teams": {}}
    cache = {}
    for i, code in enumerate(kits.CODES):
        if selected and code not in selected:
            # Advance provenance only if the full input tree is identical.
            if code != "CUB":
                old = manifest["teams"][code]
                refs = [rev+":designs/"+code for rev in (old["commit"], commit)]
                trees = country_art.git(repo, "rev-parse", *refs).splitlines()
                if len(trees) == 2 and trees[0] == trees[1]:
                    old["commit"] = commit
            continue
        _, pair = kits.rows_for(catalog, i)
        rec = next(t for t in recipe["teams"] if t["id"] == i)
        if rec["abbr"] != code:
            raise ValueError("country order changed")
        print(f"Compiling {code}", flush=True)
        item = compile_team(game, repo, commit, code, rec["name"], pair, encoder, bundle, cache)
        manifest["teams"][code] = item
    index.write_bytes((json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("game", "designs", "encoder"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--team", choices=kits.CODES, action="append")
    parser.add_argument("--bundle", type=Path, default=BUNDLE / "teams")
    parser.add_argument("--out", type=Path, help="also build all local uniform files here")
    args = parser.parse_args()
    generate(args.game, args.designs, args.commit, args.encoder.resolve(), args.bundle, args.team)
    if args.out:
        kits.build(args.game, args.out, args.bundle)
