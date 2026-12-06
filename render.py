#!/usr/bin/env python3
"""Render the make.fun news-image-20261205 entry: a one-day newspaper front page.

Saturday 5 December 2026. Flat illustration drawn with Pillow primitives only,
system fonts only, fully deterministic (no random, no time, fixed order).
Output: entry.png, 1024x1024, PNG, <= 1 MiB.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

# ---------- palette ----------
NAVY = (20, 33, 61)
NAVY2 = (28, 46, 84)
CREAM = (247, 241, 227)
PAPER = (250, 246, 236)
RED = (192, 57, 43)
RED_DK = (160, 44, 32)
GOLD = (201, 162, 39)
GOLD_LT = (226, 190, 90)
INK = (26, 26, 26)
GREY = (110, 110, 104)
SKY = (168, 205, 225)
SEA = (64, 120, 165)
SEA_DK = (44, 92, 132)
GREEN = (46, 125, 70)
ORANGE = (224, 122, 42)
SAND = (226, 214, 178)

# ---------- fonts (system only) ----------
FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"


def F(path, size):
    return ImageFont.truetype(path, size)


SERIF_B = lambda s: F(FD + "DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F(FD + "DejaVuSerif.ttf", s)
SANS_B = lambda s: F(FD + "DejaVuSans-Bold.ttf", s)
SANS = lambda s: F(FD + "DejaVuSans.ttf", s)
SANS_I = lambda s: F(FL + "LiberationSans-Italic.ttf", s)
LSERIF_B = lambda s: F(FL + "LiberationSerif-Bold.ttf", s)


# ---------- text helpers ----------
def wrap(font, text, width):
    """Greedy wrap by measured width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            if font.getlength(cur + " " + w) <= width:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, font, text, width, fill, leading=None, max_lines=None):
    lines = wrap(font, text, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading or int(font.size * 1.28)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def fit_size(path_fn, text, width, start, minimum=9):
    """Largest font size (<= start) whose text fits width."""
    s = start
    while s > minimum and path_fn(s).getlength(text) > width:
        s -= 1
    return path_fn(s)


def badge(d, x, y, text, fill=RED):
    """Small rounded status badge; returns width used."""
    f = SANS_B(10)
    tw = f.getlength(text)
    w = int(tw) + 12
    h = 15
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    d.text((x + 6, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def num_badge(d, x, y, n, r=13, fill=RED):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(255, 255, 255), width=2)
    f = SANS_B(15)
    t = str(n)
    d.text((x - f.getlength(t) / 2, y - 8), t, font=f, fill=(255, 255, 255))


def rule(d, x, y, w, fill=INK, width=1):
    d.line([(x, y), (x + w, y)], fill=fill, width=width)


# ---------- canvas ----------
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=2)

# ================= HEADER =================
d.rectangle([2, 2, W - 3, 142], fill=NAVY)
d.rectangle([2, 142, W - 3, 145], fill=GOLD)
ribbon = "T H E   W O R L D   I N   O N E   D A Y"
rf = SANS_B(15)
d.text(((W - rf.getlength(ribbon)) / 2, 10), ribbon, font=rf, fill=GOLD_LT)
mf = SERIF_B(54)
title = "Saturday 5 December 2026"
d.text(((W - mf.getlength(title)) / 2, 30), title, font=mf, fill=(255, 255, 255))
sf = SERIF(16)
summary = "Kyiv and Kaniv hit, MI6 counts 600,000 Russian dead, a firing squad at Fort Hood."
d.text(((W - sf.getlength(summary)) / 2, 94), summary, font=sf, fill=(214, 222, 235))
d.line([(24, 118), (W - 24, 118)], fill=GOLD, width=1)
df = SANS(11)
dateline = "ONE DAY  \u00b7  30 STORIES  \u00b7  THIRTEEN MAIN  \u00b7  SEVENTEEN MORE INSIDE  \u00b7  ALL VERIFIED"
d.text(((W - df.getlength(dateline)) / 2, 124), dateline, font=df, fill=(170, 182, 200))

# ================= NUMBERS STRIP =================
NY, NH = 148, 62
d.rectangle([16, NY, W - 17, NY + NH], fill=(255, 252, 244), outline=NAVY, width=2)
nf = SANS_B(11)
d.text((28, NY + 5), "SATURDAY IN NUMBERS", font=nf, fill=RED)
numbers = [
    ("12", "killed in Ukraine strikes"),
    ("600,000+", "Russian troops killed (MI6)"),
    ("26", "killed in Fujian tunnel fire"),
    ("8", "hostages killed at Reko Diq"),
    ("1.15m", "voters in Gambia"),
    ("1:23.956", "Hadjar's pole lap, Abu Dhabi"),
]
cell_w = (W - 32) / 6
for i, (num, cap) in enumerate(numbers):
    cx = 16 + i * cell_w
    nfont = fit_size(SERIF_B, num, cell_w - 16, 26)
    d.text((cx + (cell_w - nfont.getlength(num)) / 2, NY + 20), num, font=nfont, fill=NAVY)
    cfont = SANS(10)
    for j, ln in enumerate(wrap(cfont, cap, cell_w - 14)):
        d.text((cx + (cell_w - cfont.getlength(ln)) / 2, NY + 46 + j * 12), ln, font=cfont, fill=INK)
    if i:
        d.line([(cx, NY + 22), (cx, NY + NH - 6)], fill=(200, 190, 170), width=1)

# ================= STORY SCENES =================
# Each scene function draws inside box (x, y, w, h) on the draw object.
SCENE_H = 80

def scene_kyiv(dr, x, y, w, h):
    # Night over the Dnipro: dark sky, missile trails, dam across the river.
    dr.rectangle([x, y, x + w, y + h], fill=(16, 26, 52))
    for sx, sy in [(18, 12), (60, 22), (120, 8), (200, 18), (260, 10), (300, 26)]:
        dr.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    dr.line([(x + 40, y + 66), (x + 130, y + 14)], fill=(255, 200, 90), width=3)
    dr.line([(x + 210, y + 68), (x + 270, y + 20)], fill=(255, 200, 90), width=3)
    for cx, cy, r in [(132, 16, 12), (272, 22, 10)]:
        dr.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=ORANGE)
        dr.ellipse([x + cx - r // 2, y + cy - r // 2, x + cx + r // 2, y + cy + r // 2], fill=(255, 220, 120))
    dr.rectangle([x, y + 58, x + w, y + h], fill=SEA_DK)
    dr.rectangle([x + 20, y + 48, x + w - 20, y + 58], fill=(120, 118, 105))
    for wx in range(30, w - 30, 26):
        dr.rectangle([x + wx, y + 40, x + wx + 12, y + 48], fill=(90, 88, 80))
    for wx in range(0, w, 26):
        dr.arc([x + wx, y + 62, x + wx + 22, y + 74], 0, 180, fill=(255, 255, 255), width=2)


def scene_doha(dr, x, y, w, h):
    # Doha skyline at dusk, lectern with microphone, flags.
    dr.rectangle([x, y, x + w, y + h], fill=(235, 200, 150))
    for bx, bw, bh in [(10, 40, 44), (60, 34, 58), (110, 46, 36), (170, 30, 50), (210, 44, 64), (264, 36, 40)]:
        dr.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(70, 90, 120))
        for wy in range(y + h - bh + 6, y + h - 4, 10):
            dr.rectangle([x + bx + 6, wy, x + bx + 12, wy + 5], fill=(255, 210, 110))
    dr.rectangle([x + 130, y + 46, x + 190, y + h], fill=(60, 40, 50))
    dr.rectangle([x + 122, y + 42, x + 198, y + 48], fill=(40, 28, 36))
    dr.line([(x + 160, y + 42), (x + 160, y + 26)], fill=INK, width=3)
    dr.ellipse([x + 155, y + 20, x + 165, y + 30], fill=INK)
    dr.rectangle([x + 240, y + 12, x + 268, y + 32], fill=(140, 20, 50))
    dr.rectangle([x + 240, y + 12, x + 248, y + 32], fill=(255, 255, 255))
    dr.rectangle([x + 266, y + 12, x + 268, y + 52], fill=(90, 70, 40))


def scene_reko(dr, x, y, w, h):
    # Desert copper mine: terraced pit, trucks, dust, tents.
    dr.rectangle([x, y, x + w, y + h], fill=(235, 205, 150))
    dr.polygon([(x, y + h), (x + 90, y + 30), (x + 190, y + h)], fill=(190, 150, 100))
    dr.polygon([(x + 150, y + h), (x + 250, y + 36), (x + w, y + h)], fill=(170, 130, 85))
    for ty in (34, 46, 58):
        dr.line([(x + 60, y + ty), (x + 150, y + ty)], fill=(140, 105, 65), width=2)
        dr.line([(x + 180, y + ty), (x + 260, y + ty)], fill=(125, 95, 60), width=2)
    dr.rectangle([x + 220, y + 62, x + 268, y + 74], fill=(255, 210, 60))
    dr.ellipse([x + 228, y + 72, x + 238, y + 78], fill=INK)
    dr.ellipse([x + 252, y + 72, x + 262, y + 78], fill=INK)
    dr.polygon([(x + 30, y + 70), (x + 52, y + 52), (x + 74, y + 70)], fill=(245, 240, 225))
    dr.polygon([(x + 84, y + 70), (x + 104, y + 54), (x + 124, y + 70)], fill=(235, 228, 205))
    for sx, sy, r in [(280, 16, 12), (300, 26, 9)]:
        dr.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(200, 190, 170))


