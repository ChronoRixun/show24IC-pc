"""Look of the knockout tournament: our own round logos, grass and jersey marks and result sentences.

Every picture keeps its size and format in the player's own
1.00 files, so the game reads them as before. All pictures in cup/ are original drawings.
"""
import hashlib
import json
from pathlib import Path
import re
import struct

import texbank

HERE = Path(__file__).resolve().parent
BANKS = {  # game file: SHA-256 of the 1.00 original
    "PS4/UI/GAME/PRES/PRESOSDS2.LANG_EN":
        "8818e1ca7b6de76880bbd53d2e33b1977bfb11cc46193fd741ec71b49b85ad7c",
    "PS4/UI/GAME/PRES/PRESOSDS1.LANG_EN":
        "094d752a989ff18463bb43edfce0d1b7dbc3ae26941e96d6f8434f8a630bae9f",
    "PS4/UI/GAME/THEME1.LANG_EN":
        "50e4ac9d44ed2ffa86cf61610a26b8e75e0474d4af0ef76ccb4d3b0c1a77a55f",
    "PS4/UI/FRONTEND/FRONTEND.TEX":
        "2382ed6daf941a951e472629116c6605cda7706b634412e87046b278a57f337f",
    "PS4/UI/FRONTEND/FRONTEND.TEX_SMALL":
        "c8b88fbf35a8181ced8a0df2199cae193d54a11402e631f4fa6c187b8789808e",
    "PS4/UI/GAME/THEME1.TEX":
        "4b737fe29228fa2264a79ac9ec4de81eed7709dd4857de52ee26f73048bd170a",
    "PS4/UI/GAME/THEME1.TEX_SMALL":
        "731016aeecedcfa5cc8c4dd2dc083cd79dc58a722da7a69347c73d1385202e40",
    "PS4/UI/GAME/PRES/PRESOSDS1.TEX":
        "542f10bf00dc2366d9ba5694503fc21cce2f6db5cff116c1fa832320119c0d10",
    "PS4/UI/GAME/PRES/PRESOSDS1.TEX_SMALL":
        "03a8baccf0d85c0cc8b441b43550de3a1b6da038d57dc0637640245df3100672",
    "PS4/UI/GAME/PRES/PRESOSDS2.TEX":
        "c10f7043759075f2540fb3bd8eca0ece85b146091ebce276e6ade4c92a313aa9",
    "PS4/UI/GAME/PRES/PRESOSDS2.TEX_SMALL":
        "cbf772987f51c0c36b618be4087633bee3985c22a90fe0e9112ff05822be072f",
    "PS4/UI/ART/TEXTURES/SPECIALTYLOGOS.TEX":
        "440b0216407478cd043773dac3654fe17a530d4a8e21980991603958d83a2625",
    "PS4/UI/ART/TEXTURES/SPECIALTYLOGOSNORMALMAP.TEX":
        "87d7a7c204a107e85113310d9b8e42a898affcf8b7f41ffcc4847d67d76504f7",
    "PS4/UI/ART/TEXTURES/LEAGUELOGOS.TEX":
        "46335b1f396fe45c9f5d4194bc63131b79b3897398ac3fb5106303e7557cf7f0",
    "PS4/UI/ART/TEXTURES/LEAGUELOGOS.TEX_SMALL":
        "019ffca89b67f662d7bdf4435431c75725ef57673bcdd8546e68ed7f1ff6fb17",
    "PS4/UI/ART/TEXTURES/LOGO1.TEX":
        "dcce64be3cab165acde057f8a1cf1fda88c0b00ee1441e57b34f4b8b9b85201e",
    "PS4/UI/ART/TEXTURES/LOGO1.TEX_SMALL":
        "e7b655d6bfabbed7c6014d10ea26aa4e062f1fe8517cfe086081e99ec574136f",
    "PS4/UI/ART/TEXTURES/LOGO2.TEX":
        "50a2c7e0596375b4bf74840ec9c4c61ee043b6197a9a162c7241549abec08ac7",
    "PS4/UI/ART/TEXTURES/LOGO2.TEX_SMALL":
        "f6cbc4c9ac1f450066eee8891b02c107689d2791a6cc4fbc54192c93740fc5ed",
    "PS4/UI/ART/TEXTURES/LOGO3.TEX":
        "ddd56e3b528d0ac00e542e5bdef1576c6f3fedccc7a6f2f6f7c3cf92ba54388f",
    "PS4/UI/ART/TEXTURES/LOGO3.TEX_SMALL":
        "be19c1c15aef74edd5a699955c7840cd3d0b84d435c572cbe8b5290638cee636",
    "PS4/UI/ART/TEXTURES/LOGO4.TEX":
        "7048c749127f8e3e715df0764deb9b476a78b8e15d84a8bc3ec2496af767e155",
    "PS4/UI/ART/TEXTURES/LOGO4.TEX_SMALL":
        "01f4e4f7bdabb5ffe4bb983a88d3d0e5b1d3499d459699170bcfd26484fa8643",
    "PS4/UI/ART/TEXTURES/LOGO5.TEX":
        "d24a2e578f9748de7098360e8681b26f6def2a10cb65b88a8948b0150fee3e9f",
    "PS4/UI/ART/TEXTURES/LOGO5.TEX_SMALL":
        "f7b026c6a12c5034402e3cd04c943c23c372ff94947baa5c9bd7e9da658cce1b",
    "PS4/UI/ART/TEXTURES/LOGONORMALMAP3.TEX":
        "48fed12f43f9f5d4f7a5b614740b40c590ab866b67284383168c3567319514d3",
    "PS4/UI/ART/TEXTURES/LOGONORMALMAP3.TEX_SMALL":
        "2fdde38eecc4ddf9610b79cf90a802fdcc2b2a456cb296b2c9e986f30ebd2ddd",
    "PS4/UI/ART/TEXTURES/LOGONORMALMAP5.TEX":
        "439093a069b7ddc9db3d70ea5e317508f0b5d2d590b6c069d45f63ba09d1d2bd",
    "PS4/UI/ART/TEXTURES/LOGONORMALMAP5.TEX_SMALL":
        "d779d805999c2c98f6df882c68a3f124f5bc1c03b3ccfc09e5ede4ba8b927460",
    "PS4/STADIUMS/COMMON/SCOREBOARD/SCOREBOARDIMAGES.TEX":
        "457415b66cf27c78767211a8eb4ccb57c14186162ef2eb57e45bc3fffb61cc92",
    "PS4/STADIUMS/PROPS/TROPHY_WS.TEX":
        "85303e26f78659f17400f7a9ce5ca741d4fe078b181c76045e23cc5e2f2ec977",
    "PS4/STADIUMS/PROPS/TROPHY_WS.0.PS4":
        "bd89ec746714762b56335b55c3d099eedeed22f000b9c6ac0088a463068bb5d9",
    "PS4/STADIUMS/PROPS/WS_PODIUM.TEX":
        "8b4cbb2ecfa8136a77a51323292f462f62ca3acc646b0ec4da0b3dbaf4d813cc",
    "PS4/STADIUMS/COMMON/FIELDLOGOS.TEX":
        "dbb839c3d90d3b2400d2dc68ef2b049da2a1c8ac13ecc12a15c2bd4399f419cf",
    "PS4/CHARACTERS/MASTERFILES/PLAYERTEXTURES.TEX":
        "82f6b46c885b6ce725a8dc1120c85207db16a958b8d70bb313edc933221d8ab4",
    "PS4/CHARACTERS/MASTERFILES/PLAYERTEXTURES.TEX_SMALL":
        "2ed6fc9123fc3da53a7d449380dd3ff6ad0a298803faae884be52741633fd830",
    "PS4/UI/DISPLAYTEXT/FRONTEND.PS4_EN":
        "08ec240c6c082f45c0bf01236e33080991e7a3a2da01d04872f9e85044722d8b",
    "PS4/UI/OPTIONS.PS4_EN":
        "a02a97b62ea98069449e0a64791d939bc8d7a2fab9c2946d1950c7474275adc7",
    "PS4/UI/DISPLAYTEXT/COMMON.PS4_EN":
        "37bffc7e86bd0174d99ea5df9737fb51d3c88e9f413dd9fe4b67131df029f51a",
}
SPORT = "PS4/CHARACTERS/MASTERFILES/PLAYERTEXTURES.TEX"
GRASS = "PS4/STADIUMS/COMMON/FIELDLOGOS.TEX"
TABLE = "PS4/STADIUMS/PROPS/WS_PODIUM.TEX"
# The celebration scenes take prop 130655, Trophy_WS. WS_TROPHY next to it is not in any of them.
TROPHY = "PS4/STADIUMS/PROPS/TROPHY_WS.TEX"
SHAPE = "PS4/STADIUMS/PROPS/TROPHY_WS.0.PS4"
FORMATS = {texbank.BC1: "bc1", texbank.BC3: "bc3", texbank.BC7: "bc7"}
ROUNDS = {"wildcard": "round1", "wildcard_american": "round1", "wildcard_national": "round1",
          "alds": "quarterfinals", "nlds": "quarterfinals", "alcs": "semifinals", "nlcs": "semifinals",
          "worldseries": "final", "postseason": "tournament"}
