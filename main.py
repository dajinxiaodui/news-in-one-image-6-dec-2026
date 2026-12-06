#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

A single newspaper-style page summing up the world news of Sunday
6 December 2026 (UTC): one lead story plus smaller stories, each naming
its source and the date 6 December 2026.

The program draws the whole page itself with the Python standard library
only (zlib + struct for the PNG writer) and writes one PNG to
/output/entry.png (or ./entry.png when /output is not writable).
No network, no fonts on disk, no third-party packages: every glyph is a
5x7 bitmap defined below, every scene is flat geometry.

Stories were taken from the news round-ups of 6 December 2026
(AP, Reuters, Xinhua via AP, US Central Command) as reported by the
time this page was made. Each card states its source and the date.
"""

import math
import os
import struct
import zlib

# --------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits ('#' = ink, '.' = empty).
# --------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", "##..."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}

# Fix the two glyphs that need 8 rows back to 7 (j, g descenders stay in-box).
FONT["j"] = ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##...")
FONT["g"] = (".....", ".....", ".####", "#...#", "#...#", ".####", "....#")
FONT["y"] = (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#")
FONT["q"] = (".....", ".....", ".####", "#...#", "#...#", ".####", "....#")
FONT["p"] = (".....", ".....", "####.", "#...#", "#...#", "####.", "#....")


def text_width(text, scale):
    """Pixel width of text at the given integer scale."""
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width or not line:
                line = trial
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


# --------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with tiny drawing primitives.
# --------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.px[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def disc(self, cx, cy, r, color):
        self.circle(cx, cy, r, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line, thickened by stamping discs."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if t <= 1:
                self.set(x, y, color)
            else:
                self.disc(x, y, t // 2, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def polygon(self, points, color):
        """Scanline fill for a simple polygon."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            if len(xs) >= 2:
                xs.sort()
                self.rect(int(xs[0]), y, int(xs[-1]) - int(xs[0]) + 1, 1, color)

    def text(self, x, y, s, color, string, align="left"):
        """Draw text with the 5x7 font at integer scale s. Returns width."""
        w = text_width(string, s)
        if align == "center":
            x -= w // 2
        elif align == "right":
            x -= w
        cx = x
        for ch in string:
            glyph = FONT.get(ch)
            if glyph is None:
                # Unknown character (e.g. an en dash or curly quote from an
                # edited story): skip it as a blank advance instead of
                # crashing the whole run and producing no image.
                cx += 6 * s
                continue
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + col_i * s, y + row_i * s, s, s, color)
            cx += 6 * s
        return w

    def para(self, x, y, max_w, s, color, string, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        lh = leading if leading is not None else 7 * s + 3
        for line in wrap_text(string, max_w, s):
            self.text(x, y, s, color, line)
            y += lh
        return y

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)  # filter: none
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(kind, data):
            c = struct.pack(">I", len(data)) + kind + data
            return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------

PAPER = (247, 243, 234)
INK = (22, 22, 22)
NAVY = (18, 33, 61)
NAVY2 = (32, 56, 96)
RED = (178, 34, 34)
GOLD = (198, 160, 60)
GRAY = (96, 92, 84)
RULE = (178, 170, 152)
SKY = (168, 205, 225)
SKY2 = (126, 178, 205)
SAND = (214, 190, 150)
DARK = (52, 52, 52)

W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

# --------------------------------------------------------------------------
# Scenes: small flat illustrations, one per story card.
# --------------------------------------------------------------------------

