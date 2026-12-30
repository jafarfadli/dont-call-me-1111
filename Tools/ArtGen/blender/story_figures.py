"""The people of the Story in 3D: Siwoo, Mom (standing, and on the kitchen floor), Manager Oh, Taemin, Arin, and three
passengers seen from behind on the bus.

    Blender -b --python story_figures.py -- siwoo [--preview DIR] [--export]

Each is exported to Assets/_Game/Art/Story/Models/SM_St_P_<key>.fbx with the objects Body, Head (an empty at the top of
the neck), Head/Face and Head/Hair. The pictures they wear are drawn by ../story_faces.py (run it first).
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dcm  # noqa: E402
import people as pp  # noqa: E402
from people import *  # noqa: E402,F401,F403
from sdf import *  # noqa: E402,F401,F403
import story_cast as cast  # noqa: E402

ART = os.path.join(HERE, "..", "..", "..", "Assets", "_Game", "Art", "Story")


class Person:
    """Collects the pieces of one person and joins them into Body, Face and Hair."""

    def __init__(self, key):
        self.name = key
        self.key = key = cast.WEARS.get(key, key)
        self.look = cast.CAST[key]
        self.pieces = {"Body": [], "Face": [], "Hair": []}
        self.number = 1
        self.pivot = vec(0, 0.03, self.look["height"] - 0.19)
        self.chin = vec(0, 0, 0)
        self.size = 1.0
        self.frame = 0          # the face it wears: 1 for shut eyes
        self.strand = None      # the strand all its hair wears, where a picture serves several people
        self.several = []       # (name, person) for a figure that is several people
        self.fine = 1.0         # how many triangles it gets: less for somebody in the back

    def part(self):
        """The next ink number: two pieces with different ones get a line between them."""
        self.number += 1
        return self.number

    # ---- what a piece wears

    def flat(self, ob, colour, group="Body", part=None):
        """One colour all over."""
        wear(ob, cast.colour_uv(self.key, colour), part if part is not None else self.part())
        self.pieces[group].append(ob)
        return ob

    def drawn(self, ob, garment, group="Body", part=None, on=None):
        """The garment's drawing, laid on from the front; plain where the cloth stands away from the field `on`
        (a sleeve in front of the chest)."""
        vi, co = corners(ob.data)
        g = self.look["clothes"][garment]
        x0, z0, w, h = g["window"]
        p = co[vi]
        x, z = np.clip(p[:, 0], x0, x0 + w), np.clip(p[:, 2], z0, z0 + h)
        uv = np.stack(cast.garment_uv(self.key, garment, x, z), axis=1)
        if on is not None:
            c = np.empty(len(ob.data.polygons) * 3)
            ob.data.polygons.foreach_get("center", c)
            uv[(on.at(c.reshape(-1, 3)) > 0.012)[loop_faces(ob.data)]] = cast.colour_uv(self.key, g["colour"])
        wear(ob, uv, part if part is not None else self.part())
        self.pieces[group].append(ob)
        return ob

    def faced(self, ob, part=None, plain=False):
        """Skin of the head: the face from the front, bare skin elsewhere (the corner of the face's tile, so it stays
        skin when the face changes)."""
        me = ob.data
        vi, co = corners(me)
        p = (co[vi] - self.chin) / self.size
        half_tile = cast.FACE_METRES / 2 * 0.985
        u, v = cast.face_uv(np.clip(p[:, 0], -half_tile, half_tile), np.clip(p[:, 2], cast.FACE_LOW * 0.985, cast.FACE_LOW + cast.FACE_METRES * 0.985))
        uv = np.stack([u, v], axis=1)
        blank = np.array(cast.face_uv(-half_tile * 0.98, cast.FACE_LOW * 0.95))
        if plain:
            uv[:] = blank
        else:
            n = np.empty(len(me.polygons) * 3)
            me.polygons.foreach_get("normal", n)
            c = np.empty(len(me.polygons) * 3)
            me.polygons.foreach_get("center", c)
            away = (n.reshape(-1, 3)[:, 1] > -0.12) | (c.reshape(-1, 3)[:, 1] - self.chin[1] > -0.01 * self.size)
            uv[away[loop_faces(me)]] = blank
        uv += np.array(cast.frame_offset(self.frame))
        wear(ob, uv, part if part is not None else 1)
        self.pieces["Face"].append(ob)
        return ob

    def haired(self, ob, part=None):
        wear(ob, np.array(ob["_uv"]).reshape(-1, 2), part if part is not None else self.part())
        del ob["_uv"]
        self.pieces["Hair"].append(ob)
        return ob

    # ---- the whole

    def finish(self):
        root = dcm.group("SM_St_P_" + self.name)
        picture = os.path.join(ART, "Textures", "T_St_P_%s.png" % self.key)
        out = {}
        if self.several:
            mat = bpy.data.materials.new("M_St_P_" + self.key)
            mat["atlas"] = picture
        for name, one in self.several:
            # Seen from behind and never turning: a single mesh each.
            out[name] = weld(name, [ob for obs in one.pieces.values() for ob in obs], mat)
            out[name].parent = root
        if self.several:
            return root, out
        head = dcm.group("Head", root, tuple(self.pivot))
        for name, obs in self.pieces.items():
            if not obs:
                continue
            mat = bpy.data.materials.new("M_St_P_%s_%s" % (self.key, name))
            mat["atlas"] = picture
            out[name] = ob = weld(name, obs, mat)
            if name == "Body":
                ob.parent = root
            else:
                ob.data.transform(Matrix.Translation(-self.pivot))
                ob.parent = head
        return root, out


def weld(name, obs, mat):
    """One mesh of many, with their corners, numbers and normals as they are."""
    co, faces, uv, part, normals = [], [], [], [], []
    base = 0
    for ob in obs:
        me = ob.data
        m = np.array(ob.matrix_world)
        c = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", c)
        co.append(c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        n = np.empty(len(me.loops) * 3)
        me.corner_normals.foreach_get("vector", n)
        normals.append(n.reshape(-1, 3) @ np.linalg.inv(m[:3, :3]))
        u = np.empty(len(me.loops) * 2)
        me.uv_layers["UVMap"].uv.foreach_get("vector", u)
        uv.append(u.reshape(-1, 2))
        a = np.empty(len(me.polygons), dtype=np.float32)
        me.attributes["part"].data.foreach_get("value", a)
        part.append(a)
        faces += [[v + base for v in p.vertices] for p in me.polygons]
        base += len(me.vertices)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate(co).tolist(), [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    wear(ob, np.concatenate(uv), np.concatenate(part))
    me.shade_smooth()
    n = np.concatenate(normals)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    me.normals_split_custom_set(n.tolist())
    # The ink number goes to the game in a second set of corners.
    second = me.uv_layers.new(name="Part")
    each = np.repeat(np.concatenate(part), [len(f) for f in faces])
    second.uv.foreach_set("vector", np.stack([each, np.zeros_like(each)], axis=1).astype(np.float32).ravel())
    for o in obs:
        bpy.data.objects.remove(o)
    return ob


# ---------------------------------------------------------------- heads

def head(p, at, jaw=1.0, chin=1.0, neck=0.053, neck_to=(0, 0.040, -0.12), ears=1.0, size=1.0):
    """
    Skin of the head and the neck; `at` is the tip of the chin. The normals are those of a simpler head without a nose,
    so light falls on the face in one plain shape.
    """
    p.chin, p.size = vec(at), size
    p.pivot = p.chin + vec(0, 0.042, 0.035) * size
    rows = [  # above the chin: half width, to the front, to the back, middle
        (0.000, 0.0130 * chin, 0.016, 0.020, 0, -0.070),
        (0.006, 0.0215 * chin, 0.022, 0.030, 0, -0.066),
        (0.016, 0.0325 * (chin + jaw) / 2, 0.034, 0.045, 0, -0.056),
        (0.030, 0.0440 * jaw, 0.050, 0.060, 0, -0.040),
        (0.045, 0.0530 * jaw, 0.0645, 0.070, 0, -0.025),
        (0.062, 0.0600 * (1 + jaw) / 2, 0.0740, 0.075, 0, -0.014),
        (0.082, 0.0655, 0.0805, 0.080, 0, -0.006),
        (0.105, 0.0695, 0.0850, 0.085, 0, 0.000),
        (0.130, 0.0715, 0.0890, 0.085, 0, 0.005),
        (0.150, 0.0725, 0.0900, 0.085, 0, 0.008),
    ]
    lo, hi = (-0.11, -0.13, neck_to[2] - 0.02), (0.11, 0.15, 0.25)

    def skull(f):
        f.add(loft(rows, square=2.15, round_ends=0.012))
        f.add(egg((0, 0.014, 0.140), (0.0738, 0.0955, 0.0865)), 0.02)
        return f
    f = skull(Field(lo, hi, 0.0024))
    f.add(tube([(0, 0.028, 0.055), (0, 0.030, 0.0), neck_to], [neck * 0.97, neck * 0.97, neck * 1.12], 0.02), 0.010)
    soft = Field(lo, hi, 0.0024)
    soft.d[:] = f.d
    f.add(cone((0, -0.080, 0.112), (0, -0.0985, 0.0800), 0.0050, 0.0080), 0.012)
    for s in (-1, 1):
        f.add(ball((s * 0.0085, -0.0905, 0.0755), 0.0060), 0.006)
    ob = f.object("FaceSkin", int(2600 * p.fine))
    ob.data.transform(Matrix.Scale(size, 4))
    _, co = corners(ob.data)
    n = soft.normals(co / size, 3.0)
    # Rounder still where the features are.
    ballish = co / size - np.array([0, 0.03, 0.10])
    ballish /= np.linalg.norm(ballish, axis=1, keepdims=True)
    w = np.clip((-n[:, 1] - 0.2) / 0.6, 0, 1)[:, None] * 0.35
    n = n * (1 - w) + ballish * w
    shade(ob, n / np.linalg.norm(n, axis=1, keepdims=True))
    ob.data.transform(Matrix.Translation(p.chin))
    p.faced(ob)
    for s in (-1, 1):
        if ears <= 0:
            break
        # Seen from the front an ear is a narrow leaf, its rim turned forward over a hollow.
        e = Field((-0.03, -0.04, -0.05), (0.03, 0.04, 0.05), 0.0015)
        e.add(egg((0, 0, 0.004), (0.0060, 0.0165, 0.0255), turn("x", -10)))
        e.add(egg((0, -0.005, -0.017), (0.0055, 0.0095, 0.0105)), 0.008)
        e.cut(egg((s * 0.0070, -0.001, 0.005), (0.0060, 0.0110, 0.0190), turn("x", -10)), 0.002)
        e.add(egg((s * 0.0010, -0.011, -0.003), (0.0045, 0.0045, 0.0070)), 0.004)
        ear = e.object("Ear", int(420 * p.fine))
        shade_from(ear, e, 1.0)
        m = turn("z", s * 25) * (ears * 0.94)
        ear.data.transform(Matrix([[*m[0], s * 0.0735], [*m[1], 0.018], [*m[2], 0.1065], [0, 0, 0, 1]]))
        ear.data.transform(Matrix.Scale(size, 4))
        ear.data.transform(Matrix.Translation(p.chin))
        p.faced(ear, plain=True, part=p.part())
    return f


# ---------------------------------------------------------------- hair

def scalp(p, thick=0.0050):
    """The egg the hair lies on, a little outside the head."""
    r = (np.array([0.0738, 0.0955, 0.0865]) + thick) * p.size
    return Skull(p.chin + vec(0, 0.014, 0.140) * p.size, r)


def cap(p, skull, window, nape=0.075, triangles=800, colour="hair"):
    """The hair close to the head: the skull less a window for the face (its middle above the chin, radii)."""
    c = p.chin
    f = Field(skull.c - skull.r - 0.02, skull.c + skull.r + 0.02, 0.003)
    f.add(egg(skull.c, skull.r))
    (wy, wz), radii = window
    f.cut(egg(c + vec(0, wy, wz) * p.size, vec(radii) * p.size), 0.004)
    f.keep(half(c + vec(0, 0.02, nape) * p.size, (0, -0.55, -1)), 0.01)
    ob = f.object("Cap", triangles)
    shade_from(ob, f)
    return p.flat(ob, colour, "Hair", 39)


def locks(p, skull, paths, thick=0.011, twist=10, seed=1, n=10, outs=None):
    """Locks along many paths, each (points, width); neighbours get different ink numbers."""
    rnd = random.Random(seed)
    for k, (points, width) in enumerate(paths):
        p.haired(lock("Lock", spline(points, n if p.fine >= 1 else max(6, int(n * 0.6))), width, thick, skull, k if p.strand is None else p.strand, rnd.uniform(-twist, twist), sides=6 if p.fine >= 1 else 4, out=outs[k] if outs else None),
                 part=40 + len(p.pieces["Hair"]) % 7)


def mop(p, skull, layers, sweep, seed, thick=0.011):
    """Short hair that falls from the crown all round. layers: (count, start, front end, rear end, lift, width)."""
    rnd = random.Random(seed)
    out = []
    for layer, (count, start, front, rear, lift, wide) in enumerate(layers):
        for i in range(count):
            a = -180 + 360 * (i + 0.5 * layer) / count + rnd.uniform(-5, 5)
            facing = (1 + math.cos(math.radians(a))) / 2
            side = abs(math.sin(math.radians(a)))
            end = rear + (front - rear) * facing ** 0.8 - 6 * side + rnd.uniform(-4, 5)
            s = sweep * facing + rnd.uniform(-4, 4)
            out.append(([skull.at(a - 10, start, lift * 0.4), skull.at(a - 2, start + (end - start) * 0.35, lift),
                         skull.at(a + s * 0.5, start + (end - start) * 0.72, lift * 0.95), skull.at(a + s, end, lift * 0.45)], wide * rnd.uniform(0.85, 1.1)))
    locks(p, skull, out, thick=thick, seed=seed)


def curtains(p, skull, seed, part=8, fall=(100, 112), lift=0.017, back=128):
    """Short hair parted in front: it falls open to both sides of the forehead, and straight down behind."""
    rnd = random.Random(seed)
    out = []
    for i in range(12):
        a = 78 + 204 * i / 11 + rnd.uniform(-4, 4)
        end = back - 14 * abs(math.cos(math.radians(a - 180))) * 0 + rnd.uniform(-5, 5) - (20 if a < 100 or a > 260 else 0)
        out.append(([skull.at(a, 14, 0.004), skull.at(a, 45, lift * 0.75), skull.at(a, 82, lift * 0.6), skull.at(a, end, 0.003)], 0.056))
    for sd in (-1, 1):
        for i, (at, down, reach) in enumerate(((80, 40, 104), (62, 32, 108), (44, 26, 106), (30, 22, 100))):
            j = rnd.uniform(-3, 3)
            out.append(([skull.at(part + sd * 2, 12 + i * 8, lift * 0.8), skull.at(part + sd * (at * 0.35) + j, down + 14, lift * 1.25), skull.at(part * 0.5 + sd * (at * 0.72 + 6) + j, 74, lift * 1.1),
                         skull.at(sd * (at + 14) + j, reach - 6, lift * 0.55), skull.at(sd * (at + 24) + j, reach + 4, lift * 0.30)], 0.046 * rnd.uniform(0.9, 1.1)))
    locks(p, skull, out, seed=seed, twist=14)


def swept(p, skull, window, seed):
    """An older man's hair, combed back from the forehead, short and flat at the sides."""
    rnd = random.Random(seed)
    sides, top = [], []
    for sd in (-1, 1):
        for i in range(6):
            a = sd * (80 + i * 18)
            sides.append(([skull.at(a - sd * 8, 56, -0.003), skull.at(a - sd * 4, 72, 0.002), skull.at(a + sd * 2, 90, 0.001), skull.at(a + sd * 9, 104 + i * 4, -0.004)], blunt(0.048, tip=0.5)))
    locks(p, skull, sides, thick=0.006, seed=seed, twist=4)
    for row, (n, wide, up) in enumerate(((7, 0.050, 0.009), (11, 0.038, 0.008))):
        for i in range(n):
            f = -1 + 2 * i / (n - 1)
            a = 76 * f + rnd.uniform(-2, 2)
            s = min(hairline(p, skull, window, a), 84) * (0.62 if row == 0 else 1.0) + rnd.uniform(-1, 1)
            top.append(([skull.at(a, s + 1.5, -0.005), skull.at(a + 2, s * 0.88, up * 0.45), skull.at(a * 1.05 + 4, s * 0.62, up), skull.at(a * 1.3 + 8, s * 0.34, up), skull.at(180 - (180 - abs(a * 1.6)) * 0.4 if a > 0 else 180 + (180 - abs(a * 1.6)) * 0.4, 40, up * 0.6),
                         skull.at(180 - a * 0.7, 72, 0.0)], blunt(wide, 0.8, 0.5)))
    locks(p, skull, top, thick=0.008, seed=seed + 1, twist=5, n=12)


