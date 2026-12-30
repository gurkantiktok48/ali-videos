import silv as m
from kit4 import *
from PIL import Image, ImageDraw
from hoch import MFont
img = m.BG.copy(); c = C(img); t = m.NY[1] + 1.1
m.stars(c, t)
for j, (x, y, col) in enumerate(((260, 720, m.GOLD), (700, 640, m.PINK), (480, 860, m.CYAN), (300, 1000, m.GRN), (680, 980, m.GOLD))):
    m.burst(c, x, y + 120, 10, 10 - .55 - .6 - j * .1, col, seed=j, r=170)
c.rect(0, 1500, 1080, 1920, (20, 22, 36)); c.rect(0, 1400, 1080, 1500, (26, 26, 40))
for k, x in enumerate((90, 860)):
    c.rect(x - 70, 1400 - 170, x + 70, 1400, (70, 60, 80), out=INK, w=3)
    c.poly([(x - 85, 1230), (x + 85, 1230), (x, 1150)], (150, 50, 50), INK, 3)
m.ali(c, 330, 1480, 1.0); m.cem(c, 640, 1480, 1.0)
img = img.reduce(K); d = ImageDraw.Draw(img)
def T(y, txt, size, fill):
    d.text((480, y), txt, font=MFont(size), fill=fill, anchor="mm", stroke_width=10, stroke_fill=(10, 10, 14))
T(300, "SILVESTER", 110, (255, 255, 255)); T(420, "8× AN EINEM", 92, (255, 255, 255)); T(530, "TAG FEIERN?", 92, (255, 214, 0))
cc = C(img)
d.rounded_rectangle([230, 1180, 730, 1320], 30, fill=(220, 40, 50), outline=(255, 255, 255), width=6)
d.text((480, 1250), "26 STUNDEN", font=MFont(80), fill=(255, 255, 255), anchor="mm")
img.save("cover_silv.jpg", quality=92)
