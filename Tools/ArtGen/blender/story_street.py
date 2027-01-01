"""Chapter 4's street: the lane before the Hanil Building in west Seoul, Friday 4 December 2026, after a little snow.

Built and exported through story_sets.py:
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- street [--preview OUT_DIR]

The lane runs east to west (x). North (+Y): the Hanil Building with its door onto the stairwell. South: the restaurant.
DAY_ is 17:40, dusk, the restaurant just lit; NIGHT_ is 21:20, the restaurant shut and a van loading at the building.

What the game may move or switch by name: NIGHT_Van, DAY_Scooter, Hanil_Door (origin on its hinge, modelled open; a positive turn about +Z swings it shut), every DAY_ and NIGHT_ thing.
"""
import math
import random

import atlas_street
import story_sets as st
from dcm import box, cable, cylinder, extrude_shape, group, join, lathe, plane, sphere, uv_job
from props import card

A = atlas_street.region

XW, XE, END = -9.0, 9.0, 11.0    # the modelled lane, the painted ends
ROAD, Y = 2.2, 3.5               # half the road, the house fronts
ROADZ = -0.025                   # the road lies a little under the pavements


def b(name, size, pos, mat, parent, rot=(0, 0, 0), bev=0.006):
    """A box with a one-step bevel: the set has hundreds of them."""
    return box(name, size, pos, mat, parent, rot=rot, bev=bev, segs=1)


def cyl(name, r, h, pos, mat, parent, rot=(0, 0, 0), verts=10, anchor="bottom", bev=0.0):
    return cylinder(name, r, h, pos, mat, parent, rot=rot, verts=verts, anchor=anchor, bev=bev, segs=1)


def sign(name, parent, key, w, pos, rot=(0, 0, 0), mat="M_St_StrSigns", h=None):
    """A print from the street's atlas, `w` metres wide, facing local -Y."""
    return card(name, parent, w, h or w / atlas_street.aspect(key), pos, rot, mat, A(key))


def framed(name, parent, key, w, pos, mat="M_St_StrSigns", board="M_St_StrDark", depth=0.04):
    """The same on a slab: pos is the middle of its back, on a wall."""
    h = w / atlas_street.aspect(key)
    x, y, z = pos
    b(name + "_Board", (w + 0.05, depth, h + 0.05), (x, y - depth / 2, z), board, parent)
    sign(name + "_Print", parent, key, w, (x, y - depth - 0.004, z), mat=mat)


def facing(name, parent, pos, toward):
    """A group whose local -Y looks south, north, east or west."""
    return group(name, parent, pos, (0, 0, {"south": 0, "north": 180, "east": 90, "west": -90}[toward]))


def wire(name, pts, parent, r=0.009):
    return cable(name, pts, r, "M_Cable", parent, res=6, bevel_res=0)


def sag(a, c, drop):
    return [a, tuple((a[i] + c[i]) / 2 - (drop if i == 2 else 0) for i in range(3)), c]


# ---------------------------------------------------------------- pieces of a house front (local -Y looks into the lane)

def window(name, parent, u, z, w, h, day, night=None, frame="M_St_StrAlu", sill=True, bars=1):
    """A window proud of the wall: glass by day and, if it differs, by night, a frame, mullions and a sill."""
    for tag, key in ((("", day),) if night in (None, day) else (("DAY_", day), ("NIGHT_", night))):
        mat = "M_St_StrSigns" if key in ("w_dark", "w_dusk", "w_paperdark", "w_taxdark", "w_frost") else "M_St_StrGlow"
        card(tag + name + "_Glass", parent, w, h, (u, -0.012, z), (0, 0, 0), mat, A(key))
    parts = [b(name + "_T", (w + 0.08, 0.07, 0.06), (u, -0.035, z + h / 2 + 0.02), frame, parent),
             b(name + "_L", (0.06, 0.07, h), (u - w / 2 - 0.01, -0.035, z), frame, parent),
             b(name + "_R", (0.06, 0.07, h), (u + w / 2 + 0.01, -0.035, z), frame, parent),
             b(name + "_B", (w + 0.08, 0.07, 0.06), (u, -0.035, z - h / 2 - 0.02), frame, parent)]
    # The mullions stand at the sides of the letters on the glass, not across them.
    for k in range(bars):
        x = u + (k + 1) * w / (bars + 1) - w / 2 if bars > 1 else u
        parts.append(b(name + "_M%d" % k, (0.03, 0.03, h), (x, -0.026, z), frame, parent, bev=0))
    if bars == 0:
        parts.pop()
    join(name + "_Frame", parts)
    if sill:
        b(name + "_Sill", (w + 0.18, 0.14, 0.06), (u, -0.07, z - h / 2 - 0.08), "M_Stone_Sill", parent, bev=0.012)


def shutter(name, parent, u, w, z0, z1, mat="M_St_StrShutter"):
    n = int((z1 - z0) / 0.11)
    step = (z1 - z0) / n
    parts = [b("%s_Slat%d" % (name, i), (w, 0.035, step - 0.012), (u, -0.02, z0 + step * (i + 0.5)), mat, parent, bev=0.012) for i in range(n)]
    join(name, parts)
    b(name + "_Back", (w, 0.012, z1 - z0), (u, -0.004, (z0 + z1) / 2), "M_St_StrDark", parent, bev=0)
    join(name + "_Case", [b(name + "_Box", (w + 0.14, 0.14, 0.2), (u, -0.07, z1 + 0.09), "M_St_StrAlu", parent, bev=0.02),
                          b(name + "_GuideL", (0.07, 0.08, z1 - z0), (u - w / 2 - 0.035, -0.04, (z0 + z1) / 2), "M_St_StrAlu", parent),
                          b(name + "_GuideR", (0.07, 0.08, z1 - z0), (u + w / 2 + 0.035, -0.04, (z0 + z1) / 2), "M_St_StrAlu", parent),
                          b(name + "_Lock", (0.14, 0.04, 0.07), (u, -0.05, z0 + 0.12), "M_St_StrDark", parent)])


def ac_unit(name, parent, u, z):
    b(name + "_Body", (0.72, 0.28, 0.5), (u, -0.17, z), "M_Plastic_White", parent, bev=0.02)
    cyl(name + "_Fan", 0.19, 0.012, (u - 0.1, -0.313, z), "M_St_StrDark", parent, rot=(90, 0, 0), verts=16, anchor="center")
    join(name + "_Grille", [b("%s_G%d" % (name, i), (0.4, 0.008, 0.012), (u - 0.1, -0.325, z - 0.13 + i * 0.065), "M_St_StrAlu", parent, bev=0) for i in range(5)])
    for s in (-1, 1):
        b("%s_Arm%d" % (name, s), (0.04, 0.32, 0.03), (u + s * 0.28, -0.16, z - 0.27), "M_St_StrDark", parent)


def pipe(name, parent, u, z1, mat="M_St_StrGrey"):
    cable(name, [(u, -0.07, z1), (u, -0.07, z1 / 2), (u, -0.07, 0.25), (u, -0.18, 0.08)], 0.04, mat, parent, res=4, bevel_res=1)
    for i in range(3):
        b("%s_Clip%d" % (name, i), (0.11, 0.09, 0.03), (u, -0.045, 0.6 + i * (z1 - 0.9) / 2), "M_St_StrDark", parent)


def roof(name, parent, w, h, seed, tank=False):
    rnd = random.Random(seed)
    b(name + "_Coping", (w + 0.06, 0.42, 0.14), (0, 0.08, h + 0.07), "M_St_StrKerb", parent, bev=0.02)
    snow = [sphere("%s_Snow%d" % (name, i), 1.0, (rnd.uniform(-w / 2 + 0.3, w / 2 - 0.3), 0.02, h + 0.14), "M_St_StrSnow", parent,
                   seg=8, rings=5, scale=(rnd.uniform(0.18, 0.42), 0.15, 0.045)) for i in range(int(w * 1.3))]
    join(name + "_Snows", snow)
    if tank:
        x = rnd.uniform(-w / 4, w / 4)
        cyl(name + "_Tank", 0.5, 0.75, (x, 0.75, h + 0.25), "M_St_StrTank", parent, verts=16, bev=0.06)
        cyl(name + "_TankLid", 0.2, 0.08, (x, 0.75, h + 1.0), "M_St_StrTank", parent, verts=12, bev=0.02)
        join(name + "_Stand", [b("%s_Leg%d" % (name, s), (0.08, 0.6, 0.25), (x + s * 0.35, 0.75, h + 0.12), "M_St_StrDark", parent) for s in (-1, 1)])
    else:
        rail = [cyl("%s_Post%d" % (name, i), 0.018, 0.45, (-w / 2 + 0.15 + i * (w - 0.3) / 5, 0.15, h + 0.14), "M_St_StrDark", parent, verts=5) for i in range(6)]
        rail.append(b(name + "_Rail", (w - 0.24, 0.035, 0.035), (0, 0.15, h + 0.58), "M_St_StrDark", parent, bev=0))
        join(name + "_Rails", rail)


