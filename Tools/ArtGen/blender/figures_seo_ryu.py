"""Two people of chapter 3: Ms. Seo at the wheel of her car, and Detective Ryu at the door with his police identity.

    Blender -b --factory-startup -P story_figures.py -- seo_seat|ryu [--preview DIR] [--export]

story_figures.py builds them (see APART there); their pictures are drawn by ../story_faces.py.
"""
import importlib
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dcm  # noqa: E402
import people as pp  # noqa: E402
from people import *  # noqa: E402,F401,F403
from sdf import *  # noqa: E402,F401,F403
import story_cast as cast  # noqa: E402
import story_figures as sf  # noqa: E402
import ink_preview as ink  # noqa: E402

head, ring = sf.head, sf.ring

# The wheel of her car (not part of the figure): its hub, rim radius and lean (the top away from her).
HUB = vec(0.0, -0.50, 0.80)
RIM = 0.175
TILT = 25.0
TURNED = -40.0      # her head, towards the passenger on her right (-x)


def rim_point(degrees):
    """A point of the rim, 0 at the top, positive towards her left (+x)."""
    a, t = math.radians(degrees), math.radians(TILT)
    return HUB + vec(math.sin(a) * RIM, -math.sin(t) * math.cos(a) * RIM, math.cos(t) * math.cos(a) * RIM)


