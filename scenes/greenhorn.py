"""greenhorn: a small lander that made it down, and behind it a few that did not."""
import math
import random
import numpy as np
from studio import *
import land


def foil(name, color):
    """Crinkled insulation film."""
    m, n = material(name)
    if not n:
        return m
    n.set(Base_Color=srgb(color), Metallic=1.0, Roughness=0.2)
    v = n.coords()
    vor = n.new('TexVoronoi', feature='F1')
    vor.inputs['Scale'].default_value = 9
    n.link(v, vor.inputs['Vector'])
    a = n.noise(v, 7, 5, 0.6, 1.4)
    n.link(n.bump(a, 0.5, 0.05, n.bump(vor.outputs['Distance'], 0.55, 0.06)), n.bsdf.inputs['Normal'])
    return m


def ngon(n, r, start=0.0):
    return [(r * math.cos(start + 2 * math.pi * i / n), r * math.sin(start + 2 * math.pi * i / n)) for i in range(n)]


def strut(a, b, r, mat, r2=None):
    a, b = Vector(a), Vector(b)
    o = rod(r, (b - a).length, mat, tuple(a), bevel=r * 0.2, steps=24)
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return o


def lander(dust=0.0, broken=False):
    gold = foil('gold film', '#d9932f')
    silver = foil('silver film', '#c8ccd2')
    white = plain('white panel', '#dcd9d2', 0.45, wear=0.12, grain=0.1, grain_scale=40, scale=4)
    alu = plain('strut', '#b8bcc2', 0.28, 1.0, wear=0.12, scale=12)
    dark = plain('dark fitting', '#232427', 0.45, 0.4)
    bell = brushed('bell', '#6e6a68', 0.3, turned=True)
    cell, n = material('solar cell')
    if n:
        n.set(Base_Color=srgb('#0c1638'), Roughness=0.16, Metallic=0.3, Coat_Weight=0.6)
    z = 0.92
    turn = math.pi / 8
    # deck and body
    outline([ngon(8, 0.98, turn)], 0.10, white, (0, 0, z + 0.36), bevel=0.012)
    outline([ngon(8, 0.93, turn)], 0.36, gold, (0, 0, z), bevel=0.02)
    outline([ngon(8, 0.98, turn)], 0.05, alu, (0, 0, z - 0.05), bevel=0.01)
    # tanks
    for k in range(4):
        a = math.radians(45 + 90 * k)
        ball = [(0.27 * math.sin(math.pi * i / 24), -0.27 * math.cos(math.pi * i / 24)) for i in range(25)]
        lathe(ball, silver if k % 2 else gold, (0.52 * math.cos(a), 0.52 * math.sin(a), z - 0.10), steps=48, smooth=80)
    # engine
    lathe([(0.10, 0.0), (0.12, -0.08), (0.17, -0.2), (0.235, -0.36), (0.262, -0.44), (0.25, -0.44), (0.22, -0.35), (0.155, -0.2), (0.10, -0.08), (0.0, -0.05)], bell, (0, 0, z - 0.03), steps=72, smooth=60)
    # legs
    for k in range(4):
        if broken and k == 1:
            continue
        a = math.radians(90 * k)
        c, s = math.cos(a), math.sin(a)
        p = lambda r, t, h: (r * c - t * s, r * s + t * c, h)
        foot = p(1.72, 0, 0.09)
        strut(p(0.93, 0, z + 0.33), foot, 0.040, alu)
        strut(p(0.93, 0, z + 0.33), tuple(Vector(p(0.93, 0, z + 0.33)).lerp(Vector(foot), 0.55)), 0.058, gold)
        for t in (-0.36, 0.36):
            strut(p(0.88, t, z - 0.02), tuple(Vector(p(0.93, 0, z + 0.33)).lerp(Vector(foot), 0.72)), 0.022, alu)
        lathe([(0, 0.05), (0.06, 0.05), (0.20, 0.0), (0.23, 0.012), (0.23, 0.035), (0.09, 0.085), (0, 0.09)], alu, (foot[0], foot[1], 0.0), steps=48, smooth=50)
    top = z + 0.46
    # round solar panels
    for s in (-1, 1):
        if broken and s == 1:
            continue
        x = s * 1.62
        strut((s * 0.85, 0.32, top + 0.02), (s * 1.0, 0.32, top + 0.06), 0.03, alu)
        with at((x, 0.32, top + 0.06), (0, -s * 6, 0)):
            outline([ngon(10, 0.68, math.pi / 10)], 0.025, cell, bevel=0.004)
            for q in range(10):
                b = math.radians(36 * q + 18)
                box((0.66, 0.012, 0.004), alu, (0.33 * math.cos(b), 0.33 * math.sin(b), 0.025), (0, 0, math.degrees(b)), bevel=0)
            for r in (0.24, 0.46, 0.675):
                pts = ngon(10, r, math.pi / 10)
                wire([(px, py, 0.028) for px, py in pts], 0.006, alu, closed=True, smooth=False)
    # instruments: box, mast with a camera, dish
    box((0.42, 0.34, 0.24), silver, (0.28, -0.42, top), (0, 0, 8), bevel=0.02)
    box((0.3, 0.3, 0.13), white, (-0.36, -0.40, top), (0, 0, -6), bevel=0.02)
    strut((0.1, 0.42, top), (0.1, 0.42, top + 0.62), 0.028, alu)
    box((0.26, 0.17, 0.14), white, (0.1, 0.40, top + 0.62), (0, 0, 12), bevel=0.02)
    for q in (-0.065, 0.065):
        rod(0.04, 0.05, dark, (0.1 + q, 0.33, top + 0.69), (90, 0, 12), steps=32)
    with at((-0.42, 0.22, top + 0.42), (-38, 22, 0)):
        lathe([(0, 0), (0.12, 0.012), (0.24, 0.055), (0.32, 0.11), (0.327, 0.106), (0.245, 0.042), (0.12, -0.002), (0, -0.014)], white, steps=72, smooth=70)
        for q in range(3):
            b = math.radians(120 * q)
            strut((0.22 * math.cos(b), 0.22 * math.sin(b), 0.05), (0, 0, 0.24), 0.007, alu)
        rod(0.035, 0.05, dark, (0, 0, 0.22), steps=24)
    strut((-0.42, 0.22, top), (-0.42, 0.22, top + 0.42), 0.026, alu)


