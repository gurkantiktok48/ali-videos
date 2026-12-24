import sys, importlib
from PIL import Image
from multiprocessing import Pool
m = importlib.import_module(sys.argv[1]); ts = [float(x) for x in sys.argv[3].split(',')]
def f(t): return m.frame(t).resize((270, 480))
if __name__ == "__main__":
    with Pool(2) as p: ims = p.map(f, ts)
    cols = 6; rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (270 * cols, 480 * rows))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * 270, (i // cols) * 480))
    S.save(sys.argv[2])
