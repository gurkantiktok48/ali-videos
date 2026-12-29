import math, random
from c5 import *

WORDS = "kart_w.tsv"
SPEEDS = [20, 40, 60, 120, 250]
ULAB = [f"{s} KM/H" for s in SPEEDS]
DLAB = ULAB
CHIPS = [str(s) for s in SPEEDS]
TITLE = ("GOKART-CRASH", (255, 214, 0), 96)
VS = ("ALI VS REIFENSTAPEL", WHT)
ACC = {"ali": ("helmet",), "cem": ("vest",)}
LABELS = {"ali": "ALI · IM KART", "cem": "CEM · STRECKENPOSTEN"}
SIM_TEXT = "KART-SIM"
PANEL_TITLE = "VERLETZUNGEN"
BG = grad((12, 30, 22), (20, 60, 40))

VIS = [3.0, 5.0, 7.0, 11.0, 24.0]   # visual speed (m per slow-mo unit)
TC = [.35, .3, .3, .25, .15]       # contact time in the window
STOP = [.25, .45, .6, .9, 0]       # how deep the kart pushes into the stack (m)
NOD = [.15, .7, .6, .5, .0]        # forward head whip (rad)

ASPH = (58, 60, 66)
ASPHL = (80, 82, 90)
GRASS = (46, 120, 60)
SKY = (120, 170, 220)
KARTC = (232, 70, 50)
TIRE = (26, 26, 30)
STACKX = 3.4                       # front face of the tyre stack (m)

# ---------------- track ----------------
def kerb(c, w, x0, x1, y):
    n = int((x1 - x0) / .5) + 2
    for k in range(n):
        xx = math.floor(x0 / .5) * .5 + k * .5
        a = w.P(xx, y); b = w.P(xx + .5, y - .08)
        c.rect(a[0], a[1], b[0], b[1], RED if int(round(xx / .5)) % 2 else WHT)

def track(w, t):
    c = w.c
    g0 = w.P(0, 0)[1]
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, SKY)
    # tribune + fence in the back
    fy = w.P(0, 1.6)[1]
    c.rect(w.bx0, fy, w.bx0 + w.bw, g0, GRASS)
    x0 = w.camx - w.bw / 2 / w.M - 1
    for k in range(int(w.bw / w.M / .4) + 4):
        xx = math.floor(x0 / .4) * .4 + k * .4
        P = w.P(xx, 0)
        c.line([(P[0], fy), (P[0], g0 - w.L(.1))], (150, 150, 160), max(1, w.L(.02)))
    c.line([(w.bx0, fy), (w.bx0 + w.bw, fy)], (180, 180, 190), max(2, w.L(.04)))
    # banner (only in full-screen views)
    if w.bw < 1050: bp = None
    else: bp = w.P(-6, 2.3)
    if bp:
      bq = w.P(-1, 1.8)
      c.rect(bp[0], bp[1], bq[0], bq[1], (20, 24, 36), out=YEL, w=2)
      c.text((bp[0] + bq[0]) / 2, (bp[1] + bq[1]) / 2, "KARTBAHN", max(8, w.L(.32)), fill=YEL, sw=0)
    # asphalt
    c.rect(w.bx0, g0, w.bx0 + w.bw, w.by0 + w.bh, ASPH)
    for k in range(int(w.bw / w.M / 1.0) + 3):
        xx = math.floor(x0) + k
        P = w.P(xx, 0)
        c.line([(P[0], g0), (P[0] - w.L(.5), w.by0 + w.bh)], ASPHL, max(1, w.L(.015)))
    kerb(c, w, x0, x0 + w.bw / w.M + 2, .02)

