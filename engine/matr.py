import math, random
from c5 import *

WORDS = "matr_w.tsv"
PRE = 2.0
SPEEDS = [5, 10, 20, 30, 45]
GV = ["≈ 1 G", "≈ 3 G", "≈ 10 G", "≈ 25 G", "50–100+ G"]
GN = [1, 3, 10, 25, 110]
COMP = [.04, .08, .13, .16, .20]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("ALI VS MATRATZE", WHT, 74)
VS = ("", WHT)
ACC = {"ali": (), "cem": ()}
LABELS = {"ali": "SEITENANSICHT · MATRATZE", "cem": "CEM · RADAR + G-METER"}
SIM_TEXT = "MATRATZEN-SIM"
PANEL_TITLE = "AUFPRALL"
BG = grad((40, 60, 95), (130, 160, 200))

WALLC = (214, 222, 232)
WALLD = (150, 156, 170)
FLOOR = (176, 140, 104)
MATC = (240, 242, 250)
MATS = (120, 160, 220)
_W = Words(WORDS)
HIER = _W.find("Hier habt")

# ---------------- comment card ----------------
def comment(c, y0, p=1.0):
    if p <= .02: return
    x0, x1 = 100, 980
    h = 340
    yy = y0 + (1 - p) * 120
    c.rect(x0, yy, x1, yy + h, (30, 30, 30), r=26, out=(60, 60, 60), w=2)
    c.circ(x0 + 80, yy + 85, 52, (215, 215, 220), (70, 70, 70), 2)
    c.poly([(x0 + 40, yy + 100), (x0 + 60, yy + 78), (x0 + 108, yy + 74), (x0 + 124, yy + 96), (x0 + 124, yy + 106), (x0 + 40, yy + 106)], WHT, INK, 2)
    for wx in (x0 + 58, x0 + 108): c.circ(wx, yy + 107, 8, (30, 30, 30))
    c.circ(x0 + 84, yy + 125, 5, (220, 40, 40))
    c.text(x0 + 168, yy + 45, "Pedróś", 34, fill=(170, 170, 170), sw=0, anchor="lm")
    fx = x0 + 300
    c.rect(fx, yy + 30, fx + 46, yy + 45, WHT); c.rect(fx, yy + 45, fx + 46, yy + 60, (220, 40, 50))
    for k, ln in enumerate(("mach mal mit wie vil kmh ali genen", "eine matraze rennen bis es", "gefährlich ist")):
        c.text(x0 + 165, yy + 110 + k * 54, ln, 37, fill=WHT, sw=0, anchor="lm")
    c.text(x0 + 165, yy + 295, "8 Std", 28, fill=(140, 140, 140), sw=0, anchor="lm")
    c.text(x0 + 275, yy + 295, "Antworten", 28, fill=(190, 190, 190), sw=0, anchor="lm")
    c.circ(x0 + 490, yy + 295, 22, (90, 110, 150))
    hx, hy = x0 + 720, yy + 295
    c.circ(hx - 11, hy - 7, 13, (240, 60, 80)); c.circ(hx + 11, hy - 7, 13, (240, 60, 80))
    c.poly([(hx - 23, hy - 2), (hx + 23, hy - 2), (hx, hy + 22)], (240, 60, 80))
    c.text(hx + 42, hy, "1", 28, fill=(240, 60, 80), sw=0, anchor="lm")

def pre_fn(c, t):
    c.rect(0, 0, 1080, 1920, (14, 14, 18))
    comment(c, 360, back(pr(t, .1, .5)))

def hook_fn(c, t, end):
    c.rect(0, 0, 1080, 1920, (14, 14, 18))
    comment(c, 360, 1.0)
    if not end:
        if t > .2: neon(c, 480, 800, "IHR WOLLTET ES", WHT, 40, back(pr(t, .2, .5)))
        if t > HIER:
            p = back(pr(t, HIER, HIER + .4))
            c.text(480, 930, "HIER HABT", 80 * p, fill=YEL, sw=6)
            c.text(480, 1020, "IHR ES", 80 * p, fill=YEL, sw=6)
    else:
        neon(c, 480, 800, "WAS SOLL ALI ALS NÄCHSTES?", WHT, 30, 1.0)

