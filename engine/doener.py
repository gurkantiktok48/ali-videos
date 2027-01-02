"""Ali & Cem machen den viralen Backpapier-Döner (Format: Ali kocht/backt).
Ego-Perspektive auf die Arbeitsplatte, links DU BRAUCHST, rechts REZEPT, Szene unten.
Vorlage: kuchen.py (gleiche Pipeline)."""
import math, random, os
from kit4 import *
from PIL import Image
from safecap import caption_safe
from c5 import Words, standing, ALIJ, CEMJ, LBLC, SKINC

WORDS = "doener_w.tsv"
R = []          # keine Runden -> vprep kopiert die Stimme 1:1
GAP = 0.0
PRE = 0.0
_W = Words(WORDS)
f = _W.find

WOOD = (196, 150, 104); WOOD2 = (176, 132, 90); WOODL = (150, 108, 72)
PANEL = (28, 26, 34); CREAM = (252, 248, 236); STRAW = (222, 40, 56); LEAF = (60, 160, 70); STEEL = (196, 200, 210)
TILE = (232, 236, 240); TILEL = (205, 212, 220)
MEATR = (196, 92, 96); MEATC = (150, 84, 52); MEATB = (110, 58, 34); BREAD = (236, 196, 130); BREADD = (200, 150, 80)
PAPER = (246, 240, 226); ONION = (214, 196, 150); TOMATO = (220, 50, 40); CUC = (90, 170, 80); LETT = (130, 200, 90)
SAUCE = (250, 250, 244); FOIL = (210, 214, 222)

# ---------------- timeline ----------------
HOOK_KLAR = f("Klar")
HOOK_CEM = f("Cem sagt")
HOOK_PRICE = f("sieben", HOOK_CEM)
HOOK_END = f("Das ist Ali")
T_CEM = f("Und das ist Cem")
T_HEUTE = f("Heute machen")
T_VIRAL = f("viralen", T_HEUTE)
T_LINKS = f("Links seht")
T_LIST = f("Ihr braucht")
ING_NAMES = ["Rinderhack", "Gemüsezwiebel", "Joghurt", "Paprika", "Kreuzkümmel", "Salz", "Fladenbrote", "Salat", "Soße"]
ING_T, a = [], T_LIST
for nm in ING_NAMES:
    a = f(nm, a); ING_T.append(a)
S, a = [], ING_T[-1]
for k in range(8):
    a = f("Schritt", a + .05); S.append(a)
S1_REIB = f("reiben", S[0]); S1_KNET = f("verkneten", S[0]); S1_CEM = f("Cem fragt", S[0]); S1_NEIN = f("Nein", S1_CEM)
S2_KUEHL = f("Kühlschrank", S[1]); S2_CEM = f("Cem öffnet", S[1])
S3_PAP = f("Backpapier", S[2]); S3_NUDEL = f("Nudelholz", S[2]); S3_MM = f("Millimeter", S[2])
S4_FEST = f("fest", S[3]); S4_DREI = f("Drei Rollen", S[3]); S4_KEINE = f("Keine", S[3]); S4_ALI = f("Ali nimmt", S[3]); S4_CEM = f("Cem schreit", S[3])
S5_200 = f("Zweihundert", S[4]); S5_MIN = f("fünfundzwanzig", S[4]); S5_70 = f("mindestens", S[4])
N0 = f("Fun Fact"); N_1972 = f("neunzehnhundert", N0); N_ZOO = f("Bahnhof", N0); N_UMS = f("umstritten", N0)
N_MEHR = f("Mehrere", N0); N_2013 = f("zweitausenddreizehn", N0); N_16 = f("sechzehntausend", N0)
S6_SCHN = f("schneiden", S[5]); S6_CEM = f("Cem nascht", S[5])
S7_PF = f("Pfanne", S[6]); S7_BRAUN = f("braun", S[6])
P0 = f("Und hier kommt"); P_MAI = f("Maillard", P0); P_140 = f("hundertvierzig", P0); P_EI = f("Eiweiß", P0)
P_ARO = f("Aromastoffe", P0); P_OFEN = f("Im Ofen", P0); P_DESH = f("Deshalb", P0)
L_SO1 = f("Soße", S[7]); L_FL = f("Fleisch", S[7]); L_SAL = f("Salat", S[7]); L_TOM = f("Tomate", S[7])
L_GUR = f("Gurke", S[7]); L_SO2 = f("nochmal", S[7]); S8_FERTIG = f("Fertig", S[7])
O0 = f("Und jetzt die Frage"); O_60 = f("sechzig", O0); O_REST = f("Der Rest", O0); O_100 = f("Unserer", O0)
O_STRENG = f("streng", O0); O_SOND = f("sondern", O0); O_NUR = f("Nur ohne", O0)
ZG = f("Zum Glück"); Z_CEM = f("Cem sagt", ZG); Z_ALI = f("Ali sagt", ZG); Z_HALB = f("Aber du", ZG)
JETZT = f("Und jetzt ihr", ZG); J_SCHREIBT = f("Schreibt", JETZT)
END_START = f("Und deswegen fragt")
AUDIO_LEN = _W.w[-1][3] + 1.2
VID_LEN = AUDIO_LEN
CAPS = _W.caps(END_START)
USED = {0: S1_KNET, 1: S1_REIB, 2: S1_KNET, 3: S1_KNET, 4: S1_KNET, 5: S1_KNET, 6: S[7], 7: L_SAL, 8: L_SO1}
ING_TXT = ["1 KG RINDERHACK 20 %", "1 GEMÜSEZWIEBEL", "2 EL GRIECH. JOGHURT", "2 TL PAPRIKA", "1 TL KREUZKÜMMEL",
           "2 TL SALZ + PFEFFER", "4 FLADENBROTE", "SALAT · TOMATE · GURKE", "SOSSE: JOGHURT + KNOBI"]
