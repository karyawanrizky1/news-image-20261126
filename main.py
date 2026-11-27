#!/usr/bin/env python3
"""news-image-20261126: THE WORLD IN ONE DAY -- Thursday, 26 November 2026.

A newspaper front page summing up the day's world news, drawn from scratch
with Python's standard library only. Deterministic: no network, no clock,
no randomness. Writes a 1024x1024 PNG to /output/entry.png when /output
exists, otherwise to entry.png beside this file.

Stories (all reported on Thursday 26 November 2026):
- Strait of Hormuz: IRGC says a supertanker carrying 2M+ barrels hit a sea
  mine near Oman's Khasab port; a second tanker also struck; Britain reports
  a blast near a tanker west of Dubai.
- Egypt: fuel tanker overturns and explodes on Cairo's Ring Road, 31 dead,
  27 vehicles charred; driver arrested for speeding at 110 km/h.
- Ukraine: Russian missiles hit a Kyiv shopping centre (7 wounded), 113
  drones overnight; 3 killed in Kharkiv.
- Saudi Arabia: Houthi projectile hits the Jazan refinery, 1 Nepalese
  worker killed, operations halted; strikes also at Jizan port, Riyadh,
  Jeddah; 2 killed in Kuwait by Iranian drone shrapnel.
- USA: Macy's Thanksgiving parade postponed for the first time in its
  100-year history as a storm knocks out power to ~900,000.
- Washington: US unveils new tariffs on 14 economies, China capped at 20%.
- Spain: Sanchez calls a snap election for Sunday; De Cos picked as the
  next ECB chief.
- Gaza: Israeli strikes kill 9 in Deir al-Balah on the third straight night
  despite a year-old ceasefire.
Markets (26 Nov, US closed for Thanksgiving): Nikkei +0.9%, Kospi +0.3%,
Hang Seng +1.2%, FTSE +1.8%, DAX +2.1%, Brent $91.09, gold $3,571.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 244, 230)
INK = (22, 22, 24)
RED = (178, 34, 34)
DARKRED = (130, 20, 20)
BLUE = (24, 68, 120)
LIGHTBLUE = (178, 208, 234)
SEA = (36, 96, 150)
ORANGE = (232, 122, 28)
YELLOW = (244, 196, 66)
GOLD = (198, 158, 38)
GREEN = (28, 118, 58)
DARK = (28, 28, 32)
GREY = (112, 106, 96)
WHITE = (255, 255, 255)
SMOKE = (150, 148, 142)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, bit 4 = leftmost column. Uppercase + digits + punctuation.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    '-': (0, 0, 0, 0x0E, 0, 0, 0),
    '\u2014': (0, 0, 0, 0x1F, 0, 0, 0),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '%': (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    '+': (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '=': (0, 0, 0x0E, 0, 0x0E, 0, 0),
    '*': (0, 0x15, 0x0E, 0x15, 0, 0, 0),
    '\u2022': (0, 0, 0x0C, 0x0C, 0, 0, 0),
    '_': (0, 0, 0, 0, 0, 0, 0x1F),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x0, y0, x1, y1, color, t=1):
        self.fill_rect(x0, y0, x1, y0 + t, color)
        self.fill_rect(x0, y1 - t, x1, y1, color)
        self.fill_rect(x0, y0, x0 + t, y1, color)
        self.fill_rect(x1 - t, y0, x1, y1, color)

    def hline(self, x0, x1, y, color, t=1):
        self.fill_rect(x0, y, x1, y + t, color)

    def vline(self, x, y0, y1, color, t=1):
        self.fill_rect(x, y0, x + t, y1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0); sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0); sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(x, y, color)
                else:
                    if r * r - r <= d2 <= r * r + r:
                        self.set(x, y, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for y in range(miny, maxy + 1):
            for x in range(minx, maxx + 1):
                a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
                b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(x, y, color)


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 cx + (col + 1) * scale, y + (row + 1) * scale,
                                 color)
        cx += 6 * scale
    return cx


def draw_centered(cv, y, s, scale, color, x0=0, x1=W):
    w = text_width(s, scale)
    draw_text(cv, x0 + (x1 - x0 - w) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split(' ')
    lines = []
    cur = ''
    for wd in words:
        if not cur:
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur += ' ' + wd
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_w, leading=None):
    if leading is None:
        leading = 7 * scale + 3
    max_chars = max_w // (6 * scale)
    for line in wrap(s, max_chars):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y


# ---------------------------------------------------------------- sections
def masthead(cv):
    cv.hline(24, 1000, 10, INK, 2)
    draw_centered(cv, 22, "THE WORLD IN ONE DAY", 6, INK)
    cv.hline(24, 1000, 84, INK, 1)
    draw_centered(cv, 92, "THURSDAY, 26 NOVEMBER 2026  \u2022  ONE DAY, ONE PAGE",
                  2, INK)
    cv.fill_rect(24, 112, 1000, 116, INK)


def lead(cv):
    # kicker
    draw_text(cv, 24, 128, "STRAIT OF HORMUZ \u2014 WAR AT SEA", 2, RED)
    # headline, two lines
    draw_text(cv, 24, 152, "MINES STRIKE A", 6, INK)
    draw_text(cv, 24, 200, "SUPERTANKER", 6, RED)
    body = ("Iran's Revolutionary Guards say a supertanker carrying more "
            "than 2 million barrels hit a sea mine near Oman's Khasab port "
            "as it crossed the Strait of Hormuz. A second tanker was also "
            "struck, and Britain reported a blast near a tanker west of "
            "Dubai.")
    draw_para(cv, 24, 256, body, 2, INK, 600)
    # --- illustration: mined tanker at sea (right side) ---
    x0, y0, x1, y1 = 648, 128, 1000, 396
    cv.fill_rect(x0, y0, x1, 232, LIGHTBLUE)
    cv.circle(946, 158, 22, YELLOW)
    cv.fill_rect(x0, 232, x1, y1, SEA)
    # waves
    for wy in (252, 288, 330, 368):
        for wx in range(x0 + 8, x1 - 8, 26):
            cv.line(wx, wy, wx + 13, wy - 5, WHITE)
            cv.line(wx + 13, wy - 5, wx + 26, wy, WHITE)
    # sea mine, spiked
    mx, my = 700, 268
    for ang in range(0, 360, 45):
        import math
        dx = int(15 * math.cos(math.radians(ang)))
        dy = int(15 * math.sin(math.radians(ang)))
        cv.line(mx, my, mx + dx, my + dy, INK)
    cv.circle(mx, my, 10, INK)
    # tanker hull + superstructure
    cv.fill_rect(700, 316, 952, 344, INK)
    cv.triangle(952, 316, 952, 344, 984, 344, INK)
    cv.fill_rect(868, 284, 916, 316, WHITE)
    cv.fill_rect(876, 292, 908, 300, BLUE)
    cv.fill_rect(884, 262, 900, 284, RED)
    cv.fill_rect(884, 258, 900, 262, INK)
    cv.line(736, 316, 736, 296, INK)
    cv.line(736, 296, 748, 306, INK)
    # explosion burst above the tanker
    ex, ey = 800, 250
    for dx, dy in ((0, -26), (18, -18), (26, 0), (18, 18), (0, 26),
                   (-18, 18), (-26, 0), (-18, -18), (9, -24), (-9, -24)):
        cv.line(ex, ey, ex + dx, ey + dy, ORANGE)
        cv.line(ex, ey, ex + dx, ey + dy, ORANGE)
    cv.circle(ex, ey, 12, ORANGE)
    cv.circle(ex, ey, 6, YELLOW)
    # smoke puffs
    cv.circle(836, 232, 10, SMOKE)
    cv.circle(856, 220, 12, SMOKE)
    cv.circle(880, 230, 9, SMOKE)
    # caption
    draw_text(cv, 648, 400, "A TANKER BURNS AFTER A MINE STRIKE", 1, GREY)


def second_story(cv):
    y = 412
    cv.hline(24, 1000, y, INK, 2)
    draw_text(cv, 24, y + 10, "CAIRO \u2014 31 DEAD", 2, RED)
    draw_text(cv, 24, y + 34, "EGYPT TANKER FIRE KILLS 31", 4, INK)
    body = ("A fuel tanker overturned and exploded on Cairo's Ring Road, "
            "charring 27 vehicles. The driver was held for speeding.")
    draw_para(cv, 24, y + 76, body, 2, INK, 760)
    # flame icon
    fx, fy = 920, y + 30
    cv.triangle(fx - 26, fy + 44, fx, fy - 10, fx + 26, fy + 44, ORANGE)
    cv.triangle(fx - 13, fy + 44, fx, fy + 8, fx + 13, fy + 44, YELLOW)
    cv.fill_rect(fx - 30, fy + 44, fx + 30, fy + 48, INK)


CARDS = [
    ("UKRAINE", "KYIV MALL HIT BY MISSILES",
     "Russian missiles strike a shopping centre in Kyiv, wounding 7. "
     "113 drones flew overnight; 3 killed in Kharkiv."),
    ("SAUDI ARABIA", "HOUTHI STRIKE AT REFINERY",
     "A projectile hits the Jazan refinery; a Nepalese worker is killed "
     "and operations halt."),
    ("THANKSGIVING, USA", "MACY'S PARADE POSTPONED",
     "A holiday storm postpones the 100th Macy's parade for the first "
     "time ever; 900,000 lose power."),
    ("WASHINGTON", "TARIFFS FOR 14 NATIONS",
     "The US unveils new tariffs on 14 economies, China capped at 20%. "
     "A hearing is set for January 25."),
    ("EUROPE", "SPAIN TO SNAP VOTE",
     "Sanchez calls an election for Sunday. Eurozone leaders pick "
     "Spain's De Cos as the next ECB chief."),
    ("GAZA", "GAZA STRIKES: 3RD NIGHT",
     "Israeli strikes kill 9 in Deir al-Balah, including a Hamas deputy "
     "minister, despite a ceasefire."),
]


def cards(cv):
    xs = (24, 352, 680)
    ys = (512, 690)
    for i, (kicker, head, body) in enumerate(CARDS):
        x = xs[i % 3]
        y = ys[i // 3]
        cv.fill_rect(x, y, x + 320, y + 4, RED)
        draw_text(cv, x, y + 12, kicker, 2, RED)
        draw_para(cv, x, y + 36, head, 3, INK, 320, leading=24)
        n_head_lines = len(wrap(head, 320 // 18))
        by = y + 36 + n_head_lines * 24 + 4
        draw_para(cv, x, by, body, 2, INK, 320, leading=15)


def markets(cv):
    y0, y1 = 872, 928
    cv.fill_rect(24, y0, 1000, y1, DARK)
    draw_text(cv, 40, y0 + 8, "MARKETS  NIKKEI +0.9%   KOSPI +0.3%   "
              "HANG SENG +1.2%   FTSE +1.8%", 2, WHITE)
    draw_text(cv, 40, y0 + 8, "MARKETS", 2, GOLD)
    draw_text(cv, 40, y0 + 30, "DAX +2.1%   STOXX +1.8%   BRENT $91.09   "
              "GOLD $3,571   US CLOSED: THANKSGIVING", 2, WHITE)


def ticker(cv):
    draw_text(cv, 24, 940,
              "ALSO: NATO AWACS OVER POLAND \u2022 GUINEA-BISSAU VOTE "
              "DELAYED TO 2028 \u2022 MYANMAR DEFIES ICJ RULING \u2022 "
              "BANK OF KOREA HIKES TO 3.25% \u2022 SPACEX CLEARED FOR "
              "1M SATELLITES", 1, INK)


def footer(cv):
    cv.hline(24, 1000, 968, INK, 1)
    draw_centered(cv, 978,
                  "SOURCES: AP \u2022 REUTERS \u2022 BARCHART \u2022 NPR "
                  "\u2022 DAILY SUMMARY  \u2014  ALL STORIES FROM THURSDAY "
                  "26 NOVEMBER 2026", 1, GREY)


# ---------------------------------------------------------------- png out
def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path, cv):
    raw = b"".join(b"\x00" + bytes(cv.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


def main():
    cv = Canvas(W, H, PAPER)
    masthead(cv)
    lead(cv)
    second_story(cv)
    cards(cv)
    markets(cv)
    ticker(cv)
    footer(cv)
    if os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    write_png(out, cv)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
