"""Generic engine for the 5-round crash series (Ali vs Cem).
A video module defines a config + draw functions and calls build(globals())."""
import math, json, re
from kit4 import *
from PIL import Image
from safecap import caption_safe

GAP = 2.4
TWIN = 1.0
COLS = [(60, 170, 110), (60, 120, 220), (230, 160, 40), (150, 70, 200), (220, 40, 50)]
SEV = [.12, .35, .6, .85, 1.0]
ALIJ = (232, 106, 40)
CEMJ = (40, 60, 120)
CEMR = (220, 70, 70)
ANNEJ = (150, 60, 130)
ANNER = (215, 110, 200)
JACK = {"ali": (232, 106, 40), "cem": (40, 60, 120), "anne": (150, 60, 130)}
LBLC = {"ali": (232, 106, 40), "cem": (220, 70, 70), "anne": (215, 110, 200)}
PANTS = (50, 52, 62)
SKINC = (232, 190, 150)
HAIR = (40, 30, 26)
BOOT = (30, 30, 34)

# ---------------- words / timing ----------------
def _norm(s):
    s = s.lower().replace("ß", "ss")
    return re.sub(r"[^a-z0-9äöü]", "", s)

class Words:
    def __init__(s, path):
        if path.endswith(".tsv"):
            raw = []
            for ln in open(path, encoding="utf-8"):
                a_, b_, tx = ln.rstrip("\n").split(" ", 2)
                raw.append({"text": tx, "start": float(a_), "end": float(b_)})
        else: raw = json.load(open(path))
        s.w = [(x["text"], _norm(x["text"]), x["start"], x["end"]) for x in raw if x.get("type", "word") == "word"]
    def find(s, phrase, after=0.0, end=False, exact=False):
        toks = [_norm(p) for p in phrase.split() if _norm(p)]
        for k in range(len(s.w) - len(toks) + 1):
            if s.w[k][2] < after - 1e-6: continue
            if all((s.w[k + j][1] == toks[j]) if exact else s.w[k + j][1].startswith(toks[j]) for j in range(len(toks))):
                return s.w[k + len(toks) - 1][3] if end else s.w[k][2]
        raise KeyError(f"phrase not found after {after:.2f}: {phrase}")
    def caps(s, end_start):
        out, cur, t0 = [], [], None
        for i, (txt, n, a, b) in enumerate(s.w):
            if t0 is None: t0 = a
            cur.append(txt)
            last = i == len(s.w) - 1
            nxt = s.w[i + 1][2] if not last else None
            brk = txt.endswith((".", "?", "!", "…", ":")) or (len(cur) >= 8 and txt.endswith(",") and not n.isdigit()) or len(cur) >= 12 or (len(cur) >= 6 and n == "kmh")
            if brk or last:
                out.append([t0, nxt if nxt else 999, " ".join(cur)])
                cur, t0 = [], None
        for c in out:
            if c[0] >= end_start - .05: c[1] = 999
        # merge tiny "Drei." "Zwei." "Eins." into one countdown caption
        res = []
        for c in out:
            if res and c[2] in ("Zwei.", "Eins.") and res[-1][2].startswith("Drei"):
                res[-1][1] = c[1]; res[-1][2] += " " + c[2]
            elif res and res[-1][2].endswith(":") and len(res[-1][2].split()) <= 3 and len(c[2].split()) <= 6 and c[1] != 999:
                res[-1][1] = c[1]; res[-1][2] += " " + c[2]
            else: res.append(c)
        return [tuple(c) for c in res]

# ---------------- world helpers ----------------
def rotp(p, piv, a):
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + ca * dx - sa * dy, piv[1] + sa * dx + ca * dy)

