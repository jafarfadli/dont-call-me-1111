"""Mandu, the orange tabby asleep on the bed: curled up, chin on the front paws, the tail round in front.

Built from soft shapes (sdf.py), facing -Y. The coat is worked out in space, not drawn flat: each part says what colour
it has at any point (stripes are lines laid on its surface), the mesh is unfolded, and every pixel of T_Cat.png gets the
colour of the place it covers. This script writes that picture together with the model.

RoomCat.cs moves the parts by their names: Cat_Body breathes, Cat_Ear* and Cat_EarIn* twitch about the line from
Cat_Skull to Cat_Muzzle.
"""
import math
import os

import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Matrix

from dcm import M, cable, group
from people import corners, shade_from, spline
from sdf import F, Field, Shape, cone, eased, egg, half, tube, turn, unit, vec

PICTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Assets", "_Game", "Art", "Textures", "T_Cat.png")
SIZE = 1024
FUR, STRIPE, WHITE, INK = ((np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) for c in ("DC914A", "AF5F2A", "F1E5CD", "3A2A2A")))


# ---------------------------------------------------------------- where things lie

def land(field, points, way):
    """Points moved along `way` until they lie on the field's surface."""
    p = np.array(points, dtype=np.float64)
    way = unit(way)
    out, done = p.copy(), np.zeros(len(p), dtype=bool)
    before = field.at(p)
    for i in range(1, int(0.4 / field.voxel)):
        q = p + way * i * field.voxel
        d = field.at(q)
        hit = ~done & (d <= 0) & (before > 0)
        t = before[hit] / (before[hit] - d[hit])
        out[hit] = q[hit] - way * field.voxel * (1 - t)[:, None]
        done |= hit
        before = d
    return out


def line(points, n=16):
    """A smooth line through points given by two numbers each."""
    return spline([(*p, 0) for p in points], n)[:, :2]


def in_stripes(points, stripes):
    """How deep points lie in the nearest of some stripes, in metres (negative outside). A stripe: (line, half width,
    how much of its length it takes to grow at the start and to thin out at the end)."""
    best = np.full(len(points), -1.0)
    for path, half_width, grow, thin in stripes:
        a, b = path[:-1], path[1:]
        ab = b - a
        l2 = np.maximum(np.sum(ab * ab, axis=1), 1e-12)
        near = np.linalg.norm(points - path.mean(0), axis=1) < np.linalg.norm(path - path.mean(0), axis=1).max() + half_width
        if not near.any():
            continue
        ap = points[near][:, None, :] - a[None]
        t = np.clip(np.sum(ap * ab[None], axis=2) / l2, 0, 1)
        d = np.linalg.norm(ap - t[:, :, None] * ab[None], axis=2)
        k = np.argmin(d, axis=1)
        rows = np.arange(len(k))
        along = (k + t[rows, k]) / len(ab)
        full = np.clip(np.minimum(along / max(grow, 1e-3), (1 - along) / max(thin, 1e-3)), 0, 1)
        best[near] = np.maximum(best[near], half_width * full ** 0.6 - d[rows, k])
    return best


def ragged(points, by):
    """The unevenness of a brush, as metres to add to a distance."""
    x, y, z = points.T
    slow = np.sin(x * 310 + 2.6 * np.sin(z * 140 + 0.7)) * np.sin(y * 270 + 2.1 * np.sin(x * 190))
    return by * (0.6 * slow + 0.4 * np.sin(x * 830 + 5 * np.sin(y * 260)) * np.sin(z * 760 + 4 * np.sin(x * 330)))


def coat(stripes=(), white=None, lines=(), rough=0.0014):
    """The colour of a part at any point: stripes and white (how deep points lie in it) on orange, thin ink lines on top."""
    def colour(p):
        out = np.tile(FUR, (len(p), 1))
        uneven = ragged(p, rough)
        if len(stripes):
            out[in_stripes(p, stripes) + uneven > 0] = STRIPE
        if white:
            out[white(p) + uneven > 0] = WHITE
        if len(lines):
            out[in_stripes(p, lines) > 0] = INK
        return out
    return colour


