from kit4 import *
from PIL import Image, ImageDraw

# TikTok safe zone: side crop on tall phones (~100 px each side), buttons on the right (x > 860, y 700-1560),
# description/username at the bottom (y > 1540). Captions sit left of the buttons and above the description.
CAP_CX = 480
CAP_W = 680
CAP_BOTTOM = 1530

def caption_safe(img, t, CAPS):
    d = ImageDraw.Draw(img)
    for a, b, txt in CAPS:
        if a <= t < b:
            f = F(46)
            words, lines, cur = txt.split(), [], ""
            for w in words:
                tst = (cur + " " + w).strip()
                if f.getlength(tst) <= CAP_W - 60: cur = tst
                else: lines.append(cur); cur = w
            lines.append(cur)
            lh = 58; bh = lh * len(lines) + 40; y0 = CAP_BOTTOM - bh
            p = ease(pr(t, a, a + .2))
            ov = Image.new("RGB", (CAP_W, int(bh)), (10, 12, 22))
            mask = Image.new("L", (CAP_W, int(bh)), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, CAP_W - 1, int(bh) - 1], radius=28, fill=int(220 * p))
            img.paste(ov, (CAP_CX - CAP_W // 2, int(y0)), mask)
            for i, ln in enumerate(lines):
                d.text((CAP_CX, y0 + 20 + lh / 2 + i * lh), ln, font=f, fill=(250, 250, 252), anchor="mm")
            return

def safe_guide(img):
    d = ImageDraw.Draw(img)
    d.rectangle([100, 150, 980, 1540], outline=(255, 0, 255), width=3)
    d.rectangle([860, 700, 980, 1540], outline=(0, 255, 255), width=3)
