"""Our own tournament cup as a mesh, drawn from numbers only. Units and size of the prop it stands in for:
foot radius 0.39, height 1.53, so the hands of the scene fit. y is up, the front looks to +z.

Two parts, PAINTED and GOLD. The game's file has one surface for both, coloured by swatches.
"""
import math
import struct

GOLD_PART, PAINTED = 1, 0
# Swatches of the 1024 atlas: name -> centre in UV. The ball has its own square, see ball_uv().
SWATCH = {"forest": (0.0625, 0.0625), "green": (0.1875, 0.0625), "cream": (0.3125, 0.0625), "gold": (0.4375, 0.0625),
          "light": (0.5625, 0.0625), "teal": (0.6875, 0.0625), "bowl": (0.8125, 0.0625)}
BALL = (0.0, 0.5, 1.0, 0.5)  # u, v, width, height


class Mesh:
    def __init__(self):
        self.parts = ([[], []], [[], []])  # (vertices, triangles) for PAINTED and GOLD_PART

    def face(self, part, points, uv, normals=None):
        """A convex polygon, counter-clockwise seen from outside. uv: one swatch or one pair per point."""
        verts, tris = self.parts[part]
        if normals is None:
            normals = [normal(points[0], points[1], points[2])] * len(points)
        pairs = [uv] * len(points) if isinstance(uv, tuple) else uv
        base = len(verts)
        verts.extend(zip(points, normals, pairs))
        tris.extend((base, base + i, base + i + 1) for i in range(1, len(points) - 1))


def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def unit(a):
    n = math.sqrt(dot(a, a)) or 1
    return tuple(x / n for x in a)
def normal(a, b, c): return unit(cross(sub(b, a), sub(c, a)))


def lathe(mesh, part, profile, sides, uv, smooth=True, turn=0.0, lift=None):
    """Turn a line of (radius, y) around the y axis, bottom to top for an outside. Flat facets if not smooth.
    lift: how far up a flat facet looks for the light, whatever its real slope is."""
    ring = [2 * math.pi * (i + turn) / sides for i in range(sides)]
    slopes = []
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        slopes.append(unit((y1 - y0, r0 - r1, 0))[:2])
    if smooth:
        # One vertex per ring point where the line is soft, two where it has an edge.
        verts, tris = mesh.parts[part]
        for k, ((r0, y0), (r1, y1)) in enumerate(zip(profile, profile[1:])):
            def soft(a, b): return dot(a, b) > 0.8
            low = unit(tuple(p + q for p, q in zip(slopes[k], slopes[k-1])) + (0,))[:2] if k and soft(slopes[k], slopes[k-1]) else slopes[k]
            high = unit(tuple(p + q for p, q in zip(slopes[k], slopes[k+1])) + (0,))[:2] if k + 1 < len(slopes) and soft(slopes[k], slopes[k+1]) else slopes[k]
            base = len(verts)
            for a in ring:
                for (r, y), (nr, ny) in (((r0, y0), low), ((r1, y1), high)):
                    verts.append(((r * math.sin(a), y, r * math.cos(a)), unit((nr * math.sin(a), ny, nr * math.cos(a))), uv))
            for i in range(sides):
                a, b = base + 2 * i, base + 2 * ((i + 1) % sides)
                if r0 > 1e-6:
                    tris.append((a, b, b + 1) if r1 > 1e-6 else (a, b, a + 1))
                if r1 > 1e-6:
                    tris.append((a, b + 1, a + 1) if r0 > 1e-6 else (a, b + 1, a + 1))
        return
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        for i in range(sides):
            a, b = ring[i], ring[(i + 1) % sides]
            quad = [(r0*math.sin(a), y0, r0*math.cos(a)), (r0*math.sin(b), y0, r0*math.cos(b)),
                    (r1*math.sin(b), y1, r1*math.cos(b)), (r1*math.sin(a), y1, r1*math.cos(a))]
            quad = [p for k, p in enumerate(quad) if k == 0 or p != quad[k-1]]
            if r0 < 1e-6: quad = quad[-3:]
            if r1 < 1e-6: quad = quad[:3]
            middle = a + math.pi / sides
            look = None if lift is None else [unit((math.sin(middle), lift, math.cos(middle)))] * len(quad)
            mesh.face(part, quad, uv, look)