def bob(p, skull, seed, part=16, lift=0.016, wave=0.007):
    """Hair to the jaw from a parting at the side, waved, its tips turned in; a sweep of it lies across the forehead."""
    rnd = random.Random(seed)
    c, k = p.chin, p.size
    out = []
    for layer, (n, up, low) in enumerate(((8, 0.55, 0.004), (8, 1.0, 0.036))):
        for sd in (-1, 1):
            for i in range(n):
                u = (i + 0.5 * layer) / (n - 0.5)
                a = 60 + 118 * u
                j = rnd.uniform(-3, 3)
                th = math.radians(a + 4)
                along = vec(math.cos(th) * sd, math.sin(th), 0)
                w = wave * (1 if (i + layer) % 2 else -1) * k

                def ring_at(z, r):
                    return c + vec(sd * math.sin(th) * (0.0835 + 0.010 * up) * r, 0.014 - math.cos(th) * (0.0985 + 0.010 * up) * r, z) * k
                end = low + rnd.uniform(-0.005, 0.005) + 0.012 * max(0, u - 0.5)
                out.append(([skull.at(part * (1 - u), 44 - 58 * u, 0.002), skull.at(sd * (a * 0.66 + j), 40, lift * up * 0.9), skull.at(sd * (a + j), 74, lift * up) + along * w,
                             ring_at(0.100, 1.03) - along * w, ring_at(0.060, 1.03) + along * w, ring_at(end, 0.90)], blunt(0.056 * k * rnd.uniform(0.94, 1.08), tip=0.74, at=0.86)))
    for i in range(5):
        d = 22 + 9.5 * i + rnd.uniform(-1.5, 1.5)
        out.append(([skull.at(part, d, 0.003), skull.at(part - 16, d + 11, lift * 0.95), skull.at(-26, d + 23, lift * 1.05), skull.at(-54, d + 33, lift * 0.95), skull.at(-80, d + 45, lift * 0.75)], blunt(0.040 * k, tip=0.30)))
    for i in range(4):
        d = 24 + 9 * i + rnd.uniform(-1.5, 1.5)
        out.append(([skull.at(part, d, 0.003), skull.at(part + 14, d + 9, lift * 0.95), skull.at(46, d + 23, lift * 1.05), skull.at(68, d + 36, lift * 0.95), skull.at(86, d + 49, lift * 0.75)], blunt(0.038 * k, tip=0.30)))
    locks(p, skull, out, thick=0.011, seed=seed, twist=12, n=13)


def fringe(p, skull, seed, n=9, wide=52, end=94, lift=0.010):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = -wide + 2 * wide * i / (n - 1) + rnd.uniform(-2, 2)
        out.append(([skull.at(a * 0.9, 18, 0.005), skull.at(a * 0.95, 46, lift), skull.at(a, 74, lift), skull.at(a + rnd.uniform(-3, 3), end + rnd.uniform(-3, 2) - 4 * abs(a) / wide, lift * 0.5)], 0.030 * rnd.uniform(0.95, 1.15)))
    locks(p, skull, out, thick=0.008, seed=seed, twist=5)


def ring(name, points, r, voxel=0.0025, triangles=600):
    """A round band along a closed line: a ribbed neck, a hood's rim."""
    pts = [vec(q) for q in points]
    f = Field(np.min(pts, 0) - r - 0.01, np.max(pts, 0) + r + 0.01, voxel)
    f.add(tube(pts + pts[:1], [r] * (len(pts) + 1), 0.004))
    ob = f.object(name, triangles)
    return shade_from(ob, f)


# ---------------------------------------------------------------- arms, hands, clothes

def arm(f, neck, shoulder, elbow, wrist, radii, k=0.022, folds=True, ends=0.0, crook=None):
    """A sleeve joined to the trunk. radii: at the neck, the shoulder, the middle of the upper arm, the elbow, the middle
    of the forearm, the wrist. ends: how far before the wrist it stops, cut square, full over a knitted cuff.
    crook: how softly the two halves of a folded arm run into each other (a small number draws a line between them)."""
    s, e, w = vec(shoulder), vec(elbow), vec(wrist)
    f.add(tube([neck, s], radii[:2], 0.01), 0.03)
    if ends:
        radii = (*radii[:-1], max(radii[-1], radii[-2] * 0.99))
    if crook is None:
        f.add(tube([s, s + (e - s) * 0.5, e, e + (w - e) * 0.5, w], radii[1:], 0.02), k)
    else:
        f.add(tube([s, s + (e - s) * 0.5, e], radii[1:4], 0.02), k)
        f.add(tube([e, e + (w - e) * 0.5, w], radii[3:], 0.02), crook)
    if ends:
        # A ball's bite: its rim is where the sleeve ends, the hollow in it hides the top of the cuff.
        way, r, bite = unit(w - e), radii[-1], radii[-1] + 0.012
        f.cut(cone(w - way * (ends - math.sqrt(bite * bite - r * r)), w + way * 0.09, bite, bite), 0.002)
    if folds:
        # Creases in the crook of the elbow and across the upper arm.
        inner = unit((s + w) / 2 - e) if np.linalg.norm((s + w) / 2 - e) > 0.02 else vec(0, -1, 0)
        out = unit(np.cross(e - s, w - e)) if np.linalg.norm(np.cross(e - s, w - e)) > 1e-4 else vec(1, 0, 0)
        r = radii[3]
        for d1, d2, wide, deep in ((0.10, 0.0, 0.009, 0.0075), (-0.02, 0.035, 0.009, 0.0065), (0.20, 0.0, 0.010, 0.0050)):
            up = unit(s - e)
            fore = unit(w - e)
            c = e + up * (d1 if d1 > 0 else 0) * 0.55 + fore * (d2 + (0.03 if d1 < 0 else 0))
            f.press([c + out * r * 0.95 + inner * r * 0.10, c + inner * r * 0.98 - up * 0.012, c - out * r * 0.95 + inner * r * 0.10], wide, deep)