def tire(c, w, x, y, ang=0.0, col=RED):
    """Side view of one tyre in the stack: width .6, height .25; ang tumbles it."""
    pts = [(-.3, -.12), (.3, -.12), (.3, .12), (-.3, .12)]
    ca, sa = math.cos(ang), math.sin(ang)
    P = [w.P(x + ca * px - sa * py, y + sa * px + ca * py) for px, py in pts]
    c.poly(P, TIRE, INK, max(1, w.L(.015)))
    a = [w.P(x + ca * px - sa * py, y + sa * px + ca * py) for px, py in [(-.3, -.02), (.3, -.02), (.3, .03), (-.3, .03)]]
    c.poly(a, col)

def stack(w, t, push=0.0, mode=0, k=0.0, seed=3):
    """Tyre wall: 3 columns x 4 rows. push = compression (m). mode 1: kart under-rides (top tyres tumble).
    mode 2: blown apart (k = time since impact)."""
    c = w.c
    rr = random.Random(seed)
    for col in range(3):
        for row in range(4):
            bx = STACKX + .3 + col * .6
            by = .13 + row * .25
            cc = RED if (row + col) % 2 else WHT
            if mode == 2:
                vx = 6 + rr.random() * 10; vy = 2 + rr.random() * 5
                x = bx + vx * k; y = max(.12, by + vy * k - 4.9 * k * k)
                tire(c, w, x, y, k * (4 + rr.random() * 8), cc)
            elif mode == 1:
                x = bx + push * (1 - col * .25)
                y = by
                ang = 0
                if row >= 1 and col == 0:
                    ang = -min(1.4, k * 3) ; x -= min(.5, k * 1.2); y = by - min(by - .35, k * .8) if row == 1 else by - min(by - .4, k * 1.6)
                tire(c, w, x, y, ang, cc)
            else:
                x = bx + push * (1 - col * .3) * (1 - .15 * row)
                tire(c, w, x, by, 0, cc)

def kart(w, x, nod=0.0, hurt=False, t=0.0, spin=0.0, lift=0.0, squash=0.0, wheel=0.0):
    """Go-kart side view, front at +x, centre x (m). nod>0: head whips forward."""
    c = w.c
    cx, cy = x, lift
    def P(dx, dy):
        if spin:
            ca, sa = math.cos(spin), math.sin(spin)
            dx, dy = ca * dx - sa * (dy - .3), sa * dx + ca * (dy - .3); dy += .3
        return w.P(cx + dx, cy + dy)
    lw = max(1, w.L(.015))
    # chassis + bumpers
    c.line([P(-.75, .1), P(.75, .1)], (60, 60, 66), max(2, w.L(.05)))
    nose = [P(.45 - squash, .12), P(.95 - squash, .1), P(1.0 - squash, .22), P(.6 - squash, .3)]
    c.poly(nose, KARTC, INK, lw)
    side = [P(-.6, .12), P(.4, .12), P(.4, .26), P(-.6, .26)]
    c.poly(side, tuple(int(v * .75) for v in KARTC), INK, lw)
    c.rect(P(-.95, .3)[0], P(-.95, .3)[1], P(-.7, .12)[0], P(-.7, .12)[1], (40, 40, 46))
    # wheels
    rot = t * 30
    for wx, r in ((-.55, .14), (.55, .12)):
        W0 = P(wx, r); rr = w.L(r)
        c.circ(W0[0], W0[1], rr, TIRE, INK, 1)
        c.circ(W0[0], W0[1], rr * .45, (170, 170, 180))
        c.line([W0, (W0[0] + math.cos(rot) * rr * .45, W0[1] + math.sin(rot) * rr * .45)], (90, 90, 96), max(1, w.L(.02)))
    # seat + driver (sitting)
    seat = [P(-.5, .12), P(-.2, .12), P(-.3, .55), P(-.48, .58)]
    c.poly(seat, (30, 30, 34), INK, lw)
    hip = P(-.3, .25); knee = P(.15, .38); foot = P(.45, .2)
    c.line([hip, knee, foot], PANTS, max(3, w.L(.13)))
    sh = P(-.32 + .3 * math.sin(nod * .5), .25 + .5 * math.cos(nod * .5))
    c.line([hip, sh], ALIJ, max(3, w.L(.24)))
    whl = P(.25 - .05 * wheel, .48)
    c.line([P(.2, .2), whl], (40, 40, 44), max(2, w.L(.04)))
    c.ell(whl[0] - w.L(.04), whl[1] - w.L(.13), whl[0] + w.L(.04), whl[1] + w.L(.13), None, (20, 20, 24), max(2, w.L(.04)))
    c.line([sh, whl], ALIJ, max(2, w.L(.08)))
    # helmet head (nod forward)
    a = nod
    hx = (sh[0] - w.P(cx, 0)[0]) / w.M + .25 * math.sin(a)
    H = (sh[0] + w.L(.25) * math.sin(a), sh[1] - w.L(.25) * math.cos(a))
    r = max(3, w.L(.16))
    c.circ(H[0], H[1], r, ALIJ, INK, 1)
    c.chord(H[0] - r * .2, H[1] - r * .55, H[0] + r * 1.0, H[1] + r * .45, 270, 90, (30, 40, 60))
    c.text(H[0] - r * .3, H[1] + r * .05, "A", max(6, r * .9), fill=WHT, sw=0)
    if hurt:
        for k in range(3):
            aa = t * 6 + k * 2.1
            c.text(H[0] + math.cos(aa) * r * 2, H[1] - r * 1.8 + math.sin(aa) * r * .5, "★", max(8, r * 1.1), fill=YEL, sw=0)

