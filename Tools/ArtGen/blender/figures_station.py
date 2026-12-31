"""Chapter 3 at the station: Siwoo in his school's winter coat (siwoo_out), Ms. Lee (lee) and six passers-by (crowd).

    Blender -b --python story_figures.py -- siwoo_out|lee|crowd [--preview DIR] [--export]

Run on its own, this file draws what that preview cannot: the passers-by side by side, and Siwoo without his envelope.

    Blender -b --python figures_station.py -- crowd|siwoo_out DIR
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_figures as sf  # noqa: E402
import people as pp  # noqa: E402
from people import *  # noqa: E402,F401,F403
from sdf import *  # noqa: E402,F401,F403

STAND = {"siwoo_out": ((0, 1), "PLANT", 1.72), "lee": ((0, 1), "PLANT", 1.55)}


def round_neck(r, c, front=0.012, n=25, gap=0.0, dip=0.014, back=0.012):
    """Points round the neck; gap: the angle left open on each side of the front."""
    return [(math.sin(a) * r, back - math.cos(a) * r, c - front - dip * math.cos(a)) for a in np.linspace(gap, 2 * math.pi - gap, n)[:None if gap else -1]]


# ---------------------------------------------------------------- Siwoo

def siwoo_out(p):
    """At the station in the cold, the money under his arm, the phone just down from his ear."""
    c = 1.488
    # The same head and hair as the boy at home.
    sf.head(p, (0, -0.012, c), jaw=1.0, chin=0.94, neck=0.047, size=1.04)
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.080), (0.0655, 0.095, 0.100)))
    sf.mop(p, skull, [(15, 26, 97, 128, 0.006, 0.060), (13, 12, 86, 104, 0.013, 0.057)], sweep=20, seed=4)

    # His shirt where the coat is open.
    under = Field((-0.20, -0.18, c - 0.30), (0.20, 0.16, c + 0.02), 0.0045)
    under.add(trunk("m", p.chin, wide=0.004, low=-0.27))
    under.cut(cone((0, 0.012, c - 0.058), (0, 0.012, c + 0.05), 0.056, 0.060), 0.003)
    ob = under.object("Shirt", 1000)
    sf.shade_from(ob, under)
    p.flat(ob, "shirt")

    lo, hi = (-0.42, -0.34, c - 0.97), (0.42, 0.24, c + 0.03)
    f, shell = Field(lo, hi, 0.0055), Field(lo, hi, 0.0055)
    skirt = loft([(c - 0.930, 0.212, 0.138, 0.140, 0, 0.010), (c - 0.720, 0.202, 0.132, 0.136, 0, 0.010), (c - 0.520, 0.190, 0.130, 0.130, 0, 0.012), (c - 0.400, 0.176, 0.125, 0.120, 0, 0.012)],
                 square=2.3, round_ends=0.008)
    for g in (f, shell):
        g.add(trunk("m", p.chin, wide=0.032, low=-0.50))
        g.add(skirt, 0.025)
    f.cut(cone((0, 0.012, c - 0.080), (0, 0.012, c + 0.05), 0.068, 0.074), 0.004)
    opening = [(0.070, c + 0.02), (0.050, c - 0.065), (0.016, c - 0.150), (0.002, c - 0.170)]
    f.cut(prism(opening + [(-x, z) for x, z in opening[::-1]], -0.30, 0.0), 0.003)
    f.cut(prism([(0.002, c - 0.80), (0.022, c - 0.95), (-0.030, c - 0.95)], -0.30, 0.0), 0.003)
    for sd in (-1, 1):
        for z, d in ((c - 0.443, 0.006), (c - 0.553, 0.006), (c - 0.658, 0.007), (c - 0.773, 0.007)):
            f.press([(sd * 0.01, -0.150, z), (sd * 0.11, -0.145, z + 0.004), (sd * 0.19, -0.07, z), (sd * 0.20, 0.06, z)], 0.010, d)

    hold = {}
    pose = {-1: (vec(-0.180, 0.012, c - 0.112), vec(-0.190, -0.162, c - 0.168), (-0.65, 0.25, -1.0)),
            1: (vec(0.180, 0.012, c - 0.112), vec(0.168, -0.168, c - 0.385), (0.80, 0.60, -0.25))}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.275, 0.240, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.060, 0.020, c - 0.056)
        sf.arm(f, n, shoulder, elbow, wrist, (0.040, 0.0600, 0.0560, 0.0520, 0.0470, 0.0400), ends=0.026, crook=0.006)
        shell.add(tube([n, shoulder], [0.040, 0.060], 0.01), 0.03)
    ob = f.object("Coat", 7000)
    sf.shade_from(ob, f, 1.6)
    p.drawn(ob, "coat", on=shell)
    # The padded collar stands open; the zip's two edges run down to where it closes.
    sf.collar(p, shell, (0, 0.012, c - 0.046), (0.076, 0.072), "coat", spread=0.082, drop=0.075, stand=0.040, meet=0.040, lift=0.008)
    for sd in (-1, 1):
        ob = band("Edge", shell, [(sd * 0.050, -0.08, c - 0.058), (sd * 0.044, -0.11, c - 0.085), (sd * 0.026, -0.13, c - 0.130), (sd * 0.006, -0.14, c - 0.168)], 0.017, 0.006, 0.002, 18)
        p.flat(ob, "trim")
    sf.block(p, "ZipPull", cling(shell, [(0.0, -0.14, c - 0.182)], 0.005)[0][0], (0.009, 0.005, 0.026), "zip", r=0.002)
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0385, "trim", long=0.052)
        sf.cuff(p, wrist + way * 0.014, way, 0.0300, "shirt", long=0.040)

    # His bag's straps over the coat, well outside the lettering, and the bag behind.
    for sd in (-1, 1):
        ob = band("Strap", shell, [(sd * 0.110, 0.13, c - 0.12), (sd * 0.108, 0.06, c - 0.040), (sd * 0.122, -0.01, c - 0.036), (sd * 0.146, -0.08, c - 0.085), (sd * 0.158, -0.12, c - 0.17),
                                   (sd * 0.162, -0.12, c - 0.27), (sd * 0.180, -0.08, c - 0.36), (sd * 0.185, 0.02, c - 0.42), (sd * 0.150, 0.11, c - 0.44)], 0.034, 0.010, 0.001, 36)
        p.flat(ob, "strap")
    bag = Field((-0.22, 0.05, c - 0.52), (0.22, 0.38, c + 0.02), 0.006)
    bag.add(brick((0, 0.215, c - 0.250), (0.320, 0.17, 0.43), 0.06))
    ob = bag.object("Bag", 500)
    sf.shade_from(ob, bag)
    p.flat(ob, "bag")

    sf.collar(p, under, (0, 0.012, c - 0.034), (0.056, 0.054), "shirt", spread=0.040, drop=0.046)
    sf.tie(p, under, c - 0.040, c - 0.24, "tie", wide=0.030)
    sf.legs(p, c - 0.62, "trousers", waist=(0.135, 0.085, 0.085), apart=0.088)
    sf.shoes(p, "shoes", "sole")

    # The right hand: the phone brought down from his ear, its glass still towards him.
    glass = unit((0.45, 0.86, 0.24))
    long = unit(vec(-0.30, -0.02, 0.95) - glass * (vec(-0.30, -0.02, 0.95) @ glass))
    across = np.cross(long, glass)
    across = across if across[0] > 0 else -across
    axes = np.stack([glass, across, long], axis=1)
    pm = vec(-0.124, -0.182, c - 0.070)
    sf.block(p, "Phone", pm, (0.0095, 0.072, 0.150), "phone", axes, r=0.004, part=46)
    sf.block(p, "Screen", pm + glass * 0.0050, (0.0012, 0.064, 0.138), "screen", axes, r=0.0005, part=47, voxel=0.0006, triangles=120)
    sf.block(p, "Lens", pm - glass * 0.0050 + long * 0.052 - across * 0.016, (0.0016, 0.022, 0.026), "zip", axes, r=0.0007, part=48, voxel=0.0008, triangles=80)
    e, w = hold[-1]
    x = unit((0.82, -0.05, 0.57))
    x = unit(x - glass * (x @ glass))
    at = pm - glass * 0.018 - x * 0.056 - long * 0.040
    sf.give_hand(p, at, x, glass, "r", w, scale=0.95, curl=(8, 28, 46), curls={"little": (20, 42, 52)}, fan=3,
                 thumb=((0.20, 0.45, 0.87), (0.45, 0.75, 0.48), (0.80, 0.55, 0.20)), triangles=1700, voxel=0.0013)

    # The envelope, fat with notes, sunk a little into the padding.
    p.pieces["Envelope"] = []
    mid = vec(0.070, 0.0, c - 0.368)
    front = min(float(shell.front(mid[0] + dx, mid[2] + dz)) for dx in (-0.05, 0, 0.05) for dz in (-0.08, 0, 0.08))
    mid[1] = front - 0.008
    tilt = turn("y", -9)
    out = vec(0, -1, 0)
    sf.block(p, "Wad", mid, (0.168, 0.026, 0.232), "paper", tilt, r=0.011, triangles=600, group="Envelope", part=60, voxel=0.0022)
    flap = [mid + tilt @ vec(x, -0.0135, z) for x, z in ((-0.078, 0.110), (0.078, 0.110), (0.0, 0.048))]
    ob = strip("Flap", [flap[0], flap[2]], [flap[1], flap[2] + tilt @ vec(0.004, 0, 0)], 0.0022, np.tile(out, (2, 1)))
    sf.shade(ob, None, 40)
    p.flat(ob, "flap", "Envelope", 61)
    for dz, part in ((0.048, 62), (-0.078, 63)):
        at = mid + tilt @ vec(0, -0.0148, dz)
        ob = strip("String", [at + tilt @ vec(x, 0, -0.003) for x in (-0.084, 0.084)], [at + tilt @ vec(x, 0, 0.003) for x in (-0.084, 0.084)], 0.002, np.tile(out, (2, 1)))
        sf.shade(ob, None, 40)
        p.flat(ob, "string", "Envelope", part)
    # The left hand flat over it.
    e, w = hold[1]
    x = unit((-0.97, 0.0, 0.14))
    at = vec(0.152, mid[1] - 0.030, c - 0.383)
    sf.give_hand(p, at, x, (0.06, 1.0, 0.0), "l", w, scale=0.95, curl=(6, 14, 12), fan=5, thumb=((0.55, 0.20, 0.81), (0.85, 0.22, 0.46), (0.95, 0.20, 0.20)), triangles=1700, voxel=0.0013)


def pp_ring(name, points, r, triangles):
    """A padded roll along an open line."""
    pts = [vec(q) for q in points]
    f = Field(np.min(pts, 0) - r - 0.01, np.max(pts, 0) + r + 0.01, 0.0035)
    f.add(tube(pts, [r * 0.55] + [r] * (len(pts) - 2) + [r * 0.55], 0.004))
    ob = f.object(name, triangles)
    return sf.shade_from(ob, f)


# ---------------------------------------------------------------- Ms. Lee

def perm(p, skull, seed=9):
    """A short perm: the cap and many small curls, in three lots so the pen draws between them."""
    rnd = random.Random(seed)
    lots = [[], [], []]
    n = 0
    for d in (4, 20, 36, 52, 68, 84, 99, 113):
        count = max(3, int(round(22 * math.sin(math.radians(max(d, 8))))))
        for i in range(count):
            a = (-180 + 360 * (i + 0.5 * (n % 2)) / count + rnd.uniform(-5, 5))
            side = abs(a)
            # The hairline: high over the forehead, down past the ears, to the nape behind.
            limit = 47 if side < 38 else 62 if side < 62 else 88 if side < 100 else 118
            if d > limit:
                continue
            lots[rnd.randrange(3)].append(egg(skull.at(a, d + rnd.uniform(-4, 4), 0.004 + rnd.uniform(-0.002, 0.004)), (0.0145, 0.0145, 0.0135)))
        n += 1
    f = Field(skull.c - skull.r - 0.04, skull.c + skull.r + 0.04, 0.0026)
    f.add(egg(skull.c, skull.r * 1.02))
    f.cut(egg(p.chin + vec(0, -0.103, 0.082) * p.size, vec(0.064, 0.095, 0.099) * p.size), 0.004)
    f.keep(half(p.chin + vec(0, 0.02, 0.052), (0, -0.55, -1)), 0.01)
    for q in [q for lot in lots for q in lot]:
        f.add(q, 0.0022)
    # A row of curls along the hairline, so that the forehead has no smooth rim.
    for a in range(-100, 101, 14):
        d = 47 if abs(a) < 38 else 60 if abs(a) < 62 else 76
        f.add(egg(skull.at(a, d + rnd.uniform(-3, 2), 0.001), (0.0115, 0.0115, 0.0105)), 0.0022)
    ob = f.object("Curls", 3400)
    sf.shade_from(ob, f, 1.0)
    p.flat(ob, "hair", "Hair", 40)
    # The pen's curls on top.
    for i in range(60):
        a, d = rnd.uniform(-180, 180), rnd.uniform(6, 110)
        if d > (45 if abs(a) < 38 else 58 if abs(a) < 62 else 82 if abs(a) < 100 else 112):
            continue
        mid = skull.at(a, d, 0.0178)
        nrm = skull.out(mid)
        u = unit(np.cross(nrm, (0.3, 0.5, 0.8)))
        v = np.cross(nrm, u)
        start = rnd.uniform(0, 6.28)
        sf.wire(p, "Curl", [mid + (u * math.cos(t) + v * math.sin(t)) * (0.0085 - 0.0007 * k) - nrm * 0.0005 * k for k, t in enumerate(np.linspace(start, start + 4.4, 8))], 0.0009, "shadow", part=44, sides=3)


def lee(p):
    """All she has saved, in the bank's envelope, held to her chest."""
    c = 1.292
    face = sf.head(p, (0, -0.016, c), jaw=0.98, chin=0.90, neck=0.043, size=0.96)
    skull = sf.scalp(p)
    perm(p, skull)
    # Round glasses.
    eye_z = 0.096
    front = min(float(face.front(sd * 0.030, eye_z)) for sd in (-1, 1)) - 0.012
    chin = p.chin
    for sd in (-1, 1):
        mid = chin + vec(sd * 0.0305, front, eye_z - 0.003)
        sf.wire(p, "Rim", [mid + vec(math.cos(a) * 0.0215, abs(math.cos(a)) * 0.003 * max(math.cos(a) * sd, 0), math.sin(a) * 0.0215) for a in np.linspace(0, 2 * math.pi, 33)], 0.0012, "frame", part=45)
        sf.wire(p, "Temple", [mid + vec(sd * 0.0215, 0.002, 0.004), chin + vec(sd * 0.066, -0.056, eye_z + 0.006), chin + vec(sd * 0.075, 0.006, eye_z + 0.006), chin + vec(sd * 0.072, 0.028, eye_z - 0.016)], 0.0010, "frame", part=45)
    sf.wire(p, "Bridge", [chin + vec(-0.0092, front, eye_z + 0.004), chin + vec(0, front - 0.003, eye_z + 0.009), chin + vec(0.0092, front, eye_z + 0.004)], 0.0011, "frame", part=45)
    # A little stooped, her face raised to whoever she is asking.
    sf.rigid(p, ("Face", "Hair"), turn("y", -4), p.pivot)

    lo, hi = (-0.36, -0.30, c - 0.60), (0.36, 0.24, c + 0.02)
    b = Field(lo, hi, 0.0048)
    b.add(trunk("f", p.chin, low=-0.50, wide=0.002))
    b.cut(cone((0, 0.008, c - 0.066), (0, 0.008, c + 0.05), 0.049, 0.054), 0.003)
    hold = {}
    pose = {-1: (vec(-0.146, 0.012, c - 0.104), vec(-0.112, -0.160, c - 0.262), (-0.85, 0.30, -0.80)),
            1: (vec(0.146, 0.012, c - 0.104), vec(0.112, -0.160, c - 0.262), (0.85, 0.30, -0.80))}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.250, 0.212, pole)
        hold[sd] = (elbow, wrist)
        sf.arm(b, (sd * 0.055, 0.018, c - 0.056), shoulder, elbow, wrist, (0.032, 0.0480, 0.0450, 0.0415, 0.0380, 0.0320), ends=0.022, crook=0.006)
    ob = b.object("Blouse", 3200)
    sf.shade_from(ob, b, 1.6)
    p.drawn(ob, "blouse")

    v = Field((-0.28, -0.28, c - 0.60), (0.28, 0.24, c + 0.02), 0.0045)
    v.add(trunk("f", p.chin, wide=0.017, low=-0.555))
    v.cut(cone((0, 0.008, c - 0.085), (0, 0.008, c + 0.05), 0.064, 0.070), 0.004)
    vee = [(0.056, c + 0.03), (0.040, c - 0.070), (0.002, c - 0.140), (-0.040, c - 0.070), (-0.056, c + 0.03)]
    v.cut(prism(vee, -0.30, 0.0), 0.003)
    ob = v.object("Vest", 1900)
    sf.shade_from(ob, v, 1.6)
    p.drawn(ob, "vest")
    for sd in (-1, 1):
        ob = band("VestEdge", v, [(sd * 0.052, -0.02, c - 0.048), (sd * 0.042, -0.09, c - 0.072), (sd * 0.020, -0.12, c - 0.112), (sd * 0.003, -0.12, c - 0.142)], 0.012, 0.004, 0.001, 18)
        p.flat(ob, "vestrib")
    # The knitted scarf: round her neck, one end down the front, ribbed and fringed.
    p.flat(sf.ring("Scarf", round_neck(0.055, c, 0.028, dip=0.018), 0.0180, 0.0028, 700), "scarf")
    p.flat(sf.ring("Wrap", round_neck(0.060, c, 0.044, dip=0.016), 0.0125, 0.0028, 500), "scarf")
    ob = band("ScarfEnd", v, [(-0.012, -0.09, c - 0.066), (-0.030, -0.12, c - 0.094), (-0.040, -0.13, c - 0.130), (-0.044, -0.13, c - 0.158)], lambda t: 0.050 + 0.026 * t, 0.009, 0.002, 18)
    p.flat(ob, "scarf")
    for dx in (-0.020, 0.0, 0.020):
        line = cling(v, [(-0.014 + dx * 0.7, -0.10, c - 0.072), (-0.032 + dx, -0.13, c - 0.098), (-0.042 + dx, -0.13, c - 0.130), (-0.046 + dx * 1.2, -0.13, c - 0.155)], 0.0125)[0]
        sf.wire(p, "Rib", spline(line, 12), 0.0016, "knit", group="Body", part=52, sides=4)
    for k in range(7):
        x = -0.076 + k * 0.0105
        sf.wire(p, "Fringe", [cling(v, [(x + 0.002, -0.13, c - 0.155)], 0.008)[0][0], cling(v, [(x, -0.13, c - 0.185)], 0.005)[0][0]], 0.0028, "scarf", group="Body", part=53)

    sf.legs(p, c - 0.46, "slacks", waist=(0.128, 0.084, 0.092), apart=0.076, knee=0.054, hem=0.047, hip=0.072, foot=0.085)
    sf.shoes(p, "shoes", "sole", apart=0.078, scale=0.86)
    for sd in (-1, 1):
        sf.block(p, "Bar", vec(sd * 0.080, -0.060, 0.074), (0.062, 0.022, 0.008), "sole", turn("z", sd * 9), r=0.003, part=55)

    # The envelope, and both her hands over it. A mesh of its own: once she comes in without it.
    p.pieces["Envelope"] = []
    mid = vec(0.0, 0.0, c - 0.212)
    front = float(v.front(0.0, mid[2]))
    mid[1] = front - 0.030
    tilt = turn("y", 4) @ turn("x", -8)
    sf.block(p, "Money", mid, (0.202, 0.028, 0.108), "paper", tilt, r=0.009, triangles=500, group="Envelope", part=60, voxel=0.002)
    sf.block(p, "BankBand", mid + tilt @ vec(0, -0.0138, 0.033), (0.196, 0.0024, 0.018), "band", tilt, r=0.001, group="Envelope", part=61, voxel=0.0008, triangles=100)
    sf.block(p, "BankMark", mid + tilt @ vec(-0.070, -0.0140, 0.008), (0.022, 0.0024, 0.018), "band", tilt, r=0.001, group="Envelope", part=62, voxel=0.0008, triangles=100)
    for sd in (-1, 1):
        e, w = hold[sd]
        x = unit((-sd * 0.80, -0.06, 0.50 if sd < 0 else 0.34))
        at = mid + vec(sd * 0.100, -0.028 - 0.003 * sd, -0.052 + 0.014 * (sd < 0))
        sf.give_hand(p, at, x, (-sd * 0.25, 1.0, 0.0), "r" if sd < 0 else "l", w, scale=0.84, slim=0.90, curl=(8, 16, 14), fan=4,
                     thumb=((0.55, 0.20, 0.81), (0.80, 0.30, 0.52), (0.95, 0.30, 0.10)), triangles=1700, voxel=0.0013)

    # Her cloth bag, its handles over her left forearm.
    e, w = hold[1]
    arm_at = e + (w - e) * 0.36
    at = vec(arm_at[0] + 0.060, arm_at[1] + 0.012, c - 0.570)
    bag = Field(at - 0.22, at + 0.22, 0.0045)
    bag.add(loft([(-0.145, 0.072, 0.052, 0.052), (-0.11, 0.094, 0.064, 0.064), (0.02, 0.090, 0.046, 0.046), (0.105, 0.102, 0.030, 0.030)], square=2.8, round_ends=0.016).moved(tuple(at)))
    bag.cut(egg(at + vec(0, 0, 0.120), (0.086, 0.022, 0.040)), 0.004)
    for x in (-0.050, 0.030):
        bag.press([at + vec(x, -0.06, 0.09), at + vec(x * 1.2, -0.075, -0.02), at + vec(x * 0.9, -0.07, -0.13)], 0.010, 0.006)
    ob = bag.object("Carrier", 1100)
    sf.shade_from(ob, bag)
    p.flat(ob, "bag", part=63)
    sf.block(p, "Patch", at + vec(-0.012, -0.0600, -0.040), (0.066, 0.006, 0.058), "patch", turn("x", 8), r=0.002, part=64)
    sf.block(p, "PatchMark", at + vec(-0.012, -0.0640, -0.040), (0.036, 0.004, 0.012), "paper", turn("x", 8), r=0.001, part=65, voxel=0.0008, triangles=60)
    for dy in (-0.030, 0.030):
        top = arm_at + vec(0.0, dy * 0.5, 0.046)
        loop = [at + vec(-0.060, dy, 0.100), vec(arm_at[0] - 0.040, arm_at[1] + dy, arm_at[2] - 0.010), top, vec(arm_at[0] + 0.046, arm_at[1] + dy, arm_at[2] - 0.004), at + vec(0.065, dy, 0.100)]
        sf.wire(p, "Handle", spline(loop, 30), 0.0060, "bagtrim", group="Body", part=66, sides=6)
    for i, (x, y, lean) in enumerate(((0.040, 0.004, 0.05), (0.062, -0.004, 0.11))):
        foot = at + vec(x, y, 0.02)
        sf.wire(p, "Stalk", [foot, foot + vec(lean * 0.3, 0, 0.13)], 0.0085, "leekwhite", group="Body", part=67 + i, sides=7)
        sf.wire(p, "Leaf", [foot + vec(lean * 0.3, 0, 0.12), foot + vec(lean * 0.55, -0.004, 0.19), foot + vec(lean * 1.1, -0.01, 0.235)], 0.0080, "leek", group="Body", part=69 + i, sides=5)


