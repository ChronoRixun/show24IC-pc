"""Run with python -B -m unittest discover -s tools/profile/edition-dev -p test_texbank.py."""
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from edition_paths import RUNTIME
import build_overlay as overlay
import texart
import texbank as bank

GAME = Path(os.environ.get("SHOW24_BASE", "CUSA43942"))
ART = RUNTIME / "art"


class TextureTests(unittest.TestCase):
    def test_block_round_trip(self):
        rng = random.Random(27)
        for n in (0, 1, 14, 15, 16, 270, 525, 4096, 32768):
            for raw in (bytes(n), bytes(rng.randrange(256) for _ in range(n)),
                        (b"abcd" * n)[:n]):
                self.assertEqual(bank.decompress(bank.compress(raw), n), raw)
        self.assertEqual(bank.decompress(b"\x14a\x01\x00\x50bcdef", 14), b"a"*9 + b"bcdef")

    def test_bad_block(self):
        for block in (b"", b"\xf0", b"\x10", b"\0\0\0", b"\x10a\x02\0", b"\x10a\x01\0"):
            with self.assertRaises(ValueError):
                bank.decompress(block, 2)

    def test_morton_indices(self):
        order = list(texart.tile_order(64, 64))
        self.assertEqual(order[:8], [0, 1, 16, 17, 2, 3, 18, 19])
        self.assertEqual(order[::64], [0, 8, 128, 136])
        self.assertEqual(sorted(order), list(range(256)))
        self.assertEqual(list(texart.tile_order(32, 16))[32:], [None] * 32)

    def test_manifest(self):
        manifest = json.loads((ART / "manifest.json").read_text())
        self.assertEqual(len(manifest), 152)
        self.assertEqual({name for name in manifest if name.startswith("menu_")},
                         {f"menu_shield_nyy_{w}.bc7" for w in (32, 256, 512)})
        for w in (32, 256, 512):
            key = f"shield_nyy_{w}.bc7"
            self.assertNotEqual(manifest[key], manifest["menu_" + key])
        for name, digest in manifest.items():
            data = (ART / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        with patch.object(overlay, "sha256", return_value="bad"):
            with self.assertRaisesRegex(overlay.Refused, "incorrect hash"):
                overlay.load_art()

    def test_flat_normal(self):
        for size in (32, 512, 1024):
            data = (ART / f"flat_{size}.bc1").read_bytes()
            # BC1 four-color palette, all selectors 3.
            self.assertEqual(data[:size*size//2], bytes.fromhex("3f8cff7bffffffff") * (size*size//16))
            if size == 32:
                self.assertEqual(data[512:], bytes(512))


@unittest.skipUnless((GAME / bank.LOGO).is_file(), "set SHOW24_BASE for 1.00 tests")
class DiscTests(unittest.TestCase):
    def test_noop_and_tiling(self):
        for path in (bank.LOGO, bank.SCORE):
            data = (GAME / path).read_bytes()
            self.assertEqual(bank.rewrite(data, {}), data)
            original = {}
            for name, entry in bank.parse(data).items():
                pixels = entry.pixels()
                linear = texart.detile(pixels, entry.width, entry.height)
                original[name] = texart.tile(linear, entry.width, entry.height)
                self.assertEqual(original[name], pixels)
            self.assertEqual(bank.rewrite(data, original), data)
        data = (GAME / bank.SMALL).read_bytes()
        entries = bank.parse((GAME / bank.LOGO).read_bytes())
        self.assertEqual(bank.rewrite_small(data, entries, {}), data)
        for i in range(0, len(data), bank.RECORD):
            record = data[i:i + bank.RECORD]
            # Include all physical rows in the proof, even the hidden half.
            linear = texart.detile(record, 32, 32)
            self.assertEqual(texart.tile(linear, 32, 32), record)

    def test_rejections(self):
        data = (GAME / bank.LOGO).read_bytes()
        for at in (0, 12, 48 + 0x50, 48 + 0xa8, 48 + 0xbc, 48 + 0xc6, 0x7a18):
            broken = bytearray(data)
            broken[at] ^= 1
            with self.assertRaises(ValueError):
                bank.parse(broken)
        for replacements in ({"missing": bytes(32768)}, {"logo1_bal": b"abc"}):
            with self.assertRaises(ValueError):
                bank.rewrite(data, replacements)

    def test_two_packs_with_isolated_runtime_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            overlay.build(GAME, a, tournament=False)  # what the tournament adds is checked in test_cup
            # The launcher's embedded interpreter omits the script directory
            # from sys.path. Run the detached payload from an unrelated cwd.
            copy = shutil.copytree(RUNTIME, Path(tmp) / "runtime",
                                   ignore=shutil.ignore_patterns("__pycache__"))
            self.assertTrue((copy / "originals-v1.json").is_file())
            self.assertEqual({p.name for p in copy.iterdir()} - {"originals-v1.json", "pack-size-v1.json"}, {
                "build_overlay.py", "players.py", "ovr.py", "rosterpack.py", "texbank.py",
                "originals.py", "cup.py", "cup", "menu_originals.inc", "recipe.json", "rosters-r2.json", "coaches-r1.json", "tones-r1.json", "birthplaces.json", ".gitattributes", "art", "uniforms"})
            cwd = Path(tmp) / "launcher"
            cwd.mkdir()
            result = subprocess.run([sys.executable, "-I", "-B", str(copy / "build_overlay.py"),
                                     "--game", str(GAME.resolve()), "--out", str(b), "--without-tournament"],
                                    cwd=cwd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((result.stdout, result.stderr), ("", ""))
            self.assertEqual((a / "pack.json").read_bytes(), (b / "pack.json").read_bytes())
            pack = json.loads((a / "pack.json").read_bytes())
            # The size file and the list of files belong to the whole pack, with the tournament.
            whole = Path(tmp) / "whole"
            overlay.build(GAME, whole)
            full = json.loads((whole / "pack.json").read_bytes())
            size = json.loads((copy / "pack-size-v1.json").read_bytes())
            built = sum(file["size"] for file in full["files"]) + (whole / "pack.json").stat().st_size
            self.assertEqual(set(size), {"schema", "bytes"})
            self.assertEqual(size["schema"], 1)
            self.assertIn(size["bytes"] - built, range(65536))
            self.assertEqual(full["revision"], pack["revision"])
            plain, more = {f["path"] for f in pack["files"]}, {f["path"] for f in full["files"]}
            self.assertLessEqual(plain, more)
            self.assertEqual(len(more - plain), 19)
            self.assertIn("FRONTEND/EDITION/TOURNAMENT.TXT", more - plain)
            self.assertEqual(set(pack), {"edition", "revision", "base", "files"})
            self.assertEqual(pack["revision"], "r10")
            self.assertEqual(pack["edition"], "intl-classic")
            paths = sorted(json.loads((ART.parent / "recipe.json").read_bytes())["base"])
            self.assertEqual(len(paths), 40)
            broadcast = {"GAME", "THEME1", "THEME2", "PRES/PRESOSDS1", "PRES/PRESOSDS2"}
            self.assertEqual({p for p in paths if p.startswith("PS4/UI/GAME/")},
                             {f"PS4/UI/GAME/{name}.TEX{suffix}" for name in broadcast
                              for suffix in ("", "_SMALL")})
            teams = json.loads((RUNTIME / "uniforms/teams/manifest.json").read_bytes())
            uniform_paths = set(teams["base"])
            for team in teams["teams"].values():
                uniform_paths.update(team["banks"])
            self.assertEqual(len(uniform_paths), 114)
            combined = sorted(set(paths) | uniform_paths)
            self.assertEqual(len(combined), 154)
            for key in ("files", "base"):
                self.assertEqual([x["path"] for x in pack[key]], combined)
            for item in pack["base"]:
                self.assertEqual(item["sha256"], overlay.sha256((GAME / item["path"]).read_bytes()))
            counts = {"main": 0, "small": 0}
            art = overlay.load_art()
            for item in pack["files"]:
                path = item["path"]
                data = (a / "files" / path).read_bytes()
                self.assertEqual(data, (b / "files" / path).read_bytes())
                self.assertEqual(len(data), item["size"])
                self.assertEqual(overlay.sha256(data), item["sha256"])
                if path in uniform_paths:
                    continue  # Surface-level checks are in test_teams.
                if path == overlay.ROSTERS:
                    self.assertIn(b"Cuba\0", data)
                    self.assertIn(b"Japan\0", data)
                    continue
                if not path.endswith((".TEX", ".TEX_SMALL")):
                    continue

                small = path.endswith("_SMALL")
                parent = path[:-6] if small else path
                original = (GAME / path).read_bytes()
                old = bank.parse((GAME / parent).read_bytes())
                targets = bank.slots(old, small, path=parent)
                for name, (key, art_spec) in targets.items():
                    separate = ("/ART/TEXTURES/" in path and art_spec.club == "nyy"
                                and name.startswith(("logo2_", "logo3_", "logo5_")))
                    self.assertEqual(key.startswith("menu_"), separate)
                counts["small" if small else "main"] += len(targets)
                if "/ART/TEXTURES/" in path:
                    num = parent[-5]
                    suffix = "_n" if "NORMAL" in parent else ""
                    expected = {f"logo{num}_{club}{cc}{suffix}" for club in bank.CLUBS
                                for cc in ("", "_cc")}
                    self.assertEqual(set(targets), expected)
                if small:
                    expected = bytearray(original)
                    for name, (key, _) in targets.items():
                        start = old[name].index * bank.RECORD
                        expected[start:start + bank.RECORD] = art[key]
                    self.assertEqual(data, bytes(expected))
                    continue

                self.assertEqual(bank.rewrite(original, {}), original)
                new = bank.parse(data)
                self.assertEqual(list(old), list(new))
                if path.endswith("/CHW.TEX"):
                    self.assertEqual(len(new), 21)
                    self.assertEqual(set(targets), {"logo2_cws", "logo5_cws"})
                if path.endswith("/GAME.TEX"):
                    self.assertEqual(len(new), 1037)
                    self.assertEqual(len(targets), 120)
                    self.assertEqual(targets["network_icon_bal"][0], "shield_bal_128.bc7")
                    self.assertEqual(targets["regional_logo_bos"][0], "shield_bos_256.bc7")
                    self.assertEqual(targets["stroke_logo_bos"][0], "shield_bos_256.bc7")
                    with self.assertRaisesRegex(ValueError, "copy-only"):
                        bank.rewrite(original, {"scorebugbar_timeoutpip": bytes(2048)})
                surfaces = 48 + 208 * len(old)
                end = surfaces + 32 * len(old)
                self.assertEqual(data[surfaces:end], original[surfaces:end])
                for name, entry in old.items():
                    pos = entry.descriptor
                    # Only compressed length (two copies) and relative offset may move.
                    for start, stop in ((0, 0x50), (0x54, 0xa8), (0xac, 0xb0), (0xb4, 208)):
                        self.assertEqual(data[pos+start:pos+stop], original[pos+start:pos+stop])
                    if name in targets:
                        key, _ = targets[name]
                        self.assertEqual(new[name].pixels(), art[key])
                    else:
                        self.assertEqual(new[name].block, entry.block)
            self.assertEqual(counts, {"main": 613, "small": 576})


if __name__ == "__main__":
    unittest.main()
