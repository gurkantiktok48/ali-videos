import math, random
from c5 import *

WORDS = "reifen_w.tsv"
SPEEDS = [30, 50, 80, 130, 280]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("SOMMERREIFEN", (240, 90, 80), 96)
VS = ("VS SCHNEE + SCHNEEMANN", WHT)
ACC = {"ali": (), "cem": ()}
LABELS = {"ali": "ALI · SOMMERREIFEN", "cem": "CEM · WINTERREIFEN"}
SIM_TEXT = "WINTER-SIM"
PANEL_TITLE = "VERLETZUNGEN"
BG = grad((22, 30, 60), (90, 110, 150))

# residual speed (km/h) when reaching the snowman 40 m after braking (≈, own calculation)
VR = {"ali": [0, 35, 72, 125, 278], "cem": [0, 0, 55, 117, 274]}
STOPM = {"ali": [29, 0, 0, 0, 0], "cem": [11, 30, 0, 0, 0]}
TC = [.3, .3, .27, .2, .12]          # time of contact in slow-mo window

SKY1 = (40, 52, 90)
SNOW = (236, 241, 250)
SNOWD = (196, 206, 224)
ROAD = (150, 160, 178)
BRICK = (150, 84, 70)
BRICKD = (110, 60, 52)
CARA = (118, 122, 128)   # Ali: grey estate
CARC = (50, 90, 170)     # Cem: blue estate
GLASS = (150, 190, 220)
CARROT = (245, 130, 30)

def flakes(c, x0, y0, x1, y1, t, n=40, seed=1, fall=60, size=4):
    rr = random.Random(seed)
    for k in range(n):
        x = x0 + (rr.random() * (x1 - x0) + 20 * math.sin(t * .8 + k)) % (x1 - x0)
        y = y0 + (rr.random() * (y1 - y0) + t * fall * (.6 + rr.random())) % (y1 - y0)
        c.circ(x, y, size * (.6 + rr.random() * .7), WHT)

# ---------------- world pieces (side view, metres, wall face at x = 0) ----------------
def scene_side(w, t, wall_broken=0.0, seed=0):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, SKY1)
    # distant snowy hills
    xl = w.camx - w.bw / 2 / w.M - 2
    pts = [w.P(xl + k * .8, 1.6 + .5 * math.sin((xl + k * .8) * .35)) for k in range(int(w.bw / w.M / .8) + 6)]
    g0 = w.P(0, 0)[1]
    c.poly([(w.bx0, g0)] + pts + [(w.bx0 + w.bw, g0)], SNOWD)
    flakes(c, w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, t, n=int(w.bw / 30), seed=seed, fall=80, size=max(2, w.L(.03)))
    # road + snow banks
    c.rect(w.bx0, g0, w.bx0 + w.bw, w.by0 + w.bh, ROAD)
    c.rect(w.bx0, g0, w.bx0 + w.bw, g0 + w.L(.08), SNOW)
    # wall
    if wall_broken < 1:
        a = w.P(0, 2.6); b = w.P(3, 0)
        c.rect(a[0], a[1], b[0], b[1], BRICK, out=INK, w=2)
        for row in range(9):
            y = row * .29
            P0 = w.P(0, y); P1 = w.P(3, y)
            c.line([P0, P1], BRICKD, max(1, w.L(.02)))
            for k in range(6):
                bx = k * .55 + (.27 if row % 2 else 0)
                Q0 = w.P(bx, y); Q1 = w.P(bx, y + .29)
                c.line([Q0, Q1], BRICKD, max(1, w.L(.02)))
        c.rect(a[0], a[1] - w.L(.12), b[0], a[1], SNOW)