ROUND = re.compile("(" + "|".join(sorted(ROUNDS, key=len, reverse=True)) + r")(?:_(?:128|256|512))?(_dark)?(_n)?")
LEAGUE = re.compile(r"(?:logo[1-5]_[an]l|american_league|national_league)(_n)?")
SINGLE = {"worldseriestext_512": "strip-final", "postseason_horizontal_512": "strip-tournament",
          # A trophy picture that stands in front of the champions' team photo.
          "pattern_worldseries_1024": "blank", "pattern_worldseries_1024_n": "flat",
          "worldseries_trophy_background": "background", "playoffs_trophy": "trophy"}
CHEST = {"postseason-color": "patch", "worldseries-color": "patch",
         "postseason-normal": "patch-flat", "worldseries-normal": "patch-flat"}
# The sign on the table where the trophy is handed over.
SIGN = {"ws_signlogo_basecolor": "sign", "ws_signlogo_roughness": "sign-rough",
        "ws_signlogo_ao": "sign-ao", "ws_signlogo_normal": "sign-flat"}
# Our cup's surface. The 8x8 picture says which swatches are metal.
CUP = {"ws_trophy-color_ps4": "cup-color", "ws_trophy-spec_ps4_roughness": "cup-rough", "ws_trophy-normal": "sign-flat",
       "gray_100": "cup-metal", "b3c11726-ambientocclusion": "sign-ao"}