def cem(w, x, t, duck=0.0, hit=0.0, wave=True):
    """Cem standing next to the stack with a flag. duck 0..1, hit>0: knocked over."""
    if hit > 0:
        a = min(1.45, hit * 5)
        pose(w, "cem", (x + .3 * min(1, hit * 3), .84 - .6 * min(1, hit * 3), a, .4, .2, .2, .3, 2.5, 2.8), ("vest",), True, t, -1)
        return
    fl = math.sin(t * 9) * .5 if wave else 0
    hy = .84 - .35 * duck
    pose(w, "cem", (x, hy, -.1 * duck, .6 * duck, -.3 * duck, -1.1 * duck, .9 * duck, -2.4 + fl * .3 + duck * 1.5, -.3), ("vest",), False, t, -1)
    if duck < .5:
        hand = w.P(x - .35 + .05 * fl, hy + .95)
        top = (hand[0] - w.L(.1), hand[1] - w.L(.55))
        c = w.c
        c.line([hand, top], (200, 200, 200), max(2, w.L(.03)))
        for i in range(3):
            for j in range(3):
                q0 = (top[0] - w.L(.12) * (i + 1) * (1 + .1 * fl), top[1] + w.L(.1) * j)
                q1 = (top[0] - w.L(.12) * i * (1 + .1 * fl), top[1] + w.L(.1) * (j + 1))
                c.rect(min(q0[0], q1[0]), q0[1], max(q0[0], q1[0]), q1[1], INK if (i + j) % 2 else WHT)

def bump_flash(w, P, k, col=YEL, n=10, sev=.5, word="BUMM!"):
    splash_lines(w, P, sev, k, col, n)
    if k < .12:
        w.c.text(P[0], P[1] - w.L(1.1), word, w.L(.45) * (1 + sev * .6), fill=col, sw=8)

CEMX = 6.0

