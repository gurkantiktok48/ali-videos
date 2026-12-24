import math, random
from c5 import *

WORDS = "bobby_w.tsv"
SPEEDS = [5, 20, 50, 106, 150]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("BOBBY-CAR", (235, 60, 50), 100)
VS = ("VS GARAGENTOR", WHT)
ACC = {"ali": ("helmet", "knee"), "cem": ("flip",)}
LABELS = {"ali": "ALI · HELM + KNIESCHONER", "cem": "CEM · FLIP-FLOPS"}
SIM_TEXT = "BOBBY-SIM"
BG = grad((40, 60, 95), (130, 160, 200))

SKYC = (170, 205, 235)
HOUSE = (232, 214, 186)
HOUSED = (200, 180, 150)
ROAD = (92, 96, 106)
WALK = (190, 190, 186)
BRED = (225, 40, 40)
BREDD = (160, 25, 25)
DOOR = (238, 240, 244)
DOORL = (190, 196, 206)

def ground(x):
    return 0.0 if x > -7 else (-7 - x) * .22

def street(w, door=0.0, gone=False):
    c = w.c
    x0, y0, x1, y1 = w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh
    c.rect(x0, y0, x1, y1, SKYC)
    # houses in background
    xl = w.camx - w.bw / 2 / w.M - 2; xr = w.camx + w.bw / 2 / w.M + 2
    for k in range(int(xl // 6) - 1, int(xr // 6) + 2):
        hx = k * 6.0
        if hx > -4: continue
        a = w.P(hx, ground(hx + 3) + 5.5); b = w.P(hx + 5.2, ground(hx + 3) - .5)
        c.rect(a[0], a[1], b[0], b[1], (215, 200, 178) if k % 2 else (200, 210, 220), out=INK, w=1)
        for wx in (.8, 3.2):
            p = w.P(hx + wx, ground(hx + 3) + 3.8); q = w.P(hx + wx + 1.2, ground(hx + 3) + 2.6)
            c.rect(p[0], p[1], q[0], q[1], (120, 160, 200), out=INK, w=1)
    # the garage house at x >= 0
    a = w.P(-.4, 4.2); b = w.P(6, 0)
    c.rect(a[0], a[1], b[0], b[1], HOUSE, out=INK, w=2)
    r1 = w.P(-.8, 4.2); r2 = w.P(6.4, 4.2); r3 = w.P(2.8, 5.6)
    c.poly([r1, r2, r3], (150, 70, 60), INK, 2)
    # garage opening behind the door
    p = w.P(0, 2.3); q = w.P(2.6, 0)
    c.rect(p[0], p[1], q[0], q[1], (40, 42, 50))
    # road
    pts = []
    xs = [w.camx - w.bw / 2 / w.M - 1 + k * .5 for k in range(int(w.bw / w.M / .5) + 6)]
    for xm in xs: pts.append(w.P(xm, ground(xm)))
    c.poly([(x0, y1)] + pts + [(x1, y1)], ROAD)
    c.line(pts, WALK, max(2, w.L(.08)))
    # door
    if not gone:
        bend = door
        P = lambda x, y: w.P(x + bend * .35 * math.sin(math.pi * min(1, y / 2.3)), y)
        poly = [P(0, 2.3), P(.12, 2.3)] + [P(.12, 2.3 - k * .23) for k in range(11)] + [P(0, 0)] + [P(0, k * .23) for k in range(11)]
        c.poly(poly, DOOR, INK, 2)
        for k in range(1, 5):
            y = k * .46
            c.line([P(0, y), P(.12, y)], DOORL, max(1, w.L(.02)))

def bobby(w, x, broken=0.0, seed=0, t=0.):
    """Bobby-Car with its front at x."""
    c = w.c
    if broken >= 1:
        rr = random.Random(seed)
        for k in range(6):
            P = w.P(x - .1 - rr.random() * .5, .05 + rr.random() * .1)
            s = w.L(.08 + rr.random() * .08)
            c.poly([(P[0] - s, P[1]), (P[0] + s * .3, P[1] - s), (P[0] + s, P[1] + s * .2)], BRED, INK, 1)
        return
    L_ = .62 - .2 * broken
    b = x - L_
    body = [w.P(b, .15), w.P(x - .02, .15), w.P(x, .24), w.P(x - .1, .3), w.P(b + .32, .3), w.P(b + .3, .38), w.P(b, .38)]
    c.poly(body, BRED, INK, max(1, w.L(.015)))
    hl = w.P(x - .06, .22); c.circ(hl[0], hl[1], max(2, w.L(.03)), WHT)
    for wx in (b + .1, x - .12):
        P = w.P(wx, .07); c.circ(P[0], P[1], max(3, w.L(.07)), (240, 240, 240), INK, 1)
        c.circ(P[0], P[1], max(1, w.L(.025)), (180, 180, 180))
    if broken < .5:
        s0 = w.P(x - .2, .3); s1 = w.P(x - .28, .5)
        c.line([s0, s1], (230, 230, 230), max(2, w.L(.03)))
        c.line([w.P(x - .36, .52), w.P(x - .2, .48)], (240, 240, 240), max(2, w.L(.04)))

# ---------- crash keyframes ----------
B0 = (-.32, .45, -.05, 1.5, 1.4, -1.5, -1.4, 1.3, 1.4)
LIE_B = (-1.05, .12, -1.55, 1.5, 1.4, 0, 0, -2.4, -2.6)
KF = {
    0: [(0,) + B0, (.15, -.3, .45, .3, 1.5, 1.4, -1.5, -1.4, 1.6, 1.7), (.5,) + B0],
    1: [(0,) + B0, (.12, -.2, .5, .6, 1.2, 1.1, -1.6, -1.5, 2.0, 2.1), (.45, -.3, .45, .25, 1.5, 1.4, -1.5, -1.4, 1.2, 1.3),
        (1.0, -.33, .45, -.1, 1.5, 1.4, -1.5, -1.4, .9, 1.0)],
    2: [(0,) + B0, (.12, -.2, .8, .15, .8, .7, -1.2, -1.1, 2.6, 2.7), (.3, -.5, .55, -.6, 1.0, .9, -.6, -.5, 2.0, 2.3),
        (.6, -.95, .2, -1.4, 1.4, 1.3, -.2, -.1, -1.5, -2.0), (1.0,) + LIE_B],
    3: [(0,) + B0, (.08, -.18, 1.0, .2, .6, .5, -1.0, -.9, 2.8, 2.9), (.25, -.6, .9, -.8, 1.2, 1.0, -.6, -.5, 1.6, 2.0),
        (.55, -1.2, .25, -1.45, 1.5, 1.4, -.1, -.1, -1.8, -2.2), (1.0, -1.35, .12, -1.55, 1.5, 1.4, 0, 0, -2.4, -2.6)],
    4: [(0,) + B0, (.06, .2, .9, 1.0, .3, .2, -.4, -.3, 2.9, 3.0), (.3, 1.3, .9, 1.5, -.3, -.5, 0, 0, 3.0, 3.1),
        (.6, 2.0, .2, 1.55, -1.4, -1.5, 0, 0, 2.8, 2.9), (1.0, 2.1, .12, 1.55, -1.5, -1.45, 0, 0, 2.7, 2.9)],
}

def draw_crash(w, i, tau, who, t):
    door = [0, 0, .1, .7, 0][i] * ease(pr(tau, 0, .1))
    street(w, door, gone=(i == 4 and tau > .04))
    if i == 4 and tau > .04:
        debris(w, (.05, 1.2), min(tau, .8), 1.0, DOOR, n=12, spread=3.0, seed=3)
    br = 0 if i < 2 else (.6 * ease(pr(tau, 0, .1)) if i == 2 else 1.0 * (tau > .03))
    bobby(w, 0 if i < 4 else min(1.5, tau * 6), br, seed=i + (7 if who == "cem" else 0), t=t)
    if i >= 2: debris(w, (-.1, .25), min(tau, .8), SEV[i], BRED, n=6 + 3 * i, spread=-1.2 if i < 4 else 2.0, seed=11 + i)
    P = kf(KF[i], tau)
    if who == "cem":
        P = list(P)
        if i >= 1: P[2] += .05 * math.sin(math.pi * pr(tau, .05, .3))
        # flip-flop flying off
        fx = -.1 + 2.5 * tau * (1 + i * .5); fy = max(.03, .1 + 2.5 * tau * (1 + i * .3) - 6 * tau * tau)
        F_ = w.P(fx, fy); w.c.ell(F_[0] - w.L(.1), F_[1] - w.L(.03), F_[0] + w.L(.1), F_[1] + w.L(.04), (40, 140, 220), INK, 1)
    pose(w, who, P, ACC[who], hurt=(i >= 1 and tau > .25), t=t)
    splash_lines(w, w.P(0, 1.0 if i >= 2 else .4), SEV[i], tau)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    M = (bh - 40) / 2.1
    w = Wd(c2, M, -.6 if i < 4 else .3, box=box, gy=bh - 30)
    draw_crash(w, i, tau, who, t)

def riders(w, x):
    for who, dx in (("ali", 0.0), ("cem", -1.3)):
        xx = x + dx; g = ground(xx - .3)
        sub_y = lambda y: y + g
        bobby_on_slope(w, xx, g)
        hx, hy, at, t0, t1, s0, s1, a0, a1 = B0
        pose(w, who, (xx + hx, hy + g, at, t0, t1, s0, s1, a0, a1), ACC[who])

def bobby_on_slope(w, x, g):
    w2 = Wd(w.c, w.M, w.camx, gy=w.gy, camy=-g)
    w2.bx0, w2.by0, w2.bw, w2.bh = w.bx0, w.by0, w.bw, w.bh
    bobby(w2, x)

def approach(c, t, i, u):
    x = -14 + 11 * u
    w = Wd(c, 170, x - .8, gy=1300, camy=ground(x) * .9)
    street(w)
    riders(w, x)
    sp = min(1, SPEEDS[i] / 40)
    for k in range(int(6 * sp)):
        P = w.P(x - 2.0, ground(x) + .2 + k * .15)
        c.line([(P[0] - 260 * sp, P[1]), P], WHT, 5)

def ego(c, t, i, prog):
    vx, vy = 540, 760
    c.rect(0, 0, 1080, vy, SKYC)
    c.rect(0, vy - 10, 1080, 1920, (150, 170, 120))
    c.poly([(vx - 40, vy), (vx + 40, vy), (1300, 1920), (-220, 1920)], ROAD)
    ph = (t * SPEEDS[i] / 6) % 1
    for side in (-1, 1):
        for k in range(7):
            uu = (k + ph) / 7; s = uu * uu
            x = vx + side * (90 + 1100 * s); yb = vy + 700 * s
            hh = 40 + 900 * s; ww = 60 + 700 * s
            c.rect(x if side > 0 else x - ww, yb - hh, x + ww if side > 0 else x, yb, (215, 200, 178) if k % 2 else (200, 210, 220), out=INK, w=2)
    for k in range(8):
        uu = (k + ph) / 8; y = vy + 1160 * uu * uu
        c.line([(vx, y), (vx, y + 30 * uu * uu + 4)], WHT, 4 + 10 * uu)
    sc = .06 + 2.2 * prog ** 2.5
    c.rect(vx - 300 * sc, vy - 330 * sc, vx + 300 * sc, vy + 10, HOUSE, out=INK, w=3)
    c.rect(vx - 220 * sc, vy - 230 * sc, vx + 220 * sc, vy + 10, DOOR, out=INK, w=3)
    for k in range(1, 5):
        y = vy + 10 - k * 48 * sc
        c.line([(vx - 220 * sc, y), (vx + 220 * sc, y)], DOORL, 3)
    # bobby car hood + steering wheel + knees
    c.poly([(220, 1920), (860, 1920), (760, 1520), (320, 1520)], BRED, INK, 4)
    c.ell(420, 1440, 660, 1560, (240, 240, 240), INK, 5)
    c.ell(470, 1470, 610, 1530, BRED)
    for kx in (300, 780):
        c.ell(kx - 90, 1560, kx + 90, 1720, PANTS, INK, 3)
        c.ell(kx - 70, 1580, kx + 70, 1700, BOOT)
    for hx in (440, 640):
        c.ell(hx - 45, 1460, hx + 45, 1530, (30, 30, 34), INK, 2)
    # helmet visor edge
    c.chord(-200, -620, 1280, 380, 0, 180, ALIJ)

def names_bg(c, t):
    w = Wd(c, 170, -5.0, gy=1300)
    street(w)

def side_static(c, t):
    w = Wd(c, 260, -1.3, gy=1250)
    street(w)
    riders(w, -.3)

def door_bg(c, t):
    w = Wd(c, 150, 1.0, gy=1350)
    street(w)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, ROAD)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Ali trägt Helm", bg=side_static, rows=[(None, "n", "HELM ✓", GRN, 40, 330), ("Knieschoner", "n", "KNIESCHONER ✓", GRN, 40, 430),
         ("Cem trägt", "n", "CEM: FLIP-FLOPS ✗", RED, 40, 540), ("Problem", "stamp", "PROBLEM", RED, 60, 700)]),
    dict(at="Denn ein Bobby-Car", title=("BREMSE?", WHT, 90), rows=[("keine", "big", "KEINE", RED, 150, 620),
         ("Die Bremse", "n", "DIE BREMSE = DEINE FÜSSE", ORG, 32, 820)]),
    dict(at="Das Bobby-Car gibt", title=("BOBBY-CAR", (235, 60, 50), 90), rows=[("1972", "big", "SEIT 1972", WHT, 100, 520),
         ("Millionen", "n", "ÜBER 20 MIO. VERKAUFT", YEL, 34, 660), ("maximal", "n", "TRÄGT MAX. 50 KG", WHT, 34, 760),
         ("wiegt", "big", "ALI: 80 KG", ORG, 90, 900), ("Egal", "stamp", "EGAL", RED, 70, 1060)]),
    dict(at="Unten an der", bg=door_bg, rows=[("Garagentor", "stamp", "DAS GARAGENTOR", RED, 56, 420)]),
]
CARDS = [
    dict(at="Kurzer Fakt", after_round=3, title=("ECHTE RENNEN", YEL, 76), rows=[("Bobby-Car-Rennen", "n", "BOBBY-CAR-RENNEN GIBT ES WIRKLICH", WHT, 22, 470),
         ("Marcel", "n", "2022 · MARCEL PAUL (HESSEN)", WHT, 28, 560), ("Original", "n", "GANZ NORMALES ORIGINAL", ORG, 28, 650),
         ("106", "big", "106 KM/H", RED, 120, 800), ("Bergab", "n", "BERGAB, OHNE MOTOR", YEL, 32, 950)]),
    dict(at="Und es geht", after_round=4, title=("NOCH SCHNELLER", RED, 76), rows=[("umgebauten", "n", "UMGEBAUTES BOBBY-CAR", WHT, 30, 480),
         ("Österreich", "n", "MARCEL PAUL · ÖSTERREICH", WHT, 28, 570), ("149,875", "big", "149,875 KM/H", RED, 96, 730),
         ("Offiziell", "n", "OFFIZIELLER REKORD", YEL, 32, 880)]),
]
FACTS = [
    [("Kleinkind", "TEMPO: KLEINKIND", WHT), ("Sturz", "≈ STURZ AUS 10 CM", YEL), ("tippt", "ALI TIPPT ANS TOR", GRN),
     ("Cem bremst", "CEM BREMST MIT FLIP-FLOPS", ORG), ("Einer", "→ EINER IST WEG", ORG), ("Sonst", "SONST NICHTS", GRN)],
    [("Sturz", "≈ STURZ AUS 1,6 M", YEL), ("Knieschonern", "ALI: KNIE GEPRELLT", ORG), ("fliegen", "CEM: FLIP-FLOPS WEG", WHT),
     ("Zehen", "ZEHEN + KINN ANS TOR", RED), ("Zeh", "ZEH GEBROCHEN", RED), ("Platzwunde", "+ PLATZWUNDE", RED)],
    [("Stadttempo", "STADTTEMPO", WHT), ("Sturz", "≈ STURZ AUS 10 M", YEL), ("bricht", "BOBBY-CAR BRICHT", ORG),
     ("Schlüsselbein", "ALI: SCHLÜSSELBEIN", RED), ("Gehirnerschütterung", "CEM: GEHIRNERSCHÜTTERUNG", RED), ("Handgelenke", "+ BEIDE HANDGELENKE", RED)],
    [("Weltrekord", "WELTREKORD-TEMPO", YEL), ("Sturz", "≈ STURZ AUS 44 M", YEL), ("Garagentor:", "TOR: EINGEDRÜCKT", WHT),
     ("Plastiksplitter", "NUR NOCH SPLITTER", ORG), ("lebensgefährlich", "BEIDE: LEBENSGEFÄHRLICH", RED)],
    [("Sturz", "≈ STURZ AUS 88 M", YEL), ("Tor fliegt", "TOR FLIEGT IN GARAGE", WHT), ("Game", "GAME OVER", RED)],
]
MARKS = [
    [("cem", "foot", "Einer")],
    [("ali", "knee", "Knieschonern"), ("cem", "foot", "Zeh"), ("cem", "face", "Platzwunde")],
    [("ali", "collar", "Schlüsselbein"), ("cem", "head", "Gehirnerschütterung"), ("cem", "wrist", "Handgelenke")],
    [(w_, p, "lebensgefährlich") for w_ in ("ali", "cem") for p in ("head", "chest", "legs")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("OK", GRN, "tippt"), "cem": ("OK", GRN, "Sonst")},
    {"ali": ("PRELLUNG", ORG, "Knieschonern"), "cem": ("ZEH+KINN", RED, "Zeh")},
    {"ali": ("BRUCH", RED, "Schlüsselbein"), "cem": ("SCHWER", RED, "Gehirnerschütterung")},
    {"ali": ("KRITISCH", RED, "lebensgefährlich"), "cem": ("KRITISCH", RED, "lebensgefährlich")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "AUFPRALL", WHT), (150, "TIPPT ANS TOR", GRN), (300, "FLIP-FLOP FLIEGT", ORG)],
    [(0, "AUFPRALL", WHT), (100, "KNIE ANS TOR", ORG), (220, "CEM: ZEHEN + KINN", RED)],
    [(0, "AUFPRALL", WHT), (60, "BOBBY-CAR BRICHT", ORG), (200, "KOPF VORAN INS TOR", RED)],
    [(0, "AUFPRALL", WHT), (40, "TOR BEULT EIN", RED), (250, "BEIDE FLIEGEN", RED)],
    [(0, "AUFPRALL", WHT), (30, "TOR REISST AB", RED), (250, "GAME OVER", RED)],
]
OUTRO_LINES = [("Nächstes Mal", "cem", "Nächstes Mal richtige Schuhe!"), ("Und ich nehm", "ali", "Und ich nehm das Laufrad.")]

build(globals())