# ---------------------------------------------------------------- the passers-by

def moved(p, by, turned=0.0):
    """Everything somebody wears, carried to another place (turned about the upright, degrees)."""
    m = Matrix.Translation([float(v) for v in by]) @ Matrix.Rotation(math.radians(turned), 4, 'Z')
    for ob in sf.everything(p):
        ob.data.transform(m)


def features(p, hair):
    """Eyes, brows and a mouth in a few strokes: enough of a face for somebody a few steps away. They lie on the skin (the
    same ink number, so no line runs round them)."""
    skin = BVHTree.FromBMesh(joined(p.pieces["Face"]))
    number = 1  # the skin's own (Person.faced)

    def on(x, z, out=0.0006):
        start = p.chin + vec(x, 0, z) * p.size + vec(0, -0.4, 0)
        hit = skin.ray_cast(Vector([float(v) for v in start]), Vector((0, 1, 0)))[0]
        return vec(hit) - vec(0, out, 0)
    for sd in (-1, 1):
        sf.wire(p, "Lash", [on(sd * x, z) for x, z in ((0.0185, 0.1010), (0.0235, 0.1045), (0.0300, 0.1060), (0.0365, 0.1045), (0.0415, 0.1010))], 0.0017 * p.size, "hair_c", group="Face", part=number, sides=5)
        sf.wire(p, "Iris", [on(sd * 0.030, z) for z in (0.0950, 0.0990, 0.1035)], 0.0042 * p.size, "hair_c", group="Face", part=number, sides=6)
        sf.wire(p, "Brow", [on(sd * x, z) for x, z in ((0.0160, 0.1170), (0.0270, 0.1205), (0.0430, 0.1185))], 0.0020 * p.size, hair, group="Face", part=number, sides=5)
    sf.wire(p, "Mouth", [on(x, z) for x, z in ((-0.0115, 0.0485), (0.0, 0.0470), (0.0115, 0.0485))], 0.0016 * p.size, "brick", group="Face", part=number, sides=5)