class Front:
    """A house front of the lane: `x0..x1` in the world, local u from left to right as the lane sees it."""

    def __init__(self, root, name, side, x0, x1, h, mat, tile=1.0, openings=(), seed=1, tank=False):
        self.side, self.cx, self.w, self.h = side, (x0 + x1) / 2, x1 - x0, h
        s = 1 if side == "N" else -1
        self.g = facing(name, root, (self.cx, s * Y, 0), "south" if side == "N" else "north")
        self.name = name
        if mat in ("M_St_StrBrick", "M_St_StrTile"):
            st.walls(name + "_Wall", self.g, "x", 0.1, -self.w / 2, self.w / 2, 0, h, mat, openings, 0.2, tile)
        else:
            b(name + "_Wall", (self.w, 0.2, h), (0, 0.1, h / 2), mat, self.g, bev=0)
        roof(name + "_Roof", self.g, self.w, h, seed, tank)
        b(name + "_Band", (self.w, 0.08, 0.14), (0, -0.04, 2.92), "M_St_StrKerb", self.g, bev=0.015)
        b(name + "_Edge", (0.06, 0.06, h), (-self.w / 2 + 0.03, -0.03, h / 2), "M_St_StrKerb", self.g)
        b(name + "_Plinth", (self.w, 0.03, 0.16), (0, -0.015, 0.08), "M_St_StrDark", self.g, bev=0) if not openings else None

    def u(self, x):
        return x - self.cx if self.side == "N" else self.cx - x


def fascia(f, name, key, x, w, z=2.55, glow=False):
    framed(name, f.g, key, w, (f.u(x), 0, z), mat="M_St_StrGlow" if glow else "M_St_StrSigns", depth=0.08)


def lit_shop(f, name, x, w, z1=2.15, day="w_lit", night="w_dark", door=True):
    """A shop's glass: a window with goods behind and, at its right, a glass door."""
    u = f.u(x)
    ww = w - (1.0 if door else 0)
    window(name + "_Win", f.g, u - (w - ww) / 2, 0.55 + (z1 - 0.55) / 2, ww - 0.1, z1 - 0.55, day, night, sill=True, bars=2)
    if door:
        window(name + "_Door", f.g, u + w / 2 - 0.48, z1 / 2 + 0.04, 0.82, z1 - 0.08, "w_frost", sill=False, bars=0)
        b(name + "_Pull", (0.03, 0.06, 0.4), (u + w / 2 - 0.8, -0.1, 1.05), "M_St_StrDark", f.g)
        b(name + "_Step", (0.98, 0.22, 0.05), (u + w / 2 - 0.48, -0.11, 0.025), "M_Concrete", f.g, bev=0.012)


# ---------------------------------------------------------------- the ground

def ground(root):
    g = group("Ground", root)
    rnd = random.Random(5)
    st.surface("Road", (2 * END, 2 * ROAD, 0.1), (0, 0, ROADZ - 0.05), "M_St_StrAsphalt", g, 2.6)
    for s in (-1, 1):
        st.surface("Pave%d" % s, (2 * END, Y + 0.25 - ROAD, 0.16), (0, s * (ROAD + Y + 0.25) / 2, -0.08), "M_St_StrPave", g, 1.2)
        stones = [b("Kerb%d_%d" % (s, i), (0.59, 0.12, 0.05), (-END + 0.3 + i * 0.6, s * (ROAD + 0.055), -0.019), "M_St_StrKerb", g, bev=0.012) for i in range(36)]
        join("Kerb%d" % s, stones)
    # Grey-white banks in the gutters, broken where people cross and where the van stands.
    for s, gaps in ((1, ((-1.2, 1.0), (1.9, 6.4))), (-1, ((-0.9, 0.5), (0.9, 2.2)))):
        lumps = []
        x = -10.8
        i = 0
        while x < 10.8:
            rx = rnd.uniform(0.18, 0.5)
            if not any(a - rx * 0.6 < x < c + rx * 0.6 for a, c in gaps) and rnd.random() < 0.86:
                lumps.append(sphere("Snow%d_%d" % (s, i), 1.0, (x, s * (ROAD - 0.09 + rnd.uniform(-0.04, 0.04)), ROADZ), "M_St_StrSnow", g,
                                    rot=(0, 0, rnd.uniform(-6, 6)), seg=9, rings=6, scale=(rx, rnd.uniform(0.09, 0.15), rnd.uniform(0.05, 0.1))))
            x += rx * 1.25
            i += 1
        join("Snow_Gutter%d" % s, lumps)
    drifts = []
    for i, (x, y, r) in enumerate(((-8.4, 3.38, 0.5), (-6.2, 3.4, 0.35), (-3.2, 3.38, 0.4), (3.1, 3.42, 0.3), (5.7, 3.38, 0.45), (8.5, 3.4, 0.4),
                                   (-8.5, -3.4, 0.45), (-6.3, -3.42, 0.3), (-3.5, -3.38, 0.35), (5.3, -3.4, 0.4), (8.4, -3.38, 0.5))):
        drifts.append(sphere("Drift%d" % i, 1.0, (x, y, 0), "M_St_StrSnow", g, seg=10, rings=6, scale=(r, 0.13, 0.09)))
    join("Snow_Walls", drifts)
    # Puddles that hold the lamps, covers, a drain and the one-way arrow.
    for i, (x, y, rx, ry) in enumerate(((-6.4, -0.9, 0.8, 0.34), (-2.4, -1.35, 0.55, 0.28), (0.9, -0.5, 0.35, 0.2), (3.3, -1.5, 0.9, 0.4), (7.2, 0.6, 0.7, 0.3), (-0.6, 1.55, 0.42, 0.18), (-8.0, 1.2, 0.5, 0.25))):
        pts = [(math.cos(a) * rx * rnd.uniform(0.7, 1.15), math.sin(a) * ry * rnd.uniform(0.7, 1.15)) for a in (k * math.pi / 7 for k in range(14))]
        extrude_shape("Puddle%d" % i, pts, 0.004, (x, y, ROADZ), "M_St_StrPuddle", g)
    for i, (x, y) in enumerate(((-4.6, 0.35), (2.2, -0.35), (7.9, -1.1))):
        cyl("Manhole%d" % i, 0.32, 0.006, (x, y, ROADZ), "M_St_StrDark", g, verts=20)
        st.ring("Manhole_Rim%d" % i, g, (x, y, ROADZ + 0.008), 0.24, 0.008, "M_St_StrShutter", "z", 18)
    join("Drain", [b("Drain%d" % i, (0.04, 0.26, 0.008), (-3.0 + i * 0.07, -1.9, ROADZ + 0.004), "M_St_StrDark", g, bev=0) for i in range(7)])
    for i, x in enumerate((-6.6, 5.6)):
        arrow = [(-0.9, -0.08), (0.35, -0.08), (0.35, -0.26), (0.95, 0), (0.35, 0.26), (0.35, 0.08), (-0.9, 0.08)]
        extrude_shape("Road_Arrow%d" % i, arrow, 0.004, (x, -0.15, ROADZ), "M_St_StrAwning", g)


def ends(root):
    """The lane runs on in paint: a picture at each end, one for dusk and one for night."""
    for tag, mat in (("DAY", "M_St_StrEndDusk"), ("NIGHT", "M_St_StrEndNight")):
        for x, toward in ((-END, "east"), (END, "west")):
            p = plane("%s_End_%s" % (tag, "W" if x < 0 else "E"), 14.0, 14.0, (x, 0, 6.9), mat, root, rot=(90, 0, 90 if toward == "east" else -90))
            uv_job(p, "planar_local", rect=(0, 0, 1, 1))


# ---------------------------------------------------------------- the Hanil Building

