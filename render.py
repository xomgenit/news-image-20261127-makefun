#!/usr/bin/env python3
"""Render 'The World in One Day — Friday 27 November 2026' as a 1024x1024
broadsheet PNG. Drawn entirely with PIL shapes: serif masthead, numbers
strip, lead row, secondary grid, world map with numbered pins, and an
also-on list. Run: python3 render.py"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PAPER = (250, 248, 243)
INK = (26, 26, 32)
NAVY = (16, 34, 68)
GOLD = (212, 168, 60)
RED = (178, 32, 40)
GREY = (96, 96, 104)
LIGHT = (226, 222, 212)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def grad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(x0, y), (x1, y)], fill=c)


def scene_storm(d, box):
    """Macy's parade storm: balloon, skyline, wind streaks, rain."""
    x0, y0, x1, y1 = box
    grad(d, box, (110, 130, 165), (190, 200, 215))
    # skyline
    for i, h in enumerate([38, 55, 30, 62, 44, 52]):
        bx = x0 + 8 + i * 52
        d.rectangle([bx, y1 - h, bx + 40, y1], fill=(60, 70, 95))
    # balloon (Spider-Man-ish red balloon) tipping in wind
    cx, cy = x0 + 90, y0 + 34
    d.ellipse([cx - 26, cy - 20, cx + 26, cy + 20], fill=(200, 40, 45))
    d.line([(cx, cy + 20), (cx + 14, y1 - 8)], fill=(40, 40, 50), width=2)
    d.line([(cx - 10, cy + 18), (cx + 22, y1 - 8)], fill=(40, 40, 50), width=1)
    # wind streaks
    for i in range(5):
        yy = y0 + 12 + i * 16
        d.line([(x1 - 130, yy), (x1 - 12, yy - 6)], fill=(240, 244, 250), width=3)
    # rain
    for i in range(14):
        rx = x0 + 12 + i * 22
        d.line([(rx, y0 + 6 + (i % 3) * 8), (rx - 5, y0 + 18 + (i % 3) * 8)],
               fill=(200, 215, 235), width=1)


def scene_eu(d, box):
    """EU council: round table, flags, euro coin."""
    x0, y0, x1, y1 = box
    grad(d, box, (205, 215, 235), (235, 238, 245))
    # flags row
    cols = [(0, 40, 120), (250, 200, 0), (180, 30, 40), (0, 120, 60),
            (240, 240, 240), (200, 120, 0)]
    for i, c in enumerate(cols):
        fx = x0 + 14 + i * 48
        d.line([(fx, y0 + 6), (fx, y0 + 30)], fill=(90, 90, 90), width=2)
        d.rectangle([fx, y0 + 6, fx + 26, y0 + 20], fill=c, outline=(120, 120, 120))
    # council table (ellipse)
    d.ellipse([x0 + 30, y1 - 52, x1 - 30, y1 - 8], fill=(140, 100, 60),
              outline=(90, 60, 30), width=2)
    d.ellipse([x0 + 70, y1 - 44, x1 - 70, y1 - 16], fill=(170, 130, 80))
    # euro coin
    cx, cy = (x0 + x1) // 2, y1 - 30
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(245, 200, 60),
              outline=(160, 120, 20), width=2)
    d.text((cx, cy), "€", font=font(SERIF_B, 16), fill=(120, 85, 10), anchor="mm")
    # seats (heads)
    for i in range(8):
        sx = x0 + 44 + i * 34
        d.ellipse([sx - 5, y1 - 58, sx + 5, y1 - 48], fill=(70, 70, 80))


def scene_drone(d, box):
    """Kuwait drone strike: drone, facility, explosion, sea."""
    x0, y0, x1, y1 = box
    grad(d, box, (240, 200, 150), (250, 230, 200))
    # sea strip
    d.rectangle([x0, y1 - 18, x1, y1], fill=(70, 120, 170))
    # facility
    d.rectangle([x0 + 120, y1 - 58, x1 - 16, y1 - 18], fill=(150, 140, 130),
                outline=(100, 95, 85), width=1)
    d.rectangle([x0 + 150, y1 - 80, x0 + 168, y1 - 58], fill=(120, 112, 102))
    # explosion
    ex, ey = x0 + 210, y1 - 52
    for dx, dy, r in [(0, 0, 16), (-12, -8, 10), (12, -6, 11), (0, -14, 9)]:
        d.ellipse([ex + dx - r, ey + dy - r, ex + dx + r, ey + dy + r],
                  fill=(235, 110, 30))
    d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(250, 200, 60))
    # drone
    dx, dy = x0 + 60, y0 + 26
    d.ellipse([dx - 16, dy - 6, dx + 16, dy + 6], fill=(40, 44, 52))
    for sx in (-20, 20):
        d.line([(dx + sx - 8, dy - 10), (dx + sx + 8, dy - 10)], fill=(40, 44, 52), width=3)
        d.line([(dx, dy), (dx + sx, dy - 8)], fill=(40, 44, 52), width=2)
    d.line([(dx + 8, dy + 5), (ex - 6, ey - 10)], fill=(200, 60, 40), width=1)


