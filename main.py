#!/usr/bin/env python3
"""Draw a one-page newspaper front page summing up Saturday 5 December 2026.

Five stories, all first reported on 4-5 December 2026 and checked against
Al Jazeera, Reuters, the Wall Street Journal, the BBC and The Hindu:

  1. Lebanon: a grenade and gunfire wound three soldiers on Beirut's
     airport road; Hezbollah calls a "Friday of Rage" (Al Jazeera, 4 Dec).
  2. USA: former Trump national security adviser John Bolton is sentenced
     to six months in prison and a $2.25m fine (4 Dec).
  3. Markets: bitcoin crashes below $50,000, its worst week since the
     FTX collapse of November 2022 (Wall Street Journal, 4 Dec).
  4. Asia: Kim Jong Un returns home after his first state visit to
     China, calling ties a "new higher stage" (Reuters / KCNA, 4 Dec).
  5. Sport: Gukesh draws game nine of the world chess championship in
     Geneva; Sindarov still leads 5.5-3.5 (The Hindu, 5 Dec).

Pure standard library: a small pixel canvas, a hand-set 5x7 bitmap font
and a hand-rolled PNG encoder. No network, no randomness, no clock, so
every run writes byte-identical output.
"""

import binascii
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 230)
INK = (24, 24, 28)
NAVY = (16, 32, 64)
RED = (178, 34, 34)
GOLD = (198, 154, 52)
TEAL = (14, 92, 96)
WHITE = (255, 255, 255)
GREY = (110, 108, 100)
LIGHT = (232, 226, 212)
ORANGE = (232, 120, 30)
GREEN = (34, 120, 60)
SKY = (30, 48, 84)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is seven rows of five cells; '#' is ink.
# ---------------------------------------------------------------------------

GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}

CHAR_W = 5
CHAR_H = 7


class Sheet:
    """A plain RGB canvas with filled shapes and bitmap text."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            at = (y * self.width + x) * 3
            self.pixels[at:at + 3] = bytes(colour)

    def fill(self, colour):
        self.pixels = bytearray(colour * (self.width * self.height))

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, colour)

    def frame(self, x, y, w, h, colour, thickness=2):
        self.rect(x, y, w, thickness, colour)
        self.rect(x, y + h - thickness, w, thickness, colour)
        self.rect(x, y, thickness, h, colour)
        self.rect(x + w - thickness, y, thickness, h, colour)

    def line(self, x0, y0, x1, y1, colour):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, radius, colour):
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= radius * radius:
                    self.put(xx, yy, colour)

    def ring(self, cx, cy, radius, colour, thickness=3):
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (radius - thickness) ** 2 < d2 <= radius * radius:
                    self.put(xx, yy, colour)

    def poly(self, points, colour):
        """Fill a polygon by scanning each row between its edges."""
        top = min(y for _, y in points)
        bottom = max(y for _, y in points)
        for yy in range(top, bottom + 1):
            cuts = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    cuts.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            cuts.sort()
            for i in range(0, len(cuts) - 1, 2):
                for xx in range(int(cuts[i]), int(cuts[i + 1]) + 1):
                    self.put(xx, yy, colour)

    def glyph(self, x, y, char, scale, colour):
        rows = GLYPHS.get(char, GLYPHS[' '])
        for row, bits in enumerate(rows):
            for col, bit in enumerate(bits):
                if bit == '1':
                    self.rect(x + col * scale, y + row * scale,
                              scale, scale, colour)

    def text(self, x, y, string, scale, colour):
        for char in string:
            self.glyph(x, y, char, scale, colour)
            x += (CHAR_W + 1) * scale

    def text_width(self, string, scale):
        return len(string) * (CHAR_W + 1) * scale - scale

    def centred(self, cx, y, string, scale, colour):
        self.text(cx - self.text_width(string, scale) // 2, y,
                  string, scale, colour)

    def para(self, x, y, string, max_width, scale, colour, leading=None):
        """Greedy word wrap; returns the y just below the last line."""
        if leading is None:
            leading = CHAR_H * scale + 4 * scale // 2
        unit = (CHAR_W + 1) * scale
        line = ""
        for word in string.split(" "):
            trial = word if not line else line + " " + word
            if len(trial) * unit - scale <= max_width or not line:
                line = trial
            else:
                self.text(x, y, line, scale, colour)
                y += leading
                line = word
        if line:
            self.text(x, y, line, scale, colour)
            y += leading
        return y


# ---------------------------------------------------------------------------
# PNG encoding (hand-rolled, deterministic).
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path, sheet):
    raw = b"".join(
        b"\x00" + bytes(sheet.pixels[y * sheet.width * 3:
                                      (y + 1) * sheet.width * 3])
        for y in range(sheet.height))
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", sheet.width,
                                       sheet.height, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(raw, 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)


# ---------------------------------------------------------------------------
# Illustrations. Each draws inside the (x, y, w, h) box it is given.
# ---------------------------------------------------------------------------

def draw_beirut(sheet, x, y, w, h):
    """Night skyline on the airport road, with the blast's orange burst."""
    sheet.rect(x, y, w, h, SKY)
    for star_x, star_y in ((18, 14), (52, 30), (96, 10), (150, 26),
                           (210, 12), (260, 34), (320, 16), (380, 28),
                           (430, 12)):
        sheet.disc(x + star_x, y + star_y, 2, WHITE)
    sheet.disc(x + w - 70, y + 34, 22, (226, 220, 196))
    sheet.disc(x + w - 78, y + 28, 20, (226, 220, 196))
    # Skyline silhouettes.
    base = y + h - 58
    sheet.rect(x + 8, base - 74, 52, 74, INK)
    sheet.rect(x + 68, base - 46, 44, 46, INK)
    sheet.rect(x + 120, base - 92, 56, 92, INK)
    sheet.rect(x + 184, base - 60, 48, 60, INK)
    sheet.rect(x + 240, base - 84, 60, 84, INK)
    sheet.rect(x + 308, base - 52, 46, 52, INK)
    sheet.rect(x + 362, base - 70, 54, 70, INK)
    sheet.rect(x + 424, base - 44, 44, 44, INK)
    for wx in (20, 36, 82, 96, 134, 150, 164, 196, 216, 254, 270, 286,
               320, 336, 374, 390, 406, 436, 452):
        sheet.rect(x + wx, base - 58, 6, 8, GOLD)
    # Blast burst above the road.
    cx, cy = x + w // 2, base - 118
    sheet.disc(cx, cy, 34, ORANGE)
    sheet.disc(cx, cy, 22, GOLD)
    sheet.disc(cx, cy, 12, WHITE)
    for dx, dy in ((-52, -18), (54, -22), (-40, 26), (44, 24),
                   (0, -52), (-64, 4), (66, 2), (10, 46)):
        sheet.line(cx, cy, cx + dx, cy + dy, ORANGE)
    # The airport road.
    sheet.rect(x, base, w, 58, (52, 52, 56))
    sheet.rect(x, base, w, 4, WHITE)
    for dash in range(0, w, 46):
        sheet.rect(x + dash, base + 28, 26, 5, GOLD)