# The model file: points in three tables, then the triangles. Counts and places stay, so its description fits.
POINTS, CORNERS = 3258, 8424
TABLES = ((512, POINTS * 20), (82944, POINTS * 16), (135168, POINTS * 12), (66048, CORNERS * 2))
# Every text keeps its place: the game finds them by position. In DISPLAYTEXT a shorter one simply ends earlier, so no
# gap shows where it is put into a sentence. In OPTIONS the way they are found is not known: filled with spaces.
TEXTS = {
    "PS4/UI/DISPLAYTEXT/FRONTEND.PS4_EN": (
        ("The %1 have defeated the %2 in the %3 World Series. Do you wish to exit the mode?",
         "%1 beat %2 in the %3 Final. Do you wish to exit the mode?"),
        ("The %1 have defeated the %2 in the %3 World Series.", "%1 beat %2 in the %3 Final."),
        ("End of Postseason", "The Champion"),
        ("ADVANCE TO OFFSEASON", "END TOURNAMENT"),
        ("VIEW ORGANIZATION'S GAMES", "YOUR TEAM'S GAME"),
        ("VIEW TODAY'S GAMES", "ALL GAMES THIS DAY"),
        ("The %1 have won the %2! Do you wish to exit the mode?", "%1 won the %2! Do you wish to exit the mode?"),
        ("The %1 have won the %2!", "%1 won the %2!"),
        ("The %1 have won the %2 and will be taking on the %3 in the %4!", "%1 won the %2 and will be taking on %3 in the %4!"),
        ("The %1 have won the %2 and will be taking on the %3 or the %4 in the %5!",
         "%1 won the %2 and will be taking on %3 or %4 in the %5!"),
    ),
    "PS4/UI/DISPLAYTEXT/COMMON.PS4_EN": (
        ("The %1 have defeated the %2 %3-%4.", "%1 beat %2 %3-%4."),
        ("AL Wild Card", "First Round"),
        ("NL Wild Card", "First Round"),
        ("American League^e^ Wild Card", "First Round"),
        ("National League^e^ Wild Card", "First Round"),
        ("AL Division Series", "Quarterfinals"), ("ALDS", "QF"), ("American League Division Series^e^", "Quarterfinals"),
        ("NL Division Series", "Quarterfinals"), ("NLDS", "QF"), ("National League Division Series^e^", "Quarterfinals"),
        ("AL Championship Series", "Semifinals"), ("ALCS", "SF"), ("American League Championship Series^e^", "Semifinals"),
        ("NL Championship Series", "Semifinals"), ("NLCS", "SF"), ("National League Championship Series^e^", "Semifinals"),
        ("World Series", "Final"), ("World Series^e^", "Final"),
        ("Team made the Postseason^e^", "Reached the Tournament"),
        ("Won Division Series", "Won Quarterfinal"), ("Won the Division Series", "Won the Quarterfinal"),
        ("Won Championship Series", "Won Semifinal"),
        ("Won World Series", "Won the Final"), ("Won the World Series", "Won the Final"),
        ("World Series MVP", "MVP of the Final"), ("Won World Series MVP", "MVP of the Final"),
        ("Postseason^e^ MVP", "Tournament MVP"), ("Won Postseason^e^ MVP", "Won Tournament MVP"),
        ("The Postseason^e^ MVP award is given to the individual in each league who contributes the most to their team's "
         "success during the Postseason^e^.",
         "The Tournament MVP award is given to the player who contributes the most to their team's success."),
        ("This award is given to the player who contributes the most to their team's success in the World Series. Only one "
         "player in the history of the World Series has ever received the award while being on the losing team.",
         "This award is given to the player who contributes the most to their team's success in the Final."),
    ),
    "PS4/UI/OPTIONS.PS4_EN": (
        ("Division Series Length", "Quarterfinals Length"),
        ("Set your desired Division Series length.", "Set your desired Quarterfinals length."),
        ("Championship Series Length", "Semifinals Length"),
        ("Set your desired Championship Series length.", "Set your desired Semifinals length."),
        ("World Series Length", "Final Length"),
        ("Set your desired World Series length.", "Set your desired Final length."),
    ),
}
TWICE = ("AL Wild Card", "NL Wild Card", "World Series MVP")


