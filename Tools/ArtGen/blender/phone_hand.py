"""The hand that holds the phone: a modelled hand like those of the people in the Story (people.py), looked at from the
front and drawn with the game's ink lines, as the two pictures the phone screen is put together from:

    hand_back.png    all of the hand without the phone: it goes behind the phone (hand_back_doyun.png: in Doyun's sleeve)
    hand_front.png   what lies over the phone's edges (four fingertips on the left, the thumb on the right) and the
                     shadow they throw on its rim

Both share one box of 700 x 1180 (Phone.uss, .phone__hand); the phone's 440 x 880 box starts 130 to the right in it.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/ArtGen/blender/phone_hand.py [-- <folder>]

Measures are millimetres from the middle of the phone: x to the right, y away from the viewer, z up. The phone's glass
looks at the viewer, the palm lies behind it.
"""
import math
import os
import sys

import bpy
import numpy as np
import OpenImageIO as oiio

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dcm  # noqa: E402
import ink_preview as ink  # noqa: E402
from people import *  # noqa: E402,F401,F403
from sdf import *  # noqa: E402,F401,F403

SPRITES = os.path.join(HERE, "..", "..", "..", "Assets", "_Game", "UI", "Sprites")
W, H = 700, 1180
SS = 3                                  # drawn this many times as large
BODY = (144, 12, 556, 868)              # the phone's outline in the box (ui_art.phone_frame)
WIDE = 75.0                             # how wide the phone is, in millimetres
PX = (BODY[2] - BODY[0]) / WIDE
MIDDLE = ((BODY[0] + BODY[2]) / 2, (BODY[1] + BODY[3]) / 2)
TALL = (BODY[3] - BODY[1]) / PX
THICK = 9.0
RIM = 20                                # from the phone's outline to its screen, in the box's pixels

INK = (42, 34, 48)
# In the light, turned away from it, and in between where the skin rounds off.
COLOURS = {
    "skin": ("EDC4A3", "C08E76"),
    "nail": ("F6D9CB", "D3A596"),
    "sleeve": ("C99B45", "8F6A33"),         # Jiwoo's mustard sweater
    "rib": ("B98A3C", "80602F"),
    "phone": ("808080", "404040"),
}
# Doyun's sleeve, in the Story: the only thing that differs from Jiwoo's hand.
DOYUN = {"sleeve": ("5B6780", "3B4358"), "rib": ("4E5971", "333A4D")}
CREASE = "A8705C"
# Drawn on the palm: where the thumb's cushion folds over it, and the lines across the wrist (x and z, how wide).
CREASES = [([(2, -60), (10.5, -70), (15.5, -81), (18, -92), (21.5, -101)], 3.4),
           ([(18, -105), (26, -109), (35, -109), (43.5, -105.5)], 2.8),
           ([(23.5, -113.5), (30, -115.5), (36, -115)], 2.2)]
SUN = unit((-0.46, -0.62, 0.66))


def mm(*v):
    return vec(*v) / 1000.0


def material(name):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (0.5, 0.5, 0.5, 1)
    return mat


class Made:
    """The pieces so far: every one has a number, and two with different numbers get a line between them."""

    def __init__(self):
        self.pieces = []
        self.tips = []

    def add(self, ob, colour):
        self.pieces.append((ob, colour))
        wear(ob, (0.5, 0.5), len(self.pieces))
        ob.data.materials.clear()
        ob.data.materials.append(MATERIALS[colour])
        return ob


def solid(name, shapes, blends, voxel=0.0011, triangles=5000, pressed=()):
    lo = np.min([s.lo for s in shapes], 0) - 0.006
    hi = np.max([s.hi for s in shapes], 0) + 0.006
    f = Field(lo, hi, voxel)
    for s, k in zip(shapes, blends):
        f.add(s, k)
    for points, width, depth in pressed:
        f.press(points, width, depth)
    ob = f.object(name, triangles)
    shade_from(ob, f, 2.5)
    return ob


