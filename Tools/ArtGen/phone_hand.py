"""The hand that holds the phone, drawn with the same brush and pen as the phone itself (ui_art.py): a right hand with
the phone lying in it. The thumb rests along the right edge, the ball of the thumb fills the corner below it, and the
fingers come round the left edge, so that one sees the pads of their tips.

    hand_back.png    the whole hand, behind the phone (hand_back_doyun.png: in Doyun's sleeve)
    hand_front.png   what of it lies over the phone's edges, with its shadow on the rim

Both share one box of 780 x 1180 (Phone.uss, .phone__hand); the phone's 440 x 880 box starts 130 to the right in it.

The hand is a real one: phone_hand.npz holds a modelled hand (blender/hand_mesh.py), posed round a phone of 75 x 155 x 9
millimetres. This file looks at it from the front, and paints and inks what it sees. To check its anatomy, look at it
without the phone:

    python3 Tools/ArtGen/phone_hand.py [folder] [hand_back] [--bare]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from texlib import hexc, wobble
from ui_art import INK, UI_OUT, brush_mask

W, H = 780, 1180
K = 1.4                                 # pixels of the picture per unit of the box
SS = 2
Z = K * SS
BODY = (142, 10, 551, 860, 50)          # the phone's outline in the box, and how round its corners are
RIM = 22                                # from the outline to the screen

SKIN, WARM, SHADE, DEEP, DARK, LIGHT = (np.array(hexc(c), np.float32) for c in ("EDC4A3", "E9A98C", "CF997C", "A56E58", "804E42", "F8DCC2"))
NAIL, NAIL_SHADE = (np.array(hexc(c), np.float32) for c in ("F8DFD2", "DDAE9E"))
CREASE = hexc("8E5848")
SLEEVES = {"hand_back": ("C99B45", "E0B867", "94692F"), "hand_back_doyun": ("5B6780", "7F8CA6", "3D465C")}

def spline(points, closed=False, step=1.6):
    """A smooth line through the points (centripetal Catmull-Rom)."""
    p = [np.array(q, np.float64) for q in points]
    p = [p[-1]] + p + [p[0], p[1]] if closed else [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t0, t1 = 0.0, math.sqrt(np.linalg.norm(b - a)) + 1e-6
        t2 = t1 + math.sqrt(np.linalg.norm(c - b)) + 1e-6
        t3 = t2 + math.sqrt(np.linalg.norm(d - c)) + 1e-6
        for t in np.linspace(t1, t2, max(2, int(np.linalg.norm(c - b) / step)), endpoint=False):
            u, v, w = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b, (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c, (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
            e, f = (t2 - t) / (t2 - t0) * u + (t - t0) / (t2 - t0) * v, (t3 - t) / (t3 - t1) * v + (t - t1) / (t3 - t1) * w
            out.append(tuple((t2 - t) / (t2 - t1) * e + (t - t1) / (t2 - t1) * f))
    return out if closed else out + [tuple(p[-2])]


def rounded(x0, y0, x1, y1, r, n=20):
    return [(cx + math.cos(math.radians(a0 + 90 * i / n)) * r, cy + math.sin(math.radians(a0 + 90 * i / n)) * r)
            for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)) for i in range(n + 1)]


class Sheet:
    """One picture in the making: colour and how solid it is, in the box's units times Z."""

    def __init__(self, seed=5):
        self.w, self.h = int(round(W * Z)), int(round(H * Z))
        self.rgb = np.zeros((self.h, self.w, 3), np.float32) + np.array(INK, np.float32)
        self.a = np.zeros((self.h, self.w), np.float32)
        self.rng = np.random.default_rng(seed)
        self.yy, self.xx = (g.astype(np.float32) / Z for g in np.mgrid[0:self.h, 0:self.w])

    def mask(self, pts, soft=0.0):
        m = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(m).polygon([(x * Z, y * Z) for x, y in pts], fill=255)
        if soft:
            m = m.filter(ImageFilter.GaussianBlur(soft * Z))
        return np.asarray(m).astype(np.float32) / 255.0

    def lay(self, colour, m):
        """Paint over what is there."""
        a = m + self.a * (1 - m)
        k = (m / np.maximum(a, 1e-4))[..., None]
        self.rgb = self.rgb * (1 - k) + np.asarray(colour, np.float32) * k
        self.a = a

    def tone(self, colour, at, within, rough=0.3, soft=0.10, strength=1.0):
        """A tone inside `within` where `at` passes a half, ending in a dry brush's edge."""
        t = np.clip((at + (DRY - 0.5) * rough - 0.5) / soft + 0.5, 0, 1) * within * strength
        self.rgb = self.rgb * (1 - t[..., None]) + np.asarray(colour, np.float32) * t[..., None]

    def wash(self, colour, x, y, rx, ry, within, strength):
        t = np.exp(-(((self.xx - x) / rx) ** 2 + ((self.yy - y) / ry) ** 2)) * within * strength
        self.rgb = self.rgb * (1 - t[..., None]) + np.asarray(colour, np.float32) * t[..., None]

    def line(self, pts, width, colour=INK, taper=(0.0, 0.0), amp=0.5, vary=0.34, within=None):
        """A pen line; taper: how much of its length it needs to swell at the start and to thin out at the end."""
        path = wobble(list(pts), amp, self.rng, step=1.5)
        n = len(path)
        ph, f = self.rng.uniform(0, 2 * math.pi, 3), self.rng.uniform(1.4, 2.4, 3) * np.array([1.0, 2.7, 6.1])
        m = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(m)
        last = None
        for i, (x, y) in enumerate(path):
            t = i / max(1, n - 1)
            k = 1 + vary * sum(a * math.sin(2 * math.pi * t * ff + p) for a, ff, p in zip((0.55, 0.3, 0.15), f, ph))
            if taper[0]:
                k *= min(1.0, t / taper[0]) ** 0.7
            if taper[1]:
                k *= min(1.0, (1 - t) / taper[1]) ** 0.7
            r = width * k / 2 * Z
            at = (x * Z, y * Z)
            if r > 0.3:
                d.ellipse([at[0] - r, at[1] - r, at[0] + r, at[1] + r], fill=255)
                if last is not None:
                    d.line([last, at], fill=255, width=max(1, int(round(r * 2))))
            last = at
        m = np.asarray(m).astype(np.float32) / 255.0
        m = m if within is None else m * within
        self.lay(colour, m)
        return m

    def save(self, name, folder, clear=None):
        """clear: the colours of the clear pixels, which show faintly along an edge when the picture is scaled (the ink's,
        so that no light seam shows)."""
        rgb, a = self.rgb * self.a[..., None], self.a
        rgb = rgb.reshape(self.h // SS, SS, self.w // SS, SS, 3).mean((1, 3))
        a = a.reshape(self.h // SS, SS, self.w // SS, SS).mean((1, 3))
        clear = np.array(INK, np.float32) if clear is None else clear[::SS, ::SS]
        rgb = np.where(a[..., None] > 1e-3, rgb / np.maximum(a, 1e-3)[..., None], clear)
        out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).round().astype(np.uint8), "RGBA")
        path = os.path.join(folder, name + ".png")
        out.save(path, optimize=True)
        print("WROTE", path, out.size)