def scene_tunnel(dr, x, y, w, h):
    # Tunnel mouth at night: dark arch, fire glow, bus silhouette, smoke.
    dr.rectangle([x, y, x + w, y + h], fill=(40, 44, 52))
    dr.polygon([(x + 70, y + h), (x + 110, y + 10), (x + 210, y + 10), (x + 250, y + h)], fill=(12, 12, 16))
    for cx, cy, r, col in [(140, 34, 16, ORANGE), (160, 24, 12, (255, 220, 120)), (176, 38, 9, (90, 90, 90))]:
        dr.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=col)
    dr.rectangle([x + 80, y + 56, x + 176, y + 70], fill=(200, 80, 60))
    for wx in range(88, 170, 14):
        dr.rectangle([x + wx, y + 60, x + wx + 8, y + 66], fill=(255, 220, 150))
    dr.ellipse([x + 92, y + 68, x + 104, y + 78], fill=INK)
    dr.ellipse([x + 152, y + 68, x + 164, y + 78], fill=INK)
    dr.rectangle([x, y + 74, x + w, y + h], fill=(70, 70, 70))
    dr.line([(x, y + 74), (x + w, y + 74)], fill=(255, 210, 60), width=2)


def scene_f16(dr, x, y, w, h):
    # Two jets over the sea, one trailing smoke, falling.
    dr.rectangle([x, y, x + w, y + h], fill=SKY)
    for cx, cy in [(60, 62), (150, 68), (240, 60)]:
        dr.ellipse([x + cx - 26, y + cy - 8, x + cx + 26, y + cy + 8], fill=(255, 255, 255))
    dr.rectangle([x, y + 62, x + w, y + h], fill=SEA)
    for wx in range(0, w, 26):
        dr.arc([x + wx, y + 64, x + wx + 22, y + 76], 0, 180, fill=(255, 255, 255), width=2)
    jx, jy = 60, 22
    dr.polygon([(x + jx, y + jy), (x + jx + 30, y + jy + 7), (x + jx, y + jy + 14)], fill=NAVY2)
    dr.polygon([(x + jx + 8, y + jy + 7), (x + jx + 16, y + jy - 6), (x + jx + 20, y + jy + 7)], fill=NAVY2)
    jx2, jy2 = 140, 34
    dr.polygon([(x + jx2, y + jy2), (x + jx2 + 26, y + jy2 + 7), (x + jx2, y + jy2 + 14)], fill=(90, 90, 95))
    dr.line([(x + jx2, y + jy2 + 7), (x + jx2 - 40, y + jy2 + 22)], fill=(120, 120, 120), width=3)
    dr.ellipse([x + jx2 - 46, y + jy2 + 20, x + jx2 - 34, y + jy2 + 32], fill=(150, 150, 150))
    dr.polygon([(x + 176, y + 8), (x + 184, y + 8), (x + 180, y + 20)], fill=RED)


