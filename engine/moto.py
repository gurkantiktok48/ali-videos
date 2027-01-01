"""Ali & Cem bauen ein Motorrad (Format: Ali & Cem bauen ...).
Oben Baufortschritt, links Teileliste, rechts Info-Panel, unten Werkstatt mit Seitenansicht:
jedes Teil fliegt aus der Explosionszeichnung an seinen Platz. Danach Probefahrt im Simulator."""
import math, random
from kit4 import *
from PIL import Image
from safecap import caption_safe
from c5 import Words, standing, ALIJ, CEMJ, LBLC, SKINC, HAIR, PANTS, BOOT

WORDS = "moto_w.tsv"
R = []          # keine Runden -> vprep kopiert die Stimme 1:1
GAP = 0.0
PRE = 0.0
_W = Words(WORDS)
f = _W.find

PANEL = (26, 28, 38); STEEL = (170, 176, 190); STEELD = (110, 116, 130); FRAMEC = (215, 45, 55)
TIRE = (30, 30, 34); RIM = (200, 205, 215); TANKC = (40, 120, 220); SEAT = (40, 38, 44)
FLOOR = (70, 72, 80); WALL = (54, 60, 74); WOODC = (170, 120, 70); HAY = (236, 196, 90)
CYAN = (120, 200, 255)

# ---------------- timeline ----------------
HOOK_KLAR = f("Klar")
HOOK_VOR = f("Neujahrsvorsatz")
HOOK_CEM = f("Cem sagt")
HOOK_END = f("Das ist Ali")
T_CEM = f("Und das ist Cem")
T_HEUTE = f("Heute bauen")
T_LINKS = f("Links seht")
NUMS = ["eins", "zwei", "drei", "vier", "fünf", "sechs"]
P, a = [], T_LINKS
for nm in NUMS:
    a = f("Teil " + nm, a + .05); P.append(a)
P1_FUN = f("Fun Fact", P[0]); P1_REIT = f("Reitwagen", P1_FUN); P1_1885 = f("achtzehnhundert", P1_FUN)
P1_HOLZ = f("Holz", P1_FUN); P1_STAHL = f("Stahl", P1_FUN)
P2_VIER = f("Viertakter", P[1])
TK = [f("Erstens", P[1]), f("Zweitens", P[1]), f("Drittens", P[1]), f("Viertens", P[1])]
P2_KURB = f("Kurbelwelle", P[1]); P2_SECHS = f("sechstausend", P[1]); P2_FUENFZIG = f("fünfzigmal", P[1])
P2_REIT = f("Reitwagen damals", P[1])
P3_SCHM = f("Schmieren", P[2]); P3_DURCH = f("Durchhang", P[2]); P3_VIERZIG = f("vierzigtausend", P[2])
P3_ALI = f("Ali spannt", P[2]); P3_CEM = f("Cem sagt", P3_ALI)
P4_PHYS = f("Physik", P[3]); P4_NACH = f("nennt man", P[3]); P4_MEHR = f("Mehr Nachlauf", P[3]); P4_WEN = f("Weniger Nachlauf", P[3])
P5_WARUM = f("Warum", P[4]); P5_VOLL = f("Vollbremsung", P[4]); P5_GABEL = f("Gabel taucht", P[4])
P5_AUF = f("Auflagefläche", P[4]); P5_CEM = f("Cem montiert", P[4]); P5_ALI = f("Ali dreht", P[4])
P6_LENK = f("Lenker", P[5]); P6_FERTIG = f("Fertig", P[5]); P6_BAU = f("Bau", P6_FERTIG)
PROBE = f("Probefahrt"); PR_CEM = f("Cem fragt", PROBE); PR_A1 = f("sechzehn", PROBE); PR_A2 = f("Mit achtzehn", PROBE)
START = f("Ali startet"); DREI = f("Drei", START); ZWEI = f("Zwei", DREI); EINS = f("Eins", ZWEI)
LOS = f("Er fährt los"); SCHR = f("Cem hält", LOS); WO = f("wo gehört", LOS); RAD = f("Vorderrad rollt", LOS)
HEU = f("Heuhaufen", LOS)
ZG = f("Zum Glück"); Z_CEM = f("Cem sagt", ZG); Z_ALI = f("Ali sagt", ZG); Z_AUTO = f("Auto", Z_ALI)
JETZT = f("Und jetzt ihr", ZG); J_SCHREIBT = f("Schreibt", JETZT)
END_START = f("Und deswegen fragt")
AUDIO_LEN = _W.w[-1][3] + 1.2
VID_LEN = AUDIO_LEN
CAPS = _W.caps(END_START)

PARTS = [("RAHMEN", "STAHLROHR"), ("MOTOR", "VIERTAKTER"), ("GETRIEBE + KETTE", "KRAFT → HINTERRAD"),
         ("GABEL", "FEDERUNG VORNE"), ("RÄDER + BREMSEN", "GROSSE BREMSE VORNE"), ("TANK, SITZ, LICHT", "FINISH")]
DONE = [P[1] - .3, P[2] - .3, P[3] - .3, P[4] - .3, P[5] - .3, P6_FERTIG]   # Teil abgehakt
FLY = 1.1   # Sekunden, bis ein Teil an seinem Platz ist

BG = Image.new("RGB", (W * K, H * K), WALL)

def pop(t, t0, d=.35): return back(pr(t, t0, t0 + d))

def chip(c, x, y, txt, col, t, t0, size=24):
    if t < t0: return
    neon(c, x, y, txt, col, size if len(txt) < 18 else size * 18 / len(txt), pop(t, t0))

