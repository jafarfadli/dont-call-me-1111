"""The people of the Story in 3D: Siwoo, Mom (standing, and on the kitchen floor), Manager Oh, Taemin, Arin, and three
passengers seen from behind on the bus.

    Blender -b --python story_figures.py -- siwoo [--preview DIR] [--back DIR] [--export]

Each is exported to Assets/_Game/Art/Story/Models/SM_St_P_<key>.fbx with the objects Body, Head (an empty at the top of
the neck), Head/Face and Head/Hair. The pictures they wear are drawn by ../story_faces.py (run it first).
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

    def drawn(self, ob, garment, group="Body", part=None, on=None, plain_back=False):
        """The garment's drawing, laid on from the front; plain where the cloth stands away from the field `on`
        (a sleeve in front of the chest), and behind with `plain_back` (else the buttons go right through him)."""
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
        if plain_back:
            n = np.empty(len(ob.data.polygons) * 3)
            ob.data.polygons.foreach_get("normal", n)
            uv[(n.reshape(-1, 3)[:, 1] > 0.12)[loop_faces(ob.data)]] = cast.colour_uv(self.key, g["colour"])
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
        head = None if self.look.get("headless") else dcm.group("Head", root, tuple(self.pivot))
        for name, obs in self.pieces.items():
            if not obs:
                continue
            mat = bpy.data.materials.new("M_St_P_%s_%s" % (self.key, name))
            mat["atlas"] = picture
            out[name] = ob = weld(name, obs, mat)
            if name in ("Body", "Screen", "Envelope", "Phone") or head is None:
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
    p.drawn(ob, "cardigan", on=shell, plain_back=True)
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
    p.drawn(ob, "shirt", on=body, plain_back=True)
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


def arin_upper(p, c, pose, sleeves=True):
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
        if sleeves:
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
    for sd, (elbow, wrist) in hold.items() if sleeves else ():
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
    c = 0.822

    def on_the_frame(e, w):
        give_hand(p, w + unit(w - e) * 0.010, (-0.10, -0.22, 0.97), (-1, 0.05, 0), "r", e, scale=0.88, slim=0.88, curl=(10, 16, 10), fan=12, triangles=900)
    arin_on_her_feet(p, c, (vec(-0.146, 0.012, c - 0.098), vec(-0.335, -0.085, c - 0.190), (-0.55, 0.30, -1.0), (0.240, 0.232)), on_the_frame, lean=0.16, stride=0.13)


def arin_out(p):
    """Under the string of bulbs, after waiting for a long time in the cold: one arm across her, holding the other."""
    c = 0.822

    def holding(e, w):
        ahead, inward = unit((0.93, 0.16, 0.10)), unit((0.10, 1, 0.05))
        inward = unit(inward - ahead * (inward @ ahead))
        give_hand(p, w + unit(w - e) * 0.010, ahead, inward, "r", e, scale=0.88, slim=0.88, curl=(26, 34, 22), fan=4, triangles=900)
    arin_on_her_feet(p, c, (vec(-0.146, 0.012, c - 0.106), vec(0.085, -0.178, c - 0.330), (-0.75, 0.15, -0.9), (0.262, 0.228)), holding, lean=0.03, stride=0.035)


def arin_on_her_feet(p, c, right, hand, lean, stride):
    """Arin standing, the phone in her left hand. right: her right arm, as arin_upper takes it; hand(elbow, wrist) gives it its
    hand; lean: how far she leans forward from the hips."""
    # The sweater's drawing lies where she kneels (arin): she is made there and then lifted onto her feet.
    up = 0.576
    hold = arin_upper(p, c, {-1: right, 1: (vec(0.146, 0.012, c - 0.106), vec(0.205, -0.150, c - 0.500), (0.55, 0.9, 0.1), (0.262, 0.228))})
    hand(*hold[-1])
    e, w = hold[1]
    ahead, inward = unit((-0.02, -0.52, -0.85)), unit((-1, 0.05, 0))
    inward = unit(inward - ahead * (inward @ ahead))
    at = w + unit(w - e) * 0.012
    give_hand(p, at, ahead, inward, "l", e, scale=0.88, slim=0.88, curl=(38, 46, 30), fan=3, thumb=((0.60, 0.45, 0.66), (0.86, 0.40, 0.30), (0.94, 0.32, 0.05)), triangles=900)
    arin_phone(p, at + ahead * 0.084 + inward * 0.018, np.stack([inward, np.cross(ahead, inward), ahead], axis=1))

    def leant(y, z):
        return y - lean * max(z - 0.93, 0.0)
    for obs in p.pieces.values():
        for ob in obs:
            m = Matrix.Identity(4)
            m[2][3] = up
            ob.data.transform(m)
            _, co = corners(ob.data)
            co[:, 1] -= lean * np.maximum(co[:, 2] - 0.93, 0.0)
            ob.data.vertices.foreach_set("co", co.ravel())
    for name in ("chin", "pivot"):
        x, y, z = getattr(p, name) + vec(0, 0, up)
        setattr(p, name, vec(x, leant(y, z), z))
    legs(p, 0.985, "jeans", waist=(0.138, 0.090, 0.096), apart=0.080, knee=0.058, hem=0.054, hip=0.077, stride=stride)
    shoes(p, "socks", "phone", apart=0.086, scale=0.92, stride=stride)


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


# ---------------------------------------------------------------- chapter 2

def piece(p, name, lo, hi, adds, colour, triangles=400, voxel=0.003, k=0.0, group="Body", part=None, cut=()):
    """Shapes melted into one piece of one colour."""
    f = Field(lo, hi, voxel)
    for q in adds:
        f.add(q, k)
    for q in cut:
        f.cut(q, 0.002)
    ob = f.object(name, triangles)
    shade_from(ob, f)
    p.flat(ob, colour, group, part)
    return ob


def block(p, name, at, size, colour, axes=None, r=0.003, triangles=220, group="Body", part=None, voxel=0.0018):
    """A box with rounded edges, turned by `axes` (its columns: where the box's own x, y, z point)."""
    g = brick((0, 0, 0), size, r)
    q = Field(np.array(g.lo) - 0.006, np.array(g.hi) + 0.006, voxel)
    q.add(g)
    ob = q.object(name, triangles)
    shade(ob, None, 40)
    a = np.eye(3) if axes is None else np.asarray(axes)
    ob.data.transform(Matrix([[*a[i], float(at[i])] for i in range(3)] + [[0, 0, 0, 1]]))
    p.flat(ob, colour, group, part)
    return ob


def facing(normal, up=(0, 0, 1)):
    """Axes of a flat thing: x its normal, z as near `up` as it goes."""
    x = unit(normal)
    z = vec(up) - x * (vec(up) @ x)
    z = unit(z)
    return np.stack([x, np.cross(z, x), z], axis=1)


def wire(p, name, points, r, colour, group="Hair", part=None, sides=5):
    """A thin round rod along a line (too thin for a field): the frames of glasses, a cord."""
    pts = np.asarray([vec(q) for q in points])
    n = len(pts)
    verts, faces = [], []
    ref = unit(np.cross(pts[1] - pts[0], (0.31, 0.77, 0.55)))
    for i in range(n):
        way = unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        ref = unit(ref - way * (ref @ way))
        other = np.cross(way, ref)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(tuple(pts[i] + (ref * math.cos(a) + other * math.sin(a)) * r))
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    shade(ob, None, 180)
    return p.flat(ob, colour, group, part)


def rigid(p, groups, matrix, pivot):
    """Turns the pieces of some groups about a point."""
    at = vec(pivot)
    m = Matrix([[*matrix[r], float((at - matrix @ at)[r])] for r in range(3)] + [[0, 0, 0, 1]])
    for g in groups:
        for ob in p.pieces.get(g, []):
            normals = np.empty(len(ob.data.loops) * 3)
            ob.data.corner_normals.foreach_get("vector", normals)
            ob.data.transform(m)
            ob.data.normals_split_custom_set((normals.reshape(-1, 3) @ np.asarray(matrix).T).tolist())


def lifted(p, obs, by):
    for ob in obs:
        m = Matrix.Identity(4)
        m[2][3] = by
        ob.data.transform(m)


def everything(p):
    return [ob for obs in p.pieces.values() for ob in obs]


def hayoung_year(p):
    """A year later, at work: another coat, one hand at her side, and the phone is only a phone."""
    hayoung(p, well=True)


def hayoung(p, well=False):
    """Three days in a motel room. Standing in its doorway, her coat held shut, her phone at her chest."""
    c = 1.385
    face = head(p, (0, -0.014, c), jaw=0.90, chin=0.85, neck=0.041, size=1.0, ears=0.9)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.082), (0.0630, 0.095, 0.096)), nape=0.035)
    chin = p.chin
    rnd = random.Random(21)
    # Drawn back to a low tie that has slipped: locks from the hairline over the head to the nape.
    tie = chin + vec(0.030, 0.104, 0.028)
    back = []
    for layer, up in enumerate((0.6, 1.0)):
        for i in range(15):
            a = 52 + 256 * (i + 0.5 * layer) / 15
            th = math.radians(a)
            j = rnd.uniform(-3, 3)
            sd = math.sin(th)
            start = skull.at(a * 0.45 if a < 180 else 360 - (360 - a) * 0.45, 34 - 8 * layer, 0.002)
            mid = skull.at(a + j, 60 + 10 * layer, 0.012 * up)
            low = skull.at(a + (180 - a) * 0.35 + j, 108, 0.014 * up)
            back.append(([start, mid, low, tie + vec(sd * 0.014, -0.004, 0.006 * layer)], blunt(0.050, tip=0.3, at=0.7)))
    # From a side parting over the forehead and back over the ears.
    for sd, lst in ((-1, ((24, 52), (38, 62), (52, 76))), (1, ((24, 50), (38, 60), (52, 74)))):
        for i, (d, low) in enumerate(lst):
            back.append(([skull.at(14, d - 4, 0.002), skull.at(sd * (20 + 14 * i) + 6, d + 6, 0.014), skull.at(sd * (52 + 10 * i), low, 0.012), skull.at(sd * (92 + 8 * i), low + 18, 0.010), skull.at(sd * 140, 100, 0.008), tie + vec(sd * 0.012, -0.010, 0.010)], blunt(0.040, tip=0.35)))
    locks(p, skull, back, thick=0.009, seed=21, twist=7, n=10)
    p.flat(ring("Tie", [tie + vec(0.040 + math.sin(a) * 0.012, -0.014 + math.cos(a) * 0.014, -0.022 + math.sin(a) * 0.004) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], 0.0055, 0.002, 140), "tie", "Hair")
    # Strands that came loose: down both cheeks, and one across the forehead to the glasses.
    loose = [
        ([skull.at(14, 20, 0.004), skull.at(-20, 46, 0.016), chin + vec(-0.052, -0.084, 0.140), chin + vec(-0.066, -0.076, 0.085), chin + vec(-0.060, -0.078, 0.040), chin + vec(-0.066, -0.070, -0.004)], blunt(0.0085, 0.8, 0.1, 0.4)),
        ([skull.at(-40, 34, 0.004), skull.at(-58, 56, 0.014), chin + vec(-0.074, -0.052, 0.110), chin + vec(-0.070, -0.060, 0.055), chin + vec(-0.080, -0.048, 0.005)], blunt(0.0070, 0.8, 0.1, 0.4)),
        ([skull.at(18, 20, 0.004), skull.at(42, 46, 0.015), chin + vec(0.064, -0.074, 0.130), chin + vec(0.070, -0.068, 0.070), chin + vec(0.058, -0.076, 0.030), chin + vec(0.064, -0.066, -0.006)], blunt(0.0090, 0.8, 0.1, 0.4)),
        ([skull.at(12, 18, 0.005), skull.at(0, 40, 0.016), chin + vec(-0.004, -0.096, 0.158), chin + vec(-0.020, -0.098, 0.128), chin + vec(-0.016, -0.100, 0.108)], blunt(0.0055, 0.8, 0.1, 0.4)),
        ([skull.at(20, 20, 0.004), skull.at(34, 42, 0.016), chin + vec(0.038, -0.092, 0.146), chin + vec(0.056, -0.084, 0.120)], blunt(0.0100, 0.8, 0.1, 0.4)),
    ]
    locks(p, skull, loose, thick=0.0024, seed=23, twist=6, n=12)
    # Thin round glasses, a little down her nose.
    eye_z = 0.099
    front = min(float(face.front(sd * 0.031, eye_z)) for sd in (-1, 1)) - 0.011
    for sd in (-1, 1):
        mid = chin + vec(sd * 0.0315, front, eye_z - 0.001)
        rim = [mid + vec(math.cos(a) * 0.0215, abs(math.cos(a)) * 0.003 * max(math.cos(a) * sd, 0), math.sin(a) * 0.0195) for a in np.linspace(0, 2 * math.pi, 33)]
        wire(p, "Rim", rim, 0.00085, "frame", part=45)
        wire(p, "Temple", [mid + vec(sd * 0.0215, 0.002, 0.005), chin + vec(sd * 0.068, -0.058, eye_z + 0.008), chin + vec(sd * 0.0765, 0.006, eye_z + 0.008), chin + vec(sd * 0.0750, 0.030, eye_z - 0.014)], 0.0009, "frame", part=45)
    wire(p, "Bridge", [chin + vec(-0.0100, front, eye_z + 0.006), chin + vec(0, front - 0.003, eye_z + 0.010), chin + vec(0.0100, front, eye_z + 0.006)], 0.0009, "frame", part=45)

    # The hoodie under the coat: its front, the ribbed neck, the hood lying on the coat's back.
    h = Field((-0.24, -0.22, c - 0.52), (0.24, 0.22, c + 0.02), 0.0045)
    h.add(trunk("f", p.chin, wide=0.008, low=-0.48))
    h.cut(cone((0, 0.006, c - 0.060), (0, 0.006, c + 0.05), 0.048, 0.052), 0.003)
    ob = h.object("Hoodie", 1100)
    shade_from(ob, h)
    p.drawn(ob, "hoodie")
    p.flat(ring("Neck", [(math.sin(a) * 0.052, 0.010 - math.cos(a) * 0.050, c - 0.026 - 0.018 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0095, triangles=420), "rib")
    piece(p, "Hood", (-0.19, -0.02, c - 0.17), (0.19, 0.21, c + 0.05),
          [egg((0, 0.112, c - 0.072), (0.110, 0.040, 0.066), turn("x", -22)), tube([(-0.070, -0.012, c - 0.040), (-0.084, 0.052, c - 0.026), (0.0, 0.096, c - 0.026), (0.084, 0.052, c - 0.026), (0.070, -0.012, c - 0.040)], [0.014, 0.022, 0.026, 0.022, 0.014], 0.01)],
          "hoodie", 600, 0.004, 0.02)

    # The coat: her shoulders are up, its skirt hangs open at the hem.
    skirt = loft([(c - 0.800, 0.196, 0.130, 0.140, 0, 0.012), (c - 0.680, 0.186, 0.122, 0.132, 0, 0.012), (c - 0.520, 0.174, 0.116, 0.128, 0, 0.012), (c - 0.430, 0.148, 0.108, 0.108, 0, 0.012)], square=2.2, round_ends=0.004)
    f = Field((-0.34, -0.30, c - 0.83), (0.34, 0.24, c + 0.04), 0.0048)
    shell = Field((-0.34, -0.30, c - 0.83), (0.34, 0.24, c + 0.04), 0.0048)
    for g in (f, shell):
        g.add(trunk("f", p.chin, wide=0.022, low=-0.50))
        g.add(skirt, 0.025)
    f.cut(cone((0, 0.010, c - 0.070), (0, 0.010, c + 0.06), 0.060, 0.064), 0.004)
    opening = [(0.066, c + 0.02), (0.040, c - 0.055), (0.012, c - 0.098), (0.001, c - 0.112)]
    f.cut(prism(opening + [(-x, z) for x, z in opening[::-1]], -0.30, 0.0), 0.003)
    f.cut(prism([(0.002, c - 0.60), (0.034, c - 0.84), (-0.048, c - 0.84)], -0.30, 0.0), 0.003)
    for sd in (-1, 1):
        for i, x in enumerate((0.060, 0.125)):
            f.press([(sd * x * 0.7, -0.13, c - 0.55), (sd * x, -0.140, c - 0.66), (sd * x * 1.18, -0.135, c - 0.81)], 0.012, 0.009 - i * 0.002)
    hold = {}
    pose = {-1: (vec(-0.142, 0.016, c - 0.086), vec(-0.082, -0.138, c - 0.150), (-0.80, 0.20, -0.85)),
            1: (vec(0.142, 0.016, c - 0.090), vec(0.124, -0.158, c - 0.285), (0.75, 0.35, -0.75))}
    if well:
        pose[-1] = (vec(-0.142, 0.014, c - 0.096), vec(-0.196, -0.040, c - 0.562), (-0.45, 0.85, 0.0))
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.262, 0.222, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.054, 0.020, c - 0.050)
        arm(f, n, shoulder, elbow, wrist, (0.034, 0.0520, 0.0500, 0.0460, 0.0430, 0.0370), ends=0.030, crook=0.006)
        shell.add(tube([n, shoulder], [0.034, 0.052], 0.01), 0.03)
    ob = f.object("Coat", 5200)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "coat", on=shell)
    collar(p, shell, (0, 0.010, c - 0.040), (0.062, 0.060), "coat", spread=0.052, drop=0.052, stand=0.022, meet=0.018, lift=0.005)
    # The tail, slipped forward over her left shoulder and lying on the coat.
    rest = cling(shell, [(0.082, -0.04, c - 0.035), (0.090, -0.10, c - 0.095), (0.084, -0.12, c - 0.165), (0.088, -0.12, c - 0.235)], 0.010)[0]
    tail = []
    for i, dx in enumerate((-0.014, -0.005, 0.004, 0.013, -0.001)):
        o = vec(dx, -0.002 * (i == 4) - 0.001 * i, 0)
        tail.append(([tie + o * 0.5, chin + vec(0.070, 0.070, -0.004) + o, rest[0] + o, rest[1] + o * 1.3, rest[2] + o * 1.1, rest[3] + o * 0.3 + vec(0, 0, 0.012 * i - 0.030)], blunt(0.022, tip=0.12, at=0.5)))
    locks(p, skull, tail, thick=0.008, seed=22, twist=14, n=12, outs=[np.tile((0.15, -1.0, 0.15), (12, 1))] * 5)
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist - way * 0.002, way, 0.0360, "lining", long=0.050)
        cuff(p, wrist + way * 0.014, way, 0.0290, "rib", long=0.050)

    e, w = hold[-1]
    if well:
        # Her right arm hangs, and the hand with it.
        give_hand(p, w + unit(w - e) * 0.016, (0.02, -0.16, -0.98), (0.93, -0.36, 0.05), "r", e, scale=0.88, slim=0.92, curl=(22, 32, 20), fan=3)
    else:
        # The right hand has the two edges of the collar bunched in it: a fist under her chin.
        way = unit((0.93, -0.06, 0.36))
        at = vec(-0.052, -0.138, c - 0.128)
        give_hand(p, at, way, (0.05, 1.0, -0.05), "r", w - (at - w) * 0.3, scale=0.88, slim=0.92, curl=(78, 100, 70), curls={"index": (66, 92, 64), "little": (84, 104, 74)}, fan=1,
                  thumb=((0.70, 0.62, 0.35), (0.86, 0.50, 0.02), (0.80, 0.40, -0.40)), triangles=1700, voxel=0.0013)
        grip = vec(0.004, -0.118, c - 0.122)
        for run in ([(0.052, -0.11, c - 0.082), (0.028, -0.12, c - 0.108), (0.006, -0.12, c - 0.124)], [(0.064, -0.11, c - 0.142), (0.034, -0.12, c - 0.134), (0.010, -0.12, c - 0.130)],
                    [(0.040, -0.12, c - 0.196), (0.020, -0.12, c - 0.162), (0.002, -0.12, c - 0.136)], [(-0.012, -0.12, c - 0.210), (-0.008, -0.12, c - 0.176), (-0.006, -0.12, c - 0.142)]):
            ob = band("Crease", shell, run, lambda t: 0.0045 * t ** 0.7, 0.0008, 0.0006, 14)
            p.flat(ob, "lining", part=71)
    for sd in (-1, 1):
        ob = band("Edge", shell, [(sd * 0.050, -0.09, c - 0.048), (sd * 0.028, -0.11, c - 0.086), (sd * 0.008, -0.12, c - 0.118)], 0.014, 0.004, 0.001, 14)
        p.flat(ob, "coat")

    # The phone: its glass looks up into her face, its back at us.
    glass = unit((-0.08, 0.86, 0.50))
    long = unit(vec(-0.22, -0.40, 0.89) - glass * (vec(-0.22, -0.40, 0.89) @ glass))
    across = np.cross(long, glass)
    if across[0] < 0:
        across = -across
    axes = np.stack([glass, across, long], axis=1)
    mid = vec(0.040, -0.180, c - 0.232)
    block(p, "Phone", mid, (0.0090, 0.072, 0.148), "phone", axes, r=0.004, part=46)
    p.pieces["Screen"] = []
    block(p, "Screen", mid + glass * 0.0048, (0.0012, 0.064, 0.136), "glow", axes, r=0.0005, group="Screen", part=47, voxel=0.0006, triangles=120)
    block(p, "Lens", mid - glass * 0.0048 + long * 0.052 - across * 0.016, (0.0016, 0.022, 0.026), "frame", axes, r=0.0007, part=48, voxel=0.0008, triangles=80)
    e, w = hold[1]
    x = unit((-0.93, 0.06, 0.36))
    x = unit(x - glass * (x @ glass))
    at = mid - glass * 0.0170 - x * 0.056 - long * 0.040
    give_hand(p, at, x, glass, "l", w, scale=0.87, slim=0.90, curl=(6, 24, 46), curls={"little": (18, 40, 52)}, fan=3,
              thumb=((0.20, 0.45, 0.87), (0.45, 0.75, 0.48), (0.80, 0.55, 0.20)), triangles=1700, voxel=0.0013)

    legs(p, c - 0.50, "jeans", waist=(0.128, 0.082, 0.092), apart=0.074, knee=0.056, hem=0.050, hip=0.072)
    shoes(p, "shoes", "sole", apart=0.076, scale=0.88)
    for sd in (-1, 1):
        for k in range(3):
            y = -0.066 - 0.016 * k
            z = 0.082 - 0.010 * k
            wire(p, "Lace", [(sd * 0.076 - 0.018 + sd * 0.004 * k, y + 0.006, z - 0.006), (sd * 0.077 + sd * 0.005 * k, y - 0.004, z + 0.003), (sd * 0.076 + 0.018 + sd * 0.006 * k, y + 0.006, z - 0.006)], 0.0022, "sole", group="Body", part=50)