def picture(path, name):
    """The drawing for one texture of a bank, or None if it stays."""
    if path == SPORT:
        return CHEST.get(name)
    if path == TABLE:
        return SIGN.get(name)
    if path == TROPHY:
        return CUP.get(name)
    if path == GRASS:
        root = name[:-2] if name.endswith("_c") else name
        return "grass-" + ROUNDS[root] if root in ROUNDS else None
    if name in SINGLE:
        return SINGLE[name]
    match = ROUND.fullmatch(name)
    if match:
        return "flat" if match[3] else ROUNDS[match[1]]
    match = LEAGUE.fullmatch(name)
    if match:
        return "flat" if match[1] else "tournament"
    return None


def key(drawing, width, height, fmt, mips):
    return f"{drawing}_{width}x{height}_{mips}.{FORMATS[fmt]}"


def directory(data):
    """Name -> (record, width, height, format, mips, size, small size). Other formats are only copied."""
    if len(data) < 48 or data[:8] != b"TXSTPS4\0":
        raise ValueError("invalid texture header")
    version, stored, unpacked, count, surfaces = struct.unpack_from("<5I", data, 8)
    base = len(data) - stored
    if version != 8 or not count or base != 48 + count * 208 + surfaces * 32:
        raise ValueError("unsupported texture directory")
    entries, end, total = {}, 0, 0
    for i in range(count):
        at = 48 + i * 208
        name = data[at:at + 64].split(b"\0", 1)[0].decode("ascii")
        rel, size, length = struct.unpack_from("<III", data, at + 0xa8)
        fmt, width, height = struct.unpack_from("<HHH", data, at + 0xbc)
        if rel != end or not length or rel + length > stored:
            raise ValueError(f"{name}: invalid block range")
        end += (length + 15) & ~15
        total += size
        entries[name if name not in entries else f"{name}#{i}"] = (
            i, width, height, fmt, data[at + 0xc6], size, (data[at + 0xc8], data[at + 0xc9]))
    if end != stored or total != unpacked:
        raise ValueError("texture bank size mismatch")
    return entries


