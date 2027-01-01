"""Portraits, Yuna's video call and the photographs, in the game's ink look.

    python3 Tools/ArtGen/portrait_art.py [--out DIR] [--work DIR] [--keep] [name ...]

Three steps: the pictures people wear (story_faces.py, with heavier lines and larger eyes), their busts
(blender/portraits.py), and the finished pieces: painted backdrops, the hotel room, the photographs.
Names are file names without ".png" (pt_jiwoo, vc_yuna, vc_siwoo, chat_siwoo_selfie, photos, strip, anchor); none means everything.
Without --out the pictures go to their places under Assets.
"""
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import portrait_cast as who  # noqa: E402
import story_cast as cast  # noqa: E402
import story_faces as faces  # noqa: E402

who.merge()
ASSETS = os.path.join(HERE, "..", "..", "Assets", "_Game")
BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
INK = (33, 28, 43)
rgb = faces.rgb
mix = faces.mix


# ---------------------------------------------------------------- the pictures they wear

PEN = 1.0           # how much heavier than on a figure the pen draws a face
_line = faces.Sheet.line


def _heavy(self, points, width, colour=faces.INK, **kw):
    width = [w * PEN for w in width] if isinstance(width, (list, tuple)) else width * PEN
    _line(self, points, width, colour, **kw)


faces.Sheet.line = _heavy
_face = faces.face


def face(key, frame):
    """story_faces.face, with what only the portraits have: stubble, tired eyes, a crooked smile."""
    global PEN
    PEN = 1.55
    img = _face(key, frame)
    PEN = 1.0
    look = cast.CAST[key]
    f = {**faces.FACE, **look.get("face", {})}
    k = img.width / (cast.FACE_METRES * 1000)

    def at(x, y):
        return ((x + cast.FACE_METRES * 500) * k, img.height - (y - cast.FACE_LOW * 1000) * k)
    skin = rgb(look["colours"]["skin"])

    def wash(points, colour, alpha, blur):
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).polygon([at(*p) for p in faces.curve(points + points[:1], 90)], fill=int(255 * alpha))
        img.paste(Image.new("RGB", img.size, colour), (0, 0), mask.filter(ImageFilter.GaussianBlur(blur * k)))

    stubble = look.get("stubble", 0)
    if stubble:
        y = f["mouth_y"]
        shade = mix(skin, (78, 76, 92), 0.62)
        wash([(-52, 58), (-38, 22), (-18, 3), (0, -1), (18, 3), (38, 22), (52, 58), (38, 48), (24, y + 3), (8, y - 8), (-8, y - 8), (-24, y + 3), (-38, 48)], shade, stubble * 0.34, 5.0)
        wash([(-19, y + 4), (-7, y + 14), (0, y + 12), (7, y + 14), (19, y + 4), (0, y + 6)], shade, stubble * 0.34, 2.0)
        # A scatter of short hairs over it, so it is stubble and not a smudge.
        d = ImageDraw.Draw(img)
        r = random.Random(key)
        dot = mix(skin, (50, 40, 48), 0.55 * min(1, stubble + 0.2))
        for _ in range(int(260 * stubble)):
            x = r.uniform(-34, 34)
            yy = r.uniform(6, y + 14) if abs(x) < 18 else r.uniform(8 + abs(x) * 0.6, 44)
            if y - 10 < yy < y + 6 and abs(x) < 22:
                continue
            px, py = at(x, yy)
            d.line([(px, py), (px + 0.3 * k, py + 1.2 * k)], fill=dot, width=max(1, int(0.9 * k)))
    if f.get("under"):
        ex, ey = f["eye"]
        d = ImageDraw.Draw(img)
        for sd in (-1, 1):
            wash([(sd * (ex - 13), ey - 9), (sd * ex, ey - 17), (sd * (ex + 13), ey - 9), (sd * ex, ey - 11)], mix(skin, (112, 70, 112), 0.5), f["under"], 1.5)
            pts = faces.curve([(sd * (ex - 11), ey - 11.5), (sd * ex, ey - 15), (sd * (ex + 11), ey - 11)], 30)
            d.line([at(*p) for p in pts], fill=mix(skin, (80, 40, 50), 0.6), width=int(1.4 * k))
    if f.get("hollow"):
        # Cheeks that have sunk: a shade under each cheekbone and the crease along it.
        d = ImageDraw.Draw(img)
        for sd in (-1, 1):
            wash([(sd * 52, 72), (sd * 34, 60), (sd * 24, 40), (sd * 28, 24), (sd * 40, 34), (sd * 54, 56)], mix(skin, (130, 66, 70), 0.55), 0.45 * f["hollow"], 3.0)
            pts = faces.curve([(sd * 50, 68), (sd * 37, 55), (sd * 30, 38)], 30)
            d.line([at(*p) for p in pts], fill=mix(skin, (96, 48, 48), 0.5), width=int(1.3 * k), joint="curve")
    if f.get("smirk") and frame in (0, 1):
        d = ImageDraw.Draw(img)
        y, w = f["mouth_y"], f["mouth_w"]
        line = mix(skin, (60, 24, 30), 0.85)
        pts = faces.curve([(w * 0.55, y + 0.6), (w * 1.02, y + f["smile"] + 1.2), (w * 1.20, y + f["smile"] + 5.0)], 24)
        d.line([at(*p) for p in pts], fill=line, width=int(2.0 * k), joint="curve")
    return img


faces.face = face


def cable(s, mid, z0, z1, line, knit):
    for side in (-1, 1):
        s.line([(mid + side * 19, z0), (mid + side * 19, (z0 + z1) / 2), (mid + side * 19, z1)], 3.0, knit, taper=(0, 0))
    z = z0
    while z < z1:
        s.line([(mid - 12, z), (mid - 9, z + 14), (mid + 9, z + 30), (mid + 12, z + 44)], 3.2, line, taper=(0.05, 0.05), alpha=0.8)
        z += 40


def letters(s, text, z, size, colour):
    """Heavy lettering centred at height z (millimetres), `size` millimetres high, mirrored."""
    f = ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", int(size * s.k * 1.12), index=16)
    x0, y0, x1, y1 = f.getbbox(text)
    mask = Image.new("L", (x1 - x0 + 4, y1 - y0 + 4), 0)
    ImageDraw.Draw(mask).text((2 - x0, 2 - y0), text, font=f, fill=255)
    mask = mask.transpose(Image.FLIP_LEFT_RIGHT)
    x, y = s.at((0, z))
    s.img.paste(Image.new("RGB", mask.size, colour), (int(x - mask.width / 2), int(y - mask.height / 2)), mask)
    s.d = ImageDraw.Draw(s.img)