def seo_seat(p):
    """Ms. Seo at the wheel: cushion top at 0.42, both hands on the rim, her head turned to whoever sits beside her."""
    c = 1.012
    head(p, (0, -0.012, c), jaw=0.93, chin=0.92, neck=0.0430, size=1.01)
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.084), (0.0630, 0.095, 0.098)), nape=0.05)
    sf.bob(p, skull, seed=14, part=26, lift=0.013, wave=0.004)

    b = Field((-0.24, -0.22, c - 0.48), (0.24, 0.22, c + 0.02), 0.0045)
    b.add(trunk("f", p.chin, low=-0.470))
    ob = b.object("Blouse", 800)
    shade_from(ob, b)
    p.drawn(ob, "blouse")

    f = Field((-0.36, -0.56, c - 0.60), (0.36, 0.24, c + 0.02), 0.0045)
    f.add(trunk("f", p.chin, wide=0.016, low=-0.500))
    shell = Field((-0.30, -0.26, c - 0.60), (0.30, 0.24, c + 0.02), 0.0045)
    shell.add(trunk("f", p.chin, wide=0.016, low=-0.500))
    f.cut(cone((0, 0.008, c - 0.075), (0, 0.008, c + 0.05), 0.056, 0.060), 0.004)
    f.cut(prism([(0.060, c + 0.03), (0.042, c - 0.075), (0.0, c - 0.215), (-0.042, c - 0.075), (-0.060, c + 0.03)], -0.30, 0.0), 0.003)
    hold = {}
    for sd in (-1, 1):
        # 9 and 3 o'clock, a little low: the palm outside the rim, the fingers round it.
        grip = rim_point(sd * 100)
        shoulder = vec(sd * 0.146, 0.012, c - 0.102)
        wrist = grip + vec(sd * 0.026, 0.064, -0.004)
        elbow = bend(shoulder, wrist, 0.262, 0.232, (sd * 0.7, 0.2, -1.0))
        hold[sd] = (elbow, wrist, grip)
        sf.arm(f, (sd * 0.060, 0.018, c - 0.066), shoulder, elbow, wrist, (0.030, 0.0490, 0.0460, 0.0420, 0.0380, 0.0320), ends=0.030, crook=0.010)
        shell.add(tube([(sd * 0.060, 0.018, c - 0.066), shoulder], [0.030, 0.049], 0.01), 0.03)
    ob = f.object("Coat", 5200)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "coat", on=shell)
    # The blouse's collar, and the jacket's own lapels down to the buttons.
    sf.collar(p, shell, (0, 0.008, c - 0.040), (0.050, 0.048), "blouse", spread=0.030, drop=0.040, stand=0.015, meet=0.008, lift=0.0045)
    for sd in (-1, 1):
        ob = band("Lapel", shell, [(sd * 0.056, -0.02, c - 0.048), (sd * 0.062, -0.09, c - 0.090), (sd * 0.050, -0.13, c - 0.140), (sd * 0.024, -0.14, c - 0.195), (sd * 0.004, -0.14, c - 0.232)],
                  lambda t: 0.012 + 0.032 * math.sin(math.pi * min(t * 1.1, 1.0)), 0.0050, 0.0015, 22)
        p.flat(ob, "trim")
    for sd, (elbow, wrist, grip) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0315, "trim", long=0.048)
        sf.cuff(p, wrist + way * 0.011, way, 0.0262, "blouse", long=0.036)
    elbow, wrist, grip = hold[1]
    way = unit(wrist - elbow)
    sf.cuff(p, wrist + way * 0.022, way, 0.0250, "watch", long=0.016)
    face = unit(np.cross(way, (1, 0, 0)))
    face = face if face[2] > 0 else -face
    at = wrist + way * 0.014 + face * 0.0235
    for name, off, r, colour in (("Watch", 0.0, 0.0125, "metal"), ("Dial", 0.0036, 0.0096, "dial")):
        q = Field(at - 0.03, at + 0.03, 0.0011)
        q.add(cone(at + face * (off - 0.003), at + face * (off + 0.002), r, r))
        ob = q.object(name, 100)
        shade(ob, None, 40)
        p.flat(ob, colour, part=33 if off == 0 else 34)
    for sd, (elbow, wrist, grip) in hold.items():
        sf.give_hand(p, wrist, (-sd * 0.05, -1.0, 0.0), (-sd, 0.0, 0.0), "r" if sd < 0 else "l", elbow, scale=0.88, slim=0.88, curl=(34, 74, 62), fan=2,
                     thumb=((0.45, 0.78, 0.42), (0.55, 0.82, 0.10), (0.45, 0.85, -0.25)), triangles=1700, voxel=0.0013)

    # Slacks: thighs along the cushion, shins down to the pedals.
    seat = 0.42
    j = Field((-0.28, -0.62, 0.06), (0.28, 0.20, seat + 0.26), 0.0055)
    j.add(loft([(seat - 0.002, 0.152, 0.100, 0.110, 0, 0.012), (seat + 0.070, 0.152, 0.100, 0.108, 0, 0.012), (seat + 0.130, 0.122, 0.086, 0.092, 0, 0.012)], square=2.3, round_ends=0.02))
    for sd in (-1, 1):
        ahead = -0.040 if sd < 0 else 0.0
        j.add(tube([(sd * 0.078, 0.010, seat + 0.072), (sd * 0.088, -0.200, seat + 0.082), (sd * 0.090, -0.375 + ahead, seat + 0.095)], [0.080, 0.064, 0.054], 0.02), 0.02)
        j.add(tube([(sd * 0.090, -0.385 + ahead, seat + 0.080), (sd * 0.088, -0.470 + ahead, 0.125)], [0.053, 0.038], 0.02), 0.015)
        j.press([(sd * 0.04, -0.05, seat + 0.17), (sd * 0.11, -0.09, seat + 0.165), (sd * 0.17, -0.04, seat + 0.11)], 0.012, 0.008)
    j.keep(half((0, 0, seat - 0.006), (0, 0, -1)) if False else half((0, 0, 0.10), (0, 0, -1)), 0.004)
    ob = j.object("Slacks", 2200)
    shade_from(ob, j)
    p.flat(ob, "slacks")
    for sd in (-1, 1):
        ahead = -0.040 if sd < 0 else 0.0
        q = Field((-0.06, -0.14, -0.01), (0.06, 0.08, 0.14), 0.0030)
        q.add(loft([(0.012, 0.035, 0.108, 0.050, 0, 0.0), (0.038, 0.038, 0.102, 0.050, 0, 0.0), (0.060, 0.034, 0.064, 0.048, 0, 0.008), (0.110, 0.030, 0.032, 0.036, 0, 0.018)], square=2.3, round_ends=0.010))
        ob = q.object("Shoe", 420)
        shade_from(ob, q)
        m = Matrix.Translation((sd * 0.090, -0.492 + ahead, 0.018)) @ Matrix.Rotation(math.radians(sd * 5), 4, 'Z') @ Matrix.Rotation(math.radians(-8), 4, 'X')
        ob.data.transform(m)
        p.flat(ob, "shoes")

    # The belt: from over her left shoulder across to the right hip, and over the lap.
    strap = band("Belt", shell, [(0.135, 0.070, c - 0.075), (0.122, 0.000, c - 0.048), (0.108, -0.080, c - 0.095), (0.060, -0.130, c - 0.180), (-0.012, -0.125, c - 0.275),
                                 (-0.085, -0.110, c - 0.370), (-0.160, -0.050, c - 0.445)], 0.040, 0.0035, 0.0055, 40)
    p.flat(strap, "belt", part=35)
    strap = band("LapBelt", j, [(-0.165, -0.010, seat + 0.085), (-0.125, -0.070, seat + 0.150), (-0.045, -0.090, seat + 0.165), (0.045, -0.090, seat + 0.165), (0.125, -0.070, seat + 0.150),
                                (0.165, -0.010, seat + 0.085)], 0.038, 0.0035, 0.004, 30)
    p.flat(strap, "belt", part=36)
    sf.block(p, "Buckle", (-0.163, -0.022, seat + 0.100), (0.018, 0.038, 0.048), "shoes", turn("y", -18), r=0.006, part=37)
    sf.block(p, "Tongue", (-0.168, -0.022, seat + 0.124), (0.008, 0.024, 0.016), "buckle", turn("y", -18), r=0.002, part=38)

    sf.rigid(p, ("Face", "Hair"), turn("z", TURNED), p.pivot)


