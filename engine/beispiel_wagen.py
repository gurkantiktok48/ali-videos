import math, random
from c5 import *

WORDS = "wagen_words.json"
SPEEDS = [5, 15, 30, 60, 113]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("EINKAUFSWAGEN", WHT, 84)
VS = ("VS WAND", (205, 205, 215))
ACC = {"ali": (), "cem": ()}
LABELS = {"ali": "AUSSENKAMERA · ALI SCHIEBT", "cem": "NAH · CEM IM WAGEN"}
SIM_TEXT = "WAGEN-SIM"
BG = grad((40, 60, 95), (130, 160, 200))

FLOOR = (205, 205, 198)
FLOORD = (170, 170, 165)
BACKW = (236, 233, 226)
STEEL = (175, 182, 195)
STEELD = (110, 116, 130)
HANDLE = (220, 50, 50)
TILE = (150, 152, 160)

_rr = random.Random(3)
PROD = [(_rr.choice([(220, 60, 60), (60, 140, 220), (240, 190, 50), (80, 170, 90), (230, 120, 40), (150, 80, 190), (240, 240, 240)]),
         _rr.random()) for _ in range(400)]

def shelves(w, x0, x1):
    c = w.c
    for xs in range(int(math.floor(x0 / 2.4)) - 1, int(x1 / 2.4) + 2):
        bx = xs * 2.4
        if bx > -0.3: continue
        a = w.P(bx, 2.1); b = w.P(bx + 2.3, 0)
        c.rect(a[0], a[1], b[0], b[1], (120, 126, 140), out=INK, w=1)
        for lv in range(4):
            yb = .15 + lv * .5
            p = w.P(bx + .05, yb); q = w.P(bx + 2.25, yb + .04)
            c.rect(p[0], q[1], q[0], p[1], (90, 95, 108))
            for k in range(7):
                col, rv = PROD[(xs * 31 + lv * 7 + k) % 400]
                hh = .22 + .18 * rv
                p = w.P(bx + .12 + k * .31, yb + .04 + hh); q = w.P(bx + .38 + k * .31, yb + .04)
                c.rect(p[0], p[1], q[0], q[1], col, out=INK, w=1)

def wall(w, crack=0.0):
    c = w.c
    a = w.P(0, 3.2); b = w.P(.5, 0)
    c.rect(a[0], a[1], b[0] + 2000, b[1], (200, 200, 205), out=INK, w=2)
    for k in range(12):
        y = k * .3
        p = w.P(0, y); c.line([(p[0], p[1]), (p[0] + 2000, p[1])], TILE, 1)
    if crack > 0:
        P = w.P(0, 1.0)
        pts = [P]
        for k in range(6):
            pts.append((pts[-1][0] + w.L(.08) * (k % 2 + .5), pts[-1][1] - w.L(.35) * crack))
        c.line(pts, INK, max(2, w.L(.03)))
        pts = [P]
        for k in range(5):
            pts.append((pts[-1][0] + w.L(.1), pts[-1][1] + w.L(.25) * crack * (1 if k % 2 else .6)))
        c.line(pts, INK, max(2, w.L(.03)))

def scene_bg(w):
    c = w.c
    x0, y0, x1, y1 = w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh
    c.rect(x0, y0, x1, y1, BACKW)
    xl = w.camx - w.bw / 2 / w.M - 1; xr = w.camx + w.bw / 2 / w.M + 1
    shelves(w, xl, xr)
    g = w.P(0, 0)[1]
    c.rect(x0, g, x1, y1, FLOOR)
    for k in range(int(xl) - 1, int(xr) + 2):
        p = w.P(k, 0); c.line([p, (p[0] - w.L(.3), y1)], FLOORD, 1)

