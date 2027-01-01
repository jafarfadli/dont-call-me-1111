"""Chapter 4, the fourth floor: Team Leader Jang with his cup of tea (jang), the man who is "Prosecutor Cha" on his swivel
chair (cha_seat), and three callers at their desks (deskers).

    Blender -b --factory-startup -P story_figures.py -- jang|cha_seat|deskers [--preview DIR] [--export]

story_figures.py builds them (see APART there); their pictures are drawn by ../story_faces.py. Run on its own, this file
draws the callers side by side, which that preview cannot:

    Blender -b --factory-startup -P figures_floor.py -- DIR
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_figures as sf  # noqa: E402
import figures_station as station  # noqa: E402
from people import band, bend, cling, spline, strip, trunk  # noqa: E402
from sdf import Field, ball, brick, cone, egg, half, loft, prism, tube, turn, unit, vec  # noqa: E402
import ink_preview as ink  # noqa: E402


def leaning(degrees, pivot):
    """A lean about the hips (positive: forwards): the matrix, where a point goes, and where it came from."""
    r, o = turn("x", degrees), vec(pivot)
    return r, (lambda q: o + r @ (vec(q) - o)), (lambda q: o + r.T @ (vec(q) - o))


# ---------------------------------------------------------------- what is shared

def thinned(obs, share):
    """Locks of hair with fewer corners (each keeps its strand's picture)."""
    for ob in obs:
        m = ob.modifiers.new("Fewer", 'DECIMATE')
        m.ratio = share
        new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        ob.data = new


def side_stripe(p, field, sd, path, width=0.022):
    """A stripe down the outside of a leg: each point (y, z) of the path is found on the cloth by coming in from the side."""
    line = []
    for y, z in spline([(0, y, z) for y, z in path], 48)[:, 1:]:
        xs = np.linspace(sd * 0.36, sd * 0.05, 160)
        d = field.at(np.stack([xs, np.full(160, y), np.full(160, z)], axis=1))
        if (d <= 0).any():
            line.append((xs[np.argmax(d <= 0)], y, z))
    mid = vec(line)
    for _ in range(3):
        mid[1:-1] = (mid[:-2] + mid[1:-1] * 2 + mid[2:]) / 4
    mid[:, 0] += sd * 0.0015
    out = np.tile((sd, 0, 0), (len(mid), 1))
    along = np.gradient(mid, axis=0)
    across = np.cross(along, out)
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    ob = strip("Stripe", mid - across * width / 2, mid + across * width / 2, 0.0035, out)
    sf.shade(ob, None, 40)
    p.flat(ob, "stripe", part=31)

def carried(obs, how):
    """Pieces made upright, carried into the lean."""
    r, go, _ = how
    m = Matrix([[*r[i], float(go((0, 0, 0))[i])] for i in range(3)] + [[0, 0, 0, 1]])
    for ob in obs:
        normals = np.empty(len(ob.data.loops) * 3)
        ob.data.corner_normals.foreach_get("vector", normals)
        ob.data.transform(m)
        ob.data.normals_split_custom_set((normals.reshape(-1, 3) @ np.asarray(r).T).tolist())


def chair(p, seat=0.46, arms=True, coarse=1.0, back=(0.225, 0.830, -10)):
    """An office swivel chair: cushion, back on its bar, post, five feet on castors."""
    n = lambda t: max(40, int(t * coarse))
    sf.block(p, "Seat", (0, 0.010, seat - 0.037), (0.46, 0.43, 0.074), "chair", r=0.028, triangles=n(420), voxel=0.005, part=70)
    sf.block(p, "Plate", (0, 0.020, seat - 0.092), (0.24, 0.24, 0.030), "chairdark", r=0.008, triangles=n(100), voxel=0.005, part=71)
    y, z, lean = back
    sf.block(p, "Back", (0, y, z), (0.40, 0.065, 0.42), "chair", turn("x", lean), r=0.030, triangles=n(420), voxel=0.005, part=72)
    sf.wire(p, "Spine", [(0, 0.10, seat - 0.085), (0, y + 0.02, seat - 0.075), (0, y + 0.035, seat + 0.04), (0, y + 0.015, z - 0.10)], 0.022, "chairdark", group="Body", part=73, sides=6)
    sf.wire(p, "Post", [(0, 0.01, 0.10), (0, 0.01, seat - 0.085)], 0.030, "chairdark", group="Body", part=74, sides=10 if coarse >= 1 else 6)
    sf.wire(p, "Sleeve", [(0, 0.01, 0.09), (0, 0.01, 0.22)], 0.042, "chairdark", group="Body", part=75, sides=10 if coarse >= 1 else 6)
    for i in range(5):
        a = math.radians(72 * i + 36)
        foot = vec(math.sin(a) * 0.28, 0.01 - math.cos(a) * 0.28, 0.070)
        sf.wire(p, "Foot", [(0, 0.01, 0.125), foot], 0.022, "chairdark", group="Body", part=76 + i, sides=6 if coarse >= 1 else 4)
        sf.block(p, "Castor", (foot[0], foot[1], 0.028), (0.036, 0.056, 0.056), "headset", turn("z", math.degrees(a)), r=0.017, triangles=n(70), voxel=0.005, part=81 + i)
    if arms:
        for sd in (-1, 1):
            sf.wire(p, "ArmPost", [(sd * 0.19, 0.06, seat - 0.085), (sd * 0.285, 0.06, seat - 0.075), (sd * 0.285, 0.06, 0.640)], 0.017, "chairdark", group="Body", part=86, sides=8)
            sf.block(p, "Arm", (sd * 0.285, -0.010, 0.655), (0.070, 0.270, 0.034), "chairdark", r=0.014, triangles=n(160), voxel=0.004, part=87 + (sd > 0))


def headset(p, skull, mic, sides=(-1,), tris=1.0, group="Hair"):
    """A call headset on the head: the band over the crown, a cup on an ear, the boom round to `mic`."""
    top = [skull.at(s * 90, d, 0.019) for s, d in [(-1, d) for d in range(86, 0, -14)] + [(1, d) for d in range(0, 87, 14)]]
    sf.wire(p, "Band", spline(top, 24), 0.0068, "headset", group=group, part=90, sides=6)
    for sd in (-1, 1):
        at = p.chin + vec(sd * 0.085, 0.018, 0.108) * p.size
        r = (0.017, 0.031, 0.036) if sd in sides else (0.009, 0.017, 0.022)
        sf.piece(p, "Cup", at - 0.05, at + 0.05, [egg(at, r)], "headset", int(180 * tris), 0.0035, group=group, part=91)
        sf.piece(p, "Cushion", at - 0.05, at + 0.05, [egg(at - vec(sd * 0.012, 0, 0), (r[0] * 0.6, r[1] * 1.12, r[2] * 1.12))], "pad", int(120 * tris), 0.0035, group=group, part=92)
    sd = sides[0]
    start = p.chin + vec(sd * 0.095, 0.006, 0.096) * p.size
    sf.wire(p, "Boom", spline([start, p.chin + vec(sd * 0.092, -0.060, 0.056) * p.size, vec(mic) + vec(sd * 0.030, 0.012, 0.004), vec(mic)], 18), 0.0028, "headset", group=group, part=93, sides=5)
    sf.piece(p, "Mic", vec(mic) - 0.03, vec(mic) + 0.03, [egg(mic, (0.013, 0.009, 0.009))], "pad", int(90 * tris), 0.0022, group=group, part=94)


# ---------------------------------------------------------------- Team Leader Jang

def jang(p):
    """He stands as somebody who listens: his head a little to one side, a paper cup of tea at his belt."""
    import portraits  # noqa: E402 (his hair is the portraits' side parting; imported late, as it imports story_figures)
    c = 1.528
    face = sf.head(p, (0, -0.012, c), jaw=0.93, chin=0.92, neck=0.0470, size=1.05)
    n = len(p.pieces["Hair"])
    portraits.parted(p, part=34, lift=0.008, high=0.096, seed=21)
    thinned(p.pieces["Hair"][n:], 0.72)
    # Thin round glasses, a little down the nose.
    eye_z = 0.0965
    front = min(float(face.front(sd * 0.030, eye_z)) for sd in (-1, 1)) - 0.011
    k, chin = p.size, p.chin

    def at(x, y, z):
        return chin + vec(x, y, z) * k
    for sd in (-1, 1):
        sf.wire(p, "Rim", [at(sd * 0.0305 + math.cos(a) * 0.0195, front + abs(math.cos(a)) * 0.004 * max(math.cos(a) * sd, 0), eye_z - 0.005 + math.sin(a) * 0.0180)
                           for a in np.linspace(0, 2 * math.pi, 33)], 0.0010, "frame", part=45)
        sf.wire(p, "Temple", [at(sd * 0.050, front + 0.005, eye_z + 0.000), at(sd * 0.069, -0.055, eye_z + 0.006), at(sd * 0.078, 0.006, eye_z + 0.008), at(sd * 0.075, 0.030, eye_z - 0.016)], 0.0009, "frame", part=45)
    sf.wire(p, "Bridge", [at(-0.0110, front, eye_z - 0.001), at(0, front - 0.003, eye_z + 0.004), at(0.0110, front, eye_z - 0.001)], 0.0009, "frame", part=45)
    # His head inclined.
    sf.rigid(p, ("Face", "Hair"), turn("y", 6) @ turn("x", 4), p.pivot)

    low = -0.560
    f = Field((-0.38, -0.34, c - 0.62), (0.38, 0.22, c + 0.03), 0.0048)
    f.add(trunk("m", p.chin, wide=0.008, low=low, belly=0.008))
    shell = Field((-0.30, -0.24, c - 0.62), (0.30, 0.22, c + 0.03), 0.0048)
    shell.add(trunk("m", p.chin, wide=0.008, low=low, belly=0.008))
    f.cut(cone((0, 0.012, c - 0.062), (0, 0.012, c + 0.05), 0.0650, 0.0690), 0.003)
    vee = [(0.058, c + 0.03), (0.052, c - 0.060), (0.028, c - 0.185), (0.001, c - 0.262)]
    f.cut(prism(vee + [(-x, z) for x, z in vee[::-1]], -0.34, 0.0), 0.002)
    # The right hand round the cup at his belt (arm out in front), the left loose at his side.
    ahead, inward = unit((0.52, -0.854, 0.0)), unit((0.854, 0.52, 0.0))
    pose = {-1: (vec(-0.166, 0.012, c - 0.100), vec(-0.150, -0.165, c - 0.420), (-0.9, 0.55, -0.5)),
            1: (vec(0.166, 0.012, c - 0.100), vec(0.224, -0.038, c - 0.598), (0.45, 1.0, 0.1))}
    hold = {}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.290, 0.250, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.056, 0.018, c - 0.052)
        sf.arm(f, n, shoulder, elbow, wrist, (0.038, 0.0530, 0.0490, 0.0445, 0.0410, 0.0360), ends=0.030, crook=0.008 if sd < 0 else None)
        shell.add(tube([n, shoulder], [0.038, 0.053], 0.01), 0.03)
    ob = f.object("Cardigan", 4700)
    sf.shade_from(ob, f, 1.6)
    p.drawn(ob, "cardigan", on=shell, plain_back=True)
    under = Field((-0.16, -0.20, c - 0.36), (0.16, 0.16, c + 0.02), 0.0042)
    under.add(trunk("m", p.chin, wide=0.000, low=-0.340))
    under.cut(cone((0, 0.012, c - 0.055), (0, 0.012, c + 0.05), 0.0560, 0.0590), 0.003)
    ob = under.object("Shirt", 700)
    sf.shade_from(ob, under)
    p.flat(ob, "shirt")
    sf.collar(p, under, (0, 0.012, c - 0.034), (0.0575, 0.0560), "shirt", spread=0.040, drop=0.045, stand=0.022, meet=0.009, lift=0.005)
    sf.tie(p, under, c - 0.046, c - 0.30, "tie", wide=0.032)
    # The cardigan's ribbed edge round the opening.
    for sd in (-1, 1):
        edge = [(sd * 0.064, -0.02, c - 0.046), (sd * 0.060, -0.09, c - 0.075), (sd * 0.044, -0.13, c - 0.140), (sd * 0.026, -0.13, c - 0.200), (sd * 0.006, -0.13, c - 0.262)]
        p.flat(band("Edge", shell, edge, 0.019, 0.0050, 0.000, 28), "rib")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0365, "rib", long=0.060)
        sf.cuff(p, wrist + way * 0.012, way, 0.0285, "shirt", long=0.036)
    # The lanyard and the little key of the phone box.
    for sd in (-1, 1):
        cord = [(sd * 0.060, 0.03, c - 0.040), (sd * 0.066, -0.035, c - 0.055), (sd * 0.056, -0.10, c - 0.110), (sd * 0.032, -0.14, c - 0.200), (sd * 0.004, -0.14, c - 0.292)]
        p.flat(band("Lanyard", shell, cord, 0.0080, 0.0030, lambda t: 0.0030 + 0.0080 * min(max((t - 0.25) / 0.2, 0), 1), 30), "lanyard", part=32)
    y = float(shell.front(0.0, c - 0.300)) - 0.015
    top = vec(0, y, c - 0.305)
    sf.wire(p, "Bow", [top + vec(math.sin(a) * 0.012, 0, -0.012 + math.cos(a) * 0.012) for a in np.linspace(0, 2 * math.pi, 21)], 0.0036, "key", group="Body", part=46, sides=6)
    sf.wire(p, "Shank", [top + vec(0, 0, -0.024), top + vec(0, 0, -0.068)], 0.0040, "key", group="Body", part=46, sides=6)
    for dz, long in ((-0.068, 0.017), (-0.054, 0.012)):
        sf.wire(p, "Bit", [top + vec(0, 0, dz), top + vec(long, 0, dz)], 0.0036, "key", group="Body", part=46, sides=6)

    # The cup.
    elbow, wrist = hold[-1]
    at = wrist + unit(wrist - elbow) * 0.016
    sf.give_hand(p, at, ahead, inward, "r", elbow, scale=1.0, slim=1.02, curl=(42, 56, 40), fan=1, thumb=((0.62, 0.46, 0.64), (0.74, 0.66, 0.16), (0.52, 0.85, 0.02)), triangles=1400, voxel=0.0013)
    mid = at + ahead * 0.072 + inward * 0.0405
    foot, tall, r = vec(mid[0], mid[1], mid[2] - 0.048), 0.092, 0.031
    q = Field(foot - 0.06, foot + vec(0.06, 0.06, 0.16), 0.0016)
    q.add(cone((foot[0], foot[1], foot[2] - 0.1), (foot[0], foot[1], foot[2] + tall + 0.1), r * 0.76 - 0.026 * 0.08, r + 0.026 * 0.33))
    q.keep(half(foot + vec(0, 0, tall), (0, 0, 1)), 0.001)
    q.keep(half(foot, (0, 0, -1)), 0.001)
    q.add(tube([foot + vec(math.sin(a) * r, math.cos(a) * r, tall) for a in np.linspace(0, 2 * math.pi, 25)], [0.0022] * 25), 0.002)
    q.cut(cone(foot + vec(0, 0, tall - 0.014), foot + vec(0, 0, tall + 0.05), r - 0.005, r + 0.006), 0.001)
    ob = q.object("Cup", 800)
    sf.shade_from(ob, q)
    p.flat(ob, "cup", part=60)
    sf.piece(p, "Tea", foot - 0.06, foot + vec(0.06, 0.06, 0.16), [loft([(tall - 0.016, r - 0.004, r - 0.004, r - 0.004), (tall - 0.011, r - 0.004, r - 0.004, r - 0.004)]).moved((foot[0], foot[1], foot[2]))], "tea", 120, 0.0012, part=61)
    # The other hand, loose.
    elbow, wrist = hold[1]
    way = unit(wrist - elbow)
    sf.give_hand(p, wrist + way * 0.014, (0.03, -0.14, -1.0), (-1.0, 0.0, 0.0), "l", elbow, scale=1.0, curl=(16, 26, 20), fan=3,
                 thumb=((0.66, 0.34, 0.66), (0.90, 0.30, 0.30), (0.96, 0.24, 0.10)), triangles=1300, voxel=0.0014)

    sf.legs(p, c - 0.500, "trousers", waist=(0.138, 0.090, 0.090), apart=0.086, hip=0.076, knee=0.058, hem=0.053, foot=0.085, triangles=1700)
    for sd in (-1, 1):
        m = Matrix.Translation((sd * 0.090, 0.0, 0.0)) @ Matrix.Rotation(math.radians(sd * 10), 4, 'Z')
        for name, rows, colour, tris, part in (("Ankle", [(0.030, 0.032, 0.060, 0.040, 0, 0.004), (0.060, 0.033, 0.045, 0.040, 0, 0.008), (0.130, 0.034, 0.034, 0.038, 0, 0.012)], "sock", 200, 47),
                                               ("Slipper", [(0.012, 0.052, 0.150, 0.066, 0, 0.0), (0.038, 0.052, 0.140, 0.060, 0, 0.0), (0.064, 0.040, 0.090, 0.048, 0, -0.008), (0.076, 0.030, 0.050, 0.030, 0, -0.024)], "slippers", 380, 48),
                                               ("Sole", [(0.000, 0.055, 0.155, 0.070), (0.016, 0.055, 0.155, 0.070)], "sole", 180, 49)):
            g = Field((-0.08, -0.20, -0.01), (0.08, 0.10, 0.15), 0.0032)
            g.add(loft(rows, square=2.3, round_ends=0.007 if name != "Sole" else 0.003))
            if name == "Slipper":
                g.cut(egg((0, 0.004, 0.082), (0.035, 0.052, 0.042)), 0.004)
            ob = g.object(name, tris)
            sf.shade_from(ob, g)
            ob.data.transform(m)
            p.flat(ob, colour, part=part)


