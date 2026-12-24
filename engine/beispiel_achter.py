import math, random
from c5 import *

WORDS = "achter_w.tsv"
SPEEDS = [20, 50, 100, 130, 240]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("ACHTERBAHN", YEL, 96)
VS = ("OHNE BREMSE", RED)
ACC = {"ali": (), "cem": ("phone",)}
LABELS = {"ali": "VORNE · ALI SITZT RICHTIG", "cem": "WAGEN 2 · CEM FILMT"}
SIM_TEXT = "COASTER-SIM"
BG = grad((40, 60, 95), (130, 160, 200))

SKYC = (160, 200, 235)
CAR = (245, 200, 40)
CARD = (190, 150, 20)
SEAT = (40, 44, 60)
RAILC = (150, 60, 60)
CONC = (175, 175, 170)
PLAT = (120, 116, 110)

def station(w, wall_broken=0.0):
    c = w.c
    x0, y0, x1, y1 = w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh
    c.rect(x0, y0, x1, y1, SKYC)
    # coaster structure in the background
    xl = w.camx - w.bw / 2 / w.M - 3; xr = w.camx + w.bw / 2 / w.M + 3
    for k in range(int(xl // 3) - 1, int(xr // 3) + 2):
        bx = k * 3.0
        h = 6 + 5 * math.sin(k * .7) ** 2
        a = w.P(bx, h); b = w.P(bx, 0)
        c.line([a, b], (200, 120, 110), max(2, w.L(.12)))
        c.line([w.P(bx, h), w.P(bx + 3, 6 + 5 * math.sin((k + 1) * .7) ** 2)], RAILC, max(2, w.L(.15)))
    # station roof
    p = w.P(-14, 3.6); q = w.P(1.5, 3.2)
    c.rect(p[0], p[1], q[0], q[1], (90, 96, 110), out=INK, w=2)
    for px in range(-14, 1, 4):
        a = w.P(px, 3.2); b = w.P(px + .2, 1.0)
        c.rect(a[0], a[1], b[0], b[1], (110, 116, 130))
    # ground + track
    g = w.P(0, -.05)[1]
    c.rect(x0, g, x1, y1, (110, 120, 100))
    a = w.P(-200, .1); b = w.P(200, 0)
    c.rect(a[0], a[1], b[0], b[1], (80, 80, 86))
    # platform behind
    p = w.P(-14, .9); q = w.P(-.2, .7)
    c.rect(p[0], p[1], q[0], q[1], PLAT, out=INK, w=1)
    # concrete wall at x >= 0
    if wall_broken < 1:
        a = w.P(0, 3.2); b = w.P(.7, 0)
        c.rect(a[0], a[1], b[0], b[1], CONC, out=INK, w=2)
        for k in range(1, 6):
            p = w.P(0, k * .55); q = w.P(.7, k * .55)
            c.line([p, q], (150, 150, 146), 1)
        if wall_broken > 0:
            P = w.P(0, 1.0)
            for a_ in (-.8, -.3, .2, .7, 1.2):
                c.line([P, (P[0] + w.L(.7) * math.cos(a_), P[1] - w.L(.7) * math.sin(a_))], INK, max(2, w.L(.03)))
    else:
        a = w.P(0, 3.2); b = w.P(.7, 2.0)
        c.rect(a[0], a[1], b[0], b[1], CONC, out=INK, w=2)

def coaster_car(w, xb, L=1.6, tilt=0.0, front=True):
    """Car with its front at xb."""
    c = w.c
    back = xb - L
    piv = (back + L / 2, .3)
    T = lambda x, y: w.P(*rotp((x, y), piv, -tilt))
    body = [T(back, .25), T(xb - .1, .25), T(xb, .45) if front else T(xb, .3), T(xb - .05, .75), T(back + .15, .75), T(back, .6)]
    c.poly(body, CAR, INK, max(1, w.L(.02)))
    c.poly([T(back + .1, .7), T(back + .1, 1.35), T(back + .28, 1.38), T(back + .3, .75)], SEAT, INK, 1)
    for wx in (back + .25, xb - .25):
        P = T(wx, .14); c.circ(P[0], P[1], max(3, w.L(.1)), (60, 60, 66), INK, 1)

def lapbar(w, hip, tilt=0.0):
    c = w.c
    a = w.P(hip[0] + .35, .78); b = w.P(hip[0] + .25, 1.05)
    c.line([a, b], (90, 94, 106), max(3, w.L(.07)))
    c.line([b, w.P(hip[0] + .05, 1.05)], (90, 94, 106), max(3, w.L(.07)))

A0 = (0, 0, -.12, 1.45, 1.35, -1.45, -1.35, 1.1, 1.2)
C0 = (0, 0, .05, 1.45, 1.35, -1.45, -1.35, -1.9, -2.4)
KFA = {
    0: [(0,) + A0, (.1, 0, 0, .55, 1.45, 1.35, -1.45, -1.35, 1.4, 1.5), (.3, 0, 0, -.3, 1.45, 1.35, -1.45, -1.35, 1.0, 1.1), (1.0,) + A0],
    1: [(0,) + A0, (.08, .05, 0, .9, 1.45, 1.35, -1.45, -1.35, 1.8, 1.9), (.3, 0, 0, -.45, 1.45, 1.35, -1.45, -1.35, .8, .9),
        (1.0, 0, 0, .2, 1.45, 1.35, -1.45, -1.35, .6, .7)],
    2: [(0,) + A0, (.06, .08, .05, 1.2, 1.5, 1.4, -1.6, -1.5, 2.2, 2.3), (.3, 0, 0, .3, 1.45, 1.35, -1.45, -1.35, .5, .6),
        (1.0, 0, 0, .9, 1.45, 1.35, -1.45, -1.35, .3, .4)],
    3: [(0,) + A0, (.05, .1, .08, 1.4, 1.6, 1.5, -1.7, -1.6, 2.6, 2.7), (.4, .05, 0, 1.1, 1.45, 1.35, -1.45, -1.35, .3, .4),
        (1.0, .05, 0, 1.25, 1.45, 1.35, -1.45, -1.35, .2, .3)],
}
KFC = {
    0: [(0,) + C0, (.1, 0, 0, .75, 1.45, 1.35, -1.45, -1.35, .2, -.4), (.4, 0, 0, .1, 1.45, 1.35, -1.45, -1.35, .6, .5), (1.0, 0, 0, .1, 1.45, 1.35, -1.45, -1.35, .6, .5)],
    1: [(0,) + C0, (.08, .05, 0, 1.0, 1.45, 1.35, -1.45, -1.35, 2.0, 1.2), (.3, 0, 0, -.5, 1.45, 1.35, -1.45, -1.35, -.6, -1.0),
        (1.0, 0, 0, .5, 1.45, 1.35, -1.45, -1.35, .3, -.3)],
    2: [(0,) + C0, (.06, .08, .05, 1.3, 1.5, 1.4, -1.6, -1.5, 2.4, 2.0), (.3, 0, 0, .2, 1.45, 1.35, -1.45, -1.35, .2, -.2),
        (1.0, 0, 0, 1.0, 1.45, 1.35, -1.45, -1.35, .1, .2)],
    3: [(0,) + C0, (.05, .1, .08, 1.45, 1.6, 1.5, -1.7, -1.6, 2.7, 2.6), (.4, .05, 0, 1.15, 1.45, 1.35, -1.45, -1.35, .2, .3),
        (1.0, .05, 0, 1.3, 1.45, 1.35, -1.45, -1.35, .1, .2)],
}

def train_state(i, tau):
    crush1 = [0, .05, .3, .6, .7][i] * ease(pr(tau, 0, .1))
    shove = [0, .02, .15, .5, .6][i] * ease(pr(tau, .02, .15))
    X = 0.0; tilt = 0.0
    if i == 4:
        X = 6 * ease(pr(tau, 0, .6)); tilt = -.25 * ease(pr(tau, .2, .6))
    L1 = 1.6 - crush1
    f1 = X; f2 = X - L1 - .12 + shove
    return f1, f2, L1, tilt

def draw_train(w, i, tau, t, hurt=False):
    f1, f2, L1, tilt = train_state(i, tau)
    coaster_car(w, f2, 1.6, tilt * .5, front=False)
    coaster_car(w, f1, L1, tilt, front=True)
    k = min(i, 3)
    a = kf(KFA[k], tau); cc = kf(KFC[k], tau)
    ha = (f1 - L1 + .55, .78); hc = (f2 - 1.6 + .55, .78)
    pose(w, "ali", (ha[0] + a[0], ha[1] + a[1]) + a[2:], ACC["ali"], hurt=hurt and tau > .2, t=t)
    lapbar(w, ha)
    pose(w, "cem", (hc[0] + cc[0], hc[1] + cc[1]) + cc[2:], ACC["cem"], hurt=hurt and tau > .2, t=t, face=-1 if tau < .06 else 1)
    lapbar(w, hc)
    return ha, hc

def draw_crash(w, i, tau, t):
    station(w, wall_broken=(1.0 if (i == 4 and tau > .03) else (.6 if i == 3 else 0)))
    if i == 4 and tau > .03:
        debris(w, (.3, 1.5), min(tau, .9), 1.0, CONC, n=16, spread=3.5, seed=4)
    draw_train(w, i, tau, t, hurt=i >= 0)
    if i >= 1:
        px = -1.2 + (4 + 4 * i) * tau; py = max(.05, 1.4 + 4 * tau - 9 * tau * tau)
        P = w.P(px, py); w.c.rect(P[0] - w.L(.05), P[1] - w.L(.1), P[0] + w.L(.05), P[1] + w.L(.1), (20, 20, 26), out=(140, 140, 160), w=1)
    if i >= 2: debris(w, (0, .5), min(tau, .8), SEV[i], CAR, n=4 + 3 * i, spread=-1.5 if i < 4 else 2.5, seed=20 + i)
    splash_lines(w, w.P(0 if i < 4 else .3, .6), SEV[i], tau)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    M = (bh - 40) / 2.0
    f1, f2, L1, tilt = train_state(i, tau if i < 4 else 0)
    cx = (f1 - L1 + .6) if who == "ali" else (f2 - 1.0)
    if i == 4: cx += 3 * ease(pr(tau, 0, .6))
    w = Wd(c2, M, cx, box=box, gy=bh - 30)
    draw_crash(w, i, tau, t)

def approach(c, t, i, u):
    x = -24 + 21 * u
    w = Wd(c, 150, x - 1.2, gy=1300)
    station(w)
    coaster_car(w, x - 1.72, 1.6, front=False); coaster_car(w, x, 1.6)
    pose(w, "cem", (x - 1.72 - 1.05, .78) + C0[2:], ACC["cem"], face=-1)
    pose(w, "ali", (x - 1.05, .78) + A0[2:], ACC["ali"])
    lapbar(w, (x - 1.05, .78)); lapbar(w, (x - 2.77, .78))
    sp = min(1, SPEEDS[i] / 60)
    for k in range(int(6 * sp)):
        P = w.P(x - 4.0, .4 + k * .2)
        c.line([(P[0] - 300 * sp, P[1]), P], WHT, 5)

def ego(c, t, i, prog):
    vx, vy = 540, 820
    c.rect(0, 0, 1080, vy, SKYC)
    c.rect(0, vy, 1080, 1920, (110, 120, 100))
    ph = (t * SPEEDS[i] / 6) % 1
    for k in range(12):
        uu = (k + ph) / 12; y = vy + 1100 * uu * uu
        c.line([(vx - 20 - 600 * uu * uu, y), (vx + 20 + 600 * uu * uu, y)], (120, 90, 70), 3 + 12 * uu)
    for sg in (-1, 1):
        c.line([(vx + sg * 20, vy), (vx + sg * 620, 1920)], (170, 170, 180), 10)
    for k in range(6):
        uu = (k + ph) / 6; s = uu * uu
        for sg in (-1, 1):
            x = vx + sg * (60 + 900 * s)
            c.rect(x - 8 - 20 * s, vy - 60 - 700 * s, x + 8 + 20 * s, vy + 300 * s, (110, 116, 130))
    c.rect(0, 0, 1080, 160, (90, 96, 110))
    sc = .06 + 2.0 * prog ** 2.5
    c.rect(vx - 400 * sc, vy - 420 * sc, vx + 400 * sc, vy + 20, CONC, out=INK, w=3)
    # car nose + lap bar + hands
    c.poly([(140, 1920), (940, 1920), (860, 1600), (220, 1600)], CAR, INK, 5)
    c.rect(200, 1480, 880, 1560, (90, 94, 106), r=30, out=INK, w=3)
    for hx in (380, 700):
        c.ell(hx - 55, 1460, hx + 55, 1570, SKINC, INK, 3)

def names_bg(c, t):
    w = Wd(c, 150, -6.0, gy=1300)
    station(w)

def side_static(c, t):
    w = Wd(c, 240, -1.9, gy=1300)
    station(w)
    coaster_car(w, -1.72, 1.6, front=False); coaster_car(w, 0, 1.6)
    pose(w, "cem", (-2.77, .78) + C0[2:], ACC["cem"], face=-1)
    pose(w, "ali", (-1.05, .78) + A0[2:], ACC["ali"])
    lapbar(w, (-1.05, .78)); lapbar(w, (-2.77, .78))

def wall_bg(c, t):
    w = Wd(c, 160, -1.0, gy=1350)
    station(w)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, (110, 120, 100))

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Ali sitzt", bg=side_static, rows=[("Bügel", "n", "BÜGEL ZU ✓", GRN, 34, 300), ("Kopf", "n", "KOPF AN DER LEHNE ✓", GRN, 30, 380),
         ("Hände", "n", "HÄNDE AM BÜGEL ✓", GRN, 30, 460), ("Cem dreht", "n", "CEM DREHT SICH UM + FILMT ✗", RED, 26, 560),
         ("TikTok", "stamp", "FÜR TIKTOK", ORG, 50, 700)]),
    dict(at="Erst mal", title=("SEHR SICHER", GRN, 80), rows=[("Stromausfall", "n", "BREMSEN BEI STROMAUSFALL:", WHT, 28, 480),
         ("zugehen", "big", "GEHEN ZU", GRN, 110, 620), ("Magnetbremsen", "n", "MAGNETBREMSEN:", WHT, 32, 780),
         ("keinen", "n", "BRAUCHEN KEINEN STROM", GRN, 32, 870)]),
    dict(at="Heute bauen", bg=wall_bg, rows=[("aus.", "stamp", "BREMSEN: AUSGEBAUT", RED, 46, 420), ("Betonwand", "stamp", "BETONWAND", WHT, 60, 600)]),
]
CARDS = [
    dict(at="Kurzer Fakt", after_round=3, title=("SILVER STAR", (210, 214, 224), 84), rows=[("Europa-Park", "n", "EUROPA-PARK", WHT, 36, 470),
         ("73", "big", "73 M HOCH", YEL, 100, 620), ("130", "big", "130 KM/H", RED, 100, 780),
         ("höchsten", "n", "EINE DER HÖCHSTEN IN DEUTSCHLAND", WHT, 22, 920)]),
    dict(at="Und die schnellste", after_round=4, title=("SCHNELLSTE DER WELT", YEL, 64), rows=[("Formula", "n", "FORMULA ROSSA", RED, 40, 480),
         ("Abu", "n", "ABU DHABI", WHT, 34, 580), ("240", "big", "240 KM/H", RED, 120, 750)]),
]
FACTS = [
    [("Sturz", "≈ STURZ AUS 1,6 M", YEL), ("Bügel hält", "BÜGEL HÄLT ✓", GRN), ("Nackenschmerzen", "ALI: NACKEN", ORG),
     ("Gesicht", "CEM: GESICHT AUFS HANDY", RED), ("Bildschirm", "DISPLAY KAPUTT", WHT), ("Nase", "+ NASE BLUTET", RED)],
    [("Sturz", "≈ STURZ AUS 10 M", YEL), ("Schleudertrauma", "ALI: SCHLEUDERTRAUMA", ORG), ("Prellungen", "+ PRELLUNGEN", ORG),
     ("Halswirbel", "CEM: HALSWIRBEL", RED), ("Schulter", "+ SCHULTER RAUS", RED), ("Warteschlange", "HANDY → WARTESCHLANGE", WHT)],
    [("Sturz", "≈ STURZ AUS 39 M", YEL), ("vordere", "VORDERER WAGEN: PLATT", ORG), ("Rippen", "ALI: RIPPEN + BRUSTBEIN", RED),
     ("schwere", "CEM: KOPF + NACKEN", RED)],
    [("Sturz", "≈ STURZ AUS 66 M", YEL), ("erste", "= 1. ABFAHRT SILVER STAR", WHT), ("ganze", "ZUG SCHIEBT SICH ZUSAMMEN", ORG),
     ("lebensgefährlich", "BEIDE: LEBENSGEFÄHRLICH", RED)],
    [("Sturz", "≈ STURZ AUS 226 M", YEL), ("Betonwand:", "WAND: DURCH", WHT), ("Parkplatz", "ZUG AUF DEM PARKPLATZ", ORG),
     ("Game", "GAME OVER", RED)],
]
MARKS = [
    [("ali", "neck", "Nackenschmerzen"), ("cem", "face", "Gesicht")],
    [("ali", "neck", "Schleudertrauma"), ("ali", "chest", "Prellungen"), ("cem", "neck", "Halswirbel"), ("cem", "shoulder", "Schulter")],
    [("ali", "chest", "Rippen"), ("cem", "head", "schwere"), ("cem", "neck", "schwere")],
    [(w_, p, "lebensgefährlich") for w_ in ("ali", "cem") for p in ("head", "neck", "chest")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("NACKEN", ORG, "Nackenschmerzen"), "cem": ("NASE", RED, "Nase")},
    {"ali": ("PRELLUNG", ORG, "Prellungen"), "cem": ("SCHWER", RED, "Halswirbel")},
    {"ali": ("BRÜCHE", RED, "Rippen"), "cem": ("KRITISCH", RED, "schwere")},
    {"ali": ("KRITISCH", RED, "lebensgefährlich"), "cem": ("KRITISCH", RED, "lebensgefährlich")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "AUFPRALL", WHT), (80, "BÜGEL HÄLT", GRN), (200, "HANDY INS GESICHT", RED)],
    [(0, "AUFPRALL", WHT), (60, "KOPF SCHNELLT VOR", ORG), (250, "HANDY FLIEGT", WHT)],
    [(0, "AUFPRALL", WHT), (40, "WAGEN WIRD PLATT", RED), (200, "BRUST AM BÜGEL", RED)],
    [(0, "AUFPRALL", WHT), (30, "ZUG SCHIEBT ZUSAMMEN", RED), (200, "LEBENSGEFAHR", RED)],
    [(0, "AUFPRALL", WHT), (20, "WAND BRICHT", RED), (250, "GAME OVER", RED)],
]
OUTRO_LINES = [("Mein Video", "cem", "Mein Video ging trotzdem viral!"), ("Ab jetzt", "ali", "Ab jetzt nur noch Kinderkarussell.")]

build(globals())
