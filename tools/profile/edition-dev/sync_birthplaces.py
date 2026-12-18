"""Regenerate birthplace codes from local snapshots. Development only.

Pass the 1.00 directory and the roster page wikitext. Only numeric place
selections go into the edition. Runtime never needs either research file.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from edition_paths import RUNTIME as HERE

SOURCE = HERE.parents[2] / "data/rosters/src"
COUNTRY = dict(CUB="Cuba", JPN="Japan", MEX="Mexico", VEN="Venezuela",
               DOM="Dominican Republic", PUR="Puerto Rico", KOR="South Korea",
               TPE="Chinese Taipei", NED="Netherlands", ITA="Italy", CAN="Canada",
               AUS="Australia", PAN="Panama", COL="Colombia", SA="South Africa")

# Additional places for clubs without a birthplace column in the roster snapshot, from each player's own
# Wikipedia infobox (birth_place), read 2026-12-18 with batched API requests. Where Wikipedia has none, other public
# roster/profile pages (MiLB player profiles, Baseball Reference's 2023 roster page) supplied the fact.
# Facts only; the 5 Israel MiLB ids are noted below.
EXTRA = {
    'DOM': {
        'New York': ['Jeimer Candelario'],
        'Florida': ['Manny Machado'],
    },
    'PUR': {
        'South Carolina': ['Emilio Pagán'],
        'North Carolina': ['Duane Underwood Jr.'],
        'New York': ['Nicholas Padilla', 'Marcus Stroman'],
        'Florida': ['MJ Melendez'],
    },
    'PAN': {
        'Florida': ['Matt Hardy'],
    },
    'NED': {
        'Curacao': ['Kenley Jansen', 'J. C. Sulbaran', 'Jair Jurrjens', 'Kevin Kelly', 'Jonathan Schoop', 'Juremi Profar', 'Wladimir Balentien', 'Roger Bernadina', 'Jurickson Profar', 'Wendell Floranus'],
        'Aruba': ['Antwone Kelly', 'Chadwick Tromp', 'Xander Bogaerts', 'Eric Méndez', 'Ryan Huntington', 'Sicnarf Loopstok', 'Ray-Patrick Didder'],
        'New York': ['Richie Palacios', 'Joshua Palacios'],
        'Florida': ['Derek West'],
        'Tennessee': ['Zander Wiel'],
        'Oklahoma': ['Jaydenn Estanista'],
    },
    'ITA': {
        'California': ['Andre Pallante', 'Brett Sullivan', 'David Fletcher', 'Dominic Fletcher', 'Miles Mastrobuoni', 'Dominic Miroglio'],
        'New York': ['Matt Festa', 'Joe La Sorsa', 'Stephen Woods Jr.', 'John Valente', 'Vincenzo Aiello', 'Vito Friscia'],
        'Illinois': ['Joey Marciano', 'Nicky Lopez', 'Glenn Albanese Jr.'],
        'North Carolina': ['Mitchell Stumpo'],
        'Arizona': ['Vinny Nittoli'],
        'Virginia': ['Vinnie Pasquantino'],
        'Massachusetts': ['Sal Frelick'],
        'Dominican Republic': ['Robel García'],
        'Missouri': ['Ben DeLuzio'],
        'Pennsylvania': ['Brian Marconi'],
        'Florida': ['Jeffrey Passantino'],
        'Colorado': ['Braxton Lorenzini'],
    },
    'ISR': {
        'Dominican Republic': ['Noah Mendlinger'],
        # MiLB player profile ids: Gold 641620, Gross 679863, Federman 679946, Goldfarb 656472, Wielansky 681933.
        'Georgia': ['Brandon Gold'],
        'Arizona': ['Andrew Gross'],
        'Florida': ['Daniel Federman'],
        'Maryland': ['Jakub Goldfarb'],
        'Missouri': ['Michael Wielansky'],
    },
}


def generate(game, wiki):
    binary = (game / "eboot.bin").read_bytes()
    start = binary.index(b"Alaska\0AK\0")
    end = binary.index(b"Virgin Islands\0VIR\0", start)
    labels = binary[start:end].decode("ascii").split("\0")[:-1:2] + ["Virgin Islands"]
    if len(labels) != 113 or labels[67] != "Cuba" or labels[84] != "Japan":
        raise ValueError("unexpected birthplace table")

    def state(text):
        text = text.replace("D.C.", "DC")
        if "[[Miami]]" in text:
            return "Florida"
        return next((s for s in sorted(labels[:51], key=len, reverse=True) if s in text), None)

    facts = json.loads((SOURCE / "facts.json").read_bytes())["teams"]
    boxes = json.loads((SOURCE / "birthplace.json").read_bytes())
    places = {}
    sections = dict(re.findall(r'===<span[^\n]+\{\{bb\|([A-Z]+)\}\}===(.*?)(?=\n===<|\Z)',
                               wiki.read_text(encoding="utf-8"), re.S))
    for team in ("AUS", "JPN", "KOR", "MEX", "COL", "CAN", "USA"):
        table = sections[team].split("\n|}")[0]
        rows = [q for q in table.split("|-") if 'scope="row"' in q]
        for p, row in zip(facts[team], rows, strict=True):
            number = row.split("||")[0].strip().splitlines()[-1].strip("| ")
            if number != p["no"]:
                raise ValueError(f"{team}: roster source order changed")
            place = row.split("||")[-1]
            flag = re.search(r"flagicon\|([^}]+)", place)[1]
            name = p["first"] + " " + p["last"]
            places[team, name] = state(place) if flag == "USA" else COUNTRY.get(flag)
    for entry in boxes.values():
        place = entry["birth_place"]
        if place:
            name = entry["first"] + " " + entry["last"]
            places[entry["team"], name] = state(place) or next(
                (s for s in COUNTRY.values() if s in place), None)
    for team, groups in EXTRA.items():
        for place, names in groups.items():
            for name in names:
                places[team, name] = place

    result = {}
    for t in json.loads((HERE / "rosters-r2.json").read_bytes())["teams"]:
        code = t["code"]
        codes = []
        for p in t["players"]:
            name = p["first"] + " " + p["last"]
            place = places.get((code, name)) or COUNTRY.get(code)
            if not place:
                raise ValueError(f"unresolved birthplace for {code} {name}")
            codes.append(labels.index(place))
        result[code] = codes
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("wiki", type=Path)
    args = parser.parse_args()
    data = generate(args.game, args.wiki)
    lines = [f'  "{team}": {codes}' for team, codes in data.items()]
    payload = ("{\n" + ",\n".join(lines) + "\n}\n").encode()
    recipe = HERE / "recipe.json"
    text = recipe.read_text(encoding="utf-8")
    old = json.loads(text)["birthplaces_sha256"]
    new = hashlib.sha256(payload).hexdigest()
    (HERE / "birthplaces.json").write_bytes(payload)
    if old != new:
        recipe.write_bytes(text.replace(old, new, 1).encode())