def hanil(root):
    f = Front(root, "Hanil", "N", -2.8, 2.8, 10.5, "M_St_StrTile", 1.0, [(-0.475, 0.475, 0, 2.25)], seed=11, tank=True)
    g = f.g
    for s in (-1, 1):     # its flanks, above the neighbours
        st.surface("Hanil_Flank%d" % s, (0.14, 1.8, 10.5), (s * 2.73, 4.6, 5.25), "M_St_StrTile", root, 1.0)
    for i, z in enumerate((5.5, 8.0)):
        b("Hanil_Floor%d" % i, (5.6, 0.1, 0.22), (0, -0.05, z), "M_St_StrCream", g, bev=0.02)
    # Second floor: the billiard hall, part of it to let. Third: the tax office. Fourth: papered over from inside.
    for i, u in enumerate((-1.8, 0.0, 1.8)):
        window("W2_%d" % i, g, u, 4.45, 1.38, 1.15, ("w_lit", "w_billiards", "w_dark")[i], bars=0 if i == 1 else 1)
        window("W3_%d" % i, g, u, 6.85, 1.38, 1.15, "w_tax" if i == 1 else "w_lit2" if i == 0 else "w_dusk", "w_taxdark" if i == 1 else "w_dark", bars=0 if i == 1 else 1)
        window("W4_%d" % i, g, u, 9.35, 1.46, 1.35, "w_paper", "w_paperdark", frame="M_St_StrAlu", bars=2)
    framed("To_Let", g, "tolet", 1.45, (1.8, -0.09, 4.12), board="M_Paper_White", depth=0.012)
    for i, x in enumerate((-2.38, -1.3)):
        cyl("Tie%d" % i, 0.006, 0.2, (1.8 + (-0.68 if i == 0 else 0.68), -0.1, 4.2), "M_Cable", g, verts=5)
    ac_unit("AC2", g, -1.9, 3.42)
    ac_unit("AC3", g, 0.95, 5.93)
    ac_unit("AC4", g, -2.15, 8.33)
    pipe("Hanil_Pipe", g, 2.68, 10.4)
    wire("Hanil_Run", [(-2.6, -0.05, 3.4), (-0.2, -0.06, 3.28), (2.2, -0.05, 3.42)], g)
    wire("Hanil_Run2", [(-2.7, -0.05, 8.1), (-2.72, -0.06, 5.0), (-2.6, -0.05, 2.7)], g)
    # The upright sign of the billiard hall, out from the corner.
    v = facing("Billiard_Sign", g, (-2.62, -0.34, 4.6), "east")
    b("BillV_Box", (0.54, 0.14, 1.94), (0, 0, 0), "M_St_StrDark", v, bev=0.02)
    for s, turn in ((-1, 0), (1, 180)):
        sign("BillV_Print%d" % (s + 1), v, "billv", 0.5, (0, s * 0.075, 0), (0, 0, turn), "M_St_StrGlow")
    for i, z in enumerate((-0.7, 0.7)):
        b("BillV_Arm%d" % i, (0.06, 0.3, 0.05), (-2.62, -0.14, 4.6 + z), "M_St_StrDark", g)
    # The name over the door, and a narrow canopy.
    framed("Hanil_Name", g, "hanil", 1.8, (0.05, 0, 3.22), board="M_St_StrAlu", depth=0.05)
    b("Canopy", (1.55, 0.5, 0.09), (0, -0.25, 2.5), "M_St_StrCream", g, bev=0.02)
    b("Canopy_Lip", (1.57, 0.06, 0.16), (0, -0.48, 2.49), "M_St_StrGreen", g, bev=0.012)
    cyl("Canopy_Lamp", 0.09, 0.05, (0, -0.2, 2.405), "M_St_StrTube", g, verts=14)
    # The doorway's frame, its threshold, and the aluminium leaf standing open inward.
    join("Door_Frame", [b("DF_L", (0.07, 0.24, 2.25), (-0.5, 0.09, 1.125), "M_St_StrAlu", g), b("DF_R", (0.07, 0.24, 2.25), (0.5, 0.09, 1.125), "M_St_StrAlu", g),
                        b("DF_T", (1.07, 0.24, 0.08), (0, 0.09, 2.27), "M_St_StrAlu", g)])
    b("Door_Step", (1.15, 0.3, 0.04), (0, -0.13, 0.012), "M_Concrete", g, bev=0.012)
    door = group("Hanil_Door", g, (0.455, 0.22, 0))
    join("Door_Leaf", [b("DL_H", (0.05, 0.08, 2.18), (-0.04, 0.45, 1.11), "M_St_StrAlu", door), b("DL_F", (0.05, 0.08, 2.18), (-0.04, 1.25, 1.11), "M_St_StrAlu", door)]
         + [b("DL_%d" % i, (0.05, 0.8, h), (-0.04, 0.85, z), "M_St_StrAlu", door) for i, (z, h) in enumerate(((0.16, 0.28), (1.02, 0.08), (2.15, 0.1)))]
         + [b("DL_Bar%d" % i, (0.035, 0.035, 2.0), (-0.04, y, 1.15), "M_St_StrAlu", door) for i, y in enumerate((0.72, 0.98))]
         + [b("DL_Arm", (0.04, 0.44, 0.05), (-0.04, 0.22, 2.15), "M_St_StrAlu", door)])
    b("Door_Push", (0.03, 0.04, 0.34), (-0.09, 1.16, 1.15), "M_St_StrDark", door)
    stairwell(g)
    printer(g)
    directory(g)
    # The street number, a frosted window with bars, the gas pipe and meter.
    framed("Address", g, "address", 0.36, (1.95, 0, 2.25), depth=0.015)
    window("Hanil_Side", g, 2.2, 1.45, 0.62, 0.8, "w_frost", sill=True)
    join("Side_Bars", [cyl("Bar%d" % i, 0.012, 0.88, (1.94 + i * 0.13, -0.11, 1.01), "M_St_StrDark", g, verts=6) for i in range(5)]
         + [b("BarH%d" % i, (0.66, 0.02, 0.025), (2.2, -0.11, z), "M_St_StrDark", g, bev=0) for i, z in enumerate((1.12, 1.78))])
    b("Meter", (0.24, 0.13, 0.3), (1.95, -0.07, 0.55), "M_St_StrShutter", g, bev=0.025)
    cable("Gas_Pipe", [(1.95, -0.05, 0.68), (1.95, -0.05, 0.9), (2.4, -0.05, 0.92), (2.62, -0.05, 0.9), (2.62, -0.05, 2.8)], 0.018, "M_St_StrOchre", g, res=4, bevel_res=1)


def stairwell(g):
    """Behind the door: a narrow well, four steps going up into the dark, a weak tube and the mailboxes."""
    s = group("Stairwell", g)
    b("SW_Floor", (1.5, 1.66, 0.04), (0, 1.03, -0.019), "M_St_StrStep", s, bev=0)
    for k in (-1, 1):
        b("SW_Wall%d" % k, (0.1, 1.66, 2.7), (k * 0.8, 1.03, 1.35), "M_St_StrStair", s, bev=0)
    b("SW_Back", (1.7, 0.1, 2.7), (0, 1.9, 1.35), "M_St_StrDark", s, bev=0)
    b("SW_Ceiling", (1.7, 1.66, 0.1), (0, 1.03, 2.72), "M_St_StrDark", s, bev=0)
    for i in range(4):
        y0, z = 0.72 + i * 0.27, (i + 1) * 0.17
        b("SW_Step%d" % i, (1.5, 1.85 - y0, 0.17), (0, (y0 + 1.85) / 2, z - 0.085), "M_St_StrStep", s, bev=0.012)
        b("SW_Nose%d" % i, (1.5, 0.035, 0.022), (0, y0 - 0.012, z - 0.012), "M_St_StrOchre", s, bev=0.004)
    cable("SW_Hand", [(-0.71, 0.5, 0.9), (-0.71, 0.9, 1.05), (-0.71, 1.75, 1.6)], 0.025, "M_St_StrAlu", s, res=4, bevel_res=1)
    b("SW_TubeBase", (0.7, 0.07, 0.05), (0, 1.82, 2.35), "M_Plastic_White", s, bev=0.012)
    cyl("SW_Tube", 0.017, 0.62, (-0.31, 1.76, 2.34), "M_St_StrTube", s, rot=(0, 90, 0), verts=8)
    # The mailboxes on the left hand wall, and what has been dropped under them.
    m = facing("Mailboxes", s, (-0.745, 0.6, 1.36), "east")
    b("Mail_Box", (0.74, 0.1, 0.3), (0, -0.05, 0), "M_St_StrShutter", m, bev=0.012)
    sign("Mail_Fronts", m, "mail", 0.72, (0, -0.104, 0))
    for i, (x, turn) in enumerate(((-0.2, 14), (0.05, -30), (0.22, 52))):
        b("Flyer%d" % i, (0.17, 0.12, 0.003), (-0.52 + i * 0.07, 0.42 + x, 0.006 + i * 0.004), ("M_Paper_Envelope", "M_Paper_White", "M_St_StrOchre")[i], s, rot=(0, 0, turn), bev=0)


def printer(g):
    """Hanil Printing on the ground floor, left of the door: shut for the day."""
    shutter("Printer_Shutter", g, -1.7, 1.8, 0.02, 2.22)
    framed("Printer_Sign", g, "printer", 1.9, (-1.7, -0.1, 2.62), depth=0.06)
    sign("Printer_Note", g, "note", 0.5, (-1.7, -0.046, 1.5), (0, 3, 0))


def directory(g):
    """The plates beside the door: three old ones and, on top, a new clean one."""
    u = 1.15
    b("Dir_Board", (0.84, 0.03, 1.02), (u, -0.015, 1.65), "M_St_StrDark", g, bev=0.012)
    sign("Dir_Title", g, "dirtitle", 0.74, (u, -0.034, 2.07))
    for i, (key, z) in enumerate((("plate4", 1.88), ("plate3", 1.68), ("plate2", 1.49), ("plate1", 1.30))):
        new = i == 0
        d = 0.018 if new else 0.01
        b("Dir_Plate%d" % i, (0.75, d, 0.75 / atlas_street.aspect(key) + 0.012), (u, -0.03 - d / 2, z), "M_St_StrAlu" if new else "M_St_StrOchre", g, bev=0.003)
        sign("Dir_Print%d" % i, g, key, 0.74, (u, -0.034 - d, z))


# ---------------------------------------------------------------- the restaurant

