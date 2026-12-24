"""hindsight: a studio tape machine. Everything was recorded, so you can wind back and look."""
import math
from studio import *
from escapement import rounded


def reel(alu, tape, hub, place, full, turn, r=1.62):
    with at(place, (0, 0, turn)):
        for z in (0.0, 0.30):
            face = [circle(r, 160)]
            for k in range(3):       # three wide windows with round corners
                a0, a1 = math.radians(120 * k + 14), math.radians(120 * k + 106)
                out = [(r * 0.86 * math.cos(t), r * 0.86 * math.sin(t)) for t in [a0 + (a1 - a0) * i / 30 for i in range(31)]]
                b0, b1 = math.radians(120 * k + 30), math.radians(120 * k + 90)
                inn = [(r * 0.46 * math.cos(t), r * 0.46 * math.sin(t)) for t in [b1 - (b1 - b0) * i / 14 for i in range(15)]]
                pts = out + inn
                face.append(list(reversed(soft(pts, 0.09))))
            for k in range(3):
                a = math.radians(120 * k)
                face.append(list(reversed(circle(0.05, 24, r * 0.66 * math.cos(a), r * 0.66 * math.sin(a)))))
            face.append(list(reversed(circle(0.19, 48))))
            outline(face, 0.028, alu, (0, 0, z), bevel=0.008)
        rod(0.56, 0.27, hub, (0, 0, 0.028), hole=0.19)
        lathe([(0.561, 0.034), (full, 0.034), (full, 0.294), (0.561, 0.294)], tape, steps=192)
    # the clamp in the middle
    rod(0.33, 0.12, plain('clamp', '#1a1b1e', 0.36, 0.3), (place[0], place[1], place[2] + 0.33), bevel=0.02)
    rod(0.12, 0.10, brushed('knurl', '#c9ccd1', 0.2, turned=True), (place[0], place[1], place[2] + 0.45), bevel=0.015)
    for k in range(3):
        a = math.radians(turn + 120 * k)
        box((0.36, 0.11, 0.05), plain('clamp', '#1a1b1e', 0.36, 0.3), (place[0] + 0.24 * math.cos(a), place[1] + 0.24 * math.sin(a), place[2] + 0.45), (0, 0, math.degrees(a)), bevel=0.015)


def soft(points, r):
    """Round only the real corners of an outline made of many short pieces."""
    out, n = [], len(points)
    for i, p in enumerate(points):
        a, b = Vector(points[i - 1]) - Vector(p), Vector(points[(i + 1) % n]) - Vector(p)
        if a.length and b.length and a.angle(b) < math.radians(150):
            # walk back along the outline to have room for the curve
            def walk(step):
                q, j, left = Vector(p), i, r
                while True:
                    t = Vector(points[(j + step) % n])
                    d = (t - q).length
                    if d >= left:
                        return q + (t - q) * (left / d)
                    left, q, j = left - d, t, j + step
            s, e, m = walk(-1), walk(1), Vector(p)
            out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * m + t * t * e) for t in [k / 8 for k in range(9)]]
        elif all((Vector(p) - Vector(points[j % n])).length > r for j in range(i - 8, i + 9) if 0 < (Vector(points[(j - 1) % n]) - Vector(points[j % n])).angle(Vector(points[(j + 1) % n]) - Vector(points[j % n]), 3.14) < math.radians(150)):
            out.append(tuple(p))
    return out


