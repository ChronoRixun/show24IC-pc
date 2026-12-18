"""Build the International Classic r2 JSON and roster report from local inputs."""

import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import sys
import unicodedata


ROOT = Path(__file__).resolve().parent
TEAM_CODES = "CUB JPN MEX VEN DOM PUR USA KOR TPE NED ITA CAN AUS PAN COL ISR".split()
INFIELD = ("SS", "2B", "3B", "1B")
OUTFIELD = ("CF", "RF", "LF")
FIELD = ("C", "1B", "2B", "3B", "SS", "LF", "CF", "RF")
HANDS_SOURCES = ("page", "infobox", "game", "default")
HAND = {"Left": "L", "Right": "R", "Switch": "S"}
POSITION = {
    "catcher": "C", "catcher (baseball)": "C", "first baseman": "1B",
    "second baseman": "2B", "third baseman": "3B", "shortstop": "SS",
    "left fielder": "LF", "leftfielder": "LF", "center fielder": "CF",
    "right fielder": "RF", "designated hitter": "DH", "infielder": "IF",
    "outfielder": "OF", "utility player": "UT", "utility player (baseball)": "UT",
}
CLUB_GROUPS = (
    ("MLB", 76, "MLB clubs", """
        Arizona Diamondbacks | Atlanta Braves | Baltimore Orioles | Boston Red Sox |
        Chicago Cubs | Chicago White Sox | Cincinnati Reds | Cleveland Guardians |
        Colorado Rockies | Detroit Tigers | Houston Astros | Kansas City Royals |
        Los Angeles Angels | Los Angeles Dodgers | Miami Marlins | Milwaukee Brewers |
        Minnesota Twins | New York Mets | New York Yankees | Oakland Athletics |
        Philadelphia Phillies | Pittsburgh Pirates | San Diego Padres | San Francisco Giants |
        Seattle Mariners | St. Louis Cardinals | Tampa Bay Rays | Texas Rangers |
        Toronto Blue Jays | Washington Nationals
    """),
    ("NPB", 71, "NPB clubs", """
        Chiba Lotte Marines | Chunichi Dragons | Fukuoka SoftBank Hawks | Hanshin Tigers |
        Hiroshima Toyo Carp | Hokkaido Nippon-Ham Fighters | Orix Buffaloes |
        Saitama Seibu Lions | Tohoku Rakuten Golden Eagles | Tokyo Yakult Swallows |
        Yokohama DeNA BayStars | Yomiuri Giants
    """),
    ("KBO/CPBL", 66, "KBO clubs", """
        Doosan Bears | KT Wiz | Kia Tigers | Kiwoom Heroes | LG Twins | Lotte Giants |
        NC Dinos | SSG Landers | Samsung Lions
    """),
    ("KBO/CPBL", 66, "CPBL clubs", """
        CTBC Brothers | Fubon Guardians | Rakuten Monkeys | Uni-President 7-Eleven Lions |
        Wei Chuan Dragons
    """),
    ("Mexican/Caribbean pro", 64, "Mexican League (LMB)", """
        Acereros de Monclova | Algodoneros de Unión Laguna | Bravos de León |
        Diablos Rojos del México | El Águila de Veracruz | Generales de Durango |
        Leones de Yucatán | Olmecas de Tabasco | Piratas de Campeche |
        Saraperos de Saltillo | Sultanes de Monterrey | Tigres de Quintana Roo | Toros de Tijuana
    """),
    ("Mexican/Caribbean pro", 64, "Other Mexican and Caribbean pro clubs", """
        Aguilas Cibaeñas | Águilas Cibaeñas | Cangrejeros de Santurce | Cardenales de Lara |
        Estrellas Orientales | Gigantes de Carolina | Gigantes del Cibao | Indios del Bóer |
        Leones de León | Leones de Ponce | Leones del Caracas | Leones del Escogido |
        Navegantes del Magallanes | Tiburones de La Guaira | Tigres de Aragua |
        Tigres del Licey | Tomateros de Culiacán | Toros del Este | Vaqueros de Montería |
        Atlánticos de Bocas del Toro y Colón | Federales de Chiriquí | Águilas Metropolitanas
    """),
    ("Cuban National Series", 63, "Cuban National Series clubs", """
        Cazadores de Artemisa | Cocodrilos de Matanzas | Elefantes de Cienfuegos |
        Ganaderos de Camagüey | Indios de Guantánamo
    """),
    ("free agent", 60, "Free agents and blank club fields", "Free Agent | ''Free agent''"),
    ("independent/other", 59, "European clubs", """
        Amsterdam Pirates | Curaçao Neptunus | HCAW | Heidenheim Heideköpfe | Parmaclima |
        UnipolSai Bologna
    """),
    ("independent/other", 59, "Australian Baseball League", """
        Adelaide Giants | Brisbane Bandits | Canberra Cavalry | Melbourne Aces |
        Perth Heat | Sydney Blue Sox
    """),
    ("independent/other", 59, "Independent clubs", """
        Gary SouthShore RailCats | Gastonia Honey Hunters | High Point Rockers |
        Kansas City Monarchs | Lincoln Saltdogs | Long Island Ducks | Niigata Albirex |
        Ottawa Titans | Québec Capitales | Southern Maryland Blue Crabs |
        Staten Island FerryHawks | Tri-City Valley Cats
    """),
)

