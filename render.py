#!/usr/bin/env python3
"""Saturday 5 December 2026 — The World in One Day.

Draws the whole front page with Pillow flat shapes and system fonts.
No randomness, no clock, one fixed drawing order, so every run writes
the same bytes to entry.png (1024 x 1024).
"""

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
OUT = "entry.png"
GRID_TOP = 470  # y of the first grid row (stories 4-13)

# --- palette ---------------------------------------------------------------
NAVY = (20, 33, 61)
NAVY2 = (28, 46, 84)
PAPER = (250, 246, 236)
CREAM = (255, 252, 244)
RED = (192, 57, 43)
RED_DARK = (160, 44, 32)
GOLD = (201, 162, 39)
GOLD_LIGHT = (226, 190, 90)
INK = (26, 26, 26)
GREY = (110, 110, 104)
SKY = (168, 205, 225)
SEA = (64, 120, 165)
SEA_DEEP = (44, 92, 132)
GREEN = (46, 125, 70)
ORANGE = (224, 122, 42)
SAND = (226, 214, 178)
WHITE = (255, 255, 255)
NIGHT = (16, 26, 52)
DUSK = (235, 205, 150)
STONE = (150, 148, 138)
SMOKE = (120, 120, 120)
PALE = (214, 222, 235)
FAINT = (170, 182, 200)
DIVIDER = (200, 190, 170)

DEJAVU = "/usr/share/fonts/truetype/dejavu/"
LIBER = "/usr/share/fonts/truetype/liberation/"

_cache = {}