def draw_court(sheet, x, y, w, h):
    """A courthouse front: columns, pediment and a gavel below."""
    sheet.rect(x, y, w, h, LIGHT)
    sheet.poly([(x + 10, y + 34), (x + w - 10, y + 34),
                (x + w // 2, y + 6)], NAVY)
    sheet.disc(x + w // 2, y + 22, 7, GOLD)
    sheet.rect(x + 8, y + 34, w - 16, 8, NAVY)
    for i in range(4):
        cx = x + 34 + i * ((w - 68) // 3)
        sheet.rect(cx - 9, y + 42, 18, h - 78, NAVY)
        sheet.rect(cx - 13, y + 42, 26, 6, NAVY)
        sheet.rect(cx - 13, y + h - 42, 26, 6, NAVY)
    sheet.rect(x + 8, y + h - 36, w - 16, 10, NAVY)
    # Gavel resting on the steps: short handle, red head.
    sheet.line(x + 22, y + h - 18, x + 62, y + h - 32, INK)
    sheet.line(x + 22, y + h - 14, x + 62, y + h - 28, INK)
    sheet.rect(x + 58, y + h - 46, 42, 18, RED)
    sheet.rect(x + 58, y + h - 46, 42, 4, GOLD)


def draw_market(sheet, x, y, w, h):
    """A gold coin over a falling red chart line."""
    sheet.rect(x, y, w, h, (20, 26, 30))
    for gx in range(x + 12, x + w - 8, 24):
        sheet.line(gx, y + 10, gx, y + h - 10, (36, 44, 50))
    for gy in range(y + 12, y + h - 8, 24):
        sheet.line(x + 10, gy, x + w - 10, gy, (36, 44, 50))
    sheet.disc(x + 52, y + 44, 30, GOLD)
    sheet.ring(x + 52, y + 44, 30, (150, 112, 30), 3)
    sheet.text(x + 52 - 9, y + 44 - 14, "B", 4, (120, 84, 12))
    sheet.line(x + 14, y + 26, x + 96, y + 52, RED)
    sheet.line(x + 96, y + 52, x + 150, y + 48, RED)
    sheet.line(x + 150, y + 48, x + 210, y + 84, RED)
    sheet.line(x + 210, y + 84, x + w - 16, y + h - 22, RED)
    sheet.poly([(x + w - 16, y + h - 22), (x + w - 34, y + h - 30),
                (x + w - 30, y + h - 8)], RED)
    sheet.text(x + w - 104, y + 12, "-7.4%", 2, RED)


def draw_train(sheet, x, y, w, h):
    """A red locomotive crossing a bridge at dawn."""
    sheet.rect(x, y, w, h, (238, 214, 178))
    sheet.disc(x + w - 44, y + 26, 20, GOLD)
    sheet.rect(x, y + h - 46, w, 46, TEAL)
    sheet.rect(x, y + h - 46, w, 4, NAVY)
    # Bridge piers.
    for px in (30, 110, 190, 270):
        sheet.rect(x + px, y + h - 42, 16, 42, NAVY)
    # Locomotive and two carriages.
    sheet.rect(x + 18, y + 26, 130, 58, RED)
    sheet.rect(x + 18, y + 26, 130, 10, (140, 20, 20))
    sheet.rect(x + 118, y + 34, 30, 22, WHITE)
    sheet.rect(x + 30, y + 34, 72, 22, WHITE)
    sheet.rect(x + 156, y + 38, 74, 46, (196, 52, 52))
    sheet.rect(x + 168, y + 46, 50, 18, WHITE)
    sheet.rect(x + 238, y + 38, 74, 46, (196, 52, 52))
    sheet.rect(x + 250, y + 46, 50, 18, WHITE)
    sheet.rect(x + 18, y + 84, w - 36, 6, INK)
    for wx in (44, 84, 124, 180, 224, 264, 304):
        sheet.disc(x + wx, y + 96, 9, INK)
        sheet.disc(x + wx, y + 96, 4, GREY)
    # Flag on the locomotive.
    sheet.line(x + 60, y + 26, x + 60, y + 6, INK)
    sheet.poly([(x + 60, y + 6), (x + 92, y + 12), (x + 60, y + 18)],
               GOLD)


def draw_chess(sheet, x, y, w, h):
    """An 8x8 board, mid-game, with a white king and a black queen."""
    sheet.rect(x, y, w, h, INK)
    cell = min(w, h) // 8
    ox = x + (w - cell * 8) // 2
    oy = y + (h - cell * 8) // 2
    for row in range(8):
        for col in range(8):
            colour = WHITE if (row + col) % 2 == 0 else (120, 90, 60)
            sheet.rect(ox + col * cell, oy + row * cell, cell, cell,
                       colour)
    # White king on e1, black queen on d8: discs with a crown notch.
    kx, ky = ox + 4 * cell + cell // 2, oy + 7 * cell + cell // 2
    sheet.disc(kx, ky, cell // 2 - 2, WHITE)
    sheet.ring(kx, ky, cell // 2 - 2, INK, 2)
    sheet.poly([(kx - 7, ky - 8), (kx - 3, ky - 16), (kx, ky - 9),
                (kx + 3, ky - 16), (kx + 7, ky - 8)], GOLD)
    qx, qy = ox + 3 * cell + cell // 2, oy + cell // 2
    sheet.disc(qx, qy, cell // 2 - 2, INK)
    sheet.ring(qx, qy, cell // 2 - 2, GOLD, 2)
    sheet.poly([(qx - 7, qy - 8), (qx - 3, qy - 16), (qx, qy - 9),
                (qx + 3, qy - 16), (qx + 7, qy - 8)], RED)
    # Two pawns.
    sheet.disc(ox + 2 * cell + cell // 2, oy + 5 * cell + cell // 2,
               cell // 4, WHITE)
    sheet.disc(ox + 5 * cell + cell // 2, oy + 2 * cell + cell // 2,
               cell // 4, INK)


# ---------------------------------------------------------------------------
# Page layout: a newspaper front page.
# ---------------------------------------------------------------------------

def story_card(sheet, x, y, w, h, bar, kicker, lines, body, picture):
    """One story tile: colour bar, kicker, headline, body, picture."""
    sheet.rect(x, y, w, h, WHITE)
    sheet.frame(x, y, w, h, INK, 2)
    sheet.rect(x, y, w, 8, bar)
    sheet.text(x + 16, y + 20, kicker, 2, bar)
    hy = y + 46
    for line in lines:
        sheet.text(x + 16, hy, line, 2, INK)
        hy += 18
    sheet.para(x + 16, hy + 8, body, w - 32, 2, INK)
    picture(sheet, x + 16, y + h - 104, w - 32, 88)


def build_page():
    sheet = Sheet(WIDTH, HEIGHT, PAPER)

    # Masthead.
    sheet.rect(0, 0, WIDTH, 116, NAVY)
    sheet.centred(WIDTH // 2, 18, "THE WORLD IN ONE DAY", 4, WHITE)
    sheet.centred(WIDTH // 2, 72, "SATURDAY, 5 DECEMBER 2026", 2, GOLD)
    sheet.rect(0, 112, WIDTH, 4, GOLD)

    # Lead story: Lebanon.
    sheet.rect(24, 132, 976, 288, WHITE)
    sheet.frame(24, 132, 976, 288, INK, 2)
    sheet.rect(24, 132, 10, 288, RED)
    sheet.text(52, 148, "LEBANON - MIDDLE EAST", 2, RED)
    for i, line in enumerate(("GRENADE WOUNDS THREE",
                             "SOLDIERS IN BEIRUT AS",
                             "HEZBOLLAH CALLS",
                             "'FRIDAY OF RAGE'")):
        sheet.text(52, 178 + i * 27, line, 3, INK)
    sheet.para(52, 296,
               "A GRENADE AND GUNFIRE HIT AN ARMY PATROL ON THE "
               "AIRPORT ROAD. THE ARMY IS INVESTIGATING AS "
               "HEZBOLLAH SUPPORTERS BLOCK ROADS.",
               420, 2, INK)
    draw_beirut(sheet, 500, 148, 476, 256)
    sheet.centred(738, 408, "BEIRUT AIRPORT ROAD, AFTER DARK", 1, GREY)

    # Middle row: three stories.
    story_card(sheet, 24, 436, 320, 280, NAVY, "USA - JUSTICE",
               ("BOLTON GETS SIX MONTHS", "IN PRISON"),
               "EX-TRUMP ADVISER JAILED FOR MISHANDLING CLASSIFIED "
               "NOTES. ALSO FINED $2.25M.",
               draw_court)
    story_card(sheet, 352, 436, 320, 280, RED, "MARKETS - CRYPTO",
               ("BITCOIN CRASHES BELOW", "$50,000"),
               "WORST WEEK SINCE 2022 AS AI ENCRYPTION FEARS "
               "SHAKE CRYPTO.",
               draw_market)
    story_card(sheet, 680, 436, 320, 280, TEAL, "ASIA - DIPLOMACY",
               ("KIM RETURNS HOME AFTER", "CHINA VISIT"),
               "FIRST STATE VISIT IN 44 YEARS ENDS. TIES REACH A "
               "'NEW HIGHER STAGE'.",
               draw_train)

    # Bottom row: chess on the left, in-brief on the right.
    sheet.rect(24, 732, 488, 176, WHITE)
    sheet.frame(24, 732, 488, 176, INK, 2)
    sheet.text(40, 748, "SPORT - WORLD CHESS", 2, TEAL)
    sheet.text(40, 776, "GUKESH DRAWS GAME 9", 2, INK)
    sheet.text(40, 794, "IN GENEVA", 2, INK)
    sheet.para(40, 824,
               "SINDAROV STILL LEADS 5.5-3.5 IN THE WORLD TITLE "
               "MATCH.",
               300, 2, INK)
    draw_chess(sheet, 356, 744, 140, 140)

    sheet.rect(528, 732, 472, 176, NAVY)
    sheet.text(548, 748, "IN BRIEF", 2, GOLD)
    sheet.para(548, 776,
               "- FORT HOOD: TOP COURT REFUSES TO STOP TODAY'S "
               "EXECUTION.",
               432, 2, WHITE)
    sheet.para(548, 820,
               "- US PAYROLLS FALL BY 6,000 IN NOVEMBER, FAR BELOW "
               "FORECASTS.",
               432, 2, WHITE)
    sheet.para(548, 864,
               "- HEAVY RAINS FLOOD DISPLACEMENT CAMPS IN GAZA.",
               432, 2, WHITE)

    # Footer.
    sheet.rect(0, 920, WIDTH, 3, GOLD)
    sheet.centred(WIDTH // 2, 936,
                  "FIRST REPORTED 4-5 DECEMBER 2026 - SOURCES: AL "
                  "JAZEERA - REUTERS - WSJ - BBC - THE HINDU",
                  1, GREY)
    sheet.centred(WIDTH // 2, 954,
                  "DRAWN ENTIRELY BY CODE - NO PHOTOGRAPHS",
                  1, GREY)
    return sheet


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), build_page())


if __name__ == "__main__":
    main()