def digit(made, name, joints, radii, pad, nail=0.66, extra=(), extra_k=0.006, knuckle=1.02, triangles=6000):
    """A finger from its knuckle to the middle of its tip; pad: the way the soft side of the tip looks."""
    p = [mm(*j) for j in joints]
    r = [q / 1000 for q in radii]
    along = unit(p[-1] - p[-2])
    back = -unit(vec(pad) - along * (vec(pad) @ along))
    side = np.cross(along, back)
    # Bones run straight and the joints stand out a little; the tip is flatter than round and has a full pad.
    shapes = [tube(p, r, 0.0025)]
    blends = [0.0]
    for q, s in zip(p[1:-1], r[1:-1]):
        shapes.append(ball(q + back * s * 0.08, s * knuckle))
        blends.append(0.004)
    shapes.append(egg(p[-1] - back * r[-1] * 0.16 - along * r[-1] * 0.25, (r[-1] * 0.98,) * 3))
    blends.append(0.003)
    # Fine folds over the last joint.
    joint, s = p[-2], r[-2]
    folds = [([joint + along * d + side * s * 0.75 + back * s * 0.62, joint + along * d + back * s * 1.05, joint + along * d - side * s * 0.75 + back * s * 0.62], 0.0011, 0.0007) for d in (-0.0012, 0.0016)]
    made.add(solid(name, shapes + list(extra), blends + [extra_k] * len(extra), pressed=folds, triangles=triangles), "skin")
    made.tips.append((p[-1], r[-1]))
    if nail:
        tip = r[-1]
        axes = np.stack([along, side, back], axis=1)
        at = p[-1] + along * tip * 0.16 + back * tip * 0.80
        f = Field(at - 0.013, at + 0.013, 0.0006)
        f.add(tube(p, r, 0.0025).grown(0.00055))
        f.keep(egg(at, (tip * 0.86, tip * nail, tip * 0.75), axes), 0.0)
        ob = f.object(name + "_Nail", 700)
        shade_from(ob, f)
        made.add(ob, "nail")


def hold(made):
    """A slim right hand with the phone lying in it: the fingers come round the left edge, the thumb up the right one."""
    wrist = (31.0, 19.0, -106.0)
    knuckles = {"index": (4.0, 20.0, -16.0), "middle": (-8.0, 22.0, -30.0), "ring": (-17.0, 21.0, -45.0), "little": (-23.0, 18.5, -60.0)}
    left = -WIDE / 2
    # Each finger: the two middle joints and the tip. They stay within 14 mm of the phone: further out they would lie
    # over the timer and the answers of the call beside it.
    fingers = {
        "index": [(left + 1.5, 19.0, -15.0), (left - 5.9, 5.5, -9.5), (left - 3.2, -10.6, -1.0)],
        "middle": [(left - 0.2, 19.5, -31.0), (left - 6.6, 5.5, -26.0), (left - 3.0, -11.2, -17.6)],
        "ring": [(left + 0.2, 19.0, -46.0), (left - 6.2, 5.5, -41.8), (left - 3.1, -10.6, -34.4)],
        "little": [(left + 2.0, 17.0, -60.0), (left - 4.9, 5.5, -56.3), (left - 2.6, -9.4, -50.2)],
    }
    thick = {"index": (9.6, 8.6, 7.9, 7.3), "middle": (9.8, 8.8, 8.1, 7.5), "ring": (9.4, 8.4, 7.7, 7.2), "little": (8.6, 7.4, 6.7, 6.2)}
    for name, joints in fingers.items():
        digit(made, name.title(), [knuckles[name]] + joints, thick[name], (0.30, 1, 0.25))

    w = mm(*wrist)
    shapes, blends = [], []
    for name, k in knuckles.items():
        a = w + (mm(*k) - w) * 0.10
        shapes.append(cone(a, mm(*k), 0.0145, 0.0112))
        blends.append(0.012)
    # The two cushions of the palm: under the thumb, and along the little finger's side.
    shapes += [egg(mm(33.5, 12.0, -82.0), (0.0150, 0.0135, 0.0250), turn("y", 6)), egg(mm(8.0, 13.0, -82.0), (0.0155, 0.0130, 0.0230), turn("y", -24))]
    blends += [0.012, 0.012]
    thumb = [(35.0, 13.0, -88.0), (42.6, 6.5, -56.0), (45.0, -3.6, -25.0), (40.4, -11.4, 1.0)]
    # The arm.
    down = unit((0.30, 0.10, -0.95))
    shapes.append(cone(w - down * 0.004, w + down * 0.060, 0.0205, 0.0225))
    blends.append(0.014)
    digit(made, "Thumb", thumb, (13.0, 10.9, 9.5, 8.6), (-0.95, 1, 0.0), nail=0.70, extra=shapes, extra_k=0.013, knuckle=0.96, triangles=16000)

    made.palm = len(made.pieces) - 1

    # The sleeve: a knitted cuff, and the wider sleeve over it.
    a = w + down * 0.017
    f = Field(a - 0.06, a + 0.10, 0.0018)
    f.add(cone(a, a + down * 0.030, 0.0262, 0.0268))
    f.keep(half(a, -down), 0.003)
    ob = f.object("Cuff", 1500)
    shade_from(ob, f)
    made.add(ob, "rib")
    b = a + down * 0.017
    f = Field(b - 0.07, b + 0.11, 0.0022)
    f.add(cone(b, b + down * 0.08, 0.0312, 0.0350))
    f.keep(half(b, -down), 0.006)
    ob = f.object("Sleeve", 1500)
    shade_from(ob, f)
    made.add(ob, "sleeve")