def snowman(w, x=-.75, burst=0.0, seed=0, sev=.5):
    c = w.c
    if burst > 0:
        debris(w, (x, 1.0), min(burst, .9), sev, SNOW, n=22, spread=2.5 + 3 * sev, seed=seed)
        debris(w, (x, 1.6), min(burst, .9), sev, CARROT, n=2, spread=2.0, seed=seed + 5)
        return
    for cx, cy, r in ((x, .55, .55), (x, 1.38, .4), (x, 1.98, .28)):
        P = w.P(cx, cy); c.circ(P[0], P[1], w.L(r), SNOW, INK, max(1, w.L(.015)))
    for k in range(3):
        P = w.P(x - .38, 1.48 - k * .15); c.circ(P[0], P[1], max(1, w.L(.035)), INK)
    E = w.P(x - .14, 2.05); c.circ(E[0], E[1], max(1, w.L(.035)), INK)
    N0 = w.P(x - .26, 1.97); N1 = w.P(x - .62, 1.95); N2 = w.P(x - .26, 1.92)
    c.poly([N0, N1, N2], CARROT, INK, 1)
    h0 = w.P(x - .3, 2.2); h1 = w.P(x + .3, 2.24)
    c.rect(h0[0], h0[1], h1[0], h1[1], INK)
    h2 = w.P(x - .2, 2.6); h3 = w.P(x + .2, 2.24)
    c.rect(h2[0], h2[1], h3[0], h3[1], INK)
    c.rect(h2[0], w.P(0, 2.32)[1], h3[0], w.P(0, 2.24)[1], (200, 40, 40))

def car(w, x, who, crush=0.0, bag=0.0, hurt=False, t=0.0, spin=0.0):
    """Estate car, front bumper at x (m). crush = metres pushed in at the front."""
    c = w.c
    col = CARA if who == "ali" else CARC
    dark = tuple(int(v * .7) for v in col)
    fx = x - crush
    rear = x - 4.9
    def P(xx, yy):
        if spin:
            cx_, cy_ = x - 2.4, .7
            dx, dy = xx - cx_, yy - cy_
            ca, sa = math.cos(spin), math.sin(spin)
            xx, yy = cx_ + ca * dx - sa * dy, cy_ + sa * dx + ca * dy
        return w.P(xx, yy)
    hood = .95 - .25 * min(1, crush / 1.2)
    body = [P(rear, .3), P(fx, .3), P(fx, .7), P(fx - .15, hood), P(x - 1.9, 1.0), P(x - 2.5, 1.45), P(rear + .25, 1.45), P(rear, 1.2)]
    c.poly(body, col, INK, max(1, w.L(.02)))
    # windows
    win = [P(x - 2.0, 1.02), P(x - 2.5, 1.38), P(rear + .4, 1.38), P(rear + .3, 1.02)]
    c.poly(win, GLASS, INK, max(1, w.L(.012)))
    c.line([P(x - 3.15, 1.02), P(x - 3.15, 1.38)], col, max(2, w.L(.06)))
    # stripe
    c.line([P(rear + .1, .62), P(fx - .05, .62)], dark, max(1, w.L(.05)))
    # lights
    L0 = P(fx - .02, .78); c.circ(L0[0], L0[1], max(2, w.L(.07)), (255, 240, 180))
    R0 = P(rear + .03, 1.0); c.circ(R0[0], R0[1], max(2, w.L(.06)), (230, 40, 40))
    # crumple lines
    if crush > .05:
        for k in range(int(2 + crush * 5)):
            xx = fx - .1 - k * .14
            c.line([P(xx, .35), P(xx + .08, .55), P(xx - .04, .75)], INK, max(1, w.L(.015)))
    # driver
    H = P(x - 2.75 + crush * .2, 1.18)
    r = max(3, w.L(.15))
    if bag > .02:
        B = P(x - 2.35 + crush * .2, 1.12); c.circ(B[0], B[1], w.L(.24) * bag, WHT, INK, 1)
    c.circ(H[0], H[1], r, SKINC, INK, 1)
    c.chord(H[0] - r, H[1] - r * 1.1, H[0] + r, H[1] + r * .4, 180, 360, HAIR)
    c.circ(H[0] + r * .45, H[1] - r * .05, max(1, r * .13), INK)
    if hurt:
        for k in range(3):
            a = t * 6 + k * 2.1
            c.text(H[0] + math.cos(a) * r * 2, H[1] - r * 1.8 + math.sin(a) * r * .5, "★", max(8, r * 1.1), fill=YEL, sw=0)
    # wheels
    for wx in (x - .95 - crush * .3, rear + .95):
        Q = P(wx, .33); c.circ(Q[0], Q[1], max(3, w.L(.33)), (28, 28, 32), INK, 1)
        c.circ(Q[0], Q[1], max(2, w.L(.17)), (175, 178, 186))
        a = t * 30 if not crush else 0
        for k in range(5):
            aa = a + k * 1.2566
            c.line([Q, (Q[0] + math.cos(aa) * w.L(.15), Q[1] + math.sin(aa) * w.L(.15))], (110, 112, 120), max(1, w.L(.03)))

