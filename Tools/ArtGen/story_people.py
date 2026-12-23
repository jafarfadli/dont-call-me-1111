"""The Story chapter's cast: life-size pixel-art figures that stand in the 3D scenes, and their portraits.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/story_people.py [--sheet PATH]

Writes
    Assets/_Game/Art/Story/Textures/T_St_Fig_<key>.png   three frames side by side: still, talking, blinking
    Assets/_Game/Art/Story/Textures/T_St_Back_<key>.png  a passenger on the bus, from behind
    Assets/_Game/UI/Sprites/pt_st_<key>.png              the portrait (192 x 192, a 48 x 48 pixel grid)

A figure is drawn by the same generator as the game's portraits (pixel_people.person draws head and torso;
the arms and legs are drawn here), at the portraits' pixel density: one pixel is 1.25 cm, so a face is
about 19 pixels tall in the world as on the phone. Pixels are cut out hard: the shader clips on alpha.
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "Prototypes", "Story", "tools"))
import pixel_people as pp  # noqa: E402
import portraits  # noqa: E402  (the cast's looks, shared with the browser prototype)

TEX = os.path.join(ROOT, "Assets", "_Game", "Art", "Story", "Textures")
SPRITES = os.path.join(ROOT, "Assets", "_Game", "UI", "Sprites")

SS = 8              # painted at 8x, then boxed down to the pixel grid
UP = 4              # each pixel becomes 4 x 4 in the file
CM = 1 / 1.25       # grid pixels per centimetre
GW, GH = 64, 148    # one frame, in grid pixels: 80 x 185 cm

# What the portraits do not show. height in cm; arms: the pose; legs: trousers, skirt or kneeling.
BODY = {
    "siwoo": dict(height=172, arms="straps", trousers="2E3442", shoes="E8E4DA", strap="8E3B36"),
    "mom": dict(height=157, arms="clasped", trousers="5A4A56", shoes="B9856A", skirt=True),
    "oh": dict(height=170, arms="hips", trousers="3E4238", shoes="2A2624", badge=True),
    "taemin": dict(height=177, arms="pocket", trousers="33363E", shoes="2A2422", badge=True, lanyard="4E7A9A"),
    "arin": dict(height=164, arms="reach", trousers="3F4E68", shoes="C9B08A", kneel=True),
}


# Where the game's figures and portraits differ from the browser prototype's.
LOOK = {"arin": dict(open_neck=True)}


def look(key):
    _, spec, _ = portraits.CAST[key]
    return dict(spec, **LOOK.get(key, {}))


class Layer:
    """Draws the same thing over black and over white: the difference is its alpha."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.black = pp.Painter(w, h, np.zeros(3, np.float32))
        self.white = pp.Painter(w, h, np.full(3, 255, np.float32))

    def both(self, fn):
        fn(self.black)
        fn(self.white)

    def rgba(self):
        b, w = self.black.rgb, self.white.rgb
        alpha = np.clip(1.0 - (w - b).mean(axis=2) / 255.0, 0, 1)
        color = np.where(alpha[..., None] > 1e-3, b / np.maximum(alpha[..., None], 1e-3), 0)
        return np.dstack([np.clip(color, 0, 255), alpha])


def over(dst, src, x, y):
    h, w = src.shape[:2]
    y0, x0 = max(0, y), max(0, x)
    y1, x1 = min(dst.shape[0], y + h), min(dst.shape[1], x + w)
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    d = dst[y0:y1, x0:x1]
    a = s[..., 3:4]
    out_a = a + d[..., 3:4] * (1 - a)
    d[..., :3] = np.where(out_a > 1e-3, (s[..., :3] * a + d[..., :3] * d[..., 3:4] * (1 - a)) / np.maximum(out_a, 1e-3), 0)
    d[..., 3:4] = out_a