def slots(path, data, small):
    """Texture name -> payload file. small: the companion file with one tiny picture per texture."""
    result = {}
    for name, (_, width, height, fmt, mips, _, tiny) in directory(data).items():
        drawing = picture(path, name.split("#")[0])
        if drawing is None:
            continue
        if fmt not in FORMATS:
            raise ValueError(f"{name}: unexpected format {fmt:#x}")
        result[name] = key(drawing, *tiny, fmt, 1) if small else key(drawing, width, height, fmt, mips)
    if not result:
        raise ValueError(f"{path}: nothing to replace")
    return result


def rewrite(data, replacements, cache):
    entries = directory(data)
    base = len(data) - struct.unpack_from("<I", data, 12)[0]
    out = bytearray(data[:base])
    for name, (i, *_, size, _) in entries.items():
        at = 48 + i * 208
        rel, _, length = struct.unpack_from("<III", data, at + 0xa8)
        block = data[base + rel:base + rel + length]
        if name in replacements:
            pixels = replacements[name]
            if len(pixels) != size:
                raise ValueError(f"{name}: wrong payload length")
            if pixels not in cache:
                cache[pixels] = texbank.compress(pixels)
                if texbank.decompress(cache[pixels], size) != pixels:
                    raise ValueError(f"{name}: compression failed")
            block = cache[pixels]
        struct.pack_into("<I", out, at + 0x50, len(block))
        struct.pack_into("<III", out, at + 0xa8, len(out) - base, size, len(block))
        out += block + bytes(-len(block) % 16)
    struct.pack_into("<I", out, 12, len(out) - base)
    result = bytes(out)
    if [(k, v) for k, v in directory(result).items()] != [(k, v) for k, v in entries.items()]:
        raise ValueError("the rewritten bank has another directory")
    return result


def rewrite_small(data, bank, replacements):
    entries = directory(bank)
    if len(data) != len(entries) * texbank.RECORD:
        raise ValueError("wrong companion file size")
    out = bytearray(data)
    for name, pixels in replacements.items():
        if len(pixels) != texbank.RECORD:
            raise ValueError(f"{name}: invalid companion record")
        at = entries[name][0] * texbank.RECORD
        out[at:at + texbank.RECORD] = pixels
    return bytes(out)


def edit_shape(data, shape):
    """Our cup's points and triangles in the places of the old ones, nothing else."""
    if len(shape) != sum(size for _, size in TABLES):
        raise ValueError("tournament cup: wrong size")
    if struct.unpack_from("<8sI", data, 496) != (b"VOID_VBO", POINTS) or struct.unpack_from("<8sI", data, 66032) != (b"VOID_EBO", CORNERS):
        raise ValueError(f"{SHAPE}: unexpected layout")
    out, at = bytearray(data), 0
    for start, size in TABLES:
        out[start:start + size] = shape[at:at + size]
        at += size
    return bytes(out)


