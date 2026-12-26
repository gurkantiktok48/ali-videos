import math, random
from c5 import *

WORDS = "scooter_w.tsv"
SPEEDS = [5, 10, 15, 30, 160]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("AUTOSCOOTER", (255, 120, 200), 100)
VS = ("ALI RAMMT CEM", WHT)
ACC = {"ali": (), "cem": ()}
LABELS = {"ali": "ALI · RAMMT", "cem": "CEM · WIRD GERAMMT"}
SIM_TEXT = "KIRMES-SIM"
PANEL_TITLE = "VERLETZUNGEN"
BG = grad((30, 10, 50), (70, 20, 90))

# visual speed (m per slow-mo unit) and contact time in the slow-mo window
VIS = [2.0, 3.5, 5.0, 4.0, 22.0]
TC = [.3, .3, .3, .3, .15]
NOD = [.12, .22, .55, .5, 1.3]     # neck whip amplitude (rad)

FLOOR = (70, 74, 86)
FLOORL = (95, 100, 114)
CEIL = (40, 36, 54)
BANDE = (230, 200, 40)
CARA = (232, 70, 50)      # Ali: red scooter
CARC = (40, 130, 230)     # Cem: blue scooter
RUB = (24, 24, 28)
BULBS = [(255, 220, 90), (255, 90, 160), (90, 220, 255), (140, 255, 120)]

# ---------------- arena ----------------
def lights(c, x0, x1, y, t, n=14, r=9):
    for k in range(n):
        x = x0 + (x1 - x0) * (k + .5) / n
        on = (int(t * 6) + k) % 3 != 0
        col = BULBS[k % 4] if on else (70, 60, 80)
        c.circ(x, y, r, col, INK, 1)

def arena(w, t, bande_broken=0.0, seed=0):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, (34, 14, 52))
    g0 = w.P(0, 0)[1]
    top = w.P(0, 3.2)[1]
    # ceiling grid
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, max(w.by0, top), CEIL)
    gx0 = w.camx - w.bw / 2 / w.M - 1
    for k in range(int(w.bw / w.M / .5) + 4):
        xx = math.floor(gx0 / .5) * .5 + k * .5
        P = w.P(xx, 3.2)
        c.line([(P[0], max(w.by0, top - w.L(.25))), (P[0], top)], (90, 90, 110), max(1, w.L(.02)))
    c.line([(w.bx0, top), (w.bx0 + w.bw, top)], (120, 120, 140), max(2, w.L(.04)))
    lights(c, w.bx0, w.bx0 + w.bw, top + w.L(.12), t, n=max(6, int(w.bw / 70)), r=max(3, w.L(.06)))
    # back wall with stripes
    c.rect(w.bx0, top + w.L(.25), w.bx0 + w.bw, g0, (60, 22, 80))
    for k in range(int(w.bw / w.M) + 3):
        xx = math.floor(w.camx - w.bw / 2 / w.M) + k
        P = w.P(xx, 0)
        c.poly([(P[0], g0 - w.L(.9)), (P[0] + w.L(.5), g0 - w.L(.9)), (P[0] + w.L(.5), g0), (P[0], g0)], (75, 30, 100))
    # floor
    c.rect(w.bx0, g0, w.bx0 + w.bw, w.by0 + w.bh, FLOOR)
    for k in range(int(w.bw / w.M / .7) + 3):
        xx = math.floor((w.camx - w.bw / 2 / w.M) / .7) * .7 + k * .7
        P = w.P(xx, 0)
        c.line([(P[0], g0), (P[0] - w.L(.4), w.by0 + w.bh)], FLOORL, max(1, w.L(.02)))
    # bande on the right (x = 3.4)
    if bande_broken < 1:
        a = w.P(3.4, .55); b = w.P(3.9, 0)
        c.rect(a[0], a[1], b[0], b[1], BANDE, out=INK, w=2)
        for k in range(3):
            y = .1 + k * .17
            c.line([w.P(3.4, y), w.P(3.9, y)], (40, 40, 40), max(1, w.L(.03)))