STEPS = [("WÜRZEN & KNETEN", "ZWIEBEL FEIN REIBEN"), ("KÜHLEN", "15–30 MIN"),
         ("AUSROLLEN", "2× BACKPAPIER · ≈ 5 MM"), ("AUFROLLEN", "3 ROLLEN · KEINE ALUFOLIE"),
         ("BACKEN", "200 °C O/U · 20–25 MIN"), ("RUHEN & SCHNEIDEN", "5 MIN · DÜNNE STREIFEN"),
         ("ANBRATEN", "HEISSE PFANNE · 2–3 MIN"), ("FÜLLEN", "BROT · SOSSE · FLEISCH · SALAT")]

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


def oven_panel(c, x, y, temp, label="OBER/UNTER"):
    c.rect(x - 200, y - 70, x + 200, y + 70, (40, 42, 50), r=18, out=INK, w=4)
    c.d.text(((x - 60) * K, y * K), f"{int(temp)}°", font=MFont(70 * K), fill=(255, 120, 40), anchor="mm")
    c.rect(x + 80, y - 40, x + 160, y + 40, None, r=8, out=WHT, w=4)
    c.line([(x + 92, y - 26), (x + 148, y - 26)], (255, 120, 40), 6)
    c.line([(x + 92, y + 26), (x + 148, y + 26)], (255, 120, 40), 6)
    c.text(x + 120, y + 58, label, 14, fill=WHT, sw=0)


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


# ---------------- döner helpers ----------------
def meat_roll(c, x, y, L, r, col=MEATR, paper=PAPER, spiral=True):
    """horizontal roll centred at (x,y), length L, radius r"""
    if paper: c.rect(x - L / 2 - 8, y - r - 6, x + L / 2 + 8, y + r + 6, paper, r=r, out=(200, 190, 170), w=2)
    c.rect(x - L / 2, y - r, x + L / 2, y + r, col, r=r * .9, out=INK, w=3)
    c.ell(x + L / 2 - r * .7, y - r, x + L / 2 + r * .7, y + r, col, INK, 3)
    if spiral:
        for k in range(3):
            q = 1 - k * .3
            c.ell(x + L / 2 - r * .6 * q, y - r * .85 * q, x + L / 2 + r * .6 * q, y + r * .85 * q, None, paper or (230, 220, 200), 2)

def strip(c, x, y, s=1.0, col=MEATC, ang=0.0):
    dx, dy = math.cos(ang) * 40 * s, math.sin(ang) * 40 * s
    c.line([(x - dx, y - dy), (x + dx, y + dy)], col, 16 * s)
    c.line([(x - dx * .8, y - dy * .8 - 5 * s), (x + dx * .8, y + dy * .8 - 5 * s)], tuple(min(255, v + 30) for v in col), 4 * s)

def flatbread(c, x, y, s=1.0):
    c.ell(x - 90 * s, y - 60 * s, x + 90 * s, y + 60 * s, BREAD, INK, 3)
    rr = random.Random(int(x + y))
    for k in range(10):
        c.circ(x + (rr.random() - .5) * 130 * s, y + (rr.random() - .5) * 80 * s, 3 * s, (120, 90, 50))

def doener(c, x, y, s=1.0, n=6):
    """side view of a döner pocket; n = number of layers shown (0..6)"""
    # back bread half
    c.poly([(x - 150 * s, y - 120 * s), (x + 150 * s, y - 120 * s), (x + 120 * s, y + 90 * s), (x - 120 * s, y + 90 * s)], BREADD, INK, 3)
    layers = [(SAUCE, 0), (MEATC, 1), (LETT, 2), (TOMATO, 3), (CUC, 4), (SAUCE, 5)]
    for col, i in layers[:n]:
        yy = y + 60 * s - i * 30 * s
        if col in (MEATC,):
            for k in range(7): strip(c, x - 110 * s + k * 37 * s, yy, .55 * s, MEATC, .5 * ((k % 2) - .5))
        elif col == LETT:
            for k in range(7): c.circ(x - 110 * s + k * 37 * s, yy, 22 * s, LETT, (60, 130, 50), 2)
        elif col == TOMATO:
            for k in range(5): c.circ(x - 90 * s + k * 45 * s, yy, 17 * s, TOMATO, INK, 2)
        elif col == CUC:
            for k in range(5): c.circ(x - 70 * s + k * 40 * s, yy, 14 * s, CUC, (240, 255, 220), 3)
        else:
            c.rect(x - 125 * s, yy - 9 * s, x + 125 * s, yy + 9 * s, SAUCE, r=9 * s)
    # front bread
    c.poly([(x - 120 * s, y + 90 * s), (x + 120 * s, y + 90 * s), (x + 135 * s, y + 20 * s), (x - 135 * s, y + 20 * s)], BREAD, INK, 3)