def joined(obs):
    bm = bmesh.new()
    for ob in obs:
        bm.from_mesh(ob.data)
    return bm


def person(p, c, coat, legs_colour, shoes_colour="shoes", sex="m", scale=1.0, size=1.0, hem=None, wide=0.026, stride=0.0, skin="skin", pose=None, puffed=1.0, hair="hair_a"):
    """
    Somebody in a winter coat. c: the chin; hem: where the coat ends; pose: {side: (wrist, elbow's side)} from the chin,
    else the arm hangs and swings with the stride. Returns the arms' (elbow, wrist).
    """
    lite = getattr(p, "lite", 1.0)
    sf.head(p, (0, -0.012, c), jaw=0.95, chin=0.9, neck=0.048 * size, ears=0, size=size)
    sf.recolour(p, skin)
    features(p, hair)
    low = -0.50 * scale
    hem = c + low - 0.02 if hem is None else hem
    w = {"m": 0.172, "f": 0.150}[sex] * scale
    lo, hi = (-0.40, -0.42, hem - 0.03), (0.40, 0.34, c + 0.03)
    f = Field(lo, hi, 0.0075)
    f.add(trunk(sex, p.chin, scale=scale, wide=wide * scale, low=low))
    if hem < c + low - 0.03:
        half_w = (0.150 + wide) * scale
        f.add(loft([(hem, half_w * 1.18, 0.135 * scale + abs(stride) * 0.55, 0.138 * scale + abs(stride) * 0.45, 0, 0.008), (c + low, half_w * 1.02, 0.120 * scale, 0.120 * scale, 0, 0.010), (c + low + 0.10, half_w * 0.94, 0.11 * scale, 0.11 * scale, 0, 0.012)],
                   square=2.3, round_ends=0.01), 0.025)
    f.cut(cone((0, 0.012, c - 0.050 * scale), (0, 0.012, c + 0.05), 0.058 * size, 0.062 * size), 0.003)
    hold = {}
    for sd in (-1, 1):
        shoulder = vec(sd * w, 0.012, c - 0.108 * scale)
        if pose and sd in pose:
            wrist, pole = vec(0, 0, c) + vec(pose[sd][0]), pose[sd][1]
        else:
            wrist, pole = vec(sd * (w + 0.070 * scale), sd * stride * 0.7, c - 0.595 * scale), (sd * 0.4, 1.0, 0)
        elbow = bend(shoulder, wrist, 0.275 * scale, 0.245 * scale, pole)
        hold[sd] = (elbow, wrist)
        r = [v * scale * puffed for v in (0.038, 0.058, 0.052, 0.047, 0.042, 0.036)]
        sf.arm(f, (sd * 0.055 * scale, 0.018, c - 0.056 * scale), shoulder, elbow, wrist, r, folds=False)
    ob = f.object("Coat", int(1150 * lite))
    sf.shade_from(ob, f, 1.6)
    p.flat(ob, coat)
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.give_hand(p, wrist - way * 0.006, way, (-sd, 0.15, 0.0), "r" if sd < 0 else "l", elbow, colour=skin, scale=0.92 * scale, slim=1.08, curl=(26, 34, 26), fan=1, triangles=int(150 * lite), voxel=0.0035)
    top = max(c + low - 0.04, hem + 0.10)
    legs = Field((-0.26, -0.24 - stride, 0.05), (0.26, 0.24 + stride, top + 0.04), 0.008)
    legs.add(loft([(top - 0.10, 0.140 * scale, 0.088 * scale, 0.095 * scale), (top + 0.02, 0.125 * scale, 0.080 * scale, 0.088 * scale)], square=2.3))
    for sd in (-1, 1):
        ahead = sd * stride * (0.95 if sd < 0 else 0.35)
        legs.add(tube([(sd * 0.078 * scale, 0.0, top - 0.06), (sd * 0.088 * scale, -0.008 + ahead, (top + 0.06) * 0.52), (sd * 0.090 * scale, 0.012 + sd * stride, 0.075 * scale)],
                      [0.080 * scale, 0.058 * scale, 0.050 * scale], 0.02), 0.018)
    ob = legs.object("Legs", int(380 * lite))
    sf.shade_from(ob, legs)
    p.flat(ob, legs_colour)
    for sd in (-1, 1):
        g = Field((-0.07, -0.20, -0.01), (0.07, 0.10, 0.13), 0.0065)
        g.add(loft([(0.004, 0.047, 0.150, 0.076), (0.040, 0.046, 0.140, 0.070), (0.072, 0.038, 0.076, 0.064, 0, 0.004), (0.105, 0.037, 0.040, 0.050, 0, 0.012)], square=2.3, round_ends=0.012))
        ob = g.object("Shoe", int(140 * lite))
        sf.shade_from(ob, g)
        ob.data.transform(Matrix.Translation((sd * 0.090 * scale, sd * stride, 0.0)) @ Matrix.Rotation(math.radians(sd * 8), 4, 'Z') @ Matrix.Scale(scale, 4))
        p.flat(ob, shoes_colour)
    return hold


