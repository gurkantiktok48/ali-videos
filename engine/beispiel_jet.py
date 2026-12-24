import math, random
from c5 import *

WORDS = "jet_w.tsv"
SPEEDS = [10, 30, 60, 90, 110]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("JETSKI", WHT, 100)
VS = ("VS HOLZSTEG", (215, 165, 100))
ACC = {"ali": ("vest",), "cem": ("glasses",)}
LABELS = {"ali": "ALI · SITZT + WESTE", "cem": "CEM · STEHT, OHNE WESTE"}
SIM_TEXT = "JETSKI-SIM"
BG = grad((40, 60, 95), (130, 160, 200))

SKYC = (165, 210, 240)
WATER = (40, 120, 180)
WATERL = (110, 180, 220)
WOOD = (170, 120, 70)
WOODD = (120, 80, 45)
HULL = (240, 244, 248)
HULLC = (20, 170, 170)

def lake(w, t=0., pier=0, ):
    """pier: 0 intact, 1 cracked, 2 broken, 3 splinters."""
    c = w.c
    x0, y0, x1, y1 = w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh
    c.rect(x0, y0, x1, y1, SKYC)
    hz = w.P(0, 3.0)[1]
    for k in range(-2, 6):
        hx = x0 + ((k * 380 - w.camx * w.M * .1) % 2400) - 500
        c.poly([(hx, hz + 30), (hx + 260, hz - 60), (hx + 520, hz + 30)], (120, 160, 130))
    g = w.P(0, 0)[1]
    c.rect(x0, g, x1, y1, WATER)
    xl = w.camx - w.bw / 2 / w.M - 1
    for k in range(int(w.bw / w.M / .6) + 4):
        xm = xl + k * .6 + (t * .8) % .6
        P = w.P(xm, 0); c.arc(P[0] - w.L(.25), P[1] - w.L(.05), P[0] + w.L(.25), P[1] + w.L(.08), 200, 340, WATERL, max(1, w.L(.03)))
    if pier >= 3:
        return
    # pier: posts + deck from x=0 to the right
    for px in (.1, 2.2, 4.4, 6.6, 8.8):
        a = w.P(px, 1.0); b = w.P(px + .2, -1.5)
        c.rect(a[0], a[1], b[0], min(b[1], y1), WOODD, out=INK, w=1)
    if pier == 2:
        pts = [w.P(1.6, 1.05), w.P(10, 1.05), w.P(10, .9), w.P(1.4, .9)]
        c.poly(pts, WOOD, INK, 1)
        c.poly([w.P(-.1, 1.0), w.P(1.2, 1.4), w.P(1.25, 1.25), w.P(-.05, .85)], WOOD, INK, 1)
    else:
        a = w.P(0, 1.05); b = w.P(10, .9)
        c.rect(a[0], a[1], b[0], b[1], WOOD, out=INK, w=1)
        for k in range(1, 20):
            p = w.P(k * .5, 1.05); q = w.P(k * .5, .9)
            c.line([p, q], WOODD, 1)
        a = w.P(-.02, 1.05); b = w.P(.2, -.3)
        c.rect(a[0], a[1], b[0], b[1], WOODD, out=INK, w=1)
        if pier == 1:
            P = w.P(.1, .5)
            c.line([P, w.P(.0, .9), w.P(.15, 1.0)], INK, max(2, w.L(.03)))

def jetski(w, xf, tilt=0.0, crush=0.0, y=0.0):
    """Jet ski with its nose at xf."""
    c = w.c
    L = 2.8 - crush
    b = xf - L
    piv = (xf, y + .2)
    T = lambda x, yy: w.P(*rotp((x, yy + y), piv, -tilt))
    hull = [T(b, .45), T(b, -.05), T(xf - .6, -.12), T(xf, .3), T(xf - .3, .5)]
    c.poly(hull, HULL, INK, max(1, w.L(.02)))
    c.poly([T(b + .1, .3), T(xf - .3, .3), T(xf - .1, .2), T(xf - .55, -.05), T(b + .1, .05)], HULLC)
    c.poly([T(b + .3, .65), T(b + 1.6, .65), T(b + 1.7, .5), T(b + .2, .5)], (30, 34, 44))
    c.line([T(xf - .8, .5), T(xf - .75, 1.0)], (60, 60, 70), max(2, w.L(.05)))
    c.line([T(xf - .85, 1.0), T(xf - .55, 1.05)], (30, 30, 36), max(2, w.L(.06)))

