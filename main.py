#!/usr/bin/env python3
"""THE LAMP ROOM - a lamp shop whose building is one giant lit bulb.

Draws a 600x800 portrait shopfront with the Python standard library
only (raw RGB raster + zlib PNG), so it runs in any sandbox.
One building on a pavement, name on the sign band, number 7 at the door.
"""
import math
import os
import struct
import zlib

W, H = 600, 800
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def disc(cx, cy, r, c, a=1.0):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dx = int(math.sqrt(max(0, r * r - (y - cy) ** 2)))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            if a >= 1.0:
                put(x, y, c)
            else:
                blend(x, y, c, a)


def ring(cx, cy, r, wdt, c):
    for y in range(max(0, cy - r - wdt), min(H, cy + r + wdt + 1)):
        for x in range(max(0, cx - r - wdt), min(W, cx + r + wdt + 1)):
            d = math.hypot(x - cx, y - cy)
            if r - wdt <= d <= r + wdt:
                put(x, y, c)


def line(x0, y0, x1, y1, wdt, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        disc(x, y, wdt, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


# 5x7 bitmap font for the letters this shop needs.
FONT = {
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    " ": ["00000"] * 7,
}


def text(s, cx, y, scale, c):
    wdt = len(s) * 6 * scale - scale
    x = cx - wdt // 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale
    return wdt


# --- sky: deep indigo falling to teal, with stars -------------------
for y in range(H):
    t = y / H
    c = (int(18 + 10 * t), int(16 + 38 * t), int(58 + 30 * (1 - t)))
    rect(0, y, W, y + 1, c)
seed = 1234567
for _ in range(110):
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    sx, sy = seed % W, (seed // 7) % 430
    if math.hypot(sx - 300, sy - 300) > 245:
        disc(sx, sy, 2 if seed % 5 else 3, (235, 238, 255))

# --- glow + rays around the bulb ------------------------------------
for r, a in ((268, 0.10), (248, 0.14), (230, 0.18)):
    disc(300, 302, r, (255, 196, 64), a)
for k in range(12):
    ang = k * math.pi / 6 + 0.26
    if math.sin(ang) > 0.55:
        continue
    x0 = 300 + int(238 * math.cos(ang)); y0 = 302 + int(238 * math.sin(ang))
    x1 = 300 + int(272 * math.cos(ang)); y1 = 302 + int(272 * math.sin(ang))
    line(x0, y0, x1, y1, 5, (255, 205, 80))

# --- pavement ---------------------------------------------------------
rect(0, 668, W, H, (74, 78, 96))
rect(0, 668, W, 684, (104, 110, 130))
for x in range(-40, W + 80, 100):
    line(x, 684, x - 34, H, 3, (52, 56, 72))
line(0, 742, W, 742, 3, (52, 56, 72))
rect(0, 712, W, H, (74, 78, 96))
for x in range(-40, W + 80, 100):
    line(x, 712, x - 20, H, 3, (52, 56, 72))
line(0, 756, W, 756, 3, (52, 56, 72))

# --- the bulb building ------------------------------------------------
# glass dome
disc(300, 302, 212, (255, 214, 96))
disc(300, 302, 212, (255, 236, 160), 0.0)
# warm gradient inside the glass: brighter toward the filament
for r in range(208, 40, -8):
    t = 1 - r / 208
    disc(300, 302, r, (255, int(214 + 34 * t), int(96 + 110 * t)), 0.35)
# neck tapering into the screw base
poly([(168, 452), (432, 452), (404, 560), (196, 560)], (255, 206, 84))
# filament: stem + glowing W
line(300, 512, 300, 356, 6, (146, 92, 30))
for (x0, y0, x1, y1) in ((238, 268, 269, 348), (269, 348, 300, 268),
                         (300, 268, 331, 348), (331, 348, 362, 268)):
    line(x0, y0, x1, y1, 9, (255, 140, 26))
    line(x0, y0, x1, y1, 4, (255, 240, 190))
line(238, 268, 258, 392, 3, (146, 92, 30))
line(362, 268, 342, 392, 3, (146, 92, 30))
# glass highlight
for i in range(46):
    ang = math.radians(128 + i * 1.15)
    disc(300 + int(168 * math.cos(ang)), 302 + int(168 * math.sin(ang)),
         9, (255, 255, 240), 0.55)
# outline
ring(300, 302, 212, 7, (38, 30, 66))
line(168, 452, 196, 560, 7, (38, 30, 66))
line(432, 452, 404, 560, 7, (38, 30, 66))

# --- sign band across the neck ---------------------------------------
rect(66, 458, 534, 540, (122, 26, 52))
rect(66, 458, 534, 468, (255, 205, 80))
rect(66, 530, 534, 540, (255, 205, 80))
rect(66, 458, 76, 540, (90, 18, 40))
rect(524, 458, 534, 540, (90, 18, 40))
text("THE LAMP ROOM", 300, 481, 5, (255, 240, 200))

# --- screw-base storefront -------------------------------------------
rect(196, 540, 404, 676, (52, 96, 110))
for i, y in enumerate(range(552, 668, 29)):
    rect(196, y, 404, y + 12, (38, 74, 88))
rect(196, 540, 404, 676, (0, 0, 0)) if False else None
for x0, y0, x1, y1 in ((196, 540, 404, 548), (196, 668, 404, 676)):
    rect(x0, y0, x1, y1, (38, 30, 66))
rect(196, 540, 204, 676, (38, 30, 66))
rect(396, 540, 404, 676, (38, 30, 66))

# windows with lamps for sale
for wx in (218, 336):
    rect(wx, 566, wx + 46, 640, (255, 226, 140))
    rect(wx, 566, wx + 46, 572, (38, 30, 66))
    rect(wx, 634, wx + 46, 640, (38, 30, 66))
    rect(wx, 566, wx + 6, 640, (38, 30, 66))
    rect(wx + 40, 566, wx + 46, 640, (38, 30, 66))
    poly([(wx + 8, 606), (wx + 38, 606), (wx + 30, 582), (wx + 16, 582)],
         (214, 64, 48))                      # lampshade
    line(wx + 23, 606, wx + 23, 626, 3, (90, 50, 30))
    rect(wx + 13, 626, wx + 33, 632, (90, 50, 30))

# door with the number above it
rect(272, 560, 328, 676, (146, 32, 54))
rect(272, 560, 328, 568, (38, 30, 66))
rect(272, 560, 279, 676, (38, 30, 66))
rect(321, 560, 328, 676, (38, 30, 66))
rect(284, 618, 316, 654, (255, 226, 140))   # door glass
disc(313, 664, 5, (255, 205, 80))           # knob
disc(300, 592, 24, (255, 240, 200))         # number plaque
ring(300, 592, 24, 3, (38, 30, 66))
text("7", 300, 571, 6, (122, 26, 52))

# step
rect(252, 676, 348, 690, (104, 110, 130))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    write_png(out)