def crash_side(w, i, tau, who, t):
    track(w, t)
    tc = TC[i]; v = VIS[i]
    k = tau - tc
    front = .95
    if k < 0:
        xa = STACKX - front + v * k
        stack(w, t)
        cem(w, CEMX, t)
        kart(w, xa, 0, t=t)
        return
    if i < 3:
        d = STOP[i]
        u = min(1, k * v / max(d, 1e-3) / 1.6)
        push = d * math.sin(min(1, u) * math.pi / 2)
        back_ = max(0, (k - .3)) * .4 * (i + 1) * 0  # stays in the stack
        xa = STACKX - front + push
        stack(w, t, push)
        nod = NOD[i] * math.sin(min(math.pi, k * 9)) * math.exp(-k * 2)
        cem(w, CEMX, t, duck=0 if i == 0 else min(1, k * 4) * (.3 if i == 1 else .8))
        kart(w, xa, nod, hurt=(i >= 1 and k > .2), t=t, wheel=1 if 0 < k < .3 else 0, squash=min(.1, k * .5) * (i > 0))
        bump_flash(w, w.P(STACKX, .5), k * 1.5, YEL if i == 0 else ORG, 8 + 2 * i, SEV[i], "PLOPP!" if i == 0 else "BUMM!")
        if i == 1 and k > .05:
            H = w.P(STACKX - .3, 1.3)
            w.c.text(H[0], H[1] - w.L(.35), "HELM!", w.L(.28), fill=ORG, sw=6)
        if i == 2 and k > .1:
            H = w.P(STACKX - .6, 1.2)
            w.c.text(H[0], H[1] - w.L(.4), "RIPPEN!", w.L(.28), fill=RED, sw=6)
        return
    if i == 3:
        u = min(1, k * 2.2)
        push = .9 * math.sin(u * math.pi / 2)
        xa = STACKX - front + push + .2 * u
        stack(w, t, push * .6, mode=1, k=k)
        cem(w, CEMX, t, duck=min(1, k * 5))
        kart(w, xa, .6 * min(1, k * 6), hurt=k > .15, t=t, squash=.15 * u, wheel=1)
        bump_flash(w, w.P(STACKX, .6), k * 1.3, RED, 12, 1.0, "KRACH!")
        if k > .1:
            H = w.P(STACKX + .2, 1.6)
            w.c.text(H[0], H[1], "UNTER DIE REIFEN!", w.L(.22), fill=RED, sw=6)
        return
    # round 5: blown through the stack, Ali + kart fly, tyre hits Cem
    stack(w, t, mode=2, k=k)
    fly = k
    xa = STACKX - front + 14 * fly
    lift = max(0.0, 6 * fly - 4.9 * fly * fly) * 1.2
    kart(w, xa, .4, hurt=True, t=t, spin=-4 * fly, lift=lift)
    hit = max(0.0, k - .18)
    cem(w, CEMX, t, hit=hit)
    if hit > 0:
        tire(w.c, w, CEMX - .2 + hit * 3, 1.3 - hit * 2, hit * 9, RED)
        H = w.P(CEMX, 2.4)
        w.c.text(H[0], H[1], "AUA!", w.L(.4), fill=RED, sw=6)
    bump_flash(w, w.P(STACKX, .6), k * 2, RED, 14, 1.0, "KRAWUMM!")

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    M = (bh - 40) / 3.0
    cam = 2.2 if who == "ali" else 5.0
    if i == 4: cam = 4.2
    w = Wd(c2, M, cam, box=box, gy=bh - 40)
    crash_side(w, i, tau, who, t)

# ---------------- full-screen views ----------------
def approach(c, t, i, u):
    sp = min(1, SPEEDS[i] / 120)
    xa = -9 + 6 * u
    w = Wd(c, 140, xa + 2.5, gy=1300)
    track(w, t)
    stack(w, t)
    cem(w, CEMX, t)
    kart(w, xa, 0, t=t)
    for k in range(int(3 + 6 * sp)):
        P = w.P(xa - 1.0, .1 + k * .1)
        c.line([(P[0] - 260 * sp - 40, P[1]), P], WHT, 4)
    if i == 4:
        P = w.P(xa - 1.0, .3)
        for k in range(6):
            c.circ(P[0] - 40 - k * 35, P[1] + 10 * math.sin(t * 20 + k), 18 + k * 4, (200, 200, 210) if k % 2 else ORG)