A0 = (-1.25, .78, .15, 1.3, 1.2, -1.2, -1.1, 1.0, 1.1)
C0 = (-1.15, 1.25, .35, .15, -.1, 0, 0, .75, .85)
KF = {
    ("ali", 0): [(0,) + A0, (.15, -1.22, .78, .45, 1.3, 1.2, -1.2, -1.1, 1.2, 1.3), (.5,) + A0],
    ("ali", 1): [(0,) + A0, (.12, -1.05, .82, 1.0, 1.3, 1.2, -1.2, -1.1, 1.6, 1.7), (.45, -1.2, .78, .5, 1.3, 1.2, -1.2, -1.1, 1.0, 1.1),
                 (1.0, -1.25, .78, .35, 1.3, 1.2, -1.2, -1.1, .9, 1.0)],
    ("ali", 2): [(0,) + A0, (.1, -.75, 1.0, 1.3, .8, .7, -.6, -.5, 2.4, 2.5), (.3, -.5, .4, .4, .3, .2, -.3, -.2, 1.5, 1.8),
                 (.6, -.4, -.25, -.1, .2, .1, -.2, -.1, 2.5, 2.8), (1.0, -.4, -.25, -.15, .2, .1, -.2, -.1, 2.6, 2.9)],
    ("cem", 0): [(0,) + C0, (.15, -1.25, 1.2, -.5, .4, .1, 0, 0, -1.5, -1.8), (.4, -2.0, .4, -1.2, 1.0, .8, 0, 0, -2.4, -2.6),
                 (.7, -2.4, -.35, -.7, .6, .4, 0, 0, -2.4, -2.6), (1.0, -2.4, -.4, -.2, .2, .1, 0, 0, 2.6, 2.8)],
    ("cem", 1): [(0,) + C0, (.1, -.8, 1.5, 1.3, -.5, -.7, 0, 0, 2.4, 2.5), (.2, -.78, 1.2, 1.35, -.9, -1.1, 0, 0, 2.8, 2.9),
                 (.5, -.5, -.3, 1.0, -1.0, -1.2, 0, 0, 2.6, 2.8), (1.0, -.4, -.95, .8, -.9, -1.1, 0, 0, 2.4, 2.6)],
}

def flight(i, tau, who):
    """Rounds 4/5: both fly over the pier and land in the water."""
    u = ease(pr(tau, .02, .7))
    x = -1.2 + (7 + 3 * (i - 3)) * u
    y = (.9 if who == "ali" else 1.3) + 3.2 * math.sin(math.pi * u) * (1 if u < 1 else 0) - (.0 if u < .95 else 1.2 * (u - .95) / .05)
    y = max(-.3, y)
    at = 1.3 + 3.5 * u
    return (x, y, at, -.6, -.9, 0, 0, 2.9, 3.0)

def draw_crash(w, i, tau, who, t):
    pier = [0, 0, 1, 2, 3][i] if tau > .03 else 0
    lake(w, t, pier)
    if i >= 3 and tau > .03:
        debris(w, (.5, 1.0), min(tau, .9), SEV[i], WOOD, n=10 + 4 * (i - 3), spread=2.5, seed=5 + i)
    tilt = [0, 0, .15, .35, .5][i] * ease(pr(tau, 0, .12))
    crush = [0, .02, .2, .4, .6][i] * ease(pr(tau, 0, .1))
    jetski(w, 0 + [0, 0, .25, .4, .5][i] * ease(pr(tau, 0, .1)), tilt, crush)
    acc = ACC[who] if not (who == "cem" and tau > .1) else ()
    if i >= 3: P = flight(i, tau, who)
    else: P = kf(KF[(who, min(i, 2 if who == "ali" else 1))], tau)
    pose(w, who, P, acc, hurt=(i >= 1 and tau > .25), t=t)
    if who == "cem" and tau > .08:
        gx = -.6 + 3 * tau; gy = max(-.05, 1.9 + 2 * tau - 6 * tau * tau)
        G_ = w.P(gx, gy); w.c.rect(G_[0] - w.L(.1), G_[1] - w.L(.03), G_[0] + w.L(.1), G_[1] + w.L(.03), (10, 10, 14), r=3)
    # splash where someone hits the water
    hy = P[1]
    if hy < .1:
        S = w.P(P[0], 0)
        for k in range(8):
            a = math.pi * (k + .5) / 8
            L = w.L(.5) * (1 + SEV[i])
            w.c.circ(S[0] + math.cos(a) * L, S[1] - math.sin(a) * L * .8, max(2, w.L(.06)), WHT)
    if hy < 0:
        S = w.P(-5, 0); E = w.P(15, -2)
        w.c.d.rectangle([S[0] * K, S[1] * K, E[0] * K, E[1] * K], fill=None)
    splash_lines(w, w.P(0, .9), SEV[i], tau)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    M = (bh - 40) / 2.9
    cx = -.9
    if i >= 3: cx = flight(i, tau, who)[0] * .85 - .2
    w = Wd(c2, M, cx, box=box, gy=bh - 110)
    draw_crash(w, i, tau, who, t)