def scooter(w, x, who, face=1, nod=0.0, hurt=False, t=0.0, spin=0.0, lift=0.0, spark=False, wheel_hit=0.0):
    """Bumper car, centre at x (m). face=+1 drives to +x. nod = head angle (rad, + = backwards)."""
    c = w.c
    col = CARA if who == "ali" else CARC
    dark = tuple(int(v * .65) for v in col)
    cx, cy = x, .45 + lift
    def P(dx, dy):
        dx *= face
        if spin:
            ca, sa = math.cos(spin), math.sin(spin)
            dx, dy = ca * dx - sa * dy, sa * dx + ca * dy
        return w.P(cx + dx, cy + dy)
    lw = max(1, w.L(.02))
    # pole to ceiling (only when on the ground)
    if lift < .05 and abs(spin) < .1:
        p0 = P(-.75, .35); top = w.P(0, 3.2)[1]
        c.line([p0, (p0[0] - face * w.L(.1), top)], (170, 170, 180), max(2, w.L(.05)))
        if spark or int(t * 9 + x * 3) % 4 == 0:
            for k in range(5):
                a = k * 1.25 + t * 20
                c.line([(p0[0] - face * w.L(.1), top), (p0[0] - face * w.L(.1) + math.cos(a) * w.L(.18), top + abs(math.sin(a)) * w.L(.18))], YEL, max(1, w.L(.02)))
    # rubber ring
    ring = [P(-1.05, -.25), P(1.05, -.25), P(1.12, -.05), P(1.05, .12), P(-1.05, .12), P(-1.12, -.05)]
    c.poly(ring, RUB, INK, lw)
    # body
    bodyp = [P(-.95, .1), P(.95, .1), P(.9, .45), P(.4, .55), P(-.2, .55), P(-.55, 1.05), P(-.95, 1.05), P(-1.0, .5)]
    c.poly(bodyp, col, INK, lw)
    c.line([P(-.9, .3), P(.85, .3)], dark, max(1, w.L(.06)))
    # number / star
    S = P(-.7, .72); c.text(S[0], S[1], "★", max(6, w.L(.28)), fill=YEL, sw=0)
    # driver
    hip = P(-.35, .55)
    sh = P(-.3, 1.05)
    c.line([hip, sh], JACK[who], max(3, w.L(.26)))
    # arms to steering wheel
    wh = P(.25 - .08 * wheel_hit, .85)
    c.line([sh, wh], JACK[who], max(2, w.L(.09)))
    c.line([P(.15, .55), wh], (40, 40, 44), max(2, w.L(.05)))
    W0 = P(.25, .85); c.ell(W0[0] - w.L(.05), W0[1] - w.L(.14), W0[0] + w.L(.05), W0[1] + w.L(.14), None, (30, 30, 34), max(2, w.L(.04)))
    # head with neck whip (nod > 0: head goes back, against driving dir)
    a = -nod
    hx = -.3 + .35 * math.sin(a); hy = 1.05 + .35 * math.cos(a)
    H = P(hx, hy)
    r = max(3, w.L(.16))
    c.circ(H[0], H[1], r, SKINC, INK, 1)
    c.chord(H[0] - r, H[1] - r * 1.1, H[0] + r, H[1] + r * .4, 180, 360, HAIR)
    E = (H[0] + face * r * .45, H[1] - r * .05); c.circ(E[0], E[1], max(1, r * .13), INK)
    if hurt:
        for k in range(3):
            aa = t * 6 + k * 2.1
            c.text(H[0] + math.cos(aa) * r * 2, H[1] - r * 1.8 + math.sin(aa) * r * .5, "★", max(8, r * 1.1), fill=YEL, sw=0)