class Wd:
    def __init__(s, c, M, camx, box=None, gy=None, camy=0.0):
        s.c = c
        if box:
            s.bx0, s.by0, s.bw, s.bh = box
            s.gy = s.by0 + s.bh - 70 if gy is None else gy
        else:
            s.bx0, s.by0, s.bw, s.bh = 0, 0, 1080, 1920
            s.gy = 1350 if gy is None else gy
        s.M = M; s.camx = camx; s.camy = camy
    def P(s, xm, ym): return (s.bx0 + s.bw * .5 + (xm - s.camx) * s.M, s.gy - (ym - s.camy) * s.M)
    def L(s, v): return v * s.M

def body(w, who, hip, a_t=0.0, a_th=(.0, .0), a_sh=(.0, .0), a_ar=(.6, .9), acc=(), hurt=False, t=0., face=1):
    """Stick person in world metres. hip=(x,y). Angles in radians: torso from vertical (positive leans to +x),
    thighs/shins/arms measured from straight down (positive swings to +x). face=+1 looks right."""
    c, L = w.c, w.L
    jac = JACK[who]
    hx, hy = hip
    sh = (hx + .52 * math.sin(a_t), hy + .52 * math.cos(a_t))
    hd = (hx + .78 * math.sin(a_t), hy + .78 * math.cos(a_t))
    def seg(p, a, l): return (p[0] + l * math.sin(a), p[1] - l * math.cos(a))
    for k in (0, 1):
        kn = seg(hip, a_th[k], .42); ft = seg(kn, a_th[k] + a_sh[k], .42)
        c.line([w.P(*hip), w.P(*kn), w.P(*ft)], PANTS if k else tuple(int(v * .8) for v in PANTS), max(3, L(.15)))
        F_ = w.P(*ft)
        if "flip" in acc: c.ell(F_[0] - L(.1), F_[1] - L(.03), F_[0] + L(.1), F_[1] + L(.04), SKINC, (40, 140, 220), max(1, L(.02)))
        else: c.circ(F_[0], F_[1], max(2, L(.08)), BOOT)
        if "knee" in acc: K_ = w.P(*kn); c.circ(K_[0], K_[1], max(2, L(.08)), (30, 30, 34))
    c.line([w.P(*hip), w.P(*sh)], jac, max(4, L(.3)))
    if "vest" in acc:
        a = w.P(hx + .12 * math.sin(a_t), hy + .12 * math.cos(a_t)); b = w.P(hx + .46 * math.sin(a_t), hy + .46 * math.cos(a_t))
        c.line([a, b], (250, 120, 20), max(5, L(.36)))
    for k in (0, 1):
        el = seg(sh, a_ar[k], .3); hn = seg(el, a_ar[k] + .3, .28)
        c.line([w.P(*sh), w.P(*el), w.P(*hn)], jac if k else tuple(int(v * .85) for v in jac), max(3, L(.11)))
        Hn = w.P(*hn); c.circ(Hn[0], Hn[1], max(2, L(.06)), SKINC)
        if "phone" in acc and k == 1:
            c.rect(Hn[0] - L(.05), Hn[1] - L(.1), Hn[0] + L(.05), Hn[1] + L(.1), (20, 20, 26), out=(120, 120, 140), w=1)
    H = w.P(*hd); r = max(4, L(.15))
    c.circ(H[0], H[1], r, SKINC, INK, 1)
    ux, uy = math.sin(a_t), math.cos(a_t)
    if "helmet" in acc:
        c.circ(H[0] - ux * r * .25 * 0, H[1] - r * .25, r * 1.12, ALIJ if who == "ali" else (90, 90, 100))
        c.circ(H[0] + face * r * .35, H[1] + r * .05, r * .45, SKINC)
    else:
        if who == "anne": c.circ(H[0] - face * r * .9, H[1] - r * .6, r * .55, (60, 40, 30))
        c.chord(H[0] - r, H[1] - r * 1.1, H[0] + r, H[1] + r * .4, 180, 360, HAIR if who != "anne" else (60, 40, 30))
    if "glasses" in acc:
        c.rect(H[0] + face * r * .1, H[1] - r * .25, H[0] + face * r * 1.0, H[1] + r * .05, (10, 10, 14), r=3)
    e = (H[0] + face * r * .45, H[1] - r * .05)
    c.circ(e[0], e[1], max(1, r * .13), INK)
    if hurt:
        for k in range(3):
            a = t * 6 + k * 2.1
            c.text(H[0] + math.cos(a) * r * 2, H[1] - r * 1.6 + math.sin(a) * r * .5, "★", max(8, r * 1.1), fill=YEL, sw=0)

