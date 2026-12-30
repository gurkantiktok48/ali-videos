"""Was waere, wenn ... Ali & Cem feiern Silvester 8x hintereinander (Zeitzonen-Jagd).
Format: Was waere, wenn (Zeitleiste). Oben Uhr bei uns + Zaehler, Mitte Szene des Ortes, unten Weltkarte mit Mitternachtslinie."""
import math, random, json
from kit4 import *
from PIL import Image, ImageDraw
from safecap import caption_safe
from c5 import Words, standing, ALIJ, CEMJ, LBLC, SKINC

WORDS = "silv_w.tsv"
R = []          # keine Runden -> vprep kopiert die Stimme 1:1
GAP = 0.0
PRE = 0.0
_W = Words(WORDS)
f = _W.find
def fx(p, a=0.0): return _W.find(p, a, exact=True)

PANEL = (16, 18, 36); GOLD = (255, 200, 60); PINK = (255, 90, 170); CYAN = (90, 220, 255); PURP = (170, 110, 255)
SKY1 = (8, 10, 34); SKY2 = (44, 22, 74)
FW_COLS = [GOLD, PINK, CYAN, GRN, (255, 120, 60), PURP, WHT]

# ---------------- timeline ----------------
HOOK_END = f("Das ist Ali")
HOOK_EASY = f("Easy"); HOOK_CEM = f("Cem sagt")
T_CEM = f("Und das ist Cem")
T_MORGEN = f("Morgen ist")
T_OBEN = f("Oben seht")
T_UNTEN = f("unten die", T_OBEN)
S, a = [], T_OBEN
for k in range(8):
    a = f("Stopp", a + .05); S.append(a)
CD = []   # (drei, zwei, eins_start, eins_end)
for k in range(8):
    d = fx("Drei", S[k]); z = fx("Zwei", d); e = fx("Eins", z); ee = _W.find("Eins", z, end=True, exact=True)
    CD.append((d, z, e, ee))
NY = [c[3] + .05 for c in CD]           # Neujahr-Moment je Stopp
FRUEH = f("frühstückt", S[0])
P0 = f("Und hier kommt"); P_HAW = f("Hawaii", P0); P_TAG = f("ganzen Tag", P0); P_1994 = f("Kiribati", P0)
P_UEB = f("übersprungen", P0)
S2_SCHLECHT = f("schlecht", S[1])
S3_GLOCKE = f("Glocke", S[2]); S3_108 = f("Begierden", S[2])
N0 = f("Fun Fact"); N_SAMOA = f("Samoa", N0); N_SPRUNG = f("gesprungen", N0); N_DO = f("Donnerstag", N0)
S4_SOFA = f("Sofa", S[3])
O0 = f("Und jetzt die Frage"); O_ERDE = f("Äquator", O0); O_JET = f("Passagierjet", O0); O_DOPP = f("doppelt", O0)
TR0 = f("Aber es gibt"); TR_START = f("startete", TR0); TR_LAND = f("landete", TR0); TR_ZWEI = f("zweimal", TR0)
S5_KUGEL = f("Kugel", S[4]); S5_FRUEH = f("Frühstück", S[4])
S8_VOEGEL = f("Seevögel", S[7]); S8_TROTZ = f("trotzdem", S[7])
FIN = f("Silvester Nummer acht")
ZG = f("Zum Glück"); Z_CEM = f("Cem sagt", ZG); Z_ALI = f("Ali sagt", ZG)
JETZT = f("Und jetzt ihr", ZG); J_SCHREIBT = f("Schreibt", JETZT)
END_START = f("Und deswegen fragt")
AUDIO_LEN = _W.w[-1][3] + 1.2
VID_LEN = AUDIO_LEN
CAPS = _W.caps(END_START)

# stops: name, sub, MEZ-time minutes from 31.12. 00:00, lon, lat
STOPS = [("KIRITIMATI", "UTC+14 · WEIHNACHTSINSEL", 11 * 60, -157.4, 1.9),
         ("SYDNEY", "UTC+11", 14 * 60, 151.2, -33.9),
         ("TOKIO", "UTC+9", 16 * 60, 139.7, 35.7),
         ("DEUTSCHLAND", "UTC+1", 24 * 60, 10.0, 51.0),
         ("NEW YORK", "UTC−5", 30 * 60, -74.0, 40.7),
         ("HAWAII", "UTC−10", 35 * 60, -157.9, 21.3),
         ("AMERIKANISCH-SAMOA", "UTC−11", 36 * 60, -170.7, -14.3),
         ("BAKER ISLAND", "UTC−12 · UNBEWOHNT", 37 * 60, -176.5, 0.2)]

def stop_idx(t): return sum(1 for s in S if t >= s) - 1
HOLD = 2.4
SE = [S[0]] + [max(S[k], NY[k - 1] + HOLD) for k in range(1, 8)]   # effective scene starts
def scene_idx(t): return sum(1 for s in SE if t >= s) - 1
def done_count(t): return sum(1 for n in NY if t >= n)

def pop(t, t0, d=.35): return back(pr(t, t0, t0 + d))
def mix(a, b, u): return tuple(int(x + (y - x) * cl(u)) for x, y in zip(a, b))

# ---------------- background ----------------
BG = Image.new("RGB", (W * K, H * K)); _d = ImageDraw.Draw(BG)
for y in range(H * K):
    u = y / (H * K)
    _d.line([(0, y), (W * K, y)], fill=mix(SKY1, SKY2, u * 1.3))