def scene_forthood(dr, x, y, w, h):
    # US flag at half-mast, base gate, stacked rifles memorial.
    dr.rectangle([x, y, x + w, y + h], fill=(200, 222, 240))
    dr.rectangle([x, y + 56, x + w, y + h], fill=(110, 110, 105))
    dr.rectangle([x + 12, y + 8, x + 14, y + 56], fill=(90, 70, 40))
    for stripe in range(6):
        col = RED if stripe % 2 == 0 else (255, 255, 255)
        dr.rectangle([x + 14, y + 10 + stripe * 4, x + 62, y + 14 + stripe * 4], fill=col)
    dr.rectangle([x + 14, y + 10, x + 34, y + 22], fill=NAVY2)
    for sx, sy in [(19, 13), (26, 13), (22, 17), (29, 17)]:
        dr.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    dr.rectangle([x + 76, y + 30, x + 168, y + 56], fill=(150, 148, 138))
    dr.rectangle([x + 76, y + 24, x + 168, y + 30], fill=(90, 88, 80))
    dr.text((x + 84, y + 37), "FORT HOOD", font=SANS_B(10), fill=(255, 255, 255))
    for rx in (174, 180):
        dr.line([(x + rx, y + 22), (x + rx + 5, y + 56)], fill=(60, 60, 60), width=3)
    dr.ellipse([x + 175, y + 16, x + 184, y + 24], fill=(60, 60, 60))


def scene_tianwen(dr, x, y, w, h):
    # Deep space: stars, grey asteroid, probe with sampling arm.
    dr.rectangle([x, y, x + w, y + h], fill=(8, 10, 24))
    for sx, sy in [(18, 12), (60, 22), (120, 8), (200, 18), (260, 10), (300, 26), (90, 40), (230, 46)]:
        dr.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    dr.ellipse([x + 180, y + 30, x + 300, y + h - 6], fill=(140, 138, 130))
    for cx, cy, r in [(220, 52, 8), (252, 66, 6), (282, 48, 5), (236, 70, 4)]:
        dr.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(110, 108, 100))
    dr.rectangle([x + 40, y + 26, x + 100, y + 44], fill=(200, 200, 190), outline=GOLD, width=2)
    dr.rectangle([x + 100, y + 32, x + 140, y + 38], fill=(180, 180, 170))
    dr.line([(x + 140, y + 35), (x + 172, y + 50)], fill=(220, 220, 210), width=3)
    dr.polygon([(x + 172, y + 46), (x + 182, y + 50), (x + 172, y + 56)], fill=GOLD)
    dr.rectangle([x + 20, y + 30, x + 40, y + 40], fill=(30, 90, 160))
    dr.text((x + 12, y + 62), "2016 HO3", font=SANS_B(11), fill=(255, 255, 255))

