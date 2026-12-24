"""escapement: the part of a watch that decides when the next tick may happen."""
import math
from studio import *


def striped(name, color):
    """Rhodium plate with Geneva stripes."""
    m, n = material(name)
    if not n:
        return m
    n.set(Base_Color=srgb(color), Metallic=1.0, Anisotropic=0.6)
    v = n.coords((1, 1, 1), (0, 0, math.radians(32)))
    sep = n.new('SeparateXYZ')
    n.link(v, sep.inputs[0])
    saw = n.math('FRACT', n.math('MULTIPLY', sep.outputs[0], 4.2))
    fine = n.noise(n.coords((3, 260, 1), (0, 0, math.radians(32))), 1.0, 4, 0.7)
    n.link(n.math('ADD', n.math('MULTIPLY', fine, 0.2), 0.16), n.bsdf.inputs['Roughness'])
    hollow = n.math('POWER', n.math('SUBTRACT', saw, 0.5), 2)
    n.link(n.bump(fine, 0.1, 0.002, n.bump(hollow, 0.3, 0.05)), n.bsdf.inputs['Normal'])
    return m


def screw(mat, place, r=0.09, turn=20):
    rod(r, 0.05, mat, place, bevel=0.012)
    box((r * 1.9, r * 0.24, 0.004), plain('slot', '#05070c', 0.5), (place[0], place[1], place[2] + 0.0495), (0, 0, turn), bevel=0)


def jewel(gold, ruby, place, r=0.13):
    """A ruby bearing set in a gold ring, with the end of an axle in it."""
    lathe([(r * 0.62, 0.0), (r * 0.62, 0.03), (r * 0.7, 0.042), (r * 0.95, 0.042), (r, 0.03), (r, 0.0)], gold, place)
    lathe([(r * 0.16, 0.012), (r * 0.2, 0.026), (r * 0.42, 0.034), (r * 0.62, 0.03), (r * 0.62, 0)], ruby, place)
    lathe([(0, 0.05), (r * 0.07, 0.046), (r * 0.12, 0.03), (r * 0.12, 0)], plain('pivot', '#dfe3e8', 0.12, 1.0, wear=0.03), place, steps=32)


def soft(points, every, sharp, n=8):
    """Runs a smooth curve through the gaps between the teeth and keeps the tips crisp."""
    out, m = [], len(points)
    for i in range(m):
        p0, p1, p2, p3 = (points[(i + d) % m] for d in (-1, 0, 1, 2))
        if i % every in sharp and (i + 1) % every in sharp:
            out.append(p1)
            continue
        if i % every in sharp: p0 = p1
        if (i + 1) % every in sharp: p3 = p2
        for t in (k / n for k in range(n)):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def wheel(teeth, inner, outer, spokes, hub, lean=0.0, club=True):
    """The outline of an escape wheel (hooked teeth) or a gear, with its openings."""
    edge = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        s = 2 * math.pi / teeth
        if club:
            for da, r in ((0.02, inner), (0.30, inner + (outer - inner) * 0.12), (0.52, inner + (outer - inner) * 0.55), (0.60, outer * 0.985), (0.80, outer), (0.83, outer * 0.975), (0.72, inner + (outer - inner) * 0.45), (0.80, inner + (outer - inner) * 0.10), (0.94, inner)):
                edge.append((r * math.cos(a + da * s), r * math.sin(a + da * s)))
        else:
            for da, r in ((0, inner), (0.16, inner), (0.30, (inner + outer) / 2 * 1.005), (0.44, outer), (0.56, outer), (0.70, (inner + outer) / 2 * 1.005), (0.84, inner)):
                edge.append((r * math.cos(a + da * s), r * math.sin(a + da * s)))
    shapes = [soft(edge, 9, (3, 4, 5)) if club else edge]
    rim, w = inner * 0.86, 0.16
    for i in range(spokes):
        a0, a1 = 2 * math.pi * i / spokes, 2 * math.pi * (i + 1) / spokes
        g, h = w / rim / 2, w * 1.25 / hub / 2
        out = [(rim * math.cos(t), rim * math.sin(t)) for t in [a0 + g + (a1 - a0 - 2 * g) * k / 72 for k in range(73)]]
        inn = [(hub * math.cos(t), hub * math.sin(t)) for t in [a1 - h - (a1 - a0 - 2 * h) * k / 40 for k in range(41)]]
        shapes.append(out + inn)
    return shapes