def club_table():
    table = {}
    for level, base, group, names in CLUB_GROUPS:
        for club in names.split("|"):
            table[club.strip()] = (level, base, group)
    for club, (level, _, _) in list(table.items()):
        if level == "MLB":
            table[f"{club} (minors)"] = ("MLB minors", 62, "MLB minor-league affiliates")
        elif level == "NPB":
            table[f"{club} (farm)"] = ("NPB farm", 63, "NPB farm clubs")
    table[""] = table["Free Agent"]
    return table


def name_key(first, last):
    def normalize(part):
        value = unicodedata.normalize("NFKD", part.casefold())
        return "".join(letter for letter in value if letter.isalnum())

    return normalize(first), normalize(last)


def disc_hands(disc):
    # The repository copy is the same decoder as show24-port/server/roster_decode.py.
    sys.path.insert(0, str(ROOT.parents[1] / "server"))
    sys.dont_write_bytecode = True
    import roster_decode as decoder

    data, _, _ = decoder.source_tables(disc / "FRONTEND/STATS", "base", False)
    if data[:4] != b"LE77":
        raise ValueError(f"Expected the Show 24 base PLAYERS.BIN in {disc}")
    matches = defaultdict(set)
    for name, blocks, _ in decoder.records(data):
        if not name:
            continue
        record = blocks["record"]
        first, last = decoder.string(record[112:128]), decoder.string(record[128:144])
        if not first or not last:
            continue
        bats = decoder.bits(record, decoder.BITS["bat_hand"])
        throws = decoder.bits(record, decoder.BITS["throw_hand"])
        if bats < len(decoder.HANDS) and throws < 2:
            matches[name_key(first, last)].add((decoder.HANDS[bats], decoder.HANDS[throws]))
    # A normalized name with conflicting hand pairs cannot be resolved by name.
    hands = {key: next(iter(pairs)) for key, pairs in matches.items() if len(pairs) == 1}
    return hands, hashlib.sha256(data).hexdigest()


def rate(player, clubs):
    born = date.fromisoformat(player["born"])
    age = 2023 - born.year - ((born.month, born.day) > (3, 8))
    level, base, _ = clubs[player["club"]]
    age_adj = -4 if age < 23 else -2 if age < 25 else 0 if age <= 31 else -2 if age <= 34 else -5
    digest = hashlib.sha256(f"{player['first']} {player['last']}ovr".encode("utf-8")).digest()
    jitter = int.from_bytes(digest, "big") % 5 - 2
    return dict(player, age=age, level=level, ovr=max(45, min(85, base + age_adj + jitter)))


def select(players):
    pitchers = sorted((p for p in players if p["pos"] == "P"), key=lambda p: -p["ovr"])
    hitters = sorted((p for p in players if p["pos"] != "P"), key=lambda p: -p["ovr"])
    catchers = [p for p in hitters if p["pos"] == "C"][:2]
    rest = [p for p in hitters if p not in catchers][:13 - len(catchers)]
    hitters = catchers + rest
    pitchers = pitchers[:26 - len(hitters)]
    if len(pitchers) + len(hitters) != 26 or len(pitchers) < 13:
        raise ValueError("Insufficient roster candidates")
    return pitchers, hitters, [p for p in players if p not in pitchers + hitters]