PHONE = rounded(*BODY)

# ---------------------------------------------------------------- the hand, seen from the front

PX = (BODY[2] - BODY[0]) / 75.0         # units of the box per millimetre, at the phone
MIDDLE = ((BODY[0] + BODY[2]) / 2, (BODY[1] + BODY[3]) / 2)
AWAY = 700.0                            # how far the eye is from the phone, in millimetres, over the box's middle
THICK = 9.0
SUN = np.array([-0.46, -0.62, 0.66]) / np.linalg.norm([-0.46, -0.62, 0.66])


def fill(xy, triangles, values, w, h, near):
    """A z-buffer: for every pixel the values of the nearest triangle (the last of the values is the depth; small is near)."""
    out = np.full((h, w, values.shape[1]), np.nan, np.float32)
    best = np.full((h, w), np.inf, np.float32)
    which = np.full((h, w), -1, np.int32)
    for n, (i, j, k) in enumerate(triangles):
        (ax, ay), (bx, by), (cx, cy) = xy[i], xy[j], xy[k]
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-9 or (near and area > 0):
            continue
        x0, x1 = max(0, math.ceil(min(ax, bx, cx) - 0.5)), min(w - 1, math.floor(max(ax, bx, cx) - 0.5))
        y0, y1 = max(0, math.ceil(min(ay, by, cy) - 0.5)), min(h - 1, math.floor(max(ay, by, cy) - 0.5))
        if x1 < x0 or y1 < y0:
            continue
        px, py = np.arange(x0, x1 + 1) + 0.5, (np.arange(y0, y1 + 1) + 0.5)[:, None]
        u = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / area
        v = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / area
        t = 1 - u - v
        inside = (u >= -1e-6) & (v >= -1e-6) & (t >= -1e-6)
        z = u * values[i, -1] + v * values[j, -1] + t * values[k, -1]
        sub = best[y0:y1 + 1, x0:x1 + 1]
        hit = inside & (z < sub)
        if hit.any():
            sub[hit] = z[hit]
            which[y0:y1 + 1, x0:x1 + 1][hit] = n
            out[y0:y1 + 1, x0:x1 + 1][hit] = u[hit][:, None] * values[i] + v[hit][:, None] * values[j] + t[hit][:, None] * values[k]
    return out, best, which


