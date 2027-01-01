import moto as m
from kit4 import *
img = m.BG.copy(); c = C(img)
m.garage(c, 3.0)
m.standing(c, 200, 1400, 1.0, "ali"); m.standing(c, 880, 1400, 1.0, "cem")
m.bike(c, 520, 1180, 0, force_all=True)
for k, (tx, col) in enumerate((("ALI & CEM", WHT), ("BAUEN EIN", WHT), ("MOTORRAD", YEL))):
    c.text(480, 260 + k * 105, tx, 90, fill=col, sw=10)
c.rect(170, 1430, 790, 1540, (220, 40, 50), r=30, out=WHT, w=6)
c.text(480, 1485, "AUS 6 TEILEN", 60, fill=WHT, sw=0)
img.reduce(K).save("cover_moto.jpg", quality=92)