def bump_flash(w, P, k, col=YEL, n=10, sev=.5):
    splash_lines(w, P, sev, k, col, n)
    if k < .12:
        w.c.text(P[0], P[1] - w.L(1.1), "BUMM!", w.L(.45) * (1 + sev * .6), fill=col, sw=8)

def crash_side(w, i, tau, who, t):
    tc = TC[i]; v = VIS[i]
    k = tau - tc
    sev = SEV[i]
    if i == 4:
        broken = k > .08
        arena(w, t, 1.0 if broken else 0.0)
        if broken:
            debris(w, (3.6, .4), min(1, k - .08), 1.0, BANDE, n=16, spread=4.0, seed=31)
    else:
        arena(w, t)
    if i == 3:
        # head-on: Ali from the left, Cem from the right, both bounce back (elastic)
        if k < 0:
            xa = -1.12 + v * k; xc = 1.12 - v * k
            na = nc = 0
        else:
            xa = -1.12 - v * .9 * k; xc = 1.12 + v * .9 * k
            na = nc = -NOD[i] * math.sin(min(math.pi, k * 9)) * math.exp(-k * 2)
        scooter(w, xa, "ali", 1, na, hurt=k > .15, t=t, wheel_hit=1 if 0 < k < .3 else 0)
        scooter(w, xc, "cem", -1, nc, hurt=k > .15, t=t, wheel_hit=1 if 0 < k < .3 else 0)
        if k >= 0: bump_flash(w, w.P(0, .5), k * 1.5, RED, 12, 1.0)
        return
    # rear impact: Cem stands (rear at 0, centre at 1.12), Ali comes from the left
    if k < 0:
        xa = -1.12 + v * k; xc = 1.12; nc = 0
    else:
        xa = -1.12 + v * .05 * min(k, .2)
        if i == 4:
            fly = k
            xc = 1.12 + 6.5 * fly
            lift = max(0.0, 7 * fly - 5 * fly * fly)
            scooter(w, xa + 2.0 * k, "ali", 1, -.3, hurt=False, t=t, wheel_hit=1)
            scooter(w, xc, "cem", 1, 1.3, hurt=True, t=t, spin=-3 * fly, lift=lift)
            bump_flash(w, w.P(0, .6), k * 2, RED, 14, 1.0)
            return
        xc = 1.12 + v * .9 * k
        nc = NOD[i] * math.sin(min(math.pi, k * 10)) * math.exp(-k * 3)
    scooter(w, xa, "ali", 1, -.1 * (k > 0) * math.exp(-max(0, k) * 4), t=t, wheel_hit=1 if 0 < k < .2 else 0)
    scooter(w, xc, "cem", 1, nc, hurt=(i == 2 and k > .2), t=t)
    if k >= 0:
        bump_flash(w, w.P(0, .5), k * 1.5, YEL if i < 2 else ORG, 8 + 2 * i, sev)
    if k > 0 and i == 2:
        H = w.P(xc - .3, 1.6)
        w.c.text(H[0], H[1] - w.L(.4), "NACKEN!", w.L(.28), fill=RED, sw=6)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    M = (bh - 40) / 3.4
    cam = -.6 if who == "ali" else .9
    if i == 4: cam = .8
    w = Wd(c2, M, cam, box=box, gy=bh - 40)
    crash_side(w, i, tau, who, t)

# ---------------- full-screen views ----------------
def approach(c, t, i, u):
    sp = min(1, SPEEDS[i] / 30)
    xa = -7 + 4.5 * u
    w = Wd(c, 150, xa + 1.6, gy=1300)
    arena(w, t, seed=2)
    scooter(w, 0.0 + .4 * math.sin(t * 2), "cem", 1, 0, t=t)
    scooter(w, xa, "ali", 1, 0, t=t)
    for k in range(int(3 + 6 * sp)):
        P = w.P(xa - 1.15, .2 + k * .12)
        c.line([(P[0] - 260 * sp - 40, P[1]), P], WHT, 4)
    if i == 4:
        P = w.P(xa - 1.2, .6)
        for k in range(6):
            c.circ(P[0] - 40 - k * 35, P[1] + 10 * math.sin(t * 20 + k), 18 + k * 4, (200, 200, 210) if k % 2 else ORG)

