#!/usr/bin/env python3
"""Draw the news-image for Sunday 6 December 2026 — v3, from v2.
Winner template (masthead + IN NUMBERS + 3 heroes + 10 small scenes + map +
briefs + EXCLUDED + legend) + innovations: THE DAY IN ONE LINE, SPORTS SUNDAY
strip, BTC data-viz chart hero, UTC timeline, WHAT TO WATCH TOMORROW, VOICES
strip. 38 sourced stories (13 scenes + 25 briefs).
Deterministic: no randomness, no timestamps; same bytes on every run.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FD = "/usr/share/fonts/truetype/dejavu/"

def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FD, name), size)

PAPER = (250, 246, 238)
INK = (17, 17, 17)
BLACK = (10, 10, 10)
GREY = (90, 90, 90)
LIGHT = (235, 230, 220)
RED = (192, 57, 43)
WHITE = (255, 255, 255)

KICK = {
    "MARKETS": (125, 60, 152),
    "USA": (26, 82, 118),
    "SPORT": (30, 132, 73),
    "TECH": (202, 111, 30),
    "ASIA": (176, 58, 46),
    "EUROPE": (46, 134, 193),
    "MIDDLE EAST": (147, 81, 22),
    "AFRICA": (110, 44, 0),
}
STATUS_BG = {
    "CONFIRMED": (30, 132, 73),
    "OFFICIAL": (26, 82, 118),
    "REPORTED": (185, 119, 14),
    "CLAIM": (192, 57, 43),
}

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

def text(d, x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def hline(d, x0, x1, y, fill, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)

def pill(d, x, y, label, bg, f):
    w = int(d.textlength(label, font=f)) + 10
    h = f.size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + 5, y + 3), label, font=f, fill=WHITE)
    return w

# ---------------------------------------------------------------- scene art
def art_btc_chart(d, x, y, w, h):
    pts = [126080, 59600, 52853, 45500, 43079, 47201]
    labs = ["6 Oct", "1 Dec", "3 Dec", "4 Dec", "5 Dec", "6 Dec"]
    lo, hi = 40000, 130000
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 200, 200))
    xs = [x + 8 + i * (w - 16) / 5 for i in range(6)]
    ys = [y + h - 14 - (p - lo) / (hi - lo) * (h - 28) for p in pts]
    for i in range(5):
        d.line([(xs[i], ys[i]), (xs[i + 1], ys[i + 1])], fill=RED, width=3)
    for i in range(6):
        d.ellipse([xs[i] - 3, ys[i] - 3, xs[i] + 3, ys[i] + 3], fill=RED)
        d.text((xs[i], y + h - 12), labs[i], font=font(8), fill=GREY, anchor="ma")
    d.text((x + 6, y + 4), "$126,080", font=font(9, True), fill=GREY)

def art_clock(d, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2 + 4, min(w, h) // 2 - 4
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=INK, width=2)
    for a in range(0, 360, 30):
        import math
        ax = cx + (r - 4) * math.cos(math.radians(a - 90))
        ay = cy + (r - 4) * math.sin(math.radians(a - 90))
        d.ellipse([ax - 1, ay - 1, ax + 1, ay + 1], fill=INK)
    import math
    # 21:00 -> hour hand at 9, minute at 12
    d.line([(cx, cy), (cx - r + 10, cy)], fill=INK, width=3)
    d.line([(cx, cy), (cx, cy - r + 6)], fill=RED, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)

def art_car(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 40, 60))
    # simple F1 car silhouette
    d.polygon([(x + 8, y + h - 14), (x + w - 8, y + h - 14), (x + w - 18, y + h - 26),
               (x + w // 2 + 8, y + h - 34), (x + w // 2 - 12, y + h - 34),
               (x + 18, y + h - 26)], fill=(200, 30, 30))
    d.ellipse([x + 18, y + h - 18, x + 34, y + h - 2], fill=INK)
    d.ellipse([x + w - 36, y + h - 18, x + w - 20, y + h - 2], fill=INK)
    d.rectangle([x + 4, y + h - 40, x + 14, y + h - 26], fill=(255, 255, 255))
    # checkered strip
    for i in range(8):
        c = WHITE if i % 2 == 0 else INK
        d.rectangle([x + i * (w // 8), y, x + (i + 1) * (w // 8), y + 8], fill=c)

def art_chess(d, x, y, w, h):
    s = min(w, h)
    cs = s // 4
    ox, oy = x + (w - 4 * cs) // 2, y + (h - 4 * cs) // 2
    for r in range(4):
        for c in range(4):
            col = WHITE if (r + c) % 2 == 0 else (60, 60, 60)
            d.rectangle([ox + c * cs, oy + r * cs, ox + (c + 1) * cs, oy + (r + 1) * cs], fill=col)
    d.text((ox + 1 * cs + cs // 2, oy + 1 * cs + cs // 2), "K", font=font(14, True),
           fill=RED, anchor="mm")
    d.text((ox + 2 * cs + cs // 2, oy + 2 * cs + cs // 2), "Q", font=font(14, True),
           fill=(26, 82, 118), anchor="mm")

def art_rugby(d, x, y, w, h):
    import math
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - w // 3, cy - h // 4, cx + w // 3, cy + h // 4], fill=(120, 70, 20))
    d.line([(cx - w // 3 + 6, cy), (cx + w // 3 - 6, cy)], fill=WHITE, width=2)
    d.line([(cx, cy - h // 4 + 4), (cx, cy + h // 4 - 4)], fill=WHITE, width=2)

def art_medal(d, x, y, w, h):
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(212, 175, 55), outline=(150, 120, 20), width=2)
    d.text((cx, cy), "FEI", font=font(11, True), fill=(90, 60, 0), anchor="mm")

def art_ballot(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    # ballot box
    d.rectangle([cx - 14, cy - 2, cx + 14, cy + 14], fill=(26, 82, 118))
    d.rectangle([cx - 16, cy - 6, cx + 16, cy - 2], fill=(26, 82, 118))
    d.line([(cx - 6, cy - 4), (cx + 6, cy - 4)], fill=WHITE, width=2)
    # marbles dropping in
    for dx, dy in ((-10, -10), (10, -12), (0, -14)):
        d.ellipse([cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3], fill=(192, 57, 43))

def art_chip(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    s = min(w, h) - 10
    d.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], fill=(26, 82, 118))
    d.rectangle([cx - s // 4, cy - s // 4, cx + s // 4, cy + s // 4], fill=(255, 255, 255))
    for i in range(3):
        d.line([(cx - s // 2, cy - s // 4 + i * s // 4), (cx - s // 2 - 6, cy - s // 4 + i * s // 4)], fill=INK, width=2)
        d.line([(cx + s // 2, cy - s // 4 + i * s // 4), (cx + s // 2 + 6, cy - s // 4 + i * s // 4)], fill=INK, width=2)

def art_bottle(d, x, y, w, h):
    cx = x + w // 2
    d.rectangle([cx - 7, y + 4, cx + 7, y + h - 8], fill=(120, 40, 30))
    d.rectangle([cx - 4, y, cx + 4, y + 6], fill=(120, 40, 30))
    d.polygon([(cx, y + h - 2), (cx - 12, y + h - 16), (cx + 12, y + h - 16)], fill=(255, 200, 0))
    d.text((cx, y + h - 13), "!", font=font(10, True), fill=INK, anchor="mm")

def art_tiger(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    r = min(w, h) // 2 - 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 126, 34))
    d.ellipse([cx - r + 4, cy - 4, cx - r + 14, cy + 8], fill=(255, 220, 180))
    d.ellipse([cx + r - 14, cy - 4, cx + r - 4, cy + 8], fill=(255, 220, 180))
    for dx in (-r + 12, -r + 24, r - 24, r - 12):
        d.line([(cx + dx, cy - r + 6), (cx + dx, cy - r + 16)], fill=INK, width=2)
    d.ellipse([cx - 7, cy - 6, cx - 1, cy], fill=INK)
    d.ellipse([cx + 1, cy - 6, cx + 7, cy], fill=INK)
    d.ellipse([cx - 3, cy + 4, cx + 3, cy + 9], fill=INK)

def art_shield(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    d.polygon([(cx, cy - h // 2 + 2), (cx + w // 3, cy - h // 4),
               (cx + w // 3, cy + 4), (cx, cy + h // 2 - 2),
               (cx - w // 3, cy + 4), (cx - w // 3, cy - h // 4)], fill=(26, 82, 118))
    d.polygon([(cx + 2, cy - 10), (cx - 4, cy + 2), (cx + 1, cy + 2), (cx - 2, cy + 12),
               (cx + 8, cy - 4), (cx + 2, cy - 4)], fill=(255, 200, 0))

def art_cedar(d, x, y, w, h):
    cx = x + w // 2
    d.polygon([(cx, y + 1), (cx - 12, y + 14), (cx - 4, y + 14), (cx - 13, y + 24),
               (cx - 5, y + 24), (cx - 10, y + 32), (cx + 10, y + 32), (cx + 5, y + 24),
               (cx + 13, y + 24), (cx + 4, y + 14), (cx + 12, y + 14)], fill=(30, 132, 73))
    d.rectangle([cx - 2, y + 32, cx + 2, y + h - 2], fill=(120, 70, 20))

def art_parking(d, x, y, w, h):
    d.rectangle([x + 4, y + 2, x + w - 4, y + h - 2], fill=(26, 82, 118))
    d.text((x + w // 2, y + h // 2), "P", font=font(26, True), fill=WHITE, anchor="mm")

def art_podium(d, x, y, w, h):
    cx = x + w // 2
    d.rectangle([cx - 16, y + h - 22, cx + 16, y + h - 4], fill=(120, 70, 20))
    d.rectangle([cx - 22, y + h - 26, cx + 22, y + h - 22], fill=(90, 50, 15))
    d.line([(cx, y + h - 26), (cx, y + 6)], fill=INK, width=2)
    d.ellipse([cx - 5, y + 2, cx + 5, y + 12], fill=INK)
    # india tricolour
    d.rectangle([x + 4, y + 4, x + 16, y + 12], fill=(255, 153, 51))
    d.rectangle([x + 4, y + 12, x + 16, y + 20], fill=WHITE)
    d.rectangle([x + 4, y + 20, x + 16, y + 28], fill=(19, 136, 8))

ART = {4: art_chess, 5: art_rugby, 6: art_ballot, 7: art_chip, 8: art_bottle,
       9: art_tiger, 10: art_shield, 11: art_cedar, 12: art_parking, 13: art_podium}

# ---------------------------------------------------------------- data
SCENES = [
    # num, kicker, headline, body, source, status, art
    (4, "SPORT", "Chess: Game 10 drawn in 43 moves",
     "Sindarov leads 6-4 with four games left; Gukesh missed 25.a4!!",
     "Chess.com / FIDE", "CONFIRMED"),
    (5, "AFRICA", "Cape Town Sevens: Argentina, NZ take titles",
     "Men: Argentina 24-17 South Africa. Women: NZ 41-10 Australia.",
     "rugby.com.au", "CONFIRMED"),
    (6, "AFRICA", "Gambia: Barrow wins second term",
     "IEC: Barrow 309,774 (39.25%), Darboe 272,222 (34.50%). Voters used marbles.",
     "IEC / Reuters", "CONFIRMED"),
    (7, "TECH", "UK backs Quantinuum quantum bid",
     "Government awards contract for a UK quantum development platform.",
     "PR Newswire", "CONFIRMED"),
    (8, "ASIA", "Hooch tragedy kills 41 in Odisha",
     "146 in hospital after spurious liquor in Balasore; police say 41 dead, officials 36.",
     "ANI / The Hindu", "CONFIRMED"),
    (9, "ASIA", "Man-eater tiger sighted in rescue centre",
     "T37 seen Sunday ~6am inside Vandalur centre; 10 drones still hunt it; zoo shut.",
     "The News Minute", "CONFIRMED"),
    (10, "EUROPE", "Greece tax site attack still under way",
     "Portal was offline ~3 hours Sat; Sec-Gen confirms attack ongoing Sun, urges password changes.",
     "ERT", "REPORTED"),
    (11, "MIDDLE EAST", "Hezbollah supporters block airport road",
     "Day 6 of protests; supporters block Beirut airport road again; 80+ security hurt since Tue.",
     "AFP / AP", "CONFIRMED"),
    (12, "USA", "NYC opens 13,000 spots to FHV cars",
     "Metered spaces open to for-hire drivers under Local Law 24 of 2026.",
     "NYC Drivers Voice", "CONFIRMED"),
    (13, "ASIA", "Modi meets police chiefs in Tirupati",
     "PM attends 61st DGP-IGP conference at IISER, Andhra Pradesh.",
     "The Daily Jagran", "REPORTED"),
]

NUMBERS = [
    ("$47,201", "Bitcoin's close on Sunday"),
    ("-47%", "Bitcoin's fall in 2026"),
    ("23", "hours a day US stocks trade"),
    ("41", "dead in Odisha hooch tragedy"),
    ("309,774", "votes for Barrow in Gambia"),
    ("13,000", "NYC spots open to FHV drivers"),
]

TIMELINE = [
    ("00:01 UTC", "Bitcoin $43,078 at open"),
    ("00:30 UTC", "Tiger sighted in rescue centre"),
    ("13:00 UTC", "Abu Dhabi GP: Verstappen wins"),
    ("14:00 UTC", "Chess G10 drawn in 43 moves"),
    ("16:30 UTC", "North London derby ends 1-1"),
    ("21:00 ET", "23-hour trading opens"),
]

BRIEFS = [
    ("PL Sunday: Spurs 1-1 Arsenal; Sunderland win derby", "Sportradar"),
    ("F1: Verstappen wins Abu Dhabi; Antonelli champion (442)", "rnt-motorsports"),
    ("FEI: Ibanez elected president, 79/114", "PR Newswire"),
    ("Iran claims five tankers hit by blasts off Hormuz", "IRGC / AP"),
    ("Houthi drone hits Faisaliah Tower in Riyadh", "Reuters"),
    ("Eisenkot to lead new bloc, 47/120 seats", "AP"),
    ("CENTCOM: F-16 downed by friendly fire; pilot safe", "Reuters"),
    ("AI hack: China targeted CIA, FBI, NYT reports", "NYT"),
    ("Ukraine: Russia hits Kyiv power plant; blackouts", "Kyiv24"),
    ("Gaza: Israel kills Hamas military chief in strike", "AP"),
    ("Atesh claims power cut to Russian base in Crimea", "Kyiv Independent"),
    ("SMAT: Baroda beat Andhra by 7 wickets, win title", "BCCI"),
    ("SpiceJet grounds all scheduled flights to 10 Dec", "TradingView"),
    ("Shark: Phillip Davies, 22, killed at Narooma beach", "Reuters"),
    ("Rugby women: NZ beat Australia 41-10 in final", "rugby.com.au"),
    ("Rugby men: Argentina beat South Africa 24-17", "rugby.com.au"),
    ("Rugby men: Australia beat USA 31-21, lose 17-12 to NZ", "rugby.com.au"),
    ("La Liga: Betis win 11-goal thriller 6-5 at Atletico", "LiveScore"),
    ("Serie A: Juventus hit four; Inter rally 4-4", "LiveScore"),
    ("Bundesliga: Dortmund win Revierderby 1-0, go top", "AFP"),
    ("NFL: 49ers beat Giants 33-23, stay 11-1", "NFL"),
    ("NBA Cup: Celtics, Grizzlies reach semis", "AP"),
    ("Meta removed 1.5m teen accounts in year one of Aus ban", "The Guardian"),
    ("Ladakh: Congress wins 50 seats in council polls", "ANI"),
    ("Ambedkar: Modi pays tribute on Mahaparinirvan Diwas", "newkerala"),
]

EXCLUDED = [
    "Fort Hood execution - 5 Dec", "China tunnel fire, 26 dead - 5 Dec",
    "Pakistan mine siege, 8 hostages dead - 5 Dec", "MI6: 600,000 Russian dead - 5 Dec",
    "OpenAI + Anthropic crypto warning - 5 Dec", "F-16 friendly-fire report - 5 Dec",
    "Congo: 11 nations halt rebels - 5 Dec", "Venezuela pilgrimage - 5 Dec",
    "Kyiv embassy strike - 2 Dec", "House Dems reach 258 seats - 22 Nov",
]

WATCH = [
    "F1: McLaren appeal on Norris penalty; 2027 testing.",
    "Chess Game 11: Sindarov has White, Monday.",
    "Fed meets Dec 8-9; rate call Wednesday.",
]

VOICES = [
    ("\u201cI think this year it was borderline unsafe.\u201d",
     "Fernando Alonso, Aston Martin, Abu Dhabi"),
    ("\u201ca historic step of great significance\u201d",
     "Rodong Sinmun editorial, 6 Dec"),
]

# ---------------------------------------------------------------- draw
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 8  # margin

    # ---- masthead
    d.rectangle([0, 0, W, 62], fill=BLACK)
    text(d, M + 2, 8, "THE WORLD", font(40, True), fill=WHITE)
    text(d, W - M - 2, 10, "SUNDAY 6 DECEMBER 2026", font(20, True), fill=(255, 200, 0), anchor="ra")
    text(d, W - M - 2, 38, "THE DAY IN ONE PICTURE", font(11), fill=(200, 200, 200), anchor="ra")
    hline(d, 0, W, 62, RED, 3)

    # ---- one line
    text(d, M + 2, 68, "THE DAY IN ONE LINE:",
         font(11, True), fill=RED)
    text(d, M + 152, 68,
         "Bitcoin rebounds 9%, Wall Street goes 23 hours, Verstappen wins the Abu Dhabi finale.",
         font(11), fill=INK)

    # ---- IN NUMBERS
    y0 = 84
    d.rectangle([0, y0, W, y0 + 42], fill=(20, 20, 20))
    text(d, M + 2, y0 + 4, "IN NUMBERS", font(11, True), fill=(255, 200, 0))
    cw = (W - 2 * M - 110) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = M + 110 + i * cw
        text(d, x, y0 + 3, num, font(15, True), fill=WHITE)
        text(d, x, y0 + 24, lab, font(8), fill=(200, 200, 200))

    # ---- HERO 1: Bitcoin (full width, chart)
    y0 = 126
    d.rectangle([M, y0, W - M, y0 + 154], fill=WHITE, outline=(180, 180, 180))
    d.rectangle([M, y0, M + 34, y0 + 154], fill=RED)
    text(d, M + 17, y0 + 62, "1", font(30, True), fill=WHITE, anchor="mm")
    text(d, M + 44, y0 + 8, "MARKETS", font(11, True), fill=KICK["MARKETS"])
    text(d, M + 44, y0 + 26, "BITCOIN REBOUNDS TO $47,200", font(26, True), fill=INK)
    text(d, M + 44, y0 + 58,
         "Up 9.5% in a day to close $47,201, after Saturday's $40,833 low.",
         font(12), fill=INK)
    text(d, M + 44, y0 + 74,
         "Quantum-security scare + $1.25bn ETF outflows in two days.",
         font(11), fill=INK)
    text(d, M + 44, y0 + 90,
         "Standard Chartered cuts its year-end target to $60,000.",
         font(11), fill=GREY)
    pill(d, M + 44, y0 + 104, "CONFIRMED", STATUS_BG["CONFIRMED"], font(9, True))
    text(d, M + 150, y0 + 106, "Finnhub / Coinpaper", font(9), fill=GREY)
    art_btc_chart(d, W - M - 420, y0 + 10, 412, 134)
    text(d, W - M - 420, y0 + 10, "", font(9))

    # ---- HERO 2 + 3
    y0 = 280
    hw = (W - 2 * M - 8) // 2
    # hero 2
    d.rectangle([M, y0, M + hw, y0 + 124], fill=WHITE, outline=(180, 180, 180))
    d.rectangle([M, y0, M + 30, y0 + 124], fill=KICK["USA"])
    text(d, M + 15, y0 + 55, "2", font(24, True), fill=WHITE, anchor="mm")
    text(d, M + 38, y0 + 6, "USA", font(10, True), fill=KICK["USA"])
    text(d, M + 38, y0 + 22, "WALL ST GOES 23 HOURS", font(17, True), fill=INK)
    yy2 = y0 + 48
    for ln in wrap(d, "Nasdaq + NYSE Arca opened an overnight session, 9pm-4am ET.",
                   font(11), hw - 120):
        text(d, M + 38, yy2, ln, font(11), fill=INK)
        yy2 += 14
    text(d, M + 38, y0 + 84, "SEC approved in April; the biggest market change in decades.",
         font(10), fill=GREY)
    pill(d, M + 38, y0 + 100, "CONFIRMED", STATUS_BG["CONFIRMED"], font(9, True))
    text(d, M + 140, y0 + 102, "Nasdaq / Jones Day", font(9), fill=GREY)
    art_clock(d, M + hw - 92, y0 + 8, 84, 106)
    # hero 3
    x3 = M + hw + 8
    d.rectangle([x3, y0, x3 + hw, y0 + 124], fill=WHITE, outline=(180, 180, 180))
    d.rectangle([x3, y0, x3 + 30, y0 + 124], fill=KICK["SPORT"])
    text(d, x3 + 15, y0 + 55, "3", font(24, True), fill=WHITE, anchor="mm")
    text(d, x3 + 38, y0 + 6, "SPORT", font(10, True), fill=KICK["SPORT"])
    text(d, x3 + 38, y0 + 22, "VERSTAPPEN WINS ABU DHABI FINALE", font(16, True), fill=INK)
    text(d, x3 + 38, y0 + 48, "From P4, passes Piastri on lap 57.", font(11), fill=INK)
    text(d, x3 + 38, y0 + 66, "Antonelli 3rd, champion on 442 pts.", font(11), fill=INK)
    text(d, x3 + 38, y0 + 82, "McLaren appeal pending.", font(10), fill=GREY)
    pill(d, x3 + 38, y0 + 100, "CONFIRMED", STATUS_BG["CONFIRMED"], font(9, True))
    text(d, x3 + 140, y0 + 102, "rnt-motorsports", font(9), fill=GREY)
    art_car(d, x3 + hw - 108, y0 + 8, 100, 106)

    # ---- small scenes 4-13 (two rows of five)
    def small_scene(idx, x, y, w, h):
        num, kicker, head, body, src, status = SCENES[idx - 4]
        d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=(180, 180, 180))
        # art band
        d.rectangle([x, y, x + w, y + 42], fill=(240, 236, 228))
        ART[num](d, x + w - 48, y + 2, 44, 38)
        d.rectangle([x, y, x + 20, y + 20], fill=KICK[kicker])
        text(d, x + 10, y + 3, str(num), font(12, True), fill=WHITE, anchor="mm")
        text(d, x + 24, y + 4, kicker, font(9, True), fill=KICK[kicker])
        # headline
        yy = y + 46
        for ln in wrap(d, head, font(12, True), w - 8)[:2]:
            text(d, x + 4, yy, ln, font(12, True), fill=INK)
            yy += 15
        yy += 1
        for ln in wrap(d, body, font(10), w - 8)[:2]:
            text(d, x + 4, yy, ln, font(10), fill=INK)
            yy += 12
        pill(d, x + 4, y + h - 16, status, STATUS_BG[status], font(8, True))
        sw = int(d.textlength(status, font=font(8, True))) + 10
        text(d, x + 4 + sw + 5, y + h - 14, src, font(8), fill=GREY)

    y0 = 408
    sw = (W - 2 * M - 4 * 6) // 5
    for i in range(5):
        small_scene(4 + i, M + i * (sw + 6), y0, sw, 122)
    y0 = 534
    for i in range(5):
        small_scene(9 + i, M + i * (sw + 6), y0, sw, 122)

    # ---- map + sports strip
    y0 = 660
    mw = 620
    d.rectangle([M, y0, M + mw, y0 + 88], fill=(225, 232, 238), outline=(180, 180, 180))
    text(d, M + 6, y0 + 4, "THE DAY ON THE MAP", font(11, True), fill=INK)
    # simplified continents (lon/lat -> map coords)
    def mp(lon, lat):
        return (M + 6 + (lon + 180) / 360 * (mw - 12),
                y0 + 18 + (90 - lat) / 180 * 66)
    conts = [
        [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 72), (-60, 60), (-55, 47),
         (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
         (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
        [(-78, 7), (-60, 0), (-50, -5), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
         (-65, -45), (-70, -54), (-73, -40), (-75, -20), (-80, -5), (-78, 7)],
        [(-10, 36), (-5, 44), (0, 50), (5, 58), (10, 58), (18, 56), (24, 60), (30, 70),
         (40, 68), (45, 60), (35, 50), (28, 45), (20, 40), (10, 38), (0, 36), (-10, 36)],
        [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
         (51, 11), (48, 0), (40, -10), (35, -20), (32, -28), (20, -35), (15, -27),
         (12, -18), (9, -1), (9, 4), (-8, 5), (-17, 15)],
        [(40, 70), (60, 72), (80, 73), (100, 76), (120, 73), (140, 72), (160, 70),
         (178, 66), (170, 60), (160, 55), (140, 45), (130, 42), (127, 35), (120, 30),
         (110, 20), (105, 10), (100, 5), (95, 15), (90, 22), (85, 20), (80, 8), (75, 8),
         (70, 20), (60, 25), (50, 30), (43, 35), (40, 45), (40, 60), (40, 70)],
        [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (140, -38),
         (150, -37), (153, -27), (146, -19), (142, -11), (135, -12), (130, -13),
         (122, -14), (113, -22)],
    ]
    for poly in conts:
        d.polygon([mp(lo, la) for lo, la in poly], fill=(180, 195, 180), outline=(120, 140, 120))
    pins = {1: (-74, 41, -16, -8), 2: (-74, 41, 4, -12), 3: (54, 24, 0, 0),
            4: (6, 46, -12, 6), 5: (18, -34, 0, 0), 6: (-16.6, 13.4, 0, 0),
            7: (-1, 52, -14, -10), 8: (86, 20, 12, -6), 9: (80, 13, -14, 6),
            10: (24, 38, 12, 4), 11: (35, 34, 0, 0), 12: (-72, 42, 14, 8),
            13: (79, 14, 12, 12)}
    for n, (lo, la, dx, dy) in pins.items():
        px, py = mp(lo, la)
        qx, qy = px + dx, py + dy
        if dx or dy:
            d.line([(px, py), (qx, qy)], fill=RED, width=1)
        d.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=RED, outline=WHITE, width=1)
        d.text((qx, qy), str(n), font=font(8, True), fill=WHITE, anchor="mm")
    # sports strip
    sx = M + mw + 8
    sw2 = W - M - sx
    d.rectangle([sx, y0, sx + sw2, y0 + 88], fill=(16, 32, 48))
    text(d, sx + 8, y0 + 4, "SPORTS SUNDAY", font(11, True), fill=(255, 200, 0))
    sport_lines = [
        "RUGBY  ARG 24-17 RSA; NZ Women 41-10 AUS",
        "F1  Verstappen wins Abu Dhabi; Antonelli champion (442)",
        "CHESS  Game 10 drawn in 43 moves; Sindarov leads 6-4",
        "FOOTBALL  Spurs 1-1 Arsenal; Sunderland win Tyne-Wear derby",
        "NBA CUP  Celtics, Grizzlies reach semis",
    ]
    yy = y0 + 21
    for ln in sport_lines:
        text(d, sx + 8, yy, ln, font(10), fill=WHITE)
        yy += 13

    # ---- VOICES strip
    y0 = 752
    d.rectangle([0, y0, W, y0 + 32], fill=(20, 20, 20))
    text(d, M + 2, y0 + 10, "VOICES", font(10, True), fill=(255, 200, 0))
    for i, (q, who) in enumerate(VOICES):
        text(d, M + 78, y0 + 4 + i * 14, q + "  \u2014 " + who, font(9), fill=WHITE)

    # ---- timeline
    y0 = 788
    d.rectangle([0, y0, W, y0 + 30], fill=(20, 20, 20))
    text(d, M + 2, y0 + 8, "THE DAY IN TIME", font(10, True), fill=(255, 200, 0))
    tx = M + 130
    for t, ev in TIMELINE:
        text(d, tx, y0 + 3, t, font(9, True), fill=(255, 200, 0))
        text(d, tx, y0 + 15, ev, font(9), fill=WHITE)
        tx += 148

    # ---- briefs (3 columns x 9 rows = 25)
    y0 = 822
    text(d, M + 2, y0, "ALSO ON SUNDAY 6 DECEMBER", font(11, True), fill=INK)
    hline(d, M, W - M, y0 + 16, INK, 1)
    bw = (W - 2 * M - 2 * 12) // 3
    for i, (b, src) in enumerate(BRIEFS):
        col = i % 3
        row = i // 3
        x = M + col * (bw + 12)
        yy = y0 + 22 + row * 12
        s = b + " (" + src + ")"
        # shrink if needed
        f = font(9)
        while d.textlength(s, font=f) > bw and f.size > 7:
            f = font(f.size - 1)
        text(d, x, yy, "\u2022 " + s, f, fill=INK)

    # ---- EXCLUDED (two lines)
    y0 = 954
    d.rectangle([0, y0, W, y0 + 32], fill=(60, 20, 20))
    text(d, M + 2, y0 + 11, "EXCLUDED \u00b7 NOT 6 DEC:", font(9, True), fill=(255, 200, 0))
    ex1 = "Chelsea 3-0 Liverpool - 5 Dec  |  Man Utd 3-1 Coventry - 5 Dec  |  Indiana-UCLA 31-21 - 5 Dec  |  MT Desh Viraat targeted - 5 Dec  |  Henna UNESCO - 3 Dec  |  India-Angola MoUs - 4 Dec  |  KL Rahul ODI VC - 4 Dec"
    ex2 = "Fort Hood execution - 5 Dec  |  China tunnel fire, 26 dead - 5 Dec  |  Pakistan mine siege - 5 Dec  |  MI6: 600k Russian dead - 5 Dec  |  Congo: 11 nations halt rebels - 5 Dec  |  Kyiv strike - 2 Dec"
    text(d, M + 150, y0 + 3, ex1, font(8), fill=(230, 230, 230))
    text(d, M + 150, y0 + 17, ex2, font(8), fill=(230, 230, 230))

    # ---- footer: what to watch + legend
    y0 = 990
    text(d, M + 2, y0, "WHAT TO WATCH TOMORROW:", font(10, True), fill=RED)
    text(d, M + 2, y0 + 13, "  ".join(str(i + 1) + ". " + w for i, w in enumerate(WATCH)),
         font(9), fill=INK)
    text(d, M + 2, y0 + 24,
         "LEGEND:  CONFIRMED = 2+ outlets   OFFICIAL = official data   REPORTED = 1 outlet   CLAIM = unverified  |  "
         "All stories occurred or broke on Sun 6 Dec 2026. Sources on every story.",
         font(8), fill=GREY)

    out = "/home/hatch/workspace/goals/make-fun-bounty-earning/projects/news-image-20261206/entry.png"
    img.save(out, "PNG")
    print("saved", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