def prism(mesh, part, shape, low, high, uv, back=False, rim=None, sides=None):
    """A flat piece: a convex outline in x-y, counter-clockwise seen from the front, from depth low to high.
    back turns it half around the y axis, so the same piece looks to the other side.
    sides: only these edges get a side face, for pieces whose ends are hidden."""
    f = -1.0 if back else 1.0
    def at(p, z): return (f * p[0], p[1], f * z)
    mesh.face(part, [at(p, high) for p in shape], uv)
    for i, (p, q) in enumerate(zip(shape, shape[1:] + shape[:1])):
        if sides and i not in sides:
            continue
        mesh.face(part, [at(p, low), at(q, low), at(q, high), at(p, high)], rim or uv)


def rhombus(x, y, w, h): return [(x, y - h), (x + w, y), (x, y + h), (x - w, y)]


def rod(mesh, part, path, wide, thick, uv, edge=0.3):
    """A rod with broken edges along points in the x-y plane (z = 0). Its ends are open: they have to be inside something.
    wide: half its depth, thick: half its width as seen from the front."""
    e, d = edge * thick, edge * thick
    section = [(thick, wide - d), (thick - e, wide), (e - thick, wide), (-thick, wide - d),
               (-thick, d - wide), (e - thick, -wide), (thick - e, -wide), (thick, d - wide)]
    rings = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        t0 = unit((p[0] - a[0], p[1] - a[1], 0)) if i else unit((b[0] - p[0], b[1] - p[1], 0))
        t1 = unit((b[0] - p[0], b[1] - p[1], 0)) if i + 1 < len(path) else t0
        t = unit((t0[0] + t1[0], t0[1] + t1[1], 0))
        stretch = 1 / max(0.5, dot(t0, t))
        rings.append([(p[0] - t[1] * n * stretch, p[1] + t[0] * n * stretch, z) for n, z in section])
    def add(points, away):
        if dot(normal(*points[:3]), away) < 0:
            points = points[::-1]
        mesh.face(part, points, uv)
    count = len(section)
    for f, g in zip(rings, rings[1:]):
        mid = tuple(sum(p[k] for p in f + g) / (2 * count) for k in range(3))
        for i in range(count):
            j = (i + 1) % count
            quad = [f[i], g[i], g[j], f[j]]
            add(quad, sub(tuple(sum(p[k] for p in quad) / 4 for k in range(3)), mid))


def ball(mesh, center, radius, rows, cols):
    u0, v0, uw, vh = BALL
    verts, tris = mesh.parts[PAINTED]
    base = len(verts)
    for r in range(rows + 1):
        phi = math.pi * r / rows
        for c in range(cols + 1):
            th = 2 * math.pi * c / cols
            n = (math.sin(phi) * math.sin(th), math.cos(phi), math.sin(phi) * math.cos(th))
            verts.append((tuple(o + radius * x for o, x in zip(center, n)), n, (u0 + uw * c / cols, v0 + vh * r / rows)))
    for r in range(rows):
        for c in range(cols):
            a, b = base + r * (cols + 1) + c, base + (r + 1) * (cols + 1) + c
            if r < rows - 1: tris.append((a, b, b + 1))
            if r: tris.append((a, b + 1, a + 1))