def kf(frames, tau):
    """Interpolate keyframes [(tau, v0, v1, ...), ...] with smoothstep easing."""
    if tau <= frames[0][0]: return frames[0][1:]
    for a, b in zip(frames, frames[1:]):
        if tau <= b[0]:
            u = (tau - a[0]) / max(1e-6, b[0] - a[0]); u = u * u * (3 - 2 * u)
            return tuple(x + (y - x) * u for x, y in zip(a[1:], b[1:]))
    return frames[-1][1:]

def pose(w, who, P, acc=(), hurt=False, t=0., face=1):
    hx, hy, at, t0, t1, s0, s1, a0, a1 = P
    body(w, who, (hx, hy), at, (t0, t1), (s0, s1), (a0, a1), acc, hurt, t, face)

def splash_lines(w, P, sev, tau, col=YEL, n=8):
    if tau > .4: return
    for k in range(n):
        a = k * (6.283 / n) + .3
        L = w.L(.6) * (1 + sev * 2) * (1 - tau * 2.5)
        if L > 0: w.c.line([P, (P[0] + L * math.cos(a), P[1] + L * math.sin(a))], col, 3)

def debris(w, P0, tau, sev, col, n=10, spread=2.0, seed=0):
    import random
    rr = random.Random(seed)
    for k in range(n):
        vx = (rr.random() - .3) * spread * (1 + sev * 2); vy = rr.random() * 2.5 * (.5 + sev)
        x = P0[0] + vx * tau; y = max(0.03, P0[1] + vy * tau - 4.9 * tau * tau)
        P = w.P(x, y); s = w.L(.05 + .06 * rr.random())
        w.c.poly([(P[0] - s, P[1]), (P[0], P[1] - s * 1.4), (P[0] + s, P[1] + s * .4)], col, INK, 1)

# ---------------- body panel ----------------
BPOS = {"head": (0, -160), "face": (8, -155), "neck": (0, -122), "collar": (-16, -108), "chest": (6, -70), "belly": (4, -30),
        "back": (-10, -60), "arm": (52, -45), "wrist": (58, -12), "hip": (0, 0), "knee": (-16, 80), "legs": (16, 110),
        "foot": (-22, 160), "shoulder": (34, -108)}

def body_fig(c, x, y, who):
    jac = JACK[who]
    if who == "anne": c.circ(x, y - 188, 18, (60, 40, 30))
    c.circ(x, y - 160, 30, SKINC)
    c.chord(x - 31, y - 192, x + 31, y - 150, 180, 360, HAIR)
    c.rect(x - 36, y - 125, x + 36, y + 8, jac, r=16)
    for sg in (-1, 1):
        c.line([(x + sg * 36, y - 110), (x + sg * 58, y - 10)], jac, 16)
        c.line([(x + sg * 17, y + 8), (x + sg * 21, y + 150)], PANTS, 20)