def drawing(outfit):
    """What is drawn on the cloth, in millimetres; the chin is at portrait_cast.CHIN."""
    c = who.CHIN * 1000

    def draw(s, col):
        cloth = col["cloth"]
        seam = mix(cloth, INK, 0.50)
        soft = mix(cloth, INK, 0.24)
        lift = mix(cloth, (255, 240, 220), 0.14)

        def stroke(points, width=2.6, colour=seam, alpha=1.0, taper=(0.1, 0.3)):
            s.line([(x, c + z) for x, z in points], width, colour, taper=taper, alpha=alpha)

        for sd in (-1, 1):
            if outfit not in ("vest", "gown", "dress"):
                # The seam where the sleeve is set in, and a fold under the arm.
                stroke([(sd * 118, -88), (sd * 140, -140), (sd * 136, -250)], 2.8, soft, taper=(0.3, 0.3))
                stroke([(sd * 134, -170), (sd * 110, -196), (sd * 92, -204)], 3.0, seam, 0.8, (0.05, 0.9))
        if outfit == "padded":
            # The school's name across the chest, written backwards: the picture was taken in a mirror.
            letters(s, "\ud55c\uc6b8\uace0", c - 128, 56, (240, 232, 214))
            letters(s, "HANUL HIGH", c - 179, 29, (240, 232, 214))
            stroke([(-92, -200), (0, -201), (92, -200)], 5.0, (214, 160, 62), taper=(0, 0))
            return
        if outfit in ("field", "neckerchief"):
            for sd in (-1, 1):
                stroke([(sd * 118, -88), (sd * 140, -140), (sd * 136, -250)], 2.8, soft, taper=(0.3, 0.3))
            return
        if outfit == "checked":
            # A brown shirt's checks: broad darker bands both ways, a thin pale line between them.
            dark, pale = mix(cloth, INK, 0.40), mix(cloth, (236, 214, 176), 0.50)
            for i in range(-9, 10):
                s.line([(i * 34, c - 440), (i * 34, c - 220), (i * 34, c - 20)], 8.0, dark, taper=(0, 0), alpha=0.55)
                s.line([(i * 34 + 17, c - 440), (i * 34 + 17, c - 220), (i * 34 + 17, c - 20)], 2.0, pale, taper=(0, 0), alpha=0.75)
            for j in range(13):
                z = c - 30 - j * 34
                s.line([(-320, z), (0, z), (320, z)], 8.0, dark, taper=(0, 0), alpha=0.55)
                s.line([(-320, z - 17), (0, z - 17), (320, z - 17)], 2.0, pale, taper=(0, 0), alpha=0.75)
            return
        if outfit == "sweater":
            for sd in (-1, 1):
                cable(s, sd * 52, c - 420, c - 120, seam, soft)
        elif outfit == "knit":
            for i in range(-13, 14):
                stroke([(i * 17, -115 - abs(i) * 1.0), (i * 17.5, -250), (i * 18, -420)], 2.2, soft, 0.7, (0.15, 0))
        elif outfit == "sweatshirt":
            for sd in (-1, 1):
                stroke([(sd * 62, -48), (sd * 108, -120), (sd * 124, -230)], 3.4, seam, taper=(0.02, 0.2))
            s.dot((0, c - 150), 25, lift)
            s.dot((0, c - 150), 15, mix(cloth, INK, 0.12))
        elif outfit in ("shirt", "workshirt", "uniform", "apron"):
            for x in (-13, 13):
                stroke([(x, -105), (x, -250), (x, -420)], 2.4, soft, taper=(0, 0))
        elif outfit in ("workjacket", "leather", "blazer", "hoodie"):
            for sd in (-1, 1):
                stroke([(sd * 60, -255), (sd * 88, -252), (sd * 118, -256)], 3.4, seam, taper=(0.02, 0.02))
            if outfit == "leather":
                shine = mix(cloth, (170, 170, 196), 0.42)
                for sd in (-1, 1):
                    stroke([(sd * 150, -105), (sd * 172, -150), (sd * 178, -260)], 9.0, shine, 0.85, (0.4, 0.5))
                    stroke([(sd * 100, -135), (sd * 112, -190), (sd * 104, -270)], 5.0, shine, 0.7, (0.4, 0.5))
            if outfit == "hoodie":
                stroke([(-80, -300), (-55, -235), (0, -232), (55, -235), (80, -300)], 3.0, seam)
        elif outfit == "cardigan":
            for i in range(-9, 10):
                if abs(i) > 2:
                    stroke([(i * 19, -100), (i * 19.5, -260), (i * 20, -420)], 2.2, soft, 0.65, (0.3, 0))
        elif outfit == "gown":
            for sd in (-1, 1):
                for x in (80, 120, 160):
                    stroke([(sd * x, -110 - (x - 80)), (sd * (x + 6), -260), (sd * (x + 14), -440)], 4.0, mix(cloth, (150, 140, 180), 0.28), 0.9, (0.3, 0))
    return draw


def textures(work, names):
    """Everybody's picture, into work/Textures under the names blender/portraits.py looks for."""
    folder = os.path.join(work, "Textures")
    os.makedirs(folder, exist_ok=True)
    for name in names:
        if name in who.STORY:
            spec = who.STORY[name]
            key = cast.WEARS.get(spec["figure"], spec["figure"])
            look = cast.CAST[key]
            kept = look["face"]
            f = {**faces.FACE, **kept, **spec["face"]}
            f.update(eye_w=f["eye_w"] * 1.07, eye_h=f["eye_h"] * 1.12, iris=f["iris"] * 1.10)
            look["face"] = f
            faces.picture(key).save(os.path.join(folder, "T_St_P_%s.png" % key))
            look["face"] = kept
        else:
            faces.GARMENTS[(name, "cloth")] = drawing(who.CAST[name]["outfit"][0])
            faces.picture(name).save(os.path.join(folder, "T_St_P_%s.png" % name))


# ---------------------------------------------------------------- painting

def brush(d, points, colour, seed, rough=5.0, step=14.0):
    """A flat shape whose edge looks laid on with a dry brush."""
    r = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        dx, dy = (x1 - x0), (y1 - y0)
        l = math.hypot(dx, dy) or 1
        for i in range(n):
            t = i / n
            j = r.uniform(-rough, rough) if i else 0
            out.append((x0 + dx * t - dy / l * j, y0 + dy * t + dx / l * j))
    d.polygon(out, fill=colour)