def scene_fort(c, x, y, w, h):
    """Fort Hood, Texas: flag at half-mast over the fort wall at dusk."""
    c.rect(x, y, w, h, (232, 214, 178))            # dusk sky
    c.disc(x + w - 52, y + 34, 24, (226, 160, 60))  # low sun
    c.rect(x, y + h - 58, w, 58, (120, 96, 66))    # ground
    c.rect(x, y + h - 108, w, 52, (146, 118, 84))  # fort wall
    for bx in range(x + 8, x + w - 10, 34):         # crenellations
        c.rect(bx, y + h - 120, 20, 12, (146, 118, 84))
    c.rect(x + 26, y + h - 104, 90, 46, (96, 76, 54))   # gate
    c.polygon([(x + 26, y + h - 104), (x + 116, y + h - 104),
               (x + 71, y + h - 124)], (96, 76, 54))
    px = x + w // 2 + 60
    c.rect(px, y + 16, 4, h - 74, (60, 60, 60))     # flagpole
    c.disc(px + 2, y + 14, 4, (60, 60, 60))
    fx, fy = px + 4, y + 30                          # flag, half-mast
    for i in range(7):
        c.rect(fx, fy + i * 5, 62, 5,
               (178, 34, 34) if i % 2 == 0 else (247, 243, 234))
    c.rect(fx, fy, 26, 18, (32, 56, 96))
    c.disc(x + 60, y + h - 26, 12, (74, 110, 62))   # shrubs
    c.disc(x + 92, y + h - 22, 9, (74, 110, 62))