def cart(w, xb, crush=0.0, tilt=0.0, wheels=(1, 1), flat=0.0):
    """Cart with its front at x = xb, back at xb - .95 + crush."""
    c = w.c
    L = .95 - crush
    back = xb - L
    piv = (back, .08)
    T = lambda x, y: w.P(*rotp((x, y), piv, -tilt))
    top = 1.05 - .5 * flat
    bot = .45 - .25 * flat
    # chassis
    c.line([T(back + .05, .22), T(xb - .05, .22)], STEELD, max(2, w.L(.04)))
    for wx, on in ((back + .1, wheels[0]), (xb - .1, wheels[1])):
        if on:
            c.line([T(wx, .22), T(wx, .1)], STEELD, max(2, w.L(.03)))
            P = T(wx, .07); c.circ(P[0], P[1], max(3, w.L(.07)), (40, 40, 46))
    # basket (front slants)
    pts = [T(back, top), T(xb, top), T(xb - .08, bot), T(back + .06, bot)]
    c.poly(pts, None, STEELD, max(2, w.L(.025)))
    n = 7
    for k in range(1, n):
        u = k / n
        a = T(back + (xb - back) * u, top); b = T(back + .06 + (xb - .08 - back - .06) * u, bot)
        c.line([a, b], STEEL, max(1, w.L(.012)))
    for k in range(1, 4):
        y = bot + (top - bot) * k / 4
        a = T(back + .06 * (1 - k / 4), y); b = T(xb - .08 * (1 - k / 4), y)
        c.line([a, b], STEEL, max(1, w.L(.012)))
    c.line([T(back, top), T(xb, top)], STEELD, max(2, w.L(.035)))
    # handle
    c.line([T(back, top), T(back - .1, top + .1)], STEELD, max(2, w.L(.03)))
    H = T(back - .1, top + .1); c.circ(H[0], H[1], max(3, w.L(.05)), HANDLE)
    # chips bag
    P = T(back + .25, bot + .15)
    c.rect(P[0], P[1] - w.L(.28), P[0] + w.L(.2), P[1], (240, 190, 50), r=4, out=INK, w=1)

def cart_parked(w, x, cem=True, ali=True):
    cart(w, x)
    if cem: pose(w, "cem", (x - .65, .52, -.05, 2.2, 2.1, -2.4, -2.3, 1.0, 1.3))
    if ali: pose(w, "ali", (x - 1.75, .92, .35, .25, -.2, -.05, .1, 1.1, 1.1))

# ---------- crash keyframes ----------
C0 = (-.65, .52, -.05, 2.2, 2.1, -2.4, -2.3, 1.0, 1.3)
A0 = (-1.75, .92, .35, .25, -.2, -.05, .1, 1.1, 1.1)
LIE_C = (-.85, .12, 1.55, -1.5, -1.4, 0, 0, 2.6, 2.9)
KF = {
    ("cem", 0): [(0,) + C0, (.15, -.62, .52, .2, 2.2, 2.1, -2.4, -2.3, 1.3, 1.5), (.5,) + C0],
    ("cem", 1): [(0,) + C0, (.12, -.6, .55, .9, 2.2, 2.1, -2.4, -2.3, 2.0, 2.2), (.4, -.62, .54, .7, 2.2, 2.1, -2.4, -2.3, 1.6, 1.8),
                 (1.0, -.65, .52, .3, 2.2, 2.1, -2.4, -2.3, .5, .7)],
    ("cem", 2): [(0,) + C0, (.1, -.5, .7, 1.2, 1.6, 1.4, -1.6, -1.4, 2.6, 2.7), (.22, -.78, 1.0, 1.9, .6, .4, 0, 0, 3.0, 3.1),
                 (.5, -.8, .5, 1.7, -.4, -.6, 0, 0, 2.8, 2.9), (1.0,) + LIE_C],
    ("cem", 3): [(0,) + C0, (.06, -.5, .8, 1.4, 1.2, 1.0, -1.0, -.8, 2.8, 2.9), (.16, -.78, 1.2, 2.0, .3, .1, 0, 0, 3.0, 3.1),
                 (.4, -.7, .4, 1.9, -.8, -1.0, 0, 0, 2.6, 2.9), (1.0,) + LIE_C],
    ("ali", 0): [(0,) + A0, (.15, -1.72, .92, .45, .25, -.2, -.05, .1, 1.2, 1.2), (.5,) + A0],
    ("ali", 1): [(0,) + A0, (.12, -1.55, .9, .95, .3, -.1, -.1, .1, 1.8, 1.9), (.4, -1.6, .9, .8, .3, -.1, -.1, .1, 1.4, 1.5),
                 (1.0, -1.65, .92, .6, .25, -.2, -.05, .1, .8, .9)],
    ("ali", 2): [(0,) + A0, (.12, -1.4, 1.1, 1.2, -.2, -.5, .2, .3, 1.9, 2.0), (.3, -1.1, 1.6, 2.1, -1.0, -1.3, .3, .2, 2.4, 2.6),
                 (.55, -.95, 1.25, 1.75, -1.5, -1.4, 0, 0, 2.6, 2.8), (1.0, -.95, 1.15, 1.72, -1.45, -1.4, 0, 0, 2.7, 2.9)],
    ("ali", 3): [(0,) + A0, (.08, -1.3, 1.2, 1.4, -.4, -.7, .2, .3, 2.2, 2.4), (.2, -.8, 1.8, 2.2, -1.2, -1.4, .3, .2, 2.8, 3.0),
                 (.45, -.7, 1.0, 1.8, -1.5, -1.4, 0, 0, 2.6, 2.8), (1.0, -.7, .85, 1.65, -1.45, -1.4, 0, 0, 2.7, 2.9)],
}