# ---------------------------------------------------------------- "Prosecutor Cha"

def cha_seat(p):
    """Leaning back in his chair, one forearm on its arm, his chopsticks stopped half way."""
    import portraits  # noqa: E402 (his thinning hair is the portraits' parting, set far back)
    c = 1.130
    r, go, came = leaning(-10, (0, 0.020, 0.560))
    sf.head(p, (0, -0.012, c), jaw=1.22, chin=1.10, neck=0.0640, size=1.12)
    n = len(p.pieces["Hair"])
    portraits.parted(p, part=30, lift=0.005, high=0.114, seed=8)
    thinned(p.pieces["Hair"][n:], 0.75)

    lo, hi = (-0.46, -0.44, c - 0.64), (0.46, 0.30, c + 0.03)
    f, shell = Field(lo, hi, 0.0052), Field(lo, hi, 0.0052)
    for g in (f, shell):
        g.add(trunk("m", p.chin, wide=0.040, low=-0.575, belly=0.055))
    f.cut(cone((0, 0.012, c - 0.066), (0, 0.012, c + 0.05), 0.082, 0.090), 0.003)
    gap = [(0.082, c + 0.04), (0.062, c - 0.110), (0.060, c - 0.270), (0.078, c - 0.440), (0.115, c - 0.64)]
    f.cut(prism(gap + [(-x, z) for x, z in gap[::-1]], -0.44, 0.0), 0.003)
    # Where his hands are once he has leaned back: the left on the chair's arm, the right up with the chopsticks.
    elbows = {-1: vec(-0.282, 0.055, 0.722), 1: vec(0.292, 0.085, 0.716)}
    wrists = {-1: vec(-0.205, -0.170, 0.860), 1: vec(0.292, -0.150, 0.700)}
    hold = {}
    for sd in (-1, 1):
        shoulder = vec(sd * 0.190, 0.014, c - 0.112)
        elbow, wrist = came(elbows[sd]), came(wrists[sd])
        hold[sd] = (elbow, wrist)
        n = (sd * 0.070, 0.022, c - 0.060)
        sf.arm(f, n, shoulder, elbow, wrist, (0.048, 0.0700, 0.0640, 0.0560, 0.0510, 0.0420), ends=0.030, crook=0.008 if sd < 0 else None)
        shell.add(tube([n, shoulder], [0.048, 0.070], 0.01), 0.03)
    ob = f.object("Jacket", 2700)
    sf.shade_from(ob, f, 1.6)
    p.drawn(ob, "jacket", on=shell, plain_back=True)
    under = Field((-0.30, -0.30, c - 0.62), (0.30, 0.22, c + 0.02), 0.0048)
    under.add(trunk("m", p.chin, wide=0.026, low=-0.560, belly=0.052))
    under.cut(cone((0, 0.012, c - 0.064), (0, 0.012, c + 0.05), 0.0740, 0.0790), 0.003)
    ob = under.object("Shirt", 1200)
    sf.shade_from(ob, under)
    p.drawn(ob, "shirt")
    sf.collar(p, under, (0, 0.012, c - 0.044), (0.077, 0.074), "shirt", spread=0.066, drop=0.058, stand=0.024, meet=0.026, lift=0.007)
    # The tie pulled down and to one side.
    sf.tie(p, under, c - 0.094, c - 0.440, "tie", wide=0.044)
    for sd in (-1, 1):
        edge = [(sd * 0.085, -0.03, c - 0.060), (sd * 0.082, -0.11, c - 0.105), (sd * 0.074, -0.16, c - 0.200), (sd * 0.064, -0.18, c - 0.285)]
        p.flat(band("Lapel", shell, edge, lambda t: 0.016 + 0.040 * math.sin(math.pi * min(t * 0.95 + 0.05, 1.0)), 0.0055, 0.0015, 24), "trim")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0425, "trim", long=0.052)
        sf.cuff(p, wrist + way * 0.014, way, 0.0335, "shirt", long=0.044)

    # The headset he has pushed down round his neck.
    path = [(-0.085, -0.120, c - 0.118), (-0.105, -0.060, c - 0.060), (-0.100, 0.030, c - 0.030), (-0.055, 0.090, c - 0.026), (0.0, 0.105, c - 0.028),
            (0.055, 0.090, c - 0.026), (0.100, 0.030, c - 0.030), (0.105, -0.060, c - 0.060), (0.085, -0.120, c - 0.118)]
    line = cling(shell, path, 0.017)[0]
    sf.wire(p, "Neckband", spline(line, 40), 0.0095, "headset", group="Body", part=90, sides=7)
    for sd, end in ((-1, line[0]), (1, line[-1])):
        at = end + vec(0, -0.012, -0.022)
        sf.piece(p, "Cup", at - 0.08, at + 0.08, [egg(at, (0.036, 0.022, 0.042), turn("y", sd * 14))], "headset", 240, 0.0035, part=91)
        sf.piece(p, "Cushion", at - 0.08, at + 0.08, [egg(at + vec(0, 0.012, 0), (0.042, 0.014, 0.049), turn("y", sd * 14))], "pad", 180, 0.0035, part=92)
        sf.piece(p, "Disc", at - 0.08, at + 0.08, [egg(at + vec(0, -0.020, 0), (0.016, 0.006, 0.019))], "metal", 80, 0.0022, part=95)
    at = line[-1] + vec(0, -0.030, -0.028)
    mic = at + vec(-0.060, -0.050, -0.048)
    sf.wire(p, "Boom", spline([at, at + vec(-0.012, -0.040, -0.036), mic], 12), 0.0036, "headset", group="Body", part=93, sides=5)
    sf.piece(p, "Mic", mic - 0.03, mic + 0.03, [egg(mic, (0.016, 0.011, 0.011))], "pad", 90, 0.0022, part=94)

    # The right hand closed on the chopsticks, the left over the end of the chair's arm.
    elbow, wrist = hold[-1]
    ahead = unit(came(wrists[-1] + vec(0.52, -0.62, 0.40)) - wrist)
    palm = unit(came(wrists[-1] + vec(0.72, 0.45, -0.25)) - wrist)
    palm = unit(palm - ahead * (palm @ ahead))
    at = wrist + ahead * 0.012
    sf.give_hand(p, at, ahead, palm, "r", elbow, scale=1.06, slim=1.14, curl=(44, 66, 48), fan=1, curls={"index": (26, 44, 34), "middle": (36, 58, 44)},
                 thumb=((0.66, 0.42, 0.62), (0.80, 0.56, 0.20), (0.70, 0.70, -0.08)), triangles=1400, voxel=0.0013)
    grip = at + ahead * 0.098 + palm * 0.032
    way = unit(came(wrists[-1] + vec(0.30, -0.10, 1.0)) - wrist)
    side = unit(np.cross(way, ahead))
    for sd in (-1, 1):
        sf.wire(p, "Chopstick", [grip - way * 0.080 + side * sd * 0.011, grip + way * 0.150 + side * sd * 0.004], 0.0034, "wood", group="Body", part=96 + (sd > 0), sides=6)
    elbow, wrist = hold[1]
    at = wrist + unit(wrist - elbow) * 0.018
    ahead = unit(came(wrists[1] + vec(-0.04, -1.0, -0.16)) - wrist)
    down = unit(came(wrists[1] + vec(0.0, 0.16, -1.0)) - wrist)
    sf.give_hand(p, at, ahead, down, "l", elbow, scale=1.06, slim=1.14, curl=(20, 30, 22), fan=3, thumb=((0.55, 0.35, 0.76), (0.80, 0.45, 0.40), (0.90, 0.42, 0.12)), triangles=1400, voxel=0.0014)

    # All of that leans back; his face stays level with whoever he is looking at.
    sf.rigid(p, ("Body", "Face", "Hair"), r, (0, 0.020, 0.560))
    p.pivot, p.chin = go(p.pivot), go(p.chin)
    sf.rigid(p, ("Face", "Hair"), turn("x", 8), p.pivot)

    # Track bottoms with their side stripe, knees apart.
    seat = 0.46
    j = Field((-0.34, -0.52, 0.09), (0.34, 0.22, seat + 0.24), 0.0055)
    j.add(loft([(seat - 0.002, 0.180, 0.118, 0.120, 0, 0.018), (seat + 0.065, 0.184, 0.124, 0.122, 0, 0.022), (seat + 0.140, 0.165, 0.112, 0.112, 0, 0.040)], square=2.3, round_ends=0.02))
    knees = {}
    for sd in (-1, 1):
        knee = vec(sd * 0.165, -0.340 + 0.025 * (sd < 0), seat + 0.072)
        ankle = vec(sd * 0.180, -0.395 + 0.045 * (sd < 0), 0.125)
        knees[sd] = (knee, ankle)
        j.add(tube([(sd * 0.095, 0.020, seat + 0.078), knee], [0.095, 0.072], 0.02), 0.025)
        j.add(tube([knee + vec(0, -0.004, -0.012), ankle], [0.070, 0.050], 0.02), 0.018)
        j.press([(sd * 0.05, -0.06, seat + 0.19), (sd * 0.12, -0.10, seat + 0.18), (sd * 0.20, -0.06, seat + 0.12)], 0.012, 0.009)
    j.keep(half((0, 0, 0.115), (0, 0, -1)), 0.004)
    ob = j.object("Track", 1300)
    sf.shade_from(ob, j)
    p.flat(ob, "track")
    for sd, (knee, ankle) in knees.items():
        side_stripe(p, j, sd, [(0.020, seat + 0.090), (-0.120, seat + 0.085), (knee[1] + 0.035, knee[2] + 0.005), (knee[1] + 0.004, knee[2] - 0.040), (knee[1] - 0.006, knee[2] - 0.130),
                               (ankle[1] - 0.004, 0.260), (ankle[1], 0.135)])
        q = Field(ankle - 0.08, ankle + 0.08, 0.0035)
        q.add(cone(ankle + vec(0, 0, 0.000), ankle + vec(0, 0, 0.034), 0.054, 0.056))
        ob = q.object("Hem", 220)
        sf.shade_from(ob, q)
        p.flat(ob, "band", part=33)
        # Socks in plastic bath slippers.
        m = Matrix.Translation((ankle[0], ankle[1] + 0.012, 0.0)) @ Matrix.Rotation(math.radians(sd * 10), 4, 'Z')
        g = Field((-0.08, -0.20, 0.0), (0.08, 0.09, 0.18), 0.0035)
        g.add(loft([(0.032, 0.046, 0.140, 0.058, 0, 0.0), (0.056, 0.047, 0.134, 0.054, 0, 0.0), (0.078, 0.038, 0.070, 0.044, 0, -0.004), (0.150, 0.039, 0.040, 0.042, 0, -0.012)], square=2.3, round_ends=0.011))
        ob = g.object("Sock", 300)
        sf.shade_from(ob, g)
        ob.data.transform(m)
        p.flat(ob, "sock")
        g = Field((-0.08, -0.20, -0.01), (0.08, 0.10, 0.06), 0.0035)
        g.add(loft([(0.000, 0.060, 0.152, 0.075), (0.032, 0.060, 0.152, 0.075)], square=2.4, round_ends=0.006))
        ob = g.object("Slide", 260)
        sf.shade_from(ob, g)
        ob.data.transform(m)
        p.flat(ob, "slipsole", part=34)
        g = Field((-0.08, -0.16, 0.0), (0.08, 0.05, 0.12), 0.0028)
        g.add(loft([(0.030, 0.058, 0.142, 0.060), (0.062, 0.056, 0.136, 0.056), (0.093, 0.036, 0.085, 0.040)], square=2.3, round_ends=0.006))
        g.keep(brick((0, -0.063, 0.065), (0.16, 0.062, 0.10), 0.004), 0.003)
        ob = g.object("Strap", 260)
        sf.shade_from(ob, g)
        ob.data.transform(m)
        p.flat(ob, "slipper", part=35)
    chair(p, seat, coarse=0.5, back=(0.232, 0.830, -10))


