"""switchback: a survey model of a mountain in stacked birch sheets, with the new road let into it."""
import math
import numpy as np
from studio import *
import land

HALF, N, STEP = 3.0, 420, 0.085


def ground():
    t = np.linspace(-HALF, HALF, N)
    X, Y = np.meshgrid(t, t)
    h = 2.35 * np.exp(-(((X - 0.7) / 1.75) ** 2 + ((Y - 1.0) / 1.55) ** 2)) + 0.95 * np.exp(-(((X + 1.9) / 1.2) ** 2 + ((Y - 1.7) / 1.1) ** 2))
    h += 0.45 * np.exp(-(((X - 2.4) / 1.0) ** 2 + ((Y + 1.4) / 0.9) ** 2))
    h += (land.fractal(N, 3, 5, 5) - 0.5) * 1.05 * (0.35 + h / 2.6)
    return np.clip(h, 0.02, None) + 0.12


# hairpins up the south-west face, in plan
ROAD = [(-3.0, -2.35), (-2.0, -2.15), (-0.9, -1.95), (0.4, -1.75), (1.35, -1.5), (1.62, -1.22), (1.3, -1.02), (0.3, -1.12), (-0.75, -1.2), (-1.2, -1.0), (-1.02, -0.72), (-0.2, -0.62), (0.8, -0.6), (1.55, -0.42), (1.7, -0.14), (1.35, 0.02), (0.6, -0.1), (-0.15, -0.12), (-0.5, 0.1), (-0.36, 0.38), (0.15, 0.5), (0.62, 0.72)]


def build():
    birch = wood('birch', '#ecd3a8', '#dfbf8d', '#c79f69', 0.7, 'X', 0.46, rings=6)
    edge = plain('sheet edge', '#b98b58', 0.55, wear=0.08, grain=0.2, grain_scale=80)
    h = ground()
    path = land.spline(ROAD, 14)
    dist, along, total = land.distance_to_path(N, path, HALF)
    # height of the road: the ground below it, evened out to a steady climb
    t = np.linspace(-HALF, HALF, N)
    ix = lambda q: tuple(np.clip(((np.array(q) + HALF) / (2 * HALF) * (N - 1)).round().astype(int), 0, N - 1))
    under = np.array([h[ix(q)[1], ix(q)[0]] for q in path])
    s = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(path[:-1], path[1:])])])
    grade = np.polyval(np.polyfit(s, under, 2), s)
    grade = np.maximum.accumulate(grade)
    bench = np.interp(along, s, grade)
    w = np.clip((dist - 0.10) / 0.24, 0, 1)
    w = w * w * (3 - 2 * w)
    h = bench * (1 - w) + h * w
    # the sheets
    k = 0
    while k * STEP < h.max():
        loops = land.contours(h, k * STEP + 1e-6)
        shapes = []
        for l in loops:
            a = land.relax(l, 2) / (N - 1) * 2 * HALF - HALF
            shapes.append([tuple(q) for q in np.clip(a, -HALF, HALF)])
        if shapes:
            o = outline(shapes, STEP * 0.985, birch, (0, 0, k * STEP), bevel=0.004, steps=1)
            o.location.x += (k * 37 % 5 - 2) * 0.0015
        k += 1
    # the road: a strip of white card with a dark line down the middle
    card = plain('road', '#c8361d', 0.5, wear=0.06, grain=0.12, grain_scale=120)
    def ribbon(half, lift, mat):
        v, f = [], []
        for i, q in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            d = np.array(b) - np.array(a)
            d = d / np.hypot(*d)
            for side in (-1, 1):
                x, y = q[0] - d[1] * half * side, q[1] + d[0] * half * side
                v += [(x, y, grade[i] + lift - 0.05), (x, y, grade[i] + lift)]
        for i in range(len(path) - 1):
            a, b = 4 * i, 4 * i + 4
            f += [(a + 1, a + 3, b + 3, b + 1), (a, a + 1, b + 1, b), (a + 3, a + 2, b + 2, b + 3)]
        return add('road', mesh('road', v, f, 40), mat)
    ribbon(0.075, STEP + 0.03, card)
    # survey pins at both ends
    steel = plain('pin', '#d9dde2', 0.16, 1.0, wear=0.05)
    head = plain('pin head', '#c8361d', 0.25, wear=0.03, Coat_Weight=0.8)
    for q, z in ((path[14], grade[14]), (path[-1], grade[-1])):
        rod(0.012, 0.62, steel, (*q, z + 0.05), steps=20)
        lathe([(0, -0.055)] + [(0.055 * math.sin(a), -0.055 * math.cos(a)) for a in [math.pi * i / 16 for i in range(1, 16)]] + [(0, 0.055)], head, (*q, z + 0.68), steps=32, smooth=80)
    box((2 * HALF + 0.5, 2 * HALF + 0.5, 0.12), wood('base', '#6a4a31', '#553923', '#3b2616', 0.5, 'X', 0.4), (0, 0, -0.121), bevel=0.02)


def shot(ratio):
    ambient('#eef1f4', 0.42)
    sweep_floor(plain('stone paper', '#d2cdc3', 0.7, wear=0.05, grain=0.08, grain_scale=50, scale=1), back=14, place=(0, 0, -0.121))
    build()
    softbox((-8, 5.5, 6.5), (0, 0, 0.5), (3.2, 3.2), 1500, '#ffe7c6')
    softbox((8, -4, 6), (0, 0, 0), (6, 6), 180, '#cfe0f5')
    camera((-4.7, -8.4, 5.6), (0.18, 0.05, 1.12), 52, 5.6, (0.3, -0.7, 0.9))
    return dict(exposure=-0.15)
