import math, random
from c5 import *

WORDS = "tuer_w.tsv"
PRE = 2.0
WHO2 = "anne"
SPEEDS = [5, 15, 30, 60, 120]
DB = ["≈ 45 DB", "≈ 70 DB", "≈ 80 DB", "> 85 DB", "≈ 110 DB"]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("TÜR VS TERLIK", WHT, 80)
VS = ("", WHT)
ACC = {"ali": (), "anne": ("flip", "slipper")}
LABELS = {"ali": "GRUNDRISS · TÜR + FLUR", "anne": "WOHNZIMMER · ANNE"}
SIM_TEXT = "TERLIK-SIM"
PANEL_TITLE = "TREFFER & WUT"
BG = grad((40, 60, 95), (130, 160, 200))

WALLC = (226, 214, 192)
FLOORA = (196, 212, 228)
FLOORH = (226, 224, 218)
FLOORL = (236, 224, 200)
SOFA = (150, 90, 60)
SLIP = (40, 150, 210)
_W = Words(WORDS)
HIER = _W.find("Hier habt")

# ---------------- comment card ----------------
def comment(c, y0, p=1.0):
    if p <= .02: return
    x0, x1 = 100, 980
    h = 400
    yy = y0 + (1 - p) * 120
    c.rect(x0, yy, x1, yy + h, (30, 30, 30), r=26, out=(60, 60, 60), w=2)
    c.circ(x0 + 80, yy + 85, 52, (215, 215, 220), (70, 70, 70), 2)
    c.poly([(x0 + 40, yy + 100), (x0 + 60, yy + 78), (x0 + 108, yy + 74), (x0 + 124, yy + 96), (x0 + 124, yy + 106), (x0 + 40, yy + 106)], WHT, INK, 2)
    for wx in (x0 + 58, x0 + 108): c.circ(wx, yy + 107, 8, (30, 30, 30))
    c.circ(x0 + 84, yy + 125, 5, (220, 40, 40))
    c.text(x0 + 168, yy + 45, "Pedróś", 34, fill=(170, 170, 170), sw=0, anchor="lm")
    fx = x0 + 300
    c.rect(fx, yy + 30, fx + 46, yy + 45, WHT); c.rect(fx, yy + 45, fx + 46, yy + 60, (220, 40, 50))
    for k, ln in enumerate(("mach mal mit wie fiel kmh ali die", "tür zu kanallen mus bis anne ihn", "noscoopt")):
        c.text(x0 + 165, yy + 110 + k * 56, ln, 38, fill=WHT, sw=0, anchor="lm")
    c.text(x0 + 165, yy + 355, "1 T", 28, fill=(140, 140, 140), sw=0, anchor="lm")
    c.text(x0 + 255, yy + 355, "Antworten", 28, fill=(190, 190, 190), sw=0, anchor="lm")
    c.circ(x0 + 470, yy + 355, 22, (90, 110, 150))
    hx, hy = x0 + 720, yy + 355
    c.circ(hx - 11, hy - 7, 13, (240, 60, 80)); c.circ(hx + 11, hy - 7, 13, (240, 60, 80))
    c.poly([(hx - 23, hy - 2), (hx + 23, hy - 2), (hx, hy + 22)], (240, 60, 80))
    c.text(hx + 42, hy, "1", 28, fill=(240, 60, 80), sw=0, anchor="lm")

def pre_fn(c, t):
    c.rect(0, 0, 1080, 1920, (14, 14, 18))
    comment(c, 330, back(pr(t, .1, .5)))

def hook_fn(c, t, end):
    c.rect(0, 0, 1080, 1920, (14, 14, 18))
    comment(c, 330, 1.0)
    if not end:
        if t > .2: neon(c, 480, 830, "IHR WOLLTET ES", WHT, 40, back(pr(t, .2, .5)))
        if t > HIER:
            p = back(pr(t, HIER, HIER + .4))
            c.text(480, 960, "HIER HABT", 80 * p, fill=YEL, sw=6)
            c.text(480, 1050, "IHR ES", 80 * p, fill=YEL, sw=6)
    else:
        neon(c, 480, 830, "WAS SOLL ALI ALS NÄCHSTES?", WHT, 30, 1.0)