# ---------------------------------------------------------------- the callers

def caller(c, skin, sex, lean):
    """One of the callers: a person whose head is on, and the lean their back will take."""
    p = sf.Person("deskers")
    p.fine, p.lite = 0.36, 0.7
    sf.head(p, (0, -0.012, c), jaw=0.94 if sex == "f" else 1.02, chin=0.88 if sex == "f" else 0.98, neck=0.043 if sex == "f" else 0.050, ears=0.9)
    sf.recolour(p, skin)
    return p, leaning(lean, (0, 0.020, 0.540))


def torso(p, go_came, sex, colour, elbows, wrists, wide=0.014, triangles=2400, name="Top"):
    """A trunk and both arms to where the elbows and wrists end up; returns the trunk and the arms before the lean."""
    r, go, came = go_came
    # The chin as it was before the head went forward with the back.
    chin = came(p.chin)
    c = float(chin[2])
    f = Field((-0.38, -0.66, 0.44), (0.38, 0.30, c + 0.03), 0.0058)
    shell = Field((-0.28, -0.24, 0.46), (0.28, 0.22, c + 0.03), 0.0058)
    for g in (f, shell):
        g.add(trunk(sex, chin, wide=wide, low=0.50 - c))
    f.cut(cone((0, 0.012, c - 0.055), (0, 0.012, c + 0.05), 0.054, 0.060), 0.003)
    hold = {}
    w = {"m": 0.166, "f": 0.146}[sex]
    for sd in (-1, 1):
        elbow, wrist = came(elbows[sd]), came(wrists[sd])
        hold[sd] = (elbow, wrist)
        n = (sd * 0.055, 0.018, c - 0.056)
        sf.arm(f, n, vec(sd * w, 0.012, c - 0.105), elbow, wrist, (0.036, 0.0530, 0.0495, 0.0460, 0.0420, 0.0350), folds=False, crook=0.008)
        shell.add(tube([n, vec(sd * w, 0.012, c - 0.105)], [0.036, 0.053], 0.01), 0.03)
    ob = f.object(name, triangles)
    sf.shade_from(ob, f, 1.6)
    p.flat(ob, colour)
    carried([ob], go_came)
    return shell, hold