def scene_tariff(d, box):
    """Tariff: container ship, crane, percentage tag."""
    x0, y0, x1, y1 = box
    grad(d, box, (170, 200, 225), (220, 232, 242))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(60, 110, 160))
    # ship hull + containers
    d.rectangle([x0 + 18, y1 - 40, x1 - 30, y1 - 22], fill=(150, 50, 50))
    for i, c in enumerate([(220, 120, 30), (40, 140, 90), (50, 90, 180),
                           (200, 170, 40), (130, 60, 160)]):
        cx = x0 + 24 + i * 34
        d.rectangle([cx, y1 - 62, cx + 30, y1 - 40], fill=c, outline=(255, 255, 255))
    # crane
    d.line([(x1 - 26, y0 + 8), (x1 - 26, y1 - 22)], fill=(80, 80, 90), width=4)
    d.line([(x1 - 26, y0 + 10), (x0 + 90, y0 + 10)], fill=(80, 80, 90), width=3)
    d.line([(x0 + 100, y0 + 10), (x0 + 100, y0 + 26)], fill=(80, 80, 90), width=2)
    # % tag
    d.rounded_rectangle([x0 + 8, y0 + 8, x0 + 62, y0 + 34], radius=4, fill=RED)
    d.text((x0 + 35, y0 + 21), "40%", font=font(SANS_B, 14), fill=(255, 255, 255), anchor="mm")


def scene_gavel(d, box):
    """Court ruling: gavel, scales, TV screen."""
    x0, y0, x1, y1 = box
    grad(d, box, (215, 205, 190), (240, 235, 225))
    # bench
    d.rectangle([x0 + 10, y1 - 26, x1 - 10, y1 - 8], fill=(110, 75, 45))
    # scales
    cx = x0 + 60
    d.line([(cx, y0 + 14), (cx, y1 - 40)], fill=(150, 120, 40), width=3)
    d.line([(cx - 34, y0 + 20), (cx + 34, y0 + 20)], fill=(150, 120, 40), width=3)
    for sx in (-34, 34):
        d.line([(cx + sx, y0 + 20), (cx + sx - 10, y0 + 36)], fill=(150, 120, 40), width=1)
        d.line([(cx + sx, y0 + 20), (cx + sx + 10, y0 + 36)], fill=(150, 120, 40), width=1)
        d.arc([cx + sx - 12, y0 + 32, cx + sx + 12, y0 + 44], 0, 180, fill=(150, 120, 40), width=2)
    # TV with ABC
    d.rectangle([x1 - 96, y0 + 16, x1 - 18, y0 + 58], fill=(30, 30, 40), outline=(150, 150, 150))
    d.text(((x1 - 96 + x1 - 18) // 2, y0 + 37), "ABC", font=font(SANS_B, 15),
           fill=(255, 210, 60), anchor="mm")
    # gavel
    gx, gy = x0 + 130, y1 - 34
    d.line([(gx, gy), (gx + 34, gy - 22)], fill=(120, 80, 40), width=5)
    d.rectangle([gx + 28, gy - 34, gx + 48, gy - 16], fill=(90, 55, 25))


def scene_migration(d, box):
    """Migration: downward chart, suitcase, border sign."""
    x0, y0, x1, y1 = box
    grad(d, box, (225, 232, 240), (245, 247, 250))
    # chart axes + falling line
    d.line([(x0 + 16, y0 + 8), (x0 + 16, y1 - 24)], fill=(120, 120, 130), width=2)
    d.line([(x0 + 16, y1 - 24), (x1 - 70, y1 - 24)], fill=(120, 120, 130), width=2)
    pts = [(x0 + 20, y0 + 16), (x0 + 60, y0 + 24), (x0 + 100, y0 + 40),
           (x0 + 140, y0 + 52), (x0 + 175, y1 - 30)]
    d.line(pts, fill=RED, width=3)
    for p in pts:
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=RED)
    d.text((x0 + 30, y1 - 16), "77k", font=font(SANS_B, 13), fill=RED)
    # suitcase
    sx, sy = x1 - 58, y1 - 48
    d.rectangle([sx, sy, sx + 40, sy + 30], fill=(160, 90, 40), outline=(110, 60, 25), width=2)
    d.line([(sx + 12, sy), (sx + 12, sy - 8), (sx + 28, sy - 8), (sx + 28, sy)],
           fill=(110, 60, 25), width=2)
    d.line([(sx + 20, sy), (sx + 20, sy + 30)], fill=(110, 60, 25), width=2)


