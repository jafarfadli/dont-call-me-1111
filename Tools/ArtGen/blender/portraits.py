"""Busts of everybody who has a portrait, a video call or a place in a photograph, drawn in the game's ink look.

Run by ../portrait_art.py, which draws their pictures first and puts the finished pieces together afterwards:

    Blender -b --factory-startup -P blender/portraits.py -- <work folder> <job> [job ...]

A job is one line of JOBS (portrait_art.py writes <work>/jobs.json). Each gives <work>/cut/<name>.png: the person alone,
with alpha, SUPER times as large as it will be shown.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import dcm  # noqa: E402
import ink_preview as ink  # noqa: E402
import people as pp  # noqa: E402
import portrait_cast as who  # noqa: E402
import story_cast as cast  # noqa: E402
import story_figures as sf  # noqa: E402
from people import band, bend, cling, leaf, lock, spline, blunt, trunk, wear  # noqa: E402
from sdf import Field, ball, brick, cone, egg, half, loft, prism, tube, turn, unit, vec  # noqa: E402

who.merge()
C = who.CHIN


def towards(v):
    return unit(v)


# How far below the chin a body goes at least: further for a photograph than for a portrait.
LOW = 0.0
# On a video call the light is flat.
CALM = False
# The one lamp of every sitting: up, to the viewer's left, in front.
LAMP = (-0.62, -0.66, 0.42)
SUN = unit(LAMP)


class Sitting(ink.Shot):
    """ink_preview's pass, put together for a portrait: two flat bands of light, and alpha instead of a background."""

    # calm: a video call's flat light, no shadow cast on cloth. sleek: long hair drawn as one mass.
    calm = sleek = False

    def bare(self, r):
        """Where all round is the same skin at much the same depth: there the pen leaves the shape of the nose alone."""
        number = np.round(self.part[:, :, 1]).astype(int)
        same = np.isin(number, [i + 1 for i, a in enumerate(self.atlases) if a[2] or (self.sleek and a[3])])
        key = np.round(self.part[:, :, 0]) + 1000 * number
        near = np.ones_like(same)
        for dx in (-r, 0, r):
            for dy in (-r, 0, r):
                if dx or dy:
                    near &= (np.roll(key, (dy, dx), (0, 1)) == key) & (np.abs(np.roll(self.depth, (dy, dx), (0, 1)) - self.depth) < 0.016)
        return same & near

    def cut(self, frame=None, radius=4, rim=None):
        if frame is not None:
            self.frame = cast.frame_offset(frame)
        n = self.normal / np.maximum(np.linalg.norm(self.normal, axis=2, keepdims=True), 1e-6)
        albedo = ink.srgb(self.colours())
        number = np.round(self.part[:, :, 1]).astype(int)
        skin = np.isin(number, [i + 1 for i, a in enumerate(self.atlases) if a[2]])
        hairy = np.isin(number, [i + 1 for i, a in enumerate(self.atlases) if a[3] and not a[2]])
        turned = n @ SUN
        # The face is lit as far round as it can be; cloth and hair turn to shadow sooner. Under the chin, and where a
        # piece lies on another, the shadow is cast.
        lit = np.where(skin, ink.step(turned, 0.16, 0.025), ink.step(turned, 0.02 if self.calm else 0.22, 0.03))
        cast_on = np.where(skin, (self.below > 0.5) & (self.lit < 1e-4), (~hairy) & (self.lit < 1e-4))
        cloth = (~skin) & (~hairy)
        if self.calm:
            cast_on = cast_on & ~cloth
        lit = lit * (1 - cast_on)
        light = np.where(skin[:, :, None], np.array([1.035, 1.015, 0.975]), np.array([1.10, 1.06, 0.99]))
        shadow = np.where(skin[:, :, None], np.array([0.875, 0.735, 0.735]), np.array([0.74, 0.70, 0.80]))
        rgb = albedo * (shadow + (light - shadow) * lit[:, :, None])
        # A narrow band of brighter light on hair and shoulders, where they face the lamp.
        gleam = ink.step(turned, 0.90, 0.015) * (~skin)
        if self.calm:
            gleam = gleam * (~cloth)
        rgb = rgb + gleam[:, :, None] * np.array([0.050, 0.040, 0.025])
        if rim is not None:
            direction, colour, strength = rim
            edge = ink.step(n @ unit(direction), 0.72, 0.03) * ink.step(-n[:, :, 1], -0.62, 0.05)
            if self.calm:
                edge = edge * (~cloth)
            rgb = rgb + edge[:, :, None] * np.array(colour) * strength
        rgb = np.where(self.solid[:, :, None], np.clip(rgb, 0, 1), 0)
        line = np.clip(self._ink(n, radius) / 0.85, 0, 1)
        line = np.where(self.bare(radius), 0, line)
        # (ink_preview looks round the edges of the picture to the other side.)
        for edge in (line[:radius + 1], line[-radius - 1:], line[:, :radius + 1], line[:, -radius - 1:]):
            edge[:] = 0
        alpha = np.maximum(self.solid.astype(float), line)
        rgb = rgb * (1 - line[:, :, None] * 0.93) + ink.INK * line[:, :, None] * 0.93
        out = np.dstack([rgb, alpha])
        return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def write(path, rgba):
    img = oiio.ImageBuf(oiio.ImageSpec(rgba.shape[1], rgba.shape[0], 4, oiio.UINT8))
    img.specmod().attribute("oiio:UnassociatedAlpha", 1)
    img.set_pixels(oiio.ROI(), np.ascontiguousarray(rgba))
    if not img.write(path):
        raise RuntimeError(img.geterror())


# ---------------------------------------------------------------- small pieces

