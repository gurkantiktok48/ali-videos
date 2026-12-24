import math, random
from c5 import *

WORDS = "lift5_w.tsv"
SPEEDS = [1, 3, 10, 30, 100]
KMH = [28, 48, 87, 151, 276]
HM = [3, 9, 30, 90, 300]
ULAB = [f"{s}. STOCK" for s in SPEEDS]
DLAB = [f"{h} M · {v} KM/H" for h, v in zip(HM, KMH)]
DLAB_SIZE = 72
CHIPS = ["1.", "3.", "10.", "30.", "100."]
HOOK_CHIPS = ["1.", "3.", "10.", "30.", "100."]
TITLE = ("AUFZUG OHNE SEIL", WHT, 74)
VS = ("1. BIS 100. STOCK", YEL)
ACC = {"ali": (), "cem": ()}
LABELS = {"ali": "KABINE · ALI LIEGT FLACH", "cem": "KABINE · CEM SPRINGT"}
SIM_TEXT = "LIFT-SIM"
BG = grad((40, 60, 95), (130, 160, 200))

SHAFT = (44, 48, 60)
SHAFTL = (70, 76, 92)
CABW = (214, 216, 224)
CABD = (150, 154, 166)
FLOORC = (90, 92, 100)
RAIL = (120, 126, 140)

def cabin(w, y0=0.0, crush=0.0, rope=True, t=0., light=True):
    """Cabin cross-section with floor at y0, walls at x=+-1.1."""
    c = w.c
    top = y0 + 2.4 - crush
    a = w.P(-1.15, top + .08); b = w.P(1.15, y0 - .12)
    c.rect(a[0], a[1], b[0], b[1], CABD, out=INK, w=2)
    p = w.P(-1.05, top); q = w.P(1.05, y0)
    c.rect(p[0], p[1], q[0], q[1], CABW if light else (120, 122, 130))
    # handrail + floor
    h1 = w.P(-1.05, y0 + .9); h2 = w.P(1.05, y0 + .9)
    if top > y0 + 1.0: c.line([h1, h2], (170, 174, 186), max(2, w.L(.04)))
    f1 = w.P(-1.05, y0 + .06); f2 = w.P(1.05, y0)
    c.rect(f1[0], f1[1], f2[0], f2[1], FLOORC)
    lp = w.P(-.3, top - .02); lq = w.P(.3, top - .08)
    if top > y0 + .5: c.rect(lp[0], lp[1], lq[0], lq[1], (255, 250, 220) if light else (90, 90, 90))
    if rope:
        r = w.P(0, top + .08); c.line([r, (r[0], w.by0 - 10)], (60, 60, 66), max(2, w.L(.05)))
        r2 = w.P(.15, top + .08); c.line([r2, (r2[0], w.by0 - 10)], (60, 60, 66), max(2, w.L(.05)))

def shaft_bg(w):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, SHAFT)
    for x in (-1.35, 1.35):
        a = w.P(x - .05, 400); b = w.P(x + .05, -50)
        c.rect(a[0], max(w.by0, a[1]), b[0], min(w.by0 + w.bh, b[1]), RAIL)
    g = w.P(0, -.12)[1]
    c.rect(w.bx0, g, w.bx0 + w.bw, w.by0 + w.bh, (36, 38, 46))

