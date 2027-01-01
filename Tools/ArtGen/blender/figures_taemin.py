"""Taemin in the winter, the night he is found out: standing in the cold (taemin_out), and bent forwards on a seat, about to say
it (taemin_seat; the seat, 0.46 high, is not part of him).

    Blender -b --factory-startup -P story_figures.py -- taemin_out|taemin_seat [--preview DIR] [--export]

story_figures.py builds them (see APART there); their pictures are drawn by ../story_faces.py.
"""
import math
import os
import sys

import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_figures as sf  # noqa: E402
from figures_floor import carried, leaning  # noqa: E402
from people import band, bend, cling, spline  # noqa: E402
from people import trunk  # noqa: E402
from sdf import Field, cone, egg, half, loft, prism, tube, turn, unit, vec  # noqa: E402
import ink_preview as ink  # noqa: E402


def young_head(p, c, y=-0.012):
    """The same head and hair as at the office."""
    sf.head(p, (0, y, c), jaw=0.98, chin=0.98, neck=0.050, size=1.03)
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.088), (0.0650, 0.095, 0.104)))
    sf.curtains(p, skull, seed=5)


def around(field, z, out=0.0, n=40, middle=0.012):
    """The loop round a trunk at one height, `out` above its surface."""
    pts = []
    for a in np.linspace(0, 2 * math.pi, n + 1):
        way = vec(math.sin(a), -math.cos(a), 0)
        r = np.linspace(0.40, 0.02, 190)
        q = vec(0, middle, z) + way * r[:, None]
        inside = field.at(q) <= 0
        pts.append(q[np.argmax(inside)] + way * out if inside.any() else vec(0, middle, z) + way * 0.1)
    return pts