def typeface(kind, size):
    """Load (and cache) a system typeface at a size."""
    key = (kind, size)
    if key not in _cache:
        paths = {
            "serif": DEJAVU + "DejaVuSerif.ttf",
            "serif_b": DEJAVU + "DejaVuSerif-Bold.ttf",
            "sans": DEJAVU + "DejaVuSans.ttf",
            "sans_b": DEJAVU + "DejaVuSans-Bold.ttf",
            "italic": LIBER + "LiberationSans-Italic.ttf",
            "serif_b_lib": LIBER + "LiberationSerif-Bold.ttf",
        }
        _cache[key] = ImageFont.truetype(paths[kind], size)
    return _cache[key]


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap_words(draw, text, font, max_w):
    """Greedy word wrap: pack words into lines that fit max_w pixels."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if text_w(draw, trial, font) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def shrink_to_fit(draw, text, kind, start, max_w, floor=8):
    """Largest font size (from start down) whose text fits max_w."""
    size = start
    while size > floor and text_w(draw, text, typeface(kind, size)) > max_w:
        size -= 1
    return size


def paint_wrapped(draw, lines, x, y, font, fill, gap, limit=None):
    """Draw lines with a fixed gap; return the y below the last line."""
    shown = lines if limit is None else lines[:limit]
    for line in shown:
        draw.text((x, y), line, font=font, fill=fill)
        y += gap
    return y


def paint_disc(draw, cx, cy, radius, number, font_size=15):
    """Red disc with a white ring and a white number."""
    draw.ellipse([cx - radius - 2, cy - radius - 2,
                  cx + radius + 2, cy + radius + 2], fill=WHITE)
    draw.ellipse([cx - radius, cy - radius,
                  cx + radius, cy + radius], fill=RED)
    font = typeface("sans_b", font_size)
    w = text_w(draw, str(number), font)
    h = font.getbbox(str(number))[3]
    draw.text((cx - w / 2, cy - h / 2 - 1), str(number),
              font=font, fill=WHITE)


def paint_state_tag(draw, x, y, state, right_edge):
    """Small CONFIRMED (green) / REPORTED (gold) tag, clamped to right_edge."""
    font = typeface("sans_b", 10)
    tag_w = int(text_w(draw, state, font)) + 12
    if x + tag_w > right_edge:
        x = right_edge - tag_w
    colour = GREEN if state == "CONFIRMED" else GOLD
    draw.rounded_rectangle([x, y, x + tag_w, y + 15], radius=3, fill=colour)
    draw.text((x + 6, y + 2), state, font=font, fill=WHITE)
    return x, tag_w


def paint_headline_block(draw, story, x, y, width, head_size, head_gap,
                         body_size, body_gap, why_size, why_gap,
                         why_prefix, max_head_lines=2, max_body_lines=3):
    """Headline + body + why line; returns the y below the why line."""
    hsize = shrink_to_fit(draw, story["headline"], "serif_b", head_size, width)
    hfont = typeface("serif_b", hsize)
    hlines = wrap_words(draw, story["headline"], hfont, width)[:max_head_lines]
    y = paint_wrapped(draw, hlines, x, y, hfont, INK, head_gap)
    bfont = typeface("serif", body_size)
    blines = wrap_words(draw, story["body"], bfont, width)[:max_body_lines]
    y = paint_wrapped(draw, blines, x, y + 2, bfont, INK, body_gap)
    why = why_prefix + story["why"]
    wsize = why_size
    while (wsize > 8 and text_w(draw, why, typeface("italic", wsize)) > width):
        wsize -= 1
    y = paint_wrapped(draw, [why], x, y + why_gap, typeface("italic", wsize),
                      GREY, why_size + 3)
    return y


# --- the day's stories -----------------------------------------------------
# Each entry: kicker, headline, two-sentence body, why it matters, source,
# and whether the newsroom has it CONFIRMED or only REPORTED.
STORIES = [
    dict(kicker="UKRAINE · WAR",
         headline="Russia hits Kyiv and targets Kaniv dam",
         body="Russia struck Kyiv and the Kaniv dam area on 5 December, killing 12 people across Ukraine as the war's toll kept mounting.",
         why="Strikes continue into winter.", source="Reuters",
         state="CONFIRMED"),
    dict(kicker="RUSSIA · WAR",
         headline="MI6 chief: 600,000 Russian troops killed",
         body="MI6 chief Blaise Metreweli said more than 600,000 Russian troops have been killed in Ukraine, with total casualties near 1.6 million.",
         why="Britain's spy chief gives the count.", source="AP",
         state="REPORTED"),
    dict(kicker="PAKISTAN · SIEGE",
         headline="Reko Diq siege ends, 8 hostages dead",
         body="The four-day siege at the Reko Diq copper mine in Balochistan ended with eight hostages dead and seven attackers killed.",
         why="One Australian among the dead.", source="BBC / AP",
         state="CONFIRMED"),
    dict(kicker="CHINA · DISASTER",
         headline="Fujian tunnel fire kills 26",
         body="A fire in the Jikeng tunnel in Fujian killed 26 people, 22 at the scene and four more in hospital.",
         why="Fire broke out late on Friday.", source="CCTV / AP",
         state="REPORTED"),
    dict(kicker="IRAN · GULF",
         headline="Iran claims US jet downed by friendly fire",
         body="Iran's military claimed a US F-16 was shot down by another American jet near the Strait of Hormuz; the pilot was rescued safe.",
         why="Tehran's account, not confirmed.", source="Reuters",
         state="REPORTED"),
    dict(kicker="USA · JUSTICE",
         headline="Fort Hood firing squad executes Nidal Hasan",
         body="The US Army executed Nidal Hasan by firing squad at Fort Hood, the first US military execution in 65 years.",
         why="Sentenced for the 2009 attack.", source="US Army / AP",
         state="CONFIRMED"),
    dict(kicker="SPACE · CHINA",
         headline="Tianwen-2 brings home asteroid samples",
         body="China's Tianwen-2 returned the first samples from asteroid Kamo'oalewa, landing its capsule at 11:59 Beijing time.",
         why="A first for the mission.", source="CNSA / SpaceNews",
         state="CONFIRMED"),
    dict(kicker="GAMBIA · VOTE",
         headline="Gambia votes as Barrow seeks third term",
         body="Gambians voted in a presidential election with 1,146,474 registered voters as Adama Barrow sought a third term.",
         why="Seven candidates on the ballot.", source="Reuters",
         state="REPORTED"),
    dict(kicker="GAZA · CRISIS",
         headline="Floods and meningitis hit Gaza",
         body="Floods swamped tents across Gaza while meningitis cases rose, adding to a winter of misery for displaced families.",
         why="Hospitals under strain.", source="Al Jazeera",
         state="REPORTED"),
    dict(kicker="SAUDI · GULF",
         headline="Saudi downs Houthi missile aimed at Riyadh",
         body="The Saudi-led coalition intercepted a Houthi missile heading for Riyadh and struck the Farasan pier it was launched from.",
         why="Yemen's war spills over again.", source="Reuters",
         state="REPORTED"),
    dict(kicker="LEBANON · PROTEST",
         headline="Hezbollah's endless protest fills Beirut",
         body="Hezbollah supporters kept up their open-ended sit-in in central Beirut, demanding the government reverse its disarmament plan.",
         why="No end in sight.", source="CNA",
         state="REPORTED"),
    dict(kicker="FORMULA 1 · ABU DHABI",
         headline="Hadjar takes maiden pole in Abu Dhabi",
         body="Isack Hadjar claimed his first Formula 1 pole for Red Bull, beating Andrea Kimi Antonelli by 0.117 seconds.",
         why="A stunning qualifying upset.", source="Formula 1",
         state="CONFIRMED"),
    dict(kicker="FOOTBALL · ENGLAND",
         headline="Chelsea beat Liverpool 3-0",
         body="Chelsea thrashed Liverpool 3-0 at Stamford Bridge, with Barcola sent off and goals from Caicedo, Emegha and Estevao.",
         why="Liverpool's title bid stumbles.", source="Liverpool FC",
         state="CONFIRMED"),
]

FIGURES = [
    ("12", "killed in Ukraine strikes"),
    ("600,000+", "Russian troops killed (MI6)"),
    ("26", "killed in Fujian tunnel fire"),
    ("8", "hostages killed at Reko Diq"),
    ("1.15m", "voters in Gambia"),
    ("1:23.956", "Hadjar's pole lap, Abu Dhabi"),
]

ALSO_INSIDE = [
    ("NATO urges Kyiv to keep talks alive", "Reuters"),
    ("Syria's Sharaa signs US coalition deal", "Reuters"),
    ("US ends deportation shields for 4 nations", "Reuters"),
    ("India's Air Force chief denies jet loss", "Reuters"),
    ("Pakistan cuts rates to 10.5%", "Reuters"),
    ("China names Su-35 export buyer", "SCMP"),
    ("Putin says new missile hit Ukraine", "Reuters"),
    ("UN: Sudan war death toll hits 40,000", "Reuters"),
    ("Germany to extend border checks", "Reuters"),
    ("US judge lets Trump end TPS for Somalis", "Reuters"),
    ("F1 title race goes down to the wire", "Formula 1"),
    ("India thrash South Africa by 30 runs", "ESPNcricinfo"),
    ("South Africa win women's ODI series", "ICC"),
    ("Suns, Heat win in the NBA", "ESPN"),
    ("Australia crush England in the Ashes", "ESPNcricinfo"),
    ("Rangers beat Celtic in the Old Firm", "BBC Sport"),
    ("Aston Villa 2-0, Newcastle slip up", "BBC Sport"),
]

MAP_KEY = [
    "Kyiv / Kaniv — dam strikes", "Doha — MI6 briefing",
    "Reko Diq — siege ends", "Fujian — tunnel fire",
    "Hormuz — F-16 claim", "Fort Hood — firing squad",
    "Beijing — asteroid samples", "Banjul — election",
    "Gaza — floods, meningitis", "Riyadh — missile down",
    "Beirut — endless protest", "Abu Dhabi — Hadjar pole",
    "London — Chelsea 3-0",
]

PINS = [
    (30.5, 50.4), (51.5, 25.3), (62.0, 28.9), (119.5, 27.3),
    (56.5, 26.5), (-97.8, 31.1), (116.4, 39.9), (-16.6, 13.5),
    (34.5, 31.5), (46.7, 24.7), (35.5, 33.9), (54.4, 24.5),
    (-0.19, 51.5),
]

FOOTER_LINE = ("NOT IN THIS EDITION:  US jobs fell 6,000 in Nov · 4 Dec  ·  "
               "Nvidia filing delay sank stocks · 4 Dec  ·  "
               "Cognition raises $3bn at $78bn · 3 Dec  ·  "
               "Strongest El Niño on record · 3 Dec")

CONTINENTS = {
    "north_america": [(-168, 66), (-156, 58), (-145, 60), (-135, 58),
                      (-125, 49), (-124, 40), (-120, 34), (-110, 23),
                      (-97, 16), (-90, 14), (-83, 9), (-80, 25),
                      (-75, 35), (-70, 42), (-65, 45), (-60, 47),
                      (-55, 52), (-65, 60), (-75, 62), (-85, 66),
                      (-95, 69), (-110, 68), (-125, 70), (-140, 70),
                      (-155, 71)],
    "south_america": [(-79, 9), (-72, 11), (-62, 10), (-52, 5), (-50, 0),
                      (-44, -3), (-35, -8), (-40, -20), (-48, -28),
                      (-58, -38), (-65, -45), (-70, -52), (-74, -44),
                      (-73, -30), (-70, -18), (-77, -12), (-81, -4)],
    "greenland": [(-58, 64), (-52, 60), (-40, 60), (-32, 68), (-22, 70),
                  (-20, 76), (-30, 80), (-45, 80), (-58, 76)],
    "africa": [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28),
               (43, 12), (51, 11), (48, 2), (40, -10), (35, -18),
               (32, -29), (26, -34), (19, -35), (12, -18), (9, -1),
               (8, 4), (-8, 4), (-17, 15), (-16, 25)],
    "europe": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
               (10, 59), (18, 56), (21, 55), (28, 60), (30, 70),
               (40, 68), (48, 62), (40, 50), (30, 46), (23, 40),
               (19, 42), (12, 44), (8, 44), (3, 42), (-2, 37)],
    "asia": [(30, 70), (40, 68), (55, 69), (70, 73), (85, 75), (105, 77),
             (125, 73), (145, 72), (160, 69), (170, 66), (162, 60),
             (158, 52), (142, 50), (140, 42), (135, 34), (127, 34),
             (120, 31), (110, 20), (105, 9), (100, 6), (95, 16),
             (90, 22), (80, 13), (75, 8), (70, 20), (60, 25), (52, 26),
             (48, 30), (42, 30), (36, 36), (30, 36)],
    "australia": [(114, -22), (114, -32), (124, -33), (130, -32),
                  (137, -35), (140, -38), (146, -39), (150, -37),
                  (153, -27), (150, -22), (146, -19), (142, -11),
                  (136, -12), (132, -11), (126, -14), (122, -17)],
    "britain": [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (1, 52)],
    "japan": [(130, 31), (132, 33), (135, 34), (139, 35), (140, 38),
              (141, 42), (144, 44), (141, 39), (137, 37)],
    "new_zealand": [(167, -45), (170, -43), (174, -41), (176, -38),
                    (178, -38), (175, -40), (172, -43)],
    "madagascar": [(44, -16), (47, -15), (50, -16), (48, -20),
                   (45, -25), (43, -22)],
}


# --- illustrated scenes (one painter per story) ---------------------------
# Every scene draws flat shapes inside its own box (x, y, w, h).

def _stars(draw, x, y, w, h, spots):
    for sx, sy, r in spots:
        draw.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r],
                     fill=GOLD_LIGHT)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    _stars(d, x, y, w, h, [(30, 12, 2), (90, 8, 2), (150, 16, 2),
                           (210, 10, 2), (260, 18, 2)])
    d.rectangle([x, y + h - 22, x + w, y + h], fill=NAVY2)
    d.rectangle([x, y + h - 30, x + w, y + h - 22], fill=WHITE)
    d.rectangle([x, y + h - 34, x + w, y + h - 30], fill=INK)
    for px in (60, 120, 180, 240):
        d.rectangle([x + px, y + h - 52, x + px + 8, y + h - 30], fill=WHITE)
        d.rectangle([x + px, y + h - 56, x + px + 8, y + h - 52], fill=INK)
    cx, cy = x + w - 55, y + 42
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 26, 12
        a = math.radians(ang)
        d.line([cx + int(12 * math.cos(a)), cy + int(12 * math.sin(a)),
                cx + int(26 * math.cos(a)), cy + int(26 * math.sin(a))],
               fill=GOLD, width=3)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=ORANGE)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=GOLD)
    for sx, sy in [(cx - 34, cy - 20), (cx + 30, cy + 18), (cx - 8, cy - 30)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD_LIGHT)
    d.text((x + 10, y + h - 20), "KYIV",
           font=typeface("sans_b", 15), fill=WHITE)


def scene_doha(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    _stars(d, x, y, w, h, [(40, 10, 2), (120, 14, 2), (200, 8, 2),
                           (280, 12, 2)])
    base = y + h - 14
    heights = [34, 52, 26, 60, 40, 48, 30]
    bx = x + 8
    for hh in heights:
        bw = (w - 16) // len(heights) - 4
        d.rectangle([bx, base - hh, bx + bw, base], fill=WHITE)
        bx += bw + 4
    d.rectangle([x, base, x + w, y + h], fill=RED_DARK)
    step = 14
    for i in range(0, w // step):
        zx = x + i * step
        d.polygon([(zx, base), (zx + step // 2, base + 10),
                   (zx + step, base)], fill=WHITE)


def scene_reko(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DUSK)
    d.ellipse([x + w - 42, y + 6, x + w - 14, y + 34], fill=GOLD)
    d.polygon([(x, y + h - 22), (x + 70, y + 18), (x + 140, y + h - 22)],
              fill=SAND)
    d.polygon([(x + 110, y + h - 22), (x + 210, y + 8), (x + 310, y + h - 22)],
              fill=(214, 196, 150))
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(222, 200, 158))
    for tx in (40, 130, 220):
        d.polygon([(x + tx, y + h - 22), (x + tx + 16, y + h - 38),
                   (x + tx + 32, y + h - 22)], fill=WHITE)
        d.line([x + tx + 16, y + h - 38, x + tx + 16, y + h - 22],
               fill=GREY, width=1)
    hx, hy = x + 150, y + 26
    d.ellipse([hx, hy, hx + 26, hy + 8], fill=INK)
    d.line([hx - 26, hy + 2, hx + 52, hy + 2], fill=INK, width=2)
    d.line([hx + 13, hy + 8, hx + 13, hy + 16], fill=INK, width=2)


def scene_fujian(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    cx, cy = x + w // 2, y + h
    d.rectangle([x + 30, y + 8, x + w - 30, y + h], fill=STONE)
    d.pieslice([x + 55, y + 14, x + w - 55, y + h + 30], 180, 360, fill=INK)
    d.ellipse([cx - 22, cy - 26, cx + 22, cy + 4], fill=ORANGE)
    d.ellipse([cx - 12, cy - 16, cx + 12, cy + 4], fill=GOLD)
    for sx, sy, r in [(x + 70, y + 4, 5), (x + 95, y - 2, 4),
                      (x + 200, y + 2, 5), (x + 225, y - 4, 4)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=SMOKE)
    for lx in (70, 130, 190, 250):
        d.ellipse([x + lx - 2, y + h - 8, x + lx + 2, y + h - 4], fill=RED)


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + 40, y + 8, x + 62, y + 30], fill=(240, 244, 248))
    d.ellipse([x + 250, y + 12, x + 268, y + 30], fill=(240, 244, 248))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=SEA)
    d.line([x, y + h - 20, x + w, y + h - 20], fill=WHITE, width=2)
    for jx, jy in [(70, 22), (170, 34)]:
        d.polygon([(x + jx, y + jy), (x + jx + 34, y + jy + 5),
                   (x + jx, y + jy + 10)], fill=GREY)
        d.polygon([(x + jx + 8, y + jy - 6), (x + jx + 16, y + jy + 5),
                   (x + jx + 8, y + jy + 5)], fill=GREY)
        d.line([x + jx - 26, y + jy + 12, x + jx, y + jy + 8],
               fill=WHITE, width=2)
    cx, cy = x + w - 40, y + 26
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=ORANGE)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)


def scene_forthood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DUSK)
    d.ellipse([x + 30, y + 8, x + 56, y + 34], fill=GOLD)
    d.rectangle([x, y + h - 18, x + w, y + h], fill=SAND)
    gx = x + w // 2 - 30
    d.rectangle([gx, y + 12, gx + 5, y + h - 18], fill=INK)
    d.rectangle([gx + 55, y + 12, gx + 60, y + h - 18], fill=INK)
    d.rectangle([gx, y + 12, gx + 60, y + 17], fill=INK)
    for rx in (gx + 18, gx + 38):
        d.line([rx, y + 17, rx, y + 34], fill=INK, width=2)
        d.ellipse([rx - 3, y + 32, rx + 3, y + 38], fill=INK)
    d.text((x + 10, y + h - 17), "FORT HOOD",
           font=typeface("sans_b", 13), fill=INK)


def scene_tianwen(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(8, 10, 18))
    _stars(d, x, y, w, h, [(20, 10, 1), (70, 20, 2), (130, 8, 1),
                           (200, 16, 2), (260, 10, 1), (300, 22, 1)])
    ax, ay = x + 60, y + 14
    d.polygon([(ax, ay + 26), (ax + 18, ay), (ax + 52, ay + 6),
               (ax + 62, ay + 30), (ax + 30, ay + 44)], fill=STONE)
    d.ellipse([ax + 18, ay + 14, ax + 30, ay + 26], fill=(190, 188, 178))
    d.ellipse([ax + 38, ay + 24, ax + 48, ay + 34], fill=(190, 188, 178))
    px, py = x + 190, y + 30
    d.rectangle([px, py, px + 44, py + 16], fill=GOLD)
    d.pieslice([px + 44, py - 8, px + 66, py + 24], 270, 90, fill=GOLD)
    d.line([px, py + 8, px - 26, py - 6], fill=GOLD_LIGHT, width=2)
    d.line([px, py + 8, px - 26, py + 22], fill=WHITE, width=2)
    d.line([px + 44, py + 8, px + 70, py + 20], fill=GOLD_LIGHT, width=2)
    d.text((x + 8, y + h - 18), "KAMO'OALEWA",
           font=typeface("sans_b", 12), fill=WHITE)


def scene_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=GREEN)
    d.rectangle([x, y, x + w, y + 10], fill=WHITE)
    d.rectangle([x, y + 10, x + w, y + 20], fill=RED)
    d.rectangle([x, y + 20, x + w, y + 30], fill=GOLD)
    bx, by = x + w // 2 - 22, y + h - 34
    d.rectangle([bx, by, bx + 44, by + 26], fill=WHITE)
    d.rectangle([bx - 3, by - 5, bx + 47, by + 2], fill=INK)
    d.rectangle([bx + 16, by - 3, bx + 28, by + 1], fill=INK)
    d.polygon([(bx + 8, by - 14), (bx + 20, by - 20), (bx + 32, by - 14),
               (bx + 28, by - 4), (bx + 12, by - 4)], fill=CREAM)
    for dx in (20, 60, 250, 290):
        d.ellipse([x + dx - 2, y + h - 8, x + dx + 2, y + h - 4], fill=GOLD)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 148, 156))
    for rx in range(10, w, 26):
        d.line([x + rx, y + 4, x + rx - 8, y + 22], fill=WHITE, width=2)
    d.rectangle([x, y + h - 16, x + w, y + h], fill=SEA_DEEP)
    for tx in (16, 84, 152, 220):
        d.polygon([(x + tx, y + h - 16), (x + tx + 18, y + h - 34),
                   (x + tx + 36, y + h - 16)], fill=CREAM)
    for wx in (40, 120, 200, 270):
        d.arc([x + wx - 12, y + h - 12, x + wx + 12, y + h - 2],
              180, 360, fill=WHITE, width=2)


def scene_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DUSK)
    d.ellipse([x + 26, y + 8, x + 52, y + 34], fill=GOLD)
    base = y + h - 10
    for tx, th in [(20, 34), (60, 48), (110, 30), (150, 56), (200, 40),
                   (250, 30)]:
        d.rectangle([x + tx, base - th, x + tx + 26, base], fill=INK)
    d.arc([x + w - 110, y - 6, x + w + 10, y + 54], 200, 340,
          fill=RED, width=4)
    cx, cy = x + w - 34, y + 20
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=ORANGE)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=GOLD)
    for sx, sy in [(cx - 26, cy + 14), (cx + 18, cy - 16)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD_LIGHT)


def scene_beirut(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DUSK)
    d.ellipse([x + w - 52, y + 6, x + w - 26, y + 32], fill=GOLD)
    d.rectangle([x, y + h - 14, x + w, y + h], fill=SAND)
    d.rectangle([x, y + 10, x + 34, y + h - 14], fill=INK)
    d.rectangle([x + w - 34, y + 18, x + w, y + h - 14], fill=INK)
    for cx in range(50, w - 40, 12):
        d.ellipse([x + cx - 2, y + h - 24, x + cx + 2, y + h - 20], fill=INK)
    for fx, col in [(90, RED), (150, GREEN), (210, RED)]:
        d.line([x + fx, y + 8, x + fx, y + h - 20], fill=INK, width=2)
        d.polygon([(x + fx, y + 8), (x + fx + 16, y + 13),
                   (x + fx, y + 18)], fill=col)


def scene_abudhabi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for i in range(0, w // 12):
        d.rectangle([x + i * 12, y, x + i * 12 + 6, y + 6],
                    fill=INK if i % 2 == 0 else WHITE)
        d.rectangle([x + i * 12, y + 6, x + i * 12 + 6, y + 12],
                    fill=WHITE if i % 2 == 0 else INK)
    d.rectangle([x, y + h - 16, x + w, y + h], fill=SAND)
    d.rectangle([x, y + h - 26, x + w, y + h - 16], fill=INK)
    d.line([x, y + h - 21, x + w, y + h - 21], fill=WHITE, width=2)
    cx, cy = x + w // 2, y + h - 34
    d.polygon([(cx - 34, cy + 6), (cx - 10, cy), (cx + 26, cy),
               (cx + 34, cy + 6)], fill=RED)
    d.polygon([(cx + 26, cy + 2), (cx + 44, cy + 4), (cx + 26, cy + 8)],
              fill=RED)
    d.rectangle([cx - 6, cy - 4, cx + 8, cy + 2], fill=WHITE)
    for wx in (cx - 24, cx + 16):
        d.ellipse([wx - 6, cy + 2, wx + 6, cy + 14], fill=INK)
    d.ellipse([x + 24, y + 20, x + 32, y + 28], fill=GOLD)
    d.ellipse([x + w - 34, y + 18, x + w - 26, y + 26], fill=GOLD)


def scene_london(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=GREEN)
    d.rectangle([x + 6, y + 6, x + w - 6, y + h - 6], outline=WHITE, width=2)
    d.line([x + w // 2, y + 6, x + w // 2, y + h - 6], fill=WHITE, width=2)
    d.ellipse([x + w // 2 - 14, y + h // 2 - 14, x + w // 2 + 14,
               y + h // 2 + 14], outline=WHITE, width=2)
    d.rectangle([x + 6, y + h // 2 - 12, x + 34, y + h // 2 + 12],
                outline=WHITE, width=2)
    bx, by = x + 46, y + h - 24
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=WHITE)
    d.polygon([(bx - 3, by - 5), (bx + 3, by - 3), (bx, by + 2),
               (bx - 5, by + 1)], fill=INK)
    d.text((x + w - 62, y + 4), "3-0", font=typeface("sans_b", 22),
           fill=WHITE)


SCENES = [scene_kyiv, scene_doha, scene_reko, scene_fujian, scene_hormuz,
          scene_forthood, scene_tianwen, scene_gambia, scene_gaza,
          scene_riyadh, scene_beirut, scene_abudhabi, scene_london]


# --- page sections ----------------------------------------------------------

def centred(draw, text, y, font, fill):
    w = text_w(draw, text, font)
    draw.text(((PAGE - w) / 2, y), text, font=font, fill=fill)


def paint_masthead(draw):
    draw.rectangle([2, 2, 1021, 142], fill=NAVY)
    draw.rectangle([2, 142, 1021, 145], fill=GOLD)
    centred(draw, "T H E   W O R L D   I N   O N E   D A Y", 10,
            typeface("sans_b", 15), GOLD_LIGHT)
    centred(draw, "Saturday 5 December 2026", 30,
            typeface("serif_b", 54), WHITE)
    centred(draw,
            "Kyiv and Kaniv hit, MI6 counts 600,000 Russian dead, "
            "a firing squad at Fort Hood.",
            94, typeface("serif", 16), PALE)
    draw.line([24, 118, 1000, 118], fill=GOLD, width=1)
    centred(draw,
            "ONE DAY  ·  30 STORIES  ·  THIRTEEN MAIN  ·  "
            "SEVENTEEN MORE INSIDE  ·  ALL VERIFIED",
            124, typeface("sans", 11), FAINT)


def paint_figures(draw):
    draw.rectangle([16, 148, 1007, 210], fill=CREAM, outline=NAVY, width=2)
    draw.text((28, 153), "SATURDAY IN NUMBERS",
              font=typeface("sans_b", 11), fill=RED)
    cell_w = (PAGE - 32) / 6
    for i, (big, caption) in enumerate(FIGURES):
        cx = 16 + cell_w * i + cell_w / 2
        size = shrink_to_fit(draw, big, "serif_b", 26, cell_w - 16)
        font = typeface("serif_b", size)
        draw.text((cx - text_w(draw, big, font) / 2, 168), big,
                  font=font, fill=NAVY)
        csize = 10
        while (csize > 8 and text_w(draw, caption, typeface("sans", csize))
               > cell_w - 8):
            csize -= 1
        cfont = typeface("sans", csize)
        draw.text((cx - text_w(draw, caption, cfont) / 2, 194), caption,
                  font=cfont, fill=INK)
        if i:
            bx = 16 + cell_w * i
            draw.line([bx, 170, bx, 204], fill=DIVIDER, width=1)


def paint_lead(draw, index, story, bx, by):
    bw, bh = 318, 244
    SCENES[index](draw, bx, by, bw, 80)
    draw.rectangle([bx, by, bx + bw, by + 80], outline=INK, width=1)
    paint_disc(draw, bx + 16, by + 94, 13, index + 1)
    draw.text((bx + 36, by + 88), story["kicker"],
              font=typeface("sans_b", 11), fill=RED)
    paint_state_tag(draw, bx + 244, by + 86, story["state"], bx + bw - 4)
    paint_headline_block(draw, story, bx + 2, by + 108, bw - 4,
                         21, 24, 12, 15, 11, 6, "Why it matters: ")
    draw.text((bx + 2, by + 228), "Source: " + story["source"],
              font=typeface("sans", 10), fill=GREY)
    draw.line([bx, by + 252, bx + bw, by + 252], fill=INK, width=1)


def paint_grid_cell(draw, index, story, cx, cy):
    cw, ch = 200, 146
    SCENES[index](draw, cx + 7, cy + 2, 186, 38)
    draw.rectangle([cx + 7, cy + 2, cx + 193, cy + 40], outline=INK, width=1)
    paint_disc(draw, cx + 11, cy + 52, 10, index + 1)
    badge_x, _bw = paint_state_tag(draw, cx + 134, cy + 42,
                                   story["state"], cx + cw - 4)
    ksize = 8
    while (ksize > 6 and text_w(draw, story["kicker"],
                                typeface("sans_b", ksize))
           > badge_x - (cx + 26) - 4):
        ksize -= 1
    draw.text((cx + 26, cy + 44), story["kicker"],
              font=typeface("sans_b", ksize), fill=RED)
    paint_headline_block(draw, story, cx + 2, cy + 60, cw - 4,
                         13, 12, 10, 9, 9, 4, "Why: ")
    draw.text((cx + 2, cy + 130), "Source: " + story["source"],
              font=typeface("sans", 8), fill=GREY)
    draw.line([cx, cy + ch, cx + cw, cy + ch], fill=INK, width=1)


def paint_map(draw):
    draw.text((16, 768), "WHERE IT HAPPENED",
              font=typeface("sans_b", 12), fill=NAVY)
    mx, my, mw, mh = 16, 784, 600, 82

    def project(lon, lat):
        return (mx + (lon + 170) / 360 * mw,
                my + (82 - lat) / 138 * mh)

    draw.rectangle([mx, my, mx + mw, my + mh], fill=SEA,
                   outline=NAVY, width=1)
    for outline in CONTINENTS.values():
        pts = [project(lon, lat) for lon, lat in outline]
        draw.polygon(pts, fill=SAND, outline=INK)
    for i, (lon, lat) in enumerate(PINS, start=1):
        px, py = project(lon, lat)
        paint_disc(draw, px, py, 8, i, font_size=10)
    draw.text((624, 782), "MAP KEY", font=typeface("sans_b", 12), fill=NAVY)
    for i, label in enumerate(MAP_KEY):
        col_x = 624 if i < 7 else 814
        row = i if i < 7 else i - 7
        ry = 798 + row * 11
        draw.ellipse([col_x, ry, col_x + 9, ry + 9], fill=RED)
        nfont = typeface("sans_b", 7)
        n = str(i + 1)
        draw.text((col_x + 5 - text_w(draw, n, nfont) / 2, ry),
                  n, font=nfont, fill=WHITE)
        draw.text((col_x + 13, ry - 1), label,
                  font=typeface("sans", 9), fill=INK)


def paint_also_inside(draw):
    draw.text((16, 874), "ALSO INSIDE", font=typeface("sans_b", 12),
              fill=NAVY)
    draw.line([16, 890, 1008, 890], fill=INK, width=1)
    for i, (headline, source) in enumerate(ALSO_INSIDE):
        col_x = 16 if i < 9 else 520
        row = i if i < 9 else i - 9
        ry = 896 + row * 11
        draw.text((col_x, ry), "•", font=typeface("sans_b", 11), fill=RED)
        hx = col_x + 12
        hfont = typeface("sans", 11)
        draw.text((hx, ry), headline, font=hfont, fill=INK)
        sx = hx + text_w(draw, headline, hfont) + 4
        draw.text((sx, ry + 1), "— " + source,
                  font=typeface("sans", 9), fill=GREY)


def paint_footer(draw):
    draw.rectangle([2, 997, 1021, 1017], fill=RED)
    size = shrink_to_fit(draw, FOOTER_LINE, "sans_b", 11, PAGE - 28)
    font = typeface("sans_b", size)
    draw.text(((PAGE - text_w(draw, FOOTER_LINE, font)) / 2, 1002),
              FOOTER_LINE, font=font, fill=WHITE)


def build_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)
    paint_masthead(draw)
    paint_figures(draw)
    for i in range(3):
        paint_lead(draw, i, STORIES[i], 16 + i * 335, 218)
    for j in range(10):
        col, row = j % 5, j // 5
        paint_grid_cell(draw, 3 + j, STORIES[3 + j],
                        16 + col * 200, GRID_TOP + row * 146)
    paint_map(draw)
    paint_also_inside(draw)
    paint_footer(draw)
    draw.rectangle([0, 0, PAGE - 1, PAGE - 1], outline=INK, width=2)
    return img


if __name__ == "__main__":
    build_page().save(OUT)
    print("wrote " + OUT)