def scene_gambia(dr, x, y, w, h):
    # Marble vote: coloured drums, a glass marble, ballot box.
    dr.rectangle([x, y, x + w, y + h], fill=(240, 238, 225))
    for dx, col in [(30, (200, 40, 40)), (100, (40, 90, 160)), (170, (40, 130, 70)), (240, (230, 190, 40))]:
        dr.rectangle([x + dx, y + 34, x + dx + 52, y + h - 8], fill=col, outline=INK, width=2)
        dr.ellipse([x + dx + 20, y + 28, x + dx + 32, y + 40], fill=(255, 255, 255), outline=INK)
        dr.ellipse([x + dx + 22, y + 30, x + dx + 30, y + 38], fill=(170, 205, 235))
    dr.ellipse([x + 140, y + 8, x + 156, y + 24], fill=(170, 205, 235), outline=INK)
    dr.line([(x + 148, y + 24), (x + 126, y + 34)], fill=INK, width=2)


def scene_gaza(dr, x, y, w, h):
    # Rain over flooded tents: grey sky, rain lines, water, tents half under.
    dr.rectangle([x, y, x + w, y + h], fill=(90, 105, 125))
    for cx, cy, r in [(70, 16, 22), (150, 10, 26), (230, 16, 22)]:
        dr.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(60, 70, 85))
    for rx in range(10, w, 24):
        dr.line([(x + rx, y + 40), (x + rx - 6, y + 52)], fill=(200, 215, 235), width=2)
    dr.rectangle([x, y + 54, x + w, y + h], fill=(70, 110, 140))
    for tx in (30, 120, 210):
        dr.polygon([(x + tx, y + 56), (x + tx + 24, y + 38), (x + tx + 48, y + 56)], fill=(245, 240, 225))
        dr.rectangle([x + tx, y + 56, x + tx + 48, y + 62], fill=(220, 215, 200))
    for wx in range(0, w, 30):
        dr.arc([x + wx, y + 66, x + wx + 24, y + 76], 0, 180, fill=(255, 255, 255), width=2)


def scene_riyadh(dr, x, y, w, h):
    # Night intercept over Riyadh: towers, missile trail, burst, shield arc.
    dr.rectangle([x, y, x + w, y + h], fill=(16, 26, 52))
    for sx, sy in [(18, 12), (60, 22), (120, 8), (200, 18), (260, 10), (300, 26)]:
        dr.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    for bx, bw, bh in [(20, 36, 30), (70, 30, 42), (230, 40, 34), (280, 28, 26)]:
        dr.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(38, 52, 86))
        for wy in range(y + h - bh + 5, y + h - 4, 9):
            dr.rectangle([x + bx + 6, wy, x + bx + 12, wy + 5], fill=(255, 210, 110))
    dr.rectangle([x + 130, y + 22, x + 150, y + h], fill=(70, 90, 120))
    dr.polygon([(x + 130, y + 22), (x + 140, y + 8), (x + 150, y + 22)], fill=(70, 90, 120))
    dr.line([(x + 60, y + 66), (x + 160, y + 26)], fill=(255, 200, 90), width=3)
    dr.line([(x + 250, y + 60), (x + 170, y + 28)], fill=(255, 200, 90), width=3)
    for cx, cy, r in [(166, 26, 13), (166, 26, 6)]:
        col = ORANGE if r > 8 else (255, 220, 120)
        dr.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=col)


def scene_beirut(dr, x, y, w, h):
    # Blocked road: barricade, yellow flags, crowd, city behind.
    dr.rectangle([x, y, x + w, y + h], fill=(205, 220, 235))
    for bx, bw, bh in [(20, 40, 30), (90, 46, 36), (180, 40, 28), (250, 44, 32)]:
        dr.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(120, 120, 115))
        for wy in range(y + h - bh + 4, y + h - 3, 8):
            dr.rectangle([x + bx + 5, wy, x + bx + 10, wy + 4], fill=(255, 210, 110))
    dr.rectangle([x + 130, y + 28, x + 138, y + h - 36], fill=(90, 70, 40))
    dr.rectangle([x + 138, y + 28, x + 176, y + 44], fill=(255, 210, 60))
    dr.text((x + 144, y + 30), "H", font=SANS_B(12), fill=INK)
    dr.rectangle([x + 200, y + 34, x + 204, y + h - 36], fill=(90, 70, 40))
    dr.rectangle([x + 204, y + 34, x + 232, y + 46], fill=(255, 210, 60))
    for px, py in [(30, 60), (48, 58), (270, 60), (288, 58)]:
        dr.ellipse([x + px, y + py, x + px + 7, y + py + 7], fill=(180, 120, 80))
        dr.rectangle([x + px, y + py + 7, x + px + 7, y + h - 8], fill=NAVY)
    dr.rectangle([x, y + h - 8, x + w, y + h], fill=(70, 70, 70))
    dr.line([(x, y + h - 8), (x + w, y + h - 8)], fill=(255, 255, 255), width=2)


