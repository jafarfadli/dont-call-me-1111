"""Soft shapes for Blender: distance fields on a grid of voxels, turned into meshes.

People are hard to build from boxes and lathes (dcm.py): an arm runs into a shoulder, a nose into a cheek.
Here a shape is a function that gives the distance to its surface; shapes are added to a Field, cut out of it
or blended into each other over a few millimetres, and the Field becomes a mesh at the end.

    f = Field((-0.1, -0.1, 0), (0.1, 0.1, 0.3), 0.003)
    f.add(egg((0, 0, 0.15), (0.07, 0.09, 0.08)))
    f.add(tube([(0, 0, 0), (0, 0, 0.1)], [0.05, 0.05]), k=0.02)
    ob = f.object("Head", triangles=2500)

Metres, Z up, like dcm.py. Needs the openvdb and numpy modules that come with Blender.
"""
import math

import bpy
import numpy as np
import openvdb as vdb

F = np.float32


def vec(*v):
    return np.array(v[0] if len(v) == 1 else v, dtype=np.float64)


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / max(np.linalg.norm(v), 1e-9)


def turn(axis, degrees):
    """The matrix that turns by so many degrees around an axis ("x", "y", "z" or a vector)."""
    a = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    x, y, z = unit(a)
    t = math.radians(degrees)
    c, s, d = math.cos(t), math.sin(t), 1 - math.cos(t)
    return np.array([[c + x * x * d, x * y * d - z * s, x * z * d + y * s],
                     [y * x * d + z * s, c + y * y * d, y * z * d - x * s],
                     [z * x * d - y * s, z * y * d + x * s, c + z * z * d]])


def smooth_min(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * F(0.25)


class Shape:
    """A distance function with the box it lies in."""

    def __init__(self, fn, lo, hi):
        self.fn, self.lo, self.hi = fn, vec(lo), vec(hi)

    def __call__(self, x, y, z):
        return self.fn(x, y, z)

    def moved(self, pos=(0, 0, 0), rot=None):
        """The shape turned by a matrix, then moved."""
        p = vec(pos)
        r = np.eye(3) if rot is None else np.asarray(rot)
        fn = self.fn

        def there(x, y, z):
            x, y, z = x - F(p[0]), y - F(p[1]), z - F(p[2])
            return fn(*(F(r[0][i]) * x + F(r[1][i]) * y + F(r[2][i]) * z for i in range(3)))
        corners = np.array([[(self.lo, self.hi)[(i >> a) & 1][a] for a in range(3)] for i in range(8)]) @ r.T + p
        return Shape(there, corners.min(0), corners.max(0))

    def grown(self, by):
        """Thicker all round (or thinner, with a negative number)."""
        fn = self.fn
        return Shape(lambda x, y, z: fn(x, y, z) - F(by), self.lo - max(by, 0), self.hi + max(by, 0))


# ---------------------------------------------------------------- shapes

def egg(centre, radii, rot=None):
    a, b, c = (F(r) for r in radii)

    def fn(x, y, z):
        k0 = np.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2)
        k1 = np.sqrt((x / (a * a)) ** 2 + (y / (b * b)) ** 2 + (z / (c * c)) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, F(1e-6))
    r = vec(radii)
    return Shape(fn, -r, r).moved(centre, rot)


def ball(centre, r):
    return egg(centre, (r, r, r))


