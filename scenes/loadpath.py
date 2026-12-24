"""loadpath: a steel frame of rolled sections, bolted together. One line of load is painted."""
import math
from studio import *


def section(length, h, b, tw, tf, mat, place, turn):
    """A rolled H section along z, with the small round between web and flange."""
    r = tf * 0.9
    q = []
    # one quarter, mirrored four times
    def fillet(cx, cy, a0, a1):
        return [(cx + r * math.cos(a0 + (a1 - a0) * k / 4), cy + r * math.sin(a0 + (a1 - a0) * k / 4)) for k in range(5)]
    pts = [(b / 2, h / 2), (-b / 2, h / 2), (-b / 2, h / 2 - tf)]
    pts += fillet(-tw / 2 - r, h / 2 - tf - r, math.pi / 2, 0)
    pts += fillet(-tw / 2 - r, -h / 2 + tf + r, 0, -math.pi / 2)
    pts += [(-b / 2, -h / 2 + tf), (-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, -h / 2 + tf)]
    pts += fillet(tw / 2 + r, -h / 2 + tf + r, 3 * math.pi / 2, math.pi)
    pts += fillet(tw / 2 + r, h / 2 - tf - r, math.pi, math.pi / 2)
    pts += [(b / 2, h / 2 - tf)]
    n = len(pts)
    v = [(x, y, 0) for x, y in pts] + [(x, y, length) for x, y in pts]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    import bmesh
    m = mesh('section', v, f)
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 4])
    bm.to_mesh(m)
    bm.free()
    for p in m.polygons:
        p.use_smooth = True
    m.set_sharp_from_angle(angle=math.radians(30))
    return add('section', m, mat, place, turn)


def primer(name, color, worn='#7a3a2a'):
    m, n = material(name)
    if not n:
        return m
    v = n.coords()
    big = n.noise(v, 0.9, 8, 0.65)
    fine = n.noise(v, 14, 6, 0.7)
    c = n.mix(n.ramp(big, [(0.42, 0.0), (0.70, 0.75)]), color, worn)
    n.link(c, n.bsdf.inputs['Base Color'])
    n.link(n.math('ADD', n.math('MULTIPLY', fine, 0.25), 0.36), n.bsdf.inputs['Roughness'])
    n.link(n.bump(fine, 0.12, 0.01), n.bsdf.inputs['Normal'])
    return m


def build(nx=3, ny=2, nz=3, bay=(3.0, 2.6, 2.0)):
    red = primer('red oxide', '#8c2f1c', '#6d2417')
    hot = primer('marked', '#f2b31b', '#e09a12')
    steel = plain('galvanised', '#aeb4ba', 0.36, 1.0, wear=0.15, scale=14)
    bx, by, bz = bay
    H, B = 0.30, 0.28
    path = (1, 0)                       # the column the load runs down
    ox, oy = -nx * bx / 2, -ny * by / 2
    for i in range(nx + 1):
        for j in range(ny + 1):
            top = nz * bz + 0.15
            if i == nx and j == 0:
                top = (nz - 1) * bz + 0.15
            section(top, H, B, 0.03, 0.045, hot if (i, j) == path else red, (ox + i * bx, oy + j * by, 0.04), (0, 0, 0))
            box((0.52, 0.52, 0.04), steel, (ox + i * bx, oy + j * by, 0), bevel=0.006)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rod(0.03, 0.09, steel, (ox + i * bx + sx * 0.2, oy + j * by + sy * 0.2, 0.03), bevel=0.006, steps=6)
    for k in range(1, nz + 1):
        z = k * bz
        for j in range(ny + 1):
            for i in range(nx):
                if k == nz and i == nx - 1 and j == 0:
                    continue
                marked = k == nz and j == 0 and i in (0, 1) and nz
                section(bx - B - 0.02, 0.34, 0.17, 0.022, 0.032, hot if (marked and i == 1) else red, (ox + i * bx + B / 2 + 0.01, oy + j * by, z - 0.17), (90, 0, 90))
                for e, s in ((B / 2 + 0.012, 1), (bx - B / 2 - 0.012, -1)):
                    box((0.02, 0.2, 0.42), steel if False else red, (ox + i * bx + e, oy + j * by, z - 0.38), bevel=0.003)
                    for q in (-1, 1):
                        for h in (-0.3, -0.17, -0.04):
                            rod(0.017, 0.03, steel, (ox + i * bx + e + s * 0.008, oy + j * by + q * 0.068, z + h), (0, 90 * s, 0), bevel=0.003, steps=6)
        for i in range(nx + 1):
            for j in range(ny):
                if k == nz and i == nx and j == 0:
                    continue
                section(by - 0.05, 0.30, 0.15, 0.02, 0.028, red, (ox + i * bx, oy + j * by + 0.025, z - 0.19), (-90, 0, 0))
        # floor joists on the lower levels
        if k < nz:
            for i in range(nx):
                for q in (1, 2):
                    section(ny * by, 0.18, 0.09, 0.014, 0.02, red, (ox + (i + q / 3) * bx, oy, z - 0.09), (-90, 0, 0))
    # bracing rods in one bay
    for a, b in (((nx - 1, 0), (nx, 0)),):
        for k in range(nz - 1):
            p0, p1 = (ox + a[0] * bx + 0.14, oy, k * bz + 0.25), (ox + b[0] * bx - 0.14, oy, (k + 1) * bz - 0.4)
            q0, q1 = (p1[0], oy + 0.03, p0[2]), (p0[0], oy + 0.03, p1[2])
            wire([p0, p1], 0.028, steel, smooth=False)
            wire([q0, q1], 0.028, steel, smooth=False)


def concrete(name, color, scale=0.6):
    m, n = material(name)
    if not n:
        return m
    v = n.coords()
    big = n.noise(v, scale, 10, 0.6)
    fine = n.noise(v, scale * 60, 6, 0.75)
    n.link(n.mix(n.ramp(big, [(0.35, 0.0), (0.7, 1.0)]), color, '#ffffff', 'MULTIPLY') if False else n.mix(n.math('MULTIPLY', big, 0.5), color, '#8f8d88'), n.bsdf.inputs['Base Color'])
    n.link(n.math('ADD', n.math('MULTIPLY', big, 0.35), 0.42), n.bsdf.inputs['Roughness'])
    n.link(n.bump(fine, 0.18, 0.02), n.bsdf.inputs['Normal'])
    return m


def sky(elevation, rotation, strength):
    """Daylight from a real sky, with the sun in it."""
    t = bpy.context.scene.world.node_tree
    n = t.nodes.new('ShaderNodeTexSky')
    for kind in ('MULTIPLE_SCATTERING', 'NISHITA'):
        try:
            n.sky_type = kind
            break
        except TypeError:
            pass
    n.sun_elevation, n.sun_rotation = math.radians(elevation), math.radians(rotation)
    n.sun_size = math.radians(1.0)
    b = t.nodes.get('Background')
    b.inputs[1].default_value = strength
    t.links.new(n.outputs[0], b.inputs[0])


def shot(ratio):
    sky(24, 215, 0.12)
    v = [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)]
    add('yard', mesh('yard', v, [(0, 1, 2, 3)]), concrete('floor', '#9a9790'))
    build()
    if ratio < 1:
        camera((-4.3, -6.9, 2.3), (-0.35, -0.9, 4.1), 30, 2.0, (-1.5, -2.75, 4.0))
    else:
        camera((-4.15, -6.7, 2.55), (0.35, -0.9, 4.35), 34, 2.0, (-1.5, -2.75, 4.0))
    return dict(exposure=-0.55)