ALI_L = (-.3, .14, -1.55, 1.55, 1.5, 0, 0, -2.6, -2.8)
CEM_S = (.55, .92, 0, .05, -.05, 0, 0, .2, -.2)
CEM_L = (.2, .14, 1.55, -1.5, -1.45, 0, 0, 2.6, 2.8)
KF = {
    ("cem", 0): [(0, .55, 1.08, 0, .3, .2, -.5, -.4, 2.5, 2.6), (.06, .55, .7, .2, 1.0, .9, -1.8, -1.7, .9, .8),
                 (.3,) + CEM_S, (1.0,) + CEM_S],
    ("cem", 1): [(0, .55, 1.08, 0, .3, .2, -.5, -.4, 2.5, 2.6), (.05, .55, .45, .4, 1.4, 1.3, -2.6, -2.5, 1.2, 1.0),
                 (.3, .4, .2, 1.0, .2, .1, -.4, -.3, 2.0, 2.2), (1.0,) + CEM_L],
    ("cem", 2): [(0, .55, 1.08, 0, .3, .2, -.5, -.4, 2.5, 2.6), (.04, .55, .3, .6, 1.5, 1.4, -2.8, -2.7, 1.5, 1.4),
                 (.2,) + CEM_L, (1.0,) + CEM_L],
}
def ali_pose(i, tau):
    b = [.04, .12, .25, .3, .3][i] * math.sin(math.pi * pr(tau, 0, .25))
    hx, hy, at, t0, t1, s0, s1, a0, a1 = ALI_L
    return (hx, hy + b, at, t0 + b, t1, s0, s1, a0, a1)

def draw_crash(w, i, tau, t):
    shaft_bg(w)
    crush = [0, 0, .1, .8, 1.65][i] * ease(pr(tau, 0, .08))
    cabin(w, 0, crush, rope=False, t=t, light=(math.sin(t * 40) > -.3) if i >= 2 else True)
    pose(w, "ali", ali_pose(i, tau), ACC["ali"], hurt=tau > .2, t=t)
    pose(w, "cem", kf(KF[("cem", min(i, 2))], tau), ACC["cem"], hurt=tau > .15, t=t)
    if crush > .5:
        top = 2.4 - crush
        p = w.P(-1.15, top + .1); q = w.P(1.15, top - .15)
        w.c.rect(p[0], p[1], q[0], q[1], CABD, out=INK, w=2)
        if i == 4:
            p = w.P(-1.15, top + .1); q = w.P(1.15, -.1)
            w.c.rect(p[0], p[1], q[0], q[1], (130, 134, 146), out=INK, w=3)
            for k in range(6):
                a = w.P(-1.1 + k * .4, top); b = w.P(-.9 + k * .4, -.05)
                w.c.line([a, b], (90, 94, 106), max(2, w.L(.04)))
    if i >= 1:
        debris(w, (0, .1), min(tau, .8), SEV[i], (170, 170, 180), n=4 + 3 * i, spread=1.5, seed=i)
    splash_lines(w, w.P(.55, .05), SEV[i], tau)

def crash_view(c2, box, i, tau, who, t, scale=1.0):
    bx, by, bw, bh = box
    if who == "ali":
        M = (bh - 40) / 2.7; w = Wd(c2, M, -.1, box=box, gy=bh - 40)
    else:
        M = (bh - 40) / 2.6; w = Wd(c2, M, .3, box=box, gy=bh - 40)
    draw_crash(w, i, tau, t)