def ego(c, t, i, prog):
    """Ali's view: track rushing towards the tyre wall."""
    vx, vy = 480, 820
    c.rect(0, 0, 1080, vy, SKY)
    c.rect(0, vy - 120, 1080, vy, GRASS)
    for k in range(30):
        x = k * 40 - (t * 40) % 40
        c.line([(x, vy - 120), (x, vy - 10)], (150, 150, 160), 2)
    c.rect(0, vy, 1080, 1920, ASPH)
    ph = (t * (1 + i) * .8) % 1
    for k in range(10):
        uu = (k + ph) / 10; y = vy + 1100 * uu * uu
        c.line([(vx - 60 - 700 * uu, y), (vx + 60 + 700 * uu, y)], ASPHL, 2 + 4 * uu)
    # kerbs left/right
    for k in range(12):
        uu = (k + ph) / 12; y = vy + 1100 * uu * uu; h = 10 + 60 * uu
        for sgn in (-1, 1):
            x = vx + sgn * (120 + 900 * uu)
            c.rect(x - 40 * uu - 4, y, x + 40 * uu + 4, y + h, RED if k % 2 else WHT)
    # tyre wall ahead, growing
    sc = .25 + 2.2 * prog ** 2.2
    y0 = vy + 30 + 360 * prog ** 2
    for col in range(-3, 4):
        for row in range(4):
            x = vx + col * 110 * sc
            y = y0 - row * 48 * sc
            c.rect(x - 52 * sc, y - 46 * sc, x + 52 * sc, y, TIRE, r=10 * sc)
            c.rect(x - 52 * sc, y - 28 * sc, x + 52 * sc, y - 18 * sc, RED if (row + col) % 2 else WHT)
    # Cem with flag on the right of the wall
    cx = vx + 470 * sc; cy = y0
    c.rect(cx - 22 * sc, cy - 150 * sc, cx + 22 * sc, cy - 60 * sc, (250, 120, 20))
    c.circ(cx, cy - 175 * sc, 24 * sc, SKINC, INK, 2)
    c.line([(cx + 20 * sc, cy - 130 * sc), (cx + 30 * sc, cy - 260 * sc)], (200, 200, 200), max(2, 5 * sc))
    for a in range(3):
        for b in range(2):
            x0 = cx + 30 * sc + a * 26 * sc; y0f = cy - 260 * sc + b * 26 * sc
            c.rect(x0, y0f, x0 + 26 * sc, y0f + 26 * sc, INK if (a + b) % 2 else WHT)
    # own kart: steering wheel + hands + nose
    c.poly([(220, 1920), (300, 1520), (660, 1520), (740, 1920)], KARTC, INK, 3)
    c.ell(300, 1360, 660, 1560, None, (20, 20, 24), 28)
    c.line([(480, 1460), (480, 1640)], (20, 20, 24), 24)
    c.rect(430, 1430, 530, 1490, (20, 20, 24), r=10)
    c.text(480, 1460, f"{SPEEDS[i]}", 34, fill=GRN, sw=0)
    for hx in (310, 650):
        c.circ(hx, 1460, 40, (30, 30, 34), INK, 3)
        c.line([(hx, 1480), (hx + (-80 if hx < 480 else 80), 1950)], ALIJ, 70)
    # visor frame
    c.rect(0, 0, 1080, 110, (20, 22, 30))
    c.rect(0, 0, 60, 1920, (20, 22, 30)); c.rect(900, 0, 1080, 1920, (20, 22, 30))

def names_bg(c, t):
    w = Wd(c, 140, 1.0, gy=1300)
    track(w, t)
    stack(w, t)

