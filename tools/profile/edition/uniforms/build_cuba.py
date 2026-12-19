"""Build the separate offline Cuba A proof from a local 1.00 installation."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import texbank

KIT = "PS4/UNIFORMS/AL/BAL"
BANKS = [f"{KIT}/{side}/{part}.TEX" for side in ("HOME", "AWAY")
         for part in ("UNIFORM", "PANTS", "CAPHELMET")]
CATALOG = "FRONTEND/UNIFORMS/MLBUNIS.JSON"
RULES = "FRONTEND/UNIFORMS/MLBUNIRULES.JSON"
DEFAULTS = {1: "Cuba Home", 6: "Cuba Away"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources(game):
    expected = json.loads((HERE / "base.json").read_bytes())
    if set(expected) != set(BANKS + [CATALOG, RULES]):
        raise ValueError("unexpected uniform source list")
    result = {}
    for path, sha in expected.items():
        data = (game / path).read_bytes()
        if digest(data) != sha:
            raise ValueError(f"{path}: expected the original 1.00 file")
        result[path] = data
    return result


def selection(sources):
    catalog = json.loads(sources[CATALOG])
    rules = json.loads(sources[RULES])
    team = [item for item in catalog["uniforms"] if item["gameid"] == 0]
    if len(team) != 19 or {item["id"] for item in team if item["assetname"] in
                           ("home", "away")} != set(DEFAULTS):
        raise ValueError("unexpected home and away IDs")
    for item in team:
        code = item["id"]
        item["hideInFE"] = int(code not in DEFAULTS)
        if code in DEFAULTS:
            item.update(teamname="Cuba", dpy_name=DEFAULTS[code],
                        collarDecal=0, helmetDecal3D=0, slvDecals=0)
    kept = [rule for rule in rules["uni_rules"] if rule["teamid"] != 0]
    if len(kept) != rules["count"] - 5:
        raise ValueError("unexpected alternate rules")
    rules.update(uni_rules=kept, count=len(kept))
    return {key: json.dumps(value, ensure_ascii=False, indent=4).replace("\n", "\r\n").encode()
            for key, value in ((CATALOG, catalog), (RULES, rules))}


def read_art(sha, entry, folder):
    if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        raise ValueError("invalid uniform payload identifier")
    packed = (folder / (sha + ".z")).read_bytes()
    stream = zlib.decompressobj()
    data = stream.decompress(packed, entry.size + 1)
    if not stream.eof or stream.unused_data or len(data) != entry.size or digest(data) != sha:
        raise ValueError(f"invalid uniform payload {sha}")
    return data


def build(game, out, bundle=HERE):
    game, out = game.resolve(), out.resolve()
    original = sources(game)
    manifest = json.loads((bundle / "uniforms.json").read_bytes())
    if set(manifest) != set(BANKS):
        raise ValueError("incomplete uniform manifest")
    outputs = selection(original)
    cache = {}
    for path in BANKS:
        entries = texbank.parse(original[path])
        slots = manifest[path]
        if set(slots) != set(entries) - {"colorpalette"}:
            raise ValueError(f"{path}: incomplete surface list")
        replacements = {name: read_art(sha, entries[name], bundle / "art")
                        for name, sha in slots.items()}
        outputs[path] = texbank.rewrite(original[path], replacements, cache)

    for path in outputs:
        target = out / path
        if (game in target.resolve().parents or target.is_symlink()
                or target.exists() and target.stat().st_nlink > 1):
            raise ValueError(f"unsafe output location for {path}")
    for path, data in outputs.items():
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        print(f"{digest(data)}  {len(data):9}  {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    build(args.game, args.out)
