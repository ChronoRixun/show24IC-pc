"""Checks of the tournament look. test_cup.py [--game <1.00 root> --pack <build> --normal <built --without-tournament>]"""
import re
import argparse
import hashlib
import json
from pathlib import Path
import struct

from edition_paths import RUNTIME  # noqa: F401
import cup
import texbank
import trophy_shape


def raises(call, *args):
    try:
        call(*args)
    except ValueError:
        return True
    return False


def bank(entries):
    """A tiny bank: (name, width, height, format, mips, pixels)."""
    records, surfaces, blocks, total = b"", b"", b"", 0
    for name, width, height, fmt, mips, pixels in entries:
        block = texbank.compress(pixels)
        record = bytearray(208)
        record[:len(name)] = name.encode()
        struct.pack_into("<I", record, 0x44, len(pixels))
        struct.pack_into("<I", record, 0x50, len(block))
        struct.pack_into("<III", record, 0xa8, len(blocks), len(pixels), len(block))
        struct.pack_into("<HHH", record, 0xbc, fmt, width, height)
        record[0xc6], record[0xc8], record[0xc9] = mips, 32, 32
        records += record
        surfaces += bytes(32)
        blocks += block + bytes(-len(block) % 16)
        total += len(pixels)
    return b"TXSTPS4\0" + struct.pack("<5I", 8, len(blocks), total, len(entries), len(entries)) + bytes(20) + records + surfaces + blocks


def synthetic():
    ui, chest, grass = "PS4/UI/FRONTEND/FRONTEND.TEX", cup.SPORT, cup.GRASS
    expected = {"alds_128": "quarterfinals", "nlds_128_dark": "quarterfinals", "alcs": "semifinals", "nlcs_512": "semifinals",
                "wildcard_american_256": "round1", "wildcard_512": "round1", "worldseries_512": "final",
                "postseason_128": "tournament", "worldseries_512_n": "flat", "worldseries_n": "flat", "logo3_al_n": "flat",
                "logo1_nl": "tournament", "american_league": "tournament", "worldseriestext_512": "strip-final"}
    for name, drawing in expected.items():
        assert cup.picture(ui, name) == drawing, name
    # The Diamond Dynasty wild card slots and everything else stay.
    for name in ("wildcardslotsprite", "wildcard_defaultcard", "wildcardpillsprite", "wildcardunlockableview",
                 "worldseries_champions", "bar_ws", "logo1_bal", "logo1_all", "alds_64x", "xalds", "mlblogo_new"):
        assert cup.picture(ui, name) is None, name
    assert cup.picture(grass, "alds_c") == "grass-quarterfinals" and cup.picture(grass, "openingday") is None
    assert cup.picture(chest, "postseason-color") == "patch" and cup.picture(chest, "arm-rough") is None
    assert cup.picture(cup.TABLE, "ws_signlogo_basecolor") == "sign" and cup.picture(cup.TABLE, "podm_top_basecolor") is None
    assert cup.picture(cup.TROPHY, "gray_100") == "cup-metal" and cup.picture("PS4/STADIUMS/PROPS/WS_TROPHY.TEX", "gray_100") is None and cup.picture(cup.TROPHY, "ws_trophy-color") is None
    shape()
    old = bank([("one", 32, 32, 0x13, 1, b"a" * 1024), ("alds_128", 32, 32, 0x16, 1, b"b" * 1024), ("two", 32, 32, 2, 1, b"c" * 4096)])
    new = cup.rewrite(old, {"alds_128": b"d" * 1024}, {})
    assert cup.directory(new) == cup.directory(old)
    assert blocks(new) == [b"a" * 1024, b"d" * 1024, b"c" * 4096]
    assert raises(cup.rewrite, old, {"alds_128": b"d" * 1023}, {}) and raises(cup.directory, old[:-1])
    small = cup.rewrite_small(b"0" * 3072, old, {"alds_128": b"1" * 1024})
    assert small == b"0" * 1024 + b"1" * 1024 + b"0" * 1024 and raises(cup.rewrite_small, b"0" * 2048, old, {})
    for path, texts in cup.TEXTS.items():
        data = b"\0" + b"".join(t.encode() + b"\0" + (b"other\0" + t.encode() + b"\0" if t in cup.TWICE else b"") for t, _ in texts)
        edited = cup.edit_texts(path, data)
        for old, new in texts:
            at = data.index(b"\0" + old.encode() + b"\0") + 1
            shown, after = edited[at:edited.index(b"\0", at)], at + len(old) + 1
            assert shown == new.encode() if "/DISPLAYTEXT/" in path else shown.rstrip() == new.encode() and len(shown) == len(old)
            assert after == len(data) or edited[after - 1:after] == b"\0" != edited[after:after + 1]  # the next one starts where it did
        assert len(edited) == len(data) and b"World Series" not in edited and b"Wild Card" not in edited and b"Division Series" not in edited
        assert raises(cup.edit_texts, path, data + data)
    print("synthetic: names, untouched neighbours, sizes, texts and refusals PASS")


