#!/usr/bin/env python3
"""Generate PUNI PLAYROOM's home-screen icons and web manifest (stdlib only).

Usage:  python3 scripts/make_icons.py <output_dir>

Draws Puni (the pink friend with the flower) with simple vector shapes at the
exact size of each icon, so no image library is needed.  The same script runs
from scripts/build_web.sh.
"""
import json
import math
import os
import struct
import sys
import zlib

# Pyxel palette colours used by the game
SLATE = (0x29, 0xAD, 0xFF)
CREAM = (0xFF, 0xCC, 0xAA)
PINK = (0xFF, 0x77, 0xA8)
CRIMSON = (0xFF, 0x00, 0x4D)
WHITE = (0xFF, 0xF1, 0xE8)
NAVY = (0x1D, 0x2B, 0x53)
YELLOW = (0xFF, 0xEC, 0x27)
LGRAY = (0xC2, 0xC3, 0xC7)


class Canvas:
    """A tiny supersampled RGB canvas working in 512x512 design coordinates."""

    def __init__(self, size, scale=1.0, ss=2):
        self.size = size
        self.ss = ss
        self.n = size * ss
        self.k = scale * self.n / 512.0
        self.buf = bytearray(self.n * self.n * 3)
        self.buf[:] = bytes(SLATE) * (self.n * self.n)

    # ---- helpers ---------------------------------------------------------
    def _pixel(self, x, y, col):
        if 0 <= x < self.n and 0 <= y < self.n:
            i = (y * self.n + x) * 3
            self.buf[i] = col[0]
            self.buf[i + 1] = col[1]
            self.buf[i + 2] = col[2]

    def _tx(self, x):
        return (x - 256.0) * self.k + self.n / 2.0

    def ellipse(self, cx, cy, rx, ry, col):
        X, Y = self._tx(cx), self._tx(cy)
        RX, RY = rx * self.k, ry * self.k
        if RX <= 0 or RY <= 0:
            return
        x0, x1 = max(0, int(X - RX) - 1), min(self.n - 1, int(X + RX) + 1)
        y0, y1 = max(0, int(Y - RY) - 1), min(self.n - 1, int(Y + RY) + 1)
        irx, iry = 1.0 / (RX * RX), 1.0 / (RY * RY)
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - Y) ** 2 * iry
            for x in range(x0, x1 + 1):
                if (x + 0.5 - X) ** 2 * irx + dy <= 1.0:
                    self._pixel(x, y, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def thick_line(self, pts, r, col):
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            dist = math.hypot(x1 - x0, y1 - y0)
            steps = max(1, int(dist * self.k / max(1.0, r * self.k * 0.25)))
            for s in range(steps + 1):
                u = s / float(steps)
                self.circle(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r, col)

    def poly(self, pts, col):
        P = [(self._tx(x), self._tx(y)) for x, y in pts]
        ys = [p[1] for p in P]
        y0, y1 = max(0, int(min(ys)) - 1), min(self.n - 1, int(max(ys)) + 1)
        n = len(P)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                xa, ya = P[i]
                xb, yb = P[(i + 1) % n]
                if (ya <= yc < yb) or (yb <= yc < ya):
                    xs.append(xa + (yc - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(xs[i])), min(self.n - 1, int(xs[i + 1])) + 1):
                    if xs[i] <= x + 0.5 <= xs[i + 1]:
                        self._pixel(x, y, col)

    def sparkle(self, x, y, r, col):
        self.poly([(x, y - r), (x + r * 0.3, y - r * 0.3), (x + r, y),
                   (x + r * 0.3, y + r * 0.3), (x, y + r),
                   (x - r * 0.3, y + r * 0.3), (x - r, y),
                   (x - r * 0.3, y - r * 0.3)], col)

    # ---- the picture -----------------------------------------------------
    def draw(self):
        # soft clouds near the bottom corners
        for cx, cy, r in ((60, 486, 74), (140, 508, 50), (452, 486, 78), (372, 510, 48)):
            self.circle(cx, cy, r + 8, LGRAY)
            self.circle(cx, cy, r, WHITE)
        # Puni's body: crimson outline, pink fill, creamy tummy
        self.ellipse(256, 274, 180, 164, CRIMSON)
        self.ellipse(256, 274, 162, 146, PINK)
        self.ellipse(256, 322, 104, 76, CREAM)
        # curly tuft on top
        self.thick_line([(256, 132), (252, 106), (238, 90), (222, 90), (215, 102)], 9, CRIMSON)
        self.circle(213, 104, 8, CRIMSON)
        # blushing cheeks
        self.circle(162, 308, 19, CRIMSON)
        self.circle(350, 308, 19, CRIMSON)
        # big friendly eyes with white glints
        for ex in (198, 314):
            self.circle(ex, 260, 31, NAVY)
            self.circle(ex - 10, 248, 11, WHITE)
            self.circle(ex + 8, 272, 4, WHITE)
        # little "w" smile
        self.thick_line([(222, 320), (239, 335), (256, 322), (273, 335), (290, 320)], 5.5, NAVY)
        # the flower on the top-left of the head
        fx, fy = 146, 132
        for k in range(5):
            ang = -math.pi / 2 + k * math.tau / 5
            px_, py_ = fx + math.cos(ang) * 40, fy + math.sin(ang) * 40
            self.circle(px_, py_, 36, LGRAY)
            self.circle(px_, py_, 32, WHITE)
        self.circle(fx, fy, 29, CRIMSON)
        self.circle(fx, fy, 25, YELLOW)
        self.circle(fx - 8, fy - 8, 8, CREAM)
        # sparkles
        self.sparkle(432, 104, 34, WHITE)
        self.sparkle(392, 150, 16, YELLOW)
        self.sparkle(96, 318, 14, WHITE)

    def to_rgb(self):
        n, ss, size = self.n, self.ss, self.size
        if ss == 1:
            return bytes(self.buf)
        out = bytearray(size * size * 3)
        area = ss * ss
        buf = self.buf
        for y in range(size):
            for x in range(size):
                r = g = b = 0
                for dy in range(ss):
                    base = ((y * ss + dy) * n + x * ss) * 3
                    for dx in range(ss):
                        i = base + dx * 3
                        r += buf[i]
                        g += buf[i + 1]
                        b += buf[i + 2]
                o = (y * size + x) * 3
                out[o] = r // area
                out[o + 1] = g // area
                out[o + 2] = b // area
        return bytes(out)


def write_png(path, size, rgb):
    raw = bytearray()
    stride = size * 3
    for y in range(size):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def make_icon(path, size, scale=1.0):
    c = Canvas(size, scale=scale)
    c.draw()
    write_png(path, size, c.to_rgb())


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "dist"
    os.makedirs(out, exist_ok=True)
    make_icon(os.path.join(out, "icon-512.png"), 512, 1.0)
    make_icon(os.path.join(out, "icon-192.png"), 192, 1.0)
    make_icon(os.path.join(out, "apple-touch-icon.png"), 180, 1.0)
    make_icon(os.path.join(out, "icon-maskable-512.png"), 512, 0.78)
    make_icon(os.path.join(out, "favicon-32.png"), 32, 1.0)
    make_icon(os.path.join(out, "favicon-16.png"), 16, 1.0)

    manifest = {
        "name": "ぷにぷに あそびば / PUNI PLAYROOM",
        "short_name": "ぷにぷに",
        "description": "2〜3歳から楽しめる、さわって遊ぶやさしいゲーム集。",
        "lang": "ja",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "orientation": "landscape",
        "background_color": "#1d2b53",
        "theme_color": "#202224",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Wrote icons + manifest.json to %s" % out)


if __name__ == "__main__":
    main()