def building(w, nmax, t):
    c = w.c
    c.rect(w.bx0, w.by0, w.bx0 + w.bw, w.by0 + w.bh, (30, 34, 48))
    a = w.P(-1.4, 10000); b = w.P(1.4, -1)
    c.rect(a[0], max(-50, a[1]), b[0], min(2000, b[1]), SHAFT)
    for x in (-1.35, 1.35):
        a = w.P(x - .05, 10000); b = w.P(x + .05, -1)
        c.rect(a[0], max(-50, a[1]), b[0], min(2000, b[1]), RAIL)
    lo = int(max(0, (w.camy - 12) // 3)); hi = int((w.camy + 12) // 3) + 1
    for n in range(lo, hi + 1):
        y = n * 3.0
        p = w.P(-6, y + .25); q = w.P(-1.4, y)
        c.rect(p[0], p[1], q[0], q[1], (120, 124, 138))
        p = w.P(1.4, y + .25); q = w.P(6, y)
        c.rect(p[0], p[1], q[0], q[1], (120, 124, 138))
        lab = "EG" if n == 0 else f"{n}. OG"
        P = w.P(-3.4, y + 1.4)
        c.text(P[0], P[1], lab, 44, fill=(200, 205, 220), sw=4)

def approach(c, t, i, u):
    n = SPEEDS[i]
    y0 = n * 3.0 + .25
    fall = 0.0
    if u > .8: fall = (u - .8) / .2 * 1.2
    w = Wd(c, 150, 0, gy=1150, camy=y0)
    building(w, n, t)
    cabin(w, y0 - fall, rope=u <= .8, t=t)
    wi = Wd(c, 150, 0, gy=1150, camy=-fall + y0 - y0)
    wi.camy = w.camy - (y0 - fall)
    hx, hy, at, t0, t1, s0, s1, a0, a1 = ALI_L
    pose(Wd(c, 150, 0, gy=1150, camy=w.camy - (y0 - fall)), "ali", (hx, hy, at, t0, t1, s0, s1, a0, a1))
    pose(Wd(c, 150, 0, gy=1150, camy=w.camy - (y0 - fall)), "cem", CEM_S)
    if u > .8:
        P = w.P(0, y0 + 2.6 + (u - .8) * 8)
        c.text(P[0] + 120, P[1], "KNACK!", 50, fill=YEL, sw=6)

def ego(c, t, i, prog):
    sh = 8 * math.sin(t * 50) * (.4 + SEV[i])
    c.rect(0, 0, 1080, 1920, (150, 152, 164))
    cx, cy = 540 + sh, 820
    c.poly([(0, 0), (1080, 0), (cx + 330, cy - 240), (cx - 330, cy - 240)], (176, 178, 190), INK, 3)
    c.poly([(0, 1920), (1080, 1920), (cx + 330, cy + 240), (cx - 330, cy + 240)], (166, 168, 180), INK, 3)
    c.poly([(0, 0), (cx - 330, cy - 240), (cx - 330, cy + 240), (0, 1920)], (190, 192, 204), INK, 3)
    c.poly([(1080, 0), (cx + 330, cy - 240), (cx + 330, cy + 240), (1080, 1920)], (184, 186, 198), INK, 3)
    on = math.sin(t * 37) > -.2
    c.rect(cx - 330, cy - 240, cx + 330, cy + 240, (214, 216, 224), out=INK, w=3)
    c.rect(cx - 160, cy - 60, cx + 160, cy + 60, (255, 248, 210) if on else (90, 90, 96), r=10, out=INK, w=3)
    n = max(0, int(round(SPEEDS[i] * (1 - prog))))
    c.rect(cx - 150, cy - 220, cx + 150, cy - 120, (20, 20, 26), r=10)
    c.d.text((cx * K, (cy - 170) * K), f"{n:>3}", font=MFont(70 * K), fill=RED, anchor="mm")
    # Cem's legs mid-jump on the right
    c.line([(900, 1920), (880, 1500)], PANTS, 70)
    c.line([(980, 1920), (990, 1520)], tuple(int(v * .8) for v in PANTS), 70)
    c.rect(820, 1200, 1080, 1520, CEMJ, r=40)
    # Ali's arms around his head
    c.ell(-120, 1500, 300, 1960, ALIJ, INK, 4)
    c.ell(780 - 900, 1700, 1200 - 900, 2100, ALIJ)

def names_bg(c, t):
    c.rect(0, 0, 1080, 1920, (60, 64, 80))
    c.rect(0, 1300, 1080, 1920, (110, 112, 120))
    c.rect(560, 560, 1000, 1300, (180, 184, 196), out=INK, w=4)
    c.line([(780, 560), (780, 1300)], INK, 4)
    c.rect(740, 470, 820, 530, (20, 20, 26), r=8)
    c.text(780, 500, "▼", 34, fill=RED, sw=0)

def cabin_bg(c, t):
    w = Wd(c, 300, 0, gy=1380)
    shaft_bg(w); cabin(w, 0, t=t)
    pose(w, "ali", ALI_L); pose(w, "cem", CEM_S)

def cut_bg(c, t):
    w = Wd(c, 250, 0, gy=1400)
    shaft_bg(w); cabin(w, 0, rope=False, t=t)
    pose(w, "ali", ALI_L); pose(w, "cem", CEM_S)

def outro_bg(c, t):
    c.rect(0, 1380, 1080, 1920, (110, 112, 120))

SCENES = [
    dict(at="Das ist Ali", bg=names_bg, rows=[(None, "fig", "ali", None, 1.0, (260, 1300)), (.2, "n", "ALI", ALIJ, 60, 420),
         ("Und das ist Cem", "fig", "cem", None, 1.0, (460, 1300)), ("Und das ist Cem", "n", "CEM", CEMR, 60, 540)]),
    dict(at="Ali legt sich", bg=cabin_bg, rows=[(None, "n", "ALI: FLACH AUF DEN BODEN", ALIJ, 30, 300), ("schützt", "n", "KOPF SCHÜTZEN", ALIJ, 30, 380),
         ("Cem hat", "n", "CEM: SPRINGT IM LETZTEN MOMENT", CEMR, 26, 470), ("Film", "stamp", "AUS EINEM FILM", ORG, 46, 600)]),
    dict(at="Aber erst", title=("GUTE NACHRICHT", GRN, 76), rows=[("700.000", "big", "700.000", WHT, 130, 560),
         ("Aufzüge.", "n", "AUFZÜGE IN DEUTSCHLAND", WHT, 30, 700), ("Abstürze", "n", "ABSTÜRZE: EXTREM SELTEN", GRN, 32, 800)]),
    dict(at="Denn Aufzüge", title=("SICHERHEIT", WHT, 80), rows=[("mehreren", "n", "MEHRERE STAHLSEILE", WHT, 34, 470),
         ("Fangvorrichtung", "n", "+ FANGVORRICHTUNG", GRN, 36, 570), ("Schienen", "n", "KRALLT SICH IN DIE SCHIENEN", WHT, 26, 660),
         ("1857", "big", "1857", YEL, 130, 830), ("New", "n", "DIE ERSTE · NEW YORK", WHT, 30, 970)]),
    dict(at="Heute schalten", bg=cut_bg, rows=[("ab.", "stamp", "SICHERUNG: AUS", RED, 54, 420)]),
]
CARDS = [
    dict(at="Warum bringt", after_round=2, title=("WARUM NICHT?", WHT, 80), rows=[("Cem springt", "n", "CEM SPRINGT HOCH:", WHT, 32, 470),
         ("10", "big", "−10 KM/H", GRN, 100, 600), ("Der Aufzug", "n", "AUFZUG FÄLLT MIT:", WHT, 32, 740),
         ("48.", "big", "48 KM/H", RED, 100, 870), ("38.", "big", "= 38 KM/H", RED, 120, 1040)]),
    dict(at="Und trotzdem", after_round=4, title=("WELTREKORD", YEL, 84), rows=[("1945", "big", "1945", WHT, 110, 520),
         ("Betty", "n", "BETTY LOU OLIVER", ORG, 36, 660), ("Empire", "n", "EMPIRE STATE BUILDING", WHT, 30, 750),
         ("75", "big", "75 STOCKWERKE", RED, 80, 880), ("überlebte", "stamp", "ÜBERLEBT", GRN, 56, 1030),
         ("Seil", "n", "SEIL DARUNTER BREMSTE", WHT, 26, 1150)]),
]
FACTS = [
    [("3 Meter", "3 M TIEF", WHT), ("Aufprall", "AUFPRALL: 28 KM/H", YEL), ("Cem springt", "CEM SPRINGT", ORG),
     ("Verstauchter", "→ KNÖCHEL VERSTAUCHT", ORG), ("Ali liegt", "ALI LIEGT FLACH", GRN), ("blaue", "→ BLAUE FLECKEN", GRN)],
    [("9 Meter", "9 M TIEF", WHT), ("Aufprall", "AUFPRALL: 48 KM/H", YEL), ("Bringt", "SPRINGEN BRINGT NIX", ORG),
     ("Beide Beine", "CEM: BEIDE BEINE", RED), ("Prellungen", "ALI: RÜCKEN GEPRELLT", ORG)],
    [("30 Meter", "30 M TIEF", WHT), ("Aufprall", "AUFPRALL: 87 KM/H", YEL), ("Beine,", "CEM: BEINE, BECKEN", RED),
     ("Wirbelsäule", "+ WIRBELSÄULE", RED), ("verteilt", "ALI: VERTEILT AUFPRALL", ORG), ("Rippen", "ABER: RIPPEN + RÜCKEN", RED)],
    [("90 Meter", "90 M TIEF", WHT), ("Aufprall", "AUFPRALL: 151 KM/H", YEL), ("Kabine", "KABINE ZERDRÜCKT", ORG),
     ("lebensgefährlich", "BEIDE: LEBENSGEFÄHRLICH", RED)],
    [("300 Meter", "300 M TIEF", WHT), ("Luftwiderstand", "OHNE LUFTWIDERSTAND", WHT), ("Aufprall", "AUFPRALL: 276 KM/H", YEL),
     ("Metallpaket", "KABINE: METALLPAKET", ORG), ("Game", "GAME OVER", RED)],
]
MARKS = [
    [("cem", "foot", "Verstauchter"), ("ali", "back", "blaue")],
    [("cem", "legs", "Beide Beine"), ("cem", "knee", "Beide Beine"), ("ali", "back", "Prellungen")],
    [("cem", "legs", "Beine,"), ("cem", "hip", "Becken"), ("cem", "back", "Wirbelsäule"), ("ali", "chest", "Rippen"), ("ali", "back", "Rippen")],
    [(w_, p, "lebensgefährlich") for w_ in ("ali", "cem") for p in ("head", "chest", "legs")],
    [(w_, p, "Game") for w_ in ("ali", "cem") for p in ("head", "neck", "chest", "hip", "legs")],
]
STATUS = [
    {"ali": ("FLECKEN", GRN, "blaue"), "cem": ("KNÖCHEL", ORG, "Verstauchter")},
    {"ali": ("PRELLUNG", ORG, "Prellungen"), "cem": ("BEINE", RED, "Beide Beine")},
    {"ali": ("RIPPEN", RED, "Rippen"), "cem": ("SCHWER", RED, "Beine,")},
    {"ali": ("KRITISCH", RED, "lebensgefährlich"), "cem": ("KRITISCH", RED, "lebensgefährlich")},
    {"ali": ("GAME OVER", RED, "Game"), "cem": ("GAME OVER", RED, "Game")},
]
EVENTS = [
    [(0, "AUFPRALL", WHT), (60, "CEM LANDET", ORG), (200, "ALI: OK", GRN)],
    [(0, "AUFPRALL", WHT), (50, "CEM LANDET AUF BEINEN", RED), (250, "ALI: RÜCKEN", ORG)],
    [(0, "AUFPRALL", WHT), (40, "BEINE BRECHEN", RED), (200, "WIRBELSÄULE", RED)],
    [(0, "AUFPRALL", WHT), (30, "KABINE KNICKT", RED), (200, "DECKE KOMMT RUNTER", RED)],
    [(0, "AUFPRALL", WHT), (20, "METALLPAKET", RED), (200, "GAME OVER", RED)],
]
OUTRO_LINES = [("Okay,", "cem", "Das mit dem Springen war Quatsch."), ("Ab jetzt", "ali", "Ab jetzt nehm ich die Treppe.")]

build(globals())
