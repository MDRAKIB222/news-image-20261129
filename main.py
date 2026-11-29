#!/usr/bin/env python3
"""news-image-20261129: one image summing up Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page in pure Python 3.13 stdlib
(zlib + struct PNG encoder, hand-drawn 5x7 bitmap font, vector scenes).
No network at run time; every story is baked in below and was verified
against live reporting on 29 Nov 2026 (see NOTES.md).
Deterministic: same bytes on every run.
Writes to $MAKEFUN_OUTPUT_DIR/entry.png, default /output/entry.png.
"""
import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (18, 18, 18)
NAVY = (18, 40, 75)
NAVY2 = (28, 58, 105)
RED = (178, 34, 24)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
GREY = (90, 88, 80)
LIGHT = (232, 226, 210)
CARD = (255, 255, 255)
BLUE = (31, 92, 168)
TEAL = (14, 122, 110)
AMBER = (176, 110, 8)
GREEN = (46, 125, 50)
PURPLE = (106, 62, 158)
ORANGE = (196, 92, 8)

REGION_COLORS = {
    "EUROPE": BLUE, "ASIA": TEAL, "MIDDLE EAST": AMBER,
    "AMERICAS": GREEN, "TECH": PURPLE, "SPORT": ORANGE,
}

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, "1" = ink.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.set(xx, yy, c)

    def glyph(self, x, y, ch, scale, c):
        g = FONT.get(ch.upper(), FONT["?"])
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, c, max_chars, line_h=None, max_lines=None):
        lh = line_h or (7 * scale + 3)
        yy = y
        lines = wrap_text(s, max_chars)
        if max_lines is not None:
            lines = lines[:max_lines]
        for ln in lines:
            self.text(x, yy, ln, scale, c)
            yy += lh
        return yy


# ---------------------------------------------------------------- PNG
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF)


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- stories
# Each story: (region, date_tag, headline, body, icon, utc_note)
# Dates are the event dates; every story was first reported / in the news
# on 29 Nov 2026 (see NOTES.md). Audit below enforces the date range.
HERO = ("EUROPE", "29 NOV",
        "SPAIN VOTES",
        "Snap election: 38.7m Spaniards vote as PM Sanchez fights to stay on. "
        "Polls put Feijoo's People's Party ahead, with far-right Vox in sight "
        "of government for the first time since Franco.")

STORIES = [
    ("ASIA", "29 NOV", "TAIWAN VOTES",
     "Local '9-in-1' polls and a nuclear-power vote; Taipei's mayor "
     "re-elected in a tight race.", "ballot"),
    ("ASIA", "28 NOV", "MYANMAR STRIKES",
     "About 60 killed in 3 days of air strikes; a wedding venue in Moe "
     "Bye is hit, 21 dead.", "burst"),
    ("AMERICAS", "28 NOV", "LA QUAKE M5.0",
     "Quake off Manhattan Beach shakes Los Angeles; 40+ aftershocks, a "
     "Delta flight aborts landing.", "quake"),
    ("EUROPE", "29 NOV", "UKRAINE: DRONES",
     "Russian drones kill at least 10 civilians; Russia claims 1,246 "
     "Ukrainian drones downed.", "burst"),
    ("MIDDLE EAST", "29 NOV", "HORMUZ TENSIONS",
     "Iran says Hormuz 'will remain closed' until its terms are met; US "
     "strikes a runner.", "ship"),
    ("EUROPE", "28 NOV", "CANARY BOAT: 14 DEAD",
     "Fourteen migrants dead on a boat of about 100 off El Hierro; record "
     "arrivals strain islands.", "boat"),
    ("EUROPE", "27 NOV", "PUTIN'S NEW SUB",
     "Nuclear sub 'Perm' joins the navy, first Zircon carrier; five more "
     "subs by 2030.", "sub"),
    ("TECH", "27 NOV", "OPENAI v APPLE",
     "OpenAI countersues Apple in San Jose, alleging trade-secret theft "
     "and supplier pressure.", "chip"),
    ("MIDDLE EAST", "29 NOV", "ISRAEL UNITY TALKS",
     "Eisenkot invites Netanyahu to unity talks after offering a rotating "
     "premiership.", "talks"),
    ("SPORT", "28 NOV", "BRENTFORD 4-0 UTD",
     "Brentford thrash Manchester United 4-0 at Old Trafford on "
     "Pochettino's first home game.", "ball"),
    ("SPORT", "29 NOV", "MESSI'S TITLE OVER",
     "Columbus Crew beat Inter Miami 1-0 to end Messi's MLS title defence "
     "in the playoffs.", "ball"),
    ("SPORT", "29 NOV", "INDIA v NZ, DAY 3",
     "Christchurch: India 206-8 reply to NZ 356; Jurel 55 not out, "
     "follow-on avoided.", "bat"),
]

