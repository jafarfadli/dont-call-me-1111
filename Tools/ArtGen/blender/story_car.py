"""Chapter 3's car: an older small sedan, seen from the front passenger seat on a winter afternoon. Built and exported
by story_sets.py:
    Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- car [--preview OUT_DIR]

+X is the front of the car, the driver sits on the left (+Y). What the game moves by name: WHEEL_Car (turns about its
own +Z, which runs back up the steering column), FRESH_Leaf (swings from the thread's top), SecondPhone_Screen.
NIGHT_ is the same car late on a snowy night: the instruments and the map lit, a blanket on the back seat, which is then
free of her papers (DAY_File_Folders, DAY_Leaflets). The views outside get their night pictures from the game.
"""
import math

import bmesh
import bpy
from mathutils import Vector

import atlas_car
import dcm
import story_sets as st
from dcm import box, cable, cylinder, group, lathe, plane, sphere, uv_job
from props import card, flat

S = atlas_car.region
INSIDE = Vector((0.0, 0.0, 0.8))


def sheet(name, parent, w_px_key, w, pos, rot=(0, 0, 0), mat="M_St_CarSigns"):
    """A printed thing from the car's atlas, `w` metres wide, facing local -Y."""
    return card(name, parent, w, w / atlas_car.aspect(w_px_key), pos, rot, mat, S(w_px_key))


def lying(name, parent, key, w, pos, spin=0, mat="M_St_CarSigns"):
    return flat(name, parent, w, w / atlas_car.aspect(key), pos, spin, mat, S(key))


def quad(name, parent, pts, mat, toward=INSIDE):
    """A flat pane through the points, its face toward the inside of the car."""
    vs = [Vector(p) for p in pts]
    centre = sum(vs, Vector()) / len(vs)
    normal = (vs[1] - vs[0]).cross(vs[2] - vs[0])
    if normal.dot(toward - centre) < 0:
        vs.reverse()
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in vs])
    return dcm.mesh_object(name, bm, mat, parent, (0, 0, 0), (0, 0, 0))