def bubble_txt(c, x, y, txt, size=30, tail=(0, 70)):
    w = len(txt) * size * .64 + 70
    bubble(c, x, y, w, size * 2.2, txt, size, tail=tail)

def build_pct(t):
    n = sum(1 for d in DONE if t >= d)
    if n < 6 and t >= P[n]:
        n += .8 * ease(pr(t, P[n], DONE[n]))
    return n / 6

# ---------------- motorcycle (side view) ----------------
# geometry in local units, bike centred at (0,0); rear axle (-230,60), front axle (240,60)
RA = (-235, 70); FA = (250, 70); HEAD = (165, -120); SEATP = (-60, -95)

def wheel(c, x, y, r, t=0., spin=0., disc=0, rev=False):
    c.circ(x, y, r, TIRE, INK, 4)
    c.circ(x, y, r * .78, RIM, INK, 2)
    c.circ(x, y, r * .7, (60, 62, 70))
    for k in range(5):
        a = spin + k * 1.2566
        c.line([(x, y), (x + math.cos(a) * r * .7, y + math.sin(a) * r * .7)], RIM, 8)
    if disc:
        c.circ(x, y, disc, (190, 195, 205), INK, 3)
        for k in range(8):
            a = k * .785 + spin
            c.circ(x + math.cos(a) * disc * .7, y + math.sin(a) * disc * .7, 4, (120, 125, 135))
        c.rect(x + disc * .35, y - disc - 8, x + disc * .95, y - disc * .35, (220, 60, 50), r=6, out=INK, w=2)
    c.circ(x, y, 12, STEELD, INK, 2)
    # Laufrichtungspfeil auf dem Reifen
    d = -1 if rev else 1
    c.poly([(x - 18 * d, y - r + 8), (x + 18 * d, y - r + 14), (x - 18 * d, y - r + 22)], (250, 210, 60))

def draw_frame(c, ox, oy):
    pts = [(HEAD[0], HEAD[1]), (HEAD[0] - 10, HEAD[1] + 70), (-10, 10), (-100, 30), (RA[0] + 40, RA[1] - 20)]
    L = lambda p: (ox + p[0], oy + p[1])
    c.line([L(HEAD), L((-40, -70)), L((-190, -70))], FRAMEC, 16)
    c.line([L((HEAD[0] - 10, HEAD[1] + 70)), L((-10, 20)), L((-110, 20)), L((RA[0] + 30, RA[1] - 10))], FRAMEC, 14)
    c.line([L((-40, -70)), L((-110, 20))], FRAMEC, 12)
    c.line([L((-190, -70)), L((RA[0] + 30, RA[1] - 10))], FRAMEC, 10)
    c.line([L((HEAD[0] - 8, HEAD[1] - 20)), L((HEAD[0] + 8, HEAD[1] + 40))], FRAMEC, 26)

def draw_engine(c, ox, oy, t=0., run=False):
    x, y = ox - 60, oy - 20
    j = 2 * math.sin(t * 60) if run else 0
    c.rect(x - 70, y - 10 + j, x + 90, y + 80 + j, (120, 124, 136), r=16, out=INK, w=4)
    # Zylinder schräg mit Kühlrippen
    c.poly([(x - 20, y + j), (x + 60, y + j), (x + 95, y - 95 + j), (x + 15, y - 95 + j)], (150, 154, 166), INK, 4)
    for k in range(5):
        yy = y - 15 - k * 17 + j; xx = x - 18 + (k + .5) * 7
        c.line([(xx - 10, yy), (xx + 95, yy)], (90, 94, 104), 4)
    c.circ(x + 10, y + 40 + j, 26, (90, 94, 104), INK, 3)

def draw_drive(c, ox, oy, tight=False, t=0.):
    fs = (ox - 40, oy + 40); rs = (ox + RA[0], oy + RA[1])
    c.circ(*fs, 18, STEELD, INK, 2)
    c.circ(*rs, 44, STEEL, INK, 3)
    sag = 0 if tight else 14
    col = (60, 62, 70)
    c.line([(fs[0], fs[1] - 18), ((fs[0] + rs[0]) / 2, (fs[1] + rs[1]) / 2 - 30), (rs[0], rs[1] - 44)], col, 7)
    c.line([(fs[0], fs[1] + 18), ((fs[0] + rs[0]) / 2, (fs[1] + rs[1]) / 2 + 30 + sag), (rs[0], rs[1] + 44)], col, 7)
    # Schwinge
    c.line([(ox - 100, oy + 30), rs], STEELD, 14)

def draw_fork(c, ox, oy, dive=0.):
    top = (ox + HEAD[0] - 5, oy + HEAD[1] - 20); bot = (ox + FA[0], oy + FA[1])
    dx, dy = bot[0] - top[0], bot[1] - top[1]
    c.line([top, (top[0] + dx * (.55 - .25 * dive), top[1] + dy * (.55 - .25 * dive))], (200, 200, 210), 18)
    c.line([(top[0] + dx * (.5 - .25 * dive), top[1] + dy * (.5 - .25 * dive)), bot], (70, 74, 84), 22)

def draw_wheels(c, ox, oy, spin=0., rev=False, front=True):
    wheel(c, ox + RA[0], oy + RA[1], 105, spin=spin, disc=38, rev=rev)
    if front: wheel(c, ox + FA[0], oy + FA[1], 105, spin=spin, disc=62)

