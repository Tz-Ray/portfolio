"""upset: a plane of magnetic core memory, the kind that flew to the Moon. One bit has been hit."""
import math
import random
from studio import *


def build(nx=26, ny=18, hit=(11, 7)):
    ferrite = plain('ferrite', '#3a3532', 0.3, wear=0.12, grain=0.25, grain_scale=60, scale=9)
    copper = brushed('copper', '#d98a5b', 0.24, (6, 60, 60), 0.05)
    red = plain('enamel red', '#a8301f', 0.3, wear=0.08, Coat_Weight=0.6)
    board = plain('phenolic', '#6b3a1e', 0.42, wear=0.1, grain=0.3, grain_scale=40)
    tin = plain('solder', '#c9ccd0', 0.26, 1.0, wear=0.12, scale=20)
    lit = glow('struck core', '#ff3d00', 1.5)
    p, r = 0.1, 0.036
    rnd = random.Random(4)
    # one ring: a short tube with softened edges
    a, b, half, e = r * 0.56, r, r * 0.34, r * 0.13
    ring = [(a + e, -half), (b - e, -half), (b, -half + e), (b, half - e), (b - e, half), (a + e, half), (a, half - e), (a, -half + e), (a + e, -half)]
    first = lathe(ring, ferrite, steps=40, smooth=80)
    data = first.data
    bpy.data.objects.remove(first)
    hot = data.copy()
    hot.materials.clear()
    hot.materials.append(lit)
    ox, oy = -(nx - 1) * p / 2, -(ny - 1) * p / 2
    for i in range(nx):
        for j in range(ny):
            turn = 45 if (i + j) % 2 else -45
            add('core', hot if (i, j) == hit else data, None, (ox + i * p, oy + j * p, r * 1.15 + rnd.uniform(-.001, .001)),
                (90 + rnd.uniform(-5, 5), rnd.uniform(-4, 4), turn + rnd.uniform(-5, 5)))
    ex, ey = -ox + 0.24, -oy + 0.24
    z = r * 1.15
    for j in range(ny):
        y = oy + j * p
        wire([(-ex, y, z), (-ex / 2, y + rnd.uniform(-.002, .002), z - .004), (0, y, z - .005), (ex / 2, y + rnd.uniform(-.002, .002), z - .004), (ex, y, z)], 0.0052, copper)
        for s in (-1, 1):
            lathe([(0, .03), (.012, .028), (.02, .018), (.024, 0)], tin, (s * ex, y, z - 0.02), steps=20, smooth=80)
    for i in range(nx):
        x = ox + i * p
        wire([(x, -ey, z), (x + rnd.uniform(-.002, .002), -ey / 2, z + .006), (x, 0, z + .007), (x + rnd.uniform(-.002, .002), ey / 2, z + .006), (x, ey, z)], 0.0052, copper)
        for s in (-1, 1):
            lathe([(0, .03), (.012, .028), (.02, .018), (.024, 0)], tin, (x, s * ey, z - 0.02), steps=20, smooth=80)
    # the sense wire runs along the diagonals
    for k in range(-ny + 2, nx - 1, 2):
        pts = [(ox + (k + j) * p, oy + j * p, z + (.002 if j % 2 else -.001)) for j in range(ny) if 0 <= k + j < nx]
        if len(pts) > 1:
            wire(pts, 0.0036, red, res=3)
    # the frame that holds the wires
    w = 0.2
    X, Y = ex + w / 2, ey + w / 2
    outer = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    ix, iy = ex - w / 2, ey - w / 2
    outline([outer, [(-ix, -iy), (-ix, iy), (ix, iy), (ix, -iy)]], 0.05, board, (0, 0, -0.03), bevel=0.006)
    outline([[(-ix - .02, -iy - .02), (ix + .02, -iy - .02), (ix + .02, iy + .02), (-ix - .02, iy + .02)]], 0.012, plain('mat black', '#14161a', 0.6), (0, 0, -0.05))
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(0.035, 0.02, brushed('nickel', '#c8c6c0', 0.22, turned=True), (sx * (X - .045), sy * (Y - .045), 0.02), steps=6 * 8)
    return (ox + hit[0] * p, oy + hit[1] * p, z)


def shot(ratio):
    ambient('#5f7ba8', 0.16)
    x, y, z = build()
    l = bpy.data.lights.new('spark', 'POINT')
    l.energy, l.color, l.shadow_soft_size = 0.6, (1, .32, .06), 0.02
    o = bpy.data.objects.new('spark', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z + 0.07)
    softbox((-2.2, 2.6, 1.6), (0, 0, 0), (2.6, 0.9), 170, '#d6e4ff')
    softbox((2.6, 1.2, 0.9), (0, 0, 0), (1.4, 0.6), 40, '#ffd9b0')
    softbox((0, -1.6, 2.6), (0, 0, 0), (2, 1), 26, '#ffffff')
    camera((x + 0.50, y - 1.18, 0.66), (x + 0.10, y + 0.05, 0.03), 60, 1.5, (x, y, z))
    return dict(exposure=0.2)