def prism(name, parent, pts, off, mat, bev=0.012):
    """A solid: the outline `pts`, pushed out by the vector `off`."""
    a = [Vector(p) for p in pts]
    b = [p + Vector(off) for p in a]
    bm = bmesh.new()
    va = [bm.verts.new(p) for p in a]
    vb = [bm.verts.new(p) for p in b]
    n = len(a)
    bm.faces.new(va)
    bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((va[i], va[j], vb[j], vb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = dcm.mesh_object(name, bm, mat, parent, (0, 0, 0), (0, 0, 0))
    dcm.bevel(ob, bev, 2)
    return ob


def profile(name, parent, pts, y0, y1, mat, bev=0.015):
    """A shape drawn in (x, z) and run across the car from y0 to y1."""
    return prism(name, parent, [(x, y0, z) for x, z in pts], (0, y1 - y0, 0), mat, bev)


# ---------------------------------------------------------------- the body

def side_y(s, z):
    """The inner face of the car's side at this height: it leans in above the sill."""
    return s * (0.70 - 0.08 * max(0.0, min(1.0, (z - 0.85) / 0.43)))


def shell(root):
    sh = group("Car_Shell", root)
    st.surface("Car_Floor", (2.5, 1.52, 0.08), (-0.15, 0, -0.04), "M_St_CarCarpet", sh)
    box("Car_Firewall", (0.06, 1.52, 0.9), (1.05, 0, 0.45), "M_St_CarDashLow", sh, bev=0)
    for s, name in ((1, "Floor_Driver"), (-1, "Floor_Passenger")):
        box("Mat_%s" % name, (0.48, 0.4, 0.012), (0.55, s * 0.39, 0.008), "M_St_CarMat", sh, bev=0.01)
        box("Mat_%s_Rim" % name, (0.4, 0.32, 0.004), (0.55, s * 0.39, 0.016), "M_St_CarCarpet", sh, bev=0)
    # Roof lining, with its two lamps and grab handles.
    profile("Car_Roof", sh, [(0.50, 1.29), (-1.04, 1.29), (-1.04, 1.35), (0.50, 1.35)], -0.64, 0.64, "M_St_CarLining")
    profile("Car_Header", sh, [(0.50, 1.262), (0.43, 1.29), (0.50, 1.31), (0.54, 1.28)], -0.63, 0.63, "M_St_CarLining", 0.008)
    box("Dome_Lamp", (0.16, 0.11, 0.02), (-0.05, 0, 1.283), "M_Plastic_White", sh, bev=0.008)
    box("Dome_Lens", (0.09, 0.07, 0.01), (-0.05, 0, 1.271), "M_St_CarLamp", sh, bev=0.004)
    for s in (-1, 1):
        cable("Grab%d" % s, [(-0.02, s * 0.60, 1.285), (0.0, s * 0.585, 1.245), (0.16, s * 0.585, 1.245), (0.18, s * 0.60, 1.285)], 0.011, "M_St_CarTrim", sh, res=4)
        # The rails above the doors and the pillars: front, middle, back.
        prism("Rail%d" % s, sh, [(0.50, s * 0.62, 1.26), (-1.04, s * 0.62, 1.26), (-1.04, s * 0.62, 1.30), (0.50, s * 0.62, 1.30)], (0, s * 0.07, 0), "M_St_CarLining")
        prism("PillarA%d" % s, sh, [(0.94, s * 0.69, 0.83), (1.03, s * 0.69, 0.85), (0.56, s * 0.61, 1.29), (0.47, s * 0.61, 1.28)], (0, s * 0.07, 0), "M_St_CarLining")
        prism("PillarB%d" % s, sh, [(-0.57, s * 0.69, 0.82), (-0.46, s * 0.69, 0.82), (-0.48, s * 0.615, 1.28), (-0.56, s * 0.615, 1.28)], (0, s * 0.07, 0), "M_St_CarTrim")
        prism("PillarC%d" % s, sh, [(-1.22, s * 0.69, 0.84), (-0.98, s * 0.69, 0.84), (-0.94, s * 0.615, 1.29), (-1.07, s * 0.615, 1.29)], (0, s * 0.07, 0), "M_St_CarTrim")
        # Glass: front and back, each side.
        quad("Glass_Front%d" % s, sh, [(0.93, side_y(s, 0.85), 0.85), (0.50, side_y(s, 1.27), 1.27), (-0.50, side_y(s, 1.27), 1.27), (-0.50, side_y(s, 0.85), 0.85)], "M_St_CarGlass")
        quad("Glass_Rear%d" % s, sh, [(-0.54, side_y(s, 0.85), 0.85), (-0.54, side_y(s, 1.27), 1.27), (-0.99, side_y(s, 1.27), 1.27), (-1.16, side_y(s, 0.88), 0.88)], "M_St_CarGlass")
        for a, b in ((0.93, -0.50), (-0.54, -1.18)):
            box("Seal%d_%d" % (s, int(a * 100)), (a - b, 0.016, 0.022), ((a + b) / 2, s * 0.694, 0.855), "M_Plastic_Black", sh, bev=0.004)
        side_mirror(sh, s)
    quad("Windscreen", sh, [(1.0, -0.69, 0.86), (1.0, 0.69, 0.86), (0.50, 0.61, 1.285), (0.50, -0.61, 1.285)], "M_St_CarGlass")
    quad("Rear_Window", sh, [(-1.30, -0.68, 0.91), (-1.30, 0.68, 0.91), (-1.02, 0.61, 1.29), (-1.02, -0.61, 1.29)], "M_St_CarGlass")
    box("Screen_Seal", (0.04, 1.40, 0.025), (1.005, 0, 0.855), "M_Plastic_Black", sh, bev=0.006)
    profile("Parcel_Shelf", sh, [(-1.08, 0.86), (-1.32, 0.90), (-1.32, 0.80), (-1.08, 0.80)], -0.72, 0.72, "M_St_CarDash")
    box("Rear_Wall", (0.06, 1.52, 0.86), (-1.34, 0, 0.45), "M_St_CarTrim", sh, bev=0)
    # The bonnet and the wipers lying on it.
    profile("Bonnet", sh, [(1.02, 0.75), (1.04, 0.83), (1.45, 0.80), (1.75, 0.70), (1.75, 0.62)], -0.72, 0.72, "M_St_CarPaint", 0.03)
    for i, (y0, y1) in enumerate(((0.62, 0.08), (-0.02, -0.52))):
        cable("Wiper%d" % i, [(1.03, y0, 0.852), (0.985, y1, 0.885)], 0.008, "M_Plastic_Black", sh, res=2)


def side_mirror(sh, s):
    box("SideMirror%d" % s, (0.09, 0.2, 0.12), (0.85, s * 0.86, 0.90), "M_St_CarPaint", sh, bev=0.04, segs=3)
    box("SideMirrorGlass%d" % s, (0.008, 0.17, 0.09), (0.803, s * 0.86, 0.90), "M_St_CarMirror", sh, bev=0.003)
    box("SideMirrorArm%d" % s, (0.05, 0.08, 0.03), (0.86, s * 0.75, 0.87), "M_Plastic_Black", sh, bev=0.008)


def doors(root):
    g = group("Car_Doors", root)
    for s in (-1, 1):
        tag = "D" if s > 0 else "P"
        profile("Door%s_Panel" % tag, g, [(1.04, 0.0), (1.04, 0.845), (-0.50, 0.845), (-0.50, 0.0)], s * 0.70, s * 0.76, "M_St_CarTrim")
        profile("Door%s_Top" % tag, g, [(0.98, 0.79), (0.98, 0.845), (-0.49, 0.845), (-0.49, 0.79)], s * 0.675, s * 0.71, "M_St_CarDash")
        profile("Door%s_Inset" % tag, g, [(0.72, 0.42), (0.72, 0.72), (-0.42, 0.72), (-0.42, 0.42)], s * 0.685, s * 0.705, "M_St_CarCloth2")
        # Armrest with the window switches, and the pull.
        profile("Door%s_Arm" % tag, g, [(0.36, 0.585), (0.30, 0.63), (-0.30, 0.63), (-0.34, 0.585)], s * 0.63, s * 0.70, "M_St_CarDashLow")
        for i in range(2 if s < 0 else 4):
            box("Door%s_Switch%d" % (tag, i), (0.032, 0.022, 0.012), (0.27 - i * 0.042, s * 0.652, 0.634), "M_Plastic_Black", g, bev=0.004)
        box("Door%s_HandleCup" % tag, (0.14, 0.012, 0.055), (0.50, s * 0.694, 0.735), "M_Plastic_Black", g, bev=0.004)
        cable("Door%s_Handle" % tag, [(0.45, s * 0.69, 0.735), (0.47, s * 0.672, 0.735), (0.56, s * 0.672, 0.735)], 0.009, "M_Metal_Chrome", g, res=3)
        cylinder("Door%s_Speaker" % tag, 0.085, 0.014, (0.88, s * 0.70, 0.30), "M_Plastic_Black", g, rot=(90, 0, 0), verts=28, anchor="center", bev=0.004)
        for k in (0.062, 0.035):
            st.ring("Door%s_Grille%d" % (tag, int(k * 1000)), g, (0.88, s * 0.690, 0.30), k, 0.004, "M_Metal_Gray", segs=20)
        # The pocket: a lip with its two ends and floor.
        profile("Door%s_Pocket" % tag, g, [(0.76, 0.14), (0.76, 0.27), (0.72, 0.305), (0.28, 0.305), (0.18, 0.24), (0.18, 0.14)], s * 0.622, s * 0.642, "M_St_CarDashLow", 0.006)
        profile("Door%s_PocketFloor" % tag, g, [(0.76, 0.14), (0.76, 0.16), (0.18, 0.16), (0.18, 0.14)], s * 0.63, s * 0.70, "M_St_CarDashLow", 0.003)
        # The back door.
        profile("Door%s_Back" % tag, g, [(-0.50, 0.0), (-0.50, 0.845), (-1.30, 0.875), (-1.30, 0.0)], s * 0.70, s * 0.76, "M_St_CarTrim")
        profile("Door%s_BackArm" % tag, g, [(-0.56, 0.585), (-0.60, 0.63), (-0.94, 0.63), (-0.98, 0.585)], s * 0.64, s * 0.70, "M_St_CarDashLow")


# ---------------------------------------------------------------- seats and belts

def front_seat(root, name, y):
    g = group(name, root, (0, y, 0))
    for sx in (-1, 1):
        box(name + "_Runner%d" % sx, (0.55, 0.04, 0.06), (0.06, sx * 0.19, 0.04), "M_Metal_Black", g, bev=0.006)
    box(name + "_Base", (0.46, 0.46, 0.24), (0.05, 0, 0.19), "M_St_CarDash", g, bev=0.03)
    box(name + "_Cushion", (0.50, 0.34, 0.11), (0.08, 0, 0.358), "M_St_CarCloth", g, bev=0.045, segs=3)
    for s in (-1, 1):
        box(name + "_Bolster%d" % s, (0.50, 0.095, 0.13), (0.08, s * 0.205, 0.372), "M_St_CarCloth2", g, bev=0.045, segs=3)
    back = group(name + "_BackRest", g, (-0.16, 0, 0.40), (0, -11, 0))
    box(name + "_Back", (0.11, 0.34, 0.56), (-0.055, 0, 0.29), "M_St_CarCloth", back, bev=0.045, segs=3)
    for s in (-1, 1):
        box(name + "_Side%d" % s, (0.15, 0.095, 0.55), (-0.045, s * 0.205, 0.29), "M_St_CarCloth2", back, bev=0.045, segs=3)
    for k in (0.2, 0.34):
        box(name + "_Seam%d" % int(k * 100), (0.006, 0.31, 0.008), (0.001, 0, k), "M_St_CarCloth2", back, bev=0.002)
    for s in (-1, 1):
        cylinder(name + "_Post%d" % s, 0.008, 0.1, (-0.075, s * 0.07, 0.55), "M_Metal_Chrome", back, verts=10)
    box(name + "_Head", (0.11, 0.27, 0.17), (-0.075, 0, 0.71), "M_St_CarCloth", back, bev=0.05, segs=4)


def belts(root):
    g = group("Car_Belts", root)
    for s in (-1, 1):
        box("Retractor%d" % s, (0.07, 0.02, 0.05), (-0.51, s * 0.68, 1.10), "M_Plastic_Black", g, bev=0.008)
        prism("Webbing%d" % s, g, [(-0.535, s * 0.672, 1.10), (-0.49, s * 0.672, 1.10), (-0.43, s * 0.672, 0.30), (-0.475, s * 0.672, 0.30)], (0, -s * 0.004, 0), "M_St_CarBelt", bev=0)
    # The passenger's buckle, beside the seat.
    b = group("PROP_Belt", root, (-0.04, -0.125, 0.46), (0, -18, 0))
    box("Belt_Stalk", (0.035, 0.012, 0.11), (0, 0, -0.065), "M_St_CarBelt", b, bev=0.003)
    box("Belt_Buckle", (0.052, 0.032, 0.075), (0, 0, 0.015), "M_Plastic_Black", b, bev=0.008)
    box("Belt_Button", (0.03, 0.022, 0.012), (0, 0, 0.054), "M_Plastic_Red", b, bev=0.004)


def back_bench(root):
    g = group("Back_Bench", root)
    box("Bench_Base", (0.46, 1.38, 0.28), (-0.78, 0, 0.16), "M_St_CarDash", g, bev=0.03)
    for i, (y, w) in enumerate(((0.45, 0.47), (0.0, 0.42), (-0.45, 0.47))):
        box("Bench_Cushion%d" % i, (0.48, w, 0.12), (-0.76, y, 0.36), "M_St_CarCloth", g, bev=0.045, segs=3)
        box("Bench_Back%d" % i, (0.13, w, 0.54), (-1.055, y, 0.66), "M_St_CarCloth", g, rot=(0, -12, 0), bev=0.05, segs=3)
    for y in (-0.45, 0.45):
        box("Bench_Head%d" % int(y * 100), (0.09, 0.24, 0.13), (-1.15, y, 0.99), "M_St_CarCloth2", g, rot=(0, -12, 0), bev=0.04, segs=3)
    # A knitted cushion in brick red with two ochre bands.
    k = group("Knit_Cushion", g, (-0.91, -0.44, 0.575), (0, -20, 6))
    st.soft("Knit_Body", (0.11, 0.32, 0.3), 0.3, (0, 0, 0), "M_St_CarKnit", k)
    for z in (-0.06, 0.06):
        box("Knit_Band%d" % int(z * 100), (0.01, 0.29, 0.035), (0.07, 0, z), "M_St_CarKnit2", k, bev=0.004)
    for i in range(5):
        sphere("Knit_Button%d" % i, 0.011, (0.078, -0.1 + i * 0.05, 0), "M_St_CarLining", k, seg=10, rings=6)


def files(root):
    g = group("PROP_Files", root, (-0.77, 0.27, 0.42), (0, 0, -8))
    box("File_Box", (0.20, 0.27, 0.34), (0, 0, 0.17), "M_St_CarFile", g, bev=0.012)
    box("File_Lid", (0.21, 0.28, 0.035), (0, 0, 0.352), "M_St_CarFile", g, bev=0.008)
    st.ring("File_Pull", g, (0.102, 0, 0.055), 0.022, 0.005, "M_Metal_Chrome", turn="x")
    sheet("File_Debt", g, "debt", 0.20, (0.103, 0, 0.262), (0, 0, 90))
    sheet("File_Clients", g, "clients", 0.20, (0.103, 0, 0.155), (0, 0, 90))
    f = group("DAY_File_Folders", g, (0.02, -0.27, 0), (0, 0, 12))
    for i, mat in enumerate(("M_Kraft", "M_St_CarKnit2", "M_Kraft")):
        box("Folder%d" % i, (0.31, 0.23, 0.016), (0.004 * i, -0.006 * i, 0.012 + i * 0.019), mat, f, rot=(0, 0, i * 4 - 4), bev=0.004)
    lying("Folder_Tab", f, "tab", 0.15, (0.03, 0, 0.06), 90)
    # A fan of her centre's leaflets beside them.
    fan = group("DAY_Leaflets", root)
    for i, (dy, spin) in enumerate(((0.0, 118), (-0.045, 98), (-0.085, 76))):
        lying("Leaflet%d" % i, fan, "leaflet", 0.11, (-0.655 - 0.012 * i, 0.085 + dy * 0.8, 0.481 + 0.002 * i), spin, "M_St_CarSignsPaper")


# ---------------------------------------------------------------- the dashboard and the console

def vent(parent, name, y, z, w):
    g = group(name, parent, (0.664, y, z))
    box(name + "_Frame", (0.016, w, 0.062), (0, 0, 0), "M_Metal_Chrome", g, bev=0.008)
    box(name + "_Hole", (0.012, w - 0.016, 0.046), (-0.005, 0, 0), "M_Plastic_Black", g, bev=0.003)
    for k in (-1, 0, 1):
        box(name + "_Slat%d" % k, (0.012, w - 0.022, 0.005), (-0.011, 0, k * 0.014), "M_Metal_Gray", g, bev=0.001)
    box(name + "_Tab", (0.012, 0.012, 0.022), (-0.018, 0, 0), "M_Metal_Chrome", g, bev=0.003)


def dashboard(root):
    g = group("Car_Dash", root)
    profile("Dash_Top", g, [(0.70, 0.775), (0.665, 0.80), (0.675, 0.85), (0.72, 0.865), (1.01, 0.855), (1.01, 0.775)], -0.70, 0.70, "M_St_CarDash", 0.02)
    profile("Dash_Band", g, [(0.675, 0.715), (0.675, 0.778), (1.01, 0.778), (1.01, 0.715)], -0.70, 0.70, "M_St_CarWood", 0.006)
    profile("Dash_Low", g, [(0.73, 0.50), (0.685, 0.56), (0.68, 0.718), (1.02, 0.718), (1.02, 0.50)], -0.70, 0.70, "M_St_CarDashLow", 0.02)
    # The glovebox.
    profile("Glovebox_Door", g, [(0.675, 0.55), (0.668, 0.695), (0.70, 0.695), (0.70, 0.55)], -0.58, -0.20, "M_St_CarDashLow", 0.008)
    box("Glovebox_Latch", (0.014, 0.09, 0.022), (0.664, -0.39, 0.665), "M_Plastic_Black", g, bev=0.005)
    cylinder("Glovebox_Lock", 0.01, 0.008, (0.668, -0.25, 0.665), "M_Metal_Chrome", g, rot=(0, -90, 0), verts=12)
    vent(g, "Vent_P", -0.57, 0.745, 0.15)
    vent(g, "Vent_C1", -0.055, 0.745, 0.095)
    vent(g, "Vent_C2", 0.055, 0.745, 0.095)
    vent(g, "Vent_D", 0.61, 0.745, 0.13)
    # The heater's knobs under the vents.
    box("Climate_Panel", (0.02, 0.27, 0.07), (0.668, 0, 0.645), "M_Plastic_Black", g, bev=0.006)
    sheet("Climate_Face", g, "climate", 0.25, (0.655, 0, 0.645), (0, 0, -90))
    for y in (0.0945, 0.0, -0.0945):
        cylinder("Knob%d" % int(y * 1000 + 500), 0.015, 0.018, (0.655, y, 0.645), "M_Metal_Gray", g, rot=(0, -90, 0), verts=16, bev=0.003)
    # The instruments under their hood.
    cl = group("Cluster", g, (0.705, 0.38, 0.90))
    profile("Cluster_Hood", cl, [(0.04, -0.04), (0.04, 0.052), (-0.03, 0.066), (-0.055, 0.055), (0.0, 0.048), (0.012, -0.04)], -0.19, 0.19, "M_St_CarDash", 0.006)
    for s in (-1, 1):
        profile("Cluster_Cheek%d" % s, cl, [(0.05, -0.05), (0.05, 0.055), (-0.035, 0.05), (-0.02, -0.05)], s * 0.165, s * 0.19, "M_St_CarDash", 0.006)
    sheet("Cluster_Face", cl, "cluster", 0.31, (-0.004, 0, 0.001), (0, 0, -90), "M_St_CarPhone")
    # The centre screen, standing on the dash and turned to the driver a little.
    sc = group("Centre_Screen", g, (0.685, 0.0, 0.875), (0, 0, -10))
    box("Screen_Stem", (0.03, 0.06, 0.04), (0.02, 0, -0.01), "M_Plastic_Black", sc, bev=0.006)
    box("Screen_Case", (0.03, 0.212, 0.138), (0.012, 0, 0.067), "M_Plastic_Black", sc, bev=0.01)
    sheet("NAV_Screen", sc, "nav", 0.196, (-0.0045, 0, 0.067), (0, 0, -90), "M_St_CarPhone")
    # The parking number, leaning against the windscreen.
    p = group("Parking_Plate", g, (0.82, -0.21, 0.865), (0, 0, -8))
    box("Plate_Back", (0.012, 0.165, 0.072), (0.01, 0, 0.034), "M_St_CarFile", p, rot=(0, 18, 0), bev=0.004)
    sheet("Plate_Face", p, "plate", 0.16, (0.0015, 0, 0.0355), (-18, 0, -90))
    # Her phone in its holder by the driver's vent, dark.
    h = group("Phone_Holder", g, (0.645, 0.17, 0.79), (0, 0, -14))
    cylinder("Holder_Arm", 0.012, 0.07, (-0.005, 0, -0.03), "M_Plastic_Black", h, rot=(0, 90, 0), verts=10)
    box("Holder_Body", (0.014, 0.085, 0.05), (-0.012, 0, -0.02), "M_Plastic_Black", h, bev=0.006)
    box("Holder_Phone", (0.01, 0.075, 0.15), (-0.026, 0, 0.022), "M_Plastic_Black", h, bev=0.008)
    box("Holder_Glass", (0.002, 0.066, 0.136), (-0.032, 0, 0.022), "M_St_CarMirror", h, bev=0)
    for s in (-1, 1):
        box("Holder_Claw%d" % s, (0.022, 0.008, 0.026), (-0.022, s * 0.042, -0.012), "M_Metal_Gray", h, bev=0.002)
    # A tissue box and a knitted coaster on the dash's far corner, a little ceramic dog by the parking plate.
    d = group("Dash_Dog", g, (0.80, 0.02, 0.856))
    d.location = (0.84, -0.42, 0.862)
    st.soft("Dog_Body", (0.04, 0.06, 0.04), 0.4, (0, 0, 0.025), "M_St_CarLining", d)
    sphere("Dog_Head", 0.023, (-0.012, -0.022, 0.062), "M_St_CarLining", d, seg=14, rings=9)
    for s in (-1, 1):
        sphere("Dog_Ear%d" % s, 0.01, (-0.012, -0.022 + s * 0.022, 0.068), "M_St_CarWood", d, seg=8, rings=5, scale=(0.7, 0.7, 1.4))
        sphere("Dog_Eye%d" % s, 0.0035, (-0.033, -0.022 + s * 0.008, 0.067), "M_Plastic_Black", d, seg=6, rings=4)
    sphere("Dog_Nose", 0.005, (-0.035, -0.022, 0.058), "M_Plastic_Black", d, seg=8, rings=5)


def wheel(root):
    hub = (0.52, 0.38, 0.80)
    tilt = 25
    w = group("WHEEL_Car", root, hub, (0, -(90 - tilt), 0))
    # Local +Z runs back up the column to the driver; local +X is up the wheel, local +Y the car's +Y.
    r = 0.175
    pts = [(r * math.cos(a), r * math.sin(a), 0) for a in [k * 2 * math.pi / 28 for k in range(29)]]
    cable("Wheel_Rim", pts, 0.017, "M_St_CarWheel", w, res=3, bevel_res=2)
    for a in (90, 270):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        box("Wheel_Spoke%d" % a, (0.042, 0.14, 0.02), (-0.012, s * 0.095, -0.006), "M_St_CarWheel", w, bev=0.008)
    box("Wheel_SpokeLow", (0.13, 0.05, 0.02), (-0.10, 0, -0.006), "M_St_CarWheel", w, bev=0.008)
    box("Wheel_Pad", (0.11, 0.14, 0.04), (-0.008, 0, 0.0), "M_St_CarDash", w, bev=0.03, segs=3)
    cylinder("Wheel_Badge", 0.017, 0.006, (-0.008, 0, 0.019), "M_Metal_Chrome", w, verts=18, bev=0.002)
    # The column and the two stalks stay still.
    g = group("Column", root, hub, (0, -(90 - tilt), 0))
    cylinder("Column_Shaft", 0.032, 0.20, (0, 0, -0.215), "M_Plastic_Black", g, verts=14)
    box("Column_Cowl", (0.085, 0.11, 0.08), (0, 0, -0.09), "M_St_CarDash", g, bev=0.02)
    for s in (-1, 1):
        cable("Stalk%d" % s, [(0, s * 0.05, -0.085), (0.01, s * 0.13, -0.07), (0.02, s * 0.175, -0.06)], 0.009, "M_Plastic_Black", g, res=3)


def console(root):
    g = group("Car_Console", root)
    profile("Console_Body", g, [(0.72, 0.0), (0.72, 0.56), (0.52, 0.50), (-0.12, 0.49), (-0.14, 0.0)], -0.115, 0.115, "M_St_CarDashLow", 0.02)
    profile("Console_Top", g, [(0.57, 0.496), (0.57, 0.508), (0.10, 0.503), (0.10, 0.49)], -0.10, 0.10, "M_St_CarDash", 0.004)
    box("Armrest_Pad", (0.20, 0.17, 0.07), (-0.03, 0, 0.515), "M_St_CarCloth2", g, bev=0.028, segs=3)
    # Gear lever in its boot, and the handbrake.
    lathe("Gear_Boot", [(0, 0), (0.055, 0), (0.04, 0.025), (0.018, 0.05), (0, 0.052)], (0.52, 0.0, 0.505), "M_Plastic_Black", g, segs=14, angle=30)
    cylinder("Gear_Rod", 0.011, 0.07, (0.52, 0, 0.545), "M_Metal_Chrome", g, verts=10)
    sphere("Gear_Knob", 0.029, (0.52, 0, 0.625), "M_St_CarWheel", g, seg=16, rings=10, scale=(1, 1, 1.15))
    cable("Handbrake", [(0.12, 0.085, 0.50), (0.20, 0.085, 0.545), (0.29, 0.085, 0.565)], 0.014, "M_Plastic_Black", g, res=4)
    # Two cup holders; her paper cup in one, the hand cream in the other.
    for s in (-1, 1):
        st.ring("Cup_Rim%d" % s, g, (0.415, s * 0.047, 0.511), 0.041, 0.006, "M_Metal_Chrome", turn="z", segs=20)
        cylinder("Cup_Hole%d" % s, 0.038, 0.004, (0.415, s * 0.047, 0.506), "M_Plastic_Black", g, verts=20)
    lathe("Paper_Cup", [(0, 0), (0.027, 0), (0.036, 0.085), (0, 0.085)], (0.415, 0.047, 0.51), "M_Kraft", g, segs=20, angle=40)
    cylinder("Paper_Lid", 0.038, 0.012, (0.415, 0.047, 0.595), "M_Plastic_White", g, verts=20, bev=0.003)
    hc = group("Hand_Cream", g, (0.415, -0.047, 0.51), (6, 0, -20))
    tube = box("Cream_Tube", (0.026, 0.048, 0.10), (0, 0, 0.055), "M_St_CarCream", hc, bev=0.01, segs=3)
    cylinder("Cream_Cap", 0.014, 0.026, (0, 0, 0.105), "M_Plastic_White", hc, verts=14, bev=0.003)
    sheet("Cream_Label", hc, "cream", 0.04, (-0.0137, 0, 0.055), (0, 0, -90))
    # A shallow tray behind them, with a lip, and in it the second phone.
    for name, size, pos in (("F", (0.012, 0.19, 0.016), (0.355, 0, 0.512)), ("B", (0.012, 0.19, 0.016), (0.135, 0, 0.51)),
                            ("L", (0.22, 0.012, 0.016), (0.245, 0.094, 0.511)), ("R", (0.22, 0.012, 0.016), (0.245, -0.094, 0.511))):
        box("Tray_" + name, size, pos, "M_St_CarDash", g, bev=0.004)
    box("Tray_Floor", (0.21, 0.18, 0.004), (0.245, 0, 0.507), "M_St_CarMat", g, bev=0)
    ph = group("PROP_SecondPhone", root, (0.243, -0.012, 0.509), (0, 0, -34))
    box("SecondPhone_Body", (0.078, 0.158, 0.010), (0, 0, 0.005), "M_Plastic_Black", ph, bev=0.004, segs=3)
    lying("SecondPhone_Screen", ph, "phone", 0.070, (0, 0, 0.0105), 0, "M_St_CarPhone")


def lanyard(root):
    """Her card from work, put down on the armrest with its strap in a loop."""
    g = group("Lanyard", root, (-0.02, 0.0, 0.562), (0, 0, -68))
    box("Card_Holder", (0.094, 0.064, 0.004), (0, 0, 0), "M_Plastic_White", g, bev=0.001)
    lying("Card_Face", g, "idcard", 0.086, (0, 0, 0.0025))
    box("Card_Clip", (0.012, 0.022, 0.006), (-0.052, 0, 0.001), "M_Metal_Chrome", g, bev=0.001)
    cable("Card_Strap", [(-0.056, 0, 0.001), (-0.085, 0.03, 0.001), (-0.075, 0.062, 0.001), (-0.02, 0.058, 0.001), (0.035, 0.048, 0.001),
                         (0.02, 0.07, 0.0), (-0.055, 0.078, -0.004), (-0.09, 0.045, 0.0), (-0.066, 0.008, 0.001), (-0.056, 0, 0.001)],
          0.0035, "M_St_CarKnit2", g, res=5, bevel_res=1)


def coupons(root):
    """Her stack of coffee vouchers, standing askew in the passenger door's pocket, their faces to the seat."""
    g = group("PROP_Coupons", root, (0.52, -0.662, 0.347), (0, 0, 180))
    lean = group("Coupons_Lean", g, (0, 0, 0), (-24, 0, 0))
    w, h = 0.19, 0.19 / atlas_car.aspect("coupon")
    for i in range(5):
        # Local -Y is toward the seat: the top voucher is the nearest, each one behind it a little askew.
        v = group("Voucher%d" % i, lean, (0.004 * i * (-1) ** i, 0.0028 * i, 0.003 * i), (0, -9 + i * 2.6, 0))
        box("Voucher_Paper%d" % i, (w, 0.0014, h), (0, 0.0009, 0), "M_St_CarPaper" if i % 2 else "M_Kraft", v, bev=0)
        if i == 0:
            sheet("Voucher_Face", v, "coupon", w, (0, -0.0004, 0))
    band = group("Coupons_Band", lean, (-0.055, 0.004, 0), (0, -9, 0))
    box("Band", (0.008, 0.012, h + 0.012), (0, 0.002, 0.003), "M_Plastic_Red", band, bev=0.001)


# ---------------------------------------------------------------- things up high

def overhead(root):
    g = group("Car_Overhead", root)
    # Mirror on its stalk, the dashcam beside it.
    cable("Mirror_Stalk", [(0.555, 0, 1.258), (0.515, 0, 1.215)], 0.009, "M_Plastic_Black", g, res=2)
    box("Mirror_Case", (0.04, 0.23, 0.075), (0.505, 0.0, 1.20), "M_Plastic_Black", g, bev=0.02, segs=3)
    box("Mirror_Glass", (0.004, 0.21, 0.056), (0.483, 0.0, 1.20), "M_St_CarMirror", g, bev=0)
    cam = group("Dashcam", g, (0.56, -0.17, 1.215))
    box("Cam_Body", (0.04, 0.085, 0.05), (0, 0, 0), "M_Plastic_Black", cam, bev=0.01)
    box("Cam_Mount", (0.02, 0.025, 0.04), (0.005, 0, 0.038), "M_Plastic_Black", cam, bev=0.004)
    cylinder("Cam_Lens", 0.015, 0.014, (0.02, -0.015, 0), "M_St_CarMirror", cam, rot=(0, 90, 0), verts=14, bev=0.002)
    sphere("Cam_Led", 0.004, (-0.022, 0.028, 0.012), "M_LED_Green", cam, seg=8, rings=5)
    cable("Cam_Cable", [(0.565, -0.21, 1.22), (0.55, -0.35, 1.268), (0.56, -0.56, 1.245), (0.76, -0.66, 1.05), (0.95, -0.66, 0.87)], 0.0035, "M_Plastic_Black", g, res=6)
    # Sun visors, folded up under the roof; a receipt tucked in the driver's.
    for s, name in ((1, "Visor_D"), (-1, "Visor_P")):
        v = group(name, g, (0.43, s * 0.36, 1.272), (0, 10, 0))
        box(name + "_Flap", (0.12, 0.38, 0.02), (-0.015, 0, 0), "M_St_CarTrim", v, bev=0.01, segs=3)
        cylinder(name + "_Hinge", 0.008, 0.42, (0.048, -s * 0.21, 0.004), "M_Plastic_Black", v, rot=(-s * 90, 0, 0), verts=8)
    box("Visor_Band", (0.028, 0.013, 0.028), (0.385, 0.27, 1.262), "M_St_CarBelt", g, rot=(0, 10, 0), bev=0.003)
    sheet("Receipt", g, "receipt", 0.05, (0.375, 0.27, 1.19), (0, 5, -55), "M_St_CarSignsPaper")
    # The air freshener: a ginkgo leaf on a thread.
    f = group("FRESH_Leaf", root, (0.50, -0.02, 1.162))
    cable("Fresh_Thread", [(0, 0, 0), (0, 0, -0.055)], 0.0014, "M_Plastic_Black", f, res=1, bevel_res=0)
    fan = [(0.0, 0.0)]
    for k in range(13):
        a = math.radians(-62 + k * 124 / 12)
        rr = 0.048 if k != 6 else 0.03
        rr *= 1.0 + (0.06 if k % 2 else -0.02)
        fan.append((math.sin(a) * rr, -math.cos(a) * rr))
    dcm.extrude_shape("Leaf_Fan", fan, 0.005, (0.0025, 0, -0.07), "M_St_CarLeaf", f, rot=(90, 0, -90), bev=0.001)
    cable("Leaf_Stem", [(0, 0, -0.072), (0.0, 0.003, -0.052)], 0.0026, "M_St_CarLeaf", f, res=2)
    for s in (-1, 0, 1):
        cable("Leaf_Vein%d" % s, [(-0.0035, 0, -0.074), (-0.0035, s * 0.022, -0.104)], 0.0007, "M_St_CarWood", f, res=1, bevel_res=0)


def late(root):
    """What the night adds: lit faces 3 mm before the dark ones, and a folded blanket."""
    def glowing(name, parent, w, h, pos, v0, v1):
        card(name, parent, w, h, pos, (0, 0, -90), "M_St_CarGlowNight", (0.0, v0, 1.0, v1))
    # In the dashboard's own groups: the cluster's and the turned centre screen's.
    cl = group("NIGHT_Cluster", bpy.data.objects["Cluster"])
    glowing("Cluster_Glow", cl, 0.31, 0.31 / 3.2, (-0.007, 0, 0.001), 1 - 480 / 512, 1 - 320 / 512)
    sc = group("NIGHT_Nav", bpy.data.objects["Centre_Screen"])
    glowing("Nav_Glow", sc, 0.196, 0.196 / 1.6, (-0.0075, 0, 0.067), 1 - 320 / 512, 1.0)
    # The blanket, folded in three, on the back seat beside whoever sits in the middle.
    g = group("NIGHT_Blanket", root, (-0.70, -0.47, 0.42), (0, 0, 4))
    for i in range(3):
        st.soft("Blanket_Fold%d" % i, (0.30 - i * 0.012, 0.36 - i * 0.015, 0.042), 0.25, (0.004 * i, 0, 0.022 + i * 0.038), "M_St_CarBlanket", g)
    for i, y in enumerate((-0.085, -0.05)):
        box("Blanket_Stripe%d" % i, (0.25, 0.018, 0.004), (0.008, y, 0.1215), "M_St_CarLining", g, bev=0.001)


def outside(root):
    g = group("Car_Outside", root)
    road = plane("Car_Road", 14.0, 7.0, (5.0, 0, 0.9), "M_St_CarRoad", g, rot=(90, 0, -90))
    uv_job(road, "planar_local", rect=(0, 0, 1, 1))
    for s, name in ((1, "City_CarL"), (-1, "City_CarR")):
        city = plane(name, 26, 5.2, (2, s * 4.4, 0.9), "M_St_CarCity", g, rot=(90, 0, 0 if s > 0 else 180))
        uv_job(city, "planar_local", rect=(0, 0, 1, 1))
    back = plane("City_CarB", 9.0, 5.2, (-5.2, 0, 0.9), "M_St_CarCity", g, rot=(90, 0, 90))
    uv_job(back, "planar_local", rect=(0.1, 0, 0.1 + 9.0 / 26, 1))
    quad("Car_Street", g, [(-5.3, -4.5, -0.42), (5.1, -4.5, -0.42), (5.1, 4.5, -0.42), (-5.3, 4.5, -0.42)], "M_St_CarAsphalt")


def build(root):
    shell(root)
    doors(root)
    front_seat(root, "Seat_Driver", 0.38)
    front_seat(root, "Seat_Passenger", -0.38)
    belts(root)
    back_bench(root)
    files(root)
    dashboard(root)
    wheel(root)
    console(root)
    coupons(root)
    lanyard(root)
    overhead(root)
    late(root)
    outside(root)
    for n, p in {"eye_car": (0.02, -0.38, 1.10), "car": (0.76, 0.29, 0.93), "seo_car": (0.0, 0.38, 0.0), "car_road": (3.0, -0.3, 1.0),
                 "car_seo": (0.02, 0.38, 1.12), "car_coupons": (0.52, -0.655, 0.352), "car_phone": (0.243, -0.012, 0.52),
                 "car_files": (-0.69, 0.24, 0.63), "car_window": (0.55, -1.4, 0.98), "eye_car_back": (0.0, -0.20, 1.16),
                 "back_car": (-0.80, -0.09, 0.0), "eye_back_car": (0.02, -0.19, 1.14)}.items():
        st.mark(root, n, p)


SHOTS = [("ahead", "eye_car", "car_road"), ("driver", "eye_car", "car"), ("seo", "eye_car", "car_seo"),
         ("coupons", "eye_car", "car_coupons"), ("coupons_close", (0.44, -0.46, 0.55), "car_coupons"),
         ("phone", "eye_car", "car_phone"), ("phone_close", (0.14, -0.14, 0.78), "car_phone"),
         ("files", "eye_car_back", "car_files"), ("card", (0.1, -0.2, 0.82), (-0.04, 0.0, 0.56)), ("window", "eye_car", "car_window"),
         ("wide", (-0.42, -0.1, 1.18), (0.7, 0.05, 0.78))]

# The night's pictures outside, as the game puts them there.
N = {"time": "NIGHT", "swap": {"M_St_CarRoad": "M_St_CarRoadNight", "M_St_CarCity": "M_St_CarCityNight"}}
SHOTS += [("n_ahead", "eye_car", "car_road", N), ("n_driver", "eye_car", "car", N), ("n_seo", "eye_car", "car_seo", N), ("n_window", "eye_car", "car_window", N),
          ("n_back", "eye_back_car", (-0.8, -0.09, 0.88), N), ("n_blanket", (-0.33, -0.12, 1.15), (-0.75, -0.4, 0.45), N), ("n_back_wide", (0.2, -0.3, 1.2), (-0.85, -0.2, 0.6), N),
          ("n_dash", (-0.1, 0.05, 1.12), (0.7, 0.18, 0.82), N), ("n_mirror", (-0.72, -0.02, 1.15), (0.7, 0.1, 0.85), N)]
