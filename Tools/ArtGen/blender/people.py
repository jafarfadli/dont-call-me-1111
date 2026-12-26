"""Parts to build people from: heads, hair in locks, hands, limbs, clothes and what they wear on them.

A person stands on the floor at the origin and faces -Y (towards the viewer), so the viewer's right is +X, the
person's left. Everything is one of three meshes when it reaches the game: Body, Face (skin of the head and neck, which
wears the four faces) and Hair, the last two under Head, an empty at the top of the neck that turns.

Every piece of a mesh knows its place on the person's picture (story_cast.py) in UVMap and its number in `part`:
the ink pass draws a line wherever the number changes (UV1 in the game).
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import story_cast as cast  # noqa: E402
from sdf import Field, ball, brick, cone, drop_crumbs, egg, eased, half, loft, reduce, tube, turn, union, unit, vec  # noqa: E402,F401


def spline(points, n):
    """n points along a smooth curve through the given ones."""
    p = [np.asarray(q, dtype=np.float64) for q in points]
    if len(p) == 2:
        return np.array([p[0] + (p[1] - p[0]) * t for t in np.linspace(0, 1, n)])
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    last = len(p) - 3
    for s in np.linspace(0, last, n):
        i = min(int(s), last - 1)
        t = s - i
        a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def bend(shoulder, wrist, upper, lower, pole):
    """Where the elbow (or knee) is, on the side of `pole`."""
    s, w = vec(shoulder), vec(wrist)
    to = w - s
    d = min(np.linalg.norm(to), (upper + lower) * 0.999)
    way = unit(to)
    along = (upper ** 2 - lower ** 2 + d * d) / (2 * d)
    off = math.sqrt(max(upper ** 2 - along ** 2, 0))
    p = vec(pole)
    p = unit(p - way * (p @ way))
    return s + way * along + p * off


# ---------------------------------------------------------------- meshes and what they wear

def corners(me):
    n = len(me.loops)
    vi = np.empty(n, dtype=np.int32)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    return vi, co.reshape(-1, 3)


def loop_faces(me):
    tot = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_total", tot)
    return np.repeat(np.arange(len(me.polygons)), tot)


def wear(ob, uv, part):
    """uv: one (u, v) per corner, or a single one for all; part: one number, or one per face."""
    me = ob.data
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    n = len(me.loops)
    uv = np.asarray(uv, dtype=np.float32)
    if uv.ndim == 1:
        uv = np.tile(uv, (n, 1))
    layer.uv.foreach_set("vector", uv.ravel())
    a = me.attributes.get("part") or me.attributes.new("part", 'FLOAT', 'FACE')
    a.data.foreach_set("value", np.broadcast_to(np.asarray(part, dtype=np.float32), (len(me.polygons),)).copy())
    return ob


def shade(ob, normals=None, sharp=50):
    """Smooth, with hard edges past an angle; or with the given normals, one per vertex."""
    me = ob.data
    me.shade_smooth()
    if normals is not None:
        me.normals_split_custom_set_from_vertices(np.asarray(normals).tolist())
    elif sharp < 180:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    return ob


def shade_from(ob, field, reach=1.5):
    """The field's own slopes as normals: smoother than the mesh, whose corners show in hard bands of light."""
    _, co = corners(ob.data)
    return shade(ob, field.normals(co, reach))


