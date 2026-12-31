"""Chapter 3's station: the concourse of Yeongdeungpo Station, Friday 4 December 2026, in a low afternoon sun.

Built and exported through story_sets.py:
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- station [--preview OUT_DIR]

The player comes in from the west (-X) and looks east. North (+Y): the coin lockers and the police window. South: the
kiosk and the public phones. East: the ticket gates, the departures board, the clock and the way down.

What the game moves by name: DOOR_Locker17 (origin on its hinge; a positive turn about +Z opens it into the hall),
PROP_Envelope17, PROP_RingPhone (RingPhone_Screen), PROP_Payphone, BOARD_Departures, CLOCKS_Hour / Minute / Second.
"""
import math
import random

import bpy
from mathutils import Matrix

import atlas_station
import atlas_story
import story_sets as st
from dcm import box, cable, cylinder, group, join, lathe, plane, sphere, uv_job
from props import card, flat

A = atlas_station.region

W, E, END = -6.0, 7.3, 11.0      # the glass front, the line of the gates, the far end of the passage
Y, H = 4.0, 4.2                  # half the hall's width, the ceiling
STAIRS = (8.8, 10.6, 1.6)        # the stairwell: from x, to x, half its width

LOCKER_W, LOCKER_H, LOCKER_Z, LOCKER_Y = 0.44, 0.54, 0.24, 3.5
PANEL = 4 * LOCKER_W             # the payment panel stands after the fourth column
PANEL_W = 0.6

CAMERA = (3.66, 3.62, 2.76)      # the security camera beside the lockers' sign, on a half column
PILLARS = ((-3.4, 2.2), (-3.6, -1.9), (2.8, -1.6), (4.9, 2.2), (4.9, -2.3))
GATES = [-2.9 + i * 1.15 for i in range(6)]
SHUT_LANE = 2


def b(name, size, pos, mat, parent, rot=(0, 0, 0), bev=0.004):
    """A box with a one-step bevel: the set has hundreds of them."""
    return box(name, size, pos, mat, parent, rot=rot, bev=bev, segs=1)


def cyl(name, r, h, pos, mat, parent, rot=(0, 0, 0), verts=12, anchor="bottom", bev=0.0):
    return cylinder(name, r, h, pos, mat, parent, rot=rot, verts=verts, anchor=anchor, bev=bev, segs=1)