def place(ob, parent, colour=None, at=(0, 0, 0), material="M_Cat"):
    """Hangs a mesh built in its parent's space there, with its own origin at `at`."""
    ob.data.transform(Matrix.Translation([-a for a in at]))
    ob.parent = parent
    ob.location = at
    ob.data.materials.clear()
    ob.data.materials.append(M(material))
    ob["smooth_angle"] = 180
    return (ob, colour, np.array(at))


def flat(shape, axis, by):
    """A shape pressed thinner along an axis, about its middle."""
    mid, fn = float((shape.lo[axis] + shape.hi[axis]) / 2), shape.fn

    def there(*p):
        p = list(p)
        p[axis] = (p[axis] - F(mid)) / F(by) + F(mid)
        return fn(*p) * F(by)
    lo, hi = shape.lo.copy(), shape.hi.copy()
    lo[axis], hi[axis] = mid - (mid - lo[axis]) * by, mid + (hi[axis] - mid) * by
    return Shape(there, lo, hi)


# ---------------------------------------------------------------- the parts

def body(g):
    f = Field((-0.22, -0.20, -0.01), (0.27, 0.22, 0.20), 0.004)
    # The back: from the shoulders behind the head round to the rump, thickest at the hips.
    n = 18
    way = spline([(-0.086, -0.050, 0.062), (-0.084, 0.040, 0.070), (-0.020, 0.100, 0.078), (0.070, 0.106, 0.082), (0.142, 0.052, 0.080), (0.156, -0.016, 0.070)], n)
    f.add(tube(way, list(eased([0, 0.2, 0.55, 0.8, 1], [0.060, 0.068, 0.078, 0.082, 0.068], np.linspace(0, 1, n))), 0.01))
    f.add(egg((0.035, 0.020, 0.052), (0.135, 0.105, 0.066)), 0.06)
    f.add(egg((0.020, -0.052, 0.036), (0.090, 0.062, 0.046)), 0.05)
    # The thigh lies over the belly, the hind foot sticks out under it.
    f.add(egg((0.134, -0.040, 0.066), (0.076, 0.070, 0.064), turn("y", 12)), 0.014)
    f.add(cone((0.140, -0.088, 0.024), (0.052, -0.124, 0.021), 0.026, 0.022), 0.010)
    f.keep(half((0, 0, 0.004), (0, 0, -1)), 0.012)
    # Where thigh and belly meet.
    f.press([(0.070, -0.070, 0.036), (0.058, -0.050, 0.080), (0.080, -0.014, 0.122)], 0.009, 0.009)
    ob = f.object("Cat_Body", 5200)
    shade_from(ob, f, 2.5)

    def over(*xy):
        return land(f, [(x, y, 0.20) for x, y in line(xy)], (0, 0, -1))

    def ahead(*xz):
        return land(f, [(x, -0.20, z) for x, z in line(xz)], (0, 1, 0))
    stripes = [  # across the back, pointed at both ends
        (over((-0.040, 0.010), (-0.084, 0.022), (-0.142, 0.030)), 0.0085, 0.5, 0.7),
        (over((-0.022, 0.030), (-0.070, 0.068), (-0.122, 0.108)), 0.0110, 0.5, 0.7),
        (over((0.004, 0.036), (-0.018, 0.092), (-0.056, 0.156)), 0.0085, 0.4, 0.7),
        (over((0.032, 0.034), (0.028, 0.100), (0.010, 0.178)), 0.0120, 0.5, 0.7),
        (over((0.056, 0.044), (0.070, 0.104), (0.078, 0.182)), 0.0085, 0.4, 0.7),
        (over((0.078, 0.034), (0.112, 0.092), (0.142, 0.158)), 0.0115, 0.5, 0.7),
        (over((0.104, 0.038), (0.146, 0.070), (0.196, 0.110)), 0.0085, 0.4, 0.7),
        (over((0.112, 0.014), (0.162, 0.030), (0.226, 0.042)), 0.0105, 0.5, 0.7),
        # Round the thigh.
        (ahead((0.094, 0.118), (0.100, 0.090), (0.090, 0.056)), 0.0070, 0.4, 0.8),
        (ahead((0.122, 0.126), (0.134, 0.092), (0.126, 0.050)), 0.0090, 0.4, 0.8),
        (ahead((0.154, 0.120), (0.170, 0.088), (0.166, 0.052)), 0.0080, 0.4, 0.8),
    ]

    def foot(p):
        return np.minimum(0.092 - p[:, 0], np.minimum(-0.092 - p[:, 1], 0.050 - p[:, 2]))
    lines = [(ahead((0.052 + dx, 0.036), (0.042 + dx, 0.022), (0.040 + dx, 0.010)), 0.0011, 0.3, 0.3) for dx in (0.0, 0.012)]
    lines.append((ahead((0.082, 0.040), (0.068, 0.062), (0.068, 0.090), (0.084, 0.116), (0.112, 0.133)), 0.0014, 0.15, 0.6))
    return [place(ob, g, coat(stripes, foot, lines))]