def build():
    with at((0, 0, 0), (0, 0, 24)):
        lander()


HAZE = '#dcb48e'


def ground(name, haze=True):
    m, n = material(name)
    if not n:
        return m
    v = n.coords()
    big = n.noise(v, 0.35, 8, 0.6, 0.5)
    fine = n.noise(v, 9, 8, 0.72)
    c = n.mix(0.55, n.ramp(big, [(0.32, '#5a3a2b'), (0.55, '#83583f'), (0.74, '#ab8061')]), n.ramp(fine, [(0.3, '#6b4835'), (0.7, '#bb9474')]))
    n.link(c, n.bsdf.inputs['Base Color'])
    n.set(Roughness=0.93, Specular_IOR_Level=0.2)
    n.link(n.bump(fine, 0.35, 0.05), n.bsdf.inputs['Normal'])
    if haze:   # dust in the air: far things take on the colour of the sky
        cam = n.new('CameraData')
        f = n.math('SUBTRACT', 1.0, n.math('EXPONENT', n.math('DIVIDE', cam.outputs['View Distance'], -95.0)))
        e = n.new('Emission')
        e.inputs[0].default_value, e.inputs[1].default_value = srgb(HAZE), 0.85
        mix = n.new('MixShader')
        n.link(f, mix.inputs[0])
        n.link(n.bsdf.outputs[0], mix.inputs[1])
        n.link(e.outputs[0], mix.inputs[2])
        n.link(mix.outputs[0], n.out.inputs[0])
    return m