# ---------------- mattress (side view, world metres) ----------------
def mattress_side(w, front, tau_hit=0.0, bulge=0.0, top=1.9):
    """front = x of front face (wall at x=0)."""
    c = w.c
    pts = []
    n = 14
    for k in range(n + 1):
        y = top * k / n
        b = bulge * math.sin(math.pi * k / n) ** 2 if False else 0
        pts.append((front, y))
    # front surface pushed in around impact height 1.0-1.4
    poly = [w.P(0, 0)]
    for k in range(n + 1):
        y = top * k / n
        dent = bulge * math.exp(-((y - 1.15) / .45) ** 2)
        poly.append(w.P(front + dent, y))
    poly.append(w.P(0, top))
    c.poly(poly, MATC, INK, max(1, int(w.L(.015))))
    # quilting stripes
    for k in range(1, 6):
        y = top * k / 6
        dent = bulge * math.exp(-((y - 1.15) / .45) ** 2)
        a = w.P(front + dent + .02, y); b = w.P(-.02, y)
        if a[0] < b[0]: c.line([a, b], MATS, max(1, int(w.L(.02))))

def wall_side(w):
    c = w.c
    a = w.P(0, 3); b = w.P(1.5, 0)
    c.rect(a[0], w.by0, b[0] + 400, b[1], WALLD)
    c.line([w.P(0, 0), (w.P(0, 0)[0], w.by0)], INK, max(2, int(w.L(.03))))

def room_side(w):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, WALLC)
    g = w.P(0, 0)[1]
    c.rect(w.bx0, g, w.bx0 + w.bw, w.by0 + w.bh, FLOOR)
    for k in range(-12, 4):
        P = w.P(k * .5, 0)
        c.line([P, (P[0] - w.L(.2), P[1] + w.L(.25))], (150, 115, 84), 2)
    wall_side(w)

def run_pose(hx, ph, sp, lean=None):
    s, cs = math.sin(ph), math.cos(ph)
    amp = .35 + .5 * sp
    lean = .12 + .25 * sp if lean is None else lean
    th0 = amp * s; th1 = -amp * s
    sh0 = -(.3 + .9 * sp) * max(0, -cs); sh1 = -(.3 + .9 * sp) * max(0, cs)
    hy = .86 + .04 * abs(cs)
    return (hx, hy, lean, th0, th1, sh0, sh1, -(.4 + .7 * sp) * s - .3, (.4 + .7 * sp) * s - .3)

STAND = (0, .88, 0, .05, -.05, 0, 0, .15, -.15)