def draw_top(c, ox, oy, lamp=True):
    # Tank
    c.poly([(ox - 30, oy - 75), (ox + 130, oy - 95), (ox + 150, oy - 60), (ox + 110, oy - 20), (ox - 20, oy - 30)], TANKC, INK, 4)
    c.line([(ox + 10, oy - 60), (ox + 110, oy - 72)], (140, 200, 255), 5)
    # Sitzbank
    c.poly([(ox - 210, oy - 85), (ox - 30, oy - 80), (ox - 40, oy - 55), (ox - 200, oy - 62)], SEAT, INK, 3)
    # Lenker + Spiegel
    hx, hy = ox + HEAD[0], oy + HEAD[1]
    c.line([(hx - 5, hy - 20), (hx - 35, hy - 70), (hx - 70, hy - 72)], (40, 40, 46), 10)
    c.line([(hx - 30, hy - 66), (hx - 10, hy - 115)], (40, 40, 46), 4)
    c.ell(hx - 30, hy - 135, hx + 10, hy - 110, (190, 220, 240), INK, 3)
    # Scheinwerfer
    if lamp:
        c.circ(hx + 30, hy + 5, 26, (255, 240, 170), INK, 4)
    # Auspuff
    c.line([(ox - 20, oy + 70), (ox - 190, oy + 20), (ox - 250, oy - 10)], (120, 120, 130), 16)

def fly(t, t0, dx, dy):
    """offset for a part flying in from (dx,dy); returns (ox_off, oy_off, visible)"""
    if t < t0 - .05: return dx, dy, False
    q = ease(pr(t, t0, t0 + FLY))
    return dx * (1 - q), dy * (1 - q), True

def bike(c, x, y, t, spin=0., rev=None, tight=None, dive=0., front=True, run=False, force_all=False):
    """Draw the bike at (x,y) with all parts placed up to time t (force_all: finished bike)."""
    if force_all:
        draw_drive(c, x, y); draw_wheels(c, x, y, spin, front=front); draw_frame(c, x, y)
        draw_engine(c, x, y, t, run)
        if front: draw_fork(c, x, y, dive)
        draw_top(c, x, y); return
    st = {}
    st["frame"] = fly(t, P[0] + .5, -400, -500)
    st["engine"] = fly(t, P[1] + .5, 450, -350)
    st["drive"] = fly(t, P[2] + .5, -450, 250)
    st["fork"] = fly(t, P[3] + .5, 450, -450)
    st["wheels"] = fly(t, P[4] + .5, 0, 450)
    st["top"] = fly(t, P6_LENK - .8, 0, -500)
    if rev is None: rev = P5_CEM <= t < P5_ALI + .4
    if tight is None: tight = P3_ALI <= t < P[3]
    dx, dy, v = st["drive"]
    if v: draw_drive(c, x + dx, y + dy, tight)
    dx, dy, v = st["wheels"]
    if v: draw_wheels(c, x + dx, y + dy, spin, rev)
    dx, dy, v = st["frame"]
    if v: draw_frame(c, x + dx, y + dy)
    dx, dy, v = st["engine"]
    if v: draw_engine(c, x + dx, y + dy, t)
    dx, dy, v = st["fork"]
    if v: draw_fork(c, x + dx, y + dy, dive)
    dx, dy, v = st["top"]
    if v: draw_top(c, x + dx, y + dy)

def stand(c, x, y):
    c.rect(x - 40, y + 160, x + 40, y + 180, (90, 92, 100), r=6)
    c.line([(x, y + 60), (x, y + 165)], (90, 92, 100), 14)

# ---------------- columns / panels ----------------
def progress(c, t):
    p = build_pct(t)
    c.rect(110, 172, 860, 262, PANEL, r=22, out=YEL, w=4)
    c.text(200, 217, f"BAU:", 32, fill=YEL, sw=0)
    c.rect(270, 198, 700, 236, (50, 52, 64), r=16)
    if p > 0.01: c.rect(270, 198, 270 + 430 * p, 236, GRN if p >= .999 else YEL, r=16)
    c.d.text((780 * K, 217 * K), f"{int(round(p * 100))} %", font=MFont(40 * K), fill=GRN if p >= .999 else WHT, anchor="mm")

def partlist(c, t):
    x0, x1, y0 = 110, 372, 282
    c.rect(x0, y0, x1, y0 + 520, PANEL, r=22, out=(255, 150, 50), w=4)
    c.text((x0 + x1) / 2, y0 + 30, "TEILE", 30, fill=ORG, sw=0)
    cur = sum(1 for p in P if t >= p) - 1
    for i, (nm, sub) in enumerate(PARTS):
        y = y0 + 90 + i * 74
        done = t >= DONE[i]; act = i == cur and not done
        if act: c.rect(x0 + 8, y - 30, x1 - 8, y + 34, (60, 50, 20), r=12, out=YEL, w=3)
        col = GRN if done else (YEL if act else WHT)
        c.rect(x0 + 18, y - 14, x0 + 46, y + 14, None, r=6, out=col, w=3)
        if done:
            q = pr(t, DONE[i], DONE[i] + .25)
            c.line([(x0 + 22, y), (x0 + 30, y + 9), (x0 + 30 + 18 * q, y + 9 - 22 * q)], GRN, 5)
        sz = 19 if len(nm) < 12 else 15
        c.text(x0 + 58, y - 6, nm, sz, fill=(150, 165, 150) if done else col, sw=0, anchor="lm")
        c.text(x0 + 58, y + 18, sub, 12, fill=(160, 165, 170), sw=0, anchor="lm")

