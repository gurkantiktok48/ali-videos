import sys, importlib, numpy as np, soundfile as sf
u = importlib.import_module(sys.argv[1]); src = sys.argv[2]; dst = sys.argv[3]
a, sr = sf.read(src)
if a.ndim > 1: a = a.mean(axis=1)
FADE = int(.025 * sr)          # 25 ms fades so no word fragment / click at the cut

def quiet_point(t):
    """Refine a cut time to the quietest 10 ms within +-20 ms (the transcript times are approximate)."""
    k0 = max(0, int((t - .02) * sr)); k1 = min(len(a), int((t + .02) * sr)); win = int(.01 * sr)
    best, bk = None, int(t * sr)
    for k in range(k0, max(k0 + 1, k1 - win), int(.002 * sr)):
        e = float(np.mean(a[k:k + win] ** 2))
        if best is None or e < best: best, bk = e, k + win // 2
    return bk

out, last = [np.zeros(int(getattr(u, 'PRE', 0.0) * sr))], 0
for r in u.R:
    k = quiet_point(r[4])
    seg = a[last:k].copy()
    if len(seg) > FADE: seg[-FADE:] *= np.linspace(1, 0, FADE)
    if last > 0 and len(seg) > FADE: seg[:FADE] *= np.linspace(0, 1, FADE)
    out.append(seg); out.append(np.zeros(int(u.GAP * sr))); last = k
seg = a[last:].copy()
if len(seg) > FADE: seg[:FADE] *= np.linspace(0, 1, FADE)
out.append(seg)
b = np.concatenate(out)
n = int(u.VID_LEN * sr)
b = b[:n] if len(b) >= n else np.concatenate([b, np.zeros(n - len(b))])
sf.write(dst, b, sr); print(len(a) / sr, len(b) / sr)