def restaurant(root):
    x0, x1 = -3.2, 2.6
    cx = (x0 + x1) / 2
    wx0, wx1, dx0, dx1 = -1.9, 1.1, 1.35, 2.3
    f = Front(root, "Pasta", "S", x0, x1, 5.8, "M_St_StrBrick", 1.2, [(cx - wx1, cx - wx0, 0.55, 2.35), (cx - dx1, cx - dx0, 0, 2.3)], seed=21)
    g, u = f.g, f.u
    wu, du = u((wx0 + wx1) / 2), u((dx0 + dx1) / 2)
    # The room behind the glass: its painted far wall by day and by night, the floor, the sides.
    deep = 1.5
    for tag, rect, mat in (("DAY", (0, 0, 0.5, 1), "M_St_StrInside"), ("NIGHT", (0.5, 0, 1, 1), "M_St_StrInsideNight")):
        card(tag + "_Pasta_Room", g, 4.7, 3.0, (u(0.2), deep, 1.5), (0, 0, 0), mat, rect)
    st.surface("Pasta_Floor", (4.7, deep, 0.06), (u(0.2), deep / 2 + 0.05, -0.022), "M_Wood_Dark", g, 1.0)
    for k, x in enumerate((-2.15, 2.55)):
        b("Pasta_Side%d" % k, (0.08, deep - 0.2, 2.9), (u(x), deep / 2 + 0.1, 1.45), "M_St_StrWood", g, bev=0)
    b("Pasta_Top", (4.7, deep - 0.2, 0.08), (u(0.2), deep / 2 + 0.1, 2.72), "M_St_StrWood", g, bev=0)
    # The big window: a green wooden frame, a sill, the glass.
    ww = wx1 - wx0
    parts = [b("PW_T", (ww + 0.14, 0.14, 0.1), (wu, 0.03, 2.38), "M_St_StrGreen", g), b("PW_B", (ww + 0.14, 0.18, 0.1), (wu, 0.01, 0.53), "M_St_StrGreen", g)]
    parts += [b("PW_S%d" % k, (0.09, 0.14, 1.9), (wu + k * (ww / 2 + 0.02), 0.03, 1.45), "M_St_StrGreen", g) for k in (-1, 1)]
    parts += [b("PW_Transom", (ww, 0.06, 0.05), (wu, 0.05, 2.02), "M_St_StrGreen", g)]
    parts += [b("PW_V%d" % k, (0.045, 0.05, 0.34), (wu + k * ww / 6, 0.05, 2.18), "M_St_StrGreen", g) for k in (-1, 1)]
    join("Pasta_WindowFrame", parts)
    b("Pasta_Glass", (ww - 0.06, 0.006, 1.74), (wu, 0.07, 1.45), "M_St_StnGlass", g, bev=0)
    b("Pasta_Sill", (ww + 0.2, 0.2, 0.06), (wu, -0.08, 0.45), "M_Stone_Sill", g, bev=0.015)
    b("Pasta_Stall", (ww, 0.05, 0.32), (wu, -0.025, 0.22), "M_St_StrGreen", g, bev=0.015)
    for s in (-1, 1):     # short curtains at the sides
        join("Pasta_Curtain%d" % (s + 1), [b("PC%d_%d" % (s + 1, i), (0.09, 0.05 + (i % 2) * 0.025, 1.72), (wu + s * (ww / 2 - 0.09 - i * 0.075), 0.17, 1.46), "M_St_StrPot", g, bev=0.02) for i in range(3)])
    # The glass door.
    door = group("Pasta_Door", g, (du, 0.06, 0))
    join("PD_Frame", [b("PD_L", (0.1, 0.07, 2.28), (-0.42, 0, 1.14), "M_St_StrGreen", door), b("PD_R", (0.1, 0.07, 2.28), (0.42, 0, 1.14), "M_St_StrGreen", door),
                      b("PD_T", (0.94, 0.07, 0.12), (0, 0, 2.22), "M_St_StrGreen", door), b("PD_B", (0.94, 0.07, 0.36), (0, 0, 0.18), "M_St_StrGreen", door),
                      b("PD_M", (0.94, 0.05, 0.06), (0, 0, 1.02), "M_St_StrGreen", door)])
    b("PD_Glass", (0.76, 0.006, 1.8), (0, 0.01, 1.26), "M_St_StnGlass", door, bev=0)
    cable("PD_Pull", [(0.3, -0.04, 0.9), (0.3, -0.09, 0.93), (0.3, -0.09, 1.3), (0.3, -0.04, 1.33)], 0.016, "M_Gold", door, res=3, bevel_res=1)
    b("PD_Cord", (0.005, 0.005, 0.2), (0, -0.01, 1.72), "M_Cable", door, bev=0)
    for tag, key in (("DAY", "open"), ("NIGHT", "closed")):
        sign(tag + "_PD_Sign", door, key, 0.4, (0, -0.014, 1.56))
    b("Pasta_Step", (1.1, 0.26, 0.05), (du, -0.13, 0.022), "M_Concrete", g, bev=0.012)
    # The menu in its little window, on the brick left of the door as one goes in.
    framed("Pasta_Menu", g, "menu", 0.46, (u(-2.55), 0, 1.5), board="M_St_StrWood", depth=0.04)
    framed("Fair", g, "posterfair", 0.34, (u(2.47), 0, 1.5), board="M_Paper_White", depth=0.006)
    # The awning, its stripes and scalloped edge, and the fascia above it.
    aw0, aw1 = u(2.45), u(-2.45)
    n = 18
    step = (aw1 - aw0) / n
    mats = ("M_St_StrGreen", "M_St_StrAwning")
    for k, m in enumerate(mats):
        parts = []
        for i in range(k, n, 2):
            x = aw0 + step * (i + 0.5)
            parts.append(b("Aw%d" % i, (step, 0.56, 0.025), (x, -0.25, 2.79), m, g, rot=(27, 0, 0), bev=0))
            parts.append(b("AwV%d" % i, (step, 0.02, 0.13), (x, -0.505, 2.6), m, g, bev=0))
            parts.append(cyl("AwS%d" % i, step / 2, 0.018, (x, -0.505, 2.538), m, g, rot=(90, 0, 0), verts=10, anchor="center"))
        join("Awning%d" % k, parts)
    for s in (aw0, aw1):
        cable("Aw_Arm%d" % (s > 0), [(s, -0.02, 2.45), (s, -0.47, 2.65)], 0.014, "M_St_StrDark", g, res=2, bevel_res=0)
    b("Fascia_Board", (4.3, 0.1, 0.72), (u(-0.3), -0.05, 3.42), "M_St_StrGreen", g, bev=0.025)
    for tag, mat in (("DAY", "M_St_StrGlow"), ("NIGHT", "M_St_StrSigns")):
        sign(tag + "_Pasta_Sign", g, "pasta", 4.1, (u(-0.3), -0.105, 3.42), mat=mat)
    for i, x in enumerate((-1.6, 1.0)):
        cable("Gooseneck%d" % i, [(u(x), -0.05, 3.84), (u(x), -0.25, 4.0), (u(x), -0.34, 3.9)], 0.012, "M_St_StrDark", g, res=3, bevel_res=0)
        lathe("Goose_Shade%d" % i, [(0, 0), (0.09, -0.07), (0.08, -0.08), (0, -0.035)], (u(x), -0.34, 3.9), "M_St_StrDark", g, segs=10)
    # Flats above.
    for i, x in enumerate((-1.9, 1.1)):
        window("PW2_%d" % i, g, u(x), 4.75, 1.25, 1.0, "w_lit2" if i else "w_dusk", "w_lit2" if i else "w_dark")
        b("Flower_Box%d" % i, (1.15, 0.18, 0.16), (u(x), -0.2, 4.08), "M_St_StrPot", g, bev=0.025)
        join("Flower_Twigs%d" % i, [sphere("Twig%d_%d" % (i, k), 0.07, (u(x) - 0.45 + k * 0.18, -0.2, 4.18), "M_St_StrConifer", g, seg=8, rings=5, scale=(1, 0.8, 0.7)) for k in range(6)])
    pipe("Pasta_Pipe", g, u(-3.05), 5.7)
    ac_unit("AC_Pasta", g, u(-0.4), 4.6)
    # The string of bulbs under the awning's edge: lit by day and by night.
    xs = [aw0 - 0.1 + (aw1 - aw0 + 0.2) * k / 4 for k in range(5)]
    for k in range(4):
        wire("Bulb_Wire%d" % k, sag((xs[k], -0.53, 2.53), (xs[k + 1], -0.53, 2.53), 0.11), g, 0.006)
    bulbs, caps = [], []
    for i in range(24):
        t = (i + 0.5) / 24
        x = xs[0] + (xs[4] - xs[0]) * t
        z = 2.53 - 0.11 * (1 - (2 * ((t * 4) % 1) - 1) ** 2)
        caps.append(cyl("Cap%d" % i, 0.014, 0.035, (x, -0.53, z - 0.035), "M_St_StrDark", g, verts=5))
        bulbs.append(sphere("Bulb%d" % i, 0.032, (x, -0.53, z - 0.062), "M_St_StrBulb", g, seg=8, rings=6))
    join("Bulbs", bulbs)
    join("Bulb_Caps", caps)
    window_table(root)
    outside_pasta(root)


def table(root, name, x, y, cloth):
    g = group(name, root, (x, y, 0))
    cyl(name + "_Foot", 0.2, 0.025, (0, 0, 0.008), "M_St_StrDark", g, verts=14)
    cyl(name + "_Post", 0.032, 0.7, (0, 0, 0.03), "M_St_StrDark", g)
    b(name + "_Top", (0.6, 0.52, 0.035), (0, 0, 0.735), "M_Wood_Light", g, bev=0.012)
    if cloth:
        b("DAY_%s_Cloth" % name, (0.62, 0.54, 0.008), (0, 0, 0.758), "M_Paper_White", g, bev=0.002)