def limb(p, pts, width, color, blur=None):
    """A sleeve or a trouser leg: a rounded band through the points, lit as a tube."""
    mask = p.line(pts, width)
    for x, y in (pts[0], pts[-1]):
        mask = np.maximum(mask, p.ellipse(x, y, width / 2, width / 2))
    p.shaded(mask, color, blur or width * 0.32)


def figure(key, frame):
    spec = look(key)
    body = BODY[key]
    if frame == "talk":
        spec["mouth"] = "open"
    elif frame == "blink":
        spec["blink"] = True
    px = SS * CM                      # painted pixels per centimetre
    W, H = GW * SS, GH * SS
    R = 11.6 * px                     # half the face's height, as in the portraits (9.3 grid pixels)
    cx = W / 2
    floor = H - 2 * SS
    kneel = body.get("kneel")
    height = body["height"] - (46 if kneel else 0)
    top = floor - height * px         # the crown of the head
    hy = top + R * 1.12
    shoulder = hy + R * 1.32
    hip = floor - (44 if kneel else body["height"] * 0.475) * px
    cloth = pp.rgb(spec["cloth"])
    skin = pp.rgb(spec["skin"])
    trousers, shoes = pp.rgb(body["trousers"]), pp.rgb(body["shoes"])
    female = spec["sex"] == "f"
    sw = R * (1.3 if female else 1.5)
    canvas = np.zeros((H, W, 4), np.float32)

    # legs and shoes, behind the jacket's hem
    legs = Layer(W, H)

    def draw_legs(p):
        if kneel:
            # Kneeling, seen from the front: the thighs come forward, the shins fold under.
            for s in (-1, 1):
                knee = (cx + s * 13 * px, floor - 13 * px)
                limb(p, [(cx + s * 7 * px, hip - 4 * px), knee], 20 * px, trousers)
                p.shaded(p.ellipse(knee[0], knee[1] + 1 * px, 11.5 * px, 12 * px), trousers * 1.08, 4 * px)
            return
        if body.get("skirt"):
            hem = floor - 20 * px
            skirt = p.polygon([(cx - 17 * px, hip - 4 * px), (cx + 17 * px, hip - 4 * px), (cx + 21 * px, hem), (cx - 21 * px, hem)])
            for s in (-1, 1):
                limb(p, [(cx + s * 7.5 * px, hem - 4 * px), (cx + s * 7.5 * px, floor - 6 * px)], 8 * px, skin * 0.94)
            folds = 2.4 * np.sin((p.xx - cx) / (2.4 * px)) * skirt
            p.shaded(skirt, trousers, 5 * px, extra=folds)
        else:
            for s in (-1, 1):
                limb(p, [(cx + s * 8.5 * px, hip), (cx + s * 9.5 * px, floor - 38 * px), (cx + s * 9.5 * px, floor - 10 * px)],
                     15.5 * px, trousers, 5 * px)
        for s in (-1, 1):
            foot = np.maximum(p.ellipse(cx + s * 10.5 * px, floor - 4 * px, 8.2 * px, 5 * px),
                              p.polygon([(cx + s * 2.6 * px, floor - 5 * px), (cx + s * 18.4 * px, floor - 5 * px),
                                         (cx + s * 18.4 * px, floor), (cx + s * 2.6 * px, floor)]))
            foot *= (p.yy < floor)
            p.shaded(foot, shoes, 2.4 * px)

    legs.both(draw_legs)
    over(canvas, legs.rgba(), 0, 0)

    # head, neck and torso: the portrait's bust, cut at the jacket's hem
    hem = int(hip + 7 * px)
    bust = Layer(W, hem)
    bust.both(lambda p: pp.person(p, cx, hy, R, spec, seed=sum(map(ord, "pt_" + key)) % 97))
    over(canvas, bust.rgba(), 0, 0)

    # arms in front
    arms = Layer(W, H)
    sleeve = cloth * 0.94
    aw = 9.5 * px

    def hand(p, x, y, r=4.6):
        p.shaded(p.ellipse(x, y, r * px, r * 1.12 * px), skin, 2 * px)

    def draw_arms(p):
        sy = shoulder + R * 0.42
        pose = body["arms"]
        for s in (-1, 1):
            sx = cx + s * sw * 0.98
            wrist_down = (cx + s * (sw + 3.5 * px), hip + 6 * px)
            elbow_down = (cx + s * (sw + 4.5 * px), (sy + hip) / 2 + 3 * px)
            if pose == "straps":
                # Both hands on the school bag's straps.
                strap = p.line([(cx + s * R * 0.62, shoulder - R * 0.1), (cx + s * R * 0.86, shoulder + R * 1.0), (cx + s * R * 0.95, hip - 4 * px)], 4.2 * px)
                p.shaded(strap, pp.rgb(body["strap"]), 1.6 * px)
                limb(p, [(sx, sy), (cx + s * (sw + 6 * px), shoulder + R * 2.1), (cx + s * R * 0.95, shoulder + R * 1.25)], aw, sleeve)
                hand(p, cx + s * R * 0.86, shoulder + R * 1.12)
            elif pose == "clasped":
                limb(p, [(sx, sy), (cx + s * (sw + 3 * px), shoulder + R * 2.3), (cx + s * 7 * px, hip - 9 * px)], aw, sleeve)
            elif pose == "hips":
                if s < 0:
                    limb(p, [(sx, sy), (cx + s * (sw + 13 * px), shoulder + R * 2.2), (cx + s * sw * 0.92, hip - 6 * px)], aw, sleeve)
                    hand(p, cx + s * sw * 0.9, hip - 5 * px)
                else:
                    limb(p, [(sx, sy), elbow_down, (cx + s * 11 * px, hip - 14 * px)], aw, sleeve)
                    board = p.polygon([(cx - 2 * px, hip - 32 * px), (cx + 19 * px, hip - 35 * px), (cx + 21 * px, hip - 6 * px), (cx, hip - 3 * px)])
                    p.shaded(board, pp.rgb("8A5F3C"), 1.5 * px)
                    sheet = p.polygon([(cx + 0.5 * px, hip - 29 * px), (cx + 17 * px, hip - 31.5 * px), (cx + 18.6 * px, hip - 8.5 * px), (cx + 2.2 * px, hip - 6 * px)])
                    p.paint(sheet, pp.rgb("EFE6D2"))
                    for k in range(5):
                        y = hip - (26 - k * 4) * px
                        p.paint(p.line([(cx + 3.2 * px, y), (cx + 15 * px, y - 1.6 * px)], 0.9 * px) * 0.8, pp.rgb("8A7F78"))
                    hand(p, cx + s * 12 * px, hip - 8 * px)
            elif pose == "pocket":
                if s < 0:
                    limb(p, [(sx, sy), elbow_down, (cx + s * (sw - 1 * px), hip + 3 * px)], aw, sleeve)
                else:
                    # The other hand rubs the back of the neck.
                    limb(p, [(sx, sy), (cx + s * (sw + 12 * px), shoulder + R * 1.35), (cx + s * R * 0.8, hy + R * 0.86)], aw, sleeve)
                    hand(p, cx + s * R * 0.72, hy + R * 0.76, 4.2)
            elif pose == "reach":
                limb(p, [(sx, sy), (cx + s * (sw + 5 * px), shoulder + R * 1.9), (cx + s * 9 * px, floor - 15 * px)], aw, sleeve)
                hand(p, cx + s * 8 * px, floor - 12 * px)
            else:
                limb(p, [(sx, sy), elbow_down, wrist_down], aw, sleeve)
                hand(p, wrist_down[0], wrist_down[1] + 3 * px)
        if pose == "clasped":
            hand(p, cx - 3 * px, hip - 7 * px, 5)
            hand(p, cx + 3 * px, hip - 6 * px, 5)
        if body.get("lanyard"):
            for s in (-1, 1):
                p.paint(p.line([(cx + s * R * 0.45, shoulder - R * 0.05), (cx, shoulder + R * 1.7)], 1.4 * px), pp.rgb(body["lanyard"]))
            p.shaded(p.polygon([(cx - 4 * px, shoulder + R * 1.7), (cx + 4 * px, shoulder + R * 1.7), (cx + 4 * px, shoulder + R * 2.6), (cx - 4 * px, shoulder + R * 2.6)]),
                     pp.rgb("EFE8DA"), 1 * px)
        elif body.get("badge"):
            p.shaded(p.polygon([(cx - R * 1.05, shoulder + R * 0.85), (cx - R * 0.35, shoulder + R * 0.85), (cx - R * 0.35, shoulder + R * 1.15), (cx - R * 1.05, shoulder + R * 1.15)]),
                     pp.rgb("E3C13C"), 0.8 * px)

    arms.both(draw_arms)
    layer = arms.rgba()
    if BODY[key]["arms"] == "pocket":
        # The raised hand goes behind the neck: the head is drawn again over it.
        over(canvas, layer, 0, 0)
        head = bust.rgba()
        cut = np.clip((shoulder - R * 0.3 - np.mgrid[0:head.shape[0], 0:W][0]) / (R * 0.05), 0, 1)
        ex = np.abs(np.mgrid[0:head.shape[0], 0:W][1] - cx) < R * 0.86
        head[..., 3] *= cut * ex
        over(canvas, head, 0, 0)
    else:
        over(canvas, layer, 0, 0)
    return canvas