def ego(c, t, i, prog):
    vx, vy = 480, 760
    c.rect(0, 0, 1080, 420, CEIL)
    for k in range(12):
        x = k * 100 - (t * 120 * (1 + i)) % 100
        c.line([(x, 0), (x + 60, 420)], (80, 80, 100), 3)
    lights(c, 0, 1080, 430, t, 12, 14)
    c.rect(0, 445, 1080, vy, (60, 22, 80))
    c.rect(0, vy, 1080, 1920, FLOOR)
    ph = (t * (1 + i)) % 1
    for k in range(10):
        uu = (k + ph) / 10; y = vy + 1160 * uu * uu
        c.line([(0, y), (1080, y)], FLOORL, 2 + 4 * uu)
    # Cem's scooter from behind, growing (head-on in round 4: from the front)
    sc = .25 + 1.9 * prog ** 2.2
    y0 = vy + 40 + 340 * prog ** 2
    col = CARC
    c.rect(vx - 260 * sc, y0 - 40 * sc, vx + 260 * sc, y0 + 40 * sc, RUB, r=30 * sc)
    c.rect(vx - 230 * sc, y0 - 190 * sc, vx + 230 * sc, y0 - 30 * sc, col, r=40 * sc, out=INK, w=3)
    c.line([(vx + 120 * sc, y0 - 190 * sc), (vx + 140 * sc, 0)], (170, 170, 180), max(2, 10 * sc))
    hy = y0 - 260 * sc
    c.circ(vx, hy, 60 * sc, SKINC if i == 3 else HAIR, INK, 2)
    if i == 3:
        c.circ(vx - 20 * sc, hy - 5 * sc, 7 * sc, INK); c.circ(vx + 20 * sc, hy - 5 * sc, 7 * sc, INK)
        c.chord(vx - 60 * sc, hy - 66 * sc, vx + 60 * sc, hy + 10 * sc, 180, 360, HAIR)
    c.rect(vx - 70 * sc, hy + 50 * sc, vx + 70 * sc, y0 - 150 * sc, CEMJ)
    # own scooter front + steering wheel
    c.poly([(0, 1460), (1080, 1460), (1080, 1920), (0, 1920)], CARA)
    c.poly([(0, 1460), (1080, 1460), (1080, 1500), (0, 1500)], tuple(int(v * .7) for v in CARA))
    c.text(480, 1560, "★", 60, fill=YEL, sw=0)
    c.ell(300, 1380, 660, 1560, None, (20, 20, 24), 30)
    c.line([(480, 1470), (480, 1600)], (20, 20, 24), 26)
    for hx in (310, 650):
        c.circ(hx, 1460, 40, SKINC, INK, 3)
        c.line([(hx, 1480), (hx + (-80 if hx < 480 else 80), 1950)], ALIJ, 70)

def names_bg(c, t):
    w = Wd(c, 150, -1.0, gy=1300)
    arena(w, t, seed=4)

