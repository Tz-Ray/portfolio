"""Draws two moments of the flow in wake.c as ink in water: the faster the water spins, the darker the ink.

    python3 scenes/wake.py scenes/data/wake.1034 assets/img/fluid-before.webp
    python3 scenes/wake.py scenes/data/wake.5200 assets/img/fluid-after.webp

5200 steps are 5.03 times as many as 1034. That is how much faster a time step of the largest test case got.
"""
import sys
import numpy as np
from PIL import Image

NZ, NY, NX, WIDE, SPEED, BALL = 80, 80, 216, 20.0, 0.1, 32.0    # as in wake.c: the grid, the ball's width, the speed of the water, the ball's place
ZOOM, DEPTH = 8, 2                                              # picture points per cell, and slices per cell
HIGH, LONG = (15, 65), 196                                      # the rows and columns of the grid that are shown
THIN, THICK = np.array([0x4d, 0x9a, 0xa8]), np.array([0x10, 0x23, 0x3c])


def finer(a, n, axis, lo=0, hi=None):
    """A smooth curve through the grid points along one axis (Catmull-Rom), sampled n times per cell."""
    hi = a.shape[axis] if hi is None else hi
    t = lo + (np.arange((hi - lo) * n) + 0.5) / n - 0.5
    k = np.floor(t).astype(int); f = (t - k).astype(np.float32)
    w = [-0.5 * f + f ** 2 - 0.5 * f ** 3, 1 - 2.5 * f ** 2 + 1.5 * f ** 3, 0.5 * f + 2 * f ** 2 - 1.5 * f ** 3, -0.5 * f ** 2 + 0.5 * f ** 3]
    shape = [1] * a.ndim; shape[axis] = -1
    return sum(np.take(a, np.clip(k + i - 1, 0, a.shape[axis] - 1), axis) * w[i].reshape(shape) for i in range(4))


u = np.fromfile(sys.argv[1], np.float32).reshape(3, NZ, NY, NX) / SPEED
d = lambda i, k: np.gradient(u[i], axis=2 - k) * WIDE
spin = np.sqrt((d(2, 1) - d(1, 2)) ** 2 + (d(0, 2) - d(2, 0)) ** 2 + (d(1, 0) - d(0, 1)) ** 2)
z, y, x = np.meshgrid(np.arange(NZ), np.arange(NY), np.arange(NX), indexing='ij')
r = np.sqrt((x - BALL) ** 2 + (y - (NY - 1) / 2) ** 2 + (z - (NZ - 1) / 2) ** 2) / WIDE
spin *= np.clip((r - 0.5) / 0.1, 0, 1) * np.clip((NX - 4 - x) / 16, 0, 1) * np.clip((x - 6) / 10, 0, 1)      # none in the ball, nor where the grid ends
spin[:2] = spin[-2:] = 0; spin[:, :2] = spin[:, -2:] = 0
ink = np.clip(spin - 0.3, 0, 8) ** 0.85                         # still water stays clear

lo, hi = HIGH; w, h = LONG * ZOOM, (hi - lo) * ZOOM
px, py = np.meshgrid((np.arange(w) + 0.5) / ZOOM - 0.5, lo + (np.arange(h) + 0.5) / ZOOM - 0.5)
a, b = (px - BALL) / (WIDE / 2), (py - (NY - 1) / 2) / (WIDE / 2); inside = 1 - a * a - b * b
front = np.sqrt(np.clip(inside, 0, 1)) * WIDE / 2               # how far the ball comes towards us
slices = finer(ink, DEPTH, 0)
near, every = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
for n, s in enumerate(slices):
    s = np.maximum(finer(finer(s, ZOOM, 0, lo, hi), ZOOM, 1, 0, LONG), 0) / (WIDE * DEPTH)
    depth = (n + 0.5) / DEPTH - 0.5 - (NZ - 1) / 2
    every += s; near += np.where(depth > front + 0.22 * WIDE, s, 0)
ball = np.clip(inside * WIDE * ZOOM / 4 + 0.5, 0, 1)            # soft edge, one point wide
thick = every * (1 - ball) + near * ball
cover = 1 - np.exp(-0.62 * thick)
ink_rgb = THIN + (THICK - THIN) * np.clip(thick / 3.2, 0, 1)[..., None]
light = np.clip((-0.45 * a - 0.62 * b + 0.65 * np.sqrt(np.clip(inside, 0, 1))), 0, 1)
ball_rgb = np.array([0x8d, 0x99, 0xa3]) + (np.array([0xff, 0xff, 0xff]) - np.array([0x8d, 0x99, 0xa3])) * light[..., None]
alpha = cover + ball * (1 - cover)
rgb = (ink_rgb * cover[..., None] + ball_rgb * (ball * (1 - cover))[..., None]) / np.maximum(alpha, 1e-6)[..., None]
out = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)
picture = Image.fromarray(out, 'RGBA')
for width, name in ((w, sys.argv[2]), (960, sys.argv[2].replace('.webp', '-960.webp'))):
    picture.resize((width, round(h * width / w)), Image.LANCZOS).save(name, quality=86, alpha_quality=90, method=4)