# ---------------- slipper ----------------
def slipper(c, x, y, s=1.0, ang=0.0):
    pts = []
    for k in range(16):
        a = k / 16 * 6.283
        px, py = 46 * s * math.cos(a), 20 * s * math.sin(a)
        pts.append((x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)))
    c.poly(pts, SLIP, INK, 2)
    c.line([(x - 6 * s * math.cos(ang), y - 6 * s * math.sin(ang)), (x + 20 * s * math.cos(ang), y + 20 * s * math.sin(ang))], (240, 240, 240), 9 * s)

# ---------------- floor plan (top view) ----------------
PATH4 = [(4.5, 3.0), (2.6, 2.2), (1.0, 1.0), (-.5, .8), (-1.85, .75)]
PATH5 = [(4.5, 3.0), (5.6, 3.6), (2.0, 2.6), (.6, .8), (-1.2, .8), (-2.7, .8)]

def along(path, u):
    L = [math.dist(a, b) for a, b in zip(path, path[1:])]; T = sum(L) * cl(u)
    for (a, b), l in zip(zip(path, path[1:]), L):
        if T <= l: return (a[0] + (b[0] - a[0]) * T / l, a[1] + (b[1] - a[1]) * T / l)
        T -= l
    return path[-1]

def topman(w, x, y, who, ang=0.0, hit=False, t=0.):
    c = w.c
    P = w.P(x, y); r = w.L(.22)
    dx, dy = math.cos(ang), math.sin(ang)
    c.ell(P[0] - r * 1.2, P[1] - r * .7, P[0] + r * 1.2, P[1] + r * .7, JACK[who], INK, 1)
    c.circ(P[0], P[1], r * .62, SKINC, INK, 1)
    c.circ(P[0] - dx * r * .2, P[1] + dy * r * .2, r * .5, HAIR if who != "anne" else (60, 40, 30))
    if who == "anne": c.circ(P[0] - dx * r * .55, P[1] + dy * r * .55, r * .28, (60, 40, 30))
    if hit:
        for k in range(3):
            a = t * 6 + k * 2.1
            c.text(P[0] + math.cos(a) * r * 1.6, P[1] - r * 1.4 + math.sin(a) * r * .4, "★", max(10, r * 1.1), fill=YEL, sw=0)