def window_table(root):
    """The table Arin booked, two chairs at it; after closing the chairs are upside down on it."""
    tx, ty = -0.4, -3.98
    table(root, "Window_Table", tx, ty, True)
    for k, (s, turn) in enumerate(((-1, 90), (1, -90))):
        st.dining_chair("DAY_Chair%d" % k, root, (tx + s * 0.58, ty, 0.008), (0, 0, turn))
        st.dining_chair("NIGHT_ChairUp%d" % k, root, (tx + s * 0.18, ty, 1.21), (180, 0, turn))
    d = group("DAY_Setting", root, (tx, ty, 0.762))
    for s in (-1, 1):
        cyl("Plate%d" % (s + 1), 0.11, 0.012, (s * 0.17, 0.02, 0), "M_Ceramic_White", d, verts=18, bev=0.004)
        lathe("Glass%d" % (s + 1), [(0, 0), (0.028, 0), (0.005, 0.008), (0.005, 0.07), (0.034, 0.1), (0.032, 0.15), (0, 0.15)], (s * 0.14, -0.14, 0), "M_St_Water", d, segs=10)
    cyl("Vase", 0.028, 0.1, (0.02, -0.1, 0), "M_Ceramic_Blue", d, bev=0.008)
    sphere("Flower", 0.03, (0.02, -0.1, 0.17), "M_Plastic_Red", d, seg=8, rings=5)
    cyl("Stem", 0.004, 0.08, (0.02, -0.1, 0.09), "M_St_StrConifer", d, verts=5)
    card_g = facing("DAY_Reserved", root, (tx - 0.02, ty + 0.2, 0.762), "north")
    b("Res_Stand", (0.2, 0.035, 0.085), (0, 0.012, 0.043), "M_Paper_White", card_g, bev=0.006)
    sign("Res_Print", card_g, "reserved", 0.19, (0, -0.009, 0.043))
    # A second table further in, and one by the door side.
    table(root, "Back_Table", -1.55, -4.5, True)
    table(root, "Side_Table", 0.7, -4.5, True)
    for k, (x, turn) in enumerate(((-1.55, 180), (0.7, 180))):
        st.dining_chair("DAY_BackChair%d" % k, root, (x, -4.15, 0.008), (0, 0, turn - 180))
        st.dining_chair("NIGHT_BackUp%d" % k, root, (x, -4.5, 1.21), (180, 0, turn))


def conifer(root, name, x, y, seed):
    rnd = random.Random(seed)
    g = group(name, root, (x, y, 0))
    lathe(name + "_Pot", [(0, 0), (0.13, 0), (0.19, 0.34), (0.21, 0.37), (0, 0.36)], (0, 0, 0), "M_St_StrPot", g, segs=14)
    tiers = [lathe("%s_Tier%d" % (name, i), [(0, 0), (r, 0), (r * 0.55, h * 0.45), (0, h)], (0, 0, z), "M_St_StrConifer", g, segs=11, angle=25)
             for i, (r, z, h) in enumerate(((0.24, 0.36, 0.5), (0.19, 0.62, 0.45), (0.13, 0.87, 0.4)))]
    join(name + "_Tree", tiers)
    join(name + "_Lights", [sphere("%s_L%d" % (name, i), 0.018, (math.cos(i * 2.4) * (0.23 - i * 0.012), math.sin(i * 2.4) * (0.23 - i * 0.012), 0.42 + i * 0.055 + rnd.uniform(-0.01, 0.01)),
                                   "M_St_StrBulb", g, seg=6, rings=4) for i in range(12)])


def outside_pasta(root):
    conifer(root, "Conifer_E", 2.46, -3.24, 1)
    conifer(root, "Conifer_W", 1.18, -3.28, 2)
    board = group("Menu_Board", root, (-2.35, -2.9, 0), (0, 0, 158))
    for s in (-1, 1):
        half = group("MB_%d" % (s + 1), board, (0, s * 0.18, 0), (s * 12, 0, 0 if s < 0 else 180))
        b("MB_Panel%d" % (s + 1), (0.6, 0.035, 0.9), (0, 0, 0.47), "M_St_StrWood", half, bev=0.012)
        sign("MB_Print%d" % (s + 1), half, "board", 0.54, (0, -0.022, 0.48))


# ---------------------------------------------------------------- the other fronts

def neighbours(root):
    # North, west of the Hanil Building: the hardware shop (shut) and a tooling workshop.
    f = Front(root, "Hardware", "N", -6.0, -2.8, 5.9, "M_St_StrCream", seed=31)
    shutter("Hard_Shutter", f.g, f.u(-4.4), 2.6, 0.02, 2.15)
    fascia(f, "Hard_Sign", "hardware", -4.4, 2.9)
    for i, x in enumerate((-5.1, -3.65)):
        window("Hard_W%d" % i, f.g, f.u(x), 4.35, 1.05, 1.1, "w_lit" if i else "w_dusk", "w_dark")
    ac_unit("Hard_AC", f.g, f.u(-4.4), 3.4)
    wire("Hard_Run", [(f.u(-5.9), -0.05, 3.35), (f.u(-4.4), -0.07, 3.1), (f.u(-2.9), -0.05, 3.3)], f.g)
    f = Front(root, "Tooling", "N", -9.0, -6.0, 5.2, "M_St_StrTeal", seed=32, tank=True)
    shutter("Tool_Shutter", f.g, f.u(-7.9), 1.6, 0.02, 2.15)
    window("Tool_Door", f.g, f.u(-6.5), 1.08, 0.72, 2.0, "w_frost", sill=False, bars=0)
    fascia(f, "Tool_Sign", "tooling", -7.5, 2.7)
    for i, x in enumerate((-8.2, -6.8)):
        window("Tool_W%d" % i, f.g, f.u(x), 3.95, 1.0, 0.95, "w_frost" if i else "w_lit2", "w_dark")
    pipe("Tool_Pipe", f.g, f.u(-6.1), 5.1)
    # North, east: the laundry, then a wall with posters.
    f = Front(root, "Laundry", "N", 2.8, 5.8, 5.6, "M_St_StrOchre", seed=33, tank=True)
    lit_shop(f, "Laundry", 4.3, 2.6, day="w_lit2", night="w_dark")
    fascia(f, "Laundry_Sign", "laundry", 4.3, 2.75)
    for i, x in enumerate((3.55, 5.05)):
        window("Laun_W%d" % i, f.g, f.u(x), 4.15, 1.0, 1.0, "w_lit" if i == 0 else "w_dusk", "w_dark" if i == 0 else "w_lit2")
    for i in range(5):     # washing hung out under the upper window
        b("Wash%d" % i, (0.16, 0.012, 0.3 + (i % 2) * 0.1), (f.u(3.25 + i * 0.2), -0.2, 3.38 - (i % 2) * 0.05), ("M_Paper_White", "M_St_StrTeal", "M_St_StrPot")[i % 3], f.g, bev=0.003)
    wire("Wash_Line", [(f.u(3.05), -0.2, 3.56), (f.u(4.3), -0.2, 3.52)], f.g, 0.005)
    f = Front(root, "PosterWall", "N", 5.8, 9.0, 5.0, "M_St_StrGrey", seed=34)
    for i, (key, x, z, turn, w) in enumerate((("poster1332", 6.5, 1.55, -2, 0.62), ("posterfair", 7.25, 1.5, 3, 0.55), ("poster1332", 8.5, 1.6, 1, 0.5))):
        sign("Poster_N%d" % i, f.g, key, w, (f.u(x), -0.006 - i * 0.002, z), (0, turn, 0))
    sign("Poster_Torn", f.g, "posterfair", 0.5, (f.u(7.9), -0.004, 1.32), (0, -8, 0))
    window("Wall_W", f.g, f.u(7.4), 3.85, 1.5, 0.95, "w_lit", "w_dark")
    pipe("Wall_Pipe", f.g, f.u(5.95), 4.9)
    # South, west of the restaurant: the noodle place and a sign maker.
    f = Front(root, "Noodle", "S", -6.4, -3.2, 5.3, "M_St_StrCream", seed=35, tank=True)
    lit_shop(f, "Noodle", -4.8, 2.8, day="w_lit", night="w_dark")
    fascia(f, "Noodle_Sign", "noodle", -4.8, 2.95)
    join("Noren", [b("Noren%d" % i, (0.22, 0.012, 0.36), (f.u(-5.88 + i * 0.235), -0.13, 2.0), "M_St_StrTeal", f.g, bev=0.003) for i in range(4)])
    for i, x in enumerate((-5.6, -4.0)):
        window("Noo_W%d" % i, f.g, f.u(x), 4.0, 1.05, 1.0, "w_dusk" if i else "w_lit2", "w_dark" if i else "w_lit")
    ac_unit("Noo_AC", f.g, f.u(-4.8), 3.35)
    f = Front(root, "Office", "S", -9.0, -6.4, 5.8, "M_St_StrTeal", seed=36)
    shutter("Off_Shutter", f.g, f.u(-7.7), 2.0, 0.02, 2.15)
    fascia(f, "Off_Sign", "office", -7.7, 2.4)
    for i, x in enumerate((-8.3, -7.05)):
        window("Off_W%d" % i, f.g, f.u(x), 4.2, 0.9, 1.1, "w_dusk", "w_dark")
    # South, east of the restaurant: the police's warning on a blank wall, and another shut workshop.
    f = Front(root, "Warn_Wall", "S", 2.6, 5.6, 5.1, "M_St_StrGrey", seed=37, tank=True)
    framed("Warn_Police", f.g, "poster1332", 0.74, (f.u(3.85), 0, 1.65), board="M_Paper_White", depth=0.008)
    sign("Poster_S", f.g, "posterfair", 0.5, (f.u(4.75), -0.006, 1.55), (0, 4, 0))
    window("Warn_W", f.g, f.u(4.2), 3.9, 1.5, 1.0, "w_lit2", "w_dark")
    pipe("Warn_Pipe", f.g, f.u(5.45), 5.0)
    join("Leaning_Pipes", [cyl("Lean%d" % i, 0.03, 2.1, (f.u(3.0) + i * 0.08, -0.34, 0), "M_St_StrShutter", f.g, rot=(-8, 0, 0), verts=8) for i in range(4)])
    f = Front(root, "Workshop", "S", 5.6, 9.0, 6.0, "M_St_StrOchre", seed=38)
    shutter("Work_Shutter", f.g, f.u(7.3), 2.6, 0.02, 2.2)
    fascia(f, "Work_Sign", "tooling", 7.3, 2.9)
    for i, x in enumerate((6.4, 8.1)):
        window("Work_W%d" % i, f.g, f.u(x), 4.3, 1.15, 1.1, "w_lit" if i else "w_dusk", "w_dark")

    # Past x = 9 the lane has plain house ends up to the painted pictures, so that no corner gapes.
    for i, (name, side, x0, h, mat) in enumerate((("End_NW", "N", -11.0, 5.9, "M_St_StrOchre"), ("End_NE", "N", 9.0, 5.7, "M_St_StrCream"),
                                                   ("End_SW", "S", -11.0, 5.0, "M_St_StrGrey"), ("End_SE", "S", 9.0, 5.3, "M_St_StrTeal"))):
        f = Front(root, name, side, x0, x0 + 2.0, h, mat, seed=41 + i)
        shutter(name + "_Shutter", f.g, 0, 1.3, 0.02, 2.15)
        window(name + "_W", f.g, 0, 4.0, 1.0, 1.0, "w_dusk" if i % 2 else "w_lit2", "w_dark")