def spray(w, x, tau, n=8, seed=0, k=1.0):
    c = w.c; rr = random.Random(seed + int(tau * 40))
    for j in range(n):
        for wx in (x - .95, x - 3.95):
            P = w.P(wx - .3 - rr.random() * 1.2 * k, .05 + rr.random() * .5 * k)
            c.circ(P[0], P[1], max(2, w.L(.04 + .05 * rr.random())), SNOW)

def side_crash(w, i, tau, who, t):
    vr = VR[who][i]
    stop = vr == 0
    tc = TC[i]
    broken = i == 4 and tau > tc + .03
    scene_side(w, t, 1.0 if broken else 0.0, seed=3 + i)
    if broken:
        debris(w, (0, 1.4), min(1, tau - tc), 1.0, BRICK, n=18, spread=4.0, seed=21)
    if stop:
        # slides and stops before the snowman
        u = ease(min(1, tau / .7))
        gap = STOPM[who][i]
        xstop = -1.3 - min(2.2, gap * .08)
        x = xstop - 4.5 * (1 - u)
        snowman(w)
        car(w, x, who, t=t * (1 - u))
        if u < .98: spray(w, x, tau, 5, seed=i, k=.6)
        if tau > .7:
            q = back(pr(tau, .7, .85))
            P = w.P(x + .1, 2.4)
            w.c.text(P[0] + w.L(.5), P[1], "STEHT ✓", w.L(.32) * q, fill=GRN, sw=6)
            P2 = w.P(x + .1, 1.9)
            w.c.text(P2[0] + w.L(.5), P2[1], f"NACH ≈ {gap} M", w.L(.2) * q, fill=WHT, sw=6)
        return
    sev = min(1, vr / 130)
    if tau < tc:
        x = -1.3 - 5.5 * (1 - tau / tc)
        snowman(w); car(w, x, who, t=t); spray(w, x, tau, 6, seed=i)
        return
    k = (tau - tc)
    if i == 4:
        x = -.3 + k * 18
        snowman(w, burst=k * 1.5, seed=9 + i, sev=1.0)
        car(w, x, who, crush=.3, bag=1.0, hurt=True, t=t, spin=-.15 * k)
        splash_lines(w, w.P(0, 1.2), 1.0, k, RED, 10)
        return
    crush = min(1.4, vr / 90) * ease(pr(k, 0, .12))
    bounce = .25 * sev * ease(pr(k, .12, .5))
    x = -.05 - bounce
    snowman(w, burst=k * 1.4, seed=9 + i, sev=sev)
    car(w, x + crush, who, crush=crush, bag=ease(pr(k, .02, .1)), hurt=(i >= 2 and k > .2), t=t)
    splash_lines(w, w.P(0, 1.0), .3 + sev, k * 1.5, YEL if i < 3 else RED)
    gx, gy = w.bx0 + 24, w.by0 + 70
    w.c.rect(gx, gy, gx + 300, gy + 52, DARK, r=10)
    w.c.text(gx + 150, gy + 26, f"AUFPRALL ≈ {vr} KM/H", 22, fill=RED if vr > 60 else ORG, sw=0)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    M = (bh - 40) / 3.2
    w = Wd(c2, M, -2.2, box=box, gy=bh - 40)
    side_crash(w, i, tau, who, t)

# ---------------- full-screen views ----------------
def approach(c, t, i, u):
    x = -26 + 16 * u
    w = Wd(c, 165, x - 2.1, gy=1280)
    scene_side(w, t, seed=7)
    sp = min(1, SPEEDS[i] / 130)
    # Cem in the far lane (slightly higher, smaller look via offset)
    w2 = Wd(c, 125, x - 2.1, gy=1150)
    car(w2, x - .5, "cem", t=t)
    car(w, x, "ali", t=t)
    spray(w, x, t % 1, 6, seed=2, k=.5 + sp)
    for k in range(int(3 + 6 * sp)):
        P = w.P(x - 5.2, .3 + k * .14)
        c.line([(P[0] - 300 * sp, P[1]), P], WHT, 4)