def plan(w, i, tau, t):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, (60, 62, 72))
    def R_(x0, y0, x1, y1, col):
        a = w.P(x0, y1); b = w.P(x1, y0); c.rect(a[0], a[1], b[0], b[1], col)
    R_(-6, 0, -2, 4, FLOORA); R_(-2, 0, 1, 1.6, FLOORH); R_(1, 0, 6, 4, FLOORL)
    # furniture
    R_(-5.6, 2.6, -4.0, 3.7, (120, 140, 190)); R_(3.6, 3.0, 5.4, 3.75, SOFA); R_(4.1, .1, 5.1, .28, (20, 20, 26))
    R_(-5.6, .2, -4.6, .9, (170, 130, 90))
    wl = max(3, w.L(.15))
    def Wl(*pts): c.line([w.P(*p) for p in pts], INK, wl)
    Wl((-2, .3), (-2, 0), (-6, 0), (-6, 4), (-2, 4), (-2, 1.2))
    Wl((-2, 1.6), (1, 1.6), (1, 4), (6, 4), (6, 0), (-2, 0))
    # pictures on the wall (shake from round 3)
    sh = (.06 * math.sin(t * 50) * max(0, 1 - tau * 1.2)) if i >= 2 else 0
    for px in (2.0, 3.0):
        a = w.P(px - .25 + sh, 3.95); b = w.P(px + .25 + sh, 3.8)
        c.rect(a[0], a[1], b[0], b[1], (230, 180, 60), out=INK, w=1)
    # door
    hinge = (-2, 1.2)
    if i == 4 and tau > .03:
        u = ease(pr(tau, .03, .5)); cx, cy = -2 + 2.6 * u, .75; a = u * 5
        p1 = (cx - .45 * math.sin(a), cy - .45 * math.cos(a)); p2 = (cx + .45 * math.sin(a), cy + .45 * math.cos(a))
        c.line([w.P(*p1), w.P(*p2)], (150, 100, 60), max(4, w.L(.12)))
    else:
        ang = math.radians(35) * (1 - pr(tau, 0, .04))
        end = (hinge[0] - .9 * math.sin(ang), hinge[1] - .9 * math.cos(ang))
        c.line([w.P(*hinge), w.P(*end)], (150, 100, 60), max(4, w.L(.12)))
        if i >= 3:
            P = w.P(-2, 1.35); c.line([P, (P[0] + w.L(.15), P[1] - w.L(.25)), (P[0] + w.L(.05), P[1] - w.L(.5))], RED, 3)
    # sound rings
    D = w.P(-2, .75)
    for k in range(1 + i):
        r = (tau - k * .07) * 14 * (.4 + .15 * i)
        if r > 0:
            rr = w.L(r)
            c.arc(D[0] - rr, D[1] - rr, D[0] + rr, D[1] + rr, 0, 360, (250, 210, 60) if k % 2 == 0 else (250, 150, 60), max(2, w.L(.05)))
    # people
    topman(w, -2.7, .75, "ali", 0.0, hit=(i == 4 and tau > .85), t=t)
    stand = i == 3 and tau > .3
    topman(w, 4.5, 3.25 if not stand else 2.8, "anne", -1.57, t=t)
    # flying slipper
    if i == 3 and tau > .42:
        u = pr(tau, .42, .8); x, y = along(PATH4, u)
        if tau > .8: x, y = -1.75, .55 - .2 * pr(tau, .8, 1)
        S = w.P(x, y); slipper(c, S[0], S[1], w.M / 120, tau * 20)
    if i == 4 and tau > .35:
        dash = [w.P(*along(PATH5, k / 40)) for k in range(41)]
        for k in range(0, 40, 2): c.line([dash[k], dash[k + 1]], (250, 250, 250), 2)
        u = pr(tau, .35, .85); x, y = along(PATH5, u)
        S = w.P(x, y); slipper(c, S[0], S[1], w.M / 120, tau * 25)
    # dB label
    c.rect(w.bx0 + w.bw - 250, w.by0 + 14, w.bx0 + w.bw - 20, w.by0 + 64, DARK, r=10)
    c.text(w.bx0 + w.bw - 135, w.by0 + 39, DB[i], 30, fill=COLS[i], sw=0)

# ---------------- living room (side view) ----------------
SIT = (0.1, .55, -.2, 1.5, 1.4, -1.5, -1.4, .5, .7)
KFA = {
    0: [(0,) + SIT, (1.0,) + SIT],
    1: [(0,) + SIT, (.3, .1, .55, .15, 1.5, 1.4, -1.5, -1.4, 2.6, .7), (1.0, .1, .55, .1, 1.5, 1.4, -1.5, -1.4, 2.4, .7)],
    2: [(0,) + SIT, (.25, .1, .55, .1, 1.5, 1.4, -1.5, -1.4, 1.2, .7), (.5, .15, .55, .9, 1.5, 1.2, -1.5, -1.0, 1.9, 1.0),
        (1.0, .1, .55, .1, 1.5, 1.4, -1.5, -1.4, 2.8, .7)],
    3: [(0,) + SIT, (.3, .1, .92, .15, .1, -.1, 0, 0, 2.6, .3), (.42, .05, .92, -.3, .1, -.1, 0, 0, -1.4, .3),
        (1.0, .05, .92, -.1, .1, -.1, 0, 0, -.8, .3)],
    4: [(0,) + SIT, (.3, .1, .55, -.2, 1.5, 1.4, -1.5, -1.4, 1.6, .7), (.4, .1, .55, -.25, 1.5, 1.4, -1.5, -1.4, -2.4, .7),
        (1.0, .1, .55, -.2, 1.5, 1.4, -1.5, -1.4, -2.0, .7)],
}

def hand_pos(P):
    hx, hy, at = P[0], P[1], P[2]
    sh = (hx + .52 * math.sin(at), hy + .52 * math.cos(at))
    a = P[7]
    el = (sh[0] + .3 * math.sin(a), sh[1] - .3 * math.cos(a))
    return (el[0] + .28 * math.sin(a + .3), el[1] - .28 * math.cos(a + .3))