def strip(name, left, right, thick=0.0, lift=None):
    """A band between two lines of the same number of points; thick on the side of `lift` (one direction per point)."""
    left, right = np.asarray(left), np.asarray(right)
    n = len(left)
    bm = bmesh.new()
    if thick <= 0:
        a = [bm.verts.new(p) for p in left]
        b = [bm.verts.new(p) for p in right]
        for i in range(n - 1):
            bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    else:
        up = np.asarray(lift) * thick
        rings = [[bm.verts.new(p) for p in (left[i], right[i], right[i] + up[i], left[i] + up[i])] for i in range(n)]
        for r, s in zip(rings, rings[1:]):
            for k in range(4):
                bm.faces.new((r[k], r[(k + 1) % 4], s[(k + 1) % 4], s[k]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def cling(field, points, lift=0.0, reach=2.0):
    """Points drawn onto a field's surface (or `lift` above it), and which way it faces there."""
    p = np.array(points, dtype=np.float64)
    # A field knows its distances only near its surface: points beyond that start on its front.
    far = np.abs(field.at(p)) > 4 * field.voxel
    if far.any():
        y = field.front(p[far, 0], p[far, 2])
        p[far, 1] = np.where(np.isnan(y), p[far, 1], y)
    for _ in range(14):
        n = field.normals(p, reach)
        p = p - n * np.clip(field.at(p) - lift, -0.02, 0.02)[:, None] * 0.85
    return p, field.normals(p, reach)


def leaf(name, field, top, low, thick, lift, across=5):
    """A sheet of cloth between two lines of as many points, kept at least `lift` above a field in between: a collar."""
    top, low = np.asarray(top, dtype=np.float64), np.asarray(low, dtype=np.float64)
    n = len(top)
    rows = []
    for t in np.linspace(0, 1, across):
        row = top + (low - top) * t
        if 0 < t < 1:
            # Where the straight sheet would lie inside the body it is lifted out, the points of a row all much the same
            # way: each along its own normal, they would crowd together and the sheet fold over itself.
            for _ in range(4):
                up = field.normals(row, 3.0)
                for _ in range(6):
                    up[1:-1] = (up[:-2] + up[1:-1] * 2 + up[2:]) / 4
                up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-9)
                row = row + up * np.clip(lift - field.at(row), 0, 0.03)[:, None]
        rows.append(row)
    grid = np.stack(rows)                                  # across x along
    along, over = np.gradient(grid, axis=1), np.gradient(grid, axis=0)
    out = np.cross(along, over)
    out /= np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-9)
    # Outwards is away from the field.
    if np.sum(out[-1] * field.normals(low, 3.0)) < 0:
        out = -out
    a, b = grid.reshape(-1, 3), (grid + out * thick).reshape(-1, 3)
    k = n * across
    faces = []
    for j in range(across - 1):
        for i in range(n - 1):
            q = (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)
            faces += [q, tuple(v + k for v in q[::-1])]
    rim = [i for i in range(n)] + [j * n + n - 1 for j in range(1, across)] + [(across - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(across - 2, 0, -1)]
    for u, v in zip(rim, rim[1:] + rim[:1]):
        faces.append((v, u, u + k, v + k))
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate([a, b]).tolist(), [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return shade(ob, None, 40)


def band(name, field, points, width, thick, lift=0.0, n=26, ends=None):
    """A strap or ribbon that lies on a field along a line. width, lift: metres or a function of 0..1."""
    if callable(lift):
        lift = np.array([lift(t) for t in np.linspace(0, 1, n)])
    mid, out = cling(field, spline(points, n), lift)
    # An even run, without the kinks the pull to the surface leaves.
    for _ in range(2):
        mid[1:-1] = (mid[:-2] + mid[1:-1] * 2 + mid[2:]) / 4
        out[1:-1] = (out[:-2] + out[1:-1] * 2 + out[2:]) / 4
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    across = np.cross(np.gradient(mid, axis=0), out)
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    w = np.array([width(t) if callable(width) else width for t in np.linspace(0, 1, n)])[:, None] / 2
    ob = strip(name, mid - across * w, mid + across * w, thick, out)
    return shade(ob, None, 40)


def patch(name, field, outline, thick, lift=0.0, grid=8, rot=None):
    """A flat piece lying on the front of a field: a pocket, a badge, a card. outline: (left, low, right, high)."""
    x0, z0, x1, z1 = outline
    xs, zs = np.linspace(x0, x1, grid), np.linspace(z0, z1, grid)
    gx, gz = np.meshgrid(xs, zs)
    y = field.front(gx, gz)
    p, out = cling(field, np.stack([gx.ravel(), y.ravel(), gz.ravel()], axis=1), lift)
    top = p + out * thick
    n = grid * grid
    faces = []
    for j in range(grid - 1):
        for i in range(grid - 1):
            a = j * grid + i
            faces.append((a + n, a + 1 + n, a + grid + 1 + n, a + grid + n))
    rim = [i for i in range(grid)] + [j * grid + grid - 1 for j in range(1, grid)] + [(grid - 1) * grid + i for i in range(grid - 2, -1, -1)] + [j * grid for j in range(grid - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        faces.append((a, b, b + n, a + n))
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate([p, top]).tolist(), [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return shade(ob, None, 40)


# Ovals of a clothed trunk, measured down from the chin of somebody 1.72 m (a man) or 1.60 m (a woman) tall: how far
# down, half width, to the front, to the back, how far back the middle lies.
TRUNK = {
    "m": [(-0.504, 0.146, 0.092, 0.088, 0.000), (-0.454, 0.149, 0.099, 0.090, 0.000), (-0.364, 0.151, 0.103, 0.095, 0.000), (-0.264, 0.158, 0.109, 0.103, 0.004),
          (-0.174, 0.163, 0.108, 0.106, 0.008), (-0.114, 0.154, 0.094, 0.100, 0.014), (-0.069, 0.121, 0.076, 0.084, 0.018), (-0.039, 0.084, 0.063, 0.068, 0.022),
          (-0.022, 0.063, 0.055, 0.057, 0.024)],
    "f": [(-0.540, 0.160, 0.098, 0.112, 0.000), (-0.460, 0.145, 0.092, 0.098, 0.000), (-0.380, 0.123, 0.083, 0.083, 0.000), (-0.290, 0.131, 0.098, 0.088, 0.002),
          (-0.215, 0.141, 0.122, 0.092, 0.004), (-0.150, 0.141, 0.107, 0.092, 0.008), (-0.105, 0.127, 0.084, 0.086, 0.012), (-0.066, 0.099, 0.068, 0.072, 0.016),
          (-0.038, 0.071, 0.056, 0.060, 0.020), (-0.022, 0.056, 0.049, 0.051, 0.022)],
}


def trunk(kind, chin, scale=1.0, wide=0.0, low=None, belly=0.0, square=2.25):
    """The trunk of a garment. wide: metres looser all round; low: how far down it goes; belly: metres more in front."""
    rows = []
    for dz, w, front, back, y in TRUNK[kind]:
        z = dz * scale
        if low is not None and z < low - 0.02:
            continue
        loose = wide * min(1.0, max(0.0, (-0.03 - dz) / 0.06))
        b = belly * math.exp(-((dz + 0.40) / 0.13) ** 2)
        rows.append((chin[2] + z, w * scale + loose + b * 0.45, front * scale + loose + b, back * scale + loose, 0.0, chin[1] + y + 0.012))
    if low is not None:
        first = rows[0]
        rows.insert(0, (chin[2] + low,) + first[1:])
        rows = [rows[0]] + [r for r in rows[1:] if r[0] > rows[0][0] + 0.004]
    return loft(rows, square=square, round_ends=0.008)


# ---------------------------------------------------------------- hair

class Skull:
    """The egg hair lies on. Places on it are given by (around, down): around 0 is the front and 90 the person's left
    (the viewer's right), down 0 is the crown and 90 about the brows."""

    def __init__(self, centre, radii):
        self.c, self.r = vec(centre), vec(radii)

    def at(self, around, down, lift=0.0):
        a, d = np.radians(around), np.radians(down)
        way = np.array([math.sin(d) * math.sin(a), -math.sin(d) * math.cos(a), math.cos(d)])
        on = way * self.r
        return self.c + on + unit(way / self.r) * lift

    def out(self, p):
        return unit((np.asarray(p) - self.c) / (self.r ** 2))


def blunt(w, root=0.6, tip=0.42, at=0.78):
    """A lock's width along it: full from a third of the way, and cut at the end rather than pointed."""
    return lambda t: w * (root + (1 - root) * min(t * 3, 1)) * (1 - (1 - tip) * max(0.0, (t - at) / (1 - at)))


def lock(name, path, width, thick, skull, which=0, twist=0.0, sides=6, out=None):
    """
    A lock of hair along a path: a flat blade with a ridge, wide in the middle and thin at the tip.
    width: metres, or a function of 0..1; out: the way it faces (one for all or one per point), else away from the skull.
    """
    path = np.asarray(path)
    n = len(path)
    ts = np.linspace(0, 1, n)
    w = np.array([width(t) if callable(width) else width * (0.55 + 0.45 * math.sin(math.pi * min(t * 1.5, 1) / 2 + 0)) * (1 - max(t - 0.55, 0) / 0.45 * 0.94) for t in ts])
    h = np.array([thick * (0.75 + 0.25 * math.sin(math.pi * t)) * (1 - max(t - 0.6, 0) / 0.4 * 0.8) for t in ts])
    profile = [(-1.0, 0.0), (-0.62, 0.72), (0.0, 1.0), (0.62, 0.72), (1.0, 0.0), (0.0, -0.45)] if sides == 6 else [(-1.0, 0.0), (0.0, 1.0), (1.0, 0.0), (0.0, -0.45)]
    m = len(profile)
    verts, uvs, normals = [], [], []
    for i in range(n):
        way = unit(path[min(i + 1, n - 1)] - path[max(i - 1, 0)])
        o = skull.out(path[i]) if out is None else vec(out[i] if np.ndim(out) == 2 else out)
        o = unit(o - way * (o @ way))
        side = np.cross(way, o)
        if twist:
            r = turn(way, twist * (ts[i] - 0.3))
            o, side = r @ o, r @ side
        for (a, b) in profile:
            verts.append(path[i] + side * (a * w[i] / 2) + o * (b * h[i]))
            normals.append(unit(side * a * 0.55 + o * (1.0 if b >= 0 else -1.0)))
            uvs.append((0.5 + a / 2, ts[i]))
    faces = []
    for i in range(n - 1):
        for k in range(m):
            a, b = i * m + k, i * m + (k + 1) % m
            faces.append((a, b, b + m, a + m))
    faces.append(tuple(range(m))[::-1])
    faces.append(tuple(range((n - 1) * m, n * m)))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob["strand"] = which
    vi, _ = corners(me)
    uv = np.array([cast.strand_uv(which, uvs[v][0], uvs[v][1]) for v in vi])
    ob["_uv"] = uv.astype(np.float32).ravel().tolist()
    shade(ob, normals)
    return ob


# ---------------------------------------------------------------- hands

FINGERS = {  # where on the palm, the three bones, how thick
    "index": ((0.091, 0.0275), (0.042, 0.026, 0.020), 0.0092),
    "middle": ((0.094, 0.0092), (0.046, 0.029, 0.021), 0.0095),
    "ring": ((0.089, -0.0090), (0.042, 0.027, 0.020), 0.0090),
    "little": ((0.079, -0.0258), (0.033, 0.020, 0.018), 0.0080),
}


def hand(wrist, fingers, palm, side, scale=1.0, curl=(12, 18, 12), curls=None, fan=5, thumb=None, slim=1.0, stub=1.0):
    """
    A hand as a list of shapes and the box they lie in. fingers: the way the hand points; palm: the way the palm faces;
    side: "r" or "l", the person's. curl: how far each joint bends (degrees), curls: other bends for single fingers.
    thumb: the ways its three bones point, in (along the fingers, palm side, thumb side); stub: how long they are.
    """
    x = unit(fingers)
    y = vec(palm)
    y = unit(y - x * (y @ x))
    z = np.cross(x, y) * (1 if side == "r" else -1)
    w = vec(wrist)

    def place(a, b, c):
        return w + (x * a + y * b + z * c) * scale
    palm_parts = []
    ends = {}
    for name, ((kx, kz), bones, r) in FINGERS.items():
        r *= slim
        palm_parts.append(cone(place(0.004, 0.0, kz * 0.55), place(kx - 0.004, -0.001, kz), 0.0125 * scale * slim, 0.0112 * scale * slim))
        bend_by = (curls or {}).get(name, curl)
        at = np.array([kx, 0.0, kz])
        spread = math.radians(fan * (kz / 0.0275))
        angle = 0.0
        points, radii = [place(*at)], [r * 1.04 * scale]
        for i, bone in enumerate(bones):
            angle += math.radians(bend_by[i])
            at = at + np.array([math.cos(angle) * math.cos(spread), math.sin(angle), math.cos(angle) * math.sin(spread)]) * bone
            points.append(place(*at))
            radii.append(r * (1.0, 0.94, 0.86)[i] * scale)
        ends[name] = tube(points, radii, 0.002)
    t = thumb or ((0.62, 0.30, 0.72), (0.85, 0.20, 0.45), (0.95, 0.10, 0.25))
    at = np.array([0.018, 0.004, 0.024])
    points, radii = [place(*at)], [0.0135 * scale * slim]
    for way, bone, r in zip(t, (0.044, 0.033, 0.026), (0.0118, 0.0102, 0.0088)):
        at = at + unit(way) * bone * stub
        points.append(place(*at))
        radii.append(r * scale * slim)
    ends["thumb"] = tube(points, radii, 0.002)
    return palm_parts, ends


def hand_object(name, *args, wrist_from=None, voxel=0.0016, triangles=1100, **kw):
    """The hand as a mesh, with a bit of forearm when wrist_from is given (where the forearm comes from)."""
    palm, ends = hand(*args, **kw)
    shapes = palm + list(ends.values())
    s = kw.get("scale", 1.0) * kw.get("slim", 1.0)
    w = vec(args[0])
    if wrist_from is not None:
        back = unit(vec(wrist_from) - w)
        shapes.append(cone(w + back * 0.05, w + unit(args[1]) * 0.012, 0.0235 * s, 0.0215 * s))
    lo = np.min([q.lo for q in shapes], 0) - 0.01
    hi = np.max([q.hi for q in shapes], 0) + 0.01
    f = Field(lo, hi, voxel)
    for q in palm:
        f.add(q, 0.010 * s)
    if wrist_from is not None:
        f.add(shapes[-1], 0.012 * s)
    f.add(ends["thumb"], 0.007 * s)
    for n in FINGERS:
        # Fingers melt into the palm but not into each other.
        g = Field(lo, hi, voxel)
        g.d[:] = f.d
        g.add(ends[n], 0.0045 * s)
        ends[n] = g.d
    f.d = np.minimum.reduce([ends[n] for n in FINGERS])
    ob = f.object(name, triangles)
    shade_from(ob, f, 1.0)
    return ob, f