INFO = (390, 282, 860, 802)
def info_box(c, title, col):
    x0, y0, x1, y1 = INFO
    c.rect(x0, y0, x1, y1, PANEL, r=22, out=col, w=4)
    c.text((x0 + x1) / 2, y0 + 32, title, 28 if len(title) < 16 else 22, fill=col, sw=0)

IX = 625   # Mitte Info-Panel

def info_intro(c, t):
    info_box(c, "WERKSTATT", CYAN)
    c.text(IX, 420, "ALI & CEM", 44, fill=WHT, sw=6)
    c.text(IX, 480, "BAUEN EIN", 36, fill=WHT, sw=6)
    c.text(IX, 550, "MOTORRAD", 56, fill=YEL, sw=8)
    chip(c, IX, 680, "AUS EINZELTEILEN", ORG, t, T_HEUTE + .8, 26)

def reitwagen(c, x, y, s=1.0):
    c.line([(x - 90 * s, y), (x + 90 * s, y)], WOODC, 14 * s)
    c.line([(x - 60 * s, y), (x - 30 * s, y - 50 * s), (x + 40 * s, y - 50 * s), (x + 70 * s, y)], WOODC, 10 * s)
    for k in (-1, 1):
        c.circ(x + k * 85 * s, y + 20 * s, 42 * s, None, WOODC, 8 * s)
        for j in range(6):
            a = j * 1.047
            c.line([(x + k * 85 * s, y + 20 * s), (x + k * 85 * s + math.cos(a) * 40 * s, y + 20 * s + math.sin(a) * 40 * s)], WOODC, 3 * s)
    c.rect(x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s, (120, 124, 136), r=6, out=INK, w=2)
    c.ell(x - 40 * s, y - 70 * s, x + 30 * s, y - 50 * s, (120, 70, 40), INK, 2)

def info_p1(c, t):
    info_box(c, "TEIL 1: RAHMEN", FRAMEC)
    if t < P1_FUN:
        c.text(IX, 430, "DAS SKELETT", 38, fill=WHT, sw=6)
        chip(c, IX, 560, "ALLES WIRD HIER", WHT, t, P[0] + 1.5, 24)
        chip(c, IX, 620, "FESTGESCHRAUBT", WHT, t, P[0] + 1.5, 24)
        return
    c.text(IX, 380, "FUN FACT", 34, fill=YEL, sw=6)
    if t > P1_REIT: reitwagen(c, IX, 500, 1.15 * pop(t, P1_REIT))
    chip(c, IX, 610, "REITWAGEN 1885", ORG, t, P1_REIT, 24)
    chip(c, IX, 670, "DAIMLER & MAYBACH", WHT, t, P1_REIT + .8, 22)
    chip(c, IX, 730, "RAHMEN AUS HOLZ", (230, 170, 100), t, P1_HOLZ, 24)
    if t > P1_STAHL: stamp(c, t, P1_STAHL, "UNSERER: STAHL", IX, 760, 34, (80, 90, 110))

def cylinder(c, x, y, t):
    """4-Takt Animation in Panel."""
    k = sum(1 for tt in TK if t >= tt) - 1
    # piston position per stroke: 0 intake down, 1 compression up, 2 power down, 3 exhaust up
    ph = pr(t, TK[k], TK[k + 1] if k < 3 else P2_KURB) if k >= 0 else 0
    if k < 0: pos = 0
    elif k in (0, 2): pos = ph
    else: pos = 1 - ph
    c.rect(x - 75, y - 150, x + 75, y + 120, (60, 64, 76), r=8, out=INK, w=4)
    c.rect(x - 60, y - 140, x + 60, y + 110, (25, 26, 32))
    # gas
    if k == 0: c.rect(x - 58, y - 138, x + 58, y - 70 + pos * 110, (120, 190, 255))
    if k == 1: c.rect(x - 58, y - 138, x + 58, y - 70 + pos * 110, (160, 200, 255))
    if k == 2:
        c.rect(x - 58, y - 138, x + 58, y - 70 + pos * 110, (255, 140, 40) if ph < .4 else (200, 90, 40))
        if ph < .3:
            for j in range(10):
                a = j * .628
                c.line([(x, y - 125), (x + math.cos(a) * 60, y - 125 + math.sin(a) * 40)], YEL, 5)
    if k == 3: c.rect(x - 58, y - 138, x + 58, y - 70 + pos * 110, (120, 120, 120))
    py = y - 70 + pos * 110
    c.rect(x - 58, py, x + 58, py + 50, (190, 194, 204), r=6, out=INK, w=3)
    c.line([(x, py + 40), (x + 30 * math.sin(pos * 3.14), y + 150)], STEELD, 12)
    c.circ(x, y + 160, 30, None, STEELD, 6)
    # valves / plug
    c.rect(x - 8, y - 180, x + 8, y - 145, (230, 230, 240), out=INK, w=2)
    c.line([(x - 40, y - 175), (x - 40, y - 140 + (14 if k == 0 else 0))], (200, 200, 210), 6)
    c.line([(x + 40, y - 175), (x + 40, y - 140 + (14 if k == 3 else 0))], (200, 200, 210), 6)
    if k == 0:
        for j in range(3): c.circ(x - 40 + j * 6, y - 190 + ((t * 200 + j * 20) % 40), 5, (120, 190, 255))
    if k == 3:
        for j in range(3): c.circ(x + 45 + j * 8, y - 190 - ((t * 200 + j * 20) % 40), 7, (150, 150, 150))

