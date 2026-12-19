"""Set SHOW24_BASE to the local 1.00 game directory for the disc-backed proofs."""
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

from edition_paths import RUNTIME
import texart
import texbank

sys.path.insert(0, str(RUNTIME / "uniforms"))
import build_cuba as kit

GAME = Path(os.environ.get("SHOW24_BASE", "CUSA43942")).resolve()


class SurfaceTests(unittest.TestCase):
    def test_tails(self):
        for fmt in (texbank.BC1, texbank.BC3, texbank.BC7):
            for w, h in ((1, 1), (2, 1), (16, 1), (32, 8), (64, 4), (128, 64)):
                size = texart.linear_size(w, h, fmt)
                raw = bytes(i % 251 for i in range(size))
                tiled = texart.tile(raw, w, h, fmt)
                self.assertEqual(len(tiled), ((w+31)//32) * ((h+31)//32)
                                 * (512 if fmt == texbank.BC1 else 1024))
                self.assertEqual(texart.detile(tiled, w, h, fmt), raw)
                with self.assertRaises(ValueError):
                    texart.detile(tiled[:-1], w, h, fmt)

    def test_bundle(self):
        manifest = json.loads((kit.HERE / "uniforms.json").read_bytes())
        self.assertEqual(set(manifest), set(kit.BANKS))
        hashes = set()
        for entries in manifest.values():
            hashes.update(entries.values())
        self.assertEqual(hashes, {p.stem for p in (kit.HERE / "art").glob("*.z")})
        self.assertEqual(sum(map(len, manifest.values())), 56)


@unittest.skipUnless((GAME / kit.BANKS[0]).is_file(), "requires local 1.00 files")
class UniformTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = kit.sources(GAME)

    def test_all_stock_surfaces(self):
        count = total = 0
        for file in kit.BANKS:
            data = self.stock[file]
            entries = texbank.parse(data)
            self.assertEqual(texbank.rewrite(data, {}), data)
            unchanged = {}
            for name, entry in entries.items():
                raw = entry.pixels()
                count += 1
                total += len(entry.levels)
                if name == "colorpalette":
                    with self.assertRaises(ValueError):
                        texbank.rewrite(data, {name: raw})
                    continue
                chain = bytearray()
                for level in entry.levels:
                    # Include unused blocks in each physical tile for this proof.
                    part = raw[level.offset:level.offset+level.size]
                    params = level.padded_width, level.padded_height, entry.format_id
                    chain.extend(texart.tile(texart.detile(part, *params), *params))
                self.assertEqual(bytes(chain), raw)
                unchanged[name] = raw
            self.assertEqual(texbank.rewrite(data, unchanged), data)
        self.assertEqual((count, total), (58, 540))

    def test_reject_bad_metadata(self):
        data = self.stock[kit.BANKS[0]]
        surf = 48 + 208 * 14
        for pos in (12, 24, 48+0x6b, 48+0xc6, surf+32, surf+36, surf+40,
                    surf+48, surf+52, surf+10*32+16):
            damaged = bytearray(data)
            damaged[pos] ^= 1
            with self.assertRaises(ValueError, msg=hex(pos)):
                texbank.parse(damaged)
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "game"
            for file, raw in self.stock.items():
                path = dest / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
            (dest / kit.RULES).write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "original 1.00"):
                kit.build(dest, Path(tmp) / "out")
            self.assertFalse((Path(tmp) / "out").exists())

    def test_catalogue(self):
        result = kit.selection(self.stock)
        before = json.loads(self.stock[kit.CATALOG])
        after = json.loads(result[kit.CATALOG])
        self.assertEqual(after["count"], 816)
        selectable = {}
        for a, b in zip(before["uniforms"], after["uniforms"], strict=True):
            if a["gameid"] != 0:
                self.assertEqual(a, b)
                continue
            expected = dict(a, hideInFE=int(a["id"] not in (1, 6)))
            if a["id"] in (1, 6):
                expected.update(dpy_name=kit.DEFAULTS[a["id"]], teamname="Cuba", collarDecal=0,
                                slvDecals=0, helmetDecal3D=0)
            self.assertEqual(b, expected)
            if not b["hideInFE"]:
                selectable[b["id"]] = b["dpy_name"]
        self.assertEqual(selectable, {1: "Cuba Home", 6: "Cuba Away"})
        rules = json.loads(self.stock[kit.RULES])
        rules["uni_rules"] = [r for r in rules["uni_rules"] if r["teamid"] != 0]
        rules["count"] = 93
        self.assertEqual(json.loads(result[kit.RULES]), rules)

    def test_two_detached_builds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(kit.HERE, root / "uniforms", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copyfile(RUNTIME / "texbank.py", root / "texbank.py")
            script = root / "uniforms/build_cuba.py"
            for target in ("one", "two"):
                run = subprocess.run([sys.executable, "-I", "-S", "-B", str(script),
                                      "--game", str(GAME), "--out", target],
                                     cwd=tmp, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
            manifest = json.loads((kit.HERE / "uniforms.json").read_bytes())
            for file in self.stock:
                data = (root / "one" / file).read_bytes()
                self.assertEqual(data, (root / "two" / file).read_bytes())
                if file not in manifest:
                    self.assertEqual(data, kit.selection(self.stock)[file])
                    continue
                old = texbank.parse(self.stock[file])
                new = texbank.parse(data)
                self.assertEqual(list(new), list(old))
                base = len(data) - struct.unpack_from("<I", data, 12)[0]
                start = 48 + 208 * len(old)
                self.assertEqual(data[start:base], self.stock[file][start:base])
                for name, entry in new.items():
                    pos = entry.descriptor
                    for a, b in ((0, 0x50), (0x54, 0xa8), (0xac, 0xb0), (0xb4, 208)):
                        self.assertEqual(data[pos+a:pos+b], self.stock[file][pos+a:pos+b])
                    self.assertEqual(entry.levels, old[name].levels)
                    if name not in manifest[file]:
                        self.assertEqual(new[name], old[name])
                    else:
                        self.assertEqual(kit.digest(entry.pixels()), manifest[file][name])
                        self.assertNotEqual(entry.block, old[name].block)
            self.assertEqual(kit.sources(GAME), self.stock)


if __name__ == "__main__":
    unittest.main()
