"""A small photo studio for Blender: materials, shapes, lights and a camera.

Every scene file has build(at) for its object and shot() for its set, so the opening picture
can put all the objects on one table.
"""
import math
import os
import random
import bpy
from mathutils import Vector

FONTS = '/mnt/c/Windows/Fonts/'     # where Windows keeps them, seen from WSL


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    world = bpy.data.worlds.new('world')
    bpy.context.scene.world = world
    world.use_nodes = True


def srgb(value):
    """'#rrggbb' to the linear colour Blender wants."""
    out = []
    for i in (1, 3, 5):
        c = int(value[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1)


# ---------------------------------------------------------------- materials

class Nodes:
    """Shorthand for building a node tree."""

    def __init__(self, material):
        self.tree = material.node_tree
        self.out = next((n for n in self.tree.nodes if n.type == 'OUTPUT_MATERIAL'), None) or self.tree.nodes.new('ShaderNodeOutputMaterial')
        self.bsdf = next((n for n in self.tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) or self.tree.nodes.new('ShaderNodeBsdfPrincipled')
        self.tree.links.new(self.bsdf.outputs[0], self.out.inputs[0])

    def new(self, kind, **settings):
        node = self.tree.nodes.new('ShaderNode' + kind)
        for key, value in settings.items():
            if hasattr(node, key):
                setattr(node, key, value)
            else:
                node.inputs[key.replace('_', ' ')].default_value = value
        return node

    def link(self, a, b):
        self.tree.links.new(a, b)

    def set(self, **values):
        for key, value in values.items():
            self.bsdf.inputs[key.replace('_', ' ')].default_value = value

    def coords(self, scale=(1, 1, 1), rotation=(0, 0, 0), kind='Object', offset=None):
        tc = self.new('TexCoord')
        m = self.new('Mapping')
        m.inputs['Scale'].default_value = scale
        m.inputs['Rotation'].default_value = rotation
        if offset:
            m.inputs['Location'].default_value = offset
        self.link(tc.outputs[kind], m.inputs['Vector'])
        return m.outputs[0]

    def noise(self, vector, scale, detail=6, rough=0.6, distortion=0):
        n = self.new('TexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        n.inputs['Distortion'].default_value = distortion
        if vector is not None:
            self.link(vector, n.inputs['Vector'])
        return n.outputs[0]

    def ramp(self, value, stops):
        r = self.new('ValToRGB')
        while len(r.color_ramp.elements) < len(stops):
            r.color_ramp.elements.new(0.5)
        for e, (p, c) in zip(r.color_ramp.elements, stops):
            e.position = p
            e.color = srgb(c) if isinstance(c, str) else (c, c, c, 1)
        self.link(value, r.inputs[0])
        return r.outputs[0]

    def math(self, op, a, b=None):
        m = self.new('Math', operation=op)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                self.link(v, m.inputs[i])
        return m.outputs[0]

    def mix(self, factor, a, b, blend='MIX'):
        m = self.new('Mix', data_type='RGBA', blend_type=blend)
        ins = [s for s in m.inputs if s.enabled]
        for sock, v in zip(ins, (factor, a, b)):
            if isinstance(v, (int, float)) and sock.type == 'VALUE':
                sock.default_value = v
            elif isinstance(v, str):
                sock.default_value = srgb(v)
            else:
                self.link(v, sock)
        return next(s for s in m.outputs if s.enabled)

    def bump(self, height, strength=0.2, distance=0.01, after=None):
        b = self.new('Bump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = distance
        self.link(height, b.inputs['Height'])
        if after is not None:
            self.link(after, b.inputs['Normal'])
        return b.outputs[0]


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, Nodes(m)


def plain(name, color, rough=0.5, metal=0.0, wear=0.12, grain=0.0, grain_scale=300, scale=6, **more):
    """One colour with uneven gloss, so it never looks like computer plastic."""
    m, n = material(name)
    if not n:
        return m
    n.set(Base_Color=srgb(color), Metallic=metal, **more)
    v = n.coords()
    a = n.noise(v, scale, 8, 0.65)
    r = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', a, 0.5), wear * 2), rough)
    n.link(r, n.bsdf.inputs['Roughness'])
    if grain:
        n.link(n.bump(n.noise(v, grain_scale, 3, 0.7), grain, 0.002), n.bsdf.inputs['Normal'])
    return m


def brushed(name, color, rough=0.28, direction=(1, 90, 90), strength=0.12, turned=False):
    """Metal with brush marks: straight, or in circles as from a lathe."""
    m, n = material(name)
    if not n:
        return m
    n.set(Base_Color=srgb(color), Metallic=1.0, Anisotropic=0.55)
    if turned:
        tc = n.new('TexCoord')
        sep = n.new('SeparateXYZ')
        n.link(tc.outputs['Object'], sep.inputs[0])
        rr = n.math('SQRT', n.math('ADD', n.math('POWER', sep.outputs[0], 2), n.math('POWER', sep.outputs[1], 2)))
        comb = n.new('CombineXYZ')
        n.link(rr, comb.inputs[0])
        n.link(sep.outputs[2], comb.inputs[2])
        fine = n.noise(comb.outputs[0], 140, 4, 0.7)
        tangent = n.new('Tangent', direction_type='RADIAL', axis='Z')
        n.link(tangent.outputs[0], n.bsdf.inputs['Tangent'])
    else:
        fine = n.noise(n.coords(direction), 6, 5, 0.75)
    r = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', fine, 0.5), 0.35), rough)
    n.link(r, n.bsdf.inputs['Roughness'])
    n.link(n.bump(fine, strength, 0.003), n.bsdf.inputs['Normal'])
    return m


def wood(name, light, mid, dark, scale=1.0, along='X', rough=0.42, coat=0.0, rings=9.0, offset=(0, 0, 0)):
    m, n = material(name)
    if not n:
        return m
    stretch = {'X': (0.12, 1, 1), 'Y': (1, 0.12, 1), 'Z': (1, 1, 0.12)}[along]
    v = n.coords(tuple(s * scale for s in stretch), offset=offset)
    warp = n.noise(v, 1.6, 4, 0.55, 0.6)
    bands = n.math('FRACT', n.math('MULTIPLY', warp, rings))
    soft = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('MULTIPLY', bands, 2), 1))
    base = n.ramp(soft, [(0.0, dark), (0.35, mid), (1.0, light)])
    fibre = n.noise(n.coords(tuple(s * scale for s in {'X': (1.2, 60, 60), 'Y': (60, 1.2, 60), 'Z': (60, 60, 1.2)}[along])), 2.2, 5, 0.7)
    color = n.mix(0.5, base, n.ramp(fibre, [(0.3, '#6b6b6b'), (0.62, '#ffffff')]), 'MULTIPLY')
    n.link(color, n.bsdf.inputs['Base Color'])
    n.link(n.math('ADD', n.math('MULTIPLY', fibre, 0.22), rough - 0.11), n.bsdf.inputs['Roughness'])
    n.link(n.bump(fibre, 0.22, 0.004), n.bsdf.inputs['Normal'])
    n.set(Coat_Weight=coat, Coat_Roughness=0.12)
    return m


def glow(name, color, strength):
    m, n = material(name)
    if n:
        n.set(Base_Color=srgb(color), Emission_Color=srgb(color), Emission_Strength=strength)
    return m


def glass(name, color='#ffffff', rough=0.0, ior=1.5):
    m, n = material(name)
    if n:
        n.set(Base_Color=srgb(color), Roughness=rough, IOR=ior, Transmission_Weight=1.0)
    return m


# ---------------------------------------------------------------- shapes

ROOT = None  # what new objects are attached to


class at:
    """with at((x, y, z), turn, scale): everything made inside hangs on one handle."""

    def __init__(self, place=(0, 0, 0), turn=(0, 0, 0), scale=1.0):
        self.args = place, turn, scale

    def __enter__(self):
        global ROOT
        self.before = ROOT
        e = bpy.data.objects.new('handle', None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = self.before
        e.location, e.rotation_euler, e.scale = self.args[0], [math.radians(a) for a in self.args[1]], [self.args[2]] * 3
        ROOT = e
        return e

    def __exit__(self, *_):
        global ROOT
        ROOT = self.before


def add(name, data, mat=None, place=(0, 0, 0), turn=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.parent = ROOT
    o.location = place
    o.rotation_euler = [math.radians(a) for a in turn]
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if mat and not data.materials:
        data.materials.append(mat)
    return o


def soften(o, width, segments=3, angle=35):
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width, b.segments, b.limit_method, b.angle_limit = width, segments, 'ANGLE', math.radians(angle)
    b.harden_normals = True
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def mesh(name, verts, faces, smooth=None):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.validate()
    m.update()
    if smooth is not None:
        for p in m.polygons:
            p.use_smooth = True
        m.set_sharp_from_angle(angle=math.radians(smooth))
    return m


def box(size, mat, place=(0, 0, 0), turn=(0, 0, 0), bevel=0.01, segments=3):
    """A box standing on its place."""
    x, y, z = size[0] / 2, size[1] / 2, size[2]
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = add('box', mesh('box', v, f), mat, place, turn)
    return soften(o, bevel, segments) if bevel else o


def lathe(profile, mat, place=(0, 0, 0), turn=(0, 0, 0), steps=96, smooth=32, scale=1):
    """Turn a profile [(radius, height), ...] around the z axis."""
    v, f, n = [], [], len(profile)
    for i in range(steps):
        a = 2 * math.pi * i / steps
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for i in range(steps):
        j = (i + 1) % steps
        f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    m = mesh('lathe', v, f)
    import bmesh
    b = bmesh.new()
    b.from_mesh(m)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(m)
    b.free()
    for p in m.polygons:
        p.use_smooth = True
    m.set_sharp_from_angle(angle=math.radians(smooth))
    return add('lathe', m, mat, place, turn, scale)


def rod(radius, height, mat, place=(0, 0, 0), turn=(0, 0, 0), bevel=None, steps=64, hole=0):
    b = min(radius, height) * 0.12 if bevel is None else bevel
    arc = [(radius - b + b * math.sin(t), height - b + b * math.cos(t)) for t in (0, 0.4, 0.8, 1.2, math.pi / 2)] if b else [(radius, height)]
    low = [(r, height - z) for r, z in reversed(arc)]
    profile = [(hole, 0)] + low + arc + [(hole, height)] + ([(hole, 0)] if hole else [])
    return lathe(profile, mat, place, turn, steps, 50)


def outline(shapes, thick, mat, place=(0, 0, 0), turn=(0, 0, 0), bevel=0.0, steps=2, scale=1):
    """A flat plate cut from closed outlines; outlines inside others are holes."""
    c = bpy.data.curves.new('plate', 'CURVE')
    c.dimensions, c.fill_mode = '2D', 'BOTH'
    c.extrude, c.bevel_depth, c.bevel_resolution = max(0.0001, thick / 2 - bevel), bevel, steps
    c.offset = -bevel
    for pts in shapes:
        s = c.splines.new('POLY')
        s.points.add(len(pts) - 1)
        for p, (x, y) in zip(s.points, pts):
            p.co = (x, y, 0, 1)
        s.use_cyclic_u = True
    return add('plate', c, mat, (place[0], place[1], place[2] + thick / 2), turn, scale)


def wire(points, radius, mat, closed=False, smooth=True, place=(0, 0, 0), turn=(0, 0, 0), res=8, ends=True):
    c = bpy.data.curves.new('wire', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', radius, 4, ends
    c.resolution_u = res
    s = c.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        s.bezier_points.add(len(points) - 1)
        for p, q in zip(s.bezier_points, points):
            p.co = q
            p.handle_left_type = p.handle_right_type = 'AUTO'
    else:
        s.points.add(len(points) - 1)
        for p, q in zip(s.points, points):
            p.co = (*q, 1)
    s.use_cyclic_u = closed
    return add('wire', c, mat, place, turn)


_fonts = {}


def text(body, size, mat, place=(0, 0, 0), turn=(0, 0, 0), font=None, thick=0.0, align='CENTER', bold=0.0):
    c = bpy.data.curves.new('text', 'FONT')
    c.body, c.size, c.extrude, c.offset = body, size, thick, bold
    c.align_x, c.align_y = align, 'CENTER'
    if font:
        if font not in _fonts:
            _fonts[font] = bpy.data.fonts.load(font if font.startswith('/') else FONTS + font)
        c.font = _fonts[font]
    return add('text', c, mat, place, turn)


def circle(r, n=64, x=0, y=0, start=0):
    return [(x + r * math.cos(start + 2 * math.pi * i / n), y + r * math.sin(start + 2 * math.pi * i / n)) for i in range(n)]


def sweep_floor(mat, depth=30, back=6, height=14, radius=4, width=60, place=(0, 0, 0)):
    """A paper backdrop: floor, curve and wall in one."""
    pts = [(-depth, 0)] + [(back + radius * math.sin(t), radius - radius * math.cos(t)) for t in [i * math.pi / 2 / 24 for i in range(25)]] + [(back + radius, height)]
    v = [(x, y, z) for y, z in pts for x in (-width / 2, width / 2)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
    return add('sweep', mesh('sweep', v, f, 60), mat, place)


# ---------------------------------------------------------------- light and camera

def ambient(color='#ffffff', strength=0.2):
    b = bpy.context.scene.world.node_tree.nodes.get('Background')
    b.inputs[0].default_value = srgb(color)
    b.inputs[1].default_value = strength


def softbox(place, aim, size, power, color='#ffffff', shape=None, spread=180, hidden=True):
    l = bpy.data.lights.new('softbox', 'AREA')
    l.energy, l.color, l.spread = power, srgb(color)[:3], math.radians(spread)
    l.shape = 'RECTANGLE' if isinstance(size, tuple) else 'DISK'
    if isinstance(size, tuple):
        l.size, l.size_y = size
    else:
        l.size = size
    o = bpy.data.objects.new('softbox', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = place
    o.rotation_euler = (Vector(aim) - Vector(place)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = not hidden
    return o


def sun(turn, power, color='#ffffff', angle=0.6):
    l = bpy.data.lights.new('sun', 'SUN')
    l.energy, l.color, l.angle = power, srgb(color)[:3], math.radians(angle)
    o = bpy.data.objects.new('sun', l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in turn]
    return o


def camera(place, aim, lens=70, fstop=None, focus=None, roll=0, shift=(0, 0)):
    c = bpy.data.cameras.new('camera')
    c.lens, c.shift_x, c.shift_y = lens, *shift
    c.clip_start, c.clip_end = 0.01, 1000
    o = bpy.data.objects.new('camera', c)
    bpy.context.scene.collection.objects.link(o)
    o.location = place
    q = (Vector(aim) - Vector(place)).to_track_quat('-Z', 'Y')
    o.rotation_euler = q.to_euler()
    if roll:
        o.rotation_euler.rotate_axis('Z', math.radians(roll))
    if fstop:
        c.dof.use_dof = True
        c.dof.aperture_fstop = fstop
        c.dof.focus_distance = (Vector(focus or aim) - Vector(place)).length
        c.dof.aperture_blades = 9
    bpy.context.scene.camera = o
    return o


def shoot(path, size, samples, exposure=0.0, look='AgX - Medium High Contrast', threads=6, view='AgX'):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 10
    s.cycles.transmission_bounces = 10
    s.cycles.sample_clamp_indirect = 8
    s.cycles.blur_glossy = 0.6
    s.render.threads_mode, s.render.threads = 'FIXED', threads
    s.render.resolution_x, s.render.resolution_y = size
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = view
    try:
        s.view_settings.look = look
    except TypeError:
        print('looks:', [i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items])
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'PNG'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
