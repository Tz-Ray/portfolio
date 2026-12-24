"""fluid: smoke lines in a wind tunnel, passing a polished sphere and curling up behind it."""
import math
import random
import numpy as np
from studio import *

R = 0.62


def velocity(p, swirl):
    """Air past a sphere (potential flow), slowed in the wake, with rings of turning air behind it."""
    r2 = (p * p).sum(1)
    r = np.sqrt(r2) + 1e-9
    k = np.clip(R / r, 0, 1) ** 3
    x = p[:, 0]
    u = np.zeros_like(p)
    u[:, 0] = 1 + k / 2 - 1.5 * k * x * x / r2
    u[:, 1] = -1.5 * k * x * p[:, 1] / r2
    u[:, 2] = -1.5 * k * x * p[:, 2] / r2
    side = np.sqrt(p[:, 1] ** 2 + p[:, 2] ** 2)
    wide = R * (0.86 + 0.10 * np.clip(x, 0, None))
    wake = np.exp(-(side / wide) ** 4) * np.clip((x - 0.1) / 0.9, 0, 1) * np.exp(-np.clip(x - 1, 0, None) / 7)
    u[:, 0] *= 1 - 0.62 * wake
    for cx, cy, cz, s, size in swirl:
        d = p - np.array([cx, cy, cz])
        q = (d * d).sum(1)
        g = s * np.exp(-q / size ** 2)
        u[:, 0] += -g * d[:, 2]
        u[:, 2] += g * d[:, 0]
        u[:, 1] += g * d[:, 0] * 0.35
    return u


def build(length=7.4, sheets=((-0.0, 1.0),), lines=46, small=False):
    chrome = brushed('sphere', '#c4cad2', 0.24, turned=True, strength=0.05)
    ball = []
    for i in range(65):
        a = math.pi * i / 64
        ball.append((R * math.sin(a), -R * math.cos(a)))
    lathe(ball, chrome, steps=128, smooth=80)
    rod(0.035, 3.0, plain('sting', '#8b9097', 0.25, 1.0), (0.1, 0, -3.0 - R * 0.9), bevel=0.003)
    rnd = random.Random(9)
    swirl = []
    for i in range(13):
        x = 1.15 + i * 0.62
        up = 1 if i % 2 else -1
        swirl.append((x, rnd.uniform(-.12, .12), up * 0.30 * (1 + 0.05 * i), up * 3.2 * math.exp(-i * 0.10), 0.36 + 0.02 * i))
    start = []
    for y, reach in sheets:
        for i in range(lines):
            z = (i / (lines - 1) - 0.5) * 2.9 * reach
            start.append((-1.35 if small else -2.7, y, z))
    p = np.array(start)
    p[:, 1] += 0.012
    n, dt = int(length / 0.022), 0.022
    track = [p.copy()]
    for _ in range(n):
        a = velocity(p, swirl)
        b = velocity(p + a * dt / 2, swirl)
        p = p + b * dt
        r = np.sqrt((p * p).sum(1))
        m = r < R * 1.02
        p[m] *= (R * 1.02 / r[m])[:, None]
        track.append(p.copy())
    track = np.array(track)
    if small:       # for the table: painted steel wire
        for i in range(track.shape[1]):
            z0 = abs(track[0, i, 2])
            m = plain('flow blue', '#2f6fc4', 0.35, wear=0.05) if z0 > 0.42 else plain('flow red', '#d8502a', 0.35, wear=0.05)
            o = wire([tuple(x) for x in track[::4, i]], 0.017, m, smooth=False)
            o.data.bevel_resolution = 2
        return
    # smoke: bright in the middle of each line, gone at its edges, thinner in the air further on
    m, k = material('smoke')
    lw = k.new('LayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    core = k.math('POWER', k.math('SUBTRACT', 1.0, lw.outputs['Facing']), 2.2)
    tc = k.new('TexCoord')
    sep = k.new('SeparateXYZ')
    k.link(tc.outputs['Object'], sep.inputs[0])
    far = k.math('EXPONENT', k.math('MULTIPLY', k.math('MAXIMUM', k.math('SUBTRACT', sep.outputs[0], 0.4), 0.0), -0.17))
    puff = k.noise(k.coords((0.9, 3, 3)), 1.8, 5, 0.65)
    dens = k.math('MULTIPLY', k.math('MULTIPLY', core, far), k.math('ADD', k.math('MULTIPLY', puff, 1.15), 0.12))
    em = k.new('Emission')
    tint = k.ramp(k.math('ADD', k.math('MULTIPLY', sep.outputs[0], 0.12), 0.35), [(0.0, '#8fb4e8'), (0.4, '#e9f1fb'), (1.0, '#7ea2dc')])
    k.link(tint, em.inputs[0])
    em.inputs[1].default_value = 1.15
    tr, mix = k.new('BsdfTransparent'), k.new('MixShader')
    k.link(dens, mix.inputs[0])
    k.link(tr.outputs[0], mix.inputs[1])
    k.link(em.outputs[0], mix.inputs[2])
    k.link(mix.outputs[0], k.out.inputs[0])
    for i in range(track.shape[1]):
        o = wire([tuple(x) for x in track[::3, i]], 0.021, m, smooth=False, ends=False)
        o.data.bevel_resolution = 3
        for q in o.data.splines[0].points:
            q.radius = 0.8 + 0.42 * max(0.0, q.co[0] + 0.6)


def shot(ratio):
    ambient('#101a2c', 0.35)
    build(19.0, ((0.0, 1.0),), 29)
    back = plain('tunnel wall', '#0b1220', 0.7, wear=0.05)
    sweep_floor(back, depth=40, back=5, height=30, radius=3, width=120, place=(0, 0, -3.4))
    softbox((-4.5, -3.5, 5.0), (0, 0, 0), (2.6, 2.6), 900, '#eaf1ff')
    softbox((3.2, 4.2, 2.2), (0, 0, 0), (3, 1.2), 700, '#ffd2a6')
    softbox((-1, -6, -3), (0, 0, 0), (4, 1.4), 120, '#6f9bff')
    camera((-3.1, -8.6, 2.0), (1.85, 0, -0.10), 56, 2.4, (0.1, -0.35, 0.1))
    s = bpy.context.scene
    s.cycles.transparent_max_bounces = 48
    return dict(exposure=0.0)
