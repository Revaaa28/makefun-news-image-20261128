#!/usr/bin/env python3
"""Render the make.fun news-image-20261128 poster (v2).

Draws at 2048x2048 (2x supersampling) with PIL and downsamples to
1024x1024 with Lanczos. Deterministic: no randomness, no timestamps,
no network. All facts come from the verified news notes for Saturday
28 November 2026 (UTC).

Scenes are drawn on temp images at design size (heroes 960x384,
cards 760x224) and scaled into their boxes, so no scene element can
overflow its column. Kicker lines shrink until kicker + chip fit.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2
W, H = 1024 * S, 1024 * S

CREAM = (247, 243, 232)
INK = (18, 18, 18)
RED = (176, 30, 36)
DARKRED = (140, 20, 26)
NAVY = (27, 42, 74)
DARKNAVY = (20, 32, 58)
GOLD = (201, 162, 39)
GOLDLT = (232, 196, 90)
TEAL = (0, 120, 113)
BLUE = (36, 80, 164)
GREEN = (34, 139, 74)
GREY = (105, 105, 105)
SKY = (178, 214, 238)
SAND = (233, 214, 178)
RULE = (120, 110, 95)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, f, color, max_w, leading):
    """Draw wrapped paragraph, return y after last line."""
    for line in wrap(draw, text, f, max_w):
        draw.text((x, y), line, font=f, fill=color)
        y += leading
    return y


def chip(draw, x, y, label, fill):
    """Small filled label chip; returns width used."""
    f = font(SANS_B, 10)
    pad = 7 * S
    w = int(text_w(draw, label, f) + pad * 2)
    h = 15 * S
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4 * S, fill=fill)
    draw.text((x + pad, y + 2 * S), label, font=f, fill=(255, 255, 255))
    return w


CHIP_FILL = {
    "OFFICIAL": DARKRED,
    "REPORTED": NAVY,
    "ON RECORD": TEAL,
    "CLAIM": (198, 96, 0),
}


def kicker_line(draw, x, y, kicker, chip_label, max_w):
    """Red kicker + chip, shrinking the kicker until both fit max_w."""
    size = 11.5
    while size > 8:
        f = font(SANS_B, size)
        kw = text_w(draw, kicker, f)
        cf = font(SANS_B, 10)
        chw = int(text_w(draw, chip_label, cf) + 14 * S)
        if kw + 8 * S + chw <= max_w:
            break
        size -= 0.5
    f = font(SANS_B, size)
    draw.text((x, y), kicker, font=f, fill=RED)
    kw = text_w(draw, kicker, f)
    chip(draw, x + kw + 8 * S, y - 1 * S, chip_label, CHIP_FILL[chip_label])
    return y + 17 * S


def scene_img(fn, design_w, design_h, target_w, target_h):
    """Draw a scene at design size, then scale it into its box."""
    tmp = Image.new("RGB", (design_w, design_h), CREAM)
    td = ImageDraw.Draw(tmp)
    fn(td, 0, 0, design_w, design_h)
    return tmp.resize((target_w, target_h), Image.LANCZOS)


# ---------------------------------------------------------------- scenes
# Design space: heroes 960x384, cards 760x224. All coordinates below are
# in that space (already 2x), so sizes are written with the S factor.
def scene_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(223, 236, 248))
    bx, by, bw, bh = x + 22 * S, y + 62 * S, 150 * S, 88 * S
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    d.rectangle([bx + 18 * S, by - 14 * S, bx + bw - 18 * S, by + 6 * S], fill=DARKNAVY)
    d.rectangle([bx + 55 * S, by - 14 * S, bx + bw - 55 * S, by - 8 * S], fill=(255, 255, 255))
    d.rectangle([bx + 170 * S, y + 18 * S, bx + 230 * S, y + 78 * S], fill=(255, 255, 255),
                outline=INK, width=2 * S)
    d.line([bx + 180 * S, y + 52 * S, bx + 195 * S, y + 66 * S, bx + 220 * S, y + 30 * S],
           fill=RED, width=6 * S)
    d.text((bx + 6 * S, by + bh - 26 * S), "VOTE", font=font(SANS_B, 15), fill=(255, 255, 255))
    bars = [(BLUE, 11, "KMT 11"), (GREEN, 10, "DPP 10"), (GREY, 1, "IND 1")]
    bx0 = x + w - 190 * S
    base = y + h - 18 * S
    for i, (col, n, lab) in enumerate(bars):
        bxr = bx0 + i * 62 * S
        bhgt = n * 7.2 * S
        d.rectangle([bxr, base - bhgt, bxr + 44 * S, base], fill=col)
        d.text((bxr, base - bhgt - 20 * S), str(n), font=font(SANS_B, 14), fill=INK)
        d.text((bxr - 4 * S, base + 2 * S), lab, font=font(SANS_B, 9), fill=INK)
    d.text((x + 22 * S, y + 8 * S), "22 RACES DECIDED", font=font(SANS_B, 12), fill=NAVY)


def scene_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DARKNAVY)
    for sx, sy in [(30, 20), (90, 42), (150, 14), (210, 36), (280, 18), (340, 44),
                   (60, 66), (180, 60), (300, 66), (400, 26)]:
        d.ellipse([x + sx * S - 2 * S, y + sy * S - 2 * S,
                   x + sx * S + 2 * S, y + sy * S + 2 * S], fill=(255, 255, 255))

    def drone(cx, cy, s):
        d.ellipse([x + cx * S - 5 * s, y + cy * S - 4 * s,
                   x + cx * S + 5 * s, y + cy * S + 4 * s], fill=(200, 210, 225))
        for dx in (-9, 9):
            d.line([x + (cx + dx) * S, y + cy * S, x + (cx + dx) * S, y + (cy - 7) * S],
                   fill=(200, 210, 225), width=2 * S)
            d.line([x + (cx + dx - 7) * S, y + (cy - 7) * S,
                    x + (cx + dx + 7) * S, y + (cy - 7) * S], fill=(200, 210, 225), width=2 * S)
    drone(70, 60, 1.0)
    drone(150, 42, 0.8)
    drone(240, 66, 1.0)
    drone(320, 46, 0.8)
    drone(400, 64, 1.0)
    d.text((x + 18 * S, y + h - 74 * S), "162", font=font(SANS_B, 34), fill=GOLDLT)
    d.text((x + 118 * S, y + h - 62 * S), "drones launched", font=font(SANS_B, 13),
           fill=(255, 255, 255))
    d.text((x + 118 * S, y + h - 38 * S), "141 downed by 08:00", font=font(SANS_B, 13),
           fill=(200, 220, 240))


def scene_kunar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(246, 226, 196))
    bx, by, bw, bh = x + 40 * S, y + 78 * S, 190 * S, 66 * S
    d.rectangle([bx, by, bx + bw, by + bh], fill=(196, 164, 120))
    d.polygon([(bx - 12 * S, by), (bx + bw // 2, by - 34 * S), (bx + bw + 12 * S, by)],
              fill=(150, 90, 60))
    d.rectangle([bx + bw // 2 - 16 * S, by + bh - 34 * S, bx + bw // 2 + 16 * S, by + bh],
                fill=(90, 60, 40))
    for wx in (bx + 22 * S, bx + 76 * S, bx + 130 * S):
        d.rectangle([wx, by + 14 * S, wx + 26 * S, by + 34 * S], fill=(60, 70, 90))
    cx, cy = x + w - 110 * S, y + 52 * S
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = (46 if i % 2 == 0 else 20) * S
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(230, 120, 20))
    d.ellipse([cx - 20 * S, cy - 20 * S, cx + 20 * S, cy + 20 * S], fill=(250, 200, 60))
    d.text((x + 18 * S, y + h - 40 * S), "7 KILLED  \u00b7  90+ WOUNDED",
           font=font(SANS_B, 15), fill=DARKRED)


def scene_parade(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for cx, col in [(52, RED), (120, GOLD), (188, BLUE), (256, GREEN), (322, (200, 80, 160))]:
        d.ellipse([x + cx * S - 26 * S, y + 10 * S, x + cx * S + 26 * S, y + 62 * S], fill=col)
        d.line([x + cx * S, y + 62 * S, x + cx * S, y + h - 8 * S], fill=INK, width=2 * S)
    d.text((x + w - 92 * S, y + h - 44 * S), "100", font=font(SANS_B, 30), fill=NAVY)


def scene_chip(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 34, 48))
    cx, cy = x + w // 2 - 40 * S, y + 14 * S
    d.rectangle([cx, cy, cx + 80 * S, cy + 80 * S], fill=TEAL)
    d.rectangle([cx + 26 * S, cy + 26 * S, cx + 54 * S, cy + 54 * S], fill=(30, 34, 48))
    for i in range(4):
        px = cx + 12 * S + i * 18 * S
        d.line([px, cy - 12 * S, px, cy], fill=GOLDLT, width=4 * S)
        d.line([px, cy + 80 * S, px, cy + 92 * S], fill=GOLDLT, width=4 * S)
    ox, oy, r = x + w - 52 * S, y + 30 * S, 26 * S
    pts = [(ox + r * math.cos(math.pi / 8 + k * math.pi / 4),
            oy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=RED)
    d.text((ox - 9 * S, oy - 13 * S), "X", font=font(SANS_B, 18), fill=(255, 255, 255))


def scene_victoria(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 245))
    base = y + h - 22 * S
    for i in range(11):
        bx = x + 16 * S + i * 30 * S
        col = BLUE if i < 7 else (200, 200, 200)
        d.rectangle([bx, base - 58 * S, bx + 22 * S, base], fill=col)
    d.text((x + 16 * S, y + 8 * S), "88 SEATS", font=font(SANS_B, 20), fill=NAVY)
    d.text((x + w - 108 * S, y + 8 * S), "12 YRS", font=font(SANS_B, 13), fill=RED)


def scene_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 139, 60))
    d.rectangle([x + 14 * S, y + 12 * S, x + w - 14 * S, y + h - 12 * S],
                outline=(255, 255, 255), width=2 * S)
    d.line([x + w // 2, y + 12 * S, x + w // 2, y + h - 12 * S], fill=(255, 255, 255), width=2 * S)
    d.ellipse([x + w // 2 - 26 * S, y + h // 2 - 26 * S, x + w // 2 + 26 * S, y + h // 2 + 26 * S],
              outline=(255, 255, 255), width=2 * S)
    tx, ty = x + 34 * S, y + h - 62 * S
    d.polygon([(tx, ty), (tx + 34 * S, ty), (tx + 30 * S, ty + 26 * S),
               (tx + 4 * S, ty + 26 * S)], fill=GOLD)
    d.rectangle([tx + 12 * S, ty + 26 * S, tx + 22 * S, ty + 34 * S], fill=GOLD)
    d.text((x + w - 150 * S, y + h - 46 * S), "20:00 UTC", font=font(SANS_B, 15),
           fill=(255, 255, 255))


def scene_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    for fx, c1, c2 in [(40, (0, 122, 61), (255, 255, 255)), (150, (206, 17, 38), (255, 255, 255))]:
        d.line([x + fx * S, y + 14 * S, x + fx * S, y + h - 10 * S], fill=INK, width=3 * S)
        d.rectangle([x + fx * S, y + 14 * S, x + (fx + 64) * S, y + 44 * S], fill=c1)
        d.rectangle([x + fx * S, y + 44 * S, x + (fx + 64) * S, y + 58 * S], fill=c2)
    ex, ey = x + w - 120 * S, y + h - 52 * S
    d.rectangle([ex, ey, ex + 92 * S, ey + 38 * S], fill=(255, 255, 255), outline=INK, width=2 * S)
    d.line([ex, ey, ex + 46 * S, ey + 20 * S, ex + 92 * S, ey], fill=INK, width=2 * S)


def scene_france(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 228))
    d.text((x + 20 * S, y + 8 * S), "A+", font=font(SANS_B, 40), fill=NAVY)
    ax, ay = x + w - 90 * S, y + 16 * S
    d.polygon([(ax, ay), (ax + 44 * S, ay), (ax + 44 * S, ay + 34 * S),
               (ax + 62 * S, ay + 34 * S), (ax + 22 * S, ay + 78 * S),
               (ax - 18 * S, ay + 34 * S), (ax, ay + 34 * S)], fill=RED)


def scene_korea(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 242, 230))
    pts = [(x + 16 * S, y + h - 26 * S), (x + 90 * S, y + h - 52 * S),
           (x + 150 * S, y + h - 40 * S), (x + 220 * S, y + h - 66 * S),
           (x + 300 * S, y + 22 * S)]
    d.line(pts, fill=GREEN, width=6 * S, joint="curve")
    hx, hy = x + 300 * S, y + 22 * S
    d.polygon([(hx, hy), (hx - 26 * S, hy + 4 * S), (hx - 4 * S, hy + 26 * S)], fill=GREEN)
    d.text((x + 16 * S, y + 8 * S), "SURGE", font=font(SANS_B, 18), fill=GREEN)


def scene_vietnam(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 236, 222))
    base = y + h - 20 * S
    for i, (hh, col) in enumerate([(46, RED), (66, (200, 200, 200)), (86, BLUE)]):
        bx = x + 40 * S + i * 96 * S
        d.rectangle([bx, base - hh * S, bx + 60 * S, base], fill=col)
    d.text((x + 40 * S, y + 8 * S), "TARIFFS DOWN?", font=font(SANS_B, 17), fill=INK)


def scene_tokyo(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 222))
    tx, ty = x + 60 * S, y + 12 * S
    d.rounded_rectangle([tx, ty, tx + 30 * S, ty + 76 * S], radius=15 * S, fill=(255, 255, 255),
                        outline=INK, width=2 * S)
    d.ellipse([tx - 12 * S, ty + 66 * S, tx + 42 * S, ty + 96 * S], fill=RED)
    d.rectangle([tx + 8 * S, ty + 30 * S, tx + 22 * S, ty + 76 * S], fill=RED)
    d.text((x + 130 * S, y + 26 * S), "2.8%", font=font(SANS_B, 30), fill=DARKRED)
    d.text((x + 130 * S, y + 66 * S), "year on year", font=font(SANS, 11), fill=INK)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 240))
    cx, cy = x + 60 * S, y + h // 2
    d.rectangle([cx - 34 * S, cy - 34 * S, cx + 34 * S, cy + 34 * S], fill=RED)
    d.rectangle([cx - 10 * S, cy - 26 * S, cx + 10 * S, cy + 26 * S], fill=(255, 255, 255))
    d.rectangle([cx - 26 * S, cy - 10 * S, cx + 26 * S, cy + 10 * S], fill=(255, 255, 255))
    d.text((x + 130 * S, y + 22 * S), "17", font=font(SANS_B, 34), fill=DARKRED)
    d.text((x + 130 * S, y + 66 * S), "MSF staff lost", font=font(SANS, 11), fill=INK)


CARD_SCENES = [scene_parade, scene_chip, scene_victoria, scene_football,
               scene_kuwait, scene_france, scene_korea, scene_vietnam,
               scene_tokyo, scene_gaza]

HEROES = [
    dict(scene=scene_taiwan, kicker="TAIPEI, TAIWAN \u00b7 ELECTION", chip="OFFICIAL",
         headline="TAIWAN VOTES \u2014 FINAL COUNTS IN",
         body="KMT 11, DPP 10, Independent 1 of 22 mayoral races. Chiang Wan-an "
              "re-elected Taipei mayor, 53.72% (781,312 votes). DPP flips Taichung. "
              "Nuclear referendum: YES 7,434,677 \u2014 the ban is to be lifted."),
    dict(scene=scene_ukraine, kicker="KYIV \u00b7 WAR", chip="REPORTED",
         headline="UKRAINE'S BIGGEST DRONE NIGHT",
         body="Russia launched 162 attack drones overnight; 141 shot down or "
              "suppressed by 08:00. Russia claims 1,246 Ukrainian drones "
              "destroyed \u2014 CLAIM. 146 combat engagements in a day."),
    dict(scene=scene_kunar, kicker="ASADABAD, KUNAR \u00b7 DISASTER", chip="REPORTED",
         headline="SCHOOL BLAST KILLS 7 IN KUNAR",
         body="Explosion at a school outside Asadabad, 10:00 local: 7 killed, "
              "90+ wounded. Blast came from a neighbouring explosives depot "
              "storing material for mining companies; negligence suspected."),
]

CARDS = [
    dict(kicker="NEW YORK \u00b7 PARADE", chip="OFFICIAL",
         headline="MACY'S 100TH PARADE RETURNS TODAY",
         body="Postponed by storms for the first time ever; the 100th parade steps "
              "off 8:30 a.m. ET with a record 100 balloons."),
    dict(kicker="TECH \u00b7 EXPORT CONTROLS", chip="REPORTED",
         headline="NVIDIA HALTS SERVER SHIPMENTS",
         body="Partners must stop sending AI servers to Malaysia, Singapore, "
              "Thailand and Indonesia."),
    dict(kicker="MELBOURNE \u00b7 ELECTION", chip="REPORTED",
         headline="VICTORIA TURNS BLUE",
         body="Liberal\u2013National coalition on track for a majority of the 88 "
              "lower-house seats, ending 12 years of Labor."),
    dict(kicker="MONTEVIDEO \u00b7 FOOTBALL", chip="OFFICIAL",
         headline="PALMEIRAS MEET ESTUDIANTES IN FINAL",
         body="Palmeiras meet Estudiantes in tonight's final, 20:00 UTC; "
              "Palmeiras chase a fourth title in 58 years."),
    dict(kicker="KUWAIT \u00b7 DIPLOMACY", chip="REPORTED",
         headline="KUWAIT SUMMONS IRAN ENVOY",
         body="Tehran's envoy called in after a drone strike killed two."),
    dict(kicker="PARIS \u00b7 MARKETS", chip="OFFICIAL",
         headline="S&P KEEPS FRANCE AT A+, CUTS OUTLOOK",
         body="S&P keeps France's A+ grade but turns the outlook negative."),
    dict(kicker="SEOUL \u00b7 MARKETS", chip="REPORTED",
         headline="SOUTH KOREA SHARES SURGE",
         body="Stocks jump as Seoul readies emergency market-stability talks."),
    dict(kicker="HANOI \u00b7 TRADE", chip="ON RECORD",
         headline="VIETNAM SEEKS LOWER US TARIFFS",
         body="Hanoi says a deal with Washington could bring lower tariffs."),
    dict(kicker="TOKYO \u00b7 ECONOMY", chip="OFFICIAL",
         headline="TOKYO INFLATION QUICKENS TO 2.8%",
         body="Consumer prices 2.8% higher than a year earlier."),
    dict(kicker="GAZA CITY \u00b7 WAR", chip="REPORTED",
         headline="GAZA: TWO MSF STAFF KILLED",
         body="The Israeli army kills two MSF staff in Gaza; MSF's Gaza staff "
              "toll reaches 17."),
]

ALSO = [
    (14, "Korea Post breach: hackers viewed details of at least 113,855 customers."),
    (15, "Sarawak: GPS wins a record 29 of 82 seats unopposed; polling day 12 Dec."),
    (16, "Armed group boards a cargo ship 64 nm SW of Balhaf at 0630 GMT."),
    (17, "Karachi building-collapse toll rises to 11 on Saturday."),
    (18, "New Zealand 356 all out; India 116/6 at stumps, day two, 2nd Test."),
    (19, "Russell on pole in Qatar, 1:21.695, beats Antonelli by 0.128s."),
    (20, "Heavy rain easing on the US East Coast; power being restored."),
    (21, "First EPA results after lead-azide blast: negligible contamination."),
    (22, "Lebanon PM: France drafting UN move to extend UNIFIL past 31 Dec."),
    (23, "Airstrike hits a cinema in Taiz; at least 11 killed, incl. children. (REPORTED)"),
    (24, "India's economic report warns inflation could pick up."),
    (25, "Manila Senate wraps 7.2 trillion peso 2027 budget; Nov inflation 7.2-8.2%."),
    (26, "Mi-17 crash in Peru's Vraem: 8 dead, 1 survivor, confirmed Saturday."),
    (27, "A month into El Salvador's Haiti surge, gangs still hold 80%+ of capital."),
    (28, "Wall Street's strongest week in over a year: S&P 500 +5.6% (Fri close)."),
    (29, "Spain: eve of snap election; Saturday is reflection day; votes Sunday."),
    (30, "US military repelled about half a dozen drones over RAF Lakenheath."),
    (31, "China restates it does not recognise \u201cArunachal Pradesh\u201d. (REPORTED)"),
    (32, "Taiwan reports 33 PLA sorties across the Fri-Sat election window."),
    (33, "Visayas power grid under a yellow alert on Saturday."),
    (34, "Ebola vaccine trials to begin Monday in eastern DRC; Gavi holds 1.5M doses."),
    (35, "Supreme Court to hear Connecticut assault-weapons case on Wednesday."),
    (36, "Iranian singer Parastoo Ahmadi, 29, and 4 crew given 74 lashes each."),
    (37, "Petrol cut to Rs312/litre in Pakistan. (REPORTED)"),
    (38, "4,801 delays, 307 cancellations across 51 Asian airports. (REPORTED)"),
]

NUMBERS = [
    ("162", "drones launched at Ukraine overnight"),
    ("141", "downed by 08:00 Saturday"),
    ("7 / 90+", "killed / wounded, Kunar school blast"),
    ("7,434,677", "YES votes, Taiwan nuclear referendum"),
    ("11\u201310", "KMT\u2013DPP split of 22 mayoral races"),
]

REGIONS = [
    ("EUROPE", "3", (36, 80, 164)), ("E. EUROPE", "1", (120, 60, 140)),
    ("MIDDLE EAST", "7", (198, 96, 0)), ("AFRICA", "1", (34, 139, 74)),
    ("SOUTH ASIA", "4", (176, 30, 36)), ("EAST ASIA", "6", (0, 120, 113)),
    ("SE ASIA", "4", (0, 150, 160)), ("OCEANIA", "2", (90, 90, 160)),
    ("N. AMERICA", "4", (160, 60, 60)), ("LATIN AMERICA", "3", (140, 110, 20)),
    ("WORLD", "3", (105, 105, 105)),
]

TIMELINE = ("SATURDAY IN UTC", [
    ("00:00", "Taiwan polls open"), ("05:30", "Kunar school blast"),
    ("07:00", "Victoria polls close"), ("08:00", "Taiwan polls close"),
    ("13:30", "Macy's parade steps off"), ("20:00", "Libertadores final"),
])

DATE_CHECK = ("Left out, from an earlier day: US blockade-runner disabled Thu 26 \u00b7 "
              "EU budget summit fails Fri 27 \u00b7 Germany \u20ac556bn budget Fri 27 \u00b7 "
              "Two American Airlines jets clip wings Fri 27 \u00b7 NZ final count Fri 27 \u00b7 "
              "Delhi frees 164 Thu 26. Left out, not yet happened: Spain's general "
              "election Sun 29 \u00b7 Qatar GP race Sun 29 \u00b7 Sarawak polls Fri 12 Dec.")

HOW_SURE = ("HOW SURE:  OFFICIAL = authority's own word or count  \u00b7  REPORTED carried by "
            "named outlets  \u00b7  ON RECORD a named person said it  \u00b7  CLAIM one side's "
            "word, unverified.")
SOURCES = ("Sources: Reuters, AP, BBC, AFP, CNA/TaiwanPlus, CEC, Ukrinform, Bernama, GMA, "
           "Yonhap, Arab News, The Race. All 38 stories: Sat 28 Nov 2026, UTC. "
           "Drawn scenes, not photos.")


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(207, 227, 239))
    d.text((x + 10 * S, y + 6 * S), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=NAVY)
    d.text((x + w - 118 * S, y + 6 * S), "pins = pictured stories",
           font=font(SANS, 10), fill=(60, 70, 85))
    mx, my, mw, mh = x + 6 * S, y + 22 * S, w - 12 * S, h - 28 * S
    continents = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 70), (-80, 73), (-60, 60), (-55, 47),
         (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-117, 33),
         (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
        [(-80, 10), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-40, -20), (-48, -28),
         (-58, -35), (-65, -41), (-70, -52), (-73, -50), (-73, -37), (-80, -20), (-81, -5)],
        [(-10, 36), (0, 44), (-2, 48), (5, 53), (8, 57), (18, 56), (21, 60), (28, 60),
         (30, 55), (28, 45), (23, 40), (19, 42), (12, 44), (3, 43), (-9, 43), (-9, 37)],
        [(-17, 15), (-10, 31), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11),
         (48, 0), (40, -10), (35, -20), (32, -29), (20, -35), (15, -27), (12, -18),
         (9, -1), (9, 4), (-8, 5)],
        [(30, 55), (40, 68), (60, 69), (90, 75), (110, 76), (130, 72), (160, 66), (178, 65),
         (170, 60), (162, 56), (158, 50), (142, 45), (140, 40), (130, 38), (127, 35),
         (122, 30), (120, 25), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
         (80, 8), (77, 8), (72, 20), (66, 25), (60, 25), (55, 26), (50, 29), (48, 30),
         (43, 28), (40, 32), (35, 36), (30, 36), (28, 41), (30, 45)],
        [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35), (140, -38),
         (147, -39), (150, -37), (153, -27), (146, -19), (142, -11), (136, -12),
         (132, -12), (126, -14), (122, -17), (118, -20)],
    ]
    for poly in continents:
        pts = [(mx + (lon + 180) / 360 * mw, my + (90 - lat) / 180 * mh) for lon, lat in poly]
        d.polygon(pts, fill=(217, 201, 163), outline=(150, 135, 105))
    pins = [(1, 121, 25), (2, 30, 50), (3, 71, 34), (4, -74, 41), (5, 103, 2),
            (6, 145, -38), (7, -56, -35), (8, 48, 29), (9, 2, 49), (10, 127, 37),
            (11, 106, 21), (12, 140, 36), (13, 34, 31)]
    pf = font(SANS_B, 8.5)
    for n, lon, lat in pins:
        px = mx + (lon + 180) / 360 * mw
        py = my + (90 - lat) / 180 * mh
        r = 6 * S
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1 * S)
        tw = text_w(d, str(n), pf)
        d.text((px - tw / 2, py - 6 * S), str(n), font=pf, fill=(255, 255, 255))


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    x0 = 22 * S
    x1 = W - 22 * S
    cw = x1 - x0
    y = 10 * S

    # top strip
    f_top = font(SANS_B, 11)
    d.text((x0, y), "THE DAY'S NEWS, WORLDWIDE", font=f_top, fill=INK)
    right = "38 STORIES \u00b7 11 REGIONS \u00b7 23 FIELDS"
    d.text((x1 - text_w(d, right, f_top), y), right, font=f_top, fill=INK)
    y += 18 * S
    d.line([x0, y, x1, y], fill=INK, width=2 * S)
    y += 6 * S

    # masthead: the date, giant
    f_date = font(SERIF, 46)
    date = "SATURDAY, 28 NOVEMBER 2026"
    dw = text_w(d, date, f_date)
    while dw > cw and f_date.size > 60:
        f_date = font(SERIF, f_date.size // S - 2)
        dw = text_w(d, date, f_date)
    d.text(((W - dw) / 2, y), date, font=f_date, fill=INK)
    y += int(f_date.size * 1.12)

    # red subline: the three lead stories
    f_sub = font(SANS_B, 15)
    sub = "TAIWAN VOTES  \u00b7  UKRAINE'S BIGGEST DRONE NIGHT  \u00b7  SCHOOL BLAST IN KUNAR"
    sw = text_w(d, sub, f_sub)
    d.text(((W - sw) / 2, y), sub, font=f_sub, fill=RED)
    y += 24 * S
    d.line([x0, y, x1, y], fill=INK, width=2 * S)
    y += 5 * S

    # region chips
    f_chip = font(SANS_B, 10.5)
    total = 0
    widths = []
    for name, n, col in REGIONS:
        label = "%s %s" % (name, n)
        wch = int(text_w(d, label, f_chip) + 14 * S)
        widths.append(wch)
        total += wch
    gap = int((cw - total) / (len(REGIONS) - 1))
    cx = x0
    for (name, n, col), wch in zip(REGIONS, widths):
        label = "%s %s" % (name, n)
        d.rounded_rectangle([cx, y, cx + wch, y + 15 * S], radius=7 * S, fill=col)
        d.text((cx + 7 * S, y + 2 * S), label, font=f_chip, fill=(255, 255, 255))
        cx += wch + gap
    y += 20 * S

    # timeline band
    band_h = 24 * S
    d.rectangle([x0, y, x1, y + band_h], fill=NAVY)
    f_tl = font(SANS_B, 11)
    parts = [TIMELINE[0] + "  "]
    for t, what in TIMELINE[1]:
        parts.append("%s %s" % (t, what))
    tl_text = "  \u00b7  ".join(parts)
    while text_w(d, tl_text, f_tl) > cw - 16 * S:
        f_tl = font(SANS_B, f_tl.size // S - 1)
    d.text((x0 + 8 * S, y + 5 * S), tl_text, font=f_tl, fill=(255, 255, 255))
    y += band_h + 6 * S

    # heroes row: 3 stories + numbers panel
    hero_h = 232 * S
    col_w = int((cw - 3 * 6 * S) / 4)
    hx = x0
    for hero in HEROES:
        scene = scene_img(hero["scene"], 960, 384, col_w, 92 * S)
        img.paste(scene, (hx, y))
        yy = y + 92 * S + 4 * S
        yy = kicker_line(d, hx, yy, hero["kicker"], hero["chip"], col_w)
        f_h = font(SERIF, 17)
        yy = para(d, hx, yy + 1 * S, hero["headline"], f_h, INK, col_w, 20 * S)
        yy = para(d, hx, yy + 2 * S, hero["body"], font(SANS, 11.5), INK, col_w, 14.5 * S)
        hx += col_w + 6 * S
    nx = hx
    d.rectangle([nx, y, nx + col_w, y + hero_h], fill=DARKNAVY)
    d.text((nx + 10 * S, y + 8 * S), "THE DAY IN NUMBERS", font=font(SANS_B, 12.5),
           fill=GOLDLT)
    d.line([nx + 10 * S, y + 26 * S, nx + col_w - 10 * S, y + 26 * S], fill=GOLD, width=2 * S)
    ny = y + 32 * S
    for num, lab in NUMBERS:
        d.text((nx + 10 * S, ny), num, font=font(SANS_B, 16), fill=GOLDLT)
        ny = para(d, nx + 10 * S, ny + 19 * S, lab, font(SANS, 11), (225, 230, 240),
                  col_w - 20 * S, 13 * S)
        ny += 3 * S
        if (num, lab) != NUMBERS[-1]:
            d.line([nx + 10 * S, ny, nx + col_w - 10 * S, ny], fill=(60, 75, 110), width=1 * S)
            ny += 3 * S
    y += hero_h + 6 * S
    d.line([x0, y, x1, y], fill=RULE, width=1 * S)
    y += 5 * S

    # cards: 5 x 2
    card_w = int((cw - 4 * 6 * S) / 5)
    card_h = 144 * S
    for row in range(2):
        cy = y + row * (card_h + 6 * S)
        for col in range(5):
            card = CARDS[row * 5 + col]
            cxx = x0 + col * (card_w + 6 * S)
            scene = scene_img(CARD_SCENES[row * 5 + col], 760, 224, card_w, 52 * S)
            img.paste(scene, (cxx, cy))
            yy = cy + 52 * S + 3 * S
            yy = kicker_line(d, cxx, yy, card["kicker"], card["chip"], card_w)
            f_ch = font(SERIF, 13.5)
            yy = para(d, cxx, yy, card["headline"], f_ch, INK, card_w, 15.5 * S)
            para(d, cxx, yy + 1 * S, card["body"], font(SANS, 10.5), INK, card_w, 13 * S)
    y += 2 * card_h + 6 * S + 5 * S
    d.line([x0, y, x1, y], fill=RULE, width=1 * S)
    y += 4 * S

    # ALSO header
    f_also = font(SANS_B, 13)
    d.text((x0, y), "ALSO ON SATURDAY 28 NOVEMBER: 25 MORE STORIES, BY REGION",
           font=f_also, fill=INK)
    y += 19 * S

    # ALSO items, two columns, one line each
    f_item = font(SANS, 10)
    f_num = font(SANS_B, 10)
    col2_w = int((cw - 10 * S) / 2)
    for i, (n, text) in enumerate(ALSO):
        col = 0 if i < 13 else 1
        r = i if i < 13 else i - 13
        ix = x0 + col * (col2_w + 10 * S)
        iy = y + r * 13 * S
        d.text((ix, iy), "%d" % n, font=f_num, fill=RED)
        d.text((ix + 16 * S, iy), text, font=f_item, fill=INK)
    y += 13 * 13 * S + 4 * S
    d.line([x0, y, x1, y], fill=RULE, width=1 * S)
    y += 5 * S

    # bottom row: map left, DATE CHECK right
    map_w = 330 * S
    map_h = 74 * S
    draw_map(d, x0, y, map_w, map_h)
    dx = x0 + map_w + 10 * S
    dw2 = x1 - dx
    d.text((dx, y), "DATE CHECK", font=font(SANS_B, 11), fill=RED)
    para(d, dx, y + 15 * S, DATE_CHECK, font(SANS, 10), INK, dw2, 13 * S)
    y += map_h + 5 * S
    d.line([x0, y, x1, y], fill=INK, width=2 * S)
    y += 4 * S

    # footer
    y = para(d, x0, y, HOW_SURE, font(SANS, 9.5), INK, cw, 12.5 * S)
    y = para(d, x0, y + 1 * S, SOURCES, font(SANS, 9.5), (70, 70, 70), cw, 12.5 * S)
    print("final y (2x px):", y, "canvas H:", H)

    out = img.resize((1024, 1024), Image.LANCZOS)
    return out


if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    build().save(target, optimize=True)
    print("wrote", target)