def jacket(p, c, pose, shrug=0.0, upper=0.290, lower=0.250):
    """The short padded jacket over the grey hoodie, collar up, zipped to the chest, the hood down his back. pose: by side,
    (where the shoulder, the wrist and the elbow's side are). Returns the arms and the jacket's outer shape."""
    lo, hi = (-0.44, -0.62, c - 0.62), (0.44, 0.28, c + 0.05)
    f, shell = Field(lo, hi, 0.0050), Field(lo, hi, 0.0050)
    hem = c - 0.545
    for g in (f, shell):
        g.add(trunk("m", p.chin, wide=0.026, low=-0.575))
        g.keep(half((0, 0, hem), (0, 0, -1)), 0.012)
        for sd in (-1, 1):
            g.add(egg((sd * 0.128, 0.016, c - 0.105 + shrug), (0.070, 0.062, 0.034), turn("y", sd * 20)), 0.03)
    bands = [c - d for d in (0.185, 0.275, 0.365, 0.455)]
    loops = [around(shell, z) for z in bands]
    for line in loops:
        f.press(line, 0.019, 0.016)
    hold = {}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, upper, lower, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.060, 0.020, c - 0.056)
        sf.arm(f, n, shoulder, elbow, wrist, (0.040, 0.0610, 0.0580, 0.0530, 0.0490, 0.0400), ends=0.028, folds=False, crook=0.007)
        shell.add(tube([n, shoulder], [0.040, 0.061], 0.01), 0.03)
    # The sleeves' own puffs.
    for sd, (elbow, wrist) in hold.items():
        for a, b, places, r in ((pose[sd][0], elbow, (0.40, 0.72), 0.055), (elbow, wrist, (0.30, 0.64), 0.049)):
            for t in places:
                way = unit(b - a)
                u = unit(np.cross(way, (0, 1, 0.2)))
                v = np.cross(way, u)
                mid = a + (b - a) * t
                f.press([mid + (u * math.cos(q) + v * math.sin(q)) * r for q in np.linspace(0, 2 * math.pi, 17)], 0.012, 0.008)
    f.cut(cone((0, 0.018, c - 0.085), (0, 0.018, c + 0.06), 0.068, 0.078), 0.004)
    opening = [(0.066, c + 0.04), (0.052, c - 0.095), (0.022, c - 0.235), (0.003, c - 0.275)]
    f.cut(prism(opening + [(-x, z) for x, z in opening[::-1]], -0.34, 0.0), 0.003)
    ob = f.object("Jacket", 6400)
    sf.shade_from(ob, f, 1.4)
    p.flat(ob, "jacket")
    # The seams of the padding, where the cloth has not been opened.
    for z, line in zip(bands, loops):
        pts = cling(f, line, 0.0014)[0]
        runs, run = [], []
        for q in pts:
            hidden = abs(q[0]) > 0.150 or (q[1] < 0 and z > c - 0.265 and abs(q[0]) < 0.040)
            if hidden:
                runs.append(run)
                run = []
            else:
                run.append(q)
        runs.append(run)
        for run in runs:
            if len(run) > 2:
                sf.wire(p, "Seam", run, 0.0019, "trim", group="Body", part=50, sides=4)
    # The zip: its two edges stand apart to the chest, closed below.
    for sd in (-1, 1):
        edge = [(sd * 0.064, -0.08, c - 0.082), (sd * 0.054, -0.13, c - 0.120), (sd * 0.034, -0.15, c - 0.200), (sd * 0.010, -0.15, c - 0.274)]
        p.flat(band("Edge", shell, edge, 0.013, 0.0050, 0.002, 22), "trim")
    line = cling(shell, [(0.0, -0.16, z) for z in np.linspace(c - 0.275, hem + 0.030, 14)], 0.004)[0]
    sf.wire(p, "Zip", line, 0.0035, "zip", group="Body", part=51, sides=5)
    sf.block(p, "ZipPull", line[0] + vec(0, -0.005, -0.012), (0.009, 0.005, 0.028), "zip", r=0.002, part=52)
    # The hem's band and the slits of the pockets.
    sf.wire(p, "Hem", around(shell, hem + 0.020, 0.001), 0.0105, "trim", group="Body", part=53, sides=6)
    for sd in (-1, 1):
        p.flat(band("Welt", shell, [(sd * 0.085, -0.16, c - 0.385), (sd * 0.118, -0.14, c - 0.435), (sd * 0.142, -0.12, c - 0.495)], 0.020, 0.0060, 0.003, 18), "trim")

    # The collar, up round the back of his neck and open at the front.
    q = Field((-0.16, -0.12, c - 0.14), (0.16, 0.16, c + 0.05), 0.0028)
    for drop, r in ((0.0, 0.0120), (0.024, 0.0145), (0.048, 0.0160), (0.066, 0.0170)):
        arc = [(math.sin(a) * (0.083 + drop * 0.25), 0.024 - math.cos(a) * (0.078 + drop * 0.2), c - 0.022 - drop - 0.014 * math.cos(a)) for a in np.linspace(0.62, 2 * math.pi - 0.62, 29)]
        q.add(tube(arc, [r * 0.6] + [r] * 27 + [r * 0.6], 0.004), 0.016)
    ob = q.object("Collar", 1100)
    sf.shade_from(ob, q)
    p.flat(ob, "jacket")

    # The hoodie under it: its front, the band round the neck and the two cords.
    u = Field((-0.22, -0.20, c - 0.40), (0.22, 0.18, c + 0.02), 0.0045)
    u.add(trunk("m", p.chin, wide=0.010, low=-0.36))
    u.cut(cone((0, 0.014, c - 0.068), (0, 0.014, c + 0.05), 0.058, 0.064), 0.003)
    ob = u.object("Hoodie", 1100)
    sf.shade_from(ob, u)
    p.flat(ob, "hoodie")
    neck = [(math.sin(a) * 0.060, 0.018 - math.cos(a) * 0.064, c - 0.058 - 0.022 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 29)]
    p.flat(sf.ring("Neck", neck[:-1], 0.0105, 0.0026, 600), "rib")
    for sd in (-1, 1):
        line = cling(u, spline([(sd * 0.020, -0.11, c - 0.095), (sd * 0.027, -0.13, c - 0.140), (sd * 0.024, -0.14, c - 0.200 - 0.012 * (sd > 0))], 10), 0.007)[0]
        sf.wire(p, "Cord", line, 0.0030, "cord", group="Body", part=54, sides=5)
        sf.wire(p, "Tip", [line[-1], line[-1] + vec(0, -0.001, -0.020)], 0.0042, "zip", group="Body", part=55, sides=6)

    # The hood lies on his back.
    h = Field((-0.18, 0.02, c - 0.30), (0.18, 0.25, c + 0.01), 0.0042)
    h.add(egg((0, 0.132, c - 0.135), (0.105, 0.042, 0.092), turn("x", -12)))
    h.add(tube([(-0.075, 0.075, c - 0.045), (-0.095, 0.120, c - 0.085), (0.0, 0.150, c - 0.115), (0.095, 0.120, c - 0.085), (0.075, 0.075, c - 0.045)], [0.014, 0.022, 0.026, 0.022, 0.014], 0.008), 0.02)
    h.press([(-0.07, 0.175, c - 0.12), (0.0, 0.180, c - 0.17), (0.07, 0.175, c - 0.12)], 0.012, 0.009)
    ob = h.object("Hood", 700)
    sf.shade_from(ob, h)
    p.flat(ob, "hoodie")
    return hold, shell


