#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

A single-file, standard-library-only program. It draws a newspaper-style
front page (1024x1024 PNG) summing up the world news of Sunday 6 December
2026 (UTC) and writes it to /output/entry.png.

No network is used at run time: every story on the page is embedded below,
each with its news source and the date 6 December 2026, as reported by the
time the page was made (entries close 15:35 UTC that day).

Rendering is done with a hand-designed 5x7 pixel font (FONT below) and a
tiny PNG encoder built on zlib, so the program needs nothing beyond the
Python 3 standard library.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# 5x7 pixel font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
# Designed for legibility at 2x-6x scale on a 1024px page.
# ---------------------------------------------------------------------------

FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '$': ("..#..", ".####", "#.#...", ".###.", "...#.", "####.", "..#.."),
    '%': ("##..#", "##.#.", "....#", "...#.", "..#..", ".#..#", "#..##"),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '*': (".....", "..#..", "#.#.#", ".###.", "#.#.#", "..#..", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    ',': (".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    '\\': ("#....", ".#...", ".#...", "..#..", "...#.", "...#.", "....#"),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '^': ("..#..", ".#.#.", "#...#", ".....", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '`': (".#...", "..#..", "...#.", ".....", ".....", ".....", "....."),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#....", "#....", "#...#", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '{': ("..##.", ".#...", ".#...", "###..", ".#...", ".#...", "..##."),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    '}': (".##..", "...#.", "...#.", "..###", "...#.", "...#.", ".##.."),
    '~': (".....", ".....", ".#..#", "#.##.", ".....", ".....", "....."),
}

# ---------------------------------------------------------------------------
# Canvas: an RGB image held as a bytearray, with fast rectangle, circle and
# text drawing, and a minimal PNG writer (zlib, filter 0).
# ---------------------------------------------------------------------------

PAPER = (247, 242, 231)   # newsprint cream
INK = (26, 26, 26)        # near-black ink
RED = (179, 38, 30)       # headline red
BLUE = (29, 78, 137)      # deep blue
GOLD = (176, 124, 24)     # warm gold
TEAL = (18, 110, 105)     # teal
SLATE = (70, 76, 84)      # slate grey
LIGHT = (232, 226, 210)   # light panel
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg=PAPER):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.px[off:off + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, color)

    def disc(self, cx, cy, r, color):
        self.circle(cx, cy, r, color)

    def ring(self, cx, cy, r, color, thick=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            inner = int(((r - thick) ** 2 - dy * dy) ** 0.5) if abs(dy) < r - thick else 0
            self.rect(cx - dx, cy + dy, dx - inner, 1, color)
            self.rect(cx + inner + 1, cy + dy, dx - inner, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Scanline fill of a triangle.
        ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        def edge_x(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(max(0, ay), min(self.h, cy + 1)):
            if y < by:
                xa = edge_x(ax, ay, bx, by, y)
                xb = edge_x(ax, ay, cx, cy, y)
            else:
                xa = edge_x(bx, by, cx, cy, y)
                xb = edge_x(ax, ay, cx, cy, y)
            lo, hi = sorted([int(xa), int(xb)])
            self.rect(lo, y, hi - lo + 1, 1, color)

    def text(self, x, y, s, scale, color=INK):
        """Draw text at scale; returns the width in pixels."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == '#':
                        self.rect(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns a list of lines."""
        max_chars = max(1, max_w // (6 * scale))
        words = s.split(' ')
        lines = []
        cur = ''
        for w in words:
            trial = (cur + ' ' + w).strip() if cur else w
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                # A single over-long word is hard-split.
                while len(w) > max_chars:
                    lines.append(w[:max_chars])
                    w = w[max_chars:]
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, max_w, color=INK, leading=None):
        """Draw a wrapped paragraph; returns the y just below it."""
        lh = leading if leading is not None else 9 * scale
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += lh
        return y

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)
            raw += self.px[yy * stride:(yy + 1) * stride]
        comp = zlib.compress(bytes(raw), 6)

        def chunk(typ, data):
            c = struct.pack('>I', len(data)) + typ + data
            c += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
            return c

        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
               + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
        with open(path, 'wb') as f:
            f.write(png)
        os.chmod(path, 0o644)
        return len(png)

# ---------------------------------------------------------------------------
# The news: Sunday 6 December 2026 (UTC), as reported by the time the page
# was made. Each story names its source and the date. No story is invented:
# the lead and every card below come from reports published on 6 December
# 2026 by the sources named on the page.
# ---------------------------------------------------------------------------

DATE_LINE = "6 December 2026"

LEAD = {
    "kicker": "STRAIT OF HORMUZ  -  LEAD STORY",
    "headline": "FIVE TANKERS ABLAZE IN STRAIT OF HORMUZ",
    "body": ("Iran's Revolutionary Guard navy said five oil tankers caught "
             "fire and exploded in waters east of the Strait of Hormuz while "
             "transferring crude between vessels. The blasts, reported on "
             "Sunday morning, sent smoke over one of the world's busiest "
             "oil shipping lanes. No casualty toll was given."),
    "source": "Source: IRGC Navy, reported 6 Dec 2026",
}

STORIES = [
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "US F-16 DOWN OVER HORMUZ",
        "body": ("A US F-16 went down; its pilot was rescued off Oman "
                 "by a drone boat."),
        "source": "Source: CENTCOM, 6 Dec 2026",
        "scene": "jet",
    },
    {
        "kicker": "UKRAINE",
        "headline": "12 KILLED IN STRIKES ON KYIV",
        "body": ("At least 12 were killed in Russian strikes hitting "
                 "Kyiv and the Kaniv dam."),
        "source": "Source: Reuters, 6 Dec 2026",
        "scene": "dam",
    },
    {
        "kicker": "PAKISTAN",
        "headline": "GUNMEN KILL 8 AT PAKISTAN MINE",
        "body": ("Gunmen attacked the Reko Diq copper and gold mine in "
                 "Balochistan, killing eight people."),
        "source": "Source: AP, 6 Dec 2026",
        "scene": "mine",
    },
    {
        "kicker": "YEMEN / SAUDI ARABIA",
        "headline": "MISSILE AIMED AT RIYADH DOWNED",
        "body": ("The Saudi-led coalition shot down a Houthi missile fired "
                 "towards Riyadh on Saturday."),
        "source": "Coalition, 6 Dec 2026",
        "scene": "missile",
    },
    {
        "kicker": "UKRAINE",
        "headline": "ZAPORIZHZHIA BACK ON GRID",
        "body": ("The IAEA confirmed the Zaporizhzhia plant is back on "
                 "the grid after line repairs."),
        "source": "Source: IAEA, 6 Dec 2026",
        "scene": "plant",
    },
    {
        "kicker": "AUSTRALIA",
        "headline": "HEAT OVER 40C: FIRE ALERT",
        "body": ("Australian states faced a severe heatwave, with inland "
                 "temperatures forecast above 40C."),
        "source": "Australia, 6 Dec 2026",
        "scene": "heat",
    },
    {
        "kicker": "UNITED NATIONS",
        "headline": "ISRAEL SEEKS UN SYRIA MEETING",
        "body": ("Israel asked the UN council to bring forward its Syria "
                 "meeting to next week."),
        "source": "UN letter, 6 Dec 2026",
        "scene": "un",
    },
    {
        "kicker": "TECHNOLOGY",
        "headline": "AI FIRMS MOVE TO SHIELD CODES",
        "body": ("OpenAI and Anthropic found flaws in encryption systems "
                 "and told the US NSA."),
        "source": "OpenAI, 6 Dec 2026",
        "scene": "ai",
    },
]

ALSO = [
    ("NASA's Europa Clipper buzzes Earth on its way to Jupiter", "NASA"),
    ("Trump defends foreign policy in Reagan Library speech", "AP"),
    ("Gambians await vote results as Barrow seeks a third term", "AP"),
]

# ---------------------------------------------------------------------------
# Small geometric scenes, one per story. Simple flat shapes, drawn in the
# card's own accent colour, so every card carries a picture, not just text.
# ---------------------------------------------------------------------------

SKY = (31, 68, 110)
SEA = (24, 96, 128)
SAND = (214, 186, 138)


def scene_lead(c, x, y, w, h):
    """Burning tankers on a dark strait at dusk. All sizes are fractions
    of the box, so nothing draws outside it."""
    c.rect(x, y, w, h, (28, 34, 48))
    c.rect(x, y + int(h * 0.62), w, h - int(h * 0.62), (16, 52, 74))
    # low sun, kept inside the box
    sr = max(8, h // 4)
    c.disc(x + int(w * 0.82), y + int(h * 0.30), sr, (232, 150, 60))
    # two tanker hulls
    for hx, hw in ((x + 26, 210), (x + w - 250, 190)):
        c.rect(hx, y + int(h * 0.55), hw, 26, (12, 12, 14))
        c.rect(hx + 18, y + int(h * 0.55) - 22, 34, 22, (12, 12, 14))
        c.rect(hx + hw - 60, y + int(h * 0.55) - 14, 26, 14, (12, 12, 14))
    # flames: bases on the hulls, apexes inside the box
    base = y + int(h * 0.55)
    for fx, fh in ((x + 90, int(h * 0.45)), (x + 150, int(h * 0.50)),
                   (x + w - 170, int(h * 0.42)), (x + w - 110, int(h * 0.35))):
        c.triangle(fx, base, fx + 16, base - fh, fx + 34, base,
                   (235, 120, 20))
        c.triangle(fx + 8, base, fx + 17, base - fh + 14, fx + 26, base,
                   (245, 200, 60))
    # smoke puffs, light grey, above the flames
    for sx, sy, srad in ((x + 120, y + int(h * 0.16), 8),
                         (x + 170, y + int(h * 0.08), 10),
                         (x + w - 140, y + int(h * 0.14), 9)):
        c.disc(sx, sy, srad, (150, 150, 155))
    # sea glints
    for gx in range(x + 20, x + w - 20, 46):
        c.rect(gx, y + h - 18, 26, 3, (120, 170, 200))


def scene_jet(c, x, y, w, h):
    c.rect(x, y, w, h, (176, 214, 232))
    c.disc(x + w - 30, y + 22, 14, (245, 200, 60))
    # sea
    c.rect(x, y + int(h * 0.66), w, h - int(h * 0.66), SEA)
    # jet silhouette, banking down
    c.triangle(x + 18, y + 30, x + 96, y + 44, x + 30, y + 52, INK)
    c.triangle(x + 60, y + 40, x + 96, y + 30, x + 96, y + 52, INK)
    # drone boat
    c.rect(x + int(w * 0.55), y + int(h * 0.72), 56, 10, (220, 220, 220))
    c.rect(x + int(w * 0.55) + 20, y + int(h * 0.72) - 8, 16, 8, (220, 220, 220))
    # waves
    for wx in range(x + 8, x + w - 8, 30):
        c.rect(wx, y + h - 10, 18, 3, WHITE)


def scene_dam(c, x, y, w, h):
    c.rect(x, y, w, h, (150, 168, 186))
    c.disc(x + w - 34, y + 24, 16, (245, 200, 60))
    # dam wall
    c.rect(x, y + int(h * 0.45), w, int(h * 0.30), (90, 96, 104))
    c.rect(x, y + int(h * 0.45), w, 6, (60, 64, 70))
    # water below
    c.rect(x, y + int(h * 0.75), w, h - int(h * 0.75), (30, 90, 130))
    for wx in range(x + 10, x + w - 10, 34):
        c.rect(wx, y + h - 12, 20, 3, WHITE)
    # missile streaks
    c.rect(x + 30, y + 12, 4, 34, RED)
    c.rect(x + 70, y + 6, 4, 40, RED)
    c.triangle(x + 26, y + 46, x + 34, y + 46, x + 30, y + 58, RED)


def scene_mine(c, x, y, w, h):
    c.rect(x, y, w, h, SAND)
    c.disc(x + w - 30, y + 24, 15, (245, 200, 60))
    # mountains
    c.triangle(x, y + h, x + 70, y + 18, x + 140, y + h, (122, 96, 66))
    c.triangle(x + 90, y + h, x + 180, y + 34, x + w, y + h, (96, 74, 50))
    # mine headframe
    c.rect(x + 34, y + int(h * 0.42), 6, int(h * 0.58), INK)
    c.rect(x + 78, y + int(h * 0.42), 6, int(h * 0.58), INK)
    c.triangle(x + 30, y + int(h * 0.42), x + 88, y + int(h * 0.42),
               x + 59, y + int(h * 0.18), INK)
    c.rect(x + 20, y + h - 14, 100, 14, (60, 52, 40))


def scene_missile(c, x, y, w, h):
    """Night sky, a rising missile and a city skyline. All sizes are
    fractions of the box, so nothing draws outside it."""
    c.rect(x, y, w, h, (24, 32, 52))
    # stars
    for sx, sy in ((0.06, 0.20), (0.20, 0.45), (0.88, 0.22),
                   (0.72, 0.55), (0.38, 0.15)):
        c.rect(x + int(w * sx), y + int(h * sy), 3, 3, WHITE)
    # rising missile: body 0.18h..0.72h, nose to 0.06h, flame to 0.96h
    mx = x + int(w * 0.45)
    c.rect(mx, y + int(h * 0.18), 10, int(h * 0.54), (220, 220, 220))
    c.triangle(mx, y + int(h * 0.18), mx + 10, y + int(h * 0.18),
               mx + 5, y + int(h * 0.06), RED)
    c.triangle(mx - 8, y + int(h * 0.72), mx + 18, y + int(h * 0.72),
               mx + 5, y + int(h * 0.96), (245, 160, 40))
    # city skyline along the bottom
    for bx, bw, bh in ((0.02, 0.09, 0.42), (0.13, 0.07, 0.58),
                       (0.22, 0.10, 0.34), (0.68, 0.08, 0.48),
                       (0.78, 0.09, 0.36), (0.89, 0.08, 0.52)):
        c.rect(x + int(w * bx), y + h - int(h * bh), int(w * bw),
               int(h * bh), (70, 78, 96))


def scene_plant(c, x, y, w, h):
    c.rect(x, y, w, h, (190, 208, 222))
    # cooling towers
    for tx in (x + 22, x + 92, x + 162):
        c.rect(tx, y + 26, 44, h - 26, (240, 240, 238))
        c.rect(tx - 4, y + 22, 52, 8, (200, 200, 198))
        c.rect(tx + 8, y + 34, 28, 10, (120, 140, 150))
    # power lines
    c.rect(x, y + 14, w, 3, INK)
    c.rect(x + 40, y + 14, 3, 16, INK)
    c.rect(x + w - 50, y + 14, 3, 16, INK)
    # ground
    c.rect(x, y + h - 12, w, 12, (90, 130, 80))


def scene_heat(c, x, y, w, h):
    """Blazing sun over dry ground, with a thermometer. All sizes are
    fractions of the box, so nothing draws outside it."""
    c.rect(x, y, w, h, (245, 196, 90))
    # big sun, radius capped to the box
    import math
    cx, cy = x + int(w * 0.5), y + int(h * 0.45)
    sr = max(8, int(h * 0.26))
    c.disc(cx, cy, sr, (235, 110, 20))
    for ang in range(0, 360, 45):
        r1, r2 = int(h * 0.34), int(h * 0.44)
        x1 = cx + int(r1 * math.cos(math.radians(ang)))
        y1 = cy + int(r1 * math.sin(math.radians(ang)))
        x2 = cx + int(r2 * math.cos(math.radians(ang)))
        y2 = cy + int(r2 * math.sin(math.radians(ang)))
        c.rect(min(x1, x2), min(y1, y2), abs(x2 - x1) + 4, abs(y2 - y1) + 4,
               (235, 110, 20))
    # dry ground
    c.rect(x, y + h - int(h * 0.18), w, int(h * 0.18), (176, 124, 60))
    # thermometer, inside the box
    c.rect(x + 14, y + int(h * 0.10), 8, int(h * 0.45), WHITE)
    c.disc(x + 18, y + int(h * 0.62), max(5, int(h * 0.12)), RED)


def scene_un(c, x, y, w, h):
    """UN-style building with columns and flags. All sizes are fractions
    of the box, so nothing draws outside it."""
    c.rect(x, y, w, h, (36, 84, 140))
    # UN-style building: columns
    for i in range(5):
        c.rect(x + 18 + i * 40, y + int(h * 0.25), 18,
               int(h * 0.60), (220, 226, 232))
    c.rect(x + 10, y + int(h * 0.15), w - 20, int(h * 0.10),
           (220, 226, 232))
    c.rect(x + 10, y + int(h * 0.85), w - 20, int(h * 0.10),
           (220, 226, 232))
    # flags in front of the building
    for i, col in enumerate((RED, GOLD, TEAL, WHITE)):
        fx = x + 26 + i * 46
        c.rect(fx, y + int(h * 0.45), 3, int(h * 0.40), INK)
        c.rect(fx + 3, y + int(h * 0.45), 20, int(h * 0.18), col)


def scene_ai(c, x, y, w, h):
    """Circuit nodes and a padlock. All sizes are fractions of the box,
    so nothing draws outside it."""
    c.rect(x, y, w, h, (22, 26, 40))
    # circuit nodes, as fractions of the box
    nodes = [(0.10, 0.18), (0.32, 0.12), (0.55, 0.20),
             (0.78, 0.14), (0.88, 0.45), (0.12, 0.55),
             (0.82, 0.80), (0.15, 0.85)]
    pts = [(x + int(w * fx), y + int(h * fy)) for fx, fy in nodes]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        c.rect(min(ax, bx), min(ay, by), abs(bx - ax) + 2, 2, TEAL)
        c.rect(min(ax, bx), min(ay, by), 2, abs(by - ay) + 2, TEAL)
    for nx, ny in pts:
        c.disc(nx, ny, 5, GOLD)
    # padlock, centred, sized to the box
    pw, ph = 24, 14
    px = x + int(w * 0.5) - pw // 2
    py = y + int(h * 0.48)
    c.rect(px, py, pw, ph, WHITE)
    c.ring(x + int(w * 0.5), py, 7, WHITE, 3)


SCENES = {
    "jet": scene_jet, "dam": scene_dam, "mine": scene_mine,
    "missile": scene_missile, "plant": scene_plant, "heat": scene_heat,
    "un": scene_un, "ai": scene_ai,
}

ACCENTS = [BLUE, RED, GOLD, TEAL, SLATE, BLUE, RED, TEAL]


def draw_card(c, x, y, w, h, story, accent, scene_h=104):
    """One story card: kicker, headline, scene, body, source line.

    Body lines are truncated to what fits above the source line, so text
    never spills out of the card.
    """
    c.rect(x, y, w, h, WHITE)
    c.rect(x, y, w, 4, accent)
    c.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
    c.rect(x, y, w, 4, accent)
    tx = x + 12
    tw = w - 24
    yy = y + 12
    c.text(tx, yy, story["kicker"], 2, accent)
    yy += 20
    yy = c.para(tx, yy, story["headline"], 3, tw, INK, leading=26)
    yy += 4
    if scene_h:
        SCENES[story["scene"]](c, tx, yy, tw, scene_h)
        yy += scene_h + 8
    src_y = y + h - 20
    lines = c.wrap(story["body"], 2, tw)
    max_lines = max(0, (src_y - 6 - yy) // 17)
    for line in lines[:max_lines]:
        c.text(tx, yy, line, 2, INK)
        yy += 17
    c.text(tx, src_y, story["source"], 2, SLATE)
    return y + h


def build_page():
    W, H = 1024, 1024
    c = Canvas(W, H)
    M = 24  # margin

    # ---- Masthead -------------------------------------------------------
    title = "THE WORLD IN ONE PAGE"
    tw = c.text_width(title, 5)
    c.text((W - tw) // 2, 10, title, 5, INK)
    c.hline(M, 54, W - 2 * M, INK, 3)
    c.hline(M, 59, W - 2 * M, INK, 1)
    date_line = "SUNDAY 6 DECEMBER 2026  -  WORLD NEWS, SOURCED AND DATED"
    dw = c.text_width(date_line, 2)
    c.text((W - dw) // 2, 68, date_line, 2, RED)

    # ---- Lead story (left) + two text briefs (right) --------------------
    lead_x, lead_y = M, 92
    lead_w = 620
    right_x = lead_x + lead_w + 16
    right_w = W - M - right_x
    lead_h = 320
    half_h = (lead_h - 12) // 2

    # Lead card
    c.rect(lead_x, lead_y, lead_w, lead_h, WHITE)
    c.rect(lead_x, lead_y, lead_w, 5, RED)
    c.rect(lead_x + 1, lead_y + 1, lead_w - 2, lead_h - 2, WHITE)
    c.rect(lead_x, lead_y, lead_w, 5, RED)
    tx = lead_x + 14
    tw = lead_w - 28
    yy = lead_y + 14
    c.text(tx, yy, LEAD["kicker"], 2, RED)
    yy += 20
    yy = c.para(tx, yy, LEAD["headline"], 4, tw, INK, leading=34)
    yy += 6
    yy = c.para(tx, yy, LEAD["body"], 2, tw, INK, leading=17)
    yy += 6
    scene_lead(c, tx, yy, tw, lead_y + lead_h - 30 - yy)
    c.text(tx, lead_y + lead_h - 22, LEAD["source"], 2, SLATE)

    # Right column: two text briefs (kicker, headline, body, source).
    for i, st in enumerate(STORIES[0:2]):
        bx = right_x
        by = lead_y + i * (half_h + 12)
        c.rect(bx, by, right_w, half_h, WHITE)
        c.rect(bx, by, right_w, 4, ACCENTS[i])
        c.rect(bx + 1, by + 1, right_w - 2, half_h - 2, WHITE)
        c.rect(bx, by, right_w, 4, ACCENTS[i])
        tx2 = bx + 12
        tw2 = right_w - 24
        yy2 = by + 10
        c.text(tx2, yy2, st["kicker"], 2, ACCENTS[i])
        yy2 += 18
        yy2 = c.para(tx2, yy2, st["headline"], 3, tw2, INK, leading=26)
        yy2 += 6
        src_y2 = by + half_h - 20
        lines = c.wrap(st["body"], 2, tw2)
        max_lines = max(0, (src_y2 - 6 - yy2) // 17)
        for line in lines[:max_lines]:
            c.text(tx2, yy2, line, 2, INK)
            yy2 += 17
        c.text(tx2, src_y2, st["source"], 2, SLATE)

    # ---- Middle row: three cards ----------------------------------------
    row_y = lead_y + lead_h + 14
    row_h = 240
    col_w = (W - 2 * M - 32) // 3
    for i, st in enumerate(STORIES[2:5]):
        draw_card(c, M + i * (col_w + 16), row_y, col_w, row_h, st,
                  ACCENTS[2 + i], scene_h=48)

    # ---- Bottom row: three cards ----------------------------------------
    row2_y = row_y + row_h + 14
    row2_h = 240
    for i, st in enumerate(STORIES[5:8]):
        draw_card(c, M + i * (col_w + 16), row2_y, col_w, row2_h, st,
                  ACCENTS[5 + i], scene_h=48)

    # ---- "Also today" strip + footer ------------------------------------
    strip_y = row2_y + row2_h + 12
    c.hline(M, strip_y, W - 2 * M, INK, 2)
    c.text(M, strip_y + 8, "ALSO TODAY:", 2, RED)
    ay = strip_y + 30
    for text, src in ALSO:
        line = "- " + text + " (" + src + ", 6 Dec 2026)"
        ay = c.para(M + 12, ay, line, 2, W - 2 * M - 24, INK, leading=15)
    foot = "All stories from reports published 6 December 2026."
    c.text(M, H - 16, foot, 2, SLATE)
    return c


def main():
    out = os.environ.get("ENTRY_PNG", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    canvas = build_page()
    size = canvas.save_png(out)
    print("wrote %s (%d bytes, 1024x1024)" % (out, size))


if __name__ == "__main__":
    main()