def cuff(p, wrist, way, r, colour, long=0.05, part=None):
    way = unit(way)
    f = Field(vec(wrist) - 0.09, vec(wrist) + 0.09, 0.0025)
    f.add(cone(wrist - way * (long - 0.02), wrist + way * 0.03, r + 0.0010, r))
    f.keep(half(wrist + way * 0.020, way), 0.002)
    f.keep(half(wrist - way * (long - 0.02), -way), 0.002)
    ob = f.object("Cuff", 300)
    shade_from(ob, f)
    return p.flat(ob, colour, part=part)


def give_hand(p, wrist, fingers, palm, side, arm_from, colour="skin", **kw):
    ob, f = hand_object("Hand", wrist, fingers, palm, side, wrist_from=arm_from, **kw)
    p.flat(ob, colour)
    return f


def collar(p, chest, neck, radii, colour, spread=0.046, drop=0.050, stand=0.020, meet=0.009, lift=0.0035):
    """A shirt collar: the edge round the neck, and the leaves folded down over the garment, their points in front."""
    c = vec(neck)
    rx, ry = radii
    for sd in (-1, 1):
        top = spline([c + vec(sd * meet, -ry * 1.04, stand * 0.35), c + vec(sd * rx * 0.72, -ry * 0.66, stand * 0.62), c + vec(sd * rx, ry * 0.05, stand * 0.95),
                      c + vec(sd * rx * 0.72, ry * 0.72, stand * 1.3), c + vec(0, ry, stand * 1.4)], 19)
        low = spline([c + vec(sd * spread, -ry - 0.030, -drop), c + vec(sd * (rx + 0.018), -ry * 0.62 - 0.012, -drop * 0.52), c + vec(sd * (rx + 0.024), ry * 0.05, -drop * 0.24),
                      c + vec(sd * (rx * 0.72 + 0.016), ry * 0.72 + 0.014, -drop * 0.10), c + vec(0, ry + 0.017, -drop * 0.05)], 19)
        low, out = cling(chest, low, lift, 3.0)
        p.flat(leaf("Collar", chest, top, low, 0.0034, lift + 0.0015, 9), colour)


def tie(p, chest, top, low, colour, wide=0.036):
    """A knot under the collar and the blade down the chest."""
    y = float(np.nan_to_num(chest.front(0.0, top - 0.030)))
    k = Field((-0.04, y - 0.05, top - 0.06), (0.04, y + 0.04, top + 0.03), 0.0016)
    k.add(loft([(-0.032, 0.0085, 0.0085, 0.010), (-0.018, 0.0120, 0.0115, 0.010), (0.0, 0.0155, 0.0125, 0.010), (0.010, 0.0160, 0.0095, 0.010)], square=2.6, round_ends=0.004)
          .moved((0, y - 0.004, top)))
    ob = k.object("Knot", 260)
    shade_from(ob, k)
    p.flat(ob, colour)
    zs = np.linspace(top - 0.030, low, 16)
    ys = chest.front(np.zeros_like(zs), zs) - 0.0045
    ws = np.interp(zs, [low, low + 0.034, top - 0.030], [0.001, wide, 0.010])
    ob = strip("Tie", np.c_[-ws, ys, zs], np.c_[ws, ys, zs], 0.005, np.tile([0, -1, 0], (len(zs), 1)))
    p.flat(shade(ob, None, 40), colour)


def button(p, chest, x, z, colour, r=0.0052, lift=0.0):
    y = float(chest.front(x, z)) - lift
    f = Field((x - 0.012, y - 0.012, z - 0.012), (x + 0.012, y + 0.012, z + 0.012), 0.0012)
    f.add(egg((x, y, z), (r, 0.0030, r)))
    ob = f.object("Button", 60)
    shade_from(ob, f)
    p.flat(ob, colour, part=30)


def legs(p, top, colour, waist=(0.15, 0.10, 0.10), apart=0.088, foot=0.095, knee=0.060, hem=0.056, hip=0.080, triangles=1500, stride=0.0):
    """Trousers from the waist to the ankles. stride: how far the right foot is ahead of the hips, and the left behind."""
    f = Field((-0.26, -0.20 - stride, 0.05), (0.26, 0.20 + stride, top + 0.02), 0.006)
    f.add(loft([(top - 0.16, waist[0] * 1.10, waist[1] * 1.02, waist[2] * 1.18), (top - 0.08, waist[0] * 1.08, waist[1] * 1.03, waist[2] * 1.12), (top, *waist)], square=2.3))
    for sd in (-1, 1):
        # The leg in front bends at the knee, the one behind is stretched.
        ahead = sd * stride * (0.95 if sd < 0 else 0.35)
        f.add(tube([(sd * apart * 0.92, 0.0, top - 0.14), (sd * apart, -0.008 + ahead, 0.48), (sd * apart * 1.02, 0.012 + sd * stride, foot - 0.01)], [hip, knee, hem], 0.02), 0.018)
        f.press([(sd * (apart + 0.05), -0.03 + ahead, 0.52), (sd * apart, -0.075 + ahead, 0.50), (sd * (apart - 0.05), -0.03 + ahead, 0.525)], 0.012, 0.007)
    f.cut(half((0, 0, foot - 0.005), (0, 0, 1)), 0.0)
    ob = f.object("Trousers", triangles)
    shade_from(ob, f)
    return p.flat(ob, colour)


def shoes(p, colour, sole, apart=0.090, scale=1.0, stride=0.0):
    for sd in (-1, 1):
        f = Field((-0.07, -0.22, 0.0), (0.07, 0.10, 0.13), 0.004)
        f.add(loft([(0.012, 0.043, 0.155, 0.075, 0, 0.0), (0.045, 0.043, 0.145, 0.070, 0, 0.0), (0.075, 0.038, 0.080, 0.066, 0, 0.004), (0.110, 0.036, 0.040, 0.050, 0, 0.012)], square=2.3, round_ends=0.012))
        ob = f.object("Shoe", 260)
        shade_from(ob, f)
        m = Matrix.Translation((sd * apart, sd * stride, 0.0)) @ Matrix.Rotation(math.radians(sd * 9), 4, 'Z') @ Matrix.Scale(scale, 4)
        ob.data.transform(m)
        p.flat(ob, colour)
        g = Field((-0.07, -0.22, -0.01), (0.07, 0.10, 0.04), 0.004)
        g.add(loft([(0.0, 0.046, 0.160, 0.080), (0.020, 0.046, 0.160, 0.080)], square=2.3, round_ends=0.004))
        ob = g.object("Sole", 120)
        shade_from(ob, g)
        ob.data.transform(m)
        p.flat(ob, sole)


# ---------------------------------------------------------------- the cast

def siwoo(p):
    """Hyung, the school trip money is due Monday."""
    c = 1.488
    head(p, (0, -0.012, c), jaw=1.0, chin=0.94, neck=0.047, size=1.04)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.080), (0.0655, 0.095, 0.100)))
    mop(p, skull, [(15, 26, 97, 128, 0.006, 0.060), (13, 12, 86, 104, 0.013, 0.057)], sweep=20, seed=4)

    s = Field((-0.36, -0.24, 0.94), (0.36, 0.24, 1.56), 0.0045)
    s.add(trunk("m", p.chin, low=-0.506))
    hold = {}
    for sd in (-1, 1):
        shoulder = vec(sd * 0.160, 0.012, c - 0.096)
        wrist = vec(sd * 0.176, -0.150, c - 0.262)
        elbow = bend(shoulder, wrist, 0.275, 0.238, (sd * 0.42, 0.30, -1))
        hold[sd] = (elbow, wrist)
        arm(s, (sd * 0.052, 0.020, c - 0.050), shoulder, elbow, wrist, (0.036, 0.0510, 0.0460, 0.0425, 0.0390, 0.0320))
    s.cut(cone((0, 0.012, c - 0.058), (0, 0.012, c + 0.05), 0.0610, 0.0640), 0.003)
    ob = s.object("Shirt", 4200)
    shade_from(ob, s, 1.6)
    p.drawn(ob, "shirt")
    bare = Field((-0.30, -0.24, 0.94), (0.30, 0.24, 1.56), 0.0045)
    bare.add(trunk("m", p.chin, low=-0.506))
    for sd in (-1, 1):
        bare.add(tube([(sd * 0.052, 0.020, c - 0.050), (sd * 0.160, 0.012, c - 0.096)], [0.036, 0.051], 0.01), 0.03)

    for sd in (-1, 1):
        elbow, wrist = hold[sd]
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0345, "shirt")
        give_hand(p, wrist + way * 0.018, (-sd, 0.10, 0.28), (0, 1, 0.05), "r" if sd < 0 else "l", elbow, scale=0.95, curl=(58, 82, 48), fan=3,
                  thumb=((0.55, -0.10, 0.80), (0.90, 0.15, 0.55), (0.80, 0.55, 0.10)))
        # The strap: from the bag over the shoulder, down the chest under the fist, back below the arm.
        ob = band("Strap", bare, [(sd * 0.092, 0.115, c - 0.10), (sd * 0.088, 0.060, c - 0.040), (sd * 0.090, 0.0, c - 0.030), (sd * 0.098, -0.060, c - 0.070), (sd * 0.108, -0.10, c - 0.14),
                                  (sd * 0.118, -0.10, c - 0.23), (sd * 0.132, -0.09, c - 0.31), (sd * 0.155, -0.02, c - 0.38), (sd * 0.150, 0.06, c - 0.42)], 0.040, 0.010, 0.001, 34)
        p.flat(ob, "strap")
        ob = band("StrapEdge", bare, [(sd * 0.098, -0.060, c - 0.070), (sd * 0.108, -0.10, c - 0.14), (sd * 0.118, -0.10, c - 0.23), (sd * 0.132, -0.09, c - 0.31)], 0.012, 0.0035, 0.0105, 20)
        p.flat(ob, "bag")
    bag = Field((-0.22, 0.05, 0.98), (0.22, 0.36, 1.52), 0.006)
    bag.add(brick((0, 0.205, c - 0.245), (0.320, 0.17, 0.43), 0.06))
    ob = bag.object("Bag", 500)
    shade_from(ob, bag)
    p.flat(ob, "bag")

    collar(p, bare, (0, 0.012, c - 0.034), (0.057, 0.055), "shirt")
    tie(p, bare, c - 0.040, 1.03, "tie")
    legs(p, 0.990, "trousers", waist=(0.146, 0.094, 0.090))
    belt = Field((-0.2, -0.15, 0.94), (0.2, 0.15, 1.02), 0.004)
    belt.add(loft([(0.965, 0.1510, 0.0985, 0.0940), (1.000, 0.1495, 0.0970, 0.0925)], square=2.25))
    ob = belt.object("Belt", 300)
    shade_from(ob, belt)
    p.flat(ob, "belt")
    p.flat(patch("Buckle", belt, (-0.020, 0.968, 0.020, 0.997), 0.004), "buckle")
    shoes(p, "shoes", "sole")