def cuffs(p, hold):
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0385, "trim", long=0.052)
        sf.cuff(p, wrist + way * 0.014, way, 0.0300, "rib", long=0.040)


def taemin_out(p):
    """Caught: his shoulders up, one hand half in his pocket, the phone gone dark by his hip."""
    c = 1.532
    young_head(p, c)
    # His chin down a little.
    sf.rigid(p, ("Face", "Hair"), turn("y", -3) @ turn("x", 6), p.pivot)

    # The phone, its glass up and forwards; the hand under it.
    glass = unit((0.12, -0.70, 0.70))
    x = unit(vec(1.0, -0.12, 0.05) - glass * (vec(1.0, -0.12, 0.05) @ glass))
    long = np.cross(x, glass)
    at = vec(-0.248, -0.100, c - 0.572)
    pm = at + glass * 0.018 + x * 0.056 + long * 0.040

    pose = {-1: (vec(-0.178, 0.014, c - 0.092), at, (-0.45, 1.0, 0.0)),
            1: (vec(0.178, 0.014, c - 0.092), vec(0.160, -0.140, c - 0.445), (0.62, 1.0, 0.0))}
    hold, shell = jacket(p, c, pose, shrug=0.014)
    cuffs(p, hold)
    axes = np.stack([glass, x, long], axis=1)
    sf.block(p, "Phone", pm, (0.0095, 0.072, 0.148), "phone", axes, r=0.004, part=56)
    sf.block(p, "Screen", pm + glass * 0.0051, (0.0012, 0.064, 0.137), "screen", axes, r=0.0005, part=57, voxel=0.0006, triangles=120)
    sf.give_hand(p, at, x, glass, "r", hold[-1][0], scale=0.98, curl=(10, 30, 46), curls={"little": (20, 42, 52)}, fan=3,
                 thumb=((0.20, 0.45, 0.87), (0.45, 0.75, 0.48), (0.80, 0.55, 0.20)), triangles=1700, voxel=0.0013)
    # The left hand: fingers down into the pocket, the thumb outside.
    elbow, wrist = hold[1]
    sf.give_hand(p, wrist + unit(wrist - elbow) * 0.012, (-0.42, 0.36, -0.83), (-0.25, 0.90, 0.35), "l", elbow, scale=0.98, curl=(8, 20, 24), fan=2,
                 thumb=((0.62, -0.06, 0.78), (0.90, 0.10, 0.42), (0.96, 0.20, 0.18)), triangles=1700, voxel=0.0013)

    sf.legs(p, 1.022, "trousers", waist=(0.132, 0.088, 0.086), hip=0.076, stride=0.055)
    sf.shoes(p, "shoes", "sole", apart=0.094, stride=0.055)


# ---------------------------------------------------------------- on the seat

# Hands folded into each other: his right hand's wrist from their middle, where its fingers point and its palm faces, how far
# the joints bend, and his thumb; the left is its mirror, DOWN lower, so that each finger finds a gap.
CLASP = dict(wrist=(-0.064, 0.043, 0.022), point=(0.491, -0.803, -0.337), palm=(0.871, 0.463, 0.166), curl=(28, 58, 28), down=0.0105,
             thumb=((0.65, 0.35, 0.67), (0.92, 0.25, 0.20), (0.95, -0.10, -0.15)), fan=6.0, slim=0.90, scale=0.97)


def clasp(p, mid, hold):
    for sd, side in ((-1, "r"), (1, "l")):
        m = vec(-sd, 1, 1)
        w = mid + vec(CLASP["wrist"]) * m + vec(0, 0, -CLASP["down"] if sd > 0 else 0)
        sf.give_hand(p, w, vec(CLASP["point"]) * m, vec(CLASP["palm"]) * m, side, hold[sd][0], scale=CLASP["scale"], slim=CLASP["slim"], curl=CLASP["curl"], fan=CLASP["fan"],
                     thumb=CLASP["thumb"], triangles=1900, voxel=0.0011)


