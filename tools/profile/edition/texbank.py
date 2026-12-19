"""Read and repack PS4 logo and uniform mip chains with the standard library."""
import re
import struct
from dataclasses import dataclass

LOGO = "PS4/UI/ART/TEXTURES/LOGO1.TEX"
SMALL = LOGO + "_SMALL"
SCORE = "PS4/STADIUMS/COMMON/SCOREBOARD/SCOREBOARDIMAGES.TEX"
CLUBS = "bal bos nyy tb tor cws cle det kc min hou laa oak sea tex atl".split()
RECORD = 1024
BC1, BC3, BC7 = 0x0d, 7, 0x16
CLUB_IMAGE = re.compile(r"(logo[1-5]|network_icon|regional_logo|stroke_logo)_([a-z]+)(?:_cc)?(_n)?")


def decompress(block, size):
    """Decode one raw LZ4 block with an exact output bound."""
    out = bytearray()
    pos = 0

    def length(n):
        nonlocal pos
        if n == 15:
            while True:
                if pos >= len(block):
                    raise ValueError("truncated LZ4 length")
                extra = block[pos]
                pos += 1
                n += extra
                if extra != 255:
                    break
        return n

    while pos < len(block):
        token = block[pos]
        pos += 1
        count = length(token >> 4)
        if pos + count > len(block) or len(out) + count > size:
            raise ValueError("invalid LZ4 literals")
        out.extend(block[pos:pos + count])
        pos += count
        if pos == len(block):
            if len(out) == size:
                return bytes(out)
            break
        if pos + 2 > len(block):
            raise ValueError("truncated LZ4 distance")
        distance = struct.unpack_from("<H", block, pos)[0]
        pos += 2
        count = 4 + length(token & 15)
        if not 0 < distance <= len(out) or len(out) + count > size:
            raise ValueError("invalid LZ4 match")
        # Overlapping matches repeat the preceding 'distance' bytes.
        start = len(out) - distance
        pattern = out[start:start + count]
        out.extend((pattern * ((count + distance - 1) // distance))[:count])
    raise ValueError("wrong LZ4 output length")


def compress(data):
    """Greedy LZ4 with a single previous position for each four-byte prefix."""
    out = bytearray()
    seen = {}
    pos = anchor = 0

    def extension(n):
        if n >= 15:
            runs, rest = divmod(n - 15, 255)
            out.extend(b"\xff" * runs)
            out.append(rest)

    def literals(end, match):
        n = end - anchor
        out.append((min(n, 15) << 4) | min(match, 15))
        extension(n)
        out.extend(data[anchor:end])

    # A match must start at least 12 bytes from EOF and leave 5 literals.
    while pos <= len(data) - 12:
        key = data[pos:pos + 4]
        prev = seen.get(key)
        seen[key] = pos
        if prev is None or pos - prev > 65535:
            pos += 1
            continue
        n = 4
        while pos + n < len(data) - 5 and data[prev + n] == data[pos + n]:
            n += 1
        literals(pos, n - 4)
        out.extend(struct.pack("<H", pos - prev))
        extension(n - 4)
        pos += n
        anchor = pos
    literals(len(data), 0)
    return bytes(out)


@dataclass(frozen=True)
class Level:
    offset: int
    size: int
    width: int
    height: int
    padded_width: int
    padded_height: int


@dataclass(frozen=True)
class Entry:
    index: int
    width: int
    height: int
    mips: int
    format_id: int
    size: int
    block: bytes
    small_width: int
    small_height: int
    levels: tuple

    @property
    def descriptor(self):
        return 48 + 208 * self.index

    def pixels(self):
        return decompress(self.block, self.size)


def parse(data):
    """Validate the directory and every surface before reading pixel blocks."""
    if len(data) < 48 or data[:8] != b"TXSTPS4\0":
        raise ValueError("invalid texture header")
    version, stored, unpacked, count, surfaces = struct.unpack_from("<5I", data, 8)
    base = len(data) - stored
    surf = 48 + count * 208
    if version != 8 or not count or surfaces < count or base != surf + surfaces * 32:
        raise ValueError("unsupported texture directory")
    entries = {}
    offset = total = 0
    for i in range(count):
        desc = 48 + i * 208
        name = data[desc:desc + 64].split(b"\0", 1)[0].decode("ascii")
        # CHW and the broadcast libraries repeat unrelated primitives.
        # Keep every record in physical order. Club slots must be unambiguous.
        if name in entries and not CLUB_IMAGE.fullmatch(name):
            name = f"{name}#{i}"
        if not name or name in entries:
            raise ValueError(f"missing or duplicate texture name at {i}")
        rel, size, length = struct.unpack_from("<III", data, desc + 0xa8)
        fmt, w, h = struct.unpack_from("<HHH", data, desc + 0xbc)
        mips = data[desc + 0xc6]
        palette = fmt == 2 and name == "colorpalette" and (w, h, mips) == (32, 1, 1)
        if (not w or not h or not 1 <= mips <= max(w, h).bit_length()
                or data[desc + 0x6b] != mips or surf + mips * 32 > base
                or (not palette and fmt not in (BC1, BC7, BC3))
                or struct.unpack_from("<I", data, desc + 0x44)[0] != size
                or struct.unpack_from("<I", data, desc + 0x50)[0] != length):
            raise ValueError(f"{name}: inconsistent or unsupported surface")
        levels = []
        cursor = 0
        for mip in range(mips):
            mw, mh = max(1, w >> mip), max(1, h >> mip)
            pw, ph = (mw + 31) & ~31, (mh + 31) & ~31
            if palette:
                pw, ph, length_bytes = 32, 8, 1024
            else:
                length_bytes = pw * ph // (2 if fmt == BC1 else 1)
            expected = (cursor, length_bytes, mw, mh, 1, 1, pw, ph, length_bytes, 13, 0)
            if struct.unpack_from("<II6HIII", data, surf) != expected:
                raise ValueError(f"{name}: inconsistent mip {mip}")
            levels.append(Level(cursor, length_bytes, mw, mh, pw, ph))
            cursor += length_bytes
            surf += 32
        if cursor != size:
            raise ValueError(f"{name}: wrong mip chain length")
        if rel != offset or not length or rel + length > stored:
            raise ValueError(f"{name}: invalid block range")
        start = base + rel
        offset += (length + 15) & ~15
        if any(data[start + length:base + offset]):
            raise ValueError(f"{name}: unexpected block padding")
        entries[name] = Entry(i, w, h, mips, fmt, size, data[start:start + length],
                              data[desc + 0xc8], data[desc + 0xc9], tuple(levels))
        total += size
    if surf != base or offset != stored or total != unpacked:
        raise ValueError("texture bank size mismatch")
    return entries


def rewrite(data, replacements, cache=None, *, uniform_palette=False):
    entries = parse(data)
    unknown = replacements.keys() - entries.keys()
    if unknown:
        raise ValueError(f"unknown textures: {sorted(unknown)}")
    base = len(data) - struct.unpack_from("<I", data, 12)[0]
    out = bytearray(data[:base])
    for name, entry in entries.items():
        block = entry.block
        if name in replacements:
            palette = uniform_palette and name == "colorpalette" and entry.format_id == 2
            if not palette and entry.format_id not in (BC1, BC7) and not (entry.format_id == BC3 and entry.mips > 1):
                raise ValueError(f"{name}: copy-only surface")
            pixels = replacements[name]
            if len(pixels) != entry.size:
                raise ValueError(f"{name}: wrong payload length")
            if cache is not None:
                # The same shield can occur in several libraries and variants.
                if pixels not in cache:
                    cache[pixels] = compress(pixels)
                block = cache[pixels]
            elif pixels != entry.pixels():
                block = compress(pixels)
        # Preserve both opaque identity fields and all surface metadata.
        struct.pack_into("<I", out, entry.descriptor + 0x50, len(block))
        struct.pack_into("<III", out, entry.descriptor + 0xa8,
                         len(out) - base, entry.size, len(block))
        out.extend(block)
        out.extend(bytes(-len(block) % 16))
    struct.pack_into("<I", out, 12, len(out) - base)
    result = bytes(out)
    check = parse(result)
    for name, entry in entries.items():
        if name in replacements:
            if check[name].pixels() != replacements[name]:
                raise ValueError(f"{name}: replacement verification failed")
        elif check[name].block != entry.block:
            raise ValueError(f"{name}: original block changed")
    return result


def rewrite_small(data, entries, replacements):
    """The headerless file inherits the parent bank's entry order."""
    if len(data) != len(entries) * RECORD:
        raise ValueError("wrong companion file size")
    out = bytearray(data)
    for name, pixels in replacements.items():
        if name not in entries or len(pixels) != RECORD:
            raise ValueError(f"{name}: invalid companion record")
        start = entries[name].index * RECORD
        out[start:start + RECORD] = pixels
    return bytes(out)


@dataclass(frozen=True)
class Art:
    club: str
    width: int
    height: int
    master: int
    mips: int


def slots(entries, small=False, *, path=""):
    """Map actual directory names to shared art. City Connect uses the same country."""
    result = {}
    for name, entry in entries.items():
        match = CLUB_IMAGE.fullmatch(name)
        if not match or match[2] not in CLUBS:
            continue
        family, club, normal = match.groups()
        w, h = ((entry.small_width, entry.small_height) if small
                else (entry.width, entry.height))
        if entry.format_id != (BC1 if normal else BC7) or entry.mips != 1:
            raise ValueError(f"{name}: unexpected club texture format")
        if normal:
            if w != h or w not in (32, 512, 1024):
                raise ValueError(f"{name}: unsupported normal dimensions")
            key, club, master = f"flat_{w}.bc1", "", 0
        elif family == "logo1" and (w, h) in ((256, 128), (32, 16)):
            key = f"logo1_{club}" + ("_small" if small else "") + ".bc7"
            master = w
        elif family == "logo4" and w == h == 64:
            key, master = f"logo4_{club}.bc7", 64
        elif family == "logo4" and w == h and w in (128, 32):
            # The menu badge is the opaque master, unlike the scoreboard icon.
            key, master = f"badge_{club}_{w}.bc7", 128
        elif family == "network_icon" and w == h == 128:
            # Use a transparent shield instead of the opaque 128 px menu badge.
            key, master = f"shield_{club}_128.bc7", 256
        elif w == h and w in (32, 256, 512, 1024):
            key = f"shield_{club}_{w}.bc7"
            master = min(w, 512)
        else:
            raise ValueError(f"{name}: unsupported club texture dimensions")
        # Mexico has a separate menu shield. These three sizes would otherwise
        # also replace the original stadium and broadcast surfaces.
        if (club == CLUBS[2] and path.startswith("PS4/UI/ART/TEXTURES/") and
                key.startswith("shield_")):
            key = "menu_" + key
        result[name] = (key, Art(club, w, h, master, entry.mips))
    if not result:
        raise ValueError("bank contains no club slots")
    return result
