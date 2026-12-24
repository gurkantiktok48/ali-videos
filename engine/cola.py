import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, K = 1080, 1920, 30, 2
FONTP = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if not os.path.exists(FONTP): FONTP = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FC = {}
def F(s):
    s = max(6, int(s))
    if s not in FC: FC[s] = ImageFont.truetype(FONTP, s)
    return FC[s]
def cl(x, a=0., b=1.): return max(a, min(b, x))
def pr(t, a, b): return cl((t - a) / (b - a))
def back(x):
    x = cl(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def ease(x): x = cl(x); return 1 - (1 - x) ** 3

INK = (24, 26, 38)
NAVY = (28, 33, 54)
SKIN = (226, 182, 146)

class C:
    def __init__(s, img): s.d = ImageDraw.Draw(img)
    def P(s, pts): return [(x * K, y * K) for x, y in pts]
    def rect(s, x0, y0, x1, y1, fill, r=0, out=None, w=0):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        b = [x0 * K, y0 * K, x1 * K, y1 * K]
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2) if r else 0
        if r > 0.5: s.d.rounded_rectangle(b, radius=r * K, fill=fill, outline=out, width=int(w * K))
        else: s.d.rectangle(b, fill=fill, outline=out, width=int(w * K))
    def ell(s, x0, y0, x1, y1, fill=None, out=None, w=0):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        s.d.ellipse([x0 * K, y0 * K, x1 * K, y1 * K], fill=fill, outline=out, width=int(w * K))
    def circ(s, x, y, r, fill=None, out=None, w=0): s.ell(x - r, y - r, x + r, y + r, fill, out, w)
    def poly(s, pts, fill, out=None, w=0): s.d.polygon(s.P(pts), fill=fill, outline=out, width=int(w * K))
    def line(s, pts, fill, w): s.d.line(s.P(pts), fill=fill, width=max(1, int(w * K)), joint="curve")
    def arc(s, x0, y0, x1, y1, a0, a1, fill, w): s.d.arc([x0 * K, y0 * K, x1 * K, y1 * K], a0, a1, fill=fill, width=int(w * K))
    def chord(s, x0, y0, x1, y1, a0, a1, fill): s.d.chord([x0 * K, y0 * K, x1 * K, y1 * K], a0, a1, fill=fill)
    def text(s, x, y, txt, size, fill=(255, 255, 255), sw=8, stroke=INK, anchor="mm"):
        if size < 4: return
        s.d.text((x * K, y * K), txt, font=F(size * K), fill=fill, stroke_width=int(sw * K * size / 100) + 1, stroke_fill=stroke, anchor=anchor)

def person(*a, **k): pass