def short_hair(p, seed, strand, colour, long_top=1.0):
    p.strand = strand
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.080), (0.0655, 0.095, 0.099)), nape=0.045, triangles=int(300 * getattr(p, "lite", 1.0)), colour=colour)
    few = getattr(p, "lite", 1.0) < 1
    sf.mop(p, skull, [(7 if few else 9, 24, 95, 124, 0.006, (0.090 if few else 0.070) * long_top), (5 if few else 7, 10, 82, 100, 0.012, 0.090 if few else 0.066)], sweep=18, seed=seed, thick=0.009)
    return skull


def long_hair(p, seed, strand, colour, down=-0.20):
    p.strand = strand
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.080), (0.0640, 0.095, 0.097)), nape=0.02, triangles=int(300 * getattr(p, "lite", 1.0)), colour=colour)
    rnd = random.Random(seed)
    out = []
    many = 9 if getattr(p, "lite", 1.0) < 1 else 12
    for i in range(many):
        a = 62 + 236 * i / (many - 1)
        th = math.radians(a)
        side = vec(math.sin(th), -math.cos(th), 0)
        j = rnd.uniform(-4, 4)
        out.append(([skull.at(a, 8, 0.003), skull.at(a + j, 45, 0.012), skull.at(a + j, 84, 0.012), p.chin + side * 0.092 + vec(0, 0.024, 0.040), p.chin + side * 0.080 + vec(0, 0.070, down * 0.5),
                     p.chin + side * 0.058 + vec(0, 0.092, down + rnd.uniform(-0.02, 0.02))], blunt(0.060 * 12 / many, tip=0.25, at=0.75)))
    sf.locks(p, skull, out, thick=0.010, seed=seed, twist=8, n=12)
    return skull