def sign(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_StnSigns"):
    """A print from the station's atlas, `w` metres wide, facing local -Y."""
    return card(name, parent, w, w / atlas_station.aspect(key), pos, rot, mat, A(key))


def framed(name, parent, key, w, pos, mat="M_St_StnSigns", board="M_Metal_Gray", depth=0.03):
    """The same on a slab: pos is the middle of its back, on a wall or a post."""
    h = w / atlas_station.aspect(key)
    x, y, z = pos
    b(name + "_Board", (w + 0.05, depth, h + 0.05), (x, y - depth / 2, z), board, parent)
    sign(name + "_Print", parent, key, w, (x, y - depth - 0.002, z), mat=mat)


def facing(name, parent, pos, toward):
    """A group whose local -Y looks south, north, east or west."""
    return group(name, parent, pos, (0, 0, {"south": 0, "north": 180, "east": 90, "west": -90}[toward]))


def view(name, parent, w, h, pos, mat, toward):
    p = plane(name, w, h, pos, mat, parent, rot=(90, 0, {"south": 0, "north": 180, "east": 90, "west": -90}[toward]))
    uv_job(p, "planar_local", rect=(0, 0, 1, 1))
    return p


# ---------------------------------------------------------------- the shell

def shell(root):
    g = group("Station_Shell", root)
    x0, x1, sw = STAIRS
    for i, (a, c, d, e) in enumerate(((W, x0, -Y, Y), (x0, x1, -Y, -sw), (x0, x1, sw, Y), (x1, END, -Y, Y))):
        st.surface("Floor%d" % i, (c - a, e - d, 0.1), ((a + c) / 2, (d + e) / 2, -0.05), "M_St_Terrazzo", g, 1.2)
    st.surface("Ceiling", (END - W + 0.2, 2 * Y + 0.2, 0.1), ((W + END) / 2, 0, H + 0.05), "M_St_StnCeiling", g, 1.0)
    for side, y in (("N", Y), ("S", -Y)):
        s = 1 if side == "N" else -1
        st.surface("Wall%s_Low" % side, (END - W, 0.12, 1.2), ((W + END) / 2, y + s * 0.06, 0.6), "M_St_StnTileOchre", g, 0.8)
        st.surface("Wall%s_Up" % side, (END - W, 0.12, H - 1.2), ((W + END) / 2, y + s * 0.06, 1.2 + (H - 1.2) / 2), "M_St_StnWall", g, 1.0)
        trim = [b("Wall%s_Rail" % side, (END - W, 0.03, 0.07), ((W + END) / 2, y - s * 0.015, 1.22), "M_St_StnBeam", g),
                b("Wall%s_Skirt" % side, (END - W, 0.025, 0.1), ((W + END) / 2, y - s * 0.012, 0.05), "M_St_StnBeam", g),
                b("Wall%s_Cornice" % side, (END - W, 0.08, 0.14), ((W + END) / 2, y - s * 0.04, H - 0.07), "M_St_StnBeam", g)]
        # Half columns up the wall, between the high windows.
        for i, x in enumerate((-4.3, -1.7, 1.0, 3.7, 6.3, 8.9)):
            trim.append(b("Wall%s_Rib%d" % (side, i), (0.2, 0.07, H - 1.34), (x, y - s * 0.035, 1.25 + (H - 1.34) / 2), "M_St_StnCeiling", g, bev=0.01))
        join("Wall%s_Trim" % side, trim)
        # High windows with the afternoon sky in them.
        for i, x in enumerate((-3.0, -0.35, 2.35, 5.0, 7.6)):
            wg = facing("HighWindow%s%d" % (side, i), g, (x, y - s * 0.012, 3.22), "south" if side == "N" else "north")
            p = plane("High%s%d_Sky" % (side, i), 1.6, 0.8, (0, 0, 0), "M_St_SkyDay", wg, rot=(90, 0, 0))
            uv_job(p, "planar_local", rect=(0.02, 0.1, 0.48, 0.9))
            bars = [b("High%s%d_T" % (side, i), (1.7, 0.05, 0.06), (0, -0.02, 0.43), "M_PVC", wg),
                    b("High%s%d_B" % (side, i), (1.76, 0.1, 0.06), (0, -0.04, -0.43), "M_PVC", wg)]
            bars += [b("High%s%d_V%d" % (side, i, k), (0.05, 0.04, 0.82), ((k - 1.5) * 0.53, -0.018, 0), "M_PVC", wg) for k in range(4)]
            join("High%s%d_Frame" % (side, i), bars)
    beams = [b("Beam%d" % i, (0.24, 2 * Y, 0.22), (x, 0, H - 0.11), "M_St_StnBeam", g, bev=0.015) for i, x in enumerate((-4.0, -1.2, 1.6, 4.4))]
    join("Beams", beams)
    for i, x in enumerate((-2.6, 0.3, 3.0, 5.7)):
        for j, y in enumerate((-1.9, 1.9)):
            st.tube_light("Lamp%d_%d" % (i, j), g, (x, y, 3.75), length=1.8, chain=0.4)


def pillar(root, i, x, y):
    g = group("Pillar%d" % i, root, (x, y, 0))
    st.surface("Pillar%d_Low" % i, (0.55, 0.55, 1.2), (0, 0, 0.6), "M_St_StnTileLow", g, 0.6)
    st.surface("Pillar%d_Up" % i, (0.52, 0.52, H - 1.2), (0, 0, 1.2 + (H - 1.2) / 2), "M_St_StnTileUp", g, 0.6)
    join("Pillar%d_Bands" % i, [b("Pillar%d_Base" % i, (0.6, 0.6, 0.1), (0, 0, 0.05), "M_St_StnBeam", g, bev=0.012),
                                b("Pillar%d_Belt" % i, (0.58, 0.58, 0.07), (0, 0, 1.22), "M_St_StnBeam", g, bev=0.012),
                                b("Pillar%d_Cap" % i, (0.66, 0.66, 0.16), (0, 0, H - 0.3), "M_St_StnBeam", g, bev=0.02)])
    return g


def pillars(root):
    made = [pillar(root, i, x, y) for i, (x, y) in enumerate(PILLARS)]
    # What people hang on them: a fire extinguisher, small posters.
    g = facing("Pillar_Ext", made[2], (-0.28, 0, 0), "west")
    b("Ext_Box", (0.28, 0.06, 0.6), (0, -0.03, 0.62), "M_Plastic_Red", g, bev=0.01)
    cyl("Ext_Bottle", 0.065, 0.36, (0, -0.1, 0.42), "M_Plastic_Red", g, verts=14, bev=0.02)
    cable("Ext_Hose", [(0, -0.1, 0.79), (0.09, -0.12, 0.74), (0.08, -0.14, 0.55)], 0.012, "M_Plastic_Black", g, res=3, bevel_res=1)
    for i, key, w, k in ((0, "ad_festival", 0.4, 0), (3, "ad_bank", 0.4, 3), (4, "map", 0.46, 4), (1, "ad_bank", 0.4, 1), (2, "ad_festival", 0.36, 2)):
        side = facing("Pillar%d_Ad" % i, made[k], (-0.262, 0, 0), "west")
        framed("PAd%d" % i, side, key, w, (0, 0, 1.75), board="M_Wood_Dark", depth=0.015)
    for k in (0, 2, 3):
        side = facing("Pillar%d_South" % k, made[k], (0, -0.262, 0), "south")
        framed("PSouth%d" % k, side, "ad_festival" if k != 2 else "ad_bank", 0.36, (0, 0, 1.75), board="M_Wood_Dark", depth=0.015)


# ---------------------------------------------------------------- the coin lockers

def column_x(col):
    return col * LOCKER_W + (PANEL_W if col > 3 else 0)


def locker_front(name, parent, col, row, at):
    """One door's leaf, print and latch, its middle at `at`, the front face toward -Y."""
    x, y, z = at
    parts = [b(name + "_Leaf", (LOCKER_W - 0.012, 0.02, LOCKER_H - 0.012), (x, y + 0.01, z), "M_St_StnLocker", parent, bev=0.005)]
    card(name + "_Face", parent, LOCKER_W - 0.03, LOCKER_H - 0.03, (x, y - 0.002, z), (0, 0, 0), "M_St_StnSigns", atlas_station.door(col, row))
    latch = b(name + "_Latch", (0.022, 0.022, 0.075), (x - LOCKER_W * 0.38, y - 0.012, z - 0.02), "M_Metal_Chrome", parent, bev=0.005)
    return parts + [latch]       # the print stays by itself: its picture is mapped at the end


def lockers(root):
    g = group("Lockers", root)
    y0, y1 = LOCKER_Y + 0.02, Y
    top = LOCKER_Z + 3 * LOCKER_H
    end = column_x(7) + LOCKER_W
    hole0, hole1 = column_x(5), column_x(5) + LOCKER_W
    z0, z1 = LOCKER_Z + LOCKER_H, LOCKER_Z + 2 * LOCKER_H
    deep, mid = y1 - y0, (y0 + y1) / 2
    # The cabinet, left open behind door 17.
    join("Locker_Body", [b("LB_Left", (hole0, deep, top), (hole0 / 2, mid, top / 2), "M_St_StnLocker", g, bev=0),
                         b("LB_Right", (end - hole1, deep, top), ((hole1 + end) / 2, mid, top / 2), "M_St_StnLocker", g, bev=0),
                         b("LB_Below", (hole1 - hole0, deep, z0), ((hole0 + hole1) / 2, mid, z0 / 2), "M_St_StnLocker", g, bev=0),
                         b("LB_Above", (hole1 - hole0, deep, top - z1), ((hole0 + hole1) / 2, mid, (z1 + top) / 2), "M_St_StnLocker", g, bev=0)])
    cx, cz, t = (hole0 + hole1) / 2, (z0 + z1) / 2, 0.006
    join("Locker17_Inside", [b("L17_Floor", (LOCKER_W, deep - 0.03, t), (cx, mid - 0.015, z0 + t / 2), "M_St_StnLockerDark", g, bev=0),
                             b("L17_Roof", (LOCKER_W, deep - 0.03, t), (cx, mid - 0.015, z1 - t / 2), "M_St_StnLockerDark", g, bev=0),
                             b("L17_SideL", (t, deep - 0.03, LOCKER_H), (hole0 + t / 2, mid - 0.015, cz), "M_St_StnLockerDark", g, bev=0),
                             b("L17_SideR", (t, deep - 0.03, LOCKER_H), (hole1 - t / 2, mid - 0.015, cz), "M_St_StnLockerDark", g, bev=0),
                             b("L17_Back", (LOCKER_W, 0.03, LOCKER_H), (cx, y1 - 0.015, cz), "M_St_StnLockerDark", g, bev=0)])
    parts = []
    for col in range(8):
        for row in range(3):
            if (col, row) == (5, 1):
                continue
            z = LOCKER_Z + (2.5 - row) * LOCKER_H
            parts += locker_front("Locker%d_%d" % (col, row), g, col, row, (column_x(col) + LOCKER_W / 2, LOCKER_Y, z))
    join("Locker_Doors", parts)
    door = group("DOOR_Locker17", root, (hole1 - 0.002, LOCKER_Y, cz))
    join("Door17_Mesh", locker_front("Door17", door, 5, 1, (-LOCKER_W / 2 + 0.004, 0, 0)))
    join("Door17_Inner", [b("D17_Panel", (LOCKER_W - 0.09, 0.006, LOCKER_H - 0.09), (-LOCKER_W / 2 + 0.004, 0.022, 0), "M_Metal_Gray", door),
                          b("D17_Lockbox", (0.07, 0.022, 0.11), (-LOCKER_W * 0.86, 0.034, -0.02), "M_Metal_Chrome", door, bev=0.006),
                          b("D17_Bolt", (0.04, 0.012, 0.022), (-LOCKER_W * 0.97, 0.034, -0.02), "M_Metal_Chrome", door),
                          b("D17_HingeA", (0.025, 0.012, 0.08), (-0.018, 0.028, 0.17), "M_Metal_Chrome", door),
                          b("D17_HingeB", (0.025, 0.012, 0.08), (-0.018, 0.028, -0.17), "M_Metal_Chrome", door)]
         + [b("D17_Vent%d" % k, (0.18, 0.004, 0.012), (-LOCKER_W / 2, 0.026, -0.14 - k * 0.03), "M_Plastic_Black", door, bev=0) for k in range(3)])
    cyl("Door17_Lock", 0.016, 0.012, (-LOCKER_W * 0.88, -0.006, -0.02), "M_Gold", door, rot=(90, 0, 0), anchor="center")
    b("Locker_Plinth", (end + 0.04, deep, 0.12), (end / 2, mid - 0.012, 0.06), "M_Plastic_Black", g)
    b("Locker_Cap", (end + 0.1, deep + 0.06, 0.07), (end / 2, mid - 0.02, top + 0.035), "M_St_StnBeam", g, bev=0.012)
    b("Locker_Kick", (end, 0.022, 0.11), (end / 2, LOCKER_Y + 0.02, 0.18), "M_Metal_Gray", g)
    # The payment panel between the fourth and fifth columns.
    px = PANEL + PANEL_W / 2
    b("Pay_Column", (PANEL_W - 0.02, 0.03, top - 0.14), (px, LOCKER_Y + 0.008, (top + 0.14) / 2), "M_St_StnBeam", g, bev=0.008)
    sign("Pay_Panel", g, "paypanel", 0.42, (px, LOCKER_Y - 0.01, 1.22), mat="M_St_StnSignsGlow")
    b("Pay_Shelf", (0.44, 0.07, 0.03), (px, LOCKER_Y - 0.035, 0.87), "M_Metal_Chrome", g, bev=0.008)
    b("Pay_Reader", (0.13, 0.04, 0.09), (px + 0.09, LOCKER_Y - 0.03, 0.73), "M_Plastic_Black", g, bev=0.008)
    sphere("Pay_LED", 0.009, (px + 0.09, LOCKER_Y - 0.052, 0.75), "M_LED_Green", g, seg=8, rings=5)
    b("Pay_Slot", (0.13, 0.014, 0.022), (px - 0.09, LOCKER_Y - 0.012, 0.73), "M_Plastic_Black", g)
    framed("Locker_Sign", g, "lockersign", 2.4, (end / 2, Y - 0.02, 2.28), mat="M_St_StnSignsGlow", board="M_St_StnBeam", depth=0.06)
    # Things left on top: a carton, a folded mat.
    b("Top_Carton", (0.46, 0.34, 0.26), (0.5, 3.76, top + 0.2), "M_Kraft", g, rot=(0, 0, 7), bev=0.008)
    b("Top_Tape", (0.47, 0.07, 0.004), (0.5, 3.76, top + 0.332), "M_Tape", g, rot=(0, 0, 7), bev=0)
    for i in range(3):
        cyl("Top_Roll%d" % i, 0.05, 0.6, (3.4 + i * 0.03, 3.72 + i * 0.08, top + 0.12 + (i == 2) * 0.08), "M_Cover_Blue" if i else "M_Cover_Yellow", g, rot=(0, 90, 0), anchor="center")
    # A camera over them, turned to whoever stands there.
    b("Cam_Plate", (0.13, 0.03, 0.13), (CAMERA[0] + 0.05, Y - 0.085, CAMERA[2] + 0.14), "M_Metal_Gray", g, bev=0.008)
    cable("Cam_Arm", [(CAMERA[0] + 0.05, Y - 0.10, CAMERA[2] + 0.14), (CAMERA[0] + 0.05, Y - 0.22, CAMERA[2] + 0.14), (CAMERA[0] + 0.04, CAMERA[1] + 0.05, CAMERA[2] + 0.04)], 0.014, "M_Metal_Gray", g, res=5)
    cam = group("Locker_Camera", g, CAMERA, (25, 0, -50))
    b("Cam_Body", (0.11, 0.25, 0.10), (0, 0, 0), "M_Plastic_White", cam, bev=0.018)
    b("Cam_Hood", (0.13, 0.30, 0.016), (0, -0.035, 0.062), "M_Plastic_White", cam, bev=0.006)
    b("Cam_Face", (0.092, 0.012, 0.082), (0, -0.127, 0), "M_Plastic_Black", cam, bev=0.006)
    cyl("Cam_Lens", 0.030, 0.02, (0, -0.138, 0.002), "M_Metal_Chrome", cam, rot=(90, 0, 0), anchor="center")
    cyl("Cam_Glass", 0.021, 0.024, (0, -0.139, 0.002), "M_Plastic_Black", cam, rot=(90, 0, 0), anchor="center")
    sphere("Cam_LED", 0.008, (0.034, -0.135, -0.028), "M_LED_Red", cam, seg=8, rings=5)
    # What is in number 17.
    env = group("PROP_Envelope17", root, (cx + 0.035, 3.79, z0 + 0.007), (-14, 0, -5))
    b("Env_Body", (0.31, 0.05, 0.12), (0, 0, 0.06), "M_Kraft", env, bev=0.02)
    sign("Env_Print", env, "envelope", 0.29, (0, -0.0265, 0.06))
    b("Env_Band", (0.028, 0.055, 0.123), (0.115, 0, 0.0605), "M_Paper_White", env)
    ph = group("PROP_RingPhone", root, (cx - 0.075, 3.63, z0 + 0.007), (0, 0, 10))
    b("RingPhone_Body", (0.082, 0.17, 0.011), (0, 0, 0.0055), "M_Plastic_Black", ph, bev=0.004)
    screen = plane("RingPhone_Screen", 0.071, 0.151, (0, 0, 0.0117), "M_St_StnSignsGlow", ph)
    uv_job(screen, "planar_local", rect=A("ringphone"))


# ---------------------------------------------------------------- the police window

def police(root):
    g = group("PoliceBox", root)
    x0, x1, y0 = 5.5, 7.05, 3.1
    cx = (x0 + x1) / 2
    st.surface("Police_Low", (x1 - x0, 0.12, 1.05), (cx, y0 + 0.06, 0.525), "M_St_StnTileLow", g, 0.6)
    frame = [b("Police_PostL", (0.2, 0.12, 1.12), (x0 + 0.1, y0 + 0.06, 1.61), "M_St_StnBeam", g),
             b("Police_PostR", (0.16, 0.12, 1.12), (x1 - 0.08, y0 + 0.06, 1.61), "M_St_StnBeam", g),
             b("Police_Fascia", (x1 - x0, 0.14, 0.46), (cx, y0 + 0.05, 2.4), "M_St_StnBeam", g, bev=0.012),
             b("Police_Roof", (x1 - x0 + 0.1, Y - y0 + 0.08, 0.09), (cx, (y0 + Y) / 2 - 0.04, 2.675), "M_St_StnBeam", g, bev=0.015),
             b("Police_SideL", (0.08, Y - y0 - 0.12, 2.63), (x0 + 0.04, (y0 + Y) / 2 + 0.06, 1.315), "M_St_StnBeam", g),
             b("Police_SideR", (0.08, Y - y0 - 0.12, 2.63), (x1 - 0.04, (y0 + Y) / 2 + 0.06, 1.315), "M_St_StnBeam", g)]
    join("Police_Frame", frame)
    b("Police_Counter", (1.3, 0.3, 0.045), (cx + 0.02, y0 - 0.05, 1.07), "M_Wood_Light", g, bev=0.012)
    framed("Police_Sign", g, "policesign", 1.34, (cx, y0 - 0.02, 2.4), mat="M_St_StnSignsGlow", depth=0.03)
    # Inside, lit: the back wall, a desk lamp's glow, a monitor, the officer's cap and coat.
    b("Police_Back", (x1 - x0 - 0.16, 0.02, 2.0), (cx, Y - 0.012, 1.6), "M_St_DeskGlow", g, bev=0)
    b("Police_Shelf", (0.8, 0.2, 0.025), (cx + 0.15, Y - 0.12, 1.66), "M_Wood_Dark", g)
    for i in range(6):
        b("Police_File%d" % i, (0.055, 0.17, 0.22), (cx - 0.15 + i * 0.066, Y - 0.12, 1.785), ("M_Cover_Blue", "M_Cover_Red", "M_Paper_Envelope")[i % 3], g)
    b("Police_Monitor", (0.34, 0.05, 0.25), (cx + 0.25, y0 + 0.42, 1.3), "M_Plastic_Black", g, rot=(0, 0, 14), bev=0.01)
    b("Police_Stand", (0.06, 0.05, 0.14), (cx + 0.25, y0 + 0.43, 1.12), "M_Plastic_Black", g)
    b("Police_Desk", (1.2, 0.4, 0.05), (cx, y0 + 0.42, 1.03), "M_Wood_Dark", g)
    cap = group("Police_Cap", g, (x0 + 0.42, Y - 0.1, 1.72))
    lathe("Cap_Top", [(0, 0), (0.09, 0), (0.13, 0.05), (0.12, 0.075), (0, 0.085)], (0, 0, 0), "M_Fabric_Navy", cap, segs=16)
    b("Cap_Peak", (0.16, 0.08, 0.014), (0, -0.11, 0.008), "M_Plastic_Black", cap, bev=0.004)
    lathe("Police_Lamp", [(0, 0), (0.055, 0), (0.02, 0.02), (0.012, 0.22), (0.08, 0.2), (0.05, 0.28), (0, 0.29)], (x0 + 0.34, y0 + 0.3, 1.055), "M_Cover_Yellow", g, segs=14)
    b("Police_Glass", (1.2, 0.006, 1.06), (cx + 0.02, y0 + 0.07, 1.64), "M_St_StnGlass", g, bev=0)
    st.ring("Police_Speak", g, (cx - 0.05, y0 + 0.062, 1.38), 0.07, 0.008, "M_Metal_Chrome", "y", 14)
    join("Police_Slots", [b("Police_Slot%d" % i, (0.08, 0.006, 0.008), (cx - 0.05, y0 + 0.062, 1.355 + i * 0.025), "M_Metal_Chrome", g, bev=0) for i in range(3)])
    # Blinds let half way down.
    slats = [b("Blind%d" % i, (1.17, 0.035, 0.04), (cx + 0.02, y0 + 0.11, 2.13 - i * 0.052), "M_Paper_Envelope", g, rot=(30, 0, 0), bev=0) for i in range(9)]
    slats.append(b("Blind_Bar", (1.19, 0.04, 0.03), (cx + 0.02, y0 + 0.11, 1.665), "M_Metal_Gray", g))
    join("Police_Blinds", slats)
    cable("Blind_Cord", [(x0 + 0.27, y0 + 0.03, 2.1), (x0 + 0.27, y0 + 0.0, 1.5)], 0.004, "M_Paper_White", g, res=2, bevel_res=1)
    lathe("Police_Bell", [(0, 0), (0.05, 0), (0.042, 0.03), (0.012, 0.05), (0, 0.055)], (x1 - 0.36, y0 - 0.08, 1.092), "M_Gold", g, segs=16)
    b("Police_Forms", (0.2, 0.15, 0.012), (x0 + 0.45, y0 - 0.07, 1.098), "M_Paper_White", g, rot=(0, 0, 9))
    sphere("Police_Beacon", 0.075, (cx, y0 + 0.14, 2.74), "M_LED_Red", g, seg=12, rings=7)


# ---------------------------------------------------------------- the north wall and the south wall

def vending(root, name, x, y, toward):
    g = facing(name, root, (x, y, 0), toward)
    b(name + "_Body", (0.9, 0.66, 1.86), (0, 0, 0.93), "M_Plastic_Red", g, bev=0.02)
    card(name + "_Front", g, 0.82, 1.64, (0, -0.333, 0.98), (0, 0, 0), "M_St_BusLed", atlas_story.region("vending"))
    for s in (-1, 1):
        b("%s_Foot%d" % (name, s), (0.1, 0.56, 0.03), (s * 0.36, 0, 0.015), "M_Plastic_Black", g)


def plant(root, name, x, y, seed):
    rnd = random.Random(seed)
    g = group(name, root, (x, y, 0))
    lathe(name + "_Pot", [(0, 0), (0.15, 0), (0.2, 0.36), (0.22, 0.38), (0.19, 0.4), (0, 0.39)], (0, 0, 0), "M_Ceramic_Blue", g, segs=18)
    leaves = []
    for i in range(22):
        a, tilt, z = rnd.uniform(0, 6.3), rnd.uniform(18, 62), 0.42 + i * 0.024
        r = 0.08 + rnd.uniform(0, 0.08)
        leaf = sphere("%s_Leaf%d" % (name, i), 0.14, (math.cos(a) * r, math.sin(a) * r, z + rnd.uniform(0, 0.15)), "M_Backpack", g,
                      rot=(0, -tilt, math.degrees(a)), seg=8, rings=5, scale=(1.25, 0.42, 0.09))
        leaves.append(leaf)
    join(name + "_Leaves", leaves)
    cyl(name + "_Stem", 0.014, 0.6, (0, 0, 0.36), "M_Wood_Dark", g, verts=6)


def north_wall(root):
    g = group("NorthSide", root)
    wall = facing("North_Wall", g, (0, Y, 0), "south")
    framed("Ad_Concert", wall, "ad_festival", 0.72, (-3.0, 0, 1.78), board="M_Wood_Dark")
    framed("Ad_Bank", wall, "ad_bank", 0.72, (-2.15, 0, 1.78), board="M_Wood_Dark")
    framed("Route_Map", wall, "map", 0.9, (4.83, 0, 1.68), board="M_St_StnBeam")
    # The restrooms, at the west end.
    for i, x in enumerate((-5.15, -4.25)):
        b("WC_Door%d" % i, (0.78, 0.03, 2.1), (x, -0.015, 1.05), "M_St_StnPhone", wall, bev=0.008)
        st.casing("WC_Case%d" % i, wall, x, -0.025, 0.78, 2.1, 0.05, "M_PVC", 0.05)
        b("WC_Handle%d" % i, (0.03, 0.05, 0.16), (x + 0.28, -0.055, 1.05), "M_Metal_Chrome", wall)
        sphere("WC_Sign%d" % i, 0.07, (x, -0.035, 1.68), "M_Plastic_Blue" if i else "M_Plastic_Red", wall, seg=12, rings=7, scale=(1, 0.18, 1))
    framed("Toilet_Sign", wall, "toilets", 0.8, (-4.7, -0.04, 2.45), board="M_St_StnBeam")
    vending(g, "Vending_N", -1.05, 3.66, "south")
    plant(g, "Plant_N", -0.34, 3.68, 4)
    stool = group("Waiting_N", g, (-2.55, 3.66, 0))
    join("WaitN_Mesh", [b("WN_Seat", (1.2, 0.36, 0.06), (0, 0, 0.43), "M_Wood_Light", stool, bev=0.015)]
         + [b("WN_Leg%d" % s, (0.07, 0.3, 0.4), (s * 0.48, 0, 0.2), "M_Metal_Black", stool) for s in (-1, 1)])
    b("WN_Parcel", (0.3, 0.24, 0.18), (-2.82, 3.66, 0.55), "M_Kraft", g, rot=(0, 0, -12), bev=0.008)


def south_wall(root):
    g = group("SouthSide", root)
    wall = facing("South_Wall", g, (0, -Y, 0), "north")     # local x = -world x here
    framed("Ad_Bank_S", wall, "ad_bank", 0.7, (-0.62, 0, 1.75), board="M_Wood_Dark")
    framed("Ad_Concert_S", wall, "ad_festival", 0.7, (-5.05, 0, 1.75), board="M_Wood_Dark")
    framed("Route_Map_S", wall, "map", 1.0, (4.4, 0, 1.7), board="M_St_StnBeam")
    atm = facing("ATM", g, (4.1, -3.78, 0), "north")
    b("ATM_Body", (0.85, 0.42, 1.5), (0, 0, 0.75), "M_Metal_Gray", atm, bev=0.02)
    b("ATM_Hood", (0.95, 0.52, 0.09), (0, -0.04, 2.0), "M_Plastic_Blue", atm, bev=0.02)
    for s in (-1, 1):
        b("ATM_Cheek%d" % s, (0.05, 0.5, 2.0), (s * 0.45, -0.03, 1.0), "M_Plastic_Blue", atm, bev=0.012)
    framed("ATM_Sign", atm, "atm", 0.8, (0, -0.21, 1.78))
    b("ATM_Screen", (0.4, 0.02, 0.3), (0, -0.215, 1.22), "M_Window_Dark", atm)
    b("ATM_Keys", (0.44, 0.14, 0.04), (0, -0.26, 0.95), "M_Metal_Chrome", atm, rot=(14, 0, 0), bev=0.008)
    b("ATM_Slot", (0.3, 0.02, 0.03), (0, -0.215, 0.78), "M_Plastic_Black", atm)
    vending(g, "Vending_S", 5.9, -3.66, "north")
    plant(g, "Plant_S", 3.55, -3.7, 9)
    plant(g, "Plant_S2", -4.1, -3.68, 17)
    bn = facing("Bins_S", g, (-3.55, -3.72, 0), "north")
    for i, m in enumerate(("M_Plastic_Teal", "M_Plastic_Blue")):
        b("Sort_Body%d" % i, (0.36, 0.36, 0.86), (i * 0.4 - 0.2, 0, 0.43), m, bn, bev=0.03)
        b("Sort_Hole%d" % i, (0.22, 0.02, 0.09), (i * 0.4 - 0.2, -0.18, 0.7), "M_Plastic_Black", bn)


# ---------------------------------------------------------------- the kiosk

def kiosk(root):
    g = group("Kiosk", root)
    x0, x1, front = -3.0, 0.0, -2.95
    cx = (x0 + x1) / 2
    rnd = random.Random(8)
    st.surface("Kiosk_Counter", (x1 - x0, 0.34, 0.9), (cx, front - 0.17, 0.45), "M_St_StnTileOchre", g, 0.8)
    b("Kiosk_Top", (x1 - x0 + 0.08, 0.46, 0.05), (cx, front - 0.15, 0.925), "M_Wood_Light", g, bev=0.012)
    frame = [b("Kiosk_PostL", (0.1, 0.1, 2.3), (x0 + 0.05, front - 0.05, 1.15), "M_St_StnBeam", g),
             b("Kiosk_PostR", (0.1, 0.1, 2.3), (x1 - 0.05, front - 0.05, 1.15), "M_St_StnBeam", g),
             b("Kiosk_SideL", (0.08, Y + front - 0.1, 2.3), (x0 + 0.033, (-Y + front - 0.1) / 2, 1.15), "M_St_StnBeam", g),
             b("Kiosk_SideR", (0.08, Y + front - 0.1, 2.3), (x1 - 0.033, (-Y + front - 0.1) / 2, 1.15), "M_St_StnBeam", g),
             b("Kiosk_Roof", (x1 - x0 + 0.16, Y + front + 0.1, 0.1), (cx, (-Y + front) / 2 + 0.05, 2.62), "M_St_StnBeam", g, bev=0.02),
             b("Kiosk_Fascia", (x1 - x0, 0.08, 0.42), (cx, front, 2.37), "M_St_StnBeam", g)]
    join("Kiosk_Frame", frame)
    face = facing("Kiosk_Face", g, (cx, front + 0.042, 0), "north")
    framed("Kiosk_Sign", face, "kiosksign", 2.6, (0, 0, 2.38), mat="M_St_StnSignsGlow", depth=0.02)
    # A striped awning's edge under the sign.
    stripes = [b("Awning%d" % i, (0.2, 0.3, 0.025), (x0 + 0.1 + i * 0.2, front + 0.14, 2.09), "M_Plastic_Red" if i % 2 else "M_Paper_White", g, rot=(-24, 0, 0), bev=0) for i in range(15)]
    join("Kiosk_Awning", stripes)
    counter = facing("Kiosk_CounterFace", g, (cx, front + 0.004, 0), "north")
    framed("Kiosk_Prices", counter, "prices", 0.86, (-0.55, 0, 0.56), depth=0.015)
    # Shelves of packets at the back.
    mats = ("M_Cover_Red", "M_Cover_Yellow", "M_Cover_Blue", "M_Plastic_Teal", "M_Paper_Envelope", "M_Plastic_Pink", "M_Backpack")
    goods = []
    for k, z in enumerate((0.95, 1.35, 1.75)):
        b("Kiosk_Shelf%d" % k, (2.0, 0.24, 0.03), (-1.05, -Y + 0.14, z), "M_Wood_Light", g)
        x = -2.0
        i = 0
        while x < -0.14:
            w, h = rnd.uniform(0.09, 0.17), rnd.uniform(0.16, 0.3)
            goods.append(b("Packet%d_%d" % (k, i), (w - 0.012, 0.09, h), (x + w / 2, -Y + 0.14 + rnd.uniform(-0.03, 0.05), z + 0.015 + h / 2), mats[(i * 3 + k) % len(mats)], g, bev=0.012))
            x += w
            i += 1
    join("Kiosk_Packets", goods)
    # The drinks fridge at the west end.
    fr = group("Fridge", g, (-2.55, -3.62, 0))
    b("Fridge_Back", (0.72, 0.04, 1.9), (0, -0.28, 0.95), "M_Plastic_White", fr)
    for s in (-1, 1):
        b("Fridge_Side%d" % s, (0.05, 0.56, 1.9), (s * 0.36, 0, 0.95), "M_Plastic_Blue", fr, bev=0.012)
    b("Fridge_Top", (0.77, 0.6, 0.18), (0, 0, 1.98), "M_Plastic_Blue", fr, bev=0.02)
    bottles = []
    for k, z in enumerate((0.2, 0.62, 1.04, 1.46)):
        b("Fridge_Shelf%d" % k, (0.68, 0.5, 0.02), (0, -0.02, z), "M_Metal_Chrome", fr, bev=0)
        for i in range(5):
            m = ("M_Plastic_Red", "M_Plastic_Yellow", "M_Plastic_Teal", "M_Paper_White", "M_Plastic_Blue")[(i + k * 2) % 5]
            bottles.append(cyl("Bottle%d_%d" % (k, i), 0.045, 0.2, (-0.26 + i * 0.13, 0.18, z + 0.01), m, fr, verts=10))
            bottles.append(cyl("Neck%d_%d" % (k, i), 0.02, 0.07, (-0.26 + i * 0.13, 0.18, z + 0.21), m, fr, verts=8))
    join("Fridge_Bottles", bottles)
    b("Fridge_Glass", (0.68, 0.008, 1.76), (0, 0.275, 1.0), "M_St_StnGlass", fr, bev=0)
    b("Fridge_Pull", (0.025, 0.03, 0.5), (0.28, 0.295, 1.1), "M_Metal_Chrome", fr)
    # The steaming pot of fish cakes, its skewers standing in it.
    pot = group("FishcakePot", g, (-0.55, front - 0.13, 0.95))
    b("Pot_Tray", (0.62, 0.34, 0.14), (0, 0, 0.07), "M_St_Steel", pot, bev=0.02)
    b("Pot_Broth", (0.56, 0.28, 0.004), (0, 0, 0.142), "M_St_Soup", pot, bev=0)
    sticks = []
    for i in range(14):
        x, y, lean = -0.23 + (i % 7) * 0.075, -0.07 + (i // 7) * 0.14, rnd.uniform(-20, 20)
        sticks.append(cyl("Skewer%d" % i, 0.004, 0.24, (x, y, 0.13), "M_Wood_Pine", pot, rot=(lean, rnd.uniform(-10, 10), 0), verts=5))
        sticks.append(b("Cake%d" % i, (0.05, 0.022, 0.09), (x, y, 0.2), "M_Plush_Light", pot, rot=(lean, 0, rnd.uniform(-20, 20)), bev=0.01))
    join("Pot_Skewers", sticks)
    for i in range(3):
        lathe("PaperCup%d" % i, [(0, 0), (0.028, 0), (0.038, 0.085), (0, 0.082)], (-1.02 - i * 0.09, front - 0.06 - (i % 2) * 0.06, 0.95), "M_Paper_White", g, segs=12)
    b("Gum_Rack", (0.5, 0.2, 0.06), (-1.7, front - 0.04, 0.98), "M_Plastic_Red", g, bev=0.012)
    join("Gum_Packs", [b("Gum%d" % i, (0.05, 0.14, 0.04), (-1.9 + i * 0.066, front - 0.04, 1.03), mats[i % len(mats)], g, bev=0.006) for i in range(7)])
    # Oranges in a crate on the counter's end.
    b("Orange_Crate", (0.42, 0.3, 0.1), (-2.5, front - 0.08, 1.0), "M_Wood_Pine", g)
    for i in range(11):
        sphere("Tangerine%d" % i, 0.045, (-2.65 + (i % 4) * 0.095 + (i // 4) * 0.02, front - 0.16 + (i // 4) * 0.08, 1.08 + (i // 8) * 0.05), "M_St_Juice", g, seg=10, rings=6)
    cable("Kiosk_BulbWire", [(-1.2, front - 0.3, 2.56), (-1.2, front - 0.3, 2.14)], 0.006, "M_Cable", g, res=2, bevel_res=1)
    sphere("Kiosk_Bulb", 0.055, (-1.2, front - 0.3, 2.1), "M_St_Lamp", g, seg=12, rings=8)
    # The newspaper rack before the counter's west end, and the board on the floor.
    rack = facing("Paper_Rack", g, (-2.45, front + 0.24, 0), "north")
    for s in (-1, 1):
        b("Rack_Side%d" % s, (0.03, 0.28, 0.95), (s * 0.32, 0, 0.475), "M_Metal_Black", rack)
    for k, z in enumerate((0.28, 0.66)):
        b("Rack_Shelf%d" % k, (0.64, 0.2, 0.025), (0, 0, z - 0.14), "M_Metal_Black", rack)
        sign("Rack_Papers%d" % k, rack, "papers", 0.6, (0, -0.07 + k * 0.06, z + 0.06), (-14, 0, 0))
    board = group("Sandwich_Board", root, (-0.15, -2.55, 0), (0, 0, 140))
    for s in (-1, 1):
        half = group("Sandwich_%d" % s, board, (0, s * 0.19, 0), (s * 13, 0, 0 if s < 0 else 180))
        b("SB_Panel%d" % s, (0.54, 0.025, 0.82), (0, 0, 0.43), "M_Wood_Light", half, bev=0.01)
        sign("SB_Print%d" % s, half, "sandwich", 0.5, (0, -0.0145, 0.45))


# ---------------------------------------------------------------- the public phones

def public_phone(name, parent, x, mat):
    """A card and coin phone on the south wall, facing +Y: local x = -world x."""
    g = facing(name, parent, (x, -Y, 0), "north")
    b(name + "_Plate", (0.4, 0.02, 0.66), (0, -0.01, 1.34), "M_Metal_Gray", g, bev=0.008)
    b(name + "_Body", (0.28, 0.13, 0.46), (0, -0.085, 1.34), mat, g, bev=0.025)
    b(name + "_Hood", (0.3, 0.16, 0.035), (0, -0.095, 1.585), "M_Plastic_Black", g, bev=0.012)
    b(name + "_Screen", (0.14, 0.006, 0.055), (-0.04, -0.152, 1.49), "M_LampDiffuser", g)
    keys = [b("%s_Key%d" % (name, i), (0.028, 0.012, 0.024), (-0.085 + (i % 3) * 0.042, -0.155, 1.41 - (i // 3) * 0.035), "M_Paper_White", g, bev=0.004) for i in range(12)]
    join(name + "_Keys", keys)
    b(name + "_CardSlot", (0.09, 0.014, 0.014), (-0.043, -0.152, 1.245), "M_Plastic_Black", g)
    b(name + "_CoinPlate", (0.05, 0.012, 0.075), (0.085, -0.152, 1.46), "M_Metal_Chrome", g)
    b(name + "_CoinSlot", (0.008, 0.014, 0.04), (0.085, -0.155, 1.47), "M_Plastic_Black", g, bev=0)
    b(name + "_Return", (0.07, 0.035, 0.045), (0.07, -0.158, 1.17), "M_Metal_Chrome", g, bev=0.01)
    # The handset hangs on the right hand side of the keys.
    b(name + "_Cradle", (0.035, 0.05, 0.05), (0.09, -0.165, 1.33), "M_Metal_Chrome", g, bev=0.008)
    b(name + "_Grip", (0.042, 0.036, 0.21), (0.09, -0.2, 1.32), "M_Plastic_Black", g, bev=0.015)
    for s in (-1, 1):
        b("%s_Cap%d" % (name, s), (0.06, 0.058, 0.055), (0.09, -0.193, 1.32 + s * 0.095), "M_Plastic_Black", g, bev=0.022)
    pts = [(0.09, -0.2, 1.215), (0.1, -0.2, 1.08), (0.075, -0.19, 0.99), (0.035, -0.17, 1.04), (0.015, -0.155, 1.13)]
    cable(name + "_Cord", pts, 0.008, "M_Cable", g, res=5, bevel_res=1)
    b(name + "_Ledge", (0.38, 0.2, 0.025), (0, -0.1, 0.93), "M_Metal_Chrome", g, bev=0.008)
    return g


def phones(root):
    g = group("Phones", root)
    prop = group("PROP_Payphone", root)
    public_phone("Payphone", prop, 1.8, "M_St_StnPhone")
    public_phone("Phone2", g, 2.45, "M_St_StnPhone")
    public_phone("Phone3", g, 3.1, "M_Plastic_Red")
    for i, x in enumerate((1.48, 2.125, 2.775, 3.42)):
        b("Booth_Wing%d" % i, (0.035, 0.34, 0.86), (x, -Y + 0.17, 1.42), "M_St_StnBeam", g, bev=0.012)
    b("Booth_Roof", (1.99, 0.38, 0.05), (2.45, -Y + 0.19, 2.34), "M_St_StnBeam", g, bev=0.015)
    wall = facing("Phone_Wall", g, (0, -Y, 0), "north")
    framed("Warn_Sheet", wall, "warn", 0.38, (-1.8, -0.004, 1.89), board="M_Paper_White", depth=0.006)
    sign("Card_Stickers", wall, "phonetop", 0.09, (-2.45, -0.012, 1.93))
    framed("Warn_Sheet2", wall, "poster1332", 0.32, (-3.1, -0.004, 1.95), board="M_Paper_White", depth=0.006)
    # A phone book gone soft, left on the second ledge.
    b("Phone_Book", (0.2, 0.15, 0.045), (2.45, -Y + 0.11, 0.966), "M_Cover_Yellow", g, rot=(0, 0, 11), bev=0.008)


# ---------------------------------------------------------------- the middle of the hall

def bench_side(name, parent, s):
    """Seats facing s * +Y, their backs on the middle line."""
    parts = [b("%s_Seat%d" % (name, i), (2.2, 0.11, 0.04), (0, s * (0.14 + i * 0.13), 0.44), "M_Wood_Light", parent, bev=0.012) for i in range(3)]
    for i, z in enumerate((0.62, 0.76, 0.9)):
        parts.append(b("%s_Back%d" % (name, i), (2.2, 0.035, 0.105), (0, s * (0.085 - i * 0.02), z), "M_Wood_Light", parent, rot=(s * 8, 0, 0), bev=0.012))
    join(name, parts)


def benches(root):
    g = group("Benches", root, (0, -0.35, 0))
    bench_side("Bench_North", g, 1)
    bench_side("Bench_South", g, -1)
    frame = []
    for i, x in enumerate((-0.98, 0, 0.98)):
        frame.append(b("BF_Beam%d" % i, (0.07, 0.94, 0.05), (x, 0, 0.395), "M_Metal_Black", g))
        frame.append(b("BF_Post%d" % i, (0.07, 0.08, 0.95), (x, 0, 0.475), "M_Metal_Black", g))
        for s in (-1, 1):
            frame.append(b("BF_Leg%d_%d" % (i, s), (0.06, 0.06, 0.38), (x, s * 0.33, 0.19), "M_Metal_Black", g))
    for x in (-1.14, 1.14):
        for s in (-1, 1):
            frame.append(cable("BF_Arm%d_%d" % (int(x > 0), s), [(x, s * 0.06, 0.66), (x, s * 0.4, 0.66), (x, s * 0.45, 0.44)], 0.022, "M_Metal_Black", g, res=3, bevel_res=1))
    join("Bench_Frame", frame)
    # A tote bag, a cup and a folded paper that someone left.
    tote = group("Tote", g, (-0.72, -0.3, 0.46), (0, 0, -8))
    b("Tote_Body", (0.34, 0.15, 0.27), (0, 0, 0.135), "M_Fabric_Mustard", tote, bev=0.045)
    for s in (-1, 1):
        cable("Tote_Strap%d" % s, [(-0.09, s * 0.05, 0.26), (-0.05, s * 0.04, 0.37), (0.05, s * 0.04, 0.37), (0.09, s * 0.05, 0.26)], 0.01, "M_Kraft", tote, res=4, bevel_res=1)
    flat("Left_Paper", g, 0.34, 0.22, (-0.55, 0.28, 0.466), 14, "M_St_StnSigns", A("papers"), thickness=0.008)
    lathe("Left_Cup", [(0, 0), (0.03, 0), (0.042, 0.11), (0.044, 0.115), (0, 0.118)], (0.18, 0.36, 0.46), "M_Paper_White", g, segs=14)
    lathe("Left_Lid", [(0, 0), (0.045, 0), (0.03, 0.016), (0, 0.018)], (0.18, 0.36, 0.578), "M_Plastic_Black", g, segs=14)
    # The umbrella nobody came back for, leaning on the arm.
    um = group("Lost_Umbrella", root, (1.3, -0.08, 0.0), (0, -12, 0))
    lathe("Um_Cloth", [(0, 0.06), (0.012, 0.09), (0.052, 0.55), (0.026, 0.68), (0, 0.69)], (0, 0, 0), "M_Cover_Blue", um, segs=10, angle=25)
    cyl("Um_Tip", 0.007, 0.08, (0, 0, 0), "M_Metal_Chrome", um, verts=6)
    cable("Um_Handle", [(0, 0, 0.66), (0, 0, 0.83), (0.0, 0.03, 0.89), (0, 0.08, 0.86), (0, 0.085, 0.81)], 0.014, "M_Wood_Dark", um, res=4, bevel_res=1)
    lathe("Bin_Body", [(0, 0), (0.17, 0), (0.19, 0.72), (0.2, 0.75), (0.165, 0.76), (0.15, 0.7), (0, 0.66)], (3.4, -1.65, 0), "M_St_StnBeam", root, segs=20)
    lathe("Bin_Ring", [(0.188, 0.55), (0.197, 0.55), (0.199, 0.62), (0.19, 0.62)], (3.4, -1.65, 0), "M_St_LineYellow", root, segs=20)
    for i, (dx, dy, m) in enumerate(((0.05, 0.02, "M_Paper_White"), (-0.06, -0.04, "M_Paper_Envelope"))):
        sphere("Bin_Rubbish%d" % i, 0.06, (3.4 + dx, -1.65 + dy, 0.69), m, root, seg=8, rings=5)


def christmas_tree(root, x, y):
    g = group("Christmas_Tree", root, (x, y, 0))
    lathe("Tree_Pot", [(0, 0), (0.14, 0), (0.18, 0.24), (0.2, 0.26), (0, 0.25)], (0, 0, 0), "M_Plastic_Red", g, segs=16)
    cyl("Tree_Trunk", 0.035, 0.2, (0, 0, 0.22), "M_Wood_Dark", g, verts=8)
    tiers = ((0.38, 0.36, 0.45), (0.31, 0.64, 0.4), (0.23, 0.9, 0.36), (0.15, 1.13, 0.3))
    for i, (r, z, h) in enumerate(tiers):
        lathe("Tree_Tier%d" % i, [(0, 0), (r, 0), (r * 0.82, 0.07), (0, h)], (0, 0, z), "M_Plastic_Teal" if i % 2 else "M_Backpack", g, segs=12, angle=25)
    rnd = random.Random(4)
    for i, (r, z, h) in enumerate(tiers):
        for k in range(6):
            a = k * math.pi / 3 + i * 0.5 + rnd.uniform(-0.2, 0.2)
            sphere("Bauble%d_%d" % (i, k), 0.028, (math.cos(a) * r * 0.86, math.sin(a) * r * 0.86, z + 0.05 + rnd.uniform(-0.01, 0.04)),
                   ("M_Plastic_Red", "M_Gold", "M_St_Lamp")[(i + k) % 3], g, seg=8, rings=5)
    sphere("Tree_Star", 0.06, (0, 0, 1.47), "M_St_Lamp", g, seg=6, rings=3)
    for i, (dx, dy, s, m) in enumerate(((0.28, -0.22, 0.18, "M_Cover_Red"), (-0.3, -0.18, 0.14, "M_Cover_Blue"), (0.04, -0.36, 0.12, "M_Cover_Yellow"))):
        b("Present%d" % i, (s, s, s * 0.8), (dx, dy, s * 0.4), m, g, rot=(0, 0, 18 * i + 9), bev=0.008)
        b("Ribbon%d" % i, (s + 0.004, 0.025, s * 0.8 + 0.004), (dx, dy, s * 0.4), "M_Paper_White", g, rot=(0, 0, 18 * i + 9), bev=0)


def floor_things(root):
    g = group("Floor_Things", root)
    # The yellow tactile strip: from the doors to a gate, with a branch to the lockers.
    y = (GATES[3] + GATES[4]) / 2
    x1, bx = 6.55, column_x(5) + LOCKER_W / 2
    parts = [b("Strip_Main", (x1 - W - 0.1, 0.3, 0.006), ((W + 0.1 + x1) / 2, y, 0.003), "M_St_LineYellow", g, bev=0),
             b("Strip_Branch", (0.3, 3.0 - y - 0.15, 0.006), (bx, (3.0 + y + 0.15) / 2, 0.003), "M_St_LineYellow", g, bev=0),
             b("Strip_Stop", (0.6, 0.3, 0.006), (bx, 3.15, 0.003), "M_St_LineYellow", g, bev=0)]
    for k in range(4):
        parts.append(b("Strip_Rib%d" % k, (x1 - W - 0.14, 0.028, 0.006), ((W + 0.1 + x1) / 2, y - 0.105 + k * 0.07, 0.008), "M_St_LineYellow", g, bev=0))
        parts.append(b("Branch_Rib%d" % k, (0.028, 3.0 - y - 0.17, 0.006), (bx - 0.105 + k * 0.07, (3.0 + y + 0.17) / 2, 0.008), "M_St_LineYellow", g, bev=0))
    parts += [cyl("Stop_Dot%d_%d" % (i, k), 0.022, 0.006, (bx - 0.225 + i * 0.09, 3.06 + k * 0.09, 0.005), "M_St_LineYellow", g, verts=8) for i in range(6) for k in range(3)]
    join("Tactile_Strip", parts)
    # The floor stand with the 1332 poster.
    stand = group("Stand_1332", g, (5.38, 2.72, 0), (0, 0, -28))
    b("Stand_Foot", (0.5, 0.34, 0.035), (0, 0, 0.018), "M_Metal_Black", stand, bev=0.01)
    cyl("Stand_Post", 0.022, 0.8, (0, 0, 0.03), "M_Metal_Chrome", stand, verts=10)
    framed("Stand_Poster", stand, "poster1332", 0.48, (0, 0.015, 1.13), board="M_St_StnBeam", depth=0.03)
    # A traveller's case by the west pillar, and a parcel trolley by the far wall.
    case = group("Suitcase", g, (-3.0, -1.72, 0), (0, 0, 24))
    b("Case_Body", (0.4, 0.24, 0.6), (0, 0, 0.35), "M_Plastic_Teal", case, bev=0.05)
    for s in (-1, 1):
        cyl("Case_Wheel%d" % s, 0.035, 0.05, (s * 0.15, 0, 0.035), "M_Rubber_Black", case, rot=(90, 0, 0), anchor="center")
        b("Case_Rod%d" % s, (0.018, 0.018, 0.3), (s * 0.09, 0, 0.8), "M_Metal_Chrome", case)
    b("Case_Handle", (0.21, 0.03, 0.035), (0, 0, 0.955), "M_Plastic_Black", case, bev=0.01)
    christmas_tree(root, 4.42, 1.72)


# ---------------------------------------------------------------- the glass front

def front(root):
    g = group("Front", root)
    frame = [b("Front_Head", (0.14, 2 * Y, 0.22), (W, 0, H - 0.11), "M_St_StnBeam", g),
             b("Front_Transom", (0.1, 2 * Y, 0.1), (W, 0, 2.45), "M_St_StnBeam", g),
             b("Front_Transom2", (0.08, 2 * Y, 0.06), (W, 0, 3.3), "M_St_StnBeam", g)]
    for i, y in enumerate((-3.95, -3.0, -2.0, -1.05, 1.05, 2.0, 3.0, 3.95)):
        frame.append(b("Front_Mullion%d" % i, (0.1, 0.09, H), (W, y, H / 2), "M_St_StnBeam", g))
    frame.append(b("Front_MullionMid", (0.08, 0.06, H - 2.45), (W, 0, (H + 2.45) / 2), "M_St_StnBeam", g))
    for i, (a, c) in enumerate(((-Y, -1.05), (1.05, Y))):
        frame.append(b("Front_Plinth%d" % i, (0.16, c - a, 0.28), (W, (a + c) / 2, 0.14), "M_St_StnBeam", g))
        frame.append(b("Front_Bar%d" % i, (0.06, c - a, 0.05), (W + 0.02, (a + c) / 2, 1.1), "M_Metal_Chrome", g))
    join("Front_Frame", frame)
    b("Front_Glass", (0.008, 2 * Y - 0.1, H - 0.2), (W - 0.01, 0, (H - 0.2) / 2), "M_St_StnGlass", g, bev=0)
    for s in (-1, 1):
        leaf = group("Entry_Door%d" % s, g, (W + 0.025, s * 0.515, 0))
        parts = [b("ED%d_L" % s, (0.05, 0.07, 2.38), (0, -0.47, 1.2), "M_Metal_Gray", leaf), b("ED%d_R" % s, (0.05, 0.07, 2.38), (0, 0.47, 1.2), "M_Metal_Gray", leaf),
                 b("ED%d_T" % s, (0.05, 1.0, 0.09), (0, 0, 2.35), "M_Metal_Gray", leaf), b("ED%d_B" % s, (0.05, 1.0, 0.2), (0, 0, 0.11), "M_Metal_Gray", leaf)]
        join("ED%d_Frame" % s, parts)
        cyl("ED%d_Pull" % s, 0.018, 0.55, (0.075, -s * 0.33, 0.85), "M_Metal_Chrome", leaf)
        for z in (0.88, 1.37):
            b("ED%d_Fix%d" % (s, int(z * 100)), (0.06, 0.025, 0.025), (0.045, -s * 0.33, z), "M_Metal_Chrome", leaf)
    b("Door_Mat", (1.0, 1.9, 0.012), (W + 0.65, 0, 0.006), "M_Rubber_Black", g)
    hang = facing("Exit_Hang", g, (-3.6, -0.4, 3.0), "east")
    framed("Exit_Sign", hang, "exitsign", 1.5, (0, 0.015, 0), mat="M_St_StnSignsGlow", board="M_Metal_Black")
    back = facing("Exit_Back", hang, (0, 0.035, 0), "north")
    sign("Exit_Back_Print", back, "tracksign", 1.5, (0, -0.002, 0), mat="M_St_StnSignsGlow")
    join("Exit_Rods", [cyl("Exit_Rod%d" % s, 0.01, H - 3.18, (s * 0.6, 0, 0.18), "M_Metal_Black", hang, verts=6) for s in (-1, 1)])
    # Outside: the pavement, bollards, a bare tree, and the painted forecourt.
    out = group("Outside", root)
    st.surface("Out_Pave", (3.5, 16, 0.1), (W - 1.82, 0, -0.06), "M_Concrete", out, 1.4)
    view("Out_View", out, 16, 8, (W - 3.5, 0, 2.03), "M_St_StnForecourt", "east")
    for i, y in enumerate((-2.7, -1.4, 1.4, 2.7)):
        cyl("Bollard%d" % i, 0.07, 0.62, (W - 1.3, y, 0), "M_Metal_Black", out, bev=0.02)
    rnd = random.Random(21)

    def branch(name, at, angle, lean, length, r, depth):
        tip = (at[0] + math.cos(angle) * math.sin(lean) * length, at[1] + math.sin(angle) * math.sin(lean) * length, at[2] + math.cos(lean) * length)
        made = [cable(name, [at, tip], r, "M_Wood_Dark", out, res=1, bevel_res=0)]
        if depth:
            for k in range(3):
                made += branch("%s%d" % (name, k), tip, angle + k * 2.1 + rnd.uniform(-0.5, 0.5), lean + rnd.uniform(0.25, 0.8), length * 0.72, r * 0.55, depth - 1)
        return made
    for i, y in enumerate((2.35, -2.5)):
        join("Bare_Tree%d" % i, branch("Tree%d_" % i, (W - 2.1, y, 0), 0.6 + i, 0.03, 1.5, 0.08, 3))


# ---------------------------------------------------------------- the gates and what lies behind

def gates(root):
    g = group("Gates", root)
    for i, y in enumerate(GATES):
        parts = [b("Gate%d_Body" % i, (1.4, 0.26, 0.95), (E, y, 0.475), "M_St_Steel", g, bev=0.05),
                 b("Gate%d_Top" % i, (1.44, 0.29, 0.06), (E, y, 0.98), "M_Plastic_Black", g, bev=0.02),
                 b("Gate%d_Band" % i, (1.2, 0.27, 0.1), (E, y, 0.72), "M_Plastic_Teal", g),
                 b("Gate%d_Foot" % i, (1.34, 0.22, 0.08), (E, y, 0.04), "M_Plastic_Black", g)]
        join("Gate%d" % i, parts)
        if i < 5:
            shut = i == SHUT_LANE
            face = facing("Gate%d_Face" % i, g, (E - 0.72, y, 0), "west")
            b("Gate%d_Head" % i, (0.22, 0.09, 0.22), (0, 0.04, 1.12), "M_Plastic_Black", face, bev=0.012)
            sign("Gate%d_Sign" % i, face, "gate_no" if shut else "gate_ok", 0.17, (0, -0.007, 1.12), mat="M_St_StnSignsGlow")
            b("Gate%d_Reader" % i, (0.19, 0.24, 0.03), (E - 0.46, y, 1.025), "M_Plastic_Blue", g, rot=(0, -12, 0), bev=0.008)
            b("Gate%d_Pad" % i, (0.11, 0.14, 0.006), (E - 0.46, y, 1.045), "M_St_Lamp", g, rot=(0, -12, 0), bev=0)
            for s in (0, 1):
                edge = GATES[i + s] + (0.13 if s == 0 else -0.13)
                reach = 0.43 if shut else 0.09
                b("Gate%d_Flap%d" % (i, s), (0.035, reach, 0.4), (E, edge + (1 if s == 0 else -1) * reach / 2, 0.66),
                  "M_Plastic_Red" if shut else "M_Plastic_Yellow", g, bev=0.015)
    # Rails from the last gates to the walls.
    rails = []
    for i, (a, c) in enumerate(((-Y, GATES[0] - 0.13), (GATES[5] + 0.13, Y))):
        for k, z in enumerate((0.55, 1.0)):
            rails.append(cyl("Rail%d_%d" % (i, k), 0.025, c - a, (E, (a + c) / 2, z), "M_Metal_Chrome", g, rot=(90, 0, 0), anchor="center", verts=8))
        for k in range(3):
            rails.append(cyl("Rail%d_P%d" % (i, k), 0.022, 1.0, (E, a + 0.04 + (c - a - 0.08) * k / 2, 0), "M_Metal_Chrome", g, verts=8))
    join("Gate_Rails", rails)
    # The header over the gates, with the board and the clock hung from it.
    b("Header", (0.3, 2 * Y, 0.62), (E - 0.05, 0, H - 0.31), "M_St_StnBeam", g, bev=0.02)
    board = group("BOARD_Departures", root, (7.02, -0.4, 2.9))
    face = facing("Board_Face", board, (0, 0, 0), "west")
    framed("Board", face, "board", 2.8, (0, 0.08, 0), mat="M_St_StnSignsGlow", board="M_Metal_Black", depth=0.14)
    join("Board_Rods", [cyl("Board_Rod%d" % s, 0.016, 0.16, (s * 1.1, 0.01, 0.46), "M_Metal_Black", face) for s in (-1, 1)])
    hands = facing("Clock_Mount", g, (6.98, 1.9, 3.0), "west")
    cyl("Clock_Drum", 0.4, 0.09, (0, 0.03, 0), "M_St_StnBeam", hands, rot=(90, 0, 0), anchor="center", verts=40, bev=0.015)
    st.turning_clock("CLOCKS", "Station_Clock", hands, (0, 0, 0), 0.34, second=True)
    for part, wide in (("Hour", 2.8), ("Minute", 2.8), ("Second", 2.2)):
        bpy.data.objects["CLOCKS_" + part].data.transform(Matrix.Scale(wide, 4, (1, 0, 0)))
    cyl("Clock_Stem", 0.025, 0.22, (0, 0.03, 0.39), "M_Metal_Black", hands)
    track = facing("Track_Hang", g, (7.0, -2.75, 2.72), "west")
    framed("Track_Sign", track, "tracksign", 1.4, (0, 0.015, 0), mat="M_St_StnSignsGlow", board="M_Metal_Black")
    join("Track_Rods", [cyl("Track_Rod%d" % s, 0.01, H - 0.62 - 2.88, (s * 0.55, 0, 0.16), "M_Metal_Black", track, verts=6) for s in (-1, 1)])


def passage(root):
    g = group("Passage", root)
    x0, x1, sw = STAIRS
    view("Passage_View", g, 8.6, 4.5, (END - 0.05, 0, 1.85), "M_St_StnPassage", "west")
    b("Passage_Under", (0.1, 2 * Y, 1.8), (END + 0.02, 0, -1.3), "M_St_StnLockerDark", g, bev=0)
    steps = []
    for i in range(7):
        x = x0 + 0.13 + i * 0.26
        steps.append(b("Step%d" % i, (0.26, 2 * sw, 0.12), (x, 0, -0.07 - (i + 1) * 0.16), "M_Concrete", g, bev=0.008))
        steps.append(b("Nose%d" % i, (0.04, 2 * sw, 0.015), (x - 0.11, 0, -0.005 - (i + 1) * 0.16), "M_St_LineYellow", g, bev=0))
    join("Stair_Steps", steps)
    for s in (-1, 1):
        b("Stair_Wall%d" % s, (x1 - x0, 0.06, 1.4), ((x0 + x1) / 2, s * (sw + 0.03), -0.75), "M_St_StnWall", g, bev=0)
    b("Stair_EndWall", (0.06, 2 * sw, 1.4), (x1 + 0.03, 0, -0.75), "M_St_StnLockerDark", g, bev=0)
    rails = []
    for i, y in enumerate((-sw - 0.04, 0.0, sw + 0.04)):
        a, c = x0 - 0.05, x1 - 0.05
        rails.append(cable("Hand%d" % i, [(a, y, 0.95), (a + 0.3, y, 0.92), (c, y, 0.02 if i == 1 else 0.95)], 0.028, "M_Metal_Chrome", g, res=4, bevel_res=1))
        for k in range(3):
            x = a + 0.05 + k * (c - a - 0.1) / 2
            zt = 0.92 - (0.9 * k / 2 if i == 1 else 0)
            zb = -0.55 * k if i == 1 else 0
            rails.append(cyl("Hand%d_P%d" % (i, k), 0.02, zt - zb, (x, y, zb), "M_Metal_Chrome", g, verts=8))
    join("Stair_Rails", rails)
    for i, y in enumerate((-2.8, 2.8)):
        side = facing("Passage_Ad%d" % i, g, (END - 0.1, y, 0), "west")
        framed("PassAd%d" % i, side, "ad_bank" if i else "ad_festival", 0.62, (0, 0, 1.6), board="M_Metal_Black")
    for i, y in enumerate((-2.0, 2.0)):
        st.tube_light("Passage_Lamp%d" % i, g, (9.4, y, 3.75), length=1.5, rot_z=90, chain=0.4)


def banner(root):
    g = group("Banner", root, (1.0, 0, 3.66))
    for toward, x in (("west", -0.006), ("east", 0.006)):
        face = facing("Banner_" + toward, g, (x, 0, 0), toward)
        sign("Banner_Print_" + toward, face, "banner", 5.2, (0, 0, 0))
    poles = [cyl("Banner_Rod%d" % i, 0.018, 5.3, (0, 0, z), "M_Metal_Black", g, rot=(90, 0, 0), anchor="center", verts=8) for i, z in enumerate((-0.25, 0.25))]
    poles += [cyl("Banner_String%d" % s, 0.006, H - 3.91, (0, s * 2.55, 0.25), "M_Metal_Black", g, verts=5) for s in (-1, 1)]
    join("Banner_Poles", poles)


MARKS = {
    "cctv": CAMERA,
    "eye_enter": (-5.2, 0.0, 1.55), "hall": (2.5, 0.7, 1.55),
    "eye_lockers": (2.55, 1.8, 1.55), "lockers": (2.2, 3.5, 1.15),
    "eye_locker17": (2.97, 2.76, 1.5), "locker17": (3.06, 3.68, 1.02),
    "siwoo_st": (0.2, 2.8, 0.0), "eye_siwoo": (1.75, 2.0, 1.55),
    "lee_st": (-0.3, -1.6, 0.0), "eye_lee": (1.3, -1.2, 1.55),
    "arin_st": (2.25, -1.3, 0.0),
    "payphone": (1.8, -3.88, 1.56), "eye_payphone": (1.74, -3.04, 1.54),
    "clock_st": (6.98, 1.9, 3.0), "gates": (7.3, -0.4, 1.3),
    "police_st": (6.25, 3.1, 1.66), "eye_police": (6.0, 1.3, 1.55),
    "eye_bench_st": (0.7, -0.1, 1.15),
    "crowd_a": (6.55, -1.2, 0.0), "crowd_b": (6.6, 0.1, 0.0), "crowd_c": (-3.35, -3.1, 0.0),
    "crowd_d": (-5.0, 1.6, 0.0), "crowd_e": (-3.0, 0.7, 0.0), "crowd_f": (5.3, -3.0, 0.0),
}


def build(root):
    shell(root)
    pillars(root)
    lockers(root)
    police(root)
    north_wall(root)
    south_wall(root)
    kiosk(root)
    phones(root)
    benches(root)
    floor_things(root)
    front(root)
    gates(root)
    passage(root)
    banner(root)
    for n, p in MARKS.items():
        st.mark(root, n, p)


# 15:45 on the clock.
HANDS = {"CLOCKS_Hour": 112.5, "CLOCKS_Minute": 270, "CLOCKS_Second": 130}

SHOTS = [("enter", "eye_enter", "hall", {"hands": HANDS}), ("lockers", "eye_lockers", "lockers"),
         ("locker17_shut", "eye_locker17", "locker17"), ("locker17_open", "eye_locker17", "locker17", {"rot": {"DOOR_Locker17": 100}}),
         ("siwoo", "eye_siwoo", (0.2, 2.8, 1.3)), ("lee", "eye_lee", (-0.3, -1.6, 1.25)), ("payphone", "eye_payphone", "payphone"),
         ("clock", (4.7, 0.1, 1.55), "clock_st", {"hands": HANDS}), ("police", "eye_police", "police_st"),
         ("gates", (3.9, -0.3, 1.55), "gates", {"hands": HANDS}), ("bench", "eye_bench_st", "lockers"),
         ("west", (3.2, 0.3, 1.6), (-6.0, -0.2, 1.4)), ("wide", (-5.7, 0.9, 3.45), (2.0, -0.1, 0.7), {"hands": HANDS})]
