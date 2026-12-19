"""Rebuild country uniforms from a verified local base, using only the standard library."""
import argparse
import json
from pathlib import Path
import sys
import time
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_cuba as cuba
import texbank

SIDES = ("HOME", "AWAY")
CODES = "CUB JPN MEX VEN DOM PUR USA KOR TPE NED ITA CAN AUS PAN COL ISR".split()
CATALOG, RULES = cuba.CATALOG, cuba.RULES
digest = cuba.digest


def directory(row):
    return "PS4/UNIFORMS/" + row["uniform_path"] + "/" + row["assetname"].upper()


def rows_for(catalog, i):
    rows = [r for r in catalog["uniforms"] if r["gameid"] == i]
    pair = {r["assetname"].upper(): r for r in rows if r["assetname"] in ("home", "away")}
    if (set(pair) != set(SIDES) or rows[0] != pair["HOME"]
            or any(pair[s]["teamabb"].lower() != texbank.CLUBS[i] or
                   pair[s]["home_away"] != int(s == "HOME") for s in SIDES)):
        raise ValueError(f"unexpected kit directory for {CODES[i]}")
    return rows, pair


def selection(data, teams):
    catalog = json.loads(data[CATALOG])
    rules = json.loads(data[RULES])
    if catalog["count"] != len(catalog["uniforms"]) or rules["count"] != len(rules["uni_rules"]):
        raise ValueError("invalid uniform counts")
    for i, code in enumerate(CODES):
        rows, pair = rows_for(catalog, i)
        team = teams[code]
        for side, row in pair.items():
            if row["id"] != team["ids"][side]:
                raise ValueError(f"{code}: wrong default ID")
            row.update(dpy_name=team["name"] + " " + side.title(), teamname=team["name"],
                       hideInFE=0, namePlacement=1, frontnumplace=1, backnumplace=1,
                       helmetnumber=1, helmetname=0, helmetDecal3D=0, slvDecals=0,
                       collarDecal=0, caponly=0)
        for row in rows:
            if row["id"] in team["ids"].values():
                continue
            # Preserve global IDs and row ordering. A stale or random alternate
            # lookup still resolves to complete default assets for its side.
            source = pair["HOME" if row["home_away"] else "AWAY"]
            saved = row["id"], row["unitype"]
            row.update(source)
            row["id"], row["unitype"] = saved
            row["hideInFE"] = 1
    remaining = [r for r in rules["uni_rules"] if r["teamid"] not in range(len(CODES))]
    if len(remaining) != 42:
        raise ValueError("unexpected alternate rule set")
    rules.update(uni_rules=remaining, count=len(remaining))
    return {path: json.dumps(obj, indent=4, ensure_ascii=False).replace("\n", "\r\n").encode()
            for path, obj in ((CATALOG, catalog), (RULES, rules))}


def tint(raw, colors):
    """32x1 RGBA occupies four 8x8 Morton tiles. Keep unrelated material slots."""
    buf = bytearray(raw)
    for i, color in enumerate(colors):
        if color is None:
            continue
        at = (i // 8) * 256 + (i & 1)*4 + (i & 2)*8 + (i & 4)*16
        buf[at:at+3] = bytes.fromhex(color)
    return bytes(buf)


def load_base(game, path, expected):
    data = (game / path).read_bytes()
    if digest(data) != expected:
        raise ValueError(f"{path}: not the original 1.00 base")
    return data


def bank_bytes(data, spec, archive, code):
    entries = texbank.parse(data)
    cache, changes = {}, {}
    expected = set(entries) - {"colorpalette"}
    if set(spec["art"]) != expected:
        raise ValueError(f"{code}: inconsistent art directory")
    for name, sha in spec["art"].items():
        e = entries[name]
        if code == "CUB":
            raw = cuba.read_art(sha, e, HERE / "art")
        else:
            item = archive.getinfo(sha)
            if item.file_size > e.size + e.size//255 + 16:
                raise ValueError(f"{name}: oversized block")
            block = archive.read(item)
            raw = texbank.decompress(block, e.size)
            if digest(raw) != sha:
                raise ValueError(f"{name}: art hash mismatch")
            cache[raw] = block
        changes[name] = raw
    if "palette" in spec:
        changes["colorpalette"] = tint(entries["colorpalette"].pixels(), spec["palette"])
    return texbank.rewrite(data, changes, cache, uniform_palette=True)


def assemble(game, out, bundle=HERE / "teams"):
    """Return verified base hashes and finished banks before publishing any output."""
    game, out = game.resolve(), out.resolve()
    manifest = json.loads((bundle / "manifest.json").read_bytes())
    teams = manifest["teams"]
    if set(teams) != set(CODES):
        raise ValueError("incomplete team list")
    data = {p: load_base(game, p, manifest["base"][p]) for p in (CATALOG, RULES)}
    catalog = json.loads(data[CATALOG])
    inputs = {path: digest(raw) for path, raw in data.items()}
    for i, code in enumerate(CODES):
        team = teams[code]
        _, pair = rows_for(catalog, i)
        required = {directory(row) + "/" + f + ".TEX" for row in pair.values()
                    for f in ("CAPHELMET", "PANTS", "UNIFORM", "DECALS")
                    if f != "DECALS" or row["slvDecals"]}
        if set(team["banks"]) != required:
            raise ValueError(f"{code}: unexpected bank list")
        for path, spec in team["banks"].items():
            if path in inputs:
                raise ValueError(f"duplicate uniform path: {path}")
            inputs[path] = spec["sha256"]
        if code != "CUB" and digest((bundle / (code + ".zip")).read_bytes()) != team["archive"]:
            raise ValueError(f"{code}: wrong authored archive")
    for path in inputs:
        target = out / path
        if (game in target.resolve().parents or target.is_symlink()
                or target.exists() and target.stat().st_nlink > 1):
            raise ValueError(f"unsafe destination for {path}")
    outputs = selection(data, teams)
    for code in CODES:
        team = teams[code]
        archive = None if code == "CUB" else zipfile.ZipFile(bundle / (code + ".zip"))
        try:
            for path, spec in team["banks"].items():
                raw = load_base(game, path, spec["sha256"])
                outputs[path] = bank_bytes(raw, spec, archive, code)
        finally:
            if archive:
                archive.close()
    if outputs.keys() != inputs.keys():
        raise ValueError("inconsistent uniform inventory")
    return inputs, outputs


def build(game, out, bundle=HERE / "teams"):
    start = time.monotonic()
    _, outputs = assemble(game, out, bundle)
    for path, data in sorted(outputs.items()):
        dest = out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    print(f"{len(outputs)} files, {sum(map(len, outputs.values()))} bytes, {time.monotonic()-start:.2f} s")
    return {path: digest(data) for path, data in outputs.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    build(args.game, args.out)
