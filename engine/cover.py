import sys, importlib
from PIL import Image, ImageDraw, ImageFilter
from hoch import MFont
m = importlib.import_module(sys.argv[1]); t = float(sys.argv[3])
img = m.frame(t).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")
d.rectangle([0, 0, 1080, 1920], fill=(0, 0, 0, 90))
def T(y, txt, size, fill, sw=10):
    f = MFont(size)
    d.text((480, y), txt, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=(10, 10, 14))
lines = sys.argv[4].split("|"); y = 300
for k, ln in enumerate(lines):
    col = (255, 214, 0) if k == len(lines) - 1 else (255, 255, 255)
    T(y, ln, int(sys.argv[5]), col); y += int(int(sys.argv[5]) * 1.15)
if len(sys.argv) > 6:
    d.rounded_rectangle([200, 1180, 760, 1330], 30, fill=(220, 40, 50, 255), outline=(255, 255, 255), width=6)
    T(1255, sys.argv[6], 90, (255, 255, 255), 0)
img.save(sys.argv[2], quality=92)
