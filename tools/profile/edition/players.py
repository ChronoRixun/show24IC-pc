"""Turn the authored r2 roster into fixed-size offline and loadable player tables."""
from functools import lru_cache
import hashlib
import struct
import unicodedata
import zlib

import ovr as overall
import rosterpack as rp


STATS = "FRONTEND/STATS/"
ASSETS = "PS4/CHARACTERS/ASSETNAMES.CSV"
JERSEYS = "PS4/CHARACTERS/JZNAMEOVERRIDES.CSV"
PLAYER_AUDIO = STATS + "PLAYER_AUDIO.BIN"
PA = "PS4/AUDIO/PA.CTL"

# Native codes: four-seam, sinker, curve, slider, splitter, change, cutter,
# circle change. Lefties get a changeup against opposite-side hitters.
ARSENALS = {
    ("SP", "R"): (0, 3, 1, 6, 2),
    ("SP", "L"): (0, 10, 2, 9),
    ("RP", "R"): (0, 3, 5),
    ("RP", "L"): (1, 3, 10),
}


def profile_position(p):
    # DH in the lineup is legal, but as a primary profile it produces 1 OVR.
    if p["pos"] == "DH":
        return (p["secondary"] or ["1B"])[0]
    return p["pos"]


def ratings(p):
    """Author all 20 attributes, six pitching ratings and every pitch lane.

    OVR is supplied. Each other skill gets an independent stable name offset
    in [-3,3], then a position or pitch adjustment. Rates use the game's
    positive direction (higher H/9 means better hit suppression). Pitchers
    hit at a discount. Hitters have emergency pitching ratings only.
    """
    seed = (p["first"] + " " + p["last"]).encode("utf-8")
    pos, ovr = p["pos"], p["ovr"]
    pitching = pos == "P"

    def rated(key, value):
        jitter = hashlib.sha256(seed + b"/" + key.encode("ascii")).digest()[0] % 7 - 3
        return max(1, min(99, value + jitter))

    bias = {"potential": 4, "durability": 1}
    if pos == "C":
        bias.update(arm_strength=8, fielding_ability=6, blocking=8, speed=-17, stealing=-18)
    elif pos in ("SS", "CF", "2B"):
        bias.update(speed=8, fielding_ability=7, reaction_time=6, stealing=6,
                    power_left=-5, power_right=-5)
    elif pos in ("1B", "DH"):
        bias.update(power_left=9, power_right=9, speed=-13, stealing=-16, fielding_ability=-6)
    elif pos in ("3B", "RF", "LF"):
        bias.update(arm_strength=5, power_left=4, power_right=4)
    if pos != "C":
        bias["blocking"] = -42
    if pitching:
        bias.update({key: -40 for key in rp.ATTRIBUTES[1:10]})
        bias.update(speed=-20, stealing=-35, arm_strength=5)
    attrs = {k: rated(k, ovr + bias.get(k, 0)) for k in rp.ATTRIBUTES[1:]}
    attrs["overall"] = ovr
    base = ovr if pitching else 18
    arm = {k: rated(k, base) for k in rp.PITCHING}
    if pitching:
        stamina = max(78, ovr+10) if p["role"] == "SP" else 28
        arm["stamina"] = rated("stamina", stamina)
    codes = ARSENALS[p["role"], p["throws"]] if pitching else (0, 2, 6)
    pitches = []
    for i, code in enumerate(codes):
        fast = code in (0, 1, 9)
        pitches.append(dict(code=code, control=rated(f"ctl{i}", base+2-i),
                            velocity_rating=rated(f"vel{i}", base+(5 if fast else -4)),
                            movement=rated(f"mov{i}", base+(-3 if fast else 5))))
    model = p["role"] if pitching else profile_position(p)
    return overall.calibrate(model, dict(attributes=attrs, pitching=arm, pitches=pitches))


def lineup(hitters, dh):
    """Maximize total OVR across distinct eligible players, then primary fits.

    Slots are 30 onward in roster order. Iteration order resolves remaining
    ties. Sort the resulting bats by OVR, with pitcher ninth in non-DH games.
    """
    positions = rp.POSITIONS[1:10 if dh else 9]

    @lru_cache(None)
    def best(index, used):
        if index == len(positions):
            return 0, 0, ()
        pos = positions[index]
        winner = None
        for i, p in enumerate(hitters):
            if used & (1 << i):
                continue
            primary = pos == p["pos"]
            if not primary and pos != "DH" and pos not in p["secondary"]:
                continue
            rest = best(index+1, used | (1 << i))
            if rest is None:
                continue
            candidate = (rest[0]+p["ovr"], rest[1]+primary, (i,)+rest[2])
            if winner is None or candidate[:2] > winner[:2]:
                winner = candidate
        return winner

    match = best(0, 0)
    if match is None:
        raise ValueError("no eligible defensive lineup")
    indices = match[2]
    order = sorted(range(1, len(indices)+1), key=lambda n: (-hitters[indices[n-1]]["ovr"],
                                                           indices[n-1]))
    field = [0] + [30+i for i in indices]
    if not dh:
        field.append(255)
        order.append(0)
    return field, order