def living(w, i, tau, t):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, WALLC)
    g = w.P(0, 0)[1]
    c.rect(w.bx0, g, w.bx0 + w.bw, w.by0 + w.bh, (170, 130, 95))
    sh = (.05 * math.sin(t * 45) * max(0, 1 - tau)) if i >= 2 else 0
    for px in (-1.2, .3):
        a = w.P(px + sh, 2.1); b = w.P(px + .7 + sh, 1.6)
        c.rect(a[0], a[1], b[0], b[1], (230, 180, 60), out=INK, w=2)
    # sofa
    a = w.P(-.5, 1.0); b = w.P(-.25, 0); c.rect(a[0], a[1], b[0], b[1], SOFA, out=INK, w=2)
    a = w.P(-.5, .5); b = w.P(1.1, .15); c.rect(a[0], a[1], b[0], b[1], SOFA, out=INK, w=2)
    # TV
    a = w.P(2.3, 1.5); b = w.P(2.45, .8); c.rect(a[0], a[1], b[0], b[1], (20, 20, 26))
    a = w.P(2.36, .8); b = w.P(2.4, 0); c.rect(a[0], a[1], b[0], b[1], (60, 60, 66))
    paused = (i == 2 and tau > .25) or i >= 3
    if paused:
        P = w.P(2.2, 1.15); c.text(P[0], P[1], "II", max(10, w.L(.25)), fill=WHT, sw=4)
    k = min(i, 4)
    P = kf(KFA[k], tau)
    face = 1
    if i == 1 and tau > .25: face = -1
    if i == 3 and tau > .2: face = -1
    body(w, "anne", (P[0], P[1]), P[2], (P[3], P[4]), (P[5], P[6]), (P[7], P[8]), ("flip",), False, t, face)
    hp = w.P(*hand_pos(P))
    if i == 2 and tau > .5: slipper(c, hp[0], hp[1], w.M / 150, -.4)
    if i == 3:
        if tau < .42 and tau > .3: slipper(c, hp[0], hp[1], w.M / 150, .5)
        if tau >= .42:
            u = (tau - .42) * 4; S = w.P(-.2 - 4 * u, 1.5 + .3 * u)
            slipper(c, S[0], S[1], w.M / 150, tau * 20)
    if i == 4:
        if .3 < tau < .4: slipper(c, hp[0], hp[1], w.M / 150, .5)
        if tau >= .4:
            u = (tau - .4) * 4; S = w.P(-.2 - 4 * u, 1.9 + .8 * u - u * u * .5)
            slipper(c, S[0], S[1], w.M / 150, tau * 25)
            Q = w.P(1.0, 2.35); neon(c, Q[0], Q[1], "OHNE HINZUSCHAUEN", YEL, max(14, w.M / 10), 1.0)
    if i == 1 and tau > .3:
        Q = w.P(-.9, 1.85); c.text(Q[0], Q[1], "ALİ!", max(16, w.L(.32)), fill=RED, sw=8)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    if who == "ali":
        M = min((bw - 20) / 12.4, (bh - 40) / 4.4)
        w = Wd(c2, M, .2, box=box, gy=bh - 20)
        plan(w, i, tau, t)
    else:
        M = (bh - 40) / 2.6
        w = Wd(c2, M, .7, box=box, gy=bh - 40)
        living(w, i, tau, t)

# ---------------- approach (front view of the door) ----------------
def door_front(c, a, x0=380, y0=700, wd=320, ht=650):
    c.rect(0, 0, 1080, 1920, WALLC)
    c.rect(0, y0 + ht, 1080, 1920, (170, 130, 95))
    c.rect(x0 - 20, y0 - 20, x0 + wd + 20, y0 + ht, (240, 236, 228), out=INK, w=3)
    c.rect(x0, y0, x0 + wd, y0 + ht, (55, 52, 66))
    ex = x0 + wd * math.cos(a); dy = 70 * math.sin(a)
    c.poly([(x0, y0), (ex, y0 - dy), (ex, y0 + ht + dy), (x0, y0 + ht)], (200, 160, 110), INK, 3)
    hx = x0 + (ex - x0) * .85
    c.circ(hx, y0 + ht * .52, 14, (220, 180, 60), INK, 2)
    if math.cos(a) > .3:
        c.rect(x0 + (ex - x0) * .3, y0 + 120, x0 + (ex - x0) * .7, y0 + 170, WHT, r=6, out=INK, w=2)
        c.text(x0 + (ex - x0) * .5, y0 + 145, "ALI", max(10, 26 * math.cos(a)), fill=INK, sw=0)
    return ex, hx

