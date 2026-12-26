"""Disc-backed checks for all authored rows and bundles."""
import json
import os
from pathlib import Path
import re
import struct
import unittest

import edition_paths  # Make the sibling runtime modules importable.
import build_overlay as overlay
import ovr
import players
import rosterpack as rp
import sync_birthplaces


GAME = Path(os.environ.get("SHOW24_BASE", "CUSA43942"))
RECIPE = json.loads(Path(overlay.HERE, "recipe.json").read_bytes())
TEAMS = overlay.load_players(RECIPE)
COACHES = overlay.load_coaches(RECIPE)
WIKI = Path(os.environ.get("ROSTER_SOURCE",
            "rosters.wikitext"))


class PlayerTests(unittest.TestCase):
    @unittest.skipUnless(WIKI.is_file() and (GAME / "eboot.bin").is_file()
                         and (sync_birthplaces.SOURCE / "birthplace.json").is_file(),
                         "requires local research snapshots")
    def test_generated_places(self):
        expected = sync_birthplaces.generate(GAME, WIKI)
        self.assertEqual(expected, {t["code"]: [p["birthplace"] for p in t["players"]]
                                    for t in TEAMS})
        # US-born players map to the 50 states + DC; one Israel player was born in the Dominican Republic.
        self.assertTrue(all(x in range(51) for x in expected["USA"]))
        self.assertTrue(all(x in range(51) or x == 71 for x in expected["ISR"]))
        self.assertFalse(any(54 in codes for codes in expected.values()))
        self.assertEqual(expected["JPN"][15:17], [84, 2])  # Yoshida, Nootbaar

    def test_bundled_roster(self):
        here = Path(overlay.HERE)
        source = here.parents[2] / "data/rosters/rosters-r2.json"
        self.assertEqual((here / source.name).read_bytes(), source.read_bytes())

    def test_calibrated_ratings(self):
        count = 0
        for team in TEAMS:
            for p in team["players"]:
                result = players.ratings(p)
                pos = players.profile_position(p)
                model = p["role"] if pos == "P" else pos
                score = ovr.estimate(model, result)
                self.assertLessEqual(abs(score-p["ovr"]), 0.5, (p["last"], model))
                # The estimate must not read back the target as a predictor.
                result["attributes"]["overall"] = 0
                self.assertEqual(ovr.estimate(model, result), score)
                for group in (result["attributes"], result["pitching"], *result["pitches"]):
                    self.assertTrue(all(type(v) is int and 0 <= v <= 99 for v in group.values()))
                count += 1
        self.assertEqual(count, 416)

    def test_assignment(self):
        # The best catcher is also the only 1B. Greedy assignment would fail.
        hitters = [dict(pos=p, secondary=[], ovr=60) for p in rp.POSITIONS[1:]]
        hitters[0].update(secondary=["1B"], ovr=90)
        hitters[1].update(pos="C", ovr=80)
        hitters.append(dict(pos="DH", secondary=[], ovr=85))
        field, order = players.lineup(hitters, True)
        self.assertEqual(field[1:3], [31, 30])
        self.assertEqual(field[9], 39)
        self.assertEqual(order[:3], [2, 9, 1])
        hitters[0]["secondary"] = []
        with self.assertRaises(ValueError):
            players.lineup(hitters, False)

    def test_rating_roles(self):
        for team in TEAMS:
            for p in team["players"]:
                result = players.ratings(p)
                self.assertEqual(result, players.ratings(p))
                self.assertEqual(result["attributes"]["overall"], p["ovr"])
                if p["pos"] == "P":
                    self.assertEqual(result["pitching"]["stamina"] > 60, p["role"] == "SP")
                    self.assertEqual(tuple(q["code"] for q in result["pitches"]),
                                     players.ARSENALS[p["role"], p["throws"]])

    @unittest.skipUnless((GAME / overlay.ROSTERS).exists(), "set SHOW24_BASE for disc tests")
    def test_tones(self):
        """The game's own tone for players it knows, its default for the rest, the same in every file. Nothing else."""
        source = lambda key: (GAME / "FRONTEND/STATS" / key).read_bytes()
        stock = rp.Roster.from_source("PLAYERS.BIN", source)
        everybody = stock.everybody()
        tones = players.known_tones(everybody, TEAMS)
        self.assertEqual(len(tones), 416)
        known = {key for key, tone in tones.items() if tone != rp.DEFAULT_TONE}
        self.assertEqual(len(known), 154)
        by_name = {}
        for first, last, throws, position, age, tone in everybody:
            by_name.setdefault(players.plain(first + last), set()).add(tone)
        for team in TEAMS:
            for index, player in enumerate(team["players"]):
                if (team["id"], index) in known:
                    self.assertIn(tones[team["id"], index], by_name[players.plain(player["first"] + player["last"])])
        # Namesakes: age, hand and position tell them apart.
        tone = {(t["code"], p["first"] + " " + p["last"], p["age"]): tones[t["id"], i] for t in TEAMS for i, p in enumerate(t["players"])}
        for code, name, age, expected in (("VEN", "Luis García", 26, (138, 60)), ("DOM", "Luis García", 36, (74, 66)),
                                          ("DOM", "Julio Rodríguez", 22, (139, 57)), ("DOM", "Diego Castillo", 29, (88, 146)),
                                          ("USA", "Will Smith", 27, (106, 5)), ("PAN", "Luis Castillo", 33, rp.DEFAULT_TONE),
                                          ("KOR", "Cheol-won Jeong", 23, rp.DEFAULT_TONE)):
            self.assertEqual(tone[code, name, age], expected, name)
        listed = overlay.load_tones(RECIPE)
        more = players.known_tones(everybody, TEAMS, listed)
        self.assertEqual((len(listed), sum(more[k] != tones[k] for k in tones)), (15, 15))
        self.assertTrue(all(tones[k] == rp.DEFAULT_TONE for k in tones if more[k] != tones[k]))
        seen = set()
        for name in ("PLAYERS.BIN", "ROSTER.DAT", "ROSTER_LIVE.DAT", "ROSTER_INJ.DAT", "ROSTER_MTO.DAT"):
            roster = rp.Roster.from_source(name, source)
            players.populate(roster, TEAMS)
            before, look = bytes(roster._players), roster._look
            players.add_tones(roster, TEAMS, tones)
            rows = {row for team in range(16) for row in roster.slots(team).values()}
            changed = {i - look for i, (x, y) in enumerate(zip(before, roster._players)) if x != y}
            self.assertLessEqual({i // 236 for i in changed}, rows)
            self.assertLessEqual({i % 236 for i in changed}, {16, 17})
            seen.add(tuple(sorted((roster.player(row)["last"], roster.player(row)["jersey"], roster.skin(row)) for row in rows)))
        self.assertEqual(len(seen), 1)

    @unittest.skipUnless((GAME / overlay.ROSTERS).exists(), "set SHOW24_BASE for disc tests")
    def test_coaches(self):
        """Eighty real names with looks of invented coaches. Nothing else in the five files changes."""
        allowed = {*range(9, 43), 45, *range(46, 59), *range(111, 197), *range(217, 453)}
        chosen, tables = {}, set()
        for name in ("PLAYERS.BIN", "ROSTER.DAT", "ROSTER_LIVE.DAT", "ROSTER_INJ.DAT", "ROSTER_MTO.DAT"):
            roster = rp.Roster.from_source(name, lambda key: (GAME / "FRONTEND/STATS" / key).read_bytes())
            players.populate(roster, TEAMS)
            before, at = bytes(roster._players), roster._coach
            old = {roster.coach(row)["first"] + " " + roster.coach(row)["last"] for team in range(16) for row in roster.staff(team)}
            looks = {row: look for row, look in roster.coach_models()}
            ids = players.add_coaches(roster, TEAMS, COACHES, chosen)
            after = bytes(roster._players)
            rows = [row for team in range(16) for row in roster.staff(team)]
            changed = {i - at for i, (x, y) in enumerate(zip(before, after)) if x != y}
            self.assertEqual((len(set(rows)), len(ids)), (80, 80))
            self.assertLessEqual({i // 453 for i in changed}, set(rows))
            self.assertTrue(all(after[at + 453*row + 248:at + 453*row + 250] == after[at + 453*row + 250:at + 453*row + 252] for row in rows))
            self.assertLessEqual({i % 453 for i in changed}, allowed)
            for team in TEAMS:
                worn = {roster.player(row)["jersey"] for row in roster.slots(team["id"]).values()}
                staff = [roster.coach(row) for row in roster.staff(team["id"])]
                self.assertEqual([(c["first"], c["last"], c["number"]) for c in staff],
                                 [(p["first"], p["last"], p["number"]) for p in COACHES[team["code"]]])
                self.assertEqual(len({c["number"] for c in staff} | worn), len(worn) + 5)
                for c in staff:
                    self.assertTrue(c["invented"] and c["generic_face"] and c["hair"] in rp.HAIR_STYLES - {rp.TOO_SHORT} and not any(c["record"][1:]))
                    self.assertNotIn(c["first"] + " " + c["last"], old)
            tables.add(after[at:at + 453*575])
        self.assertEqual(len(tables), 1)
        self.assertEqual(len({model for model, _ in chosen.values()}), 80)
        self.assertTrue(all(looks[model] == look for model, look in chosen.values()))

    @unittest.skipUnless((GAME / overlay.ROSTERS).exists(), "set SHOW24_BASE for disc tests")
    def test_all_stars(self):
        """None of ours stands in the game's All-Star rosters. Every place keeps its position, nobody is there twice."""
        for name in ("PLAYERS.BIN", "ROSTER.DAT", "ROSTER_LIVE.DAT", "ROSTER_INJ.DAT", "ROSTER_MTO.DAT"):
            roster = rp.Roster.from_source(name, lambda key: (GAME / "FRONTEND/STATS" / key).read_bytes())
            before, at = bytes(roster._teams), [roster._helper + 503*team + 4 for team in (30, 31)]
            lists = lambda data: [struct.unpack_from("<95I", data, a) for a in at]
            place = lambda ref: rp._get(roster._players[roster._prof + 299*(ref-1):roster._prof + 299*ref], *rp.FIELDS["position"][:3])
            old, ours = lists(before), set(roster._owners)
            self.assertEqual(roster.leave_all_stars(), sum(ref - 1 in ours for l in old for ref in l if ref))
            new, everybody = lists(bytes(roster._teams)), []
            for was, now in zip(old, new):
                for a, b in zip(was, now):
                    self.assertEqual(bool(a), bool(b))
                    if a:
                        self.assertEqual(place(a), place(b))
                        self.assertNotIn(b - 1, ours)
                        self.assertTrue(b == a or a - 1 in ours)
                        everybody.append(b)
            self.assertEqual(len(everybody), len(set(everybody)))
            changed = {i for i, (x, y) in enumerate(zip(before, roster._teams)) if x != y}
            self.assertTrue(all(any(a <= i < a + 380 for a in at) for i in changed))
            self.assertEqual(roster.leave_all_stars(), 0)
            players.populate(roster, TEAMS)
            roster.outputs()

    @unittest.skipUnless((GAME / overlay.ROSTERS).exists(), "set SHOW24_BASE for disc tests")
    def test_hair(self):
        """Nobody stays bald because the scan is off. Only hair, beard and brows change, the same in every file."""
        allowed = {*range(12, 16), *range(29, 35), 36, 38}
        chosen, again, seen = {}, {}, {}
        stock = rp.Roster.from_source("PLAYERS.BIN", lambda key: (GAME / "FRONTEND/STATS" / key).read_bytes())
        tones = players.known_tones(stock.everybody(), TEAMS)
        for name in ("PLAYERS.BIN", "ROSTER.DAT", "ROSTER_LIVE.DAT", "ROSTER_INJ.DAT", "ROSTER_MTO.DAT"):
            roster = rp.Roster.from_source(name, lambda key: (GAME / "FRONTEND/STATS" / key).read_bytes())
            players.populate(roster, TEAMS)
            before, look = bytes(roster._players), roster._look
            ours = [row for team in range(16) for row in roster.slots(team).values()]
            self.assertEqual(len(ours), 416)
            players.add_hair(roster, TEAMS, chosen, tones)
            after = bytes(roster._players)
            changed = {i for i, (x, y) in enumerate(zip(before, after)) if x != y}
            self.assertEqual({(i - look) // 236 for i in changed} - set(ours), set())
            self.assertLessEqual({(i - look) % 236 for i in changed}, allowed)
            for row in ours:
                self.assertIn(after[look + 236*row + 38], rp.HAIR_STYLES)
                self.assertLess(after[look + 236*row + 34], rp.LIGHT_HAIR)
                self.assertNotEqual(after[look + 236*row + 38], rp.TOO_SHORT)
                self.assertTrue(any(after[look + 236*row + 29:look + 236*row + 31]))
                self.assertFalse(roster.scanned_look(row))
                self.assertEqual(after[look + 236*row + 31:look + 236*row + 33], after[look + 236*row + 33:look + 236*row + 35])
            for team in TEAMS:
                for row in roster.slots(team["id"]).values():
                    p = roster.player(row)
                    who = team["id"], p["first"], p["last"], p["jersey"]
                    at = look + 236*row
                    self.assertEqual(seen.setdefault(who, after[at+12:at+16] + after[at+29:at+35] + after[at+38:at+39]),
                                     after[at+12:at+16] + after[at+29:at+35] + after[at+38:at+39])
            if name == "PLAYERS.BIN":
                first = after
                second = rp.Roster.from_source(name, lambda key: (GAME / "FRONTEND/STATS" / key).read_bytes())
                players.populate(second, TEAMS)
                players.add_hair(second, TEAMS, again, tones)
                self.assertEqual(bytes(second._players), first)
        self.assertGreater(len({hair[4] for hair in chosen.values()}), 20)
        self.assertEqual((len(chosen), len(seen)), (416, 416))

    @unittest.skipUnless((GAME / overlay.ROSTERS).exists(), "set SHOW24_BASE for disc tests")
    def test_all_variants(self):
        sources = {k: (GAME / k).read_bytes() for k in RECIPE["base"] if ".TEX" not in k}
        outputs = players.build(sources, TEAMS, lambda data: overlay.edit_rosters(data, RECIPE["teams"]), COACHES)
        self.assertEqual(sources.keys(), outputs.keys())
        base = players.STATS
        self.assertEqual(outputs[base+"ROSTER.DAT"][12:], b"".join(
            outputs[base+k] for k in ("PLAYERS.BIN", "ROSTERS.BIN", "STATS.BIN")))
        all_ids = set()
        for path, bundle in outputs.items():
            if not path.endswith(".DAT"):
                continue
            self.assertEqual(len(bundle), len(sources[path]))
            self.assertEqual(bundle[:12], sources[path][:12])
            # Parse the emitted sections with the same layout checks as the writer.
            roster = rp.Roster()
            roster._players = bundle[12:0x271b2a]
            roster._teams = bundle[0x271b2a:0x290bd5]
            roster._index()
            roster.validate()
            stats = bundle[0x290bd5:]
            old = sources[path]
            ids = set()
            for team in TEAMS:
                slots = roster.slots(team["id"])
                self.assertEqual(len(slots), 26)
                for row, p in zip(slots.values(), team["players"]):
                    got = roster.player(row)
                    ids.add(got["player_id"])
                    for key in ("first", "last", "age", "bats", "throws"):
                        self.assertEqual(got[key], p[key])
                    pos = p["pos"] if p["pos"] != "DH" else (p["secondary"] or ["1B"])[0]
                    self.assertEqual(got["position"], pos)
                    self.assertCountEqual(got["secondary"], p["secondary"])
                    self.assertEqual(got["jersey"], int(p["no"]))
                    self.assertEqual(got["role"], p["role"] if p["pos"] == "P" else None)
                    model = got["role"] or got["position"]
                    self.assertLessEqual(abs(ovr.estimate(model, got) - p["ovr"]), 0.5)
                    self.assertTrue(got["generic_face"])
                    for key, value in players.ratings(p).items():
                        self.assertEqual(got[key], value)
                    prof = 12+0x1168+299*row
                    self.assertEqual(bundle[prof+32:prof+34], old[prof+32:prof+34])
                    self.assertEqual(bundle[prof+80:prof+84], bytes(4))
                    self.assertFalse(bundle[prof+8] & 128)
                    self.assertEqual((bundle[prof+5] >> 2, bundle[prof+11] >> 2), (0, 0))
                    self.assertEqual(bundle[prof+74:prof+76], bytes(2))
                    self.assertEqual(bundle[prof+34:prof+36], bytes(2))
                    self.assertEqual(bundle[prof+165:prof+219], bytes(16)+b"\xff"*38)
                    bio = int.from_bytes(bundle[prof+24:prof+28], "little")
                    self.assertEqual((bio >> 14) & 127, p["birthplace"])
                    self.assertEqual((bio >> 2) & 4095, 0)
                    self.assertEqual((int.from_bytes(bundle[prof+16:prof+20], "little") >> 14) & 127, 0)
                    for start, size in ((9224, 103), (352749, 102), (7989239, 86)):
                        offset = start + row*size
                        self.assertEqual(stats[offset:offset+size], bytes(size))
                    for year in range(28):
                        at = 692939+(28*row+year)*78
                        self.assertEqual(stats[at:at+54], bytes(20)+struct.pack("<HBB", 2024, 0, 31)+bytes(30))
                        self.assertEqual(stats[at+74:at+78], bytes(4))
            self.assertEqual(len(ids), 416)
            all_ids.update(ids)
            aliases = outputs[players.ASSETS].splitlines()
            jerseys = outputs[players.JERSEYS].splitlines()
            for pid in ids:
                self.assertIn(f"{pid},IC_{pid},-1".encode(), aliases)
                self.assertFalse(any(line.startswith(f"{pid},".encode()) for line in jerseys))
            for row in set(range(3335)) - roster._owners.keys():
                for start, size in ((12+0x1168, 299), (12+0x1fab9f, 37), (12+0x218db6, 31),
                                    (0x290bd5+9224, 103), (0x290bd5+352749, 102),
                                    (0x290bd5+692939, 28*78), (0x290bd5+7989239, 86)):
                    at = start + row*size
                    self.assertEqual(bundle[at:at+size], old[at:at+size])

        self.assertEqual(len(all_ids), 428)
        original = sources[players.PLAYER_AUDIO]
        expected = bytearray(original)
        hits = set()
        for i, (pid, _, _) in enumerate(struct.iter_unpack("<HBB", original)):
            if pid in all_ids:
                hits.add(pid)
                expected[4*i+2:4*i+4] = bytes(2)
        self.assertEqual(hits, all_ids)
        self.assertEqual(outputs[players.PLAYER_AUDIO], expected)

        # Check the original targets against the disc's own sample catalogue.
        key = (GAME / "PS4/AUDIO/PA.KEY").read_bytes()
        clips = {int(i): name for i, name in re.findall(
            rb'<SAMPLEFILE value="(\d+)"[^>]*>([^<]*)</SAMPLEFILE>', key)}
        self.assertTrue(clips[2].startswith(b"[TIMER DELAY]"))
        expected = bytearray(sources[players.PA])
        for start, count, offsets, prefix, total in (
                (0xe15c, 115, [8], b"Winning Pitcher", 19),
                (0x174ac, 115, [2], b"Losing Pitcher", 19),
                (0x270f0, 53, [2], b"Saving Pitcher", 4),
                (0x3eb88, 5248, [10, 16], b"Player Names", 427)):
            seen = 0
            for i in range(count):
                pos = start+38+4*i
                pid, delta = struct.unpack_from("<HH", expected, pos)
                if pid in all_ids:
                    seen += 1
                    for offset in offsets:
                        where = pos+delta*2+offset
                        sample, = struct.unpack_from("<H", expected, where)
                        self.assertTrue(clips[sample].startswith(prefix))
                        struct.pack_into("<H", expected, where, 2)
            self.assertEqual(seen, total)
        self.assertEqual(outputs[players.PA], expected)


if __name__ == "__main__":
    unittest.main()