def mom(p):
    """Did you eat? Take something with you."""
    c = 1.338
    head(p, (0, -0.014, c), jaw=0.94, chin=0.88, neck=0.0435, size=1.0)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.084), (0.0625, 0.095, 0.098)), nape=0.05)
    bob(p, skull, seed=6)

    b = Field((-0.24, -0.22, c - 0.48), (0.24, 0.22, c + 0.02), 0.0045)
    b.add(trunk("f", p.chin, low=-0.45))
    ob = b.object("Blouse", 1100)
    shade_from(ob, b)
    p.drawn(ob, "blouse")

    f = Field((-0.36, -0.28, c - 0.62), (0.36, 0.24, c + 0.02), 0.0045)
    f.add(trunk("f", p.chin, wide=0.014, low=-0.585))
    f.cut(trunk("f", p.chin, wide=0.005, low=-0.64), 0.002)
    f.cut(cone((0, 0.008, c - 0.075), (0, 0.008, c + 0.05), 0.058, 0.060), 0.004)
    edge = [(0.058, 0.03), (0.055, -0.045), (0.036, -0.17), (0.026, -0.29), (0.040, -0.64)]
    f.cut(prism([(x, c + z) for x, z in edge] + [(-x, c + z) for x, z in edge[::-1]], -0.30, 0.0), 0.003)
    shell = Field((-0.36, -0.28, c - 0.62), (0.36, 0.24, c + 0.02), 0.0045)
    shell.add(trunk("f", p.chin, wide=0.014, low=-0.585))
    hands = {}
    for sd in (-1, 1):
        shoulder = vec(sd * 0.144, 0.012, c - 0.106)
        wrist = vec(sd * 0.082, -0.168, c - 0.415)
        elbow = bend(shoulder, wrist, 0.255, 0.225, (sd * 0.8, 0.45, -0.25))
        hands[sd] = (elbow, wrist)
        arm(f, (sd * 0.062, 0.018, c - 0.066), shoulder, elbow, wrist, (0.028, 0.0470, 0.0450, 0.0420, 0.0385, 0.0330), ends=0.030)
        shell.add(tube([(sd * 0.062, 0.018, c - 0.066), shoulder], [0.028, 0.047], 0.01), 0.03)
    ob = f.object("Cardigan", 4200)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "cardigan", on=shell)
    collar(p, shell, (0, 0.008, c - 0.034), (0.050, 0.049), "blouse", spread=0.040, drop=0.040, stand=0.012, meet=0.006)
    for sd in (-1, 1):
        # A band along the front edges, wide enough to cover them.
        run = [(sd * (x + 0.007), -0.16, c + z) for x, z in edge[1:-1]] + [(sd * (edge[-1][0] * 0.72 + edge[-2][0] * 0.28 + 0.007), -0.13, c - 0.550)]
        p.flat(band("Band", shell, run, 0.024, 0.0045, -0.001, 26), "rib")
        if sd > 0:
            for x, y, z in run[1:-1]:
                button(p, shell, x + 0.001, z - 0.02, "button", 0.0065, 0.0045)
    for sd, (elbow, wrist) in hands.items():
        way = unit(wrist - elbow)
        cuff(p, wrist - way * 0.004, way, 0.0320, "rib", long=0.082)
    for sd, dy in ((1, 0.012), (-1, -0.014)):
        elbow, wrist = hands[sd]
        way = unit(wrist - elbow)
        at = wrist + way * 0.014 + vec(0, dy, 0.004 * -sd)
        give_hand(p, at, (-sd * 0.92, -0.10, -0.36), (0, 1, -0.10), "r" if sd < 0 else "l", elbow, scale=0.88, slim=0.92, curl=(20, 26, 14), fan=2,
                  thumb=((0.72, 0.05, 0.66), (0.92, 0.10, 0.30), (0.98, 0.10, 0.05)), triangles=900)

    s = Field((-0.27, -0.24, 0.26), (0.27, 0.24, c - 0.42), 0.006)
    s.add(loft([(0.29, 0.205, 0.165, 0.165), (0.50, 0.196, 0.152, 0.152), (0.70, 0.178, 0.122, 0.135), (c - 0.44, 0.150, 0.094, 0.104)], square=2.1, round_ends=0.006))
    for i, x in enumerate((-0.13, -0.075, -0.02, 0.035, 0.09, 0.145)):
        s.press([(x * 0.75, -0.13, 0.78), (x, -0.15, 0.55), (x * 1.25, -0.165, 0.25)], 0.014, 0.010)
    ob = s.object("Skirt", 900)
    shade_from(ob, s)
    p.flat(ob, "skirt")
    for sd in (-1, 1):
        l = Field((sd * 0.075 - 0.07, -0.08, 0.03), (sd * 0.075 + 0.07, 0.09, 0.36), 0.005)
        l.add(tube([(sd * 0.075, 0.0, 0.34), (sd * 0.075, 0.010, 0.22), (sd * 0.075, 0.012, 0.06)], [0.044, 0.046, 0.030], 0.02))
        ob = l.object("Shin", 160)
        shade_from(ob, l)
        p.flat(ob, "skin")
    shoes(p, "slippers", "sole", apart=0.075, scale=0.88)


def oh(p):
    """Han Doyun! Shift lead, starting Monday."""
    c = 1.462
    head(p, (0, -0.016, c), jaw=1.13, chin=1.18, neck=0.0560, size=1.20)
    skull = scalp(p, 0.0045)
    cap(p, skull, ((-0.103, 0.088), (0.0668, 0.095, 0.101)), nape=0.08)
    mop(p, skull, [(16, 24, 82, 114, 0.004, 0.056), (14, 8, 73, 97, 0.009, 0.052)], sweep=30, seed=9, thick=0.009)

    f = Field((-0.42, -0.36, c - 0.64), (0.42, 0.26, c + 0.03), 0.0048)
    f.add(trunk("m", p.chin, wide=0.016, low=-0.60, belly=0.040))
    body = Field((-0.30, -0.32, c - 0.64), (0.30, 0.26, c + 0.03), 0.0048)
    body.add(trunk("m", p.chin, wide=0.016, low=-0.60, belly=0.040))
    pose = {-1: (vec(-0.172, 0.010, c - 0.100), vec(-0.176, -0.232, c - 0.268), (-0.42, 0.15, -1.0)), 1: (vec(0.172, 0.010, c - 0.100), vec(0.196, -0.228, c - 0.395), (0.42, 0.62, -0.6))}
    hold = {}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.285, 0.245, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.056, 0.018, c - 0.052)
        arm(f, n, shoulder, elbow, wrist, (0.040, 0.0520, 0.0470, 0.0440, 0.0420, 0.0385), ends=0.028)
        body.add(tube([n, shoulder], [0.040, 0.052], 0.01), 0.03)
    vee = [(0.052, c + 0.03), (0.040, c - 0.050), (0.0, c - 0.128), (-0.040, c - 0.050), (-0.052, c + 0.03)]
    for g in (f, body):
        g.cut(cone((0, 0.010, c - 0.062), (0, 0.010, c + 0.05), 0.0690, 0.0720), 0.003)
    f.cut(prism(vee, -0.30, 0.0), 0.002)
    ob = f.object("Jacket", 4600)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "jacket", on=body)
    inner = Field((-0.13, -0.24, c - 0.18), (0.13, 0.16, c + 0.02), 0.004)
    inner.add(trunk("m", p.chin, wide=0.003, low=-0.17, belly=0.034))
    ob = inner.object("Inner", 420)
    shade_from(ob, inner)
    p.flat(ob, "inner")
    for z in (c - 0.066, c - 0.100):
        button(p, inner, 0.0, z, "zip", 0.0045)
    collar(p, body, (0, 0.010, c - 0.040), (0.0715, 0.0690), "trim", spread=0.067, drop=0.064, stand=0.020, meet=0.030, lift=0.0065)
    for sd in (-1, 1):
        ob = band("Tape", body, [(sd * 0.012, -0.16, c - 0.262), (sd * 0.07, -0.15, c - 0.262), (sd * 0.13, -0.11, c - 0.262), (sd * 0.172, -0.03, c - 0.262)], 0.030, 0.0022, 0.0006, 16)
        p.flat(ob, "stripe", part=31)
        x0, x1 = sorted((sd * 0.050, sd * 0.120))
        p.flat(patch("Pocket", body, (x0, c - 0.232, x1, c - 0.150), 0.0030), "jacket")
        p.flat(patch("Flap", body, (x0 - 0.003, c - 0.168, x1 + 0.003, c - 0.140), 0.0050), "trim")
    p.flat(patch("Tag", body, (-0.114, c - 0.134, -0.056, c - 0.114), 0.0030, 0.0005), "tag")
    p.flat(patch("TagName", body, (-0.104, c - 0.1275, -0.066, c - 0.1205), 0.0008, 0.0036, grid=4), "tagink", part=33)
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0395, "trim", long=0.082)
    tilt = turn("x", 14) @ turn("y", 7)
    at = vec(0.070, -0.236, c - 0.352)
    for name, off, size, colour in (("Board", (0, 0, 0), (0.228, 0.0070, 0.310), "board"), ("Paper", (0.0, 0.0062, 0.006), (0.208, 0.0040, 0.296), "paper"), ("Clip", (0, -0.002, 0.146), (0.074, 0.016, 0.024), "clip")):
        g = brick((0, 0, 0), size, min(size[1] * 0.45, 0.003))
        q = Field(np.array(g.lo) - 0.006, np.array(g.hi) + 0.006, 0.0018)
        q.add(g)
        ob = q.object(name, 220)
        shade(ob, None, 40)
        ob.data.transform(Matrix([[*tilt[r], float((at + tilt @ vec(off))[r])] for r in range(3)] + [[0, 0, 0, 1]]))
        p.flat(ob, colour)
    # Thumbs up, and the board held at its edge.
    elbow, wrist = hold[-1]
    give_hand(p, wrist + unit(wrist - elbow) * 0.018, (0.30, -0.95, 0.10), (0.95, 0.30, 0.0), "r", elbow, scale=1.02, slim=1.10, curl=(78, 92, 60), fan=1, stub=0.80,
              thumb=((0.42, 0.05, 0.90), (0.10, -0.04, 1.0), (-0.06, -0.10, 1.0)))
    elbow, wrist = hold[1]
    give_hand(p, wrist + unit(wrist - elbow) * 0.018, (-0.93, -0.16, 0.33), (0, 0.95, 0.25), "l", elbow, scale=1.02, slim=1.10, curl=(8, 14, 10), fan=6,
              thumb=((0.45, 0.50, 0.72), (0.70, 0.55, 0.45), (0.85, 0.45, 0.20)))
    legs(p, 0.92, "trousers", waist=(0.160, 0.122, 0.105), hip=0.088, knee=0.066, hem=0.062)
    shoes(p, "shoes", "sole", scale=1.02)


