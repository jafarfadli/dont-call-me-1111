"""Chapter 5's counselling room: one room over a shop in Guro, Friday 4 December 2026, half past eleven at night.

Built and exported through story_sets.py:
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- centre [--preview OUT_DIR]

North (+Y): her chair, the window, the clock and the certificate. South: the client's chair, the door from the corridor.
West: the shelf of files. East: her desk and the store's door. Every object's name ends in _ce, but for those the game knows.

What the game moves by name: DOOR_Centre and DOOR_Store (origin on the hinge; a positive turn about +Z opens it into the
room), PROP_Tangerines, PROP_Recorder (GLOW_Recorder), PROP_Papers, PROP_Carbon, PROP_FileDoyun, PROP_FileDad, PROP_Cards,
PROP_Keys, PROP_CentrePhone (CentrePhone_Screen), VOICE_ScreenC, CLOCKC_Hour / Minute / Second.
"""
import math
import random

import bpy

import atlas_centre
import story_sets as st
from dcm import box, cable, cylinder, group, join, lathe, mesh_object, plane, smooth, solidify, sphere, uv_job
from props import card, flat

A = atlas_centre.region

W, E, S, N, H = -2.5, 2.5, -2.0, 2.2, 2.45
T = 0.1
DADO = 0.9
WIN = (0.5, 1.8, 0.95, 2.05)               # the window: x from, to, sill, head
DOOR = (-2.025, -1.175, 2.05)              # the door from the corridor: x from (its hinge), to, height
STORE = (-0.925, -0.175, 1.98)             # the store's door: y from (its hinge), to, height
TABLE = (0.12, 0.18, 0.46)
KEYS = (2.9, -0.55, 0.622)

# Names the game looks for; everything else gets the set's ending.
KEEP = ("MARK_", "CLOCKC_", "DOOR_Store", "DOOR_Centre", "PROP_Tangerines", "PROP_Recorder", "GLOW_Recorder", "PROP_Papers", "PROP_Carbon",
        "PROP_FileDoyun", "PROP_FileDad", "PROP_Cards", "PROP_Keys", "PROP_CentrePhone", "CentrePhone_Screen", "VOICE_ScreenC")
NAMED = set(KEEP[2:])


def b(name, size, pos, mat, parent, rot=(0, 0, 0), bev=0.004, segs=1):
    return box(name, size, pos, mat, parent, rot=rot, bev=bev, segs=segs)


def cyl(name, r, h, pos, mat, parent, rot=(0, 0, 0), verts=12, anchor="bottom", bev=0.0):
    return cylinder(name, r, h, pos, mat, parent, rot=rot, verts=verts, anchor=anchor, bev=bev, segs=1)


def facing(name, parent, pos, toward):
    """A group whose local -Y looks south, north, east or west."""
    return group(name, parent, pos, (0, 0, {"south": 0, "north": 180, "east": 90, "west": -90}[toward]))