def scarf(p, c, colour, r=0.022, size=1.0):
    p.flat(sf.ring("Scarf", round_neck(0.062 * size, c, 0.040 * size, n=19), r, 0.006, int(200 * getattr(p, "lite", 1.0))), colour)


def traveller(p):
    """A man in a long overcoat, pulling a suitcase."""
    c = 1.505
    hold = person(p, c, "navy", "charcoal", hem=0.62, stride=0.14, pose={1: ((0.265, 0.150, -0.640), (0.5, -0.2, 0.3))})
    short_hair(p, 11, 0, "hair_a")
    scarf(p, c, "grey")
    e, w = hold[1]
    at = vec(0.30, 0.40, 0.0)
    for name, pos, size, colour, r, tris in (("Case", (0, 0, 0.36), (0.20, 0.30, 0.52), "case", 0.045, 260), ("CaseBand", (0, 0, 0.36), (0.212, 0.06, 0.53), "brown", 0.008, 120),
                                             ("Grip", (0, -0.13, 0.63), (0.04, 0.09, 0.022), "charcoal", 0.006, 60)):
        sf.block(p, name, at + vec(pos), size, colour, r=r, triangles=tris, voxel=0.006, part=p.part())
    for sd in (-1, 1):
        for y in (-0.11, 0.11):
            sf.block(p, "Wheel", at + vec(sd * 0.08, y, 0.048), (0.030, 0.066, 0.096), "charcoal", r=0.014, triangles=44, voxel=0.006, part=p.part())
    hand = w + unit(w - e) * 0.055
    for dy in (-0.035, 0.035):
        sf.wire(p, "Pole", [at + vec(0, -0.05 + dy, 0.61), hand + vec(0, dy, -0.004)], 0.0070, "metal", group="Body", part=p.part(), sides=4)
    sf.wire(p, "Handle", [hand + vec(0, -0.055, -0.004), hand + vec(0, 0.055, -0.004)], 0.014, "charcoal", group="Body", part=p.part(), sides=5)