def pipe(p, points, r, colour, group="Body", closed=False, sides=8, part=None):
    """A thin round rod along points: spectacle wire, a chain, a drawstring."""
    pts = np.asarray(points, dtype=np.float64)
    n = len(pts)
    verts = []
    for i in range(n):
        a, b = pts[(i - 1) % n if closed else max(i - 1, 0)], pts[(i + 1) % n if closed else min(i + 1, n - 1)]
        way = unit(b - a)
        side = unit(np.cross(way, (0, 0, 1) if abs(way[2]) < 0.9 else (1, 0, 0)))
        up = np.cross(way, side)
        for k in range(sides):
            t = 2 * math.pi * k / sides
            verts.append(pts[i] + (side * math.cos(t) + up * math.sin(t)) * r)
    faces = []
    for i in range(n if closed else n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            c, d = ((i + 1) % n) * sides + (k + 1) % sides, ((i + 1) % n) * sides + k
            faces.append((a, b, c, d))
    if not closed:
        faces.append(tuple(range(sides))[::-1])
        faces.append(tuple(range((n - 1) * sides, n * sides)))
    me = bpy.data.meshes.new("Pipe")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    ob = bpy.data.objects.new("Pipe", me)
    bpy.context.scene.collection.objects.link(ob)
    pp.shade(ob, None, 180)
    return p.flat(ob, colour, group, part)


def blob(p, centre, radii, colour, group="Body", part=None, rot=None, triangles=300, voxel=None):
    """An egg-shaped piece: a bead, a button, a bun."""
    r = np.max(radii)
    f = Field(vec(centre) - r - 0.006, vec(centre) + r + 0.006, voxel or max(0.0007, r / 18))
    f.add(egg(centre, radii, rot))
    ob = f.object("Blob", triangles)
    pp.shade_from(ob, f)
    return p.flat(ob, colour, group, part)


# ---------------------------------------------------------------- hair

def tress(p, skull, path, width, thick=0.010, twist=0.0, n=14, part=None, out=None, colour_strand=0):
    p.haired(lock("Lock", spline(path, n), width, thick, skull, colour_strand, twist, sides=6, out=out),
             part=part if part is not None else 40 + len(p.pieces["Hair"]) % 7)


def hem(p, window=0.080, nape=0.075, thick=0.0050, colour="hair"):
    skull = sf.scalp(p, thick)
    sf.cap(p, skull, ((-0.103, window), (0.0640, 0.095, 0.099)), nape=nape, colour=colour)
    return skull


def behind(p, low, wide, deep=0.040, y=0.062):
    """The mass of long hair behind the neck, so that nothing shows through between the locks."""
    c, k = p.chin, p.size
    f = Field(c + vec(-0.17, -0.05, -low - 0.06), c + vec(0.17, 0.17, 0.20), 0.004)
    f.add(egg(c + vec(0, y, 0.07) * k, (wide * 0.92, deep, 0.11)))
    f.add(egg(c + vec(0, y + 0.015, -low * 0.45), (wide, deep * 0.9, low * 0.62)), 0.06)
    ob = f.object("Back", 900)
    pp.shade_from(ob, f)
    p.flat(ob, "hair", "Hair", 39)


def bob(p, fringe=True, part=0, length=0.012, seed=3):
    """Hair to the jaw, cut blunt, its tips turned in. length: how far above the chin it ends."""
    rnd = random.Random(seed)
    skull = hem(p, 0.078, nape=0.03)
    c, k = p.chin, p.size
    behind(p, 0.02 - length * 2.2, 0.082, 0.036)
    for layer, (n, lift) in enumerate(((11, 0.008), (10, 0.017))):
        for i in range(n):
            u = (i + 0.5 * layer) / (n - 0.5 if layer else n - 1)
            a = 60 + 240 * min(u, 1) + rnd.uniform(-3, 3)
            th = math.radians(a)

            def at(z, r):
                return c + vec(math.sin(th) * 0.090 * r, 0.014 - math.cos(th) * 0.103 * r, z) * k
            front = abs(math.cos(th / 2))
            end = length - 0.004 + rnd.uniform(-0.004, 0.004) - 0.014 * front
            path = [skull.at(part if fringe else part * (1 - 0.3 * front), 6, 0.004), skull.at(a * 0.55 + 90 * (1 - 0.55) if a < 180 else a * 0.55 + 270 * 0.45, 34, lift + 0.004),
                    skull.at(a, 74, lift), at(0.085, 1.04), at(0.045, 1.06), at(end, 0.90)]
            tress(p, skull, path, blunt(0.056 * rnd.uniform(0.94, 1.08), tip=0.62, at=0.84), 0.011, rnd.uniform(-6, 6), 16, part=41 + layer * 2)
    if fringe:
        # Parted a little to one side, the locks swinging away from the gap.
        for i in range(9):
            a = -52 + 104 * i / 8 + rnd.uniform(-3, 3)
            away = 9 if a > -18 else -9
            tip = 96 + rnd.uniform(-5, 5) - 4 * (abs(a) / 52) ** 2 + (16 if i in (0, 8) else 0) - (9 if i == 3 else 0)
            tress(p, skull, [skull.at(a * 0.4 - 8, 10, 0.006), skull.at(a * 0.8 - 6, 40, 0.017), skull.at(a, 70, 0.016), skull.at(a + away, tip, 0.008)],
                  blunt(0.033, tip=0.12, at=0.6), 0.008, rnd.uniform(-8, 8), 12)
    else:
        for sd in (-1, 1):
            for i in range(4):
                d = 22 + 9 * i
                tress(p, skull, [skull.at(part, d - 12, 0.006), skull.at(part + sd * 24, d + 4, 0.017), skull.at(sd * (54 + 6 * i), d + 28, 0.016),
                                 skull.at(sd * (68 + 6 * i), d + 58, 0.011)], blunt(0.040, tip=0.35), 0.010, sd * 6, 13)


def pointed(w):
    """A long lock's width: full for most of its way, then drawn in to a soft point."""
    def width(t):
        end = min(1.0, max(0.0, (t - 0.60) / 0.40))
        return w * (0.6 + 0.4 * min(t * 3, 1)) * (1 - 0.95 * end * end * (3 - 2 * end))
    return width


def long(p, part=20, wave=0.006, bangs="none", length=0.20, one_side=False, seed=5):
    """Hair past the shoulders. bangs: "swept" across the forehead, or "none"; one_side: it all falls over one shoulder."""
    rnd = random.Random(seed)
    skull = hem(p, 0.086, nape=0.02)
    c, k = p.chin, p.size
    behind(p, length * 0.82, 0.088 if not one_side else 0.075, 0.032, 0.070)
    for sd in (-1, 1):
        over = not one_side or sd == (1 if part < 0 else -1)
        if over:
            # What lies in front of the shoulder is one soft mass, the locks drawn over it.
            f = Field(c + vec(-0.17, -0.17, -length - 0.04), c + vec(0.17, 0.09, 0.16), 0.003)
            f.add(tube([c + vec(sd * x, y, z) * k for x, y, z in ((0.078, 0.020, 0.085), (0.092, -0.010, 0.010), (0.086, -0.062, -0.070), (0.074, -0.094, -length * 0.80))],
                       [0.018 * k, 0.024 * k, 0.022 * k, 0.005], 0.02))
            ob = f.object("Fall", 900)
            pp.shade_from(ob, f)
            p.flat(ob, "hair", "Hair", 41 + (sd > 0))
        for layer, (n, lift) in enumerate(((9, 0.006), (8, 0.017))):
            for i in range(n):
                u = (i + 0.5 * layer) / (n - 0.5)
                a = 64 + 118 * u + rnd.uniform(-3, 3)
                j = wave * (1 if layer else -0.6)
                front = max(0.0, 1 - u * 2.0)
                th = math.radians(a)
                side = math.sin(th) * sd
                root = skull.at(part * (1 - min(1, u * 1.6)), 3 + 30 * u, 0.004)
                path = [root, skull.at(part * 0.4 + sd * a * 0.62, 34, lift + 0.004), skull.at(sd * a, 72, lift + 0.003),
                        c + vec(side * 0.100 + sd * 0.004 + j, 0.014 - math.cos(th) * 0.104, 0.060) * k]
                low = length * (0.76 + 0.28 * front) + rnd.uniform(-0.007, 0.007)
                if over and front > 0:
                    # They all come together in one point, or their ends would stand in steps.
                    # In front of the shoulder, down the chest.
                    path += [c + vec(sd * (0.090 + 0.012 * u) - j, -0.028 - 0.020 * front, -0.015), c + vec(sd * (0.088 - 0.010 * front) + j, -0.078 - 0.022 * front, -0.095),
                             c + vec(sd * (0.075 - 0.006 * front), -0.108 - 0.008 * front, -length)]
                else:
                    path += [c + vec(side * 0.098 - j, 0.060, -0.010), c + vec(side * 0.100 + j, 0.085, -0.090), c + vec(side * 0.082 - j, 0.092, -low)]
                tress(p, skull, path, pointed(0.076 if over and front > 0 else 0.060), 0.010, rnd.uniform(-4, 4), 20, part=41 + (sd > 0))
    if bangs == "swept":
        for i in range(5):
            d = 20 + 10 * i + rnd.uniform(-1.5, 1.5)
            tress(p, skull, [skull.at(part, d - 6, 0.005), skull.at(part - 18, d + 8, 0.018), skull.at(-28, d + 22, 0.019), skull.at(-58, d + 32, 0.017),
                             skull.at(-76, d + 50, 0.014)], blunt(0.040, tip=0.20), 0.010, 8, 15)
        for i in range(3):
            d = 30 + 10 * i
            tress(p, skull, [skull.at(part, d - 12, 0.005), skull.at(part + 16, d + 4, 0.017), skull.at(48, d + 22, 0.018), skull.at(68, d + 40, 0.015),
                             skull.at(74, d + 62, 0.012)], blunt(0.040, tip=0.22), 0.010, -8, 14)
    else:
        for sd in (-1, 1):
            for i in range(4):
                d = 14 + 10 * i
                tress(p, skull, [skull.at(part, d - 6, 0.005), skull.at(part * 0.6 + sd * 26, d + 8, 0.017), skull.at(sd * (52 + 5 * i), d + 30, 0.017),
                                 skull.at(sd * (70 + 6 * i), d + 58, 0.013), skull.at(sd * (76 + 6 * i), d + 76, 0.010)], blunt(0.042, tip=0.22), 0.009, sd * 8, 15)


def updo(p, part=20, bun=0.045, low=False, seed=2):
    """Drawn back from the face and wound into a knot."""
    rnd = random.Random(seed)
    skull = hem(p, 0.090, nape=0.02)
    at = skull.at(180 if not low else 150, 22 if not low else 36, bun * 0.55)
    for sd in (-1, 1):
        for i in range(7):
            a = sd * (8 + 17 * i)
            start = 46 + 6 * i if i < 4 else 74 + 5 * i
            tress(p, skull, [skull.at(part + a * 0.55, start + 4, -0.001), skull.at(part + a * 0.95, start * 0.78, 0.014), skull.at(a * 1.35, 36 + 6 * i, 0.012),
                             skull.at(180 - sd * (60 - 8 * i), 40 + 6 * i, 0.006)], blunt(0.044, root=0.7, tip=0.45), 0.009, sd * 6, 13)
    # The knot: an egg with locks wound round it.
    blob(p, at, (bun, bun * 0.9, bun * 0.82), "hair", "Hair", 39, triangles=700)
    for i in range(7):
        a0 = 2 * math.pi * i / 7
        pts = []
        for j in range(6):
            a = a0 + j * 0.42
            h = 0.85 - j * 0.3
            r = math.sqrt(max(0.05, 1 - h * h))
            pts.append(at + vec(math.cos(a) * r * bun * 1.04, math.sin(a) * r * bun * 0.94, h * bun * 0.84))
        out = [unit(q - at) for q in spline(pts, 12)]
        tress(p, skull, pts, blunt(bun * 0.62, root=0.3, tip=0.3), 0.006, 0, 12, out=np.array(out))
    for sd in (-1, 1):
        # A strand left loose in front of each ear.
        tress(p, skull, [skull.at(sd * 56, 56, 0.004), skull.at(sd * 70, 84, 0.009), p.chin + vec(sd * 0.074, -0.042, 0.080) * p.size,
                         p.chin + vec(sd * 0.068, -0.048, 0.038) * p.size], blunt(0.013, tip=0.15), 0.004, sd * 10, 12)


def shag(p, short=False, seed=11):
    """A young man's hair: falling from the crown in pointed locks over the forehead."""
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.082), (0.0655, 0.095, 0.100)))
    if short:
        sf.mop(p, skull, [(16, 30, 92, 122, 0.005, 0.052), (14, 14, 76, 100, 0.011, 0.050), (9, 5, 58, 70, 0.014, 0.046)], sweep=30, seed=seed, thick=0.010)
    else:
        sf.mop(p, skull, [(15, 28, 98, 134, 0.009, 0.060), (13, 12, 89, 112, 0.020, 0.058), (8, 3, 76, 84, 0.027, 0.050)], sweep=-24, seed=seed, thick=0.012)


def messy(p, seed=8):
    """Longer on top and going every way."""
    rnd = random.Random(seed)
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.088), (0.0655, 0.095, 0.100)))
    sf.mop(p, skull, [(15, 30, 92, 122, 0.005, 0.052)], sweep=8, seed=seed, thick=0.009)
    for row, (n, d0, lift) in enumerate(((7, 56, 0.018), (9, 34, 0.026), (7, 16, 0.028))):
        for i in range(n):
            a = -80 + 160 * i / (n - 1) + rnd.uniform(-7, 7)
            s = rnd.uniform(16, 34)
            tress(p, skull, [skull.at(a * 1.3, d0 - 22, 0.004), skull.at(a, d0 + 2, lift), skull.at(a + s, d0 + 20 + rnd.uniform(-5, 8), lift * 0.85 + rnd.uniform(0, 0.008))],
                  blunt(0.038, tip=0.08, at=0.55), 0.011, rnd.uniform(-18, 18), 11)