def standing(c, x, y, s, who, acc=()):
    L = lambda v: v * 300 * s
    jac = JACK[who]
    for sg in (-1, 1):
        c.line([(x + sg * L(.12), y - L(.9)), (x + sg * L(.14), y)], PANTS, L(.16))
        if "flip" in acc: c.ell(x + sg * L(.14) - L(.12), y - L(.04), x + sg * L(.14) + L(.12), y + L(.03), SKINC, (40, 140, 220), 3)
        else: c.rect(x + sg * L(.14) - L(.1), y - L(.12), x + sg * L(.14) + L(.12), y + L(.02), BOOT, r=6)
        if "knee" in acc: c.circ(x + sg * L(.13), y - L(.45), L(.08), BOOT)
    c.rect(x - L(.26), y - L(1.5), x + L(.26), y - L(.82), jac, r=L(.1))
    if "vest" in acc: c.rect(x - L(.22), y - L(1.45), x + L(.22), y - L(.95), (250, 120, 20), r=L(.06), out=INK, w=2)
    for sg in (-1, 1): c.line([(x + sg * L(.26), y - L(1.42)), (x + sg * L(.36), y - L(.95))], jac, L(.12))
    if "phone" in acc: c.rect(x + L(.3), y - L(1.12), x + L(.44), y - L(.86), (20, 20, 26), r=4, out=(140, 140, 160), w=2)
    if who == "anne":
        c.circ(x, y - L(1.93), L(.11), (60, 40, 30))
        c.poly([(x - L(.2), y - L(1.2)), (x + L(.2), y - L(1.2)), (x + L(.26), y - L(.75)), (x - L(.26), y - L(.75))], (240, 230, 210), INK, 2)
    c.circ(x, y - L(1.7), L(.19), SKINC, INK, 2)
    if "slipper" in acc:
        c.ell(x + L(.3), y - L(1.0), x + L(.62), y - L(.88), (40, 150, 210), INK, 2)
    if "helmet" in acc:
        c.chord(x - L(.24), y - L(1.97), x + L(.24), y - L(1.58), 180, 360, ALIJ if who == "ali" else (90, 90, 100))
    else:
        c.chord(x - L(.2), y - L(1.92), x + L(.2), y - L(1.66), 180, 360, HAIR)
    c.circ(x - L(.07), y - L(1.66), L(.025), INK); c.circ(x + L(.07), y - L(1.66), L(.025), INK)
    if "glasses" in acc: c.rect(x - L(.15), y - L(1.72), x + L(.15), y - L(1.62), (10, 10, 14), r=4)

def _db_env(path):
    import numpy as np, soundfile as sf
    a, sr = sf.read(path)
    if a.ndim > 1: a = a.mean(axis=1)
    hop = int(sr * .01)
    n = len(a) // hop
    e = np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, axis=1))
    return 20 * np.log10(e + 1e-9)

def cut_after(Wd_, t_start, t_end, env=None):
    """Cut point for the slow-mo gap after "Eins" - never inside the next word.
    ElevenLabs word times are padded (a word "ends" when the next one starts), so with the voice wav
    we look for the real pause in the audio: first run of >= 80 ms below -40 dB after "Eins",
    and cut a bit after its start (max 0.1 s, at most 40 % into the pause)."""
    nxt = [w[2] for w in Wd_.w if w[2] > t_end + 1e-3]
    nx = nxt[0] if nxt else t_end + .5
    if env is not None:
        k0 = int((t_start + .12) / .01); k1 = min(len(env), int((nx + .4) / .01))
        k = k0
        while k < k1:
            if env[k] < -40:
                m = k
                while m < k1 and env[m] < -40: m += 1
                if m - k >= 8:
                    L = (m - k) * .01
                    return k * .01 + min(.1, L * .4)
                k = m
            k += 1
    return min(t_end + .1, t_end + max(0.0, nx - t_end) * .5)