def draw_cars(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p < .03: return
    w = Wd(c, 150 * p, -.2, box=(0, 0, 1080, 1920), gy=1130)
    scooter(w, -1.6, "ali", 1, 0, t=t)
    scooter(w, 1.6, "cem", 1, 0, t=t)
    c.text(w.P(-1.6, 0)[0], 1200, "ALI", 36, fill=ALIJ, sw=6)
    c.text(w.P(1.6, 0)[0], 1200, "CEM", 36, fill=CEMR, sw=6)

def draw_pole(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p < .03: return
    w = Wd(c, 120 * p, .2, gy=1180)
    top = w.P(0, 3.2)[1]
    c.rect(0, top - 40, 1080, top, CEIL)
    c.line([(0, top), (1080, top)], (200, 200, 220), 6)
    scooter(w, 0.8, "ali", 1, 0, t=t, spark=True)
    c.text(830, top + 60, "+ DECKE", 30, fill=YEL, sw=5)
    c.text(830, 1215, "− BODEN", 30, fill=YEL, sw=5)

def study_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 110, .2, box=(40, 860, 1000, 400), gy=860 + 360)
    k = (t * .5) % 1
    crash_side(w, 1, min(.95, k), "cem", t)
    # little sensor + "MRT" icon
    c.rect(820, 880, 980, 940, DARK, r=10, out=GRN, w=3)
    c.text(900, 910, "2,2 G", 28, fill=GRN, sw=0)

def plan_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 110, .2, box=(40, 860, 1000, 400), gy=860 + 360)
    k = (t * .5) % 1
    crash_side(w, 2, min(.95, k), "cem", t)