# The engine runs the tournament when this file is there. A mod pack can bring its own.
LIST = "FRONTEND/EDITION/TOURNAMENT.TXT"
TEAMS = (1, 3, 2, 0, 5, 7, 6, 4, 9, 14, 10, 11)
LIST_TEXT = """# The 12 teams of the tournament, by their number from 0 to 15.
# First six: the left half of the bracket, seeds 1 to 6. Last six: the right half. Every team once.
{}
{}
""".format(*(", ".join(map(str, half)) for half in (TEAMS[:6], TEAMS[6:])))

# What is at stake, shown before a game. Lines about a race over a season stay: there is no season here.
STAKES = {
    "Win to avoid 0-3 World Series deficit!": "Win to avoid 0-3 deficit in the final!",
    "Open Wild Card Series with a win!": "Open Round 1 with a win!",
    "Win to avoid being swept in ALCS!": "Win to avoid a semifinal sweep!",
    "Win to avoid being swept in NLCS!": "Win to avoid a semifinal sweep!",
    "Sweep NLCS & Advance to World Series!": "Sweep & Advance to the Final!",
    "Sweep ALCS & Advance to World Series!": "Sweep & Advance to the Final!",
    "Win to remain alive in ALDS!": "Win to survive quarterfinal!",
    "Win to remain alive in NLDS!": "Win to survive quarterfinal!",
    "Win to remain alive in ALCS!": "Win to survive semifinal!",
    "Win to remain alive in NLCS!": "Win to survive semifinal!",
    "Win to even up World Series at 1-1!": "Win to even up the final at 1-1!",
    "Win to even up the ALCS at 2-2!": "Win to even semifinal at 2-2!",
    "Win to even up the NLCS at 2-2!": "Win to even semifinal at 2-2!",
    "Win to force a decisive Wild Card game 3!": "Win to force a decisive game 3!",
    "Punch your ticket to the Division Series with a win!": "Punch your ticket to the quarterfinals with a win!",
    "Win to claim World Series Championship!": "Win to claim the championship!",
    "Win to remain alive in Division Series!": "Win to stay alive in the quarterfinal!",
    "Win to even Division Series at 1-1!": "Win to even quarterfinal at 1-1!",
    "Sweep the Wild Card series and advance!": "Sweep Round 1 and advance!",
    "Win to force World Series Game 7!": "Win to force Game 7 of the final!",
    "Win to force World Series^n^Game 7!": "Win to force^n^Game 7!",
    "Win to grab 2-1 edge in World Series!": "Win to grab 2-1 edge in the final!",
    "Win to advance to ALCS!": "Win to make semifinals!",
    "Win to advance to NLCS!": "Win to make semifinals!",
    "Win to stay alive in the World Series!": "Win to stay alive in the final!",
    "Win Game 1 of World Series!": "Win Game 1 of the final!",
    "Win to take 1st game of ALCS!": "Win to take semifinal lead!",
    "Win to take 1st game of NLCS!": "Win to take semifinal lead!",
    "Win to take 2-0 World Series lead!": "Win to take 2-0 lead in final!",
    "POSTSEASON PICTURE": "TOURNAMENT PICTURE", "POSTSEASON^e^ BRACKET": "TOURNAMENT BRACKET",
    "WILD CARD": "ROUND 1", "^d0^^n^^f9^^s50^WILD CARD": "^d0^^n^^f9^^s50^ROUND 1",
}
# Words in the broadcast graphics: the band at the edge of the picture and what runs through it. How often each file has them.
OSD2 = "PS4/UI/GAME/PRES/PRESOSDS2.LANG_EN"
BANDS = {"PS4/UI/GAME/PRES/PRESOSDS1.LANG_EN": 11, "PS4/UI/GAME/THEME1.LANG_EN": 2}
WORDS = ((b"WORLD SERIES", b"THE FINAL"), (b"POSTSEASON^e^", b"TOURNAMENT"), (b"POSTSEASON", b"TOURNAMENT"), (b"WILD CARD", b"ROUND 1"))


