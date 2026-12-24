"""blender -b --python render.py -- SCENE OUT WIDTH HEIGHT SAMPLES [THREADS]"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio

name, out, w, h, samples, *rest = sys.argv[sys.argv.index('--') + 1:]
studio.reset()
scene = importlib.import_module(name)
settings = scene.shot(int(w) / int(h)) or {}
t = time.time()
if int(samples) == 0:     # only work out where things are
    print('DONE places only')
    sys.exit()
studio.shoot(out, (int(w), int(h)), int(samples), threads=int(rest[0]) if rest else 6, **settings)
print(f'DONE {name} {w}x{h} {time.time() - t:.0f} s')
