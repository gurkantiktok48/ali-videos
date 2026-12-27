"""Ali & Cem backen Erdbeerkuchen (Format: Ali kocht/backt).
Ego-Perspektive auf die Arbeitsplatte, links DU BRAUCHST, rechts REZEPT, Szene unten."""
import math, random, os
from kit4 import *
from PIL import Image
from safecap import caption_safe
from c5 import Words, standing, ALIJ, CEMJ, LBLC, SKINC

WORDS = "kuchen_w.tsv"
R = []          # keine Runden -> vprep kopiert die Stimme 1:1
GAP = 0.0
PRE = 0.0
_W = Words(WORDS)
f = _W.find

WOOD = (196, 150, 104); WOOD2 = (176, 132, 90); WOODL = (150, 108, 72)
PANEL = (28, 26, 34); CREAM = (252, 248, 236); DOUGH = (246, 214, 140); CAKE = (226, 170, 84)
STRAW = (222, 40, 56); STRAWD = (160, 20, 36); LEAF = (60, 160, 70); STEEL = (196, 200, 210)
TILE = (232, 236, 240); TILEL = (205, 212, 220)

# ---------------- timeline ----------------
HOOK_END = f("Das ist Ali")
T_CEM = f("Und das ist Cem")
T_HEUTE = f("Heute backen")
T_LINKS = f("Links seht")
T_LIST = f("Ihr braucht")
ING_NAMES = ["Eier", "Salz", "Zucker", "Vanillezucker", "Mehl", "Backpulver", "Erdbeeren", "Sahne", "Sahnesteif"]
ING_T, a = [], T_LIST
for nm in ING_NAMES:
    a = f(nm, a); ING_T.append(a)
S, a = [], ING_T[-1]
for k in range(8):
    a = f("Schritt", a + .05); S.append(a)
HOOK_KLAR = f("Klar")
HOOK_CEM = f("Cem sagt")
S1_CEM = f("Cem fragt", S[0]); S1_NEIN = f("Nein", S1_CEM)
S2_ZUCKER = f("Zucker", S[1]); S2_MIN = f("Minuten", S[1]); S2_JA = f("wirklich", S[1]); S2_VOL = f("Volumen", S[1])
P0 = f("Und hier kommt"); P_LUFT = f("Luft", P0); P_MIO = f("Millionen", P0); P_DEHN = f("dehnen", P0)
P_FETT = f("Fett", P0); P_WIEN = f("Wiener", P0)
S3_NICHT = f("Nicht rühren", S[2]); S3_ALI = f("Ali rührt", S[2]); S3_CEM = f("Cem schreit", S[2])
S4_TUER = f("Ofentür", S[3])
N0 = f("Fun Fact"); N_ZWEI = f("zweimal", N0); N_SEE = f("Seeleute", N0)
S5_SAHNE = f("schmilzt", S[4])
S6_CEM = f("Cem nascht", S[5])
O0 = f("Und jetzt die Frage"); O_MAI = f("Mai", O0); O_SPA = f("Spanien", O0); O_MAR = f("Marokko", O0)
O_AEG = f("Ägypten", O0); O_TON = f("Tonnen", O0)
S7_STEIF = f("steif", S[6])
S8_DRAUF = f("drauf", S[7]); S8_FERTIG = f("Fertig", S[7])
ZG = f("Zum Glück"); Z_CEM = f("nächstes Mal", ZG); Z_ALI = f("Oder du", ZG)
JETZT = f("Und jetzt ihr", ZG); J_SCHREIBT = f("Schreibt", JETZT)
END_START = f("Und deswegen fragt")
AUDIO_LEN = _W.w[-1][3] + 1.2
VID_LEN = AUDIO_LEN
CAPS = _W.caps(END_START)
USED = {0: S[1], 1: S[1], 2: S7_STEIF, 3: S2_ZUCKER, 4: S[2], 5: S[2], 6: S8_DRAUF, 7: S7_STEIF, 8: S7_STEIF}
ING_TXT = ["4 EIER", "1 PRISE SALZ", "200 G ZUCKER", "1 PCK. VANILLEZUCKER", "200 G MEHL", "1,5 TL BACKPULVER",
           "500 G ERDBEEREN", "250 ML SAHNE", "1 PCK. SAHNESTEIF"]
STEPS = [("OFEN VORHEIZEN", "175 °C UMLUFT · Ø 26 CM"), ("SCHAUMIG SCHLAGEN", "EIER + ZUCKER · 10–15 MIN"),
         ("MEHL UNTERHEBEN", "SIEBEN · NICHT RÜHREN"), ("BACKEN", "30–35 MIN · TÜR ZU"),
         ("AUSKÜHLEN", "KOMPLETT KALT"), ("ERDBEEREN", "WASCHEN · GRÜN AB · HALBIEREN"),
         ("SAHNE STEIF", "+ SAHNESTEIF + 30 G ZUCKER"), ("BELEGEN", "SAHNE → ERDBEEREN")]