def rank_positions(hitters):
    groups = {"IF": iter(INFIELD), "OF": iter(OUTFIELD)}
    return [next(groups[p["pos"]], f"UT-{p['pos']}") if p["pos"] in groups else p["pos"]
            for p in hitters]


def hitter_positions(hitters, listed, rank):
    # Specific infobox positions come first. Generic labels use rank and prefer
    # unclaimed positions. Keep the sample's rank assignments for absent boxes.
    primaries = [positions[0] if positions else fallback for positions, fallback in zip(listed, rank)]
    occupied = set(primaries) & set(FIELD)
    roles = primaries.copy()
    for index in sorted(range(len(hitters)), key=lambda i: -hitters[i]["ovr"]):
        generic = primaries[index]
        if generic not in ("IF", "OF", "UT", "UT-IF", "UT-OF"):
            continue
        group = generic[-2:]
        if generic == "UT":
            group = hitters[index]["pos"]
        positions = INFIELD if group == "IF" else OUTFIELD if group == "OF" else (group,)
        primaries[index] = next((pos for pos in positions if pos not in occupied), positions[0])
        occupied.add(primaries[index])
        roles[index] = f"UT-{group}" if generic.startswith("UT") and group in ("IF", "OF") else primaries[index]
    return roles, primaries


def field_lineup(candidates):
    """Maximum matching between the eight fielding spots and distinct hitters."""
    lineup = {}

    def place(position, seen):
        for hitter in candidates[position]:
            if hitter in seen:
                continue
            seen.add(hitter)
            if hitter not in lineup or place(lineup[hitter], seen):
                lineup[hitter] = position
                return True
        return False

    for position in sorted(FIELD, key=lambda p: len(candidates[p])):
        place(position, set())
    return {position: hitter for hitter, position in lineup.items()}


def defense(hitters, listed, primaries):
    secondary = [[pos for pos in positions[1:] if pos in FIELD and pos != primary]
                 for positions, primary in zip(listed, primaries)]
    broad = {"IF": INFIELD, "OF": OUTFIELD}
    options = {pos: [] for pos in FIELD}
    for pos in FIELD:
        for index, (hitter, positions, primary) in enumerate(zip(hitters, listed, primaries)):
            roster_group = broad.get(hitter["pos"], ())
            inferred = (not positions or positions[0] == "UT") and pos in roster_group and primary in roster_group
            if pos == primary:
                score = 0
            elif pos in secondary[index]:
                score = 1
            elif inferred or any(pos in broad.get(group, ()) for group in positions):
                score = 2
            # A listed utility player can cover a corner as a last resort.
            # The utility label alone gives no evidence for center or catcher.
            elif "UT" in positions and pos in ("LF", "RF"):
                score = 3
            else:
                continue
            options[pos].append((score, -hitter["ovr"], index))
        options[pos].sort()
    for max_score in (1, 2, 3):
        lineup = field_lineup({pos: [i for score, _, i in options[pos] if score <= max_score] for pos in FIELD})
        if len(lineup) == len(FIELD):
            break
    inferred = []
    for pos, index in lineup.items():
        if pos != primaries[index] and pos not in secondary[index]:
            secondary[index].append(pos)
            score = next(score for score, _, i in options[pos] if i == index)
            reason = "listed position group" if score == 2 else "listed utility role"
            inferred.append(f"{player_name(hitters[index])} ({pos}, {reason})")
    return secondary, lineup, inferred


def player_name(player):
    return f"{player['first']} {player['last']}"


def entry(player, role, pos, secondary, box, game_hands):
    game = game_hands.get(name_key(player["first"], player["last"]), (None, None))
    hands = []
    sources = []
    for key, disc in zip(("bats", "throws"), game):
        choices = (player[key], HAND.get(box.get(key)), disc, "R")
        value, source = next((v, s) for v, s in zip(choices, HANDS_SOURCES) if v)
        hands.append(value)
        sources.append(source)
    return dict(first=player["first"], last=player["last"], no=player["no"] or None,
                role=role, pos=pos, secondary=secondary, bats=hands[0], throws=hands[1],
                hands_source="/".join(dict.fromkeys(sources)), age=player["age"],
                ovr=player["ovr"], level=player["level"])