def ali_side(w, i, tau, t):
    """tau 0..1 inside slow-mo window."""
    c = w.c
    sp = min(1, SPEEDS[i] / 45)
    d = COMP[i]
    xc = -.42
    hurt = False
    if tau < .3:
        u = tau / .3
        hx = xc - 2.4 * (1 - u)
        P = run_pose(hx, hx * 5.5, sp)
        front = -.2; bulge = 0
        for k in range(int(2 + 6 * sp)):
            y = .5 + k * .18
            a = w.P(hx - .5 - .2 * (k % 2), y)
            c.line([a, (a[0] - w.L(.5 + .8 * sp), a[1])], (255, 255, 255), max(2, int(w.L(.025))))
    elif tau < .45:
        u = ease((tau - .3) / .15)
        hx = xc + d * u
        lean = .12 + .25 * sp + (.25 if i == 4 else 0) * u
        P = (hx, .86, lean, .5 * sp, -.4 * sp, -.4, -.6, 1.3, 1.1)
        front = -.2; bulge = d * u
    else:
        u = ease(min(1, (tau - .45) / .35))
        front = -.2
        if i == 0:
            hx = xc + d - .05 * u; P = STAND[:1] and (hx,) + STAND[1:]; bulge = d * (1 - u)
        elif i == 1:
            hx = xc + d - .5 * u; P = (hx, .88, -.1 * (1 - u), .05, -.05, 0, 0, 1.0 * (1 - u) + .2, -.2 - .8 * (1 - u)); bulge = d * (1 - u)
        elif i == 2:
            hx = xc + d - 1.0 * u
            P = kf([(0, hx, .86, .3, .3, -.3, -.5, -.5, 1.3, 1.1), (.5, hx, .5, -.4, 1.0, .8, -.6, -.4, -1.0, -1.2),
                    (1, hx, .15, -.35, 1.5, 1.4, 0, -.1, -1.3, -1.5)], u)
            P = (hx,) + tuple(P[1:]); bulge = d * (1 - u)
        elif i == 3:
            hx = xc + d - .6 * u
            P = kf([(0, hx, .86, .4, .3, -.3, -.5, -.5, 1.3, 1.1), (1, hx, .88, -.1, .05, -.05, 0, 0, 2.6, .4)], u)
            P = (hx,) + tuple(P[1:]); bulge = d * (1 - u * .8)
            hurt = u > .7
            if u > .6:
                H = w.P(hx + .12, 1.6 - .2 * (u - .6) * 2)
                c.circ(H[0], H[1], max(2, w.L(.03)), RED)
        else:
            hx = xc + d - .9 * u
            P = kf([(0, hx, .86, .7, .3, -.3, -.5, -.5, 1.3, 1.1), (.4, hx, .5, -.6, .9, .6, -.5, -.3, -2.0, -2.2),
                    (1, hx, .12, -1.45, 1.45, 1.4, 0, 0, -2.4, -2.6)], u)
            P = (hx,) + tuple(P[1:]); bulge = d * (1 - u * .5)
            hurt = u > .5
    mattress_side(w, front, bulge=bulge)
    pose(w, "ali", P, (), hurt, t, 1)
    # impact flash
    if .3 <= tau < .5:
        k = (tau - .3) / .2
        F = w.P(-.2 + d, 1.3)
        splash_lines(w, F, .3 + .25 * i, k * .4, YEL if i < 4 else RED)
    if i == 4 and .4 <= tau:
        W_ = w.P(0, 1.55)
        if tau < .6: splash_lines(w, W_, 1.2, (tau - .4), RED, 10)
        debris(w, (-.15, 1.3), (tau - .4) * 1.4, .6, (230, 230, 240), 12, 2.5, seed=3)
    # foam gauge
    rest = max(0, .2 - (bulge if tau < .45 else d * (1 if tau < .45 else 1)))
    if tau >= .3:
        rest = max(0.0, .2 - min(d, bulge if tau < .45 else d))
    gx, gy = w.bx0 + 30, w.by0 + 70
    c.rect(gx, gy, gx + 250, gy + 54, DARK, r=10)
    col = GRN if rest > .1 else (ORG if rest > .03 else RED)
    c.text(gx + 125, gy + 27, f"SCHAUM: {rest * 100:.0f} CM", 24, fill=col, sw=0)

# ---------------- cem + G-meter ----------------
def cem_side(w, i, tau, t):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, WALLC)
    g = w.P(0, 0)[1]
    c.rect(w.bx0, g, w.bx0 + w.bw, w.by0 + w.bh, FLOOR)
    after = tau > .45
    u = ease(min(1, max(0, (tau - .45) / .3)))
    face = 1
    if i == 4 and after:
        P = (-2.2, .88, 0, .05, -.05, 0, 0, 2.9 * u + .2 * (1 - u), -2.9 * u)
    elif i == 0 and after:
        P = (-2.2, .88, -.05, .05, -.05, 0, 0, 2.8 * u, -.15)
    else:
        P = (-2.2, .88, 0, .05, -.05, 0, 0, 1.5, -.15)
    pose(w, "cem", P, (), False, t, face)
    # radar gun in front hand
    if not (after and i in (0, 4)):
        hp = w.P(-2.2 + .52 * 0 + .3 + .26, .88 + .52 - .02)
        c.rect(hp[0] - w.L(.06), hp[1] - w.L(.07), hp[0] + w.L(.2), hp[1] + w.L(.04), (30, 30, 36), out=INK, w=1)
        if tau < .45:
            a = (hp[0] + w.L(.2), hp[1] - w.L(.02))
            c.line([a, (a[0] + w.L(.6), a[1])], RED, 2)
    H = w.P(-2.2, .88 + .78)
    bub = {0: "GÄHN…", 1: "HAHA", 2: "OHA!", 3: "AUA!", 4: "BRUDER!!"}[i]
    if after:
        q = back(pr(tau, .5, .6))
        c.text(H[0] + w.L(.15), H[1] - w.L(.45), bub, max(8, w.L(.34) * q), fill=RED if i >= 3 else WHT, sw=5)
    # display panel
    x0 = w.bx0 + w.bw * .42; x1 = w.bx0 + w.bw - 24
    y0 = w.by0 + 64; y1 = w.by0 + w.bh - 24
    c.rect(x0, y0, x1, y1, DARK, r=14, out=WHT, w=2)
    hh = y1 - y0
    fs = max(16, hh * .2)
    c.text(x0 + (x1 - x0) * .27, y0 + hh * .3, f"{SPEEDS[i]}", fs * 1.4, fill=COLS[i], sw=0)
    c.text(x0 + (x1 - x0) * .27, y0 + hh * .55, "KM/H", fs * .6, fill=WHT, sw=0)
    # g bar
    bx0 = x0 + (x1 - x0) * .52; bx1 = x1 - 20
    by0 = y0 + hh * .2; by1 = y1 - hh * .2
    c.rect(bx0, by0, bx1, by1, (40, 42, 52), r=8)
    k = ease(pr(tau, .3, .45))
    full = min(1, GN[i] / 120) * k
    colb = GRN if GN[i] < 8 else (YEL if GN[i] < 20 else (ORG if GN[i] < 60 else RED))
    if full > .005:
        c.rect(bx0, by0, bx0 + (bx1 - bx0) * full, by1, colb, r=8)
    lx = bx0 + (bx1 - bx0) * 100 / 120
    c.line([(lx, by0 - 8), (lx, by1 + 8)], RED, 3)
    c.text(lx, by0 - hh * .1, "100 G", max(12, fs * .45), fill=RED, sw=0)
    if k > .3:
        c.text((bx0 + bx1) / 2, by1 + hh * .12, GV[i], max(12, fs * .55), fill=colb, sw=0)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    if who == "ali":
        M = (bh - 40) / 2.5
        w = Wd(c2, M, -1.1, box=box, gy=bh - 30)
        room_side(w)
        ali_side(w, i, tau, t)
    else:
        M = (bh - 40) / 2.4
        w = Wd(c2, M, -1.0, box=box, gy=bh - 30)
        cem_side(w, i, tau, t)

