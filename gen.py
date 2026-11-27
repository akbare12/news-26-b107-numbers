"""Build entry.png for make.fun news-image-20261126 (b107, numbers, layout V103).

Renders a 1024x1024 newspaper front page for Thursday 26 November 2026:
masthead, DATE CHECK, ALSO strip (37 items, 3 columns), hero 1 full-width,
heroes 2+3 side by side, 10 cards (5x2), world map + timeline, footer.
Every text box is asserted inside its container; every card deck is asserted
to wrap with zero words lost; every map dot is asserted on land.
"""
import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (248, 245, 238)
INK = (26, 26, 26)
NAVY = (20, 50, 79)
RED = (179, 38, 30)
GOLD = (180, 140, 20)
TEAL = (15, 118, 110)
LIGHT = (255, 243, 196)
CARD_BG = (255, 255, 255)
RULE = (26, 26, 26)
SEA = (198, 222, 235)
LAND = (226, 214, 178)
LAND_EDGE = (120, 105, 70)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    """Wrap text to max_w; assert no word is lost in the wrap."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    assert " ".join(lines).split() == words, "wrap lost words: %r" % text
    return lines


def draw_lines(draw, lines, x, y, f, leading, fill, box):
    """Draw lines inside box (x0, y0, x1, y1); assert every line fits."""
    bx0, by0, bx1, by1 = box
    cy = y
    for ln in lines:
        lw = text_w(draw, ln, f)
        assert x + lw <= bx1 + 0.5, "line overflows box right: %r" % ln
        assert x >= bx0 - 0.5 and cy >= by0 - 0.5, "line outside box top/left"
        assert cy + f.size <= by1 + 0.5, "line overflows box bottom: %r" % ln
        draw.text((x, cy), ln, font=f, fill=fill)
        cy += leading
    return cy


def block(draw, text, f, leading, x, y, max_w, box, fill=INK):
    lines = wrap(draw, text, f, max_w)
    return draw_lines(draw, lines, x, y, f, leading, fill, box), lines


def fit_size(draw, text, fpath, start, minimum, max_w):
    """Largest font size >= minimum at which text fits max_w."""
    size = start
    while size > minimum:
        f = font(fpath, size)
        if text_w(draw, text, f) <= max_w:
            return f
        size -= 1
    f = font(fpath, minimum)
    assert text_w(draw, text, f) <= max_w, "text cannot fit: %r" % text
    return f


def point_in_polygon(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (
            px < (xj - xi) * (py - yi) / (yj - yi) + xi
        ):
            inside = not inside
        j = i
    return inside


def land_spot(tx, ty, poly, max_r=48):
    """Nearest point to (tx, ty) that lies on the polygon (spiral search)."""
    if point_in_polygon(tx, ty, poly):
        return (tx, ty)
    r = 2
    while r <= max_r:
        for dx in range(-r, r + 1, 2):
            for dy in (-r, r):
                if point_in_polygon(tx + dx, ty + dy, poly):
                    return (tx + dx, ty + dy)
        for dy in range(-r + 2, r - 1, 2):
            for dx in (-r, r):
                if point_in_polygon(tx + dx, ty + dy, poly):
                    return (tx + dx, ty + dy)
        r += 2
    raise AssertionError("no land near (%d, %d)" % (tx, ty))


def rect_dist(px, py, rect):
    rx0, ry0, rx1, ry1 = rect
    dx = max(rx0 - px, 0, px - rx1)
    dy = max(ry0 - py, 0, py - ry1)
    return math.hypot(dx, dy)


# ---------------------------------------------------------------- data
HERO1 = {
    "kicker": "UNITED STATES  ·  THANKSGIVING  [C]",
    "headline": "MACY'S 100TH PARADE POSTPONED — FIRST TIME EVER FOR WEATHER",
    "dek": "The centenary Thanksgiving parade in New York is pushed to Saturday "
           "as a huge East Coast storm brings gusts of 60 mph.",
    "why": "WHY IT MATTERS: The most-watched US parade, 100 years old, has "
           "never before been postponed for weather.",
    "stats": "100TH EDITION  ·  GUSTS 60 MPH  ·  RESCHEDULED SAT 28 NOV 08:30 ET",
}
HERO2 = {
    "kicker": "STRAIT OF HORMUZ  [CL]",
    "headline": "IRGC CLAIMS TWO TANKERS HIT BY MINES",
    "dek": "Tehran claims a supertanker with over 2 million barrels was "
           "among two tankers hit near Khasab. Unverified.",
    "why": "WHY IT MATTERS: It widens the Iran war to the world's busiest "
           "oil chokepoint.",
    "stats": "2M BARRELS  ·  CLAIM UNVERIFIED",
}
HERO3 = {
    "kicker": "GLOBAL MARKETS  [C]",
    "headline": "TRUMP TARIFF SALVO SPARKS GLOBAL REBOUND",
    "dek": "European and Asian shares rise as the new US tariffs on 14 "
           "partners are judged milder than feared.",
    "why": "WHY IT MATTERS: The verdict tempers the year's biggest trade "
           "shock — the duties will not stack.",
    "stats": "STOXX +1.6%  ·  14 PARTNERS  ·  CHINA 20%",
}

CARDS = [
    {"region": "GAZA — LEVANT", "tag": "[C]",
     "headline": "Israel strike kills Hamas education chief",
     "dek": "Khaled Abu Nada and his wife die in a Deir al-Balah flat; "
            "9 killed overnight.",
     "stat": "9 KILLED"},
    {"region": "KYIV — E. EUROPE", "tag": "[C]",
     "headline": "Russian missile hits Kyiv mall; 7 hurt",
     "dek": "Ballistic strike on a Desnianskyi mall amid 113 drones; "
            "2 seriously hurt.",
     "stat": "113 DRONES"},
    {"region": "BOGOR — SE ASIA", "tag": "[C]",
     "headline": "Flooded illegal gold mine kills 13",
     "dek": "Bogor mine flood leaves 13 dead and 13 missing, "
            "~100 m underground.",
     "stat": "13 DEAD · 13 MISSING"},
    {"region": "NETANYAHU — LEVANT", "tag": "[C]",
     "headline": "Judge urges bribery charge dropped",
     "dek": "Court suggests prosecutors drop Case 4000, the only "
            "bribery count.",
     "stat": "CASE 4000"},
    {"region": "N. KOREA — EAST ASIA", "tag": "[C]",
     "headline": "Kim pushes tactical nukes on tour",
     "dek": "Kim Jong Un visits a nuclear-material plant and calls for "
            "wider tactical use.",
     "stat": "TACTICAL NUKES"},
    {"region": "SPACEX — N. AMERICA", "tag": "[C]",
     "headline": "FCC clears 1m SpaceX orbital data satellites",
     "dek": "Starmind approval, given 25 Nov and reported 26 Nov, is a "
            "first for orbit.",
     "stat": "1,000,000 SATS"},
    {"region": "UK — W. EUROPE", "tag": "[C]",
     "headline": "UK net migration falls to 77,000",
     "dek": "Lowest since 1997 outside the pandemic, in the year to "
            "June 2026.",
     "stat": "77,000"},
    {"region": "RUSSIA — E. EUROPE", "tag": "[C]",
     "headline": "Record military budget approved",
     "dek": "Russia approves its largest military budget since the "
            "Soviet era.",
     "stat": "RECORD BUDGET"},
    {"region": "BANGKOK — SE ASIA", "tag": "[C]",
     "headline": "Bangkok oil depot blast injures 7",
     "dek": "Explosion at a Bangkok oil depot prompts evacuations; "
            "fire out in ~30 min.",
     "stat": "7 INJURED"},
    {"region": "GERMANY — W. EUROPE", "tag": "[C]",
     "headline": "Two held over plot to attack synagogue",
     "dek": "Iraqi suspects arrested in Cologne and Heidelberg; raids "
            "carried out.",
     "stat": "2 ARRESTED"},
]

ALSO = [
    "[C] Eisenkot seals first Israel coalition deal",
    "[C] Merz warns Russia aims beyond Ukraine",
    "[C] UK on alert over drone threat to airbases",
    "[C] Norse Atlantic halts flights, warns of collapse",
    "[C] Poundland in administration; 11,000 jobs at risk",
    "[C] Malaysia sues Google for $146m over content",
    "[C] Kenya court halts US-backed Ebola facility",
    "[C] Belarus offers to fly Zelensky to Moscow; he refuses",
    "[C] Kushner calls Putin 'grandmaster of politics'",
    "[C] Estonia decides to close its border",
    "[C] Copernicus: longest stretch above 2°C warming",
    "[C] Nvidia halts AI server shipments to 4 countries",
    "[C] US Bitcoin funds hit record $4.94bn",
    "[C] Philadelphia Thanksgiving parade cancelled",
    "[C] Jazan refinery hit; one worker killed",
    "[C] Guinea-Bissau delays elections to 2028",
    "[CL] Saudi defences down 2 missiles for Riyadh, 25 Nov",
    "[C] Ukraine drones hit Savasleyka; 5 jets damaged",
    "[C] Subkhankulovo pump station burns in Bashkortostan",
    "[C] Kharkiv strike kills couple, 37 and 38",
    "[C] Kryvyi Rih strikes wound 18",
    "[R] Cargo ship near Odesa reported hit",
    "[C] Gold $3,572/oz, down 0.2% on the day",
    "[C] Nvidia shares fall 3.91% to $149.30",
    "[C] OPEC+ to meet 29 Nov on 2027 output",
    "[C] Dollar flat at 103.71",
    "[CL] S&P 500 -0.25%, Nasdaq -0.62% Wed close, 25 Nov",
    "[C] UN rights chief warns of atrocity risk in Gaza",
    "[C] US markets shut for Thanksgiving Day",
    "[C] NWS wind warning for NYC from 10:00 Thu",
    "[C] Bears beat Lions 39-35 in Thanksgiving NFL",
    "[C] Mayor Mamdani to miss Saturday parade",
    "[C] ECB picks Spain's de Cos as next president",
    "[C] Spain to hold snap election Sun 29 Nov",
    "[C] Bank of Korea lifts key rate to 3.25%",
    "[C] Eagles beat Cowboys 39-38",
    "[C] Bills beat Chiefs 13-10",
]

TIMELINE = [
    ("NIGHT", "Gaza strike kills 9 overnight"),
    ("EARLY", "Kyiv mall hit; 7 wounded"),
    ("MORNING", "European shares rebound"),
    ("MIDDAY", "UK migration 77,000"),
    ("AFTERNOON", "IRGC mine claim"),
    ("EVENING", "Kim tours nuclear plant"),
]

# Schematic world polygons (canvas coords) and region dots.
POLY_NA = [(28, 868), (40, 852), (70, 848), (105, 850), (128, 860),
           (132, 878), (118, 892), (100, 900), (88, 912), (70, 918),
           (48, 912), (32, 895)]
POLY_SA = [(95, 920), (115, 918), (135, 928), (140, 945), (128, 962),
           (108, 962), (96, 945), (90, 930)]
POLY_EU = [(180, 858), (195, 848), (215, 846), (235, 850), (242, 860),
           (232, 872), (210, 876), (190, 872), (182, 866)]
POLY_AF = [(188, 882), (210, 880), (238, 884), (244, 900), (238, 925),
           (228, 950), (210, 962), (196, 950), (188, 925), (184, 900)]
POLY_ME = [(242, 868), (262, 862), (288, 866), (296, 878), (288, 892),
           (262, 898), (246, 890), (240, 878)]
POLY_AS = [(296, 862), (330, 848), (370, 850), (396, 862), (392, 885),
           (368, 898), (352, 908), (345, 928), (338, 948), (322, 950),
           (312, 935), (305, 912), (296, 890)]
POLY_OC = [(352, 938), (375, 934), (392, 942), (388, 956), (365, 960),
           (352, 950)]

# (label, count, colour, target dot, polygon it must sit on)
REGIONS = [
    ("North America", 11, (179, 38, 30), (75, 880), POLY_NA),
    ("Western Europe", 6, (29, 78, 216), (195, 862), POLY_EU),
    ("Eastern Europe", 10, (124, 58, 237), (236, 854), POLY_EU),
    ("Gulf", 5, (180, 83, 9), (285, 875), POLY_ME),
    ("Levant", 4, (15, 118, 110), (248, 895), POLY_ME),
    ("East Asia", 2, (190, 24, 93), (340, 868), POLY_AS),
    ("Southeast Asia", 3, (21, 128, 61), (330, 915), POLY_AS),
    ("Africa", 1, (162, 98, 7), (215, 925), POLY_AF),
    ("Global Markets", 6, (71, 85, 105), None, None),
    ("Global Climate & Space", 2, (14, 116, 144), None, None),
]

DATE_LINE1 = ("DATE CHECK — Every story below happened, or was first "
              "reported, on Thursday 26 November 2026.")
DATE_LINE2 = ("Left out — not 26 Nov: COP31 collapse 22 Nov · Shenzhou-24 "
              "25 Nov · Cairo tanker 31 dead 25 Nov · Cartagena hostages "
              "25 Nov · Australia–Solomon pact 25 Nov · UK energy +26% "
              "25 Nov · Huawei verdict 24 Nov")

FOOTER1 = ("Sources: Reuters · AP · BBC · CNN · NPR · Xinhua · UKMTO · ONS "
           "· KCNA · FCC — [C] confirmed · [R] reported · [CL] claim "
           "(unverified).")
FOOTER2 = "news-image-20261126  ·  Built for make.fun  ·  akbare12/news-26-b107-numbers"


# ---------------------------------------------------------------- sections
def draw_masthead(draw):
    box = (0, 0, W, 60)
    draw.rectangle([0, 0, W, 60], fill=NAVY)
    f_title = font(F_BOLD, 40)
    title = "THE WORLD IN ONE DAY"
    tw = text_w(draw, title, f_title)
    assert tw <= W - 32, "masthead title too wide"
    draw.text(((W - tw) / 2, 6), title, font=f_title, fill=(255, 255, 255))
    f_sub = font(F_BOLD, 12)
    left = "THURSDAY 26 NOVEMBER 2026"
    right = "50 STORIES  ·  10 REGIONS"
    assert text_w(draw, left, f_sub) + text_w(draw, right, f_sub) <= W - 32
    draw.text((16, 44), left, font=f_sub, fill=(255, 214, 90))
    rw = text_w(draw, right, f_sub)
    draw.text((W - 16 - rw, 44), right, font=f_sub, fill=(255, 214, 90))
    return box


def draw_datecheck(draw):
    box = (16, 66, 1008, 106)
    draw.rectangle(box, fill=LIGHT, outline=RULE, width=1)
    inner = (box[0] + 10, box[1] + 4, box[2] - 10, box[3] - 4)
    f1 = font(F_BOLD, 13)
    assert text_w(draw, DATE_LINE1, f1) <= inner[2] - inner[0], "date line 1 too wide"
    draw.text((inner[0], inner[1]), DATE_LINE1, font=f1, fill=INK)
    f2 = fit_size(draw, DATE_LINE2, F_REG, 12, 9, inner[2] - inner[0])
    draw.text((inner[0], inner[1] + 19), DATE_LINE2, font=f2, fill=INK)
    return box


def draw_also(draw):
    assert len(ALSO) == 37, "ALSO must hold 37 items, got %d" % len(ALSO)
    head_y = 112
    f_head = font(F_BOLD, 13)
    head = "ALSO TODAY — 37 MORE STORIES"
    draw.text((16, head_y), head, font=f_head, fill=NAVY)
    draw.line([(16, head_y + 16), (1008, head_y + 16)], fill=RULE, width=1)
    f_item = font(F_REG, 9)
    col_w = 317
    cols_x = [16, 343, 670]
    per_col = [13, 12, 12]
    assert sum(per_col) == 37
    top = 132
    row_h = 11
    idx = 0
    for ci, count in enumerate(per_col):
        x = cols_x[ci]
        for r in range(count):
            item = ALSO[idx]
            iw = text_w(draw, item, f_item)
            assert iw <= col_w, "ALSO item too wide (%d px): %r" % (iw, item)
            y = top + r * row_h
            assert y + 9 <= 281, "ALSO row outside its band"
            draw.text((x, y), item, font=f_item, fill=INK)
            idx += 1
    assert idx == 37
    return (16, head_y, 1008, top + 13 * row_h)


def draw_balloon_art(draw, box):
    """Macy's balloon over a Manhattan street, all inside box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(189, 214, 235))
    # buildings
    for bx, bw, bh in [(x0 + 8, 34, 52), (x0 + 48, 26, 70), (x0 + 80, 30, 58),
                       (x0 + 116, 26, 74), (x0 + 148, 30, 62), (x0 + 184, 26, 66),
                       (x0 + 216, 30, 56), (x0 + 252, 26, 68), (x0 + 284, 30, 60)]:
        assert bx + bw <= x1 - 4 and y1 - bh >= y0 + 4
        draw.rectangle([bx, y1 - bh, bx + bw, y1], fill=(90, 105, 125))
        for wy in range(y1 - bh + 8, y1 - 6, 12):
            for wx in range(bx + 5, bx + bw - 5, 10):
                draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 230, 120))
    # balloon: big striped ellipse with ropes + basket
    cx = (x0 + x1) // 2
    cy = y0 + 52
    rx, ry = 92, 42
    assert cx - rx >= x0 + 4 and cx + rx <= x1 - 4 and cy - ry >= y0 + 4
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(179, 38, 30),
                 outline=(120, 20, 16), width=2)
    for k in range(-2, 3):
        sx = cx + k * 34
        draw.arc([sx - 12, cy - ry, sx + 12, cy + ry], 270, 90,
                 fill=(255, 255, 255), width=6)
    draw.line([(cx - 60, cy + 30), (cx - 22, cy + 62)], fill=INK, width=2)
    draw.line([(cx + 60, cy + 30), (cx + 22, cy + 62)], fill=INK, width=2)
    draw.rectangle([cx - 22, cy + 62, cx + 22, cy + 78], fill=(120, 72, 20),
                   outline=INK, width=1)
    f_b = font(F_BOLD, 20)
    badge = "100TH"
    bw = text_w(draw, badge, f_b)
    draw.ellipse([cx - 34, cy - 14, cx + 34, cy + 14], fill=(255, 214, 90),
                 outline=INK, width=1)
    draw.text((cx - bw / 2, cy - 11), badge, font=f_b, fill=INK)
    # wind streaks
    for wy in (y0 + 16, y0 + 26, y0 + 118):
        draw.line([(x0 + 10, wy), (x0 + 70, wy)], fill=(255, 255, 255), width=2)
        draw.line([(x1 - 70, wy + 6), (x1 - 10, wy + 6)], fill=(255, 255, 255), width=2)


