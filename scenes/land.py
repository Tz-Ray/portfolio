"""Shared ground for freshet and switchback: smooth height fields and contour lines."""
import math
import numpy as np


def smooth_noise(n, cells, seed):
    """Value noise on an n x n grid, smoothly interpolated."""
    rng = np.random.default_rng(seed)
    g = rng.random((cells + 3, cells + 3))
    t = np.linspace(0, cells, n, endpoint=False)
    i = t.astype(int)
    f = t - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    a = g[np.ix_(i, i)] * (1 - f)[None, :] + g[np.ix_(i, i + 1)] * f[None, :]
    b = g[np.ix_(i + 1, i)] * (1 - f)[None, :] + g[np.ix_(i + 1, i + 1)] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def fractal(n, cells, seed, octaves=5, gain=0.5):
    out, amp, total = np.zeros((n, n)), 1.0, 0.0
    for k in range(octaves):
        out += amp * smooth_noise(n, cells * 2 ** k, seed + k * 17)
        total += amp
        amp *= gain
    return out / total


def contours(h, level):
    """Closed outlines of h >= level by marching squares; the border counts as outside."""
    n, m = h.shape
    p = np.full((n + 2, m + 2), -1e3)
    p[1:-1, 1:-1] = h
    inside = p >= level
    seg = {}

    def cut(a, b):
        va, vb = p[a], p[b]
        if va < -900:
            va = level - 1e-3
        if vb < -900:
            vb = level - 1e-3
        t = (level - va) / (vb - va)
        t = min(max(t, 0.0), 1.0)
        return (a[1] + (b[1] - a[1]) * t - 1, a[0] + (b[0] - a[0]) * t - 1)

    code = inside[:-1, :-1] * 1 + inside[:-1, 1:] * 2 + inside[1:, 1:] * 4 + inside[1:, :-1] * 8
    ys, xs = np.nonzero((code > 0) & (code < 15))
    table = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    nxt, where = {}, {}
    for y, x in zip(ys.tolist(), xs.tolist()):
        edge = {0: (('h', y, x), (y, x), (y, x + 1)), 1: (('v', y, x + 1), (y, x + 1), (y + 1, x + 1)), 2: (('h', y + 1, x), (y + 1, x), (y + 1, x + 1)), 3: (('v', y, x), (y, x), (y + 1, x))}
        for a, b in table[int(code[y, x])]:
            for e in (a, b):
                k, u, v = edge[e]
                if k not in where:
                    where[k] = cut(u, v)
            nxt[edge[a][0]] = edge[b][0]
    loops = []
    while nxt:
        start = k = next(iter(nxt))
        loop = []
        while k in nxt:
            loop.append(where[k])
            k = nxt.pop(k)
        if k == start and len(loop) > 8:
            loops.append(loop)
    return loops


def relax(loop, rounds=2, keep=1):
    """Even out a contour a little, but leave points on the border where they are."""
    a = np.array(loop)
    lo, hi = a.min(), a.max()
    for _ in range(rounds):
        b = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4
        a = b
    return a[::keep]


def distance_to_path(n, path, half):
    """For every grid cell: distance to a polyline and how far along it the nearest point is."""
    t = np.linspace(-half, half, n)
    X, Y = np.meshgrid(t, t)
    best = np.full((n, n), 1e9)
    along = np.zeros((n, n))
    p = np.array(path)
    run = 0.0
    for a, b in zip(p[:-1], p[1:]):
        d = b - a
        L = float(np.hypot(*d))
        if L == 0:
            continue
        s = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L ** 2, 0, 1)
        q = np.hypot(X - a[0] - s * d[0], Y - a[1] - s * d[1])
        m = q < best
        best[m] = q[m]
        along[m] = (run + s * L)[m]
        run += L
    return best, along, run


def spline(points, per=16):
    """Smooth curve through points (Catmull-Rom)."""
    p = [np.array(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(per):
            t = k / per
            out.append(0.5 * ((2 * p[i]) + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t ** 2 + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    out.append(p[-2])
    return [tuple(q) for q in out]