def draw_scene(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p < .03: return
    w = Wd(c, 130 * p, 2.6, box=(0, 0, 1080, 1920), gy=1180)
    stack(w, t)
    kart(w, -.2, 0, t=t)
    cem(w, CEMX, t)
    c.text(w.P(-.2, 0)[0], 1240, "ALI", 36, fill=ALIJ, sw=6)
    c.text(w.P(CEMX, 0)[0], 1240, "CEM", 36, fill=CEMR, sw=6)

def draw_kart_big(c, t, tt):
    p = back(pr(t, tt, tt + .4))
    if p < .03: return
    w = Wd(c, 300 * p, .1, gy=1250)
    kart(w, 0.0, 0, t=t)
    c.text(480, 1310, "≈ 3 CM ÜBER DEM ASPHALT? KEINE KNAUTSCHZONE!", 22, fill=YEL, sw=5) if False else None
    c.text(480, 1320, "KEINE KNAUTSCHZONE", 34, fill=YEL, sw=6)

def study_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 120, 2.8, box=(40, 880, 1000, 380), gy=880 + 340)
    k = (t * .5) % 1
    crash_side(w, 1, min(.95, k), "ali", t)
    c.rect(820, 900, 980, 960, DARK, r=10, out=GRN, w=3)
    c.text(900, 930, "25 KM/H", 26, fill=GRN, sw=0)

def rule_bg(c, t):
    c.rect(0, 0, 1080, 1920, (18, 20, 30))
    w = Wd(c, 120, 2.8, box=(40, 880, 1000, 380), gy=880 + 340)
    k = (t * .5) % 1
    crash_side(w, 0, min(.95, k), "ali", t)