# ---------------- build ----------------
def build(G):
    """G = globals() of the video module. Required in G:
    WORDS (path), SPEEDS, ULAB (list of round labels), TITLE, VS, ACC (dict who->acc), LABELS (dict who->box label),
    approach(c,t,i,u), ego(c,t,i,prog), crash_view(c2,box,i,tau,who,t), intro_bg(c,t),
    SCENES, FACTS, MARKS, STATUS, EVENTS, CARDS, OUTRO_LINES, SIM_TEXT, BG, CAPS_FIX (optional)."""
    Wd_ = Words(G["WORDS"])
    import os
    _wav = G.get("VOICE_WAV", "raw_" + os.path.basename(G["WORDS"]).rsplit("_w.", 1)[0] + ".wav")
    ENV = _db_env(_wav) if os.path.exists(_wav) else None
    if ENV is None: print("WARNUNG: keine Stimme", _wav, "- Schnitt nach Transkript (ungenau). Erst raw_<mod>.wav erzeugen!")
    f = Wd_.find
    HOOK_END = f("Das ist Ali")
    END_START = f("Und deswegen fragt")
    OUTRO = f("Zum Glück")
    AUDIO_LEN = Wd_.w[-1][3] + 1.2
    R, a = [], 0.0
    for i in range(5):
        r0 = f("Runde", a); d = f("Drei", r0, exact=True); z = f("Zwei", d, exact=True); e = f("Eins", z, exact=True); ee = cut_after(Wd_, e, f("Eins", z, end=True, exact=True), ENV)
        R.append((r0, d, z, e, ee)); a = ee
    VID_LEN = AUDIO_LEN + 5 * GAP
    # resolve anchors
    def res_scene(sc, after):
        t0 = f(sc["at"], after)
        rows = []
        for row in sc.get("rows", []):
            ph = row[0]
            tt = t0 if ph is None else (f(ph, t0) if isinstance(ph, str) else t0 + ph)
            rows.append((tt,) + tuple(row[1:]))
        d = dict(sc); d["t0"] = t0; d["rows"] = rows
        return d
    scenes, a = [], HOOK_END
    for sc in G["SCENES"]:
        d = res_scene(sc, a); scenes.append(d); a = d["t0"]
    for k, d in enumerate(scenes): d["t1"] = scenes[k + 1]["t0"] if k + 1 < len(scenes) else R[0][0]
    cards = []
    for sc in G["CARDS"]:
        d = res_scene(sc, sc.get("after_round", 0) and R[sc["after_round"] - 1][3])
        nxt = [r[0] for r in R if r[0] > d["t0"]] + [OUTRO if OUTRO > d["t0"] else END_START]
        d["t1"] = nxt[0]; cards.append(d)
    facts = []
    for i in range(5):
        lo = R[i][3]
        facts.append([(f(ph, lo) if isinstance(ph, str) else lo + ph, txt, col) for ph, txt, col in G["FACTS"][i]])
    marks = [[(wh, part, f(ph, R[i][3]) if isinstance(ph, str) else R[i][4] + ph) for wh, part, ph in G["MARKS"][i]] for i in range(5)]
    status = [{wh: (tx, col, f(ph, R[i][3]) if isinstance(ph, str) else R[i][4] + ph) for wh, (tx, col, ph) in G["STATUS"][i].items()} for i in range(5)]
    outl = [(f(ph, OUTRO), who, txt) for ph, who, txt in G["OUTRO_LINES"]]
    chip_t = [f(str(s_), 0) if isinstance(s_, int) else f(s_, 0) for s_ in G.get("HOOK_CHIPS", G["SPEEDS"])]
    CAPS = Wd_.caps(END_START)
    for fx in G.get("CAPS_FIX", []): CAPS = [(a_, b_, fx[1] if t_ == fx[0] else t_) for a_, b_, t_ in CAPS]

    def amap(v):
        acc = 0.0
        for i, r in enumerate(R):
            g = r[4]
            if v < g + acc: return None, v - acc
            if v < g + acc + GAP: return i, max(0.0, (v - g - acc) / GAP)
            acc += GAP
        return None, v - acc
    PRE = G.get("PRE", 0.0)
    W2 = G.get("WHO2", "cem")
    VID_LEN = VID_LEN + PRE
    def vt(t): return PRE + t + GAP * sum(1 for r in R if t >= r[4])

    ULAB = G["ULAB"]; LAB = G["LABELS"]; ACC = G["ACC"]
    def frame_box(c, box, col):
        bx, by, bw, bh = box
        c.rect(bx - 7, by - 7, bx + bw + 7, by + bh + 7, DARK, r=16, out=col, w=5)
    def boxed(c, box, draw, dy=0):
        bx, by, bw, bh = box
        sub = Image.new("RGB", (int(bw * K), int(bh * K)))
        draw(C(sub), (0, 0, bw, bh))
        c.d._image.paste(sub, (int(bx * K), int((by + dy) * K)))
    def boxlabel(c, box, label, col):
        bx, by, bw, bh = box
        w_ = len(label) * 15 + 56
        c.rect(bx + 70, by + 12, bx + 70 + w_, by + 50, DARK, r=10)
        c.text(bx + 82, by + 31, "● " + label, 22, fill=col, sw=0, anchor="lm")
    def crashbox(c, box, i, tau, who, sh=0.0, t=0., scale=1.0):
        col = LBLC[who]
        frame_box(c, box, col)
        boxed(c, box, lambda c2, b: G["crash_view"](c2, b, i, tau, who, t, scale), dy=sh)
        boxlabel(c, box, LAB[who], col)

    def impact(c, t, i, u):
        tau = TWIN * u
        neon(c, 330, 290, "ZEITLUPE", WHT, 32, 1.0)
        neon(c, 690, 290, ULAB[i], COLS[i], 36, 1.0)
        sh = SEV[i] * 10 * math.sin(tau * 80) * math.exp(-tau * 4)
        crashbox(c, (40, 350, 1000, 420), i, tau, "ali", sh, t)
        crashbox(c, (40, 800, 1000, 420), i, tau, W2, -sh, t)
        c.rect(330, 1250, 630, 1350, DARK, r=22, out=YEL, w=6)
        c.d.text((480 * K, 1300 * K), f"{tau:.3f} s".replace(".", ","), font=MFont(64 * K), fill=YEL, anchor="mm")
        evs = [e for e in G["EVENTS"][i] if tau * 1000 >= e[0]] or [G["EVENTS"][i][0]]
        m0, lab, col = evs[-1]
        neon(c, 480, 1430, f"{m0} MS · {lab}", col, 26 if len(lab) < 18 else 21, back(pr(tau * 1000, m0, m0 + 25)))

    def body_panel(c, t, i, t0):
        p = back(pr(t, t0, t0 + .4))
        if p < .03: return
        x0, y0, bw, bh = 500, 890, 350, 460
        c.rect(x0, y0, x0 + bw, y0 + bh, DARK, r=20, out=WHT, w=3)
        c.text(x0 + bw / 2, y0 + 30, G.get("PANEL_TITLE", "VERLETZUNGEN"), 26, fill=WHT, sw=0)
        pulse = 1 + .25 * math.sin(t * 8)
        for k, (who, name, col) in enumerate((("ali", "ALI", ALIJ), (W2, W2.upper(), LBLC[W2]))):
            x = x0 + 90 + k * 170; y = y0 + 270
            body_fig(c, x, y, who)
            c.text(x, y0 + 60, name, 26, fill=col, sw=0)
            for wh, part, tm in marks[i]:
                if wh == who and t >= tm:
                    dx, dy = BPOS[part]; q = back(pr(t, tm, tm + .3))
                    c.circ(x + dx, y + dy, 16 * pulse * q, None, RED, 5); c.circ(x + dx, y + dy, 5 * q, RED)
            st = status[i][who]
            if t >= st[2]:
                q = back(pr(t, st[2], st[2] + .3))
                c.text(x, y0 + bh - 26, st[0], (22 if len(st[0]) < 9 else 16) * q, fill=st[1], sw=0)

    def card_scene(c, t, d):
        if d.get("bg"): d["bg"](c, t)
        else: c.rect(0, 0, 1080, 1920, (18, 20, 30))
        if d.get("title"): headline(c, t, d["t0"], [d["title"]], y=d.get("ty", 340))
        for row in d["rows"]:
            tt, kind, txt, col, sz, y = row[:6]
            if t < tt: continue
            p = back(pr(t, tt, tt + .3))
            if kind == "big": c.text(480, y, txt, sz * p, fill=col, sw=6)
            elif kind == "stamp": stamp(c, t, tt, txt, 480, y, sz, col)
            elif kind == "fig":
                who = txt; standing(c, y[0], y[1], sz, who, ACC[who])
            elif kind == "draw": txt(c, t, tt)
            else: neon(c, 480, y, txt, col, sz, p)

    def data_scene(c, t, i):
        for d in cards:
            if d["t0"] <= t < d["t1"]: return card_scene(c, t, d)
        headline(c, t, R[i][4], [(G["DLAB"][i], COLS[i], G.get("DLAB_SIZE", 100))], y=290)
        for who, by in (("ali", 340), (W2, 620)):
            crashbox(c, (40, by, 1000, 250), i, TWIN, who, 0, t, .7)
        shown = [x for x in facts[i] if t >= x[0]][-6:]
        for k, (t0, txt, col) in enumerate(shown):
            neon(c, 270, 925 + k * 76, txt, col, 23 if len(txt) < 16 else 18, back(pr(t, t0, t0 + .3)))
        body_panel(c, t, i, R[i][4] + .4)

    def round_scene(c, t, i):
        r = R[i]
        if t < r[1]:
            u = ease(pr(t, r[0], r[1]))
            G["approach"](c, t, i, u)
            headline(c, t, r[0], [(f"RUNDE {i + 1}", WHT, 100)], y=320)
            neon(c, 480, 460, ULAB[i], COLS[i], 60, back(pr(t, r[0] + .9, r[0] + 1.2)))
        else:
            prog = pr(t, r[1] - .3, r[4]) * .95
            n = 3 if t < r[2] else (2 if t < r[3] else 1)
            t0 = r[1] if n == 3 else (r[2] if n == 2 else r[3])
            G["ego"](c, t, i, prog)
            c.rect(340, 1640, 620, 1740, (15, 16, 22), r=14, out=COLS[i], w=4)
            c.text(480, 1690, ULAB[i].lower().replace("km/h", "km/h"), 40, fill=WHT, sw=0)
            p = back(pr(t - t0, 0, .25))
            c.text(480, 900, str(n), 280 * p, fill=RED, sw=10)
            neon(c, 330, 200, "ALIS SICHT", WHT, 28, 1.0)

    def outro(c, t):
        for d in cards:
            if d["t0"] <= t < d["t1"]: return card_scene(c, t, d)
        G["outro_bg"](c, t)
        neon(c, 480, 380, "NUR DER SIMULATOR", GRN, 40, back(pr(t, OUTRO + .2, OUTRO + .5)))
        box3d(c, 520, 560, 360, 640, 100, (210, 214, 225))
        c.rect(555, 620, 845, 860, (20, 24, 36), out=INK, w=4)
        c.text(700, 700, G["SIM_TEXT"], 30, fill=GRN, sw=0)
        c.text(700, 790, "GAME OVER", 38, fill=RED, sw=0)
        standing(c, 300, 1380, .9, W2, ACC[W2])
        standing(c, 470, 1380, .9, "ali", ACC["ali"])
        for k, (tt, who, txt) in enumerate(outl):
            nx = outl[k + 1][0] if k + 1 < len(outl) else END_START
            if tt <= t < nx:
                fs = 34 if len(txt) < 26 else 27 if len(txt) < 34 else 23
                bubble(c, 300 if who == W2 else 470, 600, 560, 150, txt, fs, tail=(0, 80))

    def hook(c, t):
        if G.get("hook_fn"): return G["hook_fn"](c, t, t >= END_START)
        tt = chip_t
        k = sum(1 for x in tt if t >= x) if t < END_START else 5
        u = (t % 3.0) / 3.0
        G["approach"](c, t, 4, .25 + .5 * u)
        headline(c, 99, 0, [G["TITLE"]], y=300)
        neon(c, 480, 410, G["VS"][0], G["VS"][1], 46, 1.0)
        for j in range(k):
            p = 1.0 if t >= END_START else back(pr(t, tt[j], tt[j] + .3))
            neon(c, 180 + j * 150, 530, G["CHIPS"][j], COLS[j], 34, p)

    def info(c, t):
        if t < R[0][0]:
            for d in scenes:
                if d["t0"] <= t < d["t1"]: return card_scene(c, t, d)
            return card_scene(c, t, scenes[0])
        for i, r in enumerate(R):
            nxt = R[i + 1][0] if i + 1 < len(R) else OUTRO
            if r[0] <= t < r[4]: return round_scene(c, t, i)
            if r[4] <= t < nxt: return data_scene(c, t, i)
        outro(c, t)

    def frame(tv_):
        img = G["BG"].copy(); c = C(img)
        if tv_ < PRE:
            G["pre_fn"](c, tv_)
            return img.reduce(K)
        tv_ -= PRE
        gi, val = amap(tv_)
        if gi is not None:
            impact(c, tv_, gi, val)
            return img.reduce(K)
        t = val
        if t < HOOK_END or t >= END_START:
            hook(c, t)
            z = 1.0 + 0.06 * pr(t, END_START, AUDIO_LEN) if t >= END_START else 1.04 + 0.04 * pr(t, 0, HOOK_END)
            cw, ch = W * K / z, H * K / z
            x0, y0 = (W * K - cw) * 0.5, (H * K - ch) * 0.5
            img = img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch), reducing_gap=2.0)
        else:
            info(c, t)
            img = img.reduce(K)
        caption_safe(img, t, CAPS)
        return img

    G.update(dict(R=R, HOOK_END=HOOK_END, END_START=END_START, OUTRO=OUTRO, AUDIO_LEN=AUDIO_LEN, VID_LEN=VID_LEN,
                  amap=amap, vt=vt, frame=frame, CAPS=CAPS, scenes=scenes, cards=cards, facts=facts, outl=outl,
                  chip_t=chip_t, render_part=mk_render(frame), GAP=GAP, PRE=PRE))