def hands(p, hold, skin, which, **kw):
    """A hand at the end of an arm; kw: where its fingers point and its palm faces, once leaned."""
    how, side = kw.pop("lean"), which
    r = how[0]
    elbow, wrist = hold[side]
    way = unit(wrist - elbow)
    sf.give_hand(p, wrist - way * 0.006, r.T @ unit(kw.pop("fingers")), r.T @ unit(kw.pop("palm")), "r" if side < 0 else "l", elbow, colour=skin,
                 scale=kw.pop("scale", 0.94), triangles=kw.pop("triangles", 620), voxel=0.0024, **kw)
    carried([p.pieces["Body"][-1]], how)


def lower(p, colour, apart=0.095):
    """Lap, shins and shoes of somebody on a seat 0.46 high."""
    lap = Field((-0.26, -0.56, 0.06), (0.26, 0.20, 0.68), 0.008)
    lap.add(loft([(0.458, 0.150, 0.095, 0.110, 0, 0.018), (0.530, 0.152, 0.098, 0.108, 0, 0.022), (0.590, 0.125, 0.080, 0.090, 0, 0.022)], square=2.3, round_ends=0.015))
    for sd in (-1, 1):
        lap.add(tube([(sd * 0.085, 0.02, 0.530), (sd * apart * 1.15, -0.37, 0.525)], [0.082, 0.064], 0.02), 0.02)
        lap.add(tube([(sd * apart * 1.15, -0.37, 0.510), (sd * apart * 1.2, -0.355, 0.095)], [0.060, 0.046], 0.02), 0.02)
    ob = lap.object("Lap", 620)
    sf.shade_from(ob, lap)
    p.flat(ob, colour)
    for sd in (-1, 1):
        g = Field((-0.07, -0.20, -0.01), (0.07, 0.10, 0.13), 0.0065)
        g.add(loft([(0.004, 0.047, 0.150, 0.076), (0.040, 0.046, 0.140, 0.070), (0.072, 0.038, 0.076, 0.064, 0, 0.004), (0.110, 0.037, 0.040, 0.050, 0, 0.012)], square=2.3, round_ends=0.012))
        ob = g.object("Shoe", 120)
        sf.shade_from(ob, g)
        ob.data.transform(Matrix.Translation((sd * apart * 1.2, -0.355, 0.0)) @ Matrix.Rotation(math.radians(sd * 9), 4, 'Z'))
        p.flat(ob, "shoes")


