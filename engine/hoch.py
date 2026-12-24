import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
from cola import (C, F, cl, pr, back, ease, person, INK, SKIN, W, H, FPS, K)
RED = (240, 90, 80)
GRN = (90, 215, 135)
ORG = (255, 150, 50)
YEL = (255, 214, 90)
WHT = (245, 245, 250)
DARK = (14, 16, 30)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
MF = {}
def MFont(s):
    s = max(6, int(s))
    if s not in MF: MF[s] = ImageFont.truetype(MONO, s)
    return MF[s]
SKY = None
def box3d(c, x, y, w, h, dep, front, side=None, top=None, out=INK):
    ox, oy = dep * .55, -dep * .45
    side = side or tuple(int(v * .65) for v in front); top = top or tuple(min(255, int(v * 1.2)) for v in front)
    c.poly([(x, y), (x + w, y), (x + w + ox, y + oy), (x + ox, y + oy)], top, out, 4)
    c.poly([(x + w, y), (x + w + ox, y + oy), (x + w + ox, y + h + oy), (x + w, y + h)], side, out, 4)
    c.rect(x, y, x + w, y + h, front, out=out, w=4)
def neon(c, x, y, txt, col, size=46, p=1.0):
    if p < .03: return
    s = size * p
    w = len(txt) * s * .62 + 40 * p; h = s * 1.5
    glow = tuple(int(v * .35 + 14 * .65) for v in col)
    c.rect(x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8, None, r=18 * p, out=glow, w=10)
    c.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, DARK, r=14 * p, out=col, w=4)
    c.d.text((x * K, y * K), txt, font=MFont(s * K), fill=col, anchor="mm")
def headline(c, t, t0, parts, y=330):
    p = back(pr(t, t0, t0 + .3))
    if p < .03: return
    fonts = [F(sz * p * K) for _, _, sz in parts]
    widths = [f.getlength(tx) for f, (tx, _, _) in zip(fonts, parts)]
    gap = 22 * K * p
    x = W * K / 2 - (sum(widths) + gap * (len(parts) - 1)) / 2
    for f, wdt, (tx, col, sz) in zip(fonts, widths, parts):
        c.d.text((x + 8, y * K + 10), tx, font=f, fill=(0, 0, 0), anchor="ls")
        c.d.text((x, y * K), tx, font=f, fill=col, anchor="ls")
        x += wdt + gap
def flames(*a, **k): pass
def smoke(*a, **k): pass