def ego(c, t, i, prog):
    vx, vy = 480, 720
    c.rect(0, 0, 1080, vy, SKY1)
    c.rect(0, vy - 6, 1080, 1920, SNOW)
    c.poly([(vx - 30, vy), (vx + 30, vy), (1150, 1920), (-190, 1920)], ROAD)
    sp = min(1, SPEEDS[i] / 130)
    ph = (t * (1 + 3 * sp)) % 1
    for k in range(8):
        uu = (k + ph) / 8; y = vy + 1160 * uu * uu
        c.line([(vx, y), (vx, y + 30 * uu * uu + 4)], WHT, 4 + 10 * uu)
    # wall + snowman growing
    sc = .05 + 2.0 * prog ** 2.4
    c.rect(vx - 420 * sc, vy - 330 * sc, vx + 420 * sc, vy + 4, BRICK, out=INK, w=3)
    for row in range(1, 6):
        y = vy - row * 55 * sc
        c.line([(vx - 420 * sc, y), (vx + 420 * sc, y)], BRICKD, 2)
    for cy, r in ((-60, 60), (-150, 44), (-215, 31)):
        c.circ(vx, vy + cy * sc, r * sc, SNOW, INK, 2)
    c.rect(vx - 34 * sc, vy - 270 * sc, vx + 34 * sc, vy - 244 * sc, INK)
    c.poly([(vx - 4 * sc, vy - 218 * sc), (vx + 4 * sc, vy - 212 * sc), (vx, vy - 190 * sc)], CARROT)
    # snow flying at the windscreen
    rr = random.Random(5)
    for k in range(int(30 + 40 * sp)):
        a = rr.random() * 6.283
        r0 = (rr.random() + t * (1 + 4 * sp)) % 1
        R = 60 + 900 * r0 * r0
        P0 = (vx + math.cos(a) * R, vy - 100 + math.sin(a) * R * .8)
        c.circ(P0[0], P0[1], 2 + 8 * r0, WHT)
    # dashboard
    c.poly([(0, 1420), (1080, 1420), (1080, 1920), (0, 1920)], (30, 32, 38))
    c.poly([(0, 1420), (1080, 1420), (1080, 1450), (0, 1450)], (55, 58, 66))
    c.ell(250, 1360, 710, 1820, None, (20, 20, 24), 34)
    c.line([(480, 1590), (300, 1520)], (20, 20, 24), 28)
    c.line([(480, 1590), (660, 1520)], (20, 20, 24), 28)
    c.circ(480, 1590, 46, (40, 42, 48), INK, 3)
    # hands
    for hx in (275, 685):
        c.circ(hx, 1560, 42, SKINC, INK, 3)
        c.line([(hx, 1580), (hx + (-80 if hx < 480 else 80), 1950)], ALIJ, 70)
    # warning light
    if int(t * 4) % 2:
        c.text(860, 1500, "❄", 50, fill=ORG, sw=0)
    # windscreen frame
    c.poly([(0, 0), (120, 0), (0, 1420)], (20, 22, 28))
    c.poly([(1080, 0), (960, 0), (1080, 1420)], (20, 22, 28))

def names_bg(c, t):
    w = Wd(c, 150, -6.0, gy=1300)
    scene_side(w, t, seed=4)

def strecke_bg(c, t):
    w = Wd(c, 110, -3.0, gy=1300)
    scene_side(w, t, seed=5)
    snowman(w)
    # braking marker 40 m (not to scale)
    P = w.P(-6.6, 0)
    c.line([(P[0], P[1]), (P[0], P[1] - 160)], RED, 8)
    c.rect(P[0] - 70, P[1] - 230, P[0] + 70, P[1] - 160, RED, r=10, out=INK, w=3)
    c.text(P[0], P[1] - 195, "40 M", 34, fill=WHT, sw=0)
    c.line([(P[0] + 20, P[1] + 40), (w.P(-1.3, 0)[0], P[1] + 40)], YEL, 6)