def sim(i, tau):
    k = min(i, 3)
    crush = [0, .02, .12, .4, .62][i] * ease(pr(tau, 0, .12))
    tilt = -math.radians(9) * ease(pr(tau, .05, .25)) if i == 2 else 0.0
    wheels = (1, 0) if i >= 2 and tau > .06 else (1, 1)
    flat = .5 * ease(pr(tau, 0, .15)) if i == 4 else (.15 * ease(pr(tau, 0, .15)) if i == 3 else 0.0)
    cem = kf(KF[("cem", k)], tau / (1.0 if i < 4 else .7))
    ali = kf(KF[("ali", k)], tau / (1.0 if i < 4 else .7))
    return crush, tilt, wheels, flat, cem, ali

def draw_crash(w, i, tau, t):
    crush, tilt, wheels, flat, cem, ali = sim(i, tau)
    scene_bg(w)
    wall(w, crack=(.6 if i == 3 else 1.2 if i == 4 else 0) * ease(pr(tau, 0, .2)))
    cart(w, -.0 if i else -.03 * math.sin(math.pi * pr(tau, 0, .4)), crush, tilt, wheels, flat)
    if i >= 2 and tau > .06:
        debris(w, (-.1, .1), min(tau, .8), SEV[i], (40, 40, 46), n=2, spread=-1.5, seed=i)
    if i >= 3:
        debris(w, (0, .7), min(tau, .9), SEV[i], STEEL, n=10, spread=-2.2, seed=7 + i)
        debris(w, (-.4, .8), min(tau, .9), SEV[i], (240, 190, 50), n=8, spread=-2.0, seed=9 + i)
    pose(w, "ali", ali, ACC["ali"], hurt=(i >= 1 and tau > .3), t=t)
    pose(w, "cem", cem, ACC["cem"], hurt=(i >= 1 and tau > .25), t=t)
    splash_lines(w, w.P(0, .9), SEV[i], tau)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    if who == "ali":
        M = (bh - 40) / 2.5; w = Wd(c2, M, -1.0, box=box, gy=bh - 30)
    else:
        M = (bh - 40) / 1.8; w = Wd(c2, M, -.45, box=box, gy=bh - 30)
    draw_crash(w, i, tau, t)

def approach(c, t, i, u):
    x = -11 + 8 * u
    w = Wd(c, 190, x - .9, gy=1330)
    scene_bg(w)
    wall(w)
    cart_parked(w, x)
    sp = min(1, SPEEDS[i] / 30)
    for k in range(int(6 * sp)):
        P = w.P(x - 2.2, .4 + k * .18)
        c.line([(P[0] - 260 * sp, P[1]), P], WHT, 5)