def approach(c, t, i, u):
    a = math.radians(78) * ease(u)
    ex, hx = door_front(c, a)
    standing(c, 800 + 40 * u, 1350, .85, "ali", ACC["ali"])
    sp = min(1, SPEEDS[i] / 40)
    if u > .6:
        for k in range(int(6 * sp)):
            y = 760 + k * 90
            c.line([(ex + 10, y), (ex + 10 + 200 * sp, y)], WHT, 5)

def ego(c, t, i, prog):
    c.rect(0, 0, 1080, 1920, WALLC)
    c.rect(0, 1600, 1080, 1920, (170, 130, 95))
    c.rect(120, 0, 200, 1920, (240, 236, 228), out=INK, w=3)
    x = 200 + 820 * (1 - prog ** 1.6)
    c.rect(x, -10, x + 1000, 1930, (200, 160, 110), out=INK, w=4)
    sp = min(1, SPEEDS[i] / 40)
    for k in range(int(8 * sp)):
        y = 200 + k * 180
        c.line([(x + 20, y), (x + 20 + 240 * sp, y)], WHT, 6)
    c.circ(x + 90, 1000, 34, (220, 180, 60), INK, 3)
    c.ell(x + 30, 960, x + 190, 1080, SKINC, INK, 3)
    c.rect(x + 120, 990, x + 1100, 1100, ALIJ, out=INK, w=3)

def names_bg(c, t):
    c.rect(0, 0, 1080, 1920, WALLC)
    c.rect(0, 1300, 1080, 1920, (170, 130, 95))
    c.rect(740, 620, 1000, 820, (20, 20, 26), out=INK, w=3)

def plan_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 78, .2, box=(40, 560, 1000, 380), gy=560 + 360)
    plan(w, 0, 1.0, t)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, (170, 130, 95))

