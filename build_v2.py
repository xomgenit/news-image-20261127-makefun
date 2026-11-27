#!/usr/bin/env python3
"""The World in One Day — Friday 27 November 2026 (v2 rebuild).

Draws a 1024x1024 broadsheet front page with Pillow only.
Design goal (v2): fewer, bigger elements so the page reads at 300px.
3 large leads + right-hand numbers rail + 10 secondaries + 24 also-on
+ map = 37 stories, 7 regions. Deterministic output.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 14

CREAM = (250, 246, 236)
NAVY = (16, 35, 63)
NAVY_D = (11, 25, 46)
GOLD = (232, 179, 60)
RED = (176, 42, 30)
INK = (26, 26, 26)
MUTED = (96, 92, 84)
LINE = (201, 193, 176)
WHITE = (255, 255, 255)
SKY = (168, 200, 232)
SEA = (140, 180, 220)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

_font_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def centered(draw, cx, y, s, font, fill):
    w = text_w(draw, s, font)
    draw.text((cx - w / 2, y), s, font=font, fill=fill)


def pill(draw, x, y, s, font, bg, fg=WHITE, pad_x=9, h=24):
    w = text_w(draw, s, font) + pad_x * 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + pad_x, y + (h - font.size) / 2 - 1), s, font=font, fill=fg)
    return w


def pin(draw, cx, cy, n, r=9):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = F(SANS_B, 11 if n < 10 else 9)
    s = str(n)
    w = text_w(draw, s, f)
    draw.text((cx - w / 2, cy - f.size / 2 - 1), s, font=f, fill=WHITE)


# ---------------------------------------------------------------- scenes
# Each painter draws inside box (x, y, w, h) with big simple shapes.

def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 74, 110))
    for i in range(9):  # rain
        rx = x + 8 + i * (w - 16) / 8
        d.line([rx, y + 6, rx - 7, y + 26], fill=(170, 195, 230), width=2)
    # skyline
    base = y + h
    for i, (bw, bh) in enumerate([(34, 52), (26, 70), (40, 44), (28, 62), (36, 50), (30, 66)]):
        bx = x + 6 + i * (w - 12) / 6
        d.rectangle([bx, base - bh, bx + bw, base], fill=(30, 40, 66))
        for wy in range(base - bh + 8, base - 8, 12):
            d.rectangle([bx + 5, wy, bx + 10, wy + 5], fill=(240, 205, 110))
    # parade balloon, blown sideways
    bx, by = x + w * 0.52, y + h * 0.34
    d.ellipse([bx - 30, by - 26, bx + 30, by + 26], fill=(198, 44, 36))
    d.polygon([(bx - 6, by + 24), (bx + 6, by + 24), (bx, by + 36)], fill=(150, 30, 24))
    d.line([bx, by + 36, bx - 14, by + 58], fill=(220, 220, 220), width=2)
    d.line([bx, by + 36, bx + 10, by + 58], fill=(220, 220, 220), width=2)


def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(196, 186, 160))
    flag_cols = [(30, 60, 140), (220, 170, 30), (190, 40, 40), (40, 130, 70),
                 (230, 230, 230), (30, 60, 140), (200, 110, 30)]
    for i, c in enumerate(flag_cols):  # row of flags
        fx = x + 14 + i * (w - 28) / 6
        d.line([fx, y + 8, fx, y + 34], fill=(90, 90, 90), width=2)
        d.rectangle([fx, y + 8, fx + 18, y + 20], fill=c, outline=(120, 120, 120))
    # summit table
    tx, ty = x + w / 2, y + h * 0.62
    d.ellipse([tx - w * 0.38, ty - h * 0.2, tx + w * 0.38, ty + h * 0.2],
              fill=(150, 110, 66), outline=(110, 78, 44), width=3)
    d.ellipse([tx - 20, ty - 20, tx + 20, ty + 20], fill=GOLD, outline=(170, 130, 30), width=2)
    centered(d, tx, ty - 12, "€", F(SANS_B, 24), (120, 88, 10))
    for i in range(7):  # empty chairs, talks broken off
        ang = math.radians(20 + i * 50)
        cx = tx + math.cos(ang) * w * 0.44
        cy = ty + math.sin(ang) * h * 0.3
        d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], fill=(90, 70, 50))


def scene_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 214, 170))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(196, 160, 110))
    # facility block
    d.rectangle([x + w * 0.55, y + h * 0.42, x + w - 10, y + h - 16], fill=(150, 140, 128))
    d.rectangle([x + w * 0.62, y + h * 0.55, x + w * 0.72, y + h * 0.68], fill=(70, 70, 80))
    # explosion
    ex, ey = x + w * 0.78, y + h * 0.4
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        r = 26 if i % 2 == 0 else 12
        pts.append((ex + math.cos(ang) * r, ey + math.sin(ang) * r))
    d.polygon(pts, fill=(240, 130, 30))
    d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(250, 200, 60))
    # drone
    dx, dy = x + w * 0.3, y + h * 0.3
    d.line([dx, dy, ex - 16, ey - 6], fill=(120, 110, 95), width=2)
    d.ellipse([dx - 16, dy - 7, dx + 16, dy + 7], fill=(40, 40, 48))
    for sx, sy in [(-22, -12), (22, -12), (-22, 10), (22, 10)]:
        d.line([dx, dy, dx + sx, dy + sy], fill=(40, 40, 48), width=3)
        d.ellipse([dx + sx - 8, dy + sy - 3, dx + sx + 8, dy + sy + 3], fill=(90, 90, 100))


def scene_tariff(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    d.line([x + 8, y + h - 12, x + w - 8, y + h - 12], fill=INK, width=2)
    bars = [(0.95, "40%", RED), (0.78, "35%", (220, 110, 40)), (0.55, "25%", (90, 130, 180))]
    bw = (w - 40) / 3
    for i, (frac, lab, col) in enumerate(bars):
        bx = x + 16 + i * (bw + 6)
        bh = (h - 34) * frac
        d.rectangle([bx, y + h - 12 - bh, bx + bw, y + h - 12], fill=col)
        centered(d, bx + bw / 2, y + h - 12 - bh - 17, lab, F(SANS_B, 14), col)


def scene_judge(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 188))
    d.rectangle([x + 10, y + h - 26, x + w - 10, y + h - 8], fill=(120, 84, 48))
    d.rectangle([x + w * 0.3, y + h - 44, x + w * 0.7, y + h - 26], fill=(150, 108, 62))
    # gavel
    gx, gy = x + w * 0.62, y + h * 0.3
    d.line([gx, gy, gx + 26, gy + 26], fill=(100, 66, 34), width=5)
    d.rounded_rectangle([gx - 16, gy - 9, gx + 16, gy + 9], radius=4, fill=(130, 90, 46))
    # ABC sign
    d.rectangle([x + 12, y + 10, x + 52, y + 36], fill=NAVY)
    centered(d, x + 32, y + 15, "ABC", F(SANS_B, 15), WHITE)
    d.line([x + 12, y + 40, x + 52, y + 40], fill=RED, width=3)


def scene_migration(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 240, 236))
    d.line([x + 10, y + 8, x + 10, y + h - 10], fill=(150, 150, 150), width=2)
    d.line([x + 10, y + h - 10, x + w - 8, y + h - 10], fill=(150, 150, 150), width=2)
    pts = [(x + 16, y + 14), (x + w * 0.4, y + 20), (x + w * 0.65, y + h * 0.45),
           (x + w - 16, y + h - 20)]
    d.line(pts, fill=RED, width=4)
    for px, py in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
    d.text((x + w - 52, y + 8), "77k", font=F(SANS_B, 20), fill=RED)


def scene_datacentre(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 42, 66))
    for i in range(3):  # server racks
        rx = x + 10 + i * (w - 20) / 3
        d.rectangle([rx, y + 10, rx + (w - 32) / 3, y + h - 10], fill=(52, 68, 96),
                    outline=(120, 150, 190), width=2)
        for ry in range(int(y + 16), int(y + h - 16), 11):
            d.line([rx + 4, ry, rx + (w - 32) / 3 - 4, ry], fill=(90, 120, 160), width=2)
            d.ellipse([rx + 6, ry + 2, rx + 10, ry + 6], fill=(90, 220, 120))
    # power bolt
    bx, by = x + w - 26, y + 12
    d.polygon([(bx + 6, by), (bx - 4, by + 16), (bx + 3, by + 16), (bx - 3, by + 30),
               (bx + 10, by + 12), (bx + 3, by + 12)], fill=GOLD)


def scene_refinery(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 214, 228))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 120, 120))
    for i, th in enumerate([0.62, 0.8, 0.5]):  # towers
        tx = x + 14 + i * (w - 28) / 3
        d.rectangle([tx, y + h - 12 - h * th, tx + 16, y + h - 12], fill=(150, 150, 155),
                    outline=(100, 100, 105))
        d.rectangle([tx - 2, y + h - 12 - h * th - 5, tx + 18, y + h - 12 - h * th], fill=(110, 110, 115))
    # flame + smoke
    fx, fy = x + w * 0.52, y + h * 0.3
    d.polygon([(fx, fy - 16), (fx - 11, fy + 8), (fx + 11, fy + 8)], fill=(240, 110, 25))
    d.polygon([(fx, fy - 6), (fx - 6, fy + 8), (fx + 6, fy + 8)], fill=(250, 190, 60))
    for i in range(3):
        sx = fx + 8 + i * 10
        sy = fy - 22 - i * 8
        d.ellipse([sx - 8, sy - 6, sx + 8, sy + 6], fill=(105, 105, 110))


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 205, 175))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(170, 150, 120))
    for i, (bw, bh) in enumerate([(30, 44), (24, 58), (34, 38), (26, 50)]):
        bx = x + 8 + i * (w - 16) / 4
        d.rectangle([bx, y + h - 12 - bh, bx + bw, y + h - 12], fill=(160, 148, 128),
                    outline=(120, 108, 88))
        for wy in range(int(y + h - 12 - bh + 6), int(y + h - 18), 10):
            d.rectangle([bx + 4, wy, bx + 9, wy + 4], fill=(90, 84, 70))
    for i in range(3):  # smoke plumes
        sx = x + w * (0.3 + i * 0.22)
        for j in range(3):
            r = 7 + j * 3
            d.ellipse([sx - r, y + 6 + j * 8 - r // 2, sx + r, y + 6 + j * 8 + r // 2],
                      fill=(95, 92, 88))


def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 222))
    cx, cy = x + w * 0.42, y + h * 0.52
    for i in range(10):  # virus spikes
        ang = i * math.pi / 5
        d.line([cx, cy, cx + math.cos(ang) * 24, cy + math.sin(ang) * 24],
               fill=(130, 60, 160), width=3)
        ex, ey = cx + math.cos(ang) * 26, cy + math.sin(ang) * 26
        d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=(130, 60, 160))
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(150, 80, 180))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(190, 130, 220))
    # medical cross
    mx, my = x + w - 30, y + 12
    d.rectangle([mx - 4, my, mx + 4, my + 20], fill=RED)
    d.rectangle([mx - 10, my + 6, mx + 10, my + 14], fill=RED)


def scene_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 206, 190))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(90, 90, 90))
    # overturned tanker
    d.rounded_rectangle([x + 10, y + h - 40, x + w - 34, y + h - 18], radius=9,
                        fill=(200, 120, 40), outline=(140, 80, 20), width=2)
    d.rectangle([x + w - 34, y + h - 36, x + w - 10, y + h - 18], fill=(70, 80, 100))
    # flames
    for i, fx in enumerate([x + w * 0.3, x + w * 0.5, x + w * 0.68]):
        fh = 20 + (i % 2) * 8
        d.polygon([(fx, y + h - 40 - fh), (fx - 9, y + h - 38), (fx + 9, y + h - 38)],
                  fill=(240, 110, 25))
        d.polygon([(fx, y + h - 40 - fh // 2), (fx - 5, y + h - 38), (fx + 5, y + h - 38)],
                  fill=(250, 195, 60))


def scene_spacex(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 22, 48))
    for i in range(14):  # stars, fixed pattern
        sx = x + 6 + (i * 37) % (w - 12)
        sy = y + 5 + (i * 23) % (h // 2)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # earth curve
    d.ellipse([x - w * 0.3, y + h * 0.55, x + w * 1.3, y + h * 2.2], fill=(50, 110, 190))
    d.arc([x - w * 0.3, y + h * 0.55, x + w * 1.3, y + h * 2.2], 180, 360, fill=(140, 200, 240), width=2)
    # satellites
    for i, (fx, fy) in enumerate([(0.25, 0.3), (0.55, 0.18), (0.8, 0.36)]):
        sx, sy = x + w * fx, y + h * fy
        d.rectangle([sx - 5, sy - 4, sx + 5, sy + 4], fill=(220, 225, 235))
        d.rectangle([sx - 16, sy - 3, sx - 6, sy + 3], fill=(90, 140, 220))
        d.rectangle([sx + 6, sy - 3, sx + 16, sy + 3], fill=(90, 140, 220))


def scene_cyber(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 38))
    d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], fill=(32, 42, 54), outline=(90, 120, 150), width=2)
    d.rectangle([x + 8, y + 8, x + w - 8, y + 20], fill=(48, 62, 80))
    for i, c in enumerate([(220, 80, 70), (240, 190, 60), (90, 200, 110)]):
        d.ellipse([x + 13 + i * 11, y + 11, x + 19 + i * 11, y + 17], fill=c)
    for i, ln in enumerate([0.62, 0.45, 0.55]):  # code lines
        ly = y + 28 + i * 10
        d.line([x + 14, ly, x + 14 + (w - 28) * ln, ly], fill=(110, 220, 150), width=3)
    # warning triangle
    tx, ty = x + w - 24, y + h - 26
    d.polygon([(tx, ty - 10), (tx - 10, ty + 8), (tx + 10, ty + 8)], fill=GOLD, outline=(160, 120, 20))
    centered(d, tx, ty - 6, "!", F(SANS_B, 13), (90, 66, 0))


# ---------------------------------------------------------------- content

LEADS = [
    dict(n=1, scene=scene_storm, kicker="AMERICAS · NEW YORK",
         head="Storms postpone Macy's parade",
         body="The 100th Macy's parade is postponed over 60 mph gusts "
              "— a first ever.",
         src="NPR", cert="REPORTED"),
    dict(n=2, scene=scene_eu, kicker="EUROPE · BRUSSELS",
         head="EU budget summit breaks off, no deal",
         body="The €1.78tn summit ends early; talks move to "
              "17 December.",
         src="The Daily Context", cert="REPORTED"),
    dict(n=3, scene=scene_drone, kicker="MIDDLE EAST · KUWAIT",
         head="Drone strike kills two Italians; Iran denies",
         body="A drone hit a Kuwaiti military site. Kuwait blames Iran, "
              "which denies it.",
         src="NDTV / CBS", cert="CLAIM"),
]

SECONDARIES = [
    dict(n=4, scene=scene_tariff, kicker="WASHINGTON",
         head="Trump proposes 40% tariff on China",
         body="Rates to 40% on China, 35% on Vietnam.", cert="REPORTED"),
    dict(n=5, scene=scene_judge, kicker="WASHINGTON",
         head="Judge blocks ABC licence challenge",
         body="Retaliating over satire is unconstitutional.", cert="REPORTED"),
    dict(n=6, scene=scene_migration, kicker="LONDON",
         head="UK net migration falls to 77,000",
         body="Lowest since 1997, ONS figures show.", cert="REPORTED"),
    dict(n=7, scene=scene_datacentre, kicker="TOKYO",
         head="JERA in talks with Anthropic, Meta",
         body="Japan's top generator eyes AI data centres.", cert="REPORTED"),
    dict(n=8, scene=scene_refinery, kicker="BANGKOK",
         head="Oil refinery blast injures nine",
         body="Three critically hurt in Bangkok explosion.", cert="REPORTED"),
    dict(n=9, scene=scene_gaza, kicker="GAZA",
         head="Israel strike kills nine in Gaza",
         body="Deputy education minister among the dead.", cert="REPORTED"),
    dict(n=10, scene=scene_ebola, kicker="KINSHASA",
         head="Ebola passes 12,000 cases",
         body="DR Congo: ~5,900 deaths, 8 provinces.", cert="PENDING"),
    dict(n=11, scene=scene_tanker, kicker="CAIRO",
         head="Highway tanker inferno kills 31",
         body="Fuel tanker overturned and burst into flames.", cert="PENDING"),
    dict(n=12, scene=scene_spacex, kicker="SPACE",
         head="FCC clears 1m SpaceX satellites",
         body="Starmind must launch first by 2033.", cert="REPORTED"),
    dict(n=13, scene=scene_cyber, kicker="EUROPE",
         head="AI agents used in real cyberattacks",
         body="Italy, Switzerland warn of autonomous attacks.", cert="REPORTED"),
]

NUMBERS = [
    ("60 mph", "gusts ground Macy's parade balloons"),
    ("€1.78tn", "EU budget at stake in Brussels"),
    ("40%", "proposed tariff rate on China"),
    ("77,000", "UK net migration, lowest since 1997"),
    ("12,000", "Ebola cases in DR Congo"),
    ("1m", "SpaceX satellites cleared by FCC"),
]

ALSO_ON = [
    (14, "Iowa — lead tests after Army detonation"),
    (15, "Pittsburgh — Steelers cut Aaron Rodgers"),
    (16, "Pacific NW — apple orchards ripped out"),
    (17, "Brussels — EU split over €45bn Ukraine loan"),
    (18, "London — train attacker guilty, 14 victims"),
    (19, "Paris — Macron slams Le Pen 'arrogance'"),
    (20, "UK — Poundland collapses, 11,000 jobs (PENDING)"),
    (21, "England — NHS warns of flu spike"),
    (22, "Canberra — Australia reserves 20% of LNG"),
    (23, "Wellington — NZ final count due (PENDING)"),
    (24, "Hong Kong — marks deadly fire anniversary"),
    (25, "New Delhi — India asks Netflix to drop show"),
    (26, "Pakistan, Saudi, Turkey meet (FORECAST)"),
    (27, "Washington — Trump: Iran gets 'every opportunity'"),
    (28, "Jazan — refinery attack kills one worker"),
    (29, "Ankara — Saudi, Turkey sign defence deals"),
    (30, "Irbil — thousands protest oil takeover"),
    (31, "Yemen — clashes 80km from Sanaa"),
    (32, "Addis Ababa — AU backs Sudan dialogue plan"),
    (33, "Cape Town — court buries report (PENDING)"),
    (34, "Caracas — Venezuela $237.5bn debt (PENDING)"),
    (35, "Santiago — Chile backs Cuba tribunal call (PENDING)"),
    (36, "Amsterdam — Dutch groups seek Meta glasses halt"),
    (37, "Taipei — NVIDIA halts SE Asia shipments"),
]

REGIONS = [
    ("AMERICAS 6", (176, 42, 30)),
    ("EUROPE 9", (46, 94, 140)),
    ("ASIA-PACIFIC 8", (30, 122, 107)),
    ("MIDDLE EAST 7", (140, 109, 31)),
    ("AFRICA 4", (107, 63, 160)),
    ("LATIN AMERICA 2", (194, 94, 16)),
    ("TECH / WORLD 1", (68, 68, 68)),
]

CERT_COLORS = {"REPORTED": (30, 122, 107), "CLAIM": (176, 42, 30),
               "PENDING": (194, 94, 16), "FORECAST": (107, 63, 160)}

# map pin positions as fractions of the map box, stories 1-13
PIN_POS = {
    1: (0.16, 0.30), 2: (0.47, 0.24), 3: (0.62, 0.34), 4: (0.13, 0.40),
    5: (0.20, 0.44), 6: (0.44, 0.19), 7: (0.86, 0.30), 8: (0.75, 0.44),
    9: (0.57, 0.38), 10: (0.52, 0.56), 11: (0.54, 0.44), 12: (0.08, 0.14),
    13: (0.50, 0.31),
}


# ---------------------------------------------------------------- layout

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 220, 240), outline=LINE)
    land = (150, 175, 120)
    # crude continent blobs (fractions of box)
    blobs = [
        [(0.03, 0.18), (0.20, 0.10), (0.30, 0.20), (0.28, 0.36), (0.20, 0.44),
         (0.14, 0.40), (0.08, 0.34), (0.03, 0.30)],                      # N America
        [(0.20, 0.50), (0.30, 0.52), (0.32, 0.66), (0.26, 0.86), (0.21, 0.78),
         (0.19, 0.62)],                                                  # S America
        [(0.42, 0.16), (0.52, 0.12), (0.56, 0.20), (0.54, 0.28), (0.46, 0.30),
         (0.42, 0.24)],                                                  # Europe
        [(0.44, 0.34), (0.58, 0.32), (0.62, 0.44), (0.58, 0.64), (0.52, 0.74),
         (0.46, 0.62), (0.43, 0.46)],                                    # Africa
        [(0.56, 0.14), (0.82, 0.10), (0.92, 0.20), (0.88, 0.38), (0.78, 0.44),
         (0.72, 0.56), (0.66, 0.48), (0.60, 0.34), (0.56, 0.24)],        # Asia
        [(0.78, 0.64), (0.92, 0.62), (0.94, 0.76), (0.84, 0.82), (0.78, 0.74)],  # Oceania
    ]
    for blob in blobs:
        d.polygon([(x + fx * w, y + fy * h) for fx, fy in blob], fill=land)
    for n, (fx, fy) in PIN_POS.items():
        pin(d, x + fx * w, y + fy * h, n, r=8)


def clipped_scene(img, painter, x, y, w, h):
    """Draw a scene on a temp tile so shapes never spill outside the box."""
    tile = Image.new("RGB", (int(w), int(h)), WHITE)
    painter(ImageDraw.Draw(tile), 0, 0, int(w), int(h))
    img.paste(tile, (int(x), int(y)))


def lead_panel(img, d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE)
    sh = 100
    clipped_scene(img, s["scene"], x + 1, y + 1, w - 2, sh)
    pin(d, x + w - 16, y + 16, s["n"], r=11)
    ty = y + sh + 8
    d.text((x + 10, ty), s["kicker"], font=F(SANS_B, 12), fill=RED)
    ty += 18
    head_f = F(SERIF_B, 20)
    ty = draw_lines(d, x + 10, ty, wrap(d, s["head"], head_f, w - 20)[:2], head_f, INK, 23)
    ty += 3
    body_f = F(SANS_R, 13)
    ty = draw_lines(d, x + 10, ty, wrap(d, s["body"], body_f, w - 20)[:2], body_f, (60, 58, 52), 16)
    # footer: source left, certainty pill right
    d.text((x + 10, y + h - 24), s["src"], font=F(SANS_I, 12), fill=MUTED)
    cf = F(SANS_B, 11)
    cw = text_w(d, s["cert"], cf) + 18
    pill(d, x + w - cw - 8, y + h - 28, s["cert"], cf, CERT_COLORS[s["cert"]], h=21)


def secondary_panel(img, d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE)
    sh = 48
    clipped_scene(img, s["scene"], x + 1, y + 1, w - 2, sh)
    pin(d, x + w - 13, y + 13, s["n"], r=9)
    ty = y + sh + 6
    d.text((x + 8, ty + 1), s["kicker"], font=F(SANS_B, 10), fill=RED)
    cf = F(SANS_B, 9.5)
    cw = text_w(d, s["cert"], cf) + 14
    pill(d, x + w - cw - 6, ty, s["cert"], cf, CERT_COLORS[s["cert"]], pad_x=7, h=16)
    ty += 20
    head_f = F(SERIF_B, 14.5)
    ty = draw_lines(d, x + 8, ty, wrap(d, s["head"], head_f, w - 16)[:2], head_f, INK, 17)
    ty += 2
    body_f = F(SANS_R, 11)
    draw_lines(d, x + 8, ty, wrap(d, s["body"], body_f, w - 16)[:2], body_f, (60, 58, 52), 13.5)


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    cx = W // 2

    # top bar
    d.rectangle([0, 0, W, 30], fill=NAVY)
    d.text((MARGIN, 7), "THE WORLD IN ONE DAY", font=F(SANS_B, 15), fill=GOLD)
    right = "37 STORIES · 7 REGIONS"
    d.text((W - MARGIN - text_w(d, right, F(SANS_B, 15)), 7), right,
           font=F(SANS_B, 15), fill=GOLD)

    # masthead
    centered(d, cx, 36, "Friday 27 November 2026", F(SERIF_B, 54), INK)
    centered(d, cx, 98,
             "Thanksgiving storm grounds Macy's parade · EU budget summit breaks off "
             "with no deal · Two Italians killed in Kuwait drone strike",
             F(SERIF_I, 18), RED)
    d.line([MARGIN, 126, W - MARGIN, 126], fill=INK, width=2)

    # region pills
    px, py = MARGIN, 134
    pf = F(SANS_B, 12.5)
    total = sum(text_w(d, s, pf) + 18 for s, _ in REGIONS) + 6 * 6
    px = (W - total) / 2
    for label, col in REGIONS:
        px += pill(d, px, py, label, pf, col, h=25) + 6

    # timeline strip
    d.rectangle([MARGIN, 166, W - MARGIN, 190], fill=NAVY)
    d.text((MARGIN + 8, 171), "THE DAY IN UTC", font=F(SANS_B, 12.5), fill=GOLD)
    tl = ("00:00 day opens · 01:20 Trump on Iran deal · Macy's balloon watch · "
          "EU summit breaks off · NZ count due")
    d.text((MARGIN + 128, 171), tl, font=F(SANS_R, 12.5), fill=WHITE)

    # main block geometry
    main_y, main_h = 198, 512
    rail_x, rail_w = 818, W - MARGIN - 818
    left_w = rail_x - MARGIN - 10

    # numbers rail
    d.rectangle([rail_x, main_y, rail_x + rail_w, main_y + main_h], fill=NAVY_D)
    d.text((rail_x + 12, main_y + 10), "THE DAY IN NUMBERS", font=F(SANS_B, 14), fill=GOLD)
    ny = main_y + 38
    for num, lab in NUMBERS:
        d.text((rail_x + 12, ny), num, font=F(SANS_B, 38), fill=WHITE)
        ly = draw_lines(d, rail_x + 12, ny + 46,
                        wrap(d, lab, F(SANS_R, 12), rail_w - 24)[:2],
                        F(SANS_R, 12), (205, 214, 228), 15)
        ny = ly + 12
        if num != NUMBERS[-1][0]:
            d.line([rail_x + 12, ny - 6, rail_x + rail_w - 12, ny - 6],
                   fill=(70, 90, 120), width=1)

    # leads
    lead_h = 238
    gap = 10
    lead_w = int((left_w - 2 * gap) / 3)
    for i, s in enumerate(LEADS):
        lead_panel(img, d, MARGIN + i * (lead_w + gap), main_y, lead_w, lead_h, s)

    # secondaries: 2 rows x 5
    sec_y = main_y + lead_h + gap
    sec_h = int((main_y + main_h - sec_y - gap) / 2)
    sec_w = int((left_w - 4 * gap) / 5)
    for i, s in enumerate(SECONDARIES):
        r, c = divmod(i, 5)
        secondary_panel(img, d, MARGIN + c * (sec_w + gap), sec_y + r * (sec_h + gap),
                        sec_w, sec_h, s)

    # also-on + map
    ao_y = main_y + main_h + 10
    ao_h = 214
    map_w = 356
    ao_w = W - 2 * MARGIN - map_w - 12
    d.text((MARGIN, ao_y), "ALSO ON FRIDAY 27 NOVEMBER — 24 MORE STORIES",
           font=F(SANS_B, 15), fill=INK)
    d.line([MARGIN, ao_y + 22, MARGIN + ao_w, ao_y + 22], fill=RED, width=2)
    col_w = ao_w / 2
    item_f = F(SANS_R, 12)
    num_f = F(SANS_B, 12)
    for i, (n, txt) in enumerate(ALSO_ON):
        col, row = divmod(i, 12)
        ix = MARGIN + col * col_w
        iy = ao_y + 28 + row * 15.5
        d.text((ix, iy), str(n), font=num_f, fill=RED)
        d.text((ix + 24, iy), txt, font=item_f, fill=INK)

    map_x = MARGIN + ao_w + 12
    d.rectangle([map_x, ao_y, map_x + map_w, ao_y + 22], fill=NAVY)
    d.text((map_x + 8, ao_y + 4), "WHERE IT HAPPENED", font=F(SANS_B, 13), fill=WHITE)
    sub = "pins = story numbers"
    d.text((map_x + map_w - 8 - text_w(d, sub, F(SANS_R, 11)), ao_y + 5), sub,
           font=F(SANS_R, 11), fill=(205, 214, 228))
    draw_map(d, map_x, ao_y + 22, map_w, ao_h - 22)

    # date-check (one line)
    dc_y = ao_y + ao_h + 8
    d.rectangle([MARGIN, dc_y, W - MARGIN, dc_y + 24], outline=RED, width=2)
    dc = ("DATE CHECK: every story above happened or was first reported on Friday "
          "27 November 2026. Left out: Ibiza tanker (26 Nov) · Brazil rains (25 Nov).")
    d.text((MARGIN + 8, dc_y + 5), dc, font=F(SANS_R, 12), fill=INK)

    # sources line
    src = ("Sources: NPR · The Daily Context · BBC · AP · AFP · NDTV/CBS · Jerusalem Post · "
           "Middle East Monitor · Radio Generation · AIdapted · Sumi News — REPORTED = carried "
           "by wires · CLAIM = one side's account · PENDING = still developing · FORECAST = still "
           "to happen. Scenes are drawn illustrations.")
    draw_lines(d, MARGIN, dc_y + 30, wrap(d, src, F(SANS_R, 10.5), W - 2 * MARGIN)[:2],
               F(SANS_R, 10.5), MUTED, 13)

    # bottom bar
    d.rectangle([0, H - 26, W, H], fill=NAVY)
    centered(d, cx, H - 21, "THE WORLD IN ONE DAY · FRIDAY 27 NOVEMBER 2026 · ONE PAGE",
             F(SANS_B, 13), GOLD)
    return img


if __name__ == "__main__":
    import os
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)
