import sys, importlib
from multiprocessing import Pool
mod = importlib.import_module(sys.argv[1])
def job(a): return mod.render_part(a)
a, b = int(sys.argv[2]), int(sys.argv[3])
n = 4; step = (b - a + n - 1) // n
jobs = [(a + i * step, min(b, a + (i + 1) * step), f"{sys.argv[1]}_{a}_{i}.mp4") for i in range(n)]
if __name__ == "__main__":
    with Pool(4) as p: print(p.map(job, jobs))