def seated_head(p, go_came, up=0.0, tilt=0.0, turned=0.0):
    """The head carried forward with the back, then lifted or inclined."""
    r, go, _ = go_came
    sf.rigid(p, ("Face", "Hair"), r, (0, 0.020, 0.540))
    p.pivot, p.chin = go(p.pivot), go(p.chin)
    sf.rigid(p, ("Face", "Hair"), turn("z", turned) @ turn("y", tilt) @ turn("x", -up), p.pivot)


def desk_a():
    """A woman of about thirty-five: a low bun, a mustard cardigan, two fingers on the headset's microphone."""
    p, how = caller(1.085, "skin", "f", 12)
    station.features(p, "hair_a")
    p.strand = 0
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.082), (0.0640, 0.095, 0.096)), nape=0.02, triangles=420, colour="hair_a")
    rnd = random.Random(3)
    out = []
    for sd in (-1, 1):
        for i, (around, down, end) in enumerate(((22, 40, 96), (44, 52, 106), (70, 64, 116), (98, 74, 118))):
            out.append(([skull.at(sd * 4, 10 + i * 9, 0.005), skull.at(sd * around, down * 0.72, 0.014), skull.at(sd * (around + 26), down, 0.012), skull.at(sd * (128 + 10 * i + rnd.uniform(-3, 3)), end, 0.006)], 0.046))
    sf.locks(p, skull, out, thick=0.009, seed=3, twist=8, n=9)
    at = p.chin + vec(0, 0.118, 0.052)
    sf.piece(p, "Bun", at - 0.07, at + 0.07, [egg(at, (0.046, 0.036, 0.040))], "hair_a", 380, 0.0035, group="Hair", part=43)
    sf.wire(p, "BunTie", [at + vec(math.cos(a) * 0.034, -0.016, math.sin(a) * 0.030) for a in np.linspace(0, 2 * math.pi, 17)], 0.0050, "hair_c", part=44, sides=5)
    headset(p, skull, p.chin + vec(-0.030, -0.104, 0.040), tris=0.7)
    seated_head(p, how, up=3, turned=-6)
    mic = p.chin + vec(-0.035, -0.100, 0.036)
    shell, hold = torso(p, how, "f", "mustard", {-1: vec(-0.160, -0.295, 0.778), 1: vec(0.190, -0.285, 0.774)}, {-1: mic + vec(-0.052, -0.012, -0.088), 1: vec(0.070, -0.495, 0.768)})
    # A cream collar, laid on before the lean and carried with it.
    n = len(p.pieces["Body"])
    sf.collar(p, shell, (0, 0.012, 1.085 - 0.038), (0.054, 0.052), "cream", spread=0.034, drop=0.040, stand=0.016, meet=0.008, lift=0.006)
    carried(p.pieces["Body"][n:], how)
    hands(p, hold, "skin", -1, lean=how, fingers=(0.50, -0.20, 0.84), palm=(0.84, 0.20, -0.46), curl=(14, 42, 34), curls={"ring": (60, 80, 50), "little": (66, 82, 52)},
          thumb=((0.60, 0.50, 0.62), (0.80, 0.55, 0.22), (0.86, 0.50, -0.05)), scale=0.88, slim=0.92)
    hands(p, hold, "skin", 1, lean=how, fingers=(-0.40, -0.92, 0.0), palm=(0.0, 0.0, -1.0), curl=(8, 16, 12), scale=0.88, slim=0.92)
    lower(p, "skirt", apart=0.075)
    return p