def sign(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_CtrSigns"):
    """A print from the room's atlas, `w` metres wide, facing local -Y."""
    return card(name, parent, w, w / atlas_centre.aspect(key), pos, rot, mat, A(key))


def lying(name, parent, key, w, pos, turn=0, mat="M_St_CtrSigns"):
    """The same lying face up, its top toward +Y when `turn` is 0."""
    p = plane(name, w, w / atlas_centre.aspect(key), pos, mat, parent, rot=(0, 0, turn))
    uv_job(p, "planar_local", rect=A(key))
    return p


def framed(name, parent, key, w, pos, board="M_Wood_Dark", rim=0.025, depth=0.022):
    """A framed print: pos is the middle of its back, on a wall that local -Y looks away from."""
    h = w / atlas_centre.aspect(key)
    x, y, z = pos
    b(name + "_Back", (w, depth - 0.006, h), (x, y - (depth - 0.006) / 2, z), board, parent, bev=0)
    sign(name + "_Print", parent, key, w, (x, y - depth + 0.002, z))
    join(name + "_Frame", [b(name + "_R%d" % i, size, (x + dx, y - depth / 2 - 0.002, z + dz), board, parent, bev=0.005)
                           for i, (size, dx, dz) in enumerate((((w + 2 * rim, depth, rim), 0, h / 2 + rim / 2), ((w + 2 * rim, depth, rim), 0, -h / 2 - rim / 2),
                                                               ((rim, depth, h), -w / 2 - rim / 2, 0), ((rim, depth, h), w / 2 + rim / 2, 0)))])


def ribbon(name, parent, path, x0, x1, mat, wave=0.008, seed=0, thick=0.012):
    """A cloth laid along a path of (y, z), from x0 to x1: its folds, and its picture repeating every 62 cm."""
    import bmesh
    rnd = random.Random(seed)
    pts = []
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        for k in range(4):
            pts.append((y0 + (y1 - y0) * k / 4, z0 + (z1 - z0) * k / 4))
    pts.append(path[-1])
    nx = 16
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    grid, run, dist = [], [], 0.0
    phase = rnd.uniform(0, 6.3)
    for j, (y, z) in enumerate(pts):
        if j:
            dist += math.hypot(y - pts[j - 1][0], z - pts[j - 1][1])
        run.append(dist)
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = x0 + (x1 - x0) * u + 0.012 * math.sin(j * 0.5 + phase)
            row.append(bm.verts.new((x, y + wave * math.sin(u * 13 + j * 0.4 + phase), z + wave * 0.6 * math.sin(u * 9 + phase))))
        grid.append(row)
    for j in range(len(pts) - 1):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for loop, (a, c) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (a / nx * (x1 - x0) * 1.6, run[c] * 1.6)
    ob = mesh_object(name, bm, mat, parent, (0, 0, 0), (0, 0, 0))
    if thick:                               # a sheet of paper has none: its material shows both sides
        solidify(ob, thick, offset=0.0)
    return smooth(ob, 180)


# ---------------------------------------------------------------- the shell

def shell(root):
    g = group("Shell", root)
    st.surface("Floor", (E - W, N - S, 0.1), (0, (N + S) / 2, -0.05), "M_St_CtrWood", g, 1.6)
    b("Ceiling", (E - W + 0.2, N - S + 0.2, 0.08), (0, (N + S) / 2, H + 0.04), "M_St_CtrCeiling", g, bev=0)
    door = (DOOR[0], DOOR[1], 0, DOOR[2])
    win = WIN
    store = (STORE[0], STORE[1], 0, STORE[2])
    for name, axis, fixed, lo, hi, holes in (("N", "x", N + T / 2, W - T, E + T, [win]), ("S", "x", S - T / 2, W - T, E + T, [door]),
                                             ("W", "y", W - T / 2, S, N, []), ("E", "y", E + T / 2, S, N, [store])):
        st.walls("Wall%s_Low" % name, g, axis, fixed, lo, hi, 0, DADO, "M_St_CtrPanel", holes, T, 1.0)
        st.walls("Wall%s_Up" % name, g, axis, fixed, lo, hi, DADO, H, "M_St_CtrWall", holes, T, 0.5)
    # The panelling's battens, rail and skirting, and a cornice; broken at the doors.
    runs = (("N", (W, E), lambda t, off: (t, N - off), False), ("S1", (W, DOOR[0] - 0.05), lambda t, off: (t, S + off), False),
            ("S2", (DOOR[1] + 0.05, E), lambda t, off: (t, S + off), False), ("W", (S, N), lambda t, off: (W + off, t), True),
            ("E1", (S, STORE[0] - 0.05), lambda t, off: (E - off, t), True), ("E2", (STORE[1] + 0.05, N), lambda t, off: (E - off, t), True))
    parts = []
    for name, (lo, hi), at, side in runs:
        n = hi - lo

        def strip(nm, depth, height, z, mat):
            x, y = at((lo + hi) / 2, depth / 2)
            return b(nm, (depth, n, height) if side else (n, depth, height), (x, y, z), mat, g, bev=0.004)
        parts.append(strip("Rail_" + name, 0.032, 0.05, DADO, "M_St_CtrPanelDark"))
        parts.append(strip("Skirt_" + name, 0.02, 0.09, 0.045, "M_St_CtrPanelDark"))
        strip("Cornice_" + name, 0.03, 0.05, H - 0.025, "M_St_CtrTrim")
        for i in range(int(n / 0.32) + 1):
            t = lo + 0.06 + i * 0.32
            if t > hi - 0.04:
                break
            x, y = at(t, 0.005)
            parts.append(b("Batten_%s%d" % (name, i), (0.01, 0.035, DADO - 0.09) if side else (0.035, 0.01, DADO - 0.09), (x, y, 0.09 + (DADO - 0.09) / 2),
                           "M_St_CtrPanel", g, bev=0.003))
    join("Panelling", parts)
    # The round ceiling lamp, off: at this hour only the two standing lamps are lit.
    lathe("CeilLamp", [(0, -0.07), (0.17, -0.045), (0.21, -0.012), (0.215, 0), (0, 0)], (0.1, 0.2, H), "M_LampDiffuser", g, segs=28)


# ---------------------------------------------------------------- the north wall: window, clock, certificate

def north_wall(root):
    g = group("NorthSide", root)
    x0, x1, z0, z1 = WIN
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    frame = [b("Win_L", (0.05, 0.09, h), (x0 + 0.025, N + 0.04, cz), "M_PVC", g), b("Win_R", (0.05, 0.09, h), (x1 - 0.025, N + 0.04, cz), "M_PVC", g),
             b("Win_T", (w, 0.09, 0.05), (cx, N + 0.04, z1 - 0.025), "M_PVC", g), b("Win_B", (w, 0.09, 0.05), (cx, N + 0.04, z0 + 0.025), "M_PVC", g),
             b("Win_M", (0.045, 0.05, h), (cx, N + 0.05, cz), "M_PVC", g)]
    join("Win_Frame", frame)
    b("Win_Sill", (w + 0.16, 0.15, 0.035), (cx, N - 0.04, z0 - 0.018), "M_Wood_Light", g, bev=0.008)
    join("Win_Casing", [b("Win_CaseL", (0.06, 0.02, h + 0.06), (x0 - 0.03, N - 0.01, cz + 0.03), "M_Wood_Light", g),
                        b("Win_CaseR", (0.06, 0.02, h + 0.06), (x1 + 0.03, N - 0.01, cz + 0.03), "M_Wood_Light", g),
                        b("Win_CaseT", (w + 0.12, 0.022, 0.06), (cx, N - 0.011, z1 + 0.03), "M_Wood_Light", g)])
    view = plane("Win_View", 2.4, 1.8, (cx, N + 0.34, 1.46), "M_St_CtrStreet", g, rot=(90, 0, 0))
    uv_job(view, "planar_local", rect=(0, 0, 1, 1))
    # The roller blind, drawn half way.
    cyl("Blind_Roll", 0.035, w + 0.06, (x0 - 0.03, N - 0.055, z1 + 0.025), "M_St_CtrSeat", g, rot=(0, 90, 0), verts=14)
    b("Blind_Cloth", (w - 0.04, 0.006, 0.46), (cx, N - 0.035, z1 - 0.215), "M_Fabric_Cream", g, bev=0.001)
    b("Blind_Bar", (w - 0.02, 0.022, 0.03), (cx, N - 0.035, z1 - 0.455), "M_Wood_Light", g, bev=0.006)
    cable("Blind_Cord", [(x1 - 0.12, N - 0.05, z1 - 0.47), (x1 - 0.12, N - 0.052, z1 - 0.62)], 0.0025, "M_Paper_White", g, res=2, bevel_res=0)
    sphere("Blind_Pull", 0.014, (x1 - 0.12, N - 0.052, z1 - 0.63), "M_Wood_Light", g, seg=10, rings=6)
    # On the sill: a little cactus and a jar of folded paper stars.
    lathe("Sill_Pot", [(0, 0), (0.035, 0), (0.048, 0.07), (0.04, 0.07), (0, 0.062)], (x0 + 0.16, N - 0.05, z0), "M_Terracotta", g, segs=16)
    sphere("Sill_Cactus", 0.036, (x0 + 0.16, N - 0.05, z0 + 0.095), "M_St_CtrLeaf", g, seg=12, rings=8, scale=(1, 1, 1.35))
    sphere("Sill_Flower", 0.012, (x0 + 0.165, N - 0.055, z0 + 0.145), "M_Flower_Pink", g, seg=8, rings=5)
    lathe("Sill_Jar", [(0, 0), (0.04, 0), (0.046, 0.02), (0.046, 0.085), (0.03, 0.1), (0.032, 0.115), (0, 0.117)], (x1 - 0.18, N - 0.05, z0), "M_Glass_Bottle", g, segs=16)
    # The radiator under the window.
    rad = [b("Rad_Fin%d" % i, (0.06, 0.08, 0.52), (x0 + 0.17 + i * 0.075, N - 0.075, 0.45), "M_Paint_Ivory", g, bev=0.022, segs=2) for i in range(14)]
    rad += [cyl("Rad_Pipe%d" % i, 0.018, 1.06, (x0 + 0.13, N - 0.075, z), "M_Paint_Ivory", g, rot=(0, 90, 0), verts=10) for i, z in enumerate((0.23, 0.66))]
    join("Radiator", rad)
    cyl("Rad_Valve", 0.028, 0.06, (x0 + 0.1, N - 0.075, 0.2), "M_Gold", g)
    # The clock, beside and above her head as the client sees it.
    st.turning_clock("CLOCKC", "Clock_ce", g, (-0.35, N - 0.001, 1.92), 0.17, second=True)
    # The certificate.
    framed("Cert", g, "cert", 0.42, (-1.25, N, 1.55), board="M_St_CtrTable", rim=0.028)
    sphere("Cert_Nail", 0.008, (-1.25, N - 0.008, 1.79), "M_Metal_Chrome", g, seg=8, rings=5)
    # A stitched sampler and two thank-you cards, right of the window.
    framed("Sampler", g, "allright", 0.34, (2.15, N, 1.55), board="M_Wood_Light")
    for i, (key, x, z, spin) in enumerate((("note1", 2.08, 1.22, -4), ("note2", 2.27, 1.1, 5))):
        sign("Card%d" % i, g, key, 0.15, (x, N - 0.004 - i * 0.002, z), (0, spin, 0))
        b("Card%d_Tape" % i, (0.05, 0.002, 0.018), (x, N - 0.009, z + 0.048), "M_Tape", g, rot=(0, spin, 0), bev=0)


# ---------------------------------------------------------------- the two chairs, the table, the rug

def armchair(name, root, pos, yaw, seat, depth, arm, back, lean):
    """An armchair whose seat faces local -Y: inside 0.52 between the arms, `depth` deep, its cushion's top at `seat`."""
    g = group(name, root, pos, (0, 0, yaw))
    half = depth / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl("%s_Leg%d%d" % (name, sx, sy), 0.022, 0.09, (sx * 0.31, sy * (half - 0.03) + 0.03, 0), "M_Wood_Dark", g, verts=10)
    b(name + "_Base", (0.74, depth + 0.1, seat - 0.15), (0, 0.05, 0.08 + (seat - 0.15) / 2), "M_St_CtrChair", g, bev=0.035, segs=3)
    b(name + "_Cushion", (0.515, depth - 0.005, 0.13), (0, -0.003, seat - 0.065), "M_St_CtrSeat", g, bev=0.055, segs=4)
    for sx in (-1, 1):
        b("%s_Arm%d" % (name, sx), (0.11, depth + 0.07, arm - 0.13), (sx * 0.322, 0.035, 0.085 + (arm - 0.13) / 2), "M_St_CtrChair", g, bev=0.03, segs=3)
        cyl("%s_Roll%d" % (name, sx), 0.068, depth + 0.1, (sx * 0.33, -half - 0.015, arm - 0.068), "M_St_CtrChair", g, rot=(-90, 0, 0), verts=18, bev=0.025)
        sphere("%s_Stud%d" % (name, sx), 0.018, (sx * 0.33, -half - 0.018, arm - 0.068), "M_Wood_Dark", g, seg=10, rings=6, scale=(1, 0.5, 1))
    rise = back - seat + 0.05
    a = math.radians(lean)
    centre = (0, half + 0.085 + math.sin(a) * rise / 2, seat - 0.05 + math.cos(a) * rise / 2)
    b(name + "_Back", (0.72, 0.16, rise), centre, "M_St_CtrChair", g, rot=(-lean, 0, 0), bev=0.07, segs=4)
    b(name + "_BackPad", (0.5, 0.07, rise - 0.16), (0, centre[1] - 0.075, centre[2] + 0.025), "M_St_CtrSeat", g, rot=(-lean, 0, 0), bev=0.033, segs=4)
    sphere(name + "_Button", 0.018, (0, centre[1] - 0.112, centre[2] + 0.07), "M_St_CtrChair", g, seg=10, rings=6, scale=(1, 0.5, 1))
    return g


def chairs(root):
    # The client's: low, deep and soft, facing north.
    client = armchair("ClientChair", root, (0.0, -0.75, 0), 180, 0.37, 0.54, 0.6, 0.94, 13)
    # Hers: the same make, higher and straighter, facing south.
    armchair("HerChair", root, (0.25, 1.15, 0), 0, 0.46, 0.5, 0.66, 1.06, 4)
    # The knitted blanket, thrown over the back and one side of the client's.
    path = [(0.28, 0.65), (0.315, 0.83), (0.365, 0.96), (0.46, 1.0), (0.545, 0.955), (0.565, 0.8), (0.545, 0.58), (0.53, 0.3)]
    ribbon("Blanket", client, path, -0.35, 0.1, "M_St_CtrKnit", wave=0.007, seed=3, thick=0.014)
    for i in range(12):
        x = -0.33 + i * 0.037
        cable("Fringe%d" % i, [(x, 0.53, 0.3), (x + 0.006, 0.535, 0.23)], 0.006, ("M_St_CtrScarf", "M_St_CtrSheet")[i % 2], client, res=2, bevel_res=0)


def table(root):
    g = group("TableSet", root)
    x, y, z = TABLE
    lathe("Table_Top", [(0, z - 0.035), (0.4, z - 0.035), (0.42, z - 0.018), (0.41, z), (0, z)], (x, y, 0), "M_St_CtrTable", g, segs=48, angle=35)
    legs = [cyl("Table_Leg%d" % i, 0.022, z - 0.03, (x + math.cos(i * 2.09 + 0.5) * 0.24, y + math.sin(i * 2.09 + 0.5) * 0.24, 0), "M_St_CtrTable", g, verts=10)
            for i in range(3)]
    join("Table_Legs", legs)
    lathe("Table_Lower", [(0, 0.17), (0.27, 0.17), (0.27, 0.19), (0, 0.19)], (x, y, 0), "M_St_CtrTable", g, segs=32, angle=35)
    for i, (m, dz) in enumerate((("M_Cover_Blue", 0.0), ("M_Cover_Yellow", 0.022), ("M_Cover_Red", 0.042))):
        b("Mag%d" % i, (0.2, 0.27, 0.018), (x + 0.02 * i, y - 0.01 * i, 0.2 + dz), m, g, rot=(0, 0, 12 * i - 8), bev=0.002)
    # Tangerines: seven in a shallow bowl.
    t = group("PROP_Tangerines", root, (x - 0.235, y + 0.11, z))
    lathe("Tang_Bowl", [(0, 0), (0.07, 0), (0.08, 0.01), (0.128, 0.045), (0.12, 0.049), (0.075, 0.016), (0, 0.014)], (0, 0, 0), "M_Ceramic_Blue", t, segs=30, angle=40)
    for i, (dx, dy, dz) in enumerate(((-0.062, -0.018, 0.048), (0.0, -0.062, 0.048), (0.062, -0.016, 0.048), (0.038, 0.056, 0.048), (-0.036, 0.056, 0.048),
                                      (-0.004, 0.002, 0.052), (0.005, 0.004, 0.105))):
        sphere("Tang%d" % i, 0.034, (dx, dy, dz), "M_St_CtrTangerine", t, seg=14, rings=9, scale=(1, 1, 0.86))
        cyl("Tang_Stalk%d" % i, 0.006, 0.006, (dx, dy, dz + 0.027), "M_St_CtrLeaf", t, verts=7)
    # Tissues.
    tx, ty = x - 0.05, y + 0.285
    b("Tissue_Box", (0.21, 0.115, 0.07), (tx, ty, z + 0.035), "M_Fabric_Cream", g, rot=(0, 0, -6), bev=0.012, segs=2)
    b("Tissue_Band", (0.212, 0.117, 0.018), (tx, ty, z + 0.03), "M_St_CtrPanel", g, rot=(0, 0, -6), bev=0.002)
    b("Tissue_Slot", (0.11, 0.03, 0.002), (tx, ty, z + 0.0708), "M_St_CtrDark", g, rot=(0, 0, -6), bev=0)
    ribbon("Tissue_A", g, [(ty - 0.004, z + 0.068), (ty + 0.006, z + 0.1), (ty - 0.022, z + 0.115)], tx - 0.045, tx + 0.04, "M_St_CtrSheet", wave=0.007, seed=4, thick=0)
    ribbon("Tissue_B", g, [(ty + 0.004, z + 0.068), (ty + 0.012, z + 0.09), (ty + 0.034, z + 0.097)], tx - 0.035, tx + 0.045, "M_St_CtrSheet", wave=0.006, seed=9, thick=0)
    # The tea.
    cup = group("Cup", g, (x - 0.29, y - 0.09, z), (0, 0, 190))
    lathe("Saucer", [(0, 0), (0.05, 0), (0.075, 0.012), (0.07, 0.015), (0.045, 0.007), (0, 0.007)], (0, 0, 0), "M_Ceramic_White", cup, segs=28)
    lathe("Cup_Body", [(0, 0.008), (0.028, 0.008), (0.042, 0.062), (0.038, 0.064), (0.028, 0.02), (0, 0.018)], (0, 0, 0), "M_Ceramic_White", cup, segs=24)
    lathe("Cup_Tea", [(0, 0.048), (0.035, 0.048), (0.035, 0.05), (0, 0.05)], (0, 0, 0), "M_Tea", cup, segs=20)
    cable("Cup_Handle", [(0.038, 0, 0.052), (0.062, 0, 0.05), (0.06, 0, 0.028), (0.034, 0, 0.024)], 0.005, "M_Ceramic_White", cup, res=4, bevel_res=1)
    # The recorder.
    r = group("PROP_Recorder", root, (x - 0.035, y + 0.125, z), (0, 0, 28))
    b("Rec_Body", (0.115, 0.042, 0.014), (0, 0, 0.007), "M_St_CtrSilver", r, bev=0.006, segs=3)
    b("Rec_Face", (0.07, 0.034, 0.002), (-0.016, 0, 0.0148), "M_St_CtrDark", r, bev=0)
    b("Rec_Window", (0.032, 0.022, 0.001), (-0.022, 0, 0.0162), "M_LampDiffuser", r, bev=0)
    join("Rec_Mic", [b("Rec_Slit%d" % i, (0.003, 0.028, 0.002), (0.028 + i * 0.007, 0, 0.0145), "M_St_CtrDark", r, bev=0) for i in range(4)])
    sphere("GLOW_Recorder", 0.0055, (0.006, 0.008, 0.0163), "M_St_CtrRed", r, seg=10, rings=6, scale=(1, 1, 0.5))
    cyl("Rec_Button", 0.005, 0.003, (0.006, -0.008, 0.0155), "M_Plastic_Red", r, verts=10)
    # The pen.
    pen = group("Pen", g, (x - 0.19, y - 0.21, z + 0.006), (0, 0, 8))
    cyl("Pen_Body", 0.0055, 0.13, (0, -0.065, 0), "M_Cover_Blue", pen, rot=(-90, 0, 0), verts=10)
    cyl("Pen_Tip", 0.003, 0.016, (0, 0.065, 0), "M_St_CtrSilver", pen, rot=(-90, 0, 0), verts=8)
    b("Pen_Clip", (0.003, 0.045, 0.003), (0, -0.04, 0.0068), "M_St_CtrSilver", pen, bev=0)
    papers(root)


def papers(root):
    x, y, z = TABLE
    w = 0.21
    h = w / atlas_centre.aspect("consent")
    p = group("PROP_Papers", root, (x - 0.055, y - 0.18, z))
    # Each sheet under the top one sticks out by three more centimetres, its heading clear.
    for i, key in enumerate(("statement", "promise", "consent")):
        up = (2 - i) * 0.031
        b("Paper_%s_Edge" % key, (w, h, 0.001), (0, up, 0.001 + i * 0.0036), "M_St_CtrSheet", p, bev=0)
        lying("Paper_%s" % key, p, key, w, (0, up, 0.0016 + i * 0.0036 + 0.0006))
    b("Clip", (0.018, 0.05, 0.004), (-w / 2 + 0.018, h / 2 - 0.004, 0.012), "M_St_CtrSilver", p, bev=0.0015)
    # The carbon copy, beside them: the consent form turned back over its top edge, and what was under it.
    c = group("PROP_Carbon", root, (x + 0.17, y - 0.17, z))
    b("Lease_Edge", (w, h, 0.001), (0, 0, 0.0012), "M_St_CtrSheet", c, bev=0)
    lying("Lease_Sheet", c, "lease", w, (0, 0, 0.0025))
    lift = group("Lifted", c, (0, h / 2 + 0.002, 0.006), (-169, 0, 0))
    # In the lifted sheet's own frame it still runs toward -Y from its top edge, face up.
    lying("Lifted_Face", lift, "consent", w, (0, -h / 2, 0.0016))
    back = plane("Lifted_Back", w, h, (0, -h / 2, -0.0016), "M_St_CtrCarbon", lift, rot=(180, 0, 0))
    back.name = "Lifted_Back"


def rug(root):
    disc = cyl("Rug", 1.25, 0.008, (0.1, 0.2, 0.0), "M_St_CtrRug", root, verts=72)
    uv_job(disc, "planar", axis="Z", rect=(0, 0, 1, 1))


# ---------------------------------------------------------------- the west wall: the files

def box_file(name, parent, y, z, thick, mat, key, label_w=0.056):
    """A box file standing on a shelf, its back toward +X (into the room)."""
    g = group(name, parent, (-2.22, y, z))
    b(name + "_Box", (0.25, thick - 0.006, 0.31), (-0.125, 0, 0.155), mat, g, bev=0.006, segs=2)
    face = facing(name + "_Face", g, (0.0015, 0, 0), "east")
    sign(name + "_Label", face, key, min(label_w, thick - 0.016), (0, 0, 0.18))
    lathe(name + "_Ring", [(0.009, 0), (0.016, 0), (0.016, 0.004), (0.009, 0.004)], (0.0005, 0, 0.055), "M_St_CtrSilver", g, rot=(0, 90, 0), segs=12)
    return g


def shelf(root):
    g = group("Shelf", root)
    y0, y1, back, front = 0.1, 2.0, W, -2.19
    mid, deep = (back + front) / 2, front - back
    frame = [b("Shelf_Side%d" % i, (deep, 0.035, 2.0), (mid, y, 1.0), "M_Wood_Light", g) for i, y in enumerate((y0, y1))]
    frame.append(b("Shelf_Mid", (deep, 0.025, 0.66), (mid, 1.05, 0.33), "M_Wood_Light", g))
    for i, z in enumerate((0.06, 0.66, 0.925, 1.325, 1.73, 1.985)):
        frame.append(b("Shelf_Board%d" % i, (deep, y1 - y0, 0.03), (mid, (y0 + y1) / 2, z), "M_Wood_Light", g))
    frame.append(b("Shelf_Back", (0.012, y1 - y0, 1.96), (back + 0.006, (y0 + y1) / 2, 1.0), "M_Wood_Dark", g, bev=0))
    join("Shelf_Frame", frame)
    # Doors below.
    for i, (a, c) in enumerate(((y0, 0.575), (0.575, 1.05), (1.05, 1.525), (1.525, y1))):
        b("Shelf_Door%d" % i, (0.018, c - a - 0.025, 0.56), (front - 0.008, (a + c) / 2, 0.36), "M_Wood_Light", g, bev=0.008)
        sphere("Shelf_Knob%d" % i, 0.016, (front + 0.012, c - 0.06 if i % 2 == 0 else a + 0.06, 0.42), "M_Wood_Dark", g, seg=10, rings=6)
    # Two rows of box files. (y, thickness, key, colour) for the named ones; plain ones fill the rest.
    mats = ("M_St_CtrFileOchre", "M_St_CtrFileTeal", "M_St_CtrFileBrick", "M_St_CtrFileBlue")
    rnd = random.Random(12)
    rows = ((0.94, {2: "baek", 5: "lee", 7: "jeong", 10: "room305", 13: "kang", 16: "plain"}, 21),
            (1.34, {4: "shin", 6: "oh", 10: "jeongsu", 11: "doyun"}, 14))
    for row, (z, named, count) in enumerate(rows):
        y = 0.13
        i = 0
        while i < count and y < 1.9:
            key = named.get(i, "plain")
            thick = 0.125 if key == "doyun" else 0.082 if key != "plain" else rnd.uniform(0.062, 0.078)
            mat = "M_St_CtrFileFaded" if key == "jeongsu" else "M_St_CtrFileBrick" if key == "doyun" else mats[(i + row) % 4]
            name = {"doyun": "PROP_FileDoyun", "jeongsu": "PROP_FileDad"}.get(key, "File%d_%d" % (row, i))
            box_file(name, root if name.startswith("PROP_") else g, y + thick / 2, z + 0.001, thick, mat, "spine_" + key, 0.085 if key == "doyun" else 0.062)
            y += thick + 0.002
            i += 1
    # After the upper row: a leaning file and the mountain.
    b("File_Lean", (0.25, 0.065, 0.31), (-2.345, 1.38, 1.34 + 0.151), "M_St_CtrFileTeal", g, rot=(14, 0, 0), bev=0.006)
    photo = facing("Mountain", g, (-2.3, 1.68, 1.341), "east")
    framed("Mountain_Photo", photo, "mountain", 0.28, (0, 0, 0.13), board="M_Wood_Dark")
    lathe("Shelf_Vase", [(0, 0), (0.04, 0), (0.06, 0.05), (0.025, 0.13), (0.032, 0.15), (0, 0.14)], (-2.32, 1.92, 1.34), "M_Ceramic_Blue", g, segs=18)
    # The top: folders, a small plant, a carton.
    for i in range(4):
        b("Top_Book%d" % i, (0.22, 0.3, 0.032), (-2.34, 0.45, 1.762 + i * 0.033), mats[i], g, rot=(0, 0, 5 * i - 8), bev=0.005)
    b("Top_Carton", (0.26, 0.34, 0.19), (-2.34, 1.55, 1.84), "M_Kraft", g, rot=(0, 0, 4), bev=0.006)
    # The memory cards: small cases with dates, and a drawer pulled out.
    cases = []
    for i in range(13):
        yy = 0.19 + i * 0.138
        if 4 <= i <= 5:
            continue
        cases.append(b("Case%d" % i, (0.24, 0.124, 0.115), (-2.34, yy, 0.734), "M_Plastic_Gray" if i % 2 else "M_Paper_Envelope", g, bev=0.006))
        face = facing("Case%d_Face" % i, g, (-2.2185, yy, 0.75), "east")
        sign("Case%d_Label" % i, face, "card%d" % (i % atlas_centre.CARDS), 0.084, (0, 0, 0))
        sphere("Case%d_Knob" % i, 0.008, (-2.214, yy, 0.702), "M_St_CtrSilver", g, seg=8, rings=5)
    drawer = group("PROP_Cards", root, (-2.19, 0.811, 0.682))
    b("Draw_Floor", (0.3, 0.245, 0.012), (-0.03, 0, 0.006), "M_Wood_Dark", drawer)
    for s in (-1, 1):
        b("Draw_Side%d" % s, (0.3, 0.012, 0.055), (-0.03, s * 0.117, 0.035), "M_Wood_Dark", drawer)
    b("Draw_Front", (0.018, 0.255, 0.085), (0.125, 0, 0.042), "M_Wood_Light", drawer, bev=0.006)
    front_face = facing("Draw_Face", drawer, (0.1355, 0, 0.048), "east")
    sign("Draw_Label", front_face, "card7", 0.09, (0, 0, 0))
    rnd = random.Random(5)
    for i in range(3):
        for j in range(6):
            yy, xx = -0.075 + i * 0.075, -0.13 + j * 0.043
            b("Mem%d_%d" % (i, j), (0.009, 0.032, 0.05), (xx, yy, 0.034), "M_St_CtrDark" if (i + j) % 3 else "M_Cover_Blue", drawer, rot=(0, rnd.uniform(4, 16), 0), bev=0.002)
            b("Mem%d_%d_Tag" % (i, j), (0.002, 0.024, 0.014), (xx + 0.008, yy, 0.048), "M_Paper_White", drawer, rot=(0, 10, 0), bev=0)


def cabinet(root):
    g = group("Corner_SW", root)
    y = -0.68
    b("Cab_Body", (0.4, 0.46, 1.02), (-2.28, y, 0.51), "M_Metal_Gray", g, bev=0.012)
    for i in range(3):
        z = 0.2 + i * 0.32
        b("Cab_Drawer%d" % i, (0.015, 0.42, 0.29), (-2.074, y, z), "M_Metal_Gray", g, bev=0.007)
        b("Cab_Pull%d" % i, (0.018, 0.14, 0.022), (-2.06, y, z + 0.06), "M_Metal_Chrome", g, bev=0.005)
        b("Cab_Label%d" % i, (0.004, 0.09, 0.035), (-2.064, y, z - 0.02), "M_Paper_White", g, bev=0)
    b("Tray", (0.34, 0.42, 0.018), (-2.28, y - 0.01, 1.03), "M_Wood_Light", g, bev=0.006)
    k = group("Kettle", g, (-2.3, y - 0.09, 1.039))
    lathe("Kettle_Body", [(0, 0), (0.075, 0), (0.082, 0.02), (0.07, 0.15), (0.05, 0.175), (0, 0.18)], (0, 0, 0), "M_St_CtrSilver", k, segs=24)
    sphere("Kettle_Knob", 0.016, (0, 0, 0.19), "M_Plastic_Black", k, seg=10, rings=6)
    cable("Kettle_Handle", [(0, -0.065, 0.14), (0, -0.12, 0.13), (0, -0.115, 0.05), (0, -0.075, 0.03)], 0.011, "M_Plastic_Black", k, res=5)
    cable("Kettle_Spout", [(0, 0.065, 0.09), (0, 0.105, 0.12), (0, 0.118, 0.165)], 0.012, "M_St_CtrSilver", k, res=5)
    for i, (dx, dy) in enumerate(((0.07, 0.06), (-0.02, 0.12))):
        lathe("Clean_Cup%d" % i, [(0, 0), (0.03, 0), (0.036, 0.075), (0.032, 0.076), (0.027, 0.012), (0, 0.01)], (-2.28 + dx, y + dy, 1.039), "M_Ceramic_White", g, segs=20)
    b("Tea_Box", (0.07, 0.1, 0.07), (-2.38, y + 0.13, 1.074), "M_Cover_Yellow", g, rot=(0, 0, 8), bev=0.006)
    plant(g, "Plant_Cab", (-2.36, -0.17, 0.0), 0.14, 0.42, 20, 0.13, 6)
    plant(g, "Plant_Corner", (-2.3, -1.72, 0.0), 0.15, 0.34, 26, 0.15, 9)


def plant(root, name, pos, r, pot_h, count, leaf, seed):
    rnd = random.Random(seed)
    g = group(name, root, pos)
    lathe(name + "_Pot", [(0, 0), (r * 0.72, 0), (r * 0.95, pot_h - 0.03), (r, pot_h), (r * 0.86, pot_h), (0, pot_h - 0.02)], (0, 0, 0), "M_Terracotta", g, segs=20)
    leaves, stems = [], []
    for i in range(count):
        a, z = i * 2.4 + rnd.uniform(-0.3, 0.3), pot_h + 0.06 + (i / count) * 0.5
        d = rnd.uniform(0.04, r * 0.8)
        tip = (math.cos(a) * d, math.sin(a) * d, z)
        stems.append(cable("%s_Stem%d" % (name, i), [(0, 0, pot_h - 0.03), (tip[0] * 0.4, tip[1] * 0.4, (z + pot_h) / 2), tip], 0.0035, "M_PlantStem", g, res=3, bevel_res=0))
        leaves.append(sphere("%s_Leaf%d" % (name, i), leaf / 2, tip, "M_St_CtrLeaf", g, rot=(rnd.uniform(-25, 25), rnd.uniform(-30, 10), math.degrees(a)),
                             seg=8, rings=5, scale=(1.15, 0.68, 0.1)))
    join(name + "_Leaves", leaves)
    join(name + "_Stems", stems)


# ---------------------------------------------------------------- the east wall: her desk, the store

def desk(root):
    g = group("DeskSide", root)
    x, y, z = 2.1, 1.15, 0.74
    b("Desk_Top", (0.55, 1.1, 0.032), (x, y, z - 0.016), "M_St_CtrTable", g, bev=0.008)
    frame = [b("Desk_Leg%d%d" % (i, j), (0.045, 0.045, z - 0.03), (x + i * 0.23, y + j * 0.5, (z - 0.03) / 2), "M_St_CtrTable", g) for i in (-1, 1) for j in (-1, 1)]
    frame.append(b("Desk_Modesty", (0.018, 0.98, 0.3), (x + 0.24, y, 0.54), "M_St_CtrTable", g))
    join("Desk_Frame", frame)
    b("Desk_Drawers", (0.46, 0.32, 0.26), (x, y + 0.33, 0.575), "M_St_CtrTable", g, bev=0.006)
    for i, zz in enumerate((0.51, 0.64)):
        b("Desk_Pull%d" % i, (0.018, 0.09, 0.016), (x - 0.238, y + 0.33, zz), "M_Metal_Chrome", g)
    # The laptop, its lid low, its screen to whoever sits or stands west of it.
    lap = group("Laptop", g, (2.16, 1.13, z), (0, 0, -90))           # local +Y is east
    b("Lap_Base", (0.35, 0.24, 0.018), (0, -0.05, 0.009), "M_St_CtrSilver", lap, bev=0.006)
    join("Lap_Keys", [b("Lap_Key%d_%d" % (i, j), (0.018, 0.018, 0.003), (-0.14 + i * 0.0233, -0.06 + j * 0.026, 0.0192), "M_St_CtrDark", lap, bev=0)
                      for i in range(13) for j in range(4)])
    b("Lap_Pad", (0.09, 0.05, 0.002), (0, -0.13, 0.019), "M_Metal_Gray", lap, bev=0)
    lid = group("Lap_Lid", lap, (0, 0.072, 0.022), (-2, 0, 0))
    b("Lap_Shell", (0.35, 0.012, 0.232), (0, 0.006, 0.116), "M_St_CtrSilver", lid, bev=0.005)
    b("Lap_Bezel", (0.336, 0.002, 0.216), (0, -0.0005, 0.118), "M_St_CtrDark", lid, bev=0)
    screen = card("VOICE_ScreenC", lid, 0.322, 0.322 / atlas_centre.aspect("laptop"), (0, -0.0048, 0.119), (0, 0, 0), "M_St_CtrScreen", A("laptop"))
    screen.name = "VOICE_ScreenC"
    # Her phone, face up, ringing without a sound.
    ph = group("PROP_CentrePhone", root, (1.965, 0.82, z), (0, 0, -78))
    b("Phone_Body", (0.08, 0.162, 0.009), (0, 0, 0.0045), "M_Plastic_Black", ph, bev=0.004, segs=2)
    scr = lying("CentrePhone_Screen", ph, "phone", 0.072, (0, 0, 0.0124), mat="M_St_CtrScreen")
    scr.name = "CentrePhone_Screen"
    # The lamp at the north end.
    lamp = group("DeskLamp", g, (2.22, 1.6, z))
    lathe("DL_Foot", [(0, 0), (0.08, 0), (0.07, 0.022), (0, 0.028)], (0, 0, 0), "M_Gold", lamp, segs=24)
    cable("DL_Neck", [(0, 0, 0.02), (0.02, 0.0, 0.24), (-0.04, -0.05, 0.36), (-0.12, -0.12, 0.34)], 0.009, "M_Gold", lamp, res=8)
    lathe("DL_Shade", [(0.095, -0.07), (0.075, -0.02), (0.03, 0.02), (0, 0.025), (0, 0.012), (0.026, 0.008), (0.068, -0.028), (0.085, -0.07)], (-0.13, -0.13, 0.335),
          "M_St_CtrFileTeal", lamp, segs=24, angle=45)
    sphere("DL_Bulb", 0.032, (-0.13, -0.13, 0.29), "M_St_Lamp", lamp, seg=12, rings=8)
    # The pine sweets, pens, a pad, the charger's cable.
    tin = group("Sweets", g, (1.99, 1.42, z))
    cyl("Tin_Body", 0.062, 0.038, (0, 0, 0), "M_St_CtrFileTeal", tin, verts=28, bev=0.004)
    lid_print = cyl("Tin_Print", 0.056, 0.002, (0, 0, 0.038), "M_St_CtrSigns", tin, verts=28)
    lid_print.rotation_euler.z = math.radians(-90)
    uv_job(lid_print, "planar", axis="Z", rect=A("tin"))
    for i, (dx, dy) in enumerate(((-0.085, 0.01), (-0.07, -0.05))):
        sphere("Sweet%d" % i, 0.014, (dx, dy, 0.009), "M_St_CtrLeaf", tin, seg=8, rings=5, scale=(1.3, 1, 0.7))
    lathe("PenPot", [(0, 0), (0.035, 0), (0.038, 0.09), (0.033, 0.09), (0.03, 0.01), (0, 0.01)], (2.3, 1.42, z), "M_Ceramic_Blue", g, segs=18)
    for i, m in enumerate(("M_Cover_Red", "M_Cover_Blue", "M_Pencil")):
        cyl("Pot_Pen%d" % i, 0.004, 0.13, (2.3 + (i - 1) * 0.012, 1.42, z + 0.03), m, g, rot=((i - 1) * 9, (i - 1) * 7, 0), verts=7)
    b("Notepad", (0.12, 0.17, 0.012), (1.93, 1.17, z + 0.006), "M_Paper_White", g, rot=(0, 0, 11), bev=0.002)
    for i in range(3):
        b("Desk_File%d" % i, (0.23, 0.31, 0.016), (2.22, 0.76, z + 0.009 + i * 0.017), ("M_St_CtrFileOchre", "M_St_CtrFileBlue", "M_Paper_Envelope")[i], g,
          rot=(0, 0, 3 * i - 4), bev=0.003)
    cable("Charger", [(2.04, 0.84, z + 0.005), (2.12, 0.93, z + 0.005), (2.34, 0.9, z + 0.005), (2.39, 0.95, z - 0.06), (2.47, 0.96, 0.3), (2.495, 0.9, 0.3)],
          0.004, "M_Paper_White", g, res=6, bevel_res=1)
    st.socket("Socket_Desk", facing("Socket_Wall", g, (E, 0.88, 0), "west"), 0, 0.3)
    # Her chair, pushed a little out.
    ch = group("OfficeChair", g, (1.62, 1.33, 0), (0, 0, 98))          # it faces local -Y: turned to face east
    b("OC_Seat", (0.4, 0.4, 0.07), (0, 0, 0.45), "M_St_CtrFileBlue", ch, bev=0.028, segs=3)
    b("OC_Back", (0.38, 0.06, 0.32), (0, 0.22, 0.79), "M_St_CtrFileBlue", ch, rot=(-7, 0, 0), bev=0.028, segs=3)
    parts = [b("OC_Spine", (0.06, 0.025, 0.28), (0, 0.225, 0.56), "M_Metal_Black", ch), cyl("OC_Post", 0.025, 0.34, (0, 0, 0.08), "M_Metal_Black", ch)]
    for i in range(5):
        a = i * math.tau / 5
        parts.append(b("OC_Foot%d" % i, (0.22, 0.035, 0.03), (math.cos(a) * 0.11, math.sin(a) * 0.11, 0.075), "M_Metal_Black", ch, rot=(0, 0, math.degrees(a))))
        parts.append(sphere("OC_Wheel%d" % i, 0.028, (math.cos(a) * 0.21, math.sin(a) * 0.21, 0.03), "M_Metal_Black", ch, seg=8, rings=6))
    join("OC_Base", parts)
    # A pin board of thanks over the desk.
    board = facing("Pin_Wall", g, (E, 1.2, 0), "west")
    b("Pin_Cork", (0.62, 0.016, 0.42), (0, -0.008, 1.38), "M_Kraft", board, bev=0.004)
    for i, (key, dx, dz, spin, w) in enumerate((("note1", -0.17, 0.06, -5, 0.2), ("note2", 0.14, -0.06, 4, 0.19), ("mountain", 0.15, 0.1, -2, 0.17), ("leaflet", -0.2, -0.08, 3, 0.09))):
        sign("Pin_Note%d" % i, board, key, w, (dx, -0.0195 - i * 0.0012, 1.38 + dz), (0, spin, 0))
        sphere("Pin_Head%d" % i, 0.008, (dx, -0.027, 1.38 + dz + w / atlas_centre.aspect(key) / 2 - 0.012), ("M_Pin_Red", "M_Pin_Blue", "M_Pin_Yellow")[i % 3], board, seg=8, rings=5)
    # A waste bin with crumpled tissues.
    lathe("Bin", [(0, 0), (0.1, 0), (0.13, 0.28), (0.118, 0.28), (0.092, 0.015), (0, 0.015)], (2.28, 0.36, 0), "M_Plastic_Teal", g, segs=22)
    rnd = random.Random(3)
    for i in range(5):
        sphere("Bin_Tissue%d" % i, 0.045, (2.28 + rnd.uniform(-0.05, 0.05), 0.36 + rnd.uniform(-0.05, 0.05), 0.08 + i * 0.035), "M_Paper_White", g, seg=7, rings=4)


def store(root):
    y0, y1, head = STORE
    g = group("Store", root)
    x0, x1, a, c = E + T, E + T + 1.0, -1.15, 0.05
    st.surface("Store_Floor", (x1 - E, c - a, 0.1), ((E + x1) / 2, (a + c) / 2, -0.05), "M_St_CtrConcrete", g, 1.0)
    b("Store_Back", (0.08, c - a + 0.16, H), (x1 + 0.04, (a + c) / 2, H / 2), "M_St_CtrStoreWall", g, bev=0)
    for i, yy in enumerate((a - 0.04, c + 0.04)):
        b("Store_Side%d" % i, (x1 - x0, 0.08, H), ((x0 + x1) / 2, yy, H / 2), "M_St_CtrStoreWall", g, bev=0)
    b("Store_Ceil", (x1 - x0, c - a, 0.06), ((x0 + x1) / 2, (a + c) / 2, H + 0.03), "M_St_CtrStoreWall", g, bev=0)
    # The frame of its door, in the same green, and the dark line under it.
    join("Store_Frame", [b("SF_L", (0.03, 0.05, head + 0.05), (E - 0.012, y0 - 0.026, (head + 0.05) / 2), "M_St_CtrPanel", g),
                         b("SF_R", (0.03, 0.05, head + 0.05), (E - 0.012, y1 + 0.026, (head + 0.05) / 2), "M_St_CtrPanel", g),
                         b("SF_T", (0.03, y1 - y0, 0.05), (E - 0.012, (y0 + y1) / 2, head + 0.025), "M_St_CtrPanel", g)])
    b("Store_Sill", (0.14, y1 - y0, 0.006), (E + 0.05, (y0 + y1) / 2, 0.003), "M_St_CtrDark", g, bev=0)
    leaf = group("DOOR_Store", root, (E, y0, 0))
    w = y1 - y0
    parts = [b("SD_Leaf", (0.035, w - 0.008, head - 0.034), (0.018, w / 2, 0.028 + (head - 0.034) / 2), "M_St_CtrPanel", leaf, bev=0.003),
             b("SD_Rail", (0.014, w - 0.008, 0.05), (-0.006, w / 2, DADO), "M_St_CtrPanelDark", leaf)]
    parts += [b("SD_Batten%d" % i, (0.008, 0.035, DADO - 0.06), (-0.003, 0.09 + i * 0.19, 0.03 + (DADO - 0.06) / 2), "M_St_CtrPanel", leaf, bev=0.003) for i in range(4)]
    join("StoreDoor_Mesh", parts)
    for s, xx in (("In", -0.018), ("Out", 0.055)):
        sphere("SD_Knob" + s, 0.028, (xx, w - 0.07, 1.0), "M_Gold", leaf, seg=12, rings=8, scale=(0.75, 1, 1))
    # The bare bulb.
    cable("Bulb_Flex", [(3.0, -0.55, H), (3.0, -0.55, 2.08)], 0.005, "M_Cable", g, res=2, bevel_res=1)
    cyl("Bulb_Holder", 0.024, 0.05, (3.0, -0.55, 2.035), "M_Plastic_White", g)
    sphere("Bulb", 0.048, (3.0, -0.55, 2.0), "M_St_Lamp", g, seg=14, rings=9)

    def carton(name, size, pos, turn=0, tape=True):
        cg = group(name, g, pos, (0, 0, turn))
        sx, sy, sz = size
        b(name + "_Box", size, (0, 0, sz / 2), "M_Kraft", cg, bev=0.008)
        if tape:
            face = facing(name + "_Face", cg, (-sx / 2 - 0.0035, 0, 0), "west")
            sign(name + "_Tape", face, "tape", min(sy - 0.04, 0.36), (0, 0, sz * 0.62))

    # Under the keys: a carton on a carton, the upper one open.
    carton("Carton_Low", (0.42, 0.44, 0.34), (2.99, -0.55, 0))
    ox, oy, oz = 2.97, -0.55, 0.34
    open_g = group("Carton_Open", g, (ox, oy, oz))
    b("CO_Floor", (0.36, 0.38, 0.012), (0, 0, 0.006), "M_Kraft", open_g, bev=0)
    for s in (-1, 1):
        b("CO_SideX%d" % s, (0.012, 0.38, 0.3), (s * 0.174, 0, 0.15), "M_Kraft", open_g, bev=0.002)
        b("CO_SideY%d" % s, (0.336, 0.012, 0.3), (0, s * 0.184, 0.15), "M_Kraft", open_g, bev=0.002)
        b("CO_Flap%d" % s, (0.34, 0.012, 0.15), (0, s * 0.225, 0.355), "M_Kraft", open_g, rot=(-s * 40, 0, 0), bev=0.002)
    face = facing("CO_Face", open_g, (-0.1835, 0, 0), "west")
    sign("CO_Tape", face, "tape", 0.34, (0, 0, 0.17))
    # Papers fill it nearly to the top; the keys lie on them.
    b("CO_Stuff", (0.32, 0.34, 0.27), (0, 0, 0.145), "M_Paper_Envelope", open_g, bev=0.01)
    keys = group("PROP_Keys", root, KEYS)
    st.ring("Key_Ring", keys, (0, 0, 0.005), 0.026, 0.0045, "M_St_CtrSilver", "z", 16)
    for i, (ang, mat) in enumerate(((150, "M_St_CtrSilver"), (190, "M_Gold"), (235, "M_St_CtrSilver"))):
        k = group("Key%d" % i, keys, (0, 0, 0.004 + i * 0.0015), (0, 0, ang))
        b("Key%d_Bow" % i, (0.026, 0.026, 0.004), (0.034, 0, 0), mat, k, bev=0.008, segs=2)
        b("Key%d_Blade" % i, (0.046, 0.008, 0.003), (0.068, 0, 0), mat, k, bev=0.001)
        b("Key%d_Tooth" % i, (0.007, 0.007, 0.003), (0.078, -0.007, 0), mat, k, bev=0)
    cyl("Tag", 0.032, 0.012, (0.028, 0.052, 0.002), "M_St_CtrSheet", keys, verts=28, bev=0.005)
    st.ring("Tag_Loop", keys, (0.013, 0.024, 0.008), 0.014, 0.003, "M_St_CtrSilver", "z", 12)
    sphere("Tag_Dimple", 0.008, (0.028, 0.052, 0.014), "M_St_CtrSilver", keys, seg=8, rings=5, scale=(1, 1, 0.3))
    # Behind: a shelf with cheap mobiles, the crate of headsets on a carton, the rolled whiteboard.
    b("Store_Shelf", (0.28, 1.12, 0.028), (x1 - 0.14, (a + c) / 2, 1.06), "M_Wood_Pine", g)
    b("Phone_Tray", (0.22, 0.5, 0.012), (x1 - 0.14, -0.72, 1.08), "M_Plastic_Gray", g)
    rnd = random.Random(30)
    for i in range(14):
        b("Cheap%d" % i, (0.105, 0.052, 0.014), (x1 - 0.2 + (i // 7) * 0.12, -0.93 + (i % 7) * 0.07, 1.095), "M_Plastic_Black" if i % 3 else "M_St_CtrSilver", g,
          rot=(0, 0, rnd.uniform(-14, 14)), bev=0.004)
        b("Cheap%d_Glass" % i, (0.06, 0.036, 0.002), (x1 - 0.2 + (i // 7) * 0.12, -0.93 + (i % 7) * 0.07, 1.104), "M_Window_Dark", g, bev=0)
    carton("Carton_Shelf", (0.24, 0.3, 0.22), (x1 - 0.14, -0.2, 1.074), 5, tape=False)
    carton("Carton_Top", (0.26, 0.5, 0.24), (x1 - 0.14, -0.55, 1.5), -3)
    b("Store_Shelf2", (0.28, 1.12, 0.028), (x1 - 0.14, (a + c) / 2, 1.486), "M_Wood_Pine", g)
    carton("Carton_Back", (0.34, 0.4, 0.4), (x1 - 0.18, -0.25, 0), 4)
    crate = group("Crate", g, (x1 - 0.18, -0.25, 0.4))
    b("Crate_Floor", (0.3, 0.36, 0.015), (0, 0, 0.008), "M_Plastic_Blue", crate)
    for s in (-1, 1):
        for k, z in enumerate((0.05, 0.12)):
            b("Crate_X%d%d" % (s, k), (0.016, 0.36, 0.035), (s * 0.145, 0, z), "M_Plastic_Blue", crate)
            b("Crate_Y%d%d" % (s, k), (0.29, 0.016, 0.035), (0, s * 0.175, z), "M_Plastic_Blue", crate)
        for t in (-1, 1):
            b("Crate_Post%d%d" % (s, t), (0.022, 0.022, 0.14), (s * 0.14, t * 0.17, 0.07), "M_Plastic_Blue", crate)
    for i in range(6):
        hx, hy, hz = rnd.uniform(-0.05, 0.05), -0.1 + i * 0.04, 0.09 + (i % 3) * 0.035
        cable("Headset%d" % i, [(hx - 0.075, hy, hz), (hx - 0.05, hy + 0.01, hz + 0.075), (hx + 0.05, hy + 0.01, hz + 0.075), (hx + 0.075, hy, hz)], 0.009,
              "M_Plastic_Black", crate, res=5, bevel_res=1)
        for s in (-1, 1):
            sphere("Ear%d_%d" % (i, s), 0.032, (hx + s * 0.075, hy, hz), "M_St_CtrDark", crate, seg=8, rings=6, scale=(0.55, 1, 1))
    # The whiteboard, rolled, in the corner.
    cyl("Board_Roll", 0.055, 1.5, (x1 - 0.1, -1.04, 0), "M_Paper_White", g, rot=(3, 0, 0), verts=18)
    cyl("Board_Core", 0.03, 1.54, (x1 - 0.1, -1.04, 0), "M_St_CtrDark", g, rot=(3, 0, 0), verts=10)
    b("Board_Band", (0.118, 0.118, 0.04), (x1 - 0.1, -1.068, 0.55), "M_Cover_Red", g, rot=(3, 0, 0), bev=0.05, segs=3)


# ---------------------------------------------------------------- the south wall: the door, the corridor

def south_wall(root):
    x0, x1, head = DOOR
    g = group("SouthSide", root)
    join("Door_Frame", [b("DF_L", (0.06, 0.14, head + 0.06), (x0 - 0.03, S - 0.05, (head + 0.06) / 2), "M_Wood_Light", g),
                        b("DF_R", (0.06, 0.14, head + 0.06), (x1 + 0.03, S - 0.05, (head + 0.06) / 2), "M_Wood_Light", g),
                        b("DF_T", (x1 - x0, 0.14, 0.06), ((x0 + x1) / 2, S - 0.05, head + 0.03), "M_Wood_Light", g)])
    leaf = group("DOOR_Centre", root, (x0, S, 0))
    w = x1 - x0
    # Round the pane: two stiles, a top rail and the solid lower part. Local y -0.04 is the corridor's face.
    px0, px1, pz0, pz1 = 0.17, w - 0.17, 1.22, 1.75
    parts = [b("CD_L", (px0 - 0.004, 0.04, head - 0.015), (px0 / 2 + 0.002, -0.02, head / 2 + 0.004), "M_Wood_Light", leaf),
             b("CD_R", (w - px1 - 0.004, 0.04, head - 0.015), ((px1 + w) / 2 - 0.002, -0.02, head / 2 + 0.004), "M_Wood_Light", leaf),
             b("CD_T", (px1 - px0, 0.04, head - 0.004 - pz1), ((px0 + px1) / 2, -0.02, (pz1 + head - 0.004) / 2), "M_Wood_Light", leaf),
             b("CD_B", (px1 - px0, 0.04, pz0 - 0.012), ((px0 + px1) / 2, -0.02, (pz0 + 0.012) / 2), "M_Wood_Light", leaf),
             b("CD_Panel", (px1 - px0 - 0.06, 0.056, 0.75), ((px0 + px1) / 2, -0.02, 0.6), "M_Wood_Light", leaf, bev=0.008)]
    for i, (size, pos) in enumerate((((px1 - px0 + 0.04, 0.056, 0.025), ((px0 + px1) / 2, -0.02, pz0)), ((px1 - px0 + 0.04, 0.056, 0.025), ((px0 + px1) / 2, -0.02, pz1)),
                                     ((0.025, 0.056, pz1 - pz0), (px0, -0.02, (pz0 + pz1) / 2)), ((0.025, 0.056, pz1 - pz0), (px1, -0.02, (pz0 + pz1) / 2)))):
        parts.append(b("CD_Bead%d" % i, size, pos, "M_Wood_Dark", leaf))
    join("CentreDoor_Mesh", parts)
    pw = px1 - px0
    ph = pw / atlas_centre.aspect("pane_in")
    b("Pane_Core", (pw, 0.008, pz1 - pz0), ((px0 + px1) / 2, -0.02, (pz0 + pz1) / 2), "M_LampDiffuser", leaf, bev=0)
    for nm, y, key, yaw in (("Pane_In", -0.012, "pane_in", 180), ("Pane_Out", -0.028, "pane_out", 0)):
        # The print is shorter than the opening: its frosted ground is the same as the core's.
        card(nm, leaf, pw, max(ph, pz1 - pz0), ((px0 + px1) / 2, y, (pz0 + pz1) / 2), (0, 0, yaw), "M_St_CtrPane", A(key))
    for s, y in (("In", 0.0), ("Out", -0.04)):
        k = 1 if s == "In" else -1
        cyl("CD_Rose" + s, 0.032, 0.012, (w - 0.085, y + k * 0.007, 1.02), "M_Gold", leaf, rot=(90, 0, 0), anchor="center", verts=16)
        cable("CD_Handle" + s, [(w - 0.085, y + k * 0.012, 1.02), (w - 0.085, y + k * 0.055, 1.02), (w - 0.19, y + k * 0.055, 1.02)], 0.011, "M_Gold", leaf, res=3)
    # The corridor's stub.
    c = group("Corridor", root)
    cx0, cx1, far = -2.4, -0.8, S - T - 1.3
    st.surface("Corr_Floor", (cx1 - cx0, S - far, 0.1), ((cx0 + cx1) / 2, (S + far) / 2, -0.05), "M_St_CtrConcrete", c, 1.0)
    b("Corr_Far", (cx1 - cx0 + 0.16, 0.08, H), ((cx0 + cx1) / 2, far - 0.04, H / 2), "M_St_CtrStoreWall", c, bev=0)
    for i, xx in enumerate((cx0 - 0.04, cx1 + 0.04)):
        b("Corr_Side%d" % i, (0.08, S - T - far, H), (xx, (S - T + far) / 2, H / 2), "M_St_CtrStoreWall", c, bev=0)
    b("Corr_Band", (cx1 - cx0, 0.012, 1.0), ((cx0 + cx1) / 2, far + 0.006, 0.5), "M_St_CtrFileBlue", c, bev=0)
    b("Corr_Ceil", (cx1 - cx0, S - far, 0.06), ((cx0 + cx1) / 2, (S + far) / 2, H + 0.03), "M_St_CtrStoreWall", c, bev=0)
    st.tube_light("Corr_Tube", c, (-1.75, far + 0.55, 2.36), length=0.9)
    ex = group("Extinguisher", c, (-2.14, far + 0.12, 0))
    lathe("Ext_Body", [(0, 0), (0.075, 0), (0.08, 0.02), (0.08, 0.36), (0.05, 0.42), (0.022, 0.44), (0, 0.44)], (0, 0, 0), "M_Plastic_Red", ex, segs=20)
    b("Ext_Valve", (0.05, 0.04, 0.05), (0, 0, 0.46), "M_Metal_Black", ex, bev=0.008)
    b("Ext_Lever", (0.12, 0.018, 0.012), (0.035, 0, 0.5), "M_Metal_Black", ex, rot=(0, -12, 0))
    cable("Ext_Hose", [(-0.02, 0, 0.47), (-0.11, 0.01, 0.42), (-0.095, 0.04, 0.22)], 0.012, "M_Plastic_Black", ex, res=5, bevel_res=1)
    b("Ext_Sticker", (0.07, 0.004, 0.09), (0, 0.079, 0.22), "M_Paper_White", ex, bev=0)
    # The switch by the door.
    wall = facing("South_Wall", g, (0, S, 0), "north")             # local x = -world x here
    b("Switch_Plate", (0.08, 0.012, 0.12), (1.02, -0.006, 1.2), "M_Plastic_White", wall, bev=0.004)
    b("Switch_Rocker", (0.035, 0.008, 0.05), (1.02, -0.015, 1.2), "M_Paint_Ivory", wall)
    # The child's drawing, taped up where she can see it from her chair.
    sign("Drawing", wall, "drawing", 0.34, (-0.22, -0.004, 1.42), (0, 3, 0))
    for i, (dx, dz) in enumerate(((-0.16, 0.115), (0.16, 0.115))):
        b("Drawing_Tape%d" % i, (0.06, 0.002, 0.022), (-0.22 + dx, -0.007, 1.42 + dz), "M_Tape", wall, rot=(0, 45 if i else -45, 0), bev=0)
    # The leaflets in their rack.
    rx = -0.98
    b("Rack_Back", (0.46, 0.012, 0.56), (rx, -0.006, 1.17), "M_Wood_Dark", wall)
    sign("Rack_Head", wall, "rackhead", 0.42, (rx, -0.0135, 1.4))
    for row, z in enumerate((0.9, 1.12)):
        b("Rack_Lip%d" % row, (0.46, 0.06, 0.016), (rx, -0.04, z), "M_Wood_Dark", wall)
        b("Rack_Rail%d" % row, (0.46, 0.008, 0.045), (rx, -0.067, z + 0.022), "M_Wood_Light", wall)
        for i in range(3):
            sign("Leaflet%d_%d" % (row, i), wall, "leaflet", 0.115, (rx - 0.145 + i * 0.145, -0.044, z + 0.128), (-7, 0, 0))
    # The coat stand with her navy coat and the red scarf.
    cs = group("CoatStand", g, (-0.75, -1.8, 0))
    parts = [cyl("CS_Post", 0.022, 1.72, (0, 0, 0), "M_Wood_Dark", cs, verts=12), sphere("CS_Knob", 0.04, (0, 0, 1.74), "M_Wood_Dark", cs, seg=12, rings=8)]
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        parts.append(b("CS_Foot%d" % i, (0.25, 0.035, 0.035), (math.cos(a) * 0.11, math.sin(a) * 0.11, 0.03), "M_Wood_Dark", cs, rot=(0, 0, math.degrees(a))))
        parts.append(cable("CS_Hook%d" % i, [(0, 0, 1.6), (math.cos(a) * 0.09, math.sin(a) * 0.09, 1.61), (math.cos(a) * 0.13, math.sin(a) * 0.13, 1.69)], 0.012, "M_Wood_Dark", cs, res=4, bevel_res=1))
    join("CS_Mesh", parts)
    coat = group("Coat", cs, (0.02, 0.085, 1.6))
    lathe("Coat_Body", [(0, 0.02), (0.07, 0.0), (0.17, -0.1), (0.16, -0.4), (0.21, -0.86), (0.19, -0.87), (0, -0.84)], (0, 0, 0), "M_St_CtrNavy", coat, segs=14, angle=50).scale = (1, 0.52, 1)
    for s in (-1, 1):
        cable("Coat_Sleeve%d" % s, [(s * 0.13, 0.02, -0.12), (s * 0.2, 0.03, -0.38), (s * 0.19, 0.05, -0.66)], 0.045, "M_St_CtrNavy", coat, res=6)
        b("Coat_Lapel%d" % s, (0.05, 0.012, 0.25), (s * 0.04, 0.087, -0.17), "M_St_CtrDark", coat, rot=(0, s * 14, 0), bev=0.003)
    ribbon("Scarf_A", coat, [(0.06, 0.02), (0.11, -0.08), (0.122, -0.3), (0.124, -0.56)], -0.085, -0.01, "M_St_CtrScarf", wave=0.005, seed=2)
    ribbon("Scarf_B", coat, [(0.06, 0.02), (0.115, -0.1), (0.135, -0.26), (0.14, -0.43)], 0.005, 0.08, "M_St_CtrScarf", wave=0.005, seed=7)
    b("Scarf_Neck", (0.17, 0.11, 0.055), (0, 0.035, 0.015), "M_St_CtrScarf", coat, bev=0.026, segs=3)
    # A low cupboard along the wall, with a humidifier, books and a basket for umbrellas beside it.
    cup = group("Sideboard", g, (1.75, -1.82, 0))
    b("SBd_Body", (0.9, 0.34, 0.62), (0, 0, 0.37), "M_Wood_Light", cup, bev=0.01)
    b("SBd_Top", (0.94, 0.36, 0.03), (0, 0, 0.695), "M_St_CtrTable", cup, bev=0.008)
    for s in (-1, 1):
        b("SBd_Door%d" % s, (0.41, 0.016, 0.54), (s * 0.217, 0.175, 0.37), "M_Wood_Light", cup, bev=0.007)
        sphere("SBd_Knob%d" % s, 0.015, (s * 0.05, 0.195, 0.4), "M_Wood_Dark", cup, seg=8, rings=5)
        cyl("SBd_Leg%d" % s, 0.022, 0.07, (s * 0.4, 0, 0), "M_Wood_Dark", cup)
    lathe("Humid", [(0, 0), (0.08, 0), (0.095, 0.05), (0.08, 0.17), (0.03, 0.21), (0, 0.21)], (0.27, 0, 0.71), "M_Plastic_White", cup, segs=22)
    for i, m in enumerate(("M_Cover_Blue", "M_Cover_Red", "M_Kraft", "M_Cover_Yellow")):
        b("SBd_Book%d" % i, (0.035 + (i % 2) * 0.01, 0.17, 0.23 - (i % 3) * 0.025), (-0.34 + i * 0.047, 0, 0.71 + (0.23 - (i % 3) * 0.025) / 2), m, cup, bev=0.003)
    framed("SBd_Photo", facing("SBd_Stand", cup, (-0.03, -0.03, 0), "north"), "mountain", 0.18, (0, 0, 0.815), board="M_Wood_Dark", rim=0.015)
    lathe("Umb_Basket", [(0, 0), (0.09, 0), (0.11, 0.36), (0.095, 0.36), (0.08, 0.02), (0, 0.02)], (0.98, -1.84, 0), "M_Kraft", g, segs=18)
    for i, (m, dx) in enumerate((("M_St_CtrDark", -0.025), ("M_St_CtrFileTeal", 0.035))):
        um = group("Umbrella%d" % i, g, (0.98 + dx, -1.84, 0.03), (3, -5 + i * 11, 0))
        lathe("Um%d_Cloth" % i, [(0, 0), (0.035, 0.3), (0.018, 0.56), (0, 0.57)], (0, 0, 0), m, um, segs=9, angle=25)
        cable("Um%d_Handle" % i, [(0, 0, 0.55), (0, 0, 0.72), (0, 0.025, 0.77), (0, 0.06, 0.73)], 0.011, "M_Wood_Dark", um, res=4, bevel_res=1)
    # Two pairs of guest slippers inside the door's reach.
    for i, (dx, turn) in enumerate(((0.0, 4), (0.13, -6))):
        sg = group("Slip%d" % i, g, (-0.38 + dx, -1.82, 0), (0, 0, turn))
        b("Slip%d_Sole" % i, (0.1, 0.25, 0.022), (0, 0, 0.012), "M_Slipper", sg, bev=0.01, segs=2)
        b("Slip%d_Top" % i, (0.105, 0.11, 0.045), (0, 0.055, 0.04), "M_Slipper", sg, bev=0.022, segs=3)


def floor_lamp(root):
    g = group("FloorLamp", root, (-1.15, 1.55, 0))
    lathe("FL_Foot", [(0, 0), (0.14, 0), (0.13, 0.025), (0.03, 0.04), (0, 0.04)], (0, 0, 0), "M_Wood_Dark", g, segs=28)
    cyl("FL_Pole", 0.014, 1.14, (0, 0, 0.03), "M_Gold", g)
    # A fabric shade, open at both ends, lit from inside: low, so the certificate shows over it.
    lathe("FL_Shade", [(0.19, 1.06), (0.125, 1.33), (0.118, 1.33), (0.182, 1.06)], (0, 0, 0), "M_St_CtrShade", g, segs=32, angle=40)
    for nm, r, z in (("Low", 0.188, 1.062), ("High", 0.123, 1.322)):
        lathe("FL_Band" + nm, [(r, z), (r + 0.006, z), (r + 0.003, z + 0.014), (r - 0.004, z + 0.014)], (0, 0, 0), "M_St_CtrFileBrick", g, segs=32)
    sphere("FL_Bulb", 0.04, (0, 0, 1.17), "M_St_Lamp", g, seg=12, rings=8)
    cable("FL_Chain", [(0.06, -0.04, 1.15), (0.065, -0.045, 1.0)], 0.0025, "M_Gold", g, res=2, bevel_res=0)
    sphere("FL_Bead", 0.01, (0.065, -0.045, 0.99), "M_Gold", g, seg=8, rings=5)


MARKS = {
    "eye_enter_ce": (-1.55, -1.55, 1.58), "room_ce": (0.45, 0.9, 1.0), "eye_ce": (0.0, -0.72, 1.1), "seo_ce": (0.25, 1.15, 0.0),
    "clock_ce": (-0.35, 2.17, 1.92), "table_ce": (0.12, 0.18, 0.5), "eye_table_ce": (0.02, -0.5, 1.12),
    "eye_shelf_ce": (-1.1, 0.75, 1.5), "shelf_ce": (-2.35, 1.0, 1.3), "eye_cert_ce": (-1.2, 1.0, 1.5), "cert_ce": (-1.25, 2.17, 1.55),
    "eye_desk_ce": (1.35, 1.0, 1.42), "desk_ce": (2.1, 1.15, 0.82), "eye_store_ce": (1.35, -0.6, 1.5), "store_ce": (2.5, -0.55, 1.05),
    "keys_ce": KEYS, "eye_door_ce": (-0.6, -0.5, 1.5), "door_ce": (-1.6, -2.0, 1.3), "ryu_ce": (-1.45, -1.25, 0.0),
    "seo_stand_ce": (1.15, 0.35, 0.0), "window_ce": (1.15, 2.17, 1.5), "taemin_ce": (0.95, -1.35, 0.0), "eye_seo_chair_ce": (0.25, 1.05, 1.14),
}


def named(root):
    """Every name ends in the set's, so no other set has it: all but those the game knows."""
    for ob in list(root.children_recursive):
        if ob.name in NAMED or ob.name.startswith(KEEP[:2]) or ob.name.endswith("_ce"):
            continue
        ob.name += "_ce"


def build(root):
    shell(root)
    north_wall(root)
    rug(root)
    chairs(root)
    table(root)
    shelf(root)
    cabinet(root)
    desk(root)
    store(root)
    south_wall(root)
    floor_lamp(root)
    for n, p in MARKS.items():
        st.mark(root, n, p)
    named(root)


# 23:32 on the clock.
HANDS = {"CLOCKC_Hour": 346, "CLOCKC_Minute": 192, "CLOCKC_Second": 210}
OPEN_STORE, OPEN_DOOR = {"DOOR_Store": 100}, {"DOOR_Centre": 95}

SHOTS = [("enter", "eye_enter_ce", "room_ce", {"hands": HANDS}), ("face", "eye_ce", (0.25, 1.15, 1.12), {"hands": HANDS}),
         ("down", "eye_ce", "table_ce"), ("table", "eye_table_ce", "table_ce"), ("shelf", "eye_shelf_ce", "shelf_ce"),
         ("cert", "eye_cert_ce", "cert_ce"), ("desk", "eye_desk_ce", "desk_ce"), ("store_shut", "eye_store_ce", "store_ce"),
         ("store_open", "eye_store_ce", "store_ce", {"rot": OPEN_STORE}), ("keys", "eye_store_ce", "keys_ce", {"rot": OPEN_STORE}),
         ("hers", "eye_seo_chair_ce", (0.0, -0.75, 1.0)), ("door_shut", "eye_door_ce", "door_ce"),
         ("door_open", "eye_door_ce", "door_ce", {"rot": OPEN_DOOR}), ("window", (0.75, 0.55, 1.45), "window_ce", {"hands": HANDS}),
         ("wide_se", (2.3, -1.8, 2.2), (-0.9, 0.9, 0.7), {"hands": HANDS}), ("wide_nw", (-1.9, 1.95, 2.2), (0.7, -0.7, 0.6))]
