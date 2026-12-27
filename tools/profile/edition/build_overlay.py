"""Build the International Classic overlay from the player's own MLB The Show 24 1.00 files.

Usage: build_overlay.py --game <1.00 game folder> --out <pack folder>

Reads recipe.json beside this script. Every source file must match its known 1.00 SHA-256.
Use --check --game <folder> [--originals <store>] [--source <folder>] --report <file> to check the base.
Use --collect --game <folder> --originals <store> [--source <folder>] --report <file> to keep verified copies.
Use --game <folder> --out <pack folder> --originals <store> to build from the store.
Ship this folder including rosters-r2.json, coaches-r1.json, tones-r1.json and birthplaces.json. Regenerate
both in the source tree when changing the roster or its order.
Writes <out>/files/<game-relative path> for each replaced file and <out>/pack.json.
The same recipe and the same game files always give byte-identical output.
Exit 0 on success; otherwise one line on stderr saying why.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

# The launcher runs this with an embedded Python whose ._pth file puts it in isolated mode: the script's own
# folder is not on sys.path there, so add it before importing the sibling modules.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

sys.dont_write_bytecode = True

import cup  # noqa: E402
import originals  # noqa: E402
import players  # noqa: E402
import texbank  # noqa: E402
from uniforms import build_teams  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROSTERS = "FRONTEND/STATS/ROSTERS.BIN"
# D_TEAM_PROF in ROSTERS.BIN: count (u32) at 0x1714, first row at 0x1718, 95-byte rows.
COUNT_AT, FIRST_ROW, STRIDE = 0x1714, 0x1718, 95
FIELDS = {"city": (0, 20), "name": (20, 20), "abbr": (40, 4)}
ID_AT = 46


class Refused(Exception):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def text_field(value, size, what):
    if not isinstance(value, str) or not value:
        raise Refused(f"recipe: empty {what}")
    if not value.isascii():
        raise Refused(f"recipe: {what} '{value}' is not plain ASCII")
    raw = value.encode("ascii")
    if len(raw) >= size:
        raise Refused(f"recipe: {what} '{value}' is too long ({len(raw)} bytes, at most {size - 1})")
    return raw + b"\0" * (size - len(raw))


def edit_rosters(data, teams):
    out = bytearray(data)
    count = int.from_bytes(out[COUNT_AT:COUNT_AT + 4], "little")
    if count != 131:
        raise Refused(f"{ROSTERS}: expected 131 teams, found {count}")
    seen = set()
    for team in teams:
        tid = team.get("id")
        if not isinstance(tid, int) or not 0 <= tid < 16 or tid in seen:
            raise Refused(f"recipe: bad or repeated team id {tid!r}")
        seen.add(tid)
        row = FIRST_ROW + STRIDE * tid
        if int.from_bytes(out[row + ID_AT:row + ID_AT + 4], "little") != tid:
            raise Refused(f"{ROSTERS}: row {tid} does not hold team {tid}")
        for key, (offset, size) in FIELDS.items():
            out[row + offset:row + offset + size] = text_field(team.get(key), size, f"team {tid} {key}")
    if seen != set(range(16)):
        raise Refused("recipe: needs exactly the 16 teams 0-15")
    return bytes(out)


def write_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def load_art():
    art = Path(HERE) / "art"
    manifest = json.loads((art / "manifest.json").read_text(encoding="utf-8"))
    payloads = {}
    for name, expected in manifest.items():
        if not name.isascii() or not name.replace("_", "").replace(".", "").isalnum():
            raise Refused(f"edition art: invalid file name {name!r}")
        data = (art / name).read_bytes()
        if sha256(data) != expected:
            raise Refused(f"edition art: incorrect hash for {name}")
        payloads[name] = data
    return payloads


def edit_textures(sources):
    payloads = load_art()
    outputs, cache = {}, {}
    used = set()
    for path, data in sources.items():
        if not path.endswith(".TEX"):
            continue
        entries = texbank.parse(data)
        for small in (False, True):
            target = path + "_SMALL" if small else path
            if target not in sources:
                continue
            replacements = {}
            for name, (key, _) in texbank.slots(entries, small, path=path).items():
                if key not in payloads:
                    raise Refused(f"edition art: missing {key}")
                replacements[name] = payloads[key]
                used.add(key)
            if small:
                outputs[target] = texbank.rewrite_small(sources[target], entries, replacements)
            else:
                outputs[target] = texbank.rewrite(data, replacements, cache)
    if used != set(payloads) or set(outputs) != set(sources):
        raise Refused("edition art: inconsistent manifest or bank list")
    return outputs


def load_players(recipe):
    path = Path(HERE) / "rosters-r2.json"
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data) != recipe["roster_sha256"]:
        raise Refused("edition roster: incorrect rosters-r2.json hash")
    roster = json.loads(data)
    places = (Path(HERE) / "birthplaces.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(places) != recipe["birthplaces_sha256"]:
        raise Refused("edition roster: incorrect birthplace hash")
    codes = json.loads(places)
    if roster["revision"] != "r2" or (
            [(t["id"], t["code"]) for t in roster["teams"]] !=
            [(t["id"], t["abbr"]) for t in recipe["teams"]]):
        raise Refused("edition roster: unexpected revision or team order")
    for team in roster["teams"]:
        for player, place in zip(team["players"], codes[team["code"]], strict=True):
            player["birthplace"] = place
    return roster["teams"]


def load_tones(recipe):
    data = (Path(HERE) / "tones-r1.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(data) != recipe["tones_sha256"]:
        raise Refused("edition roster: incorrect tones-r1.json hash")
    return json.loads(data)["players"]


def load_coaches(recipe):
    data = (Path(HERE) / "coaches-r1.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(data) != recipe["coaches_sha256"]:
        raise Refused("edition roster: incorrect coaches-r1.json hash")
    coaches = {team["abbr"]: [] for team in recipe["teams"]}
    for person in json.loads(data)["people"]:
        coaches[person["team"]].append(person)
    if any([p["place"] for p in people] != ["manager", "hitting", "pitching", "first base", "third base"]
           for people in coaches.values()):
        raise Refused("edition roster: every country needs its five coaches in order")
    return coaches


SPARE = 200 * 10**6  # a file is written beside the old one first, and the largest has 172 MB


def check_space(out):
    """Before anything is written: a full drive would end the build after minutes, with a message nobody understands.
    What an earlier build has left in the folder is written over, so it counts."""
    whole = json.loads((Path(HERE) / "pack-size-v1.json").read_bytes())["bytes"]
    there = sum(os.path.getsize(os.path.join(folder, name))
                for folder, _, names in os.walk(os.path.join(out, "files")) for name in names)
    need = max(0, whole - there) + SPARE
    place = Path(os.path.abspath(out))
    while not place.exists():
        place = place.parent
    free = shutil.disk_usage(place).free
    if free < need:
        raise Refused(f"Not enough free space on drive {place.drive or place}: International Classic needs "
                      f"{need // 10**6 + 1} MB for its files, {free // 10**6} MB are free. Make room and press Play again.")


def build(game, out, tournament=True):
    check_space(out)
    with open(os.path.join(HERE, "recipe.json"), "r", encoding="utf-8") as f:
        recipe = json.load(f)
    revision = recipe.get("revision", "")
    if recipe.get("edition") != "intl-classic" or not revision or "\n" in revision:
        raise Refused("recipe: wrong edition or revision")

    sources = {}
    for rel, expected in sorted(recipe["base"].items()):
        path = os.path.join(game, *rel.split("/"))
        try:
            with open(path, "rb") as f:
                data = f.read()
        except OSError:
            raise Refused(f"game file missing: {rel}")
        if sha256(data) != expected:
            raise Refused(f"game file {rel} is not the MLB The Show 24 1.00 original")
        sources[rel] = data

    outputs = players.build(sources, load_players(recipe),
                            lambda data: edit_rosters(data, recipe["teams"]), load_coaches(recipe),
                            load_tones(recipe))
    outputs.update(edit_textures({k: v for k, v in sources.items() if k.endswith((".TEX", ".TEX_SMALL"))}))
    if outputs.keys() != sources.keys():
        raise Refused("recipe: inconsistent input and output paths")

    base = {rel: sha256(data) for rel, data in sources.items()}
    del sources
    uniform_base, kits = build_teams.assemble(Path(game), Path(out) / "files")
    if base.keys() & uniform_base.keys():
        raise Refused("duplicate uniform and edition paths")
    base.update(uniform_base)
    outputs.update(kits)
    if tournament:
        changed, sources = cup.build(Path(game), outputs)
        outputs.update(changed)
        base.update(sources)

    files = []
    for rel in sorted(outputs):
        data = outputs[rel]
        write_atomic(os.path.join(out, "files", *rel.split("/")), data)
        files.append({"path": rel, "size": len(data), "sha256": sha256(data)})
    pack = {
        "edition": "intl-classic",
        "revision": revision,
        "files": files,
        "base": [{"path": rel, "sha256": base[rel]} for rel in sorted(base)],
    }
    write_atomic(os.path.join(out, "pack.json"),
                 (json.dumps(pack, indent=2, sort_keys=False) + "\n").encode("utf-8"))


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(1, f"{message}\n")


def main():
    parser = ArgumentParser()
    parser.add_argument("--game", required=True)
    parser.add_argument("--out")
    parser.add_argument("--without-tournament", action="store_true", help="for tests: leave the knockout and its look out")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--collect", action="store_true")
    parser.add_argument("--originals", type=lambda path: Path(os.path.abspath(path)))
    parser.add_argument("--source", type=lambda path: Path(os.path.abspath(path)))
    parser.add_argument("--report", type=lambda path: Path(os.path.abspath(path)))
    args = parser.parse_args()
    if args.check or args.collect:
        if args.report is None or args.out is not None:
            parser.error("--check and --collect require --report and do not take --out")
        if args.collect and args.originals is None:
            parser.error("--collect requires --originals")
    elif args.out is None or args.report is not None or args.source is not None:
        parser.error("build requires --out and does not take --report or --source")
    try:
        game = Path(os.path.abspath(args.game))
        if args.check or args.collect:
            return originals.check(game, args.originals, args.report,
                                   collect=args.collect, source=args.source)
        out = Path(os.path.abspath(args.out))
        if args.originals is not None:
            originals.verify_build_store(game, args.originals, out)
        build(str(args.originals or game), str(out), not args.without_tournament)
    except Exception as error:  # one line for the launcher, never a traceback
        lines = str(error).strip().splitlines()
        if isinstance(error, Refused) and lines:
            reason = lines[0]
        else:
            reason = f"edition pack build failed: {type(error).__name__}"
            if lines:
                reason += f": {lines[0]}"
        print(reason, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
