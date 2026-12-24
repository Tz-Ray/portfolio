"""freshet: a river network cast in blue resin in a slab of walnut, with brass gauges along it."""
import math
import random
import numpy as np
from studio import *
import land

W, D, T = 4.4, 2.7, 0.34

# river reaches as (points, width at the start, width at the end)
MAIN = [(-2.6, 0.62), (-1.9, 0.42), (-1.35, 0.52), (-0.75, 0.22), (-0.1, 0.12), (0.45, -0.2), (1.1, -0.28), (1.6, -0.62), (2.6, -0.72)]
REACHES = [
    (MAIN, 0.07, 0.34),
    ([(-1.75, 1.7), (-1.55, 1.2), (-1.12, 0.92), (-0.98, 0.55), (-0.75, 0.22)], 0.04, 0.11),
    ([(-0.55, 1.7), (-0.42, 1.22), (-0.62, 0.95), (-1.05, 0.72)], 0.03, 0.07),
    ([(0.95, 1.7), (0.82, 1.15), (1.0, 0.72), (0.68, 0.25), (0.45, -0.2)], 0.05, 0.13),
    ([(2.6, 1.05), (2.0, 0.92), (1.55, 1.02), (0.96, 0.8)], 0.03, 0.08),
    ([(-2.6, -0.75), (-2.0, -0.62), (-1.5, -0.82), (-0.9, -0.5), (-0.45, -0.32), (-0.1, 0.12)], 0.04, 0.12),
    ([(-1.6, -1.7), (-1.42, -1.25), (-1.05, -1.05), (-0.92, -0.52)], 0.03, 0.07),
    ([(0.35, -1.7), (0.5, -1.25), (0.92, -1.0), (1.12, -0.62), (1.45, -0.52)], 0.04, 0.11),
    ([(2.35, 0.35), (1.95, 0.1), (1.72, -0.2), (1.62, -0.6)], 0.03, 0.08),
]
GAUGES = [(-1.35, 0.52), (-0.75, 0.22), (-0.1, 0.12), (0.45, -0.2), (1.6, -0.62), (0.96, 0.78), (-0.92, -0.51), (-1.05, 0.72)]
DOWN = 3


def field(n):
    """How deep every point is inside a river: above zero is water."""
    t = np.linspace(-W / 2 - 0.02, W / 2 + 0.02, n)
    best = np.full((n, n), -9.0)
    half = W / 2 + 0.02
    wob = (land.fractal(n, 9, 3, 4) - 0.5)
    for pts, a, b in REACHES:
        d, along, total = land.distance_to_path(n, land.spline(pts, 10), half)
        w = a + (b - a) * (along / total) ** 0.8
        best = np.maximum(best, w * (1 + 0.9 * wob) - d + 0.05 * wob)
    return best


def build():
    walnut = wood('walnut', '#94633f', '#6b4427', '#3d2415', 0.55, 'X', 0.34, rings=11, coat=0.35)
    n = 560
    f = field(n)
    s = (W + 0.04) / (n - 1)
    rows = np.abs(np.linspace(-W / 2 - 0.02, W / 2 + 0.02, n)) <= D / 2 + 0.02
    f = f[rows]
    height = (f.shape[0] - 1) * s
    def shapes(g):
        out = []
        for l in land.contours(g, 0.0):
            a = land.relax(l, 3) * s
            out.append([(x - W / 2 - 0.02, y - height / 2) for x, y in a])
        return out
    # the slab with the river cut out of it
    slab = outline(shapes(-f), T, walnut, (0, 0, 0), bevel=0.012, steps=3)
    # resin: glass with a blue depth
    m, k = material('resin')
    if k:
        k.set(Base_Color=srgb('#ffffff'), Roughness=0.03, IOR=1.5, Transmission_Weight=1.0)
        v = k.coords()
        k.link(k.bump(k.noise(v, 3.0, 3, 0.5, 0.6), 0.10, 0.03), k.bsdf.inputs['Normal'])
        vol = k.new('VolumeAbsorption')
        vol.inputs['Color'].default_value = srgb('#2f9be0')
        vol.inputs['Density'].default_value = 2.1
        k.link(vol.outputs[0], k.out.inputs['Volume'])
        # let light through to the bed instead of leaving it in shadow
        lp, tr, mx = k.new('LightPath'), k.new('BsdfTransparent'), k.new('MixShader')
        k.link(lp.outputs['Is Shadow Ray'], mx.inputs[0])
        k.link(k.bsdf.outputs[0], mx.inputs[1])
        k.link(tr.outputs[0], mx.inputs[2])
        k.link(mx.outputs[0], k.out.inputs[0])
    outline(shapes(f + 0.004), T - 0.022, m, (0, 0, 0.016))
    # what lies under the resin: pale plaster, so that light comes back up
    bed, b = material('river bed')
    if b:
        v = b.coords()
        q = b.noise(v, 4.5, 7, 0.62, 0.8)
        b.link(b.ramp(q, [(0.35, '#2f7fae'), (0.55, '#8fd0e4'), (0.72, '#f1fbff')]), b.bsdf.inputs['Base Color'])
        b.set(Roughness=0.8)
    outline([[(-W / 2 + .01, -D / 2 + .01), (W / 2 - .01, -D / 2 + .01), (W / 2 - .01, D / 2 - .01), (-W / 2 + .01, D / 2 - .01)]], 0.02, bed, (0, 0, -0.01))
    # gauges
    brass = brushed('gauge brass', '#d8a24c', 0.22, turned=True, strength=0.05)
    dead = plain('gauge dark', '#1a1c20', 0.4, 0.6)
    lamp = glow('gauge lamp', '#fff1c9', 5)
    for i, (x, y) in enumerate(GAUGES):
        off = i == DOWN
        metal = dead if off else brass
        tilt = (0, 0, 0) if not off else (0, 58, 25)
        with at((x + (0.12 if off else 0), y, T - 0.012 + (0.055 if off else 0)), tilt):
            rod(0.075, 0.03, metal, bevel=0.008)
            rod(0.02, 0.24, metal, (0, 0, 0.03))
            rod(0.05, 0.07, metal, (0, 0, 0.27), bevel=0.012)
            lathe([(0.034, 0), (0.034, 0.012), (0.02, 0.024), (0, 0.028)], plain('glass off', '#3a3d42', 0.2) if off else lamp, (0, 0, 0.338), steps=32)


def shot(ratio):
    ambient('#dfe9f5', 0.3)
    sweep_floor(plain('blue grey paper', '#4b6076', 0.6, wear=0.05, grain=0.06, grain_scale=50, scale=1), back=9, place=(0, 0, -0.012))
    build()
    softbox((-3.5, 5, 4), (0, 0, 0), (6, 2.6), 760, '#fff0da')
    softbox((4.5, 1.5, 3), (0, 0, 0), (1.5, 4), 260, '#d3e5ff')
    softbox((0, -4, 5), (0, 0, 0), (4, 3), 190)
    camera((-1.6, -4.6, 3.9), (0.08, -0.05, 0.12), 60, 3.2, (0.0, -0.1, 0.35), roll=4)
    return dict(exposure=0.0)