# ---------------------------------------------------------------- what stands in the lane

def lamp(root, name, x, s):
    """A street lamp at the kerb, its head out over the road; s = 1 on the north side."""
    g = group(name, root, (x, s * 2.34, 0))
    cyl(name + "_Base", 0.11, 0.3, (0, 0, 0), "M_St_StrDark", g, bev=0.02)
    cyl(name + "_Post", 0.055, 3.9, (0, 0, 0.28), "M_St_StrDark", g)
    cable(name + "_Arm", [(0, 0, 4.1), (0, -s * 0.15, 4.45), (0, -s * 0.62, 4.5)], 0.035, "M_St_StrDark", g, res=5, bevel_res=1)
    lathe(name + "_Head", [(0, 0.1), (0.1, 0.08), (0.2, -0.04), (0.16, -0.05), (0, -0.02)], (0, -s * 0.7, 4.47), "M_St_StrGreen", g, segs=14)
    sphere(name + "_Glow", 0.1, (0, -s * 0.7, 4.41), "M_St_StrLamp", g, seg=12, rings=7, scale=(1, 1, 0.7))


def poles(root):
    g = group("Poles", root)
    for name, x, y in (("Pole_E", 6.4, 2.38), ("Pole_W", -6.5, -2.38)):
        cyl(name, 0.13, 7.4, (x, y, 0), "M_St_StrPole", g, verts=12)
        for k, z in enumerate((6.4, 6.9, 7.3)):
            b("%s_Cross%d" % (name, k), (0.07, 0.85, 0.07), (x, y, z), "M_St_StrDark", g)
        for k in (-1, 1):
            for z in (6.48, 6.98):
                cyl("%s_Ins%d_%d" % (name, k, int(z * 10)), 0.03, 0.09, (x, y + k * 0.36, z), "M_Ceramic_White", g, verts=8)
        join(name + "_Bands", [cyl("%s_Band%d" % (name, i), 0.137, 0.16, (x, y, 0.5 + i * 0.32), "M_St_LineYellow", g, verts=12) for i in range(3)])
    # The transformer on the eastern pole.
    b("Trans_Shelf", (0.5, 0.75, 0.06), (6.4, 2.05, 4.95), "M_St_StrDark", g)
    cyl("Transformer", 0.26, 0.62, (6.4, 1.98, 4.98), "M_St_StrShutter", g, verts=16, bev=0.05)
    for k in (-1, 1):
        cyl("Trans_Bush%d" % k, 0.035, 0.14, (6.4 + k * 0.12, 1.98, 5.6), "M_Ceramic_White", g, verts=8)
    wire("Trans_Lead", [(6.28, 1.98, 5.74), (6.2, 2.2, 6.2), (6.4, 2.4, 6.45)], g)
    # The tangle: along the lane and across it.
    rnd = random.Random(9)
    wires = []
    i = 0
    for a, c, n, drop in (((6.4, 2.38, 6.9), (11.0, 2.4, 6.6), 3, 0.15), ((6.4, 2.38, 6.5), (-2.9, 3.44, 5.5), 4, 0.5), ((-6.5, -2.38, 6.9), (6.4, 2.38, 7.3), 3, 0.5),
                          ((-6.5, -2.38, 6.5), (-11.0, -2.4, 6.2), 3, 0.15), ((-6.5, -2.38, 6.5), (-2.9, 3.44, 5.4), 3, 0.35), ((6.4, 2.38, 6.4), (2.7, -3.45, 5.3), 3, 0.3),
                          ((-6.5, -2.38, 6.4), (-3.3, -3.45, 4.6), 2, 0.2), ((6.4, 2.38, 5.9), (8.9, -3.45, 5.4), 2, 0.4)):
        for k in range(n):
            da, dc = (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.25, 0.15)), (rnd.uniform(-0.1, 0.1), 0, rnd.uniform(-0.3, 0.2))
            wires.append(wire("Wire%d" % i, sag(tuple(a[j] + da[j] for j in range(3)), tuple(c[j] + dc[j] for j in range(3)), drop + rnd.uniform(0, 0.25)), g,
                              rnd.choice((0.007, 0.01, 0.014))))
            i += 1
    for k in range(3):     # spare cable coiled on the poles
        for x, y in ((6.4, 2.22), (-6.5, -2.22)):
            st.ring("Coil%d_%d" % (k, x > 0), g, (x + k * 0.025, y - (0.03 * k if x > 0 else -0.03 * k), 5.75 - k * 0.04), 0.24 + k * 0.02, 0.012, "M_Cable", "y", 16)
    join("Wires", wires)
    lamp(root, "Lamp_Hanil", -3.0, 1)
    lamp(root, "Lamp_East", 3.35, -1)


def post_sign(root, name, key, w, x, y, z, toward):
    g = facing(name, root, (x, y, 0), toward)
    cyl(name + "_Post", 0.035, z, (0, 0.04, 0), "M_St_StrShutter", g)
    framed(name + "_Plate", g, key, w, (0, 0.03, z), board="M_St_StrShutter", depth=0.03)


def rubbish(root, name, x, y, seed, n=3):
    rnd = random.Random(seed)
    g = group(name, root, (x, y, 0))
    for i in range(n):
        dx, dy, r = (i - n / 2) * 0.3 + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.1, 0.1), rnd.uniform(0.17, 0.23)
        mat = "M_St_StrBag" if i % 3 != 2 else "M_Paper_White"
        sphere("%s_Bag%d" % (name, i), r, (dx, dy, r * 0.78), mat, g, rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(0, 90)), seg=10, rings=7, scale=(1.05, 0.95, 0.85))
        lathe("%s_Knot%d" % (name, i), [(0, 0), (0.05, 0), (0.015, 0.05), (0.04, 0.1), (0, 0.09)], (dx, dy, r * 1.55), mat, g, segs=7, angle=20)


def carton(name, parent, pos, size, turn=0, label=False):
    g = group(name, parent, pos, (0, 0, turn))
    w, d, h = size
    b(name + "_Box", size, (0, 0, h / 2), "M_St_Carton", g, bev=0.012)
    b(name + "_Tape", (w + 0.006, 0.08, 0.004), (0, 0, h + 0.004), "M_Tape", g, bev=0)
    if label:
        sign(name + "_Label", g, "fragile", min(w * 0.62, 0.3), (0, -d / 2 - 0.005, h * 0.55))


def bicycle(root, x, y):
    """An old delivery bicycle against the wall, along x."""
    g = group("DAY_Bicycle", root, (x, y, 0))
    for s in (-1, 1):
        st.ring("Bike_Tyre%d" % (s + 1), g, (s * 0.52, 0, 0.32), 0.3, 0.022, "M_Rubber_Black", "y", 20)
        join("Bike_Spokes%d" % (s + 1), [b("Spoke%d_%d" % (s + 1, i), (0.006, 0.004, 0.58), (s * 0.52, 0, 0.32), "M_St_StrAlu", g, rot=(0, i * 30, 0), bev=0) for i in range(6)])
    tube = lambda n, pts, r=0.016: cable("Bike_" + n, pts, r, "M_St_StrGreen", g, res=1, bevel_res=1)
    join("Bike_Frame", [tube("Down", [(0.38, 0, 0.72), (0.0, 0, 0.3)]), tube("Top", [(0.36, 0, 0.78), (-0.2, 0, 0.75)]), tube("Seat", [(0.0, 0, 0.3), (-0.24, 0, 0.9)]),
                        tube("Fork", [(0.52, 0, 0.32), (0.34, 0, 0.96)]), tube("Chain", [(-0.52, 0, 0.32), (0.0, 0, 0.3)], 0.012), tube("Stay", [(-0.52, 0, 0.32), (-0.2, 0, 0.75)], 0.012)])
    b("Bike_Saddle", (0.24, 0.1, 0.05), (-0.25, 0, 0.93), "M_Leather", g, bev=0.02)
    b("Bike_Bars", (0.05, 0.46, 0.03), (0.33, 0, 0.99), "M_St_StrDark", g, bev=0.01)
    b("Bike_Rack", (0.36, 0.22, 0.025), (-0.55, 0, 0.68), "M_St_StrDark", g)
    b("Bike_Crate", (0.32, 0.26, 0.18), (-0.55, 0, 0.785), "M_Plastic_Blue", g, bev=0.02)


