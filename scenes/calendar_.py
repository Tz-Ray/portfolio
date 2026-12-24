"""Crimson Calendar: a split-flap clock that has just reached the end of 24 hours."""
import math
from studio import *
from keypath import rounded_rect


def flap(sign, card, white, steel, dark, x, falling=False):
    """One digit on two half plates, with the hinge between them."""
    w, h, gap = 1.12, 0.92, 0.012
    half = lambda up: [(-w / 2, gap), (w / 2, gap), (w / 2, h - 0.08), (w / 2 - 0.08, h), (-w / 2 + 0.08, h), (-w / 2, h - 0.08)] if up else [(-w / 2, -gap), (-w / 2, -h + 0.08), (-w / 2 + 0.08, -h), (w / 2 - 0.08, -h), (w / 2, -h + 0.08), (w / 2, -gap)]
    with at((x, 0, 0), (90, 0, 0)):
        # the plates waiting behind
        for k in range(4):
            outline([half(True)], 0.012, card, (0, 0.006 * k, -0.02 - 0.022 * k), bevel=0.002)
            outline([half(False)], 0.012, card, (0, -0.006 * k, -0.02 - 0.022 * k), bevel=0.002)
        outline([half(True)], 0.014, card, (0, 0, 0), bevel=0.003)
        outline([half(False)], 0.014, card, (0, 0, 0), bevel=0.003)
        text(sign, 2.02, white, (0, -0.01, 0.0142), font='bahnschrift.ttf', thick=0.0005, bold=0.012)
        box((w + 0.02, 2 * gap, 0.012), dark, (0, 0, 0.004), bevel=0)
        for s in (-1, 1):
            rod(0.05, 0.10, steel, (s * (w / 2 + 0.045), 0, 0.0), (0, 0, 0), bevel=0.01, steps=40)
            box((0.05, 0.22, 0.05), steel, (s * (w / 2 + 0.045), 0, -0.02), bevel=0.01)
        if falling:   # a plate on its way down
            with at((0, 0, 0.016), (52, 0, 0)):
                outline([half(True)], 0.012, card, bevel=0.002)


def build():
    crimson = plain('crimson shell', '#93152a', 0.18, wear=0.03, Coat_Weight=0.7, Coat_Roughness=0.05)
    card = plain('flap', '#17181b', 0.42, wear=0.05, grain=0.15, grain_scale=130, scale=10)
    white = plain('flap white', '#f3eee2', 0.55, wear=0.03)
    steel = plain('hinge', '#cfd3d8', 0.18, 1.0, wear=0.04)
    dark = plain('inside', '#0b0b0d', 0.7)
    W, H, D = 6.0, 2.66, 1.7
    with at((0, 0, H / 2 + 0.12), (90, 0, 0)):
        o, i = rounded_rect(W, H, 0.42, 16), list(reversed(rounded_rect(W - 0.34, H - 0.34, 0.27, 16)))
        outline([o, i], D, crimson, (0, 0, -D), bevel=0.05, steps=5)
        outline([rounded_rect(W - 0.32, H - 0.32, 0.27, 12)], 0.05, dark, (0, 0, -0.5))
        outline([rounded_rect(W - 0.3, H - 0.3, 0.27, 12)], 0.05, crimson, (0, 0, -D + 0.02))
    with at((0, 0.22, H / 2 + 0.12)):
        for sign, x in (('2', -1.98), ('4', -0.76), ('0', 0.76), ('0', 1.98)):
            flap(sign, card, white, steel, dark, x, falling=False)
        for z in (-0.3, 0.3):
            rod(0.075, 0.05, white, (0, 0.05, z), (90, 0, 0), bevel=0.012)
    for sx in (-1, 1):
        for y in (0.3, 1.35):
            rod(0.16, 0.14, plain('foot', '#141416', 0.6), (sx * 2.2, y, 0), bevel=0.02)
    # winding wheel at the side
    with at((W / 2 - 0.02, 0.85, H / 2 + 0.12), (0, 90, 0)):
        rod(0.34, 0.2, plain('wheel black', '#1a1b1e', 0.4), bevel=0.03)
        for k in range(36):
            a = 2 * math.pi * k / 36
            box((0.022, 0.03, 0.17), plain('wheel black', '#1a1b1e', 0.4), (0.342 * math.cos(a), 0.342 * math.sin(a), 0.015), (0, 0, math.degrees(a)), bevel=0.004)


def shot(ratio):
    ambient('#e6f4f4', 0.3)
    sweep_floor(plain('teal paper', '#0d5b60', 0.6, wear=0.05, grain=0.06, grain_scale=60), back=8, radius=5)
    with at((0, 0, 0), (0, 0, 16)):
        build()
    softbox((-6, -4, 6.5), (0, 0, 1.2), (3, 3), 900, '#fff0e0')
    softbox((7, 0, 4.5), (0, 0, 1), (1.6, 5), 420, '#c9f0ff')
    softbox((0, 5, 7), (0, 0, 1), (8, 2.4), 900, '#ffffff')
    if ratio > 1:
        camera((-3.7, -13.6, 3.3), (0.0, 0.4, 1.30), 66, 4)
    else:
        camera((-3.4, -14.5, 4.4), (0.1, 0.4, 1.35), 66, 4)
    return dict(exposure=-0.1)