def fridge(c, x, y, open_=0.0):
    c.rect(x - 150, y - 240, x + 150, y + 240, (235, 240, 246), r=20, out=INK, w=4)
    if open_ > .02:
        c.rect(x - 140, y - 230, x + 140, y + 230, (200, 225, 245), r=14)
        for k in range(3): c.line([(x - 130, y - 100 + k * 110), (x + 130, y - 100 + k * 110)], WHT, 5)
        c.circ(x, y - 30, 60, (230, 232, 240), INK, 3); c.circ(x, y - 30, 48, MEATR)
        w = 300 * (1 - open_ * .85)
        c.rect(x + 150 - 10, y - 240, x + 150 - 10 + w * .35 + 20, y + 240, (225, 230, 238), r=14, out=INK, w=4)
    else:
        c.line([(x - 150, y - 70), (x + 150, y - 70)], INK, 3)
        c.rect(x + 100, y - 40, x + 116, y + 60, STEEL, r=6)

def price_tag(c, x, y, txt, p=1.0, col=YEL):
    if p < .03: return
    c.rect(x - 150 * p, y - 55 * p, x + 150 * p, y + 55 * p, col, r=18 * p, out=INK, w=5)
    c.text(x, y, txt, 56 * p, fill=INK, sw=0)

# ---------------- columns ----------------
def columns(c, t):
    step = sum(1 for s in S if t >= s) - 1
    x0, x1, y0 = 110, 478, 190
    c.rect(x0, y0, x1, y0 + 470, PANEL, r=22, out=(255, 214, 90), w=4)
    c.text((x0 + x1) / 2, y0 + 26, "DU BRAUCHST", 30, fill=YEL, sw=0)
    for i, (tx, ti) in enumerate(zip(ING_TXT, ING_T)):
        if t < ti - .05: continue
        y = y0 + 68 + i * 46
        p = ease(pr(t, ti - .05, ti + .25))
        used = t >= USED[i]
        xo = x0 + 16 - (1 - p) * 40
        c.rect(xo, y - 15, xo + 30, y + 15, None, r=6, out=GRN if used else WHT, w=3)
        if used:
            q = pr(t, USED[i], USED[i] + .25)
            c.line([(xo + 5, y), (xo + 13, y + 9), (xo + 13 + 18 * q, y + 9 - 22 * q)], GRN, 5)
        c.text(xo + 42, y, tx, 19, fill=(150, 160, 150) if used else WHT, sw=0, anchor="lm")
        if used: c.line([(xo + 42, y), (xo + 42 + F(19).getlength(tx), y)], (150, 160, 150), 2)
    x0, x1 = 494, 860
    c.rect(x0, y0, x1, y0 + 470, PANEL, r=22, out=(120, 200, 255), w=4)
    c.text((x0 + x1) / 2, y0 + 26, "REZEPT", 30, fill=(120, 200, 255), sw=0)
    for i, (h, d) in enumerate(STEPS):
        y = y0 + 64 + i * 51
        cur = i == step; done = i < step
        if cur: c.rect(x0 + 8, y - 22, x1 - 8, y + 29, (60, 50, 20), r=12, out=YEL, w=3)
        col = YEL if cur else ((140, 150, 140) if done else WHT)
        c.circ(x0 + 34, y + 4, 18, GRN if done else (col if cur else (70, 70, 84)))
        c.text(x0 + 34, y + 4, "✓" if done else str(i + 1), 20, fill=INK if (done or cur) else WHT, sw=0)
        c.text(x0 + 62, y - 6, h, 20, fill=col, sw=0, anchor="lm")
        c.text(x0 + 62, y + 15, d, 14, fill=(200, 200, 205) if not done else (120, 125, 120), sw=0, anchor="lm")
    if step >= 0: neon(c, 480, 140, f"SCHRITT {step + 1} / 8", YEL, 28, 1.0)
    else: neon(c, 480, 140, "BACKPAPIER-DÖNER", WHT, 28, 1.0)