def scooter(root):
    """A delivery scooter with its box, nose to the east."""
    g = group("DAY_Scooter", root, (2.35, 2.82, 0))
    for s, x in ((0, -0.48), (1, 0.52)):
        cyl("Sc_Tyre%d" % s, 0.23, 0.12, (x, 0, 0.23), "M_Rubber_Black", g, rot=(90, 0, 0), verts=18, anchor="center", bev=0.035)
        cyl("Sc_Hub%d" % s, 0.1, 0.13, (x, 0, 0.23), "M_St_StrAlu", g, rot=(90, 0, 0), verts=12, anchor="center", bev=0.01)
    body = [(-0.68, 0.34), (-0.6, 0.66), (-0.14, 0.7), (-0.02, 0.42), (0.26, 0.34), (0.3, 0.24), (-0.22, 0.24), (-0.3, 0.46), (-0.5, 0.48)]
    extrude_shape("Sc_Body", body, 0.3, (0, 0.15, 0), "M_St_StrScooter", g, rot=(90, 0, 0), bev=0.035)
    nose = [(0.22, 0.3), (0.42, 0.52), (0.46, 0.5), (0.35, 0.92), (0.26, 0.9), (0.2, 0.42)]
    extrude_shape("Sc_Shield", nose, 0.32, (0, 0.16, 0), "M_St_StrScooter", g, rot=(90, 0, 0), bev=0.04)
    b("Sc_Seat", (0.48, 0.24, 0.09), (-0.3, 0, 0.74), "M_Leather", g, bev=0.04)
    cable("Sc_Fork", [(0.52, 0, 0.25), (0.34, 0, 0.92)], 0.035, "M_St_StrDark", g, res=1, bevel_res=1)
    b("Sc_Head", (0.18, 0.2, 0.14), (0.31, 0, 0.99), "M_St_StrScooter", g, bev=0.05)
    sphere("Sc_Light", 0.055, (0.41, 0, 0.99), "M_Paper_White", g, seg=10, rings=7)
    b("Sc_Bars", (0.05, 0.6, 0.035), (0.28, 0, 1.05), "M_St_StrDark", g, bev=0.012)
    for s in (-1, 1):
        cyl("Sc_Mirror%d" % (s + 1), 0.009, 0.17, (0.3, s * 0.22, 1.06), "M_St_StrAlu", g, rot=(-s * 25, 0, 0), verts=5)
        sphere("Sc_Glass%d" % (s + 1), 0.045, (0.3, s * 0.3, 1.22), "M_St_StrDark", g, seg=8, rings=5, scale=(0.5, 1, 0.8))
    b("Sc_Mud", (0.34, 0.16, 0.05), (0.54, 0, 0.47), "M_St_StrScooter", g, rot=(0, 12, 0), bev=0.02)
    b("Sc_Rack", (0.42, 0.24, 0.03), (-0.6, 0, 0.8), "M_St_StrDark", g)
    b("Sc_Box", (0.44, 0.42, 0.4), (-0.64, 0, 1.02), "M_Plastic_Red", g, bev=0.035)
    b("Sc_BoxLid", (0.46, 0.44, 0.06), (-0.64, 0, 1.24), "M_Plastic_White", g, bev=0.02)
    b("Sc_Tail", (0.03, 0.14, 0.06), (-0.7, 0, 0.56), "M_LED_Red", g, bev=0.01)
    cable("Sc_Stand", [(-0.1, 0.1, 0.28), (-0.16, 0.24, 0.02)], 0.018, "M_St_StrDark", g, res=1, bevel_res=0)


def clutter(root):
    # The stack of paper pallets before the printer's: pallets, reams in wrapping.
    p = group("Pallets", root, (-2.2, 3.08, 0))
    for k, (z, turn) in enumerate(((0.0, 0), (0.135, 3), (0.27, -2))):
        join("Pallet%d" % k, [b("PL%d_T%d" % (k, i), (0.92, 0.12, 0.025), (0, -0.3 + i * 0.2, z + 0.115), "M_St_StrPallet", p, rot=(0, 0, turn)) for i in range(4)]
             + [b("PL%d_F%d" % (k, i), (0.1, 0.72, 0.09), (-0.4 + i * 0.4, 0, z + 0.055), "M_St_StrPallet", p, rot=(0, 0, turn)) for i in range(3)])
    for i, (x, y, z, turn) in enumerate(((-0.2, 0.05, 0.4, 2), (0.24, 0.02, 0.4, -4), (-0.16, 0.06, 0.58, -6), (0.2, 0.0, 0.58, 3), (0.02, 0.05, 0.76, 9))):
        b("Ream%d" % i, (0.4, 0.3, 0.17), (x, y, z + 0.087), "M_Paper_Envelope" if i % 3 else "M_Paper_White", p, rot=(0, 0, turn), bev=0.012)
        b("Ream_Band%d" % i, (0.06, 0.304, 0.174), (x, y, z + 0.087), "M_St_StrTeal", p, rot=(0, 0, turn), bev=0.002)
    # A traffic cone.
    c = group("Cone", root, (-0.95, 2.42, 0))
    b("Cone_Foot", (0.32, 0.32, 0.035), (0, 0, 0.018), "M_St_StrDark", c, bev=0.012)
    lathe("Cone_Body", [(0, 0.03), (0.12, 0.03), (0.03, 0.6), (0, 0.6)], (0, 0, 0), "M_St_StrCone", c, segs=14)
    lathe("Cone_Band", [(0.092, 0.17), (0.068, 0.3), (0.062, 0.3), (0.086, 0.17)], (0, 0, 0), "M_Paper_White", c, segs=14)
    rubbish(root, "Rubbish_N", -3.7, 3.1, 1)
    rubbish(root, "Rubbish_S", -6.5, -3.1, 2, 4)
    rubbish(root, "Rubbish_E", 5.85, 3.15, 3, 2)
    bicycle(root, -7.4, 3.12)
    scooter(root)
    # Crates of empty bottles beside the noodle place, cartons put out by the laundry.
    for i in range(3):
        b("Crate%d" % i, (0.42, 0.32, 0.22), (-3.55, -3.28, 0.112 + i * 0.225), "M_St_Crate", root, rot=(0, 0, (i - 1) * 5), bev=0.018)
        cyl("Crate_Neck%d" % i, 0.022, 0.08, (-3.65 + i * 0.1, -3.28, 0.67), "M_Glass_Bottle", root, verts=8)
    carton("Street_Carton0", root, (5.25, 3.22, 0), (0.46, 0.34, 0.3), 8)
    carton("Street_Carton1", root, (5.2, 3.24, 0.31), (0.36, 0.3, 0.22), -12)
    carton("NIGHT_Carton0", root, (1.75, 3.1, 0), (0.44, 0.38, 0.34), -6, True)
    carton("NIGHT_Carton1", root, (2.22, 3.12, 0), (0.42, 0.36, 0.3), 9)
    carton("NIGHT_Carton2", root, (1.86, 3.11, 0.35), (0.38, 0.32, 0.26), 12)
    post_sign(root, "Sign_Yeongdeungpo", "roadsign", 1.25, -8.2, 2.42, 2.75, "east")
    post_sign(root, "Sign_OneWay", "oneway", 0.5, -5.5, 2.4, 2.35, "south")


# ---------------------------------------------------------------- the van at night

def office_chair(name, parent, pos, turn, mat="M_Fabric_Navy"):
    g = group(name, parent, pos, (0, 0, turn))
    join(name + "_Star", [b("%s_Spoke%d" % (name, i), (0.28, 0.045, 0.035), (math.cos(i * 1.2566) * 0.13, math.sin(i * 1.2566) * 0.13, 0.07), "M_St_StrDark", g,
                            rot=(0, 0, i * 72), bev=0.008) for i in range(5)])
    for i in range(5):
        sphere("%s_Castor%d" % (name, i), 0.03, (math.cos(i * 1.2566) * 0.25, math.sin(i * 1.2566) * 0.25, 0.03), "M_St_StrDark", g, seg=8, rings=5)
    cyl(name + "_Post", 0.028, 0.34, (0, 0, 0.08), "M_St_StrAlu", g)
    b(name + "_Seat", (0.44, 0.44, 0.08), (0, 0, 0.46), mat, g, bev=0.03)
    b(name + "_Spine", (0.08, 0.035, 0.34), (0, 0.22, 0.6), "M_St_StrDark", g)
    b(name + "_Back", (0.4, 0.07, 0.38), (0, 0.23, 0.86), mat, g, bev=0.035)