def populate(roster, teams):
    ids, rows = set(), set()
    for team in teams:
        tid = team["id"]
        players = team["players"]
        starters = [p for p in players if p["role"] == "SP"]
        bullpen = [p for p in players if p["role"] == "RP"]
        hitters = [p for p in players if p["pos"] != "P"]
        if (len(players) != 26 or len(starters) != 5 or len(bullpen) < 8 or
                players != starters + bullpen + hitters):
            raise ValueError(f"invalid r2 roles or order for team {tid}")
        # Keep the stock rotation and bullpen slot conventions, including gaps.
        # Israel has a ninth reliever, so the first stock hitter becomes a pitcher.
        old = roster.slots(tid)
        pitchers = sorted(k for k in old if k < 30)
        while len(pitchers) < 5 + len(bullpen):
            pitchers.append(max(pitchers)+1)
        slots = pitchers + list(range(30, 30+len(hitters)))
        assigned = dict(zip(slots, (old[k] for k in sorted(old))))
        for row, p in zip(assigned.values(), players):
            options = dict(first=p["first"], last=p["last"], latin1=True, position=profile_position(p),
                           secondary=p["secondary"], bats=p["bats"], throws=p["throws"],
                           age=p["age"], jersey=int(p["no"]), generic_face=True)
            if p["pos"] == "P":
                options["role"] = p["role"]
            roster.edit(row, **options, **ratings(p))
            roster.neutralize(row, p["birthplace"])
            ids.add(roster.player(row)["player_id"])
            rows.add(row)
        with_dh, without = lineup(hitters, True), lineup(hitters, False)
        roster.set_club(tid, assigned, [with_dh, without, with_dh, without, without])
    if len(ids) != 416 or len(rows) != 416:
        raise ValueError("expected 416 distinct roster IDs and rows")
    roster.validate()
    return ids, rows


def clear_stats(data, rows):
    """Neutralize season, career and 28 historical seasons by global row.

    Preserve each D_CAREER_AWARDS subtable header. Empty season records use
    the 2024 year and org 31. League-wide awards and team history stay intact.
    """
    out = bytearray(data)
    bat = rp._table(data, rp._start(data), "PLR_STATS", 3335)
    pitch = rp._table(data, bat + 103*3335, "PLR_PITCH_STATS", 3335)
    career = rp._table(data, pitch + 102*3335, "D_CAREER_STATS", 3335*28)
    totals = rp._table(data, 7989219, "D_CAREER_TOTALS", 3335)
    rp._table(data, totals + 86*3335, "D_MATCHUP_STATS", 60000)
    for row in rows:
        for start, size in ((bat, 103), (pitch, 102), (totals, 86)):
            at = start + row*size
            out[at:at+size] = bytes(size)
        for year in range(28):
            at = career + (28*row+year)*78
            awards = rp._table(data, at+54, "D_CAREER_AWARDS", 1)
            out[at:at+54] = bytes(54)
            struct.pack_into("<HBB", out, at+20, 2024, 0, 31)
            out[awards:awards+4] = bytes(4)
    return bytes(out)


def aliases(data, ids, assets):
    """Remove donor jersey overrides and reserve non-stock art handles.

    Unique aliases prevent namesakes from resolving by last_first, including
    players whose original rows never had an explicit alias.
    """
    lines = []
    for line in data.splitlines(keepends=True):
        key = line.split(b",", 1)[0]
        if key.isdigit() and int(key) in ids:
            continue
        lines.append(line)
    if assets:
        at = next(i for i, line in enumerate(lines) if line.startswith(b"player_id,")) + 1
        lines[at:at] = [f"{pid},IC_{pid},-1\r\n".encode("ascii") for pid in sorted(ids)]
    return b"".join(lines)


