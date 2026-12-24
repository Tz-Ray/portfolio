"""Connection Recommender: a drawer full of contact cards, with the right few pulled up."""
import math
import random
from studio import *
from escapement import rounded

W, H = 1.62, 0.98
PICKS = {38: 0.13, 46: 0.25, 54: 0.37, 62: 0.49, 70: 0.61}


def card(mat, tab, y, lift, lean, rnd, label=None, printing=None, lines=None):
    """One card with a tab at one of five places."""
    tw, th = 0.27, 0.10
    x0 = -W / 2 + 0.06 + tab * (W - 0.12 - tw) / 4
    pts = rounded([(-W / 2, 0), (W / 2, 0), (W / 2, H), (x0 + tw + 0.03, H), (x0 + tw, H + th), (x0 + 0.03, H + th), (x0, H), (-W / 2, H)], 0.03, 4)
    with at((rnd.uniform(-.008, .008), y, 0.05 + lift), (90 + lean, 0, rnd.uniform(-.5, .5))):
        outline([pts], 0.007, mat, (0, 0, -0.0035))
        if label:
            text(label, 0.072, printing, (x0 + tw / 2 + 0.008, H + th * 0.44, 0.0042), font='bahnschrift.ttf', thick=0.0002)
        if lines:   # what a card has on it: a name line and a few rows
            for k, (w, s) in enumerate(lines):
                box((w, s, 0.0006), printing, (-W / 2 + 0.12 + w / 2, H - 0.14 - k * 0.095, 0.0034), bevel=0)


def build(count=104):
    rnd = random.Random(21)
    papers = [plain(f'card {i}', c, 0.72, wear=0.04, grain=0.12, grain_scale=160, scale=8) for i, c in enumerate(['#f1e9d8', '#ede3cf', '#f5efe2', '#e8dcc6'])]
    blue = plain('card blue', '#a9c0d6', 0.72, wear=0.04, grain=0.12, grain_scale=160)
    pick = plain('card picked', '#e88568', 0.66, wear=0.04, grain=0.12, grain_scale=160)
    ink_ = plain('print', '#2b2c33', 0.6)
    pale = plain('print pale', '#fff3e6', 0.6)
    oak = wood('drawer oak', '#dcb684', '#c99d66', '#a97c49', 0.8, 'Y', 0.3, rings=9, coat=0.4)
    front = wood('drawer front', '#dcb684', '#c99d66', '#a97c49', 0.8, 'X', 0.3, rings=9, coat=0.4)
    brass = brushed('fitting', '#d7a552', 0.22, (60, 6, 60), 0.05)
    pitch = 0.030
    depth = count * pitch
    letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for i in range(count):
        y = -depth / 2 + i * pitch
        lift = PICKS.get(i, 0) + rnd.uniform(-.012, .012)
        lean = -9 + rnd.uniform(-1.6, 1.6) + 3 * math.sin(i / 13)
        divider = i % 4 == 0 and i // 4 < 26
        if i in PICKS:
            card(pick, (i * 2) % 5, y, lift, lean, rnd, None, pale, [(0.62, 0.034), (0.95, 0.016), (0.80, 0.016), (0.88, 0.016)])
        elif divider:
            card(blue if (i // 4) % 5 == 0 else rnd.choice(papers), (i // 4) % 5, y, lift + 0.02, lean, rnd, letters[i // 4], ink_)
        else:
            m = rnd.choice(papers)
            with at((rnd.uniform(-.01, .01), y, 0.05 + lift), (90 + lean, 0, rnd.uniform(-.6, .6))):
                outline([rounded([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], 0.03, 4)], 0.007, m, (0, 0, -0.0035))
    X, Y, t = W + 0.12, depth + 0.5, 0.10
    for s in (-1, 1):
        box((t, Y, 0.74), oak, (s * (X / 2 + t / 2), 0.05, -0.02), bevel=0.015)
    box((X + 2 * t, t, 0.74), front, (0, Y / 2 + 0.05, -0.02), bevel=0.015)
    box((X + 2 * t + 0.14, 0.14, 1.12), front, (0, -Y / 2, -0.06), bevel=0.03)
    box((X + t, Y, 0.05), oak, (0, 0.05, -0.02), bevel=0)
    # label holder and pull
    fy = -Y / 2 - 0.07
    with at((0, fy, 0.66), (90, 0, 0)):
        o, i = rounded([(-0.42, -0.15), (0.42, -0.15), (0.42, 0.15), (-0.42, 0.15)], 0.04), list(reversed(rounded([(-0.36, -0.095), (0.36, -0.095), (0.36, 0.095), (-0.36, 0.095)], 0.02)))
        outline([o, i], 0.03, brass, bevel=0.008)
        box((0.76, 0.22, 0.008), papers[2], bevel=0)
        text('CONTACTS', 0.105, ink_, (0, 0, 0.0085), font='bahnschrift.ttf', thick=0.0002)
    lathe([(0, 0.16), (0.09, 0.155), (0.13, 0.12), (0.12, 0.09), (0.055, 0.06), (0.05, 0.02), (0.09, 0.0)], brass, (0, fy, 0.26), (90, 0, 0), steps=72, smooth=60)


def shot(ratio):
    ambient('#fff4f0', 0.4)
    sweep_floor(plain('rose paper', '#dcc3bd', 0.7, wear=0.05, grain=0.08, grain_scale=60), back=9, place=(0, 0, -0.06))
    with at((0, 0, 0), (0, 0, -24)):
        build()
    softbox((-5, 4.5, 5.5), (0, 0, 0.5), (4.6, 3.2), 980, '#fff3e6')
    softbox((6, 0, 4), (0, 0, 0.5), (2.4, 5), 330, '#e6ecff')
    softbox((-1, -7, 5), (0, 0, 0.5), (5, 3), 300, '#ffffff')
    camera((-2.1, -7.4, 4.1), (0.05, -0.12, 0.60), 60, 3.2, (-0.25, -0.65, 1.15))
    return dict(exposure=-0.2, look='AgX - Base Contrast')
