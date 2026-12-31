"""The Seoul Daily's press photos: one for every case, drawn in greys and screened to newspaper dots.

    python3 Tools/ArtGen/news_photos.py [name...]        (all of them without a name)

Writes Assets/StreamingAssets/Photos/<name>.png (900 x 570), which the newspaper on the desk and the next morning's
paper fetch when they need one (UI/Core/NewsPhoto.cs), and the standing photo built into the game, "transfer", to
UI/Sprites/news_photo.png; tex_prints.py prints the same photos on the desk's paper. A photo never tells which truth
was played: it shows what the case was about. ContentBuilder gives each case its photo and caption (WithPhoto). Each function draws for a size of about 600 x 380 and returns the grey picture;
the screen of dots goes over it at the size it is used in (screened).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from texlib import ROOT, Canvas, hexc

GOTHIC = "AppleSDGothicNeo.ttc"   # index 0 regular, 6 bold, 16 heavy
MYUNGJO = "AppleMyungjo.ttf"
SPRITES = os.path.join(ROOT, "Assets", "_Game", "UI", "Sprites")
STREAMED = os.path.join(ROOT, "Assets", "StreamingAssets", "Photos")
PAPER, NEWS_INK = hexc("EEE5CF"), (42, 38, 44)
EDGE = 26


def g(v):
    return (int(v),) * 3


def gothic(cv, size, weight=6):
    return cv.font(GOTHIC, size, index=weight)


# ---------------------------------------------------------------- light and planes

def fade(cv, top, bottom, y0=0.0, y1=1.0):
    """A plain ground or wall: from one grey to another, top to bottom, over part of the picture."""
    s = cv.ss
    a, b = int(cv.h * y0 * s), int(cv.h * y1 * s)
    col = np.linspace(top, bottom, max(1, b - a)).astype(np.uint8)
    strip = Image.fromarray(np.repeat(np.repeat(col[:, None, None], cv.img.width, 1), 3, 2))
    cv.img.paste(strip, (0, a))


def blur(cv, radius):
    """What is behind the subject goes out of focus."""
    cv.img = cv.img.filter(ImageFilter.GaussianBlur(radius * cv.ss))
    cv.d = ImageDraw.Draw(cv.img)


def shadow(cv, pts, strength=0.5, soft=6):
    """Darkens the picture under a shape with soft edges."""
    m = Image.new("L", cv.img.size, 0)
    ImageDraw.Draw(m).polygon(cv.P(pts), fill=int(255 * strength))
    m = m.filter(ImageFilter.GaussianBlur(soft * cv.ss))
    cv.img = Image.composite(Image.new("RGB", cv.img.size, g(18)), cv.img, m)
    cv.d = ImageDraw.Draw(cv.img)


def light(cv, x, y, reach, dark=0.45):
    """The flash: bright around (x, y), darker towards the corners."""
    w, h = cv.img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx / w - x) * (w / h)) ** 2 + (yy / h - y) ** 2) / reach
    k = 1.0 - dark * np.clip(d - 0.45, 0, 1) ** 1.2
    a = np.asarray(cv.img).astype(np.float32) * k[..., None]
    cv.img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    cv.d = ImageDraw.Draw(cv.img)


def onto(cv, picture, quad):
    """Lays a picture on four corners (top left, top right, bottom right, bottom left), in perspective."""
    pw, ph = picture.size
    src = [(0, 0), (pw, 0), (pw, ph), (0, ph)]
    rows, rhs = [], []
    for (x, y), (u, v) in zip(cv.P(quad), src):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        rhs += [u, v]
    k = np.linalg.solve(np.array(rows, float), np.array(rhs, float))
    m = Image.new("L", picture.size, 255).transform(cv.img.size, Image.PERSPECTIVE, k, Image.BICUBIC)
    cv.img.paste(picture.convert("RGB").transform(cv.img.size, Image.PERSPECTIVE, k, Image.BICUBIC), (0, 0), m)
    cv.d = ImageDraw.Draw(cv.img)


def between(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def rounded(x0, y0, x1, y1, r, n=8):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts


def turn(pts, cx, cy, degrees):
    a = math.radians(degrees)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]


def box(cv, top, height, faces=(216, 176, 138), edge=EDGE, width=3.0):
    """A box seen from above: the four corners of its lid (back left, back right, front right, front left) and how tall it is."""
    a, b, c, d = top
    down = lambda p: (p[0], p[1] + height)
    cv.poly([a, d, down(d), down(a)], g(faces[1]), g(edge), width)
    cv.poly([d, c, down(c), down(d)], g(faces[2]), g(edge), width)
    cv.poly([a, b, c, d], g(faces[0]), g(edge), width)


# ---------------------------------------------------------------- the photos

def hand_with_phone(w, h, screen):
    """A hand holding a phone up to the camera, the game's own phone. screen(cv) draws what is on it (360 x 800)."""
    cv = Canvas(w, h, ss=2, bg=g(200))
    fade(cv, 216, 150)
    # A street behind, far out of focus.
    rng = np.random.default_rng(8)
    x = -20.0
    while x < w:
        bw = rng.uniform(50, 110)
        top = h * rng.uniform(0.16, 0.5)
        cv.rect(x, top, x + bw, h, fill=g(rng.integers(128, 176)))
        for k in range(int(rng.integers(2, 6))):
            cv.ellipse(x + rng.uniform(6, bw - 6), top + rng.uniform(16, h * 0.4), 7, 9, fill=g(226))
        x += bw + rng.uniform(-6, 12)
    blur(cv, 7)
    grey = lambda name: Image.open(os.path.join(SPRITES, name + ".png")).convert("RGBA")
    whole = Image.new("RGBA", (780, 1180))
    whole.alpha_composite(grey("hand_back").resize(whole.size, Image.LANCZOS))
    glass = Canvas(365, 802, ss=2, bg=g(240))
    screen(glass)
    m = Image.new("L", (365, 802), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 364, 801], 34, fill=255)
    whole.paste(glass.result(), (130 + 34, 34), m)
    whole.alpha_composite(grey("phone_frame").resize((440, 880), Image.LANCZOS), (130, 0))
    whole.alpha_composite(grey("hand_front").resize(whole.size, Image.LANCZOS))
    k = h * cv.ss * 0.93 / 800
    whole = whole.rotate(-5, resample=Image.BICUBIC, expand=True)
    whole = whole.resize((round(whole.width * k), round(whole.height * k)), Image.LANCZOS)
    tone = np.asarray(whole.convert("L")).astype(np.float32)
    picture = Image.fromarray(np.clip((tone - 128) * 1.12 + 132, 0, 255).astype(np.uint8)).convert("RGB")
    at = (round(w * cv.ss * 0.5 - whole.width * 0.5), round(-h * cv.ss * 0.0))
    soft = whole.getchannel("A").filter(ImageFilter.GaussianBlur(9 * cv.ss)).point(lambda a: a // 2)
    cv.img.paste(g(18), (at[0] + 14 * cv.ss, at[1] + 10 * cv.ss), soft)
    cv.img.paste(picture, at, whole.getchannel("A"))
    cv.d = ImageDraw.Draw(cv.img)
    light(cv, 0.5, 0.35, 1.05, 0.4)
    return cv.result()


def transfer(w, h):
    """The bank's last screen before a transfer: whose account it is. A name and an amount no case has: this photo is on Day 1's paper."""
    def screen(cv):
        cv.rect(0, 0, 365, 802, fill=g(244))
        cv.rect(0, 0, 365, 92, fill=g(70))
        cv.text((182, 62), "이체 확인", gothic(cv, 34), g(248), anchor="mm")
        cv.text((182, 152), "받는 분", gothic(cv, 32), g(80), anchor="mm")
        cv.text((182, 220), "나은주", gothic(cv, 84, 16), g(14), anchor="mm")
        cv.rect(28, 282, 337, 286, fill=g(150))
        cv.text((182, 330), "350,000원", gothic(cv, 52, 16), g(24), anchor="mm")
        cv.poly(rounded(28, 400, 337, 474, 14), g(60))
        cv.text((182, 438), "보내기", gothic(cv, 42), g(248), anchor="mm")
        cv.poly(rounded(28, 516, 337, 640, 14), g(214))
        cv.text((182, 554), "받는 분 이름을", gothic(cv, 32), g(50), anchor="mm")
        cv.text((182, 600), "확인하세요", gothic(cv, 32), g(50), anchor="mm")
    return hand_with_phone(w, h, screen)


def videocall(w, h):
    """A face on a video call, made unrecognisable the way the papers do it."""
    def screen(cv):
        s = cv.ss
        wide, tall = 365 * s, 802 * s
        face = Image.open(os.path.join(SPRITES, "vc_yuna.png")).convert("L").crop((36, 84, 324, 720))
        k = max(wide / face.width, tall / face.height)
        face = face.resize((round(face.width * k), round(face.height * k)), Image.NEAREST)
        left = (face.width - wide) // 2
        a = np.asarray(face.crop((left, 0, left + wide, tall))).astype(np.float32)
        lo, hi = np.percentile(a, 2), np.percentile(a, 98)
        face = Image.fromarray(np.clip((a - lo) / (hi - lo) * 214 + 34, 0, 255).astype(np.uint8))
        x0, y0, x1, y1 = 0.24, 0.14, 0.78, 0.48   # the face, in blocks
        part = face.crop((int(wide * x0), int(tall * y0), int(wide * x1), int(tall * y1)))
        blocks = part.resize((7, 10), Image.BOX).resize(part.size, Image.NEAREST)
        face.paste(blocks, (int(wide * x0), int(tall * y0)))
        cv.img.paste(face.convert("RGB"), (0, 0))
        cv.d = ImageDraw.Draw(cv.img)
        cv.poly(rounded(256, 54, 346, 180, 12), g(196), g(22), 5)
        cv.ellipse(301, 104, 19, 22, fill=g(64))
        cv.poly([(268, 176), (278, 138), (324, 138), (334, 176)], fill=g(64))
        cv.ellipse(182, 440, 44, 44, fill=g(36), outline=g(244), width=6)
        cv.line([(161, 446), (169, 432), (195, 432), (203, 446)], g(246), 13)
    return hand_with_phone(w, h, screen)


def pipe(cv, pts, width, body=198):
    """A round pipe along a path."""
    cv.line(pts, g(EDGE), width + 6)
    cv.line(pts, g(body), width)
    off = lambda d: [(x + d, y + d * 0.6) for x, y in pts]
    cv.line(off(width * 0.24), g(body - 66), width * 0.34)
    cv.line(off(-width * 0.2), g(244), width * 0.2)


def gas_meter(w, h):
    """A gas meter on the brick wall of a villa."""
    cv = Canvas(w, h, ss=2, bg=g(176))
    rng = np.random.default_rng(12)
    bw, bh = w / 6.2, h / 9.5
    for row in range(11):
        for col in range(-1, 8):
            x, y = col * bw + (row % 2) * bw / 2, row * bh
            cv.rect(x + 2.5, y + 2.5, x + bw - 2.5, y + bh - 2.5, fill=g(rng.integers(104, 134)))
    x0, y0, x1, y1 = w * 0.27, h * 0.36, w * 0.73, h * 0.93
    shadow(cv, [(x0 + 26, y0 + 22), (x1 + 40, y0 + 22), (x1 + 40, y1 + 24), (x0 + 26, y1 + 24)], 0.62, 5)
    shadow(cv, [(x0 + 74, -5), (x0 + 104, -5), (x0 + 104, y0), (x0 + 74, y0)], 0.55, 4)
    shadow(cv, [(x1 - 40, -5), (x1 - 8, -5), (x1 - 8, y0), (x1 - 40, y0)], 0.55, 4)
    left, right = x0 + 58, x1 - 58
    for x in (left, right):
        pipe(cv, [(x, -20), (x, y0 + 8)], 26)
        cv.rect(x - 23, y0 - 22, x + 23, y0 + 2, fill=g(150), outline=g(EDGE), width=3)
        for k in range(1, 4):
            cv.line([(x - 23 + k * 11.5, y0 - 20), (x - 23 + k * 11.5, y0)], g(90), 2, caps=False)
    # The valve on the way in, its handle turned along the pipe: open.
    cv.ellipse(left, h * 0.16, 23, 17, fill=g(168), outline=g(EDGE), width=3)
    cv.poly(rounded(left - 7, h * 0.04, left + 7, h * 0.29, 7), g(240), g(EDGE), 3)
    body = rounded(x0, y0, x1, y1, 26)
    cv.poly(body, g(222), g(EDGE), 4)
    cv.poly([(x1 - 30, y0 + 8), (x1 - 5, y0 + 26), (x1 - 5, y1 - 26), (x1 - 30, y1 - 8)], g(176))
    cv.line([(x0 + 14, y0 + 30), (x0 + 14, y1 - 30)], g(250), 7)
    cx = (x0 + x1) / 2
    cv.text((cx, y0 + 26), "가스계량기", gothic(cv, 23), g(40), anchor="mm")
    wx0, wy0, wx1, wy1 = x0 + 34, y0 + 46, x1 - 34, y0 + 108
    cv.rect(wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6, fill=g(120), outline=g(EDGE), width=3)
    step = (wx1 - wx0) / 6
    for i, digit in enumerate("048217"):
        last = i > 3
        cv.rect(wx0 + i * step + 2, wy0, wx0 + (i + 1) * step - 2, wy1, fill=g(236 if last else 24))
        cv.text((wx0 + (i + 0.5) * step, (wy0 + wy1) / 2 + 2), digit, gothic(cv, 44), g(30 if last else 244), anchor="mm")
    dy = (wy1 + y1) / 2 + 4
    r = (y1 - wy1) * 0.36
    cv.ellipse(cx, dy, r, r, fill=g(250), outline=g(EDGE), width=4)
    for k in range(10):
        a = math.tau * k / 10
        cv.line([(cx + math.cos(a) * r * 0.76, dy + math.sin(a) * r * 0.76), (cx + math.cos(a) * r * 0.9, dy + math.sin(a) * r * 0.9)], g(50), 2.5)
    cv.line([(cx - r * 0.16, dy + r * 0.13), (cx + r * 0.6, dy - r * 0.46)], g(20), 5)
    cv.ellipse(cx, dy, 5, 5, fill=g(20))
    light(cv, 0.45, 0.45, 0.95, 0.5)
    return cv.result()


def bill(w, h):
    """A gas bill on a table, stamped paid."""
    cv = Canvas(w, h, ss=2, bg=g(140))
    rng = np.random.default_rng(4)
    for i in range(6):
        y0, y1 = h * i / 6, h * (i + 1) / 6
        v = int(rng.integers(104, 128))
        cv.rect(0, y0, w, y1, fill=g(v))
        for _ in range(5):
            y = rng.uniform(y0 + 6, y1 - 6)
            x = rng.uniform(-60, w * 0.7)
            cv.line([(x, y), (x + rng.uniform(120, 340), y + rng.uniform(-3, 3))], g(v - 20), 2)
        cv.line([(0, y1), (w, y1)], g(56), 3, caps=False)
    page = Canvas(560, 420, ss=1, bg=g(244))
    page.rect(0, 0, 560, 74, fill=g(70))
    page.text((28, 37), "마포도시가스", gothic(page, 38), g(246), anchor="lm")
    page.text((532, 39), "9월", gothic(page, 34), g(246), anchor="rm")
    page.text((28, 116), "가스 요금 고지서", gothic(page, 34), g(30), anchor="lm")
    for i in range(3):
        y = 160 + i * 34
        page.rect(28, y, 170, y + 13, fill=g(150))
        page.rect(208, y, 208 + (120, 150, 96)[i], y + 13, fill=g(96))
    page.rect(28, 276, 532, 368, fill=g(222), outline=g(60), width=4)
    page.text((48, 322), "낼 돈", gothic(page, 34), g(60), anchor="lm")
    page.text((512, 322), "18,420원", gothic(page, 54), g(16), anchor="rm")
    quad = turn([(w * 0.17, h * 0.1), (w * 0.86, h * 0.1), (w * 0.88, h * 0.98), (w * 0.13, h * 0.98)], w / 2, h / 2, -5)
    shadow(cv, [(x + 12, y + 14) for x, y in quad], 0.6, 6)
    onto(cv, page.img, quad)
    cv.poly(quad, None, g(EDGE), 3)
    # The stamp, a little tilted, as stamps are.
    cx, cy = w * 0.7, h * 0.44
    ring = turn(rounded(cx - 82, cy - 44, cx + 82, cy + 44, 16), cx, cy, -14)
    cv.poly(ring, None, g(34), 9)
    stamp = Image.new("L", (150 * cv.ss, 90 * cv.ss), 0)
    ImageDraw.Draw(stamp).text((75 * cv.ss, 45 * cv.ss), "납부", font=gothic(cv, 66, 16), fill=255, anchor="mm")
    stamp = stamp.rotate(14, expand=True, resample=Image.BICUBIC)
    cv.img.paste(g(34), (int(cx * cv.ss - stamp.width / 2), int(cy * cv.ss - stamp.height / 2)), stamp)
    cv.d = ImageDraw.Draw(cv.img)
    # A pen across the corner.
    a, b = (w * 0.045, h * 0.86), (w * 0.10, h * 0.34)
    shadow(cv, [(a[0] + 10, a[1] + 14), (b[0] + 10, b[1] + 14), (b[0] + 20, b[1] + 24), (a[0] + 20, a[1] + 24)], 0.5, 4)
    cv.line([a, b], g(EDGE), 19)
    cv.line([a, between(a, b, 0.6)], g(52), 13)
    cv.line([between(a, b, 0.62), b], g(214), 13)
    cv.line([b, (b[0] + 11, b[1] - 13)], g(EDGE), 6)
    light(cv, 0.52, 0.45, 1.0, 0.5)
    return cv.result()


def front_page(w=620, h=440):
    """A small Seoul Daily, for a bundle of them."""
    page = Canvas(w, h, ss=1, bg=g(236))
    page.text((22, 58), "서울데일리", gothic(page, 76, 16), g(16), anchor="lm")
    page.text((w - 24, 72), "10월 7일", gothic(page, 26), g(60), anchor="rm")
    page.rect(24, 108, w - 24, 114, fill=g(40))
    page.rect(24, 134, w - 24, 172, fill=g(56))
    page.rect(24, 184, w * 0.66, 214, fill=g(56))
    page.rect(24, 236, w * 0.52, h - 22, fill=g(130), outline=g(40), width=3)
    page.poly([(24, h - 22), (w * 0.2, 300), (w * 0.33, 372), (w * 0.42, 320), (w * 0.52, h - 22)], fill=g(76))
    for i in range(9):
        y = 238 + i * 20
        page.rect(w * 0.55, y, w - (24 if i % 4 != 3 else 110), y + 8, fill=g(120))
    return page.img


def bundle(w, h):
    """The morning's papers, tied and waiting for the delivery round."""
    cv = Canvas(w, h, ss=2, bg=g(120))
    fade(cv, 88, 132, 0, 0.5)
    fade(cv, 168, 128, 0.46, 1)
    # A roller shutter and a lit doorway behind.
    for i in range(9):
        cv.line([(0, h * i * 0.052), (w * 0.6, h * i * 0.052)], g(60), 3, caps=False)
    cv.rect(w * 0.64, 0, w * 0.92, h * 0.47, fill=g(228), outline=g(40), width=4)
    cv.rect(w * 0.7, h * 0.05, w * 0.86, h * 0.28, fill=g(250), outline=g(110), width=3)
    box(cv, [(w * 0.02, h * 0.3), (w * 0.2, h * 0.27), (w * 0.27, h * 0.33), (w * 0.07, h * 0.37)], h * 0.2, (206, 150, 116))
    blur(cv, 3.2)
    top = [(w * 0.13, h * 0.37), (w * 0.56, h * 0.25), (w * 0.93, h * 0.44), (w * 0.46, h * 0.62)]
    tall = h * 0.32
    a, b, c, d = top
    down = lambda p, k: (p[0], p[1] + tall * k)
    shadow(cv, [down(a, 1.06), down(d, 1.1), down(c, 1.06), (w * 1.05, h * 0.86), (w * 0.62, h * 1.06), (w * 0.2, h * 0.93)], 0.7, 7)
    box(cv, top, tall, (236, 192, 142))
    rng = np.random.default_rng(3)
    for i in range(1, 17):
        k = i / 17
        cv.line([down(a, k), down(d, k)], g(118 if i % 3 else 70), 1.6, caps=False)
        cv.line([down(d, k), down(c, k)], g(84 if i % 3 else 46), 1.6, caps=False)
        if i % 4 == 0:
            p = between(d, c, rng.uniform(0.2, 0.8))
            cv.line([(p[0] - 14, p[1] + tall * k + 5), (p[0] + 16, p[1] + tall * k - 7)], g(200), 3)
    onto(cv, front_page(), [a, b, c, d])
    cv.poly(top, None, g(EDGE), 3.5)
    # The string: around the bundle both ways, knotted on top.
    along, across = 0.68, 0.52
    for (p, q), (r1, r2) in (((a, b), (d, c)), ((a, d), (b, c))):
        t = along if (p, q) == (a, b) else across
        m1, m2 = between(p, q, t), between(r1, r2, t)
        front = m2 if (p, q) == (a, b) else m1
        path = [m1, m2] if (p, q) == (a, b) else [m2, m1]
        cv.line(path + [(front[0], front[1] + tall)], g(EDGE), 9)
        cv.line(path + [(front[0], front[1] + tall)], g(246), 4.5)
    m = between(between(a, b, along), between(d, c, along), across)
    for dx, dy in ((-34, -13), (32, -20)):
        loop = [(m[0] + dx * t + 10 * math.sin(math.pi * t) * (1 if dx > 0 else -1), m[1] + dy * math.sin(math.pi * t) * 1.5) for t in np.linspace(0, 1, 12)]
        cv.line(loop, g(EDGE), 8)
        cv.line(loop, g(246), 4)
    cv.ellipse(m[0], m[1], 8, 6, fill=g(246), outline=g(EDGE), width=3)
    light(cv, 0.5, 0.45, 1.0, 0.5)
    return cv.result()


def monitor(w, h):
    """A second-hand monitor with its price on it."""
    cv = Canvas(w, h, ss=2, bg=g(170))
    fade(cv, 196, 158, 0, 0.75)
    # A shelf with books, out of focus.
    cv.rect(0, h * 0.2, w * 0.2, h * 0.235, fill=g(80))
    for i, (bw, bh, v) in enumerate(((16, 58, 90), (20, 66, 140), (14, 52, 60), (22, 62, 118), (16, 56, 200))):
        x = 6 + sum((16, 20, 14, 22, 16)[:i]) + i * 3
        cv.rect(x, h * 0.2 - bh, x + bw, h * 0.2, fill=g(v))
    blur(cv, 2.6)
    cv.poly([(0, h * 0.76), (w, h * 0.72), (w, h), (0, h)], fill=g(104))
    cv.line([(0, h * 0.76), (w, h * 0.72)], g(40), 3)
    shadow(cv, [(w * 0.24, h * 0.84), (w * 0.82, h * 0.8), (w * 0.95, h * 0.93), (w * 0.3, h * 0.98)], 0.6, 8)
    # The stand, then the screen, turned a little.
    cv.poly([(w * 0.45, h * 0.68), (w * 0.57, h * 0.67), (w * 0.58, h * 0.86), (w * 0.44, h * 0.87)], g(72), g(18), 3)
    cv.ellipse(w * 0.51, h * 0.875, w * 0.15, h * 0.042, fill=g(94), outline=g(18), width=3)
    frame = [(w * 0.17, h * 0.13), (w * 0.86, h * 0.07), (w * 0.87, h * 0.69), (w * 0.16, h * 0.73)]
    cv.poly(frame, g(46), g(14), 4)
    glass = [(w * 0.195, h * 0.17), (w * 0.838, h * 0.113), (w * 0.846, h * 0.625), (w * 0.188, h * 0.665)]
    screen = Canvas(600, 380, ss=1, bg=g(120))
    fade(screen, 150, 86)
    screen.poly([(330, 0), (600, 0), (600, 170), (400, 380), (150, 380)], fill=g(176))
    screen.poly([(140, 0), (230, 0), (0, 300), (0, 190)], fill=g(168))
    onto(cv, screen.img, glass)
    cv.poly(glass, None, g(14), 2.5)
    cv.ellipse(w * 0.52, h * 0.673, 4, 4, fill=g(220))
    # The tag.
    knot = (w * 0.775, h * 0.075)
    tag = turn(rounded(w * 0.63, h * 0.29, w * 0.93, h * 0.56, 10), w * 0.78, h * 0.42, 7)
    cv.line([knot, (w * 0.765, h * 0.34)], g(EDGE), 4)
    shadow(cv, [(x + 9, y + 11) for x, y in tag], 0.6, 4)
    cv.poly(tag, g(250), g(EDGE), 4)
    cv.ellipse(w * 0.764, h * 0.335, 7, 7, fill=g(60), outline=g(EDGE), width=2)
    text = Image.new("L", (190 * cv.ss, 110 * cv.ss), 0)
    d = ImageDraw.Draw(text)
    d.text((95 * cv.ss, 34 * cv.ss), "중고 모니터", font=gothic(cv, 22), fill=255, anchor="mm")
    d.text((95 * cv.ss, 74 * cv.ss), "60,000원", font=gothic(cv, 35, 16), fill=255, anchor="mm")
    text = text.rotate(-7, expand=True, resample=Image.BICUBIC)
    cv.img.paste(g(20), (int(w * 0.775 * cv.ss - text.width / 2), int(h * 0.445 * cv.ss - text.height / 2)), text)
    cv.d = ImageDraw.Draw(cv.img)
    light(cv, 0.52, 0.42, 1.0, 0.45)
    return cv.result()


def villas(w, h):
    """The villas of Mangwon-dong."""
    cv = Canvas(w, h, ss=2, bg=g(225))
    fade(cv, 178, 238, 0, 0.8)
    rng = np.random.default_rng(9)
    for x, top, bw in ((0, 0.42, 0.13), (0.1, 0.5, 0.12), (0.8, 0.46, 0.1), (0.88, 0.38, 0.14)):
        cv.rect(w * x, h * top, w * (x + bw), h, fill=g(168))
        for r in range(4):
            for c in range(3):
                cv.rect(w * (x + 0.02 + c * 0.035), h * (top + 0.05 + r * 0.1), w * (x + 0.04 + c * 0.035), h * (top + 0.1 + r * 0.1), fill=g(140))
    blur(cv, 1.6)
    cv.poly([(0, h * 0.93), (w, h * 0.9), (w, h), (0, h)], fill=g(120))
    # The house: brick front, a stairwell of glass, four floors.
    x0, x1, y0, y1 = w * 0.2, w * 0.79, h * 0.09, h * 0.93
    cv.poly([(x1, y0), (x1 + w * 0.07, y0 + h * 0.05), (x1 + w * 0.07, y1 - h * 0.025), (x1, y1)], g(84), g(EDGE), 3)
    cv.rect(x0, y0, x1, y1, fill=g(150), outline=g(EDGE), width=4)
    for i in range(1, 38):
        y = y0 + (y1 - y0) * i / 38
        cv.line([(x0 + 3, y), (x1 - 3, y)], g(132), 1.2, caps=False)
    cv.rect(x0 - 8, y0 - 12, x1 + 8, y0 + 4, fill=g(206), outline=g(EDGE), width=3)
    floors = 4
    fh = (y1 - y0) / floors
    sx0, sx1 = x0 + (x1 - x0) * 0.44, x0 + (x1 - x0) * 0.59
    cv.rect(sx0, y0 + 10, sx1, y1 - fh * 0.95, fill=g(66), outline=g(EDGE), width=3)
    for i in range(1, 9):
        y = y0 + 10 + (y1 - fh * 0.95 - y0 - 10) * i / 9
        cv.line([(sx0, y), (sx1, y)], g(200), 2.5, caps=False)
    cv.line([((sx0 + sx1) / 2, y0 + 10), ((sx0 + sx1) / 2, y1 - fh * 0.95)], g(200), 2.5, caps=False)
    for f in range(floors):
        fy = y0 + f * fh
        cv.line([(x0, fy + fh), (x1, fy + fh)], g(88), 3, caps=False)
        for a, b in ((x0 + 16, sx0 - 16), (sx1 + 16, x1 - 16)):
            if f == floors - 1:
                continue
            lit = rng.random() < 0.4
            cv.rect(a, fy + fh * 0.2, b, fy + fh * 0.72, fill=g(240 if lit else 58), outline=g(238), width=4)
            m = (a + b) / 2
            cv.line([(m, fy + fh * 0.2), (m, fy + fh * 0.72)], g(238 if not lit else 120), 4, caps=False)
            if not lit:
                cv.poly([(a + 8, fy + fh * 0.66), (a + 30, fy + fh * 0.26), (a + 42, fy + fh * 0.26), (a + 20, fy + fh * 0.66)], fill=g(104))
            cv.rect(a - 5, fy + fh * 0.74, b + 5, fy + fh * 0.82, fill=g(216), outline=g(EDGE), width=2)
    # The ground floor stands open for cars, as they do here; the entrance is in the middle.
    gy = y1 - fh
    for a, b in ((x0 + 6, sx0 - 12), (sx1 + 12, x1 - 6)):
        cv.rect(a, gy + 12, b, y1, fill=g(40))
    cv.rect(x0 + 6, gy + 12, x0 + 22, y1, fill=g(176), outline=g(EDGE), width=2)
    cv.rect(x1 - 22, gy + 12, x1 - 6, y1, fill=g(176), outline=g(EDGE), width=2)
    # A small car in the left bay.
    cy = y1 - 8
    cv.poly([(x0 + 30, cy), (x0 + 30, cy - 26), (x0 + 48, cy - 30), (x0 + 60, cy - 50), (x0 + 100, cy - 50), (x0 + 116, cy - 28), (x0 + 122, cy - 24), (x0 + 122, cy)],
            g(214), g(16), 3)
    cv.poly([(x0 + 62, cy - 31), (x0 + 67, cy - 44), (x0 + 96, cy - 44), (x0 + 106, cy - 31)], g(70))
    for wx in (x0 + 50, x0 + 104):
        cv.ellipse(wx, cy, 9, 9, fill=g(20), outline=g(170), width=3)
    cv.rect(sx0 - 2, gy + 22, sx1 + 2, y1, fill=g(110), outline=g(EDGE), width=3)
    cv.rect(sx0 + 12, gy + 34, sx1 - 12, y1, fill=g(226), outline=g(EDGE), width=3)
    cv.poly([(sx0 - 16, gy + 26), (sx1 + 16, gy + 26), (sx1 + 10, gy + 8), (sx0 - 10, gy + 8)], g(236), g(EDGE), 3)
    cv.rect(x0 + 14, gy - 17, sx0 - 10, gy + 7, fill=g(246), outline=g(EDGE), width=2.5)
    cv.text(((x0 + 14 + sx0 - 10) / 2, gy - 4), "망원하이츠", gothic(cv, 19, 16), g(20), anchor="mm")
    # The pole and its wires.
    px = w * 0.1
    for k, (dy, sag) in enumerate(((0.12, 26), (0.17, 34), (0.23, 30))):
        pts = [(x, h * dy - 14 * math.sin(k) + sag * math.sin(math.pi * x / w) + (x / w) * 12) for x in np.linspace(-10, w + 10, 30)]
        cv.line(pts, g(34), 2.6)
    cv.poly([(px - 9, h), (px - 6, -5), (px + 6, -5), (px + 9, h)], g(98), g(EDGE), 3)
    cv.rect(px - 34, h * 0.1, px + 34, h * 0.125, fill=g(70), outline=g(EDGE), width=2)
    cv.rect(px + 8, h * 0.2, px + 36, h * 0.36, fill=g(150), outline=g(EDGE), width=3)
    light(cv, 0.5, 0.4, 1.1, 0.35)
    return cv.result()


def broken_phone(w, h):
    """A phone with a shattered screen on a repair shop's mat."""
    cv = Canvas(w, h, ss=2, bg=g(150))
    fade(cv, 172, 126)
    for i in range(-2, 16):
        cv.line([(w * i / 12, 0), (w * i / 12 - 50, h)], g(134), 1.6, caps=False)
    for i in range(9):
        cv.line([(0, h * i / 8), (w, h * i / 8 - 20)], g(134), 1.6, caps=False)
    cx, cy, angle = w * 0.47, h * 0.5, -62
    place = lambda pts: turn([(cx + x, cy + y) for x, y in pts], cx, cy, angle)
    body = place(rounded(-104, -212, 104, 212, 28))
    shadow(cv, [(x + 14, y + 18) for x, y in body], 0.7, 7)
    cv.poly(body, g(196), g(16), 4)
    glass = place(rounded(-93, -201, 93, 201, 20))
    cv.poly(glass, g(34), g(10), 2)
    cv.poly(place([(-88, 60), (88, -150), (88, -70), (-88, 150)]), g(66))
    cv.poly(place([(-88, 170), (88, -30), (88, -8), (-88, 188)]), g(58))
    # The blow landed near one corner: long cracks run out from it, short ones join them.
    rng = np.random.default_rng(21)
    hx, hy = 34, -96
    rays = []
    for k in range(15):
        a = math.tau * k / 15 + rng.uniform(-0.12, 0.12)
        pts, r = [(hx, hy)], 0.0
        while True:
            r += rng.uniform(24, 46)
            p = (hx + math.cos(a) * r + rng.uniform(-7, 7), hy + math.sin(a) * r + rng.uniform(-7, 7))
            if abs(p[0]) > 90 or abs(p[1]) > 198 or len(pts) > (9 if k % 2 else 4):
                q = pts[-1]
                pts.append((min(90, max(-90, p[0])), min(198, max(-198, p[1]))) if len(pts) <= (9 if k % 2 else 4) else q)
                break
            pts.append(p)
        rays.append(pts)
        cv.line(place(pts), g(238), 3.0 if k % 2 else 2.2)
    for ring in (1, 2, 3):
        for k in range(15):
            p, q = rays[k], rays[(k + 1) % 15]
            if len(p) > ring and len(q) > ring and rng.random() < 0.85 - ring * 0.12:
                cv.line(place([p[ring], q[ring]]), g(222), 2.2)
    for k in range(0, 15, 2):
        p, q = rays[k], rays[(k + 1) % 15]
        if len(p) > 1 and len(q) > 1:
            cv.poly(place([(hx, hy), p[1], q[1]]), g(176 if k % 4 else 120), g(240), 2)
    cv.ellipse(*place([(0, -188)])[0], 5, 5, fill=g(90))
    # A screwdriver and two screws.
    a, b = (w * 0.70, h * 0.93), (w * 0.95, h * 0.62)
    shadow(cv, [(a[0] + 8, a[1] + 12), (b[0] + 8, b[1] + 12), (b[0] + 24, b[1] + 26), (a[0] + 24, a[1] + 26)], 0.45, 4)
    tip = (w * 0.625, h * 1.02)
    cv.line([tip, a], g(EDGE), 9)
    cv.line([tip, a], g(220), 4)
    cv.line([a, b], g(EDGE), 28)
    cv.line([a, b], g(84), 21)
    cv.line([between(a, b, 0.1), between(a, b, 0.95)], g(150), 5)
    for x, y in ((0.84, 0.2), (0.9, 0.29)):
        cv.ellipse(w * x + 3, h * y + 4, 9, 8, fill=g(70))
        cv.ellipse(w * x, h * y, 9, 8, fill=g(226), outline=g(EDGE), width=2)
        cv.line([(w * x - 5, h * y - 3), (w * x + 5, h * y + 3)], g(60), 2.4)
    light(cv, 0.45, 0.42, 1.0, 0.5)
    return cv.result()


def label(w=300, h=190):
    page = Canvas(w, h, ss=2, bg=g(248))
    page.rect(0, 0, w, 46, fill=g(40))
    page.text((w / 2, 24), "통관 대기", gothic(page, 34, 16), g(248), anchor="mm")
    x, rng = 20, np.random.default_rng(6)
    while x < w - 22:
        bar = int(rng.integers(3, 9))
        page.rect(x, 64, x + bar, 124, fill=g(20))
        x += bar + int(rng.integers(4, 9))
    for i in range(3):
        page.rect(20, 140 + i * 16, (240, 190, 130)[i], 148 + i * 16, fill=g(110))
    return page.img


def parcels(w, h):
    """Parcels from abroad, waiting for customs."""
    cv = Canvas(w, h, ss=2, bg=g(150))
    fade(cv, 132, 96, 0, 0.7)
    fade(cv, 150, 176, 0.68, 1)
    # Racks full of parcels behind.
    rng = np.random.default_rng(17)
    for shelf in range(3):
        y = h * (0.2 + shelf * 0.235)
        x = -10.0
        while x < w:
            bw, bh = rng.uniform(46, 92), rng.uniform(34, 70)
            cv.rect(x, y - bh, x + bw, y, fill=g(rng.integers(128, 206)), outline=g(56), width=2.5)
            cv.rect(x + bw * 0.42, y - bh, x + bw * 0.58, y, fill=g(110))
            x += bw + rng.uniform(4, 16)
        cv.rect(0, y, w, y + 9, fill=g(52))
    for x in (0.02, 0.5, 0.96):
        cv.rect(w * x, 0, w * x + 11, h * 0.72, fill=g(46))
    blur(cv, 3.4)
    shadow(cv, [(w * 0.18, h * 0.86), (w * 0.55, h * 1.0), (w * 1.0, h * 0.82), (w * 0.9, h * 0.72)], 0.7, 9)
    top = [(w * 0.14, h * 0.33), (w * 0.53, h * 0.21), (w * 0.88, h * 0.36), (w * 0.46, h * 0.51)]
    tall = h * 0.42
    a, b, c, d = top
    down = lambda p, k=1.0: (p[0], p[1] + tall * k)
    box(cv, top, tall, (214, 176, 128), width=4)
    # Tape over the lid and down the front.
    t = 0.09
    lid = [between(a, d, 0.5 - t), between(b, c, 0.5 - t), between(b, c, 0.5 + t), between(a, d, 0.5 + t)]
    cv.poly(lid, g(244), g(150), 2)
    cv.poly([lid[0], lid[3], (lid[3][0], lid[3][1] + tall * 0.24), (lid[0][0], lid[0][1] + tall * 0.24)], g(222), g(130), 2)
    cv.line([between(a, d, 0.5), between(b, c, 0.5)], g(120), 2)
    p, q = between(d, c, 0.12), between(d, c, 0.86)
    onto(cv, label(), [down(p, 0.16), down(q, 0.16), down(q, 0.86), down(p, 0.86)])
    cv.poly([down(p, 0.16), down(q, 0.16), down(q, 0.86), down(p, 0.86)], None, g(EDGE), 3)
    # "This way up" on the other side.
    for k in (0.3, 0.58):
        m = between(a, d, k)
        x, y = down(m, 0.62)
        cv.line([(x, y + 36), (x, y - 12)], g(48), 7)
        cv.poly([(x - 13, y - 14), (x, y - 34), (x + 13, y - 6)], g(48))
    box(cv, [(w * 0.80, h * 0.73), (w * 0.93, h * 0.69), (w * 1.08, h * 0.75), (w * 0.95, h * 0.80)], h * 0.2, (230, 190, 150))
    light(cv, 0.5, 0.45, 1.0, 0.5)
    return cv.result()


def dentist(w, h):
    """The chair at a dental clinic, lamp on."""
    cv = Canvas(w, h, ss=2, bg=g(200))
    fade(cv, 214, 188, 0, 0.8)
    # The window with its blinds, and a poster of a tooth.
    x0, y0, x1, y1 = w * 0.05, h * 0.07, w * 0.34, h * 0.56
    cv.rect(x0, y0, x1, y1, fill=g(250), outline=g(90), width=5)
    for i in range(1, 11):
        y = y0 + (y1 - y0) * i / 11
        cv.line([(x0 + 4, y), (x1 - 4, y)], g(168), 5, caps=False)
    px, py = w * 0.86, h * 0.26
    cv.rect(px - 50, py - 66, px + 50, py + 66, fill=g(246), outline=g(70), width=4)
    tooth = [(-28, -30), (-14, -39), (0, -32), (14, -39), (28, -30), (31, -8), (22, 14), (17, 40), (7, 38), (0, 14), (-7, 38), (-17, 40), (-22, 14), (-31, -8)]
    cv.poly([(px + x, py + y) for x, y in tooth], g(200), g(60), 4)
    blur(cv, 1.8)
    cv.poly([(0, h * 0.83), (w, h * 0.79), (w, h), (0, h)], fill=g(150))
    cv.line([(0, h * 0.83), (w, h * 0.79)], g(90), 3)
    shadow(cv, [(w * 0.26, h * 0.92), (w * 0.72, h * 0.88), (w * 0.8, h * 0.96), (w * 0.3, h * 1.0)], 0.55, 8)
    # The lamp's light on the chair.
    m = Image.new("L", cv.img.size, 0)
    ImageDraw.Draw(m).polygon(cv.P([(w * 0.56, h * 0.2), (w * 0.67, h * 0.2), (w * 0.76, h * 0.62), (w * 0.4, h * 0.6)]), fill=120)
    m = m.filter(ImageFilter.GaussianBlur(10 * cv.ss))
    cv.img = Image.composite(Image.new("RGB", cv.img.size, g(255)), cv.img, m)
    cv.d = ImageDraw.Draw(cv.img)
    # Foot, column, seat, back, headrest.
    cv.poly(rounded(w * 0.33, h * 0.88, w * 0.62, h * 0.94, 10), g(96), g(EDGE), 3.5)
    cv.rect(w * 0.44, h * 0.72, w * 0.53, h * 0.89, fill=g(140), outline=g(EDGE), width=3.5)
    pad = g(88)
    cv.poly([(w * 0.13, h * 0.70), (w * 0.155, h * 0.635), (w * 0.33, h * 0.62), (w * 0.56, h * 0.615), (w * 0.57, h * 0.73), (w * 0.34, h * 0.74), (w * 0.15, h * 0.755)],
            pad, g(EDGE), 4)
    cv.poly([(w * 0.52, h * 0.70), (w * 0.515, h * 0.60), (w * 0.70, h * 0.345), (w * 0.755, h * 0.375), (w * 0.765, h * 0.42), (w * 0.60, h * 0.735)], pad, g(EDGE), 4)
    cv.poly([(w * 0.705, h * 0.335), (w * 0.76, h * 0.245), (w * 0.80, h * 0.268), (w * 0.80, h * 0.31), (w * 0.765, h * 0.37)], pad, g(EDGE), 4)
    cv.line([(w * 0.17, h * 0.665), (w * 0.33, h * 0.65), (w * 0.53, h * 0.645)], g(176), 5)
    cv.line([(w * 0.55, h * 0.60), (w * 0.705, h * 0.39)], g(176), 5)
    cv.poly(rounded(w * 0.36, h * 0.52, w * 0.52, h * 0.565, 8), g(196), g(EDGE), 3)
    cv.line([(w * 0.42, h * 0.565), (w * 0.44, h * 0.63)], g(EDGE), 7)
    # The lamp on its arm, and the tray.
    cv.line([(w * 0.95, h * 0.9), (w * 0.95, h * 0.06), (w * 0.76, h * 0.035), (w * 0.625, h * 0.12)], g(EDGE), 14)
    cv.line([(w * 0.95, h * 0.9), (w * 0.95, h * 0.06), (w * 0.76, h * 0.035), (w * 0.625, h * 0.12)], g(222), 7)
    cv.poly([(w * 0.545, h * 0.115), (w * 0.685, h * 0.115), (w * 0.665, h * 0.2), (w * 0.565, h * 0.2)], g(226), g(EDGE), 4)
    cv.ellipse(w * 0.615, h * 0.2, w * 0.05, h * 0.02, fill=g(255), outline=g(EDGE), width=3)
    cv.line([(w * 0.95, h * 0.56), (w * 0.88, h * 0.56)], g(EDGE), 11)
    cv.poly([(w * 0.79, h * 0.545), (w * 0.93, h * 0.545), (w * 0.95, h * 0.59), (w * 0.77, h * 0.59)], g(244), g(EDGE), 3.5)
    for k in range(4):
        x = w * (0.805 + k * 0.032)
        cv.line([(x, h * 0.56), (x + 6, h * 0.50)], g(60), 3.5)
    light(cv, 0.55, 0.45, 1.05, 0.4)
    return cv.result()


PHOTOS = {
    "transfer": transfer, "gas_meter": gas_meter, "bill": bill, "bundle": bundle, "monitor": monitor,
    "villas": villas, "broken_phone": broken_phone, "parcels": parcels, "dentist": dentist, "videocall": videocall,
}


def screened(grey, w, h, cell=5.0, angle=15, tone=0.34):
    """The press's screen: black dots in the light parts, white ones in the dark, sharp where the picture is sharp.
    tone: how much of the plain grey stays under the dots, so that small letters can still be read."""
    s = 3
    v = np.asarray(grey.convert("L").resize((w * s, h * s), Image.LANCZOS)).astype(np.float32) / 255.0
    v = np.clip((v - 0.07) / 0.86, 0, 1) ** 0.82   # paper is not white and ink runs a little: print lighter and harder
    yy, xx = np.mgrid[0:h * s, 0:w * s].astype(np.float32)
    a = math.radians(angle)
    k = math.tau / (cell * s)
    wave = lambda x, y: (np.cos((x * math.cos(a) + y * math.sin(a)) * k) + np.cos((y * math.cos(a) - x * math.sin(a)) * k)) / 4 + 0.5
    # How high the wave has to be for a dot of a given size: read off one dot, so that a grey prints as that grey.
    u = np.linspace(0, 1, 200, endpoint=False) * math.tau
    heights = np.sort(((np.cos(u)[:, None] + np.cos(u)[None, :]) / 4 + 0.5).ravel())
    edge = np.interp(v, np.linspace(0, 1, len(heights)), heights)
    ink = np.where(v <= 0.002, 1.0, np.where(v >= 0.998, 0.0, (wave(xx, yy) > edge).astype(np.float32)))
    cover = ink * (1 - tone) + (1 - v) * tone
    out = np.array(PAPER, np.float32) * (1 - cover[..., None]) + np.array(NEWS_INK, np.float32) * cover[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)


def printed(name, w, h, cell=5.0):
    """A photo as the paper prints it, this many pixels large."""
    return screened(PHOTOS[name](600, round(600 * h / w)), w, h, cell)


def main():
    os.makedirs(STREAMED, exist_ok=True)
    for name in sys.argv[1:] or list(PHOTOS):
        path = os.path.join(STREAMED, name + ".png")
        photo = printed(name, 900, 570)
        # Ink, paper and the soft edges between them: eight tones, a quarter of the size.
        photo.quantize(8, dither=Image.Dither.NONE).save(path, optimize=True)
        print(path, os.path.getsize(path) // 1024, "KB")
        if name == "transfer":
            photo.resize((600, 380), Image.LANCZOS).save(os.path.join(SPRITES, "news_photo.png"))


if __name__ == "__main__":
    main()