def boxed(canvas):
    """The painting averaged down to the pixel grid: colour and a hard-edged mask."""
    h, w = canvas.shape[0] // SS, canvas.shape[1] // SS
    c = canvas.reshape(h, SS, w, SS, 4)
    a = c[..., 3].mean(axis=(1, 3))
    rgb = (c[..., :3] * c[..., 3:4]).sum(axis=(1, 3)) / np.maximum(c[..., 3:4].sum(axis=(1, 3)), 1e-3)
    return rgb, a > 0.5


def pixels(canvases, key, seed=3):
    """The frames as pixel art. All frames share one palette, and the face has its own, so nothing but the
    mouth and the eyes changes between frames and the skin never borrows the jacket's colours."""
    pairs = [boxed(c) for c in canvases]
    neck = int((GH * SS - 2 * SS - (BODY[key]["height"] - (46 if BODY[key].get("kneel") else 0)) * SS * CM + 11.6 * SS * CM * 2.35) / SS)
    h, w = pairs[0][1].shape
    noise = 1.0 + np.random.default_rng(seed).normal(0, 0.012, (h, w, 1))
    rgb = np.concatenate([np.clip(p[0] * noise, 0, 255) for p in pairs], axis=1).astype(np.uint8)
    solid = np.concatenate([p[1] for p in pairs], axis=1)
    out = np.zeros((h, w * len(pairs), 4), np.uint8)
    for y0, y1, colors in ((0, neck, 30), (neck, h, 26)):
        part, mask = rgb[y0:y1].copy(), solid[y0:y1]
        part[~mask] = part[mask].mean(axis=0)
        q = Image.fromarray(part).quantize(colors=colors, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE).convert("RGB")
        out[y0:y1, :, :3] = np.asarray(q)
        out[y0:y1, :, 3] = np.where(mask, 255, 0)
    return Image.fromarray(out, "RGBA")