def drink(p, foot, r=0.029, tall=0.118):
    """A can as they stand in the machine: a light oval on the front, and a stripe under it that shows below the fingers."""
    f = Field((-0.045, -0.045, -0.01), (0.045, 0.045, tall + 0.01), 0.0022)
    f.add(loft([(0.0, r * 0.90, r * 0.90, r * 0.90), (0.007, r, r, r), (tall - 0.018, r, r, r), (tall - 0.005, r * 0.89, r * 0.89, r * 0.89), (tall, r * 0.89, r * 0.89, r * 0.89)]))
    top = Field((-0.045, -0.045, tall - 0.012), (0.045, 0.045, tall + 0.01), 0.0016)
    top.add(loft([(tall - 0.004, r * 0.95, r * 0.95, r * 0.95), (tall + 0.0015, r * 0.95, r * 0.95, r * 0.95)]))
    top.cut(loft([(tall - 0.001, r * 0.80, r * 0.80, r * 0.80), (tall + 0.004, r * 0.80, r * 0.80, r * 0.80)]))
    label = Field((-0.045, -0.045, -0.01), (0.045, 0.0, tall + 0.01), 0.0016)
    label.add(cone((0, 0, -0.1), (0, 0, tall + 0.1), r + 0.0009, r + 0.0009))
    label.keep(egg((0, -r, tall * 0.56), (r * 0.62, 0.012, tall * 0.25)))
    stripe = Field((-0.045, -0.045, 0.0), (0.045, 0.045, 0.03), 0.0016)
    stripe.add(loft([(0.0105, r + 0.0009, r + 0.0009, r + 0.0009), (0.0195, r + 0.0009, r + 0.0009, r + 0.0009)]))
    for name, field, colour, triangles in (("Can", f, "can", 420), ("CanTop", top, "buckle", 200), ("CanLabel", label, "label", 160), ("CanStripe", stripe, "label", 200)):
        ob = field.object(name, triangles)
        shade_from(ob, field)
        ob.data.transform(Matrix.Translation(foot))
        p.flat(ob, colour)


def taemin(p):
    """Can I ask you something weird?"""
    c = 1.532
    head(p, (0, -0.012, c), jaw=0.98, chin=0.98, neck=0.050, size=1.03)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.088), (0.0650, 0.095, 0.104)))
    curtains(p, skull, seed=5)

    f = Field((-0.36, -0.26, 0.90), (0.36, 0.24, c + 0.04), 0.0046)
    f.add(trunk("m", p.chin, low=-0.520, wide=0.004))
    body = Field((-0.30, -0.24, 0.96), (0.30, 0.24, c + 0.04), 0.0046)
    body.add(trunk("m", p.chin, low=-0.520, wide=0.004))
    pose = {-1: (vec(-0.166, 0.012, c - 0.098), vec(-0.226, -0.060, c - 0.600), (-0.3, 1, 0)), 1: (vec(0.166, 0.010, c - 0.098), vec(0.138, -0.160, c - 0.282), (0.40, 0.42, -0.90))}
    hold = {}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.290, 0.250, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.054, 0.018, c - 0.050)
        arm(f, n, shoulder, elbow, wrist, (0.037, 0.0520, 0.0480, 0.0440, 0.0400, 0.0335))
        body.add(tube([n, shoulder], [0.037, 0.052], 0.01), 0.03)
    f.cut(cone((0, 0.012, c - 0.060), (0, 0.012, c + 0.05), 0.0640, 0.0670), 0.003)
    f.cut(prism([(0.050, c + 0.03), (0.034, c - 0.050), (0.0, c - 0.104), (-0.034, c - 0.050), (-0.050, c + 0.03)], -0.30, 0.0), 0.002)
    ob = f.object("Shirt", 4600)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "shirt", on=body)
    skin = Field((-0.10, -0.20, c - 0.15), (0.10, 0.12, c + 0.0), 0.004)
    skin.add(trunk("m", p.chin, low=-0.140, wide=-0.004))
    ob = skin.object("Throat", 300)
    shade_from(ob, skin)
    p.flat(ob, "skin")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0350, "shirt")
        if sd < 0:
            give_hand(p, wrist + way * 0.018, way + vec(0.05, -0.05, 0), (0.75, 0.55, 0), "r", elbow, curl=(18, 26, 16), fan=3)
        else:
            # Round a can from the machine: the palm at its side, the fingers across its front.
            ahead, inward, at = unit((-0.40, -0.915, 0.0)), unit((-0.915, 0.40, 0.0)), wrist + way * 0.018
            give_hand(p, at, ahead, inward, "l", elbow, curl=(46, 60, 42), fan=1, thumb=((0.62, 0.46, 0.64), (0.74, 0.66, 0.16), (0.52, 0.85, 0.02)))
            drink(p, at + ahead * 0.074 + inward * 0.0395 + vec(0, 0, -0.054))
    collar(p, body, (0, 0.012, c - 0.036), (0.060, 0.058), "shirt", spread=0.050, drop=0.052, meet=0.016)
    for sd in (-1, 1):
        ob = band("Lanyard", body, [(sd * 0.066, 0.02, c - 0.044), (sd * 0.064, -0.045, c - 0.062), (sd * 0.050, -0.09, c - 0.13), (sd * 0.026, -0.11, c - 0.22), (sd * 0.004, -0.11, c - 0.292)], 0.0125, 0.0022, lambda t: -0.0015 + 0.0060 * min(max((t - 0.30) / 0.15, 0), 1), 24)
        p.flat(ob, "lanyard", part=32)
    p.flat(patch("Card", body, (-0.029, c - 0.390, 0.029, c - 0.302), 0.0032, 0.003, grid=5), "card")
    p.flat(patch("CardPhoto", body, (-0.020, c - 0.348, 0.000, c - 0.318), 0.0012, 0.0062, grid=4), "photo")
    for k in range(3):
        p.flat(patch("CardLine", body, (-0.020, c - 0.362 - k * 0.0095, 0.020 - k * 0.007, c - 0.3580 - k * 0.0095), 0.0010, 0.0062, grid=4), "cardink", part=33)
    p.flat(patch("CardHook", body, (-0.007, c - 0.304, 0.007, c - 0.288), 0.0040, 0.0040, grid=4), "buckle")
    legs(p, 1.022, "trousers", waist=(0.148, 0.096, 0.092))
    belt = Field((-0.2, -0.15, 0.97), (0.2, 0.15, 1.06), 0.004)
    belt.add(loft([(0.998, 0.1530, 0.1005, 0.0960), (1.032, 0.1515, 0.0990, 0.0945)], square=2.25))
    ob = belt.object("Belt", 300)
    shade_from(ob, belt)
    p.flat(ob, "belt")
    p.flat(patch("Buckle", belt, (-0.020, 1.001, 0.020, 1.029), 0.004), "buckle")
    shoes(p, "shoes", "sole")


