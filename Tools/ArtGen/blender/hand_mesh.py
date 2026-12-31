"""The hand that phone_hand.py draws, as a mesh: a right hand holding a phone, posed from the realistic hand of Blender
Studio's "Human Base Meshes" 1.4.1 (CC0, https://www.blender.org/download/demo-files/).

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/ArtGen/blender/hand_mesh.py -- <human_base_meshes_bundle.blend>

It writes Tools/ArtGen/phone_hand.npz, which is kept in the repository: run this only to pose the hand anew. Measures are
millimetres from the middle of the phone (75 x 155 x 9): x to the right, y away from the viewer, z up.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "phone_hand.npz")
SCALE = 940.0                           # the model is a big hand in metres
FULLER = 0.16                           # how much thicker the fingers get; the thumb a third more

# The joints, in the model's millimetres: fingers point down (-z), the thumb is at +x, the palm looks to +y.
JOINTS = {
    "thumb": [(30, 9, -30), (60, 18, -66), (75.4, 23.4, -90.9)],
    "index": [(33, -6, -95), (45, -0.8, -141.6), (51.1, 7.1, -167.1)],
    "middle": [(9.5, -8, -94), (14.1, -1.5, -149.2), (17.3, 7.8, -180)],
    "ring": [(-10.5, -5, -91), (-13.6, 2.4, -146.3), (-12.9, 13.2, -170.1)],
    "little": [(-28, 3, -84), (-43.8, 10.9, -128.7), (-48.4, 15.9, -145.8)],
}
ROOTS = {"ring": (-6, -3, -34), "little": (-14, 2, -30)}    # these two bones of the palm move a little
LAST = {"thumb": 21, "index": 3, "middle": 4, "ring": 5, "little": 11}      # the model's face sets: the last joints
NAILS = 10                                                                  # and all nails
FINGERS = ("index", "middle", "ring", "little")

# The pose, in degrees. It was looked for by a search over all of them at once: tips and thumb at the phone's edges, the
# palm behind it, nothing inside it, no joint further than it goes, and the arm coming from below on the right.
POSE = {
    "roll": 39.3, "pitch": -18.4, "yaw": -19.6, "tx": 53.3, "ty": 29.5, "tz": -107.1,
    "w_flex": 10.6, "w_dev": -16.8, "ring0": 2.0, "little0": 2.5,
    "index_s": -10.5, "index_1": 39.2, "index_2": 17.6, "index_3": 11.0,
    "middle_s": -4.8, "middle_1": 33.4, "middle_2": 43.5, "middle_3": 19.5,
    "ring_s": -1.0, "ring_1": 41.5, "ring_2": 42.6, "ring_3": 14.0,
    "little_s": -3.2, "little_1": 56.3, "little_2": 36.8, "little_3": 14.5,
    "t_flex": -14.5, "t_abd": 6.4, "t_roll": 26.5, "t_2": 16.0, "t_3": 4.4,
}


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def turn(axis, degrees):
    x, y, z = axis
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    k = 1 - c
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s],
                     [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def nail_pieces(polys, normals, sets, co):
    left, out = {i for i, s in enumerate(sets) if s == NAILS}, []
    while left:
        todo = [left.pop()]
        piece = set(todo)
        while todo:
            f = todo.pop()
            for g in [g for g in left if set(polys[f]) & set(polys[g])]:
                left.discard(g)
                piece.add(g)
                todo.append(g)
        out.append((co[sorted({v for f in piece for v in polys[f]})].mean(0), unit(normals[sorted(piece)].mean(0)), piece))
    return out


def main(bundle):
    bpy.ops.wm.open_mainfile(filepath=bundle, load_ui=False, use_scripts=False)
    me = bpy.data.objects["Hand  - Realistic"].data.copy()
    sets = [d.value for d in me.attributes[".sculpt_face_set"].data]
    co = np.array([v.co[:] for v in me.vertices])
    polys = [list(p.vertices) for p in me.polygons]
    nails = nail_pieces(polys, np.array([p.normal[:] for p in me.polygons]), sets, co)

    # Bones: name, from, to, the bone it hangs on, the axis it bends about and the way its back looks.
    bones = [("arm", np.array([0, 0, 0.078]), np.array([0, -0.002, 0.004]), None, unit((1, 0, 0)), unit((0, -1, 0))),
             ("palm", np.array([0, -0.002, 0.004]), np.array([0.004, -0.005, -0.06]), "arm", unit((1, 0, 0)), unit((0, -1, 0)))]
    for name, joints in JOINTS.items():
        joints = [np.array(j) / 1000 for j in joints]
        own = sorted({v for p, s in zip(polys, sets) if s == LAST[name] for v in p})
        near = min(nails, key=lambda n: np.linalg.norm(n[0] - co[own].mean(0)))
        own = sorted(set(own) | {v for f in near[2] for v in polys[f]})
        along = unit(joints[2] - joints[1])
        points = joints + [joints[2] + along * ((co[own] - joints[2]) @ along).max()]
        back = near[1]
        on = "palm"
        if name in ROOTS:
            root = np.array(ROOTS[name]) / 1000
            bones.append((name + "0", root, joints[0], "palm", unit(np.cross(back, unit(joints[0] - root))), back))
            on = name + "0"
        for k in range(3):
            a = unit(points[k + 1] - points[k])
            b = unit(back - a * (back @ a))
            bones.append((name + str(k + 1), points[k], points[k + 1], on, np.cross(b, a), b))
            on = name + str(k + 1)
    index = {b[0]: i for i, b in enumerate(bones)}

    # Blender finds out how much each bone pulls at each point (ten times as large: it wants room).
    scene = bpy.data.scenes.new("Hand")
    bpy.context.window.scene = scene
    ob = bpy.data.objects.new("Hand", me)
    scene.collection.objects.link(ob)
    arm = bpy.data.armatures.new("Bones")
    rig = bpy.data.objects.new("Bones", arm)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail, on, _, _ in bones:
        e = arm.edit_bones.new(name)
        e.head, e.tail = Vector(head) * 10, Vector(tail) * 10
        if on:
            e.parent = arm.edit_bones[on]
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in me.vertices:
        v.co *= 10
    ob.select_set(True)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    weight = np.zeros((len(co), len(bones)))
    for v in me.vertices:
        for g in v.groups:
            weight[v.index, index[ob.vertex_groups[g.group].name]] = g.weight
    weight /= weight.sum(1, keepdims=True)
    weight[weight < 0.02] = 0
    weight /= weight.sum(1, keepdims=True)

    co = co * SCALE
    head, tail = np.array([b[1] for b in bones]) * SCALE, np.array([b[2] for b in bones]) * SCALE
    for name in FINGERS + ("thumb",):
        for k, much in ((1, 0.55), (2, 0.9), (3, 1.0)):
            i = index[name + str(k)]
            r, a = co - head[i], unit(tail[i] - head[i])
            co = co + (r - (r @ a)[:, None] * a) * (FULLER * (1.35 if name == "thumb" else 1) * much * weight[:, i] ** 1.5)[:, None]

    # The pose, from the palm outwards.
    local = {}
    for name in ("ring0", "little0"):
        local[name] = turn(bones[index[name]][4], POSE[name])
    for name in FINGERS:
        b = bones[index[name + "1"]]
        local[name + "1"] = turn(b[4], POSE[name + "_1"]) @ turn(b[5], POSE[name + "_s"])
        for k in "23":
            local[name + k] = turn(bones[index[name + k]][4], POSE[name + "_" + k])
    i = index["thumb1"]
    local["thumb1"] = turn(bones[i][5], POSE["t_abd"]) @ turn(bones[i][4], POSE["t_flex"]) @ turn(unit(tail[i] - head[i]), POSE["t_roll"])
    for k in "23":
        local["thumb" + k] = turn(bones[index["thumb" + k]][4], POSE["t_" + k])
    root = turn((0, 1, 0), -POSE["roll"]) @ turn((1, 0, 0), POSE["pitch"]) @ turn((0, 0, 1), POSE["yaw"]) @ np.diag([1.0, -1.0, -1.0])
    p, a = index["palm"], index["arm"]
    rot, move = [None] * len(bones), [None] * len(bones)
    rot[p], move[p] = root, np.array([POSE["tx"], POSE["ty"], POSE["tz"]]) - root @ head[p]
    rot[a] = root @ turn((1, 0, 0), POSE["w_flex"]) @ turn((0, 1, 0), POSE["w_dev"])
    move[a] = root @ tail[a] + move[p] - rot[a] @ tail[a]
    for i, b in enumerate(bones):
        if i not in (a, p):
            on = index[b[3]]
            rot[i] = rot[on] @ local[b[0]]
            move[i] = rot[on] @ head[i] + move[on] - rot[i] @ head[i]

    # Blended as dual quaternions, so that bent joints keep their volume.
    def times(u, v):
        return np.concatenate([[u[0] * v[0] - u[1:] @ v[1:]], u[0] * v[1:] + v[0] * u[1:] + np.cross(u[1:], v[1:])])

    from mathutils import Matrix
    real = np.array([tuple(Matrix(r.tolist()).to_quaternion()) for r in rot])
    real *= np.where(real @ real[p] < 0, -1, 1)[:, None]
    dual = np.array([0.5 * times(np.concatenate([[0], m]), q) for m, q in zip(move, real)])
    q, d = weight @ real, weight @ dual
    size = np.linalg.norm(q, axis=1, keepdims=True)
    q, d = q / size, d / size
    w, u = q[:, :1], q[:, 1:]
    posed = co + 2 * np.cross(u, np.cross(u, co) + w * co) + 2 * (w * d[:, 1:] - d[:, :1] * u + np.cross(u, d[:, 1:]))

    # Smooth, and fine enough to draw from.
    new = bpy.data.meshes.new("Posed")
    new.from_pydata([tuple(v) for v in posed / 1000], [], polys)
    for name in ("skin", "nail"):
        new.materials.append(bpy.data.materials.new(name))
    for poly, s in zip(new.polygons, sets):
        poly.material_index = int(s == NAILS)
    done = bpy.data.objects.new("Posed", new)
    scene.collection.objects.link(done)
    smooth = done.modifiers.new("smooth", "SMOOTH")
    smooth.factor, smooth.iterations = 0.5, 1
    fine = done.modifiers.new("fine", "SUBSURF")
    fine.levels = fine.render_levels = 2
    bpy.context.view_layer.update()
    out = done.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out.calc_loop_triangles()
    points = np.array([v.co[:] for v in out.vertices]) * 1000
    np.savez_compressed(OUT, points=points.astype(np.float32), normals=np.array([v.normal[:] for v in out.vertices], np.float32),
                        triangles=np.array([t.vertices[:] for t in out.loop_triangles], np.uint16),
                        nail=np.array([t.material_index for t in out.loop_triangles], np.uint8),
                        joints=np.array([rot[i] @ head[i] + move[i] for i in range(len(bones))] + [rot[i] @ tail[i] + move[i] for i in range(len(bones))], np.float32),
                        bones=np.array([b[0] for b in bones]))
    print("WROTE", OUT, len(points), "points", len(out.loop_triangles), "triangles", os.path.getsize(OUT) // 1024, "KB")


main(sys.argv[sys.argv.index("--") + 1])
