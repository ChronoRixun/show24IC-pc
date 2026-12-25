"""The surface of our cup: plain swatches and the ball with green stitches. Drawn from numbers only."""
import struct

import numpy as np
from PIL import Image
COLORS = {"forest": (0, 44, 31), "green": (0, 107, 67), "cream": (255, 243, 213), "gold": (255, 199, 59), "light": (255, 226, 140), "teal": (40, 235, 205),
          "bowl": (255, 197, 64)}  # a touch warmer than the rest: it stands in the shade over green grass
ORDER = ("forest", "green", "cream", "gold", "light", "teal", "bowl")


def color(size=1024):
    k = 2
    n = size * k
    a = np.zeros((n, n, 3), np.float32)
    a[:] = COLORS["cream"]
    for i, name in enumerate(ORDER):
        a[: n // 8, i * n // 8:(i + 1) * n // 8] = COLORS[name]
    h = n // 2
    v, u = np.mgrid[0:h, 0:n].astype(np.float32)
    th, phi = (u + 0.5) / n * 2 * np.pi, (v + 0.5) / h * np.pi
    p = np.stack([np.sin(phi) * np.sin(th), np.cos(phi), np.sin(phi) * np.cos(th)], -1)
    t = np.linspace(0, 2 * np.pi, 721)[:-1]
    A, B = 0.72, 0.28
    c = np.stack([A * np.cos(t) + B * np.cos(3 * t), A * np.sin(t) - B * np.sin(3 * t), 2 * np.sqrt(A * B) * np.sin(2 * t)], -1)
    c /= np.linalg.norm(c, axis=1, keepdims=True)
    turn = np.radians(35)
    r = np.array([[np.cos(turn), 0, np.sin(turn)], [0, 1, 0], [-np.sin(turn), 0, np.cos(turn)]])
    c = c @ r.T
    out = np.zeros((h, n), bool)
    for y in range(0, h, 64):
        d = p[y:y + 64].reshape(-1, 3) @ c.T
        best = d.argmax(1)
        far = np.arccos(np.clip(d.max(1), -1, 1))
        tick = (best % 24 < 7) & (far < 0.115)
        out[y:y + 64] = ((far < 0.020) | tick).reshape(-1, n)
    a[h:][out] = COLORS["green"]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return im.resize((size, size), Image.LANCZOS)


def roughness(size=1024):
    """Gold is polished, enamel a little less, the ball is dull. As grey."""
    a = np.full((size, size), 150, np.uint8)
    values = {"gold": 66, "light": 60, "forest": 150, "green": 110, "teal": 80, "cream": 105, "bowl": 92}
    for i, name in enumerate(ORDER):
        a[: size // 8, i * size // 8:(i + 1) * size // 8] = values[name]
    return Image.fromarray(np.stack([a] * 3, -1))


def metal(target):
    """8x8: one dot per swatch in the first row, light grey for gold and light gold, a third of that for the bowl:
    with pure metal it mirrored nothing but dark grass in the game. Smaller copies are not metal."""
    def dot(x):  # 0 light grey, 1 black, 3 a third of the grey
        name = ORDER[x] if x < len(ORDER) else ""
        return 0 if name in ("gold", "light") else 3 if name == "bowl" else 1
    black = struct.pack("<HHI", 0, 0, 0)
    dots = sum(dot(x) << (2 * x) for x in range(4)) | 0x55555500
    first = struct.pack("<HHI", 0xce79, 0, dots)
    dots = sum(dot(x + 4) << (2 * x) for x in range(4)) | 0x55555500
    second = struct.pack("<HHI", 0xce79, 0, dots)
    out = bytearray(black * (target.size // 8))
    out[0:8], out[8:16] = first, second  # neighbours in the tiled order, too
    return bytes(out)


if __name__ == "__main__":
    color().save("atlas.png")