def phone(made):
    f = Field(mm(-WIDE / 2 - 4, -9, -TALL / 2 - 4), mm(WIDE / 2 + 4, 9, TALL / 2 + 4), 0.0012)
    r = 11.0
    corners_ = [(sx * (WIDE / 2 - r) / 1000, sz * (TALL / 2 - r) / 1000) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    outline = [(x + r / 1000 * math.cos(math.radians(a + d)), z + r / 1000 * math.sin(math.radians(a + d))) for (x, z), a in zip(corners_, (180, 270, 0, 90)) for d in range(0, 91, 10)]
    f.add(prism(outline, -THICK / 2000, THICK / 2000))
    ob = f.object("Phone", 3000)
    shade(ob, None, 40)
    return made.add(ob, "phone")


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64) / 255


def stroke(line, width):
    """A pen line that is thickest in the middle and thins out to both ends: how much ink is on every pixel."""
    yy, xx = np.mgrid[0:H * SS, 0:W * SS] / SS
    ink_ = np.zeros((H * SS, W * SS))
    for i, (a, b) in enumerate(zip(line, line[1:])):
        lo, hi = np.minimum(a, b) - width, np.maximum(a, b) + width
        cut = np.s_[max(int(lo[1] * SS), 0):int(hi[1] * SS) + 1, max(int(lo[0] * SS), 0):int(hi[0] * SS) + 1]
        t = np.clip(((xx[cut] - a[0]) * (b - a)[0] + (yy[cut] - a[1]) * (b - a)[1]) / max((b - a) @ (b - a), 1e-9), 0, 1)
        far = np.hypot(xx[cut] - a[0] - t * (b - a)[0], yy[cut] - a[1] - t * (b - a)[1])
        half_ = width / 2 * math.sin(math.pi * (i + 0.5) / (len(line) - 1)) ** 0.7
        ink_[cut] = np.maximum(ink_[cut], np.clip((half_ - far) * SS + 0.5, 0, 1))
    return ink_


class Look:
    """One look at everything that is not hidden, in the box's pixels times SS."""

    def __init__(self, made):
        """What the viewer sees of the pieces: which one, how it is lit, its colour, and the ink lines."""
        far = 0.9
        fov = 2 * math.degrees(math.atan(H / PX / 2000 / far))
        x, z = (W / 2 - MIDDLE[0]) / PX / 1000, (MIDDLE[1] - H / 2) / PX / 1000
        s = ink.Shot((x, -far - THICK / 2000, z), (x, 0, z), fov, (W * SS, H * SS), sun=SUN)
        self.shot = s
        self.number = np.where(s.solid, np.round(s.part[:, :, 0]), 0).astype(int)
        n = s.normal / np.maximum(np.linalg.norm(s.normal, axis=2, keepdims=True), 1e-6)
        self.lit = ink.step(n @ SUN, 0.10, 0.05) * (s.lit > 1e-4)
        self.pieces = made.pieces
        self.near = s.depth
        self.line = s._ink(n, SS) / 0.85
        # The picture's own edge is no edge of the hand; a nail has a finer line than the hand itself.
        self.line[:SS + 1], self.line[-SS - 1:], self.line[:, :SS + 1], self.line[:, -SS - 1:] = 0, 0, 0, 0
        nails = np.isin(self.number, [i + 1 for i, (_, c) in enumerate(made.pieces) if c == "nail"])
        skin = np.isin(self.number, [i + 1 for i, (_, c) in enumerate(made.pieces) if c == "skin"])
        by = np.zeros_like(nails)
        beyond = np.zeros_like(nails)
        for dx in (-SS, 0, SS):
            for dy in (-SS, 0, SS):
                by |= np.roll(np.roll(nails, dy, 0), dx, 1)
                beyond |= np.roll(np.roll(s.solid & ~nails & ~skin | ~s.solid, dy, 0), dx, 1)
        self.line = np.where(by & ~beyond, self.line * 0.62, self.line)
        self.colour = self.painted(COLOURS)
        palm = s.solid & (self.number == made.palm)
        for points, width in CREASES:
            line = np.array([(MIDDLE[0] + x * PX, MIDDLE[1] - z * PX) for x, z in points])
            t = np.linspace(0, 1, len(line))
            line = np.stack([np.polyval(np.polyfit(t, line[:, k], 2), np.linspace(0, 1, 60)) for k in (0, 1)], axis=1)
            self.colour += (rgb(CREASE) - self.colour) * (stroke(line, width) * palm)[:, :, None]
        # Fingertips and the joints before them are a little redder than the rest of the hand.
        yy, xx = np.mgrid[0:H * SS, 0:W * SS] / SS
        for at, radius in made.tips:
            cx, cy = MIDDLE[0] + at[0] * 1000 * PX, MIDDLE[1] - at[2] * 1000 * PX
            red = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (radius * 1000 * PX * 1.15) ** 2) * 0.30 * (skin & (s.depth < far + 0.0045))
            self.colour += (rgb("E0937C") - rgb(COLOURS["skin"][0])) * red[:, :, None]

    def painted(self, colours):
        """Every piece's own colour, in the light or out of it (black where `colours` does not name it)."""
        light, dark = np.zeros((len(self.pieces) + 1, 3)), np.zeros((len(self.pieces) + 1, 3))
        for i, (_, colour) in enumerate(self.pieces):
            if colour in colours:
                light[i + 1], dark[i + 1] = (rgb(c) for c in colours[colour])
        return dark[self.number] + (light[self.number] - dark[self.number]) * self.lit[:, :, None]

    def worn(self, colours):
        """The picture with some of the pieces in other colours."""
        other = np.isin(self.number, [i + 1 for i, (_, c) in enumerate(self.pieces) if c in colours])
        return np.where(other[:, :, None], self.painted(colours), self.colour)