def clear_player_audio(data, ids):
    """The loose audio table is keyed by roster ID, not row number."""
    out = bytearray(data)
    for i, (pid, _, _) in enumerate(struct.iter_unpack("<HBB", data)):
        if pid in ids:
            struct.pack_into("<BB", out, 4*i+2, 0, 0)
    return bytes(out)


def neutral_pa(data, ids):
    """Keep roster IDs. Silence their PA samples, including pitcher results.

    1.00 PA.KEY names fragment lists 32/78/117 (win/loss/save) and 175
    (full names, excited and regular). Each has a PlayerID lookup with
    word offsets relative to its own four-byte entry. Sample 2 is a 200 ms
    timer delay. No commentary, music, or other players' samples are edited.
    """
    if data[:4] != b"SCTL":
        raise ValueError("unexpected PA control header")
    directory, = struct.unpack_from("<Q", data, 32)
    out = bytearray(data)
    matched = set()
    for index, offsets in ((32, (8,)), (78, (2,)), (117, (2,)), (175, (10, 16))):
        fragment, = struct.unpack_from("<Q", data, directory + index*8)
        count, = struct.unpack_from("<H", data, fragment+36)
        for i in range(count):
            entry = fragment + 38 + 4*i
            pid, words = struct.unpack_from("<HH", data, entry)
            if pid not in ids:
                continue
            record = entry + 2*words
            if index == 175:
                if struct.unpack_from("<H", data, record)[0] != 0x4002:
                    raise ValueError(f"unexpected PA name selector for {pid}")
                matched.add(pid)
            for offset in offsets:
                struct.pack_into("<H", out, record+offset, 2)
    # One donor has no Player Names lookup in 1.00.
    if ids - matched != {15501}:
        raise ValueError("unexpected PA name coverage")
    return bytes(out)


def plain(name):
    text = unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower()
    return "".join(c for c in text.replace("jr.", "") if c.isalpha())


def known_tones(everybody, teams, listed=()):
    """The skin tone the game itself has for our players: same name, age and throwing hand. Place in the team -> tone.
    For everybody but pitchers the same position will do instead of the hand.

    Whoever isn't there gets the game's own default. No guess from a name, a country or a picture.
    """
    by_name = {}
    for first, last, throws, position, age, tone in everybody:
        by_name.setdefault(plain(first + last), []).append((throws, position, age, tone))
    tones = {}
    for team in teams:
        for index, player in enumerate(team["players"]):
            same = [p for p in by_name.get(plain(player["first"] + player["last"]), [])
                    if (p[0] == player["throws"] or p[1] == player["pos"] != "P") and abs(p[2] - player["age"]) <= 1 and p[3] not in rp.NO_TONE]
            if len({p[3] for p in same}) > 1:  # namesakes of the same age: the position decides
                same = [p for p in same if p[1] == profile_position(player)]
            found = {p[3] for p in same}
            tones[team["id"], index] = found.pop() if len(found) == 1 else rp.DEFAULT_TONE
    # A few the game of 2024 no longer has, but an earlier one had scanned.
    place = {(t["code"], p["first"] + " " + p["last"]): (t["id"], i) for t in teams for i, p in enumerate(t["players"])}
    for person in listed:
        key = place[person["team"], person["name"]]
        if tones[key] == rp.DEFAULT_TONE:
            tones[key] = tuple(person["tone"])
    return tones


def add_tones(roster, teams, tones):
    for team in teams:
        for index, (_, row) in enumerate(sorted(roster.slots(team["id"]).items())):
            roster.set_skin(row, tones[team["id"], index])


# His hair was chosen and seen before the skin tones were right. It stays.
HAIR_BY_TONE = {("JPN", "Shohei Ohtani"): (104, 8)}


def next_fitting(options, start, fits):
    """The picked one, or the first after it that fits. So a new rule changes only the people it is about."""
    for step in range(len(options)):
        option = options[(start + step) % len(options)]
        if fits(option):
            return option
    raise ValueError("no look fits")


