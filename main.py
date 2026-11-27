"""News poster: Friday 27 November 2026 -- "The World in One Page".

Draws a 1024x1024 newspaper front page summing up the day's world news.
Pure Python standard library only (zlib/struct for PNG, hand-drawn 5x7
bitmap font). No network, no timestamps, no randomness: every run writes
identical bytes to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Headlines verified against real reporting, researched 27 Nov 2026 ~12:45 WIB:
  - New Zealand final election results -- Reuters, 27 Nov 2026
  - Trump tells Putin to "pull back" -- Reuters, 26 Nov 2026
  - Houthi strike on Aramco Jazan refinery -- CNN / Reuters, 26-27 Nov 2026
  - AFP cyberattack, Forum platform offline -- Al Jazeera / AFP, 27 Nov 2026
  - De Cos picked as next ECB president -- Reuters / AP, 26 Nov 2026
  - Thanksgiving storm, US East Coast -- Reuters / AP, 26-27 Nov 2026
  - Brent crude near a month high -- Reuters, 27 Nov 2026
"""

import os
import struct
import zlib
from binascii import crc32

W, H = 1024, 1024
PAPER = (248, 244, 236)
INK = (17, 17, 17)
RED = (163, 29, 29)
NAVY = (31, 58, 95)
GREY = (120, 116, 108)
LIGHT = (214, 208, 196)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits ("1" = filled).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "00100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