def riders(w, x, t=0.):
    for who, dx in (("ali", 0.0), ("cem", -4.0)):
        xx = x + dx
        jetski(w, xx)
        P = (A0 if who == "ali" else C0)
        pose(w, who, (xx + P[0],) + P[1:], ACC[who])

def approach(c, t, i, u):
    x = -22 + 19 * u
    w = Wd(c, 140, x - 1.5, gy=1250)
    lake(w, t)
    riders(w, x, t)
    sp = min(1, SPEEDS[i] / 50)
    for k in range(int(6 * sp)):
        P = w.P(x - 3.0, .1 + k * .2)
        c.line([(P[0] - 300 * sp, P[1]), P], WHT, 5)

def ego(c, t, i, prog):
    vx, vy = 540, 760
    c.rect(0, 0, 1080, vy, SKYC)
    c.poly([(0, vy + 10), (300, vy - 60), (600, vy + 10)], (120, 160, 130))
    c.poly([(500, vy + 10), (800, vy - 40), (1080, vy + 10)], (120, 160, 130))
    c.rect(0, vy, 1080, 1920, WATER)
    ph = (t * SPEEDS[i] / 8) % 1
    for k in range(14):
        uu = (k + ph) / 14; y = vy + 1160 * uu * uu
        for j in range(-3, 4):
            x = vx + j * (40 + 600 * uu * uu) + (k % 2) * 60 * uu
            c.arc(x - 20 - 60 * uu, y - 4, x + 20 + 60 * uu, y + 10 + 10 * uu, 200, 340, WATERL, 2 + 4 * uu)
    sc = .05 + 2.0 * prog ** 2.5
    c.rect(vx - 600 * sc, vy - 60 * sc, vx + 600 * sc, vy + 10 * sc, WOOD, out=INK, w=3)
    for k in range(-4, 5):
        x = vx + k * 140 * sc
        c.rect(x - 14 * sc, vy + 10 * sc, x + 14 * sc, vy + 160 * sc, WOODD)
    # jet ski nose + handlebar + hands
    c.poly([(140, 1920), (940, 1920), (620, 1480), (460, 1480)], HULL, INK, 5)
    c.poly([(380, 1920), (700, 1920), (580, 1560), (500, 1560)], HULLC)
    c.rect(180, 1640, 900, 1700, (30, 30, 36), r=26, out=INK, w=3)
    for hx in (260, 820):
        c.ell(hx - 60, 1610, hx + 60, 1730, SKINC, INK, 3)
    c.line([(800, 1700), (700, 1840), (560, 1880)], RED, 6)

def names_bg(c, t):
    w = Wd(c, 150, -6.0, gy=1250)
    lake(w, t)

def side_static(c, t):
    w = Wd(c, 210, -2.6, gy=1250)
    lake(w, t)
    jetski(w, -.6); pose(w, "ali", (-.6 + A0[0],) + A0[1:], ACC["ali"])
    w2 = Wd(c, 210, -2.6 + 4.0, gy=1250)
    jetski(w2, -1.2); pose(w2, "cem", (-1.2 + C0[0],) + C0[1:], ACC["cem"])