def sfx_events(u):
    """Generic sound events for a c5 video module u."""
    v = u.vt; GAP_ = u.GAP
    ev = [("whoosh", v(d["t0"])) for d in u.scenes] + [("whoosh", v(u.OUTRO))]
    for d in u.scenes + u.cards:
        for row in d["rows"]:
            ev.append(("thud", v(row[0]), .6) if row[1] in ("big", "stamp") else ("ding", v(row[0]), 1100, .25))
    for d in u.cards: ev.append(("whoosh", v(d["t0"])))
    for t in u.chip_t: ev.append(("ding", v(t), 1320, .3))
    for i, r in enumerate(u.R):
        g = getattr(u, "PRE", 0.0) + r[4] + GAP_ * i
        ev += [("whoosh", v(r[0])), ("ding", v(r[1]), 880, .35), ("ding", v(r[2]), 880, .35), ("ding", v(r[3]), 1760, .35),
               ("noise", v(r[0]) + .8, v(r[4]) - .02, .025 + .015 * i, 60), ("thud", g, .5 + .12 * i), ("crash", g + .05, .25 + .15 * i),
               ("drop", g + .15, g + GAP_ - .1, .05)]
        for x in u.facts[i]: ev.append(("ding", v(x[0])))
    for tt, who, txt in u.outl: ev.append(("ding", v(tt), 990 if who == "ali" else 660, .3))
    return ev
