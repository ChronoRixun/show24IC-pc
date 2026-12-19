"""Offline uniform gates. Set SHOW24_BASE for retail round trips."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from edition_paths import RUNTIME
import texbank

sys.path.insert(0, str(RUNTIME / "uniforms"))
import build_teams as kits

GAME = Path(os.environ.get("SHOW24_BASE", "CUSA43942")).resolve()
BUNDLE = kits.HERE / "teams"


class BundleTests(unittest.TestCase):
    def test_all_archives(self):
        manifest = json.loads((BUNDLE/"manifest.json").read_bytes())
        teams = manifest["teams"]
        self.assertEqual(set(teams), set(kits.CODES))
        defaults = set()
        for code, team in teams.items():
            self.assertEqual(set(team["ids"]), set(kits.SIDES))
            defaults.update(team["ids"].values())
            if code == "CUB":
                continue
            self.assertRegex(team["commit"], "^[0-9a-f]{40}$")
            self.assertEqual(kits.digest((BUNDLE/(code+".zip")).read_bytes()), team["archive"])
        self.assertEqual(len(defaults), 32)
        self.assertEqual(sum(len(team["banks"]) for team in teams.values()), 112)

    def test_wrong_base(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for name in (kits.RULES, kits.CATALOG):
                path = folder/name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "original 1.00"):
                kits.build(folder,folder/"out")
            self.assertFalse((folder/"out").exists())

    def test_morton_palette(self):
        colors = [bytes([i, 50, 90]).hex() for i in range(32)]
        result = kits.tint(bytes(1024), colors)
        for i in range(32):
            offset = (i//8)*256 + sum(((i>>b)&1) << (2*b+2) for b in range(3))
            self.assertEqual(result[offset:offset+4], bytes([i,50,90,0]))


@unittest.skipUnless((GAME / kits.CATALOG).is_file(), "requires original game files")
class DiscTests(unittest.TestCase):
    def test_routing(self):
        teams = json.loads((BUNDLE/"manifest.json").read_bytes())["teams"]
        source = {name:(GAME/name).read_bytes() for name in (kits.CATALOG,kits.RULES)}
        result = kits.selection(source,teams)
        original = json.loads(source[kits.CATALOG])
        current = json.loads(result[kits.CATALOG])
        self.assertEqual([r["id"] for r in original["uniforms"]],
                         [r["id"] for r in current["uniforms"]])
        self.assertEqual(len(current["uniforms"]),816)
        for i,code in enumerate(kits.CODES):
            rows, pair = kits.rows_for(original,i)
            after = [r for r in current["uniforms"] if r["gameid"] == i]
            offered = [r for r in after if not r["hideInFE"]]
            self.assertEqual([r["id"] for r in offered],
                             [pair[side]["id"] for side in kits.SIDES])
            for r in after:
                side = "HOME" if r["home_away"] else "AWAY"
                self.assertEqual(r["assetname"], side.lower())
                self.assertEqual(r["dpy_name"], teams[code]["name"]+" "+side.title())
                for flag in ("slvDecals","collarDecal","helmetDecal3D","caponly"):
                    self.assertEqual(r[flag],0)
                for field in ("namePlacement","frontnumplace","backnumplace","helmetnumber"):
                    self.assertEqual(r[field],1)
                for bank in ("PANTS", "UNIFORM", "CAPHELMET"):
                    self.assertIn(kits.directory(r)+"/"+bank+".TEX", teams[code]["banks"])
        for a,b in zip(original["uniforms"],current["uniforms"],strict=True):
            if a["gameid"] not in range(16):
                self.assertEqual(a,b)
        retained = json.loads(result[kits.RULES])
        self.assertEqual(retained["count"],42)
        self.assertEqual(retained["uni_rules"],[r for r in json.loads(source[kits.RULES])["uni_rules"]
                                                if r["teamid"] not in range(16)])

    def test_all_kits_twice(self):
        manifest = json.loads((BUNDLE/"manifest.json").read_bytes())
        count = levels = 0
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for target in ("a","b"):
                subprocess.run([sys.executable,"-I","-S","-B",str(kits.HERE/"build_teams.py"),
                                "--game",str(GAME),"--out",str(root/target)],cwd=root,check=True)
            self.assertEqual(len(list((root/"a").rglob("*.TEX"))),112)
            for path in (root/"a").rglob("*"):
                if path.is_file():
                    self.assertEqual(path.read_bytes(),(root/"b"/path.relative_to(root/"a")).read_bytes())
            for code,team in manifest["teams"].items():
                for path,spec in team["banks"].items():
                    original = (GAME/path).read_bytes()
                    built = (root/"a"/path).read_bytes()
                    self.assertEqual(kits.digest(original),spec["sha256"])
                    old, new = texbank.parse(original), texbank.parse(built)
                    self.assertEqual(list(old),list(new))
                    base = len(built) - struct.unpack_from("<I",built,12)[0]
                    self.assertEqual(original[:12],built[:12])
                    self.assertEqual(original[16:48],built[16:48])
                    start = 48 + len(old)*208
                    self.assertEqual(original[start:base],built[start:base])
                    for name,entry in new.items():
                        count += 1
                        levels += len(entry.levels)
                        pos = entry.descriptor
                        for i,j in ((0,0x50),(0x54,0xa8),(0xac,0xb0),(0xb4,208)):
                            self.assertEqual(original[pos+i:pos+j],built[pos+i:pos+j])
                        self.assertEqual(entry.levels,old[name].levels)
                        self.assertEqual(entry.size,old[name].size)
                        if name in spec["art"]:
                            self.assertEqual(kits.digest(entry.pixels()),spec["art"][name])
                        elif name == "colorpalette" and "palette" in spec:
                            self.assertEqual(entry.pixels(),kits.tint(old[name].pixels(),spec["palette"]))
                        else:
                            self.assertEqual(old[name],entry)
        self.assertEqual((count,levels),(960,8992))


if __name__=="__main__":
    unittest.main()
