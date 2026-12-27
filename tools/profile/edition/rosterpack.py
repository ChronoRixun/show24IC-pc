"""Fixed-row Show 24 1.00 editor. All row and slot indices are zero-based.

    roster = Roster.load(stats_directory, "PLAYERS.BIN")
    row = roster.slots(0)[30]
    roster.edit(row, first="Test", last="Player", generic_face=True)
    outputs = roster.outputs()  # basename -> bytes, including corrected teams

Use outputs() for authored packs. Merge country labels into its ROSTERS*.BIN
afterwards. encode() alone is the lossless codec, including stock lineup errors.
Never reuse row indices between variants without checking slots and player_id.

Fresh offline Exhibition used PLAYERS.BIN and ROSTERS.BIN. The lineup rendered
single-byte á and é correctly. Other Latin-1 glyphs may depend on the font.
The six pitch lanes include an unused lane on these clubs. Author 3..5 unique
codes (0..18) with control, velocity_rating and movement. Use 0..99 for new
ratings. Existing higher Live ratings survive partial updates.
"""
import hashlib
from pathlib import Path
import struct


# Paired player, helper and bundle hashes. No game content is distributed.
SOURCES = {
    "PLAYERS.BIN": "830f0eadfb92365c05826548783e4b42d59b81941df49e37168b8e8349dd2034",
    "ROSTERS.BIN": "5d09cc919abecb2ccc3ded424e244d216af34553f0f85674c5e2f86649102747",
    "ROSTER.DAT": "5e71a46b72ec7a3e6e701118a40d7846323354d7ed591a93322a31a5b661f91b",
    "PLAYERS_LIVE.BIN": "fba16513146674e5b11b2a0fa8fa3ef2b25346dbd2eae7fa739aceb00fc2ff4f",
    "ROSTERS_LIVE.BIN": "896e59d6ae6b9b474dcac12abe61437c010d16e8ddfdb0c3c6a3a365f132f173",
    "ROSTER_LIVE.DAT": "53da34fa8d11533207cb9f3d4dcbff4f87e2321ab88e65f5dfd3c3739a70dda6",
    "PLAYERS_INJ.BIN": "ca6919c5e3ba5c75fed9e83e3d3b34185b99989055d63cd0ec4d5e82c28e2ce8",
    "ROSTERS_INJ.BIN": "3b3aa565caf3cfcb7f15be15c36687249b17ab495413919509bb6eca6c5abb52",
    "ROSTER_INJ.DAT": "1db19dd68ecf0d0d7e322d466d128a6d040ae0983a237fd72cdb8fb01ed167b3",
    "PLAYERS_MTO.BIN": "0bd21aaa22a67422adb0e7e3202aefc7054e1520ac9ba36e9a8d471022d61a69",
    "ROSTERS_MTO.BIN": "3b3aa565caf3cfcb7f15be15c36687249b17ab495413919509bb6eca6c5abb52",
    "ROSTER_MTO.DAT": "bef85cd131cfcc6e067cbf9777b21fac423fd938ad69b769a44026bb5c1101a1",
}
POSITIONS = "P C 1B 2B 3B SS LF CF RF DH".split()
ROLES = ["SP", "RP", "CP"]
SECONDARY = dict(zip(POSITIONS[1:9] + ROLES, [*range(21, 29), 56, 57, 58]))
ATTRIBUTES = ("overall contact_left contact_right power_left power_right batting_clutch "
              "bunting_ability drag_bunting_ability plate_vision plate_discipline potential "
              "durability speed stealing baserunning_aggression arm_strength arm_accuracy "
              "fielding_ability reaction_time blocking").split()
PITCHING = "stamina clutch hits_per_bf hr_per_bf k_per_bf bb_per_bf".split()
PITCH_FIELDS = {"code": 0, "control": 12, "velocity_rating": 18, "movement": 24}
# Profile byte, low bit, width, enum (if applicable).
FIELDS = {
    "team": (28, 0, 9, None),
    "position": (28, 15, 6, POSITIONS),
    "role": (28, 21, 3, ROLES),
    "throws": (28, 30, 2, ["R", "L"]),
    "age": (0, 16, 7, None),
    "bats": (0, 23, 2, ["R", "L", "S"]),
    "jersey": (16, 0, 7, None),
    "original_jersey": (16, 7, 7, None),
    "generic_face": (239, 2, 1, [False, True]),
}


