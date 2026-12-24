"""The opening picture: all thirteen objects on one table, seen from a chair on the other side."""
import json
import math
import os
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from studio import *
import calendar_, darkhorse, escapement, fluid, freshet, greenhorn, heirloom, hindsight, keypath, loadpath, recommender, switchback, upset

# name: (build, x, y, turn, scale, lift, height of the label point)
WIDE = {
    'switchback':  (switchback.build, 0.95, 2.55, -8, 0.300, 0.036),
    'loadpath':    (loadpath.build, 3.25, 2.85, 14, 0.185, 0.0),
    'greenhorn':   (greenhorn.build, 5.25, 2.10, -16, 0.400, 0.0),
    'freshet':     (freshet.build, -1.20, 0.42, 12, 0.400, 0.004),
    'escapement':  (escapement.build, 0.95, 0.42, 0, 0.175, 0.052),
    'fluid':       (None, 2.60, 0.95, 6, 0.440, 0.62),
    'calendar':    (calendar_.build, 4.20, 0.55, -13, 0.250, 0.0),
    'heirloom':    (lambda: heirloom.build(False), 5.50, -0.40, -18, 0.360, 0.0),
    'recommender': (recommender.build, -3.30, -0.55, 32, 0.460, 0.028),
    'keypath':     (keypath.build, -1.35, -1.50, -7, 0.160, 0.004),
    'darkhorse':   (lambda: darkhorse.build(False), 0.95, -1.35, 7, 0.190, 0.061),
    'hindsight':   (hindsight.build, 2.90, -0.95, -5, 0.200, 0.080),
    'upset':       (upset.build, 4.35, -1.90, 11, 0.480, 0.026),
}


def flow_model():
    """The sphere again, with the air drawn in bent steel wire."""
    fluid.build(3.1, ((0.0, 0.52),), 11, small=True)
    steel = plain('flow wire', '#c3c8ce', 0.2, 1.0, wear=0.05)
    rod(0.55, 0.06, plain('flow base', '#1c1d20', 0.4, 0.3), (0.1, 0, -1.41), bevel=0.02)


def stage(ratio, objects, view):
    ambient('#eef2f6', 0.32)
    top, n = material('table top')
    v = n.coords()
    a, b = n.noise(v, 0.55, 8, 0.6, 0.4), n.noise(v, 16, 6, 0.75)
    n.link(n.mix(n.math('MULTIPLY', a, 0.6), '#d5d2cb', '#b9b5ad'), n.bsdf.inputs['Base Color'])
    n.link(n.math('ADD', n.math('MULTIPLY', b, 0.2), 0.48), n.bsdf.inputs['Roughness'])
    n.link(n.bump(b, 0.08, 0.01), n.bsdf.inputs['Normal'])
    sweep_floor(top, depth=30, back=30, height=20, radius=8, width=120)
    spots = {}
    for name, (make, x, y, turn, scale, lift) in objects.items():
        with at((x, y, lift), (0, 0, turn), scale) as h:
            (make or flow_model)()
        spots[name] = h
    softbox((-9, 7.5, 7.5), (0.5, 0.5, 0), (7, 5), 2100, '#fff1df')
    softbox((10, 3, 7), (1, 0, 0), (5, 6), 420, '#dbe7ff')
    softbox((0, -9, 9), (1, 0, 0), (8, 4), 260, '#ffffff')
    cam = camera(*view)
    bpy.context.view_layer.update()
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = int(1600), int(1600 / ratio)
    # where each object sits in the picture, for the links on the page
    out = {}
    for name, h in spots.items():
        pts = []
        stack = list(h.children)
        while stack:
            o = stack.pop()
            stack += o.children
            if o.type in ('MESH', 'CURVE', 'FONT'):
                pts += [world_to_camera_view(s, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
        xs, ys = [p.x for p in pts], [1 - p.y for p in pts]
        out[name] = [round(100 * q, 1) for q in (min(xs), min(ys), max(xs), max(ys))]
    with open(f'table-{ratio:.2f}.json', 'w') as f:
        json.dump(out, f, indent=1)
    return dict(exposure=-0.1)


def shot(ratio):
    return stage(ratio, WIDE, ((0.95, -12.6, 11.2), (1.06, 0.98, 0.0), 55, 8, (0.8, -0.2, 0.2)))
