import kuchen as m
from kit4 import *
from hoch import MFont
img = m.BG.copy(); c = C(img)
m.kitchen_front(c, 3.0)
m.standing(c, 250, 1400, 1.0, "ali"); m.standing(c, 710, 1400, 1.0, "cem")
m.final_cake(c, 480, 1060, 230, 17)
for k, (tx, col) in enumerate((("ALI & CEM", WHT), ("BACKEN", WHT), ("ERDBEERKUCHEN", YEL))):
    c.text(480, 260 + k * 100, tx, 86 if k < 2 else 80, fill=col, sw=10)
c.rect(170, 1330, 790, 1460, (220, 40, 50), r=30, out=WHT, w=6)
c.text(480, 1395, "IM DEZEMBER?", 54, fill=WHT, sw=0)
img.reduce(K).save("cover_kuchen.jpg", quality=92)
