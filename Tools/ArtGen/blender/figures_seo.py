"""Ms. Seo on her own feet and in her own chair: come in from the snow at ten past eleven, and listening in her room.

    Blender -b --factory-startup -P story_figures.py -- seo_stand|seo_chair [--preview DIR] [--export]

story_figures.py builds them (see APART there); their pictures are drawn by ../story_faces.py. The head, the bob, the
colours of skin and hair and the face are the ones of seo_seat (figures_seo_ryu.py): the same woman.
"""
import math
import os
import sys

import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import people as pp  # noqa: E402
from people import *  # noqa: E402,F401,F403
from sdf import *  # noqa: E402,F401,F403
import story_figures as sf  # noqa: E402
import ink_preview as ink  # noqa: E402


def seo_head(p, c):
    """Her head as at the wheel: the same shape, the same short bob."""
    sf.head(p, (0, -0.012, c), jaw=0.93, chin=0.92, neck=0.0430, size=1.01)
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.084), (0.0630, 0.095, 0.098)), nape=0.05)
    sf.bob(p, skull, seed=14, part=26, lift=0.013, wave=0.004)


def blouse(p, c, low):
    """The cream blouse with its collar and buttons."""
    b = Field((-0.24, -0.22, c + low - 0.03), (0.24, 0.22, c + 0.02), 0.0045)
    b.add(trunk("f", p.chin, low=low))
    ob = b.object("Blouse", 900)
    shade_from(ob, b)
    p.flat(ob, "blouse")
    for z in (c - 0.120, c - 0.185, c - 0.250):
        sf.button(p, b, 0.0, z, "pearl", 0.0042, 0.0020)
    return b


def watch(p, wrist, way):
    """The watch on her left wrist, its face up and out."""
    sf.cuff(p, wrist + way * 0.022, way, 0.0250, "watch", long=0.016)
    face = unit(np.cross(way, (1, 0, 0)))
    face = face if face[2] - face[1] > 0 else -face
    at = wrist + way * 0.014 + face * 0.0235
    for name, off, r, colour in (("Watch", 0.0, 0.0125, "metal"), ("Dial", 0.0036, 0.0096, "dial")):
        q = Field(at - 0.03, at + 0.03, 0.0011)
        q.add(cone(at + face * (off - 0.003), at + face * (off + 0.002), r, r))
        ob = q.object(name, 100)
        shade(ob, None, 40)
        p.flat(ob, colour, part=33 if off == 0 else 34)


def shoe(p, x, y, yaw):
    """A low brown shoe, flat on the floor; yaw: how far its toe turns towards her left."""
    m = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    for name, rows, colour, triangles in (
            ("Shoe", [(0.014, 0.036, 0.112, 0.052, 0, 0.0), (0.040, 0.039, 0.106, 0.052, 0, 0.0), (0.062, 0.035, 0.068, 0.050, 0, 0.008), (0.088, 0.031, 0.034, 0.038, 0, 0.018)], "shoes", 480),
            ("Sole", [(0.000, 0.038, 0.115, 0.055), (0.016, 0.038, 0.115, 0.055)], "sole", 160)):
        q = Field((-0.06, -0.15, -0.01), (0.06, 0.09, 0.11), 0.0030)
        q.add(loft(rows, square=2.3, round_ends=0.009 if name == "Shoe" else 0.003))
        if name == "Shoe":
            q.cut(egg((0, -0.010, 0.096), (0.022, 0.044, 0.026)), 0.003)
        ob = q.object(name, triangles)
        shade_from(ob, q)
        ob.data.transform(m)
        p.flat(ob, colour)


def ribbon(p, name, points, width, thick, colour, n=40, part=None):
    """A strap through the air: through `points`, its flat side to the front or, at the side of the body, to the side."""
    mid = spline([p_ for p_, _ in points], n)
    out = spline([unit(o) for _, o in points], n)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    across = np.cross(np.gradient(mid, axis=0), out)
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    ob = strip(name, mid - across * width / 2, mid + across * width / 2, thick, out)
    return p.flat(shade(ob, None, 40), colour, part=part)