def crop(p, seed=6):
    """Short all over, standing a little at the front."""
    rnd = random.Random(seed)
    skull = hem(p, 0.093, nape=0.075, thick=0.0060)
    for d, n, wide in ((12, 6, 0.030), (30, 11, 0.030), (48, 15, 0.030), (66, 19, 0.028)):
        for i in range(n):
            a = -180 + 360 * i / n + d * 3 + rnd.uniform(-5, 5)
            a = (a + 180) % 360 - 180
            end = d + 20
            if abs(a) < 62:
                end = min(end, 72)
            tress(p, skull, [skull.at(a, d - 6, 0.003), skull.at(a + 3, d + 8, 0.009), skull.at(a + 7, end, 0.005)], blunt(wide, tip=0.2, at=0.6), 0.006, rnd.uniform(-8, 8), 8)


def parted(p, part=30, lift=0.012, grey=None, high=0.092, seed=4):
    """Short and combed over from a parting."""
    rnd = random.Random(seed)
    skull = hem(p, high, nape=0.078)
    for sd in (-1, 1):
        for i in range(7):
            a = sd * (74 + i * 17)
            tress(p, skull, [skull.at(a - sd * 10, 50, 0.000), skull.at(a - sd * 4, 70, 0.005), skull.at(a, 90, 0.003), skull.at(a + sd * 4, 101 + i * 5, -0.002)],
                  blunt(0.044, tip=0.4), 0.006, sd * 3, 11)
    far = -1 if part > 0 else 1
    front = hairline(high)
    for i in range(9):
        # From the parting across the head to the far side, front to back.
        t = i / 8
        d = front - 4 - (front - 16) * t
        tress(p, skull, [skull.at(part, d, -0.001), skull.at(part + far * 30, d - 3, lift), skull.at(part + far * (62 + 30 * t), d + 2, lift * 0.85),
                         skull.at(part + far * (92 + 50 * t), d + 14 + 8 * t, 0.002)], blunt(0.034, root=0.6, tip=0.3), 0.007, far * 4, 14)
    for i in range(5):
        d = front - 2 - 10 * i
        tress(p, skull, [skull.at(part, d, -0.001), skull.at(part - far * 18, d + 3, lift * 0.55), skull.at(part - far * 44, d + 16, lift * 0.45),
                         skull.at(part - far * 68, 74, 0.002)], blunt(0.028, root=0.7, tip=0.3), 0.006, -far * 4, 12)


def hairline(high):
    """How far down from the crown the hair starts over the middle of the forehead, for a window `high` above the chin."""
    return math.degrees(math.acos(max(-1.0, min(1.0, (high + 0.095 - 0.140) / 0.092)))) - 4


def swept(p, seed=9):
    """An older man's hair: combed over from a forehead that has grown."""
    parted(p, part=38, lift=0.008, high=0.104, seed=seed)


def slick(p, part=0, high=0.094, seed=3):
    """Combed straight back and held there: one glossy cap, the comb's tracks in it."""
    rnd = random.Random(seed)
    skull = hem(p, high, nape=0.078, thick=0.0085)
    front = hairline(high)
    for i in range(7):
        a = -54 + 18 * i + rnd.uniform(-3, 3)
        run = spline([skull.at(a * 0.9, front - 1, 0.0004), skull.at(a * 1.1, front * 0.64, 0.0010), skull.at(a * 1.5, 28, 0.0010), skull.at(180 - a * 1.2, 40, 0.0004)], 24)
        pipe(p, run, 0.00075, "comb", "Hair", sides=5, part=39)


def thin(p, seed=12):
    """What is left at seventy: round the sides and the back, the top bare."""
    rnd = random.Random(seed)
    skull = sf.scalp(p, 0.006)
    f = Field(skull.c - skull.r - 0.02, skull.c + skull.r + 0.02, 0.003)
    f.add(egg(skull.c, skull.r))
    f.cut(egg(p.chin + vec(0, -0.030, 0.234) * p.size, vec(0.066, 0.125, 0.086) * p.size), 0.016)
    f.cut(egg(p.chin + vec(0, -0.100, 0.095) * p.size, vec(0.069, 0.095, 0.130) * p.size), 0.004)
    for sd in (-1, 1):
        # The temples have gone back too.
        f.cut(egg(p.chin + vec(sd * 0.062, -0.060, 0.170) * p.size, vec(0.030, 0.060, 0.040) * p.size), 0.012)
    f.keep(half(p.chin + vec(0, 0.02, 0.074) * p.size, (0, -0.45, -1)), 0.01)
    ob = f.object("Cap", 1600)
    pp.shade_from(ob, f)
    p.flat(ob, "hair", "Hair", 41)
    for sd in (-1, 1):
        for i in range(7):
            a = sd * (68 + i * 14)
            d = 68 + rnd.uniform(-3, 3)
            tress(p, skull, [skull.at(a - sd * 4, d, -0.002), skull.at(a, d + 10, 0.003), skull.at(a + sd * 3, d + 20, 0.002), skull.at(a + sd * 5, d + 28 + rnd.uniform(-3, 3), -0.001)],
                  blunt(0.026, tip=0.15), 0.004, sd * rnd.uniform(2, 8), 10, part=41)