# ---------------- approach / ego (full screen) ----------------
def approach(c, t, i, u):
    c.rect(0, 0, 1080, 1920, WALLC)
    w = Wd(c, 250, -1.3, gy=1350)
    room_side(w)
    c.rect(0, 1350, 1080, 1920, FLOOR)
    mattress_side(w, -.2)
    sp = min(1, SPEEDS[i] / 45)
    # start crouch
    P = (-3.1, .7, .55, .9, -.5, -1.4, -.4, -.6, .8)
    pose(w, "ali", P, (), False, t, 1)
    c.line([w.P(-2.6, .003), w.P(-2.6, -.05)], WHT, 6)
    for k in range(int(1 + 5 * sp * u)):
        y = 1.0 + k * .15
        a = w.P(-3.6 - .1 * k, y)
        c.line([a, (a[0] - w.L(.4 * sp), a[1])], WHT, 4)

def ego(c, t, i, prog):
    c.rect(0, 0, 1080, 1920, WALLC)
    c.rect(0, 1250 + 300 * prog, 1080, 1920, FLOOR)
    s = .25 + .9 * prog ** 2.2 / max(.08, 1.02 - prog) * .3
    s = min(6, .22 + 2.2 * prog ** 3)
    cx, cy = 480, 900
    W_, H_ = 560 * s, 1100 * s
    c.rect(cx - W_ / 2 - 30 * s, 0, cx + W_ / 2 + 30 * s, cy + H_ * .55, WALLD)
    c.rect(cx - W_ / 2, cy - H_ * .45, cx + W_ / 2, cy + H_ * .55, MATC, r=30 * s, out=INK, w=max(2, int(4 * s)))
    for k in range(1, 6):
        y = cy - H_ * .45 + H_ * k / 6
        c.line([(cx - W_ / 2 + 20 * s, y), (cx + W_ / 2 - 20 * s, y)], MATS, max(2, int(6 * s)))
    for kx in (-1, 0, 1):
        for ky in range(1, 6):
            c.circ(cx + kx * W_ * .3, cy - H_ * .45 + H_ * (ky - .5) / 6, max(2, 8 * s), MATS)
    sp = min(1, SPEEDS[i] / 45)
    for k in range(int(4 + 12 * sp)):
        a = k * 2.399
        r0 = 300 + 500 * ((k * .37 + t * 2 * sp) % 1)
        P0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        c.line([P0, (cx + math.cos(a) * (r0 + 120 * sp), cy + math.sin(a) * (r0 + 120 * sp))], WHT, 5)
    # arms in view
    bob = math.sin(t * (6 + 14 * sp)) * 40 * sp
    for sg in (-1, 1):
        x = 480 + sg * 330
        c.line([(x + sg * 160, 1950), (x, 1580 + sg * bob)], ALIJ, 90)
        c.circ(x, 1560 + sg * bob, 52, SKINC, INK, 3)