def scene_data(d, box):
    """Data centre: server racks, power lines, chip."""
    x0, y0, x1, y1 = box
    grad(d, box, (200, 220, 235), (232, 240, 248))
    # racks
    for i in range(4):
        rx = x0 + 14 + i * 44
        d.rectangle([rx, y1 - 56, rx + 34, y1 - 8], fill=(45, 60, 85),
                    outline=(25, 35, 55), width=1)
        for j in range(4):
            d.rectangle([rx + 5, y1 - 50 + j * 10, rx + 29, y1 - 44 + j * 10],
                        fill=(90, 180, 230) if j % 2 == 0 else (120, 210, 150))
    # pylon
    px = x1 - 34
    d.line([(px, y0 + 10), (px - 12, y1 - 8)], fill=(90, 90, 100), width=2)
    d.line([(px, y0 + 10), (px + 12, y1 - 8)], fill=(90, 90, 100), width=2)
    d.line([(px - 14, y0 + 18), (px + 14, y0 + 18)], fill=(90, 90, 100), width=2)
    d.line([(px - 10, y0 + 30), (px + 10, y0 + 30)], fill=(90, 90, 100), width=2)
    # chip
    cx, cy = x1 - 70, y0 + 24
    d.rectangle([cx - 11, cy - 11, cx + 11, cy + 11], fill=(30, 30, 40))
    for t in (-7, 0, 7):
        d.line([(cx + t, cy - 11), (cx + t, cy - 16)], fill=(30, 30, 40), width=2)
        d.line([(cx + t, cy + 11), (cx + t, cy + 16)], fill=(30, 30, 40), width=2)


def scene_blast(d, box):
    """Refinery explosion: tanks, fireball, smoke."""
    x0, y0, x1, y1 = box
    grad(d, box, (235, 215, 190), (248, 238, 222))
    # tanks
    for i in range(3):
        tx = x0 + 16 + i * 52
        d.rectangle([tx, y1 - 44, tx + 42, y1 - 10], fill=(190, 190, 195),
                    outline=(130, 130, 138), width=1)
        d.ellipse([tx, y1 - 50, tx + 42, y1 - 38], fill=(210, 210, 215))
    # fireball
    ex, ey = x0 + 130, y1 - 52
    for dx, dy, r in [(0, 0, 20), (-16, -6, 13), (15, -8, 14), (0, -16, 11)]:
        d.ellipse([ex + dx - r, ey + dy - r, ex + dx + r, ey + dy + r], fill=(232, 105, 28))
    d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(252, 205, 70))
    # smoke
    for i, r in enumerate([9, 12, 15]):
        sx = ex + 6 + i * 16
        sy = ey - 26 - i * 12
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 118, 115))
    # flare stack
    d.line([(x1 - 22, y0 + 12), (x1 - 22, y1 - 10)], fill=(110, 110, 118), width=4)
    d.ellipse([x1 - 28, y0 + 2, x1 - 16, y0 + 14], fill=(245, 160, 50))


def scene_gaza(d, box):
    """Gaza strike: apartment block, jet, rubble."""
    x0, y0, x1, y1 = box
    grad(d, box, (225, 205, 185), (245, 232, 215))
    # apartment block (one side damaged)
    bx = x0 + 70
    d.rectangle([bx, y0 + 26, bx + 90, y1 - 14], fill=(185, 165, 140),
                outline=(140, 122, 100), width=1)
    for r in range(3):
        for c in range(3):
            wx = bx + 8 + c * 28
            wy = y0 + 34 + r * 22
            fill = (70, 70, 75) if (r + c) % 2 else (120, 130, 140)
            d.rectangle([wx, wy, wx + 18, wy + 14], fill=fill)
    # damage hole
    d.ellipse([bx + 55, y0 + 40, bx + 88, y0 + 72], fill=(60, 52, 45))
    # rubble
    for i in range(6):
        rx = bx + 6 + i * 15
        d.polygon([(rx, y1 - 14), (rx + 12, y1 - 14), (rx + 6, y1 - 22 - (i % 3) * 3)],
                  fill=(150, 135, 115))
    # jet
    jx, jy = x0 + 30, y0 + 18
    d.polygon([(jx - 16, jy), (jx + 14, jy - 3), (jx + 18, jy + 3), (jx - 12, jy + 5)],
              fill=(60, 64, 72))
    d.line([(jx + 6, jy + 3), (bx + 60, y0 + 46)], fill=(190, 60, 40), width=1)
    # smoke
    for i, r in enumerate([8, 11]):
        sx = bx + 72 + i * 12
        d.ellipse([sx - r, y0 + 26 - i * 8 - r, sx + r, y0 + 26 - i * 8 + r],
                  fill=(130, 125, 118))


