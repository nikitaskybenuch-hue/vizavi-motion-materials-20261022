import sys, time, importlib
import numpy as np
from PIL import Image
from engine import *
mod, fn = sys.argv[1], sys.argv[2]
times = [float(x) for x in sys.argv[3:]]
m = importlib.import_module(mod)
post = Post()
OUT = "/tmp/claude-0/-home-user-vizavi-motion-materials-20261022/f03a555a-7eb4-5e13-b8f4-f121f63cadca/scratchpad/st/"
for t in times:
    t0 = time.time()
    c = post.begin()
    getattr(m, fn)(c, t)
    arr = post.finish(int(t * 30))
    Image.fromarray(arr[:, :, [2, 1, 0]]).resize((405, 720), Image.LANCZOS).save(f"{OUT}{fn}_{t:05.2f}.png")
    print(fn, t, f"{time.time()-t0:.2f}s")