def shape():
    """Our cup, read back the way the game reads the file."""
    data = trophy_shape.tables(cup.POINTS, cup.CORNERS)
    assert data == cup.load_art()["cup.shape"], "cup.shape is older than trophy_shape.py"
    host = bytearray(b"x" * 174400)
    struct.pack_into("<8sI", host, 496, b"VOID_VBO", cup.POINTS)
    struct.pack_into("<8sI", host, 66032, b"VOID_EBO", cup.CORNERS)
    out = cup.edit_shape(bytes(host), data)
    assert len(out) == len(host) and raises(cup.edit_shape, bytes(host), data[:-1]) and raises(cup.edit_shape, b"x" * 174400, data)
    assert all(any(a <= i < a + n for a, n in cup.TABLES) for i in range(len(out)) if out[i] != host[i])
    index = struct.unpack_from(f"<{cup.CORNERS}H", out, cup.TABLES[3][0])
    assert max(index) < cup.POINTS
    drawn = 0
    for i in range(0, cup.CORNERS, 3):
        if len(set(index[i:i + 3])) < 3:
            continue
        drawn += 1
        p, n = zip(*((struct.unpack_from("<4f", out, 512 + 20 * j), struct.unpack_from("<8e", out, cup.TABLES[1][0] + 16 * j)) for j in index[i:i + 3]))
        face = trophy_shape.cross(trophy_shape.sub(p[1][:3], p[0][:3]), trophy_shape.sub(p[2][:3], p[0][:3]))
        assert all(q[3] == q[2] for q in p) and trophy_shape.dot(face, n[0][4:7]) > 0
        # Inside the ball around the old trophy, or the game might not draw it.
        assert all(q[0]**2 + (q[1] - 0.7677)**2 + q[2]**2 <= 0.87**2 for q in p)
    assert drawn == sum(len(tris) for _, tris in trophy_shape.build().parts)


def blocks(data):
    base = len(data) - struct.unpack_from("<I", data, 12)[0]
    result = []
    for i in range(struct.unpack_from("<I", data, 20)[0]):
        rel, size, length = struct.unpack_from("<III", data, 48 + 208 * i + 0xa8)
        result.append(texbank.decompress(data[base + rel:base + rel + length], size) if size < 1 << 21 else hashlib.sha256(data[base + rel:base + rel + length]).digest())
    return result


def real(game, pack, normal):
    art = cup.load_art()
    ours, plain = [{f["path"]: f["sha256"] for f in json.loads((p / "pack.json").read_text())["files"]} for p in (pack, normal)]
    assert set(ours) - set(plain) == set(cup.BANKS) - set(plain) | {cup.LIST} and not set(plain) - set(ours)
    assert {p for p in plain if ours[p] != plain[p]} == set(cup.BANKS) & set(plain)
    assert (pack / "files" / cup.LIST).read_bytes() == cup.LIST_TEXT.encode("ascii")
    replaced = kept = 0
    for path in cup.BANKS:
        before = ((normal / "files") if path in plain else game).joinpath(*path.split("/")).read_bytes()
        after = (pack / "files").joinpath(*path.split("/")).read_bytes()
        if path in cup.BANDS or path == cup.OSD2:
            assert len(before) == len(after) and not re.search(rb"(?i:world series|division series|wild card series|[an]l[cd]s\b)|POSTSEASON|WILD CARD", after)
            starts = lambda d: [m.end() for m in re.finditer(rb"\0(?=[ -~])", d)]
            assert starts(before) == starts(after)  # every text still starts where its pointer says
            continue
        if path in cup.TEXTS:
            assert len(before) == len(after) and before != after
            continue
        if path == cup.SHAPE:
            assert after == cup.edit_shape(before, art["cup.shape"])
            continue
        if path.endswith("_SMALL"):
            index = {e[0]: name for name, e in cup.directory(game.joinpath(*path[:-6].split("/")).read_bytes()).items()}
            wanted = cup.slots(path[:-6], game.joinpath(*path[:-6].split("/")).read_bytes(), True)
            old, new = [[d[i:i + 1024] for i in range(0, len(d), 1024)] for d in (before, after)]
        else:
            assert cup.directory(before) == cup.directory(after)
            index = {e[0]: name for name, e in cup.directory(before).items()}
            wanted = cup.slots(path, before, False)
            old, new = blocks(before), blocks(after)
        assert len(old) == len(new) == len(index)
        for i, name in index.items():
            if name in wanted:
                payload = art[wanted[name]]
                assert new[i] in (payload, hashlib.sha256(texbank.compress(payload)).digest()), (path, name)
                replaced += 1
            else:
                assert new[i] == old[i], (path, name)
                kept += 1
    print(f"real files: {replaced} pictures are ours, {kept} neighbours unchanged PASS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path)
    parser.add_argument("--pack", type=Path)
    parser.add_argument("--normal", type=Path)
    args = parser.parse_args()
    synthetic()
    if args.game:
        real(args.game, args.pack, args.normal)