# People already on the bus, seen from the seat behind them: hair, neck and coat.
PASSENGERS = {
    "a": dict(hair="2A2422", coat="3C4A5E", long=False, w=1.0),
    "b": dict(hair="4A3024", coat="8A4A44", long=True, w=0.94),
    "c": dict(hair="B4ACA0", coat="5E5A46", long=False, w=1.04),
}
BW, BH = 48, 60     # one back, in grid pixels: 60 x 75 cm


def passenger(key):
    """A head and shoulders from behind, cut by the seat in front of the camera."""
    coat = PASSENGERS[key]
    W, H = BW * SS, BH * SS
    px = SS * CM
    cx, hy, R = W / 2, 16 * px, 11.6 * px * coat["w"]
    layer = Layer(W, H)
    rng = np.random.default_rng(ord(key))
    strands = rng.normal(0, 1, W)

    def draw(p):
        grain = np.interp(p.xx, np.arange(W), np.convolve(strands, np.ones(5) / 5, "same")) * 9
        body = p.polygon([(cx - R * 1.9, H), (cx - R * 1.75, hy + R * 1.75), (cx - R * 0.6, hy + R * 1.2), (cx + R * 0.6, hy + R * 1.2),
                          (cx + R * 1.75, hy + R * 1.75), (cx + R * 1.9, H)])
        p.shaded(p.line([(cx, hy + R * 0.4), (cx, hy + R * 1.5)], R * 0.8), pp.rgb("C99A78"), 3 * px)
        p.shaded(body, pp.rgb(coat["coat"]), 5 * px)
        p.paint(p.line([(cx - R * 0.7, hy + R * 1.25), (cx, hy + R * 1.42), (cx + R * 0.7, hy + R * 1.25)], 1.8 * px) * 0.8, pp.rgb(coat["coat"]) * 0.6)
        for s in (-1, 1):
            p.shaded(p.ellipse(cx + s * R * 0.93, hy + R * 0.12, R * 0.14, R * 0.24), pp.rgb("C99A78"), 1.5 * px)
        hair = p.ellipse(cx, hy, R * 0.98, R * 1.08)
        if coat["long"]:
            hair = np.maximum(hair, p.polygon([(cx - R * 0.98, hy), (cx + R * 0.98, hy), (cx + R * 1.02, hy + R * 1.75), (cx - R * 1.02, hy + R * 1.75)]))
        p.shaded(hair, pp.rgb(coat["hair"]), 4 * px, extra=grain * hair)

    layer.both(draw)
    rgb, solid = boxed(layer.rgba())
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    rgb[~solid] = rgb[solid].mean(axis=0)
    q = Image.fromarray(rgb).quantize(colors=28, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE).convert("RGB")
    return Image.fromarray(np.dstack([np.asarray(q), np.where(solid, 255, 0).astype(np.uint8)]), "RGBA")