def ego(c, t, i, prog):
    vx, vy = 540, 720
    c.rect(0, 0, 1080, 1920, BACKW)
    c.poly([(vx - 60, vy), (vx + 60, vy), (1500, 1920), (-420, 1920)], FLOOR)
    ph = (t * SPEEDS[i] / 4) % 1
    for side in (-1, 1):
        c.poly([(vx + side * 60, vy - 70), (vx + side * 60, vy + 4), (540 + side * 1100, 1500), (540 + side * 1100, -500)], (120, 126, 140))
        for k in range(9):
            uu = (k + ph) / 9; s = uu * uu
            x = vx + side * (60 + 1000 * s); y0 = vy - 70 - 560 * s; y1 = vy + 780 * s
            for lv in range(4):
                yy = y0 + (y1 - y0) * (lv + .5) / 4
                col = PROD[(k * 13 + lv * 5 + (1 if side > 0 else 0)) % 400][0]
                c.rect(x - side * 8, yy - 40 * s - 6, x + side * (70 * s + 8), yy + 6, col)
    for k in range(10):
        uu = (k + ph) / 10; y = vy + 1200 * uu * uu
        c.line([(vx - 60 - 1000 * uu * uu, y), (vx + 60 + 1000 * uu * uu, y)], FLOORD, 2)
    sc = .08 + 1.9 * prog ** 2.5
    c.rect(vx - 520 * sc, vy - 380 * sc, vx + 520 * sc, vy + 40 * sc, (200, 200, 205), out=INK, w=3)
    for k in range(1, 8):
        y = vy + 40 * sc - k * 60 * sc
        c.line([(vx - 520 * sc, y), (vx + 520 * sc, y)], TILE, 2)
    # cart basket in front + Cem from behind
    c.poly([(180, 1920), (900, 1920), (820, 1330), (260, 1330)], None, STEELD, 8)
    for k in range(1, 9):
        u = k / 9
        c.line([(260 + 560 * u, 1330), (180 + 720 * u, 1920)], STEEL, 4)
    for k in range(1, 4):
        y = 1330 + 590 * k / 4
        c.line([(260 - 80 * k / 4, y), (820 + 80 * k / 4, y)], STEEL, 4)
    c.rect(400, 1150, 680, 1500, CEMJ, r=60)
    c.circ(540, 1110, 95, SKINC, INK, 3)
    c.chord(442, 1010, 638, 1190, 180, 360, HAIR)
    c.ell(445, 1060, 635, 1175, HAIR)
    c.rect(340, 1290, 400, 1370, (240, 190, 50), r=8, out=INK, w=2)
    # handle + hands
    c.rect(120, 1840, 960, 1900, HANDLE, r=26, out=INK, w=3)
    for hx in (330, 750):
        c.ell(hx - 70, 1800, hx + 70, 1910, SKINC, INK, 3)
        c.rect(hx - 60, 1880, hx + 60, 1920, ALIJ)

def intro_bg(c, t):
    w = Wd(c, 200, -1.4, gy=1330)
    scene_bg(w); wall(w)

def side_static(c, t):
    w = Wd(c, 230, -1.6, gy=1300)
    scene_bg(w); wall(w); cart_parked(w, -.6)

def wall_bg(c, t):
    w = Wd(c, 150, -1.0, gy=1350)
    scene_bg(w); wall(w)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, FLOOR)