def grain(img, seed, amount=5.0, tooth=2):
    """A faint paper grain."""
    w, h = img.size
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h // tooth + 1, w // tooth + 1))
    n = np.kron(n, np.ones((tooth, tooth)))[:h, :w]
    a = np.asarray(img.convert("RGB")).astype(np.float32) + n[:, :, None] * amount * 0.6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def backdrop(size, bg, seed):
    """Two or three flat tones: light where the lamp is, shadow low on the far side."""
    base, deep, light = (rgb(h) for h in who.BG[bg])
    s = size
    img = Image.new("RGB", (s, s), base)
    d = ImageDraw.Draw(img)
    u = s / 1024
    r = random.Random(seed)
    brush(d, [(-40 * u, -40 * u), ((690 + r.uniform(-60, 60)) * u, -40 * u), (430 * u, 260 * u), (150 * u, (640 + r.uniform(-60, 60)) * u), (-40 * u, 760 * u)],
          light, seed, 9 * u, 22 * u)
    brush(d, [(1064 * u, (250 + r.uniform(-60, 60)) * u), (1064 * u, 1064 * u), ((360 + r.uniform(-60, 60)) * u, 1064 * u), (620 * u, 850 * u), (880 * u, 620 * u)],
          deep, seed + 1, 9 * u, 22 * u)
    # A few dry strokes across the joins.
    for i in range(4):
        x, y = r.uniform(0, s), r.uniform(0, s)
        c = base if i % 2 else (light if x + y < s else deep)
        for j in range(3):
            d.line([(x + j * 7 * u, y + j * 9 * u), (x + (130 + j * 5) * u, y - 90 * u + j * 9 * u)], fill=c, width=max(1, int(3 * u)))
    return img


def laid(ground, person, at=(0, 0), shadow=None):
    """A cut-out over a picture; shadow: (dx, dy, strength) of the one it throws on what is behind."""
    img = ground.convert("RGBA")
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(person, at, person)
    if shadow:
        dx, dy, k = shadow
        a = Image.new("L", img.size, 0)
        a.paste(layer.getchannel("A").point(lambda v: int(v * k)), (dx, dy))
        img.paste(Image.new("RGBA", img.size, INK + (255,)), (0, 0), a)
    img.alpha_composite(layer)
    return img.convert("RGB")


def portrait(cut, name, bg):
    s = cut.width
    img = laid(backdrop(s, bg, sum(map(ord, name))), cut, shadow=(int(s * 0.030), int(s * 0.014), 0.20))
    img = img.resize((256, 256), Image.LANCZOS)
    return grain(img, sum(map(ord, name)), 3.2, 1)