def add_hair(roster, teams, chosen, tones):
    """Our players sit in rows of scanned stars, whose hair is part of the scan. With the generic face it is gone.
    The others would keep the hair the game made for somebody else, a bald head included, and another one per file.

    So everybody gets hair, beard and brow colors of one of the 40 generic players with the closest skin tone.
    The name decides which, so a player looks the same in every file and every build.
    """
    for team in teams:
        slots, names = roster.slots(team["id"]), []
        for index, ((_, row), player) in enumerate(zip(sorted(slots.items()), team["players"], strict=True)):
            name = player["first"] + " " + player["last"]
            if roster.player(row)["first"] + " " + roster.player(row)["last"] != name:
                raise ValueError(f"{team['code']} is not in roster order at {name}")
            # Puerto Rico has two players called Edwin Díaz. The second one takes the next look.
            key, names = (team["id"], name, names.count(name)), names + [name]
            if key not in chosen:
                pick = zlib.crc32(f"{team['code']} {name}".encode("utf-8")) + key[2]
                # With the default tone the choice goes by the stock row, or 237 people would share 40 haircuts.
                tone = tones[team["id"], index]
                tone = HAIR_BY_TONE.get((team["code"], name), tone if tone != rp.DEFAULT_TONE else None)
                chosen[key] = roster.give_hair(row, tone, lambda donors: next_fitting(
                    donors[:40], pick % min(40, len(donors)), lambda d: d[4] != rp.TOO_SHORT and d[2][5] < rp.LIGHT_HAIR))
            roster.set_hair(row, chosen[key])


COACH_AGE = 50  # where no birth date was found


def add_coaches(roster, teams, coaches, chosen):
    """The country's real managers and coaches by name, with the looks of the game's own invented ones.

    Skin tone follows the stock player in one of the team's places, so it is chance and no guess, and the hair fits the age. Nobody gets the look a second time.
    The name decides, so everybody looks the same in every file and every build. Returns their roster IDs.
    """
    ids, models, everybody = set(), roster.coach_models(), []
    for team in teams:
        rows, slots = roster.staff(team["id"]), sorted(roster.slots(team["id"]).values())
        people = coaches[team["code"]]
        if len(people) != len(rows):
            raise ValueError(f"{team['code']} needs {len(rows)} coaches")
        for row, person in zip(rows, people):
            age = person["age"] or COACH_AGE
            pick = zlib.crc32(f"{team['code']} {person['first']} {person['last']}".encode("utf-8"))
            everybody.append(((team["id"], row), person, age, pick, roster.skin(slots[pick % len(slots)])))

    def nearest(skin, age):
        taken = {used for used, _ in chosen.values()}
        return sorted((m for m in models if m[0] not in taken),
                      key=lambda m: (abs(m[1][2][16]-skin[0]) + abs(m[1][2][17]-skin[1]) + 2*abs(roster.coach(m[0])["age"]-age), m[0]))

    if not chosen:
        for key, _, age, pick, skin in everybody:
            chosen[key] = nearest(skin, age)[(pick >> 8) % 6]
        # Only then the ones with a cut that is too short, so that nobody else's look moves.
        for key, _, age, pick, skin in everybody:
            if chosen[key][1][2][38] == rp.TOO_SHORT:
                chosen[key] = next_fitting(nearest(skin, age), (pick >> 8) % 6, lambda m: m[1][2][38] != rp.TOO_SHORT)
    for key, person, age, _, _ in everybody:
        roster.set_coach(key[1], person["first"], person["last"], person["number"], age, chosen[key][1])
        ids.add(roster.coach(key[1])["id"])
    return ids


def build(sources, teams, team_editor, coaches, listed=()):
    files, all_ids, staff_ids, hair, looks, tones = {}, set(), set(), {}, {}, None
    for name in ("PLAYERS.BIN", "ROSTER.DAT", "ROSTER_LIVE.DAT", "ROSTER_INJ.DAT", "ROSTER_MTO.DAT"):
        roster = rp.Roster.from_source(name, lambda key: sources[STATS+key])
        tones = tones or known_tones(roster.everybody(), teams, listed)
        roster.leave_all_stars()
        ids, rows = populate(roster, teams)
        all_ids.update(ids)
        # Tones come last: a coach's look must not become a guess from his country's players.
        staff_ids |= add_coaches(roster, teams, coaches, looks)
        add_hair(roster, teams, hair, tones)
        add_tones(roster, teams, tones)
        roster.edit_sections(team_editor, clear_stats)
        files.update({STATS+k: v for k, v in roster.outputs().items()})
        if roster.teamfile:
            files[STATS+"STATS.BIN"] = clear_stats(sources[STATS+"STATS.BIN"], rows)
    files[ASSETS] = aliases(sources[ASSETS], all_ids | staff_ids, True)
    files[JERSEYS] = aliases(sources[JERSEYS], all_ids | staff_ids, False)
    files[PLAYER_AUDIO] = clear_player_audio(sources[PLAYER_AUDIO], all_ids)
    files[PA] = neutral_pa(sources[PA], all_ids)
    return files