def scene_tunnel(c, x, y, w, h):
    """Expressway tunnel at night: flames inside the tunnel mouth."""
    c.rect(x, y, w, h, (38, 44, 58))               # night
    c.disc(x + w - 40, y + 26, 16, (226, 214, 170))  # moon
    c.rect(x, y + h - 34, w, 34, (88, 88, 88))     # road
    c.rect(x, y + h - 18, w, 3, (247, 243, 234))   # centre line
    tx, ty, tw, th = x + w // 2 - 78, y + 26, 156, 74
    c.rect(tx, ty, tw, th, (18, 18, 22))           # tunnel mouth
    c.disc(tx + tw // 2, ty + 2, tw // 2, (18, 18, 22))
    c.rect(tx, ty, tw, 8, (120, 120, 120))         # rim
    c.disc(tx + tw // 2, ty + 2, tw // 2 - 6, (18, 18, 22))
    for dx, fh in ((-46, 34), (-16, 48), (16, 40), (42, 28)):
        c.polygon([(tx + tw // 2 + dx - 12, ty + th),
                   (tx + tw // 2 + dx, ty + th - fh),
                   (tx + tw // 2 + dx + 12, ty + th)],
                  (226, 110, 30))
        c.polygon([(tx + tw // 2 + dx - 6, ty + th),
                   (tx + tw // 2 + dx, ty + th - fh + 14),
                   (tx + tw // 2 + dx + 6, ty + th)],
                  (240, 190, 60))
    c.rect(x + 14, y + h - 52, 44, 18, (60, 60, 66))  # truck
    c.rect(x + 58, y + h - 48, 18, 14, (80, 80, 88))
    c.disc(x + 26, y + h - 32, 5, (20, 20, 20))
    c.disc(x + 64, y + h - 32, 5, (20, 20, 20))


def scene_mine(c, x, y, w, h):
    """Gold mine camp in the Balochistan hills at dawn."""
    c.rect(x, y, w, h, (238, 214, 170))            # dawn sky
    c.disc(x + 44, y + 30, 20, (226, 160, 60))     # sun
    c.polygon([(x, y + h - 40), (x + 70, y + 18),
               (x + 150, y + h - 40)], (150, 116, 78))
    c.polygon([(x + 110, y + h - 40), (x + 200, y + 6),
               (x + w, y + h - 40)], (128, 98, 64))
    c.rect(x, y + h - 40, w, 40, (196, 164, 120))  # desert floor
    hx = x + w - 92
    c.line(hx, y + h - 40, hx + 26, y + 14, (52, 52, 52), 4)   # headframe
    c.line(hx + 52, y + h - 40, hx + 26, y + 14, (52, 52, 52), 4)
    c.line(hx, y + h - 40, hx + 52, y + h - 40, (52, 52, 52), 4)
    c.line(hx + 13, y + 34, hx + 39, y + 34, (52, 52, 52), 3)
    c.disc(hx + 26, y + 14, 9, (52, 52, 52))
    c.disc(hx + 26, y + 14, 4, (238, 214, 170))
    c.rect(x + 18, y + h - 62, 56, 22, (110, 88, 62))  # camp hut
    c.polygon([(x + 14, y + h - 62), (x + 78, y + h - 62),
               (x + 46, y + h - 76)], (90, 70, 48))


def scene_jet(c, x, y, w, h):
    """An F-16 over the sea near the Strait of Hormuz."""
    c.rect(x, y, w, h // 2 + 8, SKY)               # sky
    c.rect(x, y + h // 2 + 8, w, h - h // 2 - 8, (38, 84, 120))  # sea
    c.disc(x + w - 46, y + 30, 18, (240, 200, 90))  # sun
    c.rect(x, y + h // 2 + 8, w, 3, (247, 243, 234))  # horizon
    jx, jy = x + w // 2 - 10, y + h // 3
    c.polygon([(jx - 78, jy + 6), (jx + 40, jy - 8), (jx + 74, jy + 2),
               (jx + 40, jy + 10)], (70, 76, 84))   # fuselage
    c.polygon([(jx + 8, jy + 6), (jx + 24, jy + 20), (jx + 30, jy + 6)],
              (52, 58, 66))                          # wing
    c.polygon([(jx - 30, jy - 2), (jx - 16, jy - 16), (jx - 10, jy - 2)],
              (52, 58, 66))                          # tail fin
    c.polygon([(jx + 18, jy - 6), (jx + 34, jy - 6), (jx + 26, jy - 12)],
              (120, 126, 134))                       # canopy
    c.polygon([(jx - 78, jy + 6), (jx - 96, jy + 2), (jx - 78, jy + 12)],
              (226, 110, 30))                        # afterburner
    bx, by = x + 34, y + h - 34
    c.polygon([(bx, by), (bx + 44, by), (bx + 38, by + 12),
               (bx + 6, by + 12)], (247, 243, 234))  # rescue boat
    c.rect(bx + 18, by - 10, 4, 10, (178, 34, 34))
    c.line(bx - 8, by + 16, bx + 56, by + 16, (247, 243, 234), 2)  # wake


def scene_whitehouse(c, x, y, w, h):
    """The White House portico under a clear sky."""
    c.rect(x, y, w, h, (168, 205, 225))            # sky
    c.disc(x + w - 44, y + 28, 17, (240, 200, 90))  # sun
    bx, by = x + w // 2 - 96, y + h - 84
    c.rect(bx, by + 22, 192, 62, (247, 243, 234))  # main block
    c.polygon([(bx - 8, by + 22), (bx + 200, by + 22),
               (bx + 96, by - 6)], (232, 228, 220))  # pediment
    for i in range(5):                              # columns
        c.rect(bx + 16 + i * 34, by + 22, 12, 62, (220, 216, 208))
    c.rect(bx + 84, by + 48, 24, 36, (52, 52, 52))  # door
    c.rect(bx + 94, y + 10, 4, 36, (60, 60, 60))    # flagpole
    fx, fy = bx + 98, y + 14
    for i in range(5):
        c.rect(fx, fy + i * 4, 44, 4,
               (178, 34, 34) if i % 2 == 0 else (247, 243, 234))
    c.rect(fx, fy, 18, 12, (32, 56, 96))
    c.rect(x, y + h - 14, w, 14, (74, 110, 62))    # lawn


def scene_pentagon(c, x, y, w, h):
    """The Pentagon, seen from above, on a deep blue field."""
    c.rect(x, y, w, h, (28, 44, 74))               # field
    cx, cy, r = x + w // 2, y + h // 2 + 6, 62
    pts = []
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    c.polygon(pts, (148, 152, 160))                # building
    inner = []
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        inner.append((int(cx + 24 * math.cos(a)), int(cy + 24 * math.sin(a))))
    c.polygon(inner, (28, 44, 74))                 # courtyard
    for i in range(5):                             # ring roads
        a = -math.pi / 2 + i * 2 * math.pi / 5
        c.disc(int(cx + 78 * math.cos(a)), int(cy + 78 * math.sin(a)), 3,
               (198, 160, 60))
    c.disc(x + 26, y + 26, 10, (240, 200, 90))     # sun


# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# Page layout. Vertical budget (1024 px):
#   masthead 0..118, dateline strip 118..152,
#   lead row 162..566 (404), bottom row 582..918 (336),
#   briefs 930..1008.
# --------------------------------------------------------------------------

DATE = "6 December 2026"


def card(c, x, y, w, h, kicker, headline_lines, body, source, scene=None,
         scene_h=0, band=False):
    """One story card: scene (or navy band), kicker, headline, body, source.

    Layout is computed top-down; the source line is pinned to the bottom.
    Bodies are kept short enough that the text never reaches the source.
    """
    pad = 14
    c.outline(x, y, w, h, INK, 1)
    ty = y + 1
    if scene is not None:
        scene(c, x + 1, ty, w - 2, scene_h)
        c.hline(x + 1, ty + scene_h, w - 2, INK, 1)
        ty += scene_h + 10
        c.text(x + pad, ty, 2, RED, kicker)
        ty += 7 * 2 + 8
    elif band:
        c.rect(x + 1, ty, w - 2, 24, NAVY)
        c.text(x + pad, ty + 5, 2, GOLD, kicker)
        ty += 24 + 10
    else:
        c.text(x + pad, ty, 2, RED, kicker)
        ty += 7 * 2 + 8
    tx = x + pad
    tw = w - 2 * pad
    for line in headline_lines:
        c.text(tx, ty, 2, INK, line)
        ty += 7 * 2 + 4
    ty += 4
    # Body: wrap, then tighten the leading (never below 14 px, the exact
    # glyph height at scale 2) so a long body still clears the source line.
    lines = wrap_text(body, tw, 2)
    avail = (y + h - 30) - ty
    leading = 17
    if len(lines) * leading > avail:
        leading = max(14, avail // len(lines))
    for line in lines:
        c.text(tx, ty, 2, INK, line)
        ty += leading
    text_bottom = ty - leading + 7 * 2
    assert text_bottom <= y + h - 30, "body overflows card: %s" % kicker
    src = "%s - 6 Dec 2026" % source
    assert text_width(src, 2) <= tw, "source line too wide: %s" % src
    c.text(tx, y + h - 26, 2, GRAY, src)


def build_page():
    c = Canvas(W, H, PAPER)

    # ---- Masthead -------------------------------------------------------
    c.rect(0, 0, W, 118, NAVY)
    c.text(W // 2, 16, 5, (247, 243, 234), "THE SUNDAY GLOBE", align="center")
    c.hline(W // 2 - 220, 62, 440, GOLD, 3)
    c.text(W // 2, 76, 2, (214, 190, 150),
           "SUNDAY 6 DECEMBER 2026  |  THE WORLD IN ONE PAGE",
           align="center")

    # ---- Dateline strip --------------------------------------------------
    c.text(MARGIN, 128, 2, INK, "SUNDAY 6 DECEMBER 2026")
    c.text(W - MARGIN, 128, 2, GRAY, "SOURCES: AP - REUTERS - XINHUA",
           align="right")
    c.hline(MARGIN, 150, CW, INK, 2)

    # ---- Lead story (left) + two stacked stories (right) ---------------
    lead_x, lead_y, lead_w = MARGIN, 162, 624
    right_x, right_w = MARGIN + lead_w + 16, 328
    row_h = 404

    # Lead: kicker, big headline, deck, source line, then the scene.
    c.outline(lead_x, lead_y, lead_w, row_h, INK, 1)
    lx = lead_x + 16
    ly = lead_y + 12
    c.text(lx, ly, 2, RED, "LEAD STORY")
    ly += 7 * 2 + 10
    for line in ("FORT HOOD SHOOTER", "EXECUTED BY", "FIRING SQUAD"):
        c.text(lx, ly, 4, INK, line)
        ly += 7 * 4 + 7
    ly += 6
    ly = c.para(lx, ly, lead_w - 32, 2, INK,
                "Former US Army Major Nidal Hasan was executed on Saturday "
                "at Fort Hood, Texas, where he killed 13 people in a 2009 "
                "shooting rampage. The US Supreme Court denied his final "
                "appeal.")
    assert ly <= lead_y + row_h - 168, "lead deck overflows"
    c.text(lx, ly + 4, 2, GRAY,
           "Source: Associated Press - 6 December 2026")
    scene_fort(c, lead_x + 1, lead_y + row_h - 150, lead_w - 2, 149)
    c.hline(lead_x + 1, lead_y + row_h - 150, lead_w - 2, INK, 1)

    # Right column: two stacked text cards with a navy band (no scene:
    # the narrow width leaves no room for both art and a readable body).
    rh = (row_h - 10) // 2
    card(c, right_x, lead_y, right_w, rh,
         "CHINA", ["TUNNEL FIRE", "KILLS 26"],
         "A truck caught fire in a Fujian expressway tunnel late on Friday, "
         "trapping drivers inside. State media put the toll at 26.",
         "Xinhua", band=True)
    card(c, right_x, lead_y + rh + 10, right_w, rh,
         "PAKISTAN", ["EIGHT KILLED", "AT GOLD MINE"],
         "Gunmen stormed a Barrick gold camp in Balochistan. Eight people "
         "were killed, among them Australian and South African nationals.",
         "Reuters", band=True)

    # ---- Bottom row: three cards with scenes ----------------------------
    by = lead_y + row_h + 16
    bh = 336
    bw = (CW - 32) // 3
    card(c, MARGIN, by, bw, bh,
         "STRAIT OF HORMUZ", ["US F-16 DOWN NEAR", "STRAIT OF HORMUZ"],
         "A US Air Force F-16 crashed near the Strait of Hormuz on Friday. "
         "The pilot was rescued by an unmanned boat, US Central Command said.",
         "Reuters", scene=scene_jet, scene_h=110)
    card(c, MARGIN + bw + 16, by, bw, bh,
         "WASHINGTON", ["TRUMP NAMES WALTZ", "PRESS SECRETARY"],
         "President Donald Trump said UN Ambassador Mike Waltz will become "
         "White House press secretary from 1 January 2027.",
         "Reuters", scene=scene_whitehouse, scene_h=110)
    card(c, MARGIN + 2 * (bw + 16), by, bw, bh,
         "DEFENCE", ["HEGSETH SEEKS $1.5", "TRILLION FOR", "PENTAGON"],
         "Defence Secretary Pete Hegseth urged Congress to back President "
         "Trump's $1.5 trillion defence request for 2027.",
         "Reuters", scene=scene_pentagon, scene_h=110)

    # ---- Briefs strip -----------------------------------------------------
    fy = by + bh + 12
    c.hline(MARGIN, fy, CW, INK, 2)
    fy += 10
    c.text(MARGIN, fy, 2, RED, "ALSO TODAY")
    fy += 7 * 2 + 8
    for brief in (
        "NEW ZEALAND: Labour wins a second recount, a setback for PM Luxon. "
        "(Reuters)",
        "AUSTRALIA: 15,000 at Bondi Beach mark a year since the attack "
        "killed 15. (Reuters)",
        "SPORT: Man Utd beat Coventry 3-1, Pochettino's first league win. "
        "(Reuters)",
    ):
        c.text(MARGIN, fy, 2, INK, brief)
        fy += 7 * 2 + 2
    assert fy <= H - 8, "briefs overflow page"
    return c


def main():
    page = build_page()
    data = page.png_bytes()
    out = os.environ.get("ENTRY_PNG", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        with open(out, "wb") as f:
            f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (out, len(data), W, H))


if __name__ == "__main__":
    main()