def tail(g):
    n = 26
    points = spline([(0.196, 0.030, 0.040), (0.234, -0.040, 0.028), (0.204, -0.126, 0.026), (0.126, -0.172, 0.025), (0.052, -0.184, 0.025), (0.016, -0.180, 0.034), (-0.002, -0.168, 0.058)], n)
    f = Field((-0.05, -0.23, -0.01), (0.28, 0.09, 0.10), 0.003)
    f.add(tube(points, list(eased([0, 0.3, 0.75, 0.9, 1], [0.027, 0.024, 0.0215, 0.0175, 0.0105], np.linspace(0, 1, n))), 0.004))
    ob = f.object("Cat_Tail", 1300)
    shade_from(ob, f, 1.5)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])

    def along(p):
        k = np.clip(np.argmin(np.linalg.norm(p[:, None] - points[None], axis=2), axis=1), 1, n - 2)
        way = points[k + 1] - points[k - 1]
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        return run[k] + np.sum((p - points[k]) * way, axis=1)

    def colour(p):
        out = np.tile(FUR, (len(p), 1))
        at = along(p)
        uneven = ragged(p, 0.0016)
        out[np.max([(0.0075 + 0.002 * (i % 2)) - np.abs(at - 0.030 - 0.043 * i) for i in range(7)], axis=0) + uneven > 0] = STRIPE
        out[at + uneven * 1.5 > run[-1] - 0.050] = WHITE
        return out
    return [place(ob, g, colour, material="M_Cat_Head")]


def paws(g):
    out = []
    for sx, start, end in ((-1, (-0.142, -0.110, 0.026), (-0.130, -0.202, 0.022)), (1, (-0.064, -0.110, 0.026), (-0.072, -0.210, 0.022))):
        f = Field((-0.20, -0.26, -0.01), (0.0, -0.06, 0.07), 0.0025)
        f.add(cone(start, end, 0.024, 0.0215))
        f.add(egg(end, (0.0255, 0.0265, 0.0205)), 0.010)
        f.keep(half((0, 0, 0.003), (0, 0, -1)), 0.008)
        toes = []
        for s in (-1, 1):
            x, y = end[0] + s * 0.0085, end[1]
            f.press([(x, y - 0.034, 0.010), (x, y - 0.024, 0.030), (x, y - 0.004, 0.042)], 0.0028, 0.0030)
        ob = f.object("Cat_Paw%d" % sx, 420)
        shade_from(ob, f, 1.0)
        for s in (-1, 1):
            x = end[0] + s * 0.0085
            toes.append((land(f, [(x, -0.26, z) for z in np.linspace(0.008, 0.030, 8)], (0, 1, 0)), 0.0011, 0.3, 0.3))
        out.append(place(ob, g, coat((), lambda p: -0.150 - p[:, 1], toes), material="M_Cat_Head"))
    return out