# ---------------------------------------------------------------- come in from the snow

def seo_stand(p):
    """The coat open over the blouse, the red scarf hanging loose, the bag on her right shoulder, the car keys in her
    left hand. Her weight on the left leg, the right one easy."""
    c = 1.408
    seo_head(p, c)
    b = blouse(p, c, -0.500)
    sf.collar(p, b, (0, 0.008, c - 0.040), (0.050, 0.048), "blouse", spread=0.034, drop=0.044, stand=0.015, meet=0.008, lift=0.0045)

    gap = [(0.062, c + 0.04), (0.052, c - 0.080), (0.048, c - 0.250), (0.052, c - 0.420), (0.072, 0.800), (0.105, 0.470)]
    open_front = prism(gap + [(-x, z) for x, z in gap[::-1]], -0.40, 0.0)
    f = Field((-0.38, -0.34, 0.47), (0.38, 0.26, c + 0.02), 0.0048)
    shell = Field((-0.34, -0.30, 0.47), (0.34, 0.26, c + 0.02), 0.0048)
    # The skirt of the coat, to the knees: a tube, its lining seen between the fronts.
    rows = [(0.505, 0.190, 0.132, 0.136), (0.700, 0.180, 0.124, 0.132), (0.860, 0.172, 0.116, 0.130), (0.945, 0.160, 0.110, 0.120), (1.060, 0.128, 0.092, 0.092)]
    for g in (f, shell):
        g.add(trunk("f", p.chin, wide=0.016, low=-0.440))
        g.add(loft([(z, w, a, b, 0.0, 0.012) for z, w, a, b in rows], square=2.25, round_ends=0.006), 0.015)
    f.cut(loft([(z, w - 0.016, a - 0.016, b - 0.016, 0.0, 0.012) for z, w, a, b in [(0.40,) + rows[0][1:]] + rows[:4]], square=2.25), 0.002)
    f.cut(cone((0, 0.008, c - 0.075), (0, 0.008, c + 0.05), 0.056, 0.060), 0.004)
    f.cut(open_front, 0.003)
    shoulders = {sd: vec(sd * 0.146, 0.012, c - 0.104) for sd in (-1, 1)}
    # Her right hand holds the strap before her shoulder, her left arm hangs.
    grip = vec(-0.148, float(shell.front(-0.148, c - 0.225)) - 0.032, c - 0.225)
    lie = unit((0.93, -0.04, 0.36))
    wrists = {-1: grip - lie * 0.062 + vec(0, -0.024, 0), 1: vec(0.232, -0.022, c - 0.562)}
    poles = {-1: (-0.6, 0.3, -1.0), 1: (0.55, 1.0, 0.0)}
    hold = {}
    for sd in (-1, 1):
        elbow = bend(shoulders[sd], wrists[sd], 0.268, 0.232, poles[sd])
        hold[sd] = (elbow, wrists[sd])
        n = (sd * 0.060, 0.018, c - 0.066)
        sf.arm(f, n, shoulders[sd], elbow, wrists[sd], (0.030, 0.0495, 0.0465, 0.0425, 0.0385, 0.0325), ends=0.030, crook=0.008 if sd < 0 else None)
        shell.add(tube([n, shoulders[sd]], [0.030, 0.0495], 0.01), 0.03)
    for sd in (-1, 1):
        # Folds of the skirt, falling from the hips.
        f.press([(sd * 0.135, -0.09, 0.86), (sd * 0.150, -0.10, 0.68), (sd * 0.158, -0.10, 0.52)], 0.016, 0.009)
    f.press([(-0.17, -0.03, 0.80), (-0.20, -0.02, 0.62)], 0.014, 0.007)
    ob = f.object("Coat", 5700)
    shade_from(ob, f, 1.6)
    p.flat(ob, "coat")

    # Its collar and lapels, the edges of the fronts, two pockets and the buttons left undone.
    for sd in (-1, 1):
        p.flat(band("CoatCollar", shell, [(0.0, 0.10, c - 0.055), (sd * 0.062, 0.05, c - 0.058), (sd * 0.082, -0.03, c - 0.068), (sd * 0.080, -0.10, c - 0.110), (sd * 0.092, -0.13, c - 0.128)],
                    0.032, 0.0060, 0.0035, 18), "trim", part=57)
    for sd in (-1, 1):
        edge = [(sd * (x + 0.012), -0.17, z) for x, z in gap[2:-1]] + [(sd * 0.112, -0.15, 0.520)]
        p.flat(band("Placket", shell, [(sd * 0.068, -0.08, c - 0.085)] + edge, 0.024, 0.0050, -0.001, 24), "trim")
        p.flat(band("Lapel", shell, [(sd * 0.064, -0.05, c - 0.062), (sd * 0.088, -0.11, c - 0.120), (sd * 0.068, -0.14, c - 0.180), (sd * 0.056, -0.14, c - 0.270)],
                    lambda t: 0.008 + 0.036 * math.sin(math.pi * min(t * 1.05, 1.0)), 0.0050, 0.0030, 22), "trim")
        p.flat(band("Pocket", shell, [(sd * 0.098, -0.13, 0.905), (sd * 0.132, -0.10, 0.878), (sd * 0.156, -0.08, 0.852)], 0.022, 0.0055, 0.0005, 14), "trim")
        p.flat(band("Hem", shell, [(sd * 0.115, -0.15, 0.530), (sd * 0.160, -0.09, 0.530), (sd * 0.190, 0.01, 0.530)], 0.005, 0.0025, 0.0006, 9), "trim")
    for z in (c - 0.330, c - 0.430):
        sf.button(p, shell, 0.075, z, "button", 0.0095, 0.0050)

    # The scarf: behind her neck, and its two ends down the fronts, one longer.
    p.flat(sf.ring("Wrap", [(math.sin(a) * 0.058, 0.014 - math.cos(a) * 0.058, c - 0.026 - 0.030 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0135, 0.0026, 520), "scarf")
    for sd, low, wide in ((-1, c - 0.350, 0.046), (1, c - 0.430, 0.050)):
        path = [(sd * 0.040, -0.06, c - 0.060), (sd * 0.062, -0.13, c - 0.115), (sd * 0.068, -0.16, c - 0.210), (sd * 0.072, -0.16, low)]
        p.flat(band("ScarfEnd", shell, path, lambda t, w=wide: w * (0.66 + 0.34 * t), 0.010, 0.0085, 30), "scarf")
        for k in (-0.34, 0.0, 0.34):
            p.flat(band("Rib", shell, [(x + k * wide * (0.66 + 0.34 * i / 3), y, z) for i, (x, y, z) in enumerate(path)], 0.0032, 0.0018, 0.0200, 18), "knit")
        for k in (-1.5, -0.5, 0.5, 1.5):
            x = sd * 0.072 + k * wide * 0.23
            p.flat(band("Fringe", shell, [(x, -0.16, low + 0.004), (x + k * 0.002, -0.16, low - 0.028)], 0.006, 0.0040, 0.0105, 6), "scarf")

    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        sf.cuff(p, wrist, way, 0.0320, "trim", long=0.048)
        sf.cuff(p, wrist + way * 0.011, way, 0.0262, "blouse", long=0.036)
    watch(p, hold[1][1], unit(hold[1][1] - hold[1][0]))

    # The strap of brown leather: up from the bag, through her fist, over the shoulder and down her back.
    def on(x, z, off):
        return (x, float(shell.front(x, z)) - off, z)

    def behind(x, z, off=0.008):
        return (x, float(shell.front(x, z, back=True)) + off, z)
    bag = vec(-0.250, 0.022, 0.868)
    front, side, back, up = (0, -1, 0), (-1, -0.2, 0), (0, 1, 0), (0, -0.2, 1)
    ribbon(p, "Strap", [((-0.240, -0.050, 0.968), side), ((-0.205, -0.098, 1.070), front), (tuple(grip), front),
                        (on(-0.145, c - 0.150, 0.014), front), (on(-0.140, c - 0.105, 0.009), front), ((-0.134, -0.036, c - 0.052), (0, -0.6, 1)), ((-0.134, 0.020, c - 0.042), up),
                        ((-0.140, 0.068, c - 0.064), (0, 0.6, 1)), (behind(-0.112, c - 0.150, 0.010), back), (behind(-0.118, c - 0.300, 0.010), back), ((-0.205, 0.128, 1.040), back),
                        ((-0.252, 0.104, 0.955), side)], 0.030, 0.0060, "bag", 42, part=60)

    q = Field(bag - 0.17, bag + 0.17, 0.0036)
    q.add(loft([(-0.108, 0.034, 0.104, 0.104), (-0.070, 0.042, 0.122, 0.122), (0.040, 0.038, 0.112, 0.112), (0.098, 0.028, 0.098, 0.098)], square=3.4, round_ends=0.016).moved(tuple(bag)))
    ob = q.object("Bag", 900)
    shade_from(ob, q)
    p.flat(ob, "bag", part=61)
    # Its flap on the outside, with a brass clasp.
    q = Field(bag - 0.17, bag + 0.17, 0.0032)
    q.add(loft([(0.000, 0.047, 0.106, 0.106, -0.004, 0), (0.060, 0.045, 0.116, 0.116, -0.004, 0), (0.104, 0.033, 0.100, 0.100, 0.0, 0)], square=3.4, round_ends=0.012).moved(tuple(bag)))
    q.keep(half(bag + vec(-0.012, 0, 0), (1, 0, 0)), 0.002)
    ob = q.object("Flap", 420)
    shade_from(ob, q)
    p.flat(ob, "bagtrim", part=62)
    sf.block(p, "Clasp", bag + vec(-0.054, 0.0, 0.006), (0.008, 0.026, 0.018), "clasp", r=0.003, part=63)
    for y, z in ((-0.085, 0.090), (0.085, 0.090)):
        sf.wire(p, "Eye", [bag + vec(-0.006 + math.sin(a) * 0.0, y + math.sin(a) * 0.014, z + math.cos(a) * 0.014) for a in np.linspace(0, 2 * math.pi, 9)], 0.0032, "clasp", group="Body", part=64, sides=5)

    # Her right hand round the strap.
    elbow, wrist = hold[-1]
    sf.give_hand(p, wrist + unit(wrist - elbow) * 0.012, lie, (0.0, 1.0, 0.0), "r", elbow, scale=0.88, slim=0.88, curl=(46, 82, 58), fan=1,
                 thumb=((0.42, 0.30, 0.86), (0.86, 0.46, 0.22), (0.80, 0.55, -0.24)), triangles=960, voxel=0.0013)
    # The left at her side, the ring of keys on a finger.
    elbow, wrist = hold[1]
    at = wrist + unit(wrist - elbow) * 0.014
    sf.give_hand(p, at, (0.04, -0.12, -1.0), (-1.0, 0.0, 0.0), "l", elbow, scale=0.88, slim=0.88, curl=(30, 54, 40), fan=2,
                 thumb=((0.70, 0.38, 0.60), (0.90, 0.40, 0.16), (0.92, 0.38, -0.08)), triangles=960, voxel=0.0013)
    ring_at = at + vec(-0.022, -0.012, -0.090)
    sf.wire(p, "KeyRing", [ring_at + vec(0, math.sin(a) * 0.015, math.cos(a) * 0.015) for a in np.linspace(0, 2 * math.pi, 15)], 0.0024, "key", group="Body", part=46, sides=5)
    # The car's fob hangs from it, and a flat key beside it.
    sf.block(p, "Fob", ring_at + vec(-0.002, -0.014, -0.050), (0.014, 0.032, 0.052), "fob", turn("x", -14), r=0.006, part=47)
    sf.block(p, "FobPlate", ring_at + vec(-0.0098, -0.014, -0.050), (0.0030, 0.016, 0.020), "metal", turn("x", -14), r=0.001, part=48, voxel=0.0008, triangles=60)
    sf.block(p, "Link", ring_at + vec(-0.002, -0.008, -0.022), (0.004, 0.008, 0.018), "key", turn("x", -20), r=0.001, part=49, voxel=0.0009, triangles=60)
    sf.block(p, "Key", ring_at + vec(0.002, 0.013, -0.046), (0.0036, 0.009, 0.060), "key", turn("x", 14), r=0.001, part=50, voxel=0.0008, triangles=80)
    sf.block(p, "KeyHead", ring_at + vec(0.002, 0.008, -0.022), (0.0050, 0.022, 0.018), "key", turn("x", 14), r=0.004, part=51, voxel=0.0009, triangles=80)

    # Slacks: the left leg straight under her, the right one eased, its foot a little out and ahead.
    j = Field((-0.28, -0.24, 0.05), (0.28, 0.20, 1.04), 0.0055)
    j.add(loft([(0.790, 0.118, 0.080, 0.100, 0.004, 0.012), (0.875, 0.155, 0.098, 0.110, 0.004, 0.012), (0.945, 0.140, 0.092, 0.098, 0, 0.012), (1.020, 0.116, 0.078, 0.080, 0, 0.012)],
               square=2.3, round_ends=0.02))
    legs_ = {1: [(0.080, 0.016, 0.850), (0.070, 0.006, 0.470), (0.060, 0.020, 0.075)], -1: [(-0.074, 0.012, 0.850), (-0.102, -0.040, 0.480), (-0.128, -0.052, 0.080)]}
    for sd, (hip, knee, ankle) in legs_.items():
        j.add(tube([hip, knee], [0.078, 0.052], 0.02), 0.020)
        j.add(tube([knee, ankle], [0.052, 0.040], 0.02), 0.012)
        j.press([vec(knee) + vec(sd * 0.05, -0.02, 0.03), vec(knee) + vec(0, -0.060, 0.010), vec(knee) + vec(-sd * 0.05, -0.02, 0.035)], 0.012, 0.006)
        j.press([vec(ankle) + vec(sd * 0.04, -0.02, 0.06), vec(ankle) + vec(0, -0.044, 0.045), vec(ankle) + vec(-sd * 0.04, -0.02, 0.062)], 0.010, 0.006)
    j.keep(half((0, 0, 0.068), (0, 0, -1)), 0.002)
    ob = j.object("Slacks", 2000)
    shade_from(ob, j)
    p.flat(ob, "slacks")
    shoe(p, 0.061, 0.012, 8)
    shoe(p, -0.132, -0.062, -20)
    # Her head a little inclined.
    sf.rigid(p, ("Face", "Hair"), turn("y", 7) @ turn("x", 3), p.pivot)


# ---------------------------------------------------------------- in her own armchair

SEAT = 0.46
LEAN_BY = 6.0       # how far she sits forward from the hips, degrees
HIPS = vec(0.0, 0.030, SEAT + 0.080)


def leant(at):
    return HIPS + turn("x", LEAN_BY) @ (vec(at) - HIPS)


def unleant(at):
    return HIPS + turn("x", -LEAN_BY) @ (vec(at) - HIPS)


# The open notebook on her knees: its middle and axes (x across, y towards her, z out of the page).
BOOK = vec(0.050, -0.262, SEAT + 0.166)
PAGES = turn("z", 6) @ turn("x", -14)


def on_page(x, y, z=0.0):
    return BOOK + PAGES @ vec(x, y, 0.0085 + z)


def joints(wrist, fingers, palm, side, scale, curl, thumb):
    """Where the tips of the forefinger and the thumb come to lie, as pp.hand lays them (without the fingers' fan)."""
    x = unit(fingers)
    y = unit(vec(palm) - x * (vec(palm) @ x))
    z = np.cross(x, y) * (1 if side == "r" else -1)

    def place(q):
        return vec(wrist) + (x * q[0] + y * q[1] + z * q[2]) * scale
    (kx, kz), bones, _ = pp.FINGERS["index"]
    at, angle = np.array([kx, 0.0, kz]), 0.0
    for bend_by, bone in zip(curl, bones):
        angle += math.radians(bend_by)
        at = at + np.array([math.cos(angle), math.sin(angle), 0.0]) * bone
    tip = at
    at = np.array([0.018, 0.004, 0.024])
    for way, bone in zip(thumb, (0.044, 0.033, 0.026)):
        at = at + unit(way) * bone
    return place(tip), place(at)


def seo_chair(p):
    """The coat off, the green cardigan open; upright and a little forwards, the notebook on her knee, listening."""
    c = 1.052
    seo_head(p, c)
    blouse(p, c, -0.480)
    sf.collar(p, blouse_shell(p, c), (0, 0.008, c - 0.040), (0.050, 0.048), "blouse", spread=0.036, drop=0.046, stand=0.015, meet=0.008, lift=0.0045)

    gap = [(0.062, c + 0.04), (0.048, c - 0.100), (0.046, c - 0.300), (0.060, c - 0.52)]
    f = Field((-0.34, -0.40, c - 0.53), (0.34, 0.24, c + 0.02), 0.0045)
    shell = Field((-0.30, -0.28, c - 0.53), (0.30, 0.24, c + 0.02), 0.0045)
    for g in (f, shell):
        g.add(trunk("f", p.chin, wide=0.012, low=-0.470))
    f.cut(cone((0, 0.008, c - 0.075), (0, 0.008, c + 0.05), 0.056, 0.060), 0.004)
    f.cut(prism(gap + [(-x, z) for x, z in gap[::-1]], -0.40, 0.0), 0.003)
    # The left hand at the notebook's edge, the right with the pen on the page (both before she leans).
    fingers, palm = unit(PAGES @ vec(0.62, -0.74, -0.26)), unit(PAGES @ vec(0.50, 0.14, -0.85))
    thumb, curl = ((0.66, 0.46, 0.58), (0.88, 0.46, 0.06), (0.86, 0.50, -0.14)), (26, 44, 32)
    point, along = on_page(-0.034, -0.006), unit(PAGES @ vec(-0.30, 0.42, 0.86))
    index, thumb_tip = joints((0, 0, 0), fingers, palm, "r", 0.88, curl, thumb)
    grip = point + along * 0.040
    wrists = {1: on_page(0.156, 0.086, 0.022), -1: grip - (index + thumb_tip) / 2 - fingers * 0.010}
    poles = {1: (0.12, 1.0, -0.4), -1: (-0.2, 1.0, -0.5)}
    hold = {}
    for sd in (-1, 1):
        shoulder = vec(sd * 0.144, 0.012, c - 0.104)
        wrist = unleant(wrists[sd])
        elbow = bend(shoulder, wrist, 0.262, 0.232, poles[sd])
        hold[sd] = (leant(elbow), wrists[sd])
        n = (sd * 0.060, 0.018, c - 0.066)
        sf.arm(f, n, shoulder, elbow, wrist, (0.030, 0.0480, 0.0445, 0.0405, 0.0365, 0.0315), ends=0.030, crook=0.008)
        shell.add(tube([n, shoulder], [0.030, 0.048], 0.01), 0.03)
    ob = f.object("Cardigan", 5200)
    shade_from(ob, f, 1.6)
    p.flat(ob, "cardigan")
    # Its ribbed edges, hem and pockets, and small buttons down one side.
    for sd in (-1, 1):
        run = [(sd * (x + 0.009), -0.16, z) for x, z in gap[1:-1]] + [(sd * 0.065, -0.14, c - 0.458)]
        p.flat(band("Edge", shell, [(sd * 0.062, -0.03, c - 0.050)] + run, 0.022, 0.0050, -0.0005, 32), "rib")
        p.flat(band("Waist", shell, [(sd * 0.066, -0.15, c - 0.440), (sd * 0.125, -0.07, c - 0.440), (sd * 0.150, 0.03, c - 0.440)], 0.034, 0.0045, 0.0002, 18), "rib")
        p.flat(band("Pocket", shell, [(sd * 0.068, -0.14, c - 0.355), (sd * 0.100, -0.12, c - 0.357), (sd * 0.126, -0.09, c - 0.355)], 0.012, 0.0045, 0.0005, 12), "rib")
    for z in (c - 0.230, c - 0.310, c - 0.390):
        sf.button(p, shell, 0.057, z, "button", 0.0068, 0.0055)
    for sd, (elbow, wrist) in hold.items():
        shoulder = vec(sd * 0.144, 0.012, c - 0.104)
        way = unit(unleant(wrist) - unleant(elbow))
        sf.cuff(p, unleant(wrist), way, 0.0315, "rib", long=0.056)
        sf.cuff(p, unleant(wrist) + way * 0.011, way, 0.0258, "blouse", long=0.036)
    way = unit(unleant(hold[1][1]) - unleant(hold[1][0]))
    watch(p, unleant(hold[1][1]), way)

    # All of the upper body forward from the hips, then her head a little to one side: she listens.
    sf.rigid(p, ("Body", "Face", "Hair"), turn("x", LEAN_BY), HIPS)
    for name in ("chin", "pivot"):
        setattr(p, name, leant(getattr(p, name)))
    sf.rigid(p, ("Face", "Hair"), turn("y", -6) @ turn("x", -1), p.pivot)

    # Slacks: thighs along the seat, the knees together and turned a little to her left, the shins under them.
    j = Field((-0.28, -0.52, 0.05), (0.32, 0.20, SEAT + 0.26), 0.0055)
    j.add(loft([(SEAT - 0.002, 0.148, 0.098, 0.105, 0, 0.022), (SEAT + 0.070, 0.148, 0.096, 0.100, 0, 0.022), (SEAT + 0.140, 0.116, 0.078, 0.084, 0, 0.022)], square=2.3, round_ends=0.02))
    knees = {1: vec(0.108, -0.352, SEAT + 0.066), -1: vec(0.004, -0.368, SEAT + 0.066)}
    ankles = {1: vec(0.142, -0.372, 0.080), -1: vec(0.046, -0.392, 0.080)}
    for sd in (-1, 1):
        j.add(tube([(sd * 0.078, 0.020, SEAT + 0.070), knees[sd]], [0.076, 0.053], 0.02), 0.014)
        j.add(tube([knees[sd] + vec(0, -0.004, -0.012), ankles[sd]], [0.051, 0.039], 0.02), 0.008)
    # A furrow keeps the two legs apart.
    j.press([(0.01, -0.10, SEAT + 0.145), (0.040, -0.24, SEAT + 0.135), (0.056, -0.36, SEAT + 0.120)], 0.010, 0.022)
    j.press([(0.070, -0.43, SEAT + 0.04), (0.084, -0.43, 0.30), (0.094, -0.43, 0.09)], 0.014, 0.020)
    j.cut(brick((0, 0.10, SEAT - 0.15), (0.80, 0.70, 0.30)), 0.004)
    j.keep(half((0, 0, 0.070), (0, 0, -1)), 0.002)
    ob = j.object("Slacks", 2300)
    shade_from(ob, j)
    p.flat(ob, "slacks")
    shoe(p, 0.144, -0.380, 9)
    shoe(p, 0.046, -0.400, 7)

    # The notebook, open: two leaves, their cover under them, lines of her small writing.
    sf.block(p, "Cover", on_page(0, 0, -0.0065), (0.236, 0.166, 0.004), "book", PAGES, r=0.0015, part=58)
    for sd in (-1, 1):
        sf.block(p, "Leaf", on_page(sd * 0.0568, 0, -0.0022), (0.110, 0.156, 0.0045), "paper", PAGES, r=0.0012, part=59 + (sd > 0))
        for i in range(6 if sd > 0 else 3):
            long = 0.080 - 0.018 * ((i * 5 + sd) % 3)
            sf.block(p, "Line", on_page(sd * 0.0568 - 0.040 + long / 2, -0.056 + i * 0.019, 0.0004), (long, 0.0030, 0.0010), "scrawl", PAGES, r=0.0002, part=61, voxel=0.0005, triangles=12)

    # Her left hand lies at the edge of the page, thumb on the paper.
    elbow, wrist = hold[1]
    sf.give_hand(p, wrist + unit(wrist - elbow) * 0.010, PAGES @ vec(-0.62, -0.78, -0.10), PAGES @ vec(0.0, 0.0, -1.0), "l", elbow, scale=0.88, slim=0.88, curl=(6, 14, 12), fan=2,
                 thumb=((0.62, 0.20, 0.76), (0.90, 0.20, 0.38), (0.98, 0.18, 0.10)), triangles=1100, voxel=0.0013)
    # The right holds the pen between thumb and forefinger, its point on the paper.
    elbow, wrist = hold[-1]
    at = wrist + unit(wrist - elbow) * 0.010
    sf.give_hand(p, at, fingers, palm, "r", elbow, scale=0.88, slim=0.88, curl=curl, fan=1, thumb=thumb, triangles=1100, voxel=0.0013)
    top = point + along * 0.150
    sf.wire(p, "Nib", [point, point + along * 0.014], 0.0020, "metal", group="Body", part=46, sides=6)
    sf.wire(p, "Pen", [point + along * 0.013, top], 0.0048, "pen", group="Body", part=47, sides=8)
    sf.wire(p, "PenCap", [top - along * 0.002, top + along * 0.014], 0.0054, "metal", group="Body", part=48, sides=8)


def blouse_shell(p, c):
    """The blouse's own surface, for its collar to lie on."""
    b = Field((-0.20, -0.18, c - 0.20), (0.20, 0.18, c + 0.02), 0.0045)
    b.add(trunk("f", p.chin, low=-0.180))
    return b


LEAN = {"seo_stand": 0.48, "seo_chair": 0.62}
STAND = {}
SHOTS = {
    "seo_stand": (ink.seen(ink.HOME, (0.5, 1)), {
        "game": ((0.0, -1.75, 1.50), (0.0, 0.0, 1.20), 40, (960, 1080)),
        "close": ((0.0, -1.05, 1.46), (0.0, -0.05, 1.33), 32, (960, 1080)),
        "turn": ((0.95, -1.25, 1.40), (0.0, -0.02, 1.08), 40, (960, 1080)),
        "whole": ((0.0, -3.3, 1.20), (0.0, 0.0, 0.84), 32, (640, 1080)),
        "left": ((-2.6, -1.9, 1.10), (0.0, 0.0, 0.84), 32, (640, 1080)),
        "hands": ((0.25, -1.25, 1.10), (0.0, -0.05, 0.98), 36, (960, 1080)),
    }),
    "seo_chair": (ink.seen(ink.HOME, (0.5, 1)), {
        "game": ((0.0, -1.70, 1.20), (0.0, -0.05, 0.80), 40, (960, 1080)),
        "close": ((0.05, -1.05, 1.16), (0.0, -0.08, 0.98), 32, (960, 1080)),
        "turn": ((0.95, -1.15, 1.22), (0.0, -0.15, 0.76), 40, (960, 1080)),
        "whole": ((2.5, -0.55, 0.9), (0.0, -0.15, 0.66), 32, (960, 1080)),
        "left": ((-1.9, -1.6, 1.15), (0.0, -0.15, 0.68), 32, (960, 1080)),
        "hands": ((-0.10, -0.80, 1.05), (0.03, -0.24, 0.66), 34, (960, 1080)),
    }),
}
