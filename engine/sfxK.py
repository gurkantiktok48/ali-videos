exec(open('sfx3.py').read().split('W = lambda')[0])
import sys, importlib
u = importlib.import_module(sys.argv[1])
make(sys.argv[2], 1.0, u.VID_LEN, u.sfx_events())