def save(name, colour, alpha, folder):
    """The picture at its own size (each pixel the mean of SS x SS, weighted by how solid they are)."""
    a = alpha.reshape(H, SS, W, SS)
    c = (colour * alpha[:, :, None]).reshape(H, SS, W, SS, 3).mean(axis=(1, 3))
    a = a.mean(axis=(1, 3))
    c /= np.maximum(a, 1e-6)[:, :, None]
    # Clear pixels keep the ink's colour, so no light seam shows when the picture is scaled.
    c = np.where(a[:, :, None] > 1e-4, c, np.array(INK) / 255)
    out = (np.clip(np.concatenate([c, a[:, :, None]], axis=2), 0, 1) * 255 + 0.5).astype(np.uint8)
    img = oiio.ImageBuf(oiio.ImageSpec(W, H, 4, oiio.UINT8))
    img.specmod().attribute("oiio:UnassociatedAlpha", 1)
    img.set_pixels(oiio.ROI(), np.ascontiguousarray(out))
    path = os.path.join(folder, name + ".png")
    img.write(path)
    print("WROTE", path)


def main(folder):
    global MATERIALS
    dcm.reset()
    MATERIALS = {n: material(n) for n in COLOURS}
    made = Made()
    hold(made)
    inked = np.array(INK) / 255

    alone = Look(made)
    case = phone(made)
    both = Look(made)

    # What the phone hides is lit as if it were not there; the rest lies in its shadow.
    solid_ = alone.shot.solid
    seen = (both.number == alone.number) & (np.abs(both.near - alone.near) < 0.0005)
    line = alone.line
    for name, colours in (("hand_back", {}), ("hand_back_doyun", DOYUN)):
        colour = np.where(solid_[:, :, None], np.where(seen[:, :, None], both.worn(colours), alone.worn(colours)), inked)
        colour = colour + (inked - colour) * line[:, :, None]
        save(name, colour, np.maximum(solid_, line), folder)

    number = [ob for ob, _ in made.pieces].index(case) + 1
    hand = both.shot.solid & (both.number != number)
    front = both.shot.solid & (both.near < 0.9 + THICK / 2000 + 0.0005)
    over = hand & front
    # The line round what lies over the phone, on both sides of its edge.
    grown = over.copy()
    for dx in range(-SS, SS + 1):
        for dy in range(-SS, SS + 1):
            grown |= np.roll(np.roll(over, dy, 0), dx, 1)
    line = both.line * grown
    colour = np.where(over[:, :, None], both.colour, inked)
    colour = colour + (inked - colour) * line[:, :, None]
    # The shadow falls on the rim; the screen shines by itself.
    yy, xx = np.mgrid[0:H * SS, 0:W * SS] / SS
    screen = (xx > BODY[0] + RIM) & (xx < BODY[2] - RIM) & (yy > BODY[1] + RIM) & (yy < BODY[3] - RIM)
    shade_ = (both.number == number) & (both.shot.lit <= 1e-4) & ~screen
    save("hand_front", colour, np.maximum(np.maximum(over, line), shade_ * 0.42), folder)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(args[0] if args else SPRITES)