def names_bg(c, t):
    w = Wd(c, 200, -3.5, gy=1300)
    scene_bg(w)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Ali schiebt", bg=side_static, rows=[(None, "n", "ALI SCHIEBT", ALIJ, 40, 330), ("Cem sitzt", "n", "CEM SITZT DRIN", CEMR, 40, 440),
         ("Zwischen", "n", "ZWISCHEN KLOPAPIER + CHIPS", WHT, 28, 540), ("Ohne Gurt", "stamp", "OHNE GURT ✗", RED, 50, 700)]),
    dict(at="Klingt harmlos", title=("NUR SPASS?", WHT, 80), rows=[("In den USA", "n", "USA · PRO JAHR", WHT, 34, 480),
         ("24.000", "big", "24.000", ORG, 130, 640), ("Kinder", "n", "KINDER IN DER NOTAUFNAHME", WHT, 28, 780),
         ("66", "big", "66", RED, 130, 960), ("pro Tag", "n", "PRO TAG", RED, 34, 1090)]),
    dict(at="Die häufigste", title=("HÄUFIGSTE VERLETZUNG", WHT, 60), rows=[("Kopf", "big", "KOPF", RED, 150, 620),
         ("Meistens", "n", "MEISTENS:", WHT, 32, 820), ("fällt", "n", "AUS DEM WAGEN GEFALLEN", ORG, 30, 910)]),
    dict(at="Und am Ende", bg=wall_bg, rows=[("Wand", "stamp", "DIE WAND", RED, 70, 420)]),
]
CARDS = [
    dict(at="Kurzer Fakt", after_round=1, title=("WELTREKORD", YEL, 84), rows=[("Schieben", "n", "100 M VOLLEN WAGEN SCHIEBEN", WHT, 26, 480),
         ("18,82", "big", "18,82 S", ORG, 130, 650), ("Schnitt", "n", "≈ 19 KM/H IM SCHNITT", YEL, 34, 820),
         ("Schnitt", "n", "(GUINNESS · 2023)", WHT, 24, 900)]),
    dict(at="Und warum jetzt", after_round=4, title=("WARUM 113?", WHT, 84), rows=[("Weltrekord", "n", "WELTREKORD", YEL, 40, 470),
         ("schnellsten", "n", "SCHNELLSTER MOTORISIERTER WAGEN", WHT, 24, 560), ("Einkaufswagen.", "big", "113 KM/H", RED, 120, 720),
         ("2013", "n", "ENGLAND · 2013", WHT, 32, 880), ("Starttriebwerk", "n", "TRIEBWERK VOM HUBSCHRAUBER", ORG, 26, 970)]),
]
FACTS = [
    [("Schritttempo", "SCHRITTTEMPO", WHT), ("Sturz", "≈ STURZ AUS 10 CM", YEL), ("tickt", "WAGEN TICKT AN", GRN),
     ("verschüttet", "CEM: COLA BLEIBT DRIN", GRN), ("Langweilig", "ALI: „LANGWEILIG“", WHT)],
    [("Joggingtempo", "JOGGINGTEMPO", WHT), ("Sturz", "≈ STURZ AUS 1 M", YEL), ("stoppt", "WAGEN STOPPT SOFORT", WHT),
     ("Stirn", "CEM: STIRN AUF RAND", RED), ("Beule", "→ BEULE", ORG), ("Griff", "ALI: GRIFF IN BAUCH", ORG)],
    [("Bergab", "BERGAB ÜBER PARKPLATZ", WHT), ("Sturz", "≈ STURZ AUS 3,5 M", YEL), ("kopfüber", "CEM: KOPFÜBER RAUS", RED),
     ("Gehirnerschütterung", "GEHIRNERSCHÜTTERUNG", RED), ("Handgelenk", "+ HANDGELENK", RED), ("Rippe", "ALI: RIPPE", ORG),
     ("Vorderräder", "RÄDER: AB", WHT)],
    [("Motor", "JETZT MIT MOTOR", WHT), ("Sturz", "≈ STURZ AUS 14 M", YEL), ("vierten", "≈ 4. STOCK", YEL),
     ("faltet", "WAGEN: WIE ALUFOLIE", ORG), ("beide", "BEIDE: SCHWER VERLETZT", RED)],
    [("Sturz", "≈ STURZ AUS 50 M", YEL), ("sechzehnte", "≈ 16. STOCK", YEL), ("Gitter", "WAGEN: PFANNKUCHEN", ORG),
     ("Riss", "WAND: RISS", WHT), ("Game", "GAME OVER", RED)],
]
MARKS = [
    [],
    [("cem", "head", "Stirn"), ("ali", "belly", "Griff")],
    [("cem", "head", "Gehirnerschütterung"), ("cem", "wrist", "Handgelenk"), ("ali", "chest", "Rippe")],
    [(w_, p, "Kopf,") for w_ in ("ali", "cem") for p in ("head", "chest", "legs")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("OK", GRN, "Langweilig"), "cem": ("OK", GRN, "verschüttet")},
    {"ali": ("PRELLUNG", ORG, "Griff"), "cem": ("BEULE", ORG, "Beule")},
    {"ali": ("RIPPE", ORG, "Rippe"), "cem": ("SCHWER", RED, "Gehirnerschütterung")},
    {"ali": ("KRITISCH", RED, "beide"), "cem": ("KRITISCH", RED, "beide")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "AUFPRALL", WHT), (150, "WAGEN STEHT", GRN), (300, "ALLES OK", GRN)],
    [(0, "AUFPRALL", WHT), (120, "CEM KIPPT", ORG), (250, "STIRN AUF RAND", RED), (350, "GRIFF IN BAUCH", ORG)],
    [(0, "AUFPRALL", WHT), (80, "RÄDER BRECHEN", ORG), (200, "CEM FLIEGT", RED), (400, "ALI STOLPERT", RED)],
    [(0, "AUFPRALL", WHT), (60, "WAGEN FALTET SICH", RED), (250, "BEIDE FLIEGEN", RED)],
    [(0, "AUFPRALL", WHT), (30, "WAGEN: PFANNKUCHEN", RED), (150, "WAND REISST", RED), (300, "GAME OVER", RED)],
]
OUTRO_LINES = [("Ab jetzt", "cem", "Ab jetzt lauf ich selber."), ("Aber die Chips", "ali", "Aber die Chips hab ich gerettet!")]

build(globals())