# ---------------- scenes (area y 840..1350) ----------------
def ingredients_scene(c, t):
    pos = [(230, 930), (380, 930), (540, 930), (700, 930), (230, 1100), (380, 1100), (540, 1100), (700, 1100), (470, 1260)]
    for i, (x, y) in enumerate(pos):
        if t < ING_T[i]: continue
        s = pop(t, ING_T[i])
        if s < .03: continue
        if i == 0:
            c.rect(x - 65 * s, y - 50 * s, x + 65 * s, y + 50 * s, (240, 240, 246), r=10 * s, out=INK, w=3)
            c.rect(x - 55 * s, y - 40 * s, x + 55 * s, y + 40 * s, MEATR, r=14 * s)
            for k in range(6): c.line([(x - 45 * s + k * 18 * s, y - 30 * s), (x - 40 * s + k * 18 * s, y + 30 * s)], (230, 140, 140), 3)
            c.text(x, y + 70 * s, "1 KG", 20 * s, fill=INK, sw=0)
        elif i == 1:
            c.circ(x, y, 55 * s, ONION, INK, 3); c.poly([(x - 10 * s, y - 52 * s), (x + 10 * s, y - 52 * s), (x, y - 80 * s)], ONION, INK, 2)
            for k in range(3): c.arc(x - 40 * s + k * 10 * s, y - 50 * s, x + 40 * s - k * 10 * s, y + 52 * s, 250, 290, (170, 150, 110), 2)
        elif i == 6:
            for k in range(4): flatbread(c, x + (k - 1.5) * 12 * s, y - k * 14 * s + 20 * s, .65 * s)
        elif i == 7:
            c.circ(x - 30 * s, y, 42 * s, LETT, (60, 130, 50), 3); c.circ(x + 30 * s, y - 10 * s, 32 * s, TOMATO, INK, 2)
            c.rect(x - 10 * s, y + 20 * s, x + 70 * s, y + 46 * s, CUC, r=13 * s, out=INK, w=2)
        elif i == 8:
            bowl(c, x, y, 65 * s, SAUCE, 1.0)
            for k in range(3): c.circ(x - 20 * s + k * 20 * s, y + (k % 2) * 10 * s, 4 * s, LEAF)
        else:
            col = {2: (248, 248, 255), 3: (220, 60, 40), 4: (170, 120, 60), 5: (240, 240, 250)}[i]
            lab = {2: "JOGHURT", 3: "PAPRIKA", 4: "KÜMMEL", 5: "SALZ"}[i]
            c.rect(x - 50 * s, y - 65 * s, x + 50 * s, y + 60 * s, col, r=12 * s, out=INK, w=3)
            c.rect(x - 50 * s, y - 65 * s, x + 50 * s, y - 40 * s, (60, 60, 70), r=8 * s)
            c.text(x, y + 5 * s, lab, 18 * s, fill=INK if i != 3 else WHT, sw=0)

def grater(c, x, y):
    c.poly([(x - 60, y + 110), (x + 60, y + 110), (x + 35, y - 110), (x - 35, y - 110)], STEEL, INK, 4)
    for k in range(6):
        for j in range(3): c.circ(x - 30 + j * 30 + k * 2, y - 80 + k * 32, 5, (90, 95, 105))
    c.rect(x - 20, y - 140, x + 20, y - 110, INK, r=8)

def scene_s1(c, t):
    bowl(c, 380, 1160, 190, MEATR, 1.0)
    rr = random.Random(3)
    spice = ease(pr(t, S1_KNET - 1.2, S1_KNET))
    for k in range(int(60 * spice)):
        a = rr.random() * 6.283; d = math.sqrt(rr.random()) * 150
        c.circ(380 + math.cos(a) * d, 1160 + math.sin(a) * d, 3, [(150, 40, 20), (120, 80, 30), (250, 250, 250), (250, 240, 200)][k % 4])
    if t < S1_KNET:
        grater(c, 700, 1120)
        q = (t * 2) % 1
        c.circ(700, 1020 + 120 * q, 40, ONION, INK, 3)
        for k in range(6): c.line([(690 + k * 4, 1240), (680 + k * 6, 1280)], ONION, 4)
        hand(c, 720, 1020 + 120 * q, -.3)
    else:
        a = t * 7
        hand(c, 330 + 30 * math.cos(a), 1150 + 25 * math.sin(a), .25)
        hand(c, 440 - 30 * math.cos(a), 1170 - 25 * math.sin(a), -.25)
        neon(c, 700, 940, "GUT VERKNETEN", GRN, 24, pop(t, S1_KNET))
    if t > S1_CEM:
        hand(c, 790, 1250 + 20 * math.sin(t * 3), -.4, "cem")
        c.circ(770, 1180, 52, ONION, INK, 3)
        if t < S1_NEIN: bubble_txt(c, 620, 1050, "GANZE ZWIEBEL REIN?", 24)
        else: bubble_txt(c, 560, 1050, "NEIN, CEM.", 34)

def scene_s2(c, t):
    opens = 0
    if t > S2_CEM:
        tau = t - S2_CEM
        opens = 1 + int(tau / 1.1)
        op = max(0, math.sin(min(1, (tau % 1.1) / .7) * math.pi))
    else: op = 0
    fridge(c, 360, 1110, op)
    if t > S[1] + .4:
        m = 15 + 15 * ease(pr(t, S[1] + .6, S2_KUEHL + 1.2))
        timer(c, 700, 940, f"{int(m)} MIN", (120, 200, 255))
    neon(c, 700, 1040, "15–30 MIN RUHEN", WHT, 22, pop(t, S2_KUEHL))
    if t > S2_CEM:
        hand(c, 560 - 40 * op, 1150, -.6, "cem")
        neon(c, 700, 1200, f"CEM: TÜR AUF ×{opens}", RED, 24, pop(t, S2_CEM))