def scene_f1(dr, x, y, w, h):
    # Yas Marina at dusk: track, blue F1 car, chequered flag, floodlights.
    dr.rectangle([x, y, x + w, y + h], fill=(235, 180, 120))
    dr.rectangle([x, y + 50, x + w, y + h], fill=(60, 60, 66))
    dr.line([(x, y + 56), (x + w, y + 56)], fill=(255, 255, 255), width=2)
    for lx in (30, 90, 150):
        dr.line([(x + lx, y + 10), (x + lx, y + 50)], fill=(80, 80, 80), width=3)
        dr.ellipse([x + lx - 8, y + 6, x + lx + 8, y + 18], fill=(255, 240, 180))
    dr.rectangle([x + 50, y + 58, x + 130, y + 70], fill=(20, 40, 120))
    dr.rectangle([x + 80, y + 50, x + 110, y + 58], fill=(30, 60, 160))
    dr.rectangle([x + 125, y + 60, x + 145, y + 66], fill=(255, 210, 60))
    dr.ellipse([x + 60, y + 68, x + 72, y + 78], fill=INK)
    dr.ellipse([x + 112, y + 68, x + 124, y + 78], fill=INK)
    for cx in range(0, 24, 8):
        for cy in range(0, 16, 8):
            col = (255, 255, 255) if (cx + cy) // 8 % 2 == 0 else INK
            dr.rectangle([x + 158 + cx, y + 12 + cy, x + 166 + cx, y + 20 + cy], fill=col)
    dr.rectangle([x + 156, y + 12, x + 158, y + 40], fill=(90, 70, 40))


def scene_chelsea(dr, x, y, w, h):
    # Football pitch: green, goal, ball in net, red card held up.
    dr.rectangle([x, y, x + w, y + h], fill=(70, 160, 90))
    for sx in range(0, w, 52):
        dr.rectangle([x + sx, y, x + sx + 26, y + h], fill=(78, 170, 98))
    dr.ellipse([x + 40, y + 14, x + 260, y + 66], outline=(255, 255, 255), width=2)
    dr.rectangle([x + 120, y + 14, x + 180, y + 52], fill=(255, 255, 255), outline=INK, width=2)
    for lx in range(126, 180, 12):
        dr.line([(x + lx, y + 14), (x + lx, y + 52)], fill=(200, 200, 200), width=1)
    for ly in range(20, 52, 10):
        dr.line([(x + 120, y + ly), (x + 180, y + ly)], fill=(200, 200, 200), width=1)
    dr.ellipse([x + 142, y + 30, x + 156, y + 44], fill=INK, outline=(255, 255, 255), width=2)
    dr.rectangle([x + 20, y + 12, x + 36, y + 32], fill=RED, outline=INK, width=2)
    dr.rectangle([x + 48, y + 52, x + 104, y + 68], fill=(20, 40, 120))
    dr.text((x + 54, y + 54), "3-0", font=SANS_B(12), fill=(255, 255, 255))


SCENES = {
    1: scene_kyiv, 2: scene_doha, 3: scene_reko, 4: scene_tunnel,
    5: scene_f16, 6: scene_forthood, 7: scene_tianwen, 8: scene_gambia,
    9: scene_gaza, 10: scene_riyadh, 11: scene_beirut, 12: scene_f1,
    13: scene_chelsea,
}


def draw_scene(n, x, y, w, h):
    """Render scene n into a temp image at SCENE_H and paste scaled to (w, h)."""
    tmp = Image.new("RGB", (w, SCENE_H))
    tdr = ImageDraw.Draw(tmp)
    SCENES[n](tdr, 0, 0, w, SCENE_H)
    if h != SCENE_H:
        tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))

# ================= STORY DATA =================
# (label, headline, body, why, source, badge)
STORIES = {
    1: ("UKRAINE \u00b7 WAR", "Russia hits Kyiv and targets Kaniv dam",
        "Russian missiles hit Kyiv and the Kaniv dam on Saturday, killing at "
        "least 12 across Ukraine; 25 cruise missiles and 123 drones were "
        "launched.",
        "The dam is the town's only road over the Dnipro.",
        "Reuters", "CONFIRMED"),
    2: ("UK \u00b7 INTELLIGENCE", "MI6: 600,000 Russian troops killed",
        "MI6 chief Blaise Metreweli told the Doha Forum more than 600,000 Russian "
        "troops have been killed in Ukraine since 2022, with 1.6m casualties in all.",
        "The highest Russian death toll yet given by a Western official.",
        "AP", "REPORTED"),
    3: ("PAKISTAN \u00b7 SIEGE", "Reko Diq siege ends, 8 hostages dead",
        "Pakistani special forces ended the siege of the Reko Diq mine camp on "
        "Saturday night. Gunmen killed 8 hostages before all 7 attackers died.",
        "A top copper-gold deposit; 1,000+ workers evacuated.",
        "BBC / AP", "CONFIRMED"),
    4: ("CHINA \u00b7 DISASTER", "Tunnel fire kills 26 in Fujian",
        "A truck caught fire in the Jikeng tunnel late Friday; 26 died, "
        "most on a bus.",
        "Deadliest road tunnel fire in years.",
        "CCTV / AP", "REPORTED"),
    5: ("IRAN \u00b7 MILITARY", "Iran blames friendly fire for US F-16 loss",
        "Iran says a US F-16 that crashed near Hormuz was shot down by "
        "another US F-16.",
        "Tehran claimed it, then retracted it.",
        "Reuters", "REPORTED"),
    6: ("USA \u00b7 JUSTICE", "Fort Hood shooter executed by firing squad",
        "The Army executed Nidal Hasan, 56, by firing squad at Fort Hood. "
        "He killed 13 in 2009.",
        "First US military execution in 65 yrs.",
        "US Army / AP", "CONFIRMED"),
    7: ("CHINA \u00b7 SPACE", "Tianwen-2 grabs asteroid samples",
        "China's Tianwen-2 collected its first samples from asteroid "
        "Kamo'oalewa on Saturday.",
        "Samples return to Earth in late 2027.",
        "CNSA / SpaceNews", "CONFIRMED"),
    8: ("GAMBIA \u00b7 ELECTION", "Gambia votes, Barrow seeks third term",
        "1,146,474 Gambians voted on Saturday, dropping marbles into drums "
        "for president.",
        "Results due Sunday; no term limit.",
        "Reuters", "REPORTED"),
    9: ("GAZA \u00b7 CRISIS", "Floods swamp Gaza camps, disease spreads",
        "Rain flooded 12 Gaza camps, soaking 22,000 tents; meningitis cases "
        "passed 570.",
        "Disease risk as rain hits tents.",
        "Al Jazeera", "REPORTED"),
    10: ("SAUDI ARABIA \u00b7 WAR", "Saudi downs Houthi missile aimed at Riyadh",
        "The Saudi-led coalition intercepted a Houthi missile headed for "
        "Riyadh on Saturday.",
        "Houthi attacks on Saudi cities grow.",
        "Reuters", "REPORTED"),
    11: ("LEBANON \u00b7 POLITICS", "Hezbollah vows endless protest",
        "Hezbollah's Naim Qassem vowed protests would go on 'without a time "
        "limit' in Beirut.",
        "Explosives case went to the top court.",
        "CNA", "REPORTED"),
    12: ("SPORT \u00b7 F1", "Hadjar takes first F1 pole in Abu Dhabi",
        "Red Bull's Isack Hadjar took his first F1 pole at Abu Dhabi, "
        "1:23.956, beating Antonelli.",
        "First Red Bull pole not by Verstappen.",
        "Formula 1", "CONFIRMED"),
    13: ("SPORT \u00b7 FOOTBALL", "Chelsea thrash Liverpool 3-0",
        "Chelsea beat 10-man Liverpool 3-0: Caicedo, Emegha, Estevao scored; "
        "Barcola off.",
        "Alonso's biggest win over his old club.",
        "Liverpool FC", "CONFIRMED"),
}

