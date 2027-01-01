"""Chapter 5's restaurant: a table by the window at Pasta Moa, Saturday 5 December 2026, 19:00, snow in the lane.

Built and exported through story_sets.py:
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- pasta [--preview OUT_DIR]

Only what one sees from a chair: the corner of a small full room. West (-X) the big window on the lane, north (+Y) the
brick wall behind her with its shelves and the kitchen door, east the mirror that fills the place with guests.

What the game moves by name: GLOW_Candle (the candle; GLOW_Flame_ps is its flame, origin at the wick), PROP_PhoneP
(face down), PROP_WatchP (his father's watch, on its side).
"""
import math
import random

import bmesh
import bpy

import atlas_pasta
import story_sets as st
from dcm import box, cable, cushion, cylinder, group, join, lathe, mesh_object, plane, smooth, sphere, uv_job
from props import card

A = atlas_pasta.region

X, S, N, H = 2.2, -1.9, 2.4, 2.6          # half the width, the south and north walls, the ceiling
WIN = (-1.0, 1.5, 0.75, 2.15)             # the window in the west wall: y from, to; z from, to
TOP = 0.74                                # the tables' tops, cloth and all
MINE = (-1.15, 0.45)                      # their table
OTHERS = ((0.78, 0.86), (1.24, -0.72))    # the two behind
WATCH = (-0.875, 0.34)


def b(name, size, pos, mat, parent, rot=(0, 0, 0), bev=0.004):
    return box(name, size, pos, mat, parent, rot=rot, bev=bev, segs=1)


def cyl(name, r, h, pos, mat, parent, rot=(0, 0, 0), verts=12, anchor="bottom", bev=0.0):
    return cylinder(name, r, h, pos, mat, parent, rot=rot, verts=verts, anchor=anchor, bev=bev, segs=1)