LW, LH = 128, 72    # the fallen figure, in grid pixels: 160 x 90 cm


def turned(rgba, degrees):
    """A layer turned about its middle, colours kept clean at the edge."""
    flat = np.dstack([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3] * 255.0])
    planes = [np.asarray(Image.fromarray(flat[..., k].astype(np.float32), "F").rotate(degrees, Image.BICUBIC, expand=True)) for k in range(4)]
    alpha = np.clip(planes[3] / 255.0, 0, 1)
    color = np.dstack(planes[:3]) / np.maximum(alpha[..., None], 1e-3)
    return np.dstack([np.clip(color, 0, 255), alpha])


def lying(key):
    """Mom on the kitchen floor, seen from above: curled on her side, knees drawn up, one arm along the
    floor, the other hand pressed to her chest, a slipper lost. The head is the portrait's, turned."""
    body = BODY[key]
    spec = dict(look(key), blink=True, expression="worried")
    px = SS * CM
    W, H = LW * SS, LH * SS
    R = 11.6 * px
    cloth, skin, inner = pp.rgb(spec["cloth"]), pp.rgb(spec["skin"]), pp.rgb(spec["inner"])
    skirt, shoes = pp.rgb(body["trousers"]), pp.rgb(body["shoes"])
    canvas = np.zeros((H, W, 4), np.float32)

    def at(*pts):
        return [(x * px, y * px) for x, y in pts]

    def palm(p, x, y, dx, dy):
        """A hand lying open: the palm and four short fingers pointing along (dx, dy)."""
        for k, long in ((-1.5, 9.5), (-0.5, 11.5), (0.5, 11), (1.5, 8.5)):
            ox, oy = -dy * k * 2.6, dx * k * 2.6
            limb(p, at((x + ox * 0.8, y + oy * 0.8), (x + ox * 1.5 + dx * long, y + oy * 1.5 + dy * long)), 2.2 * px, skin * (0.9 if k in (-1.5, 0.5) else 1.02))
        limb(p, at((x, y), (x - dy * -7 + dx * 2, y - dx * 7 + dy * 2)), 2.6 * px, skin * 0.95)
        p.shaded(p.ellipse(x * px, y * px, 4.6 * px, 4.6 * px), skin, 2 * px)

    def under(p):
        # The arm she fell on lies along the floor, past her head.
        limb(p, at((50, 50), (37, 66), (24, 71)), 9 * px, cloth * 0.84)
        palm(p, 17.5, 73, -0.96, 0.24)
        # The far leg, then the near one: shins first, the skirt over the knees.
        for hip, knee, ankle, tone in (((98, 34), (127, 47), (147, 28), 0.88), ((96, 44), (120, 64), (143, 55), 1.0)):
            limb(p, at(knee, ankle), 8.4 * px, skin * 0.95 * tone)
        # One slipper on, one bare foot.
        p.shaded(p.ellipse(149.5 * px, 26 * px, 5 * px, 7.6 * px), shoes, 2.4 * px)
        p.shaded(p.ellipse(146.5 * px, 57.5 * px, 4.6 * px, 7.2 * px), skin * 0.98, 2.2 * px)

    def middle(p):
        cover = p.polygon(at((90, 18), (104, 19), (123, 32), (139, 42), (133, 52), (131, 66), (121, 76), (108, 70), (93, 59), (86, 50)))
        cover = np.clip((pp.box_blur(cover, 3 * px) - 0.42) * 8, 0, 1)
        folds = 2.6 * np.sin((p.yy * 0.9 - p.xx * 0.55) / (3.1 * px)) * cover
        p.shaded(cover, skirt, 6 * px, extra=folds)
        # The crease between the knees.
        p.paint(p.line(at((100, 48), (118, 51), (133, 53)), 2.2 * px) * 0.55, skirt * 0.55)
        torso = p.polygon(at((44, 24), (54, 17), (66, 21), (80, 24), (92, 19), (99, 25), (98, 47), (92, 58), (78, 54), (62, 58), (49, 57), (41, 44)))
        torso = np.clip((pp.box_blur(torso, 3 * px) - 0.42) * 8, 0, 1)
        folds = 2.2 * np.sin((p.xx + p.yy * 0.5) / (3.4 * px)) * torso
        p.shaded(torso, cloth, 7 * px, extra=folds)
        # The blouse in the open cardigan, on the side turned to the floor.
        blouse = p.polygon(at((42, 38), (52, 41), (68, 46), (92, 47), (92, 55), (78, 53), (60, 56), (47, 53)))
        p.shaded(np.clip((pp.box_blur(blouse, 1.5 * px) - 0.42) * 8, 0, 1) * torso, inner, 3 * px)
        p.shaded(p.line(at((38, 38), (47, 42)), 10 * px), skin * 0.9, 3 * px)

    def front(p):
        # The upper arm folds over: the hand holds the front of the blouse.
        arm = at((54, 26), (81, 33), (68, 50))
        p.paint(p.line([(x + 1.2 * px, y + 2.4 * px) for x, y in arm], 13.5 * px) * (p.yy < 54.5 * px) * 0.5, cloth * 0.42)
        limb(p, arm, 10.5 * px, cloth * 1.1, 3.4 * px)
        limb(p, at((66, 50), (61, 50)), 6.4 * px, skin * 0.98)
        for k in range(4):
            limb(p, at((61, 46.6 + k * 2.4), (55, 45.4 + k * 2.5)), 2.3 * px, skin * (1.0 if k % 2 else 0.95))

    for part in (under, middle):
        layer = Layer(W, H)
        layer.both(part)
        over(canvas, layer.rgba(), 0, 0)

    # The head: the portrait's bust, only what is above the collar.
    side = int(R * 4)
    bust = Layer(side, side)
    bust.both(lambda p: pp.person(p, side / 2, side / 2, R, spec, seed=sum(map(ord, "pt_" + key)) % 97))
    head = bust.rgba()
    yy, xx = np.mgrid[0:side, 0:side]
    head[..., 3] *= (yy < side / 2 + R * 1.12) & ((np.abs(xx - side / 2) < R * 0.5) | (yy < side / 2 + R * 0.86) | (head[..., :3].sum(axis=2) < 210))
    head = turned(head, 104)
    over(canvas, head, int(27 * px - head.shape[1] / 2), int(37 * px - head.shape[0] / 2))

    layer = Layer(W, H)
    layer.both(front)
    over(canvas, layer.rgba(), 0, 0)

    rgb, solid = boxed(canvas)
    rgb = np.clip(rgb * (1.0 + np.random.default_rng(3).normal(0, 0.012, solid.shape + (1,))), 0, 255).astype(np.uint8)
    out = np.zeros(solid.shape + (4,), np.uint8)
    # The face keeps its own palette, as in the standing figure.
    face = np.zeros_like(solid)
    face[:, :int(40 * CM)] = True
    face[int(58 * CM):] = False
    for region, colors in ((face, 30), (~face, 30)):
        mask = solid & region
        part = np.where(mask[..., None], rgb, rgb[mask].mean(axis=0).astype(np.uint8))
        q = Image.fromarray(part.astype(np.uint8)).quantize(colors=colors, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE).convert("RGB")
        out[mask] = np.dstack([np.asarray(q), np.full(solid.shape, 255, np.uint8)])[mask]
    return Image.fromarray(out, "RGBA")