# Everyday short and medium styles that at least ten of the game's own generic players wear, by number:
# Short Thin to Pompadour, Parted Side, Retro Flip, Long Curly, Flowing Curly, Jersey Shore, Swoopy Top, Hawk Fade
# to VIP, Fade Short Curls to Flared Hi Twists, Hi Straight Fade, Med Heavy Locks, Medium Dreads, Short Casual Wave,
# Short Parted Wave to Taper Fade, Short Mid Fade.
# Picked, but then passed over: TOO_SHORT looks bald under a cap when gray, on pale skin. LIGHT_HAIR and above is
# very fair, and by chance it would land on players everybody knows with dark hair.
TOO_SHORT, LIGHT_HAIR = 6, 151
# The skin tone the game gives players it knows nothing about. The other two are placeholders as well.
DEFAULT_TONE = 127, 40
NO_TONE = {DEFAULT_TONE, (142, 47), (0, 0)}
HAIR_STYLES = frozenset((*range(2, 13), 14, 19, 21, 22, 26, 27, *range(38, 43), 46, 47, 48, 51, 54, 55,
                         63, 65, 66, 68, 70, 74))


def _integer(key, value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{key} requires an integer in {low}..{high}")
    return value


def _get(raw, offset, bit, width):
    return (int.from_bytes(raw[offset:offset+8], "little") >> bit) & ((1 << width)-1)


def _set(raw, offset, bit, width, value):
    mask = ((1 << width)-1) << bit
    old = int.from_bytes(raw[offset:offset+8], "little")
    raw[offset:offset+8] = ((old & ~mask) | (value << bit)).to_bytes(8, "little")


def _name(value, latin1):
    # Stock accents use single bytes. Never truncate or silently strip accents.
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("expected a nonblank printable name")
    raw = value.encode("latin-1" if latin1 else "ascii")
    if len(raw) > 15:
        raise ValueError("name exceeds 15 bytes")
    return raw.ljust(16, b"\0")


def _ratings(raw, start, keys, values):
    if not isinstance(values, dict) or values.keys() - set(keys):
        raise ValueError(f"unknown rating, expected keys from {keys}")
    for key, value in values.items():
        raw[start + keys.index(key)] = _integer(key, value, 0, 99)


def _repertoire(raw, pitches):
    if not isinstance(pitches, (list, tuple)) or not 3 <= len(pitches) <= 5:
        raise ValueError("expected 3..5 pitches, as on stock active rosters")
    raw[:30] = b"\xff"*6 + raw[6:12] + bytes(18)
    for i, pitch in enumerate(pitches):
        if not isinstance(pitch, dict) or pitch.keys() != PITCH_FIELDS.keys():
            raise ValueError(f"pitch requires {list(PITCH_FIELDS)}")
        for key, offset in PITCH_FIELDS.items():
            raw[offset+i] = _integer(key, pitch[key], 0, 18 if key == "code" else 99)
    if len(set(raw[:len(pitches)])) != len(pitches):
        raise ValueError("duplicate pitch code")


def _table(data, offset, name, count):
    if struct.unpack_from("<16sI", data, offset) != (name.encode().ljust(16, b"\0"), count):
        raise ValueError(f"expected {count} {name} rows at {offset:#x}")
    return offset + 20


def _start(data):
    if data[:4] != b"LE77" or data[8:14] != b"[DESC]":
        raise ValueError("invalid LE77 descriptor")
    offset = 8 + struct.unpack_from("<I", data, 4)[0]
    if data[offset:offset+6] != b"[DATA]":
        raise ValueError("invalid LE77 data offset")
    return offset + 6


class Roster:
    @classmethod
    def load(cls, stats, filename):
        """Only original 1.00 inputs. Loose files require matching sister teams."""
        return cls.from_source(filename, lambda name: (Path(stats) / name).read_bytes())

    @classmethod
    def from_source(cls, filename, source):
        """Use the builder's input snapshot without reopening game files."""
        def read(name):
            data = source(name)
            if hashlib.sha256(data).hexdigest() != SOURCES[name]:
                raise ValueError(f"{name} is not the Show 24 1.00 original")
            return data

        if filename not in SOURCES or filename.startswith("ROSTERS"):
            raise ValueError("expected a supported player table or roster bundle")
        data = read(filename)
        obj = cls()
        obj.filename = filename
        obj.teamfile = None
        obj._tail = b""
        if filename.endswith(".DAT"):
            sizes = struct.unpack_from("<3I", data)
            if sizes != (2562846, 127147, 8639479) or 12 + sum(sizes) != len(data):
                raise ValueError("bad bundle lengths")
            end = 12 + sizes[0]
            obj._players = bytearray(data[12:end])
            obj._teams = bytearray(data[end:end+sizes[1]])
            obj._tail = data[end+sizes[1]:]
            _start(obj._tail)
        else:
            obj.teamfile = filename.replace("PLAYERS", "ROSTERS")
            obj._players = bytearray(data)
            obj._teams = bytearray(read(obj.teamfile))
        obj._index()
        return obj

    def _index(self):
        p, t = self._players, self._teams
        self._prof = _table(p, _start(p), "PLR_PROFS", 3335)
        acc = _table(p, self._prof + 299*3335, "D_PLAYER_ACC", 3335)
        app = _table(p, acc + 86*3335, "D_PLAYER_APP", 3335)
        self._look = app
        self._att = _table(p, app + 236*3335, "PLR_ATT", 3335)
        self._pit = _table(p, self._att + 37*3335, "PLR_PITCH_ATT", 3335)
        self._coach = _table(p, self._pit + 31*3335, "D_COACH_PROF", 575)
        teams = _table(t, _start(t), "D_TEAM_PROF", 131)
        stats = _table(t, teams + 95*131, "D_TEAM_STATS", 131)
        self._helper = _table(t, stats + 314*131, "D_ROSTER_HLPR", 131)
        self._staff = _table(t, self._helper + 503*131, "D_COACH_STAFF", 131)
        for team in range(16):
            if struct.unpack_from("<I", t, teams + 95*team + 46)[0] != team:
                raise ValueError("unexpected team id")
            _table(t, self._helper + team*503 + 388, "D_LINEUP", 5)
        self._owners = self._ownership()

    def slots(self, team):
        """Occupied local slot -> global row for one edition club."""
        _integer("team", team, 0, 15)
        refs = struct.unpack_from("<95I", self._teams, self._helper + 503*team + 4)
        return {slot: ref-1 for slot, ref in enumerate(refs) if ref}

    def _ownership(self):
        # All-Star helpers (30,31) alias primary players. They do not own them.
        owners = {}
        for team in range(16):
            slots = self.slots(team)
            if len(slots) != 26:
                raise ValueError(f"team {team} needs 26 players")
            for row in slots.values():
                if row in owners or row >= 3335:
                    raise ValueError(f"repeated or invalid player row {row}")
                owners[row] = team
        for team in range(16, 131):
            if team in (30, 31):
                continue
            refs = struct.unpack_from("<95I", self._teams, self._helper + 503*team + 4)
            if any(ref-1 in owners for ref in refs):
                raise ValueError(f"team {team} shares an edition player")
        for row in range(3335):
            primary = _get(self._players, self._prof + 299*row + 28, 0, 9)
            if owners.get(row) != (primary if primary < 16 else None):
                raise ValueError(f"primary team mismatch at row {row}")
        return owners

    def leave_all_stars(self):
        """The game keeps two All-Star rosters (30, 31) of its own season. Our players took over 46 of those places,
        so a panel called them "2024 AL All-Star". Give each place to a player of the other clubs with the same
        position and role. Call it before the players are edited. Returns the number of places."""
        def kind(row):
            prof = self._players[self._prof + 299*row:self._prof + 299*(row+1)]
            position = _get(prof, *FIELDS["position"][:3])
            return position, _get(prof, *FIELDS["role"][:3]) if POSITIONS[position] == "P" else None
        lists = {team: self._helper + 503*team + 4 for team in (30, 31)}
        refs = {team: list(struct.unpack_from("<95I", self._teams, at)) for team, at in lists.items()}
        taken, spare = {ref-1 for r in refs.values() for ref in r if ref}, {}
        for team in range(16, 30):
            for ref in struct.unpack_from("<95I", self._teams, self._helper + 503*team + 4):
                if ref and ref-1 not in taken:
                    spare.setdefault(kind(ref-1), []).append(ref)
        count = 0
        for team, places in refs.items():
            for slot, ref in enumerate(places):
                if ref and ref-1 in self._owners:
                    if not spare.get(kind(ref-1)):
                        raise ValueError(f"no other player for All-Star place {slot} of {team}")
                    places[slot] = spare[kind(ref-1)].pop(0)
                    count += 1
            struct.pack_into("<95I", self._teams, lists[team], *places)
        return count

    def _rows(self, row):
        if type(row) is not int or row not in self._owners:
            raise ValueError(f"row {row!r} is outside the 416")
        return tuple(slice(base + row*stride, base + (row+1)*stride)
                     for base, stride in ((self._prof, 299), (self._att, 37), (self._pit, 31)))

    def player(self, row):
        """Read a detached player. Non-pitcher kind bits are opaque."""
        prof, att, pit = (self._players[s] for s in self._rows(row))
        result = {}
        for key, (offset, bit, width, choices) in FIELDS.items():
            value = _get(prof, offset, bit, width)
            if key == "role" and value >= len(ROLES):
                result[key] = None
            else:
                result[key] = choices[value] if choices else value
        for key, offset in (("first", 36), ("last", 52)):
            result[key] = prof[offset:offset+16].split(b"\0", 1)[0].decode("latin-1")
        result["player_id"] = _get(prof, 32, 0, 16)
        result["secondary"] = [pos for pos, bit in SECONDARY.items() if _get(prof, 16, bit, 1)]
        result["attributes"] = dict(zip(ATTRIBUTES, att[3:23]))
        result["pitching"] = dict(zip(PITCHING, pit[6:12]))
        result["pitches"] = [{k: pit[offset+i] for k, offset in PITCH_FIELDS.items()}
                             for i in range(6) if pit[i] != 255]
        return result

    def edit(self, row, *, latin1=False, **fields):
        """Apply an atomic partial update. Jersey sets current and original.
        Use position='P' with role SP/RP/CP. Ratings are native 0..99.
        Only explicit latin1=True allows single-byte accents.
        """
        slices = self._rows(row)
        prof, att, pit = (self._players[s] for s in slices)
        for key, value in fields.items():
            if key in ("first", "last"):
                offset = 36 if key == "first" else 52
                prof[offset:offset+16] = _name(value, latin1)
            elif key == "secondary":
                if not isinstance(value, (list, tuple)) or any(x not in SECONDARY for x in value):
                    raise ValueError(f"secondary positions must be from {list(SECONDARY)}")
                for pos, bit in SECONDARY.items():
                    _set(prof, 16, bit, 1, int(pos in value))
            elif key == "attributes":
                _ratings(att, 3, ATTRIBUTES, value)
            elif key == "pitching":
                _ratings(pit, 6, PITCHING, value)
            elif key == "pitches":
                _repertoire(pit, value)
            elif key in FIELDS and key not in ("team", "original_jersey"):
                offset, bit, width, choices = FIELDS[key]
                if key == "generic_face" and type(value) is not bool:
                    raise ValueError("generic_face requires a boolean")
                if choices:
                    value = choices.index(value)
                elif key == "age":
                    _integer(key, value, 1, 127)
                else:
                    _integer(key, value, 0, 99)
                    _set(prof, 16, 7, 7, value)
                _set(prof, offset, bit, width, value)
            else:
                raise ValueError(f"unknown or immutable field {key}")
        for s, raw in zip(slices, (prof, att, pit)):
            self._players[s] = raw

    def neutralize(self, row, birthplace):
        """Keep roster ID and database index. Drop donor identity and quirks."""
        profile, _, _ = self._rows(row)
        raw = self._players[profile]
        # 1.00 has 113 locations. Some callers index the table directly.
        _set(raw, 24, 14, 7, _integer("birthplace", birthplace, 0, 112))
        _set(raw, 0, 42, 6, 0)  # MLB service years
        _set(raw, 8, 26, 6, 0)  # years pro
        raw[74:76] = bytes(2)  # season and career service days
        _set(raw, 16, 14, 7, 0)  # undrafted round
        _set(raw, 24, 2, 12, 0)  # undrafted year
        raw[34:36] = bytes(2)  # no first-name call
        raw[165:181] = bytes(16)  # D_PLYR_AUDIO, four packed words
        raw[181:219] = b"\xff"*38  # no custom yells, chants or music handles
        raw[239] |= 0x04  # generic head
        raw[8] &= ~0x80  # has_actionshot
        raw[80:84] = bytes(4)  # online ID
        raw[263:267] = bytes(4)  # D_QUIRKS
        self._players[profile] = raw

    def scanned_look(self, row):
        """A scanned face carries hair, beard and brows itself, so its row has none of them."""
        at = self._look + 236*row
        return not any(self._players[at+12:at+16]) and not any(self._players[at+29:at+35]) and not any(self._players[at+37:at+41])

    def skin(self, row):
        at = self._look + 236*row + 16
        return self._players[at], self._players[at+1]

    def everybody(self):
        """Players with a scanned head by name, throwing hand, age, position and skin tone. Read before ours move in.

        A made-up head has a made-up tone: for players who were scanned a year or two later it was right no more
        often than for two people picked at random (22 to 29 against 22 percent). It counts as unknown."""
        found = []
        for row in range(3335):
            prof = self._players[self._prof + 299*row:self._prof + 299*(row+1)]
            if prof[36] and not prof[239] & 4:
                name = [bytes(prof[at:at+16]).split(b"\0", 1)[0].decode("latin-1") for at in (36, 52)]
                values = [_get(prof, *FIELDS[key][:3]) for key in ("throws", "position", "age")]
                choices = [FIELDS[key][3] for key in ("throws", "position")]
                if values[0] < len(choices[0]) and values[1] < len(choices[1]):
                    found.append((*name, choices[0][values[0]], choices[1][values[1]], values[2], self.skin(row)))
        return found

    def set_skin(self, row, tone):
        """Change nothing but the two skin tone bytes of one edition player."""
        self._rows(row)
        at = self._look + 236*row + 16
        self._players[at], self._players[at+1] = tone

    def hair_donors(self):
        """Hair, beard and brows of the game's own generic players: (skin, values). No face values."""
        found = []
        for row in range(3335):
            prof, at = self._prof + 299*row, self._look + 236*row
            look = self._players[at:at+236]
            if (row in self._owners or not self._players[prof+239] & 4 or not self._players[prof+36]
                    or look[38] not in HAIR_STYLES or not any(look[29:31]) or not any(look[33:35])):
                continue
            found.append(((look[16], look[17]), bytes(look[12:16]), bytes(look[29:35]), look[36], look[38]))
        return found

    def give_hair(self, row, tone, choose):
        """Hair for one edition player. choose: donors, sorted by distance of skin tone -> one of them."""
        self._rows(row)
        at = self._look + 236*row
        skin = tone or (self._players[at+16], self._players[at+17])
        ordered = sorted(self.hair_donors(), key=lambda d: (abs(d[0][0]-skin[0]) + abs(d[0][1]-skin[1]), d))
        return choose(ordered)

    def set_hair(self, row, hair):
        """Change nothing but hair, beard and brow bytes of one edition player.

        The game deals out beard colors by chance, a red beard under black hair included. Ours match the hair."""
        self._rows(row)
        at = self._look + 236*row
        _, beard, colors, roughness, style = hair
        self._players[at+12:at+16] = beard
        self._players[at+29:at+35] = colors[:2] + colors[4:] + colors[4:]
        self._players[at+36] = roughness
        self._players[at+38] = style

    def staff(self, team):
        """Rows of manager, hitting, pitching, first and third base coach of one edition club."""
        _integer("team", team, 0, 15)
        refs = struct.unpack_from("<5H", self._teams, self._staff + 13*team + 1)
        if not all(0 < ref <= 575 for ref in refs):
            raise ValueError(f"team {team} needs five coaches")
        return [ref-1 for ref in refs]

    def coach(self, row):
        """Read a detached coach. The file describes these columns itself."""
        raw = self._players[self._coach + 453*row:self._coach + 453*(row+1)]
        return dict(id=struct.unpack_from("<H", raw, 5)[0], first=raw[9:25].split(b"\0", 1)[0].decode("latin-1"),
                    last=raw[25:41].split(b"\0", 1)[0].decode("latin-1"), age=raw[41], number=raw[49],
                    invented=raw[50] == 1, generic_face=bool(raw[45] & 1), skin=(raw[233], raw[234]), hair=raw[255], record=bytes(raw[42:43] + raw[51:59]))

    def coach_models(self):
        """The game's own invented coaches with everyday hair, none of them on an edition club: (row, look).

        Look is height and weight, worn gear and the whole appearance: a face that belongs to nobody."""
        ours, found = {row for team in range(16) for row in self.staff(team)}, []
        for row in range(575):
            raw = self._players[self._coach + 453*row:self._coach + 453*(row+1)]
            if row not in ours and raw[50] == 1 and raw[255] in HAIR_STYLES and any(raw[250:252]):
                found.append((row, (bytes(raw[46:49]), bytes(raw[111:197]), bytes(raw[217:453]))))
        return found

    def set_coach(self, row, first, last, number, age, look):
        """Name, number and age are the person's, the look is an invented coach's. His record starts at zero."""
        if row not in {r for team in range(16) for r in self.staff(team)}:
            raise ValueError(f"coach {row!r} is not on an edition club")
        at = self._coach + 453*row
        raw = self._players[at:at+453]
        raw[9:25], raw[25:41] = _name(first, True), _name(last, True)
        raw[41], raw[42] = _integer("age", age, 18, 99), 1
        raw[45] |= 1  # generic head: without it the game looks for a scanned face by last and first name
        raw[49], raw[50] = _integer("number", number, 0, 99), 1  # 1: marked as invented
        raw[51:59] = bytes(8)  # wins, losses, playoffs, titles
        raw[46:49], raw[111:197], raw[217:453] = look
        raw[248:250] = raw[250:252]  # the beard has the color of the hair
        self._players[at:at+453] = raw

    def set_club(self, team, slots, lineups):
        """Install five SP first, bullpen below slot 30 and five field/order pairs."""
        if sorted(slots.values()) != sorted(self.slots(team).values()) or len(lineups) != 5:
            raise ValueError("must retain club membership and five lineups")
        helper = self._helper + 503*team
        refs = [0]*95
        for slot, row in slots.items():
            refs[_integer("slot", slot, 0, 94)] = row+1
        struct.pack_into("<96I", self._teams, helper+4, *refs, 0)
        for variant, (field, order) in enumerate(lineups):
            if len(field) != 10 or len(order) != 9:
                raise ValueError("invalid lineup size")
            struct.pack_into("<19B", self._teams, self._line(team, variant), *field, *order)

    def edit_sections(self, team_editor, stats_editor):
        """Apply edition changes before serializing the bundle."""
        self._teams = bytearray(team_editor(bytes(self._teams)))
        if self._tail:
            self._tail = stats_editor(self._tail, self._owners)

    def _line(self, team, variant):
        return self._helper + 503*team + 408 + variant*19

    def repair_orders(self):
        """Correct only the known duplicated P in team zero's three non-DH orders."""
        for variant in (1, 3, 4):
            order = self._line(0, variant) + 10
            values = self._teams[order:order+9]
            if values[6] == values[8] == 0 and 5 not in values:
                self._teams[order + 6] = POSITIONS.index("SS")

    def validate(self):
        """Check the fixed rotation, bullpen, defense and all five batting orders."""
        if self._ownership() != self._owners:
            raise ValueError("ownership changed")
        for team in range(16):
            local = {k: self.player(row) for k, row in self.slots(team).items()}
            for slot, player in local.items():
                if slot < 30:
                    roles = ["SP"] if slot < 5 else ["RP", "CP"]
                    if player["position"] != "P" or player["role"] not in roles:
                        raise ValueError(f"team {team} slot {slot} needs {roles}")
                elif player["position"] == "P" or player["role"] is not None:
                    raise ValueError(f"team {team} slot {slot} needs a hitter")
            if not set(range(5)) <= local.keys() or sum(5 <= k < 30 for k in local) < 8:
                raise ValueError(f"team {team} needs five starters and eight relievers")
            for variant in range(5):
                start = self._line(team, variant)
                field = self._teams[start:start+10]
                order = self._teams[start+10:start+19]
                dh = variant in (0, 2)
                label = f"team {team} lineup {variant}"
                if sorted(order) != list(range(1, 10) if dh else range(9)):
                    raise ValueError(f"{label} invalid batting order")
                if not dh and field[9] != 255:
                    raise ValueError(f"{label} unexpected DH")
                active = field if dh else field[:9]
                if len(set(active)) != len(active) or not set(active) <= local.keys():
                    raise ValueError(f"{label} repeated or missing slot")
                for pos, slot in enumerate(active):
                    player = local[slot]
                    if pos == 9:
                        eligible = player["position"] != "P"
                    elif pos == 0:
                        eligible = slot < 5
                    else:
                        eligible = (player["position"] != "P" and
                                    POSITIONS[pos] in [player["position"], *player["secondary"]])
                    if not eligible:
                        raise ValueError(f"{label} slot {slot} cannot play {POSITIONS[pos]}")

    def encode(self):
        """Reassemble the input player file without normalizing any fields."""
        if self.teamfile:
            return bytes(self._players)
        parts = (self._players, self._teams, self._tail)
        return struct.pack("<3I", *map(len, parts)) + b"".join(parts)

    def outputs(self):
        """Fix stock orders and validate before emitting an authored overlay."""
        self.repair_orders()
        self.validate()
        files = {self.filename: self.encode()}
        if self.teamfile:
            files[self.teamfile] = bytes(self._teams)
        return files