STROKES = ["1 ANSAUGEN", "2 VERDICHTEN", "3 ARBEITEN", "4 AUSSTOSSEN"]
def info_p2(c, t):
    info_box(c, "TEIL 2: MOTOR", ORG)
    if t < P2_KURB + .3:
        cylinder(c, 520, 560, t)
        k = sum(1 for tt in TK if t >= tt) - 1
        for i, s in enumerate(STROKES):
            y = 420 + i * 86
            on = i == k; dn = i < k
            c.rect(612, y - 30, 848, y + 30, (60, 50, 20) if on else (40, 42, 54), r=12, out=YEL if on else ((90, 160, 110) if dn else (70, 72, 86)), w=3)
            c.text(730, y, s, 20, fill=YEL if on else (GRN if dn else (150, 150, 160)), sw=0)
        if t < TK[0]:
            chip(c, IX, 380, "VIERTAKTER", YEL, t, P2_VIER, 26)
        return
    c.text(IX, 370, "DAS HERZ", 34, fill=WHT, sw=6)
    chip(c, IX, 450, "2 UMDREHUNGEN =", WHT, t, P2_KURB, 24)
    chip(c, IX, 505, "1 ARBEITSTAKT", WHT, t, P2_KURB, 24)
    chip(c, IX, 590, "6000 U/MIN", YEL, t, P2_SECHS, 28)
    chip(c, IX, 650, "≈ 50 ZÜNDUNGEN / S", ORG, t, P2_FUENFZIG, 22)
    chip(c, IX, 735, "1885: 0,5 PS · ≈ 11 KM/H", (230, 170, 100), t, P2_REIT, 20)

def info_p3(c, t):
    info_box(c, "TEIL 3: KETTE", CYAN)
    c.text(IX, 380, "KRAFT → HINTERRAD", 24, fill=WHT, sw=0)
    chip(c, IX, 470, "SCHMIEREN: 300–500 KM", YEL, t, P3_SCHM, 22)
    chip(c, IX, 550, "DURCHHANG 3–5 CM", WHT, t, P3_DURCH, 24)
    chip(c, IX, 630, "HÄLT BIS 40.000 KM", GRN, t, P3_VIERZIG, 24)
    if t > P3_ALI:
        c.rect(430, 680, 820, 770, RED, r=16, out=WHT, w=4)
        c.text(IX, 725, "BRETTHART = FALSCH", 24 * pop(t, P3_ALI), fill=WHT, sw=0)

def info_p4(c, t):
    info_box(c, "TEIL 4: GABEL", (200, 200, 210))
    if t < P4_PHYS:
        c.text(IX, 430, "FEDERT VORNE", 32, fill=WHT, sw=6)
        c.text(IX, 490, "HÄLT DAS VORDERRAD", 24, fill=WHT, sw=0)
        return
    c.text(IX, 370, "DIE PHYSIK", 34, fill=CYAN, sw=6)
    # Nachlauf diagram
    gx, gy, r = 620, 640, 100
    c.line([(420, gy + r), (840, gy + r)], (140, 140, 150), 4)
    c.circ(gx, gy, r, None, WHT, 6)
    c.circ(gx, gy, 8, WHT)
    ang = math.radians(25)
    tx, ty = gx - math.sin(ang) * 240, gy - math.cos(ang) * 240
    c.line([(tx, ty), (gx, gy)], (200, 200, 210), 14)
    q = ease(pr(t, P4_PHYS + 1.5, P4_PHYS + 3))
    ex, ey = gx + math.tan(ang) * r, gy + r
    if q > 0:
        c.line([(gx, gy), (gx + (ex - gx) * q, gy + (ey - gy) * q)], YEL, 4)
    c.circ(gx, gy + r, 9, GRN)   # Aufstandspunkt
    if t > P4_NACH:
        p = pop(t, P4_NACH)
        c.line([(gx, gy + r + 20), (ex, gy + r + 20)], ORG, 6)
        c.text((gx + ex) / 2 + 95, gy + r + 20, "NACHLAUF", 22 * p, fill=ORG, sw=6)
    chip(c, IX, 460, "MEHR = STABILER", GRN, t, P4_MEHR, 24)
    chip(c, IX, 520, "WENIGER = WENDIGER", ORG, t, P4_WEN, 22)

def info_p5(c, t):
    info_box(c, "TEIL 5: BREMSEN", RED)
    if t < P5_VOLL:
        c.text(IX, 440, "VORNE: DIE", 30, fill=WHT, sw=6)
        c.text(IX, 500, "GROSSE BREMSE", 36, fill=YEL, sw=6)
        if t > P5_WARUM: c.text(IX, 600, "WARUM?", 50 * pop(t, P5_WARUM), fill=ORG, sw=8)
        return
    c.text(IX, 370, "VOLLBREMSUNG", 30, fill=RED, sw=6)
    q = ease(pr(t, P5_VOLL + .3, P5_VOLL + 2.0))
    # Gewichtsbalken
    front = .5 + .45 * q
    c.text(500, 440, "HINTEN", 18, fill=WHT, sw=0); c.text(750, 440, "VORNE", 18, fill=WHT, sw=0)
    c.rect(440, 470, 560, 620, (40, 42, 54), r=10)
    c.rect(690, 470, 810, 620, (40, 42, 54), r=10)
    c.rect(440, 620 - 150 * (1 - front), 560, 620, CYAN, r=10)
    c.rect(690, 620 - 150 * front, 810, 620, ORG, r=10)
    c.text(625, 545, "→", 50, fill=YEL, sw=0)
    chip(c, IX, 680, "GABEL TAUCHT BIS 2/3 EIN", WHT, t, P5_GABEL, 20)
    chip(c, IX, 745, "AUFLAGEFLÄCHE BIS 3×", YEL, t, P5_AUF, 22)