def desk_b():
    """A young man in a grey hoodie, hunched, his chin in his hand."""
    p, how = caller(1.090, "skin_b", "m", 20)
    station.features(p, "hair_b")
    skull = station.short_hair(p, 17, 1, "hair_b", 1.1)
    headset(p, skull, p.chin + vec(0.034, -0.102, 0.040), sides=(1,), tris=0.7)
    seated_head(p, how, up=1, tilt=-7, turned=5)
    # The tip of his chin as the turned head has it: the lowest of the skin's foremost points.
    skin = np.array([ob.matrix_world @ v.co for ob in p.pieces["Face"] for v in ob.data.vertices])
    fore = skin[skin[:, 1] < skin[:, 1].min() + 0.035]
    chin = vec(fore[np.argmin(fore[:, 2])])
    print("CHIN", np.round(chin, 3), np.round(p.chin, 3))
    shell, hold = torso(p, how, "m", "hoodie", {-1: vec(-0.100, -0.345, 0.776), 1: vec(0.215, -0.290, 0.776)}, {-1: chin + vec(-0.006, -0.004, -0.096), 1: vec(0.020, -0.470, 0.770)}, wide=0.022)
    c = 1.090
    h = Field((-0.17, -0.12, c - 0.20), (0.17, 0.22, c + 0.06), 0.0055)
    h.add(egg((0, 0.105, c - 0.075), (0.108, 0.048, 0.082), turn("x", -24)))
    h.add(tube([(-0.060, -0.040, c - 0.050), (-0.082, 0.040, c - 0.022), (0.0, 0.096, c - 0.008), (0.082, 0.040, c - 0.022), (0.060, -0.040, c - 0.050)], [0.016, 0.022, 0.025, 0.022, 0.016], 0.01), 0.02)
    ob = h.object("Hood", 520)
    sf.shade_from(ob, h)
    carried([ob], how)
    p.flat(ob, "hoodie")
    for sd in (-1, 1):
        line = cling(shell, [(sd * 0.020, -0.10, c - 0.075), (sd * 0.030, -0.13, c - 0.13), (sd * 0.028, -0.13, c - 0.19)], 0.008)[0]
        sf.wire(p, "Cord", [how[1](q) for q in spline(line, 10)], 0.0035, "cord", group="Body", part=52, sides=4)
    hands(p, hold, "skin_b", -1, lean=how, fingers=(0.04, -0.05, 1.0), palm=(0.06, 1.0, 0.05), curl=(66, 92, 60), curls={"index": (44, 62, 40)},
          thumb=((0.55, 0.15, 0.82), (0.80, 0.30, 0.52), (0.90, 0.38, 0.22)), scale=0.96)
    hands(p, hold, "skin_b", 1, lean=how, fingers=(-0.86, -0.50, 0.0), palm=(0.0, 0.0, -1.0), curl=(18, 30, 22), scale=0.96)
    lower(p, "jeans", apart=0.105)
    return p