_rr = random.Random(3)
STARS = [(_rr.random() * 1080, _rr.random() * 1000, _rr.random() * 2.2 + .8, _rr.random() * 6) for _ in range(140)]

def stars(c, t):
    for x, y, r, ph in STARS:
        b = .55 + .45 * math.sin(t * 2 + ph)
        c.circ(x, y, r, mix(SKY1, WHT, b))

# ---------------- fireworks ----------------
def burst(c, x, y, t, t0, col, seed=0, r=150, n=26, rise=.55, x0=None):
    tau = t - t0
    if tau < 0 or tau > rise + 1.9: return
    sky = mix(SKY1, SKY2, y / 1500)
    if tau < rise:
        u = ease(tau / rise); xs = x0 if x0 is not None else x
        yy = 1000 + (y - 1000) * u; xx = xs + (x - xs) * u
        c.circ(xx, yy, 6, GOLD)
        for k in range(5): c.circ(xx - (x - xs) * .03 * k, yy + 14 * k, 4 - k * .6, mix(sky, GOLD, 1 - k / 5))
        return
    q = (tau - rise) / 1.9
    rad = r * ease(min(1, q * 1.6))
    fade = 1 - q ** 1.4
    rr = random.Random(seed)
    for k in range(n):
        a = k * 6.283 / n + rr.random() * .2
        dd = rad * (.85 + .3 * rr.random())
        px = x + math.cos(a) * dd; py = y + math.sin(a) * dd + 60 * q * q
        cc = mix(sky, col, fade)
        c.line([(x + math.cos(a) * dd * .7, y + math.sin(a) * dd * .7 + 50 * q * q), (px, py)], cc, max(1, 5 * fade))
        c.circ(px, py, 5 * fade + 1, mix(sky, WHT, fade * .8))
    if q < .15: c.circ(x, y, 40 * (1 - q / .15), WHT)

def show(c, t, t0, k, dur=9.0, n_b=7, ymax=760):
    """Several bursts after New-Year moment t0."""
    if t < t0 - .6 or t > t0 + dur: return
    rr = random.Random(k * 17 + 1)
    for j in range(n_b):
        st = t0 - .55 + j * dur / n_b * .8 + rr.random() * .4
        burst(c, 200 + rr.random() * 560, 430 + rr.random() * (ymax - 430), t, st, FW_COLS[(j + k) % len(FW_COLS)],
              seed=j + k * 9, r=110 + rr.random() * 90, x0=200 + rr.random() * 560)

# ---------------- characters ----------------
def party_hat(c, x, y, s=1.0, col=PINK):
    c.poly([(x - 30 * s, y), (x + 30 * s, y), (x, y - 80 * s)], col, INK, 3)
    for k in range(3): c.circ(x - 14 * s + k * 14 * s, y - 20 * s - k * 20 * s, 5 * s, GOLD)
    c.circ(x, y - 84 * s, 10 * s, GOLD)

def ali(c, x, y, s=.62, hat=True):
    standing(c, x, y, s, "ali")
    if hat: party_hat(c, x, y - 300 * s * 1.88, s * .9, PINK)

def cem(c, x, y, s=.62, hat=True, mood=""):
    standing(c, x, y, s, "cem")
    hy = y - 300 * s * 1.7
    if mood == "green":
        c.circ(x, hy + 10, 300 * s * .19 * .9, (150, 210, 120))
        c.circ(x - 300 * s * .07, hy + 4, 4, INK); c.circ(x + 300 * s * .07, hy + 4, 4, INK)
    if mood == "mug":
        c.rect(x + 80 * s, hy + 150 * s, x + 130 * s, hy + 210 * s, WHT, r=6, out=INK, w=2)
        for k in range(2): c.line([(x + 95 * s + k * 18, hy + 140 * s), (x + 100 * s + k * 18, hy + 110 * s)], WHT, 3)
    if hat: party_hat(c, x, y - 300 * s * 1.88, s * .9, CYAN)

def cem_sleeping(c, x, y, t):
    # sofa
    c.rect(x - 170, y - 120, x + 170, y, (150, 60, 70), r=26, out=INK, w=4)
    c.rect(x - 190, y - 90, x - 140, y + 10, (130, 50, 60), r=16, out=INK, w=3)
    c.rect(x + 140, y - 90, x + 190, y + 10, (130, 50, 60), r=16, out=INK, w=3)
    c.rect(x - 130, y - 120, x + 110, y - 70, CEMJ, r=20)
    c.circ(x + 125, y - 100, 34, SKINC, INK, 2)
    c.chord(x + 95, y - 140, x + 155, y - 100, 180, 360, (40, 30, 26))
    c.line([(x + 110, y - 98), (x + 124, y - 98)], INK, 3); c.line([(x + 132, y - 98), (x + 144, y - 98)], INK, 3)
    for k in range(3):
        ph = (t * .8 + k / 3) % 1
        c.text(x + 160 + ph * 60, y - 160 - ph * 120, "Z", 26 + k * 8, fill=mix(SKY2, WHT, 1 - ph), sw=4)

def bubble_txt(c, x, y, txt, size=34, w=None, tail=(0, 70)):
    w = w or (len(txt) * size * .62 + 70)
    bubble(c, x, y, w, size * 2.2, txt, size, tail=tail)