# ================= BIG STORIES 1-3 =================
BIG_Y = 218
BIG_H = 244
BIG_W = 318
GAP = 10
for idx, n in enumerate((1, 2, 3)):
    x = 16 + idx * (BIG_W + GAP)
    label, headline, body, why, source, bdg = STORIES[n]
    # scene
    draw_scene(n, x, BIG_Y, BIG_W, 80)
    d.rectangle([x, BIG_Y, x + BIG_W - 1, BIG_Y + 79], outline=INK, width=1)
    num_badge(d, x + 16, BIG_Y + 16, n)
    y = BIG_Y + 88
    d.text((x, y), label, font=SANS_B(11), fill=RED)
    y += 14
    y = draw_wrapped(d, x, y, LSERIF_B(19), headline, BIG_W, INK, leading=21, max_lines=2)
    y += 3
    y = draw_wrapped(d, x, y, SANS(12), body, BIG_W, (50, 50, 48), leading=13, max_lines=4)
    y += 3
    d.text((x, y), "WHY IT MATTERS", font=SANS_B(10), fill=(140, 110, 20))
    y += 13
    y = draw_wrapped(d, x, y, SANS_I(11), why, BIG_W, (70, 70, 66), leading=12, max_lines=2)
    # source + badge pinned at bottom of block
    sy = BIG_Y + BIG_H - 15
    d.text((x, sy), "Source: " + source, font=SANS(10), fill=GREY)
    badge(d, x + BIG_W - 86, sy - 2, bdg)
    if idx < 2:
        d.line([(x + BIG_W + 5, BIG_Y), (x + BIG_W + 5, BIG_Y + BIG_H)], fill=(200, 190, 170), width=1)

# ================= GRID STORIES 4-13 =================
GRID_Y = 470
GRID_W = 186
GRID_H = 142
GRID_GAP = 9
for row in range(2):
    for col in range(5):
        n = 4 + row * 5 + col
        x = 16 + col * (GRID_W + GRID_GAP)
        y0 = GRID_Y + row * (GRID_H + 8)
        label, headline, body, why, source, bdg = STORIES[n]
        draw_scene(n, x, y0, GRID_W, 38)
        d.rectangle([x, y0, x + GRID_W - 1, y0 + 37], outline=INK, width=1)
        num_badge(d, x + 13, y0 + 14, n, r=11)
        y = y0 + 43
        d.text((x, y), label, font=SANS_B(9), fill=RED)
        y += 11
        y = draw_wrapped(d, x, y, LSERIF_B(13), headline, GRID_W, INK, leading=13, max_lines=2)
        y += 1
        y = draw_wrapped(d, x, y, SANS(11), body, GRID_W, (50, 50, 48), leading=11, max_lines=3)
        y += 2
        why_txt = "WHY: " + why
        wf = fit_size(SANS_I, why_txt, GRID_W, 10, 8)
        while wf.getlength(why_txt) > GRID_W and len(why_txt) > 4:
            why_txt = why_txt[:-4] + "\u2026"
        d.text((x, y), why_txt, font=wf, fill=(70, 70, 66))
        sy = y0 + GRID_H - 11
        d.text((x, sy), "Source: " + source, font=SANS(9), fill=GREY)
        badge(d, x + GRID_W - 62, sy - 2, bdg)

