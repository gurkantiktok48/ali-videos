import sys, importlib, numpy as np, soundfile as sf
u = importlib.import_module(sys.argv[1]); src = sys.argv[2]; dst = sys.argv[3]
a, sr = sf.read(src)
if a.ndim > 1: a = a.mean(axis=1)
out, last = [np.zeros(int(getattr(u, 'PRE', 0.0) * sr))], 0
for r in u.R:
    k = int(r[4] * sr); out.append(a[last:k]); out.append(np.zeros(int(u.GAP * sr))); last = k
out.append(a[last:])
b = np.concatenate(out)
n = int(u.VID_LEN * sr)
b = b[:n] if len(b) >= n else np.concatenate([b, np.zeros(n - len(b))])
sf.write(dst, b, sr); print(len(a) / sr, len(b) / sr)