def head(g):
    k = 1.10
    h = group("Cat_Head", g, (-0.096, -0.118, 0.096), (8, 9, 10))
    f = Field((-0.11, -0.11, -0.075), (0.11, 0.09, 0.15), 0.0032)

    def s(*v):
        return tuple(a * k for a in v)
    f.add(egg(s(0, 0.004, 0.010), s(0.066, 0.062, 0.055)))
    for sx in (-1, 1):
        f.add(egg(s(sx * 0.035, -0.012, -0.014), s(0.040, 0.042, 0.032)), 0.022)
    f.add(cone(s(0, -0.044, 0.014), s(0, -0.058, -0.008), 0.014 * k, 0.011 * k), 0.018)
    for sx in (-1, 1):
        f.add(egg(s(sx * 0.0125, -0.053, -0.020), s(0.0185, 0.0180, 0.0145)), 0.007)
    f.add(egg(s(0, -0.048, -0.034), s(0.0150, 0.0140, 0.0100)), 0.006)
    ob = f.object("Cat_Skull", 2600)
    shade_from(ob, f, 1.5)

    def on(*xz, n=16, lift=0.0):
        p = land(f, [(x * k, -0.105, z * k) for x, z in line(xz, n)], (0, 1, 0))
        return p + f.normals(p, 2.0) * lift

    def top(*xy):
        return land(f, [(x * k, y * k, 0.12) for x, y in line(xy)], (0, 0, -1))
    marks = [(np.concatenate([on((0.0, 0.024), (0.0, 0.050)), top((0.0, -0.020), (0.0, 0.052))]), 0.0062, 0.4, 0.6)]
    for sx in (-1, 1):
        marks.append((np.concatenate([on((sx * 0.013, 0.020), (sx * 0.021, 0.036), (sx * 0.023, 0.048)), top((sx * 0.023, -0.020), (sx * 0.025, 0.008), (sx * 0.021, 0.046))]), 0.0062, 0.4, 0.6))
        marks.append((on((sx * 0.046, -0.006), (sx * 0.060, -0.003), (sx * 0.074, 0.004)), 0.0050, 0.7, 0.05))
        marks.append((on((sx * 0.042, -0.021), (sx * 0.057, -0.020), (sx * 0.073, -0.014)), 0.0050, 0.7, 0.05))

    def white(p):
        q = p / k
        muzzle = 1 - np.sqrt((q[:, 0] / 0.032) ** 2 + ((q[:, 2] + 0.031) / 0.025) ** 2)
        blaze = 1 - np.sqrt((q[:, 0] / 0.0085) ** 2 + ((q[:, 2] - 0.004) / 0.024) ** 2)
        return np.where(q[:, 1] < -0.02, np.maximum(muzzle * 0.026, blaze * 0.0085), -0.05)
    out = [place(ob, h, coat(marks, white, rough=0.0012), material="M_Cat_Head")]
    for sx in (-1, 1):
        base, tip = vec(s(sx * 0.043, 0.004, 0.036)), vec(s(sx * 0.061, 0.002, 0.102))
        e = Field(np.minimum(base, tip) - 0.05, np.maximum(base, tip) + 0.05, 0.0024)
        e.add(flat(cone(base, tip, 0.033 * k, 0.0045), 1, 0.50))
        inside = [base + (sx * 0.001, -0.021, 0.013), tip + (-sx * 0.002, -0.0085, -0.013)]
        e.cut(flat(cone(*inside, 0.021 * k, 0.0030), 1, 0.50), 0.002)
        ear = e.object("Cat_Ear%d" % sx, 380)
        shade_from(ear, e, 1.0)
        out.append(place(ear, h, coat(), tuple(base), "M_Cat_Head"))
        i = Field(np.minimum(base, tip) - 0.05, np.maximum(base, tip) + 0.05, 0.0024)
        i.add(flat(cone(inside[0] + (0, 0.0045, 0), inside[1] + (0, 0.003, -0.004), 0.0195 * k, 0.0030), 1, 0.42))
        pink = i.object("Cat_EarIn%d" % sx, 160)
        shade_from(pink, i, 1.0)
        place(pink, h, None, tuple(base), "M_Flower_Pink")
        # Shut in sleep: the lid's line sags, its outer end flicks up.
        cable("Cat_Eye%d" % sx, on((sx * 0.0165, 0.0010), (sx * 0.0270, -0.0050), (sx * 0.0390, -0.0020), (sx * 0.0490, 0.0080), lift=0.0008).tolist(),
              0.0022, "M_Cable", h, res=1, bevel_res=0)
        cable("Cat_Mouth%d" % sx, on((0.0, -0.0190), (sx * 0.0030, -0.0265), (sx * 0.0095, -0.0285), (sx * 0.0150, -0.0255), n=8, lift=0.0004).tolist(),
              0.0011, "M_Cable", h, res=1, bevel_res=0)
        for w in range(2):
            root = on((sx * (0.021 + w * 0.003), -0.0190 - w * 0.0060), (sx * (0.022 + w * 0.003), -0.0190 - w * 0.0060), n=2)[0]
            cable("Cat_Whisker%d_%d" % (sx, w), [tuple(root), tuple(root + (sx * 0.034, -0.010, 0.004 - w * 0.007)), tuple(root + (sx * 0.064, 0.002, 0.003 - w * 0.016))],
                  0.0009, "M_Cat_Light", h, res=3, bevel_res=0)
    nose = Field((-0.03, -0.12, -0.05), (0.03, -0.02, 0.03), 0.0014)
    tip = on((0.0, -0.0110), (0.0, -0.0112), n=2)[0]
    nose.add(egg(tip + (0, 0.001, 0.0010), (0.0085, 0.0040, 0.0040)))
    nose.add(egg(tip + (0, 0.001, -0.0030), (0.0040, 0.0040, 0.0045)), 0.004)
    snout = nose.object("Cat_Muzzle", 160)
    shade_from(snout, nose, 1.0)
    place(snout, h, None, tuple(tip), "M_Flower_Pink")
    return out


