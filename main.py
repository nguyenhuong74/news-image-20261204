#!/usr/bin/env python3
"""Draw a one-page newspaper summary of Friday 4 December 2026.

Pure standard library: pixels are painted into a bytearray and encoded
as a PNG with zlib/struct. No network, no randomness, deterministic.
"""
import os
import struct
import zlib

W = H = 1024

# Colours (R, G, B)
PAPER = (247, 243, 232)
INK = (24, 28, 38)
NAVY = (18, 38, 74)
RED = (190, 32, 38)
ORANGE = (232, 116, 28)
TEAL = (0, 110, 110)
GOLD = (196, 140, 20)
GREY = (92, 96, 104)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
SKY = (178, 214, 235)
SEA = (28, 110, 160)

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "&": [".#...", "#.#..", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
}


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(PAPER) * (W * H))

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        row = bytes(c) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=3):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def circle(self, cx, cy, r, c, ring=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if ring:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)
                elif d <= r * r:
                    self.set(xx, yy, c)

    def text(self, x, y, s, scale, c, bold=False, spacing=1):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale + (1 if bold else 0), scale, c)
            cx += (5 + spacing) * scale
        return cx

    def text_w(self, s, scale, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def centered(self, y, s, scale, c, bold=False):
        self.text((W - self.text_w(s, scale)) // 2, y, s, scale, c, bold)

    def wrap(self, x, y, s, scale, c, max_w, leading=None, bold=False):
        leading = leading or (7 * scale + 6)
        words, lines, cur = s.split(), [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        for i, ln in enumerate(lines):
            self.text(x, y + i * leading, ln, scale, c, bold)
        return y + len(lines) * leading


def kicker(cv, x, y, label, c):
    cv.rect(x, y, cv.text_w(label, 2) + 16, 24, c)
    cv.text(x + 8, y + 5, label, 2, WHITE, bold=True)


def draw():
    cv = Canvas()
    # Masthead
    cv.rect(0, 0, W, 128, NAVY)
    cv.rect(0, 128, W, 8, RED)
    cv.centered(18, "THE WORLD IN ONE PAGE", 6, WHITE, bold=True)
    cv.centered(78, "FRIDAY 4 DECEMBER 2026", 4, (255, 214, 120), bold=True)

    # Lead story: Bitcoin (left, wide)
    cv.frame(28, 156, 600, 330, INK, 3)
    kicker(cv, 44, 170, "MARKETS - LEAD STORY", RED)
    cv.wrap(44, 204, "BITCOIN CRASHES TO $42,000", 5, INK, 560, leading=44, bold=True)
    cv.wrap(44, 296, "Below $50,000 first time since Aug 2024, then a late "
            "Friday plunge. Quantum fears drove forced selling; fear hit 4.",
            2, INK, 560, leading=22)
    # Falling chart
    cx0, cy0, cw, ch = 64, 386, 520, 78
    cv.rect(cx0, cy0, cw, ch, (255, 238, 232))
    pts = [(0, 10), (70, 16), (140, 28), (210, 24), (280, 42),
           (350, 38), (420, 56), (500, 70)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(cx0 + ax, cy0 + ay, cx0 + bx, cy0 + by, RED, 5)
    cv.line(cx0 + 500, cy0 + 70, cx0 + 478, cy0 + 58, RED, 5)
    cv.line(cx0 + 500, cy0 + 70, cx0 + 486, cy0 + 50, RED, 5)
    cv.text(cx0 + 6, cy0 + 20, "$60K", 2, GREY, bold=True)
    cv.text(cx0 + 420, cy0 + 40, "$42K", 2, RED, bold=True)

    # Climate (right column)
    cv.frame(644, 156, 352, 330, INK, 3)
    kicker(cv, 660, 170, "CLIMATE", ORANGE)
    cv.wrap(660, 204, "STRONGEST EL NINO ON RECORD", 4, INK, 320, leading=36, bold=True)
    cv.wrap(660, 322, "UN: strongest since 1950, to persist through "
            "Mar 2027. Pacific seas 3.7C above normal; 49m more may "
            "face acute food insecurity by end-2027.",
            2, INK, 320, leading=22)

    # Middle row
    cv.frame(28, 502, 484, 216, INK, 3)
    kicker(cv, 44, 516, "EUROPE - WAR", NAVY)
    cv.wrap(44, 550, "DEADLY STRIKES ROCK KYIV", 4, INK, 450, leading=36, bold=True)
    cv.wrap(44, 632, "8 killed near Kyiv and Zaporizhzhia as Russia "
            "intensified attacks. EU sent 1.79bn euros for defence. "
            "Sarov nuclear blast killed 5.",
            2, INK, 450, leading=21)

    cv.frame(528, 502, 468, 216, INK, 3)
    kicker(cv, 544, 516, "TECH - WASHINGTON", TEAL)
    cv.wrap(544, 550, "NVIDIA BOSS GRILLED IN SENATE", 4, INK, 436, leading=36, bold=True)
    cv.wrap(544, 632, "Jensen Huang faced fierce questioning over AI chips "
            "smuggled to China. Trump defended him Friday: he does not "
            "want to lose him.",
            2, INK, 436, leading=21)

    # Bottom row
    cv.frame(28, 734, 484, 216, INK, 3)
    kicker(cv, 44, 748, "MIDDLE EAST", RED)
    cv.wrap(44, 782, "HOUTHI STRIKE FEARS", 4, INK, 450, leading=36, bold=True)
    cv.wrap(44, 864, "Syria's navy chief + 3 officers died at a Saudi base. "
            "Officials blamed Houthis; Riyadh said training error. "
            "Eisenkot neared an Israel government.",
            2, INK, 450, leading=21)

    cv.frame(528, 734, 468, 216, INK, 3)
    kicker(cv, 544, 748, "AMERICAS", TEAL)
    cv.wrap(544, 782, "GONZALEZ RETURNS HOME", 4, INK, 436, leading=36, bold=True)
    cv.wrap(544, 864, "Venezuela opposition leader Edmundo Gonzalez arrived "
            "in Caracas after 2 years in exile, renewing his claim to the "
            "2024 election mandate.",
            2, INK, 436, leading=21)

    cv.centered(966, "ONE DAY - SIX STORIES - FRIDAY 4 DECEMBER 2026", 2, GREY, bold=True)
    return cv


def encode_png(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