def build():
    alu = brushed('reel alu', '#c9cdd2', 0.22, turned=True, strength=0.05)
    panel = brushed('panel', '#a9aeb5', 0.32, (70, 1.2, 70), 0.10)
    dark = plain('dark panel', '#1d1e21', 0.42, 0.2, wear=0.08, grain=0.25, grain_scale=140)
    tape = plain('tape', '#3a1d12', 0.22, 0.0, wear=0.05, Coat_Weight=0.3)
    hub = plain('hub', '#d9dadb', 0.4)
    steel = plain('guide steel', '#d5d9de', 0.1, 1.0, wear=0.03)
    rubber = plain('rubber', '#131314', 0.7)
    red = plain('record red', '#c21f16', 0.28, wear=0.04, Coat_Weight=0.6)

    box((7.6, 6.0, 0.4), panel, (0, 0.55, -0.4), bevel=0.05)
    L, Rr = (-1.78, 1.28), (1.78, 1.28)
    lathe([(0, 0), (0.7, 0), (0.7, 0.07), (0.66, 0.1), (0, 0.1)], dark, (*L, 0), steps=96)
    lathe([(0, 0), (0.7, 0), (0.7, 0.07), (0.66, 0.1), (0, 0.1)], dark, (*Rr, 0), steps=96)
    reel(alu, tape, hub, (*L, 0.12), 1.34, 20)
    reel(alu, tape, hub, (*Rr, 0.12), 0.86, 71)

    # tape path: from the left reel past guides, heads and capstan to the right reel
    zt, r = 0.29, 0.13
    guides = [(-2.95, -0.95), (-1.7, -1.45), (1.7, -1.45), (2.95, -0.95)]
    for x, y in guides:
        rod(r, 0.36, steel, (x, y, 0.08), bevel=0.02)
        rod(r * 1.5, 0.04, steel, (x, y, 0.06))
        rod(r * 1.5, 0.05, steel, (x, y, 0.44), bevel=0.015)
    def ribbon(points):
        v, f = [], []
        for x, y in points:
            v += [(x, y, zt - 0.125), (x, y, zt + 0.125)]
        f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(points) - 1)]
        o = add('tape', mesh('tape', v, f, 60), tape)
        t = o.modifiers.new('thick', 'SOLIDIFY')
        t.thickness = 0.006
    def tangent(c, rc, p, side):
        """Where the line from p touches the circle round c."""
        c, p = Vector(c), Vector(p)
        d = p - c
        a = math.acos(min(1, rc / d.length))
        base = math.atan2(d.y, d.x)
        return (c.x + rc * math.cos(base + side * a), c.y + rc * math.sin(base + side * a))
    def arc(c, a0, a1, n=12):
        return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    path = [tangent(L, 1.34, (guides[0][0] - r, guides[0][1]), -1)]
    path += arc(guides[0], 180, 248)
    path += arc(guides[1], 248, 270)
    path += [(-0.9, guides[1][1] - r + 0.02), (0.9, guides[1][1] - r + 0.02)]
    path += arc(guides[2], 270, 292)
    path += arc(guides[3], 292, 360)
    path += [tangent(Rr, 0.86, (guides[3][0] + r, guides[3][1]), 1)]
    ribbon(path)

    # head block
    box((2.5, 0.78, 0.30), dark, (0, -1.02, 0), bevel=0.04)
    for x, w in ((-0.78, 0.36), (0.0, 0.42), (0.78, 0.36)):
        with at((x, -1.33, 0.05)):
            half = rounded([(-w / 2, 0.42), (-w / 2, 0.02), (-w * 0.30, -0.15), (w * 0.30, -0.15), (w / 2, 0.02), (w / 2, 0.42)], 0.09, 8)
            outline([half], 0.46, steel, bevel=0.018)
            box((0.012, 0.004, 0.30), plain('gap', '#08080a', 0.4), (0, -0.152, 0.08), bevel=0)
    # capstan and pinch roller
    rod(0.06, 0.55, steel, (1.24, -1.50, 0.02), bevel=0.01)
    rod(0.27, 0.32, rubber, (1.24, -1.86, 0.12), bevel=0.03)
    rod(0.11, 0.08, steel, (1.24, -1.86, 0.44), bevel=0.02)
    # controls
    for i in range(5):
        box((0.42, 0.34, 0.12), red if i == 4 else dark, (-3.05 + i * 0.5, -2.05, 0), bevel=0.03)
    for x in (2.35, 3.15):
        rod(0.24, 0.24, dark, (x, -2.02, 0), bevel=0.025)
        lathe([(0, 0.245), (0.19, 0.245), (0.2, 0.24)], alu, (x, -2.02, 0), steps=64)
        box((0.02, 0.14, 0.004), red, (x, -1.92, 0.2465), bevel=0)
    for sx in (-1, 1):
        for y in (-2.25, 3.35):
            rod(0.075, 0.035, steel, (sx * 3.62, y, 0), bevel=0.01)


def shot(ratio):
    ambient('#fff2e2', 0.4)
    sweep_floor(plain('orange wall', '#c4611f', 0.65, wear=0.05, grain=0.05, grain_scale=40, scale=1), back=12, place=(0, 0, -0.4))
    build()
    softbox((-1.5, 9.5, 6.2), (0, 0, 0), (15, 5.5), 1150, '#fff4e6')
    softbox((-7, 2, 6), (0, 0, 0), (4, 3), 500, '#ffffff')
    softbox((8, 1, 4), (0, 0, 0), (1.6, 6), 360, '#ffd2a0')
    softbox((-1, -7, 6), (0, 0, 0), (5, 2), 160, '#ffffff')
    camera((-2.9, -7.4, 4.1), (-0.25, -0.18, 0.1), 56, 2.8, (-0.45, -1.25, 0.35), roll=6)
    return dict(exposure=-0.15)
