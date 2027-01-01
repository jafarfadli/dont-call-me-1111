"""Chapter 4's call floor: the fourth floor of a tired office building in west Seoul, Friday 4 December 2026. DAY_ is the
evening while they work; NIGHT_ three hours later, cleared out in a hurry. LATE_ is the same room a year later, at eleven
in the morning: a small help office, its prints on an atlas of their own (T_St_FlrYear).

Built and exported through story_sets.py:
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- floor [--preview OUT_DIR]

North (+Y): the video set, the clock, the voice desk and the files. South: the whiteboard and the back door. West: the
windows over the street, papered over. East: the entrance and the team leader's desk. In the middle, six booths.

What the game moves or switches by name: DOOR_Floor (origin on its hinge; a positive turn about +Z opens it out),
CHAIN_Floor, VOICE_Screen, CLOCKF_Hour / Minute / Second, DAY_Board, DAY_Paper, DAY_Booth6, NIGHT_Lease, PROP_Headset,
PROP_CallCard, PROP_Bell, PROP_VoiceStick, PROP_OwnFile, PROP_NameList, PROP_PhoneBox, and a year later PROP_HelpPhone,
LATE_PROP_Card, LATE_Bell.
"""
import math
import random

import bmesh
import bpy

import atlas_floor
import story_sets as st
import dcm
from dcm import box, cable, cylinder, group, join, lathe, plane, sphere, uv_job
from props import card, flat

A = atlas_floor.region

X, Y, H = 5.0, 3.5, 2.6                          # half the room's width and depth, the ceiling
WINDOWS = ((-2.05, -0.55), (0.75, 2.25))         # along y, sills at 0.9, heads at 2.15
HOLE = (-1.3, 1.38, 0.085, 0.068)                # the torn hole in the paper: y, z, half width, half height
DOOR = (0.55, 1.45)                              # the entrance, along y on the east wall
BACK = (2.15, 3.05)                              # the back door, along x on the south wall
BOOTHS = {1: (-1.2, 1), 2: (0.0, 1), 3: (1.2, 1), 4: (1.2, -1), 5: (0.0, -1), 6: (-1.2, -1)}     # x, the side of the spine


def b(name, size, pos, mat, parent, rot=(0, 0, 0), bev=0.004):
    """A box with a one-step bevel: the set has hundreds of them."""
    return box(name, size, pos, mat, parent, rot=rot, bev=bev, segs=1)


def cyl(name, r, h, pos, mat, parent, rot=(0, 0, 0), verts=12, anchor="bottom", bev=0.0):
    return cylinder(name, r, h, pos, mat, parent, rot=rot, verts=verts, anchor=anchor, bev=bev, segs=1)