def build():
    m = Mesh()
    s = SWATCH
    # Pedestal: eight sides, a flat one to the front. The hands of the scene hold it left and right.
    lathe(m, GOLD_PART, [(0.405, 0.0), (0.405, 0.034), (0.392, 0.046)], 8, s["gold"], False, 0.5)
    lathe(m, PAINTED, [(0.392, 0.046), (0.349, 0.180)], 8, s["forest"], False, 0.5)
    lathe(m, PAINTED, [(0.349, 0.180), (0.357, 0.184), (0.350, 0.211), (0.338, 0.215)], 8, s["teal"], False, 0.5)
    lathe(m, PAINTED, [(0.338, 0.215), (0.312, 0.243), (0.150, 0.247)], 8, s["forest"], False, 0.5)
    lathe(m, GOLD_PART, [(0.192, 0.244), (0.192, 0.260), (0.178, 0.268), (0.090, 0.365), (0.0, 0.372)], 8, s["gold"], False, 0.5)
    # The baseball diamond is the stem: gold rim, green field, base paths, three bases and home plate, on both sides.
    middle, deep = 0.590, 0.078
    for back in (False, True):
        prism(m, GOLD_PART, rhombus(0.0, middle, 0.262, 0.262), 0.0, deep, s["gold"], back)
        prism(m, PAINTED, rhombus(0.0, middle, 0.232, 0.232), deep - 0.01, deep + 0.006, s["green"], back)
        face, r = deep + 0.006, 0.142
        spots = [(0.0, middle - r), (r, middle), (0.0, middle + r), (-r, middle)]
        for (ax, ay), (bx, by) in zip(spots, spots[1:] + spots[:1]):
            t = unit((bx - ax, by - ay, 0))
            n = (-t[1] * 0.0085, t[0] * 0.0085)
            prism(m, GOLD_PART, [(ax - n[0], ay - n[1]), (bx - n[0], by - n[1]), (bx + n[0], by + n[1]), (ax + n[0], ay + n[1])],
                  face - 0.004, face + 0.006, s["gold"], back, sides=(0, 2))
        for x, y in spots[1:]:
            prism(m, PAINTED, rhombus(x, y, 0.050, 0.050), face - 0.004, face + 0.016, s["cream"], back)
        prism(m, PAINTED, [(0.0, middle - r - 0.052), (0.048, middle - r - 0.012), (0.048, middle - r + 0.036), (-0.048, middle - r + 0.036),
                           (-0.048, middle - r - 0.012)], face - 0.004, face + 0.016, s["cream"], back)
    for side in (1, -1):
        # The frame around it, bent like a hip, and the angular handle that runs into it.
        path = [(0.085, 0.930), (0.165, 0.850), (0.230, 0.755), (0.272, 0.665), (0.300, 0.590), (0.238, 0.450), (0.080, 0.250)]
        rod(m, GOLD_PART, [(side * x, y) for x, y in path], 0.092, 0.027, s["gold"])
        path = [(0.290, 1.188), (0.452, 1.188), (0.478, 1.160), (0.478, 1.000), (0.462, 0.960), (0.262, 0.735)]
        rod(m, GOLD_PART, [(side * x, y) for x, y in path], 0.050, 0.031, s["gold"])
    # The bowl: twelve flat sides that meet in a point, a dark green band, a gold lip, and the inside.
    # Its sides lean out, so with their real direction they show nothing but the grass below: gold turns olive.
    lathe(m, GOLD_PART, [(0.0, 0.775), (0.262, 0.965)], 12, s["bowl"], False, 0.5, lift=0.0)
    lathe(m, GOLD_PART, [(0.262, 0.965), (0.333, 1.212)], 12, s["bowl"], False, 0.5, lift=0.18)
    lathe(m, PAINTED, [(0.336, 1.212), (0.340, 1.250)], 12, s["forest"], False, 0.5)
    lathe(m, GOLD_PART, [(0.340, 1.250), (0.354, 1.256), (0.354, 1.284), (0.342, 1.294), (0.312, 1.294), (0.262, 1.105), (0.0, 1.095)], 12, s["gold"], False, 0.5)
    ball(m, (0.0, 1.327, 0.0), 0.206, 18, 30)
    return m


def tables(points, corners):
    """The game's three point tables and its triangle list, both parts in one. Unused places are points at the origin
    and empty triangles."""
    verts, index = [], []
    for part, tris in build().parts:
        index += [len(verts) + i for t in tris for i in t]
        verts += part
    if len(verts) > points or len(index) > corners:
        raise ValueError("the cup has too many points or triangles")
    place, frame, pairs = (bytearray(points * n) for n in (20, 16, 12))
    for i, (p, n, uv) in enumerate(verts):
        side = unit(cross((0.0, 1.0, 0.0), n)) if abs(n[1]) < 0.99 else (1.0, 0.0, 0.0)
        struct.pack_into("<4f4B", place, 20 * i, *p, p[2], 254, 254, 254, 254)
        struct.pack_into("<8e", frame, 16 * i, *side, 1.0, *n, n[2])
        struct.pack_into("<2e2f", pairs, 12 * i, *uv, *uv)
    index += [0] * (corners - len(index))
    return bytes(place + frame + pairs) + struct.pack(f"<{corners}H", *index)


if __name__ == "__main__":
    mesh = build()
    for name, (v, t), room in zip(("painted", "gold"), mesh.parts, ((3258, 2808), (3258, 2808))):
        print(name, "vertices", len(v), "of", room[0], "triangles", len(t), "of", room[1])
        bad = sum(dot(cross(sub(v[b][0], v[a][0]), sub(v[c][0], v[a][0])), v[a][1]) <= 0 for a, b, c in t)
        print("  faces against their normal:", bad, "| y", min(p[0][1] for p in v), max(p[0][1] for p in v), "| far", max(math.hypot(p[0][0], p[0][2]) for p in v))