# The identity wallet: two leaves open one above the other, the photo card above and the badge below.
WALLET = vec(-0.097, -0.300, 1.300)


def wallet(p):
    g = cast.CAST["ryu"]["clothes"]["card"]["window"]
    for name, dz in (("LeafTop", 0.0378), ("LeafLow", -0.0378)):
        sf.block(p, name, WALLET + vec(0, 0, dz), (0.090, 0.011, 0.073), "wallet", r=0.004, part=50 if dz > 0 else 51)
    sf.block(p, "Hinge", WALLET + vec(0, 0.003, 0), (0.084, 0.007, 0.008), "wallet", r=0.002, part=52, voxel=0.0012, triangles=80)
    x0, z0, w, h = g
    mid = vec(x0 + w / 2, WALLET[1] - 0.0066, z0 + h / 2)
    q = Field(mid - 0.05, mid + 0.05, 0.0014)
    q.add(brick(tuple(mid), (w, 0.0030, h), 0.001))
    ob = q.object("Card", 200)
    shade(ob, None, 40)
    p.drawn(ob, "card", part=53)
    # The badge: a gold star of eight points round a blue disc, over a gold bar.
    at = WALLET + vec(0, -0.0075, -0.031)
    points = [(at[0] + math.sin(a) * r, at[2] + math.cos(a) * r) for a, r in ((i * math.pi / 8, 0.027 if i % 2 == 0 else 0.0185) for i in range(16))]
    star = Field(at - 0.045, at + 0.045, 0.0010)
    star.add(prism(points[::-1], at[1] - 0.0022, at[1] + 0.0022))
    ob = star.object("Badge", 320)
    shade(ob, None, 40)
    p.flat(ob, "gold", part=54)
    for name, r, y, colour in (("BadgeRing", 0.0130, 0.0030, "emblem"), ("BadgeCore", 0.0060, 0.0048, "gold")):
        q = Field(at - 0.03, at + 0.03, 0.0009)
        q.add(egg((at[0], at[1] - y, at[2]), (r, 0.0022, r)))
        ob = q.object(name, 100)
        shade(ob, None, 40)
        p.flat(ob, colour, part=55 if r > 0.01 else 56)
    sf.block(p, "Plate", at + vec(0, -0.001, -0.033), (0.050, 0.004, 0.011), "gold", r=0.002, part=57, voxel=0.0010, triangles=60)