def arin_upper(p, c, pose):
    """Arin above the hips, her chin at `c`: her head, the long hair, the sweater with its arms. pose: for the right arm
    (-1) and the left (1) the shoulder, the wrist, the way the elbow points, and how long its two halves are. Returns
    each arm's elbow and wrist."""
    head(p, (0, -0.030, c), jaw=0.90, chin=0.84, neck=0.0420, size=1.01, ears=0)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.080), (0.0640, 0.095, 0.098)), nape=0.02)
    chin, k = p.chin, p.size
    rnd = random.Random(8)
    # The long hair: a mass down her back, locks over it, and on the side without the phone locks down her front.
    back = Field((-0.16, -0.02, c - 0.36), (0.16, 0.24, c + 0.20), 0.005)
    back.add(loft([(c - 0.330, 0.070, 0.016, 0.018, 0, 0.128), (c - 0.220, 0.104, 0.022, 0.026, 0, 0.128), (c - 0.090, 0.108, 0.026, 0.030, 0, 0.118), (c + 0.020, 0.092, 0.040, 0.040, 0, 0.066), (c + 0.120, 0.078, 0.060, 0.050, 0, 0.040)], square=2.2, round_ends=0.015))
    ob = back.object("Mass", 420)
    shade_from(ob, back)
    p.flat(ob, "hair", "Hair", 39)
    long = []
    for layer, up in enumerate((0.7, 1.05)):
        for sd in (-1, 1):
            for i in range(6):
                u = (i + 0.45 * layer) / 5.5
                a = 62 + 114 * u
                j = rnd.uniform(-3, 3)
                th = math.radians(a + 4)
                x, y = math.sin(th) * 0.090, 0.014 - math.cos(th) * 0.102
                pts = [skull.at(6 * (1 - u), 34 - 60 * u, 0.002), skull.at(sd * (a * 0.8 + j), 42, 0.011 * up), skull.at(sd * (a + j), 78, 0.012 * up), chin + vec(sd * x, y, 0.060) * k]
                if sd > 0 and u < 0.40:
                    w = 0.010 * (1 if i % 2 else -1)
                    pts += [chin + vec(0.086 + 0.012 * layer + 0.03 * u, -0.030 + 0.03 * u, -0.030), chin + vec(0.098 + w + 0.02 * u, -0.082, -0.115), chin + vec(0.086 - w + 0.03 * u, -0.112, -0.200), chin + vec(0.080 + 0.05 * u, -0.116, -0.262 + 0.03 * i)]
                else:
                    pts += [chin + vec(sd * x * 1.02, max(y, 0) + 0.040 + 0.05 * u, -0.045), chin + vec(sd * x * (1.12 - 0.1 * u), 0.128 + 0.040 * u, -0.150), chin + vec(sd * x * 0.92, 0.132 + 0.036 * u, -0.290 + rnd.uniform(-0.02, 0.03))]
                long.append((pts, blunt(0.054 * rnd.uniform(0.94, 1.06), tip=0.22, at=0.72)))
    locks(p, skull, long, thick=0.010, seed=8, twist=8, n=16)
    fringe(p, skull, seed=2)

    f = Field((-0.50, -0.42, c - 0.56), (0.32, 0.26, c + 0.08), 0.0050)
    f.add(trunk("f", p.chin + vec(0, 0.018, 0), wide=0.013, low=-0.520))
    body = Field((-0.28, -0.24, c - 0.56), (0.28, 0.26, c + 0.06), 0.0048)
    body.add(trunk("f", p.chin + vec(0, 0.018, 0), wide=0.013, low=-0.520))
    hold = {}
    for sd, (shoulder, wrist, pole, halves) in pose.items():
        elbow = bend(shoulder, wrist, *halves, pole)
        hold[sd] = (elbow, wrist)
        arm(f, (sd * 0.050, 0.018, c - 0.056), shoulder, elbow, wrist, (0.032, 0.0490, 0.0470, 0.0440, 0.0410, 0.0350), ends=0.030)
        body.add(tube([(sd * 0.050, 0.018, c - 0.056), shoulder], [0.032, 0.049], 0.01), 0.03)
    ob = f.object("Sweater", 4600)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "sweater", on=body)
    p.flat(ring("Neck", [(math.sin(a) * 0.054, 0.004 - math.cos(a) * 0.052, c - 0.030 - 0.012 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0085, triangles=420), "rib")
    hem = Field((-0.24, -0.2, c - 0.56), (0.24, 0.24, c - 0.44), 0.0045)
    hem.add(loft([(c - 0.530, 0.166, 0.106, 0.120, 0, 0.004), (c - 0.478, 0.1660, 0.108, 0.122, 0, 0.004)], square=2.25, round_ends=0.006))
    ob = hem.object("Hem", 360)
    shade_from(ob, hem)
    p.flat(ob, "rib")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0335, "rib", long=0.082)
    return hold


def arin_phone(p, at, axes):
    """Her phone: its glass looks along the first of the axes, its long side runs along the third."""
    g = brick((0, 0, 0), (0.0085, 0.071, 0.148), 0.003)
    q = Field(np.array(g.lo) - 0.006, np.array(g.hi) + 0.006, 0.0018)
    q.add(g)
    ob = q.object("Phone", 260)
    shade(ob, None, 40)
    ob.data.transform(Matrix([[*axes[r], float(at[r])] for r in range(3)] + [[0, 0, 0, 1]]))
    return p.flat(ob, "phone")


def arin(p):
    """I've got her. Hold her hand. I'm calling 119."""
    c = 0.822
    # The phone lies along her cheek, so its back is seen from in front.
    along = turn("z", 30)
    phone = vec(-0.108, -0.046, c + 0.052)
    up = along @ unit((0, -0.55, 0.83))
    hold = arin_upper(p, c, {-1: (vec(-0.146, 0.012, c - 0.100), phone - up * 0.088 + along @ vec(-0.014, 0.006, 0), (-0.55, -0.55, -0.9), (0.240, 0.236)),
                             1: (vec(0.146, 0.012, c - 0.106), vec(0.120, -0.285, c - 0.420), (0.9, 0.5, 0.15), (0.262, 0.228))})
    e, w = hold[-1]
    give_hand(p, w + unit(w - e) * 0.008, up, along @ vec(1, 0, 0), "r", e, scale=0.88, slim=0.88, curl=(34, 40, 26), fan=4, thumb=((0.60, 0.45, 0.66), (0.86, 0.40, 0.30), (0.94, 0.32, 0.05)), triangles=900)
    e, w = hold[1]
    give_hand(p, w + unit(w - e) * 0.016, (-0.10, -0.80, -0.58), (0, 0.58, -0.80), "l", e, scale=0.88, slim=0.88, curl=(14, 20, 12), fan=6, triangles=900)
    arin_phone(p, phone, along @ turn("x", 33.5))

    # On her knees, sitting on her heels.
    j = Field((-0.26, -0.44, 0.0), (0.26, 0.26, 0.40), 0.006)
    j.add(loft([(0.18, 0.165, 0.10, 0.125, 0, 0.03), (0.27, 0.166, 0.104, 0.122, 0, 0.02), (0.35, 0.150, 0.095, 0.108, 0, 0.01)], square=2.3, round_ends=0.02))
    for sd in (-1, 1):
        j.add(tube([(sd * 0.088, 0.02, 0.225), (sd * 0.110, -0.17, 0.190), (sd * 0.122, -0.335, 0.095)], [0.086, 0.076, 0.062], 0.02), 0.02)
        j.add(tube([(sd * 0.122, -0.330, 0.072), (sd * 0.112, -0.10, 0.066), (sd * 0.090, 0.16, 0.055)], [0.060, 0.055, 0.042], 0.02), 0.012)
        for t in (0.02, 0.05):
            j.press([(sd * 0.05, -0.02 - t, 0.29 - t), (sd * 0.11, -0.05 - t, 0.29 - t), (sd * 0.17, -0.02 - t, 0.25 - t)], 0.012, 0.008)
    ob = j.object("Jeans", 1500)
    shade_from(ob, j)
    p.flat(ob, "jeans")
    for sd in (-1, 1):
        s = Field((sd * 0.09 - 0.06, 0.10, 0.0), (sd * 0.09 + 0.06, 0.34, 0.10), 0.005)
        s.add(tube([(sd * 0.090, 0.15, 0.052), (sd * 0.082, 0.28, 0.036)], [0.038, 0.030], 0.01))
        ob = s.object("Sock", 160)
        shade_from(ob, s)
        p.flat(ob, "socks")


def arin_door(p):
    """Doyun! In the doorway, out of breath: one hand on the frame, the phone in the other, no coat."""
    # The sweater's drawing lies where she kneels (arin): she is made there and then lifted onto her feet.
    c, up = 0.822, 0.576
    hold = arin_upper(p, c, {-1: (vec(-0.146, 0.012, c - 0.098), vec(-0.335, -0.085, c - 0.190), (-0.55, 0.30, -1.0), (0.240, 0.232)),
                             1: (vec(0.146, 0.012, c - 0.106), vec(0.205, -0.150, c - 0.500), (0.55, 0.9, 0.1), (0.262, 0.228))})
    e, w = hold[-1]
    give_hand(p, w + unit(w - e) * 0.010, (-0.10, -0.22, 0.97), (-1, 0.05, 0), "r", e, scale=0.88, slim=0.88, curl=(10, 16, 10), fan=12, triangles=900)
    e, w = hold[1]
    ahead, inward = unit((-0.02, -0.52, -0.85)), unit((-1, 0.05, 0))
    inward = unit(inward - ahead * (inward @ ahead))
    at = w + unit(w - e) * 0.012
    give_hand(p, at, ahead, inward, "l", e, scale=0.88, slim=0.88, curl=(38, 46, 30), fan=3, thumb=((0.60, 0.45, 0.66), (0.86, 0.40, 0.30), (0.94, 0.32, 0.05)), triangles=900)
    arin_phone(p, at + ahead * 0.084 + inward * 0.018, np.stack([inward, np.cross(ahead, inward), ahead], axis=1))

    # She leans into the room from the hips.
    def lean(y, z):
        return y - 0.16 * max(z - 0.93, 0.0)
    for obs in p.pieces.values():
        for ob in obs:
            m = Matrix.Identity(4)
            m[2][3] = up
            ob.data.transform(m)
            _, co = corners(ob.data)
            co[:, 1] -= 0.16 * np.maximum(co[:, 2] - 0.93, 0.0)
            ob.data.vertices.foreach_set("co", co.ravel())
    for name in ("chin", "pivot"):
        x, y, z = getattr(p, name) + vec(0, 0, up)
        setattr(p, name, vec(x, lean(y, z), z))
    legs(p, 0.985, "jeans", waist=(0.138, 0.090, 0.096), apart=0.080, knee=0.058, hem=0.054, hip=0.077, stride=0.13)
    shoes(p, "socks", "phone", apart=0.086, scale=0.92, stride=0.13)


def mom_down(p):
    """
    On the kitchen floor, one hand on her chest. Built standing, with the floor behind her back (y = floor), then laid
    down with her head towards +Y; what the camera sees is her right side, from -X.
    """
    c, floor = 1.338, 0.112
    p.frame = 1
    head(p, (0, -0.014, c), jaw=0.94, chin=0.88, neck=0.0435, size=1.0)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.084), (0.0625, 0.095, 0.098)), nape=0.05)
    rnd = random.Random(3)
    # Swept off the forehead to both sides; what hung to the jaw has fallen to the floor round her head.
    top = []
    for i in range(5):
        d = 22 + 9.5 * i
        top.append(([skull.at(16, d, 0.003), skull.at(0, d + 9, 0.012), skull.at(-30, d + 20, 0.012), skull.at(-62, d + 30, 0.010), skull.at(-92, d + 38, 0.006)], blunt(0.042, tip=0.35)))
        top.append(([skull.at(16, d, 0.003), skull.at(30, d + 8, 0.012), skull.at(56, d + 20, 0.012), skull.at(80, d + 30, 0.010), skull.at(102, d + 38, 0.006)], blunt(0.042, tip=0.35)))
    locks(p, skull, top, thick=0.010, seed=3, twist=10)
    pool = Field((-0.19, floor - 0.05, c - 0.02), (0.19, floor + 0.01, c + 0.33), 0.004)
    for i in range(11):
        th = math.radians(-120 + 240 * i / 10 + rnd.uniform(-6, 6))
        r = rnd.uniform(0.088, 0.112)
        pool.add(egg((math.sin(th) * r * 0.62, floor - 0.012, skull.c[2] - 0.01 + math.cos(th) * r * 0.62), (0.052, 0.013, 0.052)), 0.02)
    pool.add(egg((0, floor - 0.018, skull.c[2] - 0.01), (0.085, 0.022, 0.085)), 0.02)
    ob = pool.object("Pool", 500)
    shade_from(ob, pool)
    p.flat(ob, "hair", "Hair", 39)
    fallen, outs = [], []
    for i in range(19):
        th = math.radians(-132 + 264 * i / 18 + rnd.uniform(-4, 4))       # 0 is the crown
        side = vec(math.sin(th), 0, math.cos(th))
        start = skull.c + vec(side[0] * 0.070, 0.030, side[2] * 0.074)
        reach = rnd.uniform(0.060, 0.085)
        curl = vec(side[2], 0, -side[0]) * (0.034 if i % 2 else -0.026)
        out = start + side * reach + curl
        fallen.append(([start, start + side * 0.022 + vec(0, 0.022, 0), vec(start[0] + side[0] * 0.045, floor - 0.022, start[2] + side[2] * 0.045), vec(out[0], floor - 0.010, out[2])], blunt(0.054, tip=0.40, at=0.7)))
        outs.append(np.array([unit(side * (1 - t) + vec(0, -1, 0) * (0.25 + t)) for t in np.linspace(0, 1, 10)]))
    locks(p, skull, fallen, thick=0.009, seed=4, twist=0, outs=outs)
    # Her head has rolled towards us.
    roll = turn("z", -26)
    at = p.chin + vec(0, 0.075, 0)
    m = Matrix([[*roll[r], float((at - roll @ at)[r])] for r in range(3)] + [[0, 0, 0, 1]])
    for ob in p.pieces["Face"] + p.pieces["Hair"][:1 + len(top)]:
        ob.data.transform(m)

    b = Field((-0.24, -0.22, c - 0.48), (0.24, 0.22, c + 0.02), 0.0045)
    b.add(trunk("f", p.chin, low=-0.45))
    b.keep(half((0, floor - 0.004, 0), (0, 1, 0)), 0.01)
    ob = b.object("Blouse", 1100)
    shade_from(ob, b)
    p.drawn(ob, "blouse")

    f = Field((-0.62, -0.28, c - 0.62), (0.36, 0.24, c + 0.02), 0.0048)
    f.add(trunk("f", p.chin, wide=0.014, low=-0.585))
    f.cut(trunk("f", p.chin, wide=0.005, low=-0.64), 0.002)
    f.cut(cone((0, 0.008, c - 0.075), (0, 0.008, c + 0.05), 0.058, 0.060), 0.004)
    # It has fallen open.
    edge = [(0.058, 0.03), (0.062, -0.045), (0.066, -0.17), (0.082, -0.29), (0.105, -0.64)]
    f.cut(prism([(x, c + z) for x, z in edge] + [(-x, c + z) for x, z in edge[::-1]], -0.30, 0.0), 0.003)
    shell = Field((-0.36, -0.28, c - 0.62), (0.36, 0.24, c + 0.02), 0.0045)
    shell.add(trunk("f", p.chin, wide=0.014, low=-0.585))
    # One arm thrown out over the floor towards us; the other beside her on the floor to the elbow, its hand on her chest.
    pose = {-1: (vec(-0.144, 0.030, c - 0.106), vec(-0.520, 0.079, c - 0.235), (0.1, 0.0, -1.0)), 1: (vec(0.144, 0.020, c - 0.106), vec(0.078, -0.134, c - 0.262), (0.45, 0.65, -0.75))}
    hold = {}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.255, 0.225, pole)
        hold[sd] = (elbow, wrist)
        arm(f, (sd * 0.062, 0.022, c - 0.066), shoulder, elbow, wrist, (0.028, 0.0470, 0.0450, 0.0420, 0.0385, 0.0330), ends=0.030, folds=sd < 0)
        shell.add(tube([(sd * 0.062, 0.018, c - 0.066), shoulder], [0.028, 0.047], 0.01), 0.03)
    f.keep(half((0, floor, 0), (0, 1, 0)), 0.004)
    ob = f.object("Cardigan", 4200)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "cardigan", on=shell)
    collar(p, shell, (0, 0.008, c - 0.034), (0.050, 0.049), "blouse", spread=0.040, drop=0.040, stand=0.012, meet=0.006)
    for sd in (-1, 1):
        # A band along the front edges, wide enough to cover them.
        run = [(sd * (x + 0.007), -0.16, c + z) for x, z in edge[1:-1]] + [(sd * (edge[-1][0] * 0.72 + edge[-2][0] * 0.28 + 0.007), -0.13, c - 0.550)]
        p.flat(band("Band", shell, run, 0.024, 0.0045, -0.001, 26), "rib")
        if sd > 0:
            for x, y, z in run[1:-1]:
                button(p, shell, x + 0.001, z - 0.02, "button", 0.0065, 0.0045)
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist - way * 0.004, way, 0.0320, "rib", long=0.082)
        if sd > 0:
            # Laid flat on the chest: from the wrist to the knuckles along what is under it.
            (knuckles,), (off,) = cling(b, [(-0.004, -0.13, c - 0.200)], 0.012)
            give_hand(p, wrist + way * 0.012, knuckles - wrist - way * 0.012, -off, "l", elbow, scale=0.88, slim=0.92, curl=(4, 16, 12), fan=5, triangles=900,
                      thumb=((0.66, 0.10, 0.74), (0.84, 0.14, 0.50), (0.90, 0.16, 0.36)))
        else:
            give_hand(p, wrist + way * 0.014, (-0.92, 0.14, 0.02), (0.14, -1, 0.10), "r", elbow, scale=0.88, slim=0.92, curl=(10, 16, 12), fan=6, triangles=900,
                      thumb=((0.74, 0.22, 0.62), (0.90, 0.24, 0.32), (0.93, 0.24, 0.18)))

    # Her knees have fallen to one side, towards us; the skirt lies over both and hangs to the floor behind them.
    box = (-0.46, -0.24, c - 1.10), (0.28, 0.24, c - 0.42)
    s = Field(*box, 0.0060)
    s.add(loft([(c - 0.60, 0.156, 0.098, 0.106), (c - 0.44, 0.146, 0.090, 0.100)], square=2.1, round_ends=0.01))
    legs_at = {-1: [(-0.075, 0.010, c - 0.55), (-0.292, 0.010, c - 0.800), (-0.120, 0.058, c - 1.110)], 1: [(0.070, 0.000, c - 0.55), (-0.196, -0.066, c - 0.865), (0.000, 0.040, c - 1.155)]}
    legs_at = {sd: [vec(q) for q in line] for sd, line in legs_at.items()}
    middle = [(legs_at[-1][i] + legs_at[1][i]) / 2 for i in range(3)]
    drape = [vec(0.03, 0.045, c - 0.58), vec(-0.170, 0.060, c - 0.850), vec(-0.020, 0.062, c - 1.130)]
    for (hip, knee, ankle), radii in ((legs_at[-1], (0.092, 0.078, 0.078, 0.082)), (legs_at[1], (0.092, 0.078, 0.078, 0.082)), (middle, (0.090, 0.082, 0.082, 0.086)), (drape, (0.080, 0.072, 0.078, 0.084))):
        s.add(tube([hip, knee, knee + (ankle - knee) * 0.4, ankle], radii, 0.03), 0.045)
    # Folds: over the thighs from the waist to the knees, and down from the knees through the hem.
    for line, wide, deep in (([(-0.03, -0.12, c - 0.50), (-0.12, -0.13, c - 0.64), (-0.21, -0.13, c - 0.76)], 0.016, 0.012), ([(0.06, -0.10, c - 0.52), (-0.03, -0.15, c - 0.70), (-0.13, -0.17, c - 0.85)], 0.016, 0.012),
                             ([(-0.290, -0.06, c - 0.87), (-0.235, -0.06, c - 0.96), (-0.150, -0.02, c - 1.10)], 0.013, 0.015), ([(-0.215, -0.12, c - 0.90), (-0.150, -0.10, c - 0.99), (-0.070, -0.04, c - 1.12)], 0.013, 0.016),
                             ([(-0.120, -0.14, c - 0.93), (-0.060, -0.12, c - 1.02), (0.000, -0.06, c - 1.13)], 0.013, 0.015)):
        s.press(cling(s, spline(line, 9))[0], wide, deep)
    s.keep(half((0, floor, 0), (0, 1, 0)), 0.006)
    # The hem: cut across the shins, and hollow for as far as one sees into it.
    shin = unit(middle[2] - middle[1])
    hem = middle[1] + (middle[2] - middle[1]) * 0.60
    inside = Field(*box, 0.0060)
    inside.d = s.d + np.float32(0.014)
    inside.keep(half(hem - shin * 0.06, -shin))
    s.cut(half(hem, -shin), 0.004)
    s.d = np.maximum(s.d, -inside.d)
    ob = s.object("Skirt", 2600)
    shade_from(ob, s)
    cloth = p.part()
    p.flat(ob, "skirt", part=cloth)
    # What the pull of the knees draws in the cloth: dark lines that run out at both ends.
    for wide, line in ((0.0085, [(-0.030, -0.12, c - 0.492), (-0.115, -0.13, c - 0.620), (-0.215, -0.13, c - 0.752)]), (0.0085, [(0.055, -0.12, c - 0.500), (-0.030, -0.15, c - 0.660), (-0.140, -0.17, c - 0.835)]),
                       (0.0065, [(0.108, -0.08, c - 0.560), (0.060, -0.12, c - 0.690), (-0.020, -0.15, c - 0.820)]), (0.0060, [(-0.262, -0.09, c - 0.880), (-0.215, -0.09, c - 0.950), (-0.170, -0.06, c - 1.020)]),
                       (0.0060, [(-0.170, -0.14, c - 0.925), (-0.120, -0.12, c - 0.990), (-0.078, -0.09, c - 1.055)])):
        ob = band("Crease", s, line, lambda t, w=wide: w * math.sin(math.pi * min(max(t, 0.02), 0.98)) ** 0.8, 0.0016, 0.0016, 22)
        p.flat(ob, "crease", part=cloth)
    for sd, (hip, knee, ankle) in legs_at.items():
        knee, ankle = vec(knee), vec(ankle)
        l = Field(np.minimum(knee, ankle) - 0.08, np.maximum(knee, ankle) + 0.10, 0.005)
        way = unit(ankle - knee)
        l.add(tube([knee + (ankle - knee) * 0.45, knee + (ankle - knee) * 0.7, ankle], [0.046, 0.041, 0.028], 0.02))
        ob = l.object("Shin", 200)
        shade_from(ob, l)
        p.flat(ob, "skin")
        # Socks: the heel, the arch, the ball, the toes turned a little outwards.
        foot = unit(way + vec(-0.75, -0.10, 0))
        k = Field(ankle - 0.19, ankle + 0.19, 0.0045)
        k.add(tube([ankle - way * 0.055, ankle - way * 0.01], [0.0375, 0.0350], 0.01))
        k.add(egg(ankle + foot * -0.012 + way * 0.018, (0.034, 0.034, 0.036)), 0.02)
        k.add(tube([ankle + way * 0.012, ankle + foot * 0.075 + way * 0.012, ankle + foot * 0.142 + way * 0.006], [0.032, 0.036, 0.021], 0.012), 0.02)
        k.cut(cone(ankle - way * 0.062, ankle - way * 0.12, 0.08, 0.08), 0.002)
        ob = k.object("Sock", 420)
        shade_from(ob, k)
        p.flat(ob, "blouse")
        if sd < 0:
            q = Field(ankle - 0.20, ankle + 0.20, 0.0045)
            q.add(tube([ankle + foot * 0.055 + way * 0.012, ankle + foot * 0.100 + way * 0.012, ankle + foot * 0.150 + way * 0.006], [0.0415, 0.0430, 0.0290], 0.01))
            q.cut(cone(ankle + foot * 0.052, ankle - foot * 0.06, 0.08, 0.08), 0.003)
            ob = q.object("Slipper", 260)
            shade_from(ob, q)
            p.flat(ob, "slippers")
    # The other slipper came off when she fell: a sole, and over its front half the upper, open towards the heel.
    lost = Matrix.Translation((-0.352, floor, c - 1.135)) @ Matrix.Rotation(math.radians(205), 4, 'Y')
    sole = Field((-0.07, -0.035, -0.15), (0.07, 0.01, 0.15), 0.0040)
    sole.add(tube([(0.0, -0.010, -0.095), (0.004, -0.010, 0.0), (0.0, -0.010, 0.088)], [0.040, 0.040, 0.046], 0.02))
    sole.keep(half((0, -0.016, 0), (0, -1, 0)), 0.003)
    sole.keep(half((0, 0.0, 0), (0, 1, 0)), 0.003)
    ob = sole.object("SlipperSole", 220)
    shade_from(ob, sole)
    ob.data.transform(lost)
    p.flat(ob, "sole")
    inside = Field((-0.07, -0.035, -0.15), (0.07, 0.01, 0.06), 0.0030)
    inside.add(tube([(0.0, -0.010, -0.093), (0.004, -0.010, 0.0), (0.0, -0.010, 0.05)], [0.033, 0.033, 0.036], 0.02))
    inside.keep(half((0, -0.0185, 0), (0, -1, 0)), 0.002)
    inside.keep(half((0, -0.010, 0), (0, 1, 0)), 0.002)
    ob = inside.object("SlipperLining", 160)
    shade_from(ob, inside)
    ob.data.transform(lost)
    p.flat(ob, "lining")
    upper = Field((-0.07, -0.07, -0.05), (0.07, 0.01, 0.16), 0.0040)
    upper.add(tube([(0.0, -0.018, 0.005), (0.0, -0.016, 0.086)], [0.047, 0.046], 0.01))
    upper.cut(tube([(0.0, -0.016, -0.05), (0.0, -0.016, 0.068)], [0.041, 0.036], 0.01), 0.002)
    upper.keep(half((0, -0.012, 0), (0, 1, 0)), 0.002)
    upper.keep(half((0, 0, 0.004), (0, 0.35, -1)), 0.002)
    ob = upper.object("SlipperUpper", 420)
    shade_from(ob, upper)
    ob.data.transform(lost)
    p.flat(ob, "slippers")
    # Head to +Y, face up, the floor at 0, the middle of her at the origin.
    lay = Matrix([[1, 0, 0, 0], [0, 0, 1, -(c - 0.36)], [0, -1, 0, floor], [0, 0, 0, 1]])
    for obs in p.pieces.values():
        for ob in obs:
            ob.data.transform(lay)
    p.pivot = vec(0, 0, 0)