def unknown():
    """Nobody: a flat shape on a plum-grey card, and a question mark drawn by hand."""
    s = 1024
    base = (110, 100, 112)
    img = Image.new("RGB", (s, s), base)
    d = ImageDraw.Draw(img)
    brush(d, [(-40, -40), (720, -40), (420, 300), (-40, 760)], (122, 112, 124), 3, 9, 22)
    brush(d, [(1064, 260), (1064, 1064), (380, 1064), (880, 640)], (96, 86, 99), 4, 9, 22)
    dark = (43, 38, 52)

    def shape(points, colour):
        d.polygon(faces.curve(points + points[:1], 240), fill=colour)
    shape([(70, 1150), (105, 900), (215, 802), (390, 748), (512, 738), (634, 748), (809, 802), (919, 900), (954, 1150), (512, 1180)], dark)
    d.rectangle([428, 610, 596, 790], fill=dark)
    shape([(512, 92), (692, 128), (782, 262), (778, 438), (722, 600), (622, 704), (512, 740), (402, 704), (302, 600), (246, 438), (242, 262), (332, 128)], dark)
    sheet = faces.Sheet((s // 4, s // 4), (0, 0, s, s), (0, 0, 0))
    ink = (214, 204, 214)
    sheet.line([(398, 1024 - 318), (412, 1024 - 244), (478, 1024 - 204), (566, 1024 - 208), (628, 1024 - 260), (624, 1024 - 340), (570, 1024 - 396), (522, 1024 - 436), (510, 1024 - 510)],
               [44, 66, 74, 70, 62, 52], ink, taper=(0, 0), n=90)
    sheet.dot((510, 1024 - 620), 42, ink, 40)
    mark = sheet.done().resize((s, s), Image.LANCZOS)
    img.paste(Image.new("RGB", (s, s), ink), (0, 0), mark.convert("L").point(lambda v: min(255, int(v * 255 / 208))))
    return grain(img.resize((256, 256), Image.LANCZOS), 9, 3.2, 1)


# ---------------------------------------------------------------- Yuna's video call

def hotel(w, h):
    """A small room in Fukuoka at dusk: the window and the city on the left, a headboard, a warm lamp."""
    u = w / 360.0
    img = Image.new("RGB", (w, h), (150, 120, 104))
    d = ImageDraw.Draw(img)

    def P(*pts):
        return [(x * u, y * u) for x, y in pts]

    def box(x0, y0, x1, y1, fill, line=2.2, r=0):
        d.rounded_rectangle([x0 * u, y0 * u, x1 * u, y1 * u], r * u, fill=fill, outline=INK if line else None, width=int(line * u) if line else 0)

    # The wall, with the lamp's light on its right side.
    brush(d, P((168, -10), (370, -10), (370, 520), (228, 470), (196, 250)), (176, 138, 110), 11, 3 * u, 10 * u)
    brush(d, P((244, 70), (370, 40), (370, 410), (268, 380), (232, 230)), (204, 158, 112), 12, 3 * u, 10 * u)
    brush(d, P((-10, -10), (190, -10), (150, 50), (-10, 40)), (128, 102, 94), 13, 3 * u, 10 * u)
    # The window: evening sky in two bands, towers, their lit windows, the frame.
    box(-12, 52, 112, 372, (86, 88, 138), 0)
    box(-12, 180, 112, 372, (132, 104, 140), 0)
    box(-12, 250, 112, 372, (206, 132, 118), 0)
    r = random.Random(4)
    for x, y, ww in ((-8, 232, 30), (20, 262, 24), (42, 206, 26), (66, 250, 22), (86, 228, 30)):
        box(x, y, x + ww, 372, (50, 46, 74), 0)
        for wy in range(int(y) + 8, 366, 13):
            for wx in range(int(x) + 4, int(x + ww) - 5, 8):
                if r.random() < 0.34:
                    box(wx, wy, wx + 3.6, wy + 5, (248, 208, 124) if r.random() < 0.8 else (190, 220, 232), 0)
    # A tower with a red light.
    d.line(P((55, 206), (55, 180)), fill=(50, 46, 74), width=int(2.4 * u))
    d.ellipse([52.4 * u, 176 * u, 57.6 * u, 181 * u], fill=(236, 96, 84))
    for x0, x1 in ((-12, 8), (52, 58), (104, 114)):
        if x0 != 52:
            box(x0, 46, x1, 378, (74, 56, 52))
    d.line(P((55, 52), (55, 180)), fill=(74, 56, 52), width=int(4 * u))
    box(-12, 42, 118, 56, (74, 56, 52))
    box(-12, 370, 122, 386, (92, 70, 62))
    # The curtain, drawn back.
    d.polygon(P((102, 30), (146, 30), (138, 200), (150, 420), (146, 560), (104, 560), (112, 380), (108, 190)), fill=(142, 74, 72), outline=INK)
    for x, x2 in ((116, 120), (130, 136)):
        d.line(P((x, 40), (x + 2, 210), (x2, 420), (x2 - 4, 556)), fill=(112, 56, 62), width=int(5 * u))
    d.line(P((102, 30), (108, 190), (112, 380), (104, 560)), fill=INK, width=int(2.2 * u))
    d.line(P((146, 30), (138, 200), (150, 420), (146, 560)), fill=INK, width=int(2.2 * u))
    # A framed print.
    box(292, 96, 350, 170, (232, 220, 196))
    box(300, 104, 342, 162, (112, 140, 150), 1.4)
    d.polygon(P((300, 150), (316, 128), (328, 142), (334, 134), (342, 144), (342, 162), (300, 162)), fill=(70, 92, 104))
    d.ellipse([326 * u, 110 * u, 337 * u, 121 * u], fill=(236, 190, 126))
    # The lamp on the night table.
    for rad, col in ((74, (214, 166, 114)), (54, (228, 180, 120))):
        d.ellipse([(326 - rad) * u, (318 - rad) * u, (326 + rad) * u, (318 + rad) * u], fill=col)
    d.polygon(P((302, 290), (350, 290), (364, 346), (288, 346)), fill=(252, 222, 160), outline=INK)
    d.line(P((302, 290), (350, 290), (364, 346), (288, 346), (302, 290)), fill=INK, width=int(2.4 * u), joint="curve")
    box(321, 346, 331, 418, (120, 92, 70))
    box(306, 414, 346, 426, (120, 92, 70), 2.2, 4)
    # The headboard, padded, and the bed.
    box(84, 430, 380, 640, (104, 78, 88), 2.6, 22)
    box(96, 442, 368, 640, (122, 90, 100), 1.6, 16)
    for x in (164, 232, 300):
        d.line(P((x, 446), (x, 640)), fill=(92, 68, 80), width=int(3 * u))
    box(292, 428, 372, 446, (96, 74, 62), 2.2)
    box(214, 560, 352, 660, (232, 222, 208), 2.4, 30)
    box(-20, 590, 380, 740, (214, 198, 186), 2.6, 24)
    d.line(P((-10, 634), (110, 622), (240, 640), (370, 626)), fill=(170, 152, 150), width=int(3 * u))
    # Out of the camera's focus, a little.
    return img.filter(ImageFilter.GaussianBlur(0.55 * u))


def video(work, out):
    """vc_yuna and its frames (see VideoCall in ConversationData.cs), 360 x 720."""
    name = "vc_yuna"
    cut = os.path.join(work, "cut")
    info = json.load(open(os.path.join(cut, name + ".json")))
    size = (360, 720)
    over = Image.open(os.path.join(cut, name + ".png")).size
    k = size[0] / over[0]
    room = hotel(over[0], over[1])
    frames = {}
    for suffix in ("", "_blink", "_talk", "_talk2", "_wave1", "_wave2", "_wave3"):
        person = Image.open(os.path.join(cut, name + suffix + ".png")).convert("RGBA")
        frames[name + suffix] = on_a_phone(laid(room, person, shadow=(34, 16, 0.22)), size)
    fake(frames, name, info, k, size)
    for n, a in frames.items():
        Image.fromarray(a).save(os.path.join(out, n + ".png"), optimize=True)


def on_a_phone(img, size):
    """The picture of a phone: grain, the same on every frame, and a little darker to the corners."""
    a = np.asarray(img.resize(size, Image.LANCZOS)).astype(np.float32)
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    d = ((xx - size[0] / 2) / size[0]) ** 2 + ((yy - size[1] * 0.42) / size[1]) ** 2
    a = a * (1 - 0.34 * np.clip(d - 0.08, 0, 1))[:, :, None] + np.random.default_rng(7).normal(0, 2.2, (size[1], size[0], 1))
    return np.clip(a, 0, 255).astype(np.uint8)


def fake(frames, name, info, k, size):
    """Adds the faked waves and the glitch to a call's frames."""
    # A faked face is pasted over whatever is in front of it: the hand vanishes behind it.
    still = frames[name]
    left, right, brow, chin = (np.array(info[n]) * k for n in ("left", "right", "brow", "chin"))
    cx = (left[0] + right[0]) / 2
    top, low = brow[1] - 8, chin[1] + 1
    cy, rx, ry = (top + low) / 2, (right[0] - left[0]) / 2 * 0.95, (low - top) / 2
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32)

    def oval(grow, jag):
        return ((xx - cx - jag) / (rx + grow)) ** 2 + ((yy - cy) / (ry + grow)) ** 2 <= 1.0

    def tear(seed):
        """How far each row of the pasted face slips sideways: a few pixels, in short runs."""
        r = np.random.default_rng(seed)
        rows = np.zeros(size[1])
        y = 0
        while y < size[1]:
            run = int(r.integers(3, 9))
            rows[y:y + run] = r.choice([-5, -3, -1, 0, 1, 3, 5])
            y += run
        return rows[:, None].astype(np.float32)

    for i in (1, 2, 3):
        a = frames["%s_wave%d" % (name, i)].copy()
        jag = tear(20 + i)
        inner = oval(0, jag)
        pasted = np.roll(still, 2, axis=1)
        a[inner] = pasted[inner]
        # The seam: a thin rim that picks up colour where the two pictures do not meet.
        rim = inner & ~oval(-2.5, jag)
        fringe = np.roll(still, -3, axis=1).astype(np.int32) + np.array([34, -8, 26])
        a[rim] = np.clip(a[rim].astype(np.int32) * 0.45 + fringe[rim] * 0.55, 0, 255)
        a[rim & ((yy.astype(int) // 3) % 4 == 0)] = np.clip(fringe[rim & ((yy.astype(int) // 3) % 4 == 0)], 0, 255)
        frames["%s_fake_wave%d" % (name, i)] = a

    g = still.copy()
    around = oval(14, 0)
    for j, (at, tall, slip) in enumerate(((0.06, 7, 11), (0.30, 4, -8), (0.52, 10, 7), (0.78, 5, -12), (0.93, 3, 9))):
        y0 = int(top - 14 + (low - top + 28) * at)
        band = around & (yy >= y0) & (yy < y0 + tall)
        moved = np.roll(still, slip, axis=1)
        moved[:, :, 0] = np.roll(moved[:, :, 0], 4, axis=1)
        moved[:, :, 2] = np.roll(moved[:, :, 2], -4, axis=1)
        g[band] = moved[band]
    rim = oval(1, 0) & ~oval(-2, 0) & ((yy.astype(int) // 2) % 3 == 0)
    g[rim] = np.clip(g[rim].astype(np.int32) + np.array([42, -10, 32]), 0, 255)
    frames[name + "_fake_glitch"] = g


# ---------------------------------------------------------------- Siwoo's selfie, and the call made from it

def storeroom(w, h):
    """A dark storeroom: a concrete wall, pipes, a bare bulb behind the caller, cardboard boxes."""
    u = w / 360.0
    img = Image.new("RGB", (w, h), (62, 62, 68))
    d = ImageDraw.Draw(img)

    def box(x0, y0, x1, y1, fill, line=2.2, r=0):
        d.rounded_rectangle([x0 * u, y0 * u, x1 * u, y1 * u], r * u, fill=fill, outline=INK if line else None, width=int(line * u) if line else 0)

    def seg(points, fill, width):
        d.line([(x * u, y * u) for x, y in points], fill=fill, width=int(width * u), joint="curve")
    # The bulb's light on the wall, in rings, then the stains and cracks of old concrete.
    bx, by = 292, 122
    for rad, col in ((170, (78, 74, 74)), (112, (98, 89, 80)), (68, (122, 108, 90)), (38, (152, 132, 102))):
        d.ellipse([(bx - rad) * u, (by - rad) * u, (bx + rad) * u, (by + rad) * u], fill=col)
    r = random.Random(12)
    for _ in range(420):
        x, y, s = r.uniform(0, 360), r.uniform(0, 600), r.uniform(0.6, 2.0)
        c = img.getpixel((min(w - 1, int(x * u)), min(h - 1, int(y * u))))
        d.ellipse([(x - s) * u, (y - s) * u, (x + s) * u, (y + s) * u], fill=tuple(int(v * r.choice((0.82, 1.14))) for v in c))
    for y in (232, 448):
        seg([(-10, y), (370, y - 4)], (50, 50, 57), 2.4)
    seg([(34, 232), (44, 268), (36, 290), (48, 330)], (44, 44, 52), 1.8)
    # Pipes: two along the top, one down the left with its valve.
    for y, tall, col in ((34, 16, (112, 92, 80)), (62, 9, (80, 100, 100))):
        box(-10, y, 370, y + tall, col)
        seg([(0, y + 3.5), (360, y + 3.5)], tuple(min(255, v + 30) for v in col), 2.4)
        for x in (66, 214):
            box(x, y - 3, x + 9, y + tall + 3, (66, 62, 66))
    box(30, 40, 46, 600, (112, 92, 80))
    seg([(34.5, 76), (34.5, 596)], (142, 122, 108), 2.6)
    for y in (150, 390):
        box(26, y, 50, y + 10, (66, 62, 66))
    d.ellipse([20 * u, 266 * u, 56 * u, 302 * u], outline=(150, 74, 62), width=int(6 * u))
    seg([(22, 284), (54, 284)], (150, 74, 62), 4)
    seg([(38, 268), (38, 300)], (150, 74, 62), 4)
    # The bare bulb on its cord.
    seg([(bx, -10), (bx + 1, by - 24)], INK, 3)
    box(bx - 7, by - 26, bx + 9, by - 10, (92, 86, 80))
    d.ellipse([(bx - 13) * u, (by - 12) * u, (bx + 15) * u, (by + 20) * u], fill=(255, 232, 166), outline=INK, width=int(2.2 * u))
    d.ellipse([(bx - 5) * u, (by - 2) * u, (bx + 6) * u, (by + 10) * u], fill=(255, 252, 232))
    for a in (20, 60, 120, 160):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        seg([(bx + 1 + ca * 24, by + 4 + sa * 24), (bx + 1 + ca * 33, by + 4 + sa * 33)], (232, 202, 140), 2.2)
    # Cardboard boxes, stacked: tape, a flap, a label.
    for x0, y0, x1, y1, tone in ((-20, 366, 92, 452, 0), (-8, 450, 118, 560, 1), (-30, 558, 104, 730, 0), (266, 322, 372, 398, 1), (252, 396, 380, 520, 0), (270, 518, 380, 730, 1)):
        col = ((142, 108, 76), (122, 92, 66))[tone]
        box(x0, y0, x1, y1, col, 2.4, 3)
        box(x0 + 2, y0 + 2, x1 - 2, y0 + 16, tuple(min(255, v + 18) for v in col), 1.4)
        mx = (x0 + x1) / 2
        box(mx - 9, y0 + 2, mx + 9, y0 + 34, (176, 150, 104), 1.2)
        box(x0 + 18, y1 - 34, x0 + 50, y1 - 16, (196, 186, 164), 1.2)
        for i in range(3):
            seg([(x0 + 22, y1 - 29 + i * 4.5), (x0 + 44 - 5 * i, y1 - 29 + i * 4.5)], (90, 76, 64), 1.3)
    return img.filter(ImageFilter.GaussianBlur(0.55 * u))


def call_siwoo(work, out):
    """vc_siwoo and its frames, 360 x 720; the honest waves are only used to fake the others."""
    name, cut, size = "vc_siwoo", os.path.join(work, "cut"), (360, 720)
    info = json.load(open(os.path.join(cut, name + ".json")))
    over = Image.open(os.path.join(cut, name + ".png")).size
    room = storeroom(over[0], over[1])
    frames = {}
    for suffix in ("", "_blink", "_talk", "_talk2", "_wave1", "_wave2", "_wave3"):
        person = Image.open(os.path.join(cut, name + suffix + ".png")).convert("RGBA")
        frames[name + suffix] = on_a_phone(laid(room, person), size)
    fake(frames, name, info, size[0] / over[0], size)
    for n, a in frames.items():
        if not n.startswith(name + "_wave"):
            Image.fromarray(a).save(os.path.join(out, n + ".png"), optimize=True)


def washroom(w, h):
    """A school's washroom as the mirror shows it (so its notice reads backwards): tiles, stall doors, a window."""
    u = w / 480.0
    img = Image.new("RGB", (w, h), (214, 208, 190))
    d = ImageDraw.Draw(img)

    def box(x0, y0, x1, y1, fill, line=2.0, r=0):
        d.rounded_rectangle([x0 * u, y0 * u, x1 * u, y1 * u], r * u, fill=fill, outline=INK if line else None, width=int(line * u) if line else 0)
    r = random.Random(8)
    for j in range(13):
        for i in range(19):
            c = mix((220, 214, 196), (198, 194, 180), r.random())
            if j == 6:
                c = (84, 128, 124)
            box(i * 27 - 8, j * 26 - 6, i * 27 + 17.5, j * 26 + 18.5, c, 0)
    # Stall doors on the left, their locks and number plates.
    box(-10, 58, 130, 330, (112, 138, 134), 2.4)
    for x0 in (-6, 62):
        box(x0, 68, x0 + 62, 312, (92, 126, 124), 2.0, 2)
        box(x0 + 6, 80, x0 + 56, 178, (102, 138, 134), 1.4, 2)
        d.ellipse([(x0 + 48) * u, 190 * u, (x0 + 56) * u, 198 * u], fill=(190, 192, 196), outline=INK, width=int(1.6 * u))
    # A frosted window on the right with the evening in it.
    box(372, 20, 470, 130, (120, 96, 82), 2.4)
    box(380, 28, 462, 122, (176, 190, 206), 1.6)
    box(380, 84, 462, 122, (222, 172, 134), 0)
    box(418, 28, 424, 122, (120, 96, 82), 1.4)
    # The notice, mirrored with everything else.
    sign = Image.new("RGB", (int(84 * u), int(52 * u)), (244, 236, 214))
    s = ImageDraw.Draw(sign)
    s.rectangle([0, 0, sign.width - 1, sign.height - 1], outline=INK, width=int(2 * u))
    s.rectangle([0, 0, sign.width - 1, int(11 * u)], fill=(176, 76, 66), outline=INK, width=int(2 * u))
    for text, y, size in (("\uc190 \uc53b\uae30", 24, 17), ("\uba3c\uc800, 30\ucd08", 41, 11)):
        f = ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", int(size * u), index=6)
        s.text((sign.width / 2, y * u), text, font=f, fill=INK, anchor="mm")
    img.paste(sign.transpose(Image.FLIP_LEFT_RIGHT), (int(280 * u), int(66 * u)))
    # The soap dispenser.
    box(318, 142, 346, 186, (232, 232, 228), 2.0, 6)
    box(326, 150, 338, 168, (120, 176, 170), 1.2, 3)
    box(328, 186, 336, 193, (150, 150, 156), 1.4)
    return img.filter(ImageFilter.GaussianBlur(0.6 * u))


def selfie(work, out):
    """The picture Siwoo took of himself in the school's mirror, 480 x 320, like the chat photos."""
    person = cutout(work, "chat_siwoo_selfie")
    w, h = person.size
    u = w / 480.0
    ground = washroom(w, h)
    img = laid(ground, person, shadow=(int(14 * u), int(8 * u), 0.18))
    d = ImageDraw.Draw(img, "RGBA")
    # The mirror: its metal frame, the light across the glass, the ledge of the basin under it.
    for x0, wide in ((414, 7), (430, 3), (22, 4)):
        d.line([(x0 * u, -10), ((x0 - 62) * u, 62 * u)], fill=(255, 255, 250, 110), width=int(wide * u))
    for rect in ([0, 0, w, 9 * u], [0, 0, 10 * u, h], [w - 10 * u, 0, w, h]):
        d.rectangle(rect, fill=(150, 154, 162), outline=INK, width=int(2 * u))
    d.line([(4 * u, 12 * u), (4 * u, h)], fill=(214, 218, 224), width=int(2 * u))
    d.rectangle([-5, 304 * u, w + 5, h + 5], fill=(226, 224, 218), outline=INK, width=int(2.4 * u))
    d.rectangle([0, 310 * u, w, h], fill=(198, 196, 192))
    d.rounded_rectangle([34 * u, 282 * u, 58 * u, 310 * u], 6 * u, fill=(214, 160, 62), outline=INK, width=int(2 * u))
    d.rectangle([42 * u, 272 * u, 50 * u, 282 * u], fill=(236, 232, 220), outline=INK, width=int(1.6 * u))
    img = img.resize((480, 320), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:320, 0:480]
    r = np.sqrt(((xx - 216) / 345.0) ** 2 + ((yy - 144) / 250.0) ** 2)
    a *= (1.05 - 0.24 * np.clip(r, 0, 1.4) ** 2.2)[:, :, None]
    grain(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 17, 3.2, 1).save(os.path.join(out, "chat_siwoo_selfie.png"), optimize=True)


# ---------------------------------------------------------------- photographs

# The people of the photographs, each cut out once: which, the turn, and the tilt of the head.
PHOTO = dict(
    fam_dad=("pt_dad", (8, 3), 2, 0), fam_halmeoni=("ph_halmeoni", (6, 4), -4, 0), fam_mom=("pt_mom", (-6, -3), 4, 0), fam_jiwoo=("pt_jiwoo", (-9, -3), -6, 0),
    grad=("ph_grad", (7, 3), 3, 0), id=("ph_id", (0, 0), 0, 0), groom=("ph_groom", (10, 6), 3, 0), bride=("ph_bride", (-10, -6), -4, 0),
    strip_j1=("pt_jiwoo", (10, 5), -6, 0), strip_y1=("pt_yuna", (-10, -5), 7, 0), strip_j2=("pt_jiwoo", (14, 8), 10, 1), strip_y2=("pt_yuna", (-12, -6), -4, 2),
    strip_j3=("pt_jiwoo", (6, 0), 0, 3), strip_y3=("pt_yuna", (-6, -2), 0, 3), strip_j4=("pt_jiwoo", (18, 12), 14, 2), strip_y4=("pt_yuna", (-18, -12), -14, 1))


def cutout(work, name):
    return Image.open(os.path.join(work, "cut", name + ".png")).convert("RGBA")


def place(img, work, name, x, chin, head, **kw):
    """Lays a person on a photograph: the middle of the face at x, the chin at `chin`, the head `head` pixels tall."""
    person = cutout(work, name)
    info = json.load(open(os.path.join(work, "cut", name + ".json")))
    k = head / (info["chin"][1] - info["top"][1])
    person = person.resize((int(person.width * k), int(person.height * k)), Image.LANCZOS)
    at = (int(x - info["chin"][0] * k), int(chin - info["chin"][1] * k))
    return laid(img, person, at, **kw)


def bouquet(img, x, y, r, seed, colours):
    """Flowers in a paper wrap, tied with a ribbon."""
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    line = max(2, int(r * 0.040))

    def shape(points, colour):
        d.polygon(points, fill=colour)
        d.line(points + points[:2], fill=INK, width=line, joint="curve")

    def turned(cx, cy, a, length, wide):
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(24):
            t = 2 * math.pi * i / 24
            u, v = math.cos(t) * length, math.sin(t) * wide
            pts.append((cx + u * ca - v * sa, cy + u * sa + v * ca))
        return pts
    paper = (232, 214, 184)
    shape([(x - r * 1.15, y - r * 0.35), (x - r * 0.35, y + r * 0.1), (x, y - r * 0.1), (x + r * 0.35, y + r * 0.1), (x + r * 1.15, y - r * 0.35),
           (x + r * 0.30, y + r * 1.15), (x - r * 0.30, y + r * 1.15)], mix(paper, (150, 120, 100), 0.25))
    for i in range(14):
        a = -math.pi + math.pi * i / 13
        shape(turned(x + math.cos(a) * r * 0.82, y - r * 0.18 + math.sin(a) * r * 0.62, a, r * 0.30, r * 0.13), (106, 134, 88) if i % 2 else (84, 112, 78))
    spots = [(-0.62, -0.18), (0.62, -0.20), (-0.30, -0.55), (0.32, -0.56), (0.0, -0.30), (-0.30, 0.0), (0.33, -0.02)]
    for i, (fx, fy) in enumerate(spots):
        cx, cy = x + fx * r, y + fy * r
        c = rgb(colours[i % len(colours)])
        turn = rnd.uniform(0, 1)
        for j in range(5):
            a = turn + 2 * math.pi * j / 5
            shape(turned(cx + math.cos(a) * r * 0.17, cy + math.sin(a) * r * 0.17, a, r * 0.19, r * 0.16), c)
        d.ellipse([cx - r * 0.14, cy - r * 0.14, cx + r * 0.14, cy + r * 0.14], fill=mix(c, (176, 92, 40), 0.55), outline=INK, width=line)
    shape([(x - r * 0.95, y + r * 0.02), (x - r * 0.10, y + r * 0.42), (x + r * 0.22, y + r * 1.72), (x - r * 0.22, y + r * 1.72)], paper)
    shape([(x + r * 0.95, y + r * 0.02), (x + r * 0.16, y + r * 0.40), (x - r * 0.18, y + r * 1.70), (x + r * 0.22, y + r * 1.72)], mix(paper, (255, 250, 240), 0.35))
    ribbon = (176, 76, 84)
    for sd in (-1, 1):
        shape(turned(x + sd * r * 0.24, y + r * 0.98, sd * 0.35, r * 0.24, r * 0.12), ribbon)
        shape([(x, y + r), (x + sd * r * 0.34, y + r * 1.45), (x + sd * r * 0.18, y + r * 1.50)], ribbon)
    d.ellipse([x - r * 0.10, y + r * 0.89, x + r * 0.10, y + r * 1.09], fill=ribbon, outline=INK, width=line)


def family(work):
    s = 1536
    img = Image.new("RGB", (s, s), (174, 198, 212))
    d = ImageDraw.Draw(img)
    brush(d, [(-40, 560), (1576, 470), (1576, 1000), (-40, 1000)], (226, 214, 188), 1, 12, 30)
    brush(d, [(-40, 900), (500, 850), (1100, 900), (1576, 860), (1576, 1576), (-40, 1576)], (150, 132, 92), 2, 10, 26)
    rnd = random.Random(5)
    for x, col in ((110, "C8653E"), (770, "D9913F"), (1420, "B8453A")):
        d.polygon([(x - 26, 1000), (x - 14, 380), (x + 14, 380), (x + 26, 1000)], fill=(94, 66, 52), outline=INK, width=6)
        blobs = [(x + rnd.uniform(-170, 170), 300 + rnd.uniform(-130, 130), rnd.uniform(90, 150)) for _ in range(9)]
        for cx, cy, r in blobs:
            d.ellipse([cx - r - 7, cy - r * 0.8 - 7, cx + r + 7, cy + r * 0.8 + 7], fill=INK)
        for cx, cy, r in blobs:
            d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=rgb(col))
        for cx, cy, r in blobs[::2]:
            d.ellipse([cx - r * 0.75, cy - r * 0.68, cx + r * 0.35, cy + r * 0.15], fill=mix(rgb(col), (255, 220, 150), 0.25))
    for i in range(46):
        x, y = rnd.uniform(0, s), rnd.uniform(960, s)
        d.ellipse([x - 11, y - 6, x + 11, y + 6], fill=rgb(("C8653E", "D9913F", "B8453A")[i % 3]))
    for name, x, chin, head in (("fam_dad", 240, 690, 350), ("fam_jiwoo", 1290, 790, 325), ("fam_halmeoni", 590, 830, 315), ("fam_mom", 945, 775, 325)):
        img = place(img, work, name, x, chin, head, shadow=(26, 12, 0.22))
    return grain(img.resize((512, 512), Image.LANCZOS), 33, 3.5, 1)


def graduation(work):
    img = backdrop(1536, "blue", 41)
    img = place(img, work, "grad", 768, 850, 520, shadow=(46, 20, 0.22))
    bouquet(img, 640, 1180, 190, 3, ("E8A9A0", "F2D27A", "F4EAD8"))
    return grain(img.resize((512, 512), Image.LANCZOS), 34, 3.5, 1)


def wedding(work):
    s = 1536
    img = Image.new("RGB", (s, s), (176, 156, 128))
    d = ImageDraw.Draw(img)
    for i in range(7):
        x = i * 232 - 40
        brush(d, [(x, -30), (x + 120, -30), (x + 108, 1100), (x + 14, 1100)], (192, 174, 144), 50 + i, 6, 30)
    brush(d, [(-40, 1090), (1576, 1090), (1576, 1576), (-40, 1576)], (120, 100, 84), 60, 6, 30)
    img = place(img, work, "groom", 540, 700, 420, shadow=(34, 16, 0.22))
    img = place(img, work, "bride", 1000, 790, 405, shadow=(34, 16, 0.22))
    bouquet(img, 900, 1190, 135, 9, ("F4EAD8", "EBD9B4", "F8F2E6"))
    a = np.asarray(img.resize((512, 512), Image.LANCZOS)).astype(np.float32)
    grey = a @ np.array([0.30, 0.59, 0.11])
    out = grey[:, :, None] * np.array([1.10, 0.97, 0.79]) + np.array([8, 4, 0])
    yy, xx = np.mgrid[0:512, 0:512]
    out *= (1 - 0.55 * np.clip(((xx - 256) / 512) ** 2 + ((yy - 250) / 512) ** 2 - 0.10, 0, 1))[:, :, None]
    return grain(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), 32, 7.0, 1)


def id_photo(work):
    s = 1536
    img = Image.new("RGB", (s, s), (180, 203, 219))
    img = place(img, work, "id", 768, 880, 600)
    return grain(img.resize((512, 512), Image.LANCZOS), 35, 3.0, 1)


def strip(work, size=(256, 512)):
    """The four-cut photo booth strip of Jiwoo and Yuna."""
    k = 4
    w, h = size[0] * k, size[1] * k
    img = Image.new("RGB", (w, h), (242, 237, 228))
    d = ImageDraw.Draw(img)
    fw, fh = w - 96, (h - 70 * k) // 4
    for i, (bg, a, b) in enumerate((("rose", -4, 6), ("blue", 2, -10), ("sand", -8, 2), ("olive", 6, -4))):
        base, deep, light = (rgb(x) for x in who.BG[bg])
        frame = Image.new("RGB", (fw, fh), mix(light, (255, 255, 255), 0.25))
        fd = ImageDraw.Draw(frame)
        brush(fd, [(fw * 0.62, -20), (fw + 20, -20), (fw + 20, fh + 20), (fw * 0.30, fh + 20)], mix(base, (255, 255, 255), 0.22), 70 + i, 6, 24)
        frame = place(frame, work, "strip_j%d" % (i + 1), fw * 0.31, fh * 0.76 + a * k, fh * 0.60)
        frame = place(frame, work, "strip_y%d" % (i + 1), fw * 0.70, fh * 0.73 + b * k, fh * 0.57)
        y = 48 + i * (fh + 24)
        img.paste(frame, (48, y))
        d.rectangle([48, y, 48 + fw - 1, y + fh - 1], outline=(120, 108, 112), width=3)
    img = img.resize(size, Image.LANCZOS)
    try:
        f = ImageFont.truetype("/System/Library/Fonts/AppleSDGothicNeo.ttc", 16, index=6)
        ImageDraw.Draw(img).text((size[0] / 2, size[1] - 24), "PHOTO BOOTH  2026.09.12", font=f, fill=(90, 80, 88), anchor="mm")
    except OSError:
        pass
    return grain(img, 70, 2.0, 1)


def photos(work, out):
    """family, graduation, wedding and ID photo (the quadrants of T_Photos_Atlas) and the chat's family picture."""
    quad = dict(graduation=graduation(work), wedding=wedding(work), family=family(work), id=id_photo(work))
    atlas = Image.new("RGB", (1024, 1024))
    for name, at in (("graduation", (0, 0)), ("wedding", (512, 0)), ("family", (0, 512)), ("id", (512, 512))):
        atlas.paste(quad[name], at)
    atlas.save(os.path.join(out, "T_Photos_Atlas.png"), optimize=True)
    quad["family"].save(os.path.join(out, "photo_family.png"), optimize=True)


def booth(work, out):
    img = strip(work)
    img.save(os.path.join(out, "photo_strip.png"), optimize=True)
    notes = Image.open(os.path.join(ASSETS, "Art", "Textures", "T_Notes_Atlas.png")).convert("RGB")
    notes.paste(img, (512, 512))           # atlas.NOTES["strip"]
    notes.save(os.path.join(out, "T_Notes_Atlas.png"), optimize=True)


# ---------------------------------------------------------------- the whole

PORTRAITS = [n for n in who.CAST if n.startswith("pt_")] + list(who.STORY)


def jobs(wanted):
    made = []
    for name in PORTRAITS:
        if name in wanted:
            made.append(dict(name=name, who=name, size=(1024, 1024), view=0.392, at=0.475, ink=4))
    if "anchor" in wanted:
        made.append(dict(name="anchor", who="anchor", size=(960, 864), view=0.52, at=0.37, ink=5))
    if "vc_yuna" in wanted:
        made.append(dict(name="vc_yuna", who="pt_yuna", size=(1440, 2880), view=0.70, at=0.36, ink=4, yaw=(-5, -2), far=0.95, video=True,
                         rim=(0.85, -0.25, 0.45, 0.20, 0.11, 0.02, 1.0), low=-0.58))
    # Siwoo: the same head, turn and light from the front in the selfie and in the call made from it.
    siwoo = dict(who="vc_siwoo", yaw=(-6, -3), tilt=3.0, ink=4, sun=(-0.14, -0.95, 0.30))
    if "chat_siwoo_selfie" in wanted:
        made.append(dict(siwoo, name="chat_siwoo_selfie", size=(1440, 960), view=0.53, at=0.345, shift=-0.062, selfie=True, low=-0.45))
    if "vc_siwoo" in wanted:
        made.append(dict(siwoo, name="vc_siwoo", size=(1440, 2880), view=0.70, at=0.29, far=0.95, video=True, low=-0.58,
                         hand=dict(key="vc_siwoo", sleeve=(0.090, 0.066, 0.033), scale=1.12)))
    for name, (key, yaw, tilt, frame) in PHOTO.items():
        strips = name.startswith("strip")
        if ("strip" if strips else "photos") in wanted:
            made.append(dict(name=name, who=key, size=(1100, 1800), view=0.96, at=0.25, ink=3, yaw=yaw, tilt=tilt, frame=frame, low=-0.72))
    return made


def main():
    args = sys.argv[1:]

    def option(flag):
        if flag in args:
            i = args.index(flag)
            value = args[i + 1]
            del args[i:i + 2]
            return value
    out = option("--out")
    work = option("--work")
    compose_only = "--compose" in args
    if compose_only:
        args.remove("--compose")
    wanted = args or PORTRAITS + ["pt_unknown", "vc_yuna", "vc_siwoo", "chat_siwoo_selfie", "photos", "strip", "anchor"]
    temporary = work is None
    work = work or tempfile.mkdtemp(prefix="dcm-portraits-")
    os.makedirs(os.path.join(work, "cut"), exist_ok=True)

    todo = jobs(wanted)
    if todo and not compose_only:
        keys = sorted({j["who"] for j in todo})
        textures(work, keys)
        with open(os.path.join(work, "jobs.json"), "w") as f:
            json.dump(todo, f)
        log = os.path.join(work, "blender.log")
        with open(log, "w") as f:
            subprocess.run([BLENDER, "-b", "--factory-startup", "-P", os.path.join(HERE, "blender", "portraits.py"), "--", work], stdout=f, stderr=subprocess.STDOUT)
        text = open(log).read()
        missing = [j["name"] for j in todo if ("SAT %s\n" % j["name"]) not in text]
        if missing:
            sys.exit("Blender did not finish %s:\n%s" % (", ".join(missing), text[-4000:]))

    def folder(sub):
        path = out or os.path.join(ASSETS, sub)
        os.makedirs(path, exist_ok=True)
        return path
    sprites = os.path.join("UI", "Sprites")
    for name in PORTRAITS:
        if name in wanted:
            bg = who.STORY[name]["bg"] if name in who.STORY else who.CAST[name]["bg"]
            portrait(cutout(work, name), name, bg).save(os.path.join(folder(sprites), name + ".png"), optimize=True)
    if "pt_unknown" in wanted:
        unknown().save(os.path.join(folder(sprites), "pt_unknown.png"), optimize=True)
    if "anchor" in wanted:
        # Not a sprite: tex_story.py lays this cut-out into the TV's picture, and runs without Blender.
        parts = out or os.path.join(HERE, "parts")
        os.makedirs(parts, exist_ok=True)
        cutout(work, "anchor").resize((240, 216), Image.LANCZOS).save(os.path.join(parts, "anchor.png"), optimize=True)
    if "vc_yuna" in wanted:
        video(work, folder(sprites))
    if "vc_siwoo" in wanted:
        call_siwoo(work, folder(sprites))
    if "chat_siwoo_selfie" in wanted:
        selfie(work, folder(sprites))
    if "photos" in wanted:
        photos(work, out or os.path.join(ASSETS, "Art", "Textures"))
        if not out:
            shutil.move(os.path.join(ASSETS, "Art", "Textures", "photo_family.png"), os.path.join(folder(sprites), "photo_family.png"))
    if "strip" in wanted:
        booth(work, out or os.path.join(ASSETS, "Art", "Textures"))
        if not out:
            os.remove(os.path.join(ASSETS, "Art", "Textures", "photo_strip.png"))
    print("done", work)
    if temporary and "--keep" not in sys.argv:
        shutil.rmtree(work)


if __name__ == "__main__":
    main()
