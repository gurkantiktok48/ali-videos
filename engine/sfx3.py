import numpy as np, soundfile as sf
sr = 44100

def make(name, T, alen, ev):
    n = int((alen / T + 0.5) * sr); a = np.zeros(n); rng = np.random.default_rng(len(name))
    def at(t): return int(t / T * sr)
    def add(s, x):
        e = min(n, s + len(x))
        if 0 <= s < n: a[s:e] += x[:e - s]
    def whoosh(t0, g=.35):
        m = int(.45 * sr); x = np.convolve(rng.standard_normal(m), np.ones(30) / 30, 'same'); add(at(t0 - .2), x * np.sin(np.linspace(0, np.pi, m)) ** 2 * g)
    def ding(t0, f=1320, g=.3):
        m = int(.6 * sr); tt = np.arange(m) / sr; add(at(t0), (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.exp(-tt * 7) * g)
    def thud(t0, g=.8):
        m = int(.6 * sr); tt = np.arange(m) / sr; add(at(t0), np.sin(2 * np.pi * (90 * np.exp(-tt * 5) + 40) * tt) * np.exp(-tt * 6) * g)
    def crash(t0, g=.9):
        thud(t0, g); m = int(1.0 * sr); tt = np.arange(m) / sr; add(at(t0), rng.standard_normal(m) * np.exp(-tt * 5) * g * .6)
    def noise(t0, t1, g, sm=20):
        s = at(t0); m = at(t1) - s; x = np.convolve(rng.standard_normal(m), np.ones(sm) / sm, 'same')
        env = np.minimum(1, np.minimum(np.arange(m) / sr / .2, (m - np.arange(m)) / sr / .2)); add(s, x * env * g)
    def drop(t0, t1, g=.15):
        s = at(t0); m = at(t1) - s; tt = np.arange(m) / sr; f = 900 * np.exp(-tt * 1.2) + 80; add(s, np.sin(2 * np.pi * np.cumsum(f) / sr) * g)
    def rise(t0, t1, g=.12):
        s = at(t0); m = at(t1) - s; tt = np.arange(m) / sr; f = 120 + 600 * tt / tt[-1]; add(s, np.sin(2 * np.pi * np.cumsum(f) / sr) * g)
    def drip(t0, g=.25):
        m = int(.15 * sr); tt = np.arange(m) / sr; f = 1800 * np.exp(-tt * 20) + 400; add(at(t0), np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 25) * g)
    def snap(t0, g=.5):
        m = int(.08 * sr); tt = np.arange(m) / sr; add(at(t0), rng.standard_normal(m) * np.exp(-tt * 60) * g)
    def buzz(t0, t1, g=.08):
        s = at(t0); m = at(t1) - s; tt = np.arange(m) / sr; add(s, np.sign(np.sin(2 * np.pi * 100 * tt)) * g * (np.sin(2 * np.pi * 9 * tt) > 0))
    F = dict(whoosh=whoosh, ding=ding, thud=thud, crash=crash, noise=noise, drop=drop, rise=rise, drip=drip, snap=snap, buzz=buzz)
    for e in ev:
        F[e[0]](*e[1:])
    tt = np.arange(n) / sr
    a += (np.sin(2 * np.pi * 146.8 * tt) + .5 * np.sin(2 * np.pi * 220 * tt) + .4 * np.sin(2 * np.pi * 293.7 * tt)) * .014 * (.6 + .4 * np.sin(2 * np.pi * .5 * tt))
    for j in range(int(len(tt) / sr / .4)):
        m = int(.1 * sr); b = np.arange(m) / sr; add(int(j * .4 * sr), np.sin(2 * np.pi * (60 * np.exp(-b * 20) + 45) * b) * np.exp(-b * 25) * (.12 if j % 2 == 0 else .05))
    sf.write(name, (a / np.max(np.abs(a)) * .8).astype(np.float32), sr)

W = lambda ts: [("whoosh", t) for t in ts]
D = lambda ts: [("ding", t) for t in ts]

lift = W([5.4, 10.6, 17.4, 28.5, 37.9, 49.4, 56.5, 63.2, 69.3, 82.0, 88.3]) + D([7.5, 9.4, 19.6, 22.7, 25.1, 26.5, 31.6, 39.6, 43.6, 56.7, 59.3, 61.4, 62.2, 64.0, 65.5, 71.5, 73.5, 77.0, 79.3, 81.0]) + [
    ("thud", 13.6, .9), ("buzz", 14.4, 16.0), ("drop", 15.9, 28.4, .1), ("noise", 15.9, 28.4, .15, 40), ("snap", 34.1), ("snap", 34.2),
    ("crash", 35.5, .6), ("thud", 36.5, .6), ("snap", 46.9, .7), ("thud", 48.1, .6), ("thud", 54.1, .7), ("drop", 74.9, 78.6, .08), ("thud", 86.9, .6)]
uboot = W([5.9, 10.3, 15.4, 30.5, 43.6, 52.2, 63.9, 69.4, 80.2, 86.5]) + D([8.9, 14.4, 21.0, 24.0, 26.9, 29.5, 32.2, 39.5, 46.6, 49.5, 58.3, 66.3, 73.6, 76.0, 77.3, 84.1, 85.3]) + [
    ("drip", t) for t in [1.0, 2.3, 3.6, 4.9, 14.6, 15.3, 16.8, 18.9, 22.4]] + [
    ("drop", 10.6, 13.4, .08), ("thud", 26.9, .7), ("noise", 37.4, 41.5, .2, 60), ("thud", 42.6, .6), ("rise", 48.5, 52.2, .08),
    ("noise", 52.3, 63.9, .06, 10), ("thud", 62.5, .7), ("thud", 67.6, .6), ("rise", 75.4, 79.5, .06), ("noise", 80.2, 86.5, .1, 200)]
tsu = W([4.0, 12.8, 22.3, 25.6, 33.8, 41.0, 46.0, 58.8, 71.8, 86.2, 89.8]) + D([4.3, 8.3, 10.7, 17.3, 18.5, 20.9, 23.5, 29.3, 31.7, 36.6, 39.4, 42.4, 44.6, 51.1, 56.7,
    60.6, 61.6, 62.5, 64.6, 69.3, 73.4, 74.4, 78.5, 83.7, 92.4, 93.7]) + [
    ("noise", 13.6, 15.0, .4, 400), ("thud", 13.7, .9), ("noise", 17.3, 19.6, .15, 80), ("thud", 24.6, .6), ("thud", 27.6, .8),
    ("noise", 32.9, 33.8, .3, 60), ("rise", 41.0, 45.6, .08), ("noise", 46.1, 58.8, .07, 30), ("crash", 53.7, .6), ("thud", 82.6, .6)]

make("sfxL.wav", 1.05, 90.8, lift)
make("sfxU.wav", 1.05, 89.2, uboot)
make("sfxT.wav", 1.1, 97.6, tsu)