def draw_slip(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p > .02: slipper(c, 480, 600, 3.2 * p, -.25)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Anne", "fig", "anne", None, 1.0, (640, 1300)), ("Und das ist Anne", "n", "ANNE", ANNER, 60, 540),
         ("Mama", "n", "= ALIS MAMA", ANNER, 34, 630), ("Terlik.", "stamp", "+ TERLIK", ORG, 50, 760)]),
    dict(at="Terlik ist", title=("DER TERLIK", SLIP, 90), rows=[(None, "draw", draw_slip, None, 0, 0),
         ("Hausschuh", "n", "TÜRKISCH: HAUSSCHUH", WHT, 34, 760), ("470", "big", "470 MIO. $", ORG, 100, 900),
         ("Terlik-Markt", "n", "TERLIK-MARKT TÜRKEI (BERICHT 2017)", WHT, 22, 1020), ("bewaffnet", "stamp", "ANNE IST BEWAFFNET", RED, 40, 1150)]),
    dict(at="Und Anne hört", title=("ANNE HÖRT ALLES", WHT, 70), rows=[("Zimmertür", "n", "EINFACHE ZIMMERTÜR DÄMMT NUR", WHT, 28, 500),
         ("15", "big", "≈ 15 DB", RED, 130, 660)]),
    dict(at="Zum Vergleich", title=("WIE LAUT IST LAUT?", WHT, 64), rows=[("Staubsauger", "n", "70 DB · STAUBSAUGER", WHT, 32, 480),
         ("Straße", "n", "80 DB · LAUTE STRASSE", YEL, 32, 570), ("85", "n", "85 DB · GEHÖRSCHÄDEN DROHEN", ORG, 28, 660),
         ("Schmerzgrenze", "n", "120 DB · SCHMERZGRENZE", RED, 32, 750)]),
    dict(at="Die Regel", bg=plan_bg, title=("DIE REGEL", YEL, 84), rows=[("schneller", "n", "SCHNELLERE TÜR = LAUTERER KNALL", WHT, 26, 460),
         ("lauter der", "n", "LAUTER = TERLIK KOMMT NÄHER", ORG, 26, 1010)]),
]
CARDS = [
    dict(at="Die Antwort", after_round=5, title=("DIE ANTWORT", WHT, 84), rows=[("60", "big", "AB ≈ 60 KM/H", ORG, 100, 520),
         ("fliegt", "n", "FLIEGT DER TERLIK", WHT, 34, 640), ("120", "big", "AB 120 KM/H", RED, 100, 800),
         ("hinzuschauen", "n", "NOSCOPE OHNE HINZUSCHAUEN", YEL, 30, 920)]),
    dict(at="Und jetzt ihr", after_round=5, title=("UND JETZT IHR", YEL, 80), rows=[("Was soll", "n", "WAS SOLL ALI ALS NÄCHSTES TESTEN?", WHT, 24, 480),
         ("Schreibt", "big", "SCHREIBT'S IN DIE", WHT, 56, 640), ("Schreibt", "big", "KOMMENTARE ↓", RED, 64, 730)]),
]
FACTS = [
    [("normal", "TÜR: GANZ NORMAL ZU", WHT), ("Klick", "„KLICK“", GRN), ("Serie", "ANNE: SCHAUT SERIE", GRN), ("Fuß", "TERLIK: AM FUSS", GRN)],
    [("Rumms", "„RUMMS“", ORG), ("Staubsauger", "≈ 70 DB · STAUBSAUGER", YEL), ("ruft", "ANNE: „ALİ!“", ORG),
     ("Warnung", "1. WARNUNG", ORG), ("Noch", "TERLIK: NOCH AM FUSS", WHT)],
    [("Knall", "„KNALL“", RED), ("Straße", "≈ 80 DB · STRASSE", YEL), ("Bilder", "BILDER WACKELN", WHT),
     ("Pause", "SERIE: PAUSE", ORG), ("zieht", "TERLIK: AUSGEZOGEN", RED)],
    [("85", "ÜBER 85 DB", YEL), ("Türrahmen", "TÜRRAHMEN: RISS", WHT), ("wirft", "ANNE WIRFT", RED),
     ("knallt", "TERLIK → TÜR", ORG), ("Warnschuss", "WARNSCHUSS", RED)],
    [("Angeln", "TÜR: AUS DEN ANGELN", RED), ("Nachbarn", "NACHBARN KLOPFEN", WHT), ("Dreht", "ANNE: SCHAUT NICHT MAL", ORG),
     ("Schulter", "ÜBER SCHULTER + UMS ECK", YEL), ("Treffer", "TREFFER: HINTERKOPF", RED), ("Noscope", "NOSCOPE ✓", RED)],
]
MARKS = [[], [], [], [], [("ali", "head", "Treffer")]]
STATUS = [
    {"ali": ("OK", GRN, "Klick"), "anne": ("CHILLT", GRN, "schaut")},
    {"ali": ("OK", GRN, "Warnung"), "anne": ("GENERVT", ORG, "ruft")},
    {"ali": ("NERVÖS", ORG, "Pause"), "anne": ("ZIELT", RED, "zieht")},
    {"ali": ("KNAPP!", ORG, "Warnschuss"), "anne": ("WIRFT", RED, "wirft")},
    {"ali": ("GETROFFEN", RED, "Treffer"), "anne": ("NOSCOPE", RED, "Noscope")},
]
EVENTS = [
    [(0, "KLICK", GRN), (300, "ANNE: KEINE REAKTION", GRN)],
    [(0, "RUMMS", ORG), (150, "SCHALL ERREICHT ANNE", WHT), (300, "„ALİ!“", ORG)],
    [(0, "KNALL", RED), (150, "BILDER WACKELN", WHT), (450, "TERLIK WIRD GEZOGEN", RED)],
    [(0, "KNALL", RED), (100, "RAHMEN REISST", RED), (350, "ANNE WIRFT", RED), (800, "TERLIK → TÜR", ORG)],
    [(0, "TÜR FLIEGT", RED), (350, "WURF OHNE HINSEHEN", YEL), (850, "NOSCOPE", RED)],
]
OUTRO_LINES = [("Und jetzt räumst", "anne", "Und jetzt räumst du dein Zimmer auf!"), ("Ja,", "ali", "Ja, Anne.")]

build(globals())
