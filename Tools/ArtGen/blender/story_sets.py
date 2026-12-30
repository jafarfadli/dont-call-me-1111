"""Build the Story chapter's four places and export each for Unity.

Run one place per process (they are independent, so they can run side by side):
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- home|plant|break|bus [--preview OUT_DIR]

Writes Assets/_Game/Art/Story/Models/SM_St_<Place>.fbx.

Names Unity looks for (StoryScenePipeline):
    MARK_<name>          an empty where the player's eyes, an actor or a look target goes
    PROP_<name>          something the player clicks
    DAY_ / LATE_ / NIGHT_  shown only at that time of day
    TV_Screen, Watch_Second, Conveyor_Bottles, City_*  parts that move or change
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.dirname(HERE))   # atlas.py, atlas_story.py

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import atlas  # noqa: E402
import atlas_story  # noqa: E402
import bedroom_furniture as bf  # noqa: E402
import bedroom_props as bp  # noqa: E402
import dcm  # noqa: E402
from bedroom_shell import socket, wall_rects  # noqa: E402
from build_room import look  # noqa: E402
from dcm import box, cable, cushion, cylinder, group, join, lathe, plane, sphere, uv_job  # noqa: E402
from props import book_stack, books_row, card, flat, frame, mug, pothos, slipper, taped, trash_bin  # noqa: E402

PROJECT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MODELS = os.path.join(PROJECT, "Assets", "_Game", "Art", "Story", "Models")
S = atlas_story.region


def mark(parent, name, pos):
    return group("MARK_" + name, parent, pos)


def wall_face(name, parent, pos, side):
    """A group on a wall's room side: local -Y points into the room, local X runs left to right as seen."""
    return group(name, parent, pos, (0, 0, {"north": 0, "west": 90, "south": 180, "east": -90}[side]))


def surface(name, size, pos, mat, parent, tile=1.0, bev=0.0):
    """A box textured by world size: `tile` metres per repeat."""
    b = box(name, size, pos, mat, parent, bev=bev)
    uv_job(b, "box", scale=1.0 / tile, world=True)
    return b


def walls(name, parent, axis, fixed, lo, hi, z0, z1, mat, openings=(), t=0.1, tile=1.0):
    """A wall along x or y at `fixed` (its centre plane), from z0 to z1, with (a, b, za, zb) openings."""
    parts = []
    for i, (a, b, za, zb) in enumerate(wall_rects(lo, hi, z1 - z0, [(o[0], o[1], max(0, o[2] - z0), min(z1 - z0, o[3] - z0)) for o in openings
                                                                    if o[3] > z0 and o[2] < z1])):
        size, pos = ((b - a, t, zb - za), ((a + b) / 2, fixed, z0 + (za + zb) / 2)) if axis == "x" else \
                    ((t, b - a, zb - za), (fixed, (a + b) / 2, z0 + (za + zb) / 2))
        parts.append(box("%s_%d" % (name, i), size, pos, mat, parent, bev=0))
    w = join(name, parts)
    uv_job(w, "box", scale=1.0 / tile, world=True)
    return w


