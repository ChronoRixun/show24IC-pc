"""Our own tournament cup as a mesh, drawn from numbers only. Units and size of the prop it stands in for:
foot radius 0.39, height 1.53, so the hands of the scene fit. y is up, the front looks to +z.

Two parts: PAINTED takes its colours from an atlas, GOLD is one plain gold surface.
"""
import math
import struct

GOLD_PART, PAINTED = 1, 0
# Swatches of the 1024 atlas: name -> centre in UV. The ball has its own square, see ball_uv().
SWATCH = {"forest": (0.0625, 0.0625), "green": (0.1875, 0.0625), "cream": (0.3125, 0.0625), "gold": (0.4375, 0.0625),
          "light": (0.5625, 0.0625), "teal": (0.6875, 0.0625)}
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


def lathe(mesh, part, profile, sides, uv, smooth=True, turn=0.0):
    """Turn a line of (radius, y) around the y axis, bottom to top for an outside. Flat facets if not smooth."""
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
            mesh.face(part, quad, uv)


def plate(mesh, part, center, right, up, w, h, depth, uv, rim=None):
    """A raised rhombus: center on the surface, right and up as directions, half sizes w and h."""
    out = unit(cross(right, up))
    def at(x, y, z): return tuple(c + x*r + y*u + z*o for c, r, u, o in zip(center, right, up, out))
    corners = [(0, -h), (w, 0), (0, h), (-w, 0)]
    top = [at(x * 0.86, y * 0.86, depth) for x, y in corners]
    low = [at(x, y, -0.03) for x, y in corners]
    mesh.face(part, top, uv)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(part, [low[i], low[j], top[j], top[i]], rim or uv)


