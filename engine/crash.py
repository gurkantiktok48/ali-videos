from cola import (C, F, cl, pr, back, ease, person, INK, SKIN, W, H, FPS, K)
from hoch import box3d, neon, headline, MFont, RED, GRN, ORG, YEL, WHT, DARK
def stamp(c, t, t0, txt, x, y, size=100, col=RED, ang=0):
    p = back(pr(t, t0, t0 + .25))
    if p < .03: return
    s = size * p
    w = len(txt) * s * .36 + 30
    box3d(c, x - w, y - s * .7, 2 * w, s * 1.4, 40 * p, col)
    c.text(x, y, txt, s, fill=WHT, sw=0)
def mini_man(c, x, y, s, col=(120, 150, 210)):
    c.circ(x, y - 30 * s, 12 * s, SKIN)
    c.rect(x - 12 * s, y - 18 * s, x + 12 * s, y + 14 * s, col, r=5 * s)