def scene_ebola(d, box):
    """Ebola: clinic tent, virus particle, vial."""
    x0, y0, x1, y1 = box
    grad(d, box, (215, 230, 215), (240, 246, 238))
    # tent
    d.polygon([(x0 + 16, y1 - 10), (x0 + 66, y0 + 24), (x0 + 116, y1 - 10)],
              fill=(245, 245, 242), outline=(150, 150, 145), width=1)
    # red cross
    cx, cy = x0 + 66, y1 - 34
    d.rectangle([cx - 4, cy - 11, cx + 4, cy + 11], fill=RED)
    d.rectangle([cx - 11, cy - 4, cx + 11, cy + 4], fill=RED)
    # virus particle
    vx, vy = x0 + 160, y0 + 30
    d.ellipse([vx - 13, vy - 13, vx + 13, vy + 13], fill=(150, 60, 140))
    import math
    for a in range(0, 360, 45):
        rad = math.radians(a)
        d.line([(vx + 13 * math.cos(rad), vy + 13 * math.sin(rad)),
                (vx + 21 * math.cos(rad), vy + 21 * math.sin(rad))],
               fill=(150, 60, 140), width=2)
        ex = vx + 23 * math.cos(rad)
        ey = vy + 23 * math.sin(rad)
        d.ellipse([ex - 3, ey - 3, ex + 3, ey + 3], fill=(180, 90, 170))
    # vial
    d.rectangle([x1 - 40, y1 - 46, x1 - 22, y1 - 10], fill=(170, 215, 230),
                outline=(90, 140, 165), width=1)
    d.rectangle([x1 - 42, y1 - 52, x1 - 20, y1 - 46], fill=(90, 140, 165))
    d.rectangle([x1 - 38, y1 - 30, x1 - 24, y1 - 12], fill=(230, 90, 90))


def scene_tanker(d, box):
    """Cairo tanker fire: overturned tanker, flames, highway."""
    x0, y0, x1, y1 = box
    grad(d, box, (240, 215, 180), (250, 238, 215))
    # highway
    d.rectangle([x0, y1 - 20, x1, y1], fill=(80, 80, 88))
    for i in range(6):
        d.rectangle([x0 + 10 + i * 36, y1 - 12, x0 + 30 + i * 36, y1 - 9],
                    fill=(240, 240, 240))
    # tanker on side
    d.rounded_rectangle([x0 + 30, y1 - 52, x0 + 160, y1 - 24], radius=12,
                        fill=(200, 200, 205), outline=(130, 130, 138), width=1)
    d.rectangle([x0 + 160, y1 - 48, x0 + 188, y1 - 24], fill=(90, 130, 180))
    # flames
    for i, fx in enumerate([x0 + 60, x0 + 100, x0 + 140]):
        d.polygon([(fx, y1 - 52), (fx + 14, y1 - 52), (fx + 7, y1 - 78 - (i % 2) * 8)],
                  fill=(238, 120, 30))
        d.polygon([(fx + 4, y1 - 52), (fx + 11, y1 - 52), (fx + 7, y1 - 66)],
                  fill=(252, 200, 70))
    # smoke
    for i, r in enumerate([10, 13, 16]):
        sx = x0 + 110 + i * 22
        sy = y0 + 20 - i * 4
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(125, 120, 115))


def scene_space(d, box):
    """Orbital data centres: satellites, Earth arc, solar panels."""
    x0, y0, x1, y1 = box
    grad(d, box, (12, 20, 48), (30, 48, 92))
    # stars
    for i in range(18):
        sx = x0 + 10 + (i * 53) % (x1 - x0 - 20)
        sy = y0 + 6 + (i * 29) % 50
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(230, 235, 250))
    # earth arc
    d.ellipse([x0 - 60, y1 - 34, x1 + 60, y1 + 70], fill=(60, 130, 200))
    d.ellipse([x0 + 40, y1 - 26, x0 + 110, y1 - 2], fill=(90, 170, 110))
    # satellites
    for sx, sy in [(x0 + 60, y0 + 28), (x0 + 150, y0 + 20), (x1 - 50, y0 + 36)]:
        d.rectangle([sx - 8, sy - 6, sx + 8, sy + 6], fill=(220, 225, 235))
        d.rectangle([sx - 26, sy - 4, sx - 10, sy + 4], fill=(70, 110, 190))
        d.rectangle([sx + 10, sy - 4, sx + 26, sy + 4], fill=(70, 110, 190))
        d.line([(sx, sy + 6), (sx, y1 - 30)], fill=(150, 190, 240), width=1)


def scene_agent(d, box):
    """AI agent attack: terminal, robot head, warning."""
    x0, y0, x1, y1 = box
    grad(d, box, (28, 34, 48), (48, 58, 80))
    # terminal
    d.rectangle([x0 + 12, y0 + 12, x0 + 150, y1 - 12], fill=(10, 14, 22),
                outline=(90, 200, 140), width=1)
    lines = ["> scan --all", "> found 3 holes", "> exploit...", "> access!"]
    for i, t in enumerate(lines):
        d.text((x0 + 20, y0 + 20 + i * 15), t, font=font(SANS, 10),
               fill=(120, 230, 160))
    # robot head
    rx, ry = x1 - 62, y0 + 22
    d.rounded_rectangle([rx, ry, rx + 44, ry + 34], radius=6, fill=(200, 208, 220))
    d.ellipse([rx + 9, ry + 12, rx + 17, ry + 20], fill=(220, 50, 50))
    d.ellipse([rx + 27, ry + 12, rx + 35, ry + 20], fill=(220, 50, 50))
    d.line([(rx + 22, ry), (rx + 22, ry - 10)], fill=(200, 208, 220), width=2)
    d.ellipse([rx + 19, ry - 15, rx + 25, ry - 9], fill=(240, 200, 60))
    # warning triangle
    wx, wy = x1 - 40, y1 - 22
    d.polygon([(wx, wy - 14), (wx - 12, wy + 8), (wx + 12, wy + 8)], fill=(250, 200, 50))
    d.text((wx, wy), "!", font=font(SANS_B, 12), fill=(60, 45, 0), anchor="mm")