def edit_bands(path, data):
    """Every text has a pointer of its own, so a shorter one just ends earlier. A row of repeats stays as long as it was."""
    out, count = bytearray(data), 0
    for m in re.finditer(rb"(?<=\0)[ -~]*(?:WORLD SERIES|POSTSEASON|WILD CARD)[ -~]*(?=\0)", data):
        old = new = m.group()
        for word, ours in WORDS:
            new = new.replace(word, ours)
        unit = b"THE FINAL " if b"FINAL" in new else b"TOURNAMENT "
        if new.count(unit.strip()) > 4:  # a long row: fill it up again
            new = unit * (len(old) // len(unit))
        if len(new) > len(old):
            raise ValueError(f"{path}: the new text does not fit")
        out[m.start():m.end()] = new.ljust(len(old), b"\0")
        count += 1
    if count != BANDS[path]:
        raise ValueError(f"{path}: {count} texts instead of {BANDS[path]}")
    return bytes(out)


def edit_stakes(data):
    out, seen = bytearray(data), set()
    for m in re.finditer(rb"(?<=\0)[ -~]+(?=\0)", data):
        old = m.group().decode("ascii")
        if old in STAKES:
            if len(STAKES[old]) > len(old):
                raise ValueError(f"{OSD2}: the new text does not fit")
            out[m.start():m.end()] = STAKES[old].encode("ascii").ljust(len(old), b"\0")
            seen.add(old)
    if seen != set(STAKES):
        raise ValueError(f"{OSD2}: text not found as expected")
    return bytes(out)


def edit_texts(path, data):
    fill = b"\0" if "/DISPLAYTEXT/" in path else b" "
    for old, new in TEXTS[path]:
        before, after = old.encode("ascii"), new.encode("ascii")
        if len(after) > len(before) or re.findall("%[0-9]", old) != re.findall("%[0-9]", new):
            raise ValueError(f"{path}: the new text does not fit")
        if data.count(b"\0" + before + b"\0") != (2 if old in TWICE else 1):
            raise ValueError(f"{path}: text not found as expected")
        data = data.replace(b"\0" + before + b"\0", b"\0" + after.ljust(len(before), fill) + b"\0")
    return data


def load_art():
    folder = HERE / "cup"
    art = {}
    for name, expected in json.loads((folder / "manifest.json").read_text(encoding="utf-8")).items():
        if name != "cup.shape" and not re.fullmatch(r"[a-z0-9-]+_\d+x\d+_\d+\.bc[137]", name):
            raise ValueError(f"tournament art: invalid file name {name!r}")
        data = (folder / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"tournament art: incorrect hash for {name}")
        art[name] = data
    return art


def build(game, outputs):
    """Edit on top of the edition's own files. Returns the changed files and the originals they came from."""
    art, used, cache, changed, base = load_art(), set(), {}, {}, {}
    original = {}
    for path, expected in BANKS.items():
        data = game.joinpath(*path.split("/")).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"game file {path} is not the MLB The Show 24 1.00 original")
        base[path] = expected
        original[path] = data
    for path, data in original.items():
        current = outputs.get(path, data)
        if path == OSD2:
            changed[path] = edit_stakes(current)
            continue
        if path in BANDS:
            changed[path] = edit_bands(path, current)
            continue
        if path in TEXTS:
            changed[path] = edit_texts(path, current)
            continue
        if path == SHAPE:
            changed[path] = edit_shape(current, art["cup.shape"])
            used.add("cup.shape")
            continue
        small = path.endswith("_SMALL")
        bank = original[path[:-6]] if small else data
        wanted = slots(path[:-6] if small else path, bank, small)
        used.update(wanted.values())
        pixels = {name: art[file] for name, file in wanted.items()}
        changed[path] = rewrite_small(current, bank, pixels) if small else rewrite(current, pixels, cache)
    if used != set(art):
        raise ValueError("tournament art: files and pictures do not match")
    if LIST in outputs:
        raise ValueError("tournament: the list of teams is there already")
    changed[LIST] = LIST_TEXT.encode("ascii")
    return changed, base
