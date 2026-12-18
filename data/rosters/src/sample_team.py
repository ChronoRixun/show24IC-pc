"""Draft one International Classic team: cut to 26, assign positions, rate with our own formula."""
import hashlib, json, sys

facts, code, out = sys.argv[1], sys.argv[2], sys.argv[3]
team = json.load(open(facts, encoding="utf-8"))["teams"][code]

def tier(p):
    c = (p.get("club") or "") + " " + (p.get("league") or "")
    if "(minors)" in c: return ("MLB minors", 62)
    if any(k in c for k in ("Major League Baseball", "Padres", "Angels", "White Sox", "Red Sox", "Rays", "Royals",
                            "Mariners", "Rockies", "Tigers", "Braves", "Guardians", "Cardinals", "Dodgers", "Mets",
                            "Yankees", "Astros", "Brewers", "Twins", "Phillies", "Cubs", "Pirates", "Reds", "Giants",
                            "Athletics", "Orioles", "Blue Jays", "Rangers", "Marlins", "Nationals", "Diamondbacks")) \
            and "Yomiuri" not in c and "farm" not in c:
        return ("MLB", 76)
    if "(farm)" in c: return ("NPB farm", 63)
    if any(k in c for k in ("Dragons", "Hawks", "Fighters", "Eagles", "Lions", "Marines", "Buffaloes", "Carp",
                            "Swallows", "Tigers", "BayStars", "Nippon Professional")): return ("NPB", 71)
    if any(k in c for k in ("KBO", "Monkeys", "Brothers", "Guardians", "Dragons", "7-Eleven")): return ("KBO/CPBL", 66)
    if any(k in c for k in ("Leones", "Olmecas", "Piratas", "Saraperos", "Toros", "Tigres", "Aguilas", "Águilas",
                            "Gigantes", "Estrellas")): return ("Mexican/Caribbean pro", 64)
    if any(k in c for k in ("Cocodrilos", "Indios de Guant", "Ganaderos", "Cazadores", "Elefantes")):
        return ("Cuban National Series", 63)
    if "Free Agent" in c or not c.strip(): return ("free agent", 60)
    return ("independent/other", 59)

def age(p):
    y, m, d = map(int, p["born"].split("-"))
    return 2023 - y - ((m, d) > (3, 8))

def age_adj(a):
    return -4 if a < 23 else -2 if a < 25 else 0 if a <= 31 else -2 if a <= 34 else -5

def jitter(p, salt, span):
    h = int(hashlib.sha256((p["first"] + " " + p["last"] + salt).encode()).hexdigest(), 16)
    return h % (2 * span + 1) - span

for p in team:
    p["tier"], base = tier(p)
    p["age"] = age(p)
    p["ovr"] = max(45, min(85, base + age_adj(p["age"]) + jitter(p, "ovr", 2)))

pitchers = sorted([p for p in team if p["pos"] == "P"], key=lambda p: -p["ovr"])
hitters = sorted([p for p in team if p["pos"] != "P"], key=lambda p: -p["ovr"])
pitchers = pitchers[:13]
cs = [p for p in hitters if p["pos"] == "C"][:2]
rest = [p for p in hitters if p not in cs][:11]
squad_h = cs + rest
for i, p in enumerate(pitchers):
    p["role"] = "SP" if i < 5 else "RP"
infield, outfield = iter(["SS", "2B", "3B", "1B"]), iter(["CF", "RF", "LF"])
for p in sorted(rest, key=lambda p: -p["ovr"]):
    p["role"] = next(infield, "UT-IF") if p["pos"] == "IF" else next(outfield, "UT-OF") if p["pos"] == "OF" else p["pos"]
for p in cs: p["role"] = "C"
cut = [p for p in team if p not in pitchers + squad_h]

lines = [f"| # | Player | Role | B/T | Age | Level (from club) | OVR |", "|---|---|---|---|---|---|---|"]
for p in pitchers + squad_h:
    bt = f"{p['bats'] or '?'}/{p['throws'] or '?'}"
    lines.append(f"| {p['no']} | {p['first']} {p['last']} | {p['role']} | {bt} | {p['age']} | {p['tier']} | {p['ovr']} |")
lines.append("")
lines.append("Cut to reach 26: " + ", ".join(f"{p['first']} {p['last']} ({p['pos']}, {p['ovr']})" for p in cut))
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