def build_team(team_id, code, players, boxes, clubs, game_hands):
    pitchers, hitters, cuts = select([rate(p, clubs) for p in players])
    hitter_boxes = [boxes.get(p.get("wiki_title"), {}) for p in hitters]
    listed = [[POSITION[pos.lower()] for pos in box.get("position") or []] for box in hitter_boxes]
    rank = rank_positions(hitters)
    roles, primaries = hitter_positions(hitters, listed, rank)
    secondary, lineup, inferred = defense(hitters, listed, primaries)
    entries = [entry(p, "SP" if i < 5 else "RP", "P", [], boxes.get(p.get("wiki_title"), {}), game_hands)
               for i, p in enumerate(pitchers)]
    entries.extend(entry(p, role, pos, sec, box, game_hands)
                   for p, role, pos, sec, box in zip(hitters, roles, primaries, secondary, hitter_boxes))
    changes = [f"{player_name(p)} ({old} → {new})" for p, old, new in zip(hitters, rank, primaries) if old != new]
    report = dict(cuts=cuts, changes=changes, lineup={pos: player_name(hitters[i]) for pos, i in lineup.items()},
                  inferred=inferred, hitters=len(hitters))
    return dict(id=team_id, code=code, players=entries), report


def count_hands(counts):
    parts = [f"{counts[source]} {source}" for source in HANDS_SOURCES[:-1]]
    parts.append(f"{counts['default']} default R/R")
    parts.extend(f"{count} {source}" for source, count in sorted(counts.items()) if "/" in source)
    return ", ".join(parts)