def info_p6(c, t):
    info_box(c, "TEIL 6: FINISH", GRN)
    items = ["TANK", "SITZBANK", "LENKER", "SPIEGEL", "LICHT"]
    tt = [P[5] + .2, P[5] + .9, P6_LENK, P6_LENK + .5, P6_LENK + 1.0]
    for i, (it, t0) in enumerate(zip(items, tt)):
        if t < t0: continue
        y = 390 + i * 62
        c.text(520, y, "✓", 30, fill=GRN, sw=0)
        c.text(560, y, it, 28 * pop(t, t0), fill=WHT, sw=0, anchor="lm")
    if t > P6_FERTIG: stamp(c, t, P6_FERTIG, "FERTIG!", IX, 730, 60, GRN)

def info(c, t):
    if t < P[0]: return info_intro(c, t)
    k = sum(1 for p in P if t >= p) - 1
    return [info_p1, info_p2, info_p3, info_p4, info_p5, info_p6][k](c, t)

# ---------------- workshop scene (bottom) ----------------
def workshop(c, t):
    c.rect(0, 820, 1080, 1920, WALL)
    for k in range(9): c.rect(60 + k * 120, 850, 110 + k * 120, 900, (70, 78, 94), r=6)   # Werkzeugwand
    c.rect(0, 1270, 1080, 1920, FLOOR)
    c.line([(0, 1270), (1080, 1270)], (40, 42, 50), 6)
    for k in range(12): c.line([(k * 110 - 40, 1920), (k * 110 + 60, 1270)], (62, 64, 72), 2)

def people_scene(c, t):
    # Ali links, Cem rechts (klein, am Rand)
    pass

def scene(c, t):
    workshop(c, t)
    bx, by = 480, 1090
    if t >= P[0]: stand(c, bx - 40, by)
    dive = 0.
    bike(c, bx, by, t, spin=0., dive=dive)
    # ghost outlines of open parts in the beginning
    if t < P[0]:
        c.text(480, 1060, "HIER ENTSTEHT", 40, fill=(160, 170, 190), sw=0)
        c.text(480, 1120, "DAS MOTORRAD", 40, fill=(160, 170, 190), sw=0)
    # gags
    if P3_ALI <= t < P[3]:
        c.text(300, 960, "ZIIING!", 44 * pop(t, P3_ALI), fill=YEL, sw=8)
        if t > P3_CEM: bubble_txt(c, 560, 900, "BRUDER, DIE REISST GLEICH!", 24)
    if P5_CEM <= t < P[5]:
        if t < P5_ALI: bubble_txt(c, 330, 900, "PASST DOCH!", 30)
        else:
            c.text(245, 940, "↻", 70 * pop(t, P5_ALI), fill=GRN, sw=8)
            neon(c, 600, 900, "LAUFRICHTUNG BEACHTEN", GRN, 20, pop(t, P5_ALI))
    if P[4] <= t < P5_CEM and t > P5_VOLL:
        neon(c, 480, 880, "VORNE BREMST AM MEISTEN", ORG, 22, pop(t, P5_VOLL))
    if P[1] <= t < P[2] and t >= TK[2] and t < TK[3]:
        c.text(420, 900, "BUMM!", 50 * pop(t, TK[2] + .3), fill=ORG, sw=8)
    if t >= P6_FERTIG:
        for k in range(10):
            a = k * .628 + t
            c.circ(480 + math.cos(a) * 380, 1000 + math.sin(a) * 120, 8, YEL if k % 2 else GRN)

# ---------------- garage front (hook, intro, outro) ----------------
def garage(c, t):
    c.rect(0, 0, 1080, 1920, WALL)
    c.rect(150, 480, 930, 1400, (40, 44, 56), out=(90, 96, 110), w=10)
    for k in range(9): c.line([(150, 520 + k * 100), (930, 520 + k * 100)], (60, 66, 80), 6)
    c.rect(0, 1400, 1080, 1920, FLOOR)
    c.line([(0, 1400), (1080, 1400)], (40, 42, 50), 6)

def parts_pile(c, x, y, s=1.0):
    wheel(c, x - 120 * s, y - 60 * s, 70 * s, disc=30 * s)
    c.rect(x - 40 * s, y - 110 * s, x + 80 * s, y - 10 * s, (120, 124, 136), r=10, out=INK, w=3)
    c.poly([(x + 60 * s, y - 120 * s), (x + 190 * s, y - 135 * s), (x + 200 * s, y - 80 * s), (x + 70 * s, y - 70 * s)], TANKC, INK, 3)
    c.line([(x - 200 * s, y - 20 * s), (x - 60 * s, y - 150 * s)], FRAMEC, 12 * s)
    for k in range(6): c.circ(x - 160 * s + k * 50 * s, y - 8 * s, 8 * s, STEEL, INK, 2)

def hook(c, t, end=False):
    garage(c, t)
    standing(c, 300, 1400, 1.0, "ali")
    standing(c, 680, 1400, 1.0, "cem")
    parts_pile(c, 500, 1400, .9)
    p = 1.0 if end else pop(t, 0.05, .4)
    c.text(480, 250, "MOTORRAD", 96 * p, fill=WHT, sw=8)
    c.text(480, 360, "SELBST BAUEN?", 84 * p, fill=YEL, sw=8)
    if end:
        neon(c, 480, 470, "WAS BAUEN WIR ALS NÄCHSTES?", YEL, 28, 1.0)
        return
    if t > HOOK_KLAR and t < HOOK_CEM:
        bubble_txt(c, 330, 660, "KLAR!", 50)
        if t > HOOK_VOR: neon(c, 480, 470, "NEUJAHRSVORSATZ 2027", GRN, 32, pop(t, HOOK_VOR))
    if t > HOOK_CEM: bubble_txt(c, 540, 660, "DU KANNST NICHT MAL EIN REGAL AUFBAUEN!", 20, tail=(120, 70))