def bar(mesh, part, path, wide, thick, uv):
    """A square rod along points in the x-y plane (z = 0), closed at both ends."""
    frames = []
    for i, p in enumerate(path):
        a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
        t = unit((b[0]-a[0], b[1]-a[1], 0))
        n = (-t[1], t[0], 0)
        stretch = 1.0
        if 0 < i < len(path)-1:
            t0 = unit((p[0]-a[0], p[1]-a[1], 0))
            stretch = 1 / max(0.5, dot(t0, t))
        q = thick * stretch
        frames.append([(p[0] + n[0]*q*s, p[1] + n[1]*q*s, wide*z) for s, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
    for f, g in zip(frames, frames[1:]):
        for i in range(4):
            j = (i + 1) % 4
            quad = [f[i], g[i], g[j], f[j]]
            mid = tuple(sum(p[k] for p in f + g) / 8 for k in range(3))
            if dot(normal(*quad[:3]), sub(quad[0], mid)) < 0:
                quad.reverse()
            mesh.face(part, quad, uv)
    for f, g in ((frames[0], frames[1]), (frames[-1], frames[-2])):
        cap = list(f)
        if dot(normal(*cap[:3]), sub(f[0], g[0])) < 0:
            cap.reverse()
        mesh.face(part, cap, uv)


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
    # Foot and drum: eight sides, a flat one to the front. The stand takes up the bases of the diamond.
    lathe(m, PAINTED, [(0.0, 0.0), (0.392, 0.0), (0.392, 0.055), (0.360, 0.085)][1:], 8, s["gold"], False, 0.5)
    lathe(m, PAINTED, [(0.360, 0.085), (0.345, 0.380)], 8, s["forest"], False, 0.5)
    lathe(m, PAINTED, [(0.345, 0.380), (0.372, 0.400), (0.372, 0.440), (0.300, 0.470)], 8, s["gold"], False, 0.5)
    lathe(m, PAINTED, [(0.300, 0.470), (0.215, 0.545)], 8, s["green"], False, 0.5)
    lathe(m, PAINTED, [(0.215, 0.545), (0.090, 0.565)], 8, s["gold"], False, 0.5)
    for quarter in range(4):
        a = quarter * math.pi / 2
        out, right = (math.sin(a), 0.0, math.cos(a)), (math.cos(a), 0.0, -math.sin(a))
        flat = 0.3525 * math.cos(math.pi / 8)
        plate(m, PAINTED, (out[0]*flat, 0.232, out[2]*flat), right, (0.0, 1.0, 0.0), 0.110, 0.110, 0.012, s["gold"])
        plate(m, PAINTED, (out[0]*(flat+0.012), 0.232, out[2]*(flat+0.012)), right, (0.0, 1.0, 0.0), 0.080, 0.080, 0.010, s["cream"])
    # Stem with a knot shaped like a base.
    lathe(m, GOLD_PART, [(0.105, 0.560), (0.055, 0.610), (0.048, 0.640), (0.105, 0.690), (0.048, 0.740), (0.060, 0.765)], 20, s["gold"])
    # The bowl: wide mouth, straight flanks as in the logo, a lip, and the inside.
    lathe(m, GOLD_PART, [(0.060, 0.765), (0.150, 0.800), (0.232, 0.880), (0.282, 0.980), (0.306, 1.100), (0.318, 1.200),
                         (0.345, 1.215), (0.345, 1.250), (0.322, 1.262), (0.285, 1.235), (0.255, 1.130)], 32, s["gold"])
    # Two square handles, left and right.
    for side in (1, -1):
        bar(m, GOLD_PART, [(side*0.290, 1.165), (side*0.455, 1.165), (side*0.455, 1.010), (side*0.350, 0.890), (side*0.215, 0.865)],
            0.040, 0.026, s["gold"])
    # The green diamond, front and back, on a cream one.
    for z in (1, -1):
        right = (float(z), 0.0, 0.0)
        lean = unit((0.0, 1.0, 0.16 * z))
        plate(m, PAINTED, (0.0, 1.030, 0.291*z), right, lean, 0.166, 0.166, 0.010, s["light"], s["gold"])
        plate(m, PAINTED, (0.0, 1.030, 0.301*z), right, lean, 0.134, 0.134, 0.008, s["green"], s["teal"])
    ball(m, (0.0, 1.335, 0.0), 0.198, 16, 26)
    return m


def tables(points, corners):
    """The game's three point tables and its triangle list. Unused places are points at the origin and empty triangles."""
    mesh = build()
    first, room = (0, 1601), (1601, points - 1601)
    place, frame, pairs = (bytearray(points * n) for n in (20, 16, 12))
    index = []
    for (verts, tris), start, space, count in zip(mesh.parts, first, room, corners):
        if len(verts) > space or 3 * len(tris) > count:
            raise ValueError("the cup has too many points or triangles")
        for i, (p, n, uv) in enumerate(verts):
            side = unit(cross((0.0, 1.0, 0.0), n)) if abs(n[1]) < 0.99 else (1.0, 0.0, 0.0)
            struct.pack_into("<4f4B", place, 20 * (start + i), *p, p[2], 254, 254, 254, 254)
            struct.pack_into("<8e", frame, 16 * (start + i), *side, 1.0, *n, n[2])
            struct.pack_into("<2e2f", pairs, 12 * (start + i), *uv, *uv)
        flat = [i for t in tris for i in t]
        index += flat + [0] * (count - len(flat))
    return bytes(place + frame + pairs) + struct.pack(f"<{len(index)}H", *index)


if __name__ == "__main__":
    mesh = build()
    for name, (v, t), room in zip(("painted", "gold"), mesh.parts, ((1601, 1592), (1395, 960))):
        print(name, "vertices", len(v), "of", room[0], "triangles", len(t), "of", room[1])
        bad = sum(dot(cross(sub(v[b][0], v[a][0]), sub(v[c][0], v[a][0])), v[a][1]) <= 0 for a, b, c in t)
        print("  faces against their normal:", bad, "| y", min(p[0][1] for p in v), max(p[0][1] for p in v), "| far", max(math.hypot(p[0][0], p[0][2]) for p in v))