def outro_bg(c, t):
    w = Wd(c, 140, 2.0, gy=1380)
    track(w, t)
    stack(w, t)

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (300, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (640, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Beide sind", title=("KARTBAHN", YEL, 90), rows=[(None, "draw", draw_scene, None, 0, 0),
         ("Streckenposten", "n", "CEM = STRECKENPOSTEN", CEMR, 34, 470), ("Plan", "n", "ALIS PLAN:", WHT, 40, 560),
         ("ohne", "n", "KURVE OHNE BREMSEN", RED, 36, 650), ("passieren", "n", "WAS SOLL SCHON PASSIEREN?", WHT, 26, 740)]),
    dict(at="Jetzt die Fakten", title=("DIE FAKTEN", WHT, 84), rows=[("50", "big", "50–70 KM/H", YEL, 96, 480),
         ("Leihkart", "n", "LEIHKART", WHT, 40, 600), ("Knautschzone", "draw", draw_kart_big, None, 0, 0)]),
    dict(at="Und das Krasse", bg=study_bg, title=("ECHTE CRASHTESTS", YEL, 76), rows=[("Australien", "n", "FORSCHER IN AUSTRALIEN", WHT, 32, 460),
         ("Crashtest", "big", "CRASHTEST-PUPPEN", ORG, 62, 570), ("Grenze", "n", "GRENZE: UNTER 20 G", RED, 36, 680),
         ("besser", "n", "BESSER: UNTER 15 G", GRN, 36, 770)]),
    dict(at="Die Regel", bg=rule_bg, title=("DIE REGEL", YEL, 84), rows=[("Reifenstapel ist", "big", "REIFEN = KNAUTSCHZONE", WHT, 56, 500),
         ("weicher", "n", "JE WEICHER, DESTO …", ORG, 36, 640), ("weniger", "n", "… WENIGER G", GRN, 40, 730)]),
]
CARDS = [
    dict(at="Die Antwort", after_round=5, title=("DIE ANTWORT", WHT, 84), rows=[("Bis", "n", "BIS 40 KM/H: REIFEN FANGEN AB", GRN, 28, 500),
         ("knapp", "n", "AB 60 KM/H: KNAPP", ORG, 34, 600), ("Rennkart", "big", "RENNKART", RED, 100, 760),
         ("beste", "big", "= KEINE CHANCE", RED, 70, 880), ("beste", "n", "G-WERTE GROB GERECHNET (≈)", WHT, 20, 980)]),
    dict(at="Übrigens", after_round=5, title=("ÜBRIGENS", YEL, 84), rows=[("Helmpflicht", "big", "HELMPFLICHT", YEL, 80, 520),
         ("gebremst", "big", "VOR DER KURVE BREMSEN!", RED, 50, 680), ("warum", "n", "JETZT WISST IHR, WARUM", WHT, 30, 800)]),
    dict(at="Und jetzt ihr", after_round=5, title=("UND JETZT IHR", YEL, 80), rows=[("Was soll", "n", "WAS SOLL ALI ALS NÄCHSTES TESTEN?", WHT, 24, 480),
         ("Schreibt", "big", "SCHREIBT'S IN DIE", WHT, 56, 640), ("Schreibt", "big", "KOMMENTARE ↓", RED, 64, 730)]),
]
FACTS = [
    [("Kinderkart", "KINDERKART-TEMPO", WHT), ("rollt", "REIFEN GEBEN NACH", WHT), ("vier", "≈ 4 G", YEL),
     ("Keine", "KEINE VERLETZUNG", GRN), ("winkt", "CEM LACHT", GRN)],
    [("zehn", "≈ 10 G", YEL), ("Helm knallt", "HELM AUFS LENKRAD", ORG), ("sechs", "CRASHTEST: 6 VON 11", YEL),
     ("hält", "HELM HÄLT", GRN), ("Kopfweh", "ALI: KOPFWEH", ORG)],
    [("Vollgas", "LEIHKART VOLLGAS", WHT), ("achtzehn", "≈ 18 G", ORG), ("knapp", "KNAPP UNTER 20 G", YEL),
     ("Drittel", "NL-KLINIK: ≈ 2/3 SOLCHE CRASHS", YEL), ("Rippen", "RIPPEN GEPRELLT", RED)],
    [("Rennkart", "ECHTES RENNKART", WHT), ("fünfzig", "≈ 50 G", RED), ("taucht", "KART TAUCHT UNTER REIFEN", ORG),
     ("gebrochen", "RIPPEN GEBROCHEN", RED), ("Krankenhaus", "ALI: KRANKENHAUS", RED)],
    [("Witz", "KEIN WITZ!", YEL), ("Superkarts", "SUPERKART", WHT), ("Kubik", "250 CCM · ≈ 100 PS", ORG),
     ("bis zu", "BIS 250 KM/H", RED), ("fliegt", "ALI: DURCH DIE REIFEN", RED), ("trifft", "REIFEN TRIFFT CEM", RED),
     ("Game", "GAME OVER", RED)],
]
MARKS = [
    [],
    [("ali", "head", "Helm knallt")],
    [("ali", "chest", "Rippen")],
    [("ali", "chest", "gebrochen"), ("ali", "belly", "Bauch")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("OK", GRN, "Keine"), "cem": ("OK", GRN, "winkt")},
    {"ali": ("KOPFWEH", ORG, "Kopfweh"), "cem": ("OK", GRN, "Kopfweh")},
    {"ali": ("PRELLUNG", RED, "Rippen"), "cem": ("OK", GRN, "Rippen")},
    {"ali": ("KLINIK", RED, "Krankenhaus"), "cem": ("SCHOCK", ORG, "Krankenhaus")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "REINROLLEN", WHT), (350, "PLOPP", YEL), (500, "ALLES OK", GRN)],
    [(0, "ANFAHRT", WHT), (300, "EINSCHLAG", ORG), (380, "HELM AUFS LENKRAD", ORG)],
    [(0, "VOLLGAS", WHT), (300, "EINSCHLAG", ORG), (400, "BRUST AUFS LENKRAD", RED)],
    [(0, "RENNKART", WHT), (250, "EINSCHLAG", RED), (400, "UNTER DIE REIFEN", RED)],
    [(0, "100 PS", WHT), (150, "DURCH DIE REIFEN", RED), (330, "REIFEN TRIFFT CEM", RED), (600, "GAME OVER", RED)],
]
OUTRO_LINES = [("Bruder", "cem", "Bruder, nie wieder Streckenposten!"), ("Nächstes", "ali", "Nächstes Mal bremse ich. Vielleicht.")]

build(globals())
cards[0]["t1"] = cards[1]["t0"]