def intro(c, t):
    garage(c, t)
    standing(c, 300, 1400, 1.0, "ali")
    neon(c, 300, 560, "ALI", ALIJ, 60, pop(t, HOOK_END))
    if t > T_CEM:
        standing(c, 680, 1400, 1.0, "cem")
        neon(c, 680, 560, "CEM", LBLC["cem"], 60, pop(t, T_CEM))
    parts_pile(c, 500, 1400, .9)
    if t > T_HEUTE:
        p = pop(t, T_HEUTE)
        c.rect(150, 200, 810, 420, PANEL, r=26, out=YEL, w=5)
        c.text(480, 260, "HEUTE BAUEN WIR:", 34 * p, fill=WHT, sw=0)
        c.text(480, 340, "EIN MOTORRAD", 60 * p, fill=YEL, sw=6)

# ---------------- Probefahrt im Simulator ----------------
def rider(c, x, y, s=1.0, ang=0.0):
    """sitzender Ali mit Helm, (x,y) = Sitz"""
    L = lambda v: v * s
    rot = lambda px, py: (x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang))
    c.line([rot(0, -10), rot(70, 30), rot(80, 110)], PANTS, L(30))
    c.rect(*rot(70, 100), *rot(115, 122), BOOT, r=6)
    c.line([rot(0, -10), rot(40, -120)], ALIJ, L(50))
    c.line([rot(40, -110), rot(120, -70), rot(170, -80)], ALIJ, L(22))
    hx, hy = rot(55, -165)
    c.circ(hx, hy, L(42), ALIJ, INK, 3)
    c.chord(hx - L(30), hy - L(28), hx + L(44), hy + L(20), 300, 60, (40, 50, 70))

def hay(c, x, y):
    c.rect(x - 110, y - 90, x + 110, y, HAY, r=16, out=(180, 140, 50), w=4)
    for k in range(7): c.line([(x - 100 + k * 32, y - 80), (x - 90 + k * 32, y - 10)], (200, 160, 60), 3)

def probe(c, t):
    # Simulator: Himmel + Strasse
    c.rect(0, 0, 1080, 1920, (110, 170, 230))
    c.rect(0, 920, 1080, 1920, (80, 160, 80))
    c.rect(0, 1100, 1080, 1340, (70, 72, 80))
    go = t >= LOS
    off = (t - LOS) * 600 if go else 0
    for k in range(8):
        x = (k * 180 - off) % 1260 - 90
        c.rect(x, 1212, x + 90, 1228, WHT)
    for k in range(5):
        x = (k * 300 - off * .3) % 1500 - 200
        c.rect(x - 12, 900, x + 12, 980, (110, 80, 50)); c.circ(x, 900, 90, (60, 140, 70))
    c.rect(110, 160, 860, 250, (20, 24, 40), r=20, out=CYAN, w=4)
    c.text(480, 205, "SIMULATOR · PROBEFAHRT", 30, fill=CYAN, sw=0)
    bx = 460; by = 1140
    if t < LOS:
        # Führerschein-Panel
        bike(c, bx, by, t, force_all=True)
        rider(c, bx - 100, by - 90, 1.0)
        if t > PR_CEM:
            standing(c, 800, 1100, .75, "cem")
            if t < PR_A1: bubble_txt(c, 560, 560, "HAST DU ÜBERHAUPT EINEN FÜHRERSCHEIN?", 20, tail=(160, 70))
        if t > PR_A1:
            p = pop(t, PR_A1)
            c.rect(130, 300, 830, 700, PANEL, r=26, out=YEL, w=5)
            c.text(480, 350, "FÜHRERSCHEIN", 38 * p, fill=YEL, sw=0)
            chip(c, 480, 440, "A1 · AB 16", WHT, t, PR_A1, 30)
            chip(c, 480, 510, "125 CCM · 11 KW", GRN, t, PR_A1 + .8, 28)
            chip(c, 480, 600, "A2 · AB 18 · 35 KW", ORG, t, PR_A2, 26)
        if t > DREI:
            n = "3" if t < ZWEI else ("2" if t < EINS else "1")
            t0 = DREI if t < ZWEI else (ZWEI if t < EINS else EINS)
            c.text(480, 760, n, 200 * pop(t, t0), fill=YEL, sw=8)
        return
    # Fahrt
    wheel_off = t >= RAD
    q = pr(t, RAD, RAD + 1.2)
    spin = -(t - LOS) * 12
    if not wheel_off:
        bike(c, bx, by, t, spin=spin, force_all=True, run=True)
        rider(c, bx - 100, by - 90, 1.0)
        c.text(560, 820, "BRRRUMM!", 60 * pop(t, LOS), fill=ORG, sw=8)
    else:
        # Vorderrad rollt weg, Motorrad kippt nach vorn, Ali fliegt in Heu
        wx = bx + FA[0] + 500 * q
        if q < 1:
            bike(c, bx, by + 80 * q, t, spin=spin * .3, front=False, force_all=True)
        else:
            bike(c, bx, by + 80, t, front=False, force_all=True)
        u = ease(pr(t, RAD + .4, HEU + .2))
        hx = 860
        hay(c, hx, 1170)
        wheel(c, wx, by + FA[1], 105, spin=spin)
        ax = (bx - 100) + (hx - 60 - (bx - 100)) * u
        ay = (by - 90) - 380 * math.sin(math.pi * u) + 20 * u
        rider(c, ax, ay, 1.0, ang=u * 4.5)
        if t > HEU: c.text(700, 960, "PLUMPS!", 56 * pop(t, HEU), fill=YEL, sw=8)
    if t > SCHR:
        cx = 160
        standing(c, cx, 1100, .75, "cem")
        c.rect(cx + 70, 620 + 10 * math.sin(t * 4), cx + 90, 680 + 10 * math.sin(t * 4), STEEL, out=INK, w=2)
        c.rect(cx + 60, 610 + 10 * math.sin(t * 4), cx + 100, 625 + 10 * math.sin(t * 4), STEELD, out=INK, w=2)
        if t > WO and t < ZG: bubble_txt(c, 480, 560, "BRUDER, WO GEHÖRT DIE HIN?", 26, tail=(-250, 70))

