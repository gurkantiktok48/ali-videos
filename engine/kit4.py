import os, math, random, subprocess
from PIL import Image, ImageDraw
from cola import (C, F, cl, pr, back, ease, person, INK, SKIN, W, H, FPS, K)
from hoch import box3d, neon, headline, MFont, RED, GRN, ORG, YEL, WHT, DARK
from crash import stamp, mini_man

def grad(top, bot):
    img = Image.new("RGB", (W * K, H * K)); d = ImageDraw.Draw(img)
    for y in range(H * K):
        u = y / (H * K)
        d.line([(0, y), (W * K, y)], fill=tuple(int(a + (b - a) * u) for a, b in zip(top, bot)))
    return img

def mk_render(frame):
    def render_part(args):
        i0, i1, path = args
        tmp = path[:-4] + ".tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); rc = p.wait()
        if rc == 0: os.replace(tmp, path)
        return rc
    return render_part

def bubble(c, x, y, w, h, txt, size=40, col=WHT, tail=(-60, 80)):
    c.poly([(x + tail[0] - 30, y + h / 2 - 10), (x + tail[0] + 30, y + h / 2 - 10), (x + tail[0], y + h / 2 + tail[1])], col, INK, 4)
    c.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, r=40, out=INK, w=5)
    c.text(x, y, txt, size, fill=INK, sw=0)