# ================= MAP + LEGEND =================
MAP_Y = 770
MAP_H = 96
d.rectangle([16, MAP_Y, W - 17, MAP_Y + MAP_H], fill=(255, 252, 244), outline=NAVY, width=2)
d.text((28, MAP_Y + 5), "WHERE IT HAPPENED", font=SANS_B(12), fill=NAVY)
d.text((648, MAP_Y + 5), "PINS 1\u201313 \u2014 THE MAIN STORIES", font=SANS_B(11), fill=NAVY)

# --- world map: simplified coastlines (equirectangular, lon -170..190, lat -56..82) ---
MX, MY, MW, MH = 28, MAP_Y + 20, 600, 70


def proj(lon, lat):
    px = MX + (lon + 170) / 360.0 * MW
    py = MY + (82 - lat) / 138.0 * MH
    return (px, py)


d.rectangle([MX, MY, MX + MW, MY + MH], fill=(196, 222, 238))
CONTINENTS = [
    # North America
    [(-168, 66), (-156, 58), (-145, 60), (-132, 56), (-125, 48), (-122, 37),
     (-114, 30), (-106, 22), (-97, 17), (-90, 14), (-83, 9), (-79, 8),
     (-85, 12), (-90, 17), (-95, 19), (-97, 25), (-92, 29), (-85, 30),
     (-81, 26), (-80, 32), (-75, 37), (-71, 41), (-67, 44), (-60, 46),
     (-53, 48), (-56, 52), (-62, 56), (-68, 60), (-78, 62), (-88, 65),
     (-100, 68), (-112, 69), (-126, 70), (-140, 70), (-154, 71), (-166, 68)],
    # South America
    [(-79, 9), (-75, 10), (-70, 11), (-62, 9), (-54, 6), (-50, 0),
     (-42, -4), (-36, -8), (-39, -16), (-42, -23), (-49, -28), (-56, -36),
     (-62, -41), (-67, -49), (-70, -53), (-74, -50), (-73, -40), (-72, -30),
     (-70, -20), (-76, -14), (-80, -5), (-80, 2), (-79, 6)],
    # Africa
    [(-17, 16), (-15, 23), (-9, 30), (-2, 35), (7, 37), (13, 33),
     (22, 32), (30, 31), (35, 27), (39, 17), (44, 11), (51, 11),
     (48, 1), (41, -4), (39, -13), (35, -22), (29, -31), (20, -35),
     (16, -30), (13, -21), (12, -12), (9, -2), (4, 5), (-5, 5),
     (-11, 8), (-15, 11)],
    # Eurasia
    [(-10, 37), (-9, 43), (-2, 47), (1, 50), (6, 54), (9, 58),
     (13, 56), (19, 55), (23, 58), (18, 62), (11, 64), (17, 69),
     (26, 71), (35, 68), (45, 68), (56, 69), (66, 70), (75, 73),
     (86, 74), (97, 74), (108, 74), (120, 73), (132, 72), (144, 72),
     (156, 70), (167, 67), (178, 65), (170, 61), (160, 56), (155, 50),
     (142, 47), (138, 39), (131, 33), (126, 37), (122, 39), (120, 31),
     (114, 22), (108, 17), (104, 8), (99, 9), (94, 16), (90, 22),
     (86, 20), (81, 14), (77, 8), (74, 15), (70, 22), (64, 25),
     (58, 25), (55, 17), (50, 14), (44, 13), (40, 18), (37, 24),
     (35, 30), (34, 36), (29, 36), (24, 39), (20, 41), (14, 44),
     (8, 44), (3, 43), (-1, 39), (-6, 36), (-9, 37)],
    # Australia
    [(114, -22), (120, -19), (125, -14), (132, -12), (140, -11), (146, -16),
     (150, -22), (153, -27), (152, -33), (148, -38), (141, -38), (134, -33),
     (129, -32), (124, -33), (118, -35), (113, -25), (113, -22)],
]
ISLANDS = [
    # Greenland
    [(-55, 61), (-51, 66), (-56, 72), (-52, 78), (-42, 81), (-31, 82),
     (-22, 77), (-24, 70), (-32, 66), (-44, 62)],
    # Madagascar
    [(44, -16), (48, -15), (50, -18), (48, -23), (44, -25), (43, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 54), (1, 51)],
    # Iceland
    [(-22, 64), (-17, 63), (-14, 65), (-18, 66), (-21, 66)],
    # Japan
    [(130, 31), (134, 34), (138, 36), (141, 40), (144, 43), (142, 41),
     (139, 37), (134, 34), (131, 32)],
    # Sumatra, Borneo, New Guinea, Java
    [(95, 5), (100, 2), (104, -2), (106, -6), (102, -4), (97, 0)],
    [(109, 1), (114, 4), (118, 1), (116, -3), (111, -3), (109, 0)],
    [(131, -1), (137, -2), (142, -5), (147, -8), (143, -8), (136, -4), (132, -2)],
    [(105, -6), (110, -7), (114, -8), (110, -6)],
    # New Zealand
    [(167, -45), (171, -42), (175, -39), (177, -38), (174, -41), (169, -45)],
]
for poly in CONTINENTS + ISLANDS:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=SAND, outline=(150, 140, 115))