# ---------------- skylines (ground line y=1000) ----------------
GY = 975
def palm(c, x, y, h=220, s=1.0):
    c.line([(x, y), (x + 20 * s, y - h * .5), (x + 10 * s, y - h)], (90, 60, 40), 16 * s)
    for k in range(6):
        a = -2.8 + k * .5
        c.line([(x + 10 * s, y - h), (x + 10 * s + math.cos(a) * 110 * s, y - h + math.sin(a) * 50 * s + 40 * s)], (40, 120, 70), 12 * s)

def ground(c, col=(20, 24, 40)):
    c.rect(0, GY, 1080, 1100, col)

def sky_kiritimati(c, t):
    c.rect(0, GY - 30, 1080, 1100, (30, 70, 110))
    c.ell(-200, GY - 40, 1280, GY + 60, (200, 180, 120))
    palm(c, 170, GY - 10); palm(c, 800, GY - 5, 260, 1.1)
    c.poly([(580, GY - 10), (700, GY - 10), (640, GY - 80)], (120, 80, 50), INK, 3)
    c.rect(590, GY - 10, 690, GY + 30, (150, 110, 70), out=INK, w=3)

def sky_sydney(c, t):
    ground(c, (16, 30, 60))
    c.arc(80, GY - 260, 640, GY + 260, 180, 360, (90, 100, 130), 22)
    for k in range(9):
        x = 100 + k * 60; yy = GY - math.sqrt(max(0, 1 - ((x - 360) / 280) ** 2)) * 260
        c.line([(x, yy), (x, GY - 40)], (70, 80, 110), 5)
    c.rect(80, GY - 50, 640, GY - 36, (90, 100, 130))
    for k, (x, h) in enumerate(((700, 150), (760, 190), (820, 130))):
        c.poly([(x - 50, GY - 20), (x + 40, GY - 20), (x + 20, GY - 20 - h)], (235, 235, 240), INK, 3)
    c.rect(640, GY - 24, 880, GY, (200, 190, 170), out=INK, w=2)

def sky_tokio(c, t):
    ground(c, (24, 20, 36))
    for k, (x, h) in enumerate(((130, 180), (230, 260), (330, 200), (700, 240), (790, 170))):
        c.rect(x - 40, GY - h, x + 40, GY, (40, 44, 70), out=INK, w=2)
        for j in range(int(h / 40)): c.rect(x - 24, GY - h + 18 + j * 40, x - 8, GY - h + 30 + j * 40, GOLD if (j + k) % 3 else (60, 60, 90))
    # temple + bell
    c.poly([(400, GY - 210), (620, GY - 210), (580, GY - 260), (440, GY - 260)], (150, 40, 40), INK, 4)
    c.rect(430, GY - 210, 590, GY, (110, 30, 30), out=INK, w=3)
    sw = math.sin((t - S3_GLOCKE) * 6) * .25 if t > S3_GLOCKE else 0
    bx = 510 + math.sin(sw) * 20
    c.line([(510, GY - 200), (bx, GY - 150)], INK, 4)
    c.poly([(bx - 40, GY - 150), (bx + 40, GY - 150), (bx + 55, GY - 60), (bx - 55, GY - 60)], (190, 150, 60), INK, 3)
    if t > S3_GLOCKE:
        for k in range(3):
            ph = ((t - S3_GLOCKE) * 1.2 + k / 3) % 1
            c.arc(bx - 70 - ph * 90, GY - 170 - ph * 60, bx + 70 + ph * 90, GY - 40 + ph * 60, 200, 340, mix(SKY2, GOLD, 1 - ph), 4)

def sky_de(c, t):
    ground(c, (26, 26, 40))
    for k, x in enumerate((90, 260, 640, 800)):
        h = 150 + (k % 2) * 40
        c.rect(x - 70, GY - h, x + 70, GY, (70, 60, 80), out=INK, w=3)
        c.poly([(x - 85, GY - h), (x + 85, GY - h), (x, GY - h - 80)], (150, 50, 50), INK, 3)
        for j in range(2): c.rect(x - 40 + j * 50, GY - h + 30, x - 10 + j * 50, GY - h + 70, GOLD, out=INK, w=2)

def sky_ny(c, t):
    ground(c, (20, 20, 30))
    for k, (x, h) in enumerate(((110, 330), (200, 420), (290, 300), (660, 380), (760, 460), (850, 280))):
        c.rect(x - 45, GY - h, x + 45, GY, (36, 40, 62), out=INK, w=2)
        for j in range(int(h / 36)):
            for i in range(2): c.rect(x - 28 + i * 32, GY - h + 16 + j * 36, x - 14 + i * 32, GY - h + 28 + j * 36, GOLD if (i + j + k) % 4 else (50, 50, 80))
    # ball drop pole
    c.rect(470, GY - 520, 490, GY - 80, (120, 120, 140), out=INK, w=2)
    c.rect(400, GY - 80, 560, GY, (60, 60, 80), out=INK, w=3)
    d, z, e, ee = CD[4]
    u = ease(pr(t, d - 2.0, ee))
    by = GY - 500 + 380 * u
    c.circ(480, by, 44, mix((180, 200, 255), WHT, .5 + .5 * math.sin(t * 8)), INK, 3)
    for k in range(6): c.circ(480 + math.cos(k + t * 3) * 26, by + math.sin(k + t * 3) * 26, 6, CYAN)

def sky_hawaii(c, t):
    c.rect(0, GY - 20, 1080, 1100, (30, 70, 110))
    c.poly([(450, GY - 20), (620, GY - 300), (680, GY - 300), (900, GY - 20)], (70, 50, 50), INK, 4)
    c.poly([(620, GY - 300), (680, GY - 300), (665, GY - 250), (635, GY - 250)], (255, 110, 40))
    palm(c, 180, GY - 10, 240)
    c.ell(-100, GY - 30, 600, GY + 50, (200, 180, 120))

