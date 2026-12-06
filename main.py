#!/usr/bin/env python3
"""NEWS06 — poster renderer for make.fun news-image-20261206.

Stdlib only. Draws a 1024x1024 newspaper poster summing up the world news
of Sunday 6 December 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output). Deterministic: no timestamps, no randomness, no network.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows of 5 cells, '#' = ink. Uppercase-only design on purpose:
# the whole poster is set in newspaper capitals.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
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
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "00100", "00100", "00100", "00100", "00010"),
    ')': ("01000", "00100", "00100", "00100", "00100", "00100", "01000"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '&': ("01110", "10001", "10001", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "10110", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10111", "10000", "01110"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    'X2': ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),  # x mark
}
# degree sign and bullet live in the font under private keys
FONT['\u00b0'] = ("01100", "10010", "01100", "00000", "00000", "00000", "00000")
FONT['\u2022'] = ("00000", "00000", "01100", "01100", "00000", "00000", "00000")

ADV = 6  # glyph advance in font units (5 px + 1 px gap)


def text_w(s, scale):
    return len(s) * ADV * scale - scale


def draw_text(img, x, y, s, scale, color):
    """Draw uppercase text (unknown chars become space)."""
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == '1':
                    fill_rect(img, cx + c * scale, y + r * scale, scale, scale, color)
        cx += ADV * scale
    return cx


def wrap(s, max_chars):
    """Greedy word wrap, returns list of lines (each <= max_chars)."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        cand = w if not cur else cur + ' ' + w
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(img, x, y, s, scale, color, max_chars, leading=None):
    lines = wrap(s, max_chars)
    lh = 7 * scale + (leading if leading is not None else max(1, scale // 2))
    for i, ln in enumerate(lines):
        draw_text(img, x, y + i * lh, ln, scale, color)
    return y + len(lines) * lh


# ---------------------------------------------------------------- canvas
PAPER = (251, 247, 236)
INK = (17, 17, 17)
RED = (178, 34, 34)
NAVY = (27, 58, 92)
TEAL = (0, 110, 110)
GOLD = (176, 124, 0)
GREY = (90, 86, 76)
LIGHT = (238, 232, 214)
WHITE = (255, 255, 255)
SKY = (120, 170, 210)
SEA = (70, 130, 180)


def new_canvas():
    img = bytearray(W * H * 3)
    for i in range(0, len(img), 3):
        img[i], img[i + 1], img[i + 2] = PAPER
    return img


def put(img, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        img[o], img[o + 1], img[o + 2] = color


def fill_rect(img, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            img[o], img[o + 1], img[o + 2] = color
            o += 3


def hline(img, x, y, w, color, t=1):
    fill_rect(img, x, y, w, t, color)


def vline(img, x, y, h, color, t=1):
    fill_rect(img, x, y, t, h, color)


def line(img, x0, y0, x1, y1, color):
    """Bresenham line."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(img, cx, cy, r, color, filled=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if filled:
                if d2 <= r * r:
                    put(img, xx, yy, color)
            else:
                if r * r - 2 * r <= d2 <= r * r:
                    put(img, xx, yy, color)


def triangle(img, pts, color):
    """Filled triangle via scanline fill."""
    (x0, y0), (x1, y1), (x2, y2) = pts
    ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
    for yy in range(ymin, ymax + 1):
        xs = []
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2)), ((x2, y2), (x0, y0))):
            if ay == by:
                continue
            if min(ay, by) <= yy < max(ay, by) or (yy == ymax and yy == max(ay, by)):
                t = (yy - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        if len(xs) >= 2:
            xa, xb = int(min(xs)), int(max(xs))
            for xx in range(xa, xb + 1):
                put(img, xx, yy, color)


def poly(img, pts, color):
    """Filled polygon (convex-ish) via fan triangulation."""
    for i in range(1, len(pts) - 1):
        triangle(img, (pts[0], pts[i], pts[i + 1]), color)


# ---------------------------------------------------------------- PNG
def _chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def png_bytes(img):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += img[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))

# ---------------------------------------------------------------- content
# All stories dated / first reported Sunday 6 December 2026 (UTC).
# Sources are listed in SOURCES.md next to this file.
LEADS = [
    dict(tag="USA", color=RED, head="FORT HOOD GUNMAN EXECUTED",
         body="Hasan executed by firing squad - first US military execution in 65 years.",
         icon="scales"),
    dict(tag="MIDDLE EAST", color=NAVY, head="GAZA BRACES FOR NEW STORM",
         body="Earlier storms hit 220,000 people and wrecked 103,000 tents.",
         icon="storm"),
    dict(tag="MIDDLE EAST", color=TEAL, head="FIVE TANKERS ABLAZE IN HORMUZ",
         body="Iran's Guards say the ships broke rules as oil routes stay on edge.",
         icon="ship"),
]

NUMBERS = [
    ("65", "YEARS SINCE THE LAST US MILITARY EXECUTION"),
    ("$1.5T", "PENTAGON BUDGET SOUGHT BY HEGSETH FOR 2027"),
    ("600,000", "RUSSIAN TROOPS KILLED, SAYS UK SPY CHIEF"),
    ("220,000", "PALESTINIANS HIT BY GAZA STORMS"),
    ("$42,000", "BITCOIN BELOW $42,000, FIRST TIME IN 3 YEARS"),
    ("23H", "A DAY OF US STOCK TRADING, FROM TONIGHT"),
]

# (tag, tag-color, headline, sub) — column-major: 12 per column, 3 columns.
GRID = [
    # column A — North America + Europe
    ("USA", RED, "HEGSETH WANTS $1.5T PENTAGON",
     "Defence chief urges Congress to fund Trump's 2027 military budget."),
    ("USA", RED, "CIA: NO PEACE DEAL NEEDED WITH IRAN",
     "Director Ratcliffe says the US should not seek an agreement with Tehran."),
    ("USA", RED, "CIA: PUTIN WON'T TALK UNTIL SPRING",
     "Russia unlikely to weigh a Ukraine deal before spring, Ratcliffe says."),
    ("USA", RED, "TRUMP NAMES WALTZ PRESS SECRETARY",
     "UN ambassador Mike Waltz takes the White House podium from 1 Jan."),
    ("USA", RED, "MAN SHOT BY ICE IN SAN ANTONIO",
     "48-year-old in critical but stable condition, rights group says."),
    ("USA", RED, "NEW YORK MARCHES FOR SLAIN CHEF",
     "Thousands cross Brooklyn Bridge for Jacky Liang, killed in a subway attack."),
    ("USA", RED, "NFL SUNDAY: 14 GAMES TODAY",
     "Bills (10-1) visit the Patriots in the Week 13 headline clash."),
    ("UK", NAVY, "MI6 CHIEF WARNS OF AI THREAT",
     "Metreweli urges a crisis hotline with China as AI risks grow."),
    ("UK", NAVY, "600,000 RUSSIAN TROOPS KILLED",
     "British spy chief puts the Ukraine war toll past 600,000."),
    ("UKRAINE", NAVY, "KYIV HITS RUSSIAN CHEMICAL PLANT",
     "Drones and missiles strike a fuel plant in the Tver region overnight."),
    ("ENGLAND", NAVY, "NORTH LONDON DERBY TODAY",
     "Arsenal visit Spurs; a win puts the leaders six points clear."),
    ("MARKETS", GOLD, "NVIDIA DELAYS ITS 10-Q FILING",
     "Chip giant cites control lapses; its CEO faces an independent probe."),
    # column B — Middle East + Asia
    ("GULF", TEAL, "SAUDIS HIT BACK AT HOUTHIS",
     "Response launched as the Houthis threaten Riyadh."),
    ("IRAN", TEAL, "F-16 DOWN NEAR IRAN: PROBE",
     "US investigates whether its own fire brought down the jet."),
    ("QATAR", TEAL, "IRAN: WE CAN BOMB US BASES",
     "FM Araghchi tells the Doha Forum Iran cannot hit US soil."),
    ("CHINA", GOLD, "TUNNEL BLAZE KILLS 26",
     "Fire rips through an expressway tunnel in eastern China."),
    ("CHINA", GOLD, "CHINA TESTED SPACE MISSILE SHOT",
     "Reuters: a satellite fired a projectile at a missile in late October."),
    ("PAKISTAN", GOLD, "8 KILLED IN GOLD MINE ATTACK",
     "Australian and South African nationals among the dead at a Barrick mine."),
    ("TAIWAN", GOLD, "PREMIER BLOCKS NT$1 TRILLION",
     "Cho refuses countersignature an 11th time over the cash handout bill."),
    ("TAIWAN", GOLD, "TSMC BREAKS GROUND ON 5TH ARIZONA FAB",
     "Trump attends; the firm restates its $265bn US investment."),
    ("INDIA", GOLD, "MODI AT POLICE CHIEFS' MEET",
     "PM attends the DGP conference in Tirupati; henna wins UNESCO listing."),
    ("INDIA", GOLD, "INDIA, CANADA NEAR $70BN TRADE PACT",
     "CEPA talks wrap up ahead of Modi's Ottawa visit."),
    ("INDONESIA", GOLD, "INDONESIA PITCHES $194BN PIPELINE",
     "New Asia Forum in Bali courts global investors."),
    ("MARKETS", GOLD, "BITCOIN SLIPS BELOW $42,000",
     "First time in three years, as AI and quantum fears hit crypto."),
    # column C — Oceania + Africa + South America + sport
    ("NEW ZEALAND", TEAL, "LABOUR WINS SECOND RECOUNT",
     "Setback for Luxon's National as Labour takes Wairarapa."),
    ("AUSTRALIA", TEAL, "SHARK KILLS SURFER IN NSW",
     "Man mauled at a New South Wales beach on Sunday."),
    ("AUSTRALIA", TEAL, "BONDI MARKS ONE YEAR ON",
     "15,000 expected at the beach commemoration of the 15 killed."),
    ("PAPUA N.G.", TEAL, "RIOTS ROCK PAPUA NEW GUINEA",
     "Violent protests leave dead and injured, thousands displaced."),
    ("D.R. CONGO", TEAL, "EBOLA THREATENS 11 NATIONS",
     "Kenya reports 9 cases, 2 deaths; Nigeria 1; DRC toll tops 6,000."),
    ("D.R. CONGO", TEAL, "REBELS SEIZE LUVUNGI, 6,000 FLEE",
     "M23 pushes toward Uvira; families cross into Burundi."),
    ("SUDAN", TEAL, "50,000 FAMILIES FLEE BLUE NILE",
     "Eight days of fighting displace tens of thousands; famine warnings flash red."),
    ("BRAZIL", RED, "BOLSONARO LEAVES HOSPITAL",
     "Ex-president discharged in Brasilia; his 27-year coup sentence stands."),
    ("MARKETS", GOLD, "US STOCKS TO TRADE 23 HOURS A DAY",
     "Round-the-clock trading starts tonight, led by Nasdaq and NYSE Arca."),
    ("MARKETS", GOLD, "TRUMP WARNS OF 300% TARIFFS",
     "Firms not building in the US could face 300% duties, he says."),
    ("SPORT", NAVY, "F1 FINALE TODAY: HADJAR ON POLE",
     "Yas Marina decider at 17:00 local; Antonelli already champion on 427 pts."),
    ("SPORT", NAVY, "GUKESH DRAWS GAME 8",
     "World champion holds Sindarov in the eighth game of the title match."),
]

# Schematic world map: (label, label-x/y, polygon points) in map coords.
MAP_LABELS = [
    ("N. AMERICA 8", (95, 490), [(70, 472), (180, 468), (260, 472), (285, 495),
                                  (250, 515), (180, 522), (110, 518), (70, 498)]),
    ("S. AMERICA 1", (352, 528), [(300, 515), (350, 515), (342, 548),
                                   (318, 550), (300, 535)]),
    ("EUROPE 4", (478, 472), [(470, 470), (545, 466), (552, 488),
                              (525, 500), (480, 496)]),
    ("AFRICA 3", (492, 528), [(482, 502), (555, 502), (550, 542),
                              (522, 550), (494, 540)]),
    ("MIDDLE EAST 6", (560, 514), [(558, 480), (612, 478), (614, 504),
                                    (580, 508), (558, 498)]),
    ("ASIA 8", (655, 480), [(622, 470), (800, 466), (832, 488),
                            (812, 515), (725, 526), (645, 515), (618, 488)]),
    ("OCEANIA 4", (890, 524), [(805, 522), (882, 520), (888, 540),
                               (842, 546), (802, 538)]),
]
MAP_DOTS = [(232, 486), (325, 532), (540, 490), (540, 514), (585, 492),
            (785, 492), (845, 530)]


def draw_icon(img, kind, x, y, w, h, color):
    if kind == "scales":
        cx, cy = x + w // 2, y + 8
        vline(img, cx, cy, h - 26, color, 3)
        hline(img, cx - 26, cy + 2, 52, color, 3)
        line(img, cx - 26, cy + 5, cx - 38, cy + 22, color)
        line(img, cx - 26, cy + 5, cx - 14, cy + 22, color)
        line(img, cx + 26, cy + 5, cx + 14, cy + 22, color)
        line(img, cx + 26, cy + 5, cx + 38, cy + 22, color)
        triangle(img, [(cx - 40, cy + 22), (cx - 12, cy + 22), (cx - 26, cy + 34)], color)
        triangle(img, [(cx + 12, cy + 22), (cx + 40, cy + 22), (cx + 26, cy + 34)], color)
        fill_rect(img, cx - 22, y + h - 8, 44, 5, color)
    elif kind == "storm":
        cx, cy = x + w // 2, y + 6
        circle(img, cx - 16, cy + 8, 12, color)
        circle(img, cx + 2, cy + 4, 14, color)
        circle(img, cx + 18, cy + 10, 10, color)
        fill_rect(img, cx - 26, cy + 12, 56, 10, color)
        for i in range(5):
            rx = cx - 24 + i * 12
            line(img, rx, cy + 28, rx - 5, cy + 40, color)
        triangle(img, [(x + 14, y + h - 6), (x + 44, y + h - 6), (x + 29, y + h - 26)], color)
        triangle(img, [(x + w - 46, y + h - 6), (x + w - 16, y + h - 6), (x + w - 31, y + h - 24)], color)
    elif kind == "ship":
        cx = x + w // 2
        by = y + h - 8
        poly(img, [(x + 8, by - 14), (x + w - 8, by - 14), (x + w - 26, by),
                   (x + 26, by)], color)
        fill_rect(img, cx - 34, by - 30, 22, 16, color)
        fill_rect(img, cx - 8, by - 30, 22, 16, color)
        fill_rect(img, cx + 18, by - 30, 14, 16, color)
        triangle(img, [(cx - 30, by - 30), (cx - 16, by - 30), (cx - 23, by - 40)], RED)
        triangle(img, [(cx + 16, by - 30), (cx + 30, by - 30), (cx + 23, by - 40)], RED)
        for i in range(4):
            wx = x + 10 + i * ((w - 20) // 3)
            line(img, wx, by + 4, wx + 12, by + 4, SEA)
            line(img, wx + 18, by + 4, wx + 30, by + 4, SEA)


def render():
    img = new_canvas()
    # ---- masthead
    fill_rect(img, 0, 0, W, 4, RED)
    title = "THE WORLD IN ONE DAY"
    draw_text(img, (W - text_w(title, 6)) // 2, 16, title, 6, INK)
    date = "SUNDAY 6 DECEMBER 2026"
    draw_text(img, (W - text_w(date, 4)) // 2, 66, date, 4, RED)
    # ---- verification strip
    fill_rect(img, 0, 100, W, 26, NAVY)
    strip = "ALL 39 STORIES DATED 6 DECEMBER 2026  -  6 CONTINENTS  -  20 DATELINES"
    draw_text(img, (W - text_w(strip, 2)) // 2, 108, strip, 2, WHITE)
    # ---- lead stories
    y0, ph, pw, gap = 134, 204, 322, 12
    for i, ld in enumerate(LEADS):
        x = 16 + i * (pw + gap)
        fill_rect(img, x, y0, pw, ph, WHITE)
        fill_rect(img, x, y0, pw, 4, ld["color"])
        vline(img, x, y0, ph, GREY, 1)
        vline(img, x + pw - 1, y0, ph, GREY, 1)
        hline(img, x, y0 + ph - 1, pw, GREY, 1)
        fill_rect(img, x + 1, y0 + 5, pw - 2, 22, ld["color"])
        draw_text(img, x + 10, y0 + 11, ld["tag"], 2, WHITE)
        draw_wrapped(img, x + 10, y0 + 36, ld["head"], 3, INK, 17, leading=3)
        draw_wrapped(img, x + 10, y0 + 108, ld["body"], 2, INK, 26, leading=2)
        draw_icon(img, ld["icon"], x + 10, y0 + ph - 44, pw - 20, 40, ld["color"])
    # ---- numbers strip
    ny = 348
    draw_text(img, 16, ny, "THE DAY IN NUMBERS", 2, RED)
    hline(img, 16, ny + 20, W - 32, INK, 2)
    cw = (W - 32) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = 16 + i * cw
        sc = 4 if len(num) <= 5 else 3
        draw_text(img, x + 6, ny + 30, num, sc, INK)
        draw_wrapped(img, x + 6, ny + 30 + 7 * sc + 6, lab, 1, GREY, 24, leading=1)
        if i:
            vline(img, x, ny + 28, 62, LIGHT, 2)
    # ---- map
    my = 442
    draw_text(img, 16, my, "WHERE IT HAPPENED", 2, RED)
    draw_text(img, W - 16 - text_w("34 STORIES PLOTTED - 5 GLOBAL", 1),
              my + 4, "34 STORIES PLOTTED - 5 GLOBAL", 1, GREY)
    hline(img, 16, my + 20, W - 32, INK, 2)
    for label, (lx, ly), pts in MAP_LABELS:
        poly(img, pts, LIGHT)
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            line(img, ax, ay, bx, by, GREY)
    for (dx, dy) in MAP_DOTS:
        circle(img, dx, dy, 5, RED)
        circle(img, dx, dy, 2, WHITE)
    for label, (lx, ly), pts in MAP_LABELS:
        draw_text(img, lx, ly, label, 1, INK)
    # ---- story grid: 4 columns x 9 rows (column-major)
    gy = 562
    colw = (W - 32 - 3 * 12) // 4
    rowh = 46
    for idx, (tag, color, head, sub) in enumerate(GRID):
        col, row = idx // 9, idx % 9
        x = 16 + col * (colw + 12)
        y = gy + row * rowh
        fill_rect(img, x, y + 2, 4, 26, color)
        draw_text(img, x + 10, y, tag, 1, color)
        draw_wrapped(img, x + 10, y + 10, head, 2, INK, 19, leading=1)
        if col < 3:
            vline(img, x + colw + 6, y, rowh - 4, LIGHT, 1)
    # ---- footer
    fy = 994
    hline(img, 16, fy - 6, W - 32, INK, 2)
    foot = "SOURCES: REUTERS - AP - NBC NEWS - AL JAZEERA - TRT WORLD - THE KYIV INDEPENDENT"
    draw_text(img, (W - text_w(foot, 1)) // 2, fy + 2, foot, 1, GREY)
    return img


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(render())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