def render_report(rosters, reports, club_rows, fetched, disc_hash):
    all_players = [p for team in rosters["teams"] for p in team["players"]]
    total_hands = Counter(p["hands_source"] for p in all_players)
    lines = [
        "# International Classic r2 rosters", "",
        f"Roster page snapshot fetched {fetched[0]}. Hitter infobox snapshot fetched {fetched[1]}. Pitcher infobox snapshot fetched {fetched[2]}.",
        f"[2023 World Baseball Classic rosters]({rosters['source'].split(' ')[0]})", "",
        "The Cuba sample rates each player on March 8, 2023. OVR is club base plus the",
        "age adjustment (under 23 −4, 23–24 −2, 25–31 0, 32–34 −2, 35+ −5) and the",
        "same per-name SHA-256 jitter (−2 to +2), clamped to 45–85. Ties retain roster",
        "page order. Selection takes up to two catchers first, then fills the 13 hitter",
        "spots by OVR. The top five selected pitchers start. Israel has 12 source hitters",
        "and takes the next-ranked pitcher as its ninth reliever to reach 26.", "",
        "Primary positions use the first playing position in the infobox. Generic labels",
        "are resolved by OVR rank and available spots (SS, 2B, 3B, 1B or CF, RF, LF).",
        "The Cuba rank rule supplies the spot when an infobox is empty. The defence",
        "check assigns eight distinct hitters.",
        "Inferred secondaries used to complete that assignment are listed below.", "",
        "Handedness priority is the roster page, then the player infobox, then a",
        "normalized first/last-name match in CUSA43942 1.00, then default R/R.",
        f"Total hands sources for {len(all_players)} players: {count_hands(total_hands)}.",
        f"Base `FRONTEND/STATS/PLAYERS.BIN` SHA-256: `{disc_hash}`.", "",
        "The local source copies repair four missing Taiwan names and nine missing",
        "birth dates (eight Taiwan and one Netherlands) from the saved wikitext. Nine",
        "blank club cells in the Canada and Colombia tables had picked up birthplaces.",
        "They use the sample's blank-club base. Italy's Tiago da Silva has a blank jersey",
        "number on the page. Mexico and Colombia each have a duplicated source number.",
        "Jersey numbers are strings, preserving Derek West's 00. Puerto Rico has two",
        "players named Edwin Díaz, a pitcher wearing 39 and an infielder wearing 18.",
        "The page lists Yoán Moncada as R/R, which takes precedence over his infobox.", "",
        "Regenerate from the checkout with:", "",
        '```powershell',
        'python data/rosters/build_rosters.py --disc "<your 1.00 game folder>"',
        '```', "",
        "## Club levels", "",
        "| Level | Base | Club group | Clubs in the input |",
        "|---|---:|---|---|",
    ]
    for (level, base, group), names in sorted(club_rows.items(), key=lambda item: (-item[0][1], item[0][2])):
        lines.append(f"| {level} | {base} | {group} | {', '.join(sorted(names, key=str.casefold))} |")
    lines += ["", "The sample treats college clubs as other (59). The snapshot lists no college club.", ""]
    for team, report in zip(rosters["teams"], reports):
        team_players = team["players"]
        hitters = report["hitters"]
        lines += [
            f"## {team['id']} {team['code']}", "",
            f"{len(team_players)} players (5 SP, {21 - hitters} RP, {hitters} hitters).",
            f"Hands sources: {count_hands(Counter(p['hands_source'] for p in team_players))}.", "",
            "| # | Player | Role | Pos | Secondary | B/T | Age | OVR | Level |",
            "|---:|---|---|---|---|---|---:|---:|---|",
        ]
        for player in team_players:
            number = player["no"] if player["no"] is not None else "—"
            sec = ", ".join(player["secondary"]) or "—"
            lines.append(f"| {number} | {player_name(player)} | {player['role']} | {player['pos']} | {sec} "
                         f"| {player['bats']}/{player['throws']} | {player['age']} "
                         f"| {player['ovr']} | {player['level']} |")
        cuts = [f"{player_name(p)} ({p['pos']}, {p['ovr']})" for p in report["cuts"]]
        shifts = ", ".join(report["changes"]) or "none"
        lineup = report["lineup"]
        fielders = ", ".join(f"{pos} {lineup[pos]}" for pos in FIELD if pos in lineup)
        gaps = ", ".join(pos for pos in FIELD if pos not in lineup) or "none"
        duplicates = Counter(p["no"] for p in team_players if p["no"] is not None)
        duplicate_numbers = [str(no) for no, count in duplicates.items() if count > 1]
        lines += ["", f"Cut ({len(cuts)}): {', '.join(cuts)}.", "",
                  f"Position changes vs. rank: {shifts}.", "",
                  f"Defence: {fielders}. Gaps: {gaps}."]
        if report["inferred"]:
            lines += ["", f"Inferred secondaries: {', '.join(report['inferred'])}."]
        if duplicate_numbers:
            lines += ["", f"Duplicate jersey numbers retained: {', '.join(duplicate_numbers)}."]
        lines.append("")
    lines += ["", "## Known limitations (Phase 1)", "",
              "- Two-way players (e.g. Shohei Ohtani) are listed as pitchers only. Setting the game's two-way flag is a Phase 2 item.",
              f"- {total_hands['default']} players have no listed bats/throws in any source and default to R/R."]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disc", required=True, type=Path, help="CUSA43942 1.00 game directory")
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args()
    source = ROOT / "src"
    facts = json.loads((source / "facts.json").read_text(encoding="utf-8"))
    boxes = json.loads((source / "infobox.json").read_text(encoding="utf-8"))
    fetched = (source / "fetched-at.txt").read_text(encoding="utf-8").splitlines()
    clubs = club_table()
    club_rows = defaultdict(set)
    for players in facts["teams"].values():
        for player in players:
            club = player["club"]
            club_rows[clubs[club]].add(club or "(blank)")
    game_hands, disc_hash = disc_hands(args.disc)
    teams, reports = zip(*(build_team(i, code, facts["teams"][code], boxes, clubs, game_hands)
                           for i, code in enumerate(TEAM_CODES)))
    rosters = dict(revision="r2", source=facts["source"], teams=teams)
    report = render_report(rosters, reports, club_rows, fetched, disc_hash)
    (args.output_dir / "rosters-r2.json").write_text(
        json.dumps(rosters, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (args.output_dir / "ROSTERS.md").write_text(report, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