def scene_s3(c, t):
    c.rect(150, 960, 810, 1300, PAPER, r=8, out=(200, 190, 170), w=2)
    spread = ease(pr(t, S3_NUDEL - .2, S3_MM + .4))
    w = 120 + 190 * spread; h = 80 + 60 * spread
    c.rect(480 - w, 1130 - h, 480 + w, 1130 + h, MEATR, r=30 * (1 - spread) + 8, out=(170, 70, 80), w=3)
    if t > S3_PAP:
        c.rect(150, 960, 810, 1300, (250, 246, 236), r=8, out=(200, 190, 170), w=2)
        c.rect(480 - w, 1130 - h, 480 + w, 1130 + h, (226, 170, 170), r=30 * (1 - spread) + 8)
        c.text(700, 985, "BACKPAPIER", 18, fill=(140, 130, 110), sw=0)
    if t > S3_NUDEL - .2:
        px = 480 + 220 * math.sin(t * 3)
        c.rect(px - 30, 940, px + 30, 1320, (214, 170, 110), r=28, out=INK, w=4)
        c.rect(px - 18, 900, px + 18, 945, (160, 110, 60), r=10); c.rect(px - 18, 1315, px + 18, 1360, (160, 110, 60), r=10)
        hand(c, px, 1340, .1)
    if t > S3_MM:
        neon(c, 480, 890, "≈ 5 MM DÜNN", YEL, 30, pop(t, S3_MM))

def scene_s4(c, t):
    c.rect(150, 980, 810, 1300, PAPER, r=8, out=(200, 190, 170), w=2)
    q = ease(pr(t, S4_FEST - .3, S4_DREI))
    if t < S4_DREI:
        # sheet rolling up from left
        x0 = 170 + 560 * q
        c.rect(x0, 1040, 790, 1240, MEATR, r=8)
        meat_roll(c, x0, 1140, 20, 40 + 60 * q, MEATR, None)
        hand(c, x0 - 20, 1260, .2)
    else:
        n = min(3, 1 + int((t - S4_DREI) / .35))
        for k in range(n):
            meat_roll(c, 480, 1040 + k * 110, 480, 42, MEATR, PAPER)
        neon(c, 480, 900, "3 ROLLEN", WHT, 30, pop(t, S4_DREI))
    if t > S4_KEINE:
        p = pop(t, S4_KEINE)
        c.rect(580, 850, 860, 950, RED, r=18, out=WHT, w=4)
        c.text(720, 900, "KEINE ALUFOLIE!", 22 * p, fill=WHT, sw=0)
    if t > S4_ALI:
        c.rect(150, 1200, 420, 1270, FOIL, r=30, out=INK, w=3)
        for k in range(5): c.line([(170 + k * 50, 1210), (190 + k * 50, 1260)], WHT, 4)
        c.text(285, 1235, "ALU", 24, fill=INK, sw=0)
        hand(c, 300, 1290, .2)
    if t > S4_CEM:
        hand(c, 790, 1250, -.5, "cem")
        c.text(660, 1180, "NEEEIN!", 64 * pop(t, S4_CEM), fill=RED, sw=8)

def scene_s5(c, t):
    c.rect(150, 850, 810, 1340, (50, 52, 60), r=30, out=INK, w=5)
    c.rect(200, 960, 760, 1290, (30, 20, 16), r=20, out=(90, 90, 100), w=6)
    glow = .6 + .4 * math.sin(t * 2)
    c.rect(214, 974, 746, 1276, (int(120 * glow) + 60, int(50 * glow) + 20, 10), r=14)
    done = ease(pr(t, S[4] + .5, S5_70 + 1.5))
    col = tuple(int(a + (b - a) * done) for a, b in zip(MEATR, MEATC))
    c.rect(260, 1230, 700, 1240, (90, 94, 104))
    for k in range(3): meat_roll(c, 480, 1060 + k * 70, 380, 28, col, PAPER)
    oven_panel(c, 480, 905, 20 + 180 * ease(pr(t, S[4] + .2, S5_200 + .8)), "OBER/UNTER")
    if t > S5_MIN: timer(c, 480, 1290, "20–25 MIN", YEL)
    if t > S5_70:
        p = pop(t, S5_70)
        c.rect(590, 990, 740, 1080, DARK, r=16, out=GRN, w=4)
        c.text(665, 1020, "KERN", 20 * p, fill=WHT, sw=0); c.text(665, 1055, "≥ 70 °C", 28 * p, fill=GRN, sw=0)

def shop(c, x, y, s):
    c.rect(x - 22 * s, y - 18 * s, x + 22 * s, y + 18 * s, (250, 230, 200), out=INK, w=2)
    c.poly([(x - 26 * s, y - 18 * s), (x + 26 * s, y - 18 * s), (x + 20 * s, y - 30 * s), (x - 20 * s, y - 30 * s)], RED)
    c.rect(x - 6 * s, y, x + 6 * s, y + 18 * s, INK)