def draw_tanker_art(draw, box):
    """Burning tanker at sea with a mine, all inside box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(189, 214, 235))
    sea_y = y0 + 88
    draw.rectangle([x0, sea_y, x1, y1], fill=(38, 84, 124))
    for wx in range(x0 + 6, x1 - 10, 18):
        draw.arc([wx, sea_y + 6, wx + 14, sea_y + 16], 0, 180,
                 fill=(255, 255, 255), width=2)
    # tanker hull + deck
    hx0, hx1 = x0 + 10, x1 - 14
    hy0, hy1 = sea_y - 22, sea_y + 8
    draw.rectangle([hx0, hy0, hx1, hy1], fill=(140, 30, 24), outline=INK, width=1)
    draw.rectangle([hx0 + 8, hy0 - 12, hx0 + 34, hy0], fill=(230, 230, 230),
                   outline=INK, width=1)
    draw.rectangle([hx0 + 44, hy0 - 9, hx1 - 40, hy0], fill=(255, 214, 90),
                   outline=INK, width=1)
    # smoke + flame
    fx = (hx0 + hx1) // 2
    draw.polygon([(fx - 14, hy0 - 9), (fx, hy0 - 30), (fx + 14, hy0 - 9)],
                 fill=(255, 140, 0))
    draw.polygon([(fx - 7, hy0 - 9), (fx, hy0 - 21), (fx + 7, hy0 - 9)],
                 fill=(255, 220, 0))
    for k, (sx, sy, sr) in enumerate([(fx - 26, hy0 - 30, 7), (fx - 10, hy0 - 38, 8),
                                      (fx + 12, hy0 - 33, 7)]):
        assert y0 + 4 <= sy - sr and sx - sr >= x0 + 4 and sx + sr <= x1 - 4
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(90, 90, 90))
    # spiked mine in the water
    mx, my, mr = x1 - 30, sea_y + 18, 8
    assert mx - mr - 6 >= x0 and my + mr + 6 <= y1
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        draw.line([(mx, my), (mx + (mr + 6) * math.cos(rad),
                               my + (mr + 6) * math.sin(rad))],
                  fill=INK, width=2)
    draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=INK)


def draw_chart_art(draw, box):
    """Rising market chart with bars, all inside box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(255, 255, 255))
    base = y1 - 18
    assert base <= y1 - 4
    bars = [22, 30, 26, 38, 34, 48, 58]
    bw = (x1 - x0 - 20) // len(bars)
    for i, bh in enumerate(bars):
        bx = x0 + 10 + i * bw
        assert bx + bw - 4 <= x1 - 4
        draw.rectangle([bx, base - bh, bx + bw - 4, base], fill=(21, 128, 61))
    pts = [(x0 + 10 + i * bw + (bw - 4) // 2, base - bh - 8)
           for i, bh in enumerate(bars)]
    draw.line(pts, fill=RED, width=3, joint="curve")
    ex, ey = pts[-1]
    draw.polygon([(ex - 7, ey + 2), (ex + 9, ey - 8), (ex + 1, ey + 8)],
                 fill=RED)
    draw.line([(x0 + 6, base), (x1 - 6, base)], fill=INK, width=1)
    f_c = font(F_BOLD, 13)
    lab = "+1.6%"
    lw = text_w(draw, lab, f_c)
    assert x0 + 6 + lw <= x1 - 6
    draw.text((x0 + 6, y0 + 6), lab, font=f_c, fill=(21, 128, 61))


def draw_hero1(draw):
    box = (16, 283, 1008, 433)
    draw.rectangle(box, fill=CARD_BG, outline=RULE, width=1)
    tx, ty = 28, box[1] + 10
    text_right = 660
    art = (676, box[1] + 10, 996, box[3] - 10)
    assert text_right + 8 <= art[0], "hero 1 text touches art"
    inner = (tx, ty, text_right, box[3] - 8)
    f_k = font(F_BOLD, 11)
    draw.text((tx, ty), HERO1["kicker"], font=f_k, fill=RED)
    f_h = font(F_BOLD, 20)
    y, _ = block(draw, HERO1["headline"], f_h, 22, tx, ty + 14,
                 text_right - tx, inner)
    f_d = font(F_REG, 12)
    y, _ = block(draw, HERO1["dek"], f_d, 14, tx, y + 3,
                 text_right - tx, inner)
    f_w = font(F_REG, 11)
    y, _ = block(draw, HERO1["why"], f_w, 13, tx, y + 3,
                 text_right - tx, inner)
    f_s = font(F_BOLD, 12)
    sw = text_w(draw, HERO1["stats"], f_s)
    assert tx + sw <= text_right, "hero 1 stats too wide"
    draw.text((tx, y + 2), HERO1["stats"], font=f_s, fill=NAVY)
    assert y + 2 + 12 <= box[3] - 8, "hero 1 text overflows"
    draw_balloon_art(draw, art)
    return box


def draw_hero_side(draw, hero, box, art_fn):
    draw.rectangle(box, fill=CARD_BG, outline=RULE, width=1)
    tx, ty = box[0] + 12, box[1] + 8
    art_w = 132
    art = (box[2] - 12 - art_w, box[1] + 8, box[2] - 12, box[3] - 8)
    text_right = art[0] - 8
    assert tx + 40 <= text_right, "side hero text column too narrow"
    inner = (tx, ty, text_right, box[3] - 8)
    f_k = font(F_BOLD, 10)
    draw.text((tx, ty), hero["kicker"], font=f_k, fill=RED)
    f_h = font(F_BOLD, 17)
    y, hlines = block(draw, hero["headline"], f_h, 19, tx, ty + 16,
                      text_right - tx, inner)
    assert len(hlines) <= 2, "side hero headline wraps past 2 lines"
    f_d = font(F_REG, 11)
    y, dlines = block(draw, hero["dek"], f_d, 13, tx, y + 2,
                      text_right - tx, inner)
    assert len(dlines) <= 3, "side hero dek wraps past 3 lines"
    f_w = font(F_REG, 10)
    y, wlines = block(draw, hero["why"], f_w, 12, tx, y + 2,
                      text_right - tx, inner)
    assert len(wlines) <= 2, "side hero WHY wraps past 2 lines"
    f_s = font(F_BOLD, 11)
    sw = text_w(draw, hero["stats"], f_s)
    assert tx + sw <= text_right, "side hero stats too wide"
    draw.text((tx, y + 2), hero["stats"], font=f_s, fill=NAVY)
    assert y + 2 + 11 <= box[3] - 8, "side hero text overflows"
    art_fn(draw, art)
    return box


def draw_cards(draw):
    assert len(CARDS) == 10, "cards must be 10, got %d" % len(CARDS)
    cw, ch, gap = 192, 110, 8
    rows_y = [589, 707]
    for i, card in enumerate(CARDS):
        row, col = divmod(i, 5)
        x0 = 16 + col * (cw + gap)
        y0 = rows_y[row]
        box = (x0, y0, x0 + cw, y0 + ch)
        draw.rectangle(box, fill=CARD_BG, outline=RULE, width=1)
        ix = x0 + 8
        iw = cw - 16
        inner = (ix, y0 + 6, x0 + cw - 8, y0 + ch - 6)
        f_r = font(F_BOLD, 10)
        reg = "%s %s" % (card["region"], card["tag"])
        assert text_w(draw, reg, f_r) <= iw, "card region line too wide: %r" % reg
        draw.text((ix, y0 + 6), reg, font=f_r, fill=RED)
        f_h = font(F_BOLD, 13)
        y, hlines = block(draw, card["headline"], f_h, 16, ix, y0 + 22, iw, inner)
        assert len(hlines) <= 2, "card headline wraps past 2 lines: %r" % card["headline"]
        f_d = font(F_REG, 10)
        y, dlines = block(draw, card["dek"], f_d, 12, ix, y + 2, iw, inner)
        assert len(dlines) <= 3, "card dek wraps past 3 lines: %r" % card["dek"]
        assert y <= y0 + ch - 18, "card dek leaves no room for stat badge"
        f_s = font(F_BOLD, 10)
        sw = text_w(draw, card["stat"], f_s)
        assert sw + 12 <= iw, "card stat too wide: %r" % card["stat"]
        by = y0 + ch - 18
        draw.rectangle([ix, by, ix + sw + 12, by + 13], fill=NAVY)
        draw.text((ix + 6, by + 1), card["stat"], font=f_s, fill=(255, 255, 255))
        assert by + 13 <= y0 + ch - 4, "card stat badge outside card"
    return (16, 589, 1008, 817)


def draw_map(draw):
    box = (16, 825, 600, 977)
    draw.rectangle(box, fill=CARD_BG, outline=RULE, width=1)
    # Land polygons first; the header is drawn AFTER them (rule).
    polys = [POLY_NA, POLY_SA, POLY_EU, POLY_AF, POLY_ME, POLY_AS, POLY_OC]
    for poly in polys:
        for (px, py) in poly:
            assert box[0] + 2 <= px <= box[2] - 2, "map polygon x outside box"
            assert box[1] + 2 <= py <= box[3] - 2, "map polygon y outside box"
        draw.polygon(poly, fill=LAND, outline=LAND_EDGE)
    draw.rectangle([22, 846, 400, 970], outline=SEA, width=1)
    # Region dots: all on land, >= 38 px apart centre to centre.
    dots = []
    for (name, count, colour, target, poly) in REGIONS:
        if target is None:
            continue
        spot = land_spot(target[0], target[1], poly)
        dots.append((name, colour, spot))
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            d = math.hypot(dots[i][2][0] - dots[j][2][0],
                           dots[i][2][1] - dots[j][2][1])
            assert d >= 38, "map dots too close: %s vs %s (%.1f px)" % (
                dots[i][0], dots[j][0], d)
    for (name, colour, (cx, cy)) in dots:
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=colour,
                     outline=INK, width=2)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))
    # Header AFTER the polygons.
    f_h = font(F_BOLD, 11)
    header = "WHERE THE NEWS HAPPENED — 10 REGIONS"
    hx, hy = 22, 831
    assert text_w(draw, header, f_h) <= 380
    draw.text((hx, hy), header, font=f_h, fill=NAVY)
    header_bottom = hy + 11
    # Legend rows on the right; each row is a label box.
    f_l = font(F_REG, 10)
    f_lb = font(F_BOLD, 10)
    legend_x = 410
    legend_rects = []
    for i, (name, count, colour, target, poly) in enumerate(REGIONS):
        ry = 852 + i * 12
        rect = (legend_x, ry, 592, ry + 11)
        legend_rects.append(rect)
        assert ry + 11 <= 973, "legend row outside map box"
        assert ry - header_bottom >= 2, "legend row touches map header"
        if target is None:
            draw.ellipse([legend_x, ry, legend_x + 10, ry + 10],
                         outline=colour, width=2)
        else:
            draw.ellipse([legend_x, ry, legend_x + 10, ry + 10],
                         fill=colour, outline=INK, width=1)
        label = "%s — %d" % (name, count)
        assert text_w(draw, label, f_l) <= 592 - (legend_x + 16)
        draw.text((legend_x + 16, ry), label, font=f_l, fill=INK)
    for i in range(len(legend_rects)):
        for j in range(i + 1, len(legend_rects)):
            a, b = legend_rects[i], legend_rects[j]
            assert a[3] <= b[1] or b[3] <= a[1], "legend labels touch"
    # Every dot must clear every legend label box by >= 9 px from its edge.
    for (name, colour, (cx, cy)) in dots:
        for rect in legend_rects:
            assert rect_dist(cx, cy, rect) - 10 >= 9, (
                "map dot %s too close to a legend label" % name)
    return box