def outro(c, t):
    garage(c, t)
    standing(c, 300, 1400, 1.0, "ali")
    standing(c, 680, 1400, 1.0, "cem")
    for k in range(6): c.line([(250 + k * 25, 880), (240 + k * 30, 840)], HAY, 4)
    c.rect(400, 1380, 560, 1400, None)
    if t < JETZT: neon(c, 480, 250, "ZUM GLÜCK NUR DER SIMULATOR", GRN, 28, pop(t, ZG))
    if Z_CEM <= t < Z_ALI: bubble_txt(c, 620, 620, "NÄCHSTES MAL KAUFEN WIR EINS.", 24)
    if Z_ALI <= t < JETZT: bubble_txt(c, 380, 620, "NEIN. NÄCHSTES MAL: EIN AUTO!", 26)
    if t >= JETZT:
        p = pop(t, JETZT)
        c.rect(130, 200, 830, 720, PANEL, r=30, out=YEL, w=5)
        c.text(480, 280, "UND JETZT IHR", 60 * p, fill=YEL, sw=6)
        c.text(480, 380, "WAS SOLLEN ALI & CEM", 32 * p, fill=WHT, sw=0)
        c.text(480, 430, "ALS NÄCHSTES BAUEN?", 32 * p, fill=WHT, sw=0)
        if t > J_SCHREIBT:
            q = pop(t, J_SCHREIBT)
            c.text(480, 540, "SCHREIBT'S IN DIE", 44 * q, fill=WHT, sw=6)
            c.text(480, 620, "KOMMENTARE ↓", 54 * q, fill=RED, sw=6)

# ---------------- frame ----------------
def frame(t):
    img = BG.copy(); c = C(img)
    if t < HOOK_END or t >= END_START:
        hook(c, t, t >= END_START)
        z = 1.0 + 0.05 * pr(t, END_START, AUDIO_LEN) if t >= END_START else 1.03 + 0.04 * pr(t, 0, HOOK_END)
        cw, ch = W * K / z, H * K / z
        x0, y0 = (W * K - cw) * .5, (H * K - ch) * .5
        img = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch), reducing_gap=2.0)
    elif t < T_LINKS:
        intro(c, t); img = img.reduce(K)
    elif t < PROBE:
        scene(c, t)
        c.rect(0, 0, 1080, 818, (30, 32, 42))
        c.line([(0, 818), (1080, 818)], (90, 96, 110), 5)
        progress(c, t); partlist(c, t); info(c, t)
        img = img.reduce(K)
    elif t < ZG:
        probe(c, t); img = img.reduce(K)
    else:
        outro(c, t); img = img.reduce(K)
    caption_safe(img, t, CAPS)
    return img

render_part = mk_render(frame)

def sfx_events():
    ev = [("whoosh", HOOK_END), ("whoosh", T_LINKS), ("whoosh", PROBE), ("whoosh", ZG), ("ding", HOOK_KLAR, 1320, .3),
          ("ding", HOOK_VOR, 990, .25), ("ding", HOOK_CEM, 660, .3)]
    ev += [("whoosh", p + .5) for p in P] + [("thud", p + .5 + FLY, .5) for p in P[:5]] + [("thud", P6_LENK - .8 + FLY, .5)]
    ev += [("ding", d, 1320, .25) for d in DONE]
    ev += [("ding", x, 1100, .22) for x in (P1_REIT, P1_HOLZ, P2_SECHS, P2_FUENFZIG, P2_REIT, P3_SCHM, P3_DURCH, P3_VIERZIG,
                                             P4_MEHR, P4_WEN, P5_GABEL, P5_AUF, PR_A1, PR_A2)]
    ev += [("ding", x, 880, .2) for x in TK] + [("thud", TK[2] + .3, .6)]
    ev += [("snap", P3_ALI, .5), ("snap", P5_CEM, .4), ("ding", P5_ALI, 990, .3), ("thud", P6_FERTIG, .7)]
    ev += [("ding", DREI, 880, .3), ("ding", ZWEI, 880, .3), ("ding", EINS, 1320, .35), ("buzz", LOS, RAD, .05),
           ("snap", SCHR, .3), ("drop", RAD, HEU, .08), ("thud", HEU, .8), ("ding", Z_CEM, 660, .3), ("ding", Z_ALI, 990, .3)]
    ev += [("whoosh", JETZT)]
    return ev
