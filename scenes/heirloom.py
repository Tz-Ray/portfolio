"""heirloom: a box in a box in a box. The smallest one is locked."""
import math
from studio import *
from escapement import rounded


def case(size, wall, height, wood_, lining, brass, place, turn, lid=True):
    """An open box with a lined inside and a brass edge."""
    w, d = size
    with at(place, (0, 0, turn)):
        o = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        i = [(-w / 2 + wall, -d / 2 + wall), (-w / 2 + wall, d / 2 - wall), (w / 2 - wall, d / 2 - wall), (w / 2 - wall, -d / 2 + wall)]
        outline([rounded(o, 0.03, 4), i], height, wood_, (0, 0, 0), bevel=0.012, steps=3)
        box((w - 2 * wall + 0.01, d - 2 * wall + 0.01, 0.03), lining, (0, 0, 0.02), bevel=0)
        t = 0.012
        for s in (-1, 1):   # lined walls
            box((w - 2 * wall, t, height - 0.05), lining, (0, s * (d / 2 - wall - t / 2), 0.03), bevel=0)
            box((t, d - 2 * wall, height - 0.05), lining, (s * (w / 2 - wall - t / 2), 0, 0.03), bevel=0)
        # brass line let into the rim
        a, b = wall * 0.36, wall * 0.52
        rim = lambda q: [(-w / 2 + q, -d / 2 + q), (w / 2 - q, -d / 2 + q), (w / 2 - q, d / 2 - q), (-w / 2 + q, d / 2 - q)]
        outline([rim(a), list(reversed(rim(b)))], 0.004, brass, (0, 0, height - 0.002))
        for s in (-1, 1):   # brass corners on the front
            box((0.05, 0.014, height * 0.98), brass, (s * (w / 2 - 0.028), -d / 2 - 0.002, height * 0.01), bevel=0.004)


def panel(size, wood_, brass, place, turn):
    w, d = size
    with at(place, turn):
        box((w, d, 0.09), wood_, (0, 0, 0), bevel=0.02)
        rim = lambda q: [(-w / 2 + q, -d / 2 + q), (w / 2 - q, -d / 2 + q), (w / 2 - q, d / 2 - q), (-w / 2 + q, d / 2 - q)]
        outline([rim(0.10), list(reversed(rim(0.115)))], 0.004, brass, (0, 0, 0.0885))


def key(brass, place, turn):
    with at(place, turn):
        r = 0.034
        rod(r, 0.86, brass, (0, 0, 0), (0, 90, 0), bevel=0.008, steps=40)
        lathe([(r, 0), (0.055, 0.012), (0.055, 0.035), (r, 0.05), (r, 0.07), (0.048, 0.08), (0.048, 0.1), (r, 0.11)], brass, (0.02, 0, 0), (0, 90, 0), steps=48)
        # the bow: three rings
        for a in (90, 180, 270):
            x, y = -0.13 + 0.105 * math.cos(math.radians(a)), 0.105 * math.sin(math.radians(a))
            wire([(x + 0.085 * math.cos(t), y + 0.085 * math.sin(t), 0) for t in [2 * math.pi * k / 16 for k in range(16)]], 0.026, brass, closed=True)
        bit = [(0.66, -0.02), (0.66, -0.27), (0.72, -0.27), (0.72, -0.20), (0.755, -0.20), (0.755, -0.27), (0.83, -0.27), (0.83, -0.13), (0.79, -0.13), (0.79, -0.09), (0.83, -0.09), (0.83, -0.02)]
        outline([bit], 0.034, brass, (0, 0, -0.017), bevel=0.004)


def build(lid=True):
    outer = wood('rosewood', '#a45a36', '#7f3d22', '#4f2313', 0.8, 'X', 0.26, rings=8, coat=0.5)
    oak = wood('oak', '#d09a5c', '#b58046', '#8c5e30', 0.9, 'X', 0.3, rings=8, coat=0.4)
    maple = wood('maple', '#ecc992', '#ddb274', '#bd8c4e', 1.0, 'X', 0.3, rings=6, coat=0.5)
    ebony = wood('ebony', '#4a3a30', '#33271f', '#1d1511', 1.2, 'X', 0.22, rings=7, coat=0.7)
    velvet, n = material('velvet')
    if n:
        n.set(Base_Color=srgb('#1d7a66'), Roughness=0.95, Sheen_Weight=0.35, Sheen_Roughness=0.35)
        n.link(n.bump(n.noise(n.coords(), 120, 3, 0.7), 0.25, 0.004), n.bsdf.inputs['Normal'])
    brass = brushed('fitting brass', '#d9a751', 0.2, (20, 60, 60), 0.05)
    case((3.3, 2.3), 0.13, 1.0, outer, velvet, brass, (0, 0, 0), 0)
    case((2.5, 1.65), 0.11, 0.98, oak, velvet, brass, (0.04, 0.02, 0.05), 3)
    case((1.78, 1.12), 0.095, 0.99, maple, velvet, brass, (0.05, 0.03, 0.1), -3)
    # the last box, shut, with a keyhole
    with at((0.06, 0.02, 0.36), (0, 0, 5)):
        box((1.16, 0.62, 0.86), ebony, (0, 0, 0), bevel=0.025)
        box((1.17, 0.63, 0.012), brass, (0, 0, 0.6), bevel=0.002)
        with at((0, 0, 0.858)):
            plate = rounded([(-0.17, -0.11), (0.17, -0.11), (0.17, 0.11), (-0.17, 0.11)], 0.05)
            outline([plate], 0.014, brass, bevel=0.004)
            hole = plain('keyhole', '#030303', 0.9)
            rod(0.034, 0.003, hole, (0, 0.022, 0.0135), bevel=0, steps=32)
            outline([[(-0.014, 0.02), (-0.026, -0.065), (0.026, -0.065), (0.014, 0.02)]], 0.003, hole, (0, 0, 0.0135))
    if lid:
        panel((3.3, 2.3), outer, brass, (2.35, 0.62, 0.36), (0, -62, 6))
    key(brass, (-0.75, -1.78, 0.045), (0, 0, -20))


def shot(ratio):
    ambient('#e8f4ee', 0.30)
    sweep_floor(plain('green baize', '#1d5a4a', 0.85, wear=0.05, grain=0.2, grain_scale=120), back=9, place=(0, 0, 0))
    build()
    softbox((-4.5, 4, 5.5), (0, 0, 0.5), (4.2, 3.0), 820, '#ffe9cc')
    softbox((5.5, -1, 4), (0, 0, 0.5), (2, 4), 260, '#d9eaff')
    softbox((-1, -5, 5), (0, 0, 0.3), (5, 3), 330, '#fff2df')
    camera((-2.9, -6.1, 5.6), (0.20, -0.42, 0.34), 51, 3.2, (0.0, -0.2, 1.1), roll=5)
    return dict(exposure=0.0)
