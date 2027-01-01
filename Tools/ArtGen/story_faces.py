"""Draws the pictures the Story's people wear (T_St_P_<key>.png): their faces, strands of hair, their clothes and flat
colours, laid out by story_cast.py. The lines are drawn like the game's ink lines, so a face belongs to its room.

    python3 Tools/ArtGen/story_faces.py [key ...]

Faces are drawn in millimetres: x to the viewer's right, y up from the tip of the chin.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import story_cast as cast

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "_Game", "Art", "Story", "Textures")
SS = 4
# The picture is put together FINE times as large as story_cast.py lays it out and saved PIXELS square: a power of two,
# because Unity leaves any other size with mipmaps uncompressed (12 MB of memory a person instead of 5, in a browser 3).
FINE = 2
PIXELS = 2048
INK = (38, 30, 38)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def curve(points, n=40):
    """A smooth line through points."""
    p = [tuple(map(float, q)) for q in points]
    if len(p) == 2:
        return [tuple(a + (b - a) * i / (n - 1) for a, b in zip(*p)) for i in range(n)]
    p = [tuple(2 * a - b for a, b in zip(p[0], p[1]))] + p + [tuple(2 * a - b for a, b in zip(p[-1], p[-2]))]
    out = []
    last = len(p) - 3
    for k in range(n):
        s = last * k / (n - 1)
        i = min(int(s), last - 1)
        t = s - i
        a, b, c, d = p[i:i + 4]
        out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return out


class Sheet:
    """A piece of the picture with its own measure: `window` (left, bottom, width, height) fills `px` pixels."""

    def __init__(self, px, window, ground):
        self.px, self.window = px, window
        self.img = Image.new("RGB", (px[0] * SS, px[1] * SS), ground)
        self.d = ImageDraw.Draw(self.img)
        self.k = px[0] * SS / window[2]

    def at(self, p):
        return (p[0] - self.window[0]) * self.k, self.img.height - (p[1] - self.window[1]) * self.k

    def shape(self, points, colour, smooth=True, alpha=1.0, blur=0.0):
        pts = curve(points + points[:1], 90) if smooth else points
        self._put(lambda d: d.polygon([self.at(p) for p in pts], fill=colour if alpha >= 1 and blur <= 0 else 255), colour, alpha, blur)

    def dot(self, c, r, colour, ry=None, alpha=1.0, blur=0.0):
        ry = ry or r
        x, y = self.at(c)
        box = [x - r * self.k, y - ry * self.k, x + r * self.k, y + ry * self.k]
        self._put(lambda d: d.ellipse(box, fill=colour if alpha >= 1 and blur <= 0 else 255), colour, alpha, blur)

    def line(self, points, width, colour=INK, taper=(0.15, 0.15), alpha=1.0, n=60):
        """A pen stroke: `width` thick (or a list of widths along it), thin where it starts and ends."""
        pts = curve(points, n)
        left, right = [], []
        for i, p in enumerate(pts):
            t = i / (n - 1)
            if isinstance(width, (list, tuple)):
                s = t * (len(width) - 1)
                j = min(int(s), len(width) - 2)
                w = width[j] + (width[j + 1] - width[j]) * (s - j)
            else:
                w = width * min(1, (t / taper[0]) ** 0.6 if taper[0] and t < taper[0] else 1, ((1 - t) / taper[1]) ** 0.6 if taper[1] and t > 1 - taper[1] else 1)
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy) or 1
            left.append((p[0] - dy / l * w / 2, p[1] + dx / l * w / 2))
            right.append((p[0] + dy / l * w / 2, p[1] - dx / l * w / 2))
        poly = [self.at(q) for q in left + right[::-1]]
        self._put(lambda d: d.polygon(poly, fill=colour if alpha >= 1 else 255), colour, alpha, 0)

    def _put(self, draw, colour, alpha, blur):
        if alpha >= 1 and blur <= 0:
            draw(self.d)
            return
        mask = Image.new("L", self.img.size, 0)
        draw(ImageDraw.Draw(mask))
        if blur:
            mask = mask.filter(ImageFilter.GaussianBlur(blur * self.k))
        if alpha < 1:
            mask = mask.point(lambda v: int(v * alpha))
        self.img.paste(Image.new("RGB", self.img.size, colour), (0, 0), mask)
        self.d = ImageDraw.Draw(self.img)

    def done(self):
        return self.img.resize((self.px[0] * FINE, self.px[1] * FINE), Image.LANCZOS)


# ---------------------------------------------------------------- faces

FACE = dict(
    eye=(31.0, 103.5), eye_w=29.0, eye_h=11.0, tilt=2.6, iris=6.3, iris_colour="35261F", lash=2.5, fold=0.0, lid=0.0,
    brow_y=121.5, brow_w=(3.8, 4.6, 3.2, 1.0), brow_arch=3.4, brow_in=14.0, brow_out=50.0, brow_tilt=0.0, brow_colour=None,
    nose_y=73.5, nose_w=7.0, mouth_y=48.5, mouth_w=17.0, smile=1.6, lip=None, blush=0.22, age=0, stubble=0.0, moustache=None, worry=0.0, frown=0.0,
    tired=0.0, spots=0.0, brow_skew=0.0, gaze=0.0)


def face(key, frame):
    """One of the four faces: 0 still, 1 eyes shut, 2 and 3 talking."""
    look = cast.CAST[key]
    f = {**FACE, **look.get("face", {})}
    skin = rgb(look["colours"]["skin"])
    hair = rgb(look["colours"]["hair"])
    deep = mix(skin, (150, 70, 50), 0.42)
    line = mix(skin, (70, 30, 32), 0.74)
    s = Sheet((cast.TILE, cast.TILE), (-cast.FACE_METRES * 500, cast.FACE_LOW * 1000, cast.FACE_METRES * 1000, cast.FACE_METRES * 1000), skin)

    if f["blush"]:
        for sd in (-1, 1):
            s.dot((sd * 41, 77), 13, mix(skin, (226, 110, 90), 0.5), 8, alpha=f["blush"], blur=4)

    # Under the brow and beside the nose a little deeper.
    for sd in (-1, 1):
        ex, ey = f["eye"]
        s.shape([(sd * (ex - 17), ey + 4), (sd * (ex - 12), ey + 11), (sd * ex, ey + 13.5), (sd * (ex + 13), ey + 11), (sd * (ex + 16), ey + 4), (sd * ex, ey + 6)],
                mix(skin, deep, 0.35), alpha=0.55, blur=1.2)

    if f["tired"]:
        # Nights without sleep: a bruise-coloured half moon under each eye, and the line under it.
        ex, ey = f["eye"]
        for sd in (-1, 1):
            s.shape([(sd * (ex - 14), ey - 5), (sd * ex, ey - 8), (sd * (ex + 14), ey - 4), (sd * (ex + 9), ey - 12), (sd * (ex - 2), ey - 14.5), (sd * (ex - 11), ey - 11)],
                    mix(skin, (130, 86, 120), 0.55), alpha=0.42 * f["tired"], blur=1.3)
            s.line([(sd * (ex - 11), ey - 11), (sd * (ex - 1), ey - 13.6), (sd * (ex + 10), ey - 10.5)], 0.9, line, alpha=0.40 * f["tired"])
    if f["spots"]:
        r = random.Random(key)
        for cx, cy, n in ((-40, 72, 7), (41, 70, 6), (8, 30, 3), (-16, 137, 3)):
            for _ in range(n):
                p = (cx + r.uniform(-9, 9), cy + r.uniform(-7, 7))
                s.dot(p, r.uniform(1.0, 1.8), (200, 96, 86), alpha=0.55 * f["spots"], blur=0.3)

    for sd in (-1, 1):
        eye(s, f, sd, skin, hair, line, shut=frame == 1)
        brow(s, f, sd, hair)
        if f.get("tears") and frame != 1:
            # Close to tears: water standing along the lower lid.
            ex, ey = f["eye"]
            s.line([(sd * (ex - 9), ey - 5.4), (sd * (ex + 1), ey - 6.4), (sd * (ex + 11), ey - 4.6)], 1.8, (226, 240, 250), alpha=0.9 * f["tears"])
            s.dot((sd * (ex + 9), ey - 6.2), 1.7, (238, 248, 255), alpha=f["tears"])
        if f["frown"]:
            # Between the brows, and over their raised inner ends.
            y = f["brow_y"]
            s.line([(sd * 3.6, y - 5.5), (sd * 4.6, y - 0.5), (sd * 4.0, y + 4.5)], 1.3, line, alpha=0.75 * f["frown"])
            s.line([(sd * 5.0, y + f["worry"] + 6.5), (sd * 13.0, y + f["worry"] + 7.6), (sd * 22.0, y + f["worry"] + 5.4)], 1.0, line, alpha=0.5 * f["frown"])

    # Nose: the shadow under the tip and one side of the bridge.
    ny, nw = f["nose_y"], f["nose_w"]
    s.shape([(-nw, ny + 0.6), (-nw * 0.4, ny - 0.4), (0, ny - 2.4), (nw * 0.4, ny - 0.4), (nw, ny + 0.6), (nw * 0.5, ny - 4.6), (0, ny - 6.4), (-nw * 0.5, ny - 4.6)], deep, alpha=0.55)
    s.line([(-nw - 0.6, ny + 1.6), (-nw * 0.55, ny - 0.8), (-nw * 0.1, ny - 1.8)], 1.3, line, alpha=0.9)
    s.line([(nw + 0.6, ny + 1.6), (nw * 0.55, ny - 0.8), (nw * 0.1, ny - 1.8)], 1.3, line, alpha=0.9)
    s.line([(nw * 0.95, ny + 26), (nw * 0.70, ny + 17), (nw * 0.95, ny + 8)], 1.0, line, alpha=0.38)

    if f["stubble"]:
        # A day or two without a razor: a grey-blue shade over jaw and lip, and short ticks in it.
        ny, my = f["nose_y"], f["mouth_y"]
        shade = mix(skin, (96, 86, 92), 0.6)
        s.shape([(-52, 46), (-34, 40), (-20, my - 9), (0, my - 12), (20, my - 9), (34, 40), (52, 46), (38, 14), (16, 1), (-16, 1), (-38, 14)], shade, alpha=0.30 * f["stubble"], blur=4)
        s.shape([(-22, my + 3), (-10, ny - 8), (0, ny - 9), (10, ny - 8), (22, my + 3), (0, my + 7)], shade, alpha=0.26 * f["stubble"], blur=2.5)
        r = random.Random(key)
        for _ in range(int(230 * f["stubble"])):
            x, y = r.uniform(-44, 44), r.uniform(5, ny - 8)
            if (abs(x) < f["mouth_w"] + 4 and abs(y - my) < 8) or (y > my + 7 and abs(x) > 24) or y < abs(x) * 0.6 - 6:
                continue
            s.line([(x, y), (x + r.uniform(-0.5, 0.5), y - r.uniform(1.0, 2.0))], 0.8, line, alpha=0.38)
    mouth(s, f, frame, skin, deep, line)
    if f["moustache"]:
        moustache(s, f)
    if f["age"]:
        years(s, f, line, deep)
    return s.done()


def eye(s, f, sd, skin, hair, line, shut):
    ex, ey = f["eye"]
    w, h, tilt = f["eye_w"], f["eye_h"] * (1 - f["lid"]), f["tilt"]
    lash = mix(INK, hair, 0.25)
    inner, outer = (ex - w / 2, ey - 2.6), (ex + w / 2, ey - 2.6 + tilt)
    def m(p):
        return (sd * p[0], p[1])
    if shut:
        s.line([m(inner), m((ex - w * 0.2, ey - 6.0)), m((ex + w * 0.2, ey - 5.8)), m(outer)], [1.0, f["lash"], f["lash"] * 1.05, 0.9], lash)
        s.line([m((ex - w * 0.3, ey + 3.0)), m((ex, ey + 4.4)), m((ex + w * 0.36, ey + 3.4))], 0.9, line, alpha=0.5)
        return
    top = [inner, (ex - w * 0.30, ey + h * 0.44), (ex + w * 0.04, ey + h * 0.62), (ex + w * 0.33, ey + h * 0.46), outer]
    low = [outer, (ex + w * 0.24, ey - h * 0.46), (ex - w * 0.06, ey - h * 0.52), (ex - w * 0.32, ey - h * 0.42), inner]
    upper, lower = curve(top, 40), curve(low, 40)
    outline = [m(p) for p in upper + lower]
    # The white, with the lid's shadow on it, and the iris, all inside the opening.
    mask = Image.new("L", s.img.size, 0)
    ImageDraw.Draw(mask).polygon([s.at(p) for p in outline], fill=255)
    inside = Sheet(s.px, s.window, (246, 240, 232))
    ix, iy, r = ex + 0.2, ey + 0.2 - f["gaze"], f["iris"]
    iris = rgb(f["iris_colour"])
    inside.dot(m((ix, iy)), r, mix(iris, (0, 0, 0), 0.35))
    inside.dot(m((ix, iy - r * 0.12)), r * 0.80, iris)
    inside.dot(m((ix, iy - r * 0.42)), r * 0.52, mix(iris, (190, 130, 90), 0.42), r * 0.40, alpha=0.8, blur=0.5)
    inside.dot(m((ix, iy)), r * 0.44, (18, 13, 15))
    inside.shape([m(p) for p in [(inner[0] - 2, inner[1] + 14)] + [(p[0], p[1] - h * 0.20) for p in upper[::6]] + [(outer[0] + 2, outer[1] + 14)]], (120, 92, 92), smooth=False, alpha=0.38)
    # The same light in both eyes: from the viewer's left.
    inside.dot((sd * ix - r * 0.36, iy + r * 0.38), r * 0.27, (255, 253, 248))
    inside.dot((sd * ix + r * 0.34, iy - r * 0.40), r * 0.13, (255, 246, 234), alpha=0.8)
    s.img.paste(inside.img, (0, 0), mask)
    s.d = ImageDraw.Draw(s.img)
    s.line([m(p) for p in low[1:]], 1.0, line, alpha=0.55)
    t = f["lash"]
    s.line([m((inner[0] - 0.8, inner[1] - 0.6))] + [m(p) for p in top[1:4]] + [m((outer[0] + 1.6, outer[1] + 0.9))], [t * 0.45, t * 0.95, t * 1.05, t * 1.15, t * 0.35], lash)
    if f["fold"]:
        up = f["fold"]
        s.line([m((ex - w * 0.34, ey + h * 0.44 + up * 0.8)), m((ex + w * 0.04, ey + h * 0.62 + up)), m((ex + w * 0.42, ey + h * 0.36 + up))], 1.0, line, alpha=0.75)


def brow(s, f, sd, hair):
    a, b, y = f["brow_in"], f["brow_out"], f["brow_y"]
    arch, tilt = f["brow_arch"], f["brow_tilt"]
    colour = rgb(f["brow_colour"]) if f["brow_colour"] else mix(hair, INK, 0.35)
    # Worry lifts the inner ends.
    up = f["worry"]
    y += f["brow_skew"] * (1 if sd > 0 else -0.4)
    pts = [(sd * a, y - 1.2 + tilt * -1.0 + up), (sd * (a + (b - a) * 0.36), y + arch * 0.72 + up * 0.35), (sd * (a + (b - a) * 0.68), y + arch + tilt * 0.6 - up * 0.2), (sd * b, y - 0.6 + tilt - up * 0.8)]
    s.line(pts, list(f["brow_w"]), colour)


def mouth(s, f, frame, skin, deep, line):
    y, w, smile = f["mouth_y"], f["mouth_w"], f["smile"]
    lip = rgb(f["lip"]) if f["lip"] else mix(skin, (190, 84, 78), 0.42)
    dark, teeth, tongue = (88, 32, 38), (246, 239, 228), (196, 92, 88)
    if frame in (0, 1):
        s.shape([(-w * 0.72, y + 0.3), (0, y - 0.9), (w * 0.72, y + 0.3), (w * 0.34, y - 4.6), (0, y - 5.4), (-w * 0.34, y - 4.6)], lip, alpha=0.45)
        s.shape([(-w * 0.72, y + 0.4), (-w * 0.2, y + 3.2), (0, y + 2.4), (w * 0.2, y + 3.2), (w * 0.72, y + 0.4), (0, y - 0.6)], lip, alpha=0.55)
        s.line([(-w, y + smile), (-w * 0.5, y + 0.1), (0, y - 0.5), (w * 0.5, y + 0.1), (w, y + smile)], [0.9, 1.7, 1.5, 1.7, 0.9], mix(line, INK, 0.45))
        s.line([(-w * 0.30, y - 8.0), (0, y - 8.9), (w * 0.30, y - 8.0)], 1.0, deep, alpha=0.7)
        return
    wide, tall = ((0.74, 7.5) if frame == 2 else (0.90, 12.5))
    x, top, low = w * wide, y + 2.2, y + 2.2 - tall
    outline = [(-x, y + 1.0 + smile * 0.4), (-x * 0.5, top + 0.3), (0, top - 0.5), (x * 0.5, top + 0.3), (x, y + 1.0 + smile * 0.4), (x * 0.62, low + tall * 0.18), (0, low), (-x * 0.62, low + tall * 0.18)]
    s.shape([(px * 1.10, py + (1.7 if py > y - 1 else -2.2)) for px, py in outline], lip, alpha=0.6)
    s.shape(outline, dark)
    mask = Image.new("L", s.img.size, 0)
    ImageDraw.Draw(mask).polygon([s.at(p) for p in curve(outline + outline[:1], 90)], fill=255)
    inside = Sheet(s.px, s.window, dark)
    inside.dot((0, low + tall * 0.05), x * 0.62, tongue, tall * 0.34)
    inside.shape([(-x, top + 3), (-x * 0.8, top - tall * 0.24), (0, top - tall * 0.30), (x * 0.8, top - tall * 0.24), (x, top + 3)], teeth, smooth=False)
    s.img.paste(inside.img, (0, 0), mask)
    s.d = ImageDraw.Draw(s.img)
    s.line(outline[:5], [0.9, 1.6, 1.4, 1.6, 0.9], mix(line, INK, 0.5))
    s.line(outline[4:] + outline[:1], [0.8, 1.2, 1.3, 1.2, 0.8], line)
    s.line([(-w * 0.26, low - 4.4), (0, low - 5.2), (w * 0.26, low - 4.4)], 1.0, deep, alpha=0.6)


def moustache(s, f):
    c = rgb(f["moustache"])
    y = f["mouth_y"]
    for sd in (-1, 1):
        s.shape([(sd * 0.6, y + 14.5), (sd * 9, y + 13.6), (sd * 18, y + 7.5), (sd * 22, y + 1.0), (sd * 13, y + 4.2), (sd * 0.6, y + 6.2)], c)
        for i in range(6):
            x = 2.5 + i * 3.0
            s.line([(sd * x, y + 13.5 - i * 1.2), (sd * (x + 2.6), y + 6.0 - i * 0.7)], 0.8, mix(c, INK, 0.45), alpha=0.7)


def years(s, f, line, deep):
    """Lines of age: beside the nose and mouth, under the eyes, at their corners, on the forehead."""
    a = f["age"]
    ex, ey = f["eye"]
    y = f["mouth_y"]
    for sd in (-1, 1):
        s.line([(sd * 11.5, f["nose_y"] + 3), (sd * 19, y + 16), (sd * 23.5, y + 4)], 1.3, line, alpha=0.30 + 0.35 * a)
        s.line([(sd * (ex - 12), ey - 11.5), (sd * (ex - 2), ey - 14.0), (sd * (ex + 9), ey - 12.0)], 1.1, line, alpha=0.25 + 0.35 * a)
        for i, dy in enumerate((3.2, 0.0, -3.2)):
            if a > 0.4:
                s.line([(sd * (ex + 19), ey + dy * 0.6), (sd * (ex + 25), ey + dy * 1.5)], 0.9, line, alpha=0.5 * a)
    if a > 0.6:
        for k, yy in enumerate((141, 148.5)):
            s.line([(-24 + k * 5, yy), (0, yy + 1.6), (24 - k * 5, yy)], 1.0, line, alpha=0.4 * a)


# ---------------------------------------------------------------- hair and clothes

def strands(key):
    """Four locks of hair side by side, root at the top: darker at both ends, a few pen lines, a band of light."""
    look = cast.CAST[key]
    x0, y0, w, h = cast.STRANDS
    img = Image.new("RGB", (w * 2, h * 2))
    d = ImageDraw.Draw(img)
    each = w * 2 // cast.STRAND_COUNT
    for i in range(cast.STRAND_COUNT):
        hair = rgb(look["colours"][look["hairs"][i] if "hairs" in look else "hair"])
        light = mix(hair, (255, 214, 170), look.get("shine", 0.16))
        dark = mix(hair, (10, 6, 14), 0.38)
        d.rectangle([i * each, 0, (i + 1) * each, h * 2], fill=hair)
        r = random.Random("%s%d" % (look.get("like", key), i))
        left = i * each
        for y in range(h * 2):
            t = y / (h * 2)
            k = max(0, 1 - t / 0.16) * 0.45 + max(0, (t - 0.72) / 0.28) * 0.35
            if k:
                d.line([(left, y), (left + each, y)], fill=mix(hair, dark, k))
        # The light lies across each lock in a jagged band.
        teeth = 5
        up = [(left + each * j / (teeth * 2), (0.27 + (0.05 if j % 2 else 0) + r.uniform(-0.02, 0.02)) * h * 2) for j in range(teeth * 2 + 1)]
        down = [(left + each * j / (teeth * 2), (0.40 + (0.06 if j % 2 else -0.01) + r.uniform(-0.03, 0.03)) * h * 2) for j in range(teeth * 2 + 1)]
        d.polygon(up + down[::-1], fill=light)
        for j in range(3):
            x = left + each * (0.24 + 0.26 * j + r.uniform(-0.05, 0.05))
            a, b = r.uniform(0.02, 0.2), r.uniform(0.7, 0.96)
            pts = [(x + math.sin(k / 3.0 + j) * each * 0.03, (a + (b - a) * k / 12) * h * 2) for k in range(13)]
            d.line(pts, fill=dark, width=3)
    return img.resize((w * FINE, h * FINE), Image.LANCZOS)


def garment(key, name, colours):
    g = cast.CAST[key]["clothes"][name]
    x0, z0, w, h = g["window"]
    s = Sheet((g["px"][2], g["px"][3]), (x0 * 1000, z0 * 1000, w * 1000, h * 1000), colours[g["colour"]])
    draw = GARMENTS.get((key, name))
    if draw:
        draw(s, colours)
    return s.done()


def siwoo_shirt(s, c):
    shade = mix(c["shirt"], (120, 110, 130), 0.32)
    soft = mix(c["shirt"], (120, 110, 130), 0.16)
    # The front closing, its buttons, the chest pocket with the school's badge.
    for x in (-15, 15):
        s.line([(x, 1440), (x, 1200), (x, 985)], 1.5, shade, taper=(0.02, 0.02))
    for z in (1335, 1240, 1145, 1050):
        s.dot((0, z), 4.6, mix(c["shirt"], INK, 0.75))
        s.dot((0, z), 3.4, (250, 247, 238))
    s.shape([(52, 1322), (104, 1322), (104, 1262), (78, 1250), (52, 1262)], INK, smooth=False)
    s.shape([(53.6, 1320.4), (102.4, 1320.4), (102.4, 1263), (78, 1251.8), (53.6, 1263)], c["shirt"], smooth=False)
    s.line([(52, 1310), (104, 1310)], 1.2, shade, taper=(0, 0))
    s.shape([(70, 1300), (86, 1300), (86, 1286), (78, 1277), (70, 1286)], INK, smooth=False)
    s.shape([(71.5, 1298.5), (84.5, 1298.5), (84.5, 1286.8), (78, 1279.2), (71.5, 1286.8)], c["badge"], smooth=False)
    # Folds: from the armpits, and where it is tucked in.
    for sd in (-1, 1):
        s.line([(sd * 158, 1322), (sd * 138, 1306), (sd * 118, 1299)], 2.4, INK, taper=(0.1, 0.9), alpha=0.85)
        s.line([(sd * 156, 1300), (sd * 136, 1278), (sd * 122, 1266)], 2.0, INK, taper=(0.1, 0.9), alpha=0.75)
        s.shape([(sd * 160, 1310), (sd * 136, 1290), (sd * 122, 1262), (sd * 138, 1272), (sd * 160, 1286)], soft)
        s.line([(sd * 60, 990), (sd * 66, 1020), (sd * 60, 1058)], 2.0, INK, taper=(0.05, 0.9), alpha=0.8)
        s.line([(sd * 100, 990), (sd * 112, 1026), (sd * 122, 1050)], 2.0, INK, taper=(0.05, 0.9), alpha=0.8)
        s.line([(sd * 34, 990), (sd * 36, 1010), (sd * 32, 1030)], 1.6, INK, taper=(0.05, 0.9), alpha=0.7)


def ribs(s, x0, x1, low, high, step, colour, width=1.3, alpha=0.8):
    """A ribbed edge: short upright lines and the seam above them."""
    x = x0
    while x <= x1:
        s.line([(x, low), (x, (low + high) / 2), (x, high)], width, colour, taper=(0, 0), alpha=alpha)
        x += step


def mom_cardigan(s, c):
    knit = mix(c["cardigan"], INK, 0.30)
    seam = mix(c["cardigan"], INK, 0.62)
    # Its hem is ribbed, and it has two pockets sewn on.
    ribs(s, -200, 200, 740, 797, 11, knit)
    s.line([(-210, 798), (0, 798), (210, 798)], 1.6, seam, taper=(0, 0))
    for sd in (-1, 1):
        s.line([(sd * 62, 905), (sd * 62, 860), (sd * 66, 822)], 1.8, seam, taper=(0, 0.02))
        s.line([(sd * 66, 822), (sd * 100, 818), (sd * 136, 822)], 1.8, seam, taper=(0.02, 0.02))
        s.line([(sd * 136, 822), (sd * 140, 860), (sd * 140, 905)], 1.8, seam, taper=(0.02, 0))
        s.shape([(sd * 60, 906), (sd * 142, 906), (sd * 142, 889), (sd * 60, 889)], mix(c["cardigan"], INK, 0.10), smooth=False)
        s.line([(sd * 60, 906), (sd * 100, 906), (sd * 142, 906)], 2.0, seam, taper=(0, 0))
        s.line([(sd * 60, 889), (sd * 100, 889), (sd * 142, 889)], 1.4, seam, taper=(0, 0))
        lo, hi = sorted((sd * 65, sd * 139))
        ribs(s, lo, hi, 890, 905, 8, knit, 1.1)
        # The seam where the sleeve is sewn in, and folds under the arm.
        s.line([(sd * 138, 1282), (sd * 128, 1240), (sd * 132, 1196)], 1.6, seam, taper=(0.05, 0.4), alpha=0.8)
        s.line([(sd * 142, 1168), (sd * 122, 1146), (sd * 108, 1138)], 2.0, INK, taper=(0.1, 0.9), alpha=0.65)
        s.line([(sd * 146, 1142), (sd * 124, 1112), (sd * 112, 1100)], 1.7, INK, taper=(0.1, 0.9), alpha=0.5)
        s.line([(sd * 96, 960), (sd * 104, 1000), (sd * 98, 1040)], 1.6, INK, taper=(0.1, 0.9), alpha=0.45)


def mom_blouse(s, c):
    shade = mix(c["blouse"], (120, 104, 110), 0.40)
    for x in (-11, 11):
        s.line([(x, 1320), (x, 1130), (x, 935)], 1.3, shade, taper=(0, 0))
    for z in range(960, 1290, 54):
        s.dot((0, z), 4.4, mix(c["blouse"], INK, 0.7))
        s.dot((0, z), 3.2, (250, 246, 236))
    for sd in (-1, 1):
        # Pleats beside the closing.
        s.line([(sd * 24, 1270), (sd * 24, 1200), (sd * 25, 1130)], 1.1, shade, taper=(0, 0.6), alpha=0.8)
        s.line([(sd * 34, 1250), (sd * 34, 1190), (sd * 35, 1130)], 1.1, shade, taper=(0, 0.6), alpha=0.8)


def oh_jacket(s, c):
    seam = mix(c["jacket"], INK, 0.55)
    soft = mix(c["jacket"], INK, 0.20)
    # The zip, half hidden by its flap, with its pull hanging at the collar.
    s.line([(-9, 1350), (-9, 1110), (-9, 866)], 1.6, seam, taper=(0, 0))
    s.line([(10, 1350), (10, 1110), (10, 866)], 2.2, INK, taper=(0, 0), alpha=0.85)
    s.line([(5.5, 1350), (5.5, 1110), (5.5, 866)], 1.0, seam, taper=(0, 0), alpha=0.7)
    s.shape([(-3.6, 1316), (3.6, 1316), (3.0, 1292), (-3.0, 1292)], INK, smooth=False)
    s.shape([(-2.2, 1314), (2.2, 1314), (1.7, 1294), (-1.7, 1294)], c["zip"], smooth=False)
    # Double stitching along the hem and beside the sleeves.
    ribs(s, -230, 230, 860, 902, 12, soft, 1.4, 0.9)
    for z in (903, 909):
        s.line([(-240, z), (0, z), (240, z)], 1.4, seam, taper=(0, 0), alpha=0.9)
    for sd in (-1, 1):
        s.line([(sd * 170, 1404), (sd * 152, 1340), (sd * 160, 1282)], 1.7, seam, taper=(0.02, 0.3), alpha=0.9)
        s.line([(sd * 164, 1262), (sd * 142, 1236), (sd * 126, 1226)], 2.4, INK, taper=(0.1, 0.9), alpha=0.7)
        s.line([(sd * 166, 1150), (sd * 140, 1118), (sd * 118, 1106)], 2.2, INK, taper=(0.1, 0.9), alpha=0.6)
        s.line([(sd * 150, 925), (sd * 136, 966), (sd * 142, 1010)], 2.2, INK, taper=(0.05, 0.9), alpha=0.65)
        s.line([(sd * 96, 918), (sd * 90, 946), (sd * 96, 980)], 1.9, INK, taper=(0.05, 0.9), alpha=0.55)


def taemin_shirt(s, c):
    shade = mix(c["shirt"], (70, 76, 108), 0.42)
    soft = mix(c["shirt"], (90, 96, 130), 0.18)
    for x in (-14, 14):
        s.line([(x, 1500), (x, 1250), (x, 1000)], 1.5, shade, taper=(0, 0))
    for z in (1440, 1362, 1284, 1206, 1128, 1050):
        s.dot((0, z), 4.4, mix(c["shirt"], INK, 0.7))
        s.dot((0, z), 3.2, (246, 246, 244))
    # The pocket at his heart.
    s.line([(60, 1352), (60, 1310), (60, 1278)], 1.7, shade, taper=(0, 0))
    s.line([(60, 1278), (76, 1270), (88, 1264)], 1.7, shade, taper=(0, 0))
    s.line([(88, 1264), (100, 1270), (116, 1278)], 1.7, shade, taper=(0, 0))
    s.line([(116, 1278), (116, 1310), (116, 1352)], 1.7, shade, taper=(0, 0))
    s.line([(58, 1352), (88, 1352), (118, 1352)], 2.0, mix(c["shirt"], INK, 0.6), taper=(0, 0))
    s.line([(60, 1339), (88, 1339), (116, 1339)], 1.1, shade, taper=(0, 0))
    for sd in (-1, 1):
        s.line([(sd * 158, 1482), (sd * 143, 1420), (sd * 148, 1368)], 1.5, shade, taper=(0.02, 0.3))
        s.line([(sd * 158, 1392), (sd * 138, 1374), (sd * 116, 1366)], 2.2, INK, taper=(0.1, 0.9), alpha=0.75)
        s.line([(sd * 156, 1368), (sd * 138, 1344), (sd * 124, 1332)], 1.9, INK, taper=(0.1, 0.9), alpha=0.6)
        s.shape([(sd * 160, 1380), (sd * 136, 1360), (sd * 122, 1332), (sd * 138, 1342), (sd * 160, 1356)], soft)
        # Tucked in, so it folds over the belt.
        s.line([(sd * 50, 1016), (sd * 57, 1050), (sd * 50, 1092)], 2.0, INK, taper=(0.05, 0.9), alpha=0.75)
        s.line([(sd * 96, 1016), (sd * 108, 1054), (sd * 120, 1082)], 2.0, INK, taper=(0.05, 0.9), alpha=0.75)
        s.line([(sd * 30, 1016), (sd * 32, 1036), (sd * 28, 1056)], 1.6, INK, taper=(0.05, 0.9), alpha=0.6)
        s.line([(sd * 128, 1018), (sd * 140, 1066), (sd * 146, 1130)], 1.8, INK, taper=(0.05, 0.9), alpha=0.55)


def arin_sweater(s, c):
    knit = mix(c["sweater"], (96, 58, 40), 0.30)
    line = mix(c["sweater"], INK, 0.55)
    # Fine ribs, and two cables down the front.
    for i in range(-15, 16):
        x = i * 15.5
        if 24 < abs(x) < 72:
            continue
        s.line([(x, 345), (x, 560), (x, 800)], 1.3, knit, taper=(0, 0), alpha=0.75)
    for sd in (-1, 1):
        mid = sd * 48
        for side in (-1, 1):
            s.line([(mid + side * 19, 345), (mid + side * 19, 560), (mid + side * 19, 800)], 1.6, knit, taper=(0, 0))
        z = 350
        while z < 780:
            a = [(mid - 12, z), (mid - 10, z + 10), (mid + 10, z + 30), (mid + 12, z + 40)]
            s.line(a, 1.7, line, taper=(0.05, 0.05), alpha=0.75)
            s.line([(mid + 12, z), (mid + 11, z + 8), (mid + 5, z + 16)], 1.5, line, taper=(0.05, 0.3), alpha=0.7)
            s.line([(mid - 5, z + 24), (mid - 11, z + 32), (mid - 12, z + 40)], 1.5, line, taper=(0.3, 0.05), alpha=0.7)
            z += 40


def seams(s, lines, width, colour, alpha=1.0, taper=(0.02, 0.02)):
    for pts in lines:
        s.line(pts, width, colour, taper=taper, alpha=alpha)


def hayoung_coat(s, c):
    seam = mix(c["coat"], INK, 0.55)
    soft = mix(c["coat"], INK, 0.20)
    # The closing edge laps over to one side, stitched; big buttons; two slanted pockets.
    seams(s, [[(-4, 1215), (-16, 1100), (-16, 900), (-20, 590)]], 2.6, seam)
    seams(s, [[(4, 1200), (-6, 1100), (-6, 900), (-10, 590)]], 1.0, soft)
    for z in (1150, 1050, 950):
        s.dot((10, z), 11.5, mix(c["button"], INK, 0.5))
        s.dot((10, z), 9.0, c["button"])
        s.dot((7.5, z + 2.5), 2.2, mix(c["button"], (255, 230, 220), 0.45))
    for sd in (-1, 1):
        seams(s, [[(sd * 68, 955), (sd * 96, 900), (sd * 112, 848)]], 2.6, seam)
        seams(s, [[(sd * 80, 962), (sd * 108, 906), (sd * 124, 856)]], 1.0, soft)
        # The seam down from the shoulder, and folds where the cloth hangs.
        seams(s, [[(sd * 100, 1300), (sd * 80, 1180), (sd * 74, 1050), (sd * 84, 900), (sd * 104, 590)]], 1.2, soft)
        seams(s, [[(sd * 132, 1180), (sd * 108, 1152), (sd * 92, 1146)], [(sd * 122, 1090), (sd * 98, 1074), (sd * 80, 1076)]], 2.0, INK, 0.55, (0.1, 0.9))
        seams(s, [[(sd * 134, 640), (sd * 122, 720), (sd * 126, 800)], [(sd * 56, 596), (sd * 60, 660), (sd * 54, 730)]], 2.2, INK, 0.55, (0.05, 0.9))
    seams(s, [[(-240, 600), (0, 596), (240, 600)]], 1.6, seam)


def hayoung_hoodie(s, c):
    seam = mix(c["hoodie"], INK, 0.45)
    for sd in (-1, 1):
        seams(s, [[(sd * 26, 1352), (sd * 30, 1300), (sd * 27, 1236)]], 2.2, c["cord"])
        seams(s, [[(sd * 29, 1352), (sd * 33, 1300), (sd * 30, 1236)]], 0.9, seam)
        s.dot((sd * 27, 1232), 4.0, c["cord"], 7.0)
        seams(s, [[(sd * 46, 1330), (sd * 34, 1280), (sd * 40, 1200)]], 1.2, seam, 0.8, (0.1, 0.6))


def boy_jacket(s, c):
    seam = mix(c["jacket"], INK, 0.60)
    shade = mix(c["jacket"], INK, 0.22)
    light = mix(c["jacket"], (210, 225, 240), 0.16)
    # Quilted in bands: each seam puckers, with light above and shade below.
    for z in (1335, 1255, 1090, 1010, 948):
        s.shape([(-240, z + 13), (0, z + 9), (240, z + 13), (240, z + 3), (0, z - 1), (-240, z + 3)], light, alpha=0.55)
        s.shape([(-240, z - 2), (0, z - 6), (240, z - 2), (240, z - 14), (0, z - 18), (-240, z - 14)], shade)
        seams(s, [[(-240, z), (-120, z - 3), (0, z - 4), (120, z - 3), (240, z)]], 1.8, seam)
        for x in range(-200, 201, 50):
            seams(s, [[(x, z - 2), (x + 3, z - 12), (x + 1, z - 22)]], 1.1, seam, 0.6, (0.1, 0.8))
    # The reflective stripe across the chest, edged.
    s.shape([(-240, 1198), (240, 1198), (240, 1158), (-240, 1158)], c["stripe"], smooth=False)
    seams(s, [[(-240, 1199), (0, 1199), (240, 1199)], [(-240, 1157), (0, 1157), (240, 1157)]], 2.0, seam, taper=(0, 0))
    seams(s, [[(-240, 1178), (0, 1178), (240, 1178)]], 1.2, mix(c["stripe"], INK, 0.2), taper=(0, 0))
    # The zip, its flap.
    s.shape([(-9, 1460), (9, 1460), (9, 900), (-9, 900)], c["trim"], smooth=False)
    seams(s, [[(-9, 1460), (-9, 1180), (-9, 900)], [(9, 1460), (9, 1180), (9, 900)]], 1.6, seam, taper=(0, 0))
    s.shape([(-3.5, 1384), (3.5, 1384), (3.0, 1352), (-3.0, 1352)], c["buckle"], smooth=False)
    # Ribbed hem.
    ribs(s, -240, 240, 900, 934, 11, seam, 1.3, 0.8)
    seams(s, [[(-240, 935), (0, 935), (240, 935)]], 2.0, seam, taper=(0, 0))
    for sd in (-1, 1):
        seams(s, [[(sd * 62, 1120), (sd * 92, 1070), (sd * 104, 1020)]], 2.4, seam)


def momseat_coat(s, c):
    seam = mix(c["coat"], INK, 0.68)
    soft = mix(c["coat"], (240, 210, 235), 0.22)
    # Buttoned down the middle, the edge stitched; two flap pockets.
    seams(s, [[(10, 1215), (12, 1050), (12, 750)]], 2.6, seam)
    seams(s, [[(19, 1210), (21, 1050), (21, 750)]], 1.0, soft, 0.8)
    for z in (1138, 1058, 978, 898):
        for x in (-4,):
            s.dot((x, z), 10.0, mix(c["button"], INK, 0.5))
            s.dot((x, z), 8.0, c["button"])
            s.dot((x - 2.5, z + 2.5), 2.0, soft)
            seams(s, [[(x + 6, z), (x + 14, z + 1)]], 1.2, seam)
    for sd in (-1, 1):
        s.shape([(sd * 52, 918), (sd * 122, 924), (sd * 122, 904), (sd * 88, 896), (sd * 52, 898)], mix(c["coat"], INK, 0.12), smooth=False)
        seams(s, [[(sd * 52, 918), (sd * 87, 921), (sd * 122, 924)], [(sd * 52, 898), (sd * 88, 895), (sd * 122, 904)]], 2.0, seam)
        seams(s, [[(sd * 110, 1284), (sd * 90, 1200), (sd * 74, 1100), (sd * 78, 940)]], 1.4, soft, 0.6)
        seams(s, [[(sd * 136, 1190), (sd * 112, 1164), (sd * 92, 1158)], [(sd * 132, 1108), (sd * 108, 1086), (sd * 90, 1086)], [(sd * 100, 800), (sd * 60, 826), (sd * 22, 820)]], 2.0, INK, 0.55, (0.1, 0.9))


def arinseat_sweater(s, c):
    arin_sweater(s, c)


def seoseat_coat(s, c):
    seam = mix(c["coat"], INK, 0.6)
    soft = mix(c["coat"], (200, 214, 255), 0.16)
    # Closed by two buttons below the lapels, a welt pocket on each side.
    seams(s, [[(-4, 800), (-6, 640), (-6, 440)]], 2.2, seam)
    for z in (735, 650):
        s.dot((12, z), 10.0, INK)
        s.dot((12, z), 8.0, c["button"])
        s.dot((9.5, z + 2.5), 2.0, soft)
    for sd in (-1, 1):
        seams(s, [[(sd * 52, 652), (sd * 116, 660)]], 3.0, seam)
        seams(s, [[(sd * 148, 938), (sd * 136, 872), (sd * 146, 815)]], 1.6, seam, 0.8, (0.02, 0.3))
        seams(s, [[(sd * 96, 862), (sd * 80, 780), (sd * 74, 690), (sd * 80, 560)]], 1.2, soft, 0.6)
        seams(s, [[(sd * 140, 800), (sd * 116, 774), (sd * 96, 768)], [(sd * 132, 590), (sd * 104, 570), (sd * 78, 572)]], 2.0, INK, 0.5, (0.1, 0.9))


def ryu_coat(s, c):
    seam = mix(c["coat"], INK, 0.55)
    soft = mix(c["coat"], (255, 228, 190), 0.22)
    for sd in (-1, 1):
        # The yoke, two breast flaps, two big pockets below, the drawcord's channel at the waist.
        seams(s, [[(sd * 70, 1420), (sd * 130, 1392), (sd * 215, 1386)]], 2.4, seam)
        seams(s, [[(sd * 70, 1412), (sd * 130, 1384), (sd * 215, 1378)]], 0.9, soft, 0.8)
        for x0, x1, z, deep in ((88, 164, 1318, 34), (90, 200, 1000, 46)):
            s.shape([(sd * x0, z), (sd * x1, z + 5), (sd * x1, z - deep + 10), (sd * (x0 + x1) / 2, z - deep), (sd * x0, z - deep + 6)], mix(c["coat"], INK, 0.12), smooth=False)
            seams(s, [[(sd * x0, z), (sd * x1, z + 5)], [(sd * x0, z - deep + 6), (sd * (x0 + x1) / 2, z - deep), (sd * x1, z - deep + 10)],
                      [(sd * x0, z), (sd * x0, z - deep + 6)], [(sd * x1, z + 5), (sd * x1, z - deep + 10)]], 2.0, seam)
            s.dot((sd * (x0 + x1) / 2, z - deep + 13), 6.5, c["button"])
        seams(s, [[(sd * 92, 950), (sd * 96, 880), (sd * 94, 800)], [(sd * 196, 954), (sd * 200, 880), (sd * 196, 800)]], 1.4, seam, 0.8)
        seams(s, [[(sd * 60, 1114), (sd * 130, 1108), (sd * 230, 1116)], [(sd * 60, 1092), (sd * 130, 1086), (sd * 230, 1094)]], 1.5, seam, 0.85)
        seams(s, [[(sd * 190, 1260), (sd * 150, 1210), (sd * 128, 1200)], [(sd * 180, 1180), (sd * 140, 1140), (sd * 108, 1136)], [(sd * 90, 800), (sd * 76, 860), (sd * 82, 905)]], 2.4, INK, 0.5, (0.1, 0.9))


def ryu_sweater(s, c):
    dark = mix(c["sweater"], INK, 0.28)
    ribs(s, -110, 110, 1030, 1085, 9, dark, 1.6, 0.9)
    seams(s, [[(-110, 1087), (0, 1085), (110, 1087)]], 1.8, dark)
    ribs(s, -104, 104, 1095, 1470, 21, dark, 0.9, 0.35)
    seams(s, [[(-60, 1300), (-36, 1270), (-10, 1262)], [(62, 1220), (38, 1196), (14, 1190)]], 2.0, INK, 0.45, (0.1, 0.9))


def ryu_card(s, c):
    """The photo card of a police identity wallet: the word in both languages, a face, lines of nothing."""
    d, k = s.d, s.img.width / 78.0
    font = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "NanumGothic-ExtraBold.ttf")

    def box(x0, y0, x1, y1, colour):     # millimetres from the card's lower left
        d.rectangle([x0 * k, s.img.height - y1 * k, x1 * k, s.img.height - y0 * k], fill=colour)
    box(0, 38, 78, 55.4, c["emblem"])
    d.text((39 * k, s.img.height - 46.6 * k), "경찰 POLICE", font=ImageFont.truetype(font, int(10.6 * k)), fill=(250, 244, 226), anchor="mm")
    box(5, 4, 29, 34, (168, 184, 196))
    d.ellipse([11 * k, s.img.height - 30 * k, 23 * k, s.img.height - 16 * k], fill=c["skin"])
    d.pieslice([7.5 * k, s.img.height - 17 * k, 26.5 * k, s.img.height + 4 * k], 180, 360, fill=(52, 56, 72))
    d.pieslice([10 * k, s.img.height - 31.5 * k, 24 * k, s.img.height - 20 * k], 180, 360, fill=(74, 68, 66))
    for y, x1 in ((28, 70), (20, 62), (12, 72), (6, 52)):
        box(34, y, x1, y + 3.2, mix(c["card"], INK, 0.62))


def siwooout_coat(s, c):
    seam = mix(c["coat"], INK, 0.62)
    shade = mix(c["coat"], INK, 0.24)
    light = mix(c["coat"], (200, 214, 240), 0.14)
    # Padding sewn across in wide puffs.
    for z in (1185, 1045, 935, 830, 715, 620):
        s.shape([(-300, z + 14), (0, z + 10), (300, z + 14), (300, z + 3), (0, z - 1), (-300, z + 3)], light, alpha=0.6)
        s.shape([(-300, z - 2), (0, z - 6), (300, z - 2), (300, z - 16), (0, z - 20), (-300, z - 16)], shade)
        seams(s, [[(-300, z), (-140, z - 3), (0, z - 4), (140, z - 3), (300, z)]], 2.0, seam)
    # The zip under its flap, from the opening to the hem.
    s.shape([(-13, 1352), (13, 1352), (13, 560), (-13, 560)], c["trim"], smooth=False)
    seams(s, [[(-13, 1352), (-13, 950), (-13, 560)], [(13, 1352), (13, 950), (13, 560)]], 1.8, seam, taper=(0, 0))
    for z in (1300, 1150, 1000, 850, 700):
        s.dot((5, z), 5.0, c["zip"])
    for sd in (-1, 1):
        seams(s, [[(sd * 90, 985), (sd * 116, 920), (sd * 130, 870)]], 3.2, seam)
    # The school's name over his heart.
    family = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
    for text, x, z, size, width in (("한울고", 92, 1274, 38, 96), ("HANUL HIGH", 92, 1238, 18, 102)):
        font = ImageFont.truetype(family, int(size * s.k), index=14)
        wide = font.getlength(text)
        if wide > width * s.k:
            font = ImageFont.truetype(family, int(size * s.k * width * s.k / wide), index=14)
        s.d.text(s.at((x, z)), text, font=font, fill=c["cream"], anchor="mm", stroke_width=max(1, int(0.25 * s.k)), stroke_fill=c["cream"])
    seams(s, [[(46, 1222), (92, 1221), (138, 1222)]], 3.0, c["cream"], taper=(0, 0))


def lee_blouse(s, c):
    stem = (104, 134, 96)
    r = random.Random("lee")
    for j in range(17):
        for i in range(16):
            x, z = -310 + i * 41 + (20 if j % 2 else 0) + r.uniform(-6, 6), 670 + j * 41 + r.uniform(-6, 6)
            petal = (172, 82, 74) if (i + j) % 3 else (70, 108, 130)
            a = r.uniform(0, 6.28)
            s.line([(x + 8, z - 4), (x + 15, z - 9)], 4.5, stem, taper=(0.4, 0.6))
            for k in range(5):
                s.dot((x + 6.2 * math.cos(a + k * 1.257), z + 6.2 * math.sin(a + k * 1.257)), 4.6, petal)
            s.dot((x, z), 2.8, (232, 190, 90))


def lee_vest(s, c):
    stitch = mix(c["vest"], INK, 0.42)
    light = mix(c["vest"], (240, 214, 230), 0.18)
    # Quilted in diamonds.
    for k in range(-12, 24):
        z = 700 + k * 62
        for d in (1, -1):
            seams(s, [[(-210, z - d * 210), (0, z), (210, z + d * 210)]], 1.7, stitch, 0.85, (0, 0))
            seams(s, [[(-210, z - d * 210 + 5), (0, z + 5), (210, z + d * 210 + 5)]], 1.2, light, 0.7, (0, 0))
    # The closing with its snaps, two pockets, the ribbed hem.
    s.shape([(-13, 1160), (13, 1160), (13, 700), (-13, 700)], c["vestrib"], smooth=False)
    seams(s, [[(-13, 1160), (-13, 930), (-13, 700)], [(13, 1160), (13, 930), (13, 700)]], 1.8, stitch, taper=(0, 0))
    for z in (1110, 1030, 950, 870, 790):
        s.dot((0, z), 7.5, mix(c["button"], INK, 0.5))
        s.dot((0, z), 5.8, c["button"])
    for sd in (-1, 1):
        seams(s, [[(sd * 52, 900), (sd * 86, 908), (sd * 120, 912)]], 3.2, mix(c["vest"], INK, 0.65))


def jang_cardigan(s, c):
    knit = mix(c["cardigan"], INK, 0.22)
    seam = mix(c["cardigan"], INK, 0.58)
    # Fine ribs of a knit, cables beside the buttons, two patch pockets and a ribbed hem.
    for x in range(-220, 221, 13):
        if abs(x) > 34:
            s.line([(x, 1030), (x, 1200), (x, 1420)], 1.0, knit, taper=(0, 0), alpha=0.45)
    ribs(s, -230, 230, 955, 1012, 10, mix(c["cardigan"], INK, 0.34))
    seams(s, [[(-230, 1013), (0, 1013), (230, 1013)]], 1.8, seam, taper=(0, 0))
    s.shape([(-17, 1275), (17, 1275), (17, 955), (-17, 955)], c["rib"], smooth=False)
    seams(s, [[(-17, 1275), (-17, 1100), (-17, 955)], [(17, 1275), (17, 1100), (17, 955)]], 1.7, seam, taper=(0, 0))
    for z in (1225, 1160, 1095, 1030):
        s.dot((0, z), 8.5, mix(c["button"], INK, 0.6))
        s.dot((0, z), 6.6, c["button"])
        s.dot((-2, z + 2), 1.8, mix(c["button"], (255, 240, 220), 0.4))
    for sd in (-1, 1):
        seams(s, [[(sd * 58, 1120), (sd * 98, 1118), (sd * 140, 1122)]], 3.4, seam, taper=(0, 0))
        seams(s, [[(sd * 60, 1120), (sd * 60, 1070), (sd * 64, 1016)], [(sd * 138, 1122), (sd * 140, 1070), (sd * 138, 1016)]], 1.8, seam)
        seams(s, [[(sd * 146, 1300), (sd * 122, 1280), (sd * 104, 1274)], [(sd * 142, 1230), (sd * 120, 1204), (sd * 104, 1196)]], 2.0, INK, 0.5, (0.1, 0.9))


def chaseat_shirt(s, c):
    shade = mix(c["shirt"], (90, 90, 120), 0.38)
    for x in (-13, 13):
        seams(s, [[(x, 1060), (x, 860), (x, 560)]], 1.5, shade, taper=(0, 0))
    for z in (955, 870, 785, 700, 620):
        s.dot((0, z), 5.4, mix(c["shirt"], INK, 0.7))
        s.dot((0, z), 4.0, (246, 246, 242))
        # It pulls at every button.
        for sd in (-1, 1):
            seams(s, [[(sd * 12, z), (sd * 36, z + 5), (sd * 62, z + 3)]], 1.8, INK, 0.45, (0.05, 0.9))


def chaseat_jacket(s, c):
    seam = mix(c["jacket"], INK, 0.65)
    soft = mix(c["jacket"], (190, 200, 240), 0.16)
    for sd in (-1, 1):
        # A breast pocket, the flaps over the hips, and creases where he has sat in it all day.
        if sd > 0:
            seams(s, [[(100, 905), (135, 910), (168, 918)]], 3.0, seam)
        seams(s, [[(sd * 100, 720), (sd * 150, 724), (sd * 196, 730)]], 3.4, seam)
        seams(s, [[(sd * 102, 706), (sd * 150, 708), (sd * 192, 716)]], 1.2, soft)
        seams(s, [[(sd * 92, 1000), (sd * 100, 900), (sd * 96, 780), (sd * 106, 560)]], 1.2, soft, 0.7)
        seams(s, [[(sd * 190, 870), (sd * 150, 830), (sd * 118, 822)], [(sd * 180, 800), (sd * 140, 772), (sd * 108, 770)], [(sd * 150, 640), (sd * 128, 680), (sd * 100, 694)]], 2.4, INK, 0.6, (0.1, 0.9))


GARMENTS = {("jang", "cardigan"): jang_cardigan, ("chaseat", "shirt"): chaseat_shirt, ("chaseat", "jacket"): chaseat_jacket, ("siwoo", "shirt"): siwoo_shirt, ("mom", "cardigan"): mom_cardigan, ("mom", "blouse"): mom_blouse, ("oh", "jacket"): oh_jacket,
            ("taemin", "shirt"): taemin_shirt, ("arin", "sweater"): arin_sweater, ("hayoung", "coat"): hayoung_coat, ("hayoung", "hoodie"): hayoung_hoodie, ("hayoungyear", "coat"): hayoung_coat, ("hayoungyear", "hoodie"): hayoung_hoodie,
            ("boy", "jacket"): boy_jacket, ("momseat", "coat"): momseat_coat, ("momseat", "blouse"): mom_blouse, ("arinseat", "sweater"): arinseat_sweater, ("arintable", "sweater"): arinseat_sweater,
            ("seoseat", "coat"): seoseat_coat, ("seoseat", "blouse"): mom_blouse, ("ryu", "coat"): ryu_coat, ("ryu", "sweater"): ryu_sweater, ("ryu", "card"): ryu_card,
            ("siwooout", "coat"): siwooout_coat, ("lee", "blouse"): lee_blouse, ("lee", "vest"): lee_vest}


def picture(key):
    look = cast.CAST[key]
    colours = {n: rgb(h) for n, h in look["colours"].items()}
    img = Image.new("RGB", (cast.SIZE * FINE, cast.SIZE * FINE), colours["skin"])

    def put(piece, x, y):
        img.paste(piece, (x * FINE, y * FINE))

    for i, (c, r) in enumerate(cast.FRAMES):
        if not look.get("faceless"):
            put(face(key, i), c * cast.TILE, r * cast.TILE)
    for name, g in look["clothes"].items():
        put(garment(key, name, colours), cast.CLOTHES[0] + g["px"][0], cast.CLOTHES[1] + g["px"][1])
    put(strands(key), *cast.STRANDS[:2])
    d = ImageDraw.Draw(img)
    for i, c in enumerate(colours.values()):
        x, y = cast.CELLS[0] + i % cast.CELL_COLUMNS * cast.CELL, cast.CELLS[1] + i // cast.CELL_COLUMNS * cast.CELL
        d.rectangle([x * FINE, y * FINE, (x + cast.CELL) * FINE - 1, (y + cast.CELL) * FINE - 1], fill=c)
    return img.resize((PIXELS, PIXELS), Image.LANCZOS)


if __name__ == "__main__":
    for key in sys.argv[1:] or cast.CAST:
        path = os.path.join(OUT, "T_St_P_%s.png" % key)
        picture(key).save(path, optimize=True)
        print(os.path.relpath(path))