def terrain(size, n, height, seed, mat, place, flat=0.0, cells=5, dents=()):
    t = np.linspace(-size / 2, size / 2, n)
    X, Y = np.meshgrid(t, t)
    h = (land.fractal(n, cells, seed, 7, 0.46) - 0.5) * height
    if flat:
        r = np.hypot(X, Y)
        k = np.clip((r - flat) / (flat * 2.5), 0, 1)
        h = h * (0.12 + 0.88 * k * k * (3 - 2 * k))
    for x, y, r, d in dents:
        q = np.hypot(X - x, Y - y) / r
        h += d * (np.exp(-((q - 1.05) / 0.22) ** 2) * 0.45 - np.exp(-(q / 0.72) ** 4))
    v = [(float(a), float(b), float(c)) for a, b, c in zip(X.ravel(), Y.ravel(), h.ravel())]
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    o = add('ground', mesh('ground', v, f, 180), mat, place)
    return lambda x, y: float(h[min(n - 1, max(0, round((y + size / 2) / size * (n - 1)))), min(n - 1, max(0, round((x + size / 2) / size * (n - 1))))])


def rocks(mat, height, count, near, far, seed=3):
    rnd = random.Random(seed)
    shapes = []
    for s in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        o = bpy.context.object
        m = o.data
        bpy.data.objects.remove(o)
        off = Vector((s * 7.1, s * 3.3, s * 1.7))
        from mathutils import noise
        cuts = [Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() for _ in range(9)]
        for p in m.vertices:
            q = p.co.copy()
            for c in cuts:      # flat broken faces
                d = q.dot(c) - 0.72
                if d > 0:
                    q -= c * d * 0.92
            q *= 1 + 0.10 * noise.fractal(q * 2.2 + off, 1, 2, 5)
            p.co = q
        for p in m.polygons:
            p.use_smooth = True
        m.set_sharp_from_angle(angle=math.radians(40))
        m.materials.append(mat)
        shapes.append(m)
    for i in range(count):
        a, r = rnd.uniform(0, 2 * math.pi), near + (far - near) * rnd.random() ** 1.6
        x, y = r * math.cos(a), r * math.sin(a)
        s = 0.025 + 0.30 * rnd.random() ** 7
        add('rock', shapes[i % 6], None, (x, y, height(x, y) + s * 0.12), (rnd.uniform(-25, 25), rnd.uniform(-25, 25), rnd.uniform(0, 360)), (s * rnd.uniform(.8, 1.35), s, s * rnd.uniform(.5, .85)))


def shot(ratio):
    ambient(HAZE, 0.85)
    soil = ground('soil')
    wrecks = [(6.9, 5.4, 1.5), (13.6, 12.6, 1.7), (15.2, 25.0, 1.8)]
    h = terrain(60, 620, 3.4, 12, soil, (0, 0, 0), flat=4.5, cells=6, dents=[(x, y, r * 1.15, 0.42) for x, y, r in wrecks] + [(-13, 9, 2.6, 0.5), (4.2, -3.2, 0.7, 0.12)])
    terrain(900, 420, 46, 41, soil, (0, 470, -7.5), cells=9)
    rocks(soil, h, 900, 2.0, 26)
    with at((0, 0, h(0, 0) + 0.02)):
        build()
    for (x, y, r), t in zip(wrecks, ((118, 14, 40), (-64, 30, 150), (150, -20, 10))):
        with at((x, y, h(x, y) + 0.40), t):
            lander(broken=True)
    sun((66, 0, -62), 7.0, '#ffe9d2', 0.6)
    camera((-3.4, -8.2, 1.75), (1.35, 1.2, 1.35), 44, 5.6, (0, 0, 1.0))
    return dict(exposure=-0.25)
