"""Build the Story's places (chapter 1's four; chapter 2's motel and hospital) and export each for Unity.

Run one place per process (they are independent, so they can run side by side):
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- home|plant|break|bus|motel|hospital|car|station|floor|street [--preview OUT_DIR]

Writes Assets/_Game/Art/Story/Models/SM_St_<Place>.fbx.

Names Unity looks for (StoryScenePipeline):
    MARK_<name>          an empty where the player's eyes, an actor or a look target goes
    PROP_<name>          something the player clicks
    DAY_ / LATE_ / NIGHT_  shown only at that time of day
    TV_Screen, Watch_Second, Conveyor_Bottles, City_*  parts that move or change
    DOOR_<room>          origin on the hinge; a positive turn about +Z opens it into the room
    CHAIN_ / GLOW_<room>, CURTAIN_Open / CURTAIN_Shut, TRAIN_Window, MONITOR_Screen
"""
import importlib
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.dirname(HERE))   # atlas.py, atlas_story.py

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import atlas  # noqa: E402
import atlas_car  # noqa: E402
import atlas_story  # noqa: E402
import bedroom_furniture as bf  # noqa: E402
import bedroom_props as bp  # noqa: E402
import dcm  # noqa: E402
from bedroom_shell import socket, wall_rects  # noqa: E402
from build_room import look  # noqa: E402
from dcm import box, cable, cushion, cylinder, group, join, lathe, plane, sphere, uv_job  # noqa: E402
from props import book_stack, books_row, card, curtain, drape, flat, frame, mug, pothos, slipper, taped, trash_bin  # noqa: E402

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

    # The sliding door, pushed open, and the brothers' room behind it. In the morning it is shut until Siwoo comes out
    # (StoryStage.OpenSlide).
    sd = group("DOOR_Slide", root, (-X - T - 0.02, slide[1] + 0.4, 0))
    parts = [box("Slide_StileA", (0.03, 0.05, 1.93), (0, -0.42, 0.965), "M_Wood_Cherry", sd), box("Slide_StileB", (0.03, 0.05, 1.93), (0, 0.42, 0.965), "M_Wood_Cherry", sd)]
    for z in (0.03, 0.5, 1.0, 1.5, 1.9):
        parts.append(box("Slide_Rail%d" % int(z * 100), (0.026, 0.86, 0.045), (0, 0, z), "M_Wood_Cherry", sd))
    parts.append(box("Slide_Mid", (0.02, 0.024, 1.9), (0, 0, 0.96), "M_Wood_Cherry", sd))
    join("Slide_Frame", parts)
    box("Slide_Paper", (0.006, 0.84, 1.88), (0, 0, 0.96), "M_Paper_White", sd, bev=0)
    for s in (-1, 1):
        cylinder("Slide_Pull%d" % s, 0.026, 0.008, (s * 0.017, -0.42, 0.92), "M_Gold", sd, rot=(0, 90, 0), verts=20, anchor="center", bev=0.002)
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
                 # Siwoo comes out of the brothers' room; Mom is at the stove from the first moment.
                 "siwoo": (-1.62, -0.80, 0), "siwoo_from": (-2.36, -0.76, 0), "eye_room": (-0.12, -0.92, 1.55), "slide_open": (-X - T - 0.02, slide[1] + 0.4, 0), "mom": (0.56, 0.98, 0), "stove": (0.66, 1.42, 0.95), "eye_night": (-2.74, -0.98, 1.0), "night_door": (-1.2, -0.76, 1.06), "eye_window": (-3.16, -0.5, 1.14),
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
    for n, p in {"eye_plant": (0.0, -0.6, 1.58), "line": (0.4, 1.7, 1.35), "oh": (0.35, 0.72, 0), "taemin": (-0.72, 0.66, 0), "taemin_from": (-3.0, 0.3, 0), "eye_vending": (2.62, -1.42, 1.58),
                 "vending": (4.2, -1.3, 1.2), "taemin_vending": (3.98, -0.72, 0), "eye_late": (-0.9, -0.9, 1.58), "late": (0.7, 2.6, 1.75), "sun": (0, 4.0, 3.0)}.items():
        mark(root, n, p)


# ================================================================ the break room

# The hollow low locker, second from the north: its middle along y, its half width, its floor and roof, its back.
BAY_Y, BAY_W, BAY_Z, BAY_BACK = -0.05, 0.28, (0.10, 0.94), 2.24


def open_bay(body, ew):
    """Cuts Taemin's bay out of the locker block, which keeps its own bevelled edges."""
    cut = box("Lockers_Cut", (BAY_W * 2, 0.5, BAY_Z[1] - BAY_Z[0]), (-BAY_Y, BAY_BACK - 2.3 - 0.25, sum(BAY_Z) / 2), "M_St_Locker", ew, bev=0)
    mod = body.modifiers.new("Bay", 'BOOLEAN')
    mod.operation, mod.object, mod.solver = 'DIFFERENCE', cut, 'EXACT'
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    body.modifiers.clear()
    body.data = me
    bpy.data.objects.remove(cut)


def taemin_locker(root):
    """His door (hinged on the right as one faces it, so that it swings into the room) and what is behind it."""
    front, z = 1.854, 0.52
    door = group("DOOR_TaeminLocker", root, (front, BAY_Y - 0.285, z))
    box("TLDoor_Leaf", (0.014, 0.57, 0.86), (0, 0.285, 0), "M_St_Locker", door, bev=0.006)
    # By day it looks like its neighbours, its pull on the same side; at night the pull is on the free side, with his card.
    box("DAY_TLDoor_Pull", (0.02, 0.02, 0.09), (-0.014, 0.065, 0.1), "M_Metal_Chrome", door, bev=0.004)
    box("NIGHT_TLDoor_Pull", (0.02, 0.02, 0.09), (-0.014, 0.505, 0.1), "M_Metal_Chrome", door, bev=0.004)
    w, h = atlas_story.SIZE
    x0, y0 = atlas_story.SIGNS["lockers"][:2]
    u = (x0 + 5 * 128 + 22, x0 + 6 * 128 - 22)          # his name card, as on the upper door
    name = group("NIGHT_TLDoor_Name", door, (-0.0105, 0.285, 0.3), (0, 0, -90))
    card("TLDoor_Card", name, 0.17, 0.073, (0, 0, 0), (0, 0, 0), "M_St_Signs", (u[0] / w, 1 - (y0 + 144) / h, u[1] / w, 1 - (y0 + 108) / h))
    # Inside: a dark back, a shelf, and the things.
    g = group("Taemin_Bay", root)
    box("TLBay_Back", (0.006, BAY_W * 2 - 0.006, BAY_Z[1] - BAY_Z[0] - 0.006), (BAY_BACK - 0.007, BAY_Y, sum(BAY_Z) / 2), "M_St_StnLockerDark", g, bev=0)
    box("TLBay_Shelf", (0.3, BAY_W * 2 - 0.004, 0.018), (2.08, BAY_Y, 0.555), "M_St_Locker", g, bev=0.003)
    # The sports bag on the floor of the bay.
    bag = group("TL_Bag", g, (2.05, BAY_Y + 0.01, BAY_Z[0] + 0.004), (0, 0, 4))
    cushion("TLBag_Body", (0.27, 0.45, 0.24), 0.22, (0, 0, 0.125), "M_Fabric_Navy", bag, cuts=4, levels=2)
    box("TLBag_Zip", (0.012, 0.36, 0.006), (-0.03, 0, 0.262), "M_Metal_Chrome", bag, bev=0.002)
    box("TLBag_Band", (0.006, 0.4, 0.035), (-0.151, 0, 0.13), "M_Plastic_Red", bag, bev=0.002)
    for s in (-1, 1):
        cable("TLBag_Strap%d" % s, [(s * 0.075, -0.12, 0.23), (s * 0.12, -0.06, 0.31), (s * 0.12, 0.06, 0.31), (s * 0.075, 0.12, 0.23)], 0.012, "M_Plastic_Black", bag, res=4, bevel_res=1)
    top = 0.565
    # The brown padded envelope, its mouth to the front, notes coming out of it.
    cash = group("PROP_Cash", root, (2.04, BAY_Y + 0.13, top), (0, 0, 8))
    cushion("Cash_Envelope", (0.22, 0.14, 0.04), 0.3, (0.015, 0, 0.022), "M_Kraft", cash, cuts=3, levels=1)
    for i in range(5):
        x, y, a = -0.108 - (i % 2) * 0.016, -0.024 + i * 0.012, (i - 2) * 9
        box("Cash_Note%d" % i, (0.12, 0.072, 0.0025), (x, y, 0.014 + i * 0.005), "M_Cover_Yellow", cash, rot=(0, 0, a), bev=0)
        box("Cash_Band%d" % i, (0.012, 0.072, 0.001), (x - 0.04, y, 0.0165 + i * 0.005), "M_Fabric_Mustard", cash, rot=(0, 0, a), bev=0)
        box("Cash_Mark%d" % i, (0.024, 0.032, 0.001), (x - 0.016, y, 0.0165 + i * 0.005), "M_Paper_Envelope", cash, rot=(0, 0, a), bev=0)
    # Coffee vouchers, a thick stack with a rubber band round it.
    v = group("PROP_Vouchers", root, (1.99, BAY_Y - 0.04, top), (0, 0, -12))
    for i in range(7):
        box("Voucher_Leaf%d" % i, (0.068, 0.152, 0.005), ((i % 3) * 0.002 - 0.002, (i % 2) * 0.003, 0.003 + i * 0.006), "M_Paper_Envelope", v, rot=(0, 0, (i % 3 - 1) * 2), bev=0)
    flat("Voucher_Top", v, 0.148, 0.148 / atlas_car.aspect("coupon"), (0, 0, 0.0455), -90, "M_St_CarSigns", atlas_car.region("coupon"), thickness=0.002)
    box("Voucher_Band", (0.075, 0.007, 0.0015), (0, -0.052, 0.0478), "M_Plastic_Yellow", v, bev=0)
    for s in (-1, 1):
        box("Voucher_BandSide%d" % s, (0.002, 0.007, 0.048), (s * 0.037, -0.052, 0.024), "M_Plastic_Yellow", v, bev=0)
    # The cheap notebook, its blue cover worn at the corners.
    nb = group("PROP_Notebook", root, (2.02, BAY_Y - 0.17, top), (0, 0, 9))
    box("Notebook_Pages", (0.135, 0.175, 0.012), (0, 0, 0.0075), "M_Paper_White", nb, bev=0.001)
    box("Notebook_Back", (0.142, 0.18, 0.002), (0, 0, 0.001), "M_Cover_Blue", nb, bev=0)
    box("Notebook_Cover", (0.142, 0.18, 0.003), (0, 0, 0.0155), "M_Cover_Blue", nb, bev=0.001)
    box("Notebook_Label", (0.045, 0.08, 0.001), (0.01, 0.005, 0.0176), "M_Paper_Envelope", nb, bev=0)
    for i, (x, y, a) in enumerate(((-0.064, -0.083, 40), (-0.064, 0.083, -40), (0.064, -0.083, -40))):
        box("Notebook_Wear%d" % i, (0.022, 0.009, 0.001), (x, y, 0.0177), "M_Paper_Envelope", nb, rot=(0, 0, a), bev=0)
    box("Notebook_Spine", (0.142, 0.014, 0.018), (0, -0.089, 0.0092), "M_Fabric_Navy", nb, bev=0.002)


def night_table(tb, counter):
    """What lies on the table at 23:00 instead of lunch, and the first-aid box got out on the counter."""
    g = group("NIGHT_Break_Table", tb)
    mug(g, "BR_MugA", (-0.56, -0.13, 0.724), "M_Ceramic_Blue", 30)
    mug(g, "BR_MugB", (-0.1, 0.24, 0.724), "M_Ceramic_White", -120)
    pack = group("BR_Crackers", g, (-0.25, -0.1, 0.724), (0, 0, 18))
    box("BRPack_Body", (0.15, 0.085, 0.034), (0.03, 0, 0.018), "M_Plastic_Red", pack, bev=0.01)
    box("BRPack_Band", (0.05, 0.087, 0.036), (0.045, 0, 0.018), "M_Cover_Yellow", pack, bev=0.008)
    for s in (-1, 1):
        box("BRPack_Torn%d" % s, (0.035, 0.006, 0.03), (-0.058, s * 0.042, 0.017), "M_Metal_Chrome", pack, rot=(0, 0, -s * 18), bev=0)
    for i, (x, y, z, a) in enumerate(((-0.06, 0.0, 0.006, 0), (-0.082, 0.004, 0.011, 8), (-0.14, -0.04, 0.005, 35), (-0.11, 0.055, 0.005, -20))):
        box("BRPack_Cracker%d" % i, (0.046, 0.046, 0.006), (x, y, z), "M_St_Carton", pack, rot=(0, 0, a), bev=0.002)
    for name, mat, at, a, ln in (("BR_Pen", "M_Plastic_Blue", (0.02, -0.02), 62, 0.14), ("BR_Marker", "M_Plastic_Red", (0.1, -0.13), 104, 0.125)):
        r = 0.0045 if name == "BR_Pen" else 0.009
        pen = group(name, g, (at[0], at[1], 0.724 + r), (0, 0, a))
        cylinder(name + "_Body", r, ln * 0.68, (-ln / 2, 0, 0), "M_Plastic_White" if name == "BR_Pen" else mat, pen, rot=(0, 90, 0), verts=10)
        cylinder(name + "_Cap", r * 1.12, ln * 0.32, (ln * 0.18, 0, 0), mat, pen, rot=(0, 90, 0), verts=10)
    aid = group("NIGHT_FirstAid", counter, (0.755, -0.06, 0.835), (0, 0, -6))
    box("Aid_Box", (0.18, 0.28, 0.17), (0, 0, 0.085), "M_Plastic_White", aid, bev=0.02)
    box("Aid_Seam", (0.183, 0.283, 0.006), (0, 0, 0.125), "M_Plastic_Gray", aid, bev=0.001)
    for s in ((0.035, 0.002, 0.1), (0.1, 0.002, 0.035)):
        box("Aid_Cross%d" % int(s[0] * 1000), s, (0, -0.1415, 0.068), "M_Plastic_Red", aid, bev=0)
    cable("Aid_Handle", [(-0.05, 0, 0.17), (-0.04, 0, 0.2), (0.04, 0, 0.2), (0.05, 0, 0.17)], 0.008, "M_Plastic_Gray", aid, res=4, bevel_res=1)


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
    for pre, mat in (("DAY_", "M_St_Yard"), ("NIGHT_", "M_St_YardNight")):
        backdrop(pre + "Break_Yard", nw, 5.6, 2.8, (cx, 1.5, 1.62), mat)
    turning_clock("CLOCKB", "Break_Clock", nw, (cx, -0.005, 2.28), 0.16)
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
    # The wall phone between the posters and the window, the card of extensions over it.
    wp = group("PROP_WallPhone", nw, (-0.325, -0.002, 1.36))
    box("WPh_Base", (0.135, 0.035, 0.235), (0, -0.018, 0), "M_St_WallPhone", wp, bev=0.014, segs=3)
    box("WPh_Handset", (0.045, 0.03, 0.2), (-0.033, -0.056, 0.008), "M_St_WallPhone", wp, bev=0.014, segs=3)
    for z in (-0.072, 0.088):
        box("WPh_Cup%d" % int(z * 1000 + 100), (0.056, 0.032, 0.055), (-0.033, -0.047, z), "M_St_WallPhone", wp, bev=0.016, segs=3)
    for r in range(4):
        for c in range(3):
            box("WPh_Key%d%d" % (r, c), (0.015, 0.008, 0.015), (0.008 + c * 0.021, -0.038, 0.035 - r * 0.023), "M_Plastic_Black", wp, bev=0.002)
    box("WPh_Light", (0.045, 0.006, 0.012), (0.029, -0.037, 0.082), "M_Plastic_Red", wp, bev=0.002)
    coil = [(-0.033 + 0.011 * math.cos(i / 90 * 24 * math.pi), -0.035 + 0.011 * math.sin(i / 90 * 24 * math.pi),
             -0.105 - 0.19 * math.sin(i / 90 * math.pi)) for i in range(91)]
    coil = [(x + 0.07 * i / 90, y, z) for i, (x, y, z) in enumerate(coil)]
    cable("WPh_Cord", coil, 0.0026, "M_Plastic_Black", wp, res=2, bevel_res=0)
    box("WPh_Card", (0.135, 0.004, 0.15), (0, -0.002, 0.215), "M_Paper_White", wp, bev=0.001)
    box("WPh_CardHead", (0.135, 0.002, 0.028), (0, -0.005, 0.276), "M_Cover_Red", wp, bev=0)
    for i in range(5):
        box("WPh_Name%d" % i, (0.05 - 0.006 * (i % 2), 0.002, 0.007), (-0.028, -0.005, 0.242 - i * 0.022), "M_Plastic_Black", wp, bev=0)
        box("WPh_Ext%d" % i, (0.028, 0.002, 0.007), (0.04, -0.005, 0.242 - i * 0.022), "M_Plastic_Blue", wp, bev=0)
    box("WPh_Pin", (0.012, 0.008, 0.012), (0, -0.008, 0.29), "M_Metal_Chrome", wp, bev=0.003)
    # The water cooler.
    wc = group("WaterCooler", root, (1.95, Y1 - 0.24, 0))
    box("WC_Body", (0.32, 0.32, 0.98), (0, 0, 0.49), "M_Plastic_White", wc, bev=0.02, segs=3)
    box("WC_Bay", (0.24, 0.02, 0.2), (0, -0.158, 0.74), "M_Plastic_Gray", wc, bev=0.006)
    for s, m in ((-1, "M_Plastic_Blue"), (1, "M_Plastic_Red")):
        box("WC_Tap%d" % s, (0.03, 0.04, 0.03), (s * 0.05, -0.18, 0.8), m, wc, bev=0.006)
    lathe("WC_Bottle", [(0, 0), (0.05, 0), (0.13, 0.08), (0.135, 0.36), (0.1, 0.4), (0, 0.41)], (0, 0, 0.98), "M_St_Water", wc, segs=26, angle=35)
    # Lockers on the east wall: a tier with name cards, a plain tier under it. One of the low ones is hollow: Taemin's.
    ew = wall_face("Lockers", root, (X, 0, 0), "east")
    body = box("Lockers_Body", (2.4, 0.44, 1.86), (0.35, -0.22, 0.97), "M_St_Locker", ew, bev=0.01)
    open_bay(body, ew)
    box("Lockers_Plinth", (2.4, 0.42, 0.05), (0.35, -0.21, 0.025), "M_Plastic_Black", ew, bev=0)
    lk = plane("Lockers_Doors", 2.38, 0.87, (0.35, -0.4425, 1.43), "M_St_Signs", ew, rot=(90, 0, 0))
    uv_job(lk, "planar_local", rect=S("lockers"))
    for i in range(4):
        if i == 1:
            continue            # Taemin's: a door of its own (taemin_locker)
        box("Lockers_Low%d" % i, (0.57, 0.014, 0.86), (0.35 - 0.9 + i * 0.6, -0.446, 0.52), "M_St_Locker", ew, bev=0.006)
        box("Lockers_LowPull%d" % i, (0.02, 0.02, 0.09), (0.35 - 0.68 + i * 0.6, -0.46, 0.62), "M_Metal_Chrome", ew, bev=0.004)
    box("Lockers_Box", (0.4, 0.3, 0.22), (0.9, -0.24, 2.01), "M_Kraft", ew, rot=(0, 0, 8), bev=0.006)
    taemin_locker(root)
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
    lunch = group("DAY_Break_Lunch", tb)
    bp.cup_ramyun(lunch, (0.02, -0.12, 0.724))
    bp.banana_milk(lunch, (0.24, -0.06, 0.724))
    foil = group("Kimbap", lunch, (-0.24, -0.08, 0.724), (0, 0, 24))
    box("Kimbap_Foil", (0.22, 0.09, 0.006), (0, 0, 0.003), "M_Metal_Chrome", foil, bev=0.001)
    for i in range(6):
        cylinder("Kimbap_Rim%d" % i, 0.021, 0.018, (-0.085 + i * 0.033, 0, 0.026), "M_Plastic_Black", foil, rot=(0, 82, 0), verts=14, anchor="center")
        cylinder("Kimbap_Rice%d" % i, 0.018, 0.0185, (-0.085 + i * 0.033, 0, 0.026), "M_St_Rice", foil, rot=(0, 82, 0), verts=12, anchor="center")
    bp.tissue_box(tb, (0.5, 0.18, 0.724), 12)
    mug(tb, "BT_Cup", (-0.5, 0.16, 0.724), "M_Plastic_Red", 60)
    # Chapter 3: his own phone, and the lenders' letter with his list on its back. The stage hides them until then.
    ph = group("PROP_MyPhone", tb, (0.41, -0.03, 0.724), (0, 0, -14))
    box("MyPhone_Body", (0.08, 0.166, 0.009), (0, 0, 0.0045), "M_Plastic_Black", ph, bev=0.004, segs=3)
    flat("MyPhone_Screen", ph, 0.073, 0.157, (0, 0, 0.0093), 0, "M_St_Phone", (0, 0, 1, 1))
    red = group("PROP_RedLetter", tb, (0.15, 0.2, 0.724), (0, 0, 10))
    box("RedLetter_Body", (0.24, 0.135, 0.004), (0, 0, 0.002), "M_Cover_Red", red, bev=0.001)
    flat("RedLetter_Print", red, 0.234, 0.13, (0, 0, 0.0043), 0, "M_St_Signs", S("envelope"))
    night_table(tb, ct)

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
    for n, p in {"eye_break": (0.12, -0.55, 1.2), "break": (0.2, 1.7, 1.22), "clock": (cx, 1.9, 2.2),
                 "wallphone": (-0.325, 1.86, 1.38), "eye_wallphone": (-0.3, 1.3, 1.5), "eye_counter": (-0.15, -0.25, 1.5),
                 "taemin_break": (-0.76, 1.12, 0.0), "counter": (-0.76, 1.12, 1.55),
                 # Chapter 5, at night.
                 "eye_night_br": (0.12, -0.55, 1.24), "oh_br": (0.12, 1.57, 0.0), "taemin_br": (-0.95, 0.42, 0.0), "taemin_door_br": (-1.55, -0.72, 0.0),
                 "seo_br": (-1.5, -0.75, 0.0), "door_br": (-2.3, -0.775, 1.3), "eye_door_br": (0.5, -0.6, 1.5), "eye_locker_br": (0.95, 0.35, 1.25),
                 "locker_br": (2.05, -0.05, 0.52), "window_br": (cx, Y1, cz), "table_br": (0.1, 0.25, 0.73)}.items():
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