def outro_bg(c, t):
    w = Wd(c, 150, -1.0, gy=1380)
    arena(w, t, seed=8)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Beide sitzen", bg=names_bg, title=("KIRMES", YEL, 90), rows=[(None, "draw", draw_cars, None, 0, 0),
         ("Plan", "n", "ALIS PLAN:", WHT, 40, 500), ("abschießen", "n", "CEM VON HINTEN RAMMEN", RED, 34, 600),
         ("ahnt", "n", "CEM AHNT NICHTS", CEMR, 34, 700)]),
    dict(at="Jetzt die Fakten", title=("DIE FAKTEN", WHT, 84), rows=[("90", "big", "90–120 VOLT", YEL, 90, 480),
         ("etwa", "n", "≈ 10–15 KM/H", WHT, 40, 600), ("Strom", "draw", draw_pole, None, 0, 0),
         ("Stange", "n", "STROM ÜBER DIE STANGE", ORG, 30, 690)]),
    dict(at="Und das Krasse", bg=study_bg, title=("ECHTE STUDIE", YEL, 84), rows=[("Freiwillige", "big", "FREIWILLIGE", WHT, 90, 500),
         ("zusammenkrachen", "n", "IM AUTOSCOOTER GERAMMT", ORG, 30, 620), ("Messgeräten", "n", "MIT MESSGERÄTEN", WHT, 30, 720),
         ("MRT", "n", "DANACH: MRT VOM NACKEN", GRN, 30, 820)]),
    dict(at="Die Regel", bg=plan_bg, title=("DIE REGEL", YEL, 84), rows=[("keine", "big", "KEINE KOPFSTÜTZE", RED, 76, 500),
         ("Deshalb", "n", "STOSS VON HINTEN", WHT, 36, 640), ("Nacken", "n", "= NACKEN LEIDET MEHR", ORG, 36, 730)]),
]
CARDS = [
    dict(at="Die Antwort", after_round=5, title=("DIE ANTWORT", WHT, 84), rows=[("10", "n", "BIS 10 KM/H: HARMLOS", GRN, 34, 500),
         ("15", "n", "AB 15 VON HINTEN: NACKEN", ORG, 30, 600), ("frontal", "big", "FRONTAL", RED, 110, 760),
         ("frontal", "big", "= AUA!", RED, 110, 880), ("weh", "n", "G-WERTE GROB GERECHNET (≈)", WHT, 20, 990)]),
    dict(at="Übrigens", after_round=5, title=("ÜBRIGENS", YEL, 84), rows=[("Schilder", "n", "SCHILD AM AUTOSCOOTER:", WHT, 32, 480),
         ("Richtung", "big", "NUR EINE RICHTUNG", YEL, 66, 630), ("frontal", "big", "NICHT FRONTAL!", RED, 80, 770),
         ("warum", "n", "JETZT WISST IHR, WARUM", WHT, 30, 890)]),
    dict(at="Und jetzt ihr", after_round=5, title=("UND JETZT IHR", YEL, 80), rows=[("Was soll", "n", "WAS SOLL ALI ALS NÄCHSTES TESTEN?", WHT, 24, 480),
         ("Schreibt", "big", "SCHREIBT'S IN DIE", WHT, 56, 640), ("Schreibt", "big", "KOMMENTARE ↓", RED, 64, 730)]),
]
FACTS = [
    [("schubst", "ALI SCHUBST AN", WHT), ("wackelt", "KOPF WACKELT", WHT), ("eineinhalb", "≈ 1,5 G", YEL),
     ("Keine", "KEINE VERLETZUNG", GRN), ("lacht", "CEM LACHT", GRN)],
    [("normale", "KIRMES-STANDARD", WHT), ("19", "STUDIE: 19 FREIWILLIGE", YEL), ("Schnitt", "IM SCHNITT ≈ 2,2 G", YEL),
     ("Keiner", "KEINER VERLETZT", GRN), ("genervt", "CEM: GENERVT", ORG)],
    [("Vollgas", "VOLLGAS · MAXIMUM", WHT), ("23", "WIE AUTO MIT ≈ 23 KM/H", ORG), ("Euro", "EURO-NCAP-BEREICH", YEL),
     ("schnappt", "KOPF SCHNAPPT ZURÜCK", RED), ("Schleudertrauma", "LEICHTES SCHLEUDERTRAUMA", RED)],
    [("frontal", "FRONTAL · BEIDE VOLLGAS", WHT), ("Gummiring", "GUMMIRING FEDERT ZURÜCK", ORG), ("acht", "≈ 8 G", RED),
     ("Lenkrad", "BRUST AUFS LENKRAD", RED), ("Lippe", "ALI: LIPPE AUFGEBISSEN", ORG)],
    [("Witz", "KEIN WITZ!", YEL), ("Youtuber", "REKORD-SCOOTER (2017)", WHT), ("600", "600 CCM · 100 PS", ORG),
     ("über", "≈ 161 KM/H", RED), ("Bande", "CEM: DURCH DIE BANDE", RED), ("Game", "GAME OVER", RED)],
]
MARKS = [
    [],
    [],
    [("cem", "neck", "schnappt"), ("cem", "neck", "Schleudertrauma")],
    [("ali", "chest", "Lenkrad"), ("cem", "chest", "Lenkrad"), ("ali", "face", "Lippe")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("OK", GRN, "Keine"), "cem": ("OK", GRN, "Keine")},
    {"ali": ("OK", GRN, "Keiner"), "cem": ("GENERVT", ORG, "genervt")},
    {"ali": ("OK", GRN, "schnappt"), "cem": ("NACKEN", RED, "Schleudertrauma")},
    {"ali": ("PRELLUNG", RED, "Lippe"), "cem": ("PRELLUNG", RED, "Prellungen")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "ANSTUPSEN", WHT), (300, "BUMP", YEL), (450, "KOPF WACKELT", GRN)],
    [(0, "KIRMES-TEMPO", WHT), (300, "BUMP", YEL), (450, "ALLES OK", GRN)],
    [(0, "VOLLGAS", WHT), (300, "EINSCHLAG", ORG), (380, "KOPF NACH HINTEN", RED)],
    [(0, "FRONTAL!", WHT), (300, "KNALL", RED), (420, "BEIDE ZURÜCK", ORG)],
    [(0, "100 PS", WHT), (150, "EINSCHLAG", RED), (260, "CEM FLIEGT", RED), (600, "GAME OVER", RED)],
]
OUTRO_LINES = [("Bruder", "cem", "Bruder, nächstes Mal Karussell!"), ("Ich nehm", "ali", "Ich nehm den mit 100 PS.")]

build(globals())
cards[0]["t1"] = cards[1]["t0"]