def ryu(p):
    """Detective Ryu in a doorway at night: his identity held open in one hand, an old notebook in the other."""
    c = 1.546
    head(p, (0, -0.012, c), jaw=1.09, chin=1.10, neck=0.0560, size=1.08, ears=0.88)
    skull = sf.scalp(p, 0.0045)
    window = ((-0.103, 0.090), (0.0660, 0.095, 0.103))
    sf.cap(p, skull, window, nape=0.08)
    sf.mop(p, skull, [(16, 24, 72, 112, 0.005, 0.052), (14, 8, 63, 96, 0.012, 0.050)], sweep=34, seed=23, thick=0.009)

    f = Field((-0.44, -0.42, c - 0.82), (0.44, 0.28, c + 0.03), 0.0052)
    f.add(trunk("m", p.chin + vec(0, 0, 0.014), wide=0.030, low=-0.760))
    shell = Field((-0.32, -0.28, c - 0.82), (0.32, 0.28, c + 0.03), 0.0052)
    shell.add(trunk("m", p.chin + vec(0, 0, 0.014), wide=0.030, low=-0.760))
    f.cut(cone((0, 0.010, c - 0.075), (0, 0.010, c + 0.05), 0.074, 0.080), 0.003)
    gap = [(0.080, c + 0.04), (0.058, c - 0.100), (0.050, c - 0.300), (0.062, c - 0.560), (0.082, c - 0.84)]
    f.cut(prism(gap + [(-x, z) for x, z in gap[::-1]], -0.40, 0.0), 0.003)
    pose = {-1: (vec(-0.188, 0.012, c - 0.105), vec(-0.172, -0.248, 1.140), (-1.0, 0.3, -0.5)), 1: (vec(0.188, 0.012, c - 0.105), vec(0.268, -0.030, 0.900), (0.6, 1.0, 0.0))}
    hold = {}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.300, 0.262, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.062, 0.020, c - 0.056)
        sf.arm(f, n, shoulder, elbow, wrist, (0.042, 0.0600, 0.0550, 0.0500, 0.0470, 0.0410), ends=0.028, crook=0.008 if sd < 0 else None)
        shell.add(tube([n, shoulder], [0.042, 0.060], 0.01), 0.03)
    ob = f.object("Coat", 5600)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "coat", on=shell)
    # The sweater under it, the shirt's collar over its neck.
    s = Field((-0.24, -0.24, c - 0.66), (0.24, 0.22, c + 0.02), 0.0050)
    s.add(trunk("m", p.chin + vec(0, 0, 0.014), wide=0.006, low=-0.600))
    ob = s.object("Sweater", 1500)
    shade_from(ob, s)
    p.drawn(ob, "sweater")
    p.flat(ring("Neck", [(math.sin(a) * 0.066, 0.012 - math.cos(a) * 0.064, c - 0.022 - 0.016 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0085, triangles=420), "rib")
    sf.collar(p, s, (0, 0.012, c - 0.016), (0.062, 0.060), "shirt", spread=0.042, drop=0.052, stand=0.022, meet=0.012, lift=0.010)
    # The coat's collar, turned down, its zip's two edges, and the scarf hanging loose.
    sf.collar(p, shell, (0, 0.012, c - 0.032), (0.086, 0.080), "trim", spread=0.108, drop=0.090, stand=0.026, meet=0.064, lift=0.008)
    for sd in (-1, 1):
        edge = [(sd * (x + 0.010), -0.17, z) for x, z in gap[1:-1]] + [(sd * 0.084, -0.14, c - 0.72)]
        p.flat(band("Placket", shell, edge, 0.022, 0.0060, -0.001, 30), "trim")
        p.flat(band("Zip", shell, [(x - sd * 0.012, y, z) for x, y, z in edge], 0.006, 0.0030, 0.003, 30), "zip")
    for sd, low, wide in ((-1, c - 0.455, 0.052), (1, c - 0.540, 0.056)):
        path = [(sd * 0.052, 0.040, c - 0.040), (sd * 0.074, -0.045, c - 0.068), (sd * 0.084, -0.13, c - 0.160), (sd * 0.090, -0.14, c - 0.300), (sd * 0.092, -0.14, low)]
        p.flat(band("ScarfEnd", shell, path, lambda t, w=wide: w * (0.75 + 0.25 * t), 0.010, 0.010, 30), "scarf")
        for k in (-1, 0, 1):
            x = sd * 0.092 + k * 0.017
            p.flat(band("Fringe", shell, [(x, -0.14, low + 0.004), (x + k * 0.002, -0.14, low - 0.030)], 0.008, 0.0040, 0.012, 6), "scarf", part=45 + k)
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0405, "trim", long=0.060)
        sf.cuff(p, wrist + way * 0.014, way, 0.0312, "rib", long=0.042)

    wallet(p)
    # His right hand behind the lower leaf, the thumb over its outer edge.
    elbow, wrist = hold[-1]
    at = vec(WALLET[0] - 0.056, WALLET[1] + 0.033, 1.152)
    sf.give_hand(p, at, (0.36, -0.04, 0.93), (0.0, -1.0, 0.0), "r", elbow, scale=1.0, slim=1.04, curl=(0, 2, 4), fan=2,
                 thumb=((0.50, 0.84, 0.22), (0.86, 0.50, 0.08), (0.99, 0.02, 0.10)), triangles=1700, voxel=0.0014)
    # The left hand at his side, round the notebook.
    elbow, wrist = hold[1]
    way = unit(wrist - elbow)
    hand_at = wrist + way * 0.016
    sf.give_hand(p, hand_at, (0.0, -0.10, -1.0), (-1.0, -0.05, 0.0), "l", elbow, scale=1.0, slim=1.04, curl=(22, 50, 44), fan=1,
                 thumb=((0.62, 0.50, 0.55), (0.82, 0.55, 0.10), (0.85, 0.50, -0.15)), triangles=1500, voxel=0.0014)
    book = hand_at + vec(-0.030, -0.006, -0.112)
    axes = turn("x", -8) @ turn("z", 6)
    sf.block(p, "Pages", book, (0.022, 0.096, 0.146), "paper", axes, r=0.003, part=58)
    for sd in (-1, 1):
        sf.block(p, "Cover", book + axes @ vec(sd * 0.0135, 0, 0), (0.006, 0.104, 0.156), "book", axes, r=0.002, part=59 + (sd > 0))
    sf.block(p, "Spine", book + axes @ vec(0, 0.050, 0), (0.033, 0.008, 0.156), "book", axes, r=0.003, part=61)
    sf.block(p, "Elastic", book + axes @ vec(0, -0.026, 0), (0.036, 0.008, 0.160), "band", axes, r=0.002, part=62, voxel=0.0012, triangles=100)
    sf.block(p, "Slip", book + axes @ vec(0.002, 0.006, 0.084), (0.003, 0.050, 0.022), "paper", axes @ turn("x", 9), r=0.001, part=63, voxel=0.0010, triangles=60)

    sf.legs(p, c - 0.520, "trousers", waist=(0.146, 0.100, 0.094), apart=0.096, hip=0.082, knee=0.063, hem=0.060, triangles=1900)
    sf.shoes(p, "shoes", "sole", apart=0.102, scale=1.08)


# Chapter 3's figures carry much: cloth and props are cut a little coarser.
LEAN = {"seo_seat": 0.80, "ryu": 0.71}
STAND = {"ryu": ((0, 1), "HOME", 2.0)}
SHOTS = {
    # From the passenger's seat.
    "seo_seat": (ink.seen(ink.HOME, (0.99, -0.13)), {
        "game": ((-0.76, -0.02, 1.10), (0.0, -0.12, 1.02), 56, (960, 1080)),
        "close": ((-0.60, -0.40, 1.14), (0.0, -0.04, 1.06), 34, (960, 1080)),
        "turn": ((-0.20, -1.55, 1.25), (0.0, -0.15, 0.85), 40, (960, 1080)),
        "whole": ((-2.3, -0.35, 1.0), (0.0, -0.22, 0.68), 40, (960, 1080)),
    }),
    "ryu": (ink.seen(ink.HOME, (0, 1)), {
        "game": ((0.0, -1.70, 1.55), (0.0, 0.0, 1.33), 40, (960, 1080)),
        "close": ((-0.05, -1.05, 1.56), (-0.03, -0.1, 1.45), 36, (960, 1080)),
        "turn": ((0.85, -0.95, 1.60), (0.0, -0.08, 1.38), 44, (960, 1080)),
        "whole": ((0.0, -3.4, 1.30), (0.0, 0.0, 0.92), 34, (640, 1080)),
    }),
}