def sign(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_FlrSigns"):
    """A print from the floor's atlas, `w` metres wide, facing local -Y."""
    return card(name, parent, w, w / atlas_floor.aspect(key), pos, rot, mat, A(key))


def lying(name, parent, key, w, pos, spin=0, mat="M_St_FlrSigns", thickness=0.0):
    """The same, lying face up, its top toward +Y before the spin."""
    return flat(name, parent, w, w / atlas_floor.aspect(key), pos, spin, mat, A(key), thickness=thickness)


def facing(name, parent, pos, toward):
    """A group whose local -Y looks south, north, east or west."""
    return group(name, parent, pos, (0, 0, {"south": 0, "north": 180, "east": 90, "west": -90}[toward]))


def poly(name, parent, pts, mat, uvs=None):
    """One flat face through `pts` (counterclockwise as seen), with its own UVs."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new(p) for p in pts])
    layer = bm.loops.layers.uv.new("UVMap")
    for i, loop in enumerate(face.loops):
        loop[layer].uv = uvs[i] if uvs else (0, 0)
    return dcm.mesh_object(name, bm, mat, parent, (0, 0, 0), (0, 0, 0))


# ---------------------------------------------------------------- the shell

def shell(root):
    g = group("Floor_Shell", root)
    st.surface("Flr_Floor", (2 * X, 2 * Y, 0.1), (0, 0, -0.05), "M_St_FlrCarpet", g, 1.0)
    st.surface("Flr_Ceiling", (2 * X + 0.3, 2 * Y + 0.3, 0.1), (0, 0, H + 0.05), "M_St_FlrCeiling", g, 1.0)
    holes = [(a, c, 0.9, 2.15) for a, c in WINDOWS]
    for tag, z0, z1, mat in (("Dado", 0, 0.9, "M_St_FlrDado"), ("Wall", 0.9, H, "M_St_FlrWall")):
        st.walls("Flr_N_" + tag, g, "x", Y + 0.06, -X - 0.12, X + 0.12, z0, z1, mat, (), 0.12)
        st.walls("Flr_S_" + tag, g, "x", -Y - 0.06, -X - 0.12, X + 0.12, z0, z1, mat, [(BACK[0], BACK[1], 0, 2.05)], 0.12)
        st.walls("Flr_W_" + tag, g, "y", -X - 0.06, -Y, Y, z0, z1, mat, holes, 0.12)
        st.walls("Flr_E_" + tag, g, "y", X + 0.06, -Y, Y, z0, z1, mat, [(DOOR[0], DOOR[1], 0, 2.08)], 0.12)
    trim = []
    for i, (a, c, fixed, axis) in enumerate(((-X, X, Y, "x"), (-X, BACK[0] - 0.06, -Y, "x"), (BACK[1] + 0.06, X, -Y, "x"), (-Y, Y, -X, "y"),
                                              (-Y, DOOR[0] - 0.06, X, "y"), (DOOR[1] + 0.06, Y, X, "y"))):
        for k, (z, hh, d) in enumerate(((0.9, 0.05, 0.022), (0.045, 0.09, 0.018))):
            if axis == "x":
                trim.append(b("Trim%d_%d" % (i, k), (c - a, d, hh), ((a + c) / 2, fixed - math.copysign(d / 2, fixed), z), "M_St_FlrTrimDark", g))
            else:
                trim.append(b("Trim%d_%d" % (i, k), (d, c - a, hh), (fixed - math.copysign(d / 2, fixed), (a + c) / 2, z), "M_St_FlrTrimDark", g))
    join("Flr_Trim", trim)
    # Scuffs on the dado: where chairs and bags have hit it.
    rnd = random.Random(40)
    marks = []
    for i in range(36):
        side = rnd.randrange(3)
        w, h, z = rnd.uniform(0.03, 0.12), rnd.uniform(0.004, 0.012), rnd.uniform(0.12, 0.6)
        if side == 0:
            x = rnd.uniform(-4.8, 4.8)
            marks.append(b("Scuff%d" % i, (w, 0.002, h), (x, Y - 0.004, z), "M_St_FlrScuff", g, rot=(0, rnd.uniform(-20, 20), 0), bev=0))
        else:
            y = rnd.uniform(-3.3, 3.3)
            if side == 2 and DOOR[0] - 0.2 < y < DOOR[1] + 0.2:
                continue
            marks.append(b("Scuff%d" % i, (0.002, w, h), ((-X + 0.004) if side == 1 else (X - 0.004), y, z), "M_St_FlrScuff", g, rot=(rnd.uniform(-20, 20), 0, 0), bev=0))
    join("Flr_Scuffs", marks)
    # The beam, the cable trunking with its drops, the tubes.
    b("Beam", (0.3, 2 * Y, 0.2), (1.95, 0, H - 0.1), "M_St_FlrWall", g, bev=0.01)
    run = [b("Trunk_N", (6.6, 0.035, 0.07), (-1.6, Y - 0.018, 2.4), "M_St_FlrTrim", g), b("Trunk_W", (0.035, 6.9, 0.07), (-X + 0.018, 0, 2.4), "M_St_FlrTrim", g),
           b("Trunk_E", (0.035, 4.0, 0.07), (X - 0.018, -1.45, 2.4), "M_St_FlrTrim", g), b("Trunk_S", (8.0, 0.035, 0.07), (0.9, -Y + 0.018, 2.4), "M_St_FlrTrim", g)]
    for i, (x, y) in enumerate(((-2.35, Y - 0.018), (-4.6, -Y + 0.018), (1.65, -Y + 0.018), (2.4, Y - 0.018))):
        run.append(b("Trunk_Drop%d" % i, (0.05, 0.03, 2.08), (x, y, 1.33), "M_St_FlrTrim", g))
        run.append(b("Trunk_Box%d" % i, (0.09, 0.04, 0.09), (x, y - math.copysign(0.004, y), 0.28), "M_St_FlrPhone", g))
    join("Trunking", run)
    for i, x in enumerate((-3.4, -0.9, 1.0, 3.5)):
        for j, y in enumerate((-1.7, 1.7)):
            st.tube_light("Tube%d_%d" % (i, j), g, (x, y, H - 0.056), "M_St_TubeOff" if (i, j) == (2, 1) else "M_St_Tube", length=1.2)
    # The old air conditioner over the shoes: yellowed, a ribbon tied to its louvre.
    ac = facing("AirCon", g, (X, 2.5, 2.08), "west")
    b("AC_Body", (0.9, 0.2, 0.28), (0, -0.1, 0), "M_St_FlrPhone", ac, bev=0.04)
    join("AC_Slits", [b("AC_Slit%d" % i, (0.78, 0.008, 0.012), (0, -0.204, 0.09 - i * 0.028), "M_St_FlrScuff", ac, bev=0) for i in range(4)])
    b("AC_Louvre", (0.8, 0.08, 0.012), (0, -0.17, -0.15), "M_St_FlrTrim", ac, rot=(30, 0, 0))
    for i in range(2):
        b("AC_Ribbon%d" % i, (0.018, 0.004, 0.14 - i * 0.04), (0.28 + i * 0.03, -0.215, -0.22 + i * 0.02), "M_Plastic_Red", ac, rot=(0, 10 - i * 22, 0), bev=0)
    cable("AC_Pipe", [(X - 0.03, 2.95, 2.05), (X - 0.03, 3.2, 2.05), (X - 0.03, 3.3, 2.35), (X - 0.03, 3.33, 2.6)], 0.022, "M_St_FlrTrim", g, res=4, bevel_res=1)


# ---------------------------------------------------------------- the things of the desks

def office_chair(name, parent, pos, rot, mat="M_St_FlrChair"):
    """A cheap swivel chair, its seat facing local -Y."""
    g = group(name, parent, pos, rot)
    base = [cyl(name + "_Stem", 0.028, 0.34, (0, 0, 0.08), "M_Metal_Black", g, verts=10)]
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        base.append(b("%s_Spoke%d" % (name, k), (0.27, 0.04, 0.03), (math.cos(a) * 0.135, math.sin(a) * 0.135, 0.075), "M_Metal_Black", g, rot=(0, 0, math.degrees(a))))
        base.append(cyl("%s_Wheel%d" % (name, k), 0.028, 0.035, (math.cos(a) * 0.255, math.sin(a) * 0.255, 0.028), "M_Metal_Black", g, rot=(90, 0, math.degrees(a)), anchor="center", verts=8))
    base.append(b(name + "_Spine", (0.07, 0.03, 0.34), (0, 0.215, 0.6), "M_Metal_Black", g))
    join(name + "_Base", base)
    b(name + "_Seat", (0.44, 0.42, 0.075), (0, 0, 0.455), mat, g, bev=0.03)
    b(name + "_Back", (0.4, 0.065, 0.46), (0, 0.235, 0.86), mat, g, rot=(-7, 0, 0), bev=0.03)
    return g


def desk_phone(name, parent, pos, rot):
    g = group(name, parent, pos, (0, 0, rot))
    b(name + "_Base", (0.17, 0.2, 0.04), (0, 0, 0.022), "M_St_FlrPhone", g, bev=0.012)
    keys = [b("%s_Key%d" % (name, i), (0.022, 0.019, 0.007), (0.002 + (i % 3) * 0.029, 0.03 - (i // 3) * 0.028, 0.046), "M_Plastic_Gray", g, bev=0) for i in range(12)]
    join(name + "_Keys", keys)
    hand = [b(name + "_Grip", (0.042, 0.19, 0.026), (-0.053, 0, 0.066), "M_St_FlrPhone", g, bev=0.01)]
    hand += [b("%s_Cap%d" % (name, s), (0.05, 0.052, 0.036), (-0.053, s * 0.08, 0.058), "M_St_FlrPhone", g, bev=0.014) for s in (-1, 1)]
    join(name + "_Handset", hand)
    cable(name + "_Cord", [(-0.053, -0.105, 0.055), (-0.1, -0.15, 0.012), (-0.06, -0.17, 0.006), (-0.01, -0.105, 0.015)], 0.005, "M_Cable", g, res=5, bevel_res=1)


def mobiles(name, parent, pos):
    """A tray of four cheap mobiles, each on its charging cable."""
    g = group(name, parent, pos)
    tray = [b(name + "_Tray", (0.38, 0.22, 0.012), (0, 0, 0.007), "M_Plastic_Teal", g)]
    tray += [b("%s_Rim%d" % (name, s), (0.38, 0.012, 0.022), (0, s * 0.11, 0.018), "M_Plastic_Teal", g) for s in (-1, 1)]
    join(name + "_Dish", tray)
    for i in range(4):
        x, turn = -0.135 + i * 0.09, (-7, 4, -2, 9)[i]
        b("%s_Phone%d" % (name, i), (0.07, 0.15, 0.012), (x, -0.005, 0.021), "M_Plastic_Black", g, rot=(0, 0, turn), bev=0.004)
        flat("%s_Glass%d" % (name, i), g, 0.06, 0.135, (x, -0.005, 0.0305), turn, "M_St_FlrScreen" if i == 1 else "M_St_FlrSigns", A("phone"))
        flat("%s_No%d" % (name, i), g, 0.03, 0.022, (x, -0.085, 0.031), turn, "M_St_FlrSigns", A("plate%d" % (i + 1)))
        cable("%s_Lead%d" % (name, i), [(x, 0.07, 0.022), (x, 0.14, 0.03), (x * 0.5, 0.2, 0.007), (0.02 * i - 0.03, 0.3, 0.005)], 0.0032, "M_Paper_White" if i % 2 else "M_Cable", g, res=4, bevel_res=0)


def headset(name, parent, pos, rot):
    g = group(name, parent, pos, (0, 0, rot))
    name = name.replace("PROP_", "Own_")       # only the group is the prop
    pads = [cyl("%s_Pad%d" % (name, s), 0.04, 0.032, (s * 0.075, 0, 0.018), "M_Metal_Black", g, anchor="center", verts=14, bev=0.008) for s in (-1, 1)]
    join(name + "_Pads", pads)
    # Lying down: the band behind them on the desk.
    cable(name + "_Band", [(-0.075, 0.01, 0.025), (-0.07, 0.085, 0.014), (0, 0.125, 0.012), (0.07, 0.085, 0.014), (0.075, 0.01, 0.025)], 0.01, "M_Plastic_Gray", g, res=6, bevel_res=1)
    cable(name + "_Boom", [(-0.09, 0, 0.022), (-0.11, -0.05, 0.012), (-0.06, -0.085, 0.01)], 0.004, "M_Metal_Black", g, res=4, bevel_res=0)
    sphere(name + "_Mic", 0.012, (-0.06, -0.085, 0.012), "M_Metal_Black", g, seg=8, rings=5)
    cable(name + "_Lead", [(0.08, -0.02, 0.012), (0.13, -0.06, 0.005), (0.09, -0.12, 0.005), (0.16, -0.13, 0.005)], 0.0028, "M_Cable", g, res=4, bevel_res=0)
    return g


def paper_cup(name, parent, pos, coffee=True):
    lathe(name, [(0, 0), (0.028, 0), (0.038, 0.088), (0.04, 0.092), (0.036, 0.092), (0.033, 0.07), (0, 0.07)], pos, "M_Paper_White", parent, segs=12)
    if coffee:
        cyl(name + "_Tea", 0.032, 0.002, (pos[0], pos[1], pos[2] + 0.071), "M_Tea", parent, verts=12)


def noodle_cup(name, parent, pos, eaten=True, turn=0):
    g = group(name, parent, pos, (0, 0, turn))
    lathe(name + "_Cup", [(0, 0), (0.042, 0), (0.06, 0.1), (0.065, 0.105), (0.056, 0.105), (0.052, 0.085), (0, 0.085)], (0, 0, 0), "M_Paper_White", g, segs=18)
    sign(name + "_Label", g, "noodle", 0.07, (0, -0.0625, 0.052), (-10, 0, 0))
    if eaten:
        cyl(name + "_Soup", 0.052, 0.002, (0, 0, 0.087), "M_St_Soup", g, verts=16)
        for k in range(5):
            cable("%s_Noodle%d" % (name, k), [(-0.03 + k * 0.012, -0.025, 0.09), (-0.01 + k * 0.006, 0.01, 0.097), (0.02 - k * 0.01, 0.028, 0.09)], 0.003, "M_St_FlrNoodle", g, res=4, bevel_res=0)
        for s in (-1, 1):
            b("%s_Stick%d" % (name, s), (0.005, 0.19, 0.005), (0.015 + s * 0.008, 0.01, 0.118), "M_Wood_Pine", g, rot=(9, 0, 22 + s * 3), bev=0)
    return g


def desk_litter(name, parent, n):
    """A cup, tissues and sticky notes: on every working desk, never the same way."""
    rnd = random.Random(100 + n)
    paper_cup(name + "_Cup", parent, (rnd.uniform(0.33, 0.45), rnd.uniform(-0.63, -0.56), 0.72))
    x, y = rnd.uniform(-0.49, -0.44), rnd.uniform(-0.2, -0.13)
    b(name + "_Tissues", (0.14, 0.11, 0.07), (x, y, 0.756), ("M_Plastic_Pink", "M_Plastic_Blue", "M_Fabric_Mustard")[n % 3], parent, rot=(0, 0, rnd.uniform(-20, 20)), bev=0.012)
    sphere(name + "_Tissue", 0.028, (x, y, 0.797), "M_Paper_White", parent, seg=8, rings=5, scale=(1.2, 0.7, 0.8))
    for i in range(3):
        u = (i + n) % 3
        rect = A("stickies")
        w = (rect[2] - rect[0]) / 3
        card("%s_Note%d" % (name, i), parent, 0.08, 0.08, (0.14 + i * 0.095 + rnd.uniform(-0.01, 0.01), -0.0335 - i * 0.001, 0.81 + rnd.uniform(-0.02, 0.05)),
             (0, rnd.uniform(-9, 9), 0), "M_St_FlrSigns", (rect[0] + u * w, rect[1], rect[0] + (u + 1) * w, rect[3]))


# ---------------------------------------------------------------- the island of booths

def panel(name, parent, x, side):
    """A side panel between two booths, ending at the desks' edge."""
    y = side * 0.385
    parts = [b(name, (0.04, 0.71, 1.12), (x, y, 0.6), "M_St_FlrFabric", parent), b(name + "_Cap", (0.052, 0.722, 0.03), (x, y, 1.165), "M_St_FlrTrim", parent),
             b(name + "_Edge", (0.052, 0.03, 1.15), (x, side * 0.747, 0.575), "M_St_FlrTrim", parent)]
    join(name + "_Mesh", parts)


def spine(name, parent, x0, x1):
    parts = [b(name, (x1 - x0, 0.06, 1.24), ((x0 + x1) / 2, 0, 0.62), "M_St_FlrFabric", parent), b(name + "_Cap", (x1 - x0, 0.08, 0.035), ((x0 + x1) / 2, 0, 1.262), "M_St_FlrTrim", parent)]
    join(name + "_Mesh", parts)


def desk(parent, n):
    """A booth's own things: local +Y is toward the spine, whoever sits there is at -Y."""
    cx, side = BOOTHS[n]
    g = group("Booth%d" % n, parent, (cx, 0, 0), (0, 0, 180 if side > 0 else 0))
    b("Desk%d_Top" % n, (1.15, 0.7, 0.03), (0, -0.385, 0.705), "M_St_FlrDesk", g, bev=0.006)
    join("Desk%d_Legs" % n, [b("Desk%d_Leg%d" % (n, s), (0.03, 0.62, 0.69), (s * 0.53, -0.385, 0.345), "M_St_FlrSteel", g) for s in (-1, 1)]
         + [b("Desk%d_Modesty" % n, (1.03, 0.02, 0.3), (0, -0.09, 0.48), "M_St_FlrSteel", g)])
    sign("Plate%d" % n, g, "plate%d" % n, 0.11, (0.44, -0.0345, 1.17))
    return g


def booths(root):
    always = group("Island", root)
    day = group("DAY_Island", root)
    # Booth 6's own walls stay when the rest has gone.
    spine("Spine6", always, -1.85, -0.58)
    for i, x in enumerate((-1.83, -0.6)):
        panel("Panel6_%d" % i, always, x, -1)
    spine("Spine", day, -0.58, 1.85)
    for i, x in enumerate((0.6, 1.83)):
        panel("PanelS%d" % i, day, x, -1)
    for i, x in enumerate((-1.83, -0.6, 0.6, 1.83)):
        panel("PanelN%d" % i, day, x, 1)
    desk(always, 6)
    made = {n: desk(day, n) for n in (1, 2, 3, 4, 5)}
    scripts = {1: "script_bank", 2: "script_bank", 3: "script_child", 4: "script_card", 5: "script_pros"}
    for n, g in made.items():
        sign("Script%d" % n, g, scripts[n], 0.22, (-0.24, -0.0345, 0.985), (0, (2, -3, 1, -2, 2)[n - 1], 0))
        sphere("Script%d_Pin" % n, 0.01, (-0.24, -0.04, 1.132), "M_Pin_Red", g, seg=8, rings=5)
        if n in (2, 4):
            mobiles("Mobiles%d" % n, g, (0.2, -0.36, 0.72))
        else:
            desk_phone("Phone%d" % n, g, (0.28, -0.3, 0.72), (-12, 0, 8, 0, -6)[n - 1])
        headset("Headset_%d" % n, g, (-0.22 if n != 5 else 0.06, -0.33, 0.72), (14, -20, 8, -6, 25)[n - 1])
        desk_litter("Litter%d" % n, g, n)
        # The leads go down behind the desk and along to the end of the island.
        cable("Lead%d" % n, [(0.25, -0.1, 0.722), (0.25, -0.062, 0.6), (0.3, -0.12, 0.05), (0.45, -0.2, 0.012), (0.6, -0.12, 0.012)], 0.006, "M_Cable", g, res=5, bevel_res=0)
    five = made[5]
    plate = group("ChaPlate", five, (0.02, -0.66, 0.72))
    b("ChaPlate_Block", (0.36, 0.035, 0.09), (0, 0.022, 0.047), "M_Wood_Dark", plate, bev=0.006)
    sign("ChaPlate_Print", plate, "chaplate", 0.34, (0, 0.001, 0.047))
    noodle_cup("Noodle5", five, (-0.4, -0.5, 0.72), True, 15)
    # Nobody's desk at booth 2: coats heaped on its chair.
    chair2 = office_chair("Chair2", day, (0.02, 1.1, 0), (0, 0, 180 + 12))
    st.coat("Coat_A", chair2, (0.0, 0.3, 1.13), 0.5, 0.62, "M_Fabric_Mustard", (-7, 0, 180))
    st.coat("Coat_B", chair2, (0.03, 0.18, 1.1), 0.46, 0.56, "M_Fabric_Navy", (-7, 4, 0))
    st.soft("Coat_Heap", (0.4, 0.3, 0.11), 0.4, (0.0, -0.02, 0.545), "M_Backpack", chair2, rot=(0, 0, 24))
    for s, x in (("W", -1.93), ("E", 1.93)):
        strip = group("Strip" + s, day, (x, 0.0, 0), (0, 0, 90))
        b("Strip%s_Body" % s, (0.34, 0.06, 0.035), (0, 0, 0.018), "M_Paper_White", strip)
        for k in range(4):
            b("Strip%s_Plug%d" % (s, k), (0.035, 0.035, 0.028), (-0.11 + k * 0.07, 0, 0.048), "M_Metal_Black", strip)
    for i, (a, c) in enumerate((((-1.92, 0.15), (-1.88, 1.0)), ((1.92, -0.15), (1.9, -0.9)), ((1.92, 0.15), (2.4, 2.4)))):
        cable("Run%d" % i, [(a[0], a[1], 0.02), (a[0] * 1.07, (a[1] + c[1]) / 2, 0.008), (c[0], c[1], 0.008), (2.4 if i == 2 else c[0] * 1.06, c[1] + (0.8 if c[1] > 0 else -0.5), 0.008)],
              0.008, "M_Cable", day, res=6, bevel_res=0)
    # The new one's booth: a telephone, a headset, a card.
    new = group("DAY_Booth6", root, (-1.2, 0, 0))
    desk_phone("Phone6", new, (0.34, -0.28, 0.72), -10)
    headset("PROP_Headset", new, (-0.3, -0.38, 0.72), 20)
    call = group("PROP_CallCard", new, (0, -0.42, 0.72))
    b("CallCard_Foot", (0.12, 0.07, 0.016), (0, 0.012, 0.009), "M_Wood_Light", call)
    b("CallCard_Back", (0.15, 0.005, 0.214), (0, 0.014, 0.122), "M_Paper_White", call, rot=(-6, 0, 0), bev=0)
    sign("CallCard_Print", call, "callcard", 0.148, (0, 0.0075, 0.122), (-6, 0, 0))
    paper_cup("Cup6", new, (0.46, -0.6, 0.72), False)
    cable("Lead6", [(0.34, -0.17, 0.724), (0.36, -0.062, 0.6), (0.2, -0.12, 0.012), (-0.5, -0.15, 0.012), (-0.74, -0.05, 0.012)], 0.006, "M_Cable", new, res=5, bevel_res=0)


# ---------------------------------------------------------------- the south wall

def south_wall(root):
    # In these groups local x = -world x, and -Y comes into the room.
    wall = facing("SouthSide", root, (0, -Y, 0), "north")
    board = group("DAY_Board", wall, (1.2, 0, 0))
    b("Board_Slab", (1.86, 0.035, 1.11), (0, -0.0185, 1.5), "M_Metal_Gray", board, bev=0.008)
    sign("Board_Print", board, "board", 1.8, (0, -0.04, 1.5))
    b("Board_Shelf", (1.5, 0.13, 0.025), (0, -0.07, 0.865), "M_Metal_Chrome", board)
    for i, m in enumerate(("M_Plastic_Black", "M_Plastic_Red", "M_Plastic_Blue")):
        cyl("Marker%d" % i, 0.012, 0.13, (-0.32 + i * 0.16, -0.085 - i * 0.008, 0.89), m, board, rot=(0, 90, 0), anchor="center", verts=8)
    b("Board_Eraser", (0.14, 0.055, 0.035), (-0.55, -0.08, 0.896), "M_Fabric_Navy", board)
    bell = group("PROP_Bell", board, (0.55, -0.09, 0.878))
    lathe("Bell_Foot", [(0, 0), (0.05, 0), (0.05, 0.012), (0, 0.014)], (0, 0, 0), "M_Wood_Dark", bell, segs=18)
    lathe("Bell_Dome", [(0, 0.014), (0.048, 0.014), (0.043, 0.04), (0.026, 0.062), (0, 0.068)], (0, 0, 0), "M_Gold", bell, segs=20)
    cyl("Bell_Button", 0.008, 0.016, (0, 0, 0.066), "M_Metal_Chrome", bell, verts=10)
    # The slogan, to the board's right.
    b("Slogan_Frame", (0.74, 0.025, 0.565), (2.65, -0.0135, 1.6), "M_Wood_Dark", wall, bev=0.008)
    sign("Slogan_Print", wall, "slogan", 0.69, (2.65, -0.029, 1.6))
    # Where the board hung, once it is gone.
    gone = group("NIGHT_BoardMark", wall, (1.2, 0, 0))
    b("Gone_Patch", (1.86, 0.002, 1.11), (0, -0.004, 1.5), "M_St_FlrWallClean", gone, bev=0)
    join("Gone_Holes", [cyl("Gone_Hole%d%d" % (s, t), 0.012, 0.004, (s * 0.86, -0.007, 1.5 + t * 0.49), "M_St_FlrScuff", gone, rot=(90, 0, 0), anchor="center", verts=8) for s in (-1, 1) for t in (-1, 1)])
    cooler = group("Cooler", wall, (-0.7, -0.22, 0))
    b("Cooler_Body", (0.34, 0.34, 0.98), (0, 0, 0.49), "M_Plastic_White", cooler, bev=0.03)
    b("Cooler_Bay", (0.24, 0.01, 0.24), (0, -0.172, 0.73), "M_Metal_Gray", cooler)
    for s, m in ((-1, "M_Plastic_Blue"), (1, "M_Plastic_Red")):
        b("Cooler_Tap%d" % s, (0.035, 0.05, 0.035), (s * 0.06, -0.19, 0.82), m, cooler)
    b("Cooler_Drip", (0.22, 0.07, 0.018), (0, -0.2, 0.615), "M_Metal_Gray", cooler)
    lathe("Cooler_Bottle", [(0, 0), (0.05, 0), (0.05, 0.05), (0.13, 0.09), (0.135, 0.36), (0.11, 0.4), (0, 0.405)], (0, 0, 0.98), "M_St_FlrWater", cooler, segs=20)
    for i in range(4):
        lathe("Cooler_Cup%d" % i, [(0, 0), (0.028, 0), (0.036, 0.07), (0, 0.068)], (0.205, -0.08, 0.76 + i * 0.022), "M_Paper_White", cooler, segs=10)


def back_door(root):
    cx, w = sum(BACK) / 2, BACK[1] - BACK[0]
    g = group("BackDoor", root)
    frame = [b("Back_Jamb%d" % s, (0.06, 0.14, 2.08), (cx + s * (w / 2 + 0.01), -Y - 0.05, 1.04), "M_St_FlrSteel", g) for s in (-1, 1)]
    frame.append(b("Back_Head", (w + 0.08, 0.14, 0.06), (cx, -Y - 0.05, 2.085), "M_St_FlrSteel", g))
    join("Back_Frame", frame)
    st.surface("Stair_Floor", (1.6, 1.3, 0.1), (cx, -Y - 0.77, -0.08), "M_Concrete", g, 1.0)
    b("Stair_Wall", (1.7, 0.08, 2.7), (cx, -Y - 1.44, 1.3), "M_St_FlrDark", g, bev=0)
    for s in (-1, 1):
        b("Stair_Side%d" % s, (0.08, 1.32, 2.7), (cx + s * 0.82, -Y - 0.76, 1.3), "M_St_FlrDark", g, bev=0)
    b("Stair_Top", (1.7, 1.32, 0.08), (cx, -Y - 0.76, 2.66), "M_St_FlrDark", g, bev=0)
    cable("Stair_Rail", [(cx - 0.72, -Y - 0.3, 0.9), (cx - 0.72, -Y - 1.0, 0.75), (cx - 0.72, -Y - 1.35, 0.5)], 0.025, "M_St_FlrSteel", g, res=4, bevel_res=1)
    b("Exit_Box", (0.4, 0.05, 0.2), (cx, -Y + 0.027, 2.25), "M_Plastic_White", g, bev=0.008)
    ex = facing("Exit_Face", g, (cx, -Y + 0.056, 2.25), "north")
    sign("Exit_Print", ex, "exit", 0.36, (0, 0, 0), mat="M_St_FlrScreen")

    def leaf(name, parent):
        """The steel leaf, its origin on the hinge at the west-hand side as seen from the room."""
        b(name + "_Leaf", (w - 0.04, 0.045, 2.02), (-w / 2 + 0.01, 0, 1.015), "M_St_FlrDoor", parent, bev=0.006)
        b(name + "_Push", (w - 0.28, 0.012, 0.03), (-w / 2, 0.028, 0.42), "M_St_FlrSteel", parent)
        cable(name + "_Handle", [(-w + 0.12, 0.022, 1.02), (-w + 0.12, 0.075, 1.02), (-w + 0.24, 0.075, 1.02)], 0.012, "M_Metal_Chrome", parent, res=3)

    shut = group("DAY_BackDoor", root)
    leaf("Back", group("Back_Hinge", shut, (BACK[1] - 0.02, -Y - 0.035, 0)))
    chain = group("CHAIN_Floor", shut)
    hx, hy = BACK[0] + 0.17, -Y + 0.052
    links = []
    way = [(hx + 0.03, hy, 1.02), (hx - 0.02, hy + 0.012, 0.93), (hx - 0.1, hy + 0.012, 0.9), (hx - 0.17, hy + 0.006, 0.93), (hx - 0.22, -Y + 0.03, 1.02)]
    k = 0
    for (a, c) in zip(way, way[1:]):
        n = max(1, int(math.dist(a, c) / 0.026))
        for i in range(n):
            p = tuple(a[j] + (c[j] - a[j]) * (i + 0.5) / n for j in range(3))
            links.append(st.ring("Chain_Link%d" % k, chain, p, 0.018, 0.0045, "M_Metal_Chrome", "y" if k % 2 else "z", 8))
            k += 1
    join("Chain_Links", links)
    b("Chain_Staple", (0.05, 0.02, 0.07), (hx - 0.23, -Y + 0.025, 1.02), "M_Metal_Gray", chain)
    b("Padlock_Body", (0.06, 0.03, 0.055), (hx - 0.1, -Y + 0.075, 0.855), "M_Gold", chain, bev=0.008)
    st.ring("Padlock_Shackle", chain, (hx - 0.1, -Y + 0.07, 0.895), 0.022, 0.006, "M_Metal_Chrome", "y", 10)

    open_ = group("NIGHT_BackDoor", root)
    leaf("Open", group("Open_Hinge", open_, (BACK[1] - 0.02, -Y - 0.05, 0), (0, 0, 68)))
    tape = [b("Tape%d" % i, (w + 0.16, 0.003, 0.055), (cx, -Y + 0.03 + i * 0.004, z), "M_St_FlrTapeBlue", open_, rot=(0, tilt, 0), bev=0) for i, (z, tilt) in enumerate(((1.42, 17), (1.18, -14), (0.72, 4)))]
    join("Blue_Tape", tape)
    b("Tape_Tail", (0.05, 0.003, 0.3), (BACK[0] - 0.03, -Y + 0.045, 0.6), "M_St_FlrTapeBlue", open_, rot=(0, 8, 0), bev=0)
    # The chain, cut, on the floor with its lock.
    rnd = random.Random(7)
    lying_links = []
    for i in range(20):
        t = i / 19
        p = (2.05 + t * 0.52 + (0.07 if i > 10 else 0), -3.08 - math.sin(t * 5) * 0.07, 0.007)
        lying_links.append(st.ring("Cut_Link%d" % i, open_, p, 0.018, 0.0045, "M_Metal_Chrome", "z", 8))
        lying_links[-1].rotation_euler.z = rnd.uniform(-0.2, 0.2) * 0
    join("Cut_Chain", lying_links)
    b("Cut_Lock", (0.06, 0.055, 0.03), (2.03, -3.08, 0.016), "M_Gold", open_, rot=(0, 0, 22), bev=0.008)


def south_east(root):
    g = group("BackCorner", root)
    rnd = random.Random(12)
    # Cartons of cup noodles, and the bed folded up beside them.
    for i, (x, z, turn) in enumerate(((3.43, 0.14, 3), (3.86, 0.14, -5), (3.47, 0.42, -8), (3.85, 0.42, 4), (3.6, 0.7, 11))):
        b("Carton%d" % i, (0.4, 0.34, 0.275), (x, -Y + 0.24, z), "M_Kraft", g, rot=(0, 0, turn), bev=0.008)
        face = group("Carton%d_Face" % i, g, (x, -Y + 0.24, z), (0, 0, turn + 180))
        sign("Carton%d_Print" % i, face, "noodle", 0.26, (rnd.uniform(-0.03, 0.03), -0.1735, 0))
        b("Carton%d_Tape" % i, (0.06, 0.345, 0.004), (x, -Y + 0.24, z + 0.14), "M_Tape", g, rot=(0, 0, turn), bev=0)
    bed = group("FoldingBed", g, (4.53, -Y + 0.22, 0), (0, 0, -3))
    for s in (-1, 1):
        st.soft("Bed_Half%d" % s, (0.66, 0.11, 0.98), 0.12, (0, s * 0.075, 0.6), "M_Fabric_Navy" if s < 0 else "M_St_FlrSofa", bed)
    frame = [cyl("Bed_Bar%d%d" % (s, t), 0.016, 1.06, (s * 0.345, t * 0.13, 0.05), "M_St_FlrSteel", bed, verts=8) for s in (-1, 1) for t in (-1, 1)]
    frame += [cyl("Bed_Cross%d" % t, 0.016, 0.69, (0, t * 0.13, 1.1), "M_St_FlrSteel", bed, rot=(0, 90, 0), anchor="center", verts=8) for t in (-1, 1)]
    frame += [cyl("Bed_Wheel%d" % s, 0.035, 0.04, (s * 0.31, -0.1, 0.035), "M_Metal_Black", bed, rot=(0, 90, 0), anchor="center", verts=10) for s in (-1, 1)]
    join("Bed_Frame", frame)
    st.soft("Bed_Pillow", (0.46, 0.22, 0.12), 0.5, (0.02, 0.01, 1.17), "M_Pillow", bed, rot=(0, 5, 0))
    b("Bed_Strap", (0.7, 0.34, 0.035), (0, 0, 0.78), "M_Metal_Black", bed)


# ---------------------------------------------------------------- the north wall: the stage, the voices, the files

def video_set(root):
    g = group("DAY_VideoSet", root)
    cx = 0.6
    hang = group("Backdrop", g, (cx, Y - 0.12, 0))
    sign("Backdrop_Print", hang, "backdrop", 1.9, (0, 0, 1.18))
    cyl("Backdrop_Rail", 0.016, 2.06, (0, 0, 2.15), "M_Metal_Black", hang, rot=(0, 90, 0), anchor="center", verts=8)
    cyl("Backdrop_Weight", 0.014, 1.94, (0, 0.006, 0.23), "M_Metal_Black", hang, rot=(0, 90, 0), anchor="center", verts=8)
    for s in (-1, 1):
        b("Rail_Bracket%d" % s, (0.035, 0.14, 0.035), (s * 0.99, 0.06, 2.15), "M_Metal_Black", hang)
        b("Rail_Clip%d" % s, (0.05, 0.03, 0.07), (s * 0.7, -0.012, 2.135), "M_Plastic_Black", hang)
    flag = group("Flag", g, (-0.14, 3.23, 0))
    lathe("Flag_Foot", [(0, 0), (0.15, 0), (0.15, 0.025), (0.03, 0.06), (0, 0.06)], (0, 0, 0), "M_Gold", flag, segs=16)
    cyl("Flag_Pole", 0.014, 1.75, (0, 0, 0.05), "M_Gold", flag, verts=8)
    sphere("Flag_Knob", 0.035, (0, 0, 1.82), "M_Gold", flag, seg=10, rings=6)
    for i in range(4):
        b("Flag_Fold%d" % i, (0.062, 0.018, 0.9 - i * 0.07), (0.035 + i * 0.05, -0.012 + (i % 2) * 0.016, 1.31 + i * 0.028), "M_St_FlrCurtain", flag, rot=(0, -3 - i * 2, 0))
    b("Flag_Fringe", (0.2, 0.026, 0.035), (0.11, -0.012, 0.9), "M_Gold", flag, rot=(0, -8, 0))
    table = group("VideoDesk", g, (cx, 2.72, 0))
    parts = [b("VD_Top", (1.02, 0.46, 0.035), (0, 0, 0.723), "M_Wood_Dark", table, bev=0.008), b("VD_Front", (0.94, 0.022, 0.6), (0, -0.18, 0.4), "M_Wood_Dark", table)]
    parts += [b("VD_Side%d" % s, (0.025, 0.4, 0.7), (s * 0.47, 0, 0.355), "M_Wood_Dark", table) for s in (-1, 1)]
    join("VideoDesk_Mesh", parts)
    b("VideoPlate_Block", (0.4, 0.04, 0.105), (0, -0.14, 0.795), "M_Metal_Black", table, bev=0.008)
    sign("VideoPlate_Print", table, "videoplate", 0.38, (0, -0.1615, 0.795))
    b("Law_Book0", (0.2, 0.15, 0.045), (-0.35, 0, 0.763), "M_Cover_Red", table)
    b("Law_Book1", (0.19, 0.14, 0.04), (-0.34, 0, 0.806), "M_Cover_Blue", table, rot=(0, 0, 7))
    b("Desk_Folder", (0.22, 0.28, 0.012), (0.3, 0.02, 0.747), "M_Paper_Envelope", table, rot=(0, 0, -9))
    st.dining_chair("Video_Chair", g, (cx, 3.1, 0), (0, 0, 0))
    ring = group("RingLight", g, (1.46, 2.34, 0), (0, 0, -36))
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.4
        cable("Ring_Leg%d" % k, [(math.cos(a) * 0.23, math.sin(a) * 0.23, 0.01), (0, 0, 0.42)], 0.012, "M_Metal_Black", ring, res=1, bevel_res=1)
    cyl("Ring_Pole", 0.013, 0.95, (0, 0, 0.35), "M_Metal_Black", ring, verts=8)
    st.ring("Ring_Glow", ring, (0, -0.012, 1.48), 0.19, 0.03, "M_St_FlrRing", "y", 28)
    st.ring("Ring_Back", ring, (0, 0.016, 1.48), 0.19, 0.027, "M_Metal_Black", "y", 28)
    b("Ring_Phone", (0.075, 0.018, 0.15), (0, -0.01, 1.48), "M_Plastic_Black", ring)
    b("Ring_Holder", (0.018, 0.018, 0.12), (0, 0, 1.33), "M_Metal_Black", ring)
    cable("Ring_Lead", [(1.46, 2.34, 0.4), (1.5, 2.4, 0.01), (1.8, 2.75, 0.008), (1.75, 3.45, 0.008)], 0.005, "M_Cable", g, res=5, bevel_res=0)
    # Tape on the carpet: where the chair and the camera go.
    marks = []
    for i, (x, y, turn) in enumerate(((0.3, 2.98, 0), (0.9, 2.98, 90), (0.55, 1.9, 45), (0.55, 1.9, -45))):
        marks.append(b("Mark_A%d" % i, (0.16, 0.035, 0.003), (x, y, 0.003 + i * 0.0001), "M_Tape", g, rot=(0, 0, turn), bev=0))
        if i < 2:
            marks.append(b("Mark_B%d" % i, (0.035, 0.12, 0.003), (x + (-0.06 if i == 0 else 0.06), y - 0.07, 0.0032), "M_Tape", g, bev=0))
    join("Tape_Marks", marks)


def voice_desk(root):
    g = group("DAY_VoiceDesk", root)
    d = group("VoiceTable", g, (-3.6, 3.12, 0))
    b("V_Top", (1.3, 0.66, 0.035), (0, 0, 0.7025), "M_St_FlrDesk", d, bev=0.008)
    join("V_Legs", [b("V_Leg%d%d" % (s, t), (0.04, 0.04, 0.685), (s * 0.6, t * 0.28, 0.342), "M_St_FlrSteel", d) for s in (-1, 1) for t in (-1, 1)])
    lap = group("Laptop", g, (-3.55, 3.02, 0.72))
    b("Lap_Base", (0.42, 0.28, 0.018), (0, 0, 0.01), "M_Metal_Gray", lap, bev=0.006)
    join("Lap_Keys", [b("Lap_Key%d_%d" % (i, k), (0.024, 0.022, 0.004), (-0.165 + i * 0.03, 0.09 - k * 0.032, 0.021), "M_Plastic_Black", lap, bev=0) for i in range(12) for k in range(4)])
    b("Lap_Pad", (0.11, 0.07, 0.002), (0, -0.09, 0.02), "M_Metal_Chrome", lap, bev=0)
    lid = group("Lap_Lid", lap, (0, 0.14, 0.018), (-10, 0, 0))
    b("Lap_Shell", (0.42, 0.014, 0.27), (0, 0.006, 0.137), "M_Metal_Gray", lid, bev=0.005)
    screen = plane("VOICE_Screen", 0.392, 0.245, (0, -0.0045, 0.14), "M_St_FlrScreen", lid, rot=(90, 0, 0))
    uv_job(screen, "planar_local", rect=A("screen"))
    stick = group("PROP_VoiceStick", g, (-3.34, 2.99, 0.732))
    b("Stick_Plug", (0.016, 0.016, 0.007), (0.008, 0, 0), "M_Metal_Chrome", stick, bev=0.001)
    b("Stick_Body", (0.058, 0.022, 0.012), (0.044, 0, 0), "M_Plastic_Black", stick)
    cable("Stick_Loop", [(0.072, 0, 0), (0.092, -0.006, -0.003), (0.105, -0.025, -0.008)], 0.0018, "M_Paper_White", stick, res=4, bevel_res=0)
    b("Stick_Tag", (0.062, 0.062, 0.004), (0.12, -0.055, -0.009), "M_Fabric_Mustard", stick, rot=(0, 0, 20), bev=0.001)
    lying("Stick_TagPrint", stick, "tag", 0.056, (0.12, -0.055, -0.0065), 20)
    phones = group("Headphones", g, (-4.04, 2.98, 0.72), (0, 0, -18))
    for s in (-1, 1):
        cyl("HP_Cup%d" % s, 0.055, 0.045, (s * 0.09, 0, 0.026), "M_Metal_Black", phones, anchor="center", verts=16, bev=0.012)
    cable("HP_Band", [(-0.095, 0, 0.045), (-0.08, 0.11, 0.03), (0, 0.15, 0.025), (0.08, 0.11, 0.03), (0.095, 0, 0.045)], 0.014, "M_Metal_Black", phones, res=8, bevel_res=1)
    mic = group("Mic", g, (-3.07, 3.16, 0.72))
    lathe("Mic_Foot", [(0, 0), (0.075, 0), (0.07, 0.025), (0, 0.03)], (0, 0, 0), "M_Metal_Black", mic, segs=16)
    cable("Mic_Arm", [(0, 0, 0.02), (0, 0, 0.22), (-0.08, -0.08, 0.28)], 0.01, "M_Metal_Black", mic, res=5, bevel_res=1)
    sphere("Mic_Head", 0.04, (-0.1, -0.1, 0.28), "M_Metal_Gray", mic, seg=14, rings=8, scale=(1, 1, 1.25))
    # Foam squares, their ridges turned turn about.
    foam = []
    for i in range(6):
        for k in range(3):
            x, z = -4.72 + i * 0.31, 1.22 + k * 0.31
            foam.append(b("Foam%d_%d" % (i, k), (0.295, 0.025, 0.295), (x, Y - 0.014, z), "M_St_FlrFoam", g, bev=0.006))
            for r in range(4):
                off = -0.105 + r * 0.07
                if (i + k) % 2:
                    foam.append(b("Ridge%d_%d_%d" % (i, k, r), (0.035, 0.028, 0.28), (x + off, Y - 0.038, z), "M_St_FlrFoam", g, bev=0.012))
                else:
                    foam.append(b("Ridge%d_%d_%d" % (i, k, r), (0.28, 0.028, 0.035), (x, Y - 0.038, z + off), "M_St_FlrFoam", g, bev=0.012))
    join("Foam_Panels", foam)
    paper_cup("Voice_Cup", g, (-4.1, 3.3, 0.72))
    noodle_cup("Voice_Noodle", g, (-3.05, 2.9, 0.72), False, 30)
    b("Voice_Pad", (0.16, 0.22, 0.014), (-3.88, 2.97, 0.728), "M_Paper_White", g, rot=(0, 0, 11))
    cable("Voice_Lead", [(-3.75, 3.12, 0.73), (-3.8, 3.42, 0.72), (-3.5, 3.47, 0.3), (-2.4, 3.46, 0.28)], 0.005, "M_Cable", g, res=5, bevel_res=0)


def files(root):
    g = group("DAY_Files", root)
    for n, x in enumerate((3.3, 3.8)):
        c = group("Cabinet%d" % n, g, (x, 3.22, 0))
        if n == 0:
            # Open where the drawer was pulled out.
            parts = [b("Cab0_Side%d" % s, (0.02, 0.55, 1.32), (s * 0.23, 0, 0.66), "M_St_FlrSteel", c) for s in (-1, 1)]
            parts += [b("Cab0_Back", (0.44, 0.02, 1.32), (0, 0.265, 0.66), "M_St_FlrSteel", c), b("Cab0_Top", (0.48, 0.56, 0.025), (0, 0, 1.33), "M_St_FlrSteel", c),
                      b("Cab0_Foot", (0.44, 0.55, 0.035), (0, 0, 0.018), "M_St_FlrSteel", c)]
            join("Cab0_Case", parts)
        else:
            b("Cab%d_Case" % n, (0.48, 0.55, 1.34), (0, 0, 0.67), "M_St_FlrSteel", c, bev=0.008)
        for k in range(4):
            if n == 0 and k == 2:
                continue
            z = 0.2 + k * 0.315
            b("Cab%d_Front%d" % (n, k), (0.44, 0.018, 0.295), (0, -0.286, z), "M_St_FlrSteel", c, bev=0.006)
            b("Cab%d_Pull%d" % (n, k), (0.13, 0.022, 0.025), (0, -0.303, z + 0.075), "M_Metal_Chrome", c)
            b("Cab%d_Slip%d" % (n, k), (0.09, 0.004, 0.04), (0, -0.2975, z + 0.02), "M_Paper_White", c, bev=0)
    dr = group("Open_Drawer", g, (3.3, 2.72, 0.83))
    parts = [b("Dr_Front", (0.44, 0.02, 0.295), (0, -0.14, 0), "M_St_FlrSteel", dr, bev=0.006), b("Dr_Bottom", (0.4, 0.5, 0.012), (0, 0.11, -0.13), "M_St_FlrSteel", dr)]
    parts += [b("Dr_Side%d" % s, (0.012, 0.5, 0.2), (s * 0.205, 0.11, -0.035), "M_St_FlrSteel", dr) for s in (-1, 1)]
    join("Drawer_Box", parts)
    b("Dr_Pull", (0.13, 0.022, 0.025), (0, -0.16, 0.075), "M_Metal_Chrome", dr)
    b("Dr_Slip", (0.09, 0.004, 0.04), (0, -0.1525, 0.02), "M_Paper_White", dr, bev=0)
    rnd = random.Random(23)
    for i in range(9):
        y = -0.085 + i * 0.043
        if i == 2:
            continue
        m = ("M_Backpack", "M_Paper_Envelope", "M_Kraft")[i % 3]
        b("Hang%d" % i, (0.37, 0.008, 0.22), (0, y, -0.01), m, dr, rot=(rnd.uniform(-4, 4), 0, 0), bev=0)
        b("Hang%d_Tab" % i, (0.06, 0.004, 0.025), (-0.15 + (i % 5) * 0.075, y, 0.11), "M_Paper_White", dr, bev=0)
    own = group("PROP_OwnFile", g, (3.3, 2.72 - 0.085 + 2 * 0.043, 0.86), (0, -3, 0))
    b("Own_Folder", (0.34, 0.008, 0.28), (0, 0, 0.04), "M_St_FlrCream", own, bev=0.002)
    b("Own_Tab", (0.17, 0.008, 0.05), (0.05, 0, 0.202), "M_St_FlrCream", own, bev=0.002)
    sign("Own_TabPrint", own, "filetab", 0.16, (0.05, -0.0075, 0.2))
    b("Own_Sheet", (0.3, 0.003, 0.22), (0.01, -0.008, 0.03), "M_Paper_White", own, bev=0)
    # Shelves of box files.
    sh = group("BoxShelf", g, (4.53, 3.33, 0))
    parts = [b("Shelf_Side%d" % s, (0.03, 0.32, 1.9), (s * 0.43, 0, 0.95), "M_St_FlrSteel", sh) for s in (-1, 1)]
    parts += [b("Shelf_Plank%d" % k, (0.86, 0.32, 0.025), (0, 0, 0.12 + k * 0.44), "M_St_FlrSteel", sh) for k in range(5)]
    join("Shelf_Frame", parts)
    for k in range(4):
        x, i = -0.4, 0
        while x < 0.3:
            m = ("M_Cover_Blue", "M_Cover_Red", "M_Metal_Black", "M_Backpack")[rnd.randrange(4)]
            b("BoxFile%d_%d" % (k, i), (0.085, 0.25, 0.32), (x + 0.045, 0, 0.295 + k * 0.44), m, sh, rot=(0, 0, 0), bev=0.006)
            card("Spine%d_%d" % (k, i), sh, 0.065, 0.022, (x + 0.045, -0.129, 0.34 + k * 0.44), (0, 0, 0), "M_St_FlrSigns", A("spines"))
            x += 0.095 if rnd.random() < 0.85 else 0.16
            i += 1
    b("Shelf_Carton", (0.4, 0.28, 0.22), (-0.15, 0, 2.005), "M_Kraft", sh, rot=(0, 0, 6), bev=0.008)


# ---------------------------------------------------------------- the west wall: windows, sofa, coats

def sheet(name, parent, y0, y1, z0, z1, x, hole=None, tilt=0.0, flip=False, crop=0.0):
    """A sheet of old newspaper on the window, facing into the room (+X); `hole` is torn out of it."""
    u0, v0, u1, v1 = A("newspaper")
    if crop:                                     # a page lower down, so the same headline is not everywhere
        v1 = v0 + (v1 - v0) * crop
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    ca, sa = math.cos(tilt), math.sin(tilt)

    def at(y, z):
        return (x, cy + (y - cy) * ca - (z - cz) * sa, cz + (y - cy) * sa + (z - cz) * ca)

    def uv(y, z):
        s, t = (y - y0) / (y1 - y0), (z - z0) / (z1 - z0)
        if flip:
            s, t = 1 - s, 1 - t
        return (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
    if hole is None:
        pts = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
        return poly(name, parent, [at(*p) for p in pts], "M_St_FlrSigns", [uv(*p) for p in pts])
    hy, hz, rw, rh = hole
    rnd = random.Random(3)
    angles = sorted({k * 2 * math.pi / 18 for k in range(18)} | {math.atan2(z - hz, y - hy) % (2 * math.pi) for y in (y0, y1) for z in (z0, z1)})
    inner, outer = [], []
    for i, a in enumerate(angles):
        c, s = math.cos(a), math.sin(a)
        j = 1.0 + (0.16 if i % 2 else -0.1) + rnd.uniform(-0.06, 0.08)
        inner.append((hy + c * rw * j, hz + s * rh * j))
        reach = min(((y1 - hy) if c > 0 else (y0 - hy)) / c if abs(c) > 1e-9 else 1e9, ((z1 - hz) if s > 0 else (z0 - hz)) / s if abs(s) > 1e-9 else 1e9)
        outer.append((hy + c * reach, hz + s * reach))
    n = len(angles)
    parts = []
    for i in range(n):
        k = (i + 1) % n
        pts = [inner[i], outer[i], outer[k], inner[k]]
        parts.append(poly("%s_%d" % (name, i), parent, [at(*p) for p in pts], "M_St_FlrSigns", [uv(*p) for p in pts]))
    join(name, parts)
    # Three flaps of the torn paper curl into the room.
    for m, i in enumerate((2, 9, 15)):
        a, c = inner[i], inner[(i + 1) % n]
        tip = ((a[0] + c[0]) / 2 * 0.62 + hy * 0.38, (a[1] + c[1]) / 2 * 0.62 + hz * 0.38)
        poly("Flap%d" % m, parent, [(x + 0.001, a[0], a[1]), (x + 0.028, tip[0], tip[1]), (x + 0.001, c[0], c[1])], "M_St_FlrPaperTorn")
        poly("Flap%d_Back" % m, parent, [(x + 0.001, c[0], c[1]), (x + 0.028, tip[0], tip[1]), (x + 0.001, a[0], a[1])], "M_St_FlrPaperTorn")


def papered(parent, name, a, c, hole=None):
    cols = [a - 0.03, a + 0.49, a + 1.01, c + 0.03]
    for i in range(3):
        for k, (z0, z1) in enumerate(((0.875, 1.535), (1.515, 2.175))):
            here = hole if hole and (i, k) == (1, 0) else None
            sheet("%s%d%d" % (name, i, k), parent, cols[i] - 0.012, cols[i + 1] + 0.012, z0, z1, -X + 0.018 + ((i + k) % 2) * 0.004 + (0.004 if k else 0), here,
                  0.0 if here else (0.012, -0.016, 0.009, -0.007, 0.014, -0.012)[i * 2 + k], (i + k) % 2 == 1 and not here, 0.72 if here or (i * 2 + k) in (1, 2, 5) else 0.0)
    tapes = [(a + 0.5, 1.52, 0.055, 0.9), (a + 1.0, 1.5, 0.05, 1.1), ((a + c) / 2, 1.535, 1.56, 0.05), (a + 0.25, 2.16, 0.4, 0.055),
             (c - 0.2, 2.17, 0.35, 0.05), (a, 1.05, 0.06, 0.22), (c, 1.8, 0.06, 0.3), (c - 0.33, 0.9, 0.3, 0.05)]
    for i, (y, z, w, h) in enumerate(tapes):
        if hole and i == 2:      # not across the hole's sheet, above it
            z = 1.545
        b("%s_Tape%d" % (name, i), (0.002, w, h), (-X + 0.031 + (i % 2) * 0.004, y, z), "M_Kraft", parent, bev=0)


def west_wall(root):
    g = group("WestSide", root)
    for n, (a, c) in enumerate(WINDOWS):
        cy = (a + c) / 2
        x = -X - 0.075
        parts = [b("Win%d_L" % n, (0.06, 0.045, 1.25), (x, a + 0.022, 1.525), "M_PVC", g), b("Win%d_R" % n, (0.06, 0.045, 1.25), (x, c - 0.022, 1.525), "M_PVC", g),
                 b("Win%d_T" % n, (0.06, 1.5, 0.045), (x, cy, 2.128), "M_PVC", g), b("Win%d_B" % n, (0.06, 1.5, 0.045), (x, cy, 0.922), "M_PVC", g),
                 # The two leaves meet off the middle.
                 b("Win%d_M" % n, (0.05, 0.045, 1.22), (x + 0.008, cy + 0.36, 1.525), "M_PVC", g)]
        join("Win%d_Frame" % n, parts)
        b("Win%d_Glass" % n, (0.004, 1.44, 1.19), (x - 0.02, cy, 1.525), "M_St_FlrGlass", g, bev=0)
        b("Win%d_Sill" % n, (0.14, 1.62, 0.028), (-X + 0.0, cy, 0.872), "M_Stone_Sill", g, bev=0.006)
    papered(group("DAY_Paper", root), "PaperS", *WINDOWS[0], hole=HOLE)
    papered(group("Paper_North", g), "PaperN", *WINDOWS[1])
    # What is outside: the restaurant across the road, at dusk and late at night.
    for tag, mat, key in (("DAY", "M_St_FlrView", "pasta"), ("NIGHT", "M_St_FlrViewNight", "pasta_night")):
        out = facing("%s_View" % tag, root, (-6.5, -1.3, 0), "east")
        view = plane("%s_ViewPlane" % tag, 4.8, 3.6, (0, 0, 1.2), mat, out, rot=(90, 0, 0))
        uv_job(view, "planar_local", rect=(0, 0, 1, 1))
        sign("%s_ViewSign" % tag, out, key, 0.56, (0, -0.012, 3.0 - 710 / 320), mat="M_St_FlrViewSign")
    # The sagging sofa.
    sofa = facing("Sofa", g, (-4.56, 0.6, 0), "east")        # its front looks east, local x runs north
    b("Sofa_Base", (1.5, 0.76, 0.26), (0, 0, 0.21), "M_St_FlrSofa", sofa, bev=0.04)
    b("Sofa_Back", (1.5, 0.2, 0.46), (0, 0.29, 0.54), "M_St_FlrSofa", sofa, rot=(-8, 0, 0), bev=0.08)
    for s in (-1, 1):
        b("Sofa_Arm%d" % s, (0.17, 0.78, 0.3), (s * 0.76, 0, 0.47), "M_St_FlrSofa", sofa, bev=0.07)
        st.soft("Sofa_Seat%d" % s, (0.66, 0.54, 0.13), 0.12 if s < 0 else -0.1, (s * 0.338, -0.09, 0.405), "M_St_FlrSofa", sofa, rot=(0, s * -3, 0))
        for t in (-1, 1):
            b("Sofa_Foot%d%d" % (s, t), (0.06, 0.06, 0.08), (s * 0.7, t * 0.3, 0.04), "M_Wood_Dark", sofa)
    st.soft("Sofa_Cushion", (0.38, 0.13, 0.34), 0.5, (-0.45, 0.12, 0.66), "M_Fabric_Mustard", sofa, rot=(-18, 8, 0))
    st.soft("Sofa_Blanket", (0.42, 0.62, 0.07), 0.3, (0.42, -0.07, 0.505), "M_Backpack", sofa, rot=(0, 3, -12))
    rack = group("CoatRack", g, (-4.72, -0.34, 0))
    lathe("Rack_Foot", [(0, 0), (0.18, 0), (0.17, 0.025), (0.03, 0.05), (0, 0.05)], (0, 0, 0), "M_Metal_Black", rack, segs=18)
    cyl("Rack_Pole", 0.018, 1.72, (0, 0, 0.04), "M_Metal_Black", rack, verts=10)
    for k in range(5):
        a = k * 2 * math.pi / 5
        cable("Rack_Hook%d" % k, [(0, 0, 1.68), (math.cos(a) * 0.09, math.sin(a) * 0.09, 1.69), (math.cos(a) * 0.13, math.sin(a) * 0.13, 1.76)], 0.009, "M_Metal_Black", rack, res=4, bevel_res=0)
    st.coat("Rack_Coat0", rack, (0.1, 0, 1.68), 0.46, 0.86, "M_Fabric_Navy", (0, 0, 90))
    st.coat("Rack_Coat1", rack, (-0.02, 0.11, 1.64), 0.42, 0.78, "M_Fabric_Mustard", (0, 0, 180))
    cable("Rack_Scarf", [(0.03, -0.12, 1.74), (0.08, -0.15, 1.45), (0.07, -0.16, 1.05)], 0.032, "M_Plastic_Red", rack, res=6, bevel_res=1)
    # Booth 6's chair has been put out of the way here.
    office_chair("Chair6", group("DAY_Chair6", root), (-3.5, -0.05, 0), (0, 0, -130))
    # A low table before the sofa, with what is left on it.
    low = group("LowTable", g, (-3.9, 1.3, 0), (0, 0, 8))
    b("Low_Top", (0.5, 0.5, 0.03), (0, 0, 0.36), "M_Wood_Light", low, bev=0.008)
    join("Low_Legs", [b("Low_Leg%d%d" % (s, t), (0.035, 0.035, 0.345), (s * 0.21, t * 0.21, 0.172), "M_Wood_Light", low) for s in (-1, 1) for t in (-1, 1)])
    ash = group("DAY_Snack", low, (0, 0, 0.375))
    noodle_cup("Low_Noodle", ash, (-0.1, 0.05, 0), True, -40)
    paper_cup("Low_Cup", ash, (0.12, -0.08, 0))
    for i in range(7):
        sphere("Tangerine%d" % i, 0.035, (0.09 + (i % 3) * 0.055, 0.07 + (i // 3) * 0.055, 0.032), "M_St_Juice", ash, seg=10, rings=6)


# ---------------------------------------------------------------- the east wall and the team leader's desk

def east_wall(root):
    g = group("EastSide", root)
    w = DOOR[1] - DOOR[0]
    cy = sum(DOOR) / 2
    frame = [b("Door_Jamb%d" % s, (0.14, 0.05, 2.1), (X + 0.05, cy + s * (w / 2 + 0.018), 1.05), "M_Wood_Dark", g) for s in (-1, 1)]
    frame.append(b("Door_Head", (0.14, w + 0.09, 0.06), (X + 0.05, cy, 2.11), "M_Wood_Dark", g))
    join("Door_Frame", frame)
    door = group("DOOR_Floor", root, (X + 0.04, DOOR[1] - 0.006, 0))
    b("Door_Leaf", (0.045, w - 0.012, 2.065), (0, -w / 2 + 0.006, 1.038), "M_St_FlrEntry", door, bev=0.006)
    b("Door_Pane", (0.005, 0.24, 0.5), (-0.0245, -w / 2, 1.55), "M_St_FlrTrim", door)
    cable("Door_Handle", [(-0.022, -w + 0.1, 1.0), (-0.07, -w + 0.1, 1.0), (-0.07, -w + 0.22, 1.0)], 0.012, "M_Metal_Chrome", door, res=3)
    b("Door_Keypad", (0.03, 0.07, 0.15), (-0.036, -w + 0.11, 1.2), "M_Plastic_Black", door)
    sphere("Door_Led", 0.007, (-0.053, -w + 0.11, 1.25), "M_LED_Green", door, seg=8, rings=5)
    # The landing outside.
    st.surface("Landing_Floor", (1.1, 1.5, 0.1), (X + 0.67, cy, -0.06), "M_Concrete", g, 1.0)
    b("Landing_Wall", (0.08, 1.6, 2.6), (X + 1.24, cy, 1.25), "M_St_FlrDado", g, bev=0)
    for s in (-1, 1):
        b("Landing_Side%d" % s, (1.1, 0.08, 2.6), (X + 0.67, cy + s * 0.8, 1.25), "M_St_FlrDado", g, bev=0)
    b("Landing_Top", (1.1, 1.6, 0.08), (X + 0.67, cy, 2.52), "M_St_FlrDado", g, bev=0)
    plate = facing("Plate_4F", g, (X - 0.003, 1.72, 1.65), "west")
    sign("Plate_4F_Print", plate, "floor4", 0.17, (0, -0.002, 0))
    # Shoes off at the door: a rack, and the slippers they work in.
    rack = facing("ShoeRack", g, (X - 0.16, 2.08, 0), "west")
    parts = [b("SR_Side%d" % s, (0.025, 0.29, 0.62), (s * 0.43, 0, 0.31), "M_Wood_Pine", rack) for s in (-1, 1)]
    parts += [b("SR_Shelf%d" % k, (0.84, 0.29, 0.018), (0, 0, 0.08 + k * 0.26), "M_Wood_Pine", rack) for k in range(3)]
    join("Shoe_Shelves", parts)
    for k in range(3):
        for i in range(3):
            if (i, k) == (2, 2):
                continue
            pair = group("Shoes%d%d" % (k, i), rack, (-0.27 + i * 0.27, 0, 0.09 + k * 0.26), (0, 0, (i - k) * 2))
            m = ("M_Leather", "M_Metal_Black", "M_Paper_White", "M_Backpack", "M_Wood_Dark")[(i * 2 + k) % 5]
            for s in (-1, 1):
                b("Shoe%d%d_%d" % (k, i, s), (0.088, 0.24, 0.05), (s * 0.053, 0, 0.03), m, pair, bev=0.025)
                b("Shoe%d%d_%d_Heel" % (k, i, s), (0.086, 0.11, 0.045), (s * 0.053, 0.06, 0.07), m, pair, bev=0.02)
    umbrella = group("Umbrellas", g, (X - 0.15, 2.68, 0))
    lathe("Um_Pot", [(0, 0), (0.09, 0), (0.1, 0.34), (0.085, 0.34), (0.08, 0.03), (0, 0.03)], (0, 0, 0), "M_Plastic_Teal", umbrella, segs=16)
    for i, m in enumerate(("M_Cover_Blue", "M_Plastic_Clear", "M_Metal_Black")):
        lathe("Um%d" % i, [(0, 0), (0.028, 0.4), (0.012, 0.62), (0, 0.63)], ((i - 1) * 0.045, (i % 2) * 0.03, 0.05), m, umbrella, rot=(0, (i - 1) * 6, 0), segs=8)
        cable("Um_Crook%d" % i, [((i - 1) * 0.11, (i % 2) * 0.03, 0.66), ((i - 1) * 0.125, (i % 2) * 0.03, 0.8), ((i - 1) * 0.125 - 0.06, (i % 2) * 0.03, 0.79)], 0.01, "M_Wood_Dark", umbrella, res=4, bevel_res=0)
    rnd = random.Random(31)
    mats = ("M_Plastic_Blue", "M_Plastic_Pink", "M_Plastic_Gray", "M_Plastic_Teal", "M_Fabric_Mustard")
    for i in range(5):
        pair = group("Slippers%d" % i, g, (4.52 + rnd.uniform(-0.04, 0.03), 1.62 + i * 0.235, 0), (0, 0, 90 + rnd.uniform(-14, 14)))
        for s in (-1, 1):
            b("Slip%d_%d_Sole" % (i, s), (0.082, 0.24, 0.022), (s * 0.05, 0, 0.012), mats[i], pair, bev=0.01)
            b("Slip%d_%d_Strap" % (i, s), (0.086, 0.09, 0.028), (s * 0.05, 0.035, 0.037), mats[i], pair, bev=0.012)
    b("Door_Mat", (0.55, 0.8, 0.01), (4.68, cy, 0.006), "M_Rubber_Black", g)
    # A calendar behind the team leader's chair (not where he stands to talk: it would grow out of his head), and the rota of
    # who buys the noodles.
    cal = facing("Flr_Calendar", g, (X - 0.004, -1.72, 1.55), "west")
    b("Cal_Sheet", (0.34, 0.003, 0.46), (0, -0.003, 0), "M_Paper_White", cal, bev=0)
    sign("Cal_Head", cal, "kindness_small", 0.32, (0, -0.0085, 0.2))
    join("Cal_Days", [b("Cal_Day%d_%d" % (i, k), (0.03, 0.002, 0.03), (-0.126 + i * 0.042, -0.0085, 0.1 - k * 0.056), "M_Plastic_Red" if i == 0 else "M_Metal_Gray", cal, bev=0) for i in range(7) for k in range(5)])
    notice = facing("Corner_Notice", g, (X - 0.004, -2.75, 1.55), "west")
    sign("Notice_News", notice, "namelist", 0.28, (0, -0.002, 0))


def jang_desk(root):
    g = group("DAY_JangDesk", root)
    d = group("Jang_Table", g, (3.75, -1.5, 0))
    b("J_Top", (0.72, 1.3, 0.035), (0, 0, 0.7225), "M_Wood_Dark", d, bev=0.008)
    join("J_Case", [b("J_Pedestal", (0.64, 0.4, 0.69), (0, -0.41, 0.352), "M_Wood_Dark", d), b("J_Panel", (0.025, 1.24, 0.6), (-0.3, 0, 0.4), "M_Wood_Dark", d),
                    b("J_Leg", (0.64, 0.04, 0.705), (0, 0.6, 0.353), "M_Wood_Dark", d)])
    for k in range(3):
        b("J_Drawer%d" % k, (0.012, 0.36, 0.2), (0.328, -0.41, 0.17 + k * 0.215), "M_Wood_Dark", d)
        b("J_Knob%d" % k, (0.02, 0.1, 0.02), (0.342, -0.41, 0.21 + k * 0.215), "M_Gold", d)
    office_chair("Jang_Chair", g, (4.45, -1.5, 0), (0, 0, -90), "M_Leather")
    top = 0.74
    lamp = group("Jang_Lamp", g, (3.62, -2.0, top))
    lathe("Lamp_Foot", [(0, 0), (0.085, 0), (0.075, 0.02), (0, 0.025)], (0, 0, 0), "M_Metal_Black", lamp, segs=18)
    cable("Lamp_Arm", [(0, 0, 0.02), (0.06, 0, 0.26), (0, 0.06, 0.38), (-0.02, 0.14, 0.36)], 0.01, "M_Metal_Black", lamp, res=6, bevel_res=1)
    lathe("Lamp_Shade", [(0, 0.075), (0.028, 0.072), (0.08, 0), (0.07, 0), (0.024, 0.055), (0, 0.058)], (-0.02, 0.16, 0.29), "M_Cover_Yellow", lamp, segs=20)
    sphere("Lamp_Bulb", 0.028, (-0.02, 0.16, 0.315), "M_St_Lamp", lamp, seg=10, rings=6)
    pot = group("Jang_Plant", g, (3.95, -2.02, top))
    lathe("Plant_Pot", [(0, 0), (0.045, 0), (0.06, 0.08), (0.05, 0.085), (0, 0.075)], (0, 0, 0), "M_Terracotta", pot, segs=16)
    join("Plant_Leaves", [sphere("Leaf%d" % i, 0.05, (math.cos(i * 2.4) * 0.035, math.sin(i * 2.4) * 0.035, 0.1 + i * 0.009), "M_Leaves", pot,
                                 rot=(0, -35 + (i % 3) * 20, i * 137), seg=8, rings=5, scale=(1.1, 0.55, 0.22)) for i in range(11)])
    lathe("Thermos", [(0, 0), (0.042, 0), (0.044, 0.19), (0.032, 0.215), (0.032, 0.25), (0, 0.255)], (3.92, -0.96, top), "M_Metal_Chrome", g, segs=18)
    cyl("Thermos_Band", 0.0455, 0.05, (3.92, -0.96, top + 0.08), "M_Cover_Blue", g, verts=18)
    cert = facing("Certificate", g, (3.93, -1.73, top), "west")
    b("Cert_Frame", (0.27, 0.02, 0.2), (0, 0, 0.102), "M_Gold", cert, rot=(-9, 0, 0), bev=0.005)
    sign("Cert_Print", cert, "certificate", 0.245, (0, -0.0135, 0.102), (-9, 0, 0))
    b("Cert_Strut", (0.04, 0.008, 0.15), (0, 0.045, 0.07), "M_Kraft", cert, rot=(24, 0, 0), bev=0)
    names = group("PROP_NameList", g, (3.58, -1.66, top), (0, 0, -96))
    b("Clip_Board", (0.23, 0.33, 0.008), (0, 0, 0.005), "M_Wood_Light", names, bev=0.003)
    lying("Clip_Paper", names, "namelist", 0.21, (0, -0.008, 0.0125))
    b("Clip_Clip", (0.09, 0.03, 0.012), (0, 0.15, 0.019), "M_Metal_Chrome", names)
    cyl("Clip_Pen", 0.007, 0.15, (0.13, -0.02, 0.008), "M_Plastic_Red", names, rot=(90, 0, 4), anchor="center", verts=8)
    pb = group("PROP_PhoneBox", g, (3.56, -1.2, top), (0, 0, -6))
    parts = [b("Box_Floor", (0.22, 0.34, 0.012), (0, 0, 0.007), "M_Metal_Gray", pb)]
    parts += [b("Box_Long%d" % s, (0.012, 0.34, 0.09), (s * 0.11, 0, 0.046), "M_Metal_Gray", pb) for s in (-1, 1)]
    parts += [b("Box_Short%d" % s, (0.208, 0.012, 0.09), (0, s * 0.166, 0.046), "M_Metal_Gray", pb) for s in (-1, 1)]
    join("Box_Body", parts)
    lid = group("Box_Lid", pb, (0.118, 0, 0.092), (0, 22, 0))
    b("Lid_Plate", (0.012, 0.34, 0.2), (0.008, 0, 0.1), "M_Metal_Gray", lid, bev=0.005)
    for i in range(5):
        y = -0.118 + i * 0.059
        b("Kept_Phone%d" % i, (0.15 - (i % 2) * 0.012, 0.012, 0.145), (-0.012, y, 0.085 + (i % 3) * 0.006),
          ("M_Plastic_Black", "M_Plastic_Pink", "M_Paper_White", "M_Plastic_Blue", "M_Plastic_Black")[i], pb, rot=(9, (i - 2) * 3, 0), bev=0.005)
    b("Box_Lock", (0.012, 0.035, 0.035), (-0.12, 0, 0.065), "M_Gold", pb)
    cyl("Box_Key", 0.005, 0.03, (-0.14, 0, 0.065), "M_Metal_Chrome", pb, rot=(0, 90, 0), anchor="center", verts=8)
    b("Key_Bow", (0.006, 0.026, 0.02), (-0.158, 0, 0.065), "M_Metal_Chrome", pb)
    b("J_Ledger", (0.2, 0.27, 0.035), (3.9, -1.3, top + 0.018), "M_Cover_Blue", g, rot=(0, 0, 14))
    desk_phone("Jang_Phone", g, (3.93, -1.5, top), -90)
    cable("Jang_Lead", [(4.05, -2.05, 0.74), (4.13, -2.18, 0.4), (4.6, -2.4, 0.008), (4.97, -2.5, 0.2)], 0.006, "M_Cable", g, res=6, bevel_res=0)


# ---------------------------------------------------------------- three hours later

def marker(parent, n, x, y, turn):
    """The police's numbered yellow tent."""
    g = group("Evidence%d" % n, parent, (x, y, 0), (0, 0, turn))
    for s in (-1, 1):
        b("Ev%d_Side%d" % (n, s), (0.15, 0.007, 0.19), (0, s * 0.048, 0.092), "M_St_FlrMarker", g, rot=(s * 29, 0, 0), bev=0.002)
    face = group("Ev%d_Face" % n, g, (0, -0.048, 0.092), (-29, 0, 0))
    cx = sign("Ev%d_Number" % n, face, "plate%d" % n, 0.1, (0, -0.0075, 0.004))
    cx.data.materials[0] = dcm.M("M_St_FlrMarkerSign")


def cleared(root):
    g = group("NIGHT_Cleared", root)
    rnd = random.Random(52)
    # Clean carpet and dents where the booths stood, and under the team leader's desk.
    spots = [(cx, side * 0.39, 1.15, 0.7) for n, (cx, side) in BOOTHS.items() if n != 6] + [(3.75, -1.5, 0.72, 1.3)]
    for i, (x, y, w, d) in enumerate(spots):
        uv_job(b("Clean%d" % i, (w - 0.03, d - 0.02, 0.002), (x, y, 0.002), "M_St_FlrCarpetClean", g, bev=0), "box", scale=1.0, world=True)
        # The line of dirt that gathered round them.
        join("Edge%d" % i, [b("Edge%d_X%d" % (i, t), (w - 0.01, 0.01, 0.002), (x, y + t * (d / 2 - 0.01), 0.0036), "M_St_FlrDent", g, bev=0) for t in (-1, 1)]
             + [b("Edge%d_Y%d" % (i, t), (0.01, d - 0.03, 0.002), (x + t * (w / 2 - 0.015), y, 0.0038), "M_St_FlrDent", g, bev=0) for t in (-1, 1)])
        join("Dents%d" % i, [b("Dent%d_%d%d" % (i, s, t), (0.06, 0.06, 0.002), (x + s * (w / 2 - 0.06), y + t * (d / 2 - 0.06), 0.0045), "M_St_FlrDent", g, bev=0)
                             for s in (-1, 1) for t in (-1, 1)])
    # Cut cables.
    runs = (((-0.5, -0.1), (0.1, -0.5), (0.4, -0.35), (0.75, -0.7)), ((0.2, 0.2), (0.7, 0.5), (0.5, 0.9), (1.0, 1.15)), ((2.1, 0.1), (1.6, -0.25), (1.9, -0.7), (1.5, -0.95)),
            ((-1.9, 0.15), (-1.4, 0.5), (-1.7, 0.85), (-1.1, 1.2)), ((3.9, -2.3), (3.2, -2.1), (3.3, -1.6), (2.8, -1.5)))
    for i, run in enumerate(runs):
        cable("Cut%d" % i, [(x, y, 0.012) for x, y in run], 0.008, "M_Cable", g, res=8, bevel_res=0)
        for k, (x, y) in enumerate((run[0], run[-1])):
            sphere("Copper%d_%d" % (i, k), 0.012, (x, y, 0.013), "M_Gold", g, seg=6, rings=4)
    office_chair("Chair_Fallen", g, (1.35, 0.55, 0.28), (0, 90, 35))
    # A script torn in two.
    u0, v0, u1, v1 = A("script_pros")
    for i, (x, y, turn, lo, hi) in enumerate(((-0.25, -1.05, 24, 0.0, 0.48), (0.05, -0.82, -38, 0.48, 1.0))):
        half = group("Torn%d" % i, g, (x, y, 0.006 + i * 0.003), (0, 0, turn))
        h = 0.3 * (hi - lo)
        zig = [(-0.11 + k * 0.044, (h / 2 if i == 0 else -h / 2) + (0.012 if k % 2 else -0.012)) for k in range(6)]
        pts = [(-0.11, -h / 2), (0.11, -h / 2)] + zig[::-1] if i == 0 else zig + [(0.11, h / 2), (-0.11, h / 2)]
        uvs = [(u0 + (u1 - u0) * (px + 0.11) / 0.22, v0 + (v1 - v0) * min(1, max(0, lo + (py + h / 2) / 0.3))) for px, py in pts]
        poly("Torn%d_Sheet" % i, half, [(px, py, 0) for px, py in pts], "M_St_FlrSigns", uvs)
    # The bin bag that burst on the way out.
    bag = group("BinBag", g, (2.55, 0.75, 0))
    st.soft("Bag_Body", (0.55, 0.45, 0.3), 0.55, (0, 0, 0.17), "M_St_FlrBag", bag, rot=(0, 4, 25))
    lathe("Bag_Neck", [(0, 0), (0.11, 0), (0.035, 0.1), (0.07, 0.17), (0, 0.16)], (-0.23, -0.1, 0.17), "M_St_FlrBag", bag, rot=(0, -75, 25), segs=9)
    shreds = []
    for i in range(240):
        a, r = rnd.uniform(0, 6.3), abs(rnd.gauss(0, 0.28))
        x, y = -0.35 + math.cos(a) * r * 1.3, -0.15 + math.sin(a) * r
        shreds.append(b("Shred%d" % i, (rnd.uniform(0.05, 0.11), 0.006, 0.0015), (x, y, 0.004 + rnd.uniform(0, 0.014)), "M_Paper_White" if i % 4 else "M_Paper_Envelope", bag,
                        rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(0, 180)), bev=0))
    join("Shreds", shreds)
    noodle_cup("Cold0", g, (2.45, -0.5, 0), True, 20)
    noodle_cup("Cold1", g, (-0.05, 1.3, 0), True, -60)
    tip = noodle_cup("Cold2", g, (0.85, -1.55, 0.06), False, 0)
    tip.rotation_euler = (math.radians(92), 0, math.radians(50))
    for i, (x, y) in enumerate(((0.3, 0.45), (3.1, 1.0), (-0.7, -1.9), (1.8, -2.0), (-2.6, 1.5), (2.9, -0.1))):
        flat("Loose%d" % i, g, 0.21, 0.297, (x, y, 0.005 + i * 0.0005), rnd.uniform(0, 360), "M_Paper_White", (0, 0, 1, 1))
    marker(g, 1, -0.5, -1.15, 12)
    marker(g, 2, 2.2, -2.75, -20)
    marker(g, 3, 2.3, 0.25, 70)
    # The lease, left on the new one's desk in a clear sleeve.
    lease = group("NIGHT_Lease", root, (-1.2, -0.42, 0.72), (0, 0, -6))
    b("Lease_Sheet", (0.24, 0.338, 0.002), (0, 0, 0.0025), "M_Paper_White", lease, bev=0)
    lying("Lease_Print", lease, "lease", 0.236, (0, 0, 0.0068))
    b("Lease_Sleeve", (0.262, 0.355, 0.001), (0.004, 0, 0.0105), "M_St_FlrGlass", lease, bev=0)


# ---------------------------------------------------------------- a year later

# What always showed and does not belong a year on: from now on it shows by day and by night only.
PAST = ("Island", "BackCorner", "Paper_North", "Win1_Glass", "Beam", "Flr_Scuffs", "Slogan_Frame", "Slogan_Print", "Flr_Calendar", "Corner_Notice") \
    + tuple("Flr_%s_%s" % (side, part) for side in "NSWE" for part in ("Dado", "Wall"))


def twin(ob, parent, tail):
    """A linked duplicate under `parent`, with its children. Only what gets UVs of its own later takes its mesh along."""
    c = ob.copy()
    bpy.context.scene.collection.objects.link(c)
    c.name, c.parent = ob.name + tail, parent
    jobs = [j for j in dcm.UV_JOBS if j[0] == ob]
    if jobs:
        c.data = ob.data.copy()
    for _, mode, kw in jobs:
        uv_job(c, mode, **kw)
    for child in list(ob.children):
        twin(child, c, tail)
    return c


def past():
    for name in PAST:
        ob = bpy.data.objects[name]
        day, night = group("DAY_Old_" + name, ob.parent), group("NIGHT_Old_" + name, ob.parent)
        ob.parent = day
        twin(ob, night, "_n")


def ysign(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_FlrYear"):
    return card(name, parent, w, w / atlas_floor.year_aspect(key), pos, rot, mat, atlas_floor.year_region(key))


def ylying(name, parent, key, w, pos, spin=0):
    return flat(name, parent, w, w / atlas_floor.year_aspect(key), pos, spin, "M_St_FlrYear", atlas_floor.year_region(key))


def mug(name, parent, pos, mat, turn=0):
    g = group(name, parent, pos, (0, 0, turn))
    lathe(name + "_Cup", [(0, 0), (0.033, 0), (0.038, 0.09), (0.034, 0.092), (0.031, 0.075), (0, 0.075)], (0, 0, 0), mat, g, segs=14)
    cyl(name + "_Tea", 0.03, 0.002, (0, 0, 0.0755), "M_Tea", g)
    cable(name + "_Ear", [(0.036, 0, 0.07), (0.062, 0, 0.062), (0.06, 0, 0.032), (0.035, 0, 0.022)], 0.006, mat, g, res=3, bevel_res=0)


def pot_plant(name, parent, pos, k=1.0, leaves=13):
    g = group(name, parent, pos)
    lathe(name + "_Pot", [(0, 0), (0.07 * k, 0), (0.095 * k, 0.14 * k), (0.082 * k, 0.148 * k), (0, 0.13 * k)], (0, 0, 0), "M_Terracotta", g, segs=14)
    join(name + "_Leaves", [sphere("%s_Leaf%d" % (name, i), 0.085 * k, (math.cos(i * 2.4) * 0.07 * k, math.sin(i * 2.4) * 0.07 * k, (0.17 + i * 0.022) * k), "M_St_YearLeaf", g,
                                   rot=(0, -40 + (i % 3) * 25, i * 137), seg=8, rings=5, scale=(1.1, 0.55, 0.2)) for i in range(leaves)])


def legs(name, parent, sx, sy, h, mat, t=0.04):
    join(name, [b("%s%d%d" % (name, s, q), (t, t, h), (s * sx, q * sy, h / 2), mat, parent) for s in (-1, 1) for q in (-1, 1)])


def help_desk(root):
    g = group("LATE_HelpDesk", root)
    d = group("Help_Table", g, (-1.2, -0.385, 0))
    b("Help_Top", (1.15, 0.7, 0.035), (0, 0, 0.7025), "M_Wood_Light", d, bev=0.008)
    legs("Help_Legs", d, 0.53, 0.3, 0.685, "M_Wood_Light", 0.045)
    b("Help_Drawer", (0.34, 0.5, 0.11), (0.34, 0.02, 0.628), "M_Wood_Light", d)
    b("Help_Knob", (0.07, 0.016, 0.018), (0.34, -0.238, 0.628), "M_Wood_Dark", d)
    # The office's one telephone, cream with age.
    phone = group("PROP_HelpPhone", g, (-0.9, -0.33, 0.72))
    desk_phone("HelpSet", phone, (0, 0, 0), -14)
    for ob in phone.children_recursive:
        if ob.type == 'MESH' and ob.data.materials and ob.data.materials[0].name == "M_St_FlrPhone":
            ob.data.materials[0] = dcm.M("M_St_YearPhone")
    cable("Help_Lead", [(-0.9, -0.23, 0.724), (-0.86, -0.04, 0.715), (-0.86, -0.012, 0.5), (-0.8, -0.05, 0.014), (-0.3, -0.2, 0.014)], 0.005, "M_Cable", g, res=5, bevel_res=0)
    # The card stand that stood here before, with other words.
    stand = group("LATE_PROP_Card", g, (-1.36, -0.47, 0.72))
    b("Card_Foot", (0.12, 0.07, 0.016), (0, 0.012, 0.009), "M_Wood_Light", stand)
    b("Card_Back", (0.15, 0.005, 0.214), (0, 0.014, 0.122), "M_Paper_White", stand, rot=(-6, 0, 0), bev=0)
    ysign("Card_Words", stand, "card", 0.148, (0, 0.0075, 0.122), (-6, 0, 0))
    ylying("Help_Notepad", g, "notepad", 0.15, (-1.12, -0.6, 0.7225), 8)
    cyl("Help_Pen", 0.006, 0.14, (-1.0, -0.6, 0.727), "M_Plastic_Blue", g, rot=(90, 0, -18), anchor="center", verts=8)
    mug("Help_Mug", g, (-0.72, -0.57, 0.72), "M_Plastic_Teal", -30)
    pot_plant("Help_Plant", g, (-1.63, -0.17, 0.72), 0.85)


def north_desks(root):
    g = group("LATE_NorthDesks", root)
    for n, x in enumerate((0.0, 1.35)):
        d = group("North%d" % n, g, (x, 3.16, 0))
        b("North%d_Top" % n, (1.15, 0.64, 0.032), (0, 0, 0.704), "M_St_FlrDesk" if n else "M_Wood_Pine", d, bev=0.008)
        legs("North%d_Legs" % n, d, 0.53, 0.27, 0.69, "M_St_FlrSteel" if n else "M_Wood_Pine")
        # The computer: a thick second-hand monitor, keys, a mouse.
        b("Mon%d_Foot" % n, (0.18, 0.14, 0.015), (0, 0.17, 0.729), "M_Metal_Gray", d)
        b("Mon%d_Neck" % n, (0.05, 0.03, 0.1), (0, 0.19, 0.78), "M_Metal_Gray", d)
        b("Mon%d_Case" % n, (0.46, 0.045, 0.3), (0, 0.17, 0.965), "M_Plastic_White" if n else "M_Metal_Black", d, bev=0.01)
        ysign("Mon%d_Screen" % n, d, "screen", 0.42, (0, 0.1435, 0.968), mat="M_St_FlrYearScreen")
        keys = [b("Key%d_%d_%d" % (n, i, k), (0.024, 0.022, 0.006), (-0.135 + i * 0.027, -0.1 - k * 0.026, 0.737), "M_Plastic_Gray", d, bev=0) for i in range(11) for k in range(4)]
        join("North%d_Keys" % n, keys)
        b("North%d_Board" % n, (0.33, 0.13, 0.016), (0, -0.139, 0.727), "M_Plastic_White", d)
        sphere("North%d_Mouse" % n, 0.03, (0.23, -0.14, 0.734), "M_Plastic_White", d, seg=10, rings=6, scale=(0.9, 1.4, 0.6))
        headset("Year_Headset%d" % n, d, (-0.36, -0.14, 0.72), 18 - n * 40)
        mug("North%d_Mug" % n, d, (0.43, 0.06, 0.72), "M_Plastic_Pink" if n else "M_Fabric_Mustard", 40)
        office_chair("Year_Chair%d" % n, g, (x, 2.5, 0), (0, 0, 180), "M_St_FlrChair" if n else "M_Fabric_Mustard")
    ylying("North_Notes", g, "notepad", 0.14, (0.42, 2.98, 0.722), -12)
    pot_plant("North_Plant", g, (1.82, 3.3, 0.72), 0.6, 9)
    # The old slogan, moved over their own desks.
    b("Year_Slogan_Frame", (0.74, 0.025, 0.565), (0.675, Y - 0.0135, 1.65), "M_Wood_Light", g, bev=0.008)
    sign("Year_Slogan_Print", g, "slogan", 0.69, (0.675, Y - 0.029, 1.65))


def north_ends(root):
    g = group("LATE_NorthEnds", root)
    # Shelves of files that say nothing but the year.
    sh = group("YearShelf", g, (-3.65, 3.31, 0))
    parts = [b("Year_Side%d" % s, (0.03, 0.34, 1.36), (s * 0.55, 0, 0.68), "M_Wood_Pine", sh) for s in (-1, 1)]
    parts += [b("Year_Plank%d" % k, (1.1, 0.34, 0.028), (0, 0, 0.1 + k * 0.41), "M_Wood_Pine", sh) for k in range(4)]
    join("Year_Frame", parts)
    for k in range(3):
        for i in range((9, 7, 4)[k]):
            x = -0.46 + i * 0.105
            b("Year_File%d_%d" % (k, i), (0.09, 0.26, 0.31), (x, 0, 0.27 + k * 0.41), ("M_Cover_Blue", "M_Fabric_Mustard", "M_Plastic_Teal")[(k + i // 3) % 3], sh, bev=0.006)
            ysign("Year_Spine%d_%d" % (k, i), sh, "y2028" if k == 2 and i > 1 else "y2027", 0.072, (x, -0.135, 0.32 + k * 0.41))
    pot_plant("Shelf_Plant", sh, (0.3, 0, 1.344), 0.9)
    b("Shelf_Basket", (0.34, 0.26, 0.13), (-0.24, 0, 1.41), "M_Kraft", sh, bev=0.02)
    pot_plant("Corner_Tree", g, (-4.62, 3.05, 0), 2.0, 18)
    # The tea counter.
    c = group("TeaCounter", g, (3.9, 3.2, 0))
    b("Tea_Case", (1.3, 0.52, 0.82), (0, 0, 0.41), "M_Wood_Light", c, bev=0.01)
    b("Tea_Top", (1.38, 0.58, 0.035), (0, -0.01, 0.8375), "M_Wood_Dark", c, bev=0.008)
    for s in (-1, 1):
        b("Tea_Door%d" % s, (0.61, 0.018, 0.66), (s * 0.316, -0.271, 0.41), "M_Wood_Pine", c)
        b("Tea_Pull%d" % s, (0.025, 0.022, 0.11), (s * 0.07, -0.29, 0.55), "M_Metal_Chrome", c)
    lathe("Kettle", [(0, 0), (0.08, 0), (0.085, 0.14), (0.06, 0.2), (0, 0.21)], (-0.45, 0, 0.856), "M_Metal_Chrome", c, segs=18)
    b("Kettle_Ear", (0.025, 0.03, 0.15), (-0.345, 0, 0.98), "M_Plastic_Black", c, bev=0.008)
    for i, m in enumerate(("M_Plastic_Blue", "M_Plastic_Pink", "M_Plastic_Teal", "M_Paper_White", "M_Fabric_Mustard")):
        mug("Tea_Mug%d" % i, c, (-0.14 + i * 0.11, -0.06 if i % 2 else 0.08, 0.856), m, i * 70)
    b("Micro_Case", (0.4, 0.34, 0.24), (0.44, 0.06, 0.975), "M_Plastic_White", c, bev=0.015)
    b("Micro_Door", (0.26, 0.006, 0.17), (0.39, -0.115, 0.975), "M_Metal_Black", c)


def round_table(root):
    g = group("LATE_RoundTable", root)
    cx, cy = 0.7, -0.05
    cyl("Round_Rug", 1.18, 0.006, (cx, cy, 0.0), "M_St_YearRug2", g, verts=40)
    cyl("Round_RugIn", 1.0, 0.002, (cx, cy, 0.007), "M_St_YearRug", g, verts=40)
    t = group("Round", g, (cx, cy, 0))
    cyl("Round_Top", 0.56, 0.035, (0, 0, 0.695), "M_Wood_Light", t, verts=36, bev=0.008)
    lathe("Round_Foot", [(0, 0.008), (0.3, 0.008), (0.28, 0.04), (0.06, 0.09), (0.05, 0.7), (0, 0.7)], (0, 0, 0), "M_Wood_Dark", t, segs=20)
    top = 0.73
    lathe("Teapot", [(0, 0), (0.055, 0), (0.095, 0.05), (0.085, 0.11), (0.045, 0.13), (0, 0.132)], (0.02, 0.05, top), "M_Ceramic_Blue", t, segs=20)
    sphere("Teapot_Knob", 0.018, (0.02, 0.05, top + 0.14), "M_Ceramic_White", t, seg=8, rings=5)
    cable("Teapot_Spout", [(0.1, 0.05, top + 0.05), (0.15, 0.05, top + 0.08), (0.17, 0.05, top + 0.125)], 0.012, "M_Ceramic_Blue", t, res=4, bevel_res=1)
    cable("Teapot_Ear", [(-0.06, 0.05, top + 0.1), (-0.13, 0.05, top + 0.095), (-0.12, 0.05, top + 0.04), (-0.065, 0.05, top + 0.035)], 0.01, "M_Ceramic_Blue", t, res=4, bevel_res=1)
    for i, a in enumerate((15, 100, 170, 245, 315)):
        mug("Round_Cup%d" % i, t, (math.cos(math.radians(a)) * 0.4, math.sin(math.radians(a)) * 0.4, top), "M_Ceramic_White", a)
    lathe("Fruit_Bowl", [(0, 0), (0.07, 0), (0.15, 0.06), (0.138, 0.062), (0.065, 0.015), (0, 0.015)], (-0.2, -0.14, top), "M_Wood_Dark", t, segs=22)
    for i, (x, y, z) in enumerate(((0, 0, 0.05), (0.07, 0.01, 0.055), (-0.068, 0.018, 0.055), (0.012, 0.072, 0.055), (0.006, -0.07, 0.055), (0.018, 0.006, 0.107))):
        sphere("Year_Tangerine%d" % i, 0.036, (-0.2 + x, -0.14 + y, top + z), "M_St_Juice", t, seg=10, rings=6, scale=(1, 1, 0.86))
    b("Tissue_Box", (0.22, 0.12, 0.085), (0.22, -0.19, top + 0.043), "M_Plastic_Blue", t, rot=(0, 0, 24), bev=0.015)
    sphere("Tissue", 0.035, (0.22, -0.19, top + 0.1), "M_Paper_White", t, seg=8, rings=5, scale=(1.2, 0.6, 0.9))

    # Five chairs, no two alike, each facing the pot.
    def at(a, r=0.82):
        return (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), 0), (0, 0, a - 90)
    st.dining_chair("Seat_Pine", g, *at(22))
    pos, rot = at(94)
    office_chair("Seat_Office", g, pos, rot, "M_Fabric_Mustard")
    pos, rot = at(166)
    stool = group("Seat_Stool", g, pos, rot)
    cyl("Stool_Top", 0.18, 0.05, (0, 0, 0.42), "M_Plastic_Red", stool, verts=22, bev=0.012)
    join("Stool_Legs", [b("Stool_Leg%d" % k, (0.035, 0.035, 0.42), (0.12 * math.cos(k * 2.1), 0.12 * math.sin(k * 2.1), 0.21), "M_Wood_Dark", stool) for k in range(3)])
    pos, rot = at(238)
    fold = group("Seat_Folding", g, pos, rot)
    b("Fold_Seat", (0.38, 0.36, 0.03), (0, 0, 0.45), "M_Plastic_Teal", fold, bev=0.01)
    b("Fold_Back", (0.37, 0.025, 0.17), (0, 0.19, 0.78), "M_Plastic_Teal", fold, bev=0.01)
    join("Fold_Frame", [cyl("Fold_Tube%d%d" % (s, q), 0.011, 0.5, (s * 0.17, 0, 0.225), "M_Metal_Chrome", fold, rot=(q * 20, 0, 0), anchor="center", verts=8) for s in (-1, 1) for q in (-1, 1)]
         + [cyl("Fold_Up%d" % s, 0.011, 0.42, (s * 0.17, 0.185, 0.65), "M_Metal_Chrome", fold, rot=(-3, 0, 0), anchor="center", verts=8) for s in (-1, 1)])
    pos, rot = at(310, 0.86)
    arm = group("Seat_Arm", g, pos, rot)
    b("Arm_Seat", (0.46, 0.42, 0.1), (0, 0, 0.4), "M_Fabric_Navy", arm, bev=0.035)
    b("Arm_Back", (0.44, 0.08, 0.42), (0, 0.22, 0.7), "M_Fabric_Navy", arm, rot=(-6, 0, 0), bev=0.035)
    for s in (-1, 1):
        b("Arm_Rest%d" % s, (0.06, 0.44, 0.04), (s * 0.26, 0.01, 0.62), "M_Wood_Dark", arm, bev=0.012)
        join("Arm_Legs%d" % s, [b("Arm_Leg%d%d" % (s, q), (0.04, 0.04, 0.6), (s * 0.25, q * 0.18, 0.3), "M_Wood_Dark", arm) for q in (-1, 1)])


def post(root, south):
    """The south wall's cork board with what people have sent, and the bell with its new label."""
    g = group("LATE_Board", south, (1.2, 0, 0))
    b("Cork_Frame", (1.98, 0.03, 1.2), (0, -0.016, 1.5), "M_Wood_Pine", g, bev=0.008)
    b("Cork_Field", (1.88, 0.012, 1.1), (0, -0.033, 1.5), "M_St_YearCork", g, bev=0)
    rnd = random.Random(61)
    pins = ("M_Pin_Red", "M_Pin_Blue", "M_Pin_Yellow", "M_Pin_Green")
    for i in range(30):
        col, row = i % 10, i // 10
        x, z, turn = -0.828 + col * 0.184 + rnd.uniform(-0.008, 0.008), 1.85 - row * 0.35 + rnd.uniform(-0.03, 0.03), rnd.uniform(-6, 6)
        w = rnd.uniform(0.148, 0.168)
        ysign("Thanks%d" % i, g, "thanks%d" % ((i + row * 4) % 12), w, (x, -0.0425 - (i % 2) * 0.003, z), (0, turn, 0))
        sphere("Thanks%d_Pin" % i, 0.009, (x, -0.05, z + w * 0.54), pins[(i * 3 + row) % 4], g, seg=6, rings=4)
    b("Year_Shelf", (1.5, 0.13, 0.025), (0, -0.07, 0.865), "M_Wood_Pine", g)
    bell = group("LATE_Bell", g, (0.55, -0.09, 0.878))
    lathe("NewBell_Foot", [(0, 0), (0.05, 0), (0.05, 0.012), (0, 0.014)], (0, 0, 0), "M_Wood_Dark", bell, segs=18)
    lathe("NewBell_Dome", [(0, 0.014), (0.048, 0.014), (0.043, 0.04), (0.026, 0.062), (0, 0.068)], (0, 0, 0), "M_Gold", bell, segs=20)
    cyl("NewBell_Button", 0.008, 0.016, (0, 0, 0.066), "M_Metal_Chrome", bell, verts=10)
    ysign("NewBell_Label", bell, "bell", 0.34, (0, -0.0485, -0.058))
    pot_plant("Board_Plant", g, (-0.5, -0.07, 0.878), 0.6, 9)
    b("Card_Tin", (0.13, 0.08, 0.09), (0.0, -0.07, 0.923), "M_Plastic_Red", g, bev=0.01)


def windows(root):
    g = group("LATE_Windows", root)
    x = -X + 0.1
    for n, (a, c) in enumerate(WINDOWS):
        cy = (a + c) / 2
        cyl("Curtain%d_Rod" % n, 0.012, 2.2, (x, cy, 2.26), "M_Wood_Dark", g, rot=(90, 0, 0), anchor="center", verts=8)
        # Local x runs north, local -y into the room.
        hang = group("Curtain%d" % n, g, (x, cy, 0), (0, 0, 90))
        for s in (-1, 1):
            st.light_curtain("Year_Drape%d_%d" % (n, s), hang, s * 1.06, s * 0.76, 2.25, 0.78, 0.0, 4, "M_St_YearCurtain")
    # The south window's glass is clean and whole; the north one's wide leaf is tipped in for air.
    a, c = WINDOWS[1]
    mull = (a + c) / 2 + 0.36
    b("Fixed_Glass", (0.004, c - mull - 0.03, 1.19), (-X - 0.095, (mull + c) / 2, 1.525), "M_St_FlrGlass", g, bev=0)
    sash = group("Tipped_Sash", g, (-X - 0.035, (a + mull) / 2, 0.945), (0, 11, 0))
    w, h = mull - a - 0.07, 1.15
    join("Sash_Frame", [b("Sash_Side%d" % s, (0.035, 0.05, h), (0, s * (w / 2 - 0.025), h / 2), "M_PVC", sash) for s in (-1, 1)]
         + [b("Sash_Rail%d" % k, (0.035, w - 0.1, 0.05), (0, 0, 0.025 + k * (h - 0.05)), "M_PVC", sash) for k in (0, 1)])
    b("Sash_Glass", (0.004, w - 0.09, h - 0.09), (0, 0, h / 2), "M_St_FlrGlass", sash, bev=0)
    b("Sash_Handle", (0.03, 0.025, 0.12), (0.033, w / 2 - 0.03, h / 2), "M_Metal_Chrome", sash)
    pot_plant("Sill_Plant", g, (-X + 0.01, -0.85, 0.887), 0.55, 9)
    mug("Sill_Mug", g, (-X + 0.01, -1.75, 0.887), "M_Plastic_Yellow", 30)
    out = facing("LATE_View", root, (-6.5, -1.3, 0), "east")
    view = plane("Year_ViewPlane", 4.8, 3.6, (0, 0, 1.2), "M_St_FlrViewDay", out, rot=(90, 0, 0))
    uv_job(view, "planar_local", rect=(0, 0, 1, 1))
    sign("Year_ViewSign", out, "pasta", 0.56, (0, -0.012, 3.0 - 710 / 320), mat="M_St_FlrViewSign")
    # The north window was papered until now, so the street goes on: strips of the far buildings, turn about.
    for k in range(5):
        more = plane("Year_ViewMore%d" % k, 0.96, 3.6, (2.88 + k * 0.96, 0, 1.2), "M_St_FlrViewDay", out, rot=(90, 0, 0))
        uv_job(more, "planar_local", rect=(1.0, 0, 0.8, 1) if k % 2 == 0 else (0.8, 0, 1.0, 1))


def year_rest(root):
    g = group("LATE_Office", root)
    # Fresh paint: warm cream over sage.
    holes = [(a, c, 0.9, 2.15) for a, c in WINDOWS]
    for tag, z0, z1, mat in (("Dado", 0, 0.9, "M_St_YearDado"), ("Wall", 0.9, H, "M_St_FlrWallClean")):
        st.walls("Year_N_" + tag, g, "x", Y + 0.06, -X - 0.12, X + 0.12, z0, z1, mat, (), 0.12)
        st.walls("Year_S_" + tag, g, "x", -Y - 0.06, -X - 0.12, X + 0.12, z0, z1, mat, [(BACK[0], BACK[1], 0, 2.05)], 0.12)
        st.walls("Year_W_" + tag, g, "y", -X - 0.06, -Y, Y, z0, z1, mat, holes, 0.12)
        st.walls("Year_E_" + tag, g, "y", X + 0.06, -Y, Y, z0, z1, mat, [(DOOR[0], DOOR[1], 0, 2.08)], 0.12)
    b("Year_Beam", (0.3, 2 * Y, 0.2), (1.95, 0, H - 0.1), "M_St_FlrWallClean", g, bev=0.01)
    # The poster by the door, this December's calendar, the place to wait.
    wall = facing("Year_East", g, (X - 0.004, 0, 0), "west")             # local x runs south
    ysign("Poster", wall, "poster", 0.68, (0.22, -0.003, 1.48))
    ysign("Year_Calendar", wall, "calendar", 0.34, (1.45, -0.003, 1.58))
    bench = group("Bench", g, (4.72, -1.45, 0))
    b("Bench_Seat", (0.42, 1.3, 0.06), (0, 0, 0.42), "M_Wood_Pine", bench, bev=0.012)
    legs("Bench_Legs", bench, 0.16, 0.58, 0.4, "M_Wood_Pine", 0.05)
    for i, (y, m) in enumerate(((-0.36, "M_St_YearRug2"), (0.2, "M_Plastic_Teal"))):
        st.soft("Bench_Cushion%d" % i, (0.34, 0.42, 0.09), 0.4, (0, y, 0.5), m, bench)
    pot_plant("Bench_Plant", g, (4.62, -2.42, 0), 1.7, 16)
    # A low table for whoever had to bring a child.
    kid = group("KidTable", g, (3.9, -2.95, 0), (0, 0, -8))
    b("Kid_Top", (0.6, 0.45, 0.035), (0, 0, 0.44), "M_Plastic_Yellow", kid, bev=0.012)
    legs("Kid_Legs", kid, 0.25, 0.17, 0.425, "M_Wood_Pine")
    ylying("Kid_Drawing", kid, "thanks2", 0.17, (-0.08, 0, 0.459), 14)
    for i, m in enumerate(("M_Pin_Red", "M_Pin_Blue", "M_Pin_Green", "M_Pin_Yellow")):
        cyl("Crayon%d" % i, 0.007, 0.09, (0.08 + i * 0.035, -0.02 + (i % 2) * 0.05, 0.465), m, kid, rot=(90, 0, i * 22 - 30), anchor="center", verts=8)
    for i, x in enumerate((-0.5, 0.5)):
        cyl("Kid_Stool%d" % i, 0.13, 0.27, (x, 0.05, 0), "M_Plastic_Red" if i else "M_Plastic_Blue", kid, verts=18, bev=0.015)
    # Children's wellingtons among the slippers.
    for i, (x, y, m, turn) in enumerate(((4.2, 1.92, "M_Plastic_Yellow", 80), (4.24, 2.32, "M_Plastic_Red", 104))):
        pair = group("Wellies%d" % i, g, (x, y, 0), (0, 0, turn))
        for s in (-1, 1):
            b("Welly%d_%d_Foot" % (i, s), (0.07, 0.15, 0.055), (s * 0.048, -0.02, 0.028), m, pair, bev=0.025)
            cyl("Welly%d_%d_Leg" % (i, s), 0.035, 0.15, (s * 0.048, 0.022, 0.03), m, pair, verts=12, bev=0.006)
    # By the sofa: a rug, a second cushion, something to read.
    b("Sofa_Rug", (1.45, 1.8, 0.008), (-3.6, 0.65, 0.004), "M_St_YearRug", g, bev=0)
    join("Sofa_RugBands", [b("Rug_Band%d" % s, (1.45, 0.12, 0.002), (-3.6, 0.65 + s * 0.68, 0.01), "M_St_YearRug2", g, bev=0) for s in (-1, 1)])
    st.soft("Year_Cushion", (0.14, 0.38, 0.34), 0.5, (-4.64, 1.1, 0.66), "M_Plastic_Teal", g, rot=(0, -16, 0))
    ylying("Low_Card", g, "thanks6", 0.15, (-3.82, 1.22, 0.377), 70)
    mug("Low_Mug", g, (-4.02, 1.42, 0.375), "M_Plastic_Pink", 10)
    # The same back door, shut, with nothing across it.
    twin(bpy.data.objects["Back_Hinge"], group("LATE_BackDoor", root), "_y")
    # The plate on the entrance door.
    door = bpy.data.objects["DOOR_Floor"]
    plate = facing("LATE_DoorPlate", door, (-0.033, -(DOOR[1] - DOOR[0]) / 2, 1.9), "west")
    ysign("DoorPlate_Print", plate, "door", 0.46, (0, 0, 0))


def tidy(top, apart=()):
    """Joins what lies under `top` into one mesh a material, to keep the set's objects few; `apart` are groups on their own."""
    def walk(ob):
        for c in ob.children:
            if c.name not in apart:
                yield c
                yield from walk(c)
    same = {}
    for ob in [o for o in walk(top) if o.type == 'MESH']:
        jobs = [j for j in dcm.UV_JOBS if j[0] == ob]
        if jobs and ob.modifiers:
            continue
        for job in jobs:                    # its UVs now: a joined mesh keeps them
            dcm.apply_uv(ob, job[1], **job[2])
            dcm.UV_JOBS.remove(job)
        same.setdefault(ob.data.materials[0].name, []).append(ob)
    for mat, obs in same.items():
        if len(obs) > 1:
            join("%s_%s" % (top.name, mat), obs)


def year_later(root):
    # Fewer objects, before the twins are made of them.
    bpy.context.view_layer.update()
    for name in ("BackCorner", "Paper_North"):
        tidy(bpy.data.objects[name])
    past()
    year_rest(root)
    help_desk(root)
    north_desks(root)
    north_ends(root)
    round_table(root)
    post(root, bpy.data.objects["SouthSide"])
    windows(root)
    # The room's new things that only stand there go under one group, so that they join across their corners.
    room = group("LATE_Room", root)
    for name in ("LATE_HelpDesk", "LATE_NorthDesks", "LATE_NorthEnds", "LATE_RoundTable", "LATE_Windows", "LATE_Office"):
        bpy.data.objects[name].parent = room
    bpy.context.view_layer.update()
    apart = ("PROP_HelpPhone", "LATE_PROP_Card")
    for name, keep in (("LATE_Room", apart), ("PROP_HelpPhone", ()), ("LATE_PROP_Card", ()), ("LATE_Board", ("LATE_Bell",)), ("LATE_Bell", ())):
        tidy(bpy.data.objects[name], keep)


MARKS = {
    "eye_enter_fl": (4.25, 1.0, 1.55), "hall_fl": (-1.5, -0.2, 1.1), "jang_fl": (2.75, 0.35, 0), "eye_jang_fl": (4.05, 0.85, 1.55), "boy_fl": (3.45, 1.75, 0),
    "eye_booth6": (-1.2, -1.3, 1.2), "booth6": (-1.2, -0.42, 0.86), "jang_booth6": (-2.3, -1.2, 0), "cha_fl": (0.05, -1.25, 0), "desk_a": (1.2, -1.2, 0),
    "desk_b": (-1.2, 1.2, 0), "desk_c": (1.2, 1.2, 0), "eye_board_fl": (-1.2, -1.85, 1.5), "board_fl": (-1.2, -3.46, 1.5), "eye_files_fl": (3.3, 1.75, 1.5),
    "files_fl": (3.3, 3.2, 0.95), "eye_voicedesk_fl": (-3.3, 1.9, 1.45), "voicedesk_fl": (-3.55, 3.05, 0.92), "eye_video_fl": (-0.2, 1.55, 1.55),
    "video_fl": (0.6, 3.35, 1.25), "eye_window_fl": (-3.7, -1.3, 1.55), "window_fl": (-4.95, -1.3, 1.38), "eye_hole_fl": (-4.72, -1.3, 1.5),
    "pastaview_fl": (-6.5, -1.3, 0.35), "eye_phonebox_fl": (2.75, -1.45, 1.5), "phonebox_fl": (3.5, -1.3, 0.8), "eye_backdoor_fl": (2.6, -2.1, 1.5),
    "backdoor_fl": (2.6, -3.45, 1.15), "clock_fl": (-1.9, 3.46, 2.15), "ryu_fl": (0.2, -1.5, 0), "eye_lease_fl": (-1.25, -1.35, 1.5),
    "lease_fl": (-1.2, -0.42, 0.74), "jangdesk_fl": (4.45, -1.5, 0),
    # From the corner by the window the whole office is before one; and where the team leader stands over booth six for the last call.
    "eye_corner_fl": (-3.85, -2.65, 1.62), "corner_fl": (-0.3, 0.77, 1.05), "jang_lean_fl": (-2.2, 0.0, 0),
    # A year later.
    "eye_year_fl": (4.1, 0.95, 1.58), "year_fl": (-1.0, 0.2, 1.05), "eye_desk_year_fl": (-1.2, -1.35, 1.35), "desk_year_fl": (-0.93, -0.36, 0.78),
    "hayoung_year_fl": (1.9, 1.15, 0), "cha_year_fl": (0.0, 2.5, 0), "taemin_year_fl": (-0.05, 1.15, 0), "arin_year_fl": (-4.45, -1.55, 0),
    "mom_year_fl": (-3.4, 0.15, 0), "eye_board_year_fl": (-1.2, -1.85, 1.5),
}


def build(root):
    shell(root)
    booths(root)
    south_wall(root)
    back_door(root)
    south_east(root)
    video_set(root)
    voice_desk(root)
    files(root)
    west_wall(root)
    east_wall(root)
    jang_desk(root)
    cleared(root)
    year_later(root)
    st.turning_clock("CLOCKF", "Floor_Clock", root, (-1.9, Y - 0.001, 2.15), 0.17, second=True)
    for n, p in MARKS.items():
        st.mark(root, n, p)


# 18:10 on the clock.
HANDS = {"CLOCKF_Hour": 185, "CLOCKF_Minute": 60, "CLOCKF_Second": 210}
LATE = {"CLOCKF_Hour": 275, "CLOCKF_Minute": 60, "CLOCKF_Second": 30}
D, N = {"hands": HANDS}, {"time": "NIGHT", "hands": LATE}

SHOTS = [("enter", "eye_enter_fl", "hall_fl", D), ("jang", "eye_jang_fl", (2.75, 0.35, 1.3), D), ("booth6", "eye_booth6", "booth6", D),
         ("booth6_up", "eye_booth6", (-1.1, 0.3, 1.25), D), ("board", "eye_board_fl", "board_fl", D), ("files", "eye_files_fl", "files_fl", D),
         ("voice", "eye_voicedesk_fl", "voicedesk_fl", D), ("video", "eye_video_fl", "video_fl", D), ("window", "eye_window_fl", "window_fl", D),
         ("hole", "eye_hole_fl", "pastaview_fl", D), ("phonebox", "eye_phonebox_fl", "phonebox_fl", D), ("backdoor", "eye_backdoor_fl", "backdoor_fl", D),
         ("clock", (-1.6, 2.4, 1.8), "clock_fl", D), ("cha", (0.5, -2.1, 1.55), (0.0, -0.4, 0.85), D), ("north_desks", (-2.4, 2.2, 1.7), (0.4, 0.4, 0.8), D),
         ("sofa", (-2.4, -0.7, 1.55), (-4.7, 0.5, 0.8), D), ("door", (2.4, -0.2, 1.55), (5.0, 1.5, 0.9), D),
         ("wide_sw", (-4.7, -3.2, 2.4), (1.0, 0.4, 0.6), D), ("wide_ne", (4.7, 3.1, 2.4), (-1.2, -0.7, 0.6), D), ("wide_se", (4.6, -3.1, 2.4), (-0.8, 0.5, 0.6), D),
         ("n_enter", "eye_enter_fl", "hall_fl", N), ("n_lease", "eye_lease_fl", "lease_fl", N), ("n_window", "eye_window_fl", "window_fl", N),
         ("n_wide", (4.6, -3.1, 2.4), (-0.6, 0.2, 0.3), N), ("n_back", "eye_backdoor_fl", "backdoor_fl", N), ("n_board", (-0.2, -1.2, 1.6), (-1.5, -3.4, 1.1), N)]

# Eleven in the morning, a year on.
Y_ = {"time": "LATE", "hands": {"CLOCKF_Hour": 330, "CLOCKF_Minute": 0, "CLOCKF_Second": 210}}
SHOTS += [("y_year", "eye_year_fl", "year_fl", Y_), ("y_desk", "eye_desk_year_fl", "desk_year_fl", Y_), ("y_board", "eye_board_year_fl", "board_fl", Y_),
          ("y_window", (-2.6, 0.2, 1.55), (-5.0, -0.1, 1.25), Y_), ("y_window_s", "eye_window_fl", "window_fl", Y_), ("y_north", (-1.4, 0.9, 1.65), (0.8, 3.3, 0.95), Y_),
          ("y_wide_sw", (-4.7, -3.2, 2.4), (1.0, 0.4, 0.6), Y_), ("y_wide_ne", (4.7, 3.1, 2.4), (-1.2, -0.7, 0.6), Y_), ("y_wide_se", (4.6, -3.1, 2.4), (-0.8, 0.5, 0.6), Y_),
          ("y_wide_nw", (-4.6, 3.1, 2.4), (1.2, -0.8, 0.5), Y_), ("y_door", (2.2, -0.4, 1.55), (5.0, 0.6, 1.2), Y_), ("y_back", "eye_backdoor_fl", "backdoor_fl", Y_)]