def printed(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_Signs", board=0.0, board_mat="M_Metal_Gray"):
    """A printed sheet or sign from the atlas, `w` metres wide, facing local -Y."""
    h = w / atlas_story.aspect(key)
    if board > 0:
        g = group(name, parent, pos, rot)
        box(name + "_Board", (w + 0.02, board, h + 0.02), (0, board / 2 + 0.001, 0), board_mat, g, bev=0.004)
        card(name + "_Print", g, w, h, (0, 0, 0), (0, 0, 0), mat, S(key))
        return g
    return card(name, parent, w, h, pos, rot, mat, S(key))


def wall_clock(name, parent, pos, hour, minute, r=0.15):
    g = group(name, parent, pos)
    cylinder(name + "_Case", r + 0.012, 0.035, (0, -0.018, 0), "M_Plastic_Blue", g, rot=(90, 0, 0), verts=32, anchor="center", bev=0.006)
    # A disc, like the bedroom's: a square sheet gets an ink line round its corners.
    face = cylinder(name + "_Face", r, 0.001, (0, -0.037, 0), "M_ClockFace", g, rot=(90, 0, 0), verts=48, anchor="center")
    uv_job(face, "planar", axis="Z", rect=(0, 0, 1, 1))
    for key, ang, ln, w in (("Hour", (hour % 12 + minute / 60) * 30, r * 0.5, 0.012), ("Minute", minute * 6, r * 0.76, 0.008)):
        a = math.radians(ang)
        box(name + "_" + key, (w, 0.004, ln), (math.sin(a) * ln / 2, -0.041, math.cos(a) * ln / 2), "M_Plastic_Black", g, rot=(0, ang, 0), bev=0)
    cylinder(name + "_Pin", 0.008, 0.008, (0, -0.043, 0), "M_Plastic_Red", g, rot=(90, 0, 0), verts=10, anchor="center")
    return g


def tube_light(name, parent, pos, mat="M_St_Tube", length=1.2, rot_z=0, chain=0.0):
    g = group(name, parent, pos, (0, 0, rot_z))
    box(name + "_Housing", (length + 0.06, 0.2, 0.05), (0, 0, 0.03), "M_Plastic_White", g, bev=0.008)
    tubes = [cylinder("%s_Tube%d" % (name, s), 0.016, length, (-length / 2, s * 0.05, -0.012), mat, g, rot=(0, 90, 0), verts=10) for s in (-1, 1)]
    join(name + "_Tubes", tubes)
    if chain:
        join(name + "_Rods", [cylinder("%s_Rod%d" % (name, s), 0.006, chain, (s * length * 0.38, 0, 0.05), "M_Metal_Black", g, verts=6) for s in (-1, 1)])
    return g


def dining_chair(name, parent, pos, rot):
    """A plain wooden chair: seat toward local -Y, back at +Y."""
    g = group(name, parent, pos, rot)
    parts = [box(name + "_Seat", (0.4, 0.4, 0.03), (0, 0, 0.44), "M_Wood_Pine", g, bev=0.01)]
    for sx in (-1, 1):
        parts.append(box("%s_LegF%d" % (name, sx), (0.035, 0.035, 0.43), (sx * 0.17, -0.17, 0.215), "M_Wood_Pine", g, bev=0.005))
        parts.append(box("%s_LegB%d" % (name, sx), (0.035, 0.035, 0.88), (sx * 0.17, 0.18, 0.44), "M_Wood_Pine", g, bev=0.005))
        parts.append(box("%s_Rail%d" % (name, sx), (0.02, 0.32, 0.03), (sx * 0.17, 0, 0.2), "M_Wood_Pine", g, bev=0.003))
    for z in (0.62, 0.72, 0.83):
        parts.append(box("%s_Slat%d" % (name, int(z * 100)), (0.31, 0.018, 0.055), (0, 0.18, z), "M_Wood_Pine", g, bev=0.005))
    join(name + "_Mesh", parts)
    return g


def coat(name, parent, pos, w, h, mat, rot=(0, 0, 0)):
    """A jacket on a hook or a chair, seen from the front (local -Y): shoulders, hanging sleeves, an open collar."""
    g = group(name, parent, pos, rot)
    a, b = w / 2, h
    body = [(-0.05, 0), (-a * 0.62, -0.05), (-a * 0.7, -b * 0.4), (-a * 0.74, -b), (a * 0.74, -b), (a * 0.7, -b * 0.4), (a * 0.62, -0.05), (0.05, 0), (0, -0.05)]
    dcm.extrude_shape(name + "_Body", body, 0.07, (0, 0, 0), mat, g, rot=(90, 0, 0), bev=0.02)
    for s in (-1, 1):
        sleeve = [(s * a * 0.55, -0.035), (s * a * 0.9, -0.12), (s * a * 1.02, -b * 0.8), (s * a * 0.76, -b * 0.82), (s * a * 0.62, -b * 0.3)]
        dcm.extrude_shape("%s_Sleeve%d" % (name, s), sleeve if s > 0 else sleeve[::-1], 0.06, (0, -0.008, 0), mat, g, rot=(90, 0, 0), bev=0.018)
    box(name + "_Zip", (0.008, 0.004, b - 0.08), (0, -0.0715, -b / 2 - 0.03), "M_Metal_Chrome", g, bev=0)
    return g


def bowl(name, parent, pos, r, mat, inside):
    g = group(name, parent, pos)
    lathe(name + "_Bowl", [(0, 0), (r * 0.5, 0), (r * 0.55, 0.012), (r, r * 0.72), (r * 0.95, r * 0.74), (r * 0.5, 0.02), (0, 0.02)], (0, 0, 0), mat, g, segs=22)
    lathe(name + "_Food", [(0, r * 0.62), (r * 0.6, r * 0.6), (r * 0.88, r * 0.5), (0, r * 0.45)], (0, 0, 0), inside, g, segs=20)
    return g


# ================================================================ home: the kitchen and the brothers' room

def watch(parent, pos, rot_z):
    """Dad's wind-up watch, lying face up. The second hand turns about Watch_Second's origin."""
    g = group("PROP_Watch", parent, pos, (0, 0, rot_z))
    lathe("Watch_Case", [(0, 0), (0.019, 0), (0.0215, 0.003), (0.0215, 0.007), (0.0195, 0.0095), (0.0182, 0.0095), (0.0182, 0.0075), (0, 0.0075)],
          (0, 0, 0), "M_St_WatchCase", g, segs=40)
    dial = plane("Watch_Dial", 0.0364, 0.0364, (0, 0, 0.0077), "M_St_Signs", g)
    uv_job(dial, "planar_local", rect=S("watch"))
    cylinder("Watch_Crown", 0.0028, 0.005, (0.0215, 0, 0.005), "M_St_WatchCase", g, rot=(0, 90, 0), verts=12)
    for s in (-1, 1):
        for k in range(5):
            box("Watch_Strap%d%d" % (s, k), (0.0165 - k * 0.0006, 0.0205, 0.0026), (0, s * (0.0295 + k * 0.0195), 0.0032 - k * 0.0004), "M_St_WatchStrap", g, bev=0.0008)
    box("Watch_Buckle", (0.02, 0.008, 0.004), (0, -0.117, 0.002), "M_St_WatchCase", g, bev=0.001)
    # 23:40: the hour hand near 12, the minute hand on 8.
    for name, ang, ln, w, z in (("Watch_Hour", (11 + 40 / 60) * 30, 0.0088, 0.0014, 0.0082), ("Watch_Minute", 240, 0.0135, 0.001, 0.0086)):
        hg = group(name, g, (0, 0, z), (0, 0, -ang))
        box(name + "_Hand", (w, ln, 0.0003), (0, ln / 2 - 0.0012, 0), "M_St_Hands", hg, bev=0)
    sg = group("Watch_Second", g, (0, 0, 0.009), (0, 0, -60))
    box("Watch_SecondHand", (0.0005, 0.0185, 0.0002), (0, 0.0062, 0), "M_St_SecondHand", sg, bev=0)
    cylinder("Watch_Pin", 0.0011, 0.0008, (0, 0, 0.0088), "M_St_WatchCase", g, verts=10)
    return g


def surface_of(*things):
    """How high the bedding is under a point of the room (the floor beside it: 0)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    soft = [(ob, ob.matrix_world.inverted()) for ob in (thing.evaluated_get(dg) for thing in things)]

    def top(x, y):
        high = 0.0
        for ob, back in soft:
            a = back @ Vector((x, y, 1.0))
            hit, p, _, _ = ob.ray_cast(a, ((back @ Vector((x, y, 0.0))) - a).normalized())
            if hit:
                high = max(high, (ob.matrix_world @ p).z)
        return high
    return top


def laid(name, parent, top, at, turn, lift=0.004):
    """A group for something flat that lies on the bedding: turned to its slope there, and by `turn` degrees."""
    x, y = at
    d = 0.05
    slope = Vector((-(top(x + d, y) - top(x - d, y)) / (2 * d), -(top(x, y + d) - top(x, y - d)) / (2 * d), 1.0)).normalized()
    lie = slope.rotation_difference(Vector((0, 0, 1))).inverted().to_matrix() @ Matrix.Rotation(math.radians(turn), 3, 'Z')
    return group(name, parent, (x, y, top(x, y) + lift), tuple(math.degrees(a) for a in lie.to_euler())), lie


def night_phone(parent, top, at, turn):
    """Doyun's phone on the quilt beside him, lit by a chat, its charger's cable running off to the desk. (In the game
    its screen shows the chat itself: NightPhone.)"""
    x, y = at
    g, lie = laid("NIGHT_Phone", parent, top, at, turn)
    box("Phone_Body", (0.08, 0.166, 0.009), (0, 0, 0.0045), "M_Plastic_Black", g, bev=0.004, segs=3)
    flat("Phone_Screen", g, 0.073, 0.157, (0, 0, 0.0093), 0, "M_St_Phone", (0, 0, 1, 1))
    down = lie @ Vector((0, -1, 0))
    line = [(x + down.x * 0.084, y + down.y * 0.084), (x + down.x * 0.12, y + down.y * 0.12 + 0.012), (x + 0.16, y + 0.12), (x + 0.21, y + 0.34), (x + 0.3, y + 0.56),
            (x + 0.44, y + 0.74), (x + 0.62, y + 1.02)]
    cable("NIGHT_PhoneCable", [(a, b, top(a, b) + (0.0085 if i == 0 else 0.004)) for i, (a, b) in enumerate(line)], 0.0026, "M_Paper_White", parent, res=10)
    return g


def night_letter(parent, top):
    """The lenders' red envelope, opened, and what was in it: beside the phone, where he can't stop reading it."""
    sheet, _ = laid("NIGHT_Letter", parent, top, (-3.625, -0.985), 95, 0.005)
    flat("Letter_Sheet", sheet, 0.2, 0.2 / atlas_story.aspect("letter"), (0, 0, 0), 0, "M_St_SignsPaper", S("letter"), thickness=0.0012)
    env, _ = laid("NIGHT_Envelope", parent, top, (-3.525, -1.015), 80, 0.009)
    box("NightEnvelope_Body", (0.2, 0.112, 0.003), (0, 0, 0.0015), "M_Cover_Red", env, bev=0.001)
    flat("NightEnvelope_Face", env, 0.196, 0.109, (0, 0, 0.0034), 0, "M_St_Signs", S("envelope"))


def landing(east, fy):
    """What the front door opens onto at night: the outside corridor of an old block, its wall with snow on it, the alley."""
    g = group("NIGHT_Landing", east)
    surface("Landing_Floor", (4.2, 1.5, 0.1), (fy, 0.10 + 0.75, -0.15), "M_Concrete", g, 1.2)
    surface("Landing_Wall", (4.2, 0.12, 1.02), (fy, 1.62, 0.41), "M_ExteriorWall", g, 1.4)
    box("Landing_Coping", (4.2, 0.18, 0.05), (fy, 1.62, 0.945), "M_Concrete", g, bev=0.006)
    # Snow on the coping, and what the wind has blown against the foot of the wall.
    cushion("Landing_SnowTop", (4.2, 0.17, 0.06), 0.35, (fy, 1.62, 0.99), "M_Paper_White", g, cuts=6)
    cushion("Landing_SnowFoot", (4.2, 0.42, 0.07), 0.5, (fy, 1.42, -0.095), "M_Paper_White", g, cuts=6)
    view = plane("Landing_View", 5.2, 3.9, (fy + 0.3, 3.1, 1.35), "M_St_AlleyNight", g, rot=(90, 0, 0))
    uv_job(view, "planar_local", rect=(0, 0, 1, 1))
    # The block's other wall, past the end of the corridor, on both sides of the way in.
    for i, sd in enumerate((-1, 1)):
        surface("Landing_Side%d" % i, (0.1, 1.6, 2.6), (fy + sd * 2.05, 0.9, 1.2), "M_ExteriorWall", g, 1.4)
    surface("Landing_Roof", (4.2, 1.7, 0.1), (fy, 0.95, 2.45), "M_Concrete", g, 1.2)


def home(root):
    X, Y, H = 1.8, 1.7, 2.3
    WX0, WY1 = -4.3, 0.7          # the brothers' room lies to the west
    T = 0.1
    shell = group("Home_Shell", root)
    floors = [(-X, 1.2, -Y, Y), (1.2, X, -0.3, Y), (1.2, X, -Y, -1.52)]
    for i, (a, b, c, d) in enumerate(floors):
        surface("Home_Floor%d" % i, (b - a, d - c, 0.1), ((a + b) / 2, (c + d) / 2, -0.05), "M_Floor", shell, 1.44)
    surface("Home_Entry", (0.62, 1.24, 0.08), (1.5, -0.91, -0.13), "M_St_Entry", shell)
    box("Home_EntryLip", (0.03, 1.22, 0.1), (1.2, -0.91, -0.045), "M_Wood_Cherry", shell, bev=0.004)
    surface("Home_FloorWest", (-X - T / 2 - WX0, WY1 + Y, 0.1), ((WX0 - X - T / 2) / 2, (WY1 - Y) / 2, -0.05), "M_St_Linoleum", shell)
    box("Home_Ceiling", (X * 2 + 0.2, Y * 2 + 0.2, 0.08), (0, 0, H + 0.04), "M_St_CeilingOld", shell, bev=0)
    box("Home_CeilingWest", (-X - WX0 + 0.1, WY1 + Y + 0.2, 0.08), ((WX0 - X) / 2, (WY1 - Y) / 2, H + 0.04), "M_St_CeilingOld", shell, bev=0)

    window = (-0.78, 0.06, 1.2, 1.86)
    front, slide = (-1.36, -0.5, -0.09, 1.98), (-1.2, -0.36, 0.0, 1.95)
    walls("Home_WallN", shell, "x", Y + T / 2, -X - T, X + T, 0, H, "M_St_Wallpaper", [window], T, 0.9)
    walls("Home_WallS", shell, "x", -Y - T / 2, WX0 - T, X + T, 0, H, "M_St_Wallpaper", [(-3.4, -2.5, 1.0, 1.85)], T, 0.9)
    walls("Home_WallE", shell, "y", X + T / 2, -Y - T, Y + T, -0.17, H, "M_St_Wallpaper", [front], T, 0.9)
    walls("Home_WallW", shell, "y", -X - T / 2, -Y - T, Y + T, 0, H, "M_St_Wallpaper", [slide], T, 0.9)
    walls("Home_WallWW", shell, "y", WX0 - T / 2, -Y - T, WY1 + T, 0, H, "M_St_Wallpaper", [], T, 0.9)
    walls("Home_WallWN", shell, "x", WY1 + T / 2, WX0 - T, -X - T, 0, H, "M_St_Wallpaper", [], T, 0.9)
    sk = [box("Skirt_N", (2 * X, 0.012, 0.07), (0, Y - 0.006, 0.035), "M_Wood_Cherry", shell, bev=0.003),
          box("Skirt_S", (3.0, 0.012, 0.07), (-0.3, -Y + 0.006, 0.035), "M_Wood_Cherry", shell, bev=0.003),
          box("Skirt_E", (0.012, 2.0, 0.07), (X - 0.006, 0.7, 0.035), "M_Wood_Cherry", shell, bev=0.003),
          box("Skirt_W", (0.012, 2.0, 0.07), (-X + 0.006, 0.68, 0.035), "M_Wood_Cherry", shell, bev=0.003),
          box("Skirt_WW", (0.012, 2.4, 0.07), (WX0 + 0.006, -0.5, 0.035), "M_Wood_Cherry", shell, bev=0.003)]
    join("Home_Skirting", sk)

    # Windows: the kitchen's over the sink, the brothers' on the south wall.
    def small_window(name, parent, w, h, glass="M_Glass"):
        parts = [box(name + "_L", (0.04, 0.09, h), (-w / 2 + 0.02, 0, 0), "M_PVC", parent), box(name + "_R", (0.04, 0.09, h), (w / 2 - 0.02, 0, 0), "M_PVC", parent),
                 box(name + "_T", (w, 0.09, 0.04), (0, 0, h / 2 - 0.02), "M_PVC", parent), box(name + "_B", (w, 0.09, 0.04), (0, 0, -h / 2 + 0.02), "M_PVC", parent),
                 box(name + "_M", (0.045, 0.05, h), (0, -0.01, 0), "M_PVC", parent)]
        join(name + "_Frame", parts)
        box(name + "_Glass", (w - 0.06, 0.004, h - 0.06), (0, 0.01, 0), glass, parent, bev=0)
        box(name + "_Sill", (w + 0.06, 0.08, 0.02), (0, -0.07, -h / 2 - 0.01), "M_Stone_Sill", parent, bev=0.004)
        for tag, mat in (("DAY", "M_St_AlleyDay"), ("NIGHT", "M_St_AlleyNight")):
            view = plane("%s_%s" % (tag, name), 2.6, 1.95, (0.1, 1.0, 0.1), mat, parent, rot=(90, 0, 0))
            uv_job(view, "planar_local", rect=(0, 0, 1, 1))
    small_window("KitchenView", wall_face("KitchenWindow", root, ((window[0] + window[1]) / 2, Y + T / 2, (window[2] + window[3]) / 2), "north"),
                 window[1] - window[0], window[3] - window[2])
    # Seen at night only: hardly a gleam on it.
    small_window("RoomView", wall_face("RoomWindow", root, (-2.95, -Y - T / 2, 1.425), "south"), 0.9, 0.85, "M_St_GlassNight")

    # The sink run on the north wall.
    k = group("KitchenRun", root)
    x0, x1, d, top = -1.18, 1.1, 0.56, 0.84
    y1 = Y - 0.005
    box("Run_Body", (x1 - x0, d - 0.04, top - 0.12), ((x0 + x1) / 2, y1 - (d - 0.04) / 2, 0.08 + (top - 0.12) / 2), "M_St_Cabinet", k, bev=0.004)
    box("Run_Kick", (x1 - x0 - 0.02, d - 0.1, 0.08), ((x0 + x1) / 2, y1 - (d - 0.1) / 2, 0.04), "M_Plastic_Black", k, bev=0)
    box("Run_Top", (x1 - x0 + 0.02, d, 0.035), ((x0 + x1) / 2, y1 - d / 2, top - 0.0175), "M_St_Counter", k, bev=0.006)
    doors = []
    for i in range(5):
        w = (x1 - x0) / 5
        cx = x0 + w * (i + 0.5)
        doors.append(box("Run_Door%d" % i, (w - 0.012, 0.018, 0.62), (cx, y1 - d + 0.032, 0.43), "M_St_Cabinet", k, bev=0.006))
        box("Run_Pull%d" % i, (0.09, 0.016, 0.012), (cx, y1 - d + 0.016, 0.7), "M_Metal_Chrome", k, bev=0.004)
    join("Run_Doors", doors)
    splash = box("Run_Splash", (x1 - x0, 0.012, 0.36), ((x0 + x1) / 2, Y - 0.004, top + 0.18), "M_St_Tiles", k, bev=0)
    uv_job(splash, "box", scale=1 / 0.6)
    # The sink, under the window.
    sx = (window[0] + window[1]) / 2
    box("Sink_Rim", (0.62, 0.4, 0.012), (sx, y1 - d / 2, top + 0.004), "M_Metal_Chrome", k, bev=0.004)
    box("Sink_Well", (0.54, 0.32, 0.004), (sx, y1 - d / 2, top + 0.0105), "M_St_SteelDark", k, bev=0)
    cable("Sink_Tap", [(sx, y1 - 0.08, top), (sx, y1 - 0.08, top + 0.2), (sx, y1 - 0.14, top + 0.25), (sx, y1 - 0.24, top + 0.2)], 0.011, "M_Metal_Chrome", k)
    for s in (-1, 1):
        cylinder("Sink_Knob%d" % s, 0.016, 0.03, (sx + s * 0.08, y1 - 0.08, top + 0.01), "M_Metal_Chrome", k, verts=12)
    cylinder("Sink_Soap", 0.028, 0.15, (sx + 0.36, y1 - 0.12, top), "M_Plastic_Yellow", k, verts=16, bev=0.006)
    # Dish rack.
    rack = group("DishRack", k, (-0.98, y1 - 0.27, top))
    box("Rack_Tray", (0.3, 0.36, 0.02), (0, 0, 0.012), "M_Plastic_Teal", rack, bev=0.006)
    for i in range(6):
        cylinder("Rack_Plate%d" % i, 0.095, 0.008, (0, -0.14 + i * 0.05, 0.12), "M_Ceramic_White", rack, rot=(82, 0, 0), verts=24, anchor="center")
    # The gas range with a kettle and a pot, the hood and the wall cupboards.
    rg = group("GasRange", k, (0.76, y1 - 0.29, top))
    box("Range_Body", (0.56, 0.4, 0.09), (0, 0, 0.045), "M_Metal_Gray", rg, bev=0.008)
    box("Range_Front", (0.54, 0.012, 0.07), (0, -0.2, 0.045), "M_Plastic_Black", rg, bev=0.003)
    for s in (-1, 1):
        cylinder("Range_Knob%d" % s, 0.02, 0.02, (s * 0.15, -0.216, 0.045), "M_Plastic_Gray", rg, rot=(90, 0, 0), verts=14, anchor="center", bev=0.003)
        lathe("Range_Burner%d" % s, [(0.05, 0), (0.1, 0), (0.1, 0.014), (0.05, 0.014)], (s * 0.14, 0.02, 0.09), "M_Metal_Black", rg, segs=20)
    kt = group("Kettle", rg, (-0.14, 0.02, 0.104))
    lathe("Kettle_Body", [(0, 0), (0.085, 0), (0.095, 0.03), (0.08, 0.1), (0.04, 0.13), (0, 0.135)], (0, 0, 0), "M_Metal_Chrome", kt, segs=26)
    cable("Kettle_Handle", [(-0.06, 0, 0.11), (-0.05, 0, 0.19), (0.05, 0, 0.19), (0.06, 0, 0.11)], 0.007, "M_Plastic_Black", kt)
    cable("Kettle_Spout", [(0.075, 0, 0.05), (0.12, 0, 0.09), (0.13, 0, 0.12)], 0.013, "M_Metal_Chrome", kt)
    pt = group("Pot", rg, (0.14, 0.02, 0.104))
    lathe("Pot_Body", [(0, 0), (0.09, 0), (0.1, 0.01), (0.1, 0.1), (0.105, 0.1), (0.105, 0.108), (0, 0.112)], (0, 0, 0), "M_Gold", pt, segs=26, angle=35)
    sphere("Pot_Knob", 0.014, (0, 0, 0.122), "M_Plastic_Black", pt, seg=10, rings=6)
    for s in (-1, 1):
        box("Pot_Ear%d" % s, (0.035, 0.05, 0.012), (s * 0.118, 0, 0.085), "M_Gold", pt, bev=0.004)
    hood = group("Hood", k, (0.76, Y - 0.2, 1.52))
    dcm.extrude_shape("Hood_Body", [(-0.2, 0), (0.2, 0), (0.2, 0.16), (-0.02, 0.16)], 0.6, (0.3, 0, 0), "M_Metal_Gray", hood, rot=(90, 0, -90), bev=0.006)
    cup = group("WallCupboards", k)
    for i, (a, b) in enumerate(((0.12, 0.46), (0.46, 0.78), (0.78, 1.1))):
        zc = (1.52, 2.2) if i == 0 else (1.7, 2.2)
        box("Cup_Body%d" % i, (b - a - 0.004, 0.3, zc[1] - zc[0]), ((a + b) / 2, Y - 0.155, sum(zc) / 2), "M_St_Cabinet", cup, bev=0.004)
        box("Cup_Door%d" % i, (b - a - 0.02, 0.016, zc[1] - zc[0] - 0.02), ((a + b) / 2, Y - 0.312, sum(zc) / 2), "M_St_Cabinet", cup, bev=0.006)
        box("Cup_Pull%d" % i, (0.012, 0.014, 0.08), (b - 0.04, Y - 0.326, zc[0] + 0.08), "M_Metal_Chrome", cup, bev=0.003)
    rice = group("RiceCooker", k, (0.33, y1 - 0.25, top))
    lathe("Rice_Body", [(0, 0), (0.11, 0), (0.125, 0.03), (0.125, 0.15), (0.11, 0.19), (0.05, 0.21), (0, 0.21)], (0, 0, 0), "M_Plastic_White", rice, segs=28, angle=35)
    box("Rice_Panel", (0.09, 0.02, 0.05), (0, -0.12, 0.09), "M_Plastic_Red", rice, bev=0.006)

    # The fridge, with the school-trip form and the family on its door.
    fr = group("Fridge", root, (1.47, Y - 0.33, 0))
    box("Fridge_Body", (0.58, 0.6, 1.62), (0, 0, 0.81 + 0.02), "M_St_Fridge", fr, bev=0.02, segs=3)
    box("Fridge_DoorTop", (0.57, 0.05, 0.5), (0, -0.325, 1.37), "M_St_Fridge", fr, bev=0.014, segs=3)
    box("Fridge_DoorLow", (0.57, 0.05, 1.04), (0, -0.325, 0.585), "M_St_Fridge", fr, bev=0.014, segs=3)
    for z, h in ((1.24, 0.16), (0.96, 0.22)):
        box("Fridge_Pull%d" % int(z * 100), (0.022, 0.03, h), (-0.245, -0.36, z), "M_Metal_Chrome", fr, bev=0.006)
    printed("Fridge_TripForm", fr, "tripform", 0.16, (0.04, -0.3525, 1.0), (0, 4, 0), "M_St_SignsPaper")
    card("Fridge_Photo", fr, 0.13, 0.13, (0.1, -0.3525, 1.42), (0, -5, 0), "M_Photos", atlas.region("photos", "family"))
    card("Fridge_Note", fr, 0.09, 0.09, (-0.1, -0.3525, 1.45), (0, 3, 0), "M_Notes", atlas.region("notes", "sticky_y"))
    for i, (x, z, m) in enumerate(((0.04, 1.1, "M_Pin_Red"), (0.1, 1.48, "M_Pin_Blue"), (-0.1, 1.49, "M_Pin_Green"))):
        cylinder("Fridge_Magnet%d" % i, 0.013, 0.008, (x, -0.356, z), m, fr, rot=(90, 0, 0), verts=14, anchor="center")
    pothos(fr, "Fridge_Plant", (-0.12, 0.05, 1.64), r=0.06, h=0.1, trail=0.22, leaves=8, seed=3)

    # The television in the corner.
    tv = group("TVCorner", root, (-1.47, 1.4, 0), (0, 0, 38))
    box("TVStand_Top", (0.5, 0.38, 0.03), (0, 0, 0.62), "M_Wood_Dark", tv, bev=0.005)
    for sx_ in (-1, 1):
        box("TVStand_Side%d" % sx_, (0.025, 0.36, 0.6), (sx_ * 0.235, 0, 0.3), "M_Wood_Dark", tv, bev=0.003)
    box("TVStand_Shelf", (0.45, 0.34, 0.02), (0, 0, 0.3), "M_Wood_Dark", tv, bev=0.003)
    books_row(tv, "TVBooks", (-0.18, -0.08, 0.31), 0.26, seed=5, height=(0.17, 0.24), depth=(0.12, 0.16))
    bf.crt_tv(tv, (0, 0.02, 0.635), (0, 0, 0))
    screen = bpy.data.objects["TV_Screen"]
    screen.data.materials[0] = dcm.M("M_St_News")

    # The table: breakfast, Mom's pills, Dad's watch.
    tb = group("DiningTable", root, (0.27, 0.42, 0))
    TW, TD, TZ = 1.12, 0.7, 0.72
    legs = [box("Table_Top", (TW, TD, 0.03), (0, 0, TZ - 0.015), "M_Wood_Light", tb, bev=0.008)]
    for a in (-1, 1):
        for b in (-1, 1):
            legs.append(box("Table_Leg%d%d" % (a, b), (0.05, 0.05, TZ - 0.03), (a * (TW / 2 - 0.05), b * (TD / 2 - 0.05), (TZ - 0.03) / 2), "M_Wood_Light", tb, bev=0.006))
        legs.append(box("Table_Apron%d" % a, (TW - 0.12, 0.02, 0.07), (0, a * (TD / 2 - 0.05), TZ - 0.065), "M_Wood_Light", tb, bev=0.003))
    join("Table_Mesh", legs)
    food = group("DAY_Breakfast", tb, (0, 0, TZ))
    bowl("Bowl_Rice", food, (0.1, 0.12, 0), 0.06, "M_Ceramic_White", "M_St_Rice")
    bowl("Bowl_Soup", food, (0.25, 0.1, 0), 0.068, "M_Ceramic_Blue", "M_St_Soup")
    bowl("Bowl_Kimchi", food, (0.17, -0.05, 0), 0.05, "M_Ceramic_White", "M_St_Kimchi")
    bowl("Bowl_Rice2", food, (-0.3, 0.16, 0), 0.06, "M_Ceramic_White", "M_St_Rice")
    for i in range(2):
        cylinder("Chop%d" % i, 0.003, 0.22, (0.34 + i * 0.012, -0.04, 0.004), "M_Metal_Chrome", food, rot=(90, 0, 2 + i), verts=6)
    pl = group("PillBox", tb, (-0.18, -0.08, TZ), (0, 0, 14))
    box("Pill_Case", (0.17, 0.064, 0.024), (0, 0, 0.012), "M_Plastic_Blue", pl, bev=0.004)
    flat("Pill_Lids", pl, 0.16, 0.056, (0, 0, 0.0245), 0, "M_St_Signs", S("pills"))
    bag = group("PharmacyBag", tb, (-0.36, -0.02, TZ), (0, 0, -20))
    box("PharmacyBag_Bag", (0.12, 0.05, 0.16), (0, 0, 0.08), "M_Paper_White", bag, bev=0.012)
    box("PharmacyBag_Cross", (0.04, 0.002, 0.012), (0, -0.026, 0.1), "M_Pin_Green", bag, bev=0)
    box("PharmacyBag_Cross2", (0.012, 0.002, 0.04), (0, -0.026, 0.1), "M_Pin_Green", bag, bev=0)
    mug(tb, "Table_Mug", (0.42, 0.22, TZ), "M_Ceramic_Blue", 30)
    watch(tb, (-0.37, -0.22, TZ + 0.0005), 24)
    dining_chair("Chair_West", root, (-0.52, 0.5, 0), (0, 0, 98))
    dining_chair("Chair_East", root, (1.02, 0.42, 0), (0, 0, -90))
    dining_chair("DAY_Chair_South", root, (0.42, -0.04, 0), (0, 0, 176))
    # On its side between the table and Mom, clear of the table's leg and of her hand.
    dining_chair("NIGHT_Chair_Fallen", root, (0.27, -0.09, 0.2), (0, 90, 176))
    lamp = group("TableLamp", root, (0.27, 0.42, H))
    cable("TableLamp_Cord", [(0, 0, 0), (0, 0, -0.32)], 0.004, "M_Cable", lamp, res=2)
    lathe("TableLamp_Shade", [(0.03, 0), (0.16, -0.1), (0.165, -0.115), (0.155, -0.112), (0.03, -0.012)], (0, 0, -0.32), "M_Plastic_Teal", lamp, segs=30, angle=35)
    sphere("TableLamp_Bulb", 0.035, (0, 0, -0.39), "M_St_Lamp", lamp, seg=14, rings=8)
    # East wall: the front door, the entry, the calendar.
    east = wall_face("FrontDoor", root, (X, 0, 0), "east")
    fy = -(front[0] + front[1]) / 2          # local x on the east wall is -world y
    fw = front[1] - front[0]
    # The head reaches a hair below the leaf's top: a gap there is a bright dash of sky over the door.
    frame_parts = [box("Front_JambL", (0.05, 0.14, 2.07), (fy - fw / 2 + 0.025, 0.05, 0.945), "M_Metal_Gray", east), box("Front_JambR", (0.05, 0.14, 2.07), (fy + fw / 2 - 0.025, 0.05, 0.945), "M_Metal_Gray", east),
                   box("Front_Head", (fw, 0.14, 0.066), (fy, 0.05, 1.947), "M_Metal_Gray", east), box("Front_Sill", (fw, 0.14, 0.03), (fy, 0.05, -0.075), "M_Metal_Gray", east)]
    join("Front_Frame", frame_parts)
    # The leaf and what is screwed to it hang on the hinge, on the right as seen from the kitchen: at night it swings out
    # onto the landing (StoryStage.OpenDoor).
    hinge = fy + fw / 2 - 0.05
    leaf = group("DOOR_Front", east, (hinge, 0.075, 0))
    lx, ly = fy - hinge, -0.075
    box("Front_Leaf", (fw - 0.1, 0.045, 1.98), (lx, ly + 0.06, 0.93), "M_St_FrontDoor", leaf, bev=0.006)
    box("Front_Lock", (0.07, 0.03, 0.19), (lx - fw / 2 + 0.13, ly + 0.03, 1.02), "M_Plastic_Black", leaf, bev=0.01)
    # Low enough to be behind Arin's head at night, and not a bright bar on top of it.
    cable("Front_Handle", [(lx - fw / 2 + 0.13, ly + 0.03, 0.775), (lx - fw / 2 + 0.13, ly - 0.02, 0.775), (lx - fw / 2 + 0.24, ly - 0.02, 0.775)], 0.011, "M_Metal_Chrome", leaf, res=3)
    cylinder("Front_Peep", 0.012, 0.01, (lx, ly + 0.034, 1.42), "M_Metal_Chrome", leaf, rot=(90, 0, 0), verts=14, anchor="center")
    box("Front_MailFlap", (0.24, 0.01, 0.07), (lx, ly + 0.034, 0.14), "M_Metal_Gray", leaf, bev=0.004)
    landing(east, fy)
    socket("Home_Socket", east, 0.1, 0.3)
    printed("Home_Calendar", east, "calendar", 0.36, (-0.28, -0.004, 1.52), (0, 0, 0), "M_St_Signs")
    box("Home_CalendarBar", (0.37, 0.012, 0.016), (-0.28, -0.006, 1.773), "M_Plastic_Red", east, bev=0.003)
    # Its name reads the right way up for whoever comes to it from the kitchen.
    env = group("PROP_Envelope", root, (1.42, -0.86, -0.088), (0, 0, -78))
    box("Envelope_Body", (0.33, 0.185, 0.005), (0, 0, 0.0025), "M_Cover_Red", env, bev=0.001)
    flat("Envelope_Face", env, 0.324, 0.18, (0, 0, 0.0055), 0, "M_St_Signs", S("envelope"))
    slipper(root, "Shoe_L", (1.46, -1.22, -0.09), 82, "M_Leather", 1.05)
    slipper(root, "Shoe_R", (1.46, -1.34, -0.09), 90, "M_Leather", 1.05)
    slipper(root, "Slipper_L", (1.4, -0.46, -0.09), 96, "M_Slipper")
    # South wall: the shoe cabinet, coats and the family photo.
    south = wall_face("SouthWall", root, (0, -Y, 0), "south")
    box("ShoeCab_Body", (0.8, 0.32, 0.78), (-0.72, -0.17, 0.39), "M_Wood_Cherry", south, bev=0.006)
    for i in range(2):
        box("ShoeCab_Door%d" % i, (0.38, 0.016, 0.7), (-0.92 + i * 0.4, -0.336, 0.39), "M_Wood_Cherry_Dark", south, bev=0.006)
        box("ShoeCab_Pull%d" % i, (0.012, 0.014, 0.09), (-0.76 + i * 0.08, -0.35, 0.46), "M_Gold", south, bev=0.003)
    frame(south, "FamilyFrame", (-0.72, -0.005, 1.35), (0, 0, 0), 0.3, 0.3, 0.025, "M_Wood_Dark", atlas.region("photos", "family"))
    rail = bf.hook_rail(south, (0.55, 0, 1.68), (0, 0, 0), hooks=3)
    coat("Coat_Work", south, (0.39, -0.06, 1.62), 0.42, 0.62, "M_St_Uniform")
    coat("Coat_Mom", south, (0.71, -0.06, 1.62), 0.36, 0.78, "M_St_Quilt")

    # The sliding door, pushed open, and the brothers' room behind it.
    sd = group("SlideDoor", root, (-X - T - 0.02, slide[1] + 0.4, 0))
    parts = [box("Slide_StileA", (0.03, 0.05, 1.93), (0, -0.42, 0.965), "M_Wood_Cherry", sd), box("Slide_StileB", (0.03, 0.05, 1.93), (0, 0.42, 0.965), "M_Wood_Cherry", sd)]
    for z in (0.03, 0.5, 1.0, 1.5, 1.9):
        parts.append(box("Slide_Rail%d" % int(z * 100), (0.026, 0.86, 0.045), (0, 0, z), "M_Wood_Cherry", sd))
    parts.append(box("Slide_Mid", (0.02, 0.024, 1.9), (0, 0, 0.96), "M_Wood_Cherry", sd))
    join("Slide_Frame", parts)
    box("Slide_Paper", (0.006, 0.84, 1.88), (0, 0, 0.96), "M_Paper_White", sd, bev=0)
    casing = [box("SlideCase_L", (0.13, 0.05, 1.98), (-X - T / 2, slide[0] - 0.0, 0.99), "M_Wood_Cherry", root), box("SlideCase_R", (0.13, 0.05, 1.98), (-X - T / 2, slide[1], 0.99), "M_Wood_Cherry", root),
              box("SlideCase_T", (0.13, slide[1] - slide[0] + 0.05, 0.05), (-X - T / 2, (slide[0] + slide[1]) / 2, 1.965), "M_Wood_Cherry", root),
              box("SlideCase_B", (0.13, slide[1] - slide[0], 0.018), (-X - T / 2, (slide[0] + slide[1]) / 2, 0.009), "M_Wood_Cherry", root)]
    join("Slide_Casing", casing)
    rm = group("BrothersRoom", root)
    box("Yo_Doyun", (1.0, 1.9, 0.07), (-3.72, -0.62, 0.035), "M_St_Yo", rm, bev=0.03, segs=3)
    quilt = cushion("Yo_Quilt", (1.02, 1.2, 0.1), 0.25, (-3.7, -0.92, 0.11), "M_St_QuiltPrint", rm, rot=(0, 0, 4), cuts=6)
    uv_job(quilt, "box", scale=1 / 0.42)
    cushion("Yo_Pillow", (0.5, 0.3, 0.1), 0.35, (-3.74, 0.18, 0.12), "M_Pillow", rm, rot=(0, 0, -6))
    bed = surface_of(quilt, bpy.data.objects["Yo_Doyun"])
    night_phone(rm, bed, (-3.6, -0.8), 97)
    night_letter(rm, bed)
    ld = group("LowDesk", rm, (-2.72, 0.42, 0))
    box("LowDesk_Top", (0.9, 0.44, 0.03), (0, 0, 0.34), "M_Wood_Pine", ld, bev=0.006)
    for a in (-1, 1):
        box("LowDesk_Leg%d" % a, (0.03, 0.4, 0.32), (a * 0.41, 0, 0.16), "M_Wood_Pine", ld, bev=0.004)
    books_row(ld, "LowDesk_Books", (-0.4, 0.06, 0.355), 0.42, seed=9, height=(0.18, 0.25))
    bp.pen_cup(ld, (0.12, 0.1, 0.355))
    flat("LowDesk_Sheet", ld, 0.21, 0.16, (0.12, -0.08, 0.3565), 8, "M_Notes", atlas.region("notes", "numbers"))
    lampg = group("LowDesk_Lamp", ld, (0.34, 0.08, 0.355))
    lathe("DeskLamp_Base", [(0, 0), (0.055, 0), (0.05, 0.02), (0, 0.022)], (0, 0, 0), "M_Plastic_Blue", lampg, segs=20)
    cable("DeskLamp_Arm", [(0, 0, 0.02), (0.02, 0, 0.2), (-0.08, -0.02, 0.27)], 0.006, "M_Metal_Chrome", lampg)
    lathe("DeskLamp_Shade", [(0.012, 0.03), (0.05, -0.02), (0.056, -0.05), (0.05, -0.05), (0.01, 0.02)], (-0.09, -0.02, 0.27), "M_Plastic_Blue", lampg, segs=20, angle=35)
    bf.backpack(rm, (-2.12, 0.32, 0), (0, 0, -30))
    wn = wall_face("RoomNorth", rm, (-3.0, WY1, 0), "north")
    taped("Room_Poster", wn, 0.42, 0.84, -0.72, 1.35, 1.5, "M_Posters", atlas.region("posters", "concert"), seed=2, corners=4)
    taped("Room_Times", wn, 0.34, 0.585, 0.2, 1.3, -1, "M_Posters", atlas.region("posters", "timetable"), seed=4, corners=4)
    ww = wall_face("RoomWest", rm, (WX0, -0.5, 0), "west")
    bf.hook_rail(ww, (-0.2, 0, 1.62), (0, 0, 0), hooks=3)
    coat("Coat_School", ww, (-0.36, -0.06, 1.56), 0.38, 0.56, "M_St_Cloth")
    coat("Coat_Doyun", ww, (0.0, -0.06, 1.56), 0.42, 0.64, "M_Fabric_Navy")

    for n, p in {"eye_morning": (-1.0, -0.72, 1.55), "door": (1.45, -0.88, 0.3), "tv": (-1.42, 1.32, 0.86), "table": (0.27, 0.42, 0.8),
                 "siwoo": (0.72, -0.62, 0), "mom": (0.42, 0.98, 0), "eye_night": (-2.74, -0.98, 1.0), "night_door": (-1.2, -0.76, 1.06), "eye_window": (-3.16, -0.5, 1.14),
                 "eye_fall": (-1.0, -0.62, 1.42), "mom_down": (0.25, -0.80, 0.0), "arin": (0.88, -0.70, 0), "eye_watch": (-0.22, 0.0, 1.02),
                 "eye_kneel": (-0.56, -0.74, 0.80), "arin_door": (1.63, -0.93, 0.0),
                 "eye_shoes": (0.55, -0.86, 1.2), "window": (-0.36, 1.7, 1.55), "eye_envelope": (0.26, -0.78, 1.12), "envelope": (1.27, -0.86, -0.09),
                 "mom_night": (-0.05, -0.2, 0), "eye_phone": (-3.34, -0.86, 0.78), "phone_night": (-3.565, -0.86, 0.17), "night_window": (-2.95, -1.7, 1.4)}.items():
        mark(root, n, p)


# ================================================================ the juice plant, line 2

def crate_stack(name, parent, pos, rows, cols, rot=0, mat="M_St_Crate"):
    g = group(name, parent, pos, (0, 0, rot))
    parts = [box(name + "_Pallet%d" % i, (0.12, 0.8, 0.12), (-0.42 + i * 0.42, 0, 0.06), "M_Wood_Pine", g, bev=0.004) for i in range(3)]
    parts.append(box(name + "_PalletTop", (1.0, 0.82, 0.03), (0, 0, 0.135), "M_Wood_Pine", g, bev=0.004))
    join(name + "_Pallet", parts)
    crates = []
    for c in range(cols):
        for r in range(rows):
            x = (c - (cols - 1) / 2) * 0.48
            z = 0.15 + r * 0.29 + 0.14
            crates.append(box("%s_Crate%d%d" % (name, c, r), (0.46, 0.72, 0.27), (x, 0, z), mat, g, bev=0.012))
            if mat == "M_St_Crate":
                box("%s_Slot%d%d" % (name, c, r), (0.2, 0.01, 0.06), (x, -0.361, z + 0.05), "M_Plastic_Black", g, bev=0.002)
            else:
                box("%s_Tape%d%d" % (name, c, r), (0.05, 0.725, 0.272), (x, 0, z), "M_Tape", g, bev=0.001)
    join(name + "_Crates", crates)
    return g


def bottle_profile():
    return [(0, 0), (0.03, 0), (0.034, 0.006), (0.034, 0.12), (0.03, 0.15), (0.015, 0.175), (0.014, 0.195), (0, 0.195)]


def bottle(name, parent, pos, full):
    parts = [lathe(name + "_Body", bottle_profile(), pos, "M_St_Juice" if full else "M_St_Rice", parent, segs=12, angle=50)]
    band = lathe(name + "_Label", [(0.0345, 0.035), (0.0352, 0.035), (0.0352, 0.105), (0.0345, 0.105)], pos, "M_St_Signs", parent, segs=12, angle=180)
    uv_job(band, "cyl", rect=S("label"))
    if full:
        parts.append(cylinder(name + "_Cap", 0.0165, 0.02, (pos[0], pos[1], pos[2] + 0.186), "M_St_Cap", parent, verts=10))
    return parts, band


def plant(root):
    X, Y0, Y1, H = 5.0, -3.0, 4.0, 4.2
    T = 0.15
    sh = group("Plant_Shell", root)
    surface("Plant_Floor", (2 * X + 0.3, Y1 - Y0 + 0.3, 0.1), (0, (Y0 + Y1) / 2, -0.05), "M_St_PlantFloor", sh)
    box("Plant_Ceiling", (2 * X + 0.3, Y1 - Y0 + 0.3, 0.1), (0, (Y0 + Y1) / 2, H + 0.05), "M_St_PlantWall", sh, bev=0)
    wins = [(-4.4 + i * 1.85, -4.4 + i * 1.85 + 1.35, 2.45, 3.45) for i in range(5)]
    tunnel = (1.2, 1.9, 0.75, 1.35)
    for tag, z0, z1, mat in (("Low", 0, 1.25, "M_St_PlantWallLow"), ("High", 1.25, H, "M_St_PlantWall")):
        walls("Plant_N" + tag, sh, "x", Y1 + T / 2, -X - T, X + T, z0, z1, mat, wins, T)
        walls("Plant_S" + tag, sh, "x", Y0 - T / 2, -X - T, X + T, z0, z1, mat, [(-1.4, 0.4, 0, 2.3)], T)
        walls("Plant_E" + tag, sh, "y", X + T / 2, Y0, Y1, z0, z1, mat, [tunnel], T)
        walls("Plant_W" + tag, sh, "y", -X - T / 2, Y0, Y1, z0, z1, mat, [tunnel], T)
    bands = [box("Plant_BandN", (2 * X, 0.02, 0.05), (0, Y1 - 0.01, 1.25), "M_St_LineYellow", sh, bev=0), box("Plant_BandE", (0.02, Y1 - Y0, 0.05), (X - 0.01, 0.5, 1.25), "M_St_LineYellow", sh, bev=0),
             box("Plant_BandW", (0.02, Y1 - Y0, 0.05), (-X + 0.01, 0.5, 1.25), "M_St_LineYellow", sh, bev=0)]
    join("Plant_Bands", bands)
    lines = [box("Plant_LineA", (2 * X, 0.08, 0.004), (0, 0.98, 0.002), "M_St_LineYellow", sh, bev=0), box("Plant_LineB", (2 * X, 0.08, 0.004), (0, 2.2, 0.002), "M_St_LineYellow", sh, bev=0),
             box("Plant_LineC", (0.08, 3.9, 0.004), (3.3, -1.0, 0.002), "M_St_LineYellow", sh, bev=0)]
    join("Plant_Lines", lines)
    door = group("Plant_Shutter", root, (-0.5, Y0 - 0.05, 0))
    join("Shutter_Slats", [box("Shutter%d" % i, (1.8, 0.03, 0.15), (0, 0, 0.08 + i * 0.155), "M_Metal_Gray", door, bev=0.01) for i in range(15)])
    # High windows with the hour's sky behind.
    frames = []
    for i, (a, b, c, d) in enumerate(wins):
        cx, cz, w, h = (a + b) / 2, (c + d) / 2, b - a, d - c
        for x in (a + 0.03, cx, b - 0.03):
            frames.append(box("PWin%d_%d" % (i, int(x * 100)), (0.05, 0.1, h), (x, Y1 + T / 2, cz), "M_St_Beam", sh, bev=0.003))
        for z in (c + 0.03, cz, d - 0.03):
            frames.append(box("PWinH%d_%d" % (i, int(z * 100)), (w, 0.1, 0.05), (cx, Y1 + T / 2, z), "M_St_Beam", sh, bev=0.003))
    join("Plant_WindowBars", frames)
    for tag, mat, u in (("DAY", "M_St_SkyDay", (0.01, 0.02, 0.49, 0.98)), ("LATE", "M_St_SkyLate", (0.51, 0.02, 0.99, 0.98))):
        sky = plane(tag + "_Sky", 2 * X, 1.4, (0, Y1 + 0.4, 2.95), mat, sh, rot=(90, 0, 0))
        uv_job(sky, "planar_local", rect=u)
    # Steelwork, pipes and lights under the roof.
    steel = []
    for x in (-3.4, 0.0, 3.4):
        steel.append(box("Beam_%d" % int(x * 10), (0.16, Y1 - Y0, 0.24), (x, 0.5, H - 0.14), "M_St_Beam", sh, bev=0.01))
        for y in (Y1 - 0.1,):
            steel.append(box("Post_%d" % int(x * 10), (0.18, 0.18, H), (x, y, H / 2), "M_St_Beam", sh, bev=0.01))
    join("Plant_Steel", steel)
    pipes = group("Plant_Pipes", root)
    for i, (y, z, r, m) in enumerate(((3.55, 3.7, 0.06, "M_St_Steel"), (3.35, 3.72, 0.045, "M_Plastic_Red"), (3.18, 3.73, 0.035, "M_Gas_Pipe"))):
        cylinder("Pipe_Run%d" % i, r, 2 * X, (-X, y, z), m, pipes, rot=(0, 90, 0), verts=14)
        for x in (-2.6, -0.8, 1.0, 2.8):
            cylinder("Pipe_Clamp%d_%d" % (i, int(x * 10)), r + 0.012, 0.05, (x, y, z), "M_St_SteelDark", pipes, rot=(0, 90, 0), verts=14)
    for x, y in ((-2.2, 0.6), (0.7, 0.6), (3.0, 0.6), (-2.2, 2.6), (0.7, 2.6)):
        i = int((x + 5) * 10 + y * 3)
        tube_light("DAY_Tube%d" % i, root, (x, y, 3.3), chain=0.6, length=1.4)
        tube_light("LATE_Tube%d" % i, root, (x, y, 3.3), "M_St_Tube" if x == 0.7 and y < 1 else "M_St_TubeOff", chain=0.6, length=1.4)

    # The conveyor.
    cv = group("Conveyor", root)
    CY, CZ, CW = 1.55, 0.9, 0.34
    box("Conv_Belt", (2 * X + 0.4, CW, 0.03), (0, CY, CZ - 0.015), "M_St_Belt", cv, bev=0.004)
    rails = []
    for s in (-1, 1):
        rails.append(box("Conv_Side%d" % s, (2 * X, 0.03, 0.13), (0, CY + s * (CW / 2 + 0.02), CZ - 0.05), "M_St_Steel", cv, bev=0.005))
        rails.append(cylinder("Conv_Guide%d" % s, 0.009, 2 * X, (-X, CY + s * 0.075, CZ + 0.1), "M_St_Steel", cv, rot=(0, 90, 0), verts=8))
        for x in range(-4, 5):
            rails.append(box("Conv_Leg%d_%d" % (s, x), (0.05, 0.05, CZ - 0.1), (x + 0.4, CY + s * (CW / 2 + 0.02), (CZ - 0.1) / 2), "M_St_Steel", cv, bev=0.004))
            rails.append(box("Conv_Arm%d_%d" % (s, x), (0.012, 0.11, 0.012), (x + 0.1, CY + s * 0.13, CZ + 0.1), "M_St_Steel", cv, bev=0))
            rails.append(box("Conv_ArmV%d_%d" % (s, x), (0.012, 0.012, 0.12), (x + 0.1, CY + s * 0.185, CZ + 0.05), "M_St_Steel", cv, bev=0))
    join("Conv_Frame", rails)
    join("Conv_Rollers", [cylinder("Conv_Roller%d" % i, 0.028, CW, (-4.9 + i * 0.7, CY - CW / 2, CZ - 0.07), "M_St_SteelDark", cv, rot=(-90, 0, 0), verts=10) for i in range(15)])
    # Bottles: evenly spaced, so moving the whole row by one gap looks endless. Empty up to the filler, full after it.
    GAP = 0.3
    line = group("Conveyor_Bottles", cv)
    bodies, bands_ = [], []
    n = int(2 * X / GAP) + 2
    for i in range(n):
        x = -X - 0.1 + i * GAP
        b, band = bottle("Bottle%02d" % i, line, (x, CY, CZ), x > 2.4)
        bodies += b
        bands_.append(band)
    join("Bottles_Mesh", bodies)
    line["gap"] = GAP
    for s in (-1, 1):
        box("Conv_Tunnel%d" % s, (0.3, 0.62, 0.62), (s * (X + 0.02), CY, CZ + 0.18), "M_St_SteelDark", cv, bev=0.01)
        for k in range(5):
            box("Conv_Strip%d_%d" % (s, k), (0.006, 0.066, 0.36), (s * (X - 0.14), CY - 0.14 + k * 0.07, CZ + 0.2), "M_Rubber_Black", cv, bev=0)

    # The filler, over the belt.
    fl = group("Filler", root, (2.4, CY, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("Filler_Post%d%d" % (sx, sy), (0.07, 0.07, 2.2), (sx * 0.62, sy * 0.4, 1.1), "M_St_Steel", fl, bev=0.006)
    box("Filler_Head", (1.34, 0.9, 0.5), (0, 0, 2.0), "M_St_Steel", fl, bev=0.02)
    box("Filler_Base", (1.34, 0.9, 0.56), (0, 0, 0.3), "M_St_Steel", fl, bev=0.02)
    box("Filler_Band", (1.35, 0.91, 0.07), (0, 0, 1.79), "M_St_LineYellow", fl, bev=0.004)
    box("Filler_Glass", (1.18, 0.008, 0.76), (0, -0.4, 1.36), "M_Glass", fl, bev=0)
    for k in range(6):
        x = -0.45 + k * 0.18
        cylinder("Filler_Nozzle%d" % k, 0.018, 0.42, (x, 0, 1.33), "M_Metal_Chrome", fl, verts=12)
        cylinder("Filler_Valve%d" % k, 0.036, 0.1, (x, 0, 1.6), "M_St_SteelDark", fl, verts=12, bev=0.004)
    printed("Filler_Logo", fl, "logo", 1.0, (0, -0.452, 2.02))
    cylinder("Filler_Beacon", 0.045, 0.1, (-0.5, -0.2, 2.25), "M_LED_Green", fl, verts=16, bev=0.008)
    pn = group("ControlPanel", root, (1.42, 1.12, 0))
    cylinder("Panel_Post", 0.03, 1.1, (0, 0.03, 0), "M_St_SteelDark", pn, verts=14)
    box("Panel_Foot", (0.3, 0.26, 0.03), (0, 0.03, 0.015), "M_St_SteelDark", pn, bev=0.005)
    printed("Panel", pn, "panel", 0.5, (0, -0.03, 1.24), (-14, 0, 0), board=0.06, board_mat="M_St_SteelDark")
    # Tanks at the back and the pipe that feeds the filler.
    tk = group("Tanks", root)
    for i, (x, r, h) in enumerate(((-3.7, 0.62, 2.3), (-2.25, 0.62, 2.3), (4.2, 0.55, 2.0))):
        lathe("Tank%d_Body" % i, [(0, 0.45), (r * 0.5, 0.42), (r, 0.6), (r, h), (r * 0.7, h + 0.18), (0.12, h + 0.24), (0.12, h + 0.32), (0, h + 0.32)], (x, 3.0, 0),
              "M_St_Steel", tk, segs=32, angle=35)
        for a in range(3):
            an = a * 2 * math.pi / 3 + 0.5
            cylinder("Tank%d_Leg%d" % (i, a), 0.035, 0.6, (x + math.cos(an) * r * 0.75, 3.0 + math.sin(an) * r * 0.75, 0), "M_St_SteelDark", tk, verts=10)
        lathe("Tank%d_Ring" % i, [(r, 0), (r + 0.015, 0), (r + 0.015, 0.05), (r, 0.05)], (x, 3.0, h * 0.62), "M_St_SteelDark", tk, segs=32)
        cylinder("Tank%d_Gauge" % i, 0.08, 0.05, (x, 3.0 - r - 0.02, 1.5), "M_Ceramic_White", tk, rot=(90, 0, 0), verts=20, anchor="center", bev=0.006)
    cable("Feed_Pipe", [(-2.25, 3.0, 2.6), (-2.25, 3.0, 3.05), (-1.6, 2.9, 3.1), (1.7, 2.3, 3.1), (2.4, 1.9, 3.05), (2.4, 1.6, 2.7), (2.4, 1.55, 2.2)], 0.05, "M_St_Steel", tk)
    cable("Feed_Link", [(-3.7, 3.0, 2.6), (-3.7, 3.0, 2.95), (-3.0, 3.0, 3.0), (-2.25, 3.0, 2.95)], 0.05, "M_St_Steel", tk)

    # Signs and boards.
    sg = group("LineSign", root, (0.0, 1.55, 2.72))
    printed("LineSign_Front", sg, "line2", 1.35, (0, -0.02, 0), board=0.04, board_mat="M_Metal_Black")
    for s in (-1, 1):
        cylinder("LineSign_Rod%d" % s, 0.007, 1.3, (s * 0.5, 0, 0.2), "M_Metal_Black", sg, verts=6)
    nb = wall_face("NorthBoards", root, (0, Y1, 0), "north")
    printed("Board_Roster", nb, "roster", 1.3, (0.85, -0.03, 1.82), board=0.025)
    printed("Board_Days", nb, "days", 0.62, (1.92, -0.03, 1.86), board=0.025)
    taped("Board_Safety", nb, 0.5, 0.667, -0.5, 1.82, -1, "M_St_Signs", S("safety"), seed=1)
    wall_clock("DAY_Clock", nb, (2.65, -0.01, 1.95), 9, 10, 0.2)
    wall_clock("LATE_Clock", nb, (2.65, -0.01, 1.95), 16, 50, 0.2)
    # Stock: crates of oranges, cartons ready to go, a hand truck.
    crate_stack("Stock_A", root, (-4.1, 0.2, 0), 4, 2, 4)
    crate_stack("Stock_B", root, (-4.1, -1.2, 0), 3, 2, -3, "M_St_Carton")
    crate_stack("Stock_C", root, (4.35, 0.35, 0), 3, 1, 90, "M_St_Carton")
    rnd = random.Random(4)
    for i in range(9):
        sphere("Orange%d" % i, 0.045, (-4.45 + (i % 5) * 0.17, 0.0 + (i // 5) * 0.2 + rnd.uniform(-0.03, 0.03), 1.33), "M_St_Juice", root, seg=12, rings=8)
    # The vending corner.
    vm = group("VendingMachine", root, (4.58, -1.35, 0), (0, 0, -90))
    box("Vend_Body", (0.92, 0.74, 1.86), (0, 0, 0.95), "M_Plastic_Red", vm, bev=0.02, segs=3)
    face = plane("Vend_Face", 0.89, 1.78, (0, -0.372, 0.96), "M_St_Signs", vm, rot=(90, 0, 0))
    uv_job(face, "planar_local", rect=S("vending"))
    for s in (-1, 1):
        box("Vend_Foot%d" % s, (0.1, 0.6, 0.03), (s * 0.35, 0, 0.015), "M_Rubber_Black", vm, bev=0.004)
    eb = wall_face("EastBoards", root, (X, 0, 0), "east")
    taped("East_Safety", eb, 0.42, 0.56, 2.25, 1.75, 1, "M_St_Signs", S("safety"), seed=6)
    taped("East_Notice", eb, 0.3, 0.375, 0.45, 1.6, -2, "M_St_Signs", S("notice"), seed=8)
    trash_bin(root, "Vend_Bin", (4.7, -2.15, 0), "M_Plastic_Blue")
    bench = group("Bench", root, (4.62, -2.72, 0))
    box("Bench_Seat", (0.7, 0.34, 0.04), (0, 0, 0.42), "M_Wood_Pine", bench, bev=0.008)
    for s in (-1, 1):
        box("Bench_Leg%d" % s, (0.04, 0.3, 0.4), (s * 0.28, 0, 0.2), "M_Metal_Black", bench, bev=0.004)
    for n, p in {"eye_plant": (0.0, -0.6, 1.58), "line": (0.4, 1.7, 1.35), "oh": (0.35, 0.72, 0), "taemin": (-0.72, 0.66, 0), "eye_vending": (2.62, -1.42, 1.58),
                 "vending": (4.2, -1.3, 1.2), "taemin_vending": (3.98, -0.72, 0), "eye_late": (-0.9, -0.9, 1.58), "late": (0.7, 2.6, 1.75), "sun": (0, 4.0, 3.0)}.items():
        mark(root, n, p)


# ================================================================ the break room

def break_room(root):
    X, Y0, Y1, H = 2.3, -1.7, 1.9, 2.6
    T = 0.12
    sh = group("Break_Shell", root)
    surface("Break_Floor", (2 * X + 0.2, Y1 - Y0 + 0.2, 0.1), (0, (Y0 + Y1) / 2, -0.05), "M_St_BreakFloor", sh)
    box("Break_Ceiling", (2 * X + 0.2, Y1 - Y0 + 0.2, 0.1), (0, (Y0 + Y1) / 2, H + 0.05), "M_St_BreakWall", sh, bev=0)
    win = (-0.2, 1.5, 1.02, 2.02)
    for tag, z0, z1, mat in (("Low", 0, 0.95, "M_St_BreakLow"), ("High", 0.95, H, "M_St_BreakWall")):
        walls("Break_N" + tag, sh, "x", Y1 + T / 2, -X - T, X + T, z0, z1, mat, [win], T)
        walls("Break_S" + tag, sh, "x", Y0 - T / 2, -X - T, X + T, z0, z1, mat, [], T)
        walls("Break_E" + tag, sh, "y", X + T / 2, Y0, Y1, z0, z1, mat, [], T)
        walls("Break_W" + tag, sh, "y", -X - T / 2, Y0, Y1, z0, z1, mat, [(-1.2, -0.35, 0, 2.02)], T)
    nw = wall_face("BreakNorth", root, (0, Y1, 0), "north")
    w, h, cx, cz = win[1] - win[0], win[3] - win[2], (win[0] + win[1]) / 2, (win[2] + win[3]) / 2
    fr = [box("BWin_L", (0.05, 0.12, h), (win[0] + 0.025, 0.06, cz), "M_PVC", nw), box("BWin_R", (0.05, 0.12, h), (win[1] - 0.025, 0.06, cz), "M_PVC", nw), box("BWin_M", (0.05, 0.08, h), (cx, 0.05, cz), "M_PVC", nw),
          box("BWin_T", (w, 0.12, 0.05), (cx, 0.06, win[3] - 0.025), "M_PVC", nw), box("BWin_B", (w, 0.12, 0.05), (cx, 0.06, win[2] + 0.025), "M_PVC", nw)]
    join("BWin_Frame", fr)
    box("BWin_Glass", (w - 0.08, 0.004, h - 0.08), (cx, 0.07, cz), "M_Glass", nw, bev=0)
    box("BWin_Sill", (w + 0.1, 0.12, 0.025), (cx, -0.05, win[2] - 0.012), "M_Stone_Sill", nw, bev=0.005)
    view = plane("Break_Yard", 5.6, 2.8, (cx, 1.5, 1.62), "M_St_Yard", nw, rot=(90, 0, 0))
    uv_job(view, "planar_local", rect=(0, 0, 1, 1))
    wall_clock("Break_Clock", nw, (cx, -0.005, 2.28), 12, 30, 0.16)
    pothos(nw, "Break_Plant", (win[1] - 0.2, -0.06, win[2]), r=0.055, h=0.09, trail=0.25, leaves=9, seed=7)
    # The counter: microwave, kettle, cup noodles, the menu above.
    ct = group("BreakCounter", root, (-1.35, Y1 - 0.27, 0))
    box("BC_Body", (1.7, 0.5, 0.8), (0, 0, 0.4), "M_St_Cabinet", ct, bev=0.006)
    box("BC_Top", (1.74, 0.54, 0.035), (0, 0, 0.8175), "M_St_Counter", ct, bev=0.006)
    for i in range(3):
        box("BC_Door%d" % i, (0.55, 0.016, 0.68), (-0.565 + i * 0.565, -0.257, 0.42), "M_St_Cabinet", ct, bev=0.006)
        box("BC_Pull%d" % i, (0.1, 0.014, 0.012), (-0.565 + i * 0.565, -0.272, 0.7), "M_Metal_Chrome", ct, bev=0.003)
    mw = group("Microwave", ct, (-0.52, 0.02, 0.835))
    box("MW_Body", (0.5, 0.36, 0.29), (0, 0, 0.15), "M_Plastic_White", mw, bev=0.012)
    mface = plane("MW_Face", 0.49, 0.28, (0, -0.1815, 0.15), "M_St_Signs", mw, rot=(90, 0, 0))
    uv_job(mface, "planar_local", rect=S("microwave"))
    ek = group("ElectricKettle", ct, (0.02, 0.02, 0.835))
    lathe("EK_Body", [(0, 0), (0.075, 0), (0.08, 0.02), (0.065, 0.19), (0.05, 0.21), (0, 0.215)], (0, 0, 0), "M_Metal_Chrome", ek, segs=26, angle=35)
    cable("EK_Handle", [(0.06, 0, 0.19), (0.12, 0, 0.17), (0.12, 0, 0.06), (0.075, 0, 0.04)], 0.01, "M_Plastic_Black", ek)
    for i in range(3):
        for j in range(2 if i < 2 else 1):
            c = lathe("CupStack%d%d" % (i, j), [(0, 0), (0.045, 0), (0.06, 0.1), (0.063, 0.1), (0.063, 0.106), (0, 0.106)], (0.3 + i * 0.14, 0.06, 0.835 + j * 0.107), "M_Labels", ct, segs=22)
            uv_job(c, "cyl", rect=atlas.region("labels", "ramyun"))
    printed("Break_Menu", nw, "menu", 0.62, (-1.62, -0.02, 1.55), board=0.015, board_mat="M_Wood_Light")
    taped("Break_Notice", nw, 0.28, 0.35, -1.05, 1.55, 2, "M_St_Signs", S("notice"), seed=3)
    taped("Break_Safety", nw, 0.36, 0.48, -0.62, 1.6, -1.5, "M_St_Signs", S("safety"), seed=5)
    # The water cooler.
    wc = group("WaterCooler", root, (1.95, Y1 - 0.24, 0))
    box("WC_Body", (0.32, 0.32, 0.98), (0, 0, 0.49), "M_Plastic_White", wc, bev=0.02, segs=3)
    box("WC_Bay", (0.24, 0.02, 0.2), (0, -0.158, 0.74), "M_Plastic_Gray", wc, bev=0.006)
    for s, m in ((-1, "M_Plastic_Blue"), (1, "M_Plastic_Red")):
        box("WC_Tap%d" % s, (0.03, 0.04, 0.03), (s * 0.05, -0.18, 0.8), m, wc, bev=0.006)
    lathe("WC_Bottle", [(0, 0), (0.05, 0), (0.13, 0.08), (0.135, 0.36), (0.1, 0.4), (0, 0.41)], (0, 0, 0.98), "M_St_Water", wc, segs=26, angle=35)
    # Lockers on the east wall: a tier with name cards, a plain tier under it.
    ew = wall_face("Lockers", root, (X, 0, 0), "east")
    box("Lockers_Body", (2.4, 0.44, 1.86), (0.35, -0.22, 0.97), "M_St_Locker", ew, bev=0.01)
    box("Lockers_Plinth", (2.4, 0.42, 0.05), (0.35, -0.21, 0.025), "M_Plastic_Black", ew, bev=0)
    lk = plane("Lockers_Doors", 2.38, 0.87, (0.35, -0.4425, 1.43), "M_St_Signs", ew, rot=(90, 0, 0))
    uv_job(lk, "planar_local", rect=S("lockers"))
    for i in range(4):
        box("Lockers_Low%d" % i, (0.57, 0.014, 0.86), (0.35 - 0.9 + i * 0.6, -0.446, 0.52), "M_St_Locker", ew, bev=0.006)
        box("Lockers_LowPull%d" % i, (0.02, 0.02, 0.09), (0.35 - 0.68 + i * 0.6, -0.46, 0.62), "M_Metal_Chrome", ew, bev=0.004)
    box("Lockers_Box", (0.4, 0.3, 0.22), (0.9, -0.24, 2.01), "M_Kraft", ew, rot=(0, 0, 8), bev=0.006)
    # The door to the line, west.
    we = wall_face("BreakDoor", root, (-X, -0.775, 0), "west")
    join("BDoor_Frame", [box("BDoor_L", (0.05, 0.14, 2.04), (-0.425, 0.06, 1.02), "M_St_Beam", we), box("BDoor_R", (0.05, 0.14, 2.04), (0.425, 0.06, 1.02), "M_St_Beam", we), box("BDoor_T", (0.9, 0.14, 0.066), (0, 0.06, 2.012), "M_St_Beam", we)])
    box("BDoor_Leaf", (0.8, 0.045, 1.98), (0, 0.06, 1.0), "M_St_PlantWallLow", we, bev=0.006)
    box("BDoor_Pane", (0.22, 0.05, 0.6), (0.18, 0.06, 1.5), "M_Window_Dark", we, bev=0.004)
    cable("BDoor_Handle", [(0.33, 0.03, 1.0), (0.33, -0.03, 1.0), (0.22, -0.03, 1.0)], 0.011, "M_Metal_Chrome", we, res=3)
    wp = wall_face("BreakWest", root, (-X, 0.7, 0), "west")
    printed("Break_Days", wp, "days", 0.6, (0, -0.02, 1.7), board=0.02)
    # The table and folding chairs.
    tb = group("BreakTable", root, (0.1, 0.4, 0))
    box("BT_Top", (1.5, 0.76, 0.028), (0, 0, 0.71), "M_St_TableTop", tb, bev=0.008)
    box("BT_Edge", (1.51, 0.77, 0.014), (0, 0, 0.697), "M_Metal_Gray", tb, bev=0.004)
    for a in (-1, 1):
        for b in (-1, 1):
            cylinder("BT_Leg%d%d" % (a, b), 0.016, 0.7, (a * 0.66, b * 0.3, 0), "M_Metal_Chrome", tb, verts=12)
    bp.cup_ramyun(tb, (0.02, -0.12, 0.724))
    bp.banana_milk(tb, (0.24, -0.06, 0.724))
    foil = group("Kimbap", tb, (-0.24, -0.08, 0.724), (0, 0, 24))
    box("Kimbap_Foil", (0.22, 0.09, 0.006), (0, 0, 0.003), "M_Metal_Chrome", foil, bev=0.001)
    for i in range(6):
        cylinder("Kimbap_Rim%d" % i, 0.021, 0.018, (-0.085 + i * 0.033, 0, 0.026), "M_Plastic_Black", foil, rot=(0, 82, 0), verts=14, anchor="center")
        cylinder("Kimbap_Rice%d" % i, 0.018, 0.0185, (-0.085 + i * 0.033, 0, 0.026), "M_St_Rice", foil, rot=(0, 82, 0), verts=12, anchor="center")
    bp.tissue_box(tb, (0.5, 0.18, 0.724), 12)
    mug(tb, "BT_Cup", (-0.5, 0.16, 0.724), "M_Plastic_Red", 60)

    def folding(name, pos, rot):
        g = group(name, root, pos, (0, 0, rot))
        box(name + "_Seat", (0.4, 0.38, 0.035), (0, 0, 0.44), "M_St_ChairRed", g, bev=0.014, segs=3)
        box(name + "_Back", (0.4, 0.025, 0.22), (0, 0.2, 0.74), "M_St_ChairRed", g, rot=(-8, 0, 0), bev=0.012, segs=3)
        bars = []
        for s in (-1, 1):
            bars.append(cable("%s_A%d" % (name, s), [(s * 0.2, -0.2, 0), (s * 0.2, 0.0, 0.42), (s * 0.2, 0.2, 0.84)], 0.011, "M_Metal_Chrome", g, res=2))
            bars.append(cable("%s_B%d" % (name, s), [(s * 0.17, 0.22, 0), (s * 0.17, -0.12, 0.42)], 0.011, "M_Metal_Chrome", g, res=2))
        join(name + "_Bars", bars)
        return g
    folding("BreakChair_N1", (-0.3, 1.02, 0), 176)
    ch = folding("BreakChair_N2", (0.5, 1.05, 0), -172)
    coat("Jacket_Hung", ch, (0, 0.2, 0.88), 0.46, 0.56, "M_St_Uniform", (-8, 0, 0))
    folding("BreakChair_W", (-0.95, 0.42, 0), 92)
    tube_light("Break_TubeA", root, (0.1, 0.9, H - 0.06), length=1.2)
    tube_light("Break_TubeB", root, (0.1, -0.6, H - 0.06), length=1.2)
    for n, p in {"eye_break": (0.12, -0.55, 1.2), "break": (0.2, 1.7, 1.22), "clock": (cx, 1.9, 2.2)}.items():
        mark(root, n, p)


# ================================================================ the night bus

def bus_seat(name, parent, pos):
    """One seat facing +X (the front of the bus)."""
    g = group(name, parent, pos)
    cu = box(name + "_Cushion", (0.42, 0.42, 0.1), (0, 0, 0.42), "M_St_Seat", g, bev=0.03, segs=3)
    bk = box(name + "_Back", (0.09, 0.42, 0.62), (-0.2, 0, 0.78), "M_St_Seat", g, rot=(0, -8, 0), bev=0.035, segs=3)
    for o in (cu, bk):
        uv_job(o, "box", scale=1 / 0.45)
    box(name + "_Shell", (0.03, 0.44, 0.66), (-0.262, 0, 0.76), "M_St_BusLow", g, rot=(0, -8, 0), bev=0.012)
    box(name + "_Foot", (0.3, 0.1, 0.38), (0, 0, 0.19), "M_St_BusLow", g, bev=0.01)
    cable(name + "_Grip", [(-0.25, -0.17, 1.06), (-0.26, -0.15, 1.14), (-0.26, 0.15, 1.14), (-0.25, 0.17, 1.06)], 0.013, "M_St_Pole", g, res=4)
    return g


def bus(root):
    XB, XF, W, H = -2.4, 6.0, 1.22, 2.2
    sh = group("Bus_Shell", root)
    surface("Bus_Floor", (XF - XB, 2 * W, 0.08), ((XB + XF) / 2, 0, -0.04), "M_St_BusFloor", sh)
    box("Bus_Ceiling", (XF - XB, 2 * W, 0.06), ((XB + XF) / 2, 0, H + 0.03), "M_St_BusCeiling", sh, bev=0)
    box("Bus_Rear", (0.08, 2 * W, H), (XB - 0.04, 0, H / 2), "M_St_BusWall", sh, bev=0)
    LO, HI = 0.86, 1.74
    pillars = [XB + 0.02, -1.0, 0.4, 1.8, 3.2, 4.6, XF - 0.05]
    for s in (-1, 1):
        y = s * (W + 0.03)
        box("Bus_Low%d" % s, (XF - XB, 0.06, LO), ((XB + XF) / 2, y, LO / 2), "M_St_BusLow", sh, bev=0)
        box("Bus_High%d" % s, (XF - XB, 0.06, H - HI), ((XB + XF) / 2, y, (H + HI) / 2), "M_St_BusWall", sh, bev=0)
        box("Bus_Sill%d" % s, (XF - XB, 0.1, 0.04), ((XB + XF) / 2, s * (W - 0.02), LO), "M_St_BusWall", sh, bev=0.01)
        parts = [box("Bus_Pillar%d_%d" % (s, i), (0.09, 0.08, HI - LO), (x, y, (LO + HI) / 2), "M_St_BusWall", sh, bev=0.008) for i, x in enumerate(pillars)]
        parts += [box("Bus_Vent%d_%d" % (s, i), (pillars[i + 1] - pillars[i], 0.03, 0.03), ((pillars[i] + pillars[i + 1]) / 2, y, 1.46), "M_Metal_Black", sh, bev=0) for i in range(len(pillars) - 1)]
        join("Bus_Pillars%d" % s, parts)
        box("Bus_Glass%d" % s, (XF - XB - 0.1, 0.005, HI - LO), ((XB + XF) / 2, y, (LO + HI) / 2), "M_St_BusGlass", sh, bev=0)
        city = plane("City_%s" % ("L" if s > 0 else "R"), 26, 5.2, (2, s * 4.4, 1.35), "M_St_City", sh, rot=(90, 0, 0 if s > 0 else 180))
        uv_job(city, "planar_local", rect=(0, 0, 1, 1))
    # Printed ads over the windows, tilted down to the seats.
    left = wall_face("Bus_Left", root, (0, W, 0), "north")
    for name, key, x in (("Ad_Fss", "ad_fss", 1.35), ("Ad_Loan", "ad_loan", 2.5), ("Ad_Pasta", "ad_pasta", 0.2), ("Ad_Map", "ad_pasta", 3.9)):
        hh = 0.36
        ww = hh * atlas_story.aspect(key)
        if name == "Ad_Map":
            continue
        card(name, left, ww, hh, (x, -0.07, 1.98), (14, 0, 0), "M_St_Signs", S(key))
    right = wall_face("Bus_Right", root, (0, -W, 0), "south")
    for name, key, x in (("Ad_Loan2", "ad_loan", -1.2), ("Ad_Route", "map", -2.3), ("Ad_Fss2", "ad_fss", -3.3)):
        hh = 0.36
        card(name, right, hh * atlas_story.aspect(key), hh, (x, -0.07, 1.98), (14, 0, 0), "M_St_Signs", S(key))
    # Seats: doubles on the right, singles on the left.
    st = group("Bus_Seats", root)
    for i, x in enumerate((-0.1, 0.8, 1.7, 2.6, 3.5)):
        for j, y in enumerate((-0.98, -0.54)):
            bus_seat("SeatR%d%d" % (i, j), st, (x, y, 0))
        bus_seat("SeatL%d" % i, st, (x + 0.1, 0.94, 0))
    # Yellow poles, ceiling rails, straps, stop buttons.
    pl = group("Bus_Poles", root)
    # The first on the left stands clear of the passenger behind it, seen from Doyun's seat.
    for i, (x, y) in enumerate(((0.55, -0.3), (2.35, -0.3), (4.15, -0.3), (0.42, 0.7), (2.45, 0.7), (4.2, 0.7))):
        cylinder("Pole%d" % i, 0.017, H, (x, y, 0), "M_St_Pole", pl, verts=14)
        bx = group("StopButton%d" % i, pl, (x - 0.02, y, 1.32))
        box("Stop_Body%d" % i, (0.05, 0.075, 0.085), (0, 0, 0), "M_Plastic_Yellow", bx, bev=0.01)
        card("Stop_Face%d" % i, bx, 0.066, 0.074, (-0.0265, 0, 0), (0, 0, -90), "M_St_Signs", S("stop"))
    for s in (-1, 1):
        cylinder("Rail%d" % s, 0.015, XF - XB - 0.4, (XB + 0.2, s * 0.33, 1.98), "M_St_Pole", pl, rot=(0, 90, 0), verts=12)
    for i in range(11):
        for s in (-1, 1):
            x = -0.5 + i * 0.52
            sg = group("Strap%d_%d" % (i, s), pl, (x, s * 0.33, 1.98))
            box("Strap_Band%d_%d" % (i, s), (0.026, 0.006, 0.2), (0, 0, -0.1), "M_St_Strap", sg, bev=0)
            ring = [(0.048 * math.cos(a), 0, -0.245 + 0.048 * math.sin(a)) for a in [k * 2 * math.pi / 14 for k in range(15)]]
            cable("Strap_Ring%d_%d" % (i, s), ring, 0.008, "M_Plastic_White", sg, res=2, bevel_res=1)
    # The front: windscreen, driver's screen, dashboard, the next-stop display.
    fr = group("Bus_Front", root)
    box("Front_Low", (0.1, 2 * W, 0.95), (XF, 0, 0.475), "M_St_BusLow", fr, bev=0.01)
    box("Front_High", (0.1, 2 * W, 0.42), (XF, 0, H - 0.21), "M_St_BusWall", fr, bev=0.01)
    box("Front_Pillar", (0.06, 0.07, 1.0), (XF, 0.0, 1.4), "M_Metal_Black", fr, bev=0.005)
    box("Front_Glass", (0.006, 2 * W, 0.86), (XF, 0, 1.37), "M_St_BusGlass", fr, bev=0)
    rd = plane("Bus_Road", 9.0, 4.5, (XF + 4.5, 0, 1.35), "M_St_Road", fr, rot=(90, 0, -90))
    uv_job(rd, "planar_local", rect=(0, 0, 1, 1))
    ds = group("DriverScreen", fr, (4.95, 0.62, 0))
    box("Driver_Panel", (0.04, 1.14, 1.15), (0, 0, 0.575), "M_St_BusLow", ds, bev=0.01)
    box("Driver_Glass", (0.01, 1.1, 0.7), (0, 0, 1.52), "M_St_BusGlass", ds, bev=0)
    cylinder("Driver_Post", 0.02, H, (0, -0.57, 0), "M_St_Pole", ds, verts=12)
    box("Driver_Seat", (0.12, 0.46, 0.8), (0.35, 0.06, 1.0), "M_Plastic_Black", ds, bev=0.05, segs=3)
    led = group("NextStop", fr, (4.6, 0.0, 1.98))
    box("NextStop_Box", (0.08, 1.02, 0.24), (0.045, 0, 0), "M_Plastic_Black", led, bev=0.01)
    card("NextStop_Face", led, 0.98, 0.98 / atlas_story.aspect("busled"), (0, 0, 0), (0, 0, -90), "M_St_BusLed", S("busled"))
    fare = group("FareBox", fr, (4.9, -0.45, 0))
    cylinder("Fare_Post", 0.03, 0.95, (0, 0, 0), "M_St_SteelDark", fare, verts=12)
    box("Fare_Reader", (0.1, 0.16, 0.22), (0, 0, 1.05), "M_Plastic_Blue", fare, bev=0.012)
    sphere("Fare_LED", 0.01, (-0.052, 0, 1.1), "M_LED_Green", fare, seg=8, rings=5)
    for i, x in enumerate((-0.6, 1.4, 3.4)):
        g = group("Bus_Light%d" % i, root, (x, 0, H - 0.02))
        box("BusLight_Lens%d" % i, (1.1, 0.24, 0.03), (0, 0, 0), "M_St_Tube", g, bev=0.008)
        box("BusLight_Rim%d" % i, (1.16, 0.3, 0.02), (0, 0, 0.012), "M_Metal_Gray", g, bev=0.005)
    for n, p in {"eye_bus": (0.02, -0.5, 1.16), "bus": (3.6, 0.55, 1.42), "bus_window": (1.4, 2.4, 1.35), "pass_a": (0.86, 0.94, 0.62), "pass_b": (1.7, -0.98, 0.62), "pass_c": (2.7, 0.94, 0.62)}.items():
        mark(root, n, p)


# ================================================================ build, export, preview

SETS = {"home": (home, "SM_St_Home"), "plant": (plant, "SM_St_Plant"), "break": (break_room, "SM_St_Break"), "bus": (bus, "SM_St_Bus")}

SHOTS = {
    "home": [("morning", "eye_morning", "table"), ("door", "eye_morning", "door"), ("tv", "eye_morning", "tv"), ("night", "eye_night", "night_door"), ("fall", "eye_fall", "mom_down"), ("watch", "eye_watch", None)],
    "plant": [("line", "eye_plant", "line"), ("vending", "eye_vending", "vending"), ("late", "eye_late", "late")],
    "break": [("table", "eye_break", "break")],
    "bus": [("seat", "eye_bus", "bus"), ("window", "eye_bus", "bus_window")],
}


def preview(which, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    scn = bpy.context.scene
    scn.render.engine = 'BLENDER_WORKBENCH'
    sd = scn.display.shading
    sd.light, sd.color_type, sd.show_object_outline, sd.show_cavity = 'STUDIO', 'MATERIAL', True, True
    scn.render.resolution_x, scn.render.resolution_y = 1280, 720
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and any(p.name.startswith(("LATE_", "NIGHT_")) for p in [ob] + ([ob.parent] if ob.parent else [])):
            ob.hide_render = True
    for name, eye, target in SHOTS[which]:
        data = bpy.data.cameras.new(name)
        data.sensor_fit = 'VERTICAL'
        data.angle_y = math.radians(65)
        data.clip_start = 0.03
        cam = bpy.data.objects.new(name, data)
        scn.collection.objects.link(cam)
        cam.location = bpy.data.objects["MARK_" + eye].matrix_world.translation
        look(cam, bpy.data.objects["MARK_" + target].matrix_world.translation if target else bpy.data.objects["PROP_Watch"].matrix_world.translation)
        scn.camera = cam
        scn.render.filepath = os.path.join(out_dir, "%s_%s.png" % (which, name))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    which = argv[0]
    build, model = SETS[which]
    dcm.reset()
    for name in ("materials.json", "materials_story.json"):
        dcm.load_materials(os.path.join(HERE, "..", name))
    root = dcm.group(model[3:])
    build(root)
    bpy.context.view_layer.update()
    dcm.finalize_all()
    path = os.path.join(MODELS, model + ".fbx")
    dcm.export_fbx(path, root)
    print("EXPORTED", path, "objects:", len([o for o in bpy.data.objects if o.type == 'MESH']))
    if "--preview" in argv:
        preview(which, argv[argv.index("--preview") + 1])