def portrait(key):
    return portraits.portrait(key, look(key), portraits.CAST[key][2])


def enlarged(img):
    return img.resize((img.width * UP, img.height * UP), Image.NEAREST)


def job(work):
    """One file: a figure's three frames, Mom on the floor, someone's back, or a portrait."""
    kind, key = work
    if kind == "figure":
        strip = pixels([figure(key, f) for f in ("still", "talk", "blink")], key)
        enlarged(strip).save(os.path.join(TEX, f"T_St_Fig_{key}.png"), optimize=True)
        return key, strip.crop((0, 0, GW, GH))
    if kind == "down":
        img = lying(key)
        enlarged(img).save(os.path.join(TEX, f"T_St_Fig_{key}_down.png"), optimize=True)
        return key + "_down", img
    if kind == "back":
        img = passenger(key)
        enlarged(img).save(os.path.join(TEX, f"T_St_Back_{key}.png"), optimize=True)
        return "back_" + key, img
    img = portrait(key)
    img.save(os.path.join(SPRITES, f"pt_st_{key}.png"), optimize=True)
    return "pt_" + key, None


def main():
    sheet_path = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else None
    os.makedirs(TEX, exist_ok=True)
    work = [("figure", k) for k in BODY] + [("down", "mom")] + [("back", k) for k in PASSENGERS] + [("portrait", k) for k in portraits.CAST]
    with Pool(min(6, os.cpu_count() or 2)) as pool:
        made = dict(pool.imap_unordered(job, work))
    print("wrote", ", ".join(sorted(made)))
    if sheet_path:
        k = 4
        shown = [(key, f) for key, f in sorted(made.items()) if f is not None]
        sheet = Image.new("RGB", (sum(f.width * k + 12 for _, f in shown) + 20, GH * k + 40), (96, 92, 100))
        x = 12
        for key, f in shown:
            big = f.resize((f.width * k, f.height * k), Image.NEAREST)
            sheet.paste(big, (x, 20 + GH * k - big.height), big)
            ImageDraw.Draw(sheet).text((x, 6), key, fill=(255, 255, 255))
            x += big.width + 12
        sheet.save(sheet_path)
        print(sheet_path)


if __name__ == "__main__":
    main()