def pier_bg(c, t):
    w = Wd(c, 150, 1.0, gy=1250)
    lake(w, t)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, (220, 205, 160))

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Ali sitzt", bg=side_static, rows=[(None, "n", "ALI SITZT ✓", GRN, 34, 300), ("Schwimmweste", "n", "SCHWIMMWESTE ✓", GRN, 34, 380),
         ("Notaus", "n", "NOTAUS-LEINE ✓", GRN, 34, 460), ("Cem steht", "n", "CEM STEHT ✗", RED, 34, 560),
         ("Ohne Weste", "n", "OHNE WESTE ✗", RED, 34, 640), ("Sonnenbrille", "stamp", "SONNENBRILLE", ORG, 48, 780)]),
    dict(at="Die schnellsten", title=("JETSKI", WHT, 90), rows=[("110", "big", "≈ 110 KM/H", YEL, 100, 520),
         ("Serien", "n", "SCHNELLSTE SERIEN-JETSKIS", WHT, 28, 650), ("Wasser", "n", "AUF DEM WASSER:", WHT, 32, 760),
         ("keine", "big", "KEINE BREMSE", RED, 84, 880), ("rutscht", "n", "GAS WEG → RUTSCHT WEITER", ORG, 28, 1010)]),
    dict(at="Vor uns", bg=pier_bg, rows=[("Holzsteg", "stamp", "DER HOLZSTEG", (170, 110, 60), 60, 420)]),
]
CARDS = [
    dict(at="Kurzer Fakt", after_round=3, title=("KLIPPENSPRINGER", YEL, 70), rows=[("Red", "n", "RED BULL CLIFF DIVING", WHT, 32, 470),
         ("28", "big", "BIS 28 M", WHT, 100, 610), ("84", "big", "≈ 84 KM/H", RED, 110, 770), ("aufs", "n", "AUFS WASSER", WHT, 32, 900),
         ("trainieren", "n", "JAHRELANGES TRAINING", ORG, 30, 990)]),
]
FACTS = [
    [("Sturz", "≈ STURZ AUS 40 CM", YEL), ("stupst", "JETSKI STUPST AN", GRN), ("Gleichgewicht", "CEM: BALANCE WEG", ORG),
     ("fällt", "→ INS WASSER", ORG), ("Sonnenbrille", "SONNENBRILLE: WEG", WHT), ("Sonst", "SONST NICHTS", GRN)],
    [("Sturz", "≈ STURZ AUS 3,5 M", YEL), ("Brust", "ALI: BRUST AUF LENKER", ORG), ("fliegt", "CEM: ÜBER DEN LENKER", RED),
     ("Platzwunde", "PLATZWUNDE", RED), ("Gehirnerschütterung", "+ GEHIRNERSCHÜTTERUNG", RED), ("unter", "OHNE WESTE: GEHT UNTER", RED),
     ("zieht", "ALI ZIEHT IHN RAUS", GRN)],
    [("Sturz", "≈ STURZ AUS 14 M", YEL), ("bohrt", "JETSKI BOHRT SICH REIN", ORG), ("Rippen", "ALI: RIPPEN + SCHLÜSSELBEIN", RED),
     ("Kopf", "CEM: KOPF + WIRBELSÄULE", RED), ("Bewusstlos", "BEWUSSTLOS IM WASSER", RED), ("Weste", "WESTE HÄTTE GEHOLFEN", GRN)],
    [("Sturz", "≈ STURZ AUS 32 M", YEL), ("bricht", "STEG BRICHT", WHT), ("fliegen", "BEIDE FLIEGEN DRÜBER", ORG),
     ("Beton", "WASSER ≈ BETON", RED), ("lebensgefährlich", "BEIDE: LEBENSGEFÄHRLICH", RED)],
    [("Vollgas", "VOLLGAS", WHT), ("Sturz", "≈ STURZ AUS 48 M", YEL), ("Holzsplitter", "STEG: HOLZSPLITTER", ORG), ("Game", "GAME OVER", RED)],
]
MARKS = [
    [],
    [("ali", "chest", "Brust"), ("cem", "face", "Platzwunde"), ("cem", "head", "Gehirnerschütterung")],
    [("ali", "chest", "Rippen"), ("ali", "collar", "Schlüsselbein"), ("cem", "head", "Kopf"), ("cem", "back", "Wirbelsäule")],
    [(w_, p, "lebensgefährlich") for w_ in ("ali", "cem") for p in ("head", "chest", "legs")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("OK", GRN, "stupst"), "cem": ("NASS", ORG, "fällt")},
    {"ali": ("PRELLUNG", ORG, "Prellung"), "cem": ("SCHWER", RED, "Platzwunde")},
    {"ali": ("BRÜCHE", RED, "Rippen"), "cem": ("KRITISCH", RED, "Bewusstlos")},
    {"ali": ("KRITISCH", RED, "lebensgefährlich"), "cem": ("KRITISCH", RED, "lebensgefährlich")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "AUFPRALL", WHT), (150, "STUPSER", GRN), (300, "CEM KIPPT INS WASSER", ORG)],
    [(0, "AUFPRALL", WHT), (100, "BRUST AUF LENKER", ORG), (200, "CEM FLIEGT", RED)],
    [(0, "AUFPRALL", WHT), (60, "NASE BOHRT SICH REIN", ORG), (200, "KOPF AN BALKEN", RED)],
    [(0, "AUFPRALL", WHT), (50, "STEG BRICHT", RED), (250, "FLUG ÜBER DEN STEG", RED)],
    [(0, "AUFPRALL", WHT), (20, "STEG ZERSPLITTERT", RED), (250, "GAME OVER", RED)],
]
OUTRO_LINES = [("Okay,", "cem", "Okay, ich zieh die Weste an."), ("Und ich nehm", "ali", "Und ich nehm das Tretboot.")]

build(globals())
