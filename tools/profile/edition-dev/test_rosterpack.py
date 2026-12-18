"""Run with SHOW24_BASE pointing at a local Show 24 1.00 game directory."""
import os
from pathlib import Path
import struct
import unittest
from unittest.mock import patch

import edition_paths  # Make the sibling runtime modules importable.
import rosterpack as rp


BASE = Path(os.environ.get("SHOW24_BASE", "CUSA43942"))
STATS = BASE / "FRONTEND/STATS"
PITCHES = [dict(code=i, control=30+i, velocity_rating=60+i, movement=80+i)
           for i in (2, 5, 9)]


@unittest.skipUnless(STATS.is_dir(), "set SHOW24_BASE for disc tests")
class RosterTests(unittest.TestCase):
    def test_round_trip_and_pack(self):
        for suffix in ("", "_LIVE", "_INJ", "_MTO"):
            p, t, b = f"PLAYERS{suffix}.BIN", f"ROSTERS{suffix}.BIN", f"ROSTER{suffix}.DAT"
            loose = rp.Roster.load(STATS, p)
            bundle = rp.Roster.load(STATS, b)
            for roster in (loose, bundle):
                with self.subTest(source=roster.filename):
                    self.assertEqual(roster.encode(), (STATS / roster.filename).read_bytes())
                    rows = [row for i in range(16) for row in roster.slots(i).values()]
                    self.assertEqual(len(set(rows)), 416)
                    self.assertEqual(len({roster.player(r)["player_id"] for r in rows}), 416)
                    with self.assertRaisesRegex(ValueError, "batting order"):
                        roster.validate()
                    for row in rows:
                        roster.edit(row, first="Test", last=f"Player{row}", generic_face=True)
                    outputs = roster.outputs()
                    self.assertEqual(outputs, roster.outputs())
                    for row in rows:
                        self.assertTrue(roster.player(row)["generic_face"])
            # Expected images from independent disc offsets. Compare the entire
            # files, including all untouched rows, ID bytes, tables and padding.
            players = bytearray((STATS / p).read_bytes())
            for row in rows:
                at = 0x1168 + 299*row
                players[at+36:at+52] = b"Test".ljust(16, b"\0")
                players[at+52:at+68] = f"Player{row}".encode().ljust(16, b"\0")
                players[at+239] |= 4
            teams = bytearray((STATS / t).read_bytes())
            for variant in (1, 3, 4):
                teams[0xe88b + 408 + 19*variant + 10 + 6] = 5
            self.assertEqual(loose.outputs(), {p: players, t: teams})
            image = bytearray((STATS / b).read_bytes())
            image[12:0x271b2a] = players
            image[0x271b2a:0x290bd5] = teams
            self.assertEqual(bundle.encode(), image)

    def test_each_field_and_only_those_bits(self):
        r = rp.Roster.load(STATS, "ROSTER.DAT")
        expected = bytearray(r.encode())
        row = r.slots(0)[5]
        player_id = r.player(row)["player_id"]
        edits = dict(first="A"*15, last="Synthetic", age=34, jersey=99, throws="L",
                     bats="S", role="RP", secondary=["C", "SS", "RP"], generic_face=True,
                     attributes=dict(zip(rp.ATTRIBUTES, range(40, 60))),
                     pitching=dict(zip(rp.PITCHING, range(70, 76))), pitches=PITCHES)
        r.edit(row, **edits)
        actual = r.player(row)
        for field, value in edits.items():
            self.assertEqual(actual[field], value, field)
        self.assertEqual(actual["player_id"], player_id)
        self.assertEqual(actual["original_jersey"], 99)
        off = 12 + 0x1168 + 299*row
        expected[off+36:off+68] = b"A"*15 + b"\0" + b"Synthetic".ljust(16, b"\0")
        expected[off+239] |= 4
        expected[off+2] = 34
        expected[off+3] |= 1
        expected[off+16] = 99 | 128
        expected[off+17] = (expected[off+17] & 192) | (99 >> 1)
        expected[off+18] = (expected[off+18] & 31) | 32
        expected[off+19] = (expected[off+19] & 224) | 2
        expected[off+23] = (expected[off+23] & 248) | 2
        expected[off+30] = (expected[off+30] & 31) | 32
        expected[off+31] = (expected[off+31] & 63) | 64
        att = 12 + 0x1fab9f + 37*row
        expected[att+3:att+23] = bytes(range(40, 60))
        pit = 12 + 0x218db6 + 31*row
        expected[pit:pit+30] = bytes([2, 5, 9, 255, 255, 255, *range(70, 76),
                                     32, 35, 39, 0, 0, 0, 62, 65, 69, 0, 0, 0,
                                     82, 85, 89, 0, 0, 0])
        hitter = r.slots(0)[30]
        r.edit(hitter, position="SS")
        self.assertEqual(r.player(hitter)["position"], "SS")
        word = 12 + 0x1168 + hitter*299 + 28
        packed, = struct.unpack_from("<I", expected, word)
        struct.pack_into("<I", expected, word, (packed & ~(63 << 15)) | (5 << 15))
        self.assertEqual(r.encode(), expected)
        r.outputs()  # retained 3B secondary eligibility

    def test_encoding(self):
        r = rp.Roster.load(STATS, "PLAYERS.BIN")
        row = r.slots(0)[30]
        r.edit(row, first="Yo\u00e1n", latin1=True)
        self.assertEqual(r.player(row)["first"], "Yo\u00e1n")
        start = 0x1168 + 299*row + 36
        self.assertEqual(r.encode()[start:start+16], b"Yo\xe1n".ljust(16, b"\0"))

    def test_partial_update_preserves_live_ratings_and_can_clear_flags(self):
        r = rp.Roster.load(STATS, "PLAYERS_LIVE.BIN")
        row = next(row for i in range(16) for row in r.slots(i).values()
                   if max(r.player(row)["attributes"].values()) > 99)
        original = r.player(row)["attributes"]
        r.edit(row, attributes={"overall": 82}, secondary=list(rp.SECONDARY),
               generic_face=True)
        self.assertEqual(r.player(row)["attributes"], {**original, "overall": 82})
        self.assertEqual(r.player(row)["secondary"], list(rp.SECONDARY))
        r.edit(row, secondary=[], generic_face=False)
        self.assertFalse(r.player(row)["generic_face"])
        self.assertEqual(r.player(row)["secondary"], [])

    def test_refuse_bad_inputs_atomically(self):
        with patch.object(Path, "read_bytes", return_value=b"wrong version"):
            with self.assertRaisesRegex(ValueError, "1.00"):
                rp.Roster.load(STATS, "ROSTER.DAT")
        r = rp.Roster.load(STATS, "PLAYERS.BIN")
        before = r.encode()
        for row in (-1, 3334, True, 3335):
            with self.assertRaises(ValueError):
                r.edit(row, first="Test")
        for bad in (dict(first="A"*16), dict(first="Yo\u00e1n"), dict(first=""),
                    dict(first="a\0b"), dict(age=128), dict(jersey=100), dict(jersey=True),
                    dict(team=2), dict(player_id=5), dict(role="DH"), dict(throws="S"),
                    dict(position="RP"), dict(secondary=["DH"]), dict(generic_face=1),
                    dict(attributes={"overall": -1}), dict(pitching={"speed": 60}),
                    dict(pitches=PITCHES[:2]), dict(pitches=PITCHES*2),
                    dict(pitches=PITCHES + [PITCHES[0]]),
                    dict(pitches=PITCHES + [dict(PITCHES[0], code=19)])):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                r.edit(r.slots(0)[0], last="Changed", **bad)
            self.assertEqual(r.encode(), before)

    def test_illegal_clubs(self):
        for slot, changes in [(0, dict(role="RP")), (5, dict(role="SP")),
                              (30, dict(position="LF", secondary=[]))]:
            r = rp.Roster.load(STATS, "PLAYERS.BIN")
            r.edit(r.slots(0)[slot], **changes)
            with self.assertRaises(ValueError):
                r.outputs()
        for at, size in [(0xe88b+4, 4), (0xe88b+408+1, 1), (0xe88b+408+10, 1)]:
            r = rp.Roster.load(STATS, "PLAYERS.BIN")
            r._teams[at:at+size] = bytes(size)
            with self.assertRaises(ValueError):
                r.outputs()
        r = rp.Roster.load(STATS, "PLAYERS.BIN")
        struct.pack_into("<I", r._teams, 0xe88b + 503 + 4, r.slots(0)[0] + 1)
        with self.assertRaisesRegex(ValueError, "repeated"):
            r.outputs()
        r = rp.Roster.load(STATS, "PLAYERS.BIN")
        struct.pack_into("<I", r._teams, 0xe88b + 16*503 + 4, r.slots(0)[0] + 1)
        with self.assertRaisesRegex(ValueError, "shares"):
            r.outputs()


if __name__ == "__main__":
    unittest.main()