def rounded(points, r=0.08, n=6):
    """Round the corners of an outline."""
    out = []
    for i, p in enumerate(points):
        a, b = Vector(points[i - 1]), Vector(points[(i + 1) % len(points)])
        p = Vector(p)
        u, v = (a - p), (b - p)
        k = min(r, u.length * 0.45, v.length * 0.45)
        s, e = p + u.normalized() * k, p + v.normalized() * k
        out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e) for t in [j / n for j in range(n + 1)]]
    return out


def build():
    plate = striped('main plate', '#b9bdc4')
    bridge = striped('bridge', '#d3d6da')
    gold = brushed('gilt', '#e2ac55', 0.2, turned=True)
    brass = brushed('brass', '#d9a24a', 0.24, turned=True, strength=0.06)
    steel = plain('polished steel', '#ccd2da', 0.13, 1.0, wear=0.04)
    blued = plain('blued steel', '#1c3f9e', 0.14, 1.0, wear=0.05)
    ruby = plain('ruby', '#c4102f', 0.06, wear=0.02, Transmission_Weight=0.55, IOR=1.77, Coat_Weight=0.5)
    dark = plain('recess', '#33363b', 0.38, 1.0, wear=0.08, grain=0.2, grain_scale=60)

    # main plate, with a sunk ring where the wheels turn
    lathe([(0, -0.3), (3.7, -0.3), (3.8, -0.25), (3.8, 0.0), (3.74, 0.05), (3.4, 0.05), (3.36, 0.02), (3.36, 0.0), (0, 0.0)], plate, steps=192)
    lathe([(0, 0.004), (1.52, 0.004), (1.56, 0.03), (1.62, 0.03), (1.64, 0.0)], dark, (0.55, -0.35, 0), steps=128)

    # escape wheel
    w = (0.55, -0.35)
    outline(wheel(15, 1.05, 1.36, 4, 0.24), 0.07, brass, (*w, 0.24), (0, 0, 7), bevel=0.012)
    rod(0.17, 0.05, brass, (*w, 0.305))
    rod(0.055, 0.62, steel, (*w, 0.0))
    lathe([(0.1, 0), (0.14, 0.02), (0.14, 0.12), (0.1, 0.14)], steel, (*w, 0.09))

    # the gear that drives it, half under the bridge
    g = (2.0, 1.15)
    outline(wheel(72, 1.28, 1.38, 5, 0.22, club=False), 0.06, brass, (*g, 0.12), (0, 0, 3), bevel=0.008)
    rod(0.05, 0.6, steel, (*g, 0))

    # pallet fork: two arms with ruby stones, a lever towards the balance
    f = (-1.22, 0.42)
    arm = rounded([(-0.12, -0.16), (0.30, -0.78), (0.62, -1.02), (0.74, -0.86), (0.48, -0.60), (0.2, -0.12), (0.52, 0.40), (0.92, 0.72), (0.82, 0.90), (0.44, 0.70), (-0.02, 0.24), (-0.24, 0.16), (-1.02, 0.12), (-1.22, 0.24), (-1.32, 0.18), (-1.2, 0.06), (-1.2, -0.06), (-1.32, -0.18), (-1.22, -0.24), (-1.02, -0.12), (-0.24, -0.12)], 0.06)
    outline([arm], 0.075, steel, (*f, 0.25), (0, 0, -14), bevel=0.014)
    with at((*f, 0.25), (0, 0, -14)):
        box((0.15, 0.36, 0.085), ruby, (0.70, -0.98, -0.005), (0, 0, 58), bevel=0.008)
        box((0.15, 0.36, 0.085), ruby, (0.94, 0.80, -0.005), (0, 0, -42), bevel=0.008)
    rod(0.13, 0.05, steel, (*f, 0.3))
    rod(0.05, 0.62, steel, (*f, 0))

    # balance: gold rim with screws, spokes, hairspring
    b = (-2.05, -1.55)
    zb = 0.62
    lathe([(1.28, 0), (1.46, 0), (1.48, 0.02), (1.48, 0.15), (1.46, 0.17), (1.28, 0.17), (1.26, 0.15), (1.26, 0.02), (1.28, 0)], gold, (*b, zb), steps=160)
    for k in range(3):
        a = math.radians(20 + 120 * k)
        with at((*b, zb + 0.04), (0, 0, 20 + 120 * k)):
            outline([rounded([(0.1, -0.09), (1.28, -0.06), (1.28, 0.06), (0.1, 0.09)], 0.02)], 0.06, gold, bevel=0.01)
    for k in range(14):
        a = 2 * math.pi * k / 14 + 0.12
        rod(0.06, 0.1, gold, (b[0] + 1.47 * math.cos(a), b[1] + 1.47 * math.sin(a), zb + 0.085), (0, 90, math.degrees(a)), bevel=0.012, steps=32)
    rod(0.2, 0.09, gold, (*b, zb + 0.02))
    turns, pts = 9.5, []
    for i in range(int(turns * 110)):
        t = i / 110
        r = 0.2 + 0.062 * t
        pts.append((b[0] + r * math.cos(2 * math.pi * t), b[1] + r * math.sin(2 * math.pi * t), zb + 0.24))
    spring = wire(pts, 0.0105, blued, smooth=False)
    spring.data.bevel_resolution = 2
    rod(0.09, 0.3, steel, (*b, zb + 0.05))
    rod(0.05, 1.05, steel, (*b, 0))

    # bridges
    top = rounded([(0.35, 3.0), (0.65, 1.35), (0.15, 0.55), (0.25, -0.62), (0.88, -0.66), (1.02, 0.15), (1.75, 0.62), (2.55, 0.72), (3.12, 0.35), (3.35, 1.0), (2.6, 2.3), (1.5, 3.1)], 0.3, 10)
    outline([top, list(reversed(circle(0.131, 48, *w))), list(reversed(circle(0.131, 48, *g)))], 0.2, bridge, (0, 0, 0.55), bevel=0.035, steps=1)
    jewel(gold, ruby, (*w, 0.71))
    jewel(gold, ruby, (*g, 0.71))
    screw(blued, (1.05, 2.45, 0.735), 0.15, 35)
    screw(blued, (2.85, 0.92, 0.735), 0.15, 80)
    cock = rounded([(-3.35, 1.3), (-2.5, 2.35), (-1.7, 1.95), (-1.5, 1.1), (-1.02, 0.62), (-1.05, 0.2), (-1.42, 0.2), (-1.75, 0.65), (-2.6, 0.75)], 0.22, 10)
    outline([cock, list(reversed(circle(0.121, 48, *f)))], 0.16, bridge, (0, 0, 0.5), bevel=0.03, steps=1)
    jewel(gold, ruby, (*f, 0.62), 0.12)
    screw(blued, (-2.42, 1.55, 0.645), 0.15, -20)
    for x, y in ((3.1, -1.5), (-0.6, 3.0), (1.5, -3.0)):
        screw(steel, (x, y, 0.03), 0.17, x * 40)


def shot(ratio):
    ambient('#aab4c4', 0.10)
    build()
    softbox((-3.5, 5.5, 5.5), (0, 0, 0), (7, 3.2), 620, '#fff1dc')
    softbox((6, 1.5, 3.4), (0, -0.5, 0), (1.2, 5), 260, '#dbe8ff')
    softbox((-6, -3, 2.6), (-0.5, -0.5, 0), (4, 0.9), 130, '#ffe2b8')
    softbox((0, -1, 9), (0, 0, 0), (4, 4), 60)
    camera((1.0, -6.6, 5.6), (-0.42, -0.42, 0.28), 74, 1.1, (0.2, -0.75, 0.32), roll=-8)
    return dict(exposure=-0.35)