def boy(p):
    """A delivery rider at a door, reading what to do off his phone."""
    c = 1.500
    head(p, (0, -0.016, c), jaw=0.93, chin=0.90, neck=0.046, size=1.02, ears=0)
    chin = p.chin
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.084), (0.0650, 0.095, 0.098)), nape=0.05)
    # A damp fringe squashed out from under the helmet.
    rnd = random.Random(31)
    fr = []
    for i in range(11):
        a = -46 + 9.2 * i + rnd.uniform(-3, 3)
        fr.append(([skull.at(a * 0.7, 56, -0.002), skull.at(a, 68, 0.007), skull.at(a + 12 + rnd.uniform(-4, 4), 77 + rnd.uniform(0, 6) + 5 * (abs(a) > 30), 0.009)], 0.020))
    for sd in (-1, 1):
        fr.append(([skull.at(sd * 56, 66, 0.000), skull.at(sd * 66, 82, 0.006), skull.at(sd * 64, 98, 0.005)], 0.018))
    locks(p, skull, fr, thick=0.005, seed=31, twist=10)

    # The open-face helmet.
    mid = chin + vec(0, 0.020, 0.140)
    radii = np.array([0.099, 0.125, 0.104])

    def dome(grow):
        return egg(mid + vec(0, 0, 0.004), tuple(radii + grow))
    shell_at = Skull(mid + vec(0, 0, 0.004), radii)
    wc, wr = chin + vec(0, -0.105, 0.072), np.array([0.078, 0.100, 0.104])
    f = Field(mid - 0.16, mid + 0.16, 0.0030)
    f.add(dome(0.0))
    f.cut(dome(-0.010), 0.002)
    f.cut(egg(wc, tuple(wr)), 0.003)
    f.keep(half(chin + vec(0, 0.02, 0.050), (0, -0.20, -1)), 0.008)
    ob = f.object("Helmet", 2800)
    shade_from(ob, f)
    p.flat(ob, "helmet", "Hair", 39)

    def inside(q):
        return np.linalg.norm((q - wc) / wr) < 1.0 and (q - chin - vec(0, 0.02, 0.050)) @ vec(0, -0.20, -1) < 0
    rim = []
    for q in np.linspace(math.radians(-32), math.radians(212), 60):
        t = 0.0
        while t < 100:
            at = shell_at.at(math.cos(q) * t * 1.0, 96 - math.sin(q) * t * 0.8)
            if not inside(at):
                break
            t += 0.5
        rim.append(shell_at.at(math.cos(q) * t, 96 - math.sin(q) * t * 0.8, -0.002))
    wire(p, "Rim", rim, 0.0046, "inside", part=41)
    # The visor, pushed up: a smoked shield lying over the brow of the shell.
    v = Field(mid - 0.17, mid + 0.17, 0.0026)
    v.add(dome(0.010))
    v.cut(dome(0.0035), 0.001)
    v.keep(egg(shell_at.at(0, 40), (0.098, 0.085, 0.030), turn("x", -40)), 0.002)
    ob = v.object("Visor", 800)
    shade_from(ob, v)
    p.flat(ob, "visor", "Hair", 42)
    wire(p, "Shine", [shell_at.at(a, 36 + abs(a) * 0.10, 0.0112) for a in np.linspace(-40, -16, 10)], 0.0009, "stripe", part=42)
    for sd in (-1, 1):
        at = shell_at.at(sd * 66, 60, 0.008)
        piece(p, "Pivot", at - 0.03, at + 0.03, [egg(at, (0.006, 0.011, 0.011))], "inside", 120, 0.0018, group="Hair", part=43)
        # The strap, from inside the shell down under the chin.
        side = [chin + vec(sd * 0.083, 0.012, 0.100), chin + vec(sd * 0.079, 0.000, 0.064), chin + vec(sd * 0.060, -0.026, 0.033), chin + vec(sd * 0.036, -0.050, 0.006), chin + vec(sd * 0.002, -0.066, -0.008)]
        run = spline(side, 14)
        ob = strip("Strap", run - vec(0, 0, 0.0055), run + vec(0, 0, 0.0055), 0.0026, np.tile(unit((0, -0.6, -0.8)), (len(run), 1)))
        shade(ob, None, 40)
        p.flat(ob, "strap", "Hair", 44)
    block(p, "Buckle", chin + vec(0.016, -0.068, -0.008), (0.017, 0.008, 0.014), "buckle", r=0.002, group="Hair", part=45)
    for a, d, w in ((-42, 26, 0.016), (-36, 31, 0.009), (56, 44, 0.012), (30, 16, 0.008), (-72, 84, 0.008)):
        at = shell_at.at(a, d, 0.0004)
        nrm = shell_at.out(at)
        along = unit(np.cross((0, 0.3, 1), nrm))
        wire(p, "Scuff", [at - along * w / 2 + nrm * 0.0002, at, at + along * w / 2], 0.0010, "scuff", part=39)
    # He reads with his head bent.
    rigid(p, ("Face", "Hair"), turn("x", 13) @ turn("y", 3), p.pivot)

    # The thin padded jacket.
    f = Field((-0.38, -0.34, c - 0.66), (0.38, 0.24, c + 0.04), 0.0048)
    body = Field((-0.30, -0.28, c - 0.66), (0.30, 0.24, c + 0.04), 0.0048)
    for g in (f, body):
        g.add(trunk("m", p.chin, wide=0.016, low=-0.575))
        g.cut(cone((0, 0.010, c - 0.058), (0, 0.010, c + 0.05), 0.060, 0.064), 0.003)
    hold = {}
    pose = {-1: (vec(-0.170, 0.012, c - 0.100), vec(-0.092, -0.205, c - 0.330), (-0.70, 0.45, -0.70)),
            1: (vec(0.170, 0.012, c - 0.100), vec(0.170, -0.150, c - 0.440), (0.60, 0.70, -0.20))}
    for sd, (shoulder, wrist, pole) in pose.items():
        elbow = bend(shoulder, wrist, 0.290, 0.252, pole)
        hold[sd] = (elbow, wrist)
        n = (sd * 0.056, 0.018, c - 0.048)
        arm(f, n, shoulder, elbow, wrist, (0.040, 0.0560, 0.0520, 0.0475, 0.0440, 0.0390), ends=0.028, crook=0.006)
        body.add(tube([n, shoulder], [0.040, 0.056], 0.01), 0.03)
    ob = f.object("Jacket", 5200)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "jacket", on=body)
    p.flat(ring("Collar", [(math.sin(a) * 0.063, 0.012 - math.cos(a) * 0.063, c - 0.040 - 0.012 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0135, 0.0028, 460), "trim")
    tee = Field((-0.08, -0.14, c - 0.10), (0.08, 0.10, c + 0.0), 0.003)
    tee.add(trunk("m", p.chin, low=-0.09, wide=-0.006))
    ob = tee.object("Tee", 200)
    shade_from(ob, tee)
    p.flat(ob, "tee")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0370, "trim", long=0.052)
        cuff(p, wrist - way * 0.078, way, 0.0475, "stripe", long=0.026)

    # The phone, in his bare hand.
    glass = unit((-0.06, 0.50, 0.86))
    long = unit(vec(0.12, -0.86, 0.50) - glass * (vec(0.12, -0.86, 0.50) @ glass))
    across = np.cross(long, glass)
    across = across if across[0] > 0 else -across
    axes = np.stack([glass, across, long], axis=1)
    pm = vec(-0.020, -0.238, c - 0.305)
    block(p, "Phone", pm, (0.0095, 0.072, 0.150), "phone", axes, r=0.004, part=46)
    block(p, "Screen", pm + glass * 0.0050, (0.0012, 0.064, 0.138), "screen", axes, r=0.0005, part=47, voxel=0.0006, triangles=120)
    block(p, "Lens", pm - glass * 0.0050 + long * 0.052 + across * 0.014, (0.0016, 0.024, 0.028), "strap", axes, r=0.0007, part=48, voxel=0.0008, triangles=80)
    e, w = hold[-1]
    x = unit((1.0, -0.04, 0.10))
    x = unit(x - glass * (x @ glass))
    at = pm - glass * 0.018 - x * 0.066 - long * 0.020
    give_hand(p, at, x, glass, "r", w, scale=0.95, curl=(6, 26, 46), curls={"little": (16, 40, 50)}, fan=3,
              thumb=((0.25, 0.50, 0.83), (0.55, 0.72, 0.42), (0.86, 0.46, 0.18)), triangles=1700, voxel=0.0013)
    # The other hand is still in its glove, and holds the one he has pulled off.
    e, w = hold[1]
    way = unit(w - e)
    at = w + way * 0.012
    down = unit((-0.20, -0.25, -0.95))
    give_hand(p, at, down, (-1.0, 0.15, 0.1), "l", e, scale=1.04, slim=1.14, curl=(42, 58, 38), fan=2, colour="glove", triangles=1500, voxel=0.0014,
              thumb=((0.66, 0.45, 0.60), (0.86, 0.40, 0.30), (0.94, 0.32, 0.05)))
    piece(p, "GloveCuff", at - 0.07, at + 0.07, [cone(at - way * 0.028, at + way * 0.016, 0.033, 0.029)], "glove", 300, 0.0025)
    grip = at + down * 0.070 + vec(-0.026, -0.006, 0)
    loose = [cone(grip + vec(0, 0, 0.020), grip + vec(-0.004, -0.004, -0.045), 0.020, 0.028), egg(grip + vec(-0.005, -0.004, -0.062), (0.016, 0.034, 0.030))]
    for i, dy in enumerate((-0.024, -0.008, 0.008, 0.023)):
        loose.append(tube([grip + vec(-0.005, dy * 0.8, -0.070), grip + vec(-0.006, dy, -0.118 + 0.006 * i)], [0.0095, 0.0072], 0.004))
    loose.append(tube([grip + vec(-0.004, -0.026, -0.052), grip + vec(-0.008, -0.050, -0.084)], [0.011, 0.008], 0.004))
    loose = [q.moved((0.020, -0.012, -0.012)) for q in loose]
    piece(p, "LooseGlove", grip - 0.18, grip + 0.10, loose, "grip", 900, 0.0022, 0.004, part=51)
    block(p, "Patch", grip + vec(-0.006, -0.018, -0.062), (0.008, 0.040, 0.024), "glove", turn("y", -6), part=52)

    # The insulated bag on its strap.
    bc = vec(-0.205, -0.030, c - 0.530)
    tilt = turn("z", -24)
    block(p, "Bag", bc, (0.150, 0.180, 0.180), "bag", tilt, r=0.024, triangles=600, voxel=0.0035, part=53)
    block(p, "BagLid", bc + vec(0, 0, 0.082), (0.158, 0.188, 0.046), "baglid", tilt, r=0.018, triangles=400, voxel=0.003, part=54)
    block(p, "BagPocket", bc + tilt @ vec(0, -0.094, -0.022), (0.110, 0.016, 0.088), "baglid", tilt, r=0.006, part=55)
    block(p, "BagTape", bc + tilt @ vec(0, -0.092, 0.040), (0.140, 0.006, 0.020), "stripe", tilt, r=0.002, part=56)
    for name, run in (("BagStrap", [(0.110, 0.05, c - 0.060), (0.118, -0.02, c - 0.048), (0.100, -0.09, c - 0.11), (0.040, -0.12, c - 0.22), (-0.040, -0.12, c - 0.32), (-0.110, -0.12, c - 0.41), (-0.165, -0.11, c - 0.455)]),):
        ob = band(name, body, run, 0.036, 0.006, 0.001, 34)
        p.flat(ob, "strap", part=57)
    block(p, "Slider", cling(body, [(0.040, -0.12, c - 0.22)], 0.009)[0][0], (0.046, 0.008, 0.030), "buckle", turn("y", -40), r=0.002, part=58)

    legs(p, c - 0.535, "joggers", waist=(0.145, 0.095, 0.092), apart=0.090, knee=0.064, hem=0.052, hip=0.082, foot=0.115)
    for sd in (-1, 1):
        cuff(p, vec(sd * 0.0918, 0.012, 0.100), (0, 0, -1), 0.047, "cuff", long=0.060)
    shoes(p, "shoes", "sole", scale=1.02)


def mom_seat(p):
    """Dressed to go out, on the edge of the bed, holding the phone as one holds something to pray over."""
    seat = 0.46
    # Built as high as she stands (her blouse's drawing lies there), then let down onto the seat.
    c = 1.338
    dz = 1.035 - c
    face = head(p, (0, -0.014, c), jaw=0.94, chin=0.88, neck=0.0435, size=1.0)
    skull = scalp(p)
    cap(p, skull, ((-0.103, 0.084), (0.0625, 0.095, 0.098)), nape=0.05)
    bob(p, skull, seed=6)
    for s in (-1, 1):
        at = p.chin + vec(s * 0.0775, 0.006, 0.078)
        piece(p, "Pearl", at - 0.02, at + 0.02, [ball(at, 0.0062)], "pearl", 80, 0.0015, group="Face", part=37)

    b = Field((-0.24, -0.22, c - 0.48), (0.24, 0.22, c + 0.02), 0.0045)
    b.add(trunk("f", p.chin, low=-0.45))
    ob = b.object("Blouse", 800)
    shade_from(ob, b)
    p.drawn(ob, "blouse")

    f = Field((-0.36, -0.30, c - 0.62), (0.36, 0.24, c + 0.02), 0.0045)
    f.add(trunk("f", p.chin, wide=0.022, low=-0.560))
    shell = Field((-0.36, -0.30, c - 0.62), (0.36, 0.24, c + 0.02), 0.0045)
    shell.add(trunk("f", p.chin, wide=0.022, low=-0.560))
    f.cut(cone((0, 0.008, c - 0.075), (0, 0.008, c + 0.05), 0.058, 0.062), 0.004)
    vee = [(0.064, c + 0.03), (0.044, c - 0.060), (0.0, c - 0.155), (-0.044, c - 0.060), (-0.064, c + 0.03)]
    f.cut(prism(vee, -0.30, 0.0), 0.003)
    hold = {}
    for sd in (-1, 1):
        shoulder = vec(sd * 0.146, 0.012, c - 0.104)
        wrist = vec(sd * 0.062, -0.168, c - 0.226)
        elbow = bend(shoulder, wrist, 0.255, 0.222, (sd * 0.55, 0.15, -1.0))
        hold[sd] = (elbow, wrist)
        arm(f, (sd * 0.062, 0.018, c - 0.066), shoulder, elbow, wrist, (0.030, 0.0500, 0.0485, 0.0455, 0.0420, 0.0360), ends=0.028, crook=0.006)
        shell.add(tube([(sd * 0.062, 0.018, c - 0.066), shoulder], [0.030, 0.050], 0.01), 0.03)
    ob = f.object("Coat", 4400)
    shade_from(ob, f, 1.6)
    p.drawn(ob, "coat", on=shell)
    collar(p, shell, (0, 0.008, c - 0.042), (0.064, 0.062), "trim", spread=0.074, drop=0.078, stand=0.022, meet=0.034, lift=0.007)
    # A soft scarf round her neck, its ends tucked into the coat.
    p.flat(ring("Scarf", [(math.sin(a) * 0.054, 0.012 - math.cos(a) * 0.055, c - 0.030 - 0.022 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0165, 0.0028, 560), "scarf")
    for sd in (-1, 1):
        ob = band("ScarfEnd", b, [(sd * 0.012, -0.08, c - 0.070), (sd * (-0.006), -0.10, c - 0.108), (sd * (-0.016), -0.11, c - 0.160)], lambda t: 0.038 - 0.012 * t, 0.006, 0.004 + 0.002 * sd, 14)
        p.flat(ob, "scarf")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0350, "trim", long=0.050)
        cuff(p, wrist + way * 0.012, way, 0.0285, "blouse", long=0.040)

    # The phone upright between her hands, its glass towards her.
    pm = vec(0.0, -0.192, c - 0.140)
    axes = facing((0.0, 0.93, 0.37))
    glass, long = axes[:, 0], axes[:, 2]
    block(p, "Phone", pm, (0.0095, 0.068, 0.142), "phone", axes, r=0.004, part=46)
    block(p, "Screen", pm + glass * 0.0050, (0.0012, 0.060, 0.130), "screen", axes, r=0.0005, part=47, voxel=0.0006, triangles=120)
    block(p, "Lens", pm - glass * 0.0050 + long * 0.048 + vec(0.012, 0, 0), (0.0016, 0.024, 0.026), "shoes", axes, r=0.0007, part=48, voxel=0.0008, triangles=80)
    for sd in (-1, 1):
        elbow, wrist = hold[sd]
        x = unit((-sd * 0.21, -0.02, 0.975))
        x = unit(x - glass * (x @ glass))
        # Both hands behind the phone as she sees it (towards us), their fingertips rising towards each other.
        at = pm - glass * (0.0150 + 0.002 * sd) + vec(sd * 0.047, 0, -0.098 + 0.005 * sd)
        palm = unit(glass * 0.85 + vec(-sd * 0.52, 0, 0))
        give_hand(p, at, x, palm, "r" if sd < 0 else "l", wrist, scale=0.86, slim=0.90, curl=(6, 14, 14), fan=0,
                  thumb=((0.55, 0.62, 0.56), (0.78, 0.55, 0.28), (0.95, 0.28, 0.05)), triangles=1700, voxel=0.0013)

    lifted(p, everything(p), dz)
    for name in ("chin", "pivot"):
        setattr(p, name, getattr(p, name) + vec(0, 0, dz))
    c = 1.035

    # The coat over her lap to the knees, the shins under it, and her shoes side by side.
    lap = Field((-0.28, -0.50, 0.28), (0.28, 0.20, seat + 0.26), 0.0055)
    lap.add(loft([(seat - 0.005, 0.166, 0.110, 0.115, 0, 0.010), (seat + 0.070, 0.162, 0.108, 0.112, 0, 0.010), (seat + 0.170, 0.130, 0.090, 0.095, 0, 0.012)], square=2.3, round_ends=0.02))
    for sd in (-1, 1):
        lap.add(tube([(sd * 0.082, 0.010, seat + 0.075), (sd * 0.066, -0.200, seat + 0.070), (sd * 0.054, -0.370, seat + 0.052)], [0.090, 0.074, 0.060], 0.02), 0.03)
        lap.add(tube([(sd * 0.056, -0.375, seat + 0.040), (sd * 0.056, -0.385, seat - 0.105)], [0.058, 0.056], 0.02), 0.02)
        lap.press([(sd * 0.02, -0.08, seat + 0.17), (sd * 0.09, -0.16, seat + 0.165), (sd * 0.15, -0.10, seat + 0.11)], 0.012, 0.008)
    lap.press([(0.0, -0.10, seat + 0.14), (0.0, -0.26, seat + 0.135), (0.0, -0.45, seat + 0.07), (0.0, -0.46, seat - 0.12)], 0.012, 0.022)
    lap.keep(half((0, 0, seat - 0.006), (0, -0.0, -1)) if False else half((0, 0, 0.345), (0, 0, -1)), 0.004)
    ob = lap.object("Lap", 2200)
    shade_from(ob, lap)
    p.flat(ob, "coat")
    for sd in (-1, 1):
        piece(p, "Shin", (sd * 0.055 - 0.07, -0.45, 0.04), (sd * 0.055 + 0.07, -0.32, 0.40),
              [tube([(sd * 0.052, -0.382, 0.375), (sd * 0.046, -0.390, 0.245), (sd * 0.042, -0.382, 0.070)], [0.042, 0.042, 0.027], 0.02)], "stocking", 300, 0.004)
        f = Field((-0.06, -0.14, -0.01), (0.06, 0.08, 0.10), 0.0030)
        f.add(loft([(0.006, 0.033, 0.105, 0.048, 0, 0.0), (0.030, 0.036, 0.100, 0.048, 0, 0.0), (0.050, 0.033, 0.068, 0.046, 0, 0.006), (0.066, 0.031, 0.020, 0.038, 0, 0.014)], square=2.3, round_ends=0.010))
        f.cut(egg((0, -0.012, 0.070), (0.022, 0.040, 0.020)), 0.003)
        ob = f.object("Shoe", 420)
        shade_from(ob, f)
        ob.data.transform(Matrix.Translation((sd * 0.044, -0.398, 0.0)) @ Matrix.Rotation(math.radians(sd * 5), 4, 'Z'))
        p.flat(ob, "shoes")
        block(p, "Heel", vec(sd * 0.0405, -0.362, 0.012), (0.046, 0.044, 0.024), "sole", r=0.005)

    # Her handbag, upright on her knees.
    at = vec(0.0, -0.318, seat + 0.208)
    bag = Field(at - 0.16, at + 0.16, 0.0035)
    bag.add(loft([(-0.078, 0.112, 0.044, 0.044), (-0.050, 0.116, 0.047, 0.047), (0.030, 0.100, 0.037, 0.037), (0.062, 0.092, 0.020, 0.020)], square=3.2, round_ends=0.012).moved(tuple(at)))
    ob = bag.object("Handbag", 1000)
    shade_from(ob, bag)
    p.flat(ob, "bag", part=60)
    block(p, "Frame", at + vec(0, 0, 0.062), (0.190, 0.046, 0.014), "bagtrim", r=0.005, part=61)
    block(p, "Clasp", at + vec(0, -0.018, 0.074), (0.026, 0.012, 0.016), "clasp", r=0.004, part=62)
    block(p, "Flap", at + vec(0, -0.040, 0.030), (0.130, 0.010, 0.046), "bagtrim", turn("x", -12), r=0.004, part=63)
    block(p, "FlapClasp", at + vec(0, -0.049, 0.012), (0.022, 0.008, 0.016), "clasp", r=0.003, part=64)
    for sd in (-1, 1):
        loop = [at + vec(-0.060, sd * 0.018, 0.064), at + vec(-0.046, sd * 0.052, 0.040 if sd < 0 else 0.075), at + vec(0.0, sd * 0.060, 0.026 if sd < 0 else 0.070),
                at + vec(0.046, sd * 0.052, 0.040 if sd < 0 else 0.075), at + vec(0.060, sd * 0.018, 0.064)]
        wire(p, "Handle", spline(loop, 24), 0.0052, "bagtrim", group="Body", part=65, sides=7)


def seat_coat(p, c, hold):
    """What she wears on the bench over the sweater."""
    # The long padded coat, open over the sweater, sewn across in puffs.
    f = Field((-0.40, -0.36, c - 0.58), (0.40, 0.28, c + 0.04), 0.0048)
    shell = Field((-0.34, -0.28, c - 0.58), (0.34, 0.28, c + 0.04), 0.0048)
    for g in (f, shell):
        g.add(trunk("f", p.chin + vec(0, 0.018, 0), wide=0.034, low=-0.530))
    f.add(egg((0, 0.070, c - 0.048), (0.120, 0.070, 0.040), turn("x", -20)), 0.02)
    f.cut(cone((0, 0.004, c - 0.070), (0, 0.004, c + 0.06), 0.070, 0.076), 0.004)
    gap = [(0.074, c + 0.04), (0.062, c - 0.100), (0.072, c - 0.260), (0.096, c - 0.60)]
    f.cut(prism(gap + [(-x, z) for x, z in gap[::-1]], -0.34, 0.0), 0.003)
    for sd, (elbow, wrist) in hold.items():
        shoulder = vec(sd * 0.146, 0.012, c - 0.098 - 0.002 * (sd > 0))
        arm(f, (sd * 0.060, 0.020, c - 0.060), shoulder, elbow, wrist, (0.040, 0.0560, 0.0550, 0.0515, 0.0480, 0.0400), ends=0.030, folds=False, crook=0.006)
    for z in (c - 0.215, c - 0.330, c - 0.440):
        f.press(cling(shell, [(-0.17, -0.03, z), (-0.13, -0.11, z - 0.004), (-0.07, -0.14, z - 0.008)])[0], 0.010, 0.010)
        f.press(cling(shell, [(0.17, -0.03, z), (0.13, -0.11, z - 0.004), (0.07, -0.14, z - 0.008)])[0], 0.010, 0.010)
    for sd, (elbow, wrist) in hold.items():
        for a, b in ((vec(sd * 0.146, 0.012, c - 0.098), elbow), (elbow, wrist)):
            for t in (0.35, 0.68):
                way = unit(b - a)
                u = unit(np.cross(way, (0, 0, 1)))
                v = np.cross(way, u)
                mid = a + (b - a) * t
                f.press([mid + (u * math.cos(q) + v * math.sin(q)) * 0.052 for q in np.linspace(0, 2 * math.pi, 13)], 0.007, 0.005)
    ob = f.object("Coat", 5200)
    shade_from(ob, f, 1.6)
    p.flat(ob, "coat")
    for sd in (-1, 1):
        edge = [(sd * (x + 0.008), -0.17, z) for x, z in gap[1:-1]] + [(sd * 0.094, -0.15, c - 0.50)]
        p.flat(band("Placket", shell, [(sd * 0.074, -0.06, c - 0.045)] + edge, 0.022, 0.006, -0.002, 26), "trim")
    for sd, (elbow, wrist) in hold.items():
        way = unit(wrist - elbow)
        cuff(p, wrist, way, 0.0390, "trim", long=0.052)
        cuff(p, wrist + way * 0.012, way, 0.0290, "rib", long=0.042)
    # Her scarf, loose: a soft ring and one end down the front.
    p.flat(ring("Scarf", [(math.sin(a) * 0.070, 0.006 - math.cos(a) * 0.074, c - 0.042 - 0.034 * math.cos(a) + 0.006 * math.sin(2 * a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], 0.0185, 0.003, 620), "scarf")
    for x0, x1, low, lift in ((-0.030, -0.050, c - 0.300, 0.010), (-0.052, -0.084, c - 0.235, 0.005)):
        ob = band("ScarfEnd", shell, [(x0, -0.13, c - 0.085), ((x0 + x1) / 2 - 0.006, -0.16, (c - 0.085 + low) / 2), (x1, -0.16, low)], lambda t: 0.034 + 0.016 * t, 0.007, lift, 20)
        p.flat(ob, "scarf")


def arin_table(p):
    """Across a table from him, her hands round a cup, in her sweater: she looks straight at him, and she is happy."""
    arin_seat(p, table=True)


def arin_seat(p, table=False):
    """On the bench outside the ward with a cup going cold, turned a little to whoever sits beside her."""
    seat = 0.44
    c, up = 0.822, 1.045 - 0.822
    cup = vec(0.006, -0.268, c - 0.318)
    hold = arin_upper(p, c, {-1: (vec(-0.146, 0.012, c - 0.098), cup + vec(-0.088, 0.066, 0.000), (-0.75, 0.55, -0.55), (0.250, 0.232)),
                             1: (vec(0.146, 0.012, c - 0.100), cup + vec(0.088, 0.066, -0.012), (0.75, 0.55, -0.55), (0.250, 0.232))}, sleeves=table)
    if not table:
        seat_coat(p, c, hold)
    # The cup from the machine.
    r = 0.031
    low, high = cup[2] - 0.052, cup[2] + 0.044
    q = Field(cup - 0.08, cup + 0.08, 0.0018)
    q.add(cone((cup[0], cup[1], low - 0.1), (cup[0], cup[1], high + 0.1), r * 0.78 - 0.02, r + 0.02))
    q.keep(half((0, 0, high), (0, 0, 1)), 0.001)
    q.keep(half((0, 0, low), (0, 0, -1)), 0.001)
    q.add(tube([(cup[0] + math.sin(a) * (r - 0.001), cup[1] + math.cos(a) * (r - 0.001), high) for a in np.linspace(0, 2 * math.pi, 25)], [0.0022] * 25), 0.002)
    q.cut(cone((cup[0], cup[1], high - 0.014), (cup[0], cup[1], high + 0.05), r - 0.006, r + 0.006), 0.001)
    ob = q.object("Cup", 800)
    shade_from(ob, q)
    p.flat(ob, "cup", part=60)
    piece(p, "Coffee", cup - 0.06, cup + 0.06, [loft([(high - 0.016, r - 0.004, r - 0.004, r - 0.004), (high - 0.011, r - 0.004, r - 0.004, r - 0.004)]).moved((cup[0], cup[1], 0))], "coffee", 120, 0.0012, part=61)
    if not table:
        q = Field(cup - 0.08, cup + 0.08, 0.0018)
        q.add(cone((cup[0], cup[1], low - 0.1), (cup[0], cup[1], high + 0.1), r * 0.78 - 0.019, r + 0.021))
        q.keep(half((0, 0, cup[2] + 0.016), (0, 0, 1)), 0.001)
        q.keep(half((0, 0, cup[2] - 0.024), (0, 0, -1)), 0.001)
        ob = q.object("CupBand", 400)
        shade_from(ob, q)
        p.flat(ob, "band", part=62)
    for sd, (elbow, wrist) in hold.items():
        # The fingers come round the front of the cup, the thumb stays on her side.
        x = unit((-sd * 0.62, -0.78, 0.0))
        inward = unit((-sd * 0.78, 0.62, 0.0))
        z = cup[2] - (0.001 if sd < 0 else 0.030)
        at = vec(cup[0] + sd * (r + 0.016), cup[1] + 0.038, z)
        give_hand(p, at, x, inward, "r" if sd < 0 else "l", wrist, scale=0.86, slim=0.88, curl=(34, 52, 38), fan=1,
                  thumb=((0.60, -0.22, 0.77), (0.88, -0.04, 0.47), (0.93, 0.36, 0.06)), triangles=1500, voxel=0.0013)

    # The lock down her front lies on the coat, not in it.
    for ob in p.pieces["Hair"]:
        _, co = corners(ob.data)
        low = np.clip((c - 0.030 - co[:, 2]) / 0.08, 0, 1) * (co[:, 1] < -0.04)
        co[:, 1] -= 0.024 * low
        ob.data.vertices.foreach_set("co", co.ravel())
    lifted(p, everything(p), up)
    for name in ("chin", "pivot"):
        setattr(p, name, getattr(p, name) + vec(0, 0, up))
    # Head to the one beside her, more than the shoulders.
    if not table:
        rigid(p, ("Face", "Hair"), turn("z", 24), p.pivot)

    j = Field((-0.28, -0.54, 0.24), (0.28, 0.20, seat + 0.24), 0.0055)
    j.add(loft([(seat - 0.004, 0.155, 0.100, 0.112, 0, 0.012), (seat + 0.070, 0.154, 0.100, 0.110, 0, 0.012), (seat + 0.150, 0.122, 0.085, 0.095, 0, 0.012)], square=2.3, round_ends=0.02))
    for sd in (-1, 1):
        j.add(tube([(sd * 0.080, 0.010, seat + 0.070), (sd * 0.092, -0.210, seat + 0.068), (sd * 0.092, -0.395, seat + 0.050)], [0.082, 0.066, 0.056], 0.02), 0.02)
        j.add(tube([(sd * 0.092, -0.400, seat + 0.038), (sd * 0.086, -0.415, 0.270)], [0.056, 0.046], 0.02), 0.015)
        j.press([(sd * 0.05, -0.05, seat + 0.16), (sd * 0.12, -0.09, seat + 0.155), (sd * 0.17, -0.04, seat + 0.11)], 0.012, 0.008)
    ob = j.object("Jeans", 1800)
    shade_from(ob, j)
    p.flat(ob, "jeans")
    # The coat's two halves lie on the bench beside her thighs, and its back hangs behind them.
    for sd in (-1, 1) if not table else ():
        h = Field((sd * 0.16 - 0.10, -0.30, seat - 0.02), (sd * 0.16 + 0.10, 0.18, seat + 0.17), 0.0045)
        h.add(tube([(sd * 0.135, 0.050, seat + 0.110), (sd * 0.160, -0.060, seat + 0.050), (sd * 0.172, -0.190, seat + 0.022)], [0.056, 0.038, 0.020], 0.02), 0.02)
        h.add(egg((sd * 0.165, -0.020, seat + 0.022), (0.052, 0.150, 0.022)), 0.04)
        h.keep(half((0, 0, seat), (0, 0, -1)), 0.004)
        ob = h.object("CoatFlap", 500)
        shade_from(ob, h)
        p.flat(ob, "coat", part=70)
    for sd in (-1, 1):
        f = Field((-0.075, -0.19, 0.0), (0.075, 0.09, 0.31), 0.004)
        f.add(loft([(0.020, 0.040, 0.135, 0.050, 0, 0.0), (0.050, 0.042, 0.128, 0.050, 0, 0.0), (0.078, 0.038, 0.066, 0.048, 0, 0.008), (0.130, 0.045, 0.044, 0.048, 0, 0.014), (0.275, 0.051, 0.052, 0.054, 0, 0.012)], square=2.3, round_ends=0.012))
        f.press([(-0.04, -0.05, 0.105), (0.0, -0.062, 0.092), (0.04, -0.05, 0.105)], 0.008, 0.006)
        ob = f.object("Boot", 500)
        shade_from(ob, f)
        m = Matrix.Translation((sd * 0.084, -0.425, 0.0)) @ Matrix.Rotation(math.radians(sd * 6), 4, 'Z')
        ob.data.transform(m)
        p.flat(ob, "boots")
        g = Field((-0.07, -0.19, -0.01), (0.07, 0.09, 0.05), 0.0035)
        g.add(loft([(0.0, 0.043, 0.140, 0.053), (0.024, 0.043, 0.140, 0.053)], square=2.3, round_ends=0.004))
        ob = g.object("Sole", 160)
        shade_from(ob, g)
        ob.data.transform(m)
        p.flat(ob, "sole")
    # All of her turned on the bench towards her left, where the one beside her sits.
    swing = turn("z", 0 if table else 25)
    rigid(p, ("Body", "Face", "Hair"), swing, (0, 0, 0))
    for name in ("chin", "pivot"):
        setattr(p, name, swing @ getattr(p, name))


# ---------------------------------------------------------------- the wrist

WATCH = 0.0215          # the radius of Dad's watch, as on the table (story_sets.watch)


def room_material(name, colour=None, picture=None):
    """A material of the room's own (materials_story.json): only its name matters in the game."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if picture:
        mat["atlas"] = picture
    else:
        rgb = [int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        mat.diffuse_color = (*[((v + 0.055) / 1.055) ** 2.4 for v in rgb], 1)
    return mat


def own(name, verts, faces, mat, parent, uv=None, at=(0, 0, 0), sharp=40):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(float(x) for x in v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    layer = me.uv_layers.new(name="UVMap")
    if uv is not None:
        vi = [v for p in me.polygons for v in p.vertices]
        layer.uv.foreach_set("vector", np.asarray([uv[v] for v in vi], dtype=np.float32).ravel())
    a = me.attributes.new("part", 'FLOAT', 'FACE')
    a.data.foreach_set("value", np.zeros(len(me.polygons), dtype=np.float32))
    shade(ob, None, sharp)
    ob.parent = parent
    ob.location = at
    return ob


def turned(name, profile, mat, parent, segs=64, at=(0, 0, 0)):
    """A thing off a lathe; profile: (radius, height)."""
    verts, faces = [], []
    n = len(profile)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        verts += [(math.cos(a) * r, math.sin(a) * r, z) for r, z in profile]
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    return own(name, verts, faces, mat, parent, at=at, sharp=35)


def wrist(p):
    """Doyun looks at his father's watch. The origin is the middle of the dial, its normal +Z, 12 towards +Y (away from
    him); the forearm comes in from the left, the fingers hang over his knee to the right."""
    import atlas_story
    skin_z = -0.0105                     # the back of the wrist, under the watch
    arm_z = skin_z - 0.0215
    way = unit((1.0, 0.09, 0.0))         # along the forearm towards the hand
    side = np.cross((0, 0, 1), way)      # across it, away from him

    def on(a, b=0.0, z=0.0):
        return way * a + side * b + vec(0, 0, arm_z + z)

    def section(name, rows, colour, triangles, voxel=0.0016, part=None, keep=()):
        """Ovals across the arm: (along, half width, half height, up)."""
        f = Field((-0.34, -0.11, arm_z - 0.08), (0.30, 0.11, arm_z + 0.08), voxel)
        pts = [(a, w, h, u) for a, w, h, u in rows]
        lf = loft([(a, h, w, w, u, 0.0) for a, w, h, u in pts], square=2.2, round_ends=0.004)
        # A loft stands upright (z); laid along the arm it runs along `way`.
        m = np.stack([vec(0, 0, 1), side, way], axis=1)
        f.add(lf.moved((0, 0, arm_z), m))
        for q in keep:
            f.keep(q, 0.002)
        ob = f.object(name, triangles)
        shade_from(ob, f)
        p.flat(ob, colour, part=part)
        return f

    # ---- the arm and the hand, melted together
    skin_part = p.part()
    f = Field((-0.12, -0.11, arm_z - 0.09), (0.27, 0.11, arm_z + 0.05), 0.0014)
    f.add(tube([on(-0.085, z=-0.002), on(-0.030, z=-0.001), on(0.000), on(0.030, z=-0.001)], [0.0250, 0.0222, 0.0212, 0.0212], 0.012))
    for b in (-0.0085, 0.0085):
        f.add(tube([on(-0.07, b * 1.2), on(0.0, b), on(0.034, b * 1.1, -0.002)], [0.0180, 0.0185, 0.0165], 0.01), 0.010)
    hx = unit(way + vec(0, -0.05, -0.24))
    start = on(0.030, -0.001, -0.001)
    palm, ends = hand(start, hx, (0, 0.10, -1), "l", scale=1.04, slim=1.08, curl=(26, 38, 24), curls={"index": (16, 30, 20), "middle": (25, 40, 24), "little": (36, 46, 30)}, fan=4,
                      thumb=((0.72, 0.08, 0.69), (0.90, 0.08, 0.43), (0.97, 0.07, 0.22)))
    for q in palm:
        f.add(q, 0.013)
    f.add(ends["thumb"], 0.009)
    for n in ("index", "middle", "ring", "little"):
        g = Field((-0.12, -0.11, arm_z - 0.09), (0.27, 0.11, arm_z + 0.05), 0.0014)
        g.d[:] = f.d
        g.add(ends[n], 0.0052)
        ends[n] = g.d
    f.d = np.minimum.reduce([ends[n] for n in ("index", "middle", "ring", "little")])
    x = hx
    y = unit(vec(0, 0.10, -1) - x * (vec(0, 0.10, -1) @ x))
    z = -np.cross(x, y)

    def place(a, b, c):
        return start + (x * a + y * b + z * c) * 1.04
    # Knuckles, and the sinews that run to them; a vein across.
    for name, ((kx, kz), bones, r) in pp.FINGERS.items():
        f.add(ball(place(kx, -0.0072, kz), 0.0080), 0.006)
        f.add(cone(place(0.016, -0.0112, kz * 0.45), place(kx - 0.008, -0.0122, kz * 0.96), 0.0024, 0.0028), 0.008)
    veins = [[place(0.020, -0.0125, 0.016), place(0.040, -0.0133, 0.006), place(0.060, -0.0128, 0.000), place(0.078, -0.012, 0.004)],
             [place(0.040, -0.0133, 0.006), place(0.052, -0.0130, -0.012), place(0.072, -0.012, -0.018)]]
    for run in veins:
        pts = spline(run, 9)
        pts = cling(f, pts, -0.0006)[0]
        f.add(tube(pts, [0.0018] * len(pts), 0.003), 0.004)
    # The knob of bone beside the watch, on the little finger's side.
    f.add(ball(on(0.006, 0.0180, 0.008), 0.0090), 0.012)
    ob = f.object("Hand", 8200)
    shade_from(ob, f, 1.4)
    p.flat(ob, "skin", part=skin_part)
    # Folds over the knuckles and the wrist, veins hardly darker than the skin: lines, not outlines.
    def fold(points, width, colour="crease", deep=0.0007):
        ob = band("Fold", f, points, lambda t, w=width: w * math.sin(math.pi * min(max(t, 0.04), 0.96)) ** 0.7, 0.0004, deep - 0.0004, 16)
        p.flat(ob, colour, part=skin_part)
    for name, ((kx, kz), bones, r) in pp.FINGERS.items():
        if name != "little":
            fold([place(kx + 0.0070, -0.016, kz - 0.0050), place(kx + 0.0100, -0.016, kz), place(kx + 0.0070, -0.016, kz + 0.0050)], 0.0011)
    # A nail on the thumb, seen from above.
    tip = place(*(np.array([0.018, 0.004, 0.024]) + unit((0.72, 0.08, 0.69)) * 0.044 + unit((0.90, 0.08, 0.43)) * 0.033 + unit((0.97, 0.07, 0.22)) * 0.026))
    nail_at = tip - unit(place(1, 0, 0) - place(0, 0, 0)) * 0.006 + vec(0, -0.003, 0.0075)
    n = Field(nail_at - 0.02, nail_at + 0.02, 0.0008)
    n.add(egg(nail_at, (0.0085, 0.0062, 0.0026), turn("z", -30)))
    ob = n.object("Nail", 200)
    shade_from(ob, n)
    p.flat(ob, "nail")

    # ---- the jacket's sleeve, pushed back from the watch
    edge = -0.046
    cut = half(on(edge), way)
    s = Field((-0.36, -0.11, arm_z - 0.09), (0.02, 0.11, arm_z + 0.09), 0.0022)
    s.add(tube([on(-0.335, -0.012, 0.006), on(-0.24, -0.008, 0.008), on(-0.13, z=0.002), on(edge + 0.02)], [0.052, 0.046, 0.037, 0.0325], 0.025))
    s.keep(cut, 0.003)
    s.cut(tube([on(edge - 0.05), on(edge + 0.05)], [0.0245, 0.0265]), 0.003)
    for a, tilt, deep in ((-0.098, 0.014, 0.006), (-0.135, -0.018, 0.008), (-0.196, 0.022, 0.009), (-0.262, -0.016, 0.008)):
        ring_ = [on(a + tilt * math.cos(q), math.cos(q) * 0.045, math.sin(q) * 0.045) for q in np.linspace(0.1, math.pi - 0.1, 9)]
        s.press(cling(s, ring_)[0], 0.009, deep)
    ob = s.object("Sleeve", 3600)
    shade_from(ob, s)
    p.flat(ob, "sleeve")
    r = Field((-0.11, -0.07, arm_z - 0.06), (0.0, 0.07, arm_z + 0.06), 0.0018)
    r.add(cone(on(edge - 0.034), on(edge + 0.004), 0.0360, 0.0345))
    r.keep(half(on(edge + 0.002), way), 0.002)
    r.keep(half(on(edge - 0.030), -way), 0.002)
    r.cut(tube([on(edge - 0.05), on(edge + 0.05)], [0.0255, 0.0272]), 0.002)
    ob = r.object("Cuff", 1100)
    shade_from(ob, r)
    p.flat(ob, "rib")
    for name, a, b, rad, col in (("CuffButton", edge - 0.016, -0.004, 0.0060, "button"),):
        at = on(a, b, 0.0355)
        piece(p, name, at - 0.02, at + 0.02, [egg(at, (rad, rad, 0.0025))], col, 120, 0.0012)
    wire(p, "Stitch", [on(edge - 0.024, math.sin(q) * 0.0362, math.cos(q) * 0.0362) for q in np.linspace(-1.5, 1.5, 24)], 0.0007, "button", group="Body", part=45)

    # ---- his knees, in grey trousers: the thighs come from below the picture, the left one under his arm
    top = arm_z - 0.027
    knee = p.part()
    for name, run, radii in (("Knee", [(-0.020, -0.36, top - 0.115), (0.022, -0.17, top - 0.084), (0.056, -0.015, top - 0.066), (0.064, 0.036, top - 0.090), (0.066, 0.052, top - 0.170)], [0.112, 0.092, 0.066, 0.054, 0.048]),
                             ("OtherKnee", [(-0.170, -0.36, top - 0.200), (-0.200, -0.16, top - 0.165), (-0.212, -0.020, top - 0.135), (-0.214, 0.014, top - 0.170)], [0.108, 0.084, 0.060, 0.050])):
        pts = [vec(q) for q in run]
        k = Field(np.min(pts, 0) - 0.11, np.max(pts, 0) + 0.11, 0.0034)
        k.add(tube(pts, radii, 0.03))
        if name == "Knee":
            for line, wide, deep in (([(-0.06, -0.19, top), (-0.01, -0.15, top), (0.08, -0.155, top)], 0.016, 0.008), ([(-0.03, -0.115, top), (0.03, -0.100, top), (0.10, -0.130, top)], 0.013, 0.006),
                                     ([(-0.04, -0.235, top), (0.03, -0.225, top), (0.07, -0.255, top)], 0.016, 0.007)):
                k.press(cling(k, spline(line, 9))[0], wide, deep)
        ob = k.object(name, 2600 if name == "Knee" else 900)
        shade_from(ob, k)
        p.flat(ob, "trousers", part=knee)
        if name == "Knee":
            # The folds the bent knee pulls into the cloth: dark lines that run out at both ends.
            for wide, line in ((0.0026, [(-0.052, -0.128, top), (-0.020, -0.112, top), (0.004, -0.084, top)]), (0.0022, [(-0.046, -0.158, top), (-0.012, -0.150, top), (0.016, -0.126, top)]),
                               (0.0026, [(0.096, -0.150, top), (0.066, -0.124, top), (0.030, -0.120, top)]), (0.0018, [(0.092, -0.092, top), (0.074, -0.074, top), (0.064, -0.050, top)])):
                ob = band("Crease", k, line, lambda t, w=wide: w * math.sin(math.pi * min(max(t, 0.03), 0.97)) ** 0.8, 0.0004, 0.0002, 18)
                p.flat(ob, "seam", part=knee)


def watch_parts(p, root):
    """Dad's watch on the wrist, in the room's own materials, the dial and the three hands as objects of their own."""
    import atlas_story
    case = room_material("M_St_WatchCase", "B08A3E")
    strap = room_material("M_St_WatchStrap", "4A2E20")
    hands = room_material("M_St_Hands", "1E1A20")
    red = room_material("M_St_SecondHand", "B8322A")
    signs = room_material("M_St_Signs", picture=os.path.join(ART, "Textures", "T_St_Signs.png"))
    skin_z = -0.0105
    R = WATCH
    low = skin_z + 0.0006
    turned("Wrist_Case", [(0, low), (R * 0.88, low), (R, low + 0.003), (R, -0.0012), (R * 0.93, 0.0016), (R * 0.855, 0.0016), (R * 0.845, -0.0002), (0, -0.0006)], case, root)
    r = R * 0.848
    u0, v0, u1, v1 = atlas_story.region("watch")
    um, vm, ur, vr = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 * 0.99, (v1 - v0) / 2 * 0.99
    n = 64
    verts = [(0, 0, 0)] + [(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, 0) for i in range(n)]
    uv = [(um, vm)] + [(um + math.cos(2 * math.pi * i / n) * ur, vm + math.sin(2 * math.pi * i / n) * vr) for i in range(n)]
    own("Wrist_Dial", verts, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], signs, root, uv)

    def needle(name, length, tail, width, z, mat):
        t = 0.00022
        shape = [(-width / 2, -tail), (width / 2, -tail), (width * 0.62, length * 0.45), (width * 0.12, length), (-width * 0.12, length), (-width * 0.62, length * 0.45)]
        m = len(shape)
        vs = [(a, b, 0) for a, b in shape] + [(a, b, t) for a, b in shape]
        fs = [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
        own(name, vs, fs, mat, root, at=(0, 0, z))
    needle("Wrist_Hour", R * 0.50, 0.0022, 0.0019, 0.0004, hands)
    needle("Wrist_Minute", R * 0.74, 0.0028, 0.0013, 0.0008, hands)
    needle("Wrist_Second", R * 0.78, 0.0050, 0.0006, 0.0012, red)
    turned("Wrist_Pin", [(0, 0.0012), (0.0013, 0.0012), (0.0012, 0.0019), (0, 0.0021)], case, root, segs=16)
    # The crown, at 3: towards the hand.
    crown = turned("Wrist_Crown", [(0, 0), (0.0022, 0), (0.0033, 0.0008), (0.0033, 0.0040), (0.0024, 0.0052), (0, 0.0052)], case, root, segs=18, at=(R - 0.0006, 0, -0.0045))
    crown.rotation_euler = (0, math.radians(90), 0)
    # The strap: from the lugs at 12 and 6 round the wrist.
    arm_z = skin_z - 0.0215
    wide, thick = 0.0190, 0.0024
    path = []
    # Round the wrist as an oval in the plane across the arm: from the lug at 12 under to the lug at 6.
    path.append((R * 0.90, -0.0040))
    for a in np.linspace(math.radians(46), math.radians(-226), 44):
        path.append((math.cos(a) * 0.0318, arm_z + math.sin(a) * 0.0232))
    path.append((-R * 0.90, -0.0040))
    path = spline([vec(0, y, z) for y, z in path[::2]] + [vec(0, path[-1][0], path[-1][1])], 60)
    verts, faces = [], []
    for i, q in enumerate(path):
        t = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        out = unit(np.cross(t, (1, 0, 0)))
        if out @ (q - vec(0, 0, arm_z)) < 0:
            out = -out
        for a, b in ((-wide / 2, 0), (wide / 2, 0), (wide / 2, thick), (-wide / 2, thick)):
            verts.append(q + vec(a, 0, 0) + out * b)
    for i in range(len(path) - 1):
        for k in range(4):
            a, b = i * 4 + k, i * 4 + (k + 1) % 4
            faces.append((a, b, b + 4, a + 4))
    faces += [(3, 2, 1, 0), tuple(len(verts) - 4 + k for k in range(4))]
    own("Wrist_Strap", verts, faces, strap, root)
    for sy in (-1, 1):
        for sx in (-1, 1):
            verts = []
            for a in (-0.0016, 0.0016):
                verts += [(sx * 0.0116 + a, sy * 0.0165, -0.0066), (sx * 0.0116 + a, sy * 0.0250, -0.0072), (sx * 0.0116 + a, sy * 0.0252, -0.0046), (sx * 0.0116 + a, sy * 0.0165, -0.0024)]
            own("Wrist_Lug", verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], case, root)
        # Stitching along both edges of the strap.
    stitches = room_material("M_St_Hands", "1E1A20")
    for edge in (-wide * 0.34, wide * 0.34):
        for i in range(1, len(path) - 1, 2):
            q, q2 = path[i], path[i] + (path[i + 1] - path[i]) * 0.6
            t = unit(q2 - q)
            out = unit(np.cross(t, (1, 0, 0)))
            if out @ (q - vec(0, 0, arm_z)) < 0:
                out = -out
            if abs(q[1]) < R or out[2] < -0.2:
                continue
            a, b = q + out * (thick + 0.0002), q2 + out * (thick + 0.0002)
            own("Wrist_Stitch", [a + vec(edge - 0.00035, 0, 0), a + vec(edge + 0.00035, 0, 0), b + vec(edge + 0.00035, 0, 0), b + vec(edge - 0.00035, 0, 0)], [(0, 1, 2, 3)],
                room_material("M_St_WatchCase", "B08A3E"), root)


WRIST_EYE = (0.0, -0.11, 0.33)


PEOPLE = {"siwoo": siwoo, "mom": mom, "mom_down": mom_down, "oh": oh, "taemin": taemin, "arin": arin, "arin_door": arin_door, "arin_out": arin_out, "riders": riders,
          "hayoung": hayoung, "hayoung_year": hayoung_year, "boy": boy, "mom_seat": mom_seat, "arin_seat": arin_seat, "arin_table": arin_table, "wrist": wrist}
# The later chapters' people are in files of their own: {key: file}; each file has a function by the key's name, and may have
# SHOTS = {key: (light, shots)} for the preview.
APART = {"seo_seat": "figures_seo_ryu", "seo_stand": "figures_seo", "seo_chair": "figures_seo", "ryu": "figures_seo_ryu", "lee": "figures_station", "siwoo_out": "figures_station", "crowd": "figures_station",
         "jang": "figures_floor", "cha_seat": "figures_floor", "deskers": "figures_floor", "taemin_out": "figures_taemin", "taemin_seat": "figures_taemin"}


# ---------------------------------------------------------------- build, look, export

# Chapter 2's figures carry more things than the first chapter's people: their cloth and props are cut coarser, never
# their hands, so that each stays under 25,000 triangles.
LEAN = {"hayoung": 0.66, "hayoung_year": 0.80, "boy": 0.78, "mom_seat": 0.64, "arin_seat": 0.60, "arin_table": 0.72}


def build(key):
    if key in APART:
        module = importlib.import_module(APART[key])
        PEOPLE[key] = getattr(module, key)
        LEAN.update(getattr(module, "LEAN", {}))
        STAND.update(getattr(module, "STAND", {}))
    p = Person(key)
    whole = Field.object
    if key in LEAN:
        Field.object = lambda self, name, triangles=None: whole(self, name, triangles if name in ("Hand", "FaceSkin", "Ear") or not triangles else int(triangles * LEAN[key]))
    try:
        PEOPLE[key](p)
    finally:
        Field.object = whole
    root, parts = p.finish()
    if key == "wrist":
        watch_parts(p, root)
        at = vec(WRIST_EYE)
        look = Vector(-at).to_track_quat('-Z', 'Y').to_euler()
        eye = dcm.group("Wrist_Eye", root, tuple(at), (0, 0, 0))
        eye.rotation_euler = look
    bpy.context.view_layer.update()
    print("FIGURE", key, {n: sum(len(f.vertices) - 2 for f in ob.data.polygons) for n, ob in parts.items()}, "triangles")
    return p, root, parts


# Where the player looks along at each of them, and in which light.
STAND = {"siwoo": ((1.72, 0.10), "HOME", 1.72), "mom": ((1.42, 1.70), "HOME", 2.21), "oh": ((0.35, 1.32), "PLANT", 1.37), "taemin": ((-0.72, 1.26), "PLANT", 1.45),
         "arin": ((1.62, 0.20), "NIGHT", 1.63), "arin_door": ((1, 0), "HOME", 2.2), "arin_out": ((1, 0), "HOME", 2.2),
         "hayoung": ((0, 1), "HOME", 1.8), "hayoung_year": ((0, 1), "HOME", 1.8), "boy": ((0, 1), "PLANT", 1.8), "mom_seat": ((0, 1), "HOME", 1.7), "arin_seat": ((0, 1), "PLANT", 1.2), "arin_table": ((0, 1), "HOME", 1.5)}


def preview(key, p, folder, back=False):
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
    if key == "mom_seat":
        shots = {
            "game": ((0.25, -3.0, 1.55), (0, 0, 0.80), 34, (960, 1080)),
            "close": ((0, -1.05, 1.22), (0, -0.1, 0.90), 34, (960, 1080)),
            "turn": ((0.80, -0.80, 1.15), (0, -0.12, 0.82), 38, (960, 1080)),
            "whole": ((1.9, -0.55, 1.0), (0, -0.15, 0.68), 40, (960, 1080)),
        }
    if key == "arin_seat":
        # From the seat beside her.
        light = ink.seen(ink.PLANT, (-1, 0.15))
        shots = {
            "game": ((1.0, -0.05, 1.12), (0.0, -0.05, 0.92), 52, (960, 1080)),
            "close": ((0.80, -0.55, 1.16), (0.02, -0.10, 0.98), 36, (960, 1080)),
            "turn": ((0.0, -1.5, 1.2), (0, -0.1, 0.80), 40, (960, 1080)),
            "whole": ((2.0, -1.0, 1.1), (0, -0.15, 0.68), 40, (960, 1080)),
        }
    if key == "wrist":
        eye = WRIST_EYE
        shots = {
            "game": (eye, (0, 0, 0), 40, (1440, 1080)),
            "close": ((0.0, -0.05, 0.14), (0.004, 0, -0.01), 40, (1440, 1080)),
            "turn": ((0.22, -0.22, 0.20), (0, 0, -0.03), 40, (1440, 1080)),
            "whole": ((0.0, -0.30, 0.72), (-0.02, -0.08, -0.05), 40, (1440, 1080)),
        }
        light = dict(ink.HOME, sun=(unit((-0.45, -0.35, 0.82)), *ink.HOME["sun"][1:]), fill=(unit((0.5, -0.3, 0.8)), *ink.HOME["fill"][1:]))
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
    if key in APART:
        own = getattr(sys.modules[APART[key]], "SHOTS", {}).get(key)
        if own:
            light, shots = own
    if back:
        shots = {"back": ((0.3, 1.9, 1.5), (0, 0, z - 0.25), 50, (720, 810))}
    made = []
    for name, (at, to, fov, size) in shots.items():
        shot = ink.Shot(at, to, fov, size, sun=light["sun"][0])
        made.append(shot.save(os.path.join(folder, "%s_%s.png" % (key, name)), light))
    if back:
        return
    ink.sheet(made[1:] if key == "mom_down" else made[:3], os.path.join(folder, "%s_sheet.png" % key), 3)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    key = argv[0]
    dcm.reset()
    p, root, parts = build(key)
    if "--preview" in argv:
        preview(key, p, argv[argv.index("--preview") + 1])
    if "--back" in argv:
        # Only from behind: where the Story walks past somebody.
        preview(key, p, argv[argv.index("--back") + 1], back=True)
    if "--export" in argv:
        path = os.path.join(ART, "Models", "SM_St_P_%s.fbx" % key)
        dcm.export_fbx(path, root)
        print("EXPORTED", path)