def mother(p):
    """A woman with a small child by the hand: both in one object."""
    c = 1.385
    kid = type(p)("crowd")
    kid.fine = 0.16
    p.fine = 0.17
    p.lite = kid.lite = 0.50
    kid.number = 100
    k = 0.800
    # Their hands meet between them.
    meet = vec(0.075, -0.02, 0.660)
    person(p, c, "camel", "charcoal", sex="f", hem=0.66, stride=0.08, hair="hair_d", pose={1: (tuple(meet + vec(0.155, 0, 0.030) - vec(0, 0, c)), (0.3, 1.0, 0.1))})
    long_hair(p, 12, 3, "hair_d", -0.17)
    scarf(p, c, "brick")
    moved(p, (-0.155, 0, 0))
    person(kid, k, "ochre", "jeans", shoes_colour="brick", sex="m", scale=0.60, size=0.83, wide=0.040, puffed=1.25, stride=-0.05,
           pose={-1: (tuple(meet - vec(0.225, 0, 0.030) - vec(0, 0, k)), (-0.3, 1.0, -0.2))})
    kid.strand = 2
    skull = sf.scalp(kid)
    sf.cap(kid, skull, ((-0.103, 0.080), (0.0655, 0.095, 0.099)), nape=0.045, triangles=160, colour="hair_c")
    hat = Field((-0.13, -0.13, k + 0.10), (0.13, 0.15, k + 0.30), 0.006)
    hat.add(egg(skull.c + vec(0, 0.004, 0.010), (0.082, 0.098, 0.082)))
    hat.keep(half((0, 0, skull.c[2] + 0.008), (0, 0.18, -1)), 0.008)
    ob = hat.object("Hat", 150)
    sf.shade_from(ob, hat)
    kid.flat(ob, "teal", "Hair")
    kid.flat(sf.ring("Brim", [(math.sin(a) * 0.080, skull.c[1] + 0.004 - math.cos(a) * 0.095, skull.c[2] + 0.012 + 0.017 * -math.cos(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 0.0095, 0.005, 120), "cream", "Hair")
    piece = Field((-0.05, -0.05, skull.c[2] + 0.07), (0.05, 0.06, skull.c[2] + 0.15), 0.005)
    piece.add(ball(skull.c + vec(0, 0.004, 0.108), 0.030))
    ob = piece.object("Bobble", 60)
    sf.shade_from(ob, piece)
    kid.flat(ob, "cream", "Hair")
    scarf(kid, k, "teal", 0.020, 0.83)
    moved(kid, (0.225, -0.02, 0))
    for group, obs in kid.pieces.items():
        p.pieces.setdefault(group, []).extend(obs)


def elder(p):
    """An old man in a flat cap, with a cane."""
    c = 1.445
    hand = vec(-0.270, -0.200, 0.840)
    person(p, c, "brown", "charcoal", skin="skin_b", hair="hair_b", hem=0.70, stride=0.05, pose={-1: (tuple(hand - vec(0, 0, c)), (-0.6, 0.8, 0.2))})
    p.strand = 1
    skull = sf.scalp(p, 0.003)
    sf.cap(p, skull, ((-0.103, 0.088), (0.0668, 0.095, 0.101)), nape=0.07, triangles=380, colour="hair_b")
    f = Field((-0.13, -0.20, c + 0.12), (0.13, 0.15, c + 0.27), 0.0065)
    f.add(egg(skull.c + vec(0, -0.004, 0.030), (0.092, 0.118, 0.070)))
    f.keep(half((0, 0, c + 0.168), (0, 0.10, -1)), 0.012)
    f.add(egg((0, skull.c[1] - 0.102, c + 0.172), (0.064, 0.054, 0.012)), 0.012)
    ob = f.object("Cap", 340)
    sf.shade_from(ob, f)
    p.flat(ob, "grey", "Hair")
    scarf(p, c, "teal", 0.020)
    grip = hand + vec(-0.002, -0.040, -0.040)
    sf.wire(p, "Cane", [vec(-0.310, -0.270, 0.004), grip], 0.012, "wood", group="Body", part=p.part(), sides=6)
    sf.wire(p, "Crook", [grip, grip + vec(0, 0.012, 0.028), grip + vec(0, 0.050, 0.030), grip + vec(0, 0.075, 0.008)], 0.013, "wood", group="Body", part=p.number, sides=6)
    sf.wire(p, "Tip", [vec(-0.310, -0.270, 0.0), vec(-0.308, -0.266, 0.030)], 0.015, "charcoal", group="Body", part=p.part(), sides=6)
    # Stooped: the head forward of the shoulders.
    for ob in [o for g in ("Face", "Hair") for o in p.pieces[g]]:
        ob.data.transform(Matrix.Translation((0, -0.030, -0.012)))


def student(p):
    """A student with a big pair of headphones and a backpack."""
    c = 1.480
    person(p, c, "teal", "charcoal", shoes_colour="cream", hem=0.84, wide=0.040, puffed=1.12, stride=0.11)
    skull = short_hair(p, 14, 2, "hair_c", 1.15)
    p.flat(pp_ring("Band", [skull.at(s * 90, d, 0.028) for s, d in [(-1, d) for d in range(92, 0, -13)] + [(1, d) for d in range(0, 93, 13)]], 0.012, 220), "cream", "Hair")
    for sd in (-1, 1):
        at = p.chin + vec(sd * 0.100, 0.018, 0.104)
        for name, r, x, colour, tris in (("Cup", (0.030, 0.048, 0.056), 0.0, "cream", 130), ("Disc", (0.012, 0.030, 0.036), 0.024, "brick", 70)):
            g = Field(at - 0.08, at + 0.08, 0.0055)
            g.add(egg(at + vec(sd * x, 0, 0), r))
            ob = g.object(name, tris)
            sf.shade_from(ob, g)
            p.flat(ob, colour, "Hair")
    sf.block(p, "Pack", (0, 0.215, c - 0.270), (0.300, 0.150, 0.390), "pack", r=0.065, triangles=320, voxel=0.007, part=p.part())
    sf.block(p, "Pocket", (0, 0.292, c - 0.345), (0.215, 0.050, 0.170), "brick", r=0.022, triangles=120, voxel=0.006, part=p.part())
    sf.wire(p, "Loop", [(-0.035, 0.22, c - 0.085), (-0.02, 0.23, c - 0.045), (0.02, 0.23, c - 0.045), (0.035, 0.22, c - 0.085)], 0.008, "charcoal", group="Body", part=p.part(), sides=4)
    for sd in (-1, 1):
        sf.wire(p, "Strap", [(sd * 0.11, 0.17, c - 0.14), (sd * 0.115, 0.08, c - 0.045), (sd * 0.13, -0.03, c - 0.055), (sd * 0.14, -0.115, c - 0.17), (sd * 0.15, -0.10, c - 0.36), (sd * 0.14, 0.10, c - 0.42)],
                0.015, "charcoal", group="Body", part=p.part(), sides=4)


def looker(p):
    """A woman looking up at the departures board, her phone in her hand."""
    c = 1.400
    phone = vec(0.035, -0.235, 1.125)
    person(p, c, "brick", "jeans", sex="f", hem=0.74, pose={1: (tuple(phone + vec(0.075, 0.02, -0.055) - vec(0, 0, c)), (0.7, 0.5, -0.6))})
    long_hair(p, 15, 0, "hair_a", -0.26)
    scarf(p, c, "cream", 0.026)
    axes = sf.facing((0.0, 0.6, 0.8))
    sf.block(p, "Phone", phone, (0.010, 0.072, 0.146), "phone", axes, r=0.004, triangles=80, voxel=0.004, part=p.part())
    sf.block(p, "Screen", phone + axes[:, 0] * 0.0062, (0.003, 0.062, 0.132), "screen", axes, r=0.001, triangles=40, voxel=0.0012, part=p.part())
    sf.block(p, "Purse", (-0.225, 0.02, c - 0.50), (0.075, 0.190, 0.160), "brown", r=0.028, triangles=200, voxel=0.006, part=p.part())
    sf.wire(p, "PurseStrap", [(-0.215, 0.03, c - 0.43), (-0.195, 0.025, c - 0.22), (-0.135, 0.02, c - 0.055), (-0.115, 0.06, c - 0.11)], 0.009, "brown", group="Body", part=p.number, sides=4)
    # Her head back.
    sf.rigid(p, ("Face", "Hair"), turn("x", -20), p.pivot)


def soldier(p):
    """On leave: a plain green uniform, boots, his duffel over his shoulder."""
    c = 1.515
    hold = person(p, c, "green", "green", shoes_colour="charcoal", hem=0.88, wide=0.014, stride=0.12, pose={-1: ((-0.170, -0.150, -0.130), (-0.6, -0.2, -1.0))})
    p.strand = 2
    skull = sf.scalp(p, 0.002)
    sf.cap(p, skull, ((-0.103, 0.084), (0.0668, 0.095, 0.100)), nape=0.07, triangles=420, colour="hair_c")
    f = Field((-0.13, -0.19, c + 0.14), (0.13, 0.15, c + 0.29), 0.0065)
    f.add(egg(skull.c + vec(0.008, 0.002, 0.040), (0.088, 0.108, 0.056)))
    f.keep(half((0, 0, c + 0.178), (0, 0.08, -1)), 0.008)
    f.add(egg((0, skull.c[1] - 0.104, c + 0.180), (0.052, 0.044, 0.009)), 0.010)
    ob = f.object("Beret", 340)
    sf.shade_from(ob, f)
    p.flat(ob, "greendark", "Hair")
    for z, r in ((c - 0.055, 0.066), (c - 0.475, None)):
        if r:
            p.flat(sf.ring("Neckband", round_neck(r, z, 0.0, n=19), 0.012, 0.006, 160), "greendark")
        else:
            belt = Field((-0.22, -0.16, z - 0.04), (0.22, 0.16, z + 0.04), 0.0065)
            belt.add(loft([(z - 0.022, 0.176, 0.124, 0.118, 0, 0.008), (z + 0.022, 0.176, 0.126, 0.118, 0, 0.008)], square=2.25))
            ob = belt.object("Belt", 260)
            sf.shade_from(ob, belt)
            p.flat(ob, "greendark")
    for sd in (-1, 1):
        sf.block(p, "Boot", (sd * 0.090, 0.012 + sd * 0.12, 0.135), (0.104, 0.112, 0.130), "charcoal", r=0.040, triangles=120, voxel=0.0065, part=p.part())
    # The duffel lies across his back, hung from the fist at his shoulder.
    a, b = vec(-0.17, 0.165, c - 0.02), vec(0.15, 0.245, c - 0.50)
    bag = Field((-0.36, 0.02, c - 0.66), (0.32, 0.40, c + 0.14), 0.0085)
    bag.add(tube([a, (a + b) / 2 + vec(0, 0.02, 0), b], [0.098, 0.128, 0.112], 0.03))
    ob = bag.object("Duffel", 420)
    sf.shade_from(ob, bag)
    p.flat(ob, "greendark", part=p.part())
    way = unit(b - a)
    for t in (0.14, 0.82):
        m = a + (b - a) * t
        u = unit(np.cross(way, (0, 1, 0)))
        v = np.cross(way, u)
        r = 0.104 + 0.026 * math.sin(math.pi * t)
        sf.wire(p, "Tie", [m + (u * math.cos(s) + v * math.sin(s)) * r for s in np.linspace(0, 2 * math.pi, 15)], 0.010, "grey", group="Body", part=p.part(), sides=4)
    e, w = hold[-1]
    sf.wire(p, "Sling", [a, vec(-0.165, 0.05, c + 0.005), vec(-0.165, -0.06, c - 0.015), w + unit(w - e) * 0.04], 0.012, "grey", group="Body", part=p.part(), sides=4)


def crowd(p):
    """Six people crossing the hall, one mesh each, all standing at the origin."""
    out = []
    for name, build_one in zip("abcdef", (traveller, mother, elder, student, looker, soldier)):
        q = type(p)("crowd")
        q.fine = 0.27
        build_one(q)
        out.append(("Crowd_" + name, q))
    p.several = out


# ---------------------------------------------------------------- the looks that story_figures.py cannot take

if __name__ == "__main__":
    import ink_preview as ink
    key, folder = sys.argv[sys.argv.index("--") + 1:][:2]
    os.makedirs(folder, exist_ok=True)
    sf.dcm.reset()
    sf.APART.setdefault(key, "figures_station")
    p, root, parts = sf.build(key)
    if key == "crowd":
        obs = [bpy.data.objects["Crowd_" + n] for n in "abcdef"]
        for i, ob in enumerate(obs):
            ob.location.x = (i - 2.5) * 0.78
        light = ink.seen(ink.PLANT, (0, 1))
        for view, turned, eye in (("front", 0, (0, -5.4, 1.5)), ("back", 180, (0, -5.4, 1.6)), ("side", 90, (0, -5.4, 1.5)), ("quarter", 145, (0, -5.4, 1.9))):
            for ob in obs:
                ob.rotation_euler.z = math.radians(turned)
            bpy.context.view_layer.update()
            ink.Shot(eye, (0, 0, 0.88), 24, (1800, 800), sun=light["sun"][0]).save(os.path.join(folder, "crowd_%s.png" % view), light)
    else:
        bpy.data.objects.remove(bpy.data.objects["Envelope"])
        light = ink.seen(ink.PLANT, (0, 1))
        made = [ink.Shot(at, to, fov, (960, 1080), sun=light["sun"][0]).save(os.path.join(folder, "%s_bare_%s.png" % (key, n)), light)
                for n, at, to, fov in (("game", (0, -1.72, 1.55), (0, 0, 1.30), 50), ("turn", (1.0, -1.1, 1.45), (0, -0.05, 1.20), 40))]
        ink.sheet(made, os.path.join(folder, key + "_bare.png"), 2)