def scene_fact(c, t):
    c.rect(110, 840, 860, 1350, (18, 30, 48), r=26, out=YEL, w=4)
    c.text(480, 885, "FUN FACT", 44, fill=YEL, sw=6)
    if t > N_1972: c.text(480, 970, "1972 · BERLIN", 52 * pop(t, N_1972), fill=WHT, sw=6)
    if t > N_ZOO:
        p = pop(t, N_ZOO)
        c.text(480, 1040, "BAHNHOF ZOO: DÖNER IM BROT", 26 * p, fill=(120, 200, 255), sw=4)
        c.text(480, 1085, "(KADIR NURMAN – SO DIE LEGENDE)", 19 * p, fill=WHT, sw=0)
    if t > N_UMS and t < N_2013:
        stamp(c, t, N_UMS, "UMSTRITTEN!", 480, 1200, 60, RED)
    if t > N_MEHR and t < N_2013:
        for k in range(3):
            bubble_txt(c, 230 + k * 250, 1300, "ICH!" if k != 1 else "NEIN, ICH!", 22)
    if t > N_2013:
        neon(c, 480, 1125, "2013 IN DEUTSCHLAND:", WHT, 24, pop(t, N_2013))
        if t > N_16:
            n = int(45 * ease(pr(t, N_16, N_16 + 1.2)))
            for k in range(n):
                shop(c, 170 + (k % 15) * 44, 1180 + (k // 15) * 34, .6)
            neon(c, 480, 1285, "≈ 16.000 DÖNERLÄDEN", YEL, 28, pop(t, N_16))

def scene_s6(c, t):
    c.rect(170, 900, 790, 1330, (220, 190, 150), r=30, out=INK, w=4)
    if t < S6_SCHN:
        meat_roll(c, 480, 1110, 420, 50, MEATC, None)
        neon(c, 480, 960, "5 MIN RUHEN", WHT, 26, pop(t, S[5] + .3))
        return
    n = int(16 * ease(pr(t, S6_SCHN, S6_SCHN + 1.5)))
    left = 420 * (1 - n / 16)
    if left > 10: meat_roll(c, 270 + left / 2, 1010, left, 50, MEATC, None, spiral=False)
    stolen = 3 if t > S6_CEM else 0
    for k in range(stolen, n):
        strip(c, 250 + (k % 6) * 90, 1130 + (k // 6) * 60, 1.0, MEATC, .3)
    hand(c, 270 + left + 20, 1290, .3)
    c.line([(270 + left + 20, 1290), (270 + left + 10, 1040)], STEEL, 10)
    if t > S6_CEM:
        y = 1000 + 30 * math.sin(t * 5)
        hand(c, 820, y + 40, -.6, "cem"); strip(c, 790, y, 1.0, MEATC, 1.2)
        neon(c, 620, 870, "CEM HAT GENASCHT: 3", RED, 22, pop(t, S6_CEM))

def pan(c, x, y, r, brown=0.0, t=0.0):
    c.line([(x + r, y), (x + r + 220, y + 60)], (50, 50, 56), 30)
    c.circ(x, y, r + 12, (60, 62, 70), INK, 4); c.circ(x, y, r, (34, 34, 40))
    col = tuple(int(a + (b - a) * brown) for a, b in zip(MEATC, MEATB))
    for k in range(12):
        strip(c, x - r * .6 + (k % 4) * r * .4, y - r * .5 + (k // 4) * r * .5, .9, col, .4 * ((k % 3) - 1))
    for k in range(8):
        a = t * 3 + k
        c.circ(x + math.cos(a * 1.7) * r * .7, y + math.sin(a * 1.3) * r * .7, 3, (255, 240, 200))

def scene_s7(c, t):
    brown = ease(pr(t, S7_PF, S7_BRAUN + .8))
    pan(c, 420, 1130, 190, brown, t)
    hand(c, 700 + 20 * math.sin(t * 6), 1240, -.4)
    timer(c, 720, 920, "2–3 MIN", YEL)
    if t > S7_BRAUN: neon(c, 720, 1020, "KANTEN BRAUN!", ORG, 24, pop(t, S7_BRAUN))

def scene_chem(c, t):
    c.rect(110, 840, 860, 1350, (20, 22, 34), r=26, out=(120, 200, 255), w=4)
    c.text(480, 885, "DIE CHEMIE", 44, fill=(120, 200, 255), sw=6)
    if t > P_MAI: c.text(480, 945, "MAILLARD-REAKTION", 38 * pop(t, P_MAI), fill=ORG, sw=6)
    # thermometer scale 0..200
    x0, y0, y1 = 220, 1320, 1020
    c.rect(x0 - 18, y1, x0 + 18, y0, WHT, r=18, out=INK, w=3)
    def ty(v): return y0 - (y0 - y1) * v / 200
    for v in (0, 70, 140, 200):
        c.line([(x0 + 22, ty(v)), (x0 + 40, ty(v))], WHT, 3)
        c.text(x0 - 60, ty(v), f"{v}°", 18, fill=WHT, sw=0)
    lvl = 0
    if t > P_140: lvl = 140 * ease(pr(t, P_140, P_140 + .8))
    if t > P_OFEN: lvl = 140 - 70 * ease(pr(t, P_OFEN, P_OFEN + .8))
    if t > P_DESH: lvl = 70 + 110 * ease(pr(t, P_DESH, P_DESH + .8))
    if lvl > 0: c.rect(x0 - 10, ty(lvl), x0 + 10, y0 - 6, RED, r=10)
    if t > P_140:
        c.line([(x0 + 40, ty(140)), (420, ty(140))], ORG, 3)
        neon(c, 540, ty(140), "AB ≈ 140 °C: RÖSTEN", ORG, 20, pop(t, P_140))
    chip(c, 560, 1005, "EIWEISS + ZUCKER", WHT, t, P_EI, 22)
    chip(c, 560, 1055, "→ HUNDERTE AROMASTOFFE", YEL, t, P_ARO, 20)
    if t > P_OFEN:
        c.line([(x0 + 40, ty(70)), (420, ty(70))], (120, 200, 255), 3)
        neon(c, 560, ty(70), "OFEN, INNEN: ≈ 70 °C", (120, 200, 255), 20, pop(t, P_OFEN))
    if t > P_DESH: neon(c, 560, 1310, "PFANNE = RÖSTAROMEN", GRN, 24, pop(t, P_DESH))

def scene_s8(c, t):
    n = sum(1 for x in (L_SO1, L_FL, L_SAL, L_TOM, L_GUR, L_SO2) if t >= x)
    doener(c, 480, 1110, 1.3, n)
    names = ["SOSSE", "FLEISCH", "SALAT", "TOMATE", "GURKE", "NOCHMAL SOSSE"]
    if n: neon(c, 480, 900, names[n - 1], YEL, 28, 1.0)
    if t < S8_FERTIG: hand(c, 700 + 30 * math.sin(t * 4), 1000, -.5)
    if t > S8_FERTIG: stamp(c, t, S8_FERTIG, "FERTIG!", 480, 1250, 80, GRN)

def bar(c, y, frac, col, lab, rest_lab=None, p=1.0):
    x0, x1 = 160, 800
    c.rect(x0, y - 30, x1, y + 30, (50, 50, 60), r=14, out=WHT, w=3)
    xe = x0 + (x1 - x0) * frac * p
    c.rect(x0, y - 30, xe, y + 30, col, r=14)
    c.text((x0 + xe) / 2, y, lab, 22, fill=WHT, sw=4)
    if rest_lab and p > .95: c.text((xe + x1) / 2, y, rest_lab, 18, fill=WHT, sw=3)

def scene_echt(c, t):
    c.rect(110, 840, 860, 1350, (34, 20, 24), r=26, out=RED, w=4)
    c.text(480, 885, "ECHTER DÖNER?", 44, fill=WHT, sw=6)
    c.text(480, 935, "LEITSÄTZE FÜR FLEISCH", 20, fill=(200, 200, 205), sw=0)
    if t > O_60:
        c.text(480, 990, "DÖNER KEBAB:", 24, fill=WHT, sw=0)
        bar(c, 1040, .6, ORG, "MAX. 60 % HACK", "SCHEIBEN" if t > O_REST else None, ease(pr(t, O_60, O_60 + .8)))
    if t > O_100:
        c.text(480, 1115, "UNSERER:", 24, fill=WHT, sw=0)
        bar(c, 1165, 1.0, RED, "100 % HACK", None, ease(pr(t, O_100, O_100 + .8)))
    if t > O_STRENG and t < O_SOND:
        stamp(c, t, O_STRENG, "KEIN DÖNER KEBAB", 480, 1240, 46, RED)
    if t > O_SOND:
        p = pop(t, O_SOND)
        c.text(480, 1250, "= HACKFLEISCH-DREHSPIESS", 30 * p, fill=YEL, sw=5)
        if t > O_NUR: c.text(480, 1305, "(NUR OHNE SPIESS)", 24 * pop(t, O_NUR), fill=WHT, sw=4)

def scene_title(c, t):
    p = pop(t, T_HEUTE)
    c.text(480, 960, "BACKPAPIER-DÖNER", 62 * p, fill=ORG, sw=8)
    if t > T_VIRAL: neon(c, 480, 1050, "VIRALER TIKTOK-TREND", (255, 80, 160), 28, pop(t, T_VIRAL))
    doener(c, 480, 1230, .9 * p, 6)

def scene(c, t):
    if t < T_LIST: return scene_title(c, t)
    if t < S[0]: return ingredients_scene(c, t)
    if t < S[1]: return scene_s1(c, t)
    if t < S[2]: return scene_s2(c, t)
    if t < S[3]: return scene_s3(c, t)
    if t < S[4]: return scene_s4(c, t)
    if t < N0: return scene_s5(c, t)
    if t < S[5]: return scene_fact(c, t)
    if t < S[6]: return scene_s6(c, t)
    if t < P0: return scene_s7(c, t)
    if t < S[7]: return scene_chem(c, t)
    if t < O0: return scene_s8(c, t)
    return scene_echt(c, t)

# ---------------- front view (hook, intro, outro) ----------------
def hook(c, t, end=False):
    kitchen_front(c, t)
    standing(c, 330, 1400, 1.0, "ali")
    standing(c, 640, 1400, 1.0, "cem")
    p = 1.0 if end else pop(t, 0.05, .4)
    c.text(480, 250, "DÖNER OHNE", 84 * p, fill=WHT, sw=8)
    c.text(480, 350, "DREHSPIESS?", 84 * p, fill=ORG, sw=8)
    if end:
        neon(c, 480, 470, "WAS KOCHEN WIR ALS NÄCHSTES?", YEL, 28, 1.0)
        return
    if HOOK_KLAR < t < HOOK_CEM: bubble_txt(c, 330, 690, "KLAR!", 50)
    if HOOK_CEM < t < HOOK_PRICE: bubble_txt(c, 560, 690, "BRUDER, WEISST DU WAS DÖNER KOSTET?", 24)
    if t > HOOK_PRICE:
        p = pop(t, HOOK_PRICE)
        price_tag(c, 480, 500, "Ø 7,56 €", p)
        if p > .9: neon(c, 480, 600, "IM SCHNITT · LAUT DÖNERATLAS", WHT, 20, 1.0)

def intro(c, t):
    kitchen_front(c, t)
    standing(c, 330, 1400, 1.0, "ali")
    neon(c, 330, 520, "ALI", ALIJ, 60, pop(t, HOOK_END))
    if t > T_CEM:
        standing(c, 640, 1400, 1.0, "cem")
        neon(c, 640, 520, "CEM", LBLC["cem"], 60, pop(t, T_CEM))
    if t > T_HEUTE:
        p = pop(t, T_HEUTE)
        c.rect(150, 200, 810, 420, PANEL, r=26, out=ORG, w=5)
        c.text(480, 260, "HEUTE:", 36 * p, fill=WHT, sw=0)
        c.text(480, 330, "BACKPAPIER-DÖNER", 50 * p, fill=ORG, sw=6)
        if t > T_VIRAL: c.text(480, 390, "DER VIRALE TREND", 24 * pop(t, T_VIRAL), fill=(255, 120, 180), sw=0)

def outro(c, t):
    kitchen_front(c, t)
    standing(c, 330, 1400, 1.0, "ali")
    standing(c, 640, 1400, 1.0, "cem")
    doener(c, 485, 1330, .45, 6)
    if t < JETZT: neon(c, 480, 250, "ZUM GLÜCK: SCHMECKT!", GRN, 34, pop(t, ZG))
    if Z_CEM <= t < Z_ALI: bubble_txt(c, 600, 640, "BRUDER, UND WAS HAT'S GEKOSTET?", 28)
    if Z_ALI <= t < Z_HALB:
        bubble_txt(c, 380, 640, "≈ 5 € PRO STÜCK", 32)
        c.text(480, 400, "GROB GERECHNET", 26, fill=INK, sw=0)
    if Z_HALB <= t < JETZT: bubble_txt(c, 400, 640, "ABER DU HAST DIE HÄLFTE GEGESSEN.", 26)
    if t >= JETZT:
        p = pop(t, JETZT)
        c.rect(130, 200, 830, 720, PANEL, r=30, out=YEL, w=5)
        c.text(480, 280, "UND JETZT IHR", 60 * p, fill=YEL, sw=6)
        c.text(480, 380, "WAS SOLLEN ALI & CEM", 32 * p, fill=WHT, sw=0)
        c.text(480, 430, "ALS NÄCHSTES KOCHEN?", 32 * p, fill=WHT, sw=0)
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
    ev = [("whoosh", HOOK_END), ("whoosh", T_LINKS), ("whoosh", ZG), ("ding", HOOK_KLAR, 1320, .3), ("thud", HOOK_PRICE, .5)]
    ev += [("ding", x, 1100, .25) for x in ING_T]
    ev += [("whoosh", s) for s in S] + [("ding", s + .1, 880, .3) for s in S]
    ev += [("whoosh", P0), ("whoosh", N0), ("whoosh", O0), ("whoosh", JETZT)]
    ev += [("ding", x, 1320, .25) for x in (S1_KNET, S3_MM, S4_DREI, S5_70, N_1972, N_16, P_MAI, P_140, P_ARO, P_DESH, O_60, O_100)]
    ev += [("noise", S7_PF, P0 - .2, .04, 8)]
    ev += [("thud", S4_KEINE, .5), ("snap", S4_CEM, .5), ("thud", N_UMS, .5), ("thud", O_STRENG, .5), ("thud", S8_FERTIG, .7),
           ("ding", S1_NEIN, 660, .3), ("snap", S6_CEM, .4), ("snap", S2_CEM, .3), ("ding", Z_CEM, 660, .3), ("ding", Z_ALI, 990, .3)]
    return ev