def scene_physics(d, box):
    """Physics benchmark: chalkboard equations, atom, score."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(35, 70, 60))
    d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=(150, 110, 60), width=3)
    eqs = ["E = mc²", "∇²ψ + k²ψ = 0", "∫ F·dx = ΔK"]
    for i, t in enumerate(eqs):
        d.text((x0 + 14, y0 + 10 + i * 18), t, font=font(SERIF, 13),
               fill=(240, 245, 240))
    # atom
    cx, cy = x1 - 44, y0 + 30
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(250, 210, 80))
    for a in (0, 60, 120):
        d.ellipse([cx - 20, cy - 8, cx + 20, cy + 8], outline=(200, 225, 240), width=1)
    # score
    d.rounded_rectangle([x1 - 78, y1 - 34, x1 - 10, y1 - 10], radius=4, fill=(250, 210, 80))
    d.text((x1 - 44, y1 - 22), "49/50", font=font(SANS_B, 14), fill=(60, 45, 0), anchor="mm")


def scene_debt(d, box):
    """Venezuela debt: bar chart, oil derrick, coin stack."""
    x0, y0, x1, y1 = box
    grad(d, box, (232, 226, 215), (248, 244, 235))
    # bars rising
    heights = [22, 34, 48, 64]
    for i, h in enumerate(heights):
        bx = x0 + 18 + i * 30
        d.rectangle([bx, y1 - 16 - h, bx + 22, y1 - 16], fill=RED if i == 3 else (90, 110, 150))
    d.line([(x0 + 12, y1 - 16), (x0 + 150, y1 - 16)], fill=(120, 120, 130), width=2)
    d.text((x0 + 18, y0 + 8), "$237.5bn", font=font(SANS_B, 14), fill=RED)
    # derrick
    dx = x1 - 52
    d.polygon([(dx - 18, y1 - 12), (dx, y0 + 14), (dx + 18, y1 - 12)],
              outline=(70, 70, 80), width=2)
    d.line([(dx - 12, y1 - 32), (dx + 12, y1 - 32)], fill=(70, 70, 80), width=2)
    d.line([(dx - 7, y1 - 52), (dx + 7, y1 - 52)], fill=(70, 70, 80), width=2)
    # coin stack
    for i in range(4):
        cy = y1 - 16 - i * 7
        d.ellipse([x1 - 100, cy - 6, x1 - 68, cy + 4], fill=(245, 200, 60),
                  outline=(160, 120, 20), width=1)


LEADS = [
    dict(num=1, tag="AMERICAS · NEW YORK", cert="REPORTED", scene=scene_storm,
         head="Storms batter Thanksgiving travel; Macy's parade postponed",
         body="Severe storms threaten widespread delays as millions travel. The 100th Macy's Thanksgiving Day Parade was rescheduled to Saturday over gusts up to 60 mph — its first postponement ever. (NPR)"),
    dict(num=2, tag="EUROPE · BRUSSELS", cert="REPORTED", scene=scene_eu,
         head="EU leaders break off budget summit with no deal",
         body="The special summit on the €1.78tn 2028–34 budget ended early after seven net-contributor states refused the format. Talks move to 17 December; the €45bn Ukraine loan is stuck too. (Daily Context)"),
    dict(num=3, tag="MIDDLE EAST · KUWAIT", cert="CLAIM", scene=scene_drone,
         head="Two Italians killed in drone strike; Iran denies",
         body="A drone hit a Kuwaiti military facility, killing two Italian civilians. Kuwait blames Iran, which denies responsibility as Hormuz tensions simmer. (NDTV/CBS)"),
]

SECONDARY = [
    dict(num=4, tag="AMERICAS · WASHINGTON", cert="REPORTED", scene=scene_tariff,
         head="Trump proposes tariffs on 14 partners",
         body="Rates to 40% on China, 35% on Vietnam."),
    dict(num=5, tag="AMERICAS · WASHINGTON", cert="REPORTED", scene=scene_gavel,
         head="Judge blocks bid to challenge ABC licences",
         body="Retaliation over satire is unconstitutional."),
    dict(num=6, tag="EUROPE · LONDON", cert="REPORTED", scene=scene_migration,
         head="UK net migration falls to 77,000",
         body="Lowest since 1997, ONS figures show."),
    dict(num=7, tag="ASIA-PACIFIC · TOKYO", cert="REPORTED", scene=scene_data,
         head="JERA in talks with Anthropic, Meta",
         body="Japan's top generator eyes AI data centres."),
    dict(num=8, tag="ASIA-PACIFIC · BANGKOK", cert="REPORTED", scene=scene_blast,
         head="Oil refinery blast injures nine",
         body="Three critically hurt in Bangkok explosion."),
    dict(num=9, tag="MIDDLE EAST · GAZA", cert="REPORTED", scene=scene_gaza,
         head="Israel kills nine in Gaza strike",
         body="Deputy education minister among the dead."),
    dict(num=10, tag="AFRICA · KINSHASA", cert="PENDING", scene=scene_ebola,
         head="Ebola passes 12,000 cases in DR Congo",
         body="About 5,900 deaths; eight provinces hit."),
    dict(num=11, tag="AFRICA · CAIRO", cert="PENDING", scene=scene_tanker,
         head="Highway tanker inferno kills 31",
         body="Fuel tanker overturned and burst into flames."),
    dict(num=12, tag="TECH · SPACE", cert="REPORTED", scene=scene_space,
         head="FCC clears 1m orbital data-centre satellites",
         body="SpaceX Starmind must launch first by 2033."),
    dict(num=13, tag="TECH · EUROPE", cert="REPORTED", scene=scene_agent,
         head="AI agents used in real cyberattacks",
         body="Italy, Switzerland warn of autonomous attacks."),
    dict(num=14, tag="TECH · BENGALURU", cert="REPORTED", scene=scene_physics,
         head="GPT-6-Astra solves 49 of 50 physics problems",
         body="98% on unpublished theoretical physics set."),
    dict(num=15, tag="LATIN AMERICA · CARACAS", cert="PENDING", scene=scene_debt,
         head="Venezuela reveals $237.5bn public debt",
         body="Government report lays bare the burden."),
]

ALSO = [
    "16. Iowa: lead tests after Army detonation (NPR)",
    "17. Pittsburgh Steelers cut Aaron Rodgers (NPR)",
    "18. Pacific NW apple orchards ripped out (NPR)",
    "19. Man guilty of 14 attempted murders, London train (AP)",
    "20. Macron slams Le Pen 'arrogance' (AFP)",
    "21. Pro-shah activists disrupt Paris Iran event",
    "22. Poundland collapses; 11,000 jobs in doubt (BBC)",
    "23. NHS warns of 'horrible spike' in flu (BBC)",
    "24. Australia reserves 20% of LNG at home",
    "25. NZ final count confirms parliament (PENDING)",
    "26. India wedding draws 400,000 guests",
    "27. Hong Kong marks deadly fire anniversary",
    "28. India asks Netflix to drop Pakistani show",
    "29. Pakistan–Saudi–Turkey 'Mecca alliance' meets (FORECAST)",
    "30. Trump: Iran gets 'every opportunity' for deal",
    "31. Jazan refinery attack kills one worker",
    "32. Saudi–Turkey sign defence deals",
    "33. Thousands protest Irbil oil takeover",
    "34. Yemen clashes 80km from Sanaa; 13,343 casualties",
    "35. AU backs Ethiopia plan for Sudan talks",
    "36. Ramaphosa lifeline as court buries report",
    "37. Chile backs tribunal call on Cuba crimes",
    "38. Brazil recalls ambassador to Argentina",
    "39. Dutch groups seek halt to Meta AI glasses",
    "40. NVIDIA halts SE Asia AI server shipments",
    "41. EU split over €45bn Ukraine loan",
]

NUMBERS = [
    ("60 mph", "gusts ground\nMacy's balloons"),
    ("€1.78tn", "EU budget\nat stake"),
    ("40%", "proposed tariff\non China"),
    ("77,000", "UK net migration,\nlowest since 1997"),
    ("12,000", "Ebola cases\nin DR Congo"),
    ("1m", "SpaceX satellites\ncleared by FCC"),
]

TIMELINE = [
    "00:00 UTC day opens", "01:20 Trump on Iran deal", "06:08 NPR briefing",
    "07:00 Macy's balloon watch", "09:00 EU reaction", "12:00 NZ count due",
]

PINS = {
    1: (0.20, 0.32), 2: (0.47, 0.24), 3: (0.58, 0.38), 4: (0.18, 0.36),
    5: (0.22, 0.34), 6: (0.45, 0.22), 7: (0.84, 0.34), 8: (0.76, 0.46),
    9: (0.555, 0.40), 10: (0.52, 0.62), 11: (0.525, 0.42), 12: (0.16, 0.30),
    13: (0.48, 0.26), 14: (0.68, 0.50), 15: (0.27, 0.52),
}


def paste_scene(img, scene_fn, box):
    """Render a scene designed for ~320x90 into a small temp image,
    then resize and paste it into box so nothing overflows."""
    tmp = Image.new("RGB", (320, 90), (255, 255, 255))
    td = ImageDraw.Draw(tmp)
    scene_fn(td, (0, 0, 320, 90))
    tw, th = box[2] - box[0], box[3] - box[1]
    img.paste(tmp.resize((tw, th), Image.LANCZOS), (box[0], box[1]))


def draw_map(d, box):
    x0, y0, x1, y1 = box
    grad(d, box, (185, 212, 232), (205, 228, 245))
    land = (150, 175, 120)
    # crude continents as polygons (relative coords)
    conts = [
        [(0.04, 0.30), (0.10, 0.16), (0.24, 0.12), (0.30, 0.22), (0.27, 0.38),
         (0.20, 0.46), (0.14, 0.42), (0.06, 0.40)],                      # N America
        [(0.22, 0.54), (0.30, 0.52), (0.34, 0.62), (0.30, 0.84), (0.26, 0.86),
         (0.22, 0.68)],                                                  # S America
        [(0.44, 0.20), (0.52, 0.16), (0.55, 0.26), (0.50, 0.32), (0.44, 0.28)],  # Europe
        [(0.47, 0.38), (0.56, 0.36), (0.60, 0.50), (0.56, 0.70), (0.51, 0.72),
         (0.47, 0.56)],                                                  # Africa
        [(0.56, 0.16), (0.78, 0.12), (0.88, 0.22), (0.84, 0.38), (0.74, 0.44),
         (0.64, 0.52), (0.58, 0.44), (0.55, 0.30)],                      # Asia
        [(0.78, 0.62), (0.88, 0.60), (0.90, 0.72), (0.82, 0.76), (0.78, 0.70)],  # Oceania
    ]
    for poly in conts:
        pts = [(x0 + px * (x1 - x0), y0 + py * (y1 - y0)) for px, py in poly]
        d.polygon(pts, fill=land, outline=(110, 140, 95))
    for num, (px, py) in PINS.items():
        cx, cy = x0 + px * (x1 - x0), y0 + py * (y1 - y0)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(num), font=font(SANS_B, 8), fill=(255, 255, 255), anchor="mm")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 18  # margin
    y = 0

    # 1. top bar
    d.rectangle([0, 0, W, 28], fill=NAVY)
    d.text((M, 14), "THE WORLD IN ONE DAY", font=font(SERIF_B, 14), fill=GOLD, anchor="lm")
    d.text((W - M, 14), "41 STORIES · 7 REGIONS · EVERY ONE DATED FRIDAY 27 NOVEMBER",
           font=font(SANS_B, 11), fill=(255, 255, 255), anchor="rm")
    y = 28

    # 2. masthead
    d.text((W // 2, y + 34), "Friday 27 November 2026", font=font(SERIF_B, 46),
           fill=INK, anchor="mm")
    d.text((W // 2, y + 62), "EU budget summit collapses · Thanksgiving storm grounds Macy's parade · Two Italians killed in Kuwait drone strike",
           font=font(SERIF, 14), fill=RED, anchor="mm")
    y += 74
    d.line([(M, y), (W - M, y)], fill=INK, width=2)
    y += 4

    # 3. numbers strip
    d.rectangle([M, y, W - M, y + 52], fill=(255, 255, 255), outline=LIGHT)
    nw = (W - 2 * M) // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + nw * i + nw // 2
        d.text((cx, y + 16), num, font=font(SERIF_B, 24), fill=RED, anchor="mm")
        for j, ln in enumerate(label.split("\n")):
            d.text((cx, y + 34 + j * 11), ln, font=font(SANS, 9), fill=GREY, anchor="mm")
        if i:
            d.line([(M + nw * i, y + 6), (M + nw * i, y + 46)], fill=LIGHT, width=1)
    y += 56

    # 4. region bar
    regions = [("EUROPE 8", (90, 110, 180)), ("MIDDLE EAST 7", (200, 120, 40)),
               ("AMERICAS 6", (60, 140, 90)), ("ASIA-PACIFIC 8", (170, 60, 90)),
               ("AFRICA 4", (200, 170, 50)), ("LATAM 3", (120, 80, 160)),
               ("TECH/WORLD 5", (70, 150, 170))]
    total = 41
    rx = M
    for name, col in regions:
        n = int(name.split()[-1])
        wdt = int((W - 2 * M) * n / total)
        d.rectangle([rx, y, rx + wdt, y + 22], fill=col)
        d.text((rx + wdt // 2, y + 11), name, font=font(SANS_B, 10),
               fill=(255, 255, 255), anchor="mm")
        rx += wdt
    y += 26

    # 5. UTC timeline
    d.rectangle([M, y, W - M, y + 20], fill=(240, 238, 230), outline=LIGHT)
    d.text((M + 6, y + 10), "FRIDAY IN UTC:", font=font(SANS_B, 9), fill=NAVY, anchor="lm")
    tx = M + 92
    for t in TIMELINE:
        d.text((tx, y + 10), "· " + t, font=font(SANS, 9), fill=INK, anchor="lm")
        tx += d.textlength("· " + t + "  ", font=font(SANS, 9))
    y += 24

    # 6. lead row
    lead_h = 228
    lw = (W - 2 * M - 16) // 3
    for i, s in enumerate(LEADS):
        x = M + i * (lw + 8)
        d.rectangle([x, y, x + lw, y + lead_h], fill=(255, 255, 255), outline=LIGHT)
        s["scene"](d, (x + 6, y + 6, x + lw - 6, y + 96))
        d.ellipse([x + 10, y + 10, x + 28, y + 28], fill=RED)
        d.text((x + 19, y + 19), str(s["num"]), font=font(SANS_B, 11),
               fill=(255, 255, 255), anchor="mm")
        d.text((x + 8, y + 102), s["tag"] + "  ·  " + s["cert"],
               font=font(SANS_B, 9), fill=RED)
        hy = y + 114
        for ln in wrap(d, s["head"], font(SERIF_B, 17), lw - 16)[:2]:
            d.text((x + 8, hy), ln, font=font(SERIF_B, 17), fill=INK)
            hy += 20
        for ln in wrap(d, s["body"], font(SANS, 10), lw - 16)[:4]:
            d.text((x + 8, hy + 2), ln, font=font(SANS, 10), fill=(50, 50, 58))
            hy += 13
    y += lead_h + 6

    # 7. secondary grid 3x4
    cell_h = 74
    for idx, s in enumerate(SECONDARY):
        r, c = divmod(idx, 3)
        x = M + c * (lw + 8)
        cy = y + r * (cell_h + 4)
        d.rectangle([x, cy, x + lw, cy + cell_h], fill=(255, 255, 255), outline=LIGHT)
        paste_scene(img, s["scene"], (x + 5, cy + 5, x + 105, cy + cell_h - 5))
        d.rectangle([x + 5, cy + 5, x + 105, cy + cell_h - 5], outline=LIGHT)
        d.ellipse([x + 8, cy + 8, x + 24, cy + 24], fill=RED)
        d.text((x + 16, cy + 16), str(s["num"]), font=font(SANS_B, 9),
               fill=(255, 255, 255), anchor="mm")
        tx = x + 112
        d.text((tx, cy + 6), s["tag"] + " · " + s["cert"], font=font(SANS_B, 8), fill=RED)
        hy = cy + 18
        for ln in wrap(d, s["head"], font(SERIF_B, 12), lw - 120)[:2]:
            d.text((tx, hy), ln, font=font(SERIF_B, 12), fill=INK)
            hy += 14
        for ln in wrap(d, s["body"], font(SANS, 9), lw - 120)[:2]:
            d.text((tx, hy + 1), ln, font=font(SANS, 9), fill=(60, 60, 68))
            hy += 11
    y += 4 * (cell_h + 4) + 4

    # 8. map + also-on
    map_w = 470
    d.rectangle([M, y, M + map_w, y + 148], fill=(255, 255, 255), outline=LIGHT)
    d.text((M + 8, y + 6), "WHERE IT HAPPENED", font=font(SANS_B, 10), fill=NAVY)
    draw_map(d, (M + 6, y + 22, M + map_w - 6, y + 142))
    ax = M + map_w + 10
    d.rectangle([ax, y, W - M, y + 148], fill=(255, 255, 255), outline=LIGHT)
    d.text((ax + 8, y + 6), "ALSO ON FRIDAY — 26 MORE STORIES", font=font(SANS_B, 10), fill=NAVY)
    colw = (W - M - ax - 16) // 2
    half = (len(ALSO) + 1) // 2
    for i, t in enumerate(ALSO):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        d.text((ax + 8 + col * colw, y + 22 + row * 9.4), t, font=font(SANS, 8),
               fill=(45, 45, 52))
    y += 154

    # 9. date-check (one line)
    d.text((M, y), "DATE CHECK: left out as other days' news: Ibiza tanker (26 Nov) · Robinson PIN charge (26 Nov) · Blue Nile drones (25 Nov) · Brazil rains (25 Nov) · LatAm ransomware report (25 Nov)",
           font=font(SANS, 9), fill=GREY)
    y += 16

    # 10. sources + legend
    d.text((M, y), "Sources: NPR · The Daily Context · Arab News · BBC · Sumi News · Jerusalem Post · NDTV · Middle East Monitor · Radio Generation · AIdapted · Breitbart · EIN News",
           font=font(SANS, 9), fill=GREY)
    y += 13
    d.text((M, y), "REPORTED = carried by wires · CLAIM = one side's account · PENDING = still developing · FORECAST = still to happen",
           font=font(SANS, 9), fill=GREY)
    y += 16

    # 11. bottom bar
    d.rectangle([0, H - 22, W, H], fill=NAVY)
    d.text((W // 2, H - 11), "THE WORLD IN ONE DAY · FRIDAY 27 NOVEMBER 2026 · ONE PAGE",
           font=font(SANS_B, 11), fill=(255, 255, 255), anchor="mm")

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