def riders(p):
    """Three people on the night bus, seen from behind: a woman, an old man in a cap, a student with headphones."""
    out = []
    for name, build_one in (("a", rider_a), ("b", rider_b), ("c", rider_c)):
        q = Person("riders")
        q.fine = 0.35
        build_one(q)
        out.append(("Rider_" + name, q))
    p.several = out


def seated(p, kind, c, coat, trousers, wide=0.02, hood=False):
    """A trunk on a seat (its cushion at 0.47), the arms down to the lap, the thighs forward."""
    f = Field((-0.32, -0.34, 0.44), (0.32, 0.24, c + 0.03), 0.0055)
    f.add(trunk(kind, p.chin, wide=wide, low=0.50 - c))
    w = {"m": 0.168, "f": 0.146}[kind]
    for sd in (-1, 1):
        shoulder = vec(sd * w, 0.012, c - 0.105)
        wrist = vec(sd * 0.070, -0.265, 0.640)
        elbow = bend(shoulder, wrist, 0.275, 0.240, (sd * 0.8, 0.5, -0.4))
        arm(f, (sd * 0.055, 0.018, c - 0.056), shoulder, elbow, wrist, (0.036, 0.0540, 0.0510, 0.0480, 0.0440, 0.0380), folds=False)
    ob = f.object("Coat", 1300)
    shade_from(ob, f, 1.6)
    p.flat(ob, coat)
    lap = Field((-0.24, -0.62, 0.0), (0.24, 0.20, 0.68), 0.008)
    for sd in (-1, 1):
        lap.add(tube([(sd * 0.085, 0.04, 0.555), (sd * 0.095, -0.42, 0.540)], [0.085, 0.068], 0.02), 0.02)
        lap.add(tube([(sd * 0.095, -0.42, 0.520), (sd * 0.090, -0.40, 0.10)], [0.064, 0.050], 0.02), 0.02)
    ob = lap.object("Lap", 300)
    shade_from(ob, lap)
    p.flat(ob, trousers)
    return f