def draw_timeline(draw):
    box = (608, 825, 1008, 977)
    draw.rectangle(box, fill=CARD_BG, outline=RULE, width=1)
    f_h = font(F_BOLD, 11)
    header = "THE DAY IN SIX BEATS"
    draw.text((622, 831), header, font=f_h, fill=NAVY)
    line_y = 902
    x0, x1 = 628, 988
    draw.line([(x0, line_y), (x1, line_y)], fill=RULE, width=2)
    assert len(TIMELINE) == 6
    f_t = font(F_BOLD, 10)
    f_e = font(F_REG, 10)
    label_w = 100
    above_rects, below_rects = [], []
    for i, (when, what) in enumerate(TIMELINE):
        cx = x0 + i * ((x1 - x0) // 5)
        draw.ellipse([cx - 5, line_y - 5, cx + 5, line_y + 5], fill=RED,
                     outline=INK, width=1)
        lx = min(max(cx - label_w // 2, 612), 1004 - label_w)
        lines = wrap(draw, what, f_e, label_w)
        assert len(lines) <= 2, "timeline label wraps past 2 lines: %r" % what
        if i % 2 == 0:
            ly = 852
            rect = (lx, ly, lx + label_w, ly + 12 + 12 * len(lines))
            above_rects.append(rect)
            assert rect[3] <= line_y - 12, "timeline label touches its dot"
        else:
            ly = 914
            rect = (lx, ly, lx + label_w, ly + 12 + 12 * len(lines))
            below_rects.append(rect)
            assert rect[1] >= line_y + 12, "timeline label touches its dot"
        assert rect[0] >= 612 and rect[2] <= 1004, "timeline label outside box"
        assert rect[1] >= 848 and rect[3] <= 968, "timeline label outside box"
        draw.text((lx, ly), when, font=f_t, fill=RED)
        draw_lines(draw, lines, lx, ly + 12, f_e, 12, INK,
                   (lx, ly + 12, lx + label_w, rect[3]))
    for group in (above_rects, below_rects):
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                assert a[2] + 2 <= b[0] or b[2] + 2 <= a[0], (
                    "timeline labels overlap: %r vs %r" % (a, b))
    return box


def draw_footer(draw):
    f_f = font(F_REG, 10)
    assert text_w(draw, FOOTER1, f_f) <= 992, "footer line 1 too wide"
    assert text_w(draw, FOOTER2, f_f) <= 992, "footer line 2 too wide"
    draw.text((16, 985), FOOTER1, font=f_f, fill=INK)
    draw.text((16, 1001), FOOTER2, font=f_f, fill=INK)
    return (16, 985, 1008, 1013)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    boxes = []
    boxes.append(draw_masthead(draw))
    boxes.append(draw_datecheck(draw))
    boxes.append(draw_also(draw))
    boxes.append(draw_hero1(draw))
    boxes.append(draw_hero_side(draw, HERO2, (16, 441, 507, 581),
                                draw_tanker_art))
    boxes.append(draw_hero_side(draw, HERO3, (517, 441, 1008, 581),
                                draw_chart_art))
    boxes.append(draw_cards(draw))
    boxes.append(draw_map(draw))
    boxes.append(draw_timeline(draw))
    boxes.append(draw_footer(draw))
    for (x0, y0, x1, y1) in boxes:
        assert 0 <= x0 and 0 <= y0 and x1 <= W and y1 <= H, "section outside canvas"
    img.save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("entry.png bytes=%d sha256=%s" % (
        len(data), hashlib.sha256(data).hexdigest()))
    print("dimensions=%dx%d stories=50 regions=10" % (W, H))
    assert len(data) <= 1048576, "entry.png over 1 MiB"
    assert W <= 1024 and H <= 1024


if __name__ == "__main__":
    main()
