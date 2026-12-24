"""keypath: one keyboard, several languages. The lit keys spell a path."""
import math
from studio import *

ZH, JA, KO, RU, EN = 'msyh.ttc', 'YuGothM.ttc', 'malgun.ttf', 'bahnschrift.ttf', 'bahnschrift.ttf'
ROWS = [
    [('Q', EN), ('手', ZH), ('ㅂ', KO), ('E', EN), ('た', JA), ('Й', RU), ('口', ZH), ('ㄆ', ZH), ('Ю', RU), ('P', EN), ('せ', JA)],
    [('日', ZH), ('S', EN), ('ㄴ', KO), ('Ц', RU), ('D', EN), ('木', ZH), ('の', JA), ('ㅎ', KO), ('K', EN), ('Л', RU), ('中', ZH)],
    [('Ж', RU), ('金', ZH), ('Z', EN), ('ㅁ', KO), ('さ', JA), ('V', EN), ('火', ZH), ('N', EN), ('ㅠ', KO), ('ね', JA), ('Б', RU)],
    [('く', JA), ('田', ZH), ('X', EN), ('ㅋ', KO), ('Ф', RU), ('十', ZH), ('B', EN), ('み', JA), ('ㄹ', KO), ('M', EN), ('山', ZH)],
]
PATH = {(0, 1), (1, 3), (1, 5), (2, 6), (1, 7)}


def cap(mat, place, w=0.92):
    """A sculpted key: wide at the foot, hollowed on top."""
    n = 14
    def ring(half, r, z, dish=0.0):
        pts = []
        for cx, cy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(n):
                t = math.radians(a + 90 * k / (n - 1))
                pts.append((cx * (half - r) + r * math.cos(t), cy * (half - r) + r * math.sin(t)))
        return [(x, y, z) for x, y in pts]
    rings = [ring(w / 2, 0.07, 0), ring(w / 2, 0.08, 0.06), ring(w / 2 - 0.045, 0.11, 0.25), ring(w / 2 - 0.105, 0.14, 0.45), ring(w / 2 - 0.125, 0.14, 0.478), ring(w / 2 - 0.155, 0.13, 0.485)]
    top = w / 2 - 0.155
    for s in (0.85, 0.66, 0.44, 0.2):
        rings.append([(x, y, 0.485 - 0.032 * (1 - s * s)) for x, y, _ in ring(top * s, 0.13 * s, 0)])
    v = [p for r in rings for p in r]
    m_ = len(rings[0])
    f = [(a * m_ + i, a * m_ + (i + 1) % m_, (a + 1) * m_ + (i + 1) % m_, (a + 1) * m_ + i) for a in range(len(rings) - 1) for i in range(m_)]
    v.append((0, 0, 0.453))
    last = (len(rings) - 1) * m_
    f += [(last + i, last + (i + 1) % m_, len(v) - 1) for i in range(m_)]
    return add('cap', mesh('cap', v, f, 70), mat, place)


def build(rows=ROWS, stagger=(0, 0.25, 0.5, 1.0)):
    pbt = plain('pbt', '#e9e6de', 0.52, wear=0.06, grain=0.35, grain_scale=130, scale=10)
    dark = plain('pbt dark', '#2f4a45', 0.52, wear=0.06, grain=0.35, grain_scale=130, scale=10)
    red = plain('pbt red', '#d6482c', 0.5, wear=0.06, grain=0.35, grain_scale=130, scale=10)
    ink_ = plain('legend', '#23302e', 0.5)
    pale = plain('legend pale', '#f7f3ea', 0.5)
    case = plain('case', '#26332f', 0.34, 0.6, wear=0.08, grain=0.12, grain_scale=90)
    nx = len(rows[0])
    X, Y = nx + 1.3, len(rows)
    for j, row in enumerate(rows):
        for i, (sign, font) in enumerate(row):
            x, y = i - nx / 2 + stagger[j], (len(rows) / 2 - 0.5 - j)
            hot = (j, i) in PATH
            special = (i + 2 * j) % 7 == 0
            low = 0.07 if hot else 0
            cap(red if hot else dark if special else pbt, (x, y, 0.2 - low))
            text(sign, 0.44 if font != EN else 0.40, pale if hot or special else ink_, (x, y, 0.6595 - low), font=font, thick=0.0012)
    with at((0.45, 0, 0)):
        outline([rounded_rect(X + 0.5, Y + 0.5, 0.25)], 0.14, case, (0, 0, -0.02), bevel=0.02)
        inner = list(reversed(rounded_rect(X + 0.06, Y + 0.06, 0.08)))
        outline([rounded_rect(X + 0.5, Y + 0.5, 0.25), inner], 0.36, case, (0, 0, 0), bevel=0.035, steps=4)


def rounded_rect(w, h, r, n=8):
    pts = []
    for cx, cy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n):
            t = math.radians(a + 90 * k / (n - 1))
            pts.append((cx * (w / 2 - r) + r * math.cos(t), cy * (h / 2 - r) + r * math.sin(t)))
    return pts


def shot(ratio):
    ambient('#dff0ea', 0.18)
    sweep_floor(plain('mint paper', '#8fb8a6', 0.7, wear=0.05, grain=0.1, grain_scale=60), back=12, place=(0, 0, -0.02))
    build()
    softbox((-7, 7, 6), (0, 0, 0), (7, 2.5), 1300, '#fff4e2')
    softbox((8, 2, 4), (0, 0, 0), (2, 6), 260, '#d7ecff')
    camera((-3.4, -7.6, 5.6), (0.15, 0.15, 0.4), 78, 2.4, (0.2, 0.2, 0.62), roll=-10)
    return dict(exposure=-0.2)