def sky_samoa(c, t):
    c.rect(0, GY - 20, 1080, 1100, (30, 70, 110))
    c.ell(80, GY - 180, 700, GY + 120, (40, 90, 60), INK, 3)
    c.ell(500, GY - 120, 960, GY + 120, (50, 110, 70), INK, 3)
    c.rect(160, GY - 230, 240, GY - 120, WHT, out=INK, w=3)
    c.poly([(150, GY - 230), (250, GY - 230), (200, GY - 290)], (180, 60, 60), INK, 3)
    c.line([(200, GY - 290), (200, GY - 330)], INK, 4); c.line([(185, GY - 315), (215, GY - 315)], INK, 4)
    palm(c, 820, GY - 40, 200)

def birds(c, t, n=40, y0=430, y1=820):
    rr = random.Random(9)
    for k in range(n):
        x = (rr.random() * 1100 + t * (30 + rr.random() * 40)) % 1100 - 10
        y = y0 + rr.random() * (y1 - y0) + 10 * math.sin(t * 2 + k)
        fl = 10 * math.sin(t * 9 + k)
        c.line([(x - 16, y - fl), (x, y), (x + 16, y - fl)], (210, 210, 225), 3)

def sky_baker(c, t):
    c.rect(0, GY - 20, 1080, 1100, (30, 70, 110))
    c.ell(60, GY - 50, 1020, GY + 40, (210, 195, 140), INK, 3)
    for k in range(10): c.ell(120 + k * 85, GY - 40, 160 + k * 85, GY - 20, (230, 230, 230))
    c.rect(700, GY - 140, 712, GY - 30, (120, 100, 80))
    c.poly([(712, GY - 140), (800, GY - 120), (712, GY - 100)], (200, 60, 60), INK, 2)
    if t > S8_VOEGEL - .5: birds(c, t, 46)

SKY_FN = [sky_kiritimati, sky_sydney, sky_tokio, sky_de, sky_ny, sky_hawaii, sky_samoa, sky_baker]

# ---------------- top bar ----------------
def clock_minutes(t):
    """Displayed MEZ minutes since 31.12. 00:00 (follows the scene stop)."""
    k = scene_idx(t)
    if k < 0: return STOPS[0][2] - 60
    if t >= NY[k]: return STOPS[k][2]
    tgt = STOPS[k][2] - 1
    if k == 0: return tgt
    a0 = SE[k]
    return STOPS[k - 1][2] + (tgt - STOPS[k - 1][2]) * ease(pr(t, a0, a0 + 1.0))