class Hand:
    """What the eye sees at every pixel of the box: where it is, which way it looks, how it lies in the light."""

    def __init__(self, bare=False):
        d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "phone_hand.npz"))
        p, tri = d["points"].astype(np.float64), d["triangles"].astype(np.int64)
        self.joints = {n + e: j for (n, e), j in zip([(str(b), e) for e in ("", "_end") for b in d["bones"]], d["joints"])}
        w, h = int(round(W * Z)), int(round(H * Z))
        out, depth, which = fill(self.box(p) * Z, tri, np.hstack([d["normals"], p, p[:, 1:2]]), w, h, False)
        self.there = which >= 0
        n = np.nan_to_num(out[..., :3])
        self.normal = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
        self.at = np.nan_to_num(out[..., 3:6])
        self.depth = np.where(self.there, depth, 400.0)
        self.nail = (d["nail"][np.maximum(which, 0)] > 0) & self.there
        self.lit = self.normal @ SUN
        self.dark = self.shadow(p, tri, bare)

    def box(self, p):
        """From millimetres to the box."""
        k = PX * AWAY / (AWAY + p[:, 1])
        mx, mz = (W / 2 - MIDDLE[0]) / PX, (MIDDLE[1] - H / 2) / PX
        return np.stack([W / 2 + (p[:, 0] - mx) * k, H / 2 - (p[:, 2] - mz) * k], axis=1)

    def shadow(self, p, tri, bare):
        """How much of the sun is taken away by the hand itself and by the phone."""
        a = np.cross(SUN, (0, 0, 1.0))
        a /= np.linalg.norm(a)
        b = np.cross(a, SUN)
        fine = 4.0
        q = np.stack([p @ a, -(p @ b)], axis=1) * fine
        lo = q.min(0) - 60
        size = np.ceil(q.max(0) - lo + 60).astype(int)
        _, near, _ = fill(q - lo, tri, -(p @ SUN)[:, None], size[0], size[1], False)
        if not bare:
            x, y, z = 37.5, THICK / 2, 77.5
            c = np.array([[i * x, j * y, k * z] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
            f = [(0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 3, 7), (1, 7, 5)]
            _, slab, _ = fill(np.stack([c @ a, -(c @ b)], axis=1) * fine - lo, f, -(c @ SUN)[:, None], size[0], size[1], False)
            near = np.minimum(near, slab)
        at = self.at[self.there]
        u, v = (at @ a) * fine - lo[0], -(at @ b) * fine - lo[1]
        deep = -(at @ SUN)
        total = np.zeros(len(at), np.float32)
        spots = [(i, j) for i in (-4, -2, 0, 2, 4) for j in (-4, -2, 0, 2, 4)]
        for i, j in spots:
            total += deep > near[np.clip(v + j, 0, size[1] - 1).astype(int), np.clip(u + i, 0, size[0] - 1).astype(int)] + 2.6
        out = np.zeros(self.there.shape, np.float32)
        out[self.there] = total / len(spots)
        return out


def soft(a, r, mask):
    """Blurred inside the mask only, by about r units of the box."""
    k = max(1, int(round(r * Z / 2)))
    m = mask.astype(np.float32)

    def box(x):
        for axis in (0, 1) * 2:
            c = np.cumsum(np.pad(x, [(k + 1, k) if i == axis else (0, 0) for i in (0, 1)], mode="edge"), axis=axis, dtype=np.float64)
            x = ((c[2 * k + 1:] - c[:-2 * k - 1]) if axis == 0 else (c[:, 2 * k + 1:] - c[:, :-2 * k - 1])) / (2 * k + 1)
        return x
    return (box(a * m) / np.maximum(box(m), 1e-4)).astype(np.float32)


def field(seed, size):
    """Slow waves between 0 and 1, `size` units of the box long."""
    rng = np.random.default_rng(seed)
    g = Image.fromarray((rng.random((int(H / size) + 3, int(W / size) + 3)) * 255).astype(np.uint8))
    return np.asarray(g.resize((int(round(W * Z)), int(round(H * Z))), Image.BICUBIC)).astype(np.float32) / 255.0


# Folds of the skin: points in the box, how wide, and how fast the line swells and thins out.
FOLDS = [
    # round the ball of the thumb, across the palm, and under the fingers
    ([(500, 533), (462, 562), (432, 604), (414, 660), (410, 722), (422, 786), (448, 842), (482, 884)], 3.0, (0.06, 0.35)),
    ([(486, 541), (438, 574), (396, 624), (364, 684), (342, 744), (330, 790)], 2.6, (0.06, 0.4)),
    ([(258, 836), (270, 780), (292, 716), (318, 652), (338, 590), (346, 536)], 2.6, (0.06, 0.4)),
    # where the fingers begin
    ([(325, 506), (346, 484), (372, 464), (398, 450)], 2.0, (0.1, 0.5)),
    ([(326, 508), (304, 534), (276, 562), (250, 588)], 2.0, (0.2, 0.3)),
    ([(250, 590), (232, 622), (216, 656), (209, 690)], 2.0, (0.2, 0.3)),
    ([(209, 692), (201, 726), (199, 760), (204, 790)], 2.0, (0.1, 0.4)),
    # the thumb's two joints
    ([(568, 404), (582, 410), (598, 410), (612, 404)], 2.2, (0.05, 0.6)), ([(571, 415), (584, 419), (597, 418)], 1.6, (0.1, 0.6)),
    ([(600, 548), (616, 560), (638, 566), (660, 562)], 2.4, (0.05, 0.6)), ([(592, 562), (608, 574), (626, 580)], 1.8, (0.1, 0.6)),
    # the wrist
    ([(470, 1022), (516, 1004), (566, 980), (616, 950), (654, 918)], 2.6, (0.2, 0.3)), ([(486, 1036), (530, 1020), (576, 998)], 1.8, (0.2, 0.5)),
]


def ink(s, hand):
    """The outline, and a line wherever a nearer part of the hand ends before a farther one."""
    d = hand.depth
    size = np.zeros(d.shape, np.float32)
    for axis in (0, 1):
        for way in (1, -1):
            gap = np.roll(d, way, axis) - d
            size = np.maximum(size, gap)
    size[~hand.there] = 0
    size[0] = size[-1] = size[:, 0] = size[:, -1] = 0       # the picture's own edge is no outline
    ys, xs = np.nonzero(size > 1.5)
    wide = (0.72 + 0.62 * field(21, 70)[ys, xs]) * np.clip((size[ys, xs] - 1.2) / 5.0, 0.22, 1.0) * np.where(size[ys, xs] > 100, 4.1, 3.5) / 2 * Z
    m = Image.new("L", (s.w, s.h), 0)
    p = ImageDraw.Draw(m)
    for x, y, r in zip(xs, ys, wide):
        p.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m = np.asarray(m).astype(np.float32) / 255.0
    s.lay(INK, m)
    return m


def paint(hand, name, sleeve):
    s = Sheet()
    m = hand.there.astype(np.float32)
    lit, dark = soft(hand.lit, 5, hand.there), soft(hand.dark, 3, hand.there)
    s.lay(SKIN, m)

    # Red where the blood shows: the pads of the tips, the balls of the palm, the roots of the fingers.
    def blush(joint, r, much, off=(0, 0, 0)):
        t = np.exp(-(((hand.at - (hand.joints[joint] + np.array(off))) ** 2).sum(2)) / r ** 2) * m * much
        s.rgb[:] = s.rgb * (1 - t[..., None]) + WARM * t[..., None]
    for f in ("index", "middle", "ring", "little"):
        blush(f + "3_end", 13, 0.85)
        blush(f + "1", 17, 0.30, (0, -10, 0))
    blush("thumb3_end", 17, 0.75)
    blush("thumb2", 22, 0.28)
    blush("little0", 34, 0.26, (-10, -10, 0))

    s.tone(LIGHT, 0.5 + (lit - 0.86) * 3.2, m * (1 - dark), 0.5, 0.25, 0.75)
    s.tone(SHADE, 0.5 + (0.50 - lit) * 2.4, m, 0.35, 0.14)
    s.tone(SHADE, dark, m, 0.3, 0.2)
    s.tone(DEEP, 0.5 + (0.02 - lit) * 2.2, m, 0.35, 0.2, 0.8)
    s.tone(DEEP, dark - 0.30 + (0.35 - lit) * 0.9, m, 0.3, 0.2, 0.85)

    for pts, wide, taper in FOLDS:
        s.line(spline(pts), wide, CREASE, taper, within=m)
    edge = ink(s, hand)
    whole = dict(rgb=s.rgb.copy(), alpha=s.a.copy(), line=edge)
    cuff(s, sleeve, m)
    s.save(name, FOLDER)
    return whole


# The sleeve's opening, from the outer side of the wrist to the thumb's side, and the way the arm runs down from it.
RIM_LINE = [(446, 1066), (474, 1032), (518, 996), (572, 965), (630, 940), (688, 919), (742, 905), (800, 896)]
ARM = np.array([0.40, 0.92])


def cuff(s, sleeve, skin):
    """A ribbed cuff that opens towards the hand."""
    flat, light, dark = (np.array(hexc(c), np.float32) for c in sleeve)
    rim = spline(RIM_LINE)
    m = s.mask(rim + [(840, 1240), (540, 1240), (470, 1120)])
    s.tone(DEEP, s.mask([(x - 6, y - 13) for x, y in rim] + [(840, 1240), (420, 1240)], 2), skin, 0.25, 0.2, 0.85)
    s.lay(flat, m)
    # Across the sleeve, from 0 at its lower edge to 1 at the upper one.
    a, b = np.array(RIM_LINE[0]), np.array(RIM_LINE[-2])
    side = np.array([ARM[1], -ARM[0]])
    across = ((s.xx - a[0]) * side[0] + (s.yy - a[1]) * side[1]) / float((b - a) @ side)
    s.tone(light, 0.5 + (0.17 - np.abs(across - 0.40)) * 5, m, 0.6, 0.12)
    s.tone(dark, 0.5 + (0.13 - across) * 6, m, 0.6, 0.12)
    s.tone(dark, 0.5 + (across - 0.86) * 5, m, 0.6, 0.12)
    for i in range(21):
        t = (i + 0.6) / 21
        x, y = rim[int(t * (len(rim) - 1))]
        bend = (t - 0.5) * 14
        s.line(spline([(x + 2, y + 8), (x + ARM[0] * 46 - bend * 0.3, y + ARM[1] * 46), (x + ARM[0] * 104 - bend, y + ARM[1] * 104)]), 2.1, tuple(int(c) for c in dark * 0.8), (0.1, 0.3), within=m)
    s.line(spline([(446, 1066), (462, 1104), (486, 1150), (516, 1200)]), 4.0)
    s.line(rim, 4.0)


def front(hand, whole):
    """What of the hand lies over the phone's edge, and its shadow on the rim (the screen shines by itself)."""
    s = Sheet(9)
    body = s.mask(PHONE)
    # Only the thumb, on the right edge: the fingers end at the left one, their pads against the phone's side, and
    # what lies behind the screen (a corner of a finger, in the middle) stays there.
    over = hand.there & (s.xx > BODY[2] - 2 * RIM) & (s.yy < hand.box(hand.joints["thumb3"][None])[0, 1] + 40)
    near = s.mask([(x, y) for x, y in rounded(BODY[0] - 24, BODY[1] - 24, BODY[2] + 24, BODY[3] + 24, BODY[4] + 24)], 3)

    def grown(a, r):
        im = Image.fromarray((np.asarray(a) * 255).astype(np.uint8))
        return np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(r * Z))).astype(np.float32) / 255.0 * 2, 0, 1)

    glass = s.mask(rounded(BODY[0] + RIM, BODY[1] + RIM, BODY[2] - RIM, BODY[3] - RIM, BODY[4] - RIM))
    s.lay((40, 26, 30), grown(np.roll(over, int(5 * Z), 0), 5) * body * (1 - glass) * 0.42)
    line = whole["line"] * (grown(over, 2.2) > 0.12)
    s.lay(whole["rgb"], np.maximum(over.astype(np.float32), line) * near)
    s.save("hand_front", FOLDER, whole["rgb"] * (1 - body)[..., None] + np.array(INK, np.float32) * body[..., None])


if __name__ == "__main__":
    bare = "--bare" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--bare"]
    FOLDER = args[0] if args else UI_OUT
    small = brush_mask(W, H, 77, 1.25)
    DRY = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((int(round(W * Z)), int(round(H * Z))), Image.BILINEAR)).astype(np.float32) / 255.0
    seen = Hand(bare)
    for n in args[1:] or list(SLEEVES):
        whole = paint(seen, n, SLEEVES[n])
    if not bare:
        front(seen, whole)