class Canvas:
    """RGB pixel buffer with simple drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, color):
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.buf[off:off + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            off = (y * self.w + x) * 3
            self.buf[off:off + 3] = bytes(color)

    def circle(self, cx, cy, r, color, fill=False):
        # Midpoint circle; filled version draws horizontal spans.
        x, y, d = 0, r, 1 - r
        spans = []
        while x <= y:
            if fill:
                spans.append((cy - y, cx - x, cx + x))
                spans.append((cy + y, cx - x, cx + x))
                spans.append((cy - x, cx - y, cx + y))
                spans.append((cy + x, cx - y, cx + y))
            else:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.pixel(px, py, color)
            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1
        if fill:
            for yy, xa, xb in spans:
                self.fill_rect(xa, yy, xb - xa + 1, 1, color)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)
    return out


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def text_width(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(c, x, y, scale, color, s, align="left"):
    if align == "center":
        x -= text_width(s, scale) // 2
    elif align == "right":
        x -= text_width(s, scale)
    cx = x
    for ch in s:
        glyph = FONT.get(ch)
        if glyph:
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        c.fill_rect(cx + col * scale, y + row * scale,
                                    scale, scale, color)
        cx += 6 * scale


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in text.split(" "):
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_masthead(c):
    """Title + date line + rules at the top of the page."""
    y = 26
    draw_text(c, W // 2, y, 5, INK, "THE WORLD IN ONE PAGE", align="center")
    y += 5 * 7 + 10
    c.hline(36, y, W - 72, RED, 4)
    y += 10
    draw_text(c, W // 2, y, 3, RED, "FRIDAY 27 NOVEMBER 2026", align="center")
    y += 3 * 7 + 10
    c.hline(36, y, W - 72, INK, 2)
    return y + 8


LEAD = {
    "kicker": "NEW ZEALAND - FINAL RESULTS",
    "headline": ["HUNG PARLIAMENT IN WELLINGTON", "LUXON NEEDS OPPORTUNITY"],
    "summary": ("The ruling coalition took 65 of 130 seats, one short of a "
                "majority. PM Luxon must now negotiate with the centrist "
                "Opportunity Party."),
}

STORIES = [
    {
        "kicker": "UNITED STATES - UKRAINE WAR",
        "headline": "TRUMP TELLS PUTIN TO PULL BACK",
        "summary": ("Trump said he told Putin in China to pull back 'all "
                    "military aggression' in Europe to speed a deal to end "
                    "the war in Ukraine."),
    },
    {
        "kicker": "SAUDI ARABIA - ENERGY",
        "headline": "HOUTHI STRIKE HITS JAZAN REFINERY",
        "summary": ("A projectile hit Aramco's Jazan refinery, killing a "
                    "Nepali worker and halting some operations. Brent crude "
                    "neared a month high."),
    },
    {
        "kicker": "FRANCE - CYBERATTACK",
        "headline": "AFP HIT BY CYBERATTACK",
        "summary": ("Agence France-Presse took its Forum content platform "
                    "offline after an overnight intrusion. Who is behind the "
                    "attack is still unknown."),
    },
    {
        "kicker": "EUROPE - CENTRAL BANK",
        "headline": "DE COS PICKED TO LEAD THE ECB",
        "summary": ("Eurozone leaders chose Spain's Pablo Hernandez de Cos "
                    "to succeed Christine Lagarde as ECB president."),
    },
    {
        "kicker": "UNITED STATES - WEATHER",
        "headline": "THANKSGIVING STORM CUTS POWER",
        "summary": ("A storm battered the US East Coast, cutting power to "
                    "nearly a million customers and forcing the Macy's "
                    "parade to be postponed."),
    },
]

MARKETS = ("MARKETS: BRENT CRUDE $96.19, NEAR A MONTH HIGH "
           "AS GULF TENSIONS LIFT OIL")
FOOTER = "FRIDAY 27 NOVEMBER 2026 - HEADLINES AS REPORTED TODAY"


def draw_seat_chart(c, x, y):
    """130-seat parliament chart: 65 coalition, 7 Opportunity, 58 left."""
    draw_text(c, x, y, 2, INK, "SEATS IN PARLIAMENT")
    y += 20
    cell, gap = 9, 2
    seats = [NAVY] * 65 + [RED] * 7 + [GREY] * 58
    for i, color in enumerate(seats):
        row, col = divmod(i, 13)
        c.fill_rect(x + col * (cell + gap), y + row * (cell + gap),
                    cell, cell, color)
    y += 10 * (cell + gap) + 8
    draw_text(c, x, y, 2, NAVY, "65 COALITION")
    y += 16
    draw_text(c, x, y, 2, RED, "7 OPPORTUNITY")
    y += 16
    draw_text(c, x, y, 2, GREY, "58 LEFT BLOC")
    return y + 16


def draw_lead(c, y):
    x = 36
    text_w = 952 - 240
    draw_text(c, x, y, 2, RED, LEAD["kicker"])
    hy = y + 20
    for line in LEAD["headline"]:
        draw_text(c, x, hy, 4, INK, line)
        hy += 32
    lines = wrap(LEAD["summary"], text_w // 18)
    sy = hy + 4
    for line in lines:
        draw_text(c, x, sy, 3, INK, line)
        sy += 22
    chart_x = 36 + text_w + 24
    draw_seat_chart(c, chart_x, y)
    return max(sy, y + 20 + 10 * 11 + 8 + 3 * 16 + 16) + 10


def draw_story(c, y, story):
    x = 36
    draw_text(c, x, y, 2, RED, story["kicker"])
    draw_text(c, x, y + 18, 4, INK, story["headline"])
    lines = wrap(story["summary"], 952 // 18)
    sy = y + 18 + 32
    for line in lines:
        draw_text(c, x, sy, 3, INK, line)
        sy += 22
    return sy + 8


def draw_markets(c, y):
    c.fill_rect(36, y, W - 72, 34, NAVY)
    draw_text(c, W // 2, y + 10, 2, PAPER, MARKETS, align="center")
    return y + 34


def draw_footer(c, y):
    draw_text(c, W // 2, y, 2, GREY, FOOTER, align="center")
    return y + 14


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    c = Canvas(W, H, PAPER)
    y = draw_masthead(c)
    y = draw_lead(c, y)
    c.hline(36, y, W - 72, INK, 2)
    y += 10
    for story in STORIES:
        y = draw_story(c, y, story)
    y = draw_markets(c, y + 2)
    y = draw_footer(c, y + 10)
    print("bottom y:", y, "of", H)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(c))
    print("wrote", path)


if __name__ == "__main__":
    main()