def topbar(c, t):
    c.rect(110, 150, 860, 330, PANEL, r=24, out=GOLD, w=4)
    m = clock_minutes(t)
    k = scene_idx(t)
    sec = None
    if k >= 0 and CD[k][0] - .2 <= t < NY[k]:
        sec = 57 + sum(1 for x in CD[k][:3] if t >= x)   # 57..60
    mm = int(m); day = "31.12." if mm < 24 * 60 else "01.01."
    hh = (mm // 60) % 24; mi = mm % 60
    txt = f"{hh:02d}:{mi:02d}"
    c.text(300, 180, "BEI UNS (MEZ)", 22, fill=GOLD, sw=0)
    c.d.text((300 * K, 250 * K), txt, font=MFont(84 * K), fill=WHT, anchor="mm")
    if sec is not None and sec < 60:
        c.d.text((300 * K, 305 * K), f"…{sec:02d} SEK", font=MFont(24 * K), fill=PINK, anchor="mm")
    else:
        c.text(300, 305, day + (" 2026" if day == "31.12." else " 2027"), 22, fill=(200, 200, 215), sw=0)
    c.line([(490, 170), (490, 310)], (60, 60, 90), 3)
    n = done_count(t)
    c.text(675, 182, "SILVESTER-ZÄHLER", 22, fill=GOLD, sw=0)
    c.d.text((675 * K, 240 * K), f"{n} / 8", font=MFont(64 * K), fill=GOLD if n else WHT, anchor="mm")
    for j in range(8):
        x = 535 + j * 40; y = 297
        on = j < n
        p = pop(t, NY[j]) if on else 1
        c.circ(x, y, 14 * (p if on else 1), GOLD if on else (50, 50, 80), INK, 2)

# ---------------- world map ----------------
MX0, MX1, MLAT0, MLAT1 = 110, 860, 78, -58
MY0 = 1032
MSC = (MX1 - MX0) / 360
MY1 = MY0 + (MLAT0 - MLAT1) * MSC
def mxy(lon, lat): return MX0 + (lon + 180) * MSC, MY0 + (MLAT0 - lat) * MSC

LAND = json.load(open("welt_land.json"))
MAPIMG = Image.new("RGB", (W * K, H * K), (0, 0, 0))
_mc = C(MAPIMG)
_mc.rect(MX0 - 8, MY0 - 44, MX1 + 8, MY1 + 8, (10, 24, 48), r=18, out=CYAN, w=3)
for poly in LAND:
    pts = [mxy(x, max(MLAT1 - 2, min(MLAT0 + 2, y))) for x, y in poly]
    _mc.poly(pts, (46, 92, 70))
MAPBOX = (int((MX0 - 12) * K), int((MY0 - 48) * K), int((MX1 + 12) * K), int((MY1 + 12) * K))
MAPCROP = MAPIMG.crop(MAPBOX)

def midnight_lon(t):
    k = scene_idx(t)
    if k < 0: return None
    lon_k = STOPS[k][3]
    if k == 0: return lon_k
    prev = STOPS[k - 1][3]
    if k == 1: prev = 180.0   # Kiritimati gehoert zur +14-Seite
    u = ease(pr(t, SE[k], SE[k] + 1.2))
    return prev + (lon_k - prev) * u

def worldmap(img, c, t):
    img.paste(MAPCROP, MAPBOX[:2])
    c.text(MX0 + 8, MY0 - 22, "MITTERNACHTSLINIE", 20, fill=CYAN, sw=0, anchor="lm")
    c.text(MX1 - 8, MY0 - 22, "DATUMSGRENZE ┆", 18, fill=(200, 200, 215), sw=0, anchor="rm")
    # date line (edges)
    for y in range(int(MY0), int(MY1), 16):
        c.line([(MX0 + 2, y), (MX0 + 2, y + 8)], WHT, 3); c.line([(MX1 - 2, y), (MX1 - 2, y + 8)], WHT, 3)
    L = midnight_lon(t)
    k = scene_idx(t)
    if L is not None:
        x = mxy(L, 0)[0]
        if k == 0:
            # only Kiritimati in the new year: tiny gold strip around it
            if t >= NY[0]:
                c.rect(mxy(-158, 0)[0] - 6, MY0, mxy(-150, 0)[0], MY1, mix((10, 24, 48), GOLD, .35))
        else:
            # new-year area: from midnight line east to the date line, plus Kiritimati strip
            for xx in range(int(x), int(MX1) - 2, 6):
                c.line([(xx, MY0), (xx, MY1)], mix((10, 24, 48), GOLD, .22), 1.2)
            c.rect(mxy(-158, 0)[0] - 6, MY0, mxy(-150, 0)[0], MY1, mix((10, 24, 48), GOLD, .35))
        c.line([(x, MY0 - 4), (x, MY1 + 4)], PINK, 5)
        c.text(x, MY1 - 16, "00:00", 18, fill=PINK, sw=4)
        # plane
        sx, sy = mxy(STOPS[k][3], STOPS[k][4])
        if k > 0:
            px, py = mxy(STOPS[k - 1][3], STOPS[k - 1][4])
            u = ease(pr(t, SE[k], SE[k] + 1.2))
            if k == 1:  # wrap from left edge to right
                ax = px + (MX0 - px) * min(1, u * 2) if u < .5 else MX1 + (sx - MX1) * (u - .5) * 2
                ay = py + (sy - py) * u
            else:
                ax, ay = px + (sx - px) * u, py + (sy - py) * u
        else:
            ax, ay = sx, sy
        plane(c, ax, ay - 18, 1.0)
    for j, st in enumerate(STOPS):
        x, y = mxy(st[3], st[4])
        if t >= NY[j]: c.circ(x, y, 9, GOLD, INK, 2)
        elif j == k: c.circ(x, y, 9 + 3 * math.sin(t * 8), PINK, INK, 2)
        else: c.circ(x, y, 6, (140, 150, 170), INK, 1)

def plane(c, x, y, s=1.0, col=WHT):
    c.ell(x - 26 * s, y - 7 * s, x + 26 * s, y + 7 * s, col, INK, 2)
    c.poly([(x - 4 * s, y), (x + 8 * s, y), (x - 10 * s, y + 22 * s)], col, INK, 2)
    c.poly([(x - 4 * s, y), (x + 8 * s, y), (x - 10 * s, y - 22 * s)], col, INK, 2)
    c.poly([(x + 18 * s, y), (x + 26 * s, y), (x + 30 * s, y - 14 * s)], col, INK, 2)

# ---------------- big countdown + labels ----------------
def countdown(c, t, k):
    d, z, e, ee = CD[k]
    for tt, nm in ((d, "3"), (z, "2"), (e, "1")):
        nxt = {d: z, z: e, e: ee + .1}[tt]
        if tt <= t < nxt + .05:
            p = pop(t, tt, .2)
            c.circ(480, 600, 150 * p, mix(SKY2, PINK, .35), WHT, 6)
            c.text(480, 600, nm, 190 * p, fill=WHT, sw=8)
    if t >= NY[k]:
        p = pop(t, NY[k], .3)
        if t < NY[k] + 3.2:
            c.text(480, 505, "FROHES NEUES", 62 * p, fill=GOLD, sw=8)
            c.text(480, 595, "2027!", 104 * p, fill=WHT, sw=8)

def stop_label(c, t, k):
    p = pop(t, SE[k])
    name, sub = STOPS[k][0], STOPS[k][1]
    sz = 46 if len(name) < 14 else 34
    c.rect(130, 352, 830, 452, PANEL, r=20, out=PINK, w=4)
    c.text(480, 382, f"STOPP {k + 1}: {name}", sz * p, fill=WHT, sw=0)
    c.text(480, 428, sub, 22 * p, fill=CYAN, sw=0)

# ---------------- fact cards (middle area 360..1000) ----------------
def card(c, title, col):
    c.rect(120, 360, 840, 975, (14, 18, 40), r=26, out=col, w=4)
    c.text(480, 405, title, 40, fill=col, sw=6)

def chip(c, x, y, txt, col, t, t0, size=26):
    if t < t0: return
    neon(c, x, y, txt, col, size if len(txt) < 22 else size * .8, pop(t, t0, .3))

def fact_kiribati(c, t):
    card(c, "DER VERRÜCKTE TEIL", GOLD)
    # mini map: Hawaii above Kiritimati, date line zig-zag
    x0 = 480
    zig = [(300, 470), (300, 600), (560, 650), (560, 830), (300, 880), (300, 960)]
    q = ease(pr(t, P_1994, P_1994 + 1.5))
    for i in range(len(zig) - 1):
        a, b = zig[i], zig[i + 1]
        if i in (1, 2, 3):
            a = (300 + (a[0] - 300) * q, a[1]); b = (300 + (b[0] - 300) * q, b[1])
        c.line([a, b], WHT, 5)
    c.text(250, 470, "DATUMS-", 18, fill=WHT, sw=0); c.text(250, 492, "GRENZE", 18, fill=WHT, sw=0)
    c.circ(430, 540, 20, (60, 120, 80), INK, 3); c.text(430, 500, "HAWAII", 24, fill=WHT, sw=4)
    c.circ(430, 760, 16, (60, 120, 80), INK, 3); c.text(430, 720, "KIRITIMATI", 24, fill=WHT, sw=4)
    c.line([(430, 565), (430, 735)], (120, 130, 160), 3)
    if t > P_HAW: chip(c, 690, 540, "31.12. 00:00", CYAN, t, P_HAW, 24)
    if t > P_HAW: chip(c, 690, 760, "01.01. 00:00", GOLD, t, P_HAW + .4, 24)
    chip(c, 480, 650, "GLEICHE LÄNGE · 1 TAG UNTERSCHIED", PINK, t, P_TAG, 22)
    chip(c, 480, 850, "KIRIBATI 1994: GRENZE VERSCHOBEN", GOLD, t, P_1994, 22)
    if t > P_UEB:
        p = pop(t, P_UEB)
        c.rect(290, 893, 670, 963, RED, r=14, out=WHT, w=3)
        c.text(480, 928, "31.12.1994 ÜBERSPRUNGEN", 24 * p, fill=WHT, sw=0)

def fact_samoa(c, t):
    card(c, "FUN FACT: SAMOA", CYAN)
    c.text(480, 460, "DEZEMBER 2011", 34, fill=WHT, sw=4)
    days = ["MO", "DI", "MI", "DO", "FR", "SA", "SO"]
    # Dec 2011: 26 Mo .. 31 Sa, 1 So
    nums = [26, 27, 28, 29, 30, 31, 1]
    for i, (dn, nm) in enumerate(zip(days, nums)):
        x = 175 + i * 102; y = 590
        hit = nm == 30
        c.rect(x - 44, y - 60, x + 44, y + 60, (60, 30, 40) if hit and t > N_SAMOA else (34, 40, 70), r=12, out=WHT, w=2)
        c.text(x, y - 34, dn, 22, fill=(200, 200, 215), sw=0)
        c.text(x, y + 14, str(nm), 40, fill=WHT, sw=0)
        if hit and t > N_SAMOA:
            q = ease(pr(t, N_SAMOA, N_SAMOA + .6))
            c.line([(x - 44, y - 60), (x - 44 + 88 * q, y - 60 + 120 * q)], RED, 8)
            c.line([(x + 44, y - 60), (x + 44 - 88 * q, y - 60 + 120 * q)], RED, 8)
    chip(c, 480, 720, "HEUTE VOR 15 JAHREN", GOLD, t, N0 + .6, 26)
    chip(c, 480, 800, "UTC−11 → UTC+13", CYAN, t, N_SPRUNG, 26)
    chip(c, 480, 880, "DO 29. → SA 31.", PINK, t, N_DO, 30)

def fact_speed(c, t):
    card(c, "KANN ALI MITHALTEN?", PINK)
    # rotating earth
    ex, ey, er = 300, 680, 150
    c.circ(ex, ey, er, (30, 70, 140), INK, 4)
    rot = t * .6
    for k in range(5):
        a = rot + k * 1.26
        xx = ex + math.cos(a) * er * .8
        if math.sin(a) > -0.2: c.ell(xx - 30 * abs(math.sin(a)), ey - 50 + k * 18, xx + 30 * abs(math.sin(a)), ey + 10 + k * 14, (46, 120, 80))
    c.arc(ex - er - 30, ey - er - 30, ex + er + 30, ey + er + 30, 200, 330, GOLD, 6)
    c.poly([(ex + 140, ey - 150), (ex + 170, ey - 120), (ex + 125, ey - 112)], GOLD)
    if t > O_ERDE: neon(c, 300, 862, "1.670 KM/H", GOLD, 32, pop(t, O_ERDE))
    # bars
    bx = 520
    for i, (lab, v, col, t0) in enumerate((("MITTERNACHT", 1670, GOLD, O_ERDE), ("JET", 900, CYAN, O_JET))):
        if t < t0: continue
        q = ease(pr(t, t0, t0 + 1))
        y = 560 + i * 150
        c.text(bx, y - 40, lab, 22, fill=col, sw=0, anchor="lm")
        c.rect(bx, y - 18, bx + 300 * v / 1670 * q, y + 18, col, r=10)
    if t > O_JET:
        neon(c, 660, 790, "≈ 900 KM/H", CYAN, 28, pop(t, O_JET))
        plane(c, 520 + 280 * (((t - O_JET) * .15) % 1), 790 - 60, 1.4)
    chip(c, 480, 930, "MITTERNACHT ≈ 1,9× SCHNELLER", PINK, t, O_DOPP, 24)

def fact_trick(c, t):
    card(c, "DER ECHTE TRICK", GRN)
    c.text(480, 470, "AUCKLAND → HONOLULU", 30, fill=WHT, sw=4)
    u = ease(pr(t, TR_START, TR_LAND + 1.0))
    # arc
    p0, p1 = (220, 760), (740, 760)
    pts = [(p0[0] + (p1[0] - p0[0]) * s, 760 - math.sin(s * math.pi) * 170) for s in [i / 30 for i in range(31)]]
    c.line(pts, (90, 100, 140), 4)
    s = u; px = p0[0] + (p1[0] - p0[0]) * s; py = 760 - math.sin(s * math.pi) * 170
    plane(c, px, py, 1.6)
    c.line([(480, 560), (480, 800)], WHT, 3)
    c.text(480, 820, "DATUMSGRENZE", 18, fill=WHT, sw=0)
    if t > TR_START:
        p = pop(t, TR_START)
        c.rect(130, 838, 460, 958, PANEL, r=16, out=GOLD, w=3)
        c.text(295, 868, "START", 22 * p, fill=GOLD, sw=0)
        c.text(295, 915, "01.01.2018 00:05", 26 * p, fill=WHT, sw=0)
    if t > TR_LAND:
        p = pop(t, TR_LAND)
        c.rect(500, 838, 830, 958, PANEL, r=16, out=CYAN, w=3)
        c.text(665, 868, "LANDUNG", 22 * p, fill=CYAN, sw=0)
        c.text(665, 915, "31.12.2017 10:15", 26 * p, fill=WHT, sw=0)
    if t > TR_ZWEI: stamp(c, t, TR_ZWEI, "2× SILVESTER", 480, 620, 64, GRN)

# ---------------- stop scene ----------------
def stop_scene(c, t, k):
    stars(c, t)
    show(c, t, NY[k], k, dur=max(HOLD, (S[k + 1] - NY[k])) if k + 1 < 8 else 8.0, n_b=6 if k < 7 else 9)
    SKY_FN[k](c, t)
    # characters
    ax, cx = 330, 640
    if k == 7:
        ali(c, 400, GY + 2, .6)
        if t > S8_TROTZ: bubble_txt(c, 400, 560 + 0, "JUHUUU!", 34)
    elif k >= 3:
        ali(c, ax if k != 3 else 250, GY + 2, .6)
        if k == 3:
            if t > S4_SOFA: cem_sleeping(c, 640, GY + 2, t)
            else: cem(c, 640, GY + 2, .6)
        else:
            cem(c, cx, GY + 2, .6, mood="mug" if k == 4 and t > S5_FRUEH else "")
    else:
        ali(c, ax, GY + 2, .6)
        mood = "mug" if (k == 0 and t > FRUEH) else ("green" if k == 1 and t > S2_SCHLECHT else "")
        cem(c, cx, GY + 2, .6, mood=mood)
    countdown(c, t, k)
    stop_label(c, t, k)
    # bubbles
    if k == 0 and max(FRUEH, NY[0] + 3.2) <= t < P0: bubble_txt(c, 640, 530, "ERST MAL FRÜHSTÜCK.", 26, tail=(0, 80))
    if k == 1 and t > max(S2_SCHLECHT, NY[1] + 3.2): bubble_txt(c, 640, 530, "MIR IST SCHLECHT.", 28, tail=(0, 80))
    if k == 4 and t > max(S5_FRUEH, NY[4] + 3.2): bubble_txt(c, 620, 530, "BEI UNS GIBT'S FRÜHSTÜCK!", 24, tail=(0, 80))
    if k == 2 and t > S3_108 and t < CD[2][0]: chip(c, 480, 520, "108 GLOCKENSCHLÄGE", GOLD, t, S3_108, 28)
    if k == 4 and t > S5_KUGEL and t < CD[4][0]: chip(c, 480, 520, "TIMES SQUARE: KUGEL FÄLLT", CYAN, t, S5_KUGEL, 24)
    if k == 6 and t > S[6] + 3 and t < CD[6][0]: chip(c, 480, 520, "SAMOA WAR 24 H FRÜHER", PINK, t, S[6] + 3, 26)
    if k == 7 and t > S8_VOEGEL and t < CD[7][0]: chip(c, 480, 520, "0 MENSCHEN · >1 MIO. SEEVÖGEL", GOLD, t, S8_VOEGEL, 22)
    if k == 5 and t > S[5] + 2.5 and t < CD[5][0]: chip(c, 480, 520, "24 H NACH KIRITIMATI", GOLD, t, S[5] + 2.5, 26)
    if k == 7 and t > FIN:
        stamp(c, t, FIN, "26 STUNDEN!", 480, 700, 80, RED)

N0H = max(N0, NY[2] + HOLD)
def middle(c, t):
    k = scene_idx(t)
    if P0 <= t < S[1]: return stars(c, t), fact_kiribati(c, t)
    if N0H <= t < S[3]: return stars(c, t), fact_samoa(c, t)
    if O0 <= t < TR0: return stars(c, t), fact_speed(c, t)
    if TR0 <= t < S[4]: return stars(c, t), fact_trick(c, t)
    if k < 0: return intro_scene(c, t)
    return stop_scene(c, t, k)

def intro_scene(c, t):
    stars(c, t)
    sky_de(c, t)
    ali(c, 330, GY + 2, .6)
    if t > T_CEM: cem(c, 640, GY + 2, .6)
    neon(c, 330, 470, "ALI", ALIJ, 50, pop(t, HOOK_END))
    if t > T_CEM: neon(c, 640, 470, "CEM", LBLC["cem"], 50, pop(t, T_CEM))
    if t > T_MORGEN:
        p = pop(t, T_MORGEN)
        c.rect(150, 540, 810, 660, PANEL, r=22, out=GOLD, w=4)
        c.text(480, 575, "SILVESTER-SIMULATOR", 34 * p, fill=GOLD, sw=0)
        c.text(480, 625, "8 × MITTERNACHT JAGEN", 28 * p, fill=WHT, sw=0)
    if t > T_OBEN:
        c.poly([(470, 345), (490, 345), (480, 325)], GOLD)
    if t > T_UNTEN:
        y = 1000 + 8 * math.sin(t * 6)
        c.poly([(465, y - 20), (495, y - 20), (480, y)], CYAN)

# ---------------- hook / outro ----------------
def hook(c, t, end=False):
    stars(c, t)
    for j in range(6):
        st = (j * 1.1) % 6.0
        tt = (t % 6.0)
        burst(c, 220 + (j * 157) % 520, 600 + (j * 71) % 260, tt, st - .5, FW_COLS[j % len(FW_COLS)], seed=j, r=130, x0=480)
        burst(c, 220 + (j * 157) % 520, 600 + (j * 71) % 260, tt + 6.0, st - .5, FW_COLS[j % len(FW_COLS)], seed=j, r=130, x0=480)
    sky_de(c, t)
    c.rect(0, GY + 100, 1080, 1920, (20, 22, 36))
    c.rect(0, GY, 1080, GY + 100, (26, 26, 40))
    ali(c, 330, 1400, 1.0); cem(c, 640, 1400, 1.0)
    p = 1.0 if end else pop(t, 0.05, .4)
    c.text(480, 240, "SILVESTER", 96 * p, fill=GOLD, sw=8)
    c.text(480, 350, "8× HINTEREINANDER?", 64 * p, fill=WHT, sw=8)
    if end:
        neon(c, 480, 470, "WO FEIERT IHR?", PINK, 34, 1.0)
        return
    if HOOK_EASY - .1 < t < HOOK_CEM: bubble_txt(c, 330, 690, "EASY!", 50)
    if t > HOOK_CEM: bubble_txt(c, 560, 690, "BRUDER, 26 STUNDEN!", 32)

def outro(c, t):
    stars(c, t)
    show(c, t, ZG - .5, 11, dur=30, n_b=14, ymax=640)
    sky_baker(c, t) if False else None
    c.rect(0, 1400, 1080, 1920, (20, 22, 36))
    ali(c, 330, 1400, 1.0); cem(c, 640, 1400, 1.0)
    if t < JETZT:
        neon(c, 480, 250, "ZUM GLÜCK NUR DER SIMULATOR", GRN, 26, pop(t, ZG))
        if Z_CEM <= t < Z_ALI: bubble_txt(c, 600, 640, "NÄCHSTES JAHR NUR EINMAL!", 28)
        if Z_ALI <= t: bubble_txt(c, 380, 640, "OKAY. ABER IN KIRITIMATI.", 28)
    else:
        p = pop(t, JETZT)
        c.rect(130, 200, 830, 720, PANEL, r=30, out=GOLD, w=5)
        c.text(480, 280, "UND JETZT IHR", 60 * p, fill=GOLD, sw=6)
        c.text(480, 380, "WO FEIERT IHR", 36 * p, fill=WHT, sw=0)
        c.text(480, 430, "DIESES JAHR SILVESTER?", 36 * p, fill=WHT, sw=0)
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
    elif t < ZG:
        middle(c, t)
        c.rect(0, 982, 1080, 1920, (12, 14, 30))
        worldmap(img, c, t)
        topbar(c, t)
        img = img.reduce(K)
    else:
        outro(c, t); img = img.reduce(K)
    caption_safe(img, t, CAPS)
    return img

render_part = mk_render(frame)

def sfx_events():
    ev = [("whoosh", HOOK_END), ("whoosh", ZG), ("ding", HOOK_EASY, 1320, .3), ("ding", HOOK_CEM, 660, .3)]
    for k in range(8):
        d, z, e, ee = CD[k]
        ev += [("whoosh", S[k]), ("ding", d, 880, .3), ("ding", z, 880, .3), ("ding", e, 1320, .35)]
        rr = random.Random(k * 17 + 1)
        dur = (S[k + 1] - NY[k]) if k + 1 < 8 else 8.0
        for j in range(6):
            st = NY[k] - .55 + j * dur / 6 * .8 + rr.random() * .4
            if st + .55 < (S[k + 1] if k + 1 < 8 else ZG):
                ev.append(("thud", st + .55, .35 if j else .6))
    ev += [("whoosh", P0), ("whoosh", N0), ("whoosh", O0), ("whoosh", TR0), ("whoosh", JETZT)]
    ev += [("ding", x, 1320, .25) for x in (P_TAG, P_1994, N_SPRUNG, N_DO, O_ERDE, O_JET, O_DOPP, TR_START, TR_LAND)]
    ev += [("snap", P_UEB, .4), ("snap", N_SAMOA, .4), ("thud", TR_ZWEI, .6), ("thud", FIN, .7),
           ("ding", S3_GLOCKE, 330, .4), ("ding", S3_GLOCKE + .9, 330, .3), ("ding", Z_CEM, 660, .3), ("ding", Z_ALI, 990, .3)]
    return ev