def cone(a, b, ra, rb):
    """Two balls and everything between them."""
    a, b = vec(a), vec(b)
    ba = b - a
    l2 = float(ba @ ba)
    if l2 < 1e-10:
        return ball(a, max(ra, rb))
    rr = ra - rb
    a2 = l2 - rr * rr
    if a2 <= 0:
        return ball(a, ra) if ra > rb else ball(b, rb)
    il2 = 1.0 / l2

    def fn(x, y, z):
        px, py, pz = x - F(a[0]), y - F(a[1]), z - F(a[2])
        yy = px * F(ba[0]) + py * F(ba[1]) + pz * F(ba[2])
        zz = yy - F(l2)
        qx, qy, qz = px * F(l2) - F(ba[0]) * yy, py * F(l2) - F(ba[1]) * yy, pz * F(l2) - F(ba[2]) * yy
        x2 = qx * qx + qy * qy + qz * qz
        y2 = yy * yy * F(l2)
        z2 = zz * zz * F(l2)
        k = np.sign(F(rr)) * F(rr * rr) * x2
        near_b = np.sign(zz) * F(a2) * z2 > k
        near_a = np.sign(yy) * F(a2) * y2 < k
        mid = (np.sqrt(np.maximum(x2 * F(a2 * il2), 0)) + yy * F(rr)) * F(il2) - F(ra)
        return np.where(near_b, np.sqrt(x2 + z2) * F(il2) - F(rb), np.where(near_a, np.sqrt(x2 + y2) * F(il2) - F(ra), mid)).astype(F)
    lo = np.minimum(a - ra, b - rb)
    hi = np.maximum(a + ra, b + rb)
    return Shape(fn, lo, hi)


def tube(points, radii, k=0.0):
    """Cones end to end, blended a little where they meet."""
    parts = [cone(points[i], points[i + 1], radii[i], radii[i + 1]) for i in range(len(points) - 1)]
    return union(parts, k)


def union(parts, k=0.0):
    def fn(x, y, z):
        d = parts[0](x, y, z)
        for p in parts[1:]:
            d = smooth_min(d, p(x, y, z), F(k))
        return d
    return Shape(fn, np.min([p.lo for p in parts], 0), np.max([p.hi for p in parts], 0))


def brick(centre, size, r=0.0, rot=None):
    """A box with rounded edges; size is the whole size."""
    h = vec(size) / 2 - r

    def fn(x, y, z):
        qx, qy, qz = np.abs(x) - F(h[0]), np.abs(y) - F(h[1]), np.abs(z) - F(h[2])
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - F(r)
    return Shape(fn, -vec(size) / 2, vec(size) / 2).moved(centre, rot)


def half(point, normal, size=3.0):
    """Everything behind a plane."""
    p, n = vec(point), unit(normal)
    off = float(p @ n)
    return Shape(lambda x, y, z: F(n[0]) * x + F(n[1]) * y + F(n[2]) * z - F(off), p - size, p + size)


def prism(outline, y0, y1):
    """A flat outline of (x, z) points, thick from y0 to y1: for cutting an opening into a garment."""
    pts = [(float(a), float(b)) for a, b in outline]

    def fn(x, y, z):
        x, z = np.broadcast_arrays(x, z)
        d2 = np.full(x.shape, F(1e6), dtype=F)
        inside = np.zeros(x.shape, dtype=bool)
        for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
            ex, ez = bx - ax, bz - az
            wx, wz = x - F(ax), z - F(az)
            t = np.clip((wx * F(ex) + wz * F(ez)) / F(max(ex * ex + ez * ez, 1e-12)), 0, 1)
            d2 = np.minimum(d2, (wx - t * F(ex)) ** 2 + (wz - t * F(ez)) ** 2)
            cross = (z >= F(az)) != (z >= F(bz))
            if ez != 0:
                inside ^= cross & (x < F(ax) + (z - F(az)) * F(ex / ez))
        d = np.sqrt(d2) * np.where(inside, F(-1), F(1))
        return np.maximum(d, np.maximum(F(y0) - y, y - F(y1))).astype(F)
    xs, zs = zip(*pts)
    return Shape(fn, (min(xs), y0, min(zs)), (max(xs), y1, max(zs)))