TIMELINE = [
    ("27 NOV", "OPENAI SUES APPLE"),
    ("28 NOV", "LA QUAKE; AFGHAN BLAST"),
    ("28 NOV", "BRENTFORD 4-0 UTD"),
    ("29 NOV", "SPAIN + TAIWAN VOTE"),
    ("29 NOV", "INDIA 206-8 V NZ"),
    ("30 NOV", "DUTERTE TRIAL OPENS"),
]


def audit():
    """In-code date-check audit: every story date must be 27-30 Nov 2026
    and the day summed up is Sunday 29 November 2026."""
    ok_days = {"27 NOV", "28 NOV", "29 NOV", "30 NOV"}
    assert HERO[1] == "29 NOV", "hero must be dated 29 Nov"
    for s in STORIES:
        assert s[1] in ok_days, "bad date tag: %r" % (s,)
    for t in TIMELINE:
        assert t[0] in ok_days, "bad timeline date: %r" % (t,)
    assert len(STORIES) == 12, "expect 12 cards + hero = 13 stories"
    print("AUDIT OK: 13 stories (1 hero + 12 cards) + 2 timeline-only "
          "(Afghan blast, Duterte trial), dates 27-30 Nov 2026, "
          "day = Sunday 29 Nov 2026")


# ---------------------------------------------------------------- icons
def draw_icon(cv, x, y, s, kind, c):
    """Small vector scene, s = box size, top-left (x, y)."""
    if kind == "ballot":
        cv.rect(x + s // 5, y + s // 3, s * 3 // 5, s // 2, c)
        cv.line(x + s // 4, y + s // 2, x + s // 2, y + s * 3 // 4, WHITE, 3)
        cv.line(x + s // 2, y + s * 3 // 4, x + s * 4 // 5, y + s // 6, WHITE, 3)
        cv.rect(x + s // 5, y + s // 3, s * 3 // 5, 4, WHITE)
    elif kind == "burst":
        cx, cy, r = x + s // 2, y + s // 2, s // 2 - 2
        for k in range(8):
            import math
            a = k * 3.14159 / 4
            cv.line(cx, cy, int(cx + r * 1.4 * math.cos(a)),
                    int(cy + r * 1.4 * math.sin(a)), c, 3)
        cv.circle(cx, cy, r // 2, GOLD)
        cv.circle(cx, cy, r // 4, RED)
    elif kind == "quake":
        pts = [(x + 2, y + s // 2), (x + s // 4, y + s // 4),
               (x + s // 2, y + s * 3 // 4), (x + s * 3 // 4, y + s // 4),
               (x + s - 2, y + s // 2)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], c, 3)
        cv.line(x, y + s - 4, x + s, y + s - 4, c, 2)
    elif kind == "ship":
        cv.rect(x + s // 6, y + s // 2, s * 2 // 3, s // 4, c)
        cv.triangle([(x + s // 6, y + s // 2), (x + s // 6, y + s // 4),
                     (x + s // 3, y + s // 2)], c)
        cv.line(x + s // 6, y + s * 3 // 4, x + s, y + s * 3 // 4, BLUE, 3)
        cv.line(x + s // 8, y + s - 6, x + s * 7 // 8, y + s - 6, BLUE, 2)
    elif kind == "boat":
        cv.rect(x + s // 8, y + s // 2, s * 3 // 4, s // 5, c)
        cv.triangle([(x + s // 8, y + s // 2), (x + s // 4, y + s // 4),
                     (x + s // 2, y + s // 2)], c)
        for wx in range(0, 4):
            cv.line(x + wx * s // 4, y + s * 4 // 5,
                    x + wx * s // 4 + s // 8, y + s * 4 // 5, BLUE, 2)
    elif kind == "sub":
        cv.circle(x + s // 2, y + s // 2, s // 4, c)
        cv.rect(x + s // 8, y + s // 2 - s // 8, s * 3 // 4, s // 4, c)
        cv.rect(x + s // 2 - 3, y + s // 4, 8, s // 4, c)
        cv.line(x, y + s * 3 // 4, x + s, y + s * 3 // 4, BLUE, 3)
    elif kind == "chip":
        cv.rect(x + s // 4, y + s // 4, s // 2, s // 2, c)
        cv.rect(x + s // 3, y + s // 3, s // 6, s // 6, WHITE)
        for k in range(3):
            cv.line(x + s // 4 + k * s // 4, y + s // 8,
                    x + s // 4 + k * s // 4, y + s // 4, c, 2)
            cv.line(x + s // 4 + k * s // 4, y + s * 3 // 4,
                    x + s // 4 + k * s // 4, y + s * 7 // 8, c, 2)
    elif kind == "gavel":
        cv.line(x + s // 4, y + s // 4, x + s * 3 // 4, y + s // 2, c, 5)
        cv.line(x + s // 2, y + s // 2, x + s * 3 // 4, y + s * 3 // 4, c, 4)
        cv.rect(x + s // 6, y + s * 3 // 4, s * 2 // 3, 5, c)
    elif kind == "talks":
        cv.circle(x + s // 3, y + s // 2, s // 6, c)
        cv.circle(x + s * 2 // 3, y + s // 2, s // 6, GOLD)
        cv.line(x + s // 3, y + s // 2, x + s * 2 // 3, y + s // 2, c, 3)
        cv.line(x + s // 2 - s // 6, y + s * 3 // 4, x + s // 2 + s // 6,
                y + s * 3 // 4, GREEN, 3)
    elif kind == "ball":
        cv.circle(x + s // 2, y + s // 2, s // 3, c)
        cv.circle(x + s // 2, y + s // 2, s // 8, WHITE)
        cv.line(x + s // 2, y + s // 6, x + s // 2, y + s // 3, WHITE, 2)
        cv.line(x + s // 2, y + s * 2 // 3, x + s // 2, y + s * 5 // 6, WHITE, 2)
    elif kind == "bat":
        cv.line(x + s // 4, y + s // 4, x + s * 3 // 4, y + s * 3 // 4, c, 5)
        cv.circle(x + s * 3 // 4, y + s // 4, s // 8, RED)
        cv.line(x + s // 6, y + s * 5 // 6, x + s * 5 // 6, y + s * 5 // 6, GREEN, 3)


# ---------------------------------------------------------------- layout
def build():
    audit()
    cv = Canvas(W, H, PAPER)

    # --- masthead
    cv.rect(0, 0, W, 104, NAVY)
    cv.rect(0, 104, W, 5, GOLD)
    cv.text_center(W // 2, 12, "THE WORLD IN ONE DAY", 4, WHITE)
    cv.text_center(W // 2, 44, "SUNDAY 29 NOVEMBER 2026", 5, GOLD)
    cv.text_center(W // 2, 82, "15 STORIES  -  6 REGIONS  -  ONE DAY'S NEWS",
                   2, WHITE)

    # --- hero: Spain votes
    hx, hy, hw, hh = 16, 122, W - 32, 150
    cv.rect(hx, hy, hw, hh, CARD)
    cv.rect(hx, hy, hw, 6, RED)
    cv.rect(hx, hy + 6, 6, hh - 6, RED)
    # ballot-box scene on the right
    sx, sy = hx + hw - 210, hy + 10
    cv.rect(sx, sy, 180, 130, LIGHT)
    cv.rect(sx + 45, sy + 55, 90, 60, RED)
    cv.rect(sx + 45, sy + 55, 90, 10, WHITE)
    cv.line(sx + 60, sy + 85, sx + 85, sy + 105, WHITE, 5)
    cv.line(sx + 85, sy + 105, sx + 125, sy + 55, WHITE, 5)
    cv.circle(sx + 90, sy + 28, 16, GOLD)
    cv.text(sx + 18, sy + 118, "38.7M VOTE", 2, INK)
    # hero text on the left
    tx = hx + 20
    cv.text(tx, hy + 14, "LEAD STORY  -  EUROPE", 2, RED)
    cv.text(tx, hy + 34, HERO[2], 6, NAVY)
    cv.text(tx, hy + 80, "29 NOV 2026  -  MADRID", 2, GREY)
    cv.para(tx, hy + 98, HERO[3], 2, INK, 66, line_h=16)

    # --- section divider
    cv.rect(16, 280, W - 32, 28, NAVY2)
    cv.text(28, 287, "AROUND THE WORLD", 3, WHITE)
    cv.text(W - 28 - text_width("ALL DATED 27-30 NOV 2026", 2), 289,
            "ALL DATED 27-30 NOV 2026", 2, GOLD)

    # --- story cards: 3 cols x 4 rows = 12 cards
    cols, rows = 3, 4
    gx, gy = 16, 316
    cw = (W - 32 - (cols - 1) * 10) // cols
    ch = 140
    # 14 cards in 3 cols: rows of 3,3,3,3,2 -> use 5 rows, last row 2 cards
    for i, (region, date, head, body, icon) in enumerate(STORIES):
        r, c = divmod(i, cols)
        x = gx + c * (cw + 10)
        y = gy + r * (ch + 8)
        col = REGION_COLORS[region]
        cv.rect(x, y, cw, ch, CARD)
        cv.rect(x, y, cw, 5, col)
        cv.rect(x, y + 5, 3, ch - 5, col)
        # icon box
        ix, iy = x + 10, y + 16
        draw_icon(cv, ix, iy, 52, icon, col)
        tx2 = x + 72
        cv.text(tx2, y + 12, region + "  -  " + date, 2, col)
        # headline, up to 2 lines
        maxc = (cw - 82) // 18
        hlines = wrap_text(head, maxc)
        yy = y + 30
        for ln in hlines[:2]:
            cv.text(tx2, yy, ln, 3, INK)
            yy += 22
        cv.para(x + 10, yy + 4, body, 2, INK, (cw - 20) // 12, line_h=15,
                max_lines=4)

    # --- timeline strip
    ty = gy + rows * (ch + 8) + 4
    cv.rect(16, ty, W - 32, 58, NAVY)
    cv.text(28, ty + 7, "THE DAY IN DATES", 2, GOLD)
    cv.line(28, ty + 36, W - 28, ty + 36, GOLD, 2)
    seg = (W - 56) // len(TIMELINE)
    for i, (d, label) in enumerate(TIMELINE):
        cx = 28 + seg * i + seg // 2
        cv.circle(cx, ty + 36, 5, GOLD)
        cv.text_center(cx, ty + 21, d, 2, WHITE)
        cv.text_center(cx, ty + 44, label, 1, WHITE)

    # --- footer
    fy = ty + 66
    cv.text_center(W // 2, fy, "SOURCES: REUTERS, AFP, AP, CNN, BBC, THE HINDU, "
                   "MANILA TIMES, DAWN, USGS", 2, GREY)
    cv.text_center(W // 2, fy + 18,
                   "EVERY STORY HAPPENED OR WAS FIRST REPORTED 27-30 NOV 2026",
                   2, GREY)
    return cv


def main():
    cv = build()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))
    assert size <= 1048576, "PNG over 1 MiB: %d" % size
    print("SIZE OK: %d bytes <= 1048576" % size)


if __name__ == "__main__":
    main()