def rider_a(p):
    c = 1.085
    p.strand = 0
    head(p, (0, -0.010, c), jaw=0.9, chin=0.85, neck=0.043, ears=0)
    recolour(p, "skin_a")
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.080), (0.0640, 0.095, 0.098)), nape=0.02, colour="hair_a")
    rnd = random.Random(5)
    long = []
    for layer, up in enumerate((0.7, 1.1)):
        for i in range(13):
            a = 66 + 228 * (i + 0.5 * layer) / 13
            j = rnd.uniform(-4, 4)
            th = math.radians(a)
            side = vec(math.sin(th), -math.cos(th), 0)
            w = 0.008 * (1 if (i + layer) % 2 else -1)
            pts = [skull.at(a, 8, 0.003), skull.at(a + j, 42, 0.012 * up), skull.at(a + j, 80, 0.013 * up), p.chin + side * 0.094 + vec(w, 0.024, 0.050), p.chin + side * 0.088 + vec(-w, 0.056, -0.060),
                   p.chin + side * 0.080 + vec(w, 0.088, -0.170), p.chin + side * 0.062 + vec(-w, 0.094, -0.260 + rnd.uniform(-0.02, 0.02))]
            long.append((pts, blunt(0.056, tip=0.25, at=0.75)))
    locks(p, skull, long, thick=0.010, seed=5, twist=10, n=14)
    seated(p, "f", c, "coat_a", "skirt_a", wide=0.026)
    p.flat(ring("Scarf", [(math.sin(a) * 0.066, 0.012 - math.cos(a) * 0.066, c - 0.040 - 0.014 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.026, 0.004, 500), "scarf_a")


def rider_b(p):
    c = 1.100
    p.strand = 1
    head(p, (0, -0.026, c), jaw=1.05, chin=1.05, neck=0.055)
    recolour(p, "skin_b")
    skull = scalp(p, 0.003)
    cap(p, skull, ((-0.103, 0.088), (0.0668, 0.095, 0.101)), nape=0.08, colour="hair_b")
    mop(p, skull, [(16, 40, 90, 118, 0.003, 0.050)], sweep=10, seed=3, thick=0.007)
    # A flat cap.
    f = Field((-0.13, -0.20, c + 0.12), (0.13, 0.15, c + 0.27), 0.004)
    f.add(egg(skull.c + vec(0, -0.004, 0.030), (0.092, 0.120, 0.072)))
    f.keep(half((0, 0, c + 0.168), (0, 0.10, -1)), 0.012)
    f.add(egg((0, skull.c[1] - 0.105, c + 0.172), (0.066, 0.056, 0.010)), 0.012)
    ob = f.object("Cap", 700)
    shade_from(ob, f)
    p.flat(ob, "cap_b", "Hair")
    seated(p, "m", c, "coat_b", "trousers_b", wide=0.024)
    p.flat(ring("Collar", [(math.sin(a) * 0.068, 0.012 - math.cos(a) * 0.066, c - 0.036 + 0.010 * -math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[3:-3]], 0.013, 0.0035, 360), "trim_b")


def rider_c(p):
    c = 1.115
    p.strand = 2
    head(p, (0, -0.030, c), jaw=0.98, chin=0.96, neck=0.050)
    recolour(p, "skin_c")
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.080), (0.0655, 0.095, 0.100)), colour="hair_c")
    mop(p, skull, [(15, 26, 97, 126, 0.006, 0.060), (13, 12, 86, 106, 0.012, 0.057)], sweep=20, seed=7)
    # Headphones: a band over the crown, a cup on each ear.
    p.flat(ring("Phones", [skull.at(s * 90, d, 0.016) for s, d in [(-1, d) for d in range(88, 0, -11)] + [(1, d) for d in range(0, 89, 11)]] + [skull.at(90, 88, 0.013)], 0.0065, 0.0028, 420), "phones_c", "Hair")
    for sd in (-1, 1):
        g = Field((-0.05, -0.06, -0.06), (0.05, 0.06, 0.06), 0.003)
        g.add(egg((0, 0, 0), (0.020, 0.037, 0.043)))
        ob = g.object("Cup", 260)
        shade_from(ob, g)
        ob.data.transform(Matrix.Translation(p.chin + vec(sd * 0.093, 0.018, 0.108)))
        p.flat(ob, "phones_c", "Hair")
    seated(p, "m", c, "hoodie_c", "trousers_c", wide=0.018)
    h = Field((-0.16, -0.10, c - 0.20), (0.16, 0.22, c + 0.05), 0.0045)
    h.add(egg((0, 0.110, c - 0.075), (0.104, 0.046, 0.082), turn("x", -24)))
    h.add(tube([(-0.070, -0.030, c - 0.046), (-0.084, 0.045, c - 0.020), (0.0, 0.098, c - 0.006), (0.084, 0.045, c - 0.020), (0.070, -0.030, c - 0.046)], [0.016, 0.022, 0.024, 0.022, 0.016], 0.01), 0.02)
    ob = h.object("Hood", 700)
    shade_from(ob, h)
    p.flat(ob, "hoodie_c")


def recolour(p, colour):
    """Bare skin of another colour on all of the head so far (somebody who is only seen from behind)."""
    for ob in p.pieces["Face"]:
        wear(ob, cast.colour_uv(p.key, colour), 1)


PEOPLE = {"siwoo": siwoo, "mom": mom, "mom_down": mom_down, "oh": oh, "taemin": taemin, "arin": arin, "arin_door": arin_door, "riders": riders}


# ---------------------------------------------------------------- build, look, export

def build(key):
    p = Person(key)
    PEOPLE[key](p)
    root, parts = p.finish()
    bpy.context.view_layer.update()
    print("FIGURE", key, {n: sum(len(f.vertices) - 2 for f in ob.data.polygons) for n, ob in parts.items()}, "triangles")
    return p, root, parts


# Where the player looks along at each of them, and in which light.
STAND = {"siwoo": ((1.72, 0.10), "HOME", 1.72), "mom": ((1.42, 1.70), "HOME", 2.21), "oh": ((0.35, 1.32), "PLANT", 1.37), "taemin": ((-0.72, 1.26), "PLANT", 1.45),
         "arin": ((1.62, 0.20), "NIGHT", 1.63), "arin_door": ((1, 0), "HOME", 2.2)}


def preview(key, p, folder):
    import ink_preview as ink
    os.makedirs(folder, exist_ok=True)
    z = p.chin[2] + 0.10
    eye = 1.55
    look, light, far = STAND.get(key, ((0, 1), "HOME", 1.7))
    light = ink.seen(getattr(ink, light), look)
    shots = {
        "game": ((0, -far, eye), (0, 0, z), 56, (960, 1080)),
        "close": ((0, -0.95, z + 0.02), (0, 0, z - 0.02), 30, (960, 1080)),
        "turn": ((0.55, -0.80, z + 0.03), (0, 0, z - 0.02), 32, (960, 1080)),
        "whole": ((0, -3.2, 1.3), (0, 0, 0.9), 40, (640, 1080)),
    }
    if key == "mom_down":
        # From where the Story looks at her, under the lamp over the table.
        light = dict(ink.NIGHT, sun=(unit((-0.593, 1.067, 1.86)), *ink.NIGHT["sun"][1:]))
        shots = {
            "game": ((-1.17, -0.47, 1.42), (-0.10, -0.10, 0.05), 56, (1440, 1080)),
            "close": ((-0.75, 0.05, 0.95), (0, 0.22, 0.10), 40, (960, 1080)),
            "turn": ((-0.95, -0.75, 0.75), (-0.10, -0.42, 0.08), 44, (960, 1080)),
            "whole": ((-0.2, -0.05, 2.6), (0, -0.05, 0.0), 40, (960, 1080)),
        }
    if key == "riders":
        light = ink.seen(ink.NIGHT, (1, 0))
        for i, n in enumerate("abc"):
            bpy.data.objects["Rider_" + n].location.x = (i - 1) * 0.62
        shots = {
            "game": ((0.5, 1.9, 1.25), (0, 0, 1.0), 40, (960, 1080)),
            "close": ((0.35, 1.3, 1.45), (-0.05, 0, 1.1), 40, (960, 1080)),
            "turn": ((-0.5, 1.2, 1.35), (0.25, 0, 1.1), 40, (960, 1080)),
            "whole": ((0, -2.6, 1.2), (0, 0, 0.8), 40, (640, 1080)),
        }
        bpy.context.view_layer.update()
    made = []
    for name, (at, to, fov, size) in shots.items():
        shot = ink.Shot(at, to, fov, size, sun=light["sun"][0])
        made.append(shot.save(os.path.join(folder, "%s_%s.png" % (key, name)), light))
    ink.sheet(made[1:] if key == "mom_down" else made[:3], os.path.join(folder, "%s_sheet.png" % key), 3)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    key = argv[0]
    dcm.reset()
    p, root, parts = build(key)
    if "--preview" in argv:
        preview(key, p, argv[argv.index("--preview") + 1])
    if "--export" in argv:
        path = os.path.join(ART, "Models", "SM_St_P_%s.fbx" % key)
        dcm.export_fbx(path, root)
        print("EXPORTED", path)