# ---------------------------------------------------------------- the picture

def unfold(obs):
    """Lays the surfaces of some meshes flat, side by side on one picture."""
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for ob in obs:
        ob.data.uv_layers.new(name="UVMap")
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in obs:
        ob.select_set(False)


def paint(parts, path):
    """Fills a picture with the colour of the place on the cat that each of its pixels covers."""
    big = SIZE * 2
    page = np.zeros((big, big, 3), dtype=np.float32)
    known = np.zeros((big, big), dtype=bool)
    for ob, colour, at in parts:
        me = ob.data
        me.calc_loop_triangles()
        tri = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
        me.loop_triangles.foreach_get("loops", tri)
        vi, co = corners(me)
        uv = np.empty(len(me.loops) * 2, dtype=np.float32)
        me.uv_layers["UVMap"].uv.foreach_get("vector", uv)
        where = uv.reshape(-1, 2)[tri].reshape(-1, 3, 2).astype(np.float64) * big - 0.5
        space = (co[vi] + at)[tri].reshape(-1, 3, 3)
        cells, spots = [], []
        for (a, b, c), (pa, pb, pc) in zip(where, space):
            lo, hi = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
            lo, hi = np.maximum(lo, 0), np.minimum(hi, big - 1)
            x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9 or x.size == 0:
                continue
            u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
            v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
            # A little past the edges, so that no pixel falls between two triangles.
            inside = (u > -0.02) & (v > -0.02) & (u + v < 1.02)
            u, v = u[inside], v[inside]
            cells.append(np.stack([y[inside], x[inside]], axis=1))
            spots.append(pa + (pb - pa) * u[:, None] + (pc - pa) * v[:, None])
        cells, spots = np.concatenate(cells), np.concatenate(spots)
        for i in range(0, len(spots), 200000):
            page[cells[i:i + 200000, 0], cells[i:i + 200000, 1]] = colour(spots[i:i + 200000])
        known[cells[:, 0], cells[:, 1]] = True
    # The colours run on past the edges of the pieces, so that smaller sizes of the picture do not bleed.
    for _ in range(24):
        grown, count = np.zeros_like(page), np.zeros(known.shape, dtype=np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = np.roll(known, (dy, dx), (0, 1))
            grown += np.roll(page, (dy, dx), (0, 1)) * k[:, :, None]
            count += k
        new = ~known & (count > 0)
        page[new] = grown[new] / count[new][:, None]
        known |= new
    page[~known] = FUR
    small = (page[0::2, 0::2] + page[1::2, 0::2] + page[0::2, 1::2] + page[1::2, 1::2]) / 4
    img = oiio.ImageBuf(oiio.ImageSpec(SIZE, SIZE, 3, oiio.UINT8))
    img.set_pixels(oiio.ROI(), np.ascontiguousarray(np.clip(small[::-1] + 0.5, 0, 255).astype(np.uint8)))
    img.write(path)


def cat(parent, pos, rot_z, picture=PICTURE):
    g = group("Cat", parent, pos, (0, 0, rot_z))
    parts = body(g) + tail(g) + paws(g) + head(g)
    unfold([ob for ob, _, _ in parts])
    paint(parts, picture)
    return g