def draw_cars(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p < .03: return
    w = Wd(c, 120 * p, -1.95, gy=1010)
    car(w, 0, "ali", t=t)
    c.text(480, 812, "ALI", 34, fill=ALIJ, sw=6)
    w = Wd(c, 120 * p, -1.95, gy=1230)
    car(w, 0, "cem", t=t)
    c.text(480, 1036, "CEM", 34, fill=CEMR, sw=6)

def draw_bars(c, t, tt):
    p = ease(pr(t, tt, tt + .8))
    for k, (lab, m, col, y) in enumerate((("WINTER", 30, GRN, 640), ("SOMMER", 80, RED, 790))):
        c.text(130, y, lab, 30, fill=col, sw=4, anchor="lm")
        L = 470 * m / 80 * p
        c.rect(320, y - 30, 320 + L, y + 30, col, r=12)
        if p > .9: c.text(320, y - 58, "≈ 30 M BREMSWEG" if m == 30 else "> 80 M BREMSWEG", 30, fill=col, sw=4, anchor="lm")

def outro_bg(c, t):
    c.rect(0, 0, 1080, 1920, SKY1)
    flakes(c, 0, 0, 1080, 1920, t, 60, seed=8, fall=90, size=5)
    c.rect(0, 1380, 1080, 1920, SNOW)

def plan_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 95, -2.2, box=(40, 760, 1000, 380), gy=760 + 340)
    k = (t * .5) % 1
    side_crash(w, 2 if k > .5 else 0, min(.95, (k % .5) * 2), "ali", t)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Beide fahren", title=("GLEICHES AUTO", WHT, 80), rows=[(None, "draw", draw_cars, None, 0, 0),
         ("630", "big", "630 PS", YEL, 110, 500), ("Sommerreifen", "n", "ALI: SOMMERREIFEN ✗", RED, 34, 630),
         ("Winterreifen", "n", "CEM: WINTERREIFEN ✓", GRN, 34, 725)]),
    dict(at="Und das ist die Strecke", bg=strecke_bg, title=("DIE STRECKE", WHT, 84), rows=[("verschneite", "n", "VERSCHNEITE STRASSE", WHT, 34, 460),
         ("Schneemann", "n", "SCHNEEMANN VOR EINER MAUER", YEL, 28, 560), ("Vollbremsung", "stamp", "VOLLBREMSUNG", RED, 56, 720)]),
    dict(at="Jetzt die Fakten", title=("BREMSWEG AUS 50", WHT, 70), rows=[("Winterreifen", "draw", draw_bars, None, 0, 0),
         ("festem", "n", "FESTER SCHNEE (AUTO BILD)", WHT, 26, 470),
         ("Glatteis", "n", "GLATTEIS: BIS ZU 10× LÄNGER", ORG, 30, 940), ("trockener", "n", "ALS AUF TROCKENER STRASSE", WHT, 26, 1030)]),
    dict(at="Die Regel", bg=plan_bg, title=("DIE REGEL", YEL, 84), rows=[("Doppelt", "n", "2× SO SCHNELL", WHT, 40, 480),
         ("viermal", "big", "= 4× BREMSWEG", RED, 90, 620)]),
]
CARDS = [
    dict(at="Die Antwort", after_round=5, title=("DIE ANTWORT", WHT, 84), rows=[("30", "n", "30 KM/H · GEHT NOCH", GRN, 34, 500),
         ("50", "n", "AB 50 · WINTERREIFEN ZÄHLEN", ORG, 30, 600), ("langsamer", "big", "LANGSAM", RED, 110, 760),
         ("langsamer", "big", "FAHREN!", RED, 110, 880), ("langsamer", "n", "WERTE GROB GERECHNET (≈)", WHT, 20, 990)]),
    dict(at="Übrigens", after_round=5, title=("ÜBRIGENS", YEL, 84), rows=[("Sommerreifen", "n", "SOMMERREIFEN BEI SCHNEE", WHT, 30, 480),
         ("60", "big", "60 €", RED, 140, 650), ("Punkt", "n", "+ 1 PUNKT IN FLENSBURG", ORG, 32, 790),
         ("Unfall", "n", "MIT UNFALL: 120 €", RED, 34, 890)]),
    dict(at="Und jetzt ihr", after_round=5, title=("UND JETZT IHR", YEL, 80), rows=[("Was soll", "n", "WAS SOLL ALI ALS NÄCHSTES TESTEN?", WHT, 24, 480),
         ("Schreibt", "big", "SCHREIBT'S IN DIE", WHT, 56, 640), ("Schreibt", "big", "KOMMENTARE ↓", RED, 64, 730)]),
]
FACTS = [
    [("bremsen", "BEIDE BREMSEN", WHT), ("11", "CEM: STEHT ≈ 11 M", GRN), ("29", "ALI: STEHT ≈ 29 M", YEL),
     ("Elf", "11 M VOR SCHNEEMANN", GRN), ("winkt", "CEM WINKT", GRN)],
    [("30", "CEM: STEHT NACH 30 M", GRN), ("rutscht", "ALI RUTSCHT …", ORG), ("35", "ALI: ≈ 35 KM/H", RED),
     ("explodiert", "SCHNEEMANN: BUMM", WHT), ("Airbag", "AIRBAG GEHT AUF", ORG), ("Prellung", "PRELLUNG VOM GURT", ORG)],
    [("reichen", "WINTERREIFEN: ZU WENIG", ORG), ("55", "CEM: ≈ 55 KM/H", RED), ("72", "ALI: ≈ 72 KM/H", RED),
     ("Crashtest", "CRASHTEST: 50 KM/H", YEL), ("Prellungen", "CEM: PRELLUNGEN", ORG), ("Rippen", "ALI: RIPPEN GEBROCHEN", RED)],
    [("Autobahntempo", "AUTOBAHN AUF SCHNEE", WHT), ("117", "CEM: ≈ 117 KM/H", RED), ("125", "ALI: ≈ 125 KM/H", RED),
     ("fast", "40 M BRINGEN NICHTS", ORG), ("lebensgefährlich", "LEBENSGEFÄHRLICH", RED)],
    [("Vollgas", "VOLLGAS · VMAX", WHT), ("270", "NACH 40 M: > 270", RED), ("Schneemann", "SCHNEEMANN: WEG", WHT),
     ("Mauer", "MAUER: WEG", RED), ("Game", "GAME OVER", RED)],
]
MARKS = [
    [],
    [("ali", "chest", "Prellung")],
    [("cem", "chest", "Prellungen"), ("cem", "knee", "Prellungen"), ("ali", "chest", "Rippen"), ("ali", "neck", "Rippen")],
    [(w_, p, "lebensgefährlich") for w_ in ("ali", "cem") for p in ("head", "chest", "legs")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("STEHT", GRN, "Elf"), "cem": ("STEHT", GRN, "11")},
    {"ali": ("PRELLUNG", ORG, "Prellung"), "cem": ("STEHT", GRN, "30")},
    {"ali": ("RIPPEN", RED, "Rippen"), "cem": ("PRELLUNG", ORG, "Prellungen")},
    {"ali": ("KRITISCH", RED, "lebensgefährlich"), "cem": ("KRITISCH", RED, "lebensgefährlich")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "VOLLBREMSUNG", WHT), (450, "RUTSCHT …", YEL), (700, "BEIDE STEHEN", GRN)],
    [(0, "VOLLBREMSUNG", WHT), (300, "ALI: SCHNEEMANN", ORG), (330, "MAUER · AIRBAG", RED)],
    [(0, "VOLLBREMSUNG", WHT), (270, "SCHNEEMANN WEG", ORG), (300, "BEIDE IN DIE MAUER", RED)],
    [(0, "VOLLBREMSUNG", WHT), (200, "SCHNEEMANN WEG", RED), (230, "VOLL IN DIE MAUER", RED)],
    [(0, "BREMSEN?", WHT), (120, "SCHNEEMANN WEG", RED), (150, "MAUER WEG", RED), (500, "GAME OVER", RED)],
]
OUTRO_LINES = [("Bruder", "cem", "Bruder, im Winter Winterreifen!"), ("Und den Schneemann", "ali", "Und den Schneemann bauen wir neu.")]

build(globals())
# "Die Antwort" ends where "Übrigens" starts
cards[0]["t1"] = cards[1]["t0"]