def eased(xs, ys, at):
    """A curve through points that never overshoots (monotone cubic); flat beyond the ends."""
    xs, ys = np.asarray(xs, dtype=np.float64), np.asarray(ys, dtype=np.float64)
    if len(xs) == 1:
        return np.full(np.shape(at), ys[0])
    h = np.diff(xs)
    s = np.diff(ys) / h
    m = np.zeros_like(ys)
    m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(xs) - 1):
        if s[i - 1] * s[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / s[i - 1] + w2 / s[i])
    at = np.clip(np.asarray(at, dtype=np.float64), xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, at) - 1, 0, len(xs) - 2)
    t = (at - xs[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def loft(rows, square=2.0, round_ends=0.0):
    """
    A body of ovals stacked along Z. Each row: (z, half width, front, back, x, y): how far the oval reaches to the front
    (-Y) and the back (+Y) of its middle at (x, y). square: 2 for ovals, more for boxier ones.
    """
    rows = sorted(tuple(r) + (0.0,) * (6 - len(r)) for r in rows)
    zs = [r[0] for r in rows]
    cols = list(zip(*rows))

    def fn(x, y, z):
        w, front, back, cx, cy = (eased(zs, cols[i], z).astype(F) for i in range(1, 6))
        dx, dy = x - cx, y - cy
        b = np.where(dy < 0, front, back)
        f = (np.abs(dx / w) ** F(square) + np.abs(dy / b) ** F(square)) ** F(1 / square)
        # From how far out the point is in ovals to metres.
        r = np.sqrt(dx * dx + dy * dy)
        d = np.where(f > F(1e-4), r * (1 - 1 / np.maximum(f, F(1e-4))), -np.minimum(w, b))
        ends = np.maximum(z - F(zs[-1]), F(zs[0]) - z)
        if round_ends <= 0:
            return np.maximum(d, ends).astype(F)
        q = F(round_ends)
        a, e = d + q, ends + q
        return (np.minimum(np.maximum(a, e), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(e, 0) ** 2) - q).astype(F)
    wide = max(abs(r[4]) + r[1] for r in rows)
    lo = (-wide, min(r[5] - r[2] for r in rows), zs[0])
    hi = (wide, max(r[5] + r[3] for r in rows), zs[-1])
    return Shape(fn, lo, hi)


# ---------------------------------------------------------------- the field

class Field:
    def __init__(self, lo, hi, voxel):
        self.voxel = voxel
        self.lo = vec(lo)
        n = np.ceil((vec(hi) - self.lo) / voxel).astype(int) + 1
        self.axes = [(self.lo[a] + np.arange(n[a]) * voxel).astype(F) for a in range(3)]
        self.d = np.full(n, 1.0, dtype=F)

    def _room(self, lo, hi, pad):
        lo = np.floor((vec(lo) - pad - self.lo) / self.voxel).astype(int)
        hi = np.ceil((vec(hi) + pad - self.lo) / self.voxel).astype(int) + 1
        cut = tuple(slice(max(0, lo[a]), min(self.d.shape[a], max(hi[a], 0))) for a in range(3))
        x, y, z = (self.axes[a][cut[a]] for a in range(3))
        return cut, x[:, None, None], y[None, :, None], z[None, None, :]

    def add(self, shape, k=0.0):
        """Joins a shape, blended over k metres."""
        cut, x, y, z = self._room(shape.lo, shape.hi, k + 4 * self.voxel)
        if min(self.d[cut].shape) > 0:
            self.d[cut] = smooth_min(self.d[cut], shape(x, y, z), F(k))
        return self

    def cut(self, shape, k=0.0):
        """Takes a shape away."""
        cut, x, y, z = self._room(shape.lo, shape.hi, k + 4 * self.voxel)
        if min(self.d[cut].shape) > 0:
            self.d[cut] = -smooth_min(-self.d[cut], shape(x, y, z), F(k))
        return self

    def keep(self, shape, k=0.0):
        """Keeps only what lies inside a shape."""
        x, y, z = (a.reshape([-1 if i == j else 1 for j in range(3)]) for i, a in enumerate(self.axes))
        self.d = -smooth_min(-self.d, -shape(x, y, z), F(k)).astype(F)
        return self

    def press(self, points, width, depth):
        """A furrow (depth > 0) or a ridge (depth < 0) along a line, fading out at both ends."""
        pts = [vec(p) for p in points]
        cut, x, y, z = self._room(np.min(pts, 0), np.max(pts, 0), 3 * width)
        if min(self.d[cut].shape) == 0:
            return self
        lengths = [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]
        whole = sum(lengths)
        best = None
        run = 0.0
        for a, b, l in zip(pts, pts[1:], lengths):
            ba = (b - a) / max(l, 1e-9)
            t = np.clip((x - F(a[0])) * F(ba[0]) + (y - F(a[1])) * F(ba[1]) + (z - F(a[2])) * F(ba[2]), 0, F(l))
            d2 = (x - F(a[0]) - t * F(ba[0])) ** 2 + (y - F(a[1]) - t * F(ba[1])) ** 2 + (z - F(a[2]) - t * F(ba[2])) ** 2
            along = (t + F(run)) / F(whole)
            fade = np.maximum(np.sin(np.clip(along, 0, 1) * F(np.pi)), 0) ** F(0.6)
            push = np.exp(-d2 / F(width * width)) * fade
            best = push if best is None else np.maximum(best, push)
            run += l
        self.d[cut] += best.astype(F) * F(depth)
        return self

    def at(self, points):
        """The distance at some points (between voxels, linearly)."""
        p = (np.asarray(points, dtype=np.float64) - self.lo) / self.voxel
        n = np.array(self.d.shape) - 2
        i = np.clip(np.floor(p).astype(int), 0, n)
        t = np.clip(p - i, 0, 1)
        out = np.zeros(len(p))
        for c in range(8):
            o = np.array([(c >> a) & 1 for a in range(3)])
            w = np.prod(np.where(o, t, 1 - t), axis=1)
            out += w * self.d[i[:, 0] + o[0], i[:, 1] + o[1], i[:, 2] + o[2]]
        return out

    def normals(self, points, reach=1.0):
        """Which way the surface faces at some points; reach (in voxels) smooths over more or less of it."""
        p = np.asarray(points, dtype=np.float64)
        h = self.voxel * reach
        g = np.stack([self.at(p + np.eye(3)[a] * h) - self.at(p - np.eye(3)[a] * h) for a in range(3)], axis=1)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def front(self, x, z, start=None, back=False):
        """How far to the front (-Y) the surface is at (x, z), arrays or numbers; NaN where there is nothing."""
        x, z = np.broadcast_arrays(np.asarray(x, dtype=np.float64), np.asarray(z, dtype=np.float64))
        ys = self.axes[1].astype(np.float64)
        if start is not None:
            ys = ys[ys >= start]
        if back:
            ys = ys[::-1]
        out = np.full(x.shape, np.nan)
        before = None
        for y in ys:
            d = self.at(np.stack([x.ravel(), np.full(x.size, y), z.ravel()], axis=1)).reshape(x.shape)
            if before is not None:
                hit = np.isnan(out) & (d <= 0) & (before[1] > 0)
                if hit.any():
                    t = before[1][hit] / (before[1][hit] - d[hit])
                    out[hit] = before[0] + (y - before[0]) * t
            before = (y, d)
        return out

    def polygons(self):
        grid = vdb.FloatGrid(1.0)
        grid.copyFromArray(np.ascontiguousarray(self.d))
        points, quads = grid.convertToQuads(isovalue=0.0)
        return points * self.voxel + self.lo, quads

    def object(self, name, triangles=0, parent=None, clean=True):
        """The mesh, with at most so many triangles, in the scene."""
        points, quads = self.polygons()
        me = bpy.data.meshes.new(name)
        me.from_pydata(points.tolist(), [], quads.tolist())
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = parent
        if clean:
            drop_crumbs(ob)
        if triangles:
            reduce(ob, triangles)
        return ob


def drop_crumbs(ob, share=0.02):
    """Leaves out loose bits that are tiny beside the rest."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    seen, islands = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, island = [v], []
        seen.add(v)
        while stack:
            a = stack.pop()
            island.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        islands.append(island)
    if len(islands) > 1:
        most = max(len(i) for i in islands)
        for island in islands:
            if len(island) < most * share:
                bmesh.ops.delete(bm, geom=island, context='VERTS')
        bm.to_mesh(ob.data)
    bm.free()


def reduce(ob, triangles):
    """Fewer triangles, the shape kept."""
    me = ob.data
    now = sum(len(p.vertices) - 2 for p in me.polygons)
    if now <= triangles:
        return ob
    mod = ob.modifiers.new("Fewer", 'DECIMATE')
    mod.ratio = triangles / now
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = new
    bpy.data.meshes.remove(me)
    return ob