# ================================================================ chapter 2: shared by the motel and the hospital

S2 = atlas_story.region2


def soft(name, size, puff=0.35, pos=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), cuts=2):
    """A cushion, lighter than chapter 1's."""
    return cushion(name, size, puff, pos, mat, parent, rot=rot, cuts=cuts, levels=2 if name.startswith(("Bed_", "Mom_Pillow", "Stool")) else 1)


def light_curtain(name, parent, x_outer, x_inner, ztop, zbot, y, folds, mat):
    ob = curtain(name, parent, x_outer, x_inner, ztop, zbot, y, folds=folds, mat=mat)
    ob.modifiers.new("Lighter", 'DECIMATE').ratio = 0.28
    return ob


def paper(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_Signs2"):
    """A printed sheet from the second atlas, `w` metres wide, facing local -Y."""
    return card(name, parent, w, w / atlas_story.aspect2(key), pos, rot, mat, S2(key))


def lying(name, parent, key, w, pos, spin=0, mat="M_St_Signs2", thickness=0.0):
    """The same, lying face up, its top toward +Y."""
    return flat(name, parent, w, w / atlas_story.aspect2(key), pos, spin, mat, S2(key), thickness=thickness)


def backdrop(name, parent, w, h, pos, mat, rot=(90, 0, 0)):
    p = plane(name, w, h, pos, mat, parent, rot=rot)
    uv_job(p, "planar_local", rect=(0, 0, 1, 1))
    return p


def casing(name, parent, x, y, w, h, depth, mat="M_Wood_Cherry", band=0.06, z=0.0, sill=False):
    """The flat trim round an opening in a wall that runs along x: centred on x, its face toward y's sign."""
    parts = [box(name + "_L", (band, depth, h), (x - w / 2 - band / 2, y, z + h / 2), mat, parent, bev=0.003),
             box(name + "_R", (band, depth, h), (x + w / 2 + band / 2, y, z + h / 2), mat, parent, bev=0.003),
             box(name + "_T", (w + band * 2, depth, band), (x, y, z + h + band / 2), mat, parent, bev=0.003)]
    if sill:
        parts.append(box(name + "_B", (w + band * 2, depth, band), (x, y, z - band / 2), mat, parent, bev=0.003))
    return join(name, parts)


def window_frame(name, parent, w, h, glass="M_St_GlassNight", mat="M_PVC", sill=True, depth=0.09):
    """A two-leaf window in a wall group (local -Y into the room), centred on the group."""
    parts = [box(name + "_L", (0.04, depth, h), (-w / 2 + 0.02, 0, 0), mat, parent), box(name + "_R", (0.04, depth, h), (w / 2 - 0.02, 0, 0), mat, parent),
             box(name + "_T", (w, depth, 0.04), (0, 0, h / 2 - 0.02), mat, parent), box(name + "_B", (w, depth, 0.04), (0, 0, -h / 2 + 0.02), mat, parent),
             box(name + "_M", (0.045, 0.05, h), (0, -0.01, 0), mat, parent)]
    join(name + "_Frame", parts)
    box(name + "_Glass", (w - 0.06, 0.004, h - 0.06), (0, 0.015, 0), glass, parent, bev=0)
    if sill:
        box(name + "_Sill", (w + 0.08, 0.12, 0.025), (0, -0.075, -h / 2 - 0.012), "M_Stone_Sill", parent, bev=0.004)


def round_light(name, parent, pos, mat, r=0.17):
    """A flush round ceiling light; pos is on the ceiling."""
    g = group(name, parent, pos)
    lathe(name + "_Rim", [(0, 0), (r + 0.02, 0), (r + 0.02, -0.02), (r, -0.025), (0, -0.025)], (0, 0, 0), "M_Metal_Gray", g, segs=28, angle=35)
    lathe(name + "_Dome", [(0, -0.02), (r - 0.005, -0.02), (r * 0.85, -0.05), (r * 0.5, -0.07), (0, -0.078)], (0, 0, 0), mat, g, segs=28, angle=50)
    return g


def holed_pane(name, parent, x0, x1, z0, z1, cx, cz, r, y, mat, seg=40):
    """A pane in the XZ plane facing -Y, with a round hole in it."""
    bm = bmesh.new()
    angles = [k * 2 * math.pi / seg for k in range(seg)]
    angles += [math.atan2(z - cz, x - cx) % (2 * math.pi) for x in (x0, x1) for z in (z0, z1)]
    angles = sorted(set(angles))
    rim = []
    for a in angles:
        c, s = math.cos(a), math.sin(a)
        reach = min(((x1 - cx) if c > 0 else (x0 - cx)) / c if abs(c) > 1e-9 else 1e9,
                    ((z1 - cz) if s > 0 else (z0 - cz)) / s if abs(s) > 1e-9 else 1e9)
        rim.append((bm.verts.new((cx + c * r, y, cz + s * r)), bm.verts.new((cx + c * reach, y, cz + s * reach))))
    for (i0, o0), (i1, o1) in zip(rim, rim[1:] + rim[:1]):
        bm.faces.new((i0, o0, o1, i1))
    return dcm.mesh_object(name, bm, mat, parent, (0, 0, 0), (0, 0, 0))


def ring(name, parent, centre, r, thick, mat, turn="y", segs=14):
    """A closed wire loop: in the XZ plane ("y"), the XY plane ("z") or the YZ plane ("x")."""
    pts = []
    for k in range(segs + 1):
        a = k * 2 * math.pi / segs
        c, s = r * math.cos(a), r * math.sin(a)
        d = {"y": (c, 0, s), "z": (c, s, 0), "x": (0, c, s)}[turn]
        pts.append(tuple(centre[i] + d[i] for i in range(3)))
    return cable(name, pts, thick, mat, parent, res=2, bevel_res=1)


# ================================================================ the motel by the tracks, third floor

def turning_clock(prefix, name, parent, pos, r, second=False):
    """A wall clock whose hands the game turns: each its own object, its origin at the clock's centre, modelled at 12.
    A positive turn about the hand's local +Y (into the wall) is clockwise to whoever reads it."""
    g = wall_clock(name, parent, pos, 12, 0, r=r)
    for part in ("Hour", "Minute"):
        bpy.data.objects.remove(bpy.data.objects[name + "_" + part])
    bpy.data.objects[name + "_Pin"].location.y = -0.046
    hands = [("Hour", r * 0.5, 0.012, -0.0392, 0.003, "M_Plastic_Black", 0.0), ("Minute", r * 0.76, 0.008, -0.0424, 0.003, "M_Plastic_Black", 0.0)]
    if second:
        hands.append(("Second", r * 0.82, 0.003, -0.045, 0.0015, "M_St_SecondHand", r * 0.18))
    for part, length, width, y, depth, mat, tail in hands:
        hand = box("%s_%s" % (prefix, part), (width, depth, length + tail), (0, y, 0), mat, g, bev=0)
        hand.data.transform(Matrix.Translation((0, 0, (length - tail) / 2)))
    return g


def motel_door(name, parent, w, h):
    """A door leaf in a group on its hinge, at the room side of the wall: the leaf runs along local +X, from local
    y -0.04 (the corridor's side) to 0 (the room's)."""
    box(name + "_Leaf", (w, 0.04, h), (w / 2, -0.02, h / 2 + 0.008), "M_Wood_Cherry", parent, bev=0.005)
    panels = []
    for i, (z, hh) in enumerate(((0.5, 0.66), (1.72, 0.46))):
        panels.append(box("%s_Panel%d" % (name, i), (w - 0.24, 0.012, hh), (w / 2, -0.043, z), "M_Wood_Cherry_Dark", parent, bev=0.005))
    join(name + "_Panels", panels)
    for side, y in (("Out", -0.04), ("In", 0.0)):
        s = -1 if side == "Out" else 1
        cylinder("%s_Rose%s" % (name, side), 0.034, 0.014, (w - 0.09, y + s * 0.006, 1.0), "M_Gold", parent, rot=(90, 0, 0), verts=16, anchor="center", bev=0.003)
        cable("%s_Handle%s" % (name, side), [(w - 0.09, y + s * 0.01, 1.0), (w - 0.09, y + s * 0.055, 1.0), (w - 0.2, y + s * 0.055, 1.0)],
              0.012, "M_Gold", parent, res=3)
        cylinder("%s_Peep%s" % (name, side), 0.018, 0.012, (w / 2, y + s * 0.012, 1.5), "M_Metal_Chrome", parent, rot=(90, 0, 0), verts=16, anchor="center", bev=0.002)
        cylinder("%s_PeepEye%s" % (name, side), 0.008, 0.014, (w / 2, y + s * 0.013, 1.5), "M_Plastic_Black", parent, rot=(90, 0, 0), verts=12, anchor="center")
    for i, z in enumerate((0.25, 1.05, 1.82)):
        cylinder("%s_Hinge%d" % (name, i), 0.008, 0.1, (0.004, 0.004, z), "M_Metal_Chrome", parent, verts=8)


# As far as a chain lets a door go, in degrees (StoryStage.Motel.cs opens it so far: OnTheChain).
ON_THE_CHAIN = 15


def chain(name, root, hinge, plate_x, z):
    """A door chain, stretched from its plate on the wall inside to the keeper on a door that stands open as far as it
    lets it. (On a shut door nobody can see it: it is on the room's side.)"""
    a = math.radians(ON_THE_CHAIN)
    plate = Vector((plate_x, hinge[1] + 0.004, z))
    # The keeper sits at the very edge of the door: from anywhere else the chain would go through the leaf.
    keeper = Vector((hinge[0] + 0.856 * math.cos(a) - 0.006 * math.sin(a), hinge[1] + 0.856 * math.sin(a) + 0.006 * math.cos(a), z + 0.012))
    way = keeper - plate
    g = group(name, root, tuple(plate), (0, 0, math.degrees(math.atan2(way.y, way.x))))
    span = way.xy.length
    box(name + "_Plate", (0.045, 0.012, 0.075), (0, 0, 0), "M_Gold", g, rot=(0, 0, -math.degrees(math.atan2(way.y, way.x))), bev=0.003)
    box(name + "_Keeper", (0.11, 0.014, 0.03), (span + 0.02, 0.03, 0.012), "M_Gold", g, rot=(0, 0, ON_THE_CHAIN - math.degrees(math.atan2(way.y, way.x))), bev=0.003)
    links = []
    n = 10
    for k in range(n):
        t = (k + 0.5) / n
        links.append(ring("%s_Link%d" % (name, k), g, (span * t, 0, 0.012 * t - 0.022 * 4 * t * (1 - t)), 0.0155, 0.0038, "M_Gold", "y" if k % 2 else "z", 8))
    join(name + "_Links", links)


def motel_corridor(root):
    T = 0.1
    X0, X1, Y, H = -5.2, 4.6, 0.75, 2.35
    g = group("Motel_Corridor", root)
    surface("Corr_Floor", (X1 - X0, 2 * Y, 0.1), ((X0 + X1) / 2, 0, -0.05), "M_St_Linoleum", g)
    surface("Corr_Runner", (9.3, 0.94, 0.006), (-0.35, -0.02, 0.003), "M_St_Carpet", g, 0.9)
    for s in (-1, 1):
        box("Corr_RunnerEdge%d" % s, (9.3, 0.035, 0.008), (-0.35, -0.02 + s * 0.485, 0.004), "M_St_MotelDado", g, bev=0.001)
    box("Corr_Ceiling", (X1 - X0 + 0.2, 2 * Y + 0.2, 0.08), ((X0 + X1) / 2, 0, H + 0.04), "M_St_CeilingOld", g, bev=0)
    doors = [(x - 0.43, x + 0.43, 0.0, 2.05) for x in (1.2, 3.5)]
    hole = (-0.3, 0.3, 1.3, 1.9)
    for tag, z0, z1, mat in (("Low", 0, 0.92, "M_St_MotelDado"), ("Up", 0.92, H, "M_St_MotelWall")):
        walls("Corr_N" + tag, g, "x", Y + 0.025, X0 - T, X1 + T, z0, z1, mat, doors, 0.05, 0.8)
        walls("Corr_S" + tag, g, "x", -Y - T / 2, X0 - T, X1 + T, z0, z1, mat, [], T, 0.8)
        walls("Corr_E" + tag, g, "y", X1 + T / 2, -Y, Y, z0, z1, mat, [hole], T, 0.8)
        walls("Corr_W" + tag, g, "y", X0 - T / 2, -Y, Y, z0, z1, mat, [], T, 0.8)
    rails = [box("Rail_S", (X1 - X0, 0.022, 0.045), ((X0 + X1) / 2, -Y + 0.011, 0.93), "M_Wood_Cherry", g, bev=0.006)]
    skirts = [box("Skirt_S", (X1 - X0, 0.014, 0.08), ((X0 + X1) / 2, -Y + 0.007, 0.04), "M_Wood_Cherry_Dark", g, bev=0.003)]
    for i, (a, b) in enumerate(((X0, -3.49), (-2.51, 0.71), (1.69, 3.01), (3.99, X1))):
        rails.append(box("Rail_N%d" % i, (b - a, 0.022, 0.045), ((a + b) / 2, Y - 0.011, 0.93), "M_Wood_Cherry", g, bev=0.006))
        skirts.append(box("Skirt_N%d" % i, (b - a, 0.014, 0.08), ((a + b) / 2, Y - 0.007, 0.04), "M_Wood_Cherry_Dark", g, bev=0.003))
    join("Corr_Rails", rails)
    join("Corr_Skirting", skirts)

    # 303: only a door on the wall.
    d3 = group("Door_303", g, (-3.43, Y, 0))
    casing("Case_303", g, -3.0, Y - 0.012, 0.86, 2.05, 0.026)
    motel_door("Door303", d3, 0.86, 2.03)
    # 304 and 305 open into their rooms about a hinge on the west side, at the room's face of the wall.
    for n, cx in (("304", 1.2), ("305", 3.5)):
        casing("Case_" + n, g, cx, Y - 0.006, 0.86, 2.05, 0.014)
        box("Threshold_" + n, (0.86, 0.1, 0.008), (cx, Y + 0.05, 0.001), "M_Metal_Gray", g, bev=0.002)
        d = group("DOOR_" + n, root, (cx - 0.425, Y + 0.1, 0))
        motel_door("Door" + n, d, 0.848, 2.032)
        paper("Plate_" + n, d, "plate" + n, 0.17, (0.424, -0.0505, 1.66))
        chain("CHAIN_" + n, root, (cx - 0.425, Y + 0.1), cx + 0.475, 1.3)
        # The light under a shut door.
        box("GLOW_" + n, (0.82, 0.15, 0.002), (cx, Y - 0.025, 0.0085), "M_St_DoorGlow", root, bev=0)
    paper("Plate_303", d3, "plate303", 0.17, (0.43, -0.0505, 1.66))
    # Inside 304's door: the fire escape plan under the peephole.
    back = group("Door304_Inside", bpy.data.objects["DOOR_304"], (0.424, 0.002, 1.18), (0, 0, 180))
    box("Plan_Board", (0.34, 0.006, 0.25), (0, 0.003, 0), "M_Metal_Gray", back, bev=0.002)
    paper("Plan_Print", back, "fireplan", 0.32, (0, -0.001, 0))

    # West end: the lift.
    west = wall_face("Corr_West", g, (X0, 0, 0), "west")
    box("Lift_Surround", (1.18, 0.035, 2.14), (0, -0.0175, 1.07), "M_St_SteelDark", west, bev=0.006)
    for s in (-1, 1):
        box("Lift_Door%d" % s, (0.497, 0.02, 2.02), (s * 0.251, -0.042, 1.015), "M_St_Steel", west, bev=0.003)
        box("Lift_Press%d" % s, (0.3, 0.006, 1.7), (s * 0.251, -0.054, 1.02), "M_St_Steel", west, bev=0.003)
    box("Lift_Sill", (1.02, 0.09, 0.012), (0, -0.05, 0.006), "M_Metal_Chrome", west, bev=0.002)
    box("Lift_NumBox", (0.14, 0.02, 0.14), (0, -0.045, 2.23), "M_Plastic_Black", west, bev=0.004)
    paper("Lift_Num", west, "liftnum", 0.11, (0, -0.0562, 2.23), mat="M_St_Signs2Glow")
    box("Call_Plate", (0.09, 0.012, 0.18), (0.66, -0.006, 1.08), "M_Metal_Chrome", west, bev=0.003)
    for i, z in enumerate((1.12, 1.04)):
        cylinder("Call_Button%d" % i, 0.017, 0.01, (0.66, -0.016, z), "M_LED_Red" if i else "M_Plastic_Gray", west, rot=(90, 0, 0), verts=14, anchor="center", bev=0.002)
    paper("Plate_3F", west, "plate3f", 0.16, (0.66, -0.006, 1.62))

    # The south wall: the police's poster beside the lift, half under a pizza flyer.
    south = wall_face("Corr_South", g, (0, -Y, 0), "south")
    pz = 1.44
    paper("Poster", south, "poster", 0.58, (4.42, -0.004, pz))
    for i, (sx, sz) in enumerate(((-1, 1), (1, 1))):
        cylinder("Poster_Pin%d" % i, 0.011, 0.008, (4.42 + sx * 0.268, -0.008, pz + sz * 0.388), "M_Pin_Red", south, rot=(90, 0, 0), verts=10, anchor="center")
    fl = group("PROP_Flyer", root, (-4.424, -Y + 0.0095, pz - 0.155), (0, 0, 180))
    paper("Flyer_Print", fl, "flyer", 0.55, (0, 0, 0), (0, -2.5, 0))
    for i, sx in enumerate((-1, 1)):
        plane("Flyer_Tape%d" % i, 0.075, 0.028, (sx * 0.25, -0.002, 0.188 - sx * 0.012), "M_Tape", fl, rot=(90, sx * 40, 0))
    # A fire extinguisher, and its sign.
    ex = group("Extinguisher", south, (-2.55, -0.1, 0))
    cylinder("Ext_Body", 0.075, 0.42, (0, 0, 0.01), "M_Plastic_Red", ex, verts=20, bev=0.025)
    cylinder("Ext_Neck", 0.022, 0.06, (0, 0, 0.43), "M_Metal_Black", ex, verts=10)
    box("Ext_Grip", (0.11, 0.02, 0.018), (0.02, 0, 0.5), "M_Metal_Black", ex, bev=0.004)
    cable("Ext_Hose", [(-0.02, 0, 0.47), (-0.11, -0.02, 0.42), (-0.1, -0.05, 0.2), (-0.075, -0.055, 0.12)], 0.011, "M_Rubber_Black", ex)
    paper("Ext_Label", ex, "extlabel", 0.1, (0, -0.0765, 0.25))
    paper("Ext_Sign", south, "extlabel", 0.22, (-2.55, -0.004, 0.72))
    # Water, for whoever is waiting.
    wd = group("Dispenser", south, (-3.75, -0.19, 0))
    box("Disp_Body", (0.32, 0.32, 0.9), (0, 0, 0.45), "M_Plastic_White", wd, bev=0.02)
    box("Disp_Niche", (0.22, 0.01, 0.2), (0, -0.163, 0.7), "M_Plastic_Gray", wd, bev=0.004)
    for s, m in ((-1, "M_Plastic_Blue"), (1, "M_Plastic_Red")):
        cylinder("Disp_Tap%d" % s, 0.016, 0.05, (s * 0.05, -0.185, 0.735), m, wd, verts=10)
    box("Disp_Tray", (0.22, 0.08, 0.02), (0, -0.19, 0.6), "M_Plastic_Gray", wd, bev=0.004)
    lathe("Disp_Bottle", [(0, 0), (0.05, 0), (0.06, 0.03), (0.13, 0.08), (0.135, 0.32), (0.11, 0.38), (0, 0.39)], (0, 0, 0.9), "M_St_Water", wd, segs=24, angle=45)
    cylinder("Disp_Cups", 0.032, 0.18, (0.2, -0.06, 0.55), "M_Paper_White", wd, verts=12, r2=0.038)
    # The towel trolley, with the guests' slippers on its lower shelf.
    tr = group("Trolley", south, (1.95, -0.23, 0))
    parts = [box("Trolley_Shelf%d" % i, (0.78, 0.4, 0.025), (0, 0, z), "M_St_Steel", tr, bev=0.006) for i, z in enumerate((0.16, 0.5, 0.82))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(cylinder("Trolley_Post%d%d" % (sx, sy), 0.012, 0.86, (sx * 0.375, sy * 0.185, 0.06), "M_St_Steel", tr, verts=8))
            cylinder("Trolley_Wheel%d%d" % (sx, sy), 0.035, 0.025, (sx * 0.375, sy * 0.185, 0.035), "M_Rubber_Black", tr, rot=(90, 0, 0), verts=14, anchor="center")
    join("Trolley_Frame", parts)
    rnd = random.Random(31)
    for stack, (x, n, m) in enumerate(((-0.23, 5, "M_Towel_Blue"), (0.04, 4, "M_Paper_White"), (0.27, 6, "M_Towel_Pink"))):
        for i in range(n):
            box("Towel%d_%d" % (stack, i), (0.22, 0.3, 0.038), (x + rnd.uniform(-0.008, 0.008), rnd.uniform(-0.01, 0.01), 0.853 + i * 0.039), m, tr, bev=0.015)
    for i in range(3):
        box("Sheets%d" % i, (0.55, 0.34, 0.06), (-0.04, 0, 0.545 + i * 0.062), "M_Sheet", tr, bev=0.022)
    for i in range(3):
        for s in (-1, 1):
            slipper(tr, "Rack_Slipper%d_%d" % (i, s), (-0.22 + i * 0.22 + s * 0.048, 0, 0.175), 0, "M_Slipper", 0.82)
    # A meter cupboard, a bell and a tired print: the rest of that wall.
    box("MeterBox", (0.3, 0.06, 0.38), (1.0, -0.03, 1.66), "M_Paint_Ivory", south, bev=0.008)
    box("MeterBox_Lid", (0.25, 0.008, 0.33), (1.0, -0.063, 1.66), "M_Paint_Ivory", south, bev=0.004)
    box("MeterBox_Glass", (0.11, 0.006, 0.07), (1.0, -0.068, 1.72), "M_Window_Dark", south, bev=0.002)
    cylinder("MeterBox_Lock", 0.012, 0.01, (1.09, -0.069, 1.6), "M_Metal_Chrome", south, rot=(90, 0, 0), verts=10, anchor="center")
    cylinder("Bell_Red", 0.07, 0.035, (-0.75, -0.018, 2.0), "M_Plastic_Red", south, rot=(90, 0, 0), verts=24, anchor="center", bev=0.012)
    cylinder("Bell_Knob", 0.018, 0.02, (-0.75, -0.04, 2.0), "M_Metal_Chrome", south, rot=(90, 0, 0), verts=12, anchor="center")
    cable("Corr_Conduit", [(X0 + 0.05, -Y + 0.012, 2.24), (X1 - 0.05, -Y + 0.012, 2.24)], 0.011, "M_Plastic_Gray", g, res=2)
    kitsch(south, "Corr_Painting", (-1.75, -0.004, 1.55), 0.5)
    pothos(g, "Corr_Plant", (4.36, -0.52, 0), r=0.1, h=0.22, trail=0.2, leaves=10, seed=12)

    # East end: the small window and the way out.
    east = wall_face("Corr_East", g, (X1, 0, 0), "east")
    wn = group("Corr_Window", east, (0, 0.05, 1.6))
    window_frame("CorrWin", wn, 0.6, 0.6)
    for tag, mat in (("DAY", "M_St_Tracks_Day"), ("LATE", "M_St_Tracks_Late"), ("NIGHT", "M_St_Tracks_Night")):
        backdrop("%s_CorrView" % tag, wn, 1.6, 0.8, (0, 0.3, 0.0), mat)
    paper("Exit_Sign", east, "exit", 0.36, (0, -0.02, 2.14), mat="M_St_Signs2Glow")
    box("Exit_Box", (0.39, 0.018, 0.21), (0, -0.009, 2.14), "M_Plastic_White", east, bev=0.004)

    for i, (x, m) in enumerate(((-3.6, "M_St_Lamp"), (-0.6, "M_St_TubeOff"), (2.4, "M_St_Lamp"))):
        round_light("Corr_Light%d" % i, g, (x, 0, H), m)


def kitsch(parent, name, pos, w):
    """The landscape in its gilt frame, facing local -Y."""
    g = group(name, parent, pos)
    h = w / atlas_story.aspect2("painting")
    parts = [box(name + "_T", (w + 0.09, 0.035, 0.045), (0, -0.0175, h / 2 + 0.022), "M_Gold", g, bev=0.012),
             box(name + "_B", (w + 0.09, 0.035, 0.045), (0, -0.0175, -h / 2 - 0.022), "M_Gold", g, bev=0.012),
             box(name + "_L", (0.045, 0.035, h), (-w / 2 - 0.022, -0.0175, 0), "M_Gold", g, bev=0.012),
             box(name + "_R", (0.045, 0.035, h), (w / 2 + 0.022, -0.0175, 0), "M_Gold", g, bev=0.012)]
    join(name + "_Frame", parts)
    paper(name + "_Picture", g, "painting", w, (0, -0.012, 0))
    return g


def paper_cup(parent, name, pos):
    g = group(name, parent, pos)
    lathe(name + "_Cup", [(0, 0), (0.024, 0), (0.034, 0.075), (0.037, 0.078), (0.031, 0.075), (0.022, 0.006), (0, 0.006)], (0, 0, 0), "M_Paper_White", g, segs=20)
    box(name + "_Stick", (0.012, 0.004, 0.13), (0.01, 0, 0.082), "M_Cover_Yellow", g, rot=(0, 16, 25), bev=0.001)
    box(name + "_Stripe", (0.012, 0.0045, 0.03), (0.028, 0.0077, 0.136), "M_Cover_Red", g, rot=(0, 16, 25), bev=0)
    return g


def motel_room(root):
    T = 0.1
    X0, X1, Y0, Y1, H = -1.6, 2.0, 0.85, 4.4, 2.3
    g = group("Motel_Room304", root)
    surface("R304_Floor", (X1 - X0, Y1 - Y0, 0.1), ((X0 + X1) / 2, (Y0 + Y1) / 2, -0.05), "M_St_Linoleum", g)
    box("R304_Ceiling", (X1 - X0 + 0.2, Y1 - Y0 + 0.1, 0.08), ((X0 + X1) / 2, (Y0 + Y1) / 2 + 0.05, H + 0.04), "M_St_CeilingOld", g, bev=0)
    door = [(0.77, 1.63, 0.0, 2.05)]
    window = (-0.4, 1.2, 0.95, 1.95)
    walls("R304_S", g, "x", Y0 - 0.025, X0 - T, X1 + T, 0, 2.35, "M_St_MotelWall", door, 0.05, 0.62)
    walls("R304_N", g, "x", Y1 + T / 2, X0 - T, X1 + T, 0, H, "M_St_MotelWall", [window], T, 0.62)
    walls("R304_W", g, "y", X0 - T / 2, Y0, Y1, 0, H, "M_St_MotelWall", [], T, 0.62)
    walls("R304_E", g, "y", X1 + T / 2, Y0, Y1, 0, H, "M_St_MotelWall", [], T, 0.62)
    casing("Case304_In", g, 1.2, Y0 + 0.006, 0.86, 2.05, 0.014)
    ht = group("Heater", g, (0.55, Y1 - 0.2, 0))
    box("Heater_Body", (0.5, 0.17, 0.36), (0, 0, 0.21), "M_Paint_Ivory", ht, bev=0.03)
    box("Heater_Mouth", (0.42, 0.008, 0.2), (0, -0.087, 0.23), "M_Plastic_Black", ht, bev=0.002)
    for i in range(6):
        box("Heater_Bar%d" % i, (0.42, 0.006, 0.007), (0, -0.093, 0.15 + i * 0.033), "M_Metal_Chrome", ht, bev=0.001)
    for sx in (-1, 1):
        box("Heater_Foot%d" % sx, (0.05, 0.2, 0.03), (sx * 0.19, 0, 0.015), "M_Plastic_Gray", ht, bev=0.006)
    cylinder("Heater_Knob", 0.022, 0.02, (0.17, -0.02, 0.4), "M_Plastic_Gray", ht, verts=14, bev=0.004)
    cable("Heater_Cord", [(-0.22, 4.24, 0.1), (-0.34, 4.34, 0.012), (-0.5, 4.37, 0.012), (-0.6, 4.39, 0.3)], 0.006, "M_Cable", g, res=8)
    sk = [box("R304_SkN", (X1 - X0, 0.012, 0.07), ((X0 + X1) / 2, Y1 - 0.006, 0.035), "M_Wood_Cherry", g, bev=0.003),
          box("R304_SkW", (0.012, Y1 - Y0, 0.07), (X0 + 0.006, (Y0 + Y1) / 2, 0.035), "M_Wood_Cherry", g, bev=0.003),
          box("R304_SkE", (0.012, Y1 - Y0, 0.07), (X1 - 0.006, (Y0 + Y1) / 2, 0.035), "M_Wood_Cherry", g, bev=0.003),
          box("R304_SkS1", (2.37, 0.012, 0.07), ((X0 + 0.77) / 2, Y0 + 0.006, 0.035), "M_Wood_Cherry", g, bev=0.003),
          box("R304_SkS2", (0.37, 0.012, 0.07), ((1.63 + X1) / 2, Y0 + 0.006, 0.035), "M_Wood_Cherry", g, bev=0.003)]
    join("R304_Skirting", sk)

    # The bed, its head against the west wall; somebody sits on its foot.
    bed = group("Bed", g)
    box("Bed_Base", (1.94, 1.44, 0.24), (-0.54, 2.65, 0.14), "M_Wood_Cherry_Dark", bed, bev=0.02)
    box("Bed_Head", (0.07, 1.6, 0.92), (-1.562, 2.65, 0.46), "M_Wood_Cherry", bed, bev=0.02)
    box("Bed_HeadPad", (0.035, 1.38, 0.34), (-1.515, 2.65, 0.68), "M_St_ChairRed", bed, bev=0.016)
    box("Bed_Mattress", (1.95, 1.47, 0.18), (-0.53, 2.65, 0.335), "M_Sheet", bed, bev=0.05, segs=3)
    quilt = bp_drape("Bed_Quilt", bed, 1.6 + 0.24, 1.5 + 0.44, (-0.36, 2.65, 0.43), "M_St_Satin", 1.6, 1.49)
    box("Bed_Fold", (0.2, 1.53, 0.035), (-1.12, 2.65, 0.447), "M_Sheet", bed, bev=0.015)
    for i, y in enumerate((2.27, 3.03)):
        soft("Bed_Pillow%d" % i, (0.34, 0.6, 0.11), 0.35, (-1.33, y, 0.49), "M_Sheet", bed, rot=(0, 7, (-1) ** i * 4))
    # The nightstand: the room's telephone, its card, a clock and a lamp.
    ns = group("Nightstand", g, (-1.36, 1.55, 0))
    box("Night_Body", (0.42, 0.44, 0.5), (0, 0, 0.28), "M_Wood_Cherry", ns, bev=0.012)
    box("Night_Top", (0.45, 0.47, 0.025), (0, 0, 0.5425), "M_Wood_Cherry_Dark", ns, bev=0.006)
    box("Night_Drawer", (0.012, 0.38, 0.14), (0.214, 0, 0.42), "M_Wood_Cherry_Dark", ns, bev=0.004)
    cylinder("Night_Knob", 0.014, 0.02, (0.228, 0, 0.42), "M_Gold", ns, rot=(0, 90, 0), verts=10, anchor="center")
    telephone("PROP_RoomPhone", root, (-1.31, 1.5, 0.555), 78, "M_Paint_Ivory", buttons=True)
    st = group("RoomCard", g, (-1.2, 1.71, 0.556), (0, 0, 62))
    box("RoomCard_Board", (0.15, 0.008, 0.076), (0, 0.006, 0.039), "M_Paper_White", st, rot=(-14, 0, 0), bev=0.001)
    paper("RoomCard_Print", st, "roomcard", 0.146, (0, -0.0035, 0.0375), (14, 0, 0))
    ck = group("AlarmClock", g, (-1.47, 1.7, 0.555), (0, 0, 58))
    box("Clock_Body", (0.14, 0.06, 0.07), (0, 0, 0.037), "M_Plastic_Black", ck, bev=0.014)
    paper("Clock_Face", ck, "clock", 0.11, (0, -0.0315, 0.038), mat="M_St_Signs2Glow")
    lm = group("BedLamp", g, (-1.47, 1.37, 0.555))
    lathe("BedLamp_Base", [(0, 0), (0.07, 0), (0.05, 0.03), (0.022, 0.08), (0.045, 0.14), (0.016, 0.2), (0, 0.2)], (0, 0, 0), "M_Gold", lm, segs=20)
    lathe("BedLamp_Shade", [(0.075, 0.34), (0.12, 0.19), (0.128, 0.19), (0.082, 0.345)], (0, 0, 0), "M_St_Lamp", lm, segs=26, angle=35)

    # The north wall: bathroom, window and curtains, the little fridge.
    box("Bath_Door", (0.72, 0.035, 1.95), (-1.08, Y1 - 0.02, 0.985), "M_Paint_Ivory", g, bev=0.006)
    casing("Bath_Case", g, -1.08, Y1 - 0.02, 0.73, 1.965, 0.045, band=0.055)
    box("Bath_Glass", (0.3, 0.006, 0.45), (-1.08, Y1 - 0.042, 1.5), "M_St_Frosted", g, bev=0)
    cylinder("Bath_Knob", 0.028, 0.05, (-0.8, Y1 - 0.06, 1.0), "M_Gold", g, rot=(90, 0, 0), verts=14, anchor="center", bev=0.008)
    wg = group("R304_Window", g, (0.4, Y1 + 0.045, 1.45))
    window_frame("R304Win", wg, 1.6, 1.0)
    for tag, mat in (("DAY", "M_St_Tracks_Day"), ("LATE", "M_St_Tracks_Late"), ("NIGHT", "M_St_Tracks_Night")):
        backdrop("%s_Tracks" % tag, g, 3.8, 1.9, (0.4, 5.05, 1.42), mat)
    train = group("TRAIN_Window", root, (-3.6, 4.82, 1.12))
    backdrop("Train_Strip", train, 4.8, 0.6, (0, 0, 0), "M_St_Train")
    cylinder("Curtain_Rod", 0.012, 2.0, (-0.6, Y1 - 0.085, 2.09), "M_Gold", g, rot=(0, 90, 0), verts=10)
    for x in (-0.62, 1.42):
        sphere("Curtain_Finial%d" % int(x > 0), 0.024, (x, Y1 - 0.085, 2.09), "M_Gold", g, seg=10, rings=6)
    for state, spans in (("Open", ((-0.57, -0.18), (1.37, 0.98))), ("Shut", ((-0.57, 0.43), (1.37, 0.39)))):
        cg = group("CURTAIN_" + state, root)
        for i, (outer, inner) in enumerate(spans):
            light_curtain("Curtain%s%d" % (state, i), cg, outer, inner, 2.075, 0.5, Y1 - 0.085, folds=5 if state == "Open" else 9, mat="M_St_CurtainOrange")
    fr = group("MiniFridge", g, (1.72, Y1 - 0.24, 0))
    box("Fridge304_Body", (0.46, 0.44, 0.68), (0, 0, 0.35), "M_St_Fridge", fr, bev=0.02)
    box("Fridge304_Door", (0.44, 0.03, 0.64), (0, -0.235, 0.35), "M_St_Fridge", fr, bev=0.01)
    box("Fridge304_Pull", (0.02, 0.022, 0.16), (-0.17, -0.26, 0.5), "M_Metal_Chrome", fr, bev=0.005)
    for i, x in enumerate((-0.1, 0.02)):
        lathe("Fridge304_Water%d" % i, [(0, 0), (0.028, 0), (0.028, 0.14), (0.012, 0.17), (0.012, 0.185), (0, 0.185)], (x, 0, 0.69), "M_St_Water", fr, segs=14)
    ac = group("AirCon", g, (X0 + 0.11, 3.75, 2.02), (0, 0, 90))
    box("AirCon_Body", (0.78, 0.21, 0.25), (0, 0, 0), "M_Plastic_White", ac, bev=0.04, segs=3)
    box("AirCon_Vent", (0.66, 0.012, 0.035), (0, -0.108, -0.08), "M_Plastic_Gray", ac, bev=0.003)
    sphere("AirCon_Led", 0.008, (0.3, -0.108, -0.02), "M_LED_Green", ac, seg=8, rings=5)

    # The east wall: the old television, the vanity, its mirror and the landscape.
    tv = group("RoomTV", g, (1.77, 3.68, 0))
    box("TVStand304_Body", (0.42, 0.46, 0.5), (0, 0, 0.26), "M_Wood_Cherry_Dark", tv, bev=0.01)
    box("TVStand304_Gap", (0.008, 0.36, 0.16), (-0.212, 0, 0.3), "M_Plastic_Black", tv, bev=0.002)
    bf.crt_tv(tv, (0, 0, 0.515), (0, 0, -100))
    tube = bpy.data.objects["TV_Screen"]
    tube.data.materials[0] = dcm.M("M_TV_Screen")
    tube.name = tube.data.name = "R304_TVGlass"
    va = group("Vanity", g, (1.76, 2.7, 0))
    box("Vanity_Top", (0.44, 1.05, 0.032), (0, 0, 0.72), "M_Wood_Cherry", va, bev=0.008)
    parts = [box("Vanity_Apron", (0.4, 1.0, 0.12), (0.01, 0, 0.645), "M_Wood_Cherry_Dark", va, bev=0.006)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(box("Vanity_Leg%d%d" % (sx, sy), (0.04, 0.04, 0.6), (sx * 0.17, sy * 0.48, 0.3), "M_Wood_Cherry_Dark", va, bev=0.006))
    join("Vanity_Frame", parts)
    for s in (-1, 1):
        cylinder("Vanity_Knob%d" % s, 0.012, 0.018, (-0.2, s * 0.25, 0.645), "M_Gold", va, rot=(0, 90, 0), verts=10, anchor="center")
    top = 0.737
    mir = group("Mirror", g, (X1 - 0.012, 2.7, 1.33), (0, 0, -90))
    box("Mirror_Back", (0.64, 0.02, 0.8), (0, 0, 0), "M_Wood_Cherry", mir, bev=0.02)
    box("Mirror_Glass", (0.56, 0.006, 0.72), (0, -0.012, 0), "M_Mirror", mir, bev=0.002)
    for i, (dx, h_) in enumerate(((-0.13, 0.4), (-0.07, 0.55))):
        box("Mirror_Shine%d" % i, (0.018, 0.001, h_), (dx, -0.0157, 0.02), "M_Paper_White", mir, rot=(0, 34, 0), bev=0)
    kt = group("Kettle304", va, (0.06, 0.38, top))
    cylinder("Kettle304_Base", 0.085, 0.025, (0, 0, 0), "M_Plastic_Black", kt, verts=24, bev=0.006)
    lathe("Kettle304_Body", [(0, 0), (0.075, 0), (0.078, 0.02), (0.062, 0.17), (0.05, 0.19), (0, 0.195)], (0, 0, 0.026), "M_St_Steel", kt, segs=24, angle=40)
    cable("Kettle304_Handle", [(0, 0.064, 0.18), (0, 0.12, 0.17), (0, 0.12, 0.07), (0, 0.074, 0.05)], 0.011, "M_Plastic_Black", kt)
    cable("Kettle304_Spout", [(0, -0.058, 0.17), (0, -0.095, 0.205)], 0.012, "M_St_Steel", kt)
    box("Vanity_Tray", (0.22, 0.24, 0.012), (0.04, 0.14, top + 0.006), "M_Plastic_Black", va, bev=0.003)
    paper_cup(va, "Cup_A", (0.02, 0.09, top + 0.012))
    paper_cup(va, "Cup_B", (0.07, 0.19, top + 0.012))
    for i in range(3):
        box("Coffee_Sachet%d" % i, (0.02, 0.13, 0.006), (-0.04 + i * 0.008, 0.17, top + 0.015 + i * 0.006), "M_Cover_Yellow" if i != 1 else "M_Kraft", va,
            rot=(0, 0, i * 9 - 8), bev=0.002)
    tx = group("Tissues", va, (0.08, -0.38, top), (0, 0, 8))
    box("Tissue_Box", (0.13, 0.22, 0.075), (0, 0, 0.038), "M_Plastic_Pink", tx, bev=0.015)
    soft("Tissue_Puff", (0.04, 0.07, 0.035), 0.6, (0, 0, 0.09), "M_Paper_White", tx, rot=(0, 25, 0))
    box("Comb_Wrap", (0.055, 0.19, 0.008), (-0.1, -0.2, top + 0.004), "M_Plastic_Clear", va, rot=(0, 0, -12), bev=0.002)
    box("Comb_Spine", (0.012, 0.16, 0.006), (-0.093, -0.199, top + 0.011), "M_Plastic_Black", va, rot=(0, 0, -12), bev=0.001)
    for i in range(14):
        a = math.radians(-12)
        t = -0.07 + i * 0.0108
        box("Comb_Tooth%d" % i, (0.022, 0.003, 0.004), (-0.11 - math.sin(a) * t, -0.2025 + math.cos(a) * t, top + 0.011), "M_Plastic_Black", va, rot=(0, 0, -12), bev=0)
    ash = group("Ashtray", va, (0.1, -0.2, top))
    lathe("Ash_Dish", [(0, 0), (0.05, 0), (0.062, 0.028), (0.054, 0.03), (0.045, 0.01), (0, 0.01)], (0, 0, 0), "M_Ceramic_Blue", ash, segs=22)
    rnd = random.Random(8)
    for i in range(9):
        pos = (rnd.uniform(-0.028, 0.028), rnd.uniform(-0.028, 0.028), 0.016 + rnd.uniform(0, 0.012))
        rot = (rnd.uniform(-20, 20), 90, rnd.uniform(0, 180))
        cylinder("Ash_Butt%d" % i, 0.004, 0.035, pos, "M_Paper_White" if i % 3 else "M_Kraft", ash, rot=rot, verts=8, anchor="center")
    # The letter she has been writing.
    let = group("PROP_Letter", root, (1.63, 2.66, top), (0, 0, -96))
    lying("Letter304_Sheet", let, "lined", 0.19, (0, 0, 0.0012), thickness=0.0016)
    cylinder("Letter304_Pen", 0.005, 0.14, (0.125, -0.06, 0.0075), "M_Plastic_Blue", let, rot=(-90, 0, 14), verts=8)
    # It goes over when Mom falls (StoryStage.TipStool).
    stool = group("STOOL304", g, (1.4, 2.8, 0))
    soft("Stool_Seat", (0.32, 0.32, 0.075), 0.2, (0, 0, 0.42), "M_St_ChairRed", stool)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder("Stool_Leg%d%d" % (sx, sy), 0.016, 0.4, (sx * 0.12, sy * 0.12, 0), "M_Gold", stool, verts=10)
    east = wall_face("R304_EastWall", g, (X1, 0, 0), "east")
    kitsch(east, "R304_Painting", (-1.6, -0.004, 1.55), 0.56)

    # By the door: slippers, the hook and a hanger, the rates, the switch, a bin.
    south = wall_face("R304_SouthWall", g, (0, Y0, 0), "south")
    paper("Rate_Board", south, "rates", 0.42, (-0.38, -0.008, 1.45))
    box("Rate_Back", (0.44, 0.007, 0.33), (-0.38, -0.0038, 1.45), "M_Wood_Cherry", south, bev=0.003)
    box("Switch304", (0.08, 0.012, 0.12), (-0.67, -0.006, 1.2), "M_Plastic_White", south, bev=0.003)
    box("Hook_Board", (0.5, 0.022, 0.07), (0.45, -0.011, 1.72), "M_Wood_Cherry", south, bev=0.005)
    for i in range(3):
        cable("Hook%d" % i, [(0.28 + i * 0.17, -0.022, 1.72), (0.28 + i * 0.17, -0.07, 1.71), (0.28 + i * 0.17, -0.07, 1.75)], 0.007, "M_Gold", south, res=3)
    cable("Hanger", [(0.45, -0.07, 1.73), (0.45, -0.07, 1.68), (0.66, -0.07, 1.57), (0.24, -0.07, 1.57), (0.45, -0.07, 1.68)], 0.006, "M_Metal_Chrome", south, res=1)
    coat("Coat_304", south, (0.92, -0.06, 1.66), 0.44, 0.86, "M_St_CoatMom")
    trash_bin(g, "Bin304", (1.8, 1.08, 0))
    for i, (x, y, a) in enumerate(((1.66, 1.42, 6), (1.79, 1.4, -4))):
        slipper(g, "Motel_Slipper%d" % i, (x, y, 0), 180 + a, "M_Slipper")
    turning_clock("CLOCK304", "R304_Clock", wall_face("R304_WestWall", g, (X0, 0, 0), "west"), (2.65, 0, 1.62), 0.13)
    bag = group("Handbag", g, (-0.25, 4.02, 0), (0, 0, 16))
    box("Bag_Body", (0.34, 0.13, 0.24), (0, 0, 0.125), "M_Leather", bag, bev=0.045, segs=3)
    box("Bag_Flap", (0.3, 0.012, 0.09), (0, -0.068, 0.19), "M_Leather", bag, bev=0.004)
    cylinder("Bag_Clasp", 0.016, 0.012, (0, -0.078, 0.165), "M_Gold", bag, rot=(90, 0, 0), verts=12, anchor="center")
    cable("Bag_Strap", [(-0.12, 0, 0.24), (-0.07, -0.01, 0.35), (0.07, -0.01, 0.35), (0.12, 0, 0.24)], 0.009, "M_Leather", bag)
    rug = cylinder("R304_Rug", 0.55, 0.008, (0.95, 2.1, 0.001), "M_Rug_Round", g, verts=40, bev=0.002)
    uv_job(rug, "planar", axis="Z", rect=(0, 0, 1, 1))
    round_light("R304_Light", g, (0.2, 2.6, H), "M_St_Lamp", 0.2)


def motel_room305(root):
    """Only what shows through its door."""
    T = 0.1
    X0, X1, Y0, Y1, H = 2.7, 4.3, 0.85, 2.2, 2.3
    g = group("Motel_Room305", root)
    surface("R305_Floor", (X1 - X0, Y1 - Y0, 0.1), ((X0 + X1) / 2, (Y0 + Y1) / 2, -0.05), "M_St_Linoleum", g)
    box("R305_Ceiling", (X1 - X0 + 0.2, Y1 - Y0 + 0.1, 0.08), ((X0 + X1) / 2, (Y0 + Y1) / 2 + 0.05, H + 0.04), "M_St_CeilingOld", g, bev=0)
    walls("R305_S", g, "x", Y0 - 0.025, X0 - T, X1 + T, 0, 2.35, "M_St_Wallpaper", [(3.07, 3.93, 0.0, 2.05)], 0.05, 0.9)
    walls("R305_N", g, "x", Y1 + T / 2, X0 - T, X1 + T, 0, H, "M_St_Wallpaper", [], T, 0.9)
    walls("R305_W", g, "y", X0 - T / 2, Y0, Y1, 0, H, "M_St_Wallpaper", [], T, 0.9)
    walls("R305_E", g, "y", X1 + T / 2, Y0, Y1, 0, H, "M_St_Wallpaper", [], T, 0.9)
    box("R305_Base", (0.55, 0.66, 0.24), (4.02, 1.86, 0.14), "M_Wood_Cherry_Dark", g, bev=0.015)
    box("R305_Mattress", (0.56, 0.68, 0.18), (4.01, 1.855, 0.34), "M_Sheet", g, bev=0.05, segs=3)
    q = box("R305_Quilt", (0.6, 0.5, 0.07), (3.99, 1.75, 0.45), "M_St_QuiltPrint", g, bev=0.03, segs=3)
    uv_job(q, "box", scale=1 / 0.42)
    soft("R305_Pillow", (0.45, 0.22, 0.1), 0.35, (4.02, 2.07, 0.49), "M_Sheet", g)
    box("R305_Table", (0.36, 0.34, 0.04), (2.92, 1.98, 0.55), "M_Wood_Cherry", g, bev=0.008)
    box("R305_TableBody", (0.3, 0.28, 0.53), (2.92, 1.99, 0.265), "M_Wood_Cherry_Dark", g, bev=0.008)
    lm = group("R305_Lamp", g, (2.92, 1.98, 0.57))
    lathe("Lamp305_Base", [(0, 0), (0.065, 0), (0.02, 0.06), (0.04, 0.14), (0.012, 0.2), (0, 0.2)], (0, 0, 0), "M_Ceramic_Blue", lm, segs=18)
    lathe("Lamp305_Shade", [(0.075, 0.36), (0.125, 0.19), (0.133, 0.19), (0.082, 0.365)], (0, 0, 0), "M_St_Lamp", lm, segs=24, angle=35)
    north = wall_face("R305_NorthWall", g, (0, Y1, 0), "north")
    frame(north, "R305_Frame", (3.86, -0.005, 1.35), (0, 0, 0), 0.34, 0.27, 0.028, "M_Gold", atlas.region("photos", "family"))
    turning_clock("CLOCK305", "R305_Clock", north, (3.9, 0, 1.82), 0.09)
    # A lamp on the wall, high enough to clear the head of whoever stands in the doorway.
    box("R305_SconcePlate", (0.09, 0.02, 0.14), (3.43, -0.01, 1.74), "M_Gold", north, bev=0.006)
    cable("R305_SconceArm", [(3.43, -0.02, 1.72), (3.43, -0.09, 1.72), (3.43, -0.1, 1.78)], 0.009, "M_Gold", north, res=4)
    lathe("R305_SconceShade", [(0.06, 0.15), (0.11, 0.0), (0.118, 0.0), (0.068, 0.155)], (3.43, -0.1, 1.76), "M_St_Lamp", north, segs=22, angle=35)
    mug(g, "R305_Mug", (3.02, 1.9, 0.57), "M_Ceramic_White", 200)
    round_light("R305_Light", g, (3.5, 1.55, H), "M_St_TubeOff", 0.14)


def motel_lobby(root):
    T = 0.1
    X, Y0, Y1, H = 2.2, -8.0, -4.6, 2.5
    BOOTH = -5.5
    g = group("Motel_Lobby", root)
    surface("Lobby_Floor", (2 * X, Y1 - Y0, 0.1), (0, (Y0 + Y1) / 2, -0.05), "M_St_BreakFloor", g, 1.0)
    box("Lobby_Ceiling", (2 * X + 0.2, Y1 - Y0 + 0.2, 0.08), (0, (Y0 + Y1) / 2, H + 0.04), "M_St_CeilingOld", g, bev=0)
    glass_door = (-7.1, -6.1, 0.0, 2.2)
    for tag, z0, z1, mat in (("Low", 0, 0.92, "M_St_MotelDado"), ("Up", 0.92, H, "M_St_MotelWall")):
        walls("Lobby_N" + tag, g, "x", Y1 + T / 2, -X - T, X + T, z0, z1, mat, [], T, 0.8)
        walls("Lobby_S" + tag, g, "x", Y0 - T / 2, -X - T, X + T, z0, z1, mat, [], T, 0.8)
        walls("Lobby_W" + tag, g, "y", -X - T / 2, Y0, Y1, z0, z1, mat, [], T, 0.8)
        walls("Lobby_E" + tag, g, "y", X + T / 2, Y0, Y1, z0, z1, mat, [glass_door], T, 0.8)
    # The booth: a wall with a small window of frosted glass, and behind it whoever keeps the keys.
    win = (-1.15, -0.25, 1.05, 1.65)
    cx = (win[0] + win[1]) / 2
    walls("Booth_Front", g, "x", BOOTH, -X, 0.75, 0, H, "M_St_MotelWall", [win], 0.08, 0.8)
    walls("Booth_Side", g, "y", 0.71, BOOTH + 0.04, Y1, 0, H, "M_St_MotelWall", [], 0.08, 0.8)
    panel = [box("Booth_Panel", (2.95, 0.03, 0.98), (-0.725, BOOTH - 0.055, 0.49), "M_Wood_Cherry", g, bev=0.006)]
    for i in range(5):
        panel.append(box("Booth_Raise%d" % i, (0.46, 0.012, 0.7), (-1.91 + i * 0.59, BOOTH - 0.076, 0.5), "M_Wood_Cherry_Dark", g, bev=0.006))
    join("Booth_Panels", panel)
    box("Counter_Top", (2.6, 0.32, 0.045), (-0.6, BOOTH - 0.19, 1.012), "M_Wood_Cherry_Dark", g, bev=0.012)
    casing("Booth_Case", g, cx, BOOTH - 0.05, 0.9, 0.6, 0.025, "M_Wood_Cherry", 0.06, z=1.05)
    gz = win[2] + 0.065
    holed_pane("Booth_Glass", g, win[0], win[1], gz, win[3], cx, 1.34, 0.065, BOOTH - 0.02, "M_St_Frosted")
    ring("Booth_Speak", g, (cx, BOOTH - 0.022, 1.34), 0.069, 0.009, "M_Metal_Chrome", "y", 24)
    box("Booth_GlassFoot", (0.9, 0.014, 0.014), (cx, BOOTH - 0.02, gz), "M_Metal_Chrome", g, bev=0.002)
    box("Booth_KeyTray", (0.28, 0.12, 0.008), (cx, BOOTH - 0.12, 1.039), "M_Metal_Chrome", g, bev=0.002)
    box("Booth_Warm", (1.5, 0.02, 1.1), (cx, Y1 - 0.015, 1.45), "M_St_DeskGlow", g, bev=0)
    box("Booth_Desk", (1.6, 0.4, 0.04), (cx, BOOTH + 0.26, 0.85), "M_Wood_Cherry", g, bev=0.008)
    innkeeper(root, (cx + 0.07, BOOTH + 0.42, 0))
    paper("Desk_Sign", g, "frontdesk", 0.56, (cx, BOOTH - 0.072, 1.92))
    box("Desk_SignBack", (0.6, 0.025, 0.17), (cx, BOOTH - 0.055, 1.92), "M_Wood_Cherry_Dark", g, bev=0.004)
    # On the counter.
    telephone("PROP_DeskPhone", root, (0.06, BOOTH - 0.2, 1.035), 10, "M_Cover_Red")
    bell = group("Desk_Bell", g, (-1.32, BOOTH - 0.24, 1.035))
    cylinder("Bell_Foot", 0.055, 0.012, (0, 0, 0), "M_Plastic_Black", bell, verts=22, bev=0.003)
    lathe("Bell_Cup", [(0, 0.012), (0.05, 0.012), (0.046, 0.035), (0.028, 0.052), (0, 0.058)], (0, 0, 0), "M_Metal_Chrome", bell, segs=24, angle=50)
    cylinder("Bell_Pin", 0.008, 0.02, (0, 0, 0.055), "M_Gold", bell, verts=10)
    bowl("Sweets_Bowl", g, (-1.58, BOOTH - 0.19, 1.035), 0.085, "M_Ceramic_Blue", "M_St_Kimchi")
    rnd = random.Random(14)
    for i in range(12):
        a, r = rnd.uniform(0, 6.3), rnd.uniform(0, 0.055)
        sphere("Sweet%d" % i, 0.017, (-1.58 + math.cos(a) * r, BOOTH - 0.19 + math.sin(a) * r, 1.035 + 0.054 + rnd.uniform(0, 0.012)),
               ("M_Cover_Yellow", "M_Pin_Green", "M_Plastic_Pink", "M_Paper_White")[i % 4], g, seg=10, rings=6, scale=(1.2, 0.9, 0.8))
    cal = group("Desk_Calendar", g, (0.45, BOOTH - 0.18, 1.035), (0, 0, -12))
    box("DeskCal_Board", (0.15, 0.008, 0.19), (0, 0.03, 0.095), "M_Kraft", cal, rot=(-14, 0, 0), bev=0.002)
    paper("DeskCal_Page", cal, "deskcal", 0.14, (0, 0.0235, 0.096), (14, 0, 0))
    front = wall_face("Booth_Face", g, (0, BOOTH - 0.04, 0), "north")
    kb = group("KeyBoard", front, (0.24, -0.015, 1.55))
    box("Key_Board", (0.5, 0.03, 0.44), (0, 0, 0), "M_Wood_Cherry_Dark", kb, bev=0.006)
    u0, v0, u1, v1 = S2("keytags")
    du = (u1 - u0) / 8
    for r in range(2):
        for c in range(4):
            x, z = -0.18 + c * 0.12, 0.14 - r * 0.2
            cylinder("Key_Hook%d%d" % (r, c), 0.006, 0.028, (x, -0.028, z), "M_Gold", kb, rot=(90, 0, 0), verts=8, anchor="center")
            if (r, c) == (0, 3):
                continue        # 304's is out
            ring("Key_Ring%d%d" % (r, c), kb, (x, -0.035, z - 0.022), 0.019, 0.003, "M_Gold", "y", 10)
            k = r * 4 + c
            card("Key_Tag%d%d" % (r, c), kb, 0.062, 0.078, (x, -0.04, z - 0.078), (0, 0, 0), "M_St_Signs2", (u0 + du * k, v0, u0 + du * (k + 1), v1))
            box("Key_Blade%d%d" % (r, c), (0.008, 0.004, 0.05), (x + 0.028, -0.032, z - 0.058), "M_Gold", kb, rot=(0, -24, 0), bev=0.001)
    west = wall_face("Lobby_West", g, (-X, 0, 0), "west")
    paper("Lobby_Rates", west, "rates", 0.6, (-6.25, -0.01, 1.6))
    box("Lobby_RatesBack", (0.64, 0.009, 0.47), (-6.25, -0.0047, 1.6), "M_Gold", west, bev=0.003)
    bench = group("Lobby_Bench", g, (-1.95, -6.75, 0))
    box("LBench_Seat", (0.42, 1.2, 0.09), (0, 0, 0.42), "M_St_ChairRed", bench, bev=0.03)
    box("LBench_Back", (0.08, 1.2, 0.4), (-0.18, 0, 0.72), "M_St_ChairRed", bench, bev=0.03)
    for s in (-1, 1):
        box("LBench_Leg%d" % s, (0.38, 0.05, 0.38), (0, s * 0.52, 0.19), "M_Metal_Black", bench, bev=0.006)
    turning_clock("CLOCKL", "Lobby_Clock", west, (-7.25, 0, 1.9), 0.14)
    # The other half of the hall: the aquarium, a plastic palm, the way upstairs.
    aq = group("Aquarium", g, (1.45, -4.85, 0))
    box("Aqua_Stand", (0.9, 0.38, 0.68), (0, 0, 0.34), "M_Wood_Cherry_Dark", aq, bev=0.012)
    box("Aqua_Gravel", (0.82, 0.32, 0.05), (0, 0, 0.705), "M_Kraft", aq, bev=0.012)
    box("Aqua_Water", (0.83, 0.33, 0.36), (0, 0, 0.91), "M_St_Water", aq, bev=0.006)
    frame_parts = []
    for z in (0.69, 1.14):
        frame_parts += [box("Aqua_RimF%d" % int(z * 100), (0.86, 0.02, 0.025), (0, -0.17, z), "M_Metal_Black", aq, bev=0.003),
                        box("Aqua_RimB%d" % int(z * 100), (0.86, 0.02, 0.025), (0, 0.17, z), "M_Metal_Black", aq, bev=0.003),
                        box("Aqua_RimL%d" % int(z * 100), (0.02, 0.34, 0.025), (-0.42, 0, z), "M_Metal_Black", aq, bev=0.003),
                        box("Aqua_RimR%d" % int(z * 100), (0.02, 0.34, 0.025), (0.42, 0, z), "M_Metal_Black", aq, bev=0.003)]
    frame_parts += [box("Aqua_Post%d%d" % (a, b), (0.018, 0.018, 0.45), (a * 0.415, b * 0.165, 0.915), "M_Metal_Black", aq, bev=0.002) for a in (-1, 1) for b in (-1, 1)]
    join("Aqua_Frame", frame_parts)
    box("Castle_Keep", (0.11, 0.08, 0.13), (-0.2, 0.05, 0.795), "M_Plastic_Pink", aq, bev=0.006)
    for i, x in enumerate((-0.29, -0.11)):
        cylinder("Castle_Tower%d" % i, 0.035, 0.18, (x, 0.05, 0.73), "M_Plastic_Pink", aq, verts=14)
        cylinder("Castle_Roof%d" % i, 0.047, 0.07, (x, 0.05, 0.91), "M_Plastic_Teal", aq, verts=14, r2=0.002)
    box("Castle_Gate", (0.03, 0.004, 0.055), (-0.2, 0.008, 0.758), "M_Plastic_Black", aq, bev=0.001)
    for i, (x, y, z, s) in enumerate(((0.05, -0.08, 0.93, 1), (0.22, 0.02, 1.02, -1), (-0.02, 0.04, 1.06, 1))):
        sphere("Fish%d" % i, 0.028, (x, y, z), "M_St_Crate", aq, seg=12, rings=8, scale=(1.3, 0.55, 0.8))
        dcm.extrude_shape("Fish%d_Tail" % i, [(0, 0), (-0.04, 0.025), (-0.04, -0.025)], 0.006, (x - s * 0.03 if s > 0 else x + 0.03, y + 0.003, z), "M_St_Crate", aq,
                          rot=(90, 0, 0 if s > 0 else 180))
    for i, x in enumerate((0.3, 0.35, 0.14)):
        cable("Weed%d" % i, [(x, 0.08, 0.72), (x + 0.03, 0.08, 0.84), (x - 0.02, 0.08, 0.93 + i * 0.04)], 0.008, "M_Pin_Green", aq)
    pothos(g, "Lobby_Palm", (1.9, -5.55, 0), r=0.15, h=0.34, trail=0.1, leaves=10, seed=21)
    for i in range(9):
        a = i * 0.7
        cable("Palm_Stem%d" % i, [(1.9, -5.55, 0.3), (1.9 + 0.08 * math.cos(a), -5.55 + 0.08 * math.sin(a), 0.8), (1.9 + 0.24 * math.cos(a), -5.55 + 0.24 * math.sin(a), 0.9 + (i % 3) * 0.1)],
              0.008, "M_PlantStem", g)
        tip = (1.9 + 0.24 * math.cos(a), -5.55 + 0.24 * math.sin(a), 0.9 + (i % 3) * 0.1)
        sphere("Palm_Leaf%d" % i, 0.13, tip, "M_Pin_Green", g, rot=(0, 24, math.degrees(a)), seg=10, rings=6, scale=(1.25, 0.34, 0.12))
    box("Stair_Door", (0.8, 0.03, 2.05), (-0.0, Y0 + 0.02, 1.025), "M_Wood_Cherry", g, bev=0.006)
    casing("Stair_Case", g, 0.0, Y0 + 0.02, 0.81, 2.06, 0.04)
    paper("Lobby_Exit", wall_face("Lobby_South", g, (0, Y0, 0), "south"), "exit", 0.36, (0, -0.012, 2.28), mat="M_St_Signs2Glow")
    # The street door: aluminium and glass, the night outside, the sign's back.
    door = wall_face("Lobby_Door", g, (X, -6.6, 0), "east")
    parts = [box("Street_JambL", (0.06, 0.12, 2.2), (-0.47, 0.05, 1.1), "M_Metal_Gray", door), box("Street_JambR", (0.06, 0.12, 2.2), (0.47, 0.05, 1.1), "M_Metal_Gray", door),
             box("Street_Head", (1.0, 0.12, 0.06), (0, 0.05, 2.17), "M_Metal_Gray", door), box("Street_Foot", (0.9, 0.05, 0.16), (0, 0.05, 0.08), "M_Metal_Gray", door),
             box("Street_Rail", (0.9, 0.04, 0.05), (0, 0.05, 1.5), "M_Metal_Gray", door)]
    join("Street_Frame", parts)
    box("Street_Glass", (0.9, 0.006, 2.0), (0, 0.05, 1.14), "M_St_GlassNight", door, bev=0)
    cylinder("Street_Pull", 0.016, 0.36, (-0.3, 0.0, 0.88), "M_Metal_Chrome", door, verts=10)
    for z in (0.9, 1.22):
        cylinder("Street_PullFoot%d" % int(z * 100), 0.01, 0.05, (-0.3, 0.025, z), "M_Metal_Chrome", door, rot=(90, 0, 0), verts=8, anchor="center")
    paper("NIGHT_Neon", door, "neon", 0.6, (0.08, 0.09, 1.8), mat="M_St_Signs2Glow")
    backdrop("NIGHT_Street", door, 2.6, 2.6, (0, 0.55, 1.25), "M_St_Street")
    um = group("Umbrellas", g, (1.98, -7.38, 0))
    lathe("Umb_Stand", [(0, 0), (0.11, 0), (0.12, 0.42), (0.105, 0.42), (0.095, 0.02), (0, 0.02)], (0, 0, 0), "M_Metal_Black", um, segs=22)
    for i, (dx, dy, m) in enumerate(((-0.03, 0.02, "M_Fabric_Navy"), (0.04, -0.01, "M_Plastic_Clear"), (0.0, -0.05, "M_Cover_Red"))):
        lathe("Umb%d" % i, [(0, 0), (0.012, 0.02), (0.035, 0.45), (0.012, 0.6), (0, 0.62)], (dx, dy, 0.05), m, um, rot=(dy * 120, -dx * 140, 0), segs=12)
        cable("Umb%d_Hook" % i, [(dx * 1.7, dy * 1.7, 0.65), (dx * 1.8, dy * 1.8, 0.74), (dx * 1.8 + 0.06, dy * 1.8, 0.74), (dx * 1.8 + 0.06, dy * 1.8, 0.69)], 0.008, "M_Wood_Dark", um, res=3)
    box("Lobby_Mat", (0.5, 0.9, 0.012), (1.88, -6.6, 0.006), "M_St_MotelDado", g, bev=0.003)
    hall = wall_face("Lobby_EastWall", g, (X, 0, 0), "east")
    kitsch(hall, "Lobby_Painting", (5.45, -0.004, 1.6), 0.5)
    kitsch(wall_face("Lobby_SouthArt", g, (0, Y0, 0), "south"), "Lobby_Painting2", (1.35, -0.004, 1.5), 0.62)
    sh = group("Shoe_Shelf", g, (-1.35, Y0 + 0.17, 0))
    for i, z in enumerate((0.04, 0.3, 0.56)):
        box("Shelf_Board%d" % i, (0.8, 0.3, 0.025), (0, 0, z), "M_Wood_Cherry", sh, bev=0.004)
    for sx in (-1, 1):
        box("Shelf_Side%d" % sx, (0.025, 0.3, 0.6), (sx * 0.4, 0, 0.3), "M_Wood_Cherry", sh, bev=0.004)
    for i in range(3):
        for s_ in (-1, 1):
            slipper(sh, "Lobby_Slipper%d_%d" % (i, s_), (-0.24 + i * 0.24 + s_ * 0.052, 0, 0.315), 0, "M_Slipper", 0.85)
    pothos(sh, "Shelf_Plant", (0.24, 0, 0.575), r=0.07, h=0.11, trail=0.2, leaves=8, seed=5)
    round_light("Lobby_Light0", g, (-0.7, -6.6, H), "M_St_Lamp", 0.2)
    round_light("Lobby_Light1", g, (1.3, -6.0, H), "M_St_Lamp", 0.2)


def bp_drape(name, parent, w, d, pos, mat, top_w, top_d):
    """A quilt over a bed whose head is at -X: it hangs on both sides and over the foot."""
    q = drape(name, parent, w, d, pos, mat, top_w, top_d, radius=0.045, puff=0.02, thickness=0.028, seed=4, res=(17, 18), hang=(False, True, True, True))
    return q


def telephone(name, parent, pos, rot_z, mat, buttons=True):
    """A corded telephone facing local -Y: a wedge of a base, the handset across its cradle, a coiled cord."""
    g = group(name, parent, pos, (0, 0, rot_z))
    dcm.extrude_shape(name + "_Base", [(-0.09, 0.0), (0.085, 0.0), (0.085, 0.075), (0.02, 0.07), (-0.09, 0.028)], 0.19, (-0.095, 0, 0), mat, g,
                      rot=(90, 0, 90), bev=0.01)
    for s in (-1, 1):
        box("%s_Cradle%d" % (name, s), (0.03, 0.045, 0.028), (s * 0.063, 0.045, 0.085), mat, g, bev=0.008)
        soft("%s_Cup%d" % (name, s), (0.052, 0.056, 0.026), 0.3, (s * 0.075, 0.045, 0.108), mat, g)
    cable(name + "_Handset", [(-0.075, 0.045, 0.118), (-0.035, 0.045, 0.138), (0.035, 0.045, 0.138), (0.075, 0.045, 0.118)], 0.015, mat, g)
    if buttons:
        tilt = math.degrees(math.atan2(0.042, 0.11))
        for r in range(4):
            for c in range(3):
                y = -0.07 + r * 0.022
                box("%s_Key%d%d" % (name, r, c), (0.02, 0.016, 0.008), (-0.03 + c * 0.03, y, 0.029 + (y + 0.09) * 0.381 + 0.002), "M_Plastic_Black", g,
                    rot=(tilt, 0, 0), bev=0.002)
    coil = []
    for i in range(91):
        t = i / 90
        a = t * 2 * math.pi * 13
        x = -0.1 - 0.05 * math.sin(t * math.pi)
        y = 0.045 - 0.12 * t
        z = 0.012 + 0.096 * max(0.0, 1 - t * 2.2)
        coil.append((x + 0.009 * math.cos(a), y, z + 0.009 * math.sin(a)))
    coil.append((-0.085, -0.075, 0.015))
    cable(name + "_Cord", coil, 0.0022, "M_Plastic_Black", g, res=2, bevel_res=0)
    return g


def innkeeper(root, pos):
    """An older woman with a perm behind the frosted glass: a simple dark shape, seated."""
    g = group("Innkeeper", root, pos)
    dark = "M_St_Silhouette"
    lathe("Keeper_Body", [(0, 0.55), (0.16, 0.56), (0.19, 0.8), (0.215, 1.02), (0.2, 1.1), (0.12, 1.17), (0.05, 1.2), (0, 1.2)], (0, 0, 0), dark, g, segs=22, angle=60)
    cylinder("Keeper_Neck", 0.045, 0.1, (0, -0.005, 1.17), dark, g, verts=14)
    sphere("Keeper_Head", 0.105, (0, -0.01, 1.34), dark, g, seg=20, rings=12, scale=(0.95, 0.95, 1.05))
    rnd = random.Random(27)
    for i in range(34):
        a = rnd.uniform(0, 2 * math.pi)
        el = rnd.uniform(-0.1, 1.45)
        x, y, z = math.cos(a) * math.cos(el) * 0.11, math.sin(a) * math.cos(el) * 0.11, math.sin(el) * 0.11
        if y < -0.05 and z < 0.06:
            continue
        sphere("Keeper_Curl%d" % i, rnd.uniform(0.034, 0.047), (x, y - 0.01, 1.355 + z), dark, g, seg=8, rings=5)
    return g


def motel(root):
    motel_corridor(root)
    motel_room(root)
    motel_room305(root)
    motel_lobby(root)
    for n, p in {"eye_lift": (-3.4, -0.1, 1.55), "poster": (-4.42, -0.74, 1.44), "eye_corr": (0.2, -0.15, 1.55), "corr_east": (4.4, 0, 1.4),
                 "corr_west": (-5.0, 0, 1.4), "eye_304_in": (1.15, 1.5, 1.55), "room304": (-0.4, 3.2, 0.9), "eye_bed": (0.35, 2.7, 1.18),
                 "vanity": (1.7, 2.68, 0.8), "window": (0.4, 4.43, 1.45), "roomphone": (-1.31, 1.5, 0.64), "door304_in": (1.2, 0.8, 1.3),
                 "eye_peep": (1.2, 0.86, 1.5), "peep_out": (1.2, -0.7, 1.35), "eye_door304": (1.2, -0.35, 1.55), "door304": (1.2, 0.72, 1.35),
                 "eye_door305": (3.5, -0.35, 1.55), "door305": (3.5, 0.72, 1.35),
                 # Close to the gap of a door on its chain, from the hinge's side: only from there one looks in.
                 "eye_gap304": (0.98, -0.02, 1.5), "gap304": (1.6, 0.9, 1.33), "eye_gap305": (3.28, -0.02, 1.5), "gap305": (3.9, 0.9, 1.33), "boy": (1.2, -0.45, 0), "hayoung": (3.5, 1.25, 0),
                 "mom_motel": (0.42, 2.65, 0.46), "wall305": (1.95, 2.08, 1.4), "eye_desk": (-0.55, -6.75, 1.55), "desk": (-0.7, -5.5, 1.35),
                 "deskphone": (0.06, -5.7, 1.1), "lobby_door": (2.18, -6.6, 1.2)}.items():
        mark(root, n, p)


# ================================================================ Saebom Hospital, the heart ward at night

def bed_height(x):
    """The raised head of the ward bed: the top of its mattress along x (the head is toward -x)."""
    return 0.72 + max(0.0, -0.05 - x) * math.tan(math.radians(24))


def sheet_mesh(name, parent, xs, ys, z_of, mat, thickness=0.012):
    """Cloth as a height field over a grid of points."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    verts = [[bm.verts.new((x, y, z_of(x, y))) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            f = bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            for loop, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (xs[a], ys[b])
    ob = dcm.mesh_object(name, bm, mat, parent, (0, 0, 0), (0, 0, 0))
    dcm.solidify(ob, thickness, offset=1.0)
    return dcm.smooth(ob, 180)


def mom_in_bed(root):
    """Asleep on her back under a white blanket, her face turned a little to the window."""
    g = group("Mom_Bed", root)
    CY = 2.32
    profile = [(-0.4, 0.2, 0.1), (-0.2, 0.25, 0.17), (0.08, 0.18, 0.13), (0.32, 0.23, 0.16), (0.66, 0.16, 0.135), (0.92, 0.12, 0.085),
               (1.1, 0.14, 0.15), (1.2, 0.14, 0.11), (1.34, 0.1, 0.0)]

    def body(x):
        if x <= profile[0][0]:
            return profile[0][1:]
        for (xa, wa, ha), (xb, wb, hb) in zip(profile, profile[1:]):
            if x <= xb:
                t = (x - xa) / (xb - xa)
                t = t * t * (3 - 2 * t)
                return wa + (wb - wa) * t, ha + (hb - ha) * t
        return profile[-1][1:]

    def blanket(x, y):
        w, h = body(x)
        dy = y - CY
        swell = h * max(0.0, 1 - (dy / (w * 1.5)) ** 2) ** 0.7
        fold = 0.004 * math.sin(x * 17 + y * 6) + 0.003 * math.sin(y * 23 - x * 5)
        over = max(0.0, abs(dy) - 0.44)
        drop = min(0.26, over * 4.0)
        return bed_height(x) + 0.012 + swell - drop + (fold if over == 0 else 0)
    ys = [CY + v for v in (-0.53, -0.52, -0.505, -0.475, -0.445)] + [CY - 0.41 + 0.041 * i for i in range(21)] + [CY + v for v in (0.445, 0.475, 0.505, 0.52, 0.53)]
    xs = [-0.34 + 0.043 * i for i in range(41)]
    sheet_mesh("Mom_Blanket", g, xs, ys, blanket, "M_St_Blanket")
    sheet_mesh("Mom_Fold", g, [-0.36 + 0.035 * i for i in range(6)], ys, lambda x, y: blanket(max(x, -0.34), y) + 0.016, "M_Sheet", 0.012)
    # Shoulders in the hospital's gown, out of the fold.
    sheet_mesh("Mom_Gown", g, [-0.47 + 0.02 * i for i in range(6)], [CY - 0.22 + 0.022 * i for i in range(21)],
               lambda x, y: bed_height(x) + 0.015 + 0.125 * max(0.0, 1 - ((y - CY) / 0.22) ** 2) ** 0.6, "M_St_Gown", 0.01)
    # One arm lies on the blanket, on the window's side, with the drip in the back of the hand.
    arm = [(-0.3, CY - 0.17), (-0.05, CY - 0.27), (0.22, CY - 0.28), (0.33, CY - 0.27)]
    pts = [(x, y, blanket(x, y) + (-0.05 if i == 0 else 0.032)) for i, (x, y) in enumerate(arm)]
    cable("Mom_Sleeve", pts[:3], 0.04, "M_St_Gown", g)
    cable("Mom_Wrist", [pts[2], pts[3]], 0.026, "M_St_Skin", g)
    hx, hy, hz = pts[3]
    sphere("Mom_Hand", 0.04, (hx + 0.04, hy + 0.006, hz - 0.006), "M_St_Skin", g, seg=14, rings=9, scale=(1.25, 0.85, 0.55))
    for i in range(4):
        cable("Mom_Finger%d" % i, [(hx + 0.065, hy - 0.022 + i * 0.016, hz - 0.006), (hx + 0.118 - abs(i - 1) * 0.008, hy - 0.024 + i * 0.018, hz - 0.018)], 0.0075,
              "M_St_Skin", g, res=2)
    box("Mom_Tape", (0.035, 0.035, 0.006), (hx + 0.03, hy, hz + 0.016), "M_Tape", g, bev=0.001)
    # The pillows and the head.
    for i, (dx, dz, w_) in enumerate(((-0.66, 0.04, 0.62), (-0.62, 0.095, 0.5))):
        soft("Mom_Pillow%d" % i, (0.34 - i * 0.05, w_, 0.07), 0.45, (dx, CY, bed_height(dx) + dz), "M_Pillow" if i else "M_Sheet", g, rot=(0, 24, 0))
    face = Vector((0.45, -0.62, 0.66)).normalized()
    crown = Vector((-1.0, 0.0, 0.42))
    crown = (crown - face * crown.dot(face)).normalized()
    basis = Matrix((crown.cross(face), crown, face)).transposed()
    centre = Vector((-0.585, CY - 0.01, bed_height(-0.6) + 0.195))
    head = group("Mom_Head", g, centre, tuple(math.degrees(a) for a in basis.to_euler()))
    A, B, C = 0.08, 0.102, 0.09

    def on_face(x, y, out=0.0015):
        return (x, y, C * math.sqrt(max(0.0, 1 - (x / A) ** 2 - (y / B) ** 2)) + out)
    sphere("Mom_Skull", 1.0, (0, 0, 0), "M_St_Skin", head, seg=28, rings=18, scale=(A, B, C))
    for s in (-1, 1):
        cable("Mom_Eye%d" % s, [on_face(s * 0.05, -0.002), on_face(s * 0.033, -0.012), on_face(s * 0.016, -0.004)], 0.0024, "M_St_Hands", head, res=8)
        cable("Mom_Brow%d" % s, [on_face(s * 0.053, 0.019), on_face(s * 0.034, 0.026), on_face(s * 0.015, 0.021)], 0.0019, "M_St_Hair", head, res=6)
    cable("Mom_Nose", [on_face(0.002, 0.008), on_face(0.0, -0.024, 0.011), on_face(-0.008, -0.03, 0.002)], 0.0045, "M_St_Skin", head, res=6)
    cable("Mom_Mouth", [on_face(-0.019, -0.053), on_face(0.0, -0.057, 0.002), on_face(0.019, -0.053)], 0.0028, "M_Flower_Pink", head, res=8)
    cap = sphere("Mom_HairCap", 1.0, (0, 0.012, -0.018), "M_St_Hair", head, seg=28, rings=18, scale=(A * 1.1, B * 1.06, C * 1.0))
    rnd = random.Random(6)
    curls = []
    n = 300
    for i in range(n):
        # Spread evenly over the head, and kept off the face.
        u = 1 - 2 * (i + 0.5) / n
        t = i * math.pi * (3 - math.sqrt(5))
        r = math.sqrt(1 - u * u)
        x, y, z = r * math.cos(t), u, r * math.sin(t)
        if z > 0.55 - 0.0 and y < 0.62 or (z > 0.15 and y < 0.2 and abs(x) < 0.86) or y < -0.62:
            continue
        curls.append(sphere("Mom_Curl%d" % i, rnd.uniform(0.0135, 0.0185), (x * A * 1.11, y * B * 1.1, z * C * 1.11), "M_St_Hair", head, seg=8, rings=5))
    join("Mom_Perm", curls)
    cable("Mom_Neck", [tuple(centre - crown * 0.06), (-0.43, CY, bed_height(-0.43) + 0.09)], 0.036, "M_St_Skin", g, res=4)
    return g


def ward_bed(root):
    g = group("Ward_Bed", root)
    CY = 2.32
    xs = [-0.9 + 0.075 * i for i in range(31)]
    for name, lo, hi, mat in (("Frame", -0.13, -0.09, "M_St_Steel"), ("Mattress", -0.09, 0.008, "M_Sheet")):
        bm = bmesh.new()
        sect = [[bm.verts.new((x, CY + sy * 0.46, bed_height(x) + z)) for sy, z in ((-1, lo), (1, lo), (1, hi), (-1, hi))] for x in xs]
        for a, b in zip(sect, sect[1:]):
            for k in range(4):
                bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
        bm.faces.new(sect[0])
        bm.faces.new(sect[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        ob = dcm.mesh_object("Ward_" + name, bm, mat, g, (0, 0, 0), (0, 0, 0))
        dcm.bevel(ob, 0.012)
    for i, (x, top) in enumerate(((-0.96, 1.33), (1.38, 0.95))):
        box("Ward_End%d" % i, (0.055, 1.0, 0.36), (x, CY, top - 0.18), "M_Wood_Light", g, bev=0.022, segs=3)
        box("Ward_Grip%d" % i, (0.06, 0.34, 0.045), (x, CY, top - 0.08), "M_St_SteelDark", g, bev=0.012)
        for s in (-1, 1):
            cylinder("Ward_Post%d_%d" % (i, s), 0.022, top - 0.2, (x, CY + s * 0.42, 0.08), "M_St_Steel", g, verts=10)
            cylinder("Ward_Wheel%d_%d" % (i, s), 0.06, 0.045, (x, CY + s * 0.42, 0.06), "M_Rubber_Black", g, rot=(90, 0, 0), verts=16, anchor="center", bev=0.008)
    box("Ward_Under", (2.0, 0.6, 0.06), (0.2, CY, 0.38), "M_St_SteelDark", g, bev=0.012)
    for x in (-0.3, 0.7):
        box("Ward_Lift%d" % int(x > 0), (0.1, 0.34, 0.24), (x, CY, 0.5), "M_St_SteelDark", g, bev=0.012)
    for side, y in (("F", CY + 0.5), ("B", CY - 0.5)):
        if side == "B":
            continue            # the rail on the window's side is down
        parts = [box("Ward_RailTop", (0.95, 0.028, 0.028), (0.15, y, 0.98), "M_St_Steel", g, bev=0.008)]
        parts += [cylinder("Ward_RailPost%d" % i, 0.011, 0.34, (-0.3 + i * 0.3, y, 0.64), "M_St_Steel", g, verts=8) for i in range(4)]
        join("Ward_Rail", parts)


def ward(root):
    T = 0.1
    X0, X1, Y0, Y1, H = -1.8, 2.3, 1.3, 3.8, 2.5
    g = group("Ward_Room", root)
    surface("Ward_Floor", (X1 - X0, Y1 - Y0, 0.1), ((X0 + X1) / 2, (Y0 + Y1) / 2, -0.05), "M_St_HospFloor", g)
    box("Ward_Ceiling", (X1 - X0 + 0.2, Y1 - Y0 + 0.1, 0.08), ((X0 + X1) / 2, (Y0 + Y1) / 2 + 0.05, H + 0.04), "M_St_BusCeiling", g, bev=0)
    back_window = (1.45, 2.15, 1.05, 2.05)
    for tag, z0, z1, mat in (("Low", 0, 0.9, "M_St_HospLow"), ("Up", 0.9, H, "M_St_HospWall")):
        walls("Ward_N" + tag, g, "x", Y1 + T / 2, X0 - T, X1 + T, z0, z1, mat, [back_window], T)
        walls("Ward_W" + tag, g, "y", X0 - T / 2, Y0, Y1, z0, z1, mat, [], T)
        walls("Ward_E" + tag, g, "y", X1 + T / 2, Y0, Y1, z0, z1, mat, [], T)
    nw = group("Ward_BackWindow", g, (1.8, Y1 + 0.045, 1.55))
    window_frame("WardBack", nw, 0.7, 1.0)
    backdrop("NIGHT_WardSnow", nw, 1.5, 1.5, (0, 0.4, 0), "M_St_SnowNight")
    for i in range(5):
        box("Ward_Blind%d" % i, (0.72, 0.012, 0.05), (1.8, Y1 - 0.03, 2.02 - i * 0.045), "M_Paint_Ivory", g, rot=(28, 0, 0), bev=0.002)
    ward_bed(root)
    mom_in_bed(root)
    # Curtains drawn back at both ends of their track.
    cylinder("Ward_Track", 0.012, X1 - X0 - 0.2, (X0 + 0.1, 3.2, 2.33), "M_St_Steel", g, rot=(0, 90, 0), verts=8)
    light_curtain("Ward_CurtainL", g, -1.72, -1.25, 2.31, 0.3, 3.2, folds=6, mat="M_St_CurtainWard")
    light_curtain("Ward_CurtainR", g, 2.22, 1.86, 2.31, 0.3, 3.2, folds=5, mat="M_St_CurtainWard")
    for i, x in enumerate((-1.6, -1.4, 2.0, 2.12)):
        cylinder("Ward_Hanger%d" % i, 0.004, 0.17, (x, 3.2, 2.33), "M_Metal_Chrome", g, verts=6)
    # Drip stand at the head, on the far side.
    dr = group("DripStand", g, (-0.55, 2.98, 0))
    cylinder("Drip_Pole", 0.012, 1.88, (0, 0, 0.05), "M_St_Steel", dr, verts=10)
    for i in range(5):
        a = i * 2 * math.pi / 5
        cable("Drip_Leg%d" % i, [(0, 0, 0.09), (0.22 * math.cos(a), 0.22 * math.sin(a), 0.045)], 0.012, "M_St_Steel", dr, res=1)
        sphere("Drip_Castor%d" % i, 0.022, (0.23 * math.cos(a), 0.23 * math.sin(a), 0.025), "M_Rubber_Black", dr, seg=10, rings=6)
    cable("Drip_Hooks", [(-0.14, 0, 1.9), (-0.14, 0, 1.94), (0, 0, 1.93), (0.14, 0, 1.94), (0.14, 0, 1.9)], 0.006, "M_St_Steel", dr, res=3)
    box("Drip_Bag", (0.1, 0.035, 0.2), (0.14, 0, 1.74), "M_St_Water", dr, bev=0.016)
    box("Drip_Label", (0.075, 0.002, 0.07), (0.14, -0.019, 1.75), "M_Paper_White", dr, bev=0)
    cylinder("Drip_Chamber", 0.012, 0.07, (0.14, 0, 1.55), "M_Plastic_Clear", dr, verts=10)
    cable("Drip_Tube", [(-0.41, 2.98, 1.55), (-0.3, 2.9, 1.2), (0.0, 2.55, 0.92), (0.12, 2.2, 1.02), (0.385, 2.07, 0.915)], 0.0028, "M_Plastic_Clear", g, res=12)
    # The monitor on its own stand, leaning in over the bed.
    mo = group("Monitor", g, (0.02, 2.93, 0))
    cylinder("Mon_Pole", 0.02, 1.3, (0, 0.06, 0), "M_St_Steel", mo, verts=10)
    cylinder("Mon_Foot", 0.18, 0.04, (0, 0.06, 0), "M_St_SteelDark", mo, verts=20, bev=0.012)
    box("Mon_Case", (0.56, 0.11, 0.26), (0, 0.02, 1.4), "M_Plastic_White", mo, bev=0.022, segs=3)
    box("Mon_Bezel", (0.515, 0.012, 0.18), (0, -0.036, 1.418), "M_Plastic_Black", mo, bev=0.004)
    screen = plane("MONITOR_Screen", 0.4, 0.1, (-0.045, -0.044, 1.43), "M_St_Monitor", mo, rot=(90, 0, 0))
    uv_job(screen, "planar_local", rect=(0, 0, 1, 1))
    paper("Mon_Vitals", mo, "vitals", 0.085, (0.208, -0.0435, 1.43), mat="M_St_Signs2Glow")
    for i in range(4):
        cylinder("Mon_Knob%d" % i, 0.012, 0.012, (-0.16 + i * 0.07, -0.04, 1.305), "M_Plastic_Gray", mo, rot=(90, 0, 0), verts=10, anchor="center")
    cable("Mon_Lead", [(-0.02, 2.93, 1.29), (-0.25, 2.8, 0.85), (-0.3, 2.55, 0.86)], 0.004, "M_Cable", g, res=8)
    # A bedside cabinet with a lamp and a cup, a chair for whoever stays.
    cb = group("Ward_Cabinet", g, (-1.38, 2.72, 0))
    box("WCab_Body", (0.46, 0.46, 0.76), (0, 0, 0.4), "M_Wood_Light", cb, bev=0.02)
    for i, z in enumerate((0.64, 0.34)):
        box("WCab_Front%d" % i, (0.4, 0.014, 0.22 if i == 0 else 0.34), (0, -0.232, z), "M_Paint_Ivory", cb, bev=0.006)
        box("WCab_Pull%d" % i, (0.1, 0.014, 0.016), (0, -0.244, z + 0.06), "M_Metal_Chrome", cb, bev=0.004)
    lm = group("Ward_NightLamp", cb, (-0.08, 0.04, 0.78))
    cylinder("WLamp_Base", 0.06, 0.02, (0, 0, 0), "M_St_SteelDark", lm, verts=18, bev=0.005)
    cylinder("WLamp_Stem", 0.008, 0.18, (0, 0, 0.02), "M_St_SteelDark", lm, verts=8)
    lathe("WLamp_Shade", [(0.05, 0.3), (0.1, 0.18), (0.108, 0.18), (0.056, 0.305)], (0, 0, 0), "M_St_Lamp", lm, segs=24, angle=35)
    mug(cb, "Ward_Mug", (0.1, -0.08, 0.78), "M_Ceramic_White", 140)
    box("Ward_Tissues", (0.2, 0.11, 0.07), (0.09, 0.11, 0.815), "M_Plastic_Teal", cb, rot=(0, 0, 10), bev=0.014)
    ch = group("Ward_Chair", g, (1.82, 2.35, 0), (0, 0, -100))
    box("WChair_Seat", (0.46, 0.46, 0.07), (0, 0, 0.44), "M_St_HospLow", ch, bev=0.025)
    box("WChair_Back", (0.44, 0.06, 0.4), (0, 0.22, 0.75), "M_St_HospLow", ch, rot=(-8, 0, 0), bev=0.025)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder("WChair_Leg%d%d" % (sx, sy), 0.017, 0.42, (sx * 0.19, sy * 0.19, 0), "M_St_Steel", ch, verts=8)
        box("WChair_Arm%d" % sx, (0.05, 0.42, 0.035), (sx * 0.25, 0.02, 0.63), "M_Wood_Light", ch, bev=0.012)
        cylinder("WChair_ArmPost%d" % sx, 0.014, 0.2, (sx * 0.25, -0.16, 0.44), "M_St_Steel", ch, verts=8)
    soft("Ward_Blanket2", (0.34, 0.3, 0.07), 0.2, (1.82, 2.35, 0.53), "M_Fabric_Mustard", g, rot=(0, 0, -10))
    pothos(g, "Ward_Plant", (1.9, 3.55, 1.02), r=0.07, h=0.1, trail=0.2, leaves=8, seed=8)
    box("Ward_Shelf", (0.3, 0.18, 0.025), (1.9, 3.71, 1.005), "M_Wood_Light", g, bev=0.004)
    north = wall_face("Ward_NorthWall", g, (0, Y1, 0), "north")
    box("Ward_Headrail", (2.0, 0.05, 0.14), (-0.3, -0.025, 1.72), "M_St_Steel", north, bev=0.01)
    for i in range(5):
        cylinder("Ward_Outlet%d" % i, 0.026, 0.015, (-1.1 + i * 0.22, -0.056, 1.72), ("M_Pin_Green", "M_Pin_Yellow", "M_Paper_White")[i % 3], north, rot=(90, 0, 0), verts=14, anchor="center")
    round_light("Ward_Light", g, (0.4, 2.4, H), "M_St_TubeOff", 0.22)


def waiting_bench(root):
    g = group("Bench", root)
    seats = (0.1, 0.63, 1.16)
    parts = [box("Bench_Beam", (1.66, 0.09, 0.06), (0.63, -0.95, 0.33), "M_St_SteelDark", g, bev=0.012)]
    for x in (-0.05, 1.31):
        parts.append(box("Bench_Leg%d" % int(x > 0), (0.06, 0.09, 0.3), (x, -0.95, 0.165), "M_St_SteelDark", g, bev=0.008))
        parts.append(box("Bench_Foot%d" % int(x > 0), (0.07, 0.42, 0.035), (x, -0.95, 0.018), "M_St_SteelDark", g, bev=0.008))
    join("Bench_Frame", parts)
    for i, x in enumerate(seats):
        box("Bench_Seat%d" % i, (0.5, 0.42, 0.07), (x, -0.92, 0.415), "M_St_Seat", g, bev=0.028, segs=3)
        box("Bench_Back%d" % i, (0.48, 0.06, 0.36), (x, -1.135, 0.73), "M_St_Seat", g, rot=(7, 0, 0), bev=0.028, segs=3)
        for part in ("Bench_Seat%d" % i, "Bench_Back%d" % i):
            uv_job(bpy.data.objects[part], "box", scale=2.0)
        box("Bench_Stay%d" % i, (0.06, 0.035, 0.3), (x, -1.14, 0.46), "M_St_SteelDark", g, rot=(8, 0, 0), bev=0.006)
    for x in (-0.165, 1.425):
        box("Bench_Arm%d" % int(x > 0), (0.045, 0.36, 0.035), (x, -0.92, 0.6), "M_St_SteelDark", g, bev=0.012)
        box("Bench_ArmPost%d" % int(x > 0), (0.03, 0.03, 0.2), (x, -0.86, 0.49), "M_St_SteelDark", g, bev=0.006)
    # Somebody's padded school jacket, folded, on the middle seat.
    j = group("PROP_Jacket", root, (0.62, -0.91, 0.45), (0, 0, 184))
    soft("Jacket_Under", (0.42, 0.34, 0.05), 0.35, (0, 0, 0.03), "M_St_Padding", j)
    for i, y in enumerate((-0.105, 0.0, 0.105)):
        soft("Jacket_Quilt%d" % i, (0.4, 0.108, 0.05), 0.55, (0, y, 0.082), "M_St_Padding", j)
    for s in (-1, 1):
        cable("Jacket_Sleeve%d" % s, [(s * 0.19, 0.11, 0.07), (s * 0.225, -0.02, 0.085), (s * 0.15, -0.13, 0.095)], 0.037, "M_St_Padding", j)
        cylinder("Jacket_Cuff%d" % s, 0.035, 0.045, (s * 0.135, -0.14, 0.096), "M_Plastic_Black", j, rot=(0, -s * 90, 0), verts=14, anchor="center", bev=0.008)
    soft("Jacket_Hood", (0.24, 0.12, 0.08), 0.5, (0, 0.16, 0.085), "M_St_Padding", j)
    rnd = random.Random(12)
    join("Jacket_Fur", [sphere("Jacket_Tuft%d" % i, rnd.uniform(0.02, 0.028), (-0.115 + i * 0.0192, 0.175 - 0.065 * math.sin(math.pi * i / 12) + rnd.uniform(-0.006, 0.006),
                                0.108 + 0.032 * math.sin(math.pi * i / 12)), "M_Fabric_Cream", j, seg=8, rings=5) for i in range(13)])
    # The name on its chest, toward whoever sits beside it.
    lying("Jacket_Name", j, "school", 0.15, (-0.075, -0.004, 0.1262), spin=66)


def hospital(root):
    T = 0.1
    X0, X1, Y, H = -4.0, 5.0, 1.2, 2.5
    g = group("Hosp_Corridor", root)
    surface("Hosp_Floor", (X1 - X0, 2 * Y, 0.1), ((X0 + X1) / 2, 0, -0.05), "M_St_HospFloor", g)
    for i, (y, m) in enumerate(((0.3, "M_Pin_Green"), (0.38, "M_St_LineYellow"))):
        box("Hosp_Line%d" % i, (X1 - X0, 0.04, 0.002), ((X0 + X1) / 2, y, 0.001), m, g, bev=0)
    box("Hosp_Ceiling", (X1 - X0 + 0.2, 2 * Y + 0.2, 0.08), ((X0 + X1) / 2, 0, H + 0.04), "M_St_BusCeiling", g, bev=0)
    window = (-1.0, 1.4, 0.9, 2.0)
    door = (2.4, 3.3, 0.0, 2.1)
    end = (-0.6, 0.6, 0.95, 2.05)
    for tag, z0, z1, mat in (("Low", 0, 0.9, "M_St_HospLow"), ("Up", 0.9, H, "M_St_HospWall")):
        walls("Hosp_N" + tag, g, "x", Y + T / 2, X0 - T, X1 + T, z0, z1, mat, [window, door], T)
        walls("Hosp_S" + tag, g, "x", -Y - T / 2, X0 - T, X1 + T, z0, z1, mat, [], T)
        walls("Hosp_W" + tag, g, "y", X0 - T / 2, -Y, Y, z0, z1, mat, [], T)
        walls("Hosp_E" + tag, g, "y", X1 + T / 2, -Y, Y, z0, z1, mat, [end], T)
    skirts = [box("HSkirt_S", (X1 - X0, 0.012, 0.09), ((X0 + X1) / 2, -Y + 0.006, 0.045), "M_St_SteelDark", g, bev=0.002),
              box("HSkirt_N1", (2.4 - X0, 0.012, 0.09), ((X0 + 2.4) / 2, Y - 0.006, 0.045), "M_St_SteelDark", g, bev=0.002),
              box("HSkirt_N2", (X1 - 3.3, 0.012, 0.09), ((3.3 + X1) / 2, Y - 0.006, 0.045), "M_St_SteelDark", g, bev=0.002)]
    join("Hosp_Skirting", skirts)
    # The window into the ward.
    ww = group("Glass_Window", g, (0.2, Y + 0.05, 1.45))
    parts = [box("Glass_L", (0.05, 0.13, 1.1), (-1.2 + 0.025, 0, 0), "M_PVC", ww), box("Glass_R", (0.05, 0.13, 1.1), (1.2 - 0.025, 0, 0), "M_PVC", ww),
             box("Glass_T", (2.4, 0.13, 0.05), (0, 0, 0.55 - 0.025), "M_PVC", ww), box("Glass_B", (2.4, 0.13, 0.05), (0, 0, -0.55 + 0.025), "M_PVC", ww)]
    join("Glass_Frame", parts)
    box("Glass_Pane", (2.3, 0.004, 1.0), (0, 0.02, 0), "M_St_GlassNight", ww, bev=0)
    box("Glass_Sill", (2.5, 0.1, 0.03), (0, -0.09, -0.565), "M_Stone_Sill", ww, bev=0.006)
    # The ward's door beside it, with its slit of glass, number and card.
    casing("HDoor_Case", g, 2.85, Y - 0.008, 0.9, 2.1, 0.02, "M_PVC", 0.06)
    walls("HDoor_Leaf", g, "x", Y + 0.04, 2.41, 3.29, 0, 2.09, "M_Wood_Light", [(2.55, 2.72, 1.15, 1.75)], 0.045)
    box("HDoor_Slit", (0.17, 0.006, 0.6), (2.635, Y + 0.04, 1.45), "M_St_GlassNight", g, bev=0)
    casing("HDoor_SlitCase", g, 2.635, Y + 0.012, 0.17, 0.6, 0.012, "M_Metal_Chrome", 0.018, z=1.15, sill=True)
    cable("HDoor_Handle", [(2.52, Y + 0.02, 1.0), (2.52, Y - 0.035, 1.0), (2.68, Y - 0.035, 1.0)], 0.013, "M_Metal_Chrome", g, res=3)
    box("HDoor_Kick", (0.86, 0.006, 0.2), (2.85, Y + 0.015, 0.12), "M_St_Steel", g, bev=0.002)
    north = wall_face("Hosp_NorthWall", g, (0, Y, 0), "north")
    paper("Ward_Number", north, "plate502", 0.2, (3.52, -0.008, 1.62))
    paper("Ward_Card", north, "wardcard", 0.26, (3.55, -0.008, 1.38))
    san = group("Sanitiser", north, (2.16, -0.05, 1.2))
    box("San_Body", (0.13, 0.09, 0.24), (0, 0, 0), "M_Plastic_White", san, bev=0.022)
    box("San_Spout", (0.035, 0.05, 0.025), (0, -0.04, -0.13), "M_Plastic_Gray", san, bev=0.006)
    paper("San_Label", san, "sanitiser", 0.1, (0, -0.0465, 0.01))
    paper("Ward_Sign", north, "wardsign", 0.74, (-1.55, -0.022, 1.95))
    box("Ward_SignBack", (0.76, 0.02, 0.2), (-1.55, -0.01, 1.95), "M_St_SteelDark", north, bev=0.004)
    paper("Notice_Board", north, "noticeboard", 0.82, (-2.55, -0.026, 1.45))
    box("Notice_Frame", (0.86, 0.024, 0.55), (-2.55, -0.012, 1.45), "M_Wood_Light", north, bev=0.006)
    turning_clock("CLOCKH", "Hosp_Clock", north, (1.8, 0, 2.17), 0.15, second=True)
    rails = []
    for i, (a, b) in enumerate(((-3.9, -3.05), (-2.05, -1.15), (1.55, 2.0), (3.75, 3.95))):
        rails.append(box("HRail_N%d" % i, (b - a, 0.045, 0.045), ((a + b) / 2, Y - 0.07, 0.86), "M_Wood_Light", g, bev=0.018))
        for x in (a + 0.06, b - 0.06):
            rails.append(box("HRail_NS%d_%d" % (i, int(x * 100)), (0.025, 0.06, 0.02), (x, Y - 0.03, 0.85), "M_St_Steel", g, bev=0.003))
    for i, (a, b) in enumerate(((-3.9, -2.95), (-1.55, -0.45), (1.75, 4.9))):
        rails.append(box("HRail_S%d" % i, (b - a, 0.045, 0.045), ((a + b) / 2, -Y + 0.07, 0.86), "M_Wood_Light", g, bev=0.018))
        for x in (a + 0.06, (a + b) / 2, b - 0.06):
            rails.append(box("HRail_SS%d_%d" % (i, int(x * 100)), (0.025, 0.06, 0.02), (x, -Y + 0.03, 0.85), "M_St_Steel", g, bev=0.003))
    join("Hosp_Rails", rails)
    # The south wall over the bench: two quiet pictures of hills.
    south = wall_face("Hosp_SouthWall", g, (0, -Y, 0), "south")
    for i, x in enumerate((-1.05, -0.27)):
        frame(south, "Hosp_Print%d" % i, (x, -0.005, 1.55), (0, 0, 0), 0.56, 0.43, 0.03, "M_Wood_Light", S2("hills"), photo_mat="M_St_Signs2")
    paper("Hosp_Notice2", south, "noticeboard", 0.6, (2.35, -0.022, 1.5))
    box("Hosp_Notice2Frame", (0.63, 0.02, 0.41), (2.35, -0.01, 1.5), "M_St_SteelDark", south, bev=0.004)
    # The double doors at the west end.
    west = wall_face("Hosp_West", g, (X0, 0, 0), "west")
    casing("HDbl_Case", west, 0, -0.012, 1.7, 2.15, 0.03, "M_PVC", 0.07)
    for s in (-1, 1):
        box("HDbl_Leaf%d" % s, (0.84, 0.03, 2.13), (s * 0.424, -0.016, 1.075), "M_St_HospLow", west, bev=0.006)
        cylinder("HDbl_Rim%d" % s, 0.17, 0.014, (s * 0.42, -0.036, 1.55), "M_St_Steel", west, rot=(90, 0, 0), verts=32, anchor="center", bev=0.004)
        cylinder("HDbl_Round%d" % s, 0.14, 0.004, (s * 0.42, -0.0445, 1.55), "M_Window_Dark", west, rot=(90, 0, 0), verts=32, anchor="center")
        box("HDbl_Push%d" % s, (0.09, 0.012, 0.36), (s * 0.09, -0.038, 1.12), "M_St_Steel", west, bev=0.003)
        box("HDbl_Kick%d" % s, (0.8, 0.006, 0.24), (s * 0.424, -0.034, 0.15), "M_St_Steel", west, bev=0.002)
    paper("Hosp_Name", west, "hospname", 1.0, (0, -0.035, 2.34))
    # The window at the east end: night, and snow.
    east = wall_face("Hosp_East", g, (X1, 0, 0), "east")
    ew = group("Hosp_EndWindow", east, (0, 0.05, 1.5))
    window_frame("HospEnd", ew, 1.2, 1.1)
    backdrop("NIGHT_HospSnow", ew, 2.4, 2.4, (0, 0.5, 0), "M_St_SnowNight")
    soft("Hosp_SnowSill", (1.14, 0.06, 0.04), 0.4, (0, 0.085, -0.5), "M_Paper_White", ew)
    paper("Hosp_Exit", east, "exit", 0.36, (0.92, -0.02, 2.25), mat="M_St_Signs2Glow")
    # A vending machine, lit, at the far end.
    vd = group("Vending", g, (4.35, Y - 0.36, 0))
    box("HVend_Body", (0.82, 0.68, 1.82), (0, 0, 0.92), "M_St_SteelDark", vd, bev=0.018)
    card("HVend_Front", vd, 0.78, 1.56, (0, -0.342, 0.98), (0, 0, 0), "M_St_BusLed", S("vending"))
    for s in (-1, 1):
        box("HVend_Foot%d" % s, (0.1, 0.6, 0.02), (s * 0.34, 0, 0.01), "M_Plastic_Black", vd, bev=0.003)
    trash_bin(g, "Hosp_Bin", (3.7, Y - 0.17, 0), "M_Plastic_Gray")
    # A nurse's trolley left by the wall.
    tr = group("Cart", g, (-2.25, -0.9, 0))
    parts = [box("Cart_Shelf%d" % i, (0.7, 0.44, 0.03), (0, 0, z), "M_St_Steel", tr, bev=0.008) for i, z in enumerate((0.22, 0.56, 0.9))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(cylinder("Cart_Post%d%d" % (sx, sy), 0.012, 0.86, (sx * 0.33, sy * 0.2, 0.09), "M_St_Steel", tr, verts=8))
            cylinder("Cart_Wheel%d%d" % (sx, sy), 0.045, 0.03, (sx * 0.33, sy * 0.2, 0.045), "M_Rubber_Black", tr, rot=(90, 0, 0), verts=14, anchor="center")
    join("Cart_Frame", parts)
    for i, (x, m) in enumerate(((-0.2, "M_Plastic_Teal"), (0.08, "M_Plastic_White"))):
        box("Cart_Tray%d" % i, (0.24, 0.3, 0.07), (x, 0, 0.95), m, tr, bev=0.014)
    for i in range(4):
        cylinder("Cart_Bottle%d" % i, 0.028, 0.12, (0.27, -0.12 + i * 0.08, 0.915), ("M_Glass_Bottle", "M_Plastic_White", "M_St_Water", "M_Plastic_Blue")[i], tr, verts=12, bev=0.006)
    for i in range(3):
        box("Cart_Linen%d" % i, (0.5, 0.34, 0.055), (0, 0, 0.605 + i * 0.057), "M_Sheet" if i % 2 else "M_St_Gown", tr, bev=0.02)
    waiting_bench(root)
    bag = group("PlasticBag", g, (-0.42, -0.94, 0), (0, 0, 14))
    soft("Bag_Sack", (0.24, 0.17, 0.16), 0.35, (0, 0, 0.11), "M_Paper_White", bag)
    for s in (-1, 1):
        cable("Bag_Loop%d" % s, [(s * 0.09, 0, 0.17), (s * 0.07, 0, 0.27), (s * 0.015, 0, 0.2)], 0.008, "M_Paper_White", bag)
    lathe("Bag_Bottle", [(0, 0), (0.027, 0), (0.027, 0.12), (0.012, 0.15), (0.012, 0.17), (0, 0.17)], (0.04, 0, 0.14), "M_St_Water", bag, segs=12)
    for i, (x, m) in enumerate(((-3.0, "M_St_TubeOff"), (-0.6, "M_St_Tube"), (1.8, "M_St_TubeOff"), (4.0, "M_St_Tube"))):
        lg = group("Hosp_Light%d" % i, g, (x, -0.1, H))
        box("HLight_Rim%d" % i, (0.96, 0.34, 0.02), (0, 0, -0.01), "M_Metal_Gray", lg, bev=0.005)
        box("HLight_Lens%d" % i, (0.9, 0.28, 0.02), (0, 0, -0.022), m, lg, bev=0.006)
    ward(root)
    for n, p in {"eye_bench": (0.1, -0.82, 1.12), "glass": (-0.35, 2.3, 0.98), "jacket": (0.62, -0.91, 0.55), "bench_arin": (1.15, -0.9, 0.46),
                 "monitor": (-0.03, 2.885, 1.43), "hosp_door": (2.85, 1.2, 1.2), "hosp_end": (5.0, 0.0, 1.45)}.items():
        mark(root, n, p)


# ================================================================ build, export, preview

SETS = {"home": (home, "SM_St_Home"), "plant": (plant, "SM_St_Plant"), "break": (break_room, "SM_St_Break"), "bus": (bus, "SM_St_Bus"),
        "motel": (motel, "SM_St_Motel"), "hospital": (hospital, "SM_St_Hospital")}

SHOTS = {
    "home": [("morning", "eye_morning", "table"), ("door", "eye_morning", "door"), ("tv", "eye_morning", "tv"), ("night", "eye_night", "night_door"), ("fall", "eye_fall", "mom_down"), ("watch", "eye_watch", None)],
    "plant": [("line", "eye_plant", "line"), ("vending", "eye_vending", "vending"), ("late", "eye_late", "late")],
    "break": [("table", "eye_break", "break"), ("wallphone", "eye_wallphone", "wallphone"), ("counter", "eye_counter", "counter"),
              ("night", "eye_night_br", "window_br", {"time": "NIGHT"}), ("night_table", "eye_night_br", "table_br", {"time": "NIGHT"}),
              ("night_door", "eye_door_br", "door_br", {"time": "NIGHT"}), ("locker_shut", "eye_locker_br", "locker_br", {"time": "NIGHT"}),
              ("locker_open", "eye_locker_br", "locker_br", {"time": "NIGHT", "rot": {"DOOR_TaeminLocker": 105}}),
              ("locker_close", (1.35, 0.1, 1.0), "locker_br", {"time": "NIGHT", "rot": {"DOOR_TaeminLocker": 105}}),
              ("night_wide", (1.4, -1.55, 2.1), (-0.5, 0.8, 0.8), {"time": "NIGHT"}), ("day_lockers", "eye_locker_br", "locker_br")],
    "bus": [("seat", "eye_bus", "bus"), ("window", "eye_bus", "bus_window")],
    # A fourth entry: the time of day, parts hidden, groups turned about +Z (degrees) or moved along x. An eye or a
    # target may also be a point.
    "motel": [("lift_poster", "eye_lift", "poster"), ("flyer_off", (-3.75, 0.2, 1.5), "poster", {"hide": ["PROP_Flyer"]}),
              ("lift", "eye_lift", "corr_west"), ("corr_east", "eye_corr", "corr_east"), ("corr_west", "eye_corr", "corr_west"),
              ("door304_shut", "eye_door304", "door304"), ("door304_75", "eye_door304", "door304", {"rot": {"DOOR_304": 75}, "hide": ["CHAIN_304", "GLOW_304"]}),
              ("door304_105", "eye_door304", "door304", {"rot": {"DOOR_304": 105}, "hide": ["CHAIN_304", "GLOW_304"]}),
              ("door304_none", "eye_door304", "door304", {"hide": ["DOOR_304", "CHAIN_304", "GLOW_304"]}),
              ("gap304", "eye_gap304", "gap304", {"rot": {"DOOR_304": ON_THE_CHAIN}, "curtain": "Shut"}),
              ("gap305", "eye_gap305", "gap305", {"rot": {"DOOR_305": ON_THE_CHAIN}}),
              ("door305", "eye_door305", "door305", {"rot": {"DOOR_305": 75}, "hide": ["CHAIN_305", "GLOW_305"]}),
              ("room_in", "eye_304_in", "room304"), ("room_in_shut", "eye_304_in", "room304", {"time": "LATE", "curtain": "Shut"}),
              ("bed", "eye_bed", "vanity"), ("bed_window", "eye_bed", "window", {"time": "DAY"}), ("train", "eye_bed", "window", {"move": {"TRAIN_Window": 4.0}}),
              ("bed_phone", "eye_bed", "roomphone"), ("bed_door", "eye_bed", "door304_in"), ("bed_wall", "eye_bed", "wall305"),
              ("vanity", (0.85, 2.35, 1.35), "vanity"), ("phone_close", (-0.75, 1.55, 1.05), "roomphone"), ("peep", "eye_peep", "peep_out", {"hide": ["DOOR_304", "CHAIN_304"]}),
              ("room_back", (-0.9, 4.0, 1.7), (0.9, 1.0, 0.9)), ("desk", "eye_desk", "desk"), ("deskphone", (0.4, -6.35, 1.45), "deskphone"),
              ("lobby_door", "eye_desk", "lobby_door"), ("lobby_wide", (1.5, -7.8, 1.8), (-1.0, -5.3, 1.0)), ("lobby_hall", (-1.2, -7.6, 1.7), (1.4, -4.9, 0.9)),
              ("clock_17", (-1.05, 2.65, 1.55), (-1.56, 2.65, 1.62), {"hands": {"CLOCK304_Hour": 150, "CLOCK304_Minute": 0}}),
              ("clock_2347", (-1.05, 2.65, 1.55), (-1.56, 2.65, 1.62), {"hands": {"CLOCK304_Hour": 353.5, "CLOCK304_Minute": 282}})],
    "hospital": [("bench", "eye_bench", "glass"), ("monitor", "eye_bench", "monitor"), ("window_close", (0.1, 0.75, 1.6), "glass"),
                 ("face", (-0.25, 1.55, 1.45), (-0.55, 2.3, 1.02)), ("jacket", "eye_bench", "jacket"), ("jacket_close", (1.0, -0.45, 1.05), "jacket"),
                 ("arin", "eye_bench", "bench_arin"), ("door", "eye_bench", "hosp_door"), ("end", "eye_bench", "hosp_end"),
                 ("west", (2.6, -0.3, 1.6), (-4.0, 0.2, 1.3)), ("east", (-1.6, -0.4, 1.6), (5.0, 0.3, 1.2)), ("bench_front", (0.7, 0.9, 1.55), (0.6, -1.0, 0.6)),
                 ("ward_in", (2.1, 1.5, 1.9), (-0.8, 2.8, 0.8)),
                 ("clock_17", (1.8, 0.6, 2.05), (1.8, 1.16, 2.17), {"hands": {"CLOCKH_Hour": 150, "CLOCKH_Minute": 0, "CLOCKH_Second": 210}}),
                 ("clock_2347", (1.8, 0.6, 2.05), (1.8, 1.16, 2.17), {"hands": {"CLOCKH_Hour": 353.5, "CLOCKH_Minute": 282, "CLOCKH_Second": 90}})],
}


# The later chapters' places are in files of their own, each with a `build(root)` and its SHOTS.
APART = {"pasta": ("story_pasta", "SM_St_Pasta"),
         "car": ("story_car", "SM_St_Car"), "station": ("story_station", "SM_St_Station"),
         "floor": ("story_floor", "SM_St_Floor"), "street": ("story_street", "SM_St_Street"), "centre": ("story_centre", "SM_St_Centre")}


def textured(specs):
    """For the preview's eyes only: each material shows its picture, and glass lets through what it would."""
    for name, spec in specs.items():
        mat = bpy.data.materials.get(name)
        if mat is None:
            continue
        if spec.get("shader") == "glass":
            mat.diffuse_color = (*mat.diffuse_color[:3], spec.get("tint_alpha", 0.2))
        picture = spec.get("texture")
        if not picture:
            continue
        for folder in (os.path.join(PROJECT, "Assets", "_Game", "Art", "Story", "Textures"), os.path.join(PROJECT, "Assets", "_Game", "Art", "Textures")):
            path = os.path.join(folder, picture + ".png")
            if os.path.exists(path):
                mat.use_nodes = True
                node = mat.node_tree.nodes.new("ShaderNodeTexImage")
                node.image = bpy.data.images.load(path, check_existing=True)
                node.extension = 'REPEAT'
                mat.node_tree.nodes.active = node
                break


PICTURED = ("pasta", "motel", "hospital", "car", "station", "floor", "street", "centre")


def preview(which, out_dir, specs):
    os.makedirs(out_dir, exist_ok=True)
    scn = bpy.context.scene
    scn.render.engine = 'BLENDER_WORKBENCH'
    sd = scn.display.shading
    sd.light, sd.color_type, sd.show_object_outline, sd.show_cavity = 'STUDIO', 'MATERIAL', True, True
    scn.render.resolution_x, scn.render.resolution_y = 1280, 720
    if which in PICTURED:
        textured(specs)
        sd.color_type = 'TEXTURE'
        sd.show_backface_culling = True     # as Unity does: a sheet facing the wrong way is not there
        scn.view_settings.view_transform = 'Standard'

    def chain_of(ob):
        while ob is not None:
            yield ob.name
            ob = ob.parent
    only = os.environ.get("SHOTS", "").split(",") if os.environ.get("SHOTS") else None
    for shot in SHOTS[which]:
        name, eye, target = shot[:3]
        opt = shot[3] if len(shot) > 3 else {}
        if only and name not in only:
            continue
        time = opt.get("time", "NIGHT" if which in ("motel", "hospital") else "DAY")
        hidden = tuple(p for p in ("DAY_", "LATE_", "NIGHT_") if p != time + "_")
        gone = set(opt.get("hide", [])) | {"CURTAIN_Open" if opt.get("curtain") == "Shut" else "CURTAIN_Shut"}
        for ob in bpy.data.objects:
            if ob.type == 'MESH':
                names = list(chain_of(ob))
                ob.hide_render = any(n.startswith(hidden) or n in gone for n in names)
        for n, a in opt.get("rot", {}).items():
            bpy.data.objects[n].rotation_euler.z = math.radians(a)
        for n, x in opt.get("move", {}).items():
            bpy.data.objects[n].location.x += x
        for n, a in opt.get("hands", {}).items():
            bpy.data.objects[n].rotation_euler.y = math.radians(a)
        bpy.context.view_layer.update()
        swapped = []        # materials the game changes at this hour: {"swap": {from: to}}
        for ob in bpy.data.objects:
            for i, m in enumerate(ob.data.materials if ob.type == 'MESH' else []):
                if m is not None and m.name in opt.get("swap", {}):
                    swapped.append((ob, i, m))
                    ob.data.materials[i] = bpy.data.materials[opt["swap"][m.name]]

        def point(p):
            if isinstance(p, tuple):
                return Vector(p)
            return bpy.data.objects["MARK_" + p if p else "PROP_Watch"].matrix_world.translation
        data = bpy.data.cameras.new(name)
        data.sensor_fit = 'VERTICAL'
        data.angle_y = math.radians(65)
        data.clip_start = 0.03
        cam = bpy.data.objects.new(name, data)
        scn.collection.objects.link(cam)
        cam.location = point(eye)
        look(cam, point(target))
        scn.camera = cam
        scn.render.filepath = os.path.join(out_dir, "%s_%s.png" % (which, name))
        bpy.ops.render.render(write_still=True)
        for ob, i, m in swapped:
            ob.data.materials[i] = m
        for n in opt.get("rot", {}):
            bpy.data.objects[n].rotation_euler.z = 0
        for n, x in opt.get("move", {}).items():
            bpy.data.objects[n].location.x -= x


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    which = argv[0]
    if which in APART:
        module = importlib.import_module(APART[which][0])
        build, model = module.build, APART[which][1]
        SHOTS[which] = module.SHOTS
    else:
        build, model = SETS[which]
    dcm.reset()
    specs = {}
    for name in ("materials.json", "materials_story.json"):
        specs.update(dcm.load_materials(os.path.join(HERE, "..", name)))
    root = dcm.group(model[3:])
    build(root)
    bpy.context.view_layer.update()
    dcm.finalize_all()
    path = os.path.join(MODELS, model + ".fbx")
    dcm.export_fbx(path, root)
    print("EXPORTED", path, "objects:", len([o for o in bpy.data.objects if o.type == 'MESH']))
    print("TRIANGLES", sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons))
    if "--preview" in argv:
        preview(which, argv[argv.index("--preview") + 1], specs)
