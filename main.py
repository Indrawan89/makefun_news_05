#!/usr/bin/env python3
"""news-image-20261205 -- The World In One Picture, Saturday 5 December 2026.

Renders a 1024x1024 newspaper poster of 41 stories first reported on
Saturday 5 December 2026, across 10 regions, with a dotted world map,
10 numbered pins, a UTC timeline and a date-check audit footer.

Pure standard library, fully deterministic: same input bytes produce the
same output bytes on every run. No network, no files read besides this
script, no clock. The poster is drawn with an in-house 5x7 bitmap font
and an in-house PNG encoder (zlib level 9, filter 0).

Story selection: every story was date-checked against AP / Reuters /
primary sources. The date that counts is when the story HAPPENED or was
FIRST REPORTED, in any timezone. 15 candidates first reported 3-4 Dec
were rejected and are listed in the footer audit.
"""

import hashlib
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' blank.
# Written from scratch for this poster. Covers capitals, digits and the
# punctuation this poster needs.
FONT = {
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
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
}
FONT.update({
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "*": [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
})


def text_width(text, scale):
    """Pixel width of text at the given integer scale (1px glyph gap)."""
    return len(text) * 6 * scale - scale

# ---------------------------------------------------------------- canvas
class Canvas:
    """Tiny RGB canvas: pixels stored row-major as (r, g, b) tuples."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = [background] * (width * height)

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y * self.width + x] = color

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.height, y1)):
            base = y * self.width
            for x in range(max(0, x0), min(self.width, x1)):
                self.pixels[base + x] = color

    def hline(self, x0, x1, y, color):
        for x in range(max(0, x0), min(self.width, x1)):
            self.pixels[y * self.width + x] = color

    def vline(self, x, y0, y1, color):
        for y in range(max(0, y0), min(self.height, y1)):
            self.pixels[y * self.width + x] = color

    def disc(self, cx, cy, radius, color):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius:
                    self.set(cx + dx, cy + dy, color)

    def text(self, x, y, text, scale, color):
        """Draw text at top-left (x, y). Unknown chars render as space."""
        cursor = x
        for ch in text:
            glyph = FONT.get(ch.upper(), FONT[" "])
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "#":
                        for sy in range(scale):
                            for sx in range(scale):
                                self.set(cursor + col * scale + sx,
                                         y + row * scale + sy, color)
            cursor += 6 * scale

    def text_centered(self, y, text, scale, color):
        self.text((self.width - text_width(text, scale)) // 2, y,
                  text, scale, color)


def png_bytes(canvas):
    """Encode the canvas as a PNG (8-bit RGB, filter 0, zlib level 9)."""
    width, height = canvas.width, canvas.height
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(canvas.pixels[y * width + x])

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    body = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    return body

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)   # warm newsprint
INK = (24, 24, 28)        # near-black
NAVY = (18, 38, 74)       # masthead
RED = (178, 34, 34)       # lead accent
GREY = (112, 112, 116)    # secondary text
LINE = (198, 192, 180)    # hairlines
MAP_DOT = (84, 96, 120)   # land dots
PIN = (178, 34, 34)       # pin discs
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- world map
# Coarse land mask on a 64 x 32 grid (col 0 = -180 lon, row 0 = 75N).
# Each entry is (row, first_col, last_col) of a land run.
LAND_RUNS = [
    (0, 3, 20), (0, 42, 63),
    (1, 2, 22), (1, 40, 63),
    (2, 2, 23), (2, 38, 63),
    (3, 3, 23), (3, 37, 63),
    (4, 4, 22), (4, 33, 63),
    (5, 5, 21), (5, 31, 63),
    (6, 5, 20), (6, 30, 63),
    (7, 6, 20), (7, 30, 62),
    (8, 6, 19), (8, 30, 61),
    (9, 7, 18), (9, 29, 60),
    (10, 7, 17), (10, 29, 59),
    (11, 8, 16), (11, 29, 41), (11, 42, 58),
    (12, 9, 15), (12, 29, 42), (12, 44, 58),
    (13, 10, 14), (13, 30, 42), (13, 45, 57),
    (14, 11, 13), (14, 30, 42), (14, 46, 56),
    (15, 12, 13), (15, 31, 41), (15, 47, 55),
    (16, 18, 24), (16, 31, 40), (16, 48, 54),
    (17, 18, 25), (17, 32, 39), (17, 49, 53),
    (18, 19, 25), (18, 32, 38), (18, 50, 52),
    (19, 19, 25), (19, 32, 38),
    (20, 19, 25), (20, 33, 37),
    (21, 19, 24), (21, 33, 36),
    (22, 20, 24), (22, 33, 35), (22, 52, 58),
    (23, 20, 24), (23, 34, 34), (23, 52, 59),
    (24, 20, 23), (24, 52, 59),
    (25, 20, 23), (25, 53, 58),
    (26, 21, 23), (26, 53, 57),
    (27, 21, 22), (27, 54, 56),
    (28, 21, 22),
    (29, 21, 22),
    (30, 22, 22),
]
LAND = set()
for _row, _c0, _c1 in LAND_RUNS:
    for _c in range(_c0, _c1 + 1):
        LAND.add((_row, _c))


def map_xy(lon, lat):
    """Grid (col, row) for a longitude/latitude on the 64 x 32 mask."""
    col = int((lon + 180.0) / 5.625)
    row = int((75.0 - lat) / 4.6875)
    return max(0, min(63, col)), max(0, min(31, row))


# Pins: (number, lon, lat, region label, pixel offset dx, dy).
# The three European pins sit close together, so Paris, Kyiv and Geneva
# get small offsets with a leader line to their true spot.
PINS = [
    (1, 35.5, 33.9, "BEIRUT", 0, 0),
    (2, 30.5, 50.4, "KYIV", 0, -13),
    (3, 2.35, 48.85, "PARIS", -15, -6),
    (4, -16.6, 13.45, "BANJUL", 0, 0),
    (5, 62.0, 29.0, "REKO DIQ", 0, 0),
    (6, 120.2, 27.3, "FUJIAN", 0, 0),
    (7, 140.7, -2.5, "JAYAPURA", 0, 0),
    (8, -97.8, 31.1, "FORT HOOD", 0, 0),
    (9, -58.4, -34.6, "BUENOS AIRES", 0, 0),
    (10, 6.1, 46.2, "GENEVA", 13, 11),
]

# ---------------------------------------------------------------- the stories
# Every story: (title <= 40 chars, body <= 78 chars, source).
# Titles render at scale 2, bodies at scale 1. All first reported 5 Dec.
LEAD = (
    "MILITANTS STORM REKO DIQ MINE",
    "5 KILLED, DOZENS HELD HOSTAGE",
    "Gunmen hit Barrick copper-gold camp in Balochistan before dawn;",
    "950 rescued, about two dozen still held, incl. foreigners. (Reuters)",
)

REGIONS = [
    ("01 MIDDLE EAST", [
        ("IRAN BLAMES FRIENDLY FIRE",
         "Tehran: US jet hit by another US F-16; Mehr retracts claim. (Reuters)",
         "REUTERS"),
        ("TANKERS ABLAZE OFF UAE COAST",
         "Two tankers catch fire after attacks near Strait of Hormuz. (One Turn)",
         "ONE TURN"),
        ("SAUDI STOPS HOUTHI MISSILE",
         "Riyadh intercepts missile aimed at the capital, officials say. (One Turn)",
         "ONE TURN"),
        ("HEZBOLLAH PROTESTS TURN TENSE",
         "Beirut street protests heat up as tensions rise in Lebanon. (One Turn)",
         "ONE TURN"),
    ]),
    ("02 UKRAINE + E. EUROPE", [
        ("RUSSIAN STRIKES KILL 4 IN KYIV",
         "Missiles hit Kyiv and Kaniv dam town; 25 cruise missiles downed. (Reuters)",
         "REUTERS"),
        ("MI6: 600,000+ RUSSIANS KILLED",
         "Spy chief tells Doha Forum toll tops 600,000 in Ukraine war. (AP)",
         "AP"),
        ("RUSSIA SUMMONS UK, FRENCH ENVOYS",
         "Moscow protests over transcript both capitals call fake. (One Turn)",
         "ONE TURN"),
        ("RUSSIA BUILDS UP NEAR FINLAND",
         "Moscow expands bases; Estonia closes border in response. (One Turn)",
         "ONE TURN"),
    ]),
    ("03 WESTERN EUROPE", [
        ("FRANCE, UK CONDEMN KREMLIN LIES",
         "Paris and London denounce fake-call disinformation campaign. (Horizon)",
         "HORIZON"),
        ("DENMARK OPENS DOOR TO US TROOPS",
         "Parliament approves expanded US military access to Greenland. (One Turn)",
         "ONE TURN"),
        ("LAGARDE CHOSEN TO LEAD WEF",
         "Ex-ECB chief picked to head World Economic Forum in Davos. (One Turn)",
         "ONE TURN"),
        ("LASER SCAN HINTS AT LOST TEXT",
         "Lost Colosseum inscription may have honoured an emperor. (One Turn)",
         "ONE TURN"),
    ]),
    ("04 AFRICA", [
        ("GAMBIA VOTES FOR PRESIDENT",
         "Barrow seeks third term; voters cast marbles; 1.15m registered. (AP)",
         "AP"),
        ("ETHIOPIA BACKS PRESIDENTIAL RULE",
         "Lawmakers approve presidential system for PM Abiy. (One Turn)",
         "ONE TURN"),
        ("100+ DIE AS MIGRANT BOAT SINKS",
         "Boat capsizes off Mauritania; more than 100 feared dead. (One Turn)",
         "ONE TURN"),
        ("23 MIGRANTS DIE OFF TUNISIA",
         "Bodies recovered include four children, officials say. (Horizon)",
         "HORIZON"),
    ]),
    ("05 SOUTH ASIA", [
        ("SRI LANKA WIN CARROM WORLDS",
         "Women beat India 2-1 in world carrom final in Colombo. (LankaHanda)",
         "LANKAHANDA"),
        ("NEPAL: HOLD TWO POLLS AT ONCE",
         "RSP chief Lamichhane says joint polls would cut costs. (Pen of Nepal)",
         "PEN OF NEPAL"),
        ("UAE BEAT JERSEY BY 8 WICKETS",
         "T20 World Cup qualifier in Nepal; UAE chase down target. (CricRadar)",
         "CRICRADAR"),
        ("KUWAIT BEAT CANADA BY 3 WICKETS",
         "T20 World Cup qualifier in Nepal; Kuwait edge tight match. (CricRadar)",
         "CRICRADAR"),
    ]),
    ("06 EAST ASIA", [
        ("FUJIAN TUNNEL FIRE KILLS 26",
         "Truck fire traps bus in Jikeng tunnel; CCTV reports toll Sat. (Reuters)",
         "REUTERS"),
        ("JAPAN SPOTS RUSSIAN HELICOPTER",
         "Chopper seen near Senkaku Islands; Tokyo plans troop cut. (One Turn)",
         "ONE TURN"),
        ("CHINA TESTED SATELLITE WEAPON",
         "Reuters: Beijing tested satellite-killer vs missile in Oct. (Reuters)",
         "REUTERS"),
        ("PALLISTER WINS 3 GOLDS IN BEIJING",
         "Lani Pallister sweeps short-course worlds freestyle events. (One Turn)",
         "ONE TURN"),
    ]),
    ("07 SE ASIA + OCEANIA", [
        ("PAPUA UNREST TOLL REACHES 62",
         "Death toll climbs in Jayapura unrest, officials say. (One Turn)",
         "ONE TURN"),
        ("MALANG PUPIL DEATH EXPOSES BULLYING",
         "High-school death in Malang sparks school bullying probe. (Horizon)",
         "HORIZON"),
        ("CYBORG INSECTS FOR QUAKE RESCUE",
         "Brisbane picks insect cyborgs for earthquake rescue trials. (One Turn)",
         "ONE TURN"),
        ("TEEN SMASHES 58-YEAR SPRINT MARK",
         "Perth sprinter breaks Australian U-20 200m record. (One Turn)",
         "ONE TURN"),
    ]),
    ("08 NORTH AMERICA", [
        ("HASAN FACES FIRING SQUAD TODAY",
         "Fort Hood shooter due 1pm CT; first US military execution since 1961. (AP)",
         "AP"),
        ("BLUE SUCKERS LIVE PAST 130 YEARS",
         "Montana river fish can live over 130 years, study finds. (One Turn)",
         "ONE TURN"),
        ("NASA ASTRONAUT TO RUN SPACE MARATHON",
         "Astronaut plans marathon aboard space station. (One Turn)",
         "ONE TURN"),
        ("CHINA HACKERS USED AI ON US AGENCIES",
         "NYT: China-linked hackers used AI to breach US agencies. (Reuters)",
         "REUTERS"),
    ]),
    ("09 LATIN AMERICA", [
        ("OECD CUTS ARGENTINA GROWTH TO 0.8%",
         "OECD slashes 2026 forecast for Milei economy. (Horizon)",
         "HORIZON"),
        ("LEAFLETS RAIN OVER HAVANA",
         "Plane drops leaflets over Cuba calling for elections. (Horizon)",
         "HORIZON"),
        ("DRONE VIDEO SHOWS MEXICO CARTEL WAR",
         "Drone bombing footage lays bare modern criminal war. (AP)",
         "AP"),
        ("GUNMEN SEIZE CARTAGENA SUPERMARKET",
         "30 held after failed cash-truck robbery; 5 elderly freed. (WH News)",
         "WH NEWS"),
    ]),
    ("10 GLOBAL", [
        ("EL NINO STRONGEST ON RECORD",
         "UN: this El Nino strongest since records began in 1950. (One Turn)",
         "ONE TURN"),
        ("NOVEMBER FIRST MONTH PAST 2C",
         "November averaged 2.05C above pre-industrial, Copernicus says. (Clearview)",
         "CLEARVIEW"),
        ("HIDDEN GLACIERS FOUND ON MARS",
         "Glaciers found inside Martian craters, scientists say. (One Turn)",
         "ONE TURN"),
        ("BILLIONAIRES HIT RECORD WEALTH",
         "Billionaire count and wealth hit record, UBS says. (One Turn)",
         "ONE TURN"),
    ]),
]

TIMELINE = [
    ("~00:00 UTC", "CCTV: 26 DEAD IN FUJIAN TUNNEL FIRE"),
    ("~09:00 UTC", "GAMBIANS VOTE IN PRESIDENTIAL POLL"),
    ("~10:00 UTC", "KYIV, KANIV STRIKES REPORTED: 4 DEAD"),
    ("~19:00 UTC", "HASAN FIRING-SQUAD EXECUTION DUE, TEXAS"),
]

AUDIT = [
    "DATE-CHECK: REJECTED AS NOT 5 DEC - SAROV BLAST (3 DEC), ALISS BAN (4 DEC), RBI HIKE (4 DEC),",
    "BOLTON SENTENCE (4 DEC), US JOBS -6,000 (4 DEC), S+P -1.47% (4 DEC), TSMC +$100B (4 DEC),",
    "BITCOIN UNDER $50K (4 DEC), HOLIDAY PARDON (4 DEC), KYIV OASIS MALL (3 DEC), KIM IN PYONGYANG",
    "(4 DEC), BUFFETT DIES (2 DEC), QUANTUM PANIC (3 DEC), BOVESPA -0.25% (4 DEC), NVIDIA 10-Q (4 DEC).",
]
SOURCES = ("SOURCES: REUTERS, AP, ONE TURN 5 DEC 2026, HORIZON, XINHUA, CCTV, LANKAHANDA, PEN OF NEPAL, "
           "CRICRADAR, COPERNICUS, UBS, WH NEWS.")

# ---------------------------------------------------------------- render
WIDTH, HEIGHT = 1024, 1024


def render():
    # ---- asserts: the poster must hold exactly 41 dated stories ----
    total = 1
    for _name, stories in REGIONS:
        assert len(stories) == 4, "each region must carry 4 stories"
        total += len(stories)
        for title, body, _src in stories:
            assert len(title) <= 40, "title too long: %r" % title
            assert len(body) <= 78, "body too long: %r" % body
            assert text_width(title, 2) <= 484, "title wider than cell"
            assert text_width(body, 1) <= 484, "body wider than cell"
    assert total == 41, "total must be 41 stories, got %d" % total
    for line in LEAD[0:2]:
        assert len(line) <= 54, "lead title line too long"
    for line in LEAD[2:4]:
        assert len(line) <= 160, "lead body line too long"
    for line in AUDIT:
        assert len(line) <= 165, "audit line too long"
    assert len(SOURCES) <= 165, "sources line too long"

    c = Canvas(WIDTH, HEIGHT, PAPER)

    # ---- masthead ----
    c.rect(0, 0, WIDTH, 70, NAVY)
    c.text_centered(8, "THE WORLD IN ONE PICTURE", 3, WHITE)
    c.text_centered(40, "SATURDAY 5 DECEMBER 2026 - 41 STORIES - 10 REGIONS",
                    2, WHITE)

    # ---- lead ----
    c.rect(16, 74, 1008, 158, WHITE)
    c.rect(16, 74, 24, 158, RED)
    c.hline(16, 1008, 74, INK)
    c.hline(16, 1008, 158, INK)
    c.vline(16, 74, 158, INK)
    c.vline(1007, 74, 158, INK)
    c.text(32, 80, LEAD[0], 3, INK)
    c.text(32, 104, LEAD[1], 3, RED)
    c.text(32, 132, LEAD[2], 1, GREY)
    c.text(32, 144, LEAD[3], 1, GREY)

    # ---- region grid: 2 cols x 5 rows ----
    grid_y0, row_h, gap = 166, 110, 6
    col_x = [16, 516]
    col_w = 492
    for idx, (name, stories) in enumerate(REGIONS):
        row, col = divmod(idx, 2)
        x0 = col_x[col]
        y0 = grid_y0 + row * (row_h + gap)
        c.rect(x0, y0, x0 + col_w, y0 + row_h, WHITE)
        c.hline(x0, x0 + col_w, y0, INK)
        c.hline(x0, x0 + col_w, y0 + row_h, INK)
        c.vline(x0, y0, y0 + row_h, INK)
        c.vline(x0 + col_w - 1, y0, y0 + row_h, INK)
        c.text(x0 + 8, y0 + 4, name, 1, NAVY)
        c.hline(x0 + 8, x0 + col_w - 8, y0 + 15, LINE)
        sy = y0 + 20
        for title, body, _src in stories:
            c.text(x0 + 8, sy, title, 2, INK)
            c.text(x0 + 8, sy + 14, body, 1, GREY)
            sy += 22

    # ---- dotted world map + pins ----
    map_x0, map_y0 = 20, 764
    c.text(16, 750, "WORLD MAP - 10 PINS, ONE PER REGION", 1, NAVY)
    for (r, col) in sorted(LAND):
        if r % 2 == 0:  # dots on even rows only
            c.rect(map_x0 + col * 9, map_y0 + r * 5, map_x0 + col * 9 + 3,
                   map_y0 + r * 5 + 3, MAP_DOT)
    for num, lon, lat, _label, dx, dy in PINS:
        col, r = map_xy(lon, lat)
        px = map_x0 + col * 9 + 1 + dx
        py = map_y0 + r * 5 + 1 + dy
        if dx or dy:
            # leader line from the true spot to the offset disc
            tx0 = map_x0 + col * 9 + 1
            ty0 = map_y0 + r * 5 + 1
            steps = max(abs(dx), abs(dy), 1)
            for s in range(steps + 1):
                c.set(tx0 + dx * s // steps, ty0 + dy * s // steps, PIN)
        c.disc(px, py, 7, PIN)
        digit = str(num)
        dx = px - text_width(digit, 1) // 2
        c.text(dx, py - 3, digit, 1, WHITE)

    # ---- UTC timeline panel ----
    tx = 620
    c.text(tx, 750, "TIMELINE - UTC, 5 DEC 2026", 1, NAVY)
    c.hline(tx, 1008, 764, LINE)
    ty = 774
    for when, what in TIMELINE:
        c.text(tx, ty, when, 1, RED)
        c.text(tx, ty + 10, what, 1, INK)
        ty += 30
    c.text(tx, ty + 4, "PIN 5 = REKO DIQ, PAKISTAN", 1, GREY)
    c.text(tx, ty + 16, "PIN 8 = FORT HOOD, TEXAS", 1, GREY)

    # ---- footer: date-check audit + sources ----
    c.hline(16, 1008, 934, INK)
    fy = 940
    for line in AUDIT:
        c.text(16, fy, line, 1, INK)
        fy += 9
    c.text(16, fy + 2, SOURCES, 1, GREY)
    c.text(16, fy + 13,
           "ALL 41 STORIES FIRST REPORTED SATURDAY 5 DECEMBER 2026.", 1, RED)
    return c


def main():
    canvas = render()
    data = png_bytes(canvas)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", os.getcwd())
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes) sha256=%s" % (out_path, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
