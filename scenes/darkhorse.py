"""darkhorse: Chinese dark chess on a half board, most pieces still face down."""
import math
import random
from studio import *

KAI = 'kaiu.ttf'


def piece(kind, x, y, wood_, red, black, turn=0, z=0.0, tilt=(0, 0)):
    """A turned wooden disc; the character and its ring are cut in and painted."""
    r, h = 0.41, 0.24
    b = 0.05
    side = [(0, 0), (r - b, 0), (r - 0.012, b * 0.7), (r, h * 0.5), (r - 0.012, h - b * 0.7), (r - b, h)]
    with at((x, y, z), (tilt[0], tilt[1], turn)):
        if kind:
            paint = red if kind in '帥仕相俥傌炮兵' else black
            groove = [(r * 0.80, h), (r * 0.80, h - 0.008), (r * 0.765, h - 0.008), (r * 0.765, h)]
            lathe(side + groove + [(0, h)], wood_, steps=96)
            lathe([(r * 0.798, h - 0.0065), (r * 0.767, h - 0.0065)], paint, steps=96)
            text(kind, 0.52, paint, (0, 0.0, h + 0.0008), font=KAI, thick=0.0016, bold=0.004)
        else:
            lathe(side + [(0, h)], wood_, steps=96)


def build(loose=True):
    board_wood = wood('board', '#8a5230', '#6b3a20', '#472312', 0.55, 'X', 0.4, rings=7)
    frame_wood = wood('frame', '#5a2f1b', '#421f12', '#2b130b', 0.7, 'X', 0.36, rings=6)
    pale = wood('boxwood', '#e9c58c', '#d9ab6a', '#c08d4e', 0.9, 'Y', 0.36, rings=5, coat=0.25)
    line = plain('inlay', '#1b0f0a', 0.6)
    red = plain('red paint', '#b3140f', 0.35, wear=0.1)
    black = plain('black paint', '#12100f', 0.35, wear=0.1)
    nx, ny = 8, 4
    box((nx + 0.5, ny + 0.5, 0.3), board_wood, (0, 0, -0.3), bevel=0.02)
    for s in (-1, 1):
        box((nx + 1.1, 0.3, 0.42), frame_wood, (0, s * (ny / 2 + 0.4), -0.32), bevel=0.03)
        box((0.3, ny + 0.5, 0.42), frame_wood, (s * (nx / 2 + 0.4), 0, -0.32), bevel=0.03)
    for i in range(nx + 1):
        box((0.022, ny, 0.002), line, (i - nx / 2, 0, 0), bevel=0)
    for j in range(ny + 1):
        box((nx, 0.022, 0.002), line, (0, j - ny / 2, 0), bevel=0)
    rnd = random.Random(11)
    face = {(2, 1): '帥', (3, 2): '馬', (4, 1): '卒', (5, 2): '炮', (1, 2): '車', (6, 1): '士', (3, 0): '兵', (5, 3): '象', (1, 0): '卒', (6, 3): '傌'}
    empty = {(4, 2), (2, 2), (4, 0), (7, 2), (5, 0)}
    for i in range(nx):
        for j in range(ny):
            if (i, j) in empty:
                continue
            piece(face.get((i, j), ''), i - nx / 2 + 0.5 + rnd.uniform(-.045, .045), j - ny / 2 + 0.5 + rnd.uniform(-.045, .045), pale, red, black, rnd.uniform(-14, 14), 0.002)
    if loose:   # taken pieces beside the board
        piece('將', -1.7, -3.35, pale, red, black, 24, -0.3)
        piece('兵', -0.72, -3.62, pale, red, black, -15, -0.3)
        piece('', -1.28, -2.95, pale, red, black, 8, -0.3) if False else None


def shot(ratio):
    ambient('#ffffff', 0.04)
    table = plain('dark table', '#24131f', 0.8, wear=0.06, grain=0.15, grain_scale=50, scale=2)
    sweep_floor(table, back=9, place=(0, 0, -0.32))
    build()
    softbox((-5, 5.5, 5), (0, 0, 0), (5, 2), 900, '#ffe3bd')
    softbox((6.5, 2, 3), (0.5, 0, 0), (1.5, 4), 190, '#c7b6ff')
    softbox((-1, -6, 5), (0, 0, 0), (4, 2), 60, '#ffffff')
    if ratio > 1.7:     # calm table on the left, for the words
        camera((-5.8, -6.9, 3.7), (-4.4, -0.75, 0.0), 55, 2.4, (-2.6, -0.9, 0.24))
    else:
        camera((-1.0, -6.6, 3.7), (-0.25, -0.35, 0.0), 80, 2.0, (-0.9, -0.55, 0.24), roll=5)
    return dict(exposure=0.0)