def van(root):
    """A white box van pointing east, its back open towards the building's door."""
    g = group("NIGHT_Van", root, (3.9, 1.35, 0))
    rear, front, w = -1.5, 0.82, 0.92            # the box along local x, half its width
    floor, top = 0.66, 2.38
    mid, ln = (rear + front) / 2, front - rear
    join("Van_Box", [b("VB_Floor", (ln, 2 * w, 0.07), (mid, 0, floor - 0.035), "M_St_StrVanTrim", g),
                     b("VB_Roof", (ln, 2 * w, 0.07), (mid, 0, top + 0.035), "M_St_StrVan", g, bev=0.025),
                     b("VB_South", (ln, 0.05, top - floor), (mid, -w + 0.025, (floor + top) / 2), "M_St_StrVan", g),
                     b("VB_North", (ln, 0.05, top - floor), (mid, w - 0.025, (floor + top) / 2), "M_St_StrVan", g),
                     b("VB_Bulk", (0.05, 2 * w, top - floor), (front - 0.025, 0, (floor + top) / 2), "M_St_StrVan", g)])
    join("Van_RearFrame", [b("VR_L", (0.07, 0.09, top - floor + 0.14), (rear, w - 0.03, (floor + top) / 2), "M_St_StrAlu", g),
                           b("VR_R", (0.07, 0.09, top - floor + 0.14), (rear, -w + 0.03, (floor + top) / 2), "M_St_StrAlu", g),
                           b("VR_T", (0.08, 2 * w, 0.36), (rear, 0, top - 0.11), "M_St_StrAlu", g),
                           b("VR_B", (0.08, 2 * w, 0.08), (rear, 0, floor - 0.02), "M_St_StrAlu", g)])
    join("Van_Ribs", [b("VRib%d_%d" % (s + 1, i), (0.04, 0.016, top - floor - 0.1), (rear + 0.35 + i * 0.44, s * (w - 0.058), (floor + top) / 2), "M_St_StrVanTrim", g, bev=0) for s in (-1, 1) for i in range(5)]
         + [b("VLath%d" % s, (ln - 0.16, 0.03, 0.07), (mid, s * (w - 0.066), 1.35), "M_St_StrPallet", g) for s in (-1, 1)])
    # The roll door, pushed up, and the name across the head of the opening.
    join("Van_RollDoor", [b("VRoll%d" % i, (0.05, 2 * w - 0.2, 0.05), (rear + 0.09 + i * 0.055, 0, top - 0.04), "M_St_StrShutter", g, bev=0.012) for i in range(6)])
    head = facing("Van_HeadSign", g, (rear - 0.045, 0, top - 0.15), "west")
    sign("Van_Head_Print", head, "vanside", 0.94, (0, -0.002, 0))
    for s, turn in ((-1, 0), (1, 180)):
        sign("Van_Side%d" % (s + 1), g, "vanside", 2.05, (mid, s * (w + 0.004), 1.62), (0, 0, turn))
    # The cab.
    cab = [(0.86, 0.5), (2.02, 0.5), (2.04, 1.12), (1.88, 1.28), (1.64, 2.02), (1.5, 2.1), (0.86, 2.1)]
    extrude_shape("Van_Cab", cab, 1.82, (0, 0.91, 0), "M_St_StrVan", g, rot=(90, 0, 0), bev=0.05)
    b("Van_Screen", (0.022, 1.6, 0.64), (1.778, 0, 1.66), "M_St_StrGlassDark", g, rot=(0, -17.9, 0), bev=0.004)
    for s in (-1, 1):
        pane = [(0.99, 1.36), (1.78, 1.36), (1.59, 1.95), (0.99, 1.95)]
        extrude_shape("Van_Pane%d" % (s + 1), pane, 0.012, (0, s * 0.915 + 0.006, 0), "M_St_StrGlassDark", g, rot=(90, 0, 0))
        b("Van_Seam%d" % (s + 1), (0.012, 0.006, 0.78), (0.96, s * 0.913, 0.93), "M_St_StrVanTrim", g, bev=0)
        b("Van_Handle%d" % (s + 1), (0.12, 0.02, 0.03), (1.1, s * 0.92, 1.24), "M_St_StrDark", g)
        cable("Van_MirrorArm%d" % (s + 1), [(1.82, s * 0.9, 1.4), (1.94, s * 1.04, 1.45)], 0.014, "M_St_StrDark", g, res=1, bevel_res=0)
        b("Van_Mirror%d" % (s + 1), (0.06, 0.09, 0.24), (1.95, s * 1.06, 1.53), "M_St_StrDark", g, bev=0.022)
        b("Van_Head%d" % (s + 1), (0.03, 0.24, 0.12), (2.045, s * 0.66, 0.85), "M_St_StrAwning", g, bev=0.02)
        b("Van_Tail%d" % (s + 1), (0.035, 0.13, 0.24), (rear - 0.035, s * 0.79, 0.55), "M_St_StrTail", g, bev=0.014)
        b("Van_Amber%d" % (s + 1), (0.035, 0.13, 0.07), (rear - 0.035, s * 0.79, 0.72), "M_St_LineYellow", g, bev=0.008)
    b("Van_Bumper", (0.1, 1.84, 0.14), (2.06, 0, 0.56), "M_St_StrVanTrim", g, bev=0.035)
    b("Van_Step", (0.18, 1.3, 0.06), (rear - 0.08, 0, 0.42), "M_St_StrVanTrim", g, bev=0.012)
    b("Van_Plate", (0.012, 0.47, 0.14), (rear - 0.176, 0.12, 0.43), "M_St_StrDark", g, bev=0.003)
    sign("Van_Plate_Print", facing("Van_PlateFace", g, (rear - 0.184, 0.12, 0.43), "west"), "vanplate", 0.45, (0, 0, 0))
    b("Van_Chassis", (3.4, 1.1, 0.16), (0.25, 0, 0.5), "M_St_StrDark", g, bev=0.02)
    for x in (-0.9, 1.5):
        for s in (-1, 1):
            cyl("Van_Tyre%d%d" % (x > 0, s + 1), 0.34, 0.22, (x, s * 0.83, 0.315), "M_Rubber_Black", g, rot=(90, 0, 0), verts=20, anchor="center", bev=0.05)
            cyl("Van_Hub%d%d" % (x > 0, s + 1), 0.16, 0.235, (x, s * 0.83, 0.315), "M_St_StrAlu", g, rot=(90, 0, 0), verts=14, anchor="center", bev=0.012)
            b("Van_Arch%d%d" % (x > 0, s + 1), (0.84, 0.06, 0.08), (x, s * 0.915, 0.7), "M_St_StrVanTrim", g, bev=0.025)
    # What has gone in: cartons, two office chairs, the whiteboard.
    for i, (x, y, z, sx, sy, sz, turn, label) in enumerate(((0.52, 0.55, 0, 0.44, 0.56, 0.4, 0, False), (0.52, -0.05, 0, 0.46, 0.5, 0.36, 3, False),
                                                           (0.52, 0.55, 0.41, 0.42, 0.5, 0.36, -4, False), (0.54, -0.04, 0.37, 0.4, 0.44, 0.3, 8, False),
                                                           (0.5, 0.5, 0.78, 0.38, 0.36, 0.26, 10, False), (-0.02, 0.6, 0, 0.46, 0.4, 0.34, -2, False), (-1.16, -0.56, 0, 0.42, 0.46, 0.36, 84, True))):
        carton("Van_Carton%d" % i, g, (x, y, floor + z), (sx, sy, sz), turn, label)
    office_chair("Van_Chair0", g, (-0.06, -0.48, floor), 70)
    office_chair("Van_Chair1", g, (-0.66, 0.46, floor), 200, "M_Fabric_Mustard")
    wb = group("Van_Whiteboard", g, (0.18, 0.16, floor), (0, 0, -68))
    b("WB_Board", (0.96, 0.03, 0.66), (0, 0, 0.36), "M_St_StrAlu", wb, rot=(-8, 0, 0), bev=0.008)
    sign("WB_Print", wb, "whiteboard", 0.9, (0, -0.022, 0.36), (-8, 0, 0))
    b("Van_Blanket", (0.5, 0.3, 0.12), (-1.05, 0.62, floor + 0.06), "M_Fabric_Navy", g, rot=(0, 0, -14), bev=0.05)


# ----------------------------------------------------------------

MARKS = {
    "eye_street": (1.3, -2.7, 1.6), "hanil_str": (0.1, 3.5, 3.2),
    "boy_str": (0.75, 2.0, 0.0), "eye_door_str": (0.35, 0.6, 1.58), "door_str": (0.0, 3.5, 1.3),
    "eye_plates_str": (1.0, 2.1, 1.6), "plates_str": (1.15, 3.5, 1.65), "upstairs_str": (-1.0, 3.5, 9.0),
    "eye_pasta_str": (-0.3, 1.6, 1.58), "pasta_str": (-0.3, -3.5, 1.7),
    "eye_out_str": (0.0, 2.75, 1.66), "van_str": (3.7, 1.4, 1.3),
    "jang_str": (2.0, 2.0, 0.0), "cha_str": (1.0, 2.9, 0.0), "ryu_str": (-1.7, 1.2, 0.0),
    "eye_lane_str": (-3.6, 0.2, 1.58), "lane_str": (6.0, 0.6, 1.5), "eye_van_str": (1.2, 0.2, 1.58),
}


def build(root):
    ground(root)
    ends(root)
    hanil(root)
    restaurant(root)
    neighbours(root)
    poles(root)
    clutter(root)
    van(root)
    for n, p in MARKS.items():
        st.mark(root, n, p)


NIGHT = {"time": "NIGHT"}
SHOTS = [("street", "eye_street", "hanil_str"), ("street_night", "eye_street", "hanil_str", NIGHT), ("up", "eye_street", "upstairs_str"), ("up_night", "eye_street", "upstairs_str", NIGHT),
         ("door", "eye_door_str", "door_str"), ("plates", "eye_plates_str", "plates_str"), ("pasta", "eye_pasta_str", "pasta_str"), ("pasta_night", "eye_out_str", "pasta_str", NIGHT),
         ("pasta_day_out", "eye_out_str", "pasta_str"), ("van", "eye_van_str", "van_str", NIGHT), ("lane_night", "eye_lane_str", "lane_str", NIGHT), ("lane", "eye_lane_str", "lane_str"),
         ("west", (3.0, -0.4, 1.65), (-9.0, 0.2, 1.8)), ("wide", (-8.6, -1.6, 4.6), (2.0, 0.8, 1.2)), ("wide_night", (8.6, -1.4, 4.2), (-1.0, 0.8, 1.4), NIGHT),
         ("south_w", (-2.4, 1.2, 1.7), (-6.0, -3.2, 1.6)), ("north_e", (3.5, -2.6, 1.8), (6.0, 3.4, 2.0))]