# Pin offsets chosen so no two badges overlap (Doha/Riyadh/Abu Dhabi/Hormuz cluster).
PINS = [
    (1, 30.5, 50.4, -20, -14), (2, 51.5, 25.3, -30, -20), (3, 62.0, 28.9, 0, 18),
    (4, 119.5, 27.3, 16, 10), (5, 56.5, 26.5, 12, -22), (6, -97.8, 31.1, 0, -13),
    (7, 116.4, 39.9, -24, -12), (8, -16.6, 13.5, 14, 6), (9, 34.5, 31.5, -26, 8),
    (10, 46.7, 24.7, 0, 16), (11, 35.5, 33.9, 24, -8), (12, 54.4, 24.5, 30, -6),
    (13, -0.19, 51.5, -26, -10),
]
for n, lon, lat, dx, dy in PINS:
    px, py = proj(lon, lat)
    num_badge(d, px + dx, py + dy, n, r=9)

# pin legend, two columns
LEGEND = [
    "1 Kyiv, Ukraine", "2 Doha, Qatar", "3 Reko Diq, Pakistan", "4 Fujian, China",
    "5 Strait of Hormuz", "6 Fort Hood, Texas", "7 Beijing, China",
    "8 Banjul, Gambia", "9 Gaza", "10 Riyadh, S. Arabia", "11 Beirut, Lebanon",
    "12 Abu Dhabi, UAE", "13 London, England",
]
lf = SANS(10)
for i, item in enumerate(LEGEND):
    lx = 648 + (i // 7) * 180
    ly = MAP_Y + 22 + (i % 7) * 10
    d.text((lx, ly), item, font=lf, fill=INK)

# ================= ALSO ON SATURDAY \u2014 17 MORE =================
ALSO_Y = 874
d.text((16, ALSO_Y), "ALSO ON SATURDAY \u2014 17 MORE", font=SANS_B(12), fill=RED)
ALSO = [
    "Kopylov beats Adesanya on points at UFC Riyadh",
    "Sixers win WBBL final off the last ball (ESPNcricinfo)",
    "Iran: no exceptions on Hormuz reopening terms (CBS)",
    "Houthis threaten Riyadh's Faisaliah Tower (MEE)",
    "Plateau attacks toll rises to 62 in Nigeria (BusinessDay)",
    "Ireland women qualify for 2027 World Cup (Sky Sports)",
    "Short and Forrester win swim golds in Beijing (Guardian)",
    "Canada win first women's wheelchair rugby worlds (CBC)",
    "Haaser wins Beaver Creek super-G opener (CBC)",
    "Trump reaches UK Championship final again (BBC)",
    "Three die in Channel crossings in two days (Guardian)",
    "Shiveluch volcano erupts, ash 10 km high (Guardian)",
    "US exchanges to start round-the-clock trading (Guardian)",
    "New York bans fastest e-bikes after 19 deaths (Guardian)",
    "Bird flu infects 5 US dairy workers (Al Jazeera)",
    "Russian helicopter flies near Senkaku isles (Japan Times)",
    "France returns 'human zoo' remains after 134 years (Guardian)",
]
af = SANS(10)
COLS = [ALSO[0:8], ALSO[8:13], ALSO[13:17]]
for ci, col in enumerate(COLS):
    cx = 16 + ci * 332
    cy = ALSO_Y + 18
    for item in col:
        cy = draw_wrapped(d, cx, cy, af, "\u2022  " + item, 304, INK, leading=11)
        cy += 0

# ================= FOOTER =================
FY = 997
d.rectangle([16, FY, W - 17, FY + 20], fill=RED)
ff = fit_size(SANS_B, "NOT 5 DECEMBER, LEFT OUT: US jobs fell 6,000 in Nov \u00b7 4 Dec \u00b7 "
                      "Nvidia filing delay sank stocks \u00b7 4 Dec \u00b7 Cognition raises $3bn at $78bn \u00b7 3 Dec \u00b7 "
                      "Strongest El Ni\u00f1o on record \u00b7 3 Dec", W - 48, 11, 9)
leftout = ("NOT 5 DECEMBER, LEFT OUT: US jobs fell 6,000 in Nov \u00b7 4 Dec \u00b7 "
           "Nvidia filing delay sank stocks \u00b7 4 Dec \u00b7 Cognition raises $3bn at $78bn \u00b7 3 Dec \u00b7 "
           "Strongest El Ni\u00f1o on record \u00b7 3 Dec")
d.text(((W - ff.getlength(leftout)) / 2, FY + 1), leftout, font=ff, fill=(255, 255, 255))
fn = SANS(9)
foot = ("Every story above happened or was first reported on Saturday 5 December 2026. "
        "Scenes are illustrations, not photographs. Iran's F-16 claim is Tehran's account. "
        "Sources named on each story.")
ffn = fit_size(SANS, foot, W - 32, 9, 8)
d.text(((W - ffn.getlength(foot)) / 2, FY + 11), foot, font=ffn, fill=(235, 225, 215))

img.save(OUT, format="PNG", optimize=False)
print("saved", OUT, img.size)