def perm(p, curl=0.022, high=1.0, drop=0.06, seed=7):
    """A head of curls, every curl a piece of its own, so the pen goes round it. drop: how low it comes at the sides."""
    rnd = random.Random(seed)
    skull = hem(p, 0.082, nape=max(drop - 0.01, 0.02), thick=0.006)
    c, k = p.chin, p.size
    lift = 0.008 + 0.012 * high
    centres = []
    # Spread evenly over the egg the hair lies on, but for the face.
    n = int(3.6 * (0.09 / curl) ** 2 * 5)
    for i in range(n):
        h = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        r = math.sqrt(1 - h * h)
        way = np.array([r * math.sin(a), -r * math.cos(a), h])
        q = skull.c + way * skull.r + unit(way / skull.r) * lift * (1.0 + 0.5 * max(0, h))
        rel = (q - c) / k
        face = rel[1] < -0.035 and rel[2] < 0.150 - 0.35 * max(0, abs(rel[0]) - 0.04) and abs(rel[0]) < 0.066 + 0.0 * rel[2]
        temple = rel[1] < -0.02 and rel[2] < 0.10 and abs(rel[0]) < 0.075
        if face or temple or rel[2] < drop + 0.6 * max(0, -rel[1]) or (rel[2] < drop + 0.035 and rel[1] > 0.05 and drop > 0.07):
            continue
        centres.append(q)
    for i, q in enumerate(centres):
        r = curl * rnd.uniform(0.82, 1.10) * k
        f = Field(q - r * 1.6, q + r * 1.6, max(0.0012, r / 11))
        f.add(egg(q, (r, r, r)))
        for j in range(4):
            d = unit((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            f.add(ball(q + d * r * 0.72, r * 0.55), r * 0.25)
        ob = f.object("Curl", 160)
        pp.shade_from(ob, f)
        p.flat(ob, "hair", "Hair", 40 + i % 9)


def ponytail(p, seed=14):
    """Tied low, the tail brought over one shoulder, a few hairs that have come loose."""
    rnd = random.Random(seed)
    skull = hem(p, 0.090, nape=0.015)
    c, k = p.chin, p.size
    for sd in (-1, 1):
        for i in range(7):
            a = sd * (6 + 15 * i)
            start = 44 + 8 * i if i < 4 else 72 + 6 * i
            tress(p, skull, [skull.at(a * 0.7, start + 4, -0.001), skull.at(a * 1.05, start * 0.76, 0.012), skull.at(a * 1.35 + sd * 10, 46 + 8 * i, 0.011),
                             skull.at(sd * (120 + 6 * i), 84 + 4 * i, 0.008), c + vec(sd * 0.030, 0.085, 0.030) * k], blunt(0.044, root=0.7, tip=0.35), 0.009, sd * 6, 16)
    behind(p, 0.02, 0.055, 0.030, 0.070)
    for i in range(7):
        j = rnd.uniform(-0.008, 0.008)
        o = (i - 3) * 0.0085
        tress(p, skull, [c + vec(0.040, 0.075, 0.040), c + vec(0.085 + o * 0.4, 0.035, -0.010), c + vec(0.100 + o + j, -0.035, -0.060),
                         c + vec(0.092 + o - j, -0.095, -0.120), c + vec(0.076 + o * 0.6 + j, -0.112, -0.185 + rnd.uniform(-0.02, 0.02))],
              blunt(0.030, tip=0.12, at=0.6), 0.010, rnd.uniform(-16, 16), 18)
    pipe(p, [c + vec(0.062, 0.050, 0.004) + vec(0.010 * math.cos(t), 0.018 * math.sin(t), 0.022 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18)[:-1]], 0.005, "trim", "Hair", True)
    for sd in (-1, 1):
        tress(p, skull, [skull.at(sd * 30, 30, 0.012), skull.at(sd * 52, 62, 0.017), c + vec(sd * 0.078, -0.040, 0.105) * k, c + vec(sd * 0.070, -0.055, 0.050) * k],
              blunt(0.014, tip=0.12), 0.004, sd * 14, 14)
    for a, tip in ((-30, 92), (-16, 84), (12, 80)):
        tress(p, skull, [skull.at(a * 0.4, 20, 0.010), skull.at(a, 50, 0.017), skull.at(a * 1.5, tip, 0.012)], blunt(0.016, tip=0.10), 0.004, a * 0.4, 11)


HAIR = dict(bob=bob, long=long, updo=updo, shag=shag, messy=messy, crop=crop, parted=parted, swept=swept, slick=slick, thin=thin, perm=perm, ponytail=ponytail)


# ---------------------------------------------------------------- clothes

def body(p, kind="m", wide=0.0, low=-0.30, shoulder=0.160, triangles=8000, cut_neck=0.058, vee=None, name="Cloth", arms=True):
    """A trunk with shoulders and upper arms; the field as it was before anything was cut, and the field as worn."""
    c = C
    low = min(low, LOW)
    drop = c - 0.37 if LOW > -0.4 else c - 0.66
    if LOW < -0.4:
        # Seen to the waist, the shoulders slope.
        shoulder *= 0.90
    box = (-0.36, -0.28, c + low - 0.02), (0.36, 0.24, c + 0.03)
    whole = Field(*box, 0.0040)
    whole.add(trunk(kind, p.chin, wide=wide, low=low))
    f = Field(*box, 0.0040)
    f.add(trunk(kind, p.chin, wide=wide, low=low))
    if arms:
        for sd in (-1, 1):
            sh = vec(sd * shoulder, 0.012, c - 0.100)
            el = vec(sd * (shoulder + 0.050), 0.018, drop)
            for g in (f, whole):
                g.add(tube([(sd * 0.052, 0.020, c - 0.052), sh, el], [0.034, 0.050 + wide * 0.5, 0.040 + wide * 0.5], 0.02), 0.028)
            # The crease where the arm meets the chest (none on a video call, where it throws a ragged shade).
            if not CALM:
                f.press([(sd * (shoulder - 0.018), -0.10, c - 0.135), (sd * (shoulder - 0.030), -0.11, c - 0.20), (sd * (shoulder - 0.022), -0.11, c - 0.29)], 0.010, 0.006)
    if cut_neck:
        cut_neck = max(cut_neck, p.neck_r)
        f.cut(cone((0, 0.012, c - 0.060), (0, 0.012, c + 0.06), cut_neck, cut_neck + 0.003), 0.003)
    if vee:
        f.cut(prism([(x, c + z) for x, z in vee] + [(-x, c + z) for x, z in vee[::-1]], -0.30, 0.0), 0.002)
    return f, whole


def made(p, f, triangles, garment=None, colour="cloth", name="Cloth", on=None):
    ob = f.object(name, triangles)
    pp.shade_from(ob, f, 1.6)
    if garment:
        return p.drawn(ob, garment, on=on)
    return p.flat(ob, colour)


def neck_ring(p, r, colour, drop=0.012, thick=0.009):
    """The ribbed edge round a neckline."""
    r = max(r, p.neck_r + 0.004)
    pts = [(math.sin(a) * r, 0.012 - math.cos(a) * r * 0.96, C - 0.040 - drop * max(0, math.cos(a))) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
    p.flat(sf.ring("Neck", pts, thick, 0.0022, 600), colour)


def underneath(p, kind, colour, neck=0.054, wide=0.001, low=-0.30):
    """What shows in the opening of a garment: a shirt, or bare skin."""
    f = Field((-0.22, -0.22, C + low - 0.02), (0.22, 0.20, C + 0.02), 0.0035)
    f.add(trunk(kind, p.chin, wide=wide, low=low))
    if colour == "skin":
        # One skin with the neck: the same picture and number, so the pen draws no line between them.
        f.keep(prism([(-0.072, C - 0.16), (0.072, C - 0.16), (0.072, C + 0.05), (-0.072, C + 0.05)], -0.30, 0.20), 0.003)
        ob = f.object("Chest", 2400)
        pp.shade_from(ob, f, 2.0)
        p.faced(ob, part=1, plain=True)
        return f
    neck = max(neck, p.neck_r)
    # Where the round hole will meet the cloth, all the way round.
    zs = np.linspace(C + 0.02, C - 0.12, 141)
    edge = []
    for a in np.linspace(0, 2 * math.pi, 49)[:-1]:
        x, y = math.sin(a) * (neck + 0.001), 0.012 - math.cos(a) * (neck + 0.001)
        inside = f.at(np.stack([np.full(141, x), np.full(141, y), zs], axis=1)) < 0
        if inside.any():
            edge.append((x, y, zs[np.argmax(inside)]))
    f.cut(cone((0, 0.012, C - 0.120), (0, 0.012, C + 0.06), neck, neck), 0.001)
    made(p, f, 5000, colour=colour, name="Inner")
    # The edge of the hole is hemmed: two surfaces that meet so flatly would meet in a ragged line.
    edge = np.array(edge)
    for _ in range(2):
        edge = (np.roll(edge, 1, axis=0) + edge * 2 + np.roll(edge, -1, axis=0)) / 4
    p.flat(sf.ring("Hem", edge, 0.0058, 0.0016, 900), colour)
    return f


def on_front(field, pts):
    """Points (x, z) laid on the front of a field."""
    a = np.array(pts, dtype=np.float64)
    y = np.nan_to_num(field.front(a[:, 0], C + a[:, 1]), nan=-0.05)
    return np.stack([a[:, 0], y, C + a[:, 1]], axis=1)


def lapels(p, whole, vee, colour, wide=0.040, notch=True, lift=0.0050):
    """The folded fronts of a jacket, along the edges of its opening."""
    for sd in (-1, 1):
        inner = spline([(sd * x, 0, z) for x, z in vee[1:]], 17)
        outer = []
        for i, q in enumerate(inner):
            t = i / 16
            w = wide * (0.45 + 0.75 * min(1, t * 3)) * (1 - max(0, t - 0.35) / 0.65 * 0.92)
            if notch and 0.22 < t < 0.34:
                w *= 0.66
            outer.append((q[0] + sd * w, 0, q[2]))
        top = on_front(whole, [(q[0], q[2]) for q in inner])
        low = on_front(whole, [(q[0], q[2]) for q in outer])
        p.flat(leaf("Lapel", whole, top, low, 0.0030, lift, 6), colour)


def buttons(p, field, xs, zs, colour="button", r=0.0058, lift=0.0030):
    for z in zs:
        sf.button(p, field, xs, C + z, colour, r, lift)


def sweater(p, kind, rib="cloth", neck=0.055, collar=None, **kw):
    f, whole = body(p, kind, cut_neck=neck)
    made(p, f, 8000, "cloth")
    if collar:
        underneath(p, kind, "collar", neck=0.052, wide=-0.006, low=-0.14)
    if collar:
        r = p.neck_r + 0.003
        sf.collar(p, whole, (0, 0.012, C - 0.040), (r, r), "collar", spread=0.050, drop=0.046, stand=0.022, meet=0.006, lift=0.006)
    else:
        neck_ring(p, neck + 0.004, "rib", drop=0.008 + max(0, neck - 0.055) * 0.8)


def knit(p, kind, rib="cloth"):
    """A soft knit with a wide round neck."""
    f, whole = body(p, kind, wide=0.006, cut_neck=0.070, vee=[(0.070, 0.03), (0.062, -0.052), (0.036, -0.092), (0.0, -0.104)])
    under = underneath(p, kind, "skin", neck=0.050, wide=-0.012, low=-0.16)
    made(p, f, 8000, "cloth")
    edge = [(-0.064, -0.040), (-0.052, -0.072), (-0.028, -0.096), (0.0, -0.105), (0.028, -0.096), (0.052, -0.072), (0.064, -0.040)]
    p.flat(band("Neck", whole, on_front(whole, edge), 0.019, 0.0060, 0.000, 30), "rib")


def sweatshirt(p, kind, rib="cloth"):
    f, whole = body(p, kind, wide=0.014, cut_neck=0.060, shoulder=0.165)
    made(p, f, 8000, "cloth")
    neck_ring(p, 0.066, "rib", drop=0.012, thick=0.012)


def shirt(p, kind):
    f, whole = body(p, kind, cut_neck=0.058, vee=[(0.054, 0.03), (0.036, -0.055), (0.0, -0.105)])
    underneath(p, kind, "skin", neck=0.048, wide=-0.012, low=-0.16)
    made(p, f, 8000, "cloth")
    sf.collar(p, whole, (0, 0.012, C - 0.036), (0.056, 0.055), "cloth", spread=0.074, drop=0.062, stand=0.020, meet=0.040, lift=0.007)
    buttons(p, whole, 0.0, (-0.126, -0.180), r=0.0050)


def workshirt(p, kind):
    f, whole = body(p, kind, wide=0.008, cut_neck=0.066, vee=[(0.060, 0.03), (0.044, -0.060), (0.0, -0.110)])
    underneath(p, kind, "inner", neck=0.060, wide=0.000, low=-0.20)
    made(p, f, 8000, "cloth")
    sf.collar(p, whole, (0, 0.012, C - 0.034), (0.064, 0.062), "cloth", spread=0.082, drop=0.058, stand=0.020, meet=0.036, lift=0.007)
    for sd in (-1, 1):
        x0, x1 = sorted((sd * 0.048, sd * 0.112))
        p.flat(pp.patch("Pocket", whole, (x0, C - 0.235, x1, C - 0.165), 0.0035), "cloth")
        p.flat(pp.patch("Flap", whole, (x0 - 0.003, C - 0.182, x1 + 0.003, C - 0.158), 0.0060), "cloth")
    buttons(p, whole, 0.0, (-0.130, -0.182, -0.232))


def blazer(p, kind, shirt="E9E0CF", tie=None, scarf=None, lapel=None):
    vee = [(0.056, 0.03), (0.053, -0.040), (0.030, -0.130), (0.0, -0.215)]
    f, whole = body(p, kind, wide=0.012, cut_neck=0.062, vee=vee)
    under = underneath(p, kind, "shirt", neck=0.052, wide=0.001)
    made(p, f, 8000, "cloth")
    lapels(p, whole, vee, "lapel", wide=0.042)
    if scarf:
        pts = [(math.sin(a) * 0.050, 0.012 - math.cos(a) * 0.048, C - 0.042 - 0.012 * max(0, math.cos(a))) for a in np.linspace(0, 2 * math.pi, 29)[:-1]]
        p.flat(sf.ring("Scarf", pts, 0.009, 0.0022, 500), "scarf")
        for sd in (-1, 1):
            tail = on_front(under, [(0.0, -0.062), (sd * 0.012, -0.090), (sd * 0.022, -0.128)])
            p.flat(band("Tail", under, tail, lambda t: 0.024 * (1 - t * 0.35), 0.006, 0.004, 14), "scarf")
    else:
        sf.collar(p, under, (0, 0.012, C - 0.034), (0.050, 0.049), "shirt", spread=0.040, drop=0.052, stand=0.016, meet=0.012 if tie else 0.022, lift=0.004)
    if tie:
        sf.tie(p, under, C - 0.052, C - 0.30, "tie", wide=0.040)
    buttons(p, whole, 0.012, (-0.242,), "trim", 0.0075)


def cardigan(p, kind, rib="cloth", shirt=False, collar=True):
    edge = [(0.060, 0.03), (0.056, -0.045), (0.032, -0.150), (0.018, -0.30), (0.018, -0.45)]
    f, whole = body(p, kind, wide=0.012, cut_neck=0.062, vee=edge)
    under = underneath(p, kind, "inner", neck=0.050)
    made(p, f, 8000, "cloth")
    if collar:
        sf.collar(p, under, (0, 0.012, C - 0.034), (0.052, 0.051), "inner", spread=0.042, drop=0.040, stand=0.020, meet=0.012, lift=0.008)
    buttons(p, under, 0.0, (-0.108, -0.155), "button", 0.0046)
    for sd in (-1, 1):
        run = on_front(whole, [(sd * (x + 0.010), z) for x, z in ((0.050, -0.040), (0.040, -0.095), (0.030, -0.150), (0.020, -0.225), (0.018, -0.285))])
        p.flat(band("Band", whole, run, 0.026, 0.0055, 0.000, 26), "rib")
        if sd > 0:
            for z in (-0.175, -0.240):
                sf.button(p, whole, 0.032, C + z, "button", 0.0070, 0.0060)


def apron(p, kind, apron="7A5038", strap="5C3B29"):
    f, whole = body(p, kind, cut_neck=0.060, vee=[(0.054, 0.03), (0.034, -0.055), (0.0, -0.088)])
    underneath(p, kind, "skin", neck=0.048, wide=-0.012, low=-0.14)
    made(p, f, 8000, "cloth")
    sf.collar(p, whole, (0, 0.012, C - 0.036), (0.057, 0.056), "cloth", spread=0.070, drop=0.052, stand=0.020, meet=0.028, lift=0.007)
    bib = Field((-0.16, -0.24, C - 0.32), (0.16, 0.06, C - 0.14), 0.0035)
    bib.add(trunk(kind, p.chin, wide=0.010, low=-0.30))
    bib.cut(half((0, -0.02, 0), (0, -1, 0)), 0.002)
    bib.keep(half((0, 0, C - 0.165), (0, 0, 1)), 0.003)
    bib.keep(prism([(-0.078, C - 0.40), (0.078, C - 0.40), (0.078, C - 0.14), (-0.078, C - 0.14)], -0.30, 0.0), 0.003)
    made(p, bib, 1200, colour="apron", name="Bib")
    for sd in (-1, 1):
        run = on_front(whole, [(sd * 0.066, -0.172), (sd * 0.070, -0.125), (sd * 0.072, -0.085)])
        run = np.vstack([run, [(sd * 0.074, -0.005, C - 0.055), (sd * 0.064, 0.050, C - 0.040)]])
        p.flat(band("Strap", whole, run, 0.022, 0.0050, 0.004, 26), "strap")
        sf.button(p, bib, sd * 0.062, C - 0.180, "metal", 0.0075, 0.004)


def uniform(p, kind, band="5E8F86", **kw):
    """A clinic's tunic: a low stand collar, a coloured band down the side."""
    f, whole = body(p, kind, cut_neck=0.056, vee=[(0.050, 0.03), (0.030, -0.060), (0.0, -0.090)])
    underneath(p, kind, "skin", neck=0.046, wide=-0.012, low=-0.14)
    made(p, f, 8000, "cloth")
    edge = [(-0.052, -0.030), (-0.030, -0.066), (0.0, -0.090), (0.030, -0.066), (0.052, -0.030)]
    p.flat(pp.band("Neck", whole, on_front(whole, edge), 0.020, 0.0055, 0.000, 30), "band")
    run = on_front(whole, [(0.010, -0.092), (0.040, -0.130), (0.055, -0.190), (0.058, -0.30)])
    p.flat(pp.band("Placket", whole, run, 0.016, 0.0040, 0.000, 24), "band")
    buttons(p, whole, 0.043, (-0.138,), "button", 0.0055, 0.005)
    p.flat(pp.patch("Tag", whole, (-0.104, C - 0.180, -0.054, C - 0.158), 0.0040, 0.0005), "button")
    p.flat(pp.patch("TagName", whole, (-0.096, C - 0.173, -0.064, C - 0.166), 0.0008, 0.0048, grid=4), "band", part=33)


def workjacket(p, kind):
    """A zipped work jacket, open at the top over a T-shirt."""
    vee = [(0.064, 0.03), (0.055, -0.045), (0.022, -0.155), (0.004, -0.175)]
    f, whole = body(p, kind, wide=0.016, cut_neck=0.068, vee=vee)
    under = underneath(p, kind, "inner", neck=0.049, wide=0.002)
    made(p, f, 8000, "cloth")
    sf.collar(p, whole, (0, 0.012, C - 0.030), (0.066, 0.064), "cloth", spread=0.082, drop=0.078, stand=0.022, meet=0.050, lift=0.009)
    run = on_front(whole, [(0.0, -0.180), (0.0, -0.23), (0.0, -0.29)])
    p.flat(band("Zip", whole, run, 0.009, 0.0030, 0.000, 16), "metal")
    blob(p, on_front(whole, [(0.0, -0.182)])[0] + vec(0, -0.007, -0.008), (0.0038, 0.0030, 0.0095), "metal")
    for sd in (-1, 1):
        p.flat(band("Seam", whole, on_front(whole, [(sd * 0.045, -0.188), (sd * 0.085, -0.190), (sd * 0.125, -0.188)]), 0.007, 0.0030, 0.000, 14), "trim")


def leather(p, kind):
    """A black leather jacket over a dark red shirt, its big collar lying open."""
    vee = [(0.064, 0.03), (0.060, -0.045), (0.028, -0.160), (0.006, -0.230)]
    f, whole = body(p, kind, wide=0.018, cut_neck=0.070, vee=vee, shoulder=0.166)
    under = underneath(p, kind, "inner", neck=0.056, wide=0.002)
    made(p, f, 8000, "cloth")
    sf.collar(p, under, (0, 0.012, C - 0.036), (0.056, 0.055), "inner", spread=0.070, drop=0.066, stand=0.018, meet=0.036, lift=0.004)
    lapels(p, whole, vee, "cloth", wide=0.058, notch=True, lift=0.0075)
    chain = [(math.sin(a) * 0.050, 0.012 - math.cos(a) * 0.052, C - 0.066 - 0.042 * max(0, math.cos(a)) ** 3) for a in np.linspace(-1.2, 1.2, 21)]
    pipe(p, cling(under, chain, 0.004)[0], 0.0024, "metal")
    for sd in (-1, 1):
        p.flat(band("Seam", whole, on_front(whole, [(sd * 0.10, -0.12), (sd * 0.118, -0.18), (sd * 0.120, -0.29)]), 0.006, 0.0030, 0.000, 16), "trim")
    pipe(p, on_front(whole, [(0.070, -0.180), (0.082, -0.215), (0.086, -0.245)]) + vec(0, -0.005, 0), 0.0028, "metal")


def hoodie(p, kind):
    f, whole = body(p, kind, wide=0.016, cut_neck=0.056, shoulder=0.156)
    made(p, f, 8000, "cloth")
    c = C
    h = Field((-0.17, -0.14, c - 0.19), (0.17, 0.20, c + 0.06), 0.0035)
    h.add(egg((0, 0.090, c - 0.050), (0.112, 0.052, 0.080), turn("x", -18)))
    h.add(tube([(-0.020, -0.082, c - 0.092), (-0.066, -0.052, c - 0.050), (-0.088, 0.035, c - 0.020), (0.0, 0.098, c - 0.002), (0.088, 0.035, c - 0.020), (0.066, -0.052, c - 0.050), (0.020, -0.082, c - 0.092)],
               [0.012, 0.022, 0.028, 0.028, 0.028, 0.022, 0.012], 0.01), 0.02)
    h.cut(cone((0, 0.008, c - 0.085), (0, 0.008, c + 0.08), 0.052, 0.055), 0.003)
    made(p, h, 1600, colour="cloth", name="Hood")
    for sd in (-1, 1):
        run = on_front(whole, [(sd * 0.022, -0.090), (sd * 0.030, -0.150), (sd * 0.028, -0.215)])
        run[:, 1] -= 0.009
        pipe(p, spline(run, 14), 0.0030, "inner")
        blob(p, run[-1] + vec(0, 0, -0.008), (0.0046, 0.0046, 0.011), "metal")


def vest(p, kind, shirt="C9A38C", rib="694A66"):
    """A quilted vest over a knitted top."""
    s, sw = body(p, kind, wide=0.002, cut_neck=0.056)
    made(p, s, 3000, colour="shirt", name="Top")
    neck_ring(p, 0.062, "shirt", drop=0.012, thick=0.009)
    vee = [(0.064, 0.03), (0.060, -0.050), (0.024, -0.140), (0.004, -0.175)]
    f, whole = body(p, kind, wide=0.020, cut_neck=0.066, vee=vee, arms=False)
    for sd in (-1, 1):
        # The armholes.
        f.cut(egg((sd * 0.175, 0.010, C - 0.135), (0.040, 0.20, 0.085)), 0.004)
    for k in range(-5, 6):
        f.press(on_front(whole, [(x, -0.02 - (x + 0.16) * 0.0 + k * 0.052 + x * 0.55) for x in np.linspace(-0.15, 0.15, 13)]), 0.007, 0.0050)
        f.press(on_front(whole, [(x, -0.02 + k * 0.052 - x * 0.55) for x in np.linspace(-0.15, 0.15, 13)]), 0.007, 0.0050)
    made(p, f, 5000, colour="cloth", name="Vest")
    for sd in (-1, 1):
        run = on_front(whole, [(sd * (x + 0.007), z) for x, z in ((0.058, -0.045), (0.040, -0.098), (0.024, -0.140), (0.006, -0.178), (0.006, -0.29))])
        p.flat(band("Band", whole, run, 0.017, 0.0070, 0.000, 28), "rib")
    for z in (-0.205, -0.255):
        sf.button(p, whole, 0.012, C + z, "button", 0.0070, 0.008)


def gown(p, kind, stole="4B6488"):
    vee = [(0.056, 0.03), (0.050, -0.045), (0.024, -0.135), (0.0, -0.170)]
    f, whole = body(p, kind, wide=0.022, cut_neck=0.062, vee=vee, low=-0.50)
    under = underneath(p, kind, "inner", neck=0.050, low=-0.30)
    made(p, f, 8000, colour="cloth")
    sf.collar(p, under, (0, 0.012, C - 0.034), (0.050, 0.049), "inner", spread=0.036, drop=0.042, stand=0.014, meet=0.008, lift=0.004)
    for sd in (-1, 1):
        run = on_front(whole, [(sd * x, z) for x, z in ((0.072, -0.040), (0.060, -0.11), (0.046, -0.20), (0.044, -0.34), (0.044, -0.46))])
        p.flat(band("Stole", whole, run, 0.040, 0.0060, 0.001, 32), "stole")


def dress(p, kind):
    f, whole = body(p, kind, cut_neck=0.066, low=-0.40, vee=[(0.064, 0.03), (0.050, -0.070), (0.0, -0.095)])
    underneath(p, kind, "skin", neck=0.048, wide=-0.012, low=-0.14)
    made(p, f, 8000, colour="cloth")
    pts = [(math.sin(a) * 0.045, 0.012 - math.cos(a) * 0.047, C - 0.070 - 0.014 * max(0, math.cos(a))) for a in np.linspace(-1.5, 1.5, 19)]
    for q in cling(whole, pts, 0.000)[0]:
        blob(p, q + vec(0, -0.004, 0), (0.0046, 0.0046, 0.0046), "button")


def neckerchief(p, kind, shirt="E9DCC8", rib="694A66", scarf="7E8F86"):
    """The quilted vest over a blouse, a small scarf knotted at the neck."""
    vest(p, kind, shirt=shirt, rib=rib)
    r = max(0.055, p.neck_r + 0.003)
    pts = [(math.sin(a) * r, 0.012 - math.cos(a) * r * 0.96, C - 0.038 - 0.016 * max(0, math.cos(a)) ** 3) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
    p.flat(sf.ring("Scarf", pts, 0.012, 0.0040, 600), "scarf")
    front = Field((-0.22, -0.22, C - 0.30), (0.22, 0.20, C + 0.02), 0.0035)
    front.add(trunk(kind, p.chin, wide=0.006, low=-0.30))
    for sd in (-1, 1):
        tail = on_front(front, [(0.0, -0.064), (sd * 0.013, -0.088), (sd * 0.020, -0.122)])
        p.flat(band("Tail", front, tail, lambda t: 0.022 * (1 - t * 0.3), 0.006, 0.006, 14), "scarf")
    blob(p, on_front(front, [(0.0, -0.062)])[0] + vec(0, -0.012, 0), (0.012, 0.008, 0.009), "scarf")


def field(p, kind, shirt="E2DCCF", scarf="4A5560"):
    """A field coat lying open over a sweater and a shirt's collar, a scarf hanging loose."""
    vee = [(0.066, 0.03), (0.062, -0.050), (0.040, -0.160), (0.028, -0.250), (0.026, -0.45)]
    f, whole = body(p, kind, wide=0.018, cut_neck=0.070, vee=vee, shoulder=0.165)
    under = underneath(p, kind, "inner", neck=0.056, wide=0.003)
    made(p, f, 8000, "cloth")
    sf.collar(p, under, (0, 0.012, C - 0.030), (0.057, 0.056), "shirt", spread=0.040, drop=0.050, stand=0.022, meet=0.014, lift=0.005)
    neck_ring(p, 0.062, "inner", drop=0.030, thick=0.008)
    for sd in (-1, 1):
        run = on_front(under, [(sd * 0.050, -0.052), (sd * 0.040, -0.12), (sd * 0.030, -0.20), (sd * 0.026, -0.30)])
        p.flat(band("Scarf", under, run, 0.042, 0.0080, 0.009, 24), "scarf")
    lapels(p, whole, vee[:4], "cloth", wide=0.052, notch=True, lift=0.0080)
    for sd in (-1, 1):
        x0, x1 = sorted((sd * 0.062, sd * 0.128))
        p.flat(pp.patch("Flap", whole, (x0, C - 0.228, x1, C - 0.200), 0.0065), "cloth")
        buttons(p, whole, sd * 0.095, (-0.218,), "trim", 0.0060, 0.008)


def padded(p, kind, rib="243050", free=0):
    """A school's long padded coat, its collar standing. free: the side whose arm is put on after the sitting."""
    f, whole = body(p, kind, wide=0.026, cut_neck=0.062, shoulder=0.170, arms=False)
    drop = C - (0.37 if LOW > -0.4 else 0.66)
    for sd in (-1, 1):
        if sd == free:
            continue
        for g in (f, whole):
            g.add(tube([(sd * 0.060, 0.020, C - 0.060), (sd * 0.168, 0.012, C - 0.106), (sd * 0.222, 0.018, drop)], [0.042, 0.064, 0.052], 0.02), 0.028)
    # Quilting, below the lettering.
    for z in (-0.232, -0.302, -0.372, -0.442):
        f.press(on_front(whole, [(x, z) for x in np.linspace(-0.17, 0.17, 15)]), 0.008, 0.0055)
    for sd in (-1, 1):
        f.press(on_front(whole, [(sd * x, z) for x, z in ((0.125, -0.060), (0.150, -0.130), (0.146, -0.230), (0.150, -0.300))]), 0.008, 0.0050)
    made(p, f, 9000, "cloth")
    r = max(0.060, p.neck_r + 0.004)
    for i, (up, thick) in enumerate(((0.012, 0.018), (0.034, 0.011))):
        pts = [(math.sin(a) * (r - i * 0.004), 0.014 - math.cos(a) * (r - i * 0.004), C - 0.044 + up - 0.016 * max(0, math.cos(a)) ** 4)
               for a in np.linspace(0, 2 * math.pi, 41)[:-1]]
        p.flat(sf.ring("Stand", pts, thick, 0.008, 900), "cloth" if i == 0 else "rib")
    # The zip: from the collar to the lettering, and on again below it.
    for zs in ((-0.064, -0.082, -0.096), (-0.206, -0.29, -0.40)):
        p.flat(band("Zip", whole, on_front(whole, [(0.0, z) for z in zs]), 0.008, 0.0030, 0.000, 14), "metal")
    blob(p, on_front(whole, [(0.0, -0.068)])[0] + vec(0, -0.008, -0.008), (0.0040, 0.0030, 0.0095), "metal")


def checked(p, kind, rib="56603A"):
    """A checked shirt buttoned to the top, a knitted vest with a deep neck over it."""
    f, whole = body(p, kind, wide=0.004, cut_neck=0.050, shoulder=0.150)
    made(p, f, 8000, "cloth")
    vee = [(0.062, 0.03), (0.052, -0.060), (0.022, -0.150), (0.0, -0.185)]
    v, worn = body(p, kind, wide=0.015, cut_neck=0.066, vee=vee, arms=False)
    for sd in (-1, 1):
        v.cut(egg((sd * 0.172, 0.010, C - 0.140), (0.036, 0.20, 0.090)), 0.004)
    made(p, v, 5000, colour="vest", name="Vest")
    for sd in (-1, 1):
        run = on_front(worn, [(sd * (x + 0.006), z) for x, z in ((0.058, -0.048), (0.048, -0.080), (0.030, -0.130), (0.012, -0.172), (-0.002, -0.192))])
        p.flat(band("Band", worn, run, 0.016, 0.0060, 0.000, 28), "rib")
    r = p.neck_r + 0.002
    sf.collar(p, whole, (0, 0.012, C - 0.032), (r, r), "cloth", spread=0.036, drop=0.040, stand=0.018, meet=0.006, lift=0.006)
    sf.button(p, whole, 0.0, C - 0.056, "button", 0.0056, 0.0085)
    buttons(p, whole, 0.0, (-0.100, -0.142), r=0.0050)


def hearing_aid(p):
    """Behind his left ear, and the thin tube that brings it round into the ear."""
    c, k = p.chin, p.size
    blob(p, c + vec(0.089, 0.036, 0.121) * k, (0.0070, 0.0090, 0.0165), "aid", "Hair", triangles=160)
    run = [c + vec(x, y, z) * k for x, y, z in ((0.090, 0.031, 0.136), (0.093, 0.013, 0.139), (0.090, 0.000, 0.121), (0.083, 0.002, 0.101))]
    pipe(p, spline(run, 16), 0.0017, "aid", "Hair")
    blob(p, run[-1], (0.0062, 0.0060, 0.0070), "aid", "Hair", triangles=90)


OUTFITS = dict(checked=checked, neckerchief=neckerchief, field=field, padded=padded, sweater=sweater, knit=knit, sweatshirt=sweatshirt, shirt=shirt, workshirt=workshirt, blazer=blazer, cardigan=cardigan, apron=apron, uniform=uniform,
               workjacket=workjacket, leather=leather, hoodie=hoodie, vest=vest, gown=gown, dress=dress)
FEMALE = {"pt_jiwoo", "pt_mom", "pt_yuna", "pt_courier", "pt_billing", "pt_buyer", "pt_dental", "pt_st_seo", "pt_st_hayoung", "pt_st_innkeeper",
          "ph_halmeoni", "ph_grad", "ph_id", "ph_bride", "anchor", "pt_st_lee"}


# ---------------------------------------------------------------- what is worn on the head

def glasses(p, shape="round", rx=0.025, rz=0.019, r=0.0013, low=0.0, chain=False):
    """Spectacles before the eyes. low: how far they have slid down the nose; chain: the cord they hang from."""
    c, k = p.chin, p.size
    wide, tall = p.stretch

    def at(x, y, z):
        return c + vec(x * k * wide, y * k, z * k * tall)
    z, y = 0.1025 - low, -0.1015 - low * 0.25
    for sd in (-1, 1):
        pts = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            cx, cz = math.cos(t), math.sin(t)
            power = dict(round=2.0, square=4.5, cat=2.8, half=2.6)[shape]
            x = math.copysign(abs(cx) ** (2 / power), cx) * rx
            h = math.copysign(abs(cz) ** (2 / power), cz) * rz
            if shape == "cat" and x * sd > 0 and h > 0:
                h += 0.006 * (x * sd / rx) ** 2
            if shape == "half" and h > 0:
                h *= 0.35
            px = sd * 0.0335 + x
            pts.append(at(px, y + 0.006 * (px / 0.06) ** 2, z + h))
        pipe(p, pts, r * k, "frame", "Hair", True)
        outer = sd * (0.0335 + rx)
        top = z + rz * (0.1 if shape == "half" else 0.45)
        pipe(p, spline([at(outer, y + 0.008, top), at(sd * 0.070, -0.070, top), at(sd * 0.0775, -0.020, top - 0.002), at(sd * 0.079, 0.016, 0.110 - low * 0.3)], 16), r * k * 0.9, "frame", "Hair")
        if chain:
            run = spline([at(outer, y + 0.006, z - 0.002), at(sd * 0.078, -0.070, 0.055), at(sd * 0.082, -0.040, -0.005), c + vec(sd * 0.085, -0.075, -0.080),
                          c + vec(sd * 0.055, -0.115, -0.130)], 34)
            pipe(p, run, 0.0009, "metal", "Hair", sides=5)
    pipe(p, spline([at(-0.0335 + rx, y, z + rz * 0.15), at(0, y - 0.004, z + rz * 0.35), at(0.0335 - rx, y, z + rz * 0.15)], 9), r * k * 0.9, "frame", "Hair")


def earrings(p, colour):
    c, k = p.chin, p.size
    for sd in (-1, 1):
        blob(p, c + vec(sd * 0.0785 * p.stretch[0], 0.004, 0.074 * p.stretch[1]) * k, (0.0062, 0.0062, 0.0062), "earring", "Hair", triangles=120)


def mortarboard(p):
    c, k = p.chin, p.size
    f = Field(c + vec(-0.14, -0.14, 0.16), c + vec(0.14, 0.16, 0.30), 0.003)
    f.add(egg(c + vec(0, 0.014, 0.213) * k, (0.079 * k, 0.098 * k, 0.040 * k)))
    f.keep(half(c + vec(0, 0, 0.205) * k, (0, 0.1, -1)), 0.004)
    made_ = f.object("Mortar", 700)
    pp.shade_from(made_, f)
    p.flat(made_, "trim", "Hair")
    top = c + vec(0, 0.010, 0.258) * k
    g = Field(top - 0.17, top + 0.17, 0.0035)
    g.add(prism([(-0.118, top[2] - 0.006), (0.118, top[2] - 0.006), (0.118, top[2] + 0.006), (-0.118, top[2] + 0.006)], top[1] - 0.11, top[1] + 0.11))
    ob = g.object("Board", 500)
    pp.shade(ob, None, 40)
    m = Matrix.Translation(Vector(top)) @ Matrix.Rotation(math.radians(8), 4, 'X') @ Matrix.Translation(-Vector(top))
    ob.data.transform(m)
    p.flat(ob, "trim", "Hair")
    pipe(p, spline([top + vec(0, -0.02, 0.012), top + vec(0.080, -0.075, 0.012), top + vec(0.112, -0.090, -0.035), top + vec(0.114, -0.090, -0.085)], 18), 0.0028, "metal", "Hair")
    blob(p, top + vec(0.114, -0.090, -0.100), (0.009, 0.009, 0.020), "metal", "Hair")


def veil(p):
    c, k = p.chin, p.size
    skull = sf.scalp(p)
    f = Field(c + vec(-0.20, -0.12, -0.20), c + vec(0.20, 0.22, 0.32), 0.004)
    f.add(egg(c + vec(0, 0.055, 0.155), (0.112, 0.095, 0.112)))
    f.add(loft([(c[2] - 0.17, 0.185, 0.02, 0.035, 0, c[1] + 0.085), (c[2] + 0.05, 0.135, 0.03, 0.050, 0, c[1] + 0.080), (c[2] + 0.17, 0.105, 0.05, 0.07, 0, c[1] + 0.055)]), 0.03)
    f.cut(egg(c + vec(0, -0.090, 0.090), (0.115, 0.150, 0.165)), 0.004)
    ob = f.object("Veil", 1600)
    pp.shade_from(ob, f)
    p.flat(ob, "cloth", "Hair")
    for a in range(-70, 71, 20):
        blob(p, skull.at(a, 40, 0.022), (0.009, 0.009, 0.009), "button", "Hair", triangles=100)


# ---------------------------------------------------------------- a sitting

def heads(p, spec):
    h = spec["head"]
    p.fine = 1.6
    size = h.get("size", 1.0)
    sf.head(p, (0, -0.012, C), jaw=h.get("jaw", 1.0), chin=h.get("chin", 1.0), neck=h.get("neck", 0.048), neck_to=(0, 0.040, -0.12), ears=h.get("ears", 1.0), size=size)
    p.stretch = (h.get("wide", 1.0), h.get("long", 1.0))
    # Every neckline has to stand clear of the neck, or the two surfaces cut through each other in a ragged line.
    p.neck_r = h.get("neck", 0.048) * size * 1.12 + 0.003


def siwoo_hair(p):
    """The mop of story_figures.siwoo, so it is the same boy."""
    skull = sf.scalp(p)
    sf.cap(p, skull, ((-0.103, 0.080), (0.0655, 0.095, 0.100)))
    sf.mop(p, skull, [(15, 26, 97, 128, 0.006, 0.060), (13, 12, 86, 104, 0.013, 0.057)], sweep=20, seed=4)


def build(name, extra_outfit=None):
    """The bust of one of portrait_cast.CAST: its root, its Head, its parts."""
    spec = who.CAST[name]
    p = sf.Person(name)
    heads(p, spec)
    kind = "f" if name in FEMALE else "m"
    style, kw = spec["hair"]
    kw = dict(kw)
    (siwoo_hair if style == "siwoo" else HAIR[style])(p, **kw)
    ex = dict(spec["extra"])
    outfit, okw = spec["outfit"]
    okw = dict(okw)
    if extra_outfit:
        okw.update(extra_outfit)
    if "collar" in okw:
        okw["collar"] = okw["collar"] != "none"
    OUTFITS[outfit](p, kind, **okw)
    if "glasses" in ex:
        glasses(p, **ex["glasses"])
    if "earrings" in ex:
        earrings(p, ex["earrings"])
    if ex.get("mortarboard"):
        mortarboard(p)
    if ex.get("veil"):
        veil(p)
    if ex.get("aid"):
        hearing_aid(p)
    # The head may be broader or longer than the next person's.
    wide, tall = p.stretch
    c = Vector(p.chin)
    m = Matrix.Translation(c) @ Matrix.Diagonal((wide, 1.0, tall, 1.0)) @ Matrix.Translation(-c)
    head_hair = [ob for ob in p.pieces["Face"]] + [ob for ob in p.pieces["Hair"]]
    glass = {ob for ob in p.pieces["Hair"] if ob.name.startswith(("Pipe", "Blob"))}
    for ob in head_hair:
        if ob in glass and ("glasses" in ex or "earrings" in ex):
            continue
        uses = ob.matrix_world.copy()
        ob.data.transform(m)
    root, parts = p.finish()
    return p, root, parts


def project(cam_at, target, fov, size, point):
    """Where a point of the room lands in the picture (the camera looks along +Y)."""
    d = vec(point) - vec(cam_at)
    f = (size[1] / 2) / math.tan(math.radians(fov) / 2)
    return [size[0] / 2 + f * d[0] / d[1], size[1] / 2 - f * d[2] / d[1]]


class Look:
    """A built figure turned for its sitting, and the camera on it."""

    def __init__(self, p, root, size, view, at, yaw=(0, 0), tilt=0.0, far=1.5, shift=0.0):
        """view: metres from the top of the picture to the bottom at the face; at: how far down the picture (0..1) the
        middle of the face lies."""
        self.p, self.size = p, size
        head = next(o for o in root.children if o.type == 'EMPTY')
        chin = Vector(p.chin)
        body_turn = Matrix.Translation((chin.x, p.pivot[1], 0)) @ Matrix.Rotation(math.radians(yaw[0]), 4, 'Z') @ Matrix.Translation((-chin.x, -p.pivot[1], 0))
        root.matrix_world = body_turn
        head.rotation_euler = (0, math.radians(tilt), math.radians(yaw[1]))
        bpy.context.view_layer.update()
        self.head = head
        tall = getattr(p, "stretch", (1, 1))[1]
        face = self.world((0, -0.080 * p.size, 0.100 * p.size * tall))
        self.fov = math.degrees(2 * math.atan(view / 2 / far))
        self.target = vec(face[0] - shift, face[1], face[2] - (0.5 - at) * view)
        self.eye = self.target + vec(0, -far, 0)

    def world(self, rel):
        """A point given from the chin of the head as built, after all the turning."""
        local = Vector(self.p.chin) + Vector(rel) - Vector(self.p.pivot)
        return np.array(self.head.matrix_world @ local)

    def pixel(self, rel):
        return project(self.eye, self.target, self.fov, self.size, self.world(rel))

    def shot(self, calm=False):
        s = Sitting(tuple(self.eye), tuple(self.target), self.fov, self.size, sun=SUN, framed="_Face")
        # How far below the chin a pixel is: only there is a shadow cast on skin (nose and fringe cast none).
        rows = np.arange(self.size[1])[:, None]
        chin = self.pixel((0, -0.06 * self.p.size, 0.004))[1]
        s.calm = calm
        s.sleek = self.sleek
        s.below = np.broadcast_to(rows > chin, (self.size[1], self.size[0])).astype(float)
        return s


def sitting(key, outfit=None):
    """Builds whoever `key` names, one of ours or one of the Story's figures; returns (p, root, spec)."""
    if key in who.STORY:
        spec = who.STORY[key]
        p, root, parts = sf.build(spec["figure"])
        return p, root, spec
    p, root, parts = build(key, outfit)
    return p, root, who.CAST[key]


def ribbed_cuff(q, wrist, way):
    """The cuff round a raised wrist, lofted ring by ring so the line where it meets the sleeve is one smooth curve
    (a voxel cuff as wide as its sleeve comes out torn there). It stands clear of the sleeve at its lower edge."""
    way = unit(way)
    front = unit(vec(0, -1, 0) - way * np.dot(vec(0, -1, 0), way))
    side = np.cross(way, front)
    turn = np.linspace(0, 2 * math.pi, 96, endpoint=False)[:, None]
    out = np.cos(turn) * front + np.sin(turn) * side
    # (metres along the arm from the wrist, radius, how far the front of the ring dips towards the elbow)
    rings = [vec(wrist) + way * along + out * radius - way * dip * np.maximum(np.cos(turn), 0) ** 2
             for along, radius, dip in ((-0.040, 0.0345, 0.005), (-0.015, 0.0322, 0.002), (0.010, 0.0302, 0.0))]
    bm = bmesh.new()
    loops = [[bm.verts.new(v) for v in ring] for ring in rings]
    n = len(turn)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(loops[0][::-1])
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Cuff")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Cuff", me)
    bpy.context.collection.objects.link(ob)
    q.flat(pp.shade(ob, None, 40), "rib")


def raised_hand(look, x, lean, key="pt_yuna", sleeve=(0.052, 0.040, 0.030), scale=1.02):
    """Their own hand and its sleeve, open before the face (Yuna's unless key says). x: metres from the middle."""
    q = sf.Person(key)
    face = look.world((0, -0.085, 0.092))
    # A fifth of a metre nearer the camera than her face.
    depth = 0.17
    k = (np.linalg.norm(look.eye - face) - depth) / np.linalg.norm(look.eye - face)
    mid = look.eye + (face - look.eye) * k + vec(x, 0, 0)
    fingers = unit((math.sin(math.radians(lean)), 0.02, math.cos(math.radians(lean))))
    wrist = mid - fingers * 0.085 + vec(0, 0, -0.004)
    elbow = vec(wrist[0] * 1.25 - 0.085 - lean * 0.002, wrist[1] + 0.06, wrist[2] - 0.30)
    sf.give_hand(q, wrist, fingers, (0.0, -1, 0.0), "r", elbow, scale=scale, slim=1.0, curl=(5, 8, 5), fan=8,
                 thumb=((0.55, 0.12, 0.83), (0.80, 0.14, 0.58), (0.92, 0.10, 0.38)), triangles=2600, voxel=0.0012)
    way = unit(wrist - elbow)
    f = Field(np.minimum(elbow, wrist) - 0.20, np.maximum(elbow, wrist) + 0.08, 0.003)
    start = elbow - way * 0.16
    f.add(tube([start, elbow, wrist - way * 0.012], list(sleeve), 0.02))
    f.keep(half(wrist - way * 0.018, way), 0.002)
    ob = f.object("Sleeve", 1800)
    pp.shade_from(ob, f)
    q.flat(ob, "cloth")
    ribbed_cuff(q, wrist, way)
    root = dcm.group("Hand")
    mat = bpy.data.materials.new("M_Hand")
    mat["atlas"] = os.path.join(sf.ART, "Textures", "T_St_P_%s.png" % key)
    obs = q.pieces["Body"]
    one = sf.weld("Waving", obs, mat)
    one.parent = root
    return root


def selfie_phone(look, key):
    """The arm that holds the phone up to the mirror: its back with the lenses, the fingers across it."""
    q = sf.Person(key)
    W, H = look.size
    f_px = (H / 2) / math.tan(math.radians(look.fov) / 2)

    def at(u, v, y):
        """The point at depth y that lands on (u, v) of the picture, given in parts of its width and height."""
        d = y - look.eye[1]
        return vec(look.eye[0] + (u - 0.5) * W * d / f_px, y, look.eye[2] - (v - 0.5) * H * d / f_px)
    near = float(look.world((0, -0.09, 0.05))[1]) - 0.11
    mid = at(0.772, 0.645, near)
    tipped = turn("y", -7)
    body_ = Field(mid - 0.11, mid + 0.11, 0.0015)
    body_.add(brick(mid, (0.072, 0.012, 0.146), 0.0055, tipped))
    ob = body_.object("Phone", 700)
    pp.shade_from(ob, body_)
    q.flat(ob, "trim")

    def on_back(x, z, lift=0.0):
        return mid + np.array(Matrix.Rotation(math.radians(-7), 3, 'Y') @ Vector((x, -0.0062 - lift, z)))
    blob(q, on_back(-0.015, 0.047), (0.0165, 0.003, 0.0215), "button")
    for z in (0.057, 0.037):
        blob(q, on_back(-0.015, z, 0.003), (0.0078, 0.0025, 0.0078), "trim")
        blob(q, on_back(-0.013, z + 0.002, 0.0052), (0.0022, 0.001, 0.0022), "metal")
    wrist = mid + vec(0.082, -0.017, -0.066)
    elbow = at(0.95, 1.16, near + 0.05)
    fingers = unit((-0.95, 0.0, 0.31))
    sf.give_hand(q, wrist, fingers, (0.0, 1.0, 0.0), "r", elbow, scale=0.92, slim=0.95, curl=(22, 48, 36), fan=2,
                 thumb=((-0.10, 0.12, 0.99), (-0.30, 0.20, 0.93), (-0.45, 0.30, 0.84)), triangles=2600, voxel=0.0012)
    way = unit(wrist - elbow)
    shoulder = np.array(look.head.parent.matrix_world @ Vector((0.165, 0.012, C - 0.112)))
    s = Field(np.minimum(np.minimum(elbow, wrist), shoulder) - 0.09, np.maximum(np.maximum(elbow, wrist), shoulder) + 0.09, 0.003)
    s.add(tube([shoulder, elbow, wrist - way * 0.012], [0.064, 0.050, 0.031], 0.02))
    s.keep(half(wrist - way * 0.018, way), 0.002)
    ob = s.object("Sleeve", 2600)
    pp.shade_from(ob, s)
    q.flat(ob, "cloth")
    ribbed_cuff(q, wrist, way)
    root = dcm.group("Phone")
    mat = bpy.data.materials.new("M_Phone")
    mat["atlas"] = os.path.join(sf.ART, "Textures", "T_St_P_%s.png" % key)
    one = sf.weld("Holding", q.pieces["Body"] + q.pieces["Hair"], mat)
    one.parent = root
    return root


def clear(root):
    for o in list(root.children_recursive) + [root]:
        bpy.data.objects.remove(o)


def run(work, job):
    global LOW, CALM, SUN
    SUN = unit(job.get("sun", LAMP))
    LOW = job.get("low", 0.0)
    CALM = bool(job.get("video"))
    dcm.reset()
    cut = os.path.join(work, "cut")
    os.makedirs(cut, exist_ok=True)
    name, key = job["name"], job["who"]
    size = tuple(job["size"])
    if key == "pt_unknown":
        key = "pt_minjun"
    p, root, spec = sitting(key, dict(free=1) if job.get("selfie") else None)
    yaw = job.get("yaw") or spec.get("yaw", (0, 0))
    scale = (spec["head"].get("size", 1.0) if key in who.CAST else spec.get("head", 1.0))
    view = job["view"] * (1 + (scale - 1) * 0.45)
    look = Look(p, root, size, view, job["at"], yaw, job.get("tilt", 0.0), job.get("far", 1.5), job.get("shift", 0.0))
    radius = job.get("ink", 4)
    rim = None
    if job.get("rim"):
        rim = (job["rim"][:3], job["rim"][3:6], job["rim"][6])
    look.sleek = key in who.CAST and who.CAST[key]["hair"][0] == "long"
    info = {}
    if job.get("video"):
        s = look.shot(True)
        for suffix, frame in (("", 0), ("_blink", 1), ("_talk", 2), ("_talk2", 3)):
            write(os.path.join(cut, name + suffix + ".png"), s.cut(frame, radius, rim))
        tall = p.stretch[1]
        info = dict(chin=look.pixel((0, -0.075, 0.0)), brow=look.pixel((0, -0.090, 0.128 * tall)), left=look.pixel((-0.064, -0.060, 0.090 * tall)),
                    right=look.pixel((0.064, -0.060, 0.090 * tall)), eye=look.pixel((0, -0.090, 0.102 * tall)))
        own = job.get("hand", {})
        for i, (x, lean) in enumerate(((-0.066, -13), (0.0, 0), (0.066, 13)), 1):
            hand = raised_hand(look, x, lean, **own)
            s = look.shot(True)
            write(os.path.join(cut, "%s_wave%d.png" % (name, i)), s.cut(0, radius, rim))
            clear(hand)
    else:
        if job.get("selfie"):
            selfie_phone(look, key)
        write(os.path.join(cut, name + ".png"), look.shot().cut(job.get("frame", 0), radius, rim))
        info = dict(chin=look.pixel((0, -0.075, 0.0)), top=look.pixel((0, -0.050, 0.235 * p.size * getattr(p, "stretch", (1, 1))[1])))
    with open(os.path.join(cut, name + ".json"), "w") as f:
        json.dump(info, f)
    print("SAT", name, flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    work = argv[0]
    jobs = json.load(open(os.path.join(work, "jobs.json")))
    sf.ART = work
    for job in jobs:
        if len(argv) == 1 or job["name"] in argv[1:]:
            run(work, job)


if __name__ == "__main__":
    main()