def desk_c():
    """A woman of fifty: short permed hair, a violet padded vest, writing it all down."""
    p, how = caller(1.075, "skin", "f", 14)
    station.features(p, "hair_c")
    skull = sf.scalp(p)
    rnd = random.Random(8)
    f = Field(skull.c - skull.r - 0.04, skull.c + skull.r + 0.04, 0.0032)
    f.add(egg(skull.c, skull.r * 1.02))
    f.cut(egg(p.chin + vec(0, -0.103, 0.082), vec(0.064, 0.095, 0.097)), 0.004)
    f.keep(half(p.chin + vec(0, 0.02, 0.050), (0, -0.55, -1)), 0.01)
    n = 0
    for d in (8, 30, 52, 74, 96, 112):
        count = max(4, int(round(17 * math.sin(math.radians(d)))))
        for i in range(count):
            a = -180 + 360 * (i + 0.5 * (n % 2)) / count + rnd.uniform(-5, 5)
            if d > (46 if abs(a) < 40 else 66 if abs(a) < 66 else 92 if abs(a) < 100 else 120):
                continue
            f.add(egg(skull.at(a, d, 0.006), (0.019, 0.019, 0.018)), 0.003)
        n += 1
    ob = f.object("Curls", 1500)
    sf.shade_from(ob, f, 1.0)
    p.flat(ob, "hair_c", "Hair", 40)
    headset(p, sf.scalp(p, 0.012), p.chin + vec(-0.032, -0.102, 0.040), tris=0.7)
    seated_head(p, how, up=-9, turned=4)
    shell, hold = torso(p, how, "f", "cream", {-1: vec(-0.205, -0.280, 0.776), 1: vec(0.190, -0.290, 0.774)}, {-1: vec(-0.085, -0.465, 0.778), 1: vec(0.085, -0.480, 0.768)}, wide=0.008, triangles=2000)
    c = 1.075
    v = Field((-0.30, -0.30, 0.46), (0.30, 0.24, c + 0.02), 0.0052)
    v.add(trunk("f", vec(0, -0.012, c), wide=0.028, low=0.52 - c))
    v.cut(cone((0, 0.008, c - 0.085), (0, 0.008, c + 0.06), 0.068, 0.076), 0.004)
    vee = [(0.052, c + 0.03), (0.034, c - 0.080), (0.002, c - 0.150), (-0.034, c - 0.080), (-0.052, c + 0.03)]
    v.cut(prism(vee, -0.30, 0.0), 0.003)
    for sd in (-1, 1):
        v.cut(egg((sd * 0.185, 0.010, c - 0.145), (0.040, 0.20, 0.092)), 0.004)
    for z in (c - 0.215, c - 0.290, c - 0.365, c - 0.440):
        v.press([(-0.17, -0.06, z), (-0.08, -0.15, z - 0.004), (0, -0.16, z - 0.006), (0.08, -0.15, z - 0.004), (0.17, -0.06, z)], 0.010, 0.008)
    ob = v.object("Vest", 1500)
    sf.shade_from(ob, v, 1.6)
    carried([ob], how)
    p.flat(ob, "violet")
    zip_line = cling(v, [(0.0, -0.16, c - 0.160), (0.0, -0.16, c - 0.30), (0.0, -0.16, c - 0.46)], 0.003)[0]
    sf.wire(p, "Zip", [how[1](q) for q in spline(zip_line, 12)], 0.0045, "quilt", group="Body", part=52, sides=4)
    hands(p, hold, "skin", -1, lean=how, fingers=(0.30, -0.95, -0.06), palm=(0.94, 0.28, -0.18), curl=(34, 60, 44), curls={"index": (22, 40, 30)},
          thumb=((0.62, 0.66, 0.42), (0.74, 0.66, 0.10), (0.70, 0.70, -0.12)), scale=0.90, slim=0.94)
    hands(p, hold, "skin", 1, lean=how, fingers=(-0.62, -0.78, 0.0), palm=(0.0, 0.0, -1.0), curl=(8, 16, 12), scale=0.90, slim=0.94)
    # The pad under her pen.
    sf.block(p, "Pad", (-0.020, -0.560, 0.745), (0.150, 0.200, 0.009), "paper", turn("z", -14), r=0.003, triangles=80, voxel=0.003, part=62)
    elbow, wrist = hold[-1]
    tip = vec(-0.015, -0.565, 0.751)
    mid = how[1](wrist) + vec(0.052, -0.066, 0.006)
    sf.wire(p, "Pen", [tip, mid, mid + unit(mid - tip) * 0.075], 0.0048, "pen", group="Body", part=63, sides=6)
    lower(p, "slacks", apart=0.078)
    return p