# ---------------- backgrounds ----------------
def names_bg(c, t):
    c.rect(0, 0, 1080, 1920, WALLC)
    c.rect(0, 1300, 1080, 1920, FLOOR)
    c.rect(880, 0, 1080, 1300, WALLD)
    c.rect(820, 560, 880, 1300, MATC, r=12, out=INK, w=3)
    for k in range(1, 6):
        y = 560 + 740 * k / 6; c.line([(824, y), (876, y)], MATS, 5)

def draw_mat(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p < .03: return
    x0, y0 = 420, 1180
    H = 520 * p
    c.rect(x0 + 160, y0 - H - 40, x0 + 260, y0 + 10, WALLD)
    c.rect(x0, y0 - H, x0 + 160, y0, MATC, r=14, out=INK, w=3)
    for k in range(1, 6):
        y = y0 - H + H * k / 6; c.line([(x0 + 6, y), (x0 + 154, y)], MATS, 6)
    c.line([(x0, y0 + 40), (x0 + 160, y0 + 40)], YEL, 5)
    c.text(x0 + 80, y0 + 80, "20 CM", 40 * p, fill=YEL, sw=5)

def plan_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 150, -1.1, box=(40, 680, 1000, 380), gy=680 + 350)
    room_side(w)
    k = (t * .5) % 1
    ali_side(w, 4 if k > .5 else 1, min(.45, (k % .5) * 1.1), t)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, FLOOR)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (620, 1300)), ("Und das ist Cem", "n", "CEM", LBLC["cem"], 60, 540),
         ("Radarpistole", "n", "RADARPISTOLE = MISST TEMPO", WHT, 28, 640)]),
    dict(at="Und das ist die Matratze", title=("DIE MATRATZE", MATS, 84), rows=[(None, "draw", draw_mat, None, 0, 0),
         ("Wand", "n", "AN DIE WAND GELEHNT", WHT, 32, 480), ("15", "big", "≈ 15 CM", ORG, 100, 600),
         ("Schaum", "n", "SCHAUM ZUM ABBREMSEN", WHT, 30, 700)]),
    dict(at="Jetzt die Physik", title=("DIE PHYSIK", WHT, 84), rows=[("doppelt", "n", "2× SO SCHNELL", WHT, 40, 520),
         ("viermal", "big", "= 4× WUCHT", RED, 110, 680)]),
    dict(at="Ein Mensch geht", title=("WIE SCHNELL RENNT MAN?", WHT, 56), rows=[("geht", "n", "GEHEN ≈ 5 KM/H", GRN, 36, 480),
         ("Freizeitläufer", "n", "JOGGEN ≈ 10–12 KM/H", YEL, 36, 570), ("Usain", "big", "44,7 KM/H", RED, 110, 730),
         ("Berlin", "n", "USAIN BOLT · BERLIN 2009", WHT, 28, 840)]),
    dict(at="Und ab wann", title=("AB WANN GEFÄHRLICH?", WHT, 60), rows=[("Stanford", "n", "STANFORD-STUDIE:", WHT, 32, 480),
         ("Aufprall", "big", "100 G", RED, 130, 640), ("Risiko", "n", "= 50 % RISIKO", ORG, 34, 760),
         ("Gehirnerschütterung", "n", "GEHIRNERSCHÜTTERUNG", ORG, 30, 830), ("Erdanziehung", "n", "100 × ERDANZIEHUNG", YEL, 30, 940)]),
    dict(at="Die Regel", bg=plan_bg, title=("DIE REGEL", YEL, 84), rows=[("schneller", "n", "SCHNELLER = WENIGER MATRATZE", WHT, 26, 460),
         ("übrig", "n", "WENIG MATRATZE = HARTER STOPP", ORG, 26, 560)]),
]
CARDS = [
    dict(at="Die Antwort", after_round=5, title=("DIE ANTWORT", WHT, 84), rows=[("20", "n", "BIS ≈ 20 KM/H · SPASS", GRN, 34, 500),
         ("30", "n", "AB 30 KM/H · TUT WEH", ORG, 34, 600), ("Bolt-Tempo", "big", "≈ 45 KM/H", RED, 100, 760),
         ("gefährlich", "n", "RICHTIG GEFÄHRLICH", RED, 34, 870), ("gefährlich", "n", "WERTE GROB GERECHNET (≈)", WHT, 20, 950)]),
    dict(at="Und jetzt ihr", after_round=5, title=("UND JETZT IHR", YEL, 80), rows=[("Was soll", "n", "WAS SOLL ALI ALS NÄCHSTES TESTEN?", WHT, 24, 480),
         ("Schreibt", "big", "SCHREIBT'S IN DIE", WHT, 56, 640), ("Schreibt", "big", "KOMMENTARE ↓", RED, 64, 730)]),
]
FACTS = [
    [("gemütlich", "GEMÜTLICH REIN", WHT), ("Puff", "„PUFF“", GRN), ("Zentimeter", "NUR PAAR CM EINGEDRÜCKT", GRN), ("Ungefähr ein", "≈ 1 G", GRN), ("Hinlegen", "= WIE HINLEGEN", GRN)],
    [("joggt", "JOGGT REIN", WHT), ("federt", "FEDERT ZURÜCK", GRN), ("Ungefähr drei", "≈ 3 G", YEL), ("Achterbahn", "= ACHTERBAHN", YEL), ("lacht", "ALI LACHT", GRN)],
    [("Voller", "VOLLER SPRINT", WHT), ("platt", "MATRATZE FAST PLATT", ORG), ("Ungefähr zehn", "≈ 10 G", ORG), ("Hintern", "AUF DEN HINTERN", ORG), ("gut", "ALLES GUT", GRN)],
    [("Profi", "PROFI-TEMPO", WHT), ("Schaum", "KAUM SCHAUM ÜBRIG", RED), ("25", "≈ 25 G (SPITZE HÖHER)", ORG), ("Nase", "NASE!", RED), ("weh", "TUT WEH", RED)],
    [("Bolt", "BOLT-TEMPO", WHT), ("durch.", "MATRATZE SCHLÄGT DURCH", RED), ("Wand", "KOPF → WAND", RED), ("Schnitt", "Ø > 50 G · SPITZE > 100", RED),
     ("Crashtest", "CRASHTEST 40 KM/H ≈ 100 G", YEL), ("Gehirnerschütterung", "GEHIRNERSCHÜTTERUNG", RED)],
]
MARKS = [[], [], [("ali", "back", "Hintern")], [("ali", "face", "Nase")], [("ali", "head", "Wand"), ("ali", "neck", "Gehirnerschütterung")]]
STATUS = [
    {"ali": ("OK", GRN, "Puff"), "cem": ("GÄHNT", GRN, "gähnt")},
    {"ali": ("LACHT", GRN, "lacht"), "cem": ("LACHT", GRN, "lacht")},
    {"ali": ("OK", GRN, "gut"), "cem": ("OHA", ORG, "Hintern")},
    {"ali": ("NASE AUA", ORG, "Nase"), "cem": ("AUTSCH", ORG, "weh")},
    {"ali": ("K.O.", RED, "Sterne"), "cem": ("SCHOCK", RED, "Wand")},
]
EVENTS = [
    [(0, "ANLAUF", WHT), (300, "PUFF", GRN), (450, "STEHT", GRN)],
    [(0, "ANLAUF", WHT), (300, "KONTAKT", GRN), (450, "ZURÜCKGEFEDERT", GRN)],
    [(0, "SPRINT", WHT), (300, "KONTAKT", ORG), (400, "FAST PLATT", ORG), (550, "AUF DEN HINTERN", ORG)],
    [(0, "SPRINT", WHT), (300, "KONTAKT", RED), (420, "KAUM SCHAUM", RED), (700, "NASE!", RED)],
    [(0, "BOLT-TEMPO", WHT), (300, "KONTAKT", RED), (400, "DURCHGESCHLAGEN", RED), (420, "KOPF → WAND", RED), (700, "K.O.", RED)],
]
OUTRO_LINES = [("Bruder", "cem", "Bruder, nächstes Mal nehmen wir zwei Matratzen!"), ("Oder ich", "ali", "Oder ich renne einfach langsamer.")]

build(globals())