BG = Image.new("RGB", (W * K, H * K), WOOD)

# ---------------- drawing helpers ----------------
def counter(c, y0=0):
    c.rect(0, y0, 1080, 1920, WOOD)
    for k in range(int((1920 - y0) / 140) + 2):
        y = y0 + k * 140
        c.line([(0, y), (1080, y)], WOODL, 3)
        for j in range(3):
            x = (k * 263 + j * 411) % 1080
            c.arc(x - 60, y + 30, x + 60, y + 90, 200, 340, WOOD2, 3)

def hand(c, x, y, ang=0.0, who="ali", s=1.0):
    """Arm from bottom edge up to hand at (x,y); ang tilts the forearm."""
    col = ALIJ if who == "ali" else CEMJ
    bx = x + math.sin(ang) * 700; by = y + math.cos(ang) * 700
    c.line([(bx, by), (x, y)], col, 86 * s)
    c.circ(x, y, 48 * s, SKINC, INK, 3)
    for k in range(4):
        a = -ang - .9 + k * .6
        c.circ(x + math.sin(a) * 44 * s, y - math.cos(a) * 44 * s, 15 * s, SKINC, INK, 2)

def strawberry(c, x, y, s=1.0, half=False, ang=0.0):
    if half:
        c.ell(x - 26 * s, y - 30 * s, x + 26 * s, y + 30 * s, STRAW, INK, 2)
        c.ell(x - 15 * s, y - 20 * s, x + 15 * s, y + 18 * s, (250, 160, 170))
    else:
        c.poly([(x - 28 * s, y - 18 * s), (x + 28 * s, y - 18 * s), (x, y + 36 * s)], STRAW, INK, 2)
        c.circ(x, y - 14 * s, 28 * s, STRAW)
        for k in range(5):
            c.circ(x - 14 * s + (k % 3) * 14 * s, y - 10 * s + (k // 3) * 16 * s, 2.5 * s, (250, 230, 120))
        for k in range(3):
            a = -1.0 + k
            c.poly([(x, y - 38 * s), (x + math.sin(a) * 26 * s, y - 38 * s - math.cos(a) * 14 * s), (x + math.sin(a) * 8 * s, y - 30 * s)], LEAF)

def bowl(c, x, y, r, fill=None, level=0.0, rim=(240, 242, 248)):
    c.circ(x + 10, y + 14, r + 6, (0, 0, 0, 60) if False else WOOD2)
    c.circ(x, y, r, rim, INK, 4)
    c.circ(x, y, r * .86, (214, 220, 230))
    if fill and level > 0:
        c.circ(x, y, r * (.45 + .41 * min(1, level)), fill)

def bubbles(c, x, y, r, t, n=26, grow=1.0, seed=1, col=(255, 255, 255)):
    rr = random.Random(seed)
    for k in range(n):
        a = rr.random() * 6.283; d = math.sqrt(rr.random()) * r * .8
        s = (3 + rr.random() * 7) * grow
        c.circ(x + math.cos(a + t * .5) * d, y + math.sin(a + t * .5) * d, s, None, col, 2)

def beaters(c, x, y, t, sp=12):
    for k in (-1, 1):
        cx = x + k * 34
        for j in range(3):
            a = t * sp + j * 2.09 + (k > 0) * 1.0
            c.line([(cx, y), (cx + math.cos(a) * 34, y + math.sin(a) * 34)], STEEL, 6)
        c.circ(cx, y, 10, (120, 125, 135))
    c.rect(x - 90, y - 300, x + 90, y - 120, (240, 240, 245), r=40, out=INK, w=4)
    c.text(x, y - 210, "MIXER", 26, fill=INK, sw=0)
    for k in (-1, 1): c.line([(x + k * 34, y - 120), (x + k * 34, y)], STEEL, 8)

def springform(c, x, y, r, paper=1.0, fill=None, lvl=1.0):
    c.circ(x, y, r + 14, (90, 94, 104), INK, 3)
    c.circ(x, y, r, (60, 62, 70))
    if paper > 0.02:
        c.circ(x, y, r * paper, (245, 238, 220))
    if fill:
        c.circ(x, y, r * .98 * lvl, fill)

def timer(c, x, y, txt, col=YEL):
    c.rect(x - 150, y - 46, x + 150, y + 46, DARK, r=20, out=col, w=5)
    c.d.text((x * K, y * K), txt, font=MFont(44 * K), fill=col, anchor="mm")

def chip(c, x, y, txt, col, t, t0, size=26):
    if t < t0: return
    neon(c, x, y, txt, col, size if len(txt) < 20 else size * .8, back(pr(t, t0, t0 + .3)))

def bubble_txt(c, x, y, txt, size=34, w=None):
    w = w or (len(txt) * size * .62 + 70)
    bubble(c, x, y, w, size * 2.2, txt, size, tail=(0, 70))

def pop(t, t0, d=.35): return back(pr(t, t0, t0 + d))

# ---------------- columns ----------------
def columns(c, t):
    step = sum(1 for s in S if t >= s) - 1
    # left: DU BRAUCHST
    x0, x1, y0 = 110, 478, 190
    c.rect(x0, y0, x1, y0 + 470, PANEL, r=22, out=(255, 214, 90), w=4)
    c.text((x0 + x1) / 2, y0 + 26, "DU BRAUCHST", 30, fill=YEL, sw=0)
    for i, (tx, ti) in enumerate(zip(ING_TXT, ING_T)):
        if t < ti - .05: continue
        y = y0 + 68 + i * 46
        p = ease(pr(t, ti - .05, ti + .25))
        used = t >= USED[i]
        xo = x0 + 18 - (1 - p) * 40
        c.rect(xo, y - 15, xo + 30, y + 15, None, r=6, out=GRN if used else WHT, w=3)
        if used:
            q = pr(t, USED[i], USED[i] + .25)
            c.line([(xo + 5, y), (xo + 13, y + 9), (xo + 13 + 18 * q, y + 9 - 22 * q)], GRN, 5)
        c.text(xo + 44, y, tx, 21, fill=(150, 160, 150) if used else WHT, sw=0, anchor="lm")
        if used: c.line([(xo + 44, y), (xo + 44 + F(21).getlength(tx) / 1, y)], (150, 160, 150), 2)
    # right: REZEPT
    x0, x1 = 494, 860
    c.rect(x0, y0, x1, y0 + 470, PANEL, r=22, out=(120, 200, 255), w=4)
    c.text((x0 + x1) / 2, y0 + 26, "REZEPT", 30, fill=(120, 200, 255), sw=0)
    for i, (h, d) in enumerate(STEPS):
        y = y0 + 64 + i * 51
        cur = i == step; done = i < step
        if cur:
            c.rect(x0 + 8, y - 22, x1 - 8, y + 29, (60, 50, 20), r=12, out=YEL, w=3)
        col = YEL if cur else ((140, 150, 140) if done else WHT)
        c.circ(x0 + 34, y + 4, 18, GRN if done else (col if cur else (70, 70, 84)))
        c.text(x0 + 34, y + 4, "✓" if done else str(i + 1), 20, fill=INK if (done or cur) else WHT, sw=0)
        c.text(x0 + 62, y - 6, h, 20, fill=col, sw=0, anchor="lm")
        c.text(x0 + 62, y + 15, d, 14, fill=(200, 200, 205) if not done else (120, 125, 120), sw=0, anchor="lm")
    # progress
    if step >= 0:
        neon(c, 480, 140, f"SCHRITT {step + 1} / 8", YEL, 28, 1.0)
    else:
        neon(c, 480, 140, "ALI & CEM BACKEN", WHT, 28, 1.0)

# ---------------- scene states (bottom area y 830..1360) ----------------
SX, SY = 480, 1090

def ingredients_scene(c, t):
    pos = [(230, 930), (380, 930), (540, 930), (700, 930), (230, 1100), (380, 1100), (540, 1100), (700, 1100), (470, 1260)]
    for i, (x, y) in enumerate(pos):
        if t < ING_T[i]: continue
        p = pop(t, ING_T[i]); s = p
        if s < .03: continue
        if i == 0:
            for k in range(4): c.ell(x - 55 * s + k * 30 * s, y - 22 * s - (k % 2) * 30 * s, x - 15 * s + k * 30 * s, y + 28 * s - (k % 2) * 30 * s, (250, 240, 220), INK, 2)
        elif i == 1:
            c.rect(x - 22 * s, y - 50 * s, x + 22 * s, y + 40 * s, (240, 240, 250), r=10 * s, out=INK, w=2); c.text(x, y, "SALZ", 14 * s, fill=INK, sw=0)
        elif i == 6:
            for k in range(5): strawberry(c, x - 50 * s + (k % 3) * 50 * s, y - 25 * s + (k // 3) * 50 * s, .8 * s)
        else:
            col = {2: (250, 250, 255), 3: (240, 220, 160), 4: (235, 225, 205), 5: (230, 60, 60), 7: (240, 250, 255), 8: (90, 140, 220)}[i]
            lab = {2: "ZUCKER", 3: "VANILLE", 4: "MEHL", 5: "BACK-\nPULVER", 7: "SAHNE", 8: "SAHNE-\nSTEIF"}[i]
            c.rect(x - 55 * s, y - 70 * s, x + 55 * s, y + 60 * s, col, r=12 * s, out=INK, w=3)
            for k, ln in enumerate(lab.split("\n")):
                c.text(x, y - 8 * s + k * 26 * s - (13 * s if "\n" in lab else 0), ln, 20 * s, fill=INK, sw=0)

def oven_panel(c, x, y, temp, label="UMLUFT"):
    c.rect(x - 200, y - 70, x + 200, y + 70, (40, 42, 50), r=18, out=INK, w=4)
    c.d.text(((x - 60) * K, y * K), f"{int(temp)}°", font=MFont(70 * K), fill=(255, 120, 40), anchor="mm")
    c.circ(x + 120, y, 40, None, WHT, 4)
    for k in range(3):
        a = k * 2.09 + temp * .1
        c.line([(x + 120, y), (x + 120 + math.cos(a) * 32, y + math.sin(a) * 32)], WHT, 6)
    c.text(x + 120, y + 58, label, 14, fill=WHT, sw=0)

def scene_s1(c, t):
    temp = 20 + 155 * ease(pr(t, S[0] + .4, S[0] + 3.0))
    oven_panel(c, 480, 920, temp)
    pp = ease(pr(t, S[0] + 3.2, S[0] + 4.5))
    springform(c, 480, 1170, 170, paper=pp)
    if t > S[0] + 3.2: neon(c, 480, 1170, "Ø 26 CM", WHT, 28, pop(t, S[0] + 3.4))
    hand(c, 300 + 80 * (1 - pp), 1260, .25)
    if t > S1_CEM:
        hand(c, 760, 1180 + 40 * math.sin(t * 3), -.4, "cem")
        bubble_txt(c, 600, 1040, "KANN MAN DAS ESSEN?", 26) if t < S1_NEIN else bubble_txt(c, 480, 1040, "NEIN, CEM.", 34)

def scene_s2(c, t):
    lvl = .35 + .65 * ease(pr(t, S[1] + .5, S2_VOL + 1.2))
    col = tuple(int(a + (b - a) * ease(pr(t, S2_MIN, S2_VOL + 1))) for a, b in zip((250, 190, 60), (252, 236, 190)))
    bowl(c, 430, 1160, 200, col, lvl)
    bubbles(c, 430, 1160, 170 * lvl + 30, t, int(10 + 30 * lvl), .6 + lvl * .6)
    if t > S2_ZUCKER - .2:
        q = pr(t, S2_ZUCKER - .2, S2_ZUCKER + .8)
        if q < 1:
            for k in range(14):
                c.circ(430 + (k % 5 - 2) * 20, 900 + q * 260 + (k // 5) * 18, 5, WHT)
    beaters(c, 430, 1160, t, 16 if t > S2_MIN else 8)
    m = 15 * ease(pr(t, S2_MIN, S2_VOL)) if t >= S2_MIN else 0
    timer(c, 730, 900, f"{int(m):02d}:00", YEL if m < 10 else GRN)
    if t > S2_JA: neon(c, 730, 1010, "JA, SO LANGE!", ORG, 26, pop(t, S2_JA))
    if t > S2_VOL:
        neon(c, 730, 1110, "VOLUMEN ×2+", GRN, 30, pop(t, S2_VOL))
        neon(c, 730, 1200, "DICK & HELL", WHT, 26, pop(t, S2_VOL + .6))

def scene_phys(c, t):
    c.rect(110, 840, 860, 1350, (20, 22, 34), r=26, out=(120, 200, 255), w=4)
    c.text(480, 885, "DIE PHYSIK", 44, fill=(120, 200, 255), sw=6)
    g = 1 + 1.4 * ease(pr(t, P_DEHN, P_DEHN + 1.5))
    c.circ(300, 1120, 170, (252, 236, 190), INK, 5)
    rr = random.Random(5)
    nb = 8 + int(40 * ease(pr(t, P_MIO - .2, P_MIO + 1.2)))
    for k in range(nb):
        a = rr.random() * 6.283; d = math.sqrt(rr.random()) * 140
        s = (5 + rr.random() * 9) * g
        if d + s < 166: c.circ(300 + math.cos(a) * d, 1120 + math.sin(a) * d, s, (255, 255, 255), (200, 180, 140), 2)
    c.text(300, 1310, "LUPE: EISCHAUM", 20, fill=WHT, sw=0)
    if t > P_DEHN: c.text(300, 950, "HITZE → AUSDEHNEN", 20, fill=ORG, sw=0)
    chip(c, 650, 980, "LUFT = TRIEBMITTEL", YEL, t, P_LUFT, 22)
    chip(c, 650, 1060, "MILLIONEN BLÄSCHEN", WHT, t, P_MIO, 22)
    chip(c, 650, 1140, "OFEN: BLÄSCHEN WACHSEN", ORG, t, P_DEHN, 22)
    chip(c, 650, 1220, "KLASSISCH: 0 FETT", GRN, t, P_FETT, 22)
    chip(c, 650, 1300, "+ BUTTER = WIENER MASSE", WHT, t, P_WIEN, 22)

def scene_s3(c, t):
    stir = t >= S3_ALI
    lvl = 1.0 - (.45 * ease(pr(t, S3_ALI, S3_ALI + 1.0)) if stir else 0)
    bowl(c, 430, 1160, 200, (250, 232, 180), lvl)
    bubbles(c, 430, 1160, 170 * lvl + 20, t, 34 if not stir else 8, 1.0 if not stir else .5)
    sv = pr(t, S[2] + .2, S3_NICHT)
    if sv < 1:
        c.circ(430, 960 + 40 * sv, 110, None, STEEL, 8)
        for k in range(20):
            c.circ(430 + ((k * 37) % 180) - 90, 1000 + ((k * 53 + t * 300) % 160), 4, (250, 250, 245))
        c.text(430, 820 + 40 * sv, "SIEBEN", 26, fill=WHT, sw=5)
    if stir:
        a = t * 10
        hand(c, 430 + math.cos(a) * 80, 1160 + math.sin(a) * 60, .3)
        for k in range(5):
            b = a - k * .4
            c.circ(430 + math.cos(b) * 80, 1160 + math.sin(b) * 60, 6, (255, 255, 255))
    else:
        hand(c, 600, 1220, -.2)
        c.line([(600, 1220), (500, 1120)], (230, 120, 60), 16)
    if t > S3_NICHT:
        p = pop(t, S3_NICHT)
        c.rect(610, 880, 850, 990, RED, r=18, out=WHT, w=4)
        c.text(730, 935, "NICHT RÜHREN!", 21 * p, fill=WHT, sw=0)
    if stir: neon(c, 730, 1060, "LUFT ENTWEICHT!", ORG, 22, pop(t, S3_ALI + .3))
    if t > S3_CEM:
        hand(c, 790, 1250, -.5, "cem")
        c.text(700, 1180, "NEEEIN!", 64 * pop(t, S3_CEM), fill=RED, sw=8)

def scene_s4(c, t):
    c.rect(150, 850, 810, 1340, (50, 52, 60), r=30, out=INK, w=5)
    c.rect(200, 960, 760, 1290, (30, 20, 16), r=20, out=(90, 90, 100), w=6)
    glow = .6 + .4 * math.sin(t * 2)
    c.rect(214, 974, 746, 1276, (int(120 * glow) + 60, int(50 * glow) + 20, 10), r=14)
    rise = ease(pr(t, S[3] + .5, S4_TUER + 2))
    c.rect(300, 1190, 660, 1240, (90, 94, 104))
    c.rect(310, 1190 - 70 * rise - 20, 650, 1190, CAKE if rise > .5 else DOUGH, r=18)
    for k in range(4): c.line([(230 + k * 150, 1140 + 120), (300 + k * 150, 1260)], (255, 140, 40), 4)
    oven_panel(c, 480, 905, 175)
    m = 30 + 5 * pr(t, S[3] + 1, S4_TUER + 2)
    timer(c, 480, 1290, "30–35 MIN", YEL)
    if t > S4_TUER:
        c.rect(560, 820, 860, 910, RED, r=16, out=WHT, w=4)
        c.text(710, 865, "TÜR ZU!", 34 * pop(t, S4_TUER), fill=WHT, sw=0)

def scene_name(c, t):
    c.rect(110, 840, 860, 1350, (18, 30, 48), r=26, out=YEL, w=4)
    c.text(480, 885, "FUN FACT", 44, fill=YEL, sw=6)
    c.text(480, 980, "„BIS COCTUS“", 58 * pop(t, N0 + 1.0), fill=WHT, sw=6)
    if t > N_ZWEI: c.text(480, 1060, "= ZWEIMAL GEBACKEN", 40 * pop(t, N_ZWEI), fill=GRN, sw=6)
    if t > N_SEE:
        p = pop(t, N_SEE); y = 1220 + 8 * math.sin(t * 2)
        c.poly([(300, y), (660, y), (610, y + 70), (350, y + 70)], (140, 90, 50), INK, 4)
        c.line([(480, y), (480, y - 150)], INK, 6)
        c.poly([(486, y - 145), (600, y - 30), (486, y - 30)], WHT, INK, 3)
        c.rect(690, y - 10, 800, y + 50, (210, 180, 120), r=8, out=INK, w=3)
        c.text(745, y + 80, "ZWIEBACK", 20 * p, fill=WHT, sw=0)
        c.rect(0, y + 70, 1080, y + 70, None)
        for k in range(8): c.arc(120 + k * 95, y + 55, 210 + k * 95, y + 105, 0, 180, (90, 160, 230), 5)

def scene_s5(c, t):
    c.rect(220, 950, 740, 1320, None, out=STEEL, w=6)
    for k in range(1, 8): c.line([(220 + k * 65, 950), (220 + k * 65, 1320)], STEEL, 3)
    c.circ(480, 1135, 170, CAKE, INK, 4)
    c.circ(480, 1135, 150, (236, 184, 100))
    hot = 1 - ease(pr(t, S[4] + .3, S5_SAHNE))
    for k in range(4):
        x = 380 + k * 66; ph = t * 2 + k
        if hot > .05:
            c.line([(x, 1060 - 40 * (ph % 1)), (x + 15, 1010 - 40 * (ph % 1)), (x, 960 - 40 * (ph % 1))], (255, 255, 255), max(1, 6 * hot))
    tc = 20 + 60 * hot
    c.rect(780, 900, 820, 1250, WHT, r=20, out=INK, w=3)
    c.rect(788, 1240 - 330 * hot, 812, 1240, RED if hot > .3 else (90, 160, 230), r=10)
    c.text(800, 1290, "KALT ✓" if hot < .1 else "HEISS", 22, fill=GRN if hot < .1 else RED, sw=4)
    if t > S5_SAHNE: neon(c, 300, 890, "SONST SCHMILZT DIE SAHNE", ORG, 20, pop(t, S5_SAHNE))

def scene_s6(c, t):
    c.rect(170, 900, 790, 1330, (220, 190, 150), r=30, out=INK, w=4)
    n = 14
    stolen = 0
    if t > S6_CEM: stolen = 3
    for k in range(n):
        x = 240 + (k % 5) * 125; y = 990 + (k // 5) * 130
        if k < stolen: continue
        cut = t > S[5] + 1.5 + k * .15
        strawberry(c, x, y, 1.1, half=cut and k % 2 == 0)
    hand(c, 330, 1300, .3)
    c.line([(330, 1300), (430, 1150)], STEEL, 10)
    if t > S6_CEM:
        hand(c, 820, 1000 + 30 * math.sin(t * 5), -.6, "cem")
        strawberry(c, 800, 960 + 30 * math.sin(t * 5), 1.0)
        neon(c, 640, 860, "CEM HAT GENASCHT: 3", RED, 22, pop(t, S6_CEM))

MONTHS = "JFMAMJJASOND"
def scene_origin(c, t):
    c.rect(110, 840, 860, 1350, (18, 34, 30), r=26, out=STRAW, w=4)
    c.text(480, 885, "ERDBEEREN IM DEZEMBER?", 34, fill=WHT, sw=6)
    for k, m in enumerate(MONTHS):
        x = 160 + k * 58; y = 970
        on = t > O_MAI and k == 4
        dec = k == 11
        c.rect(x - 24, y - 26, x + 24, y + 26, (230, 60, 70) if on else ((90, 160, 230) if dec else (60, 70, 70)), r=8)
        c.text(x, y, m, 22, fill=WHT, sw=0)
    if t > O_MAI: neon(c, 260, 1045, "SAISON DE: AB MAI", GRN, 22, pop(t, O_MAI))
    neon(c, 700, 1045, "JETZT: DEZEMBER", (90, 160, 230), 20, 1.0)
    for k, (tt, nm) in enumerate(((O_SPA, "SPANIEN"), (O_MAR, "MAROKKO"), (O_AEG, "ÄGYPTEN"))):
        if t < tt: continue
        p = pop(t, tt); y = 1120 + k * 62
        neon(c, 260, y, nm, ORG, 24, p)
        q = ease(pr(t, tt, tt + .8))
        c.line([(370, y), (370 + 230 * q, y)], WHT, 4)
        if q > .9: c.poly([(600, y - 12), (620, y), (600, y + 12)], WHT)
    if t > O_SPA:
        c.rect(640, 1110, 800, 1240, (40, 40, 50), r=16, out=WHT, w=3)
        c.text(720, 1175, "DE", 50, fill=WHT, sw=0)
    if t > O_TON:
        neon(c, 480, 1300, "IMPORT: RUND 120.000 T / JAHR (NABU)", YEL, 20, pop(t, O_TON))

def scene_s7(c, t):
    lvl = .5 + .5 * ease(pr(t, S[6] + .5, S7_STEIF + 1))
    bowl(c, 430, 1160, 200, CREAM, lvl)
    if t > S7_STEIF:
        for k in range(9):
            a = k * .7
            x = 430 + math.cos(a) * 90 * (k % 3) * .6; y = 1160 + math.sin(a) * 80 * (k % 3) * .6
            c.poly([(x - 20, y + 14), (x + 20, y + 14), (x + 4, y - 26)], WHT, (220, 220, 210), 2)
    beaters(c, 430, 1160, t, 14)
    timer(c, 730, 920, "STEIF?", GRN if t > S7_STEIF + .6 else YEL)
    if t > S7_STEIF: neon(c, 730, 1030, "+ 30 G ZUCKER", WHT, 24, pop(t, S7_STEIF))

def final_cake(c, x, y, r, n_straw=14, t=0.0):
    springform(c, x, y, r, paper=0, fill=CAKE)
    c.circ(x, y, r * .96, CREAM)
    rr = random.Random(2)
    pts = []
    for ring, cnt in ((.78, 10), (.48, 6), (.0, 1)):
        for k in range(cnt): pts.append((x + math.cos(k * 6.283 / cnt) * r * ring, y + math.sin(k * 6.283 / cnt) * r * ring))
    for k, (px, py) in enumerate(pts[:n_straw]): strawberry(c, px, py, r / 190, half=k % 2 == 1)

def scene_s8(c, t):
    cr = ease(pr(t, S[7] + .3, S8_DRAUF))
    springform(c, 480, 1110, 200, paper=0, fill=CAKE)
    if cr > 0: c.circ(480, 1110, 192 * cr, CREAM)
    if t > S8_DRAUF:
        n = int(17 * ease(pr(t, S8_DRAUF, S8_FERTIG)))
        if n:
            final_cake(c, 480, 1110, 200, n)
    else:
        hand(c, 480 + 120 * math.cos(t * 3), 1180 + 40 * math.sin(t * 3), .2)
    if t > S8_FERTIG:
        stamp(c, t, S8_FERTIG, "FERTIG!", 480, 1260, 80, GRN)

def scene_title(c, t):
    p = pop(t, T_HEUTE)
    c.text(480, 980, "ERDBEERKUCHEN", 70 * p, fill=STRAW, sw=8)
    c.text(480, 1070, "MIT BISKUITBODEN", 44 * p, fill=WHT, sw=8)
    strawberry(c, 480, 1220, 2.2 * p)

def scene(c, t):
    if t < T_LIST: return scene_title(c, t)
    if t < S[0]: return ingredients_scene(c, t)
    if t < S[1]: return scene_s1(c, t)
    if t < P0: return scene_s2(c, t)
    if t < S[2]: return scene_phys(c, t)
    if t < S[3]: return scene_s3(c, t)
    if t < N0: return scene_s4(c, t)
    if t < S[4]: return scene_name(c, t)
    if t < S[5]: return scene_s5(c, t)
    if t < O0: return scene_s6(c, t)
    if t < S[6]: return scene_origin(c, t)
    if t < S[7]: return scene_s7(c, t)
    return scene_s8(c, t)

# ---------------- front-view kitchen (hook, intro, outro) ----------------
def kitchen_front(c, t, snow=True):
    c.rect(0, 0, 1080, 1920, TILE)
    for y in range(0, 1400, 90): c.line([(0, y), (1080, y)], TILEL, 3)
    for x in range(0, 1080, 90): c.line([(x, 0), (x, 1400)], TILEL, 3)
    c.rect(560, 520, 860, 860, (40, 60, 100), out=WHT, w=14)
    c.line([(710, 520), (710, 860)], WHT, 10); c.line([(560, 690), (860, 690)], WHT, 10)
    if snow:
        rr = random.Random(4)
        for k in range(40):
            x = 570 + rr.random() * 280; y = 530 + ((rr.random() * 330 + t * 60 * (.5 + rr.random())) % 320)
            c.circ(x, y, 3 + rr.random() * 4, WHT)
        c.rect(566, 830, 854, 856, WHT)
    c.rect(0, 1400, 1080, 1920, WOOD)
    c.rect(0, 1390, 1080, 1420, WOODL)

def hook(c, t, end=False):
    kitchen_front(c, t)
    standing(c, 330, 1400, 1.0, "ali")
    standing(c, 640, 1400, 1.0, "cem")
    p = 1.0 if end else pop(t, 0.05, .4)
    c.text(480, 250, "ERDBEERKUCHEN", 84 * p, fill=STRAW, sw=8)
    c.text(480, 350, "IM DEZEMBER?", 84 * p, fill=WHT, sw=8)
    strawberry(c, 150, 1380, 1.4); strawberry(c, 215, 1388, 1.2)
    if end:
        neon(c, 480, 470, "WAS BACKEN WIR ALS NÄCHSTES?", YEL, 28, 1.0)
        return
    if t > HOOK_KLAR and t < HOOK_CEM: bubble_txt(c, 330, 690, "KLAR!", 50)
    if t > HOOK_CEM: bubble_txt(c, 480, 690, "BRUDER, DRAUSSEN LIEGT SCHNEE!", 26)

def intro(c, t):
    kitchen_front(c, t)
    standing(c, 330, 1400, 1.0, "ali")
    neon(c, 330, 520, "ALI", ALIJ, 60, pop(t, HOOK_END))
    if t > T_CEM:
        standing(c, 640, 1400, 1.0, "cem")
        neon(c, 640, 520, "CEM", LBLC["cem"], 60, pop(t, T_CEM))
    if t > T_HEUTE:
        p = pop(t, T_HEUTE)
        c.rect(150, 230, 810, 420, PANEL, r=26, out=STRAW, w=5)
        c.text(480, 290, "HEUTE:", 36 * p, fill=WHT, sw=0)
        c.text(480, 360, "ERDBEERKUCHEN", 58 * p, fill=STRAW, sw=6)

def outro(c, t):
    kitchen_front(c, t)
    standing(c, 330, 1400, 1.0, "ali")
    standing(c, 640, 1400, 1.0, "cem")
    # cake on table (side view)
    c.rect(380, 1330, 590, 1400, CAKE, r=10, out=INK, w=3)
    c.rect(380, 1312, 590, 1340, CREAM, r=10)
    for k in range(6): strawberry(c, 398 + k * 35, 1300, .55)
    if t < JETZT: neon(c, 480, 250, "FERTIG: ERDBEERKUCHEN", GRN, 34, pop(t, ZG))
    if Z_CEM <= t < Z_ALI: bubble_txt(c, 600, 640, "BRUDER, NÄCHSTES MAL IM MAI!", 26)
    if Z_ALI <= t < JETZT: bubble_txt(c, 380, 640, "ODER DU HÖRST AUF ZU NASCHEN.", 26)
    if t >= JETZT:
        p = pop(t, JETZT)
        c.rect(130, 200, 830, 720, PANEL, r=30, out=YEL, w=5)
        c.text(480, 280, "UND JETZT IHR", 60 * p, fill=YEL, sw=6)
        c.text(480, 380, "WAS SOLLEN ALI & CEM", 32 * p, fill=WHT, sw=0)
        c.text(480, 430, "ALS NÄCHSTES BACKEN?", 32 * p, fill=WHT, sw=0)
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
    elif t < ZG:
        counter(c, 0)
        sc = img.copy(); scene(C(sc), t)
        img.paste(sc.crop((0, 800 * K, W * K, 1440 * K)), (0, 680 * K))
        c = C(img)
        c.rect(0, 0, 1080, 676, (40, 34, 30)); c.line([(0, 678), (1080, 678)], WOODL, 5)
        columns(c, t)
        img = img.reduce(K)
    else:
        outro(c, t); img = img.reduce(K)
    caption_safe(img, t, CAPS)
    return img

render_part = mk_render(frame)

def sfx_events():
    ev = [("whoosh", HOOK_END), ("whoosh", T_LINKS), ("whoosh", ZG), ("ding", HOOK_KLAR, 1320, .3), ("ding", HOOK_CEM, 660, .3)]
    ev += [("ding", x, 1100, .25) for x in ING_T]
    ev += [("whoosh", s) for s in S] + [("ding", s + .1, 880, .3) for s in S]
    ev += [("whoosh", P0), ("whoosh", N0), ("whoosh", O0), ("whoosh", JETZT)]
    ev += [("ding", x, 1320, .25) for x in (P_LUFT, P_MIO, P_DEHN, P_FETT, P_WIEN, N_ZWEI, O_MAI, O_SPA, O_MAR, O_AEG, S2_VOL, S7_STEIF)]
    ev += [("noise", S[1] + .5, P0 - .2, .04, 8), ("noise", S[6] + .3, S[7] - .2, .04, 8)]
    ev += [("thud", S3_NICHT, .5), ("snap", S3_CEM, .5), ("thud", S4_TUER, .5), ("thud", O_TON, .5), ("thud", S8_FERTIG, .7),
           ("ding", S1_NEIN, 660, .3), ("snap", S6_CEM, .4), ("ding", Z_CEM, 660, .3), ("ding", Z_ALI, 990, .3)]
    return ev