def deskers(p):
    """Three callers, one mesh each, all with the middle of their seat over the origin."""
    out = []
    for name, build_one in (("a", desk_a), ("b", desk_b), ("c", desk_c)):
        q = build_one()
        chair(q, 0.46, arms=False, coarse=0.35, back=(0.235, 0.800, -6))
        out.append(("Desk_" + name, q))
    p.several = out


SHOTS = {
    "jang": (ink.seen(ink.PLANT, (0, 1)), {
        "game": ((0.0, -1.72, 1.55), (0.0, 0.0, 1.35), 46, (960, 1080)),
        "close": ((0.0, -0.95, 1.62), (0.0, 0.0, 1.55), 30, (960, 1080)),
        "turn": ((0.72, -0.86, 1.50), (-0.03, -0.08, 1.32), 40, (960, 1080)),
        "whole": ((0.0, -3.4, 1.30), (0.0, 0.0, 0.90), 34, (640, 1080)),
    }),
    "cha_seat": (ink.seen(ink.PLANT, (0, 1)), {
        "game": ((0.0, -1.75, 1.35), (0.0, 0.0, 0.88), 42, (960, 1080)),
        "close": ((0.0, -1.00, 1.28), (0.0, 0.0, 1.06), 34, (960, 1080)),
        "turn": ((1.15, -1.25, 1.25), (0.0, -0.08, 0.72), 44, (960, 1080)),
        "whole": ((-2.6, -0.45, 1.0), (0.0, -0.08, 0.64), 34, (960, 1080)),
    }),
}


if __name__ == "__main__":
    folder = sys.argv[sys.argv.index("--") + 1]
    os.makedirs(folder, exist_ok=True)
    sf.dcm.reset()
    sf.APART.setdefault("deskers", "figures_floor")
    p, root, parts = sf.build("deskers")
    obs = [bpy.data.objects["Desk_" + n] for n in "abc"]
    light = ink.seen(ink.PLANT, (0, 1))
    made = []
    for view, turned, eye, to, fov, size in (("front", 0, (0, -3.2, 1.35), (0, 0, 0.72), 30, (1600, 900)), ("quarter", 40, (0, -3.2, 1.6), (0, 0, 0.70), 30, (1600, 900)),
                                             ("side", 90, (0, -3.2, 1.05), (0, 0, 0.68), 30, (1600, 900))):
        for i, ob in enumerate(obs):
            ob.location.x = (i - 1) * 0.80
            ob.rotation_euler.z = math.radians(turned)
        bpy.context.view_layer.update()
        ink.Shot(eye, to, fov, size, sun=light["sun"][0]).save(os.path.join(folder, "deskers_%s.png" % view), light)
    for i, ob in enumerate(obs):
        for other in obs:
            other.hide_render = other.hide_viewport = other != ob
            other.location.x = 0
        ob.rotation_euler.z = math.radians(18)
        bpy.context.view_layer.update()
        made.append(ink.Shot((0, -1.5, 1.30), (0, -0.1, 0.92), 34, (800, 900), sun=light["sun"][0]).save(os.path.join(folder, "deskers_near_%s.png" % "abc"[i]), light))
    ink.sheet(made, os.path.join(folder, "deskers_near.png"), 3)