def sign(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_PasSigns"):
    return card(name, parent, w, w / atlas_pasta.aspect(key), pos, rot, mat, A(key))


def facing(name, parent, pos, toward):
    return group(name, parent, pos, (0, 0, {"south": 0, "north": 180, "east": 90, "west": -90}[toward]))


def grid(name, rows, mat, parent, pos=(0, 0, 0), rot=(0, 0, 0), uvs=None):
    """A sheet through rows of points; uvs: rows of (u, v) to match."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap")
    verts = [[bm.verts.new(p) for p in row] for row in rows]
    for j in range(len(rows) - 1):
        for i in range(len(rows[0]) - 1):
            idx = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            f = bm.faces.new([verts[a][c] for a, c in idx])
            for loop, (a, c) in zip(f.loops, idx):
                loop[layer].uv = uvs[a][c] if uvs else (c / (len(rows[0]) - 1), a / (len(rows) - 1))
    return smooth(mesh_object(name, bm, mat, parent, pos, rot), 60)


# ---------------------------------------------------------------- the shell

def shell(root):
    g = group("Pas_Shell", root)
    st.surface("Pas_Floor", (2 * X + 0.3, N - S + 0.2, 0.1), (0, (S + N) / 2, -0.05), "M_Floor", g, 1.6)
    st.surface("Pas_Ceiling", (2 * X + 0.3, N - S + 0.2, 0.1), (0, (S + N) / 2, H + 0.05), "M_St_PasPlaster", g, 1.0)
    st.surface("Pas_Brick", (2 * X + 0.3, 0.12, H), (0, N + 0.06, H / 2), "M_St_PasBrick", g, 1.1)
    st.walls("Pas_West", g, "y", -X - 0.06, S, N, 0, H, "M_St_PasPlaster", [WIN], 0.12)
    st.walls("Pas_South", g, "x", S - 0.06, -X - 0.12, X + 0.12, 0, H, "M_St_PasPlaster", [], 0.12)
    st.walls("Pas_East", g, "y", X + 0.06, S, N, 0, H, "M_St_PasPlaster", [], 0.12)
    # Green panelling to the height of a table, with its rail.
    trim = []
    for name, size, pos in (("W", (0.025, N - S, 0.72), (-X + 0.0125, (S + N) / 2, 0.36)), ("E", (0.025, N - S, 0.82), (X - 0.0125, (S + N) / 2, 0.41)),
                            ("S", (2 * X, 0.025, 0.82), (0, S + 0.0125, 0.41))):
        trim.append(b("Pas_Panel" + name, size, pos, "M_St_PasGreen", g))
    for x, z, h in ((-X + 0.035, 0.72, 0), (X - 0.035, 0.84, 1)):
        trim.append(b("Pas_Rail%d" % h, (0.03, N - S, 0.04), (x, (S + N) / 2, z - 0.01), "M_Wood_Cherry_Dark", g))
    trim.append(b("Pas_RailS", (2 * X, 0.03, 0.04), (0, S + 0.035, 0.83), "M_Wood_Cherry_Dark", g))
    for i in range(9):
        trim.append(b("Pas_StileE%d" % i, (0.012, 0.05, 0.7), (X - 0.03, S + 0.25 + i * 0.48, 0.4), "M_St_PasGreen", g))
    join("Pas_Panels", trim)
    beams = [b("Pas_Beam%d" % i, (2 * X, 0.16, 0.14), (0, y, H - 0.07), "M_Wood_Cherry_Dark", g, bev=0.012) for i, y in enumerate((-1.1, 0.15, 1.4))]
    beams.append(b("Pas_BeamN", (2 * X, 0.1, 0.12), (0, N - 0.05, H - 0.06), "M_Wood_Cherry_Dark", g, bev=0.01))
    join("Pas_Beams", beams)


# ---------------------------------------------------------------- the window and the lane

def curtain(name, parent, outer, side):
    """Red cloth on the room side of the window, drawn back and tied: hung from `outer`, reaching `side` (+1 north) over the glass."""
    rows = []
    zs = [2.2 - i * (2.2 - 0.62) / 22 for i in range(23)]
    for z in zs:
        if z > 1.22:
            t = (z - 1.22) / (2.2 - 1.22)
            w = 0.13 + 0.27 * t ** 1.6
        else:
            w = 0.13 + 0.11 * min(1.0, (1.22 - z) / 0.5)
        rows.append([(-X + 0.075 + 0.028 * math.sin(i / 16 * math.pi * 7) * (0.4 + w * 1.8), outer + side * w * i / 16, z) for i in range(17)])
    if side < 0:
        rows = [row[::-1] for row in rows]
    grid(name, rows[::-1], "M_St_PasCurtain", parent)
    b(name + "_Tie", (0.085, 0.15, 0.045), (-X + 0.08, outer + side * 0.066, 1.22), "M_Fabric_Mustard", parent, bev=0.012)


def window(root):
    g = group("Pas_Window", root)
    y0, y1, z0, z1 = WIN
    xf, mid = -X - 0.05, (y0 + y1) / 2
    fr = [b("PWin_S", (0.13, 0.07, z1 - z0), (xf, y0 + 0.035, (z0 + z1) / 2), "M_St_PasGreen", g),
          b("PWin_N", (0.13, 0.07, z1 - z0), (xf, y1 - 0.035, (z0 + z1) / 2), "M_St_PasGreen", g),
          b("PWin_T", (0.13, y1 - y0, 0.07), (xf, mid, z1 - 0.035), "M_St_PasGreen", g),
          b("PWin_B", (0.13, y1 - y0, 0.06), (xf, mid, z0 + 0.03), "M_St_PasGreen", g),
          b("PWin_M0", (0.06, 0.045, z1 - z0), (xf, -0.2, (z0 + z1) / 2), "M_St_PasGreen", g),
          b("PWin_M1", (0.06, 0.045, z1 - z0), (xf, 0.72, (z0 + z1) / 2), "M_St_PasGreen", g),
          b("PWin_H", (0.05, y1 - y0, 0.035), (xf, mid, 1.88), "M_St_PasGreen", g)]
    join("PWin_Frame", fr)
    b("PWin_Glass", (0.004, y1 - y0 - 0.1, z1 - z0 - 0.1), (-X - 0.07, mid, (z0 + z1) / 2), "M_St_GlassNight", g, bev=0)
    b("PWin_Sill", (0.16, y1 - y0 + 0.14, 0.035), (-X + 0.02, mid, z0 - 0.005), "M_Wood_Cherry", g, bev=0.008)
    cyl("PWin_Rod", 0.012, y1 - y0 + 0.5, (-X + 0.08, mid, 2.22), "M_Gold", g, rot=(90, 0, 0), anchor="center", verts=8)
    for s in (-1, 1):
        sphere("PWin_Knob%d" % s, 0.028, (-X + 0.08, mid + s * ((y1 - y0) / 2 + 0.26), 2.22), "M_Gold", g, seg=10, rings=6)
    curtain("Curtain_S_ps", g, y0 - 0.16, 1)
    curtain("Curtain_N_ps", g, y1 + 0.16, -1)
    # A string of little bulbs along the top.
    pts, bulbs = [], []
    for i in range(6):
        a = y0 + 0.08 + i * (y1 - y0 - 0.16) / 5
        pts.append((-X + 0.035, a, 2.115))
        if i < 5:
            step = (y1 - y0 - 0.16) / 5
            pts.append((-X + 0.035, a + step / 2, 2.055))
            for k, drop in ((0.22, 0.036), (0.5, 0.062), (0.78, 0.036)):
                y = a + step * k
                bulbs.append(sphere("PBulb%d_%d" % (i, int(k * 100)), 0.017, (-X + 0.035, y, 2.115 - drop - 0.012), "M_St_Lamp", g, seg=8, rings=5))
    cable("PWin_Wire", pts, 0.003, "M_Cable", g, res=4, bevel_res=0)
    join("PWin_Bulbs", bulbs)
    # A pot of basil and a little stack of books on the sill.
    lathe("Sill_Pot", [(0, 0), (0.032, 0), (0.045, 0.07), (0.048, 0.075), (0, 0.068)], (-X + 0.03, 1.22, z0 + 0.012), "M_Terracotta", g, segs=14)
    leaves = [sphere("Sill_Leaf%d" % i, 0.024, (-X + 0.03 + 0.026 * math.cos(i * 2.4), 1.22 + 0.03 * math.sin(i * 2.4), z0 + 0.1 + (i % 4) * 0.014), "M_St_Cap", g,
                     rot=(20, 15, i * 137), seg=8, rings=4, scale=(1.2, 0.8, 0.28)) for i in range(11)]
    join("Sill_Basil", leaves)
    # The lane, 1.2 m beyond, hung a little low so that the fourth floor shows under the top of the window.
    (a, c), (lo, hi) = atlas_pasta.LANE_Y, atlas_pasta.LANE_Z
    lane = plane("Pas_Lane", c - a, hi - lo, (-X - 1.2, (a + c) / 2, (lo + hi) / 2 - 0.25), "M_St_PasLane", g, rot=(90, 0, 90))
    uv_job(lane, "planar_local", rect=(0, 0, 1, 1))


# ---------------------------------------------------------------- tables and what is on them

def cloth(name, parent, centre, side=0.75, hang=0.15):
    """The checked cloth over a square top, its corners hanging."""
    n, half, r = 30, side / 2, 0.014
    flat = half + hang
    cuts = sorted({-flat + i * 2 * flat / n for i in range(n + 1)} | {s * (half + d) for s in (-1, 1) for d in (-0.002, 0.007, 0.022)})
    rows, uvs = [], []

    def fold(u):
        over = abs(u) - half
        if over <= 0:
            return u, 0.0
        arc = r * math.pi / 2
        s = 1 if u > 0 else -1
        if over < arc:
            return s * (half + r * math.sin(over / r)), r * (1 - math.cos(over / r))
        return s * (half + r), r + over - arc
    for fy in cuts:
        row, uv = [], []
        for fx in cuts:
            x, dx = fold(fx)
            y, dy = fold(fy)
            drop = max(dx, dy) + 0.25 * min(dx, dy)
            ripple = 0.009 * math.sin((fx + fy) * 38) * min(1.0, drop / 0.1)
            if dx > dy:
                x += ripple * (1 if x > 0 else -1)
            elif dy > 0:
                y += ripple * (1 if y > 0 else -1)
            row.append((x, y, -drop))
            uv.append(((fx + flat) / (2 * flat), (fy + flat) / (2 * flat)))
        rows.append(row)
        uvs.append(uv)
    return grid(name, rows, "M_St_PasCloth", parent, (centre[0], centre[1], TOP), uvs=uvs)


def table(name, parent, centre):
    g = group(name, parent)
    x, y = centre
    b(name + "_Top", (0.74, 0.74, 0.03), (x, y, TOP - 0.021), "M_Wood_Cherry", g)
    parts = [cyl(name + "_Stem", 0.035, TOP - 0.06, (x, y, 0.025), "M_Metal_Black", g, verts=12)]
    parts += [b("%s_Foot%d" % (name, i), (0.46, 0.055, 0.03), (x, y, 0.017), "M_Metal_Black", g, rot=(0, 0, 45 + i * 90), bev=0.01) for i in range(2)]
    join(name + "_Leg", parts)
    cloth(name + "_Cloth", g, centre)
    return g


def chair(name, parent, pos, rot):
    """A bentwood chair, seat top 0.44, facing local -Y."""
    g = group(name, parent, (pos[0], pos[1], 0), (0, 0, rot))
    parts = [cyl(name + "_Seat", 0.2, 0.035, (0, 0, 0.405), "M_Wood_Cherry", g, verts=24, bev=0.01)]
    for s in (-1, 1):
        parts.append(cable("%s_Back%d" % (name, s), [(s * 0.16, 0.16, 0.0), (s * 0.15, 0.15, 0.42), (s * 0.155, 0.185, 0.68), (s * 0.1, 0.2, 0.85), (0, 0.205, 0.875)],
                           0.017, "M_Wood_Cherry", g, res=4, bevel_res=1))
        parts.append(cable("%s_Front%d" % (name, s), [(s * 0.17, -0.16, 0.0), (s * 0.14, -0.13, 0.42)], 0.017, "M_Wood_Cherry", g, res=2, bevel_res=1))
    parts.append(cable(name + "_Splat", [(-0.085, 0.165, 0.43), (-0.07, 0.18, 0.66), (0, 0.19, 0.74), (0.07, 0.18, 0.66), (0.085, 0.165, 0.43)], 0.01, "M_Wood_Cherry", g, res=4, bevel_res=1))
    st.ring(name + "_Hoop", g, (0, 0, 0.18), 0.17, 0.009, "M_Wood_Cherry", "z", 12)
    join(name + "_Mesh", parts)
    return g


def pasta_plate(name, parent, pos, full, seed):
    """A plate of tomato pasta: `full` is hardly touched; else half of it is gone and the fork lies in it."""
    rnd = random.Random(seed)
    g = group(name, parent, pos)
    lathe(name + "_Plate", [(0, 0), (0.07, 0), (0.118, 0.016), (0.124, 0.018), (0.118, 0.022), (0.078, 0.01), (0, 0.009)], (0, 0, 0), "M_Ceramic_White", g, segs=32)
    strands = []
    for i in range(24 if full else 11):
        level = i / (24 if full else 11)
        r = (0.055 - level * 0.032) * rnd.uniform(0.75, 1.05)
        cx, cy = rnd.uniform(-0.012, 0.012) + (0 if full else -0.02), rnd.uniform(-0.012, 0.012) + (0 if full else 0.012)
        z = 0.015 + level * (0.03 if full else 0.012)
        a0, sweep = rnd.uniform(0, 6.3), rnd.uniform(3.6, 5.6)
        pts = [(cx + math.cos(a0 + sweep * k / 5) * r * rnd.uniform(0.85, 1.1), cy + math.sin(a0 + sweep * k / 5) * r * rnd.uniform(0.85, 1.1), z + rnd.uniform(-0.003, 0.004)) for k in range(6)]
        strands.append(cable("%s_Noodle%d" % (name, i), pts, 0.0036, "M_St_PasNoodle", g, res=3, bevel_res=0))
    join(name + "_Noodles", strands)
    top = (0, 0, 0.046) if full else (-0.02, 0.012, 0.028)
    sphere(name + "_Sauce", 0.03 if full else 0.022, top, "M_St_PasSauce", g, seg=14, rings=7, scale=(1.15, 1.0, 0.36))
    if full:
        for i, a in enumerate((20, 150)):
            sphere("%s_Basil%d" % (name, i), 0.016, (math.cos(math.radians(a)) * 0.012, math.sin(math.radians(a)) * 0.012, 0.058), "M_St_Cap", g, rot=(8, -8, a), seg=10, rings=5, scale=(1.35, 0.75, 0.16))
    else:
        for i in range(6):          # what is left of the sauce
            sphere("%s_Smear%d" % (name, i), 0.006, (0.02 + rnd.uniform(0, 0.045), rnd.uniform(-0.05, 0.03), 0.0108), "M_St_PasSauce", g, seg=8, rings=4, scale=(rnd.uniform(1, 2), 1, 0.16))
    return g


def cutlery(name, parent, pos, rot, fork=True):
    g = group(name, parent, pos, (0, 0, rot))
    parts = [b(name + "_Grip", (0.012, 0.11, 0.004), (0, -0.035, 0.002), "M_St_PasSteel", g, bev=0.0015),
             b(name + "_Neck", (0.006, 0.04, 0.003), (0, 0.035, 0.002), "M_St_PasSteel", g, bev=0.001)]
    if fork:
        parts.append(b(name + "_Head", (0.022, 0.016, 0.003), (0, 0.06, 0.002), "M_St_PasSteel", g, bev=0.001))
        parts += [b("%s_Tine%d" % (name, i), (0.0035, 0.032, 0.002), (-0.0092 + i * 0.0061, 0.083, 0.002), "M_St_PasSteel", g, bev=0) for i in range(4)]
    else:
        parts.append(sphere(name + "_Bowl", 0.018, (0, 0.073, 0.003), "M_St_PasSteel", g, seg=12, rings=6, scale=(0.85, 1.3, 0.22)))
    join(name, parts)


def wine_glass(name, parent, pos, full=0.35):
    g = group(name, parent, pos)
    lathe(name + "_Glass", [(0, 0), (0.033, 0), (0.033, 0.003), (0.005, 0.006), (0.004, 0.07), (0.022, 0.085), (0.034, 0.115), (0.031, 0.15), (0.0295, 0.15), (0.032, 0.115),
                            (0.02, 0.088), (0, 0.082)], (0, 0, 0), "M_St_PasGlass", g, segs=20)
    if full:
        top = 0.088 + 0.06 * full
        lathe(name + "_Wine", [(0, 0.085), (0.018, 0.089), (0.029, top), (0, top)], (0, 0, 0), "M_St_PasWine", g, segs=18)


def candle(name, parent, pos, flame_name):
    g = group(name, parent, pos)
    lathe(name + "_Cup", [(0, 0), (0.03, 0), (0.036, 0.065), (0.033, 0.065), (0.028, 0.008), (0, 0.008)], (0, 0, 0), "M_St_PasGlass", g, segs=18)
    cyl(name + "_Wax", 0.027, 0.028, (0, 0, 0.009), "M_Paint_Ivory", g, verts=16)
    b(name + "_Wick", (0.002, 0.002, 0.012), (0, 0, 0.043), "M_Metal_Black", g, bev=0)
    flame = lathe(flame_name, [(0, 0), (0.006, 0.006), (0.008, 0.013), (0.004, 0.024), (0, 0.033)], (0, 0, 0.046), "M_St_PasFlame", g, segs=10)
    return flame


def bread_basket(name, parent, pos, seed):
    rnd = random.Random(seed)
    g = group(name, parent, pos)
    lathe(name + "_Basket", [(0, 0), (0.062, 0), (0.086, 0.04), (0.09, 0.048), (0.082, 0.048), (0.06, 0.01), (0, 0.01)], (0, 0, 0), "M_Kraft", g, segs=22)
    for i, z in enumerate((0.015, 0.032)):
        st.ring("%s_Weave%d" % (name, i), g, (0, 0, z), 0.072 + i * 0.012, 0.003, "M_Wood_Light", "z", 16)
    slices = []
    for i in range(5):
        a = i * 1.35
        x, y, z = math.cos(a) * 0.028, math.sin(a) * 0.028, 0.032 + i * 0.008
        rot = (rnd.uniform(-22, 22), rnd.uniform(-22, 22), math.degrees(a) + rnd.uniform(-20, 20))
        slices.append(cylinder("%s_Crust%d" % (name, i), 0.036, 0.02, (x, y, z), "M_St_PasCrust", g, rot=rot, verts=14, anchor="center", bev=0.007, segs=2))
        slices.append(cylinder("%s_Crumb%d" % (name, i), 0.029, 0.0225, (x, y, z), "M_St_PasBread", g, rot=rot, verts=14, anchor="center", bev=0.002, segs=1))
    join(name + "_Bread", slices)


def napkin(name, parent, pos, rot):
    b(name, (0.065, 0.15, 0.008), (pos[0], pos[1], pos[2] + 0.004), "M_Fabric_Cream", parent, rot=(0, 0, rot), bev=0.003)


def their_table(root):
    table("Table_ps", root, MINE)
    g = group("Their_Things", root)
    z = TOP + 0.001
    chair("Chair_Arin_ps", root, (-1.15, 1.22), 0)
    chair("Chair_Taemin_ps", root, (-1.15, -0.34), 180)
    # His plate, hardly touched, and hers, half eaten.
    pasta_plate("Plate_His", g, (-1.17, 0.235, z), True, 3)
    pasta_plate("Plate_Hers", g, (-1.13, 0.665, z), False, 8)
    napkin("Napkin_His", g, (-1.335, 0.17, z), 4)
    cutlery("Fork_His", g, (-1.335, 0.17, z + 0.009), 4)
    cutlery("Spoon_His", g, (-1.01, 0.17, z), -8, False)
    napkin("Napkin_Hers", g, (-0.965, 0.72, z), 176)
    cutlery("Spoon_Hers", g, (-1.3, 0.72, z), 172, False)
    cutlery("Fork_Hers", g, (-1.115, 0.66, z + 0.028), 112)       # left in the pasta
    wine_glass("Glass_His", g, (-1.40, 0.31, z), 0.55)
    wine_glass("Glass_Hers", g, (-0.915, 0.615, z), 0.25)
    bread_basket("Bread_ps", g, (-1.40, 0.665, z), 4)
    # The candle between them.
    glow = group("GLOW_Candle", root, (-1.335, 0.46, z))
    flame = candle("Candle_ps", glow, (0, 0, 0), "GLOW_Flame_ps")
    flame.parent = glow
    flame.location = (0, 0, 0.046)
    # The card, turned to whoever comes in to the table.
    card_g = group("Reserved_ps", g, (-1.08, 0.448, z), (0, 0, 6))
    w, h, lean = 0.125, 0.125 / atlas_pasta.aspect("reserved"), 20
    dy, dz = math.sin(math.radians(lean)) * h / 2, math.cos(math.radians(lean)) * h / 2
    sign("Reserved_Front", card_g, "reserved", w, (0, -dy - 0.002, dz + 0.001), (-lean, 0, 0))
    b("Reserved_Back", (w, 0.002, h), (0, dy, dz + 0.001), "M_Paper_White", card_g, rot=(lean, 0, 0), bev=0)
    # His phone, face down.
    ph = group("PROP_PhoneP", root, (-0.9, 0.18, z), (0, 0, -9))
    b("PhoneP_Body", (0.078, 0.162, 0.009), (0, 0, 0.0045), "M_Plastic_Black", ph, bev=0.004)
    b("PhoneP_Bump", (0.032, 0.034, 0.003), (-0.017, 0.056, 0.0102), "M_Metal_Gray", ph, bev=0.001)
    for i, (x, y) in enumerate(((-0.025, 0.063), (-0.009, 0.05))):
        cyl("PhoneP_Lens%d" % i, 0.0062, 0.003, (x, y, 0.0108), "M_Plastic_Black", ph, verts=12)
        cyl("PhoneP_Glint%d" % i, 0.0028, 0.0008, (x, y, 0.014), "M_Metal_Chrome", ph, verts=8)
    watch(root, (WATCH[0], WATCH[1], z))


def watch(root, pos):
    """His father's steel watch, taken off: on its side, the dial to him, the brown strap still closed in a loop."""
    g = group("PROP_WatchP", root, pos, (0, 0, 8))
    r, zc = 0.022, 0.022
    lathe("WatchP_Case", [(0, -0.006), (0.019, -0.006), (r, -0.003), (r, 0.003), (0.0205, 0.0062), (0.0182, 0.0062), (0.0182, 0.0042), (0, 0.0042)],
          (0, 0, zc), "M_St_PasSteel", g, rot=(90, 0, 0), segs=36)
    dial = cylinder("WatchP_Dial", 0.0181, 0.0006, (0, -0.0046, zc), "M_St_PasSigns", g, rot=(90, -90, 0), verts=36, anchor="center")
    uv_job(dial, "planar", axis="Z", rect=A("dial"))
    face = group("WatchP_Face", g, (0, -0.0052, zc), (90, -90, 0))
    for name, a, ln, w, lift in (("Hour", (7 + 4 / 60) * 30, 0.0095, 0.0019, 0.0002), ("Minute", 24, 0.0148, 0.0013, 0.0007)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        b("WatchP_" + name, (w, ln, 0.0004), (s * (ln / 2 - 0.0012), c * (ln / 2 - 0.0012), lift), "M_St_Hands", face, rot=(0, 0, -a), bev=0)
    cyl("WatchP_Pin", 0.0014, 0.0012, (0, 0, 0.0007), "M_St_PasSteel", face, verts=10)
    cyl("WatchP_Crown", 0.0032, 0.0038, (0, 0, zc + r - 0.0004), "M_St_PasSteel", g, verts=12, bev=0.0008)
    for s in (-1, 1):       # the lugs
        for t in (-1, 1):
            b("WatchP_Lug%d%d" % (s, t), (0.007, 0.005, 0.003), (s * (r + 0.0015), 0.002, zc + t * 0.0085), "M_St_PasSteel", g, bev=0.001)
        b("WatchP_End%d" % s, (0.009, 0.0042, 0.0144), (s * (r + 0.0035), 0.002, zc), "M_St_WatchStrap", g, bev=0.001)
    # The strap: from one lug round behind to the other, dipping to rest on the cloth.
    n, half, thick = 40, 0.0078, 0.0034
    path = []
    for i in range(n + 1):
        t = i / n
        a = math.pi + math.radians(20) - t * (math.pi + math.radians(40))
        x, y = math.cos(a) * 0.04, 0.019 + math.sin(a) * 0.043
        if i in (0, n):
            x, y = (-1 if i == 0 else 1) * (r + 0.006), 0.002
        path.append((x, y, zc - (zc - half - 0.0006) * math.sin(math.pi * t) ** 0.7))
    rows = []
    for i, (x, y, z) in enumerate(path):
        a, c = path[max(0, i - 1)], path[min(n, i + 1)]
        tx, ty = c[0] - a[0], c[1] - a[1]
        ln = math.hypot(tx, ty)
        nx, ny = -ty / ln * thick / 2, tx / ln * thick / 2
        rows.append([(x + nx, y + ny, z - half), (x - nx, y - ny, z - half), (x - nx, y - ny, z + half), (x + nx, y + ny, z + half), (x + nx, y + ny, z - half)])
    strap = grid("WatchP_Strap", rows, "M_St_WatchStrap", g)
    strap["smooth_angle"] = 50
    for name, i, w, mat in (("Buckle", n // 2, 0.014, "M_St_PasSteel"), ("Keeper", n // 2 + 6, 0.006, "M_St_WatchStrap")):
        x, y, z = path[i]
        a, c = path[i - 1], path[i + 1]
        b("WatchP_" + name, (w, thick + 0.0022, half * 2 + 0.002), (x, y, z), mat, g, rot=(0, 0, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))), bev=0.0008)


def pendant(name, parent, x, y, bottom=1.74):
    g = group(name, parent, (x, y, bottom))
    lathe(name + "_Shade", [(0.165, 0.0), (0.175, 0.004), (0.115, 0.095), (0.04, 0.15), (0.025, 0.185), (0, 0.187), (0.02, 0.15), (0.105, 0.09), (0.163, 0.004)],
          (0, 0, 0), "M_St_PasGreen", g, segs=28)
    st.ring(name + "_Lip", g, (0, 0, 0.003), 0.17, 0.005, "M_Gold", "z", 20)
    sphere(name + "_Bulb", 0.045, (0, 0, 0.055), "M_St_Lamp", g, seg=14, rings=8)
    cyl(name + "_Cord", 0.004, H - bottom - 0.18, (0, 0, 0.18), "M_Cable", g, verts=6)
    cyl(name + "_Rose", 0.04, 0.02, (0, 0, H - bottom - 0.02), "M_Gold", g, verts=14)


def other_tables(root):
    g = group("Others", root)
    z = TOP + 0.001
    for i, (x, y) in enumerate(OTHERS):
        table("Table%d_ps" % (i + 2), g, (x, y))
        across = i == 1
        dx, dy = (0.52, 0.0) if across else (0.0, 0.52)
        chair("Chair%dA_ps" % i, g, (x - dx, y - dy), 90 * -1 if across else 180)
        chair("Chair%dB_ps" % i, g, (x + dx, y + dy), 90 if across else 0)
        for k, s in enumerate((-1, 1)):
            px, py = x + s * dx * 0.38, y + s * dy * 0.38
            if (i + k) % 2:
                pasta_plate("Plate%d%d_ps" % (i, k), g, (px, py, z), k == 0, 20 + i * 2 + k)
            else:
                pasta_plate("Plate%d%d_ps" % (i, k), g, (px, py, z), False, 30 + i + k)
            cutlery("Fork%d%d_ps" % (i, k), g, (px + (0.0 if across else -0.165), py + (0.165 * s if across else 0), z), (90 if across else 0) + (0 if s < 0 else 180))
            wine_glass("Glass%d%d_ps" % (i, k), g, (px + (0.04 * -s if across else 0.17), py + (0.17 if across else 0.04 * -s), z), 0.4 + 0.2 * k)
        candle("Candle%d_ps" % i, g, (x + (0 if across else -0.2), y + (-0.2 if across else 0), z), "Flame%d_ps" % i)
        bread_basket("Bread%d_ps" % i, g, (x + (0 if across else 0.23), y + (0.25 if across else -0.02), z), 9 + i)
        pendant("Lamp%d_ps" % (i + 2), g, x, y, 1.72)
    # Coats over the backs of the chairs: whoever wears them has only gone to look at the snow.
    for name, at, rot, mat, w in (("Coat_A", (0.78, 1.6), 0, "M_Fabric_Mustard", 0.44), ("Coat_B", (1.99, -0.72), -90, "M_Fabric_Navy", 0.46),
                                  ("Coat_C", (0.78, 0.12), 180, "M_St_Uniform", 0.4)):
        st.coat(name + "_ps", g, (at[0], at[1], 0.9), w, 0.56, mat, (0, 0, rot))
    cable("Scarf_ps", [(0.68, 1.04, 0.5), (0.7, 1.08, 0.885), (0.72, 1.075, 0.9), (0.73, 1.04, 0.62)], 0.028, "M_Pin_Red", g, res=5, bevel_res=2)
    b("Bag_ps", (0.3, 0.14, 0.22), (1.22, 1.38, 0.11), "M_Leather", g, rot=(0, 0, 18), bev=0.05)
    cable("Bag_Handle_ps", [(1.15, 1.36, 0.21), (1.18, 1.37, 0.31), (1.27, 1.4, 0.31), (1.29, 1.41, 0.21)], 0.009, "M_Leather", g, res=4, bevel_res=1)


# ---------------------------------------------------------------- the brick wall behind her

def bottle(name, parent, pos, mat, h, label=True):
    r = 0.038
    lathe(name, [(0, 0), (r, 0), (r, h * 0.6), (r * 0.9, h * 0.68), (0.014, h * 0.8), (0.013, h * 0.97), (0.016, h * 0.975), (0.016, h), (0, h)], pos, mat, parent, segs=14)
    if label:
        band = cylinder(name + "_Label", r + 0.0015, h * 0.26, (pos[0], pos[1], pos[2] + h * 0.18), "M_St_PasSigns", parent, rot=(0, 0, 90), verts=14)
        uv_job(band, "cyl", rect=A("wine"))


def tomato_tin(name, parent, pos, turn):
    t = cylinder(name, 0.052, 0.125, pos, "M_St_PasSigns", parent, rot=(0, 0, turn), verts=20)
    uv_job(t, "cyl", rect=A("tin"))
    for z in (0.0, 0.124):
        cylinder(name + "_Rim%d" % int(z > 0), 0.054, 0.006, (pos[0], pos[1], pos[2] + z - 0.002), "M_St_PasSteel", parent, verts=20)


def north_wall(root):
    g = group("North_Things", root)
    rnd = random.Random(12)
    mats = ("M_St_PasBottle", "M_St_PasWine", "M_St_PasBottle", "M_Glass_Bottle", "M_St_PasBottle")
    for k, z in enumerate((1.46, 1.93)):
        b("Shelf%d_ps" % k, (1.6, 0.18, 0.035), (-1.33, N - 0.09, z), "M_Wood_Light", g, bev=0.008)
        for s in (-1, 1):
            b("Bracket%d%d_ps" % (k, s), (0.03, 0.14, 0.09), (-1.33 + s * 0.68, N - 0.07, z - 0.06), "M_Metal_Black", g)
        top = z + 0.018
        x = -2.05
        i = 0
        while x < -0.6:
            tins = (i // 4 + k) % 2 == 1
            if tins:
                tomato_tin("Tin%d_%d" % (k, i), g, (x + 0.055, N - 0.1, top), rnd.uniform(-40, 40) + 90)
                if i % 3 == 0:
                    tomato_tin("TinUp%d_%d" % (k, i), g, (x + 0.06, N - 0.1, top + 0.129), rnd.uniform(-40, 40) + 90)
                x += 0.118
            else:
                bottle("Wine%d_%d" % (k, i), g, (x + 0.042, N - 0.09 + rnd.uniform(-0.015, 0.015), top), mats[(i + k * 2) % len(mats)], rnd.uniform(0.27, 0.32))
                x += 0.098
            i += 1
    # A sideboard under them, against the wall: plates, oil, a board of bread, the pepper mill.
    b("Side_Body", (1.5, 0.3, 0.72), (-1.38, N - 0.16, 0.36), "M_St_PasGreen", g, bev=0.01)
    b("Side_Top", (1.58, 0.36, 0.04), (-1.38, N - 0.18, 0.74), "M_Wood_Light", g, bev=0.01)
    for i in range(3):
        b("Side_Door%d" % i, (0.44, 0.012, 0.58), (-1.86 + i * 0.48, N - 0.315, 0.37), "M_St_PasGreen", g, bev=0.006)
        sphere("Side_Knob%d" % i, 0.018, (-1.7 + i * 0.48, N - 0.33, 0.5), "M_Gold", g, seg=8, rings=5)
    for i in range(6):
        lathe("Side_Plate%d" % i, [(0, 0), (0.06, 0), (0.11, 0.012), (0.105, 0.016), (0.06, 0.007), (0, 0.007)], (-1.88, N - 0.17, 0.761 + i * 0.011), "M_Ceramic_White", g, segs=22)
    b("Side_Board", (0.34, 0.2, 0.022), (-1.4, N - 0.2, 0.772), "M_Wood_Pine", g, bev=0.006)
    cushion("Side_Loaf", (0.24, 0.11, 0.09), 0.4, (-1.43, N - 0.2, 0.828), "M_St_PasCrust", g, cuts=3, levels=2)
    for i, (x, h, m) in enumerate(((-1.06, 0.26, "M_Cover_Yellow"), (-0.97, 0.22, "M_St_PasBottle"))):
        bottle("Oil%d" % i, g, (x, N - 0.14, 0.76), m, h, False)
    lathe("Pepper_ps", [(0, 0), (0.032, 0), (0.026, 0.07), (0.018, 0.11), (0.028, 0.14), (0.02, 0.17), (0, 0.18)], (-0.76, N - 0.18, 0.76), "M_Wood_Cherry_Dark", g, segs=16)
    # A plait of garlic hanging on the brick beside the shelves.
    cable("Garlic_String", [(-0.4, N - 0.02, 2.2), (-0.4, N - 0.035, 1.7)], 0.006, "M_Wood_Light", g, res=2, bevel_res=0)
    for i in range(9):
        sphere("Garlic%d" % i, 0.037, (-0.4 + (i % 2 - 0.5) * 0.05, N - 0.04, 1.98 - i * 0.04), "M_Paint_Ivory", g, seg=10, rings=7, scale=(1, 0.9, 1.1))
    # The blackboard.
    w, z = 0.7, 1.52
    h = w / atlas_pasta.aspect("board")
    sign("Board_Print", g, "board", w, (0.16, N - 0.022, z), mat="M_St_PasBoard")
    join("Board_Frame", [b("BF_%d" % i, size, pos, "M_Wood_Light", g, bev=0.006) for i, (size, pos) in enumerate((
        ((w + 0.08, 0.04, 0.04), (0.16, N - 0.025, z + h / 2 + 0.018)), ((w + 0.08, 0.04, 0.04), (0.16, N - 0.025, z - h / 2 - 0.018)),
        ((0.04, 0.04, h), (0.16 - w / 2 - 0.018, N - 0.025, z)), ((0.04, 0.04, h), (0.16 + w / 2 + 0.018, N - 0.025, z))))])
    b("Chalk_Ledge", (0.4, 0.06, 0.018), (0.16, N - 0.04, z - h / 2 - 0.046), "M_Wood_Light", g)
    b("Chalk", (0.06, 0.012, 0.012), (0.1, N - 0.05, z - h / 2 - 0.031), "M_Paper_White", g)
    kitchen_door(g, 1.15)
    # A tall plant in the corner.
    lathe("Corner_Pot", [(0, 0), (0.12, 0), (0.17, 0.3), (0.19, 0.32), (0, 0.3)], (1.94, 2.15, 0), "M_Terracotta", g, segs=18)
    rnd = random.Random(5)
    leaves = []
    for i in range(26):
        a, r = i * 2.4, rnd.uniform(0.04, 0.15)
        leaves.append(sphere("Corner_Leaf%d" % i, 0.085, (1.94 + math.cos(a) * r, 2.15 + math.sin(a) * r * 0.8, 0.5 + i * 0.027), "M_St_Cap", g,
                             rot=(0, -rnd.uniform(20, 55), math.degrees(a)), seg=8, rings=5, scale=(1.25, 0.55, 0.1)))
    join("Corner_Leaves", leaves)
    cyl("Corner_Stem", 0.014, 0.75, (1.94, 2.15, 0.28), "M_Wood_Dark", g, verts=6)


def kitchen_door(parent, x):
    g = group("Kitchen_Door", parent, (x, N, 0))
    b("KD_Leaf", (0.8, 0.04, 2.02), (0, -0.02, 1.01), "M_St_PasGreen", g, bev=0.008)
    join("KD_Frame", [b("KD_L", (0.07, 0.09, 2.08), (-0.435, -0.045, 1.04), "M_Wood_Cherry_Dark", g), b("KD_R", (0.07, 0.09, 2.08), (0.435, -0.045, 1.04), "M_Wood_Cherry_Dark", g),
                      b("KD_T", (0.94, 0.09, 0.07), (0, -0.045, 2.11), "M_Wood_Cherry_Dark", g)])
    z = 1.52
    cyl("KD_Light", 0.15, 0.006, (0, -0.045, z), "M_St_PasPorthole", g, rot=(90, 0, 0), anchor="center", verts=36)
    # Somebody's tall hat and shoulders against the light.
    b("KD_Hat", (0.07, 0.002, 0.055), (0.035, -0.0495, z + 0.012), "M_Paper_White", g, bev=0)
    for dx in (-0.025, 0.015, 0.045):
        cyl("KD_Puff%d" % int(dx * 1000 + 100), 0.026, 0.002, (0.02 + dx * 0.9, -0.0505, z + 0.048), "M_Paper_White", g, rot=(90, 0, 0), anchor="center", verts=14)
    cyl("KD_Head", 0.034, 0.002, (0.035, -0.0525, z - 0.043), "M_Plush", g, rot=(90, 0, 0), anchor="center", verts=18)
    b("KD_Shoulder", (0.14, 0.002, 0.05), (0.04, -0.0515, z - 0.103), "M_Paper_White", g, bev=0.001)
    lathe("KD_Ring", [(0.135, 0), (0.185, 0), (0.18, 0.022), (0.165, 0.03), (0.145, 0.028), (0.135, 0.016)], (0, -0.04, z), "M_Gold", g, rot=(90, 0, 0), segs=36)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        sphere("KD_Rivet%d" % i, 0.008, (math.cos(a) * 0.161, -0.07, z + math.sin(a) * 0.161), "M_Metal_Gray", g, seg=8, rings=4)
    b("KD_Push", (0.09, 0.008, 0.28), (-0.29, -0.044, 1.1), "M_St_PasSteel", g, bev=0.003)
    b("KD_Kick", (0.74, 0.008, 0.16), (0, -0.044, 0.1), "M_St_PasSteel", g, bev=0.003)


# ---------------------------------------------------------------- the east and south walls

def framed(name, parent, key, w, z, x=0.0, depth=0.03, mat="M_St_PasSigns"):
    """A picture in a wooden frame on a wall group (local -Y into the room)."""
    h = w / atlas_pasta.aspect(key)
    sign(name + "_Print", parent, key, w, (x, -0.012, z), mat=mat)
    join(name + "_Frame", [b("%s_%d" % (name, i), size, pos, "M_Wood_Cherry", parent, bev=0.01) for i, (size, pos) in enumerate((
        ((w + 0.09, depth, 0.05), (x, -depth / 2, z + h / 2 + 0.022)), ((w + 0.09, depth, 0.05), (x, -depth / 2, z - h / 2 - 0.022)),
        ((0.05, depth, h), (x - w / 2 - 0.022, -depth / 2, z)), ((0.05, depth, h), (x + w / 2 + 0.022, -depth / 2, z))))])


def sconce(name, parent, x, z):
    b(name + "_Plate", (0.07, 0.02, 0.11), (x, -0.012, z), "M_Gold", parent, bev=0.008)
    cable(name + "_Arm", [(x, -0.02, z), (x, -0.1, z - 0.02), (x, -0.11, z + 0.03)], 0.008, "M_Gold", parent, res=4, bevel_res=1)
    lathe(name + "_Shade", [(0.062, 0), (0.04, 0.09), (0.036, 0.088), (0.056, 0.002)], (x, -0.11, z + 0.03), "M_St_Lamp", parent, segs=18)


def east_and_south(root):
    east = facing("East_Wall", root, (X, 0.55, 0), "west")        # local x runs from north to south
    framed("Mirror_ps", east, "mirror", 1.6, 1.52)
    sconce("Sconce_N", east, -1.1, 1.62)
    sconce("Sconce_S", east, 1.1, 1.62)
    framed("Harbour_ps", east, "harbour", 0.46, 1.55, x=1.65)
    south = facing("South_Wall", root, (0, S, 0), "north")        # local x = -world x
    framed("Hills_ps", south, "hills", 0.62, 1.5, x=0.55)
    framed("Harbour2_ps", south, "harbour", 0.4, 1.55, x=1.5)
    # The way in: a door with a lit pane and a bell over it.
    door = group("Entry_ps", south, (-1.2, 0, 0))
    b("Entry_Leaf", (0.86, 0.035, 2.05), (0, -0.018, 1.025), "M_St_PasGreen", door, bev=0.008)
    join("Entry_Frame", [b("EF_L", (0.07, 0.08, 2.1), (-0.465, -0.04, 1.05), "M_Wood_Cherry_Dark", door), b("EF_R", (0.07, 0.08, 2.1), (0.465, -0.04, 1.05), "M_Wood_Cherry_Dark", door),
                         b("EF_T", (1.0, 0.08, 0.07), (0, -0.04, 2.135), "M_Wood_Cherry_Dark", door)])
    b("Entry_Pane", (0.52, 0.006, 0.8), (0, -0.04, 1.45), "M_Window_Dark", door)
    for i in range(3):
        b("Entry_Bar%d" % i, (0.54, 0.012, 0.025), (0, -0.044, 1.18 + i * 0.27), "M_St_PasGreen", door)
    b("Entry_Handle", (0.03, 0.05, 0.16), (0.3, -0.055, 1.0), "M_Gold", door, bev=0.008)
    lathe("Entry_Bell", [(0, 0), (0.045, 0), (0.035, 0.03), (0.012, 0.05), (0, 0.052)], (0.3, -0.09, 2.08), "M_Gold", door, segs=14)
    b("Door_Mat_ps", (0.8, 0.45, 0.012), (0, -0.3, 0.006), "M_Rubber_Black", door)
    # A stand full of coats by the door.
    stand = group("Coat_Stand", root, (1.9, -1.6, 0))
    cyl("CS_Post", 0.025, 1.75, (0, 0, 0), "M_Wood_Cherry_Dark", stand, verts=10)
    cyl("CS_Foot", 0.18, 0.035, (0, 0, 0), "M_Wood_Cherry_Dark", stand, verts=18, bev=0.008)
    sphere("CS_Knob", 0.035, (0, 0, 1.76), "M_Gold", stand, seg=10, rings=6)
    for i, (mat, rot, at) in enumerate((("M_Cover_Red", -90, (-0.07, 0, 1.62)), ("M_Fabric_Cream", 0, (0, 0.07, 1.55)), ("M_Fabric_Navy", -45, (-0.06, 0.06, 1.46)))):
        st.coat("CS_Coat%d" % i, stand, at, 0.38, 0.72 - i * 0.05, mat, (0, 0, rot))
    # Casks and a rack of bottles in the corner by the window.
    corner = group("Cask_ps", root, (-1.85, -1.55, 0))
    lathe("Cask_Body", [(0, 0), (0.22, 0), (0.27, 0.3), (0.22, 0.6), (0, 0.6)], (0, 0, 0), "M_Wood_Cherry", corner, segs=20)
    for i, (z, r) in enumerate(((0.08, 0.235), (0.3, 0.272), (0.52, 0.235))):
        st.ring("Cask_Hoop%d" % i, corner, (0, 0, z), r, 0.01, "M_Metal_Black", "z", 20)
    bottle("Cask_Bottle", corner, (0.04, 0.05, 0.6), "M_St_PasBottle", 0.32)
    candle("Cask_Candle", corner, (-0.09, -0.04, 0.6), "Flame_Cask_ps")


MARKS = {
    "eye_ps": (-1.15, -0.28, 1.14), "arin_ps": (-1.15, 1.22, 0.0), "table_ps": (-1.15, 0.45, 0.76), "window_ps": (-2.2, 0.35, 1.4),
    "room_ps": (0.9, 1.9, 1.2), "eye_window_ps": (-1.5, 0.05, 1.3), "watch_ps": (WATCH[0], WATCH[1], TOP + 0.022),
}


def build(root):
    shell(root)
    window(root)
    their_table(root)
    pendant("Lamp1_ps", root, MINE[0], MINE[1])
    other_tables(root)
    north_wall(root)
    east_and_south(root)
    for n, p in MARKS.items():
        st.mark(root, n, p)
    # Names are unique over all the sets: what has not the set's suffix gets it (the game's own names stay).
    for ob in list(bpy.data.objects):
        if ob is not root and not ob.name.endswith("_ps") and ob.name not in ("GLOW_Candle", "PROP_PhoneP", "PROP_WatchP"):
            ob.name += "_ps"


N_ = {"time": "NIGHT"}
SHOTS = [("arin", "eye_ps", (-1.15, 1.22, 1.1), N_), ("table", "eye_ps", "table_ps", N_), ("window", "eye_ps", "window_ps", N_),
         ("room", "eye_ps", "room_ps", N_), ("lane", "eye_window_ps", "window_ps", N_), ("watch", (-0.86, 0.17, 0.9), "watch_ps", N_), ("watch_near", (-0.87, 0.255, 0.83), "watch_ps", N_),
         ("wide", (1.9, -1.65, 2.25), (-0.9, 0.9, 0.8), N_), ("wide_south", (-1.9, 2.0, 2.2), (0.8, -0.6, 0.8), N_),
         ("sides", (-0.1, 0.1, 1.35), "arin_ps", N_), ("door", (0.2, 0.5, 1.4), (1.1, 2.4, 1.35), N_)]