def taemin_seat(p):
    """Elbows on his knees, his hands in each other, his head low: a man about to say it."""
    seat = 0.46
    c = 1.135
    about = (0, 0.020, 0.550)
    r, go, came = leaning(31, about)
    young_head(p, c)

    mid = vec(0.0, -0.425, 0.622)
    wrists = {sd: mid + vec(CLASP["wrist"]) * vec(-sd, 1, 1) + vec(0, 0, -CLASP["down"] if sd > 0 else 0) for sd in (-1, 1)}
    elbows = {-1: vec(-0.205, -0.205, 0.668), 1: vec(0.205, -0.205, 0.664)}
    pose, hold = {}, {}
    for sd in (-1, 1):
        shoulder = vec(sd * 0.172, 0.014, c - 0.100)
        e, w = came(elbows[sd]), came(wrists[sd])
        # The lengths are the arm's own here, so that the elbow stays on the thigh.
        upper, lower = float(np.linalg.norm(e - shoulder)), float(np.linalg.norm(w - e))
        pose[sd] = (shoulder, w, e - (shoulder + w) / 2)
        hold[sd] = (upper, lower)
    n = len(p.pieces["Body"])
    built, _ = jacket(p, c, pose, shrug=0.004, upper=(hold[-1][0] + hold[1][0]) / 2, lower=(hold[-1][1] + hold[1][1]) / 2)
    cuffs(p, built)
    carried(p.pieces["Body"][n:], (r, go, came))
    sf.rigid(p, ("Face", "Hair"), r, about)
    p.pivot, p.chin = go(p.pivot), go(p.chin)
    # The head hangs a little, not as far as the back bends.
    sf.rigid(p, ("Face", "Hair"), turn("y", -3) @ turn("x", -12), p.pivot)

    clasp(p, mid, {sd: (go(e), go(w)) for sd, (e, w) in built.items()})

    j = Field((-0.32, -0.54, 0.07), (0.32, 0.22, seat + 0.24), 0.0055)
    j.add(loft([(seat, 0.165, 0.105, 0.118, 0, 0.022), (seat + 0.075, 0.166, 0.108, 0.115, 0, 0.018), (seat + 0.150, 0.135, 0.090, 0.095, 0, 0.0)], square=2.3, round_ends=0.02))
    for sd in (-1, 1):
        knee = vec(sd * 0.180, -0.350, seat + 0.085)
        j.add(tube([(sd * 0.088, 0.015, seat + 0.075), knee], [0.088, 0.066], 0.02), 0.022)
        j.add(tube([knee + vec(0, -0.006, -0.010), (sd * 0.195, -0.385, 0.100)], [0.064, 0.052], 0.02), 0.016)
        j.press([(sd * 0.06, -0.08, seat + 0.17), (sd * 0.13, -0.12, seat + 0.16), (sd * 0.22, -0.08, seat + 0.11)], 0.012, 0.009)
        j.press([(sd * 0.13, -0.33, seat - 0.005), (sd * 0.19, -0.33, seat - 0.02), (sd * 0.25, -0.33, seat)], 0.012, 0.008)
    j.keep(half((0, 0, 0.092), (0, 0, -1)), 0.003)
    ob = j.object("Trousers", 2400)
    sf.shade_from(ob, j)
    p.flat(ob, "trousers")
    n = len(p.pieces["Body"])
    sf.shoes(p, "shoes", "sole", apart=0.198)
    for ob in p.pieces["Body"][n:]:
        ob.data.transform(Matrix.Translation((0, -0.385, 0)))


SHOTS = {
    "taemin_out": (ink.seen(ink.PLANT, (0, 1)), {
        "game": ((0.0, -1.72, 1.55), (0.0, 0.0, 1.30), 48, (960, 1080)),
        "close": ((0.0, -0.95, 1.64), (0.0, 0.0, 1.55), 30, (960, 1080)),
        "turn": ((0.80, -1.00, 1.45), (-0.03, -0.05, 1.20), 44, (960, 1080)),
        "hands": ((0.35, -0.85, 1.25), (0.0, -0.10, 1.0), 38, (960, 1080)),
        "back": ((-0.5, 1.2, 1.7), (0.0, 0.0, 1.35), 34, (960, 1080)),
        "whole": ((0.0, -3.2, 1.30), (0.0, 0.0, 0.90), 34, (640, 1080)),
    }),
    "taemin_seat": (ink.seen(ink.PLANT, (0, 1)), {
        "game": ((0.0, -1.60, 1.17), (0.0, -0.15, 0.75), 46, (960, 1080)),
        "close": ((0.0, -1.15, 1.12), (0.0, -0.30, 0.90), 32, (960, 1080)),
        "turn": ((1.05, -1.30, 1.15), (0.0, -0.20, 0.70), 44, (960, 1080)),
        "hands": ((0.22, -0.95, 0.86), (0.0, -0.42, 0.62), 18, (960, 1080)),
        "over": ((-0.05, -0.75, 1.30), (0.0, -0.42, 0.62), 18, (960, 1080)),
        "whole": ((-2.5, -0.40, 0.95), (0.0, -0.18, 0.65), 34, (960, 1080)),
    }),
}
STAND = {"taemin_out": ((0, 1), "PLANT", 1.72), "taemin_seat": ((0, 1), "PLANT", 1.3)}
