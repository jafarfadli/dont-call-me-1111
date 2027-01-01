"""Textures of chapter 3's car: its printed atlas, the road past the windscreen and the street past the side windows.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_car.py

Writes into Assets/_Game/Art/Story/Textures, and the atlas in English into Assets/StreamingAssets/Room. All names and
numbers are fictional. The same two views are painted again for a snowy night (T_St_CarRoadNight, T_St_CarCityNight, the
game swaps them), and what glows in the car then (T_St_CarGlowNight).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_car  # noqa: E402
from texlib import INK, ROOT, Canvas, hexc, mix, shade  # noqa: E402

OUT = os.path.join(ROOT, "Assets", "_Game", "Art", "Story", "Textures")
FETCHED = os.path.join(ROOT, "Assets", "StreamingAssets", "Room")
GOTHIC = "AppleSDGothicNeo.ttc"
CREAM = hexc("F1E6CC")
RED, NAVY, TEAL, AMBER = hexc("B8432F"), hexc("2F4668"), hexc("4E7E7A"), hexc("E0A33A")

english = False
night = False
NIGHT_BLUE = hexc("18233E")


class Lit(tuple):
    """A colour that gives light of its own: the night does not dim it."""


def dim(c):
    """A day colour under a winter night sky."""
    return c if isinstance(c, Lit) or not night else mix(shade(c, 0.42), NIGHT_BLUE, 0.42)


def lit(h):
    return Lit(hexc(h))


def T(ko, en):
    return en if english else ko


def bold(cv, size):
    return cv.font(GOTHIC, size, index=6)


def heavy(cv, size):
    return cv.font(GOTHIC, size, index=16)


def fit(cv, make, size, text, width):
    while size > 8 and cv.text_width(text, make(cv, size)) > width:
        size -= 1
    return make(cv, size)


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, name + ".png"), optimize=True)
    return name


def gradient(cv, x0, y0, x1, y1, stops, bands=28):
    for i in range(bands):
        t = (i + 0.5) / bands
        for (ta, a), (tb, b) in zip(stops, stops[1:]):
            if ta <= t <= tb:
                c = mix(a, b, (t - ta) / max(tb - ta, 1e-6))
        cv.rect(x0, y0 + (y1 - y0) * i / bands, x1, y0 + (y1 - y0) * (i + 1) / bands + 1, fill=c)


# ---------------------------------------------------------------- the light of the night

def screen(a, xs, ys, mask, colour, k):
    """Screens `colour` onto the pixels (xs, ys) of `a` where `mask`, `k` strong."""
    part = a[ys, xs]
    lifted = 255 - (255 - part) * (1 - np.array(colour, np.float64) / 255 * k)
    a[ys, xs] = np.where(mask[..., None], lifted, part)


def halo(a, cx, cy, r, colour, k=0.5):
    """A lamp's halo in three flat bands; wraps sideways, so a tiled picture stays tiled."""
    h, w = a.shape[:2]
    for reach, part in ((1.0, 0.22), (0.62, 0.3), (0.34, 0.5)):
        rr = r * reach
        ys, xs = np.mgrid[int(max(0, cy - rr)):int(min(h, cy + rr + 1)), int(cx - rr):int(cx + rr + 1)]
        if ys.size:
            screen(a, xs % w, ys, (xs - cx) ** 2 + (ys - cy) ** 2 <= rr * rr, colour, part * k)


def streak(a, cx, y0, length, width, colour, rng, k=0.55):
    """A light lying on the wet road: short broken bars that thin out toward the viewer."""
    h, w = a.shape[:2]
    y = float(y0)
    while y < min(h, y0 + length):
        t = (y - y0) / length
        half = max(1.0, width * (1 - 0.6 * t) * rng.uniform(0.45, 1.0) / 2)
        tall = rng.uniform(3, 9)
        x = cx + rng.uniform(-0.18, 0.18) * width
        ys, xs = np.mgrid[int(y):int(min(h, y + tall)), int(x - half):int(x + half + 1)]
        if ys.size:
            screen(a, xs % w, ys, np.ones(xs.shape, bool), colour, k * (1 - 0.7 * t))
        y += tall + rng.uniform(1, 6)


def snowfall(a, n, sizes, rng, lamps=()):
    """Flakes, brighter where a lamp catches them."""
    h, w = a.shape[:2]
    pts = [(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(*sizes), 0.4) for _ in range(n)]
    for lx, ly, r in lamps:
        for _ in range(26):
            ang, d = rng.uniform(0, 2 * math.pi), r * math.sqrt(rng.random())
            pts.append((lx + d * math.cos(ang), ly + d * math.sin(ang), rng.uniform(*sizes), 0.8))
    for x, y, r, k in pts:
        ys, xs = np.mgrid[int(max(0, y - r)):int(min(h, y + r + 2)), int(x - r):int(x + r + 2)]
        if ys.size:
            screen(a, xs % w, ys, (xs - x) ** 2 + (ys - y) ** 2 <= r * r, (226, 234, 248), k)


# ---------------------------------------------------------------- the printed atlas

def nav(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("DDD6C2"))
    for x0, y0, x1, y1 in ((20, 90, 110, 170), (300, 100, 420, 150), (380, 200, 500, 300), (30, 220, 130, 300)):
        cv.rect(x0, y0, x1, y1, fill=hexc("C9C2AE"))
    cv.ellipse(450, 110, 50, 30, fill=hexc("A9C4A0"))
    cv.line([(0, 260), (160, 230), (330, 250), (512, 215)], hexc("9DC0CE"), 26, caps=False)
    for pts in ([(0, 190), (512, 190)], [(150, 0), (150, 320)], [(340, 0), (360, 320)], [(0, 100), (512, 80)]):
        cv.line(pts, hexc("F8F4E8"), 14, caps=False)
    route = [(230, 320), (230, 192), (350, 190), (345, 120), (400, 112)]
    cv.line(route, NAVY, 18)
    cv.line(route, hexc("5A8AC8"), 10)
    cv.poly([(230, 270), (215, 302), (230, 294), (245, 302)], fill=CREAM, outline=INK, width=3)
    cv.ellipse(400, 104, 15, 15, fill=RED, outline=INK, width=3)
    cv.ellipse(400, 104, 5, 5, fill=CREAM)
    cv.rect(0, 0, w, 70, fill=NAVY)
    name = T("영등포역", "Yeongdeungpo Station")
    cv.text((20, 36), name, fit(cv, heavy, 40, name, w - 40), CREAM, anchor="lm")
    cv.rect(12, 236, 188, 308, fill=CREAM, outline=INK, width=3)
    cv.text((26, 272), T("18분", "18 min"), heavy(cv, 44), INK, anchor="lm")
    return cv.result()


def phone(w, h):
    """A call on a plain phone: a number and nothing else."""
    cv = Canvas(w, h, ss=2, bg=hexc("1E3350"))
    gradient(cv, 0, 0, w, h, [(0, hexc("2E5474")), (1, hexc("14202E"))])
    cv.text((22, 24), "15:02", bold(cv, 22), CREAM, anchor="lm")
    cv.rect(w - 56, 16, w - 22, 32, outline=CREAM, width=2.5)
    cv.rect(w - 53, 19, w - 34, 29, fill=CREAM)
    cv.ellipse(w / 2, 150, 54, 54, fill=hexc("7E94A8"))
    cv.ellipse(w / 2, 132, 19, 19, fill=CREAM)
    cv.ellipse(w / 2, 188, 34, 24, fill=CREAM)
    number = "02-3471-0190"
    cv.text((w / 2, 270), number, fit(cv, heavy, 38, number, w - 20), (255, 255, 255), anchor="mm")
    for x, col, turn in ((66, "C4483A", 1), (w - 66, "4C9A5E", -1)):
        cv.ellipse(x, 450, 40, 40, fill=hexc(col))
        hand = [(x - 17, 450 + 6), (x - 9, 450 - 4), (x, 450 - 6), (x + 9, 450 - 4), (x + 17, 450 + 6)]
        if turn < 0:
            hand = [(x + (px - x) * 0.7 - (py - 450) * 0.7, 450 + (px - x) * 0.7 + (py - 450) * 0.7) for px, py in hand]
        cv.line(hand, (255, 255, 255), 9)
    cv.rect(w / 2 - 50, h - 24, w / 2 + 50, h - 18, fill=hexc("7E94A8"))
    return cv.result()


def receipt(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2EEE2"))
    title = T("고갯길 주유소", "HILLTOP FUEL")
    cv.text((w / 2, 30), title, fit(cv, heavy, 20, title, w - 10), INK, anchor="mm")
    cv.text((w / 2, 60), "2026.12.04", bold(cv, 15), INK, anchor="mm")
    for k, n in enumerate((60, 84, 46, 70, 90, 52)):
        y = 92 + k * 28
        cv.rect(14, y, 14 + n * 0.7, y + 6, fill=hexc("7A7472"))
        cv.rect(w - 44, y, w - 14, y + 6, fill=hexc("7A7472"))
    cv.line([(10, 268), (w - 10, 268)], INK, 2, caps=False)
    cv.text((w / 2, 296), T("40,000원", "₩40,000"), heavy(cv, 22), INK, anchor="mm")
    for k in range(26):
        cv.rect(16 + k * 3.7, 318, 16 + k * 3.7 + (1 + k % 3), 342, fill=INK)
    return cv.result()


def cream(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E9C9B8"))
    cv.rect(0, 0, w, 40, fill=hexc("B8705A"))
    cv.ellipse(w / 2, 90, 26, 26, fill=CREAM)
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        cv.ellipse(w / 2 + 14 * math.cos(a), 90 + 14 * math.sin(a), 9, 9, fill=hexc("D98A7A"))
    name = T("핸드크림", "HAND CREAM")
    cv.text((w / 2, 158), name, fit(cv, heavy, 26, name, w - 8), INK, anchor="mm")
    cv.text((w / 2, 196), T("동백", "camellia"), bold(cv, 22), INK, anchor="mm")
    cv.text((w / 2, 232), "50 ml", bold(cv, 18), INK, anchor="mm")
    return cv.result()


def coupon(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F4E6C4"))
    cv.rect(0, 0, w, 58, fill=hexc("7A4A36"))
    cv.text((20, 29), T("커피 교환권", "COFFEE VOUCHER"), heavy(cv, 34), CREAM, anchor="lm")
    main = T("아메리카노 1잔", "ONE AMERICANO")
    cv.text((20, 108), main, fit(cv, heavy, 56, main, 370), INK, anchor="lm")
    cv.poly([(408, 78), (484, 78), (472, 150), (420, 150)], fill=CREAM, outline=INK, width=4)
    cv.rect(402, 66, 490, 80, fill=hexc("7A4A36"), outline=INK, width=3)
    cv.rect(414, 100, 478, 126, fill=hexc("B8704A"))
    cv.rect(12, 154, w - 12, h - 10, fill=RED)
    survey = T("30초 음성 설문", "30-SECOND VOICE SURVEY")
    cv.text((w / 2, 184), survey, fit(cv, heavy, 40, survey, w - 50), (255, 250, 232), anchor="mm")
    return cv.result()


def label(top, sub):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc("F2EAD2"))
        cv.rect(6, 6, w - 6, h - 6, outline=NAVY, width=7)
        a = T(*top)
        cv.text((w / 2, h * (0.38 if sub else 0.5)), a, fit(cv, heavy, 72, a, w - 40), INK, anchor="mm")
        if sub:
            cv.text((w / 2, h * 0.76), sub, bold(cv, 34), RED, anchor="mm")
        return cv.result()
    return draw


def leaflet(w, h):
    """The centre's leaflet: a way out of debt, a knot coming undone."""
    cv = Canvas(w, h, ss=2, bg=hexc("F2EAD2"))
    cv.rect(0, 0, w, 110, fill=TEAL)
    a, b = T("빚, 혼자", "IN DEBT?"), T("앓지 마세요", "ASK FOR HELP")
    cv.text((w / 2, 38), a, fit(cv, heavy, 40, a, w - 20), CREAM, anchor="mm")
    cv.text((w / 2, 82), b, fit(cv, heavy, 32, b, w - 20), CREAM, anchor="mm")
    cv.ellipse(w / 2, 190, 56, 56, fill=AMBER)
    cv.line([(30, 214), (90, 180), (130, 214), (108, 232), (96, 196), (150, 168), (226, 176)], NAVY, 9)
    name = T("채무상담센터", "DEBT RELIEF CENTRE")
    cv.text((w / 2, 280), name, fit(cv, heavy, 30, name, w - 18), INK, anchor="mm")
    free = T("상담 무료", "free advice")
    cv.text((w / 2, 320), free, bold(cv, 24), RED, anchor="mm")
    return cv.result()


def idcard(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6F2E6"))
    cv.rect(0, 0, w, 44, fill=TEAL)
    name = T("채무상담센터", "DEBT RELIEF CENTRE")
    cv.text((w / 2, 22), name, fit(cv, heavy, 26, name, w - 14), CREAM, anchor="mm")
    cv.rect(16, 58, 84, 142, fill=hexc("C9C2AE"), outline=INK, width=2)
    cv.ellipse(50, 86, 17, 19, fill=hexc("E2B490"))
    cv.ellipse(50, 77, 20, 14, fill=hexc("2E2428"))
    cv.poly([(24, 140), (32, 112), (68, 112), (76, 140)], fill=NAVY)
    who = T("서 상담사", "Ms. Seo")
    cv.text((98, 84), who, fit(cv, heavy, 32, who, w - 104), INK, anchor="lm")
    job = T("상담팀", "Counsellor")
    cv.text((98, 122), job, fit(cv, bold, 24, job, w - 104), INK, anchor="lm")
    return cv.result()


def plate(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("26364E"))
    cv.rect(8, 8, w - 8, h - 8, outline=CREAM, width=4)
    cv.text((w / 2, 44), T("주차 중 연락처", "PARKED? PLEASE CALL"), heavy(cv, 34), hexc("E8C878"), anchor="mm")
    cv.text((w / 2, 108), "010-5820-3164", heavy(cv, 48), (255, 252, 240), anchor="mm")
    return cv.result()


def climate(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2A2A32"))
    for x, mark in ((70, "C"), (256, "F"), (442, "M")):
        cv.ellipse(x, 52, 36, 36, fill=hexc("8A8A90"), outline=INK, width=4)
        cv.ellipse(x, 52, 24, 24, fill=hexc("55555E"))
        cv.line([(x, 52), (x + (-20 if mark == "F" else 16), 34)], CREAM, 6)
    cv.rect(124, 14, 202, 24, fill=RED)
    cv.rect(124, 76, 202, 86, fill=hexc("5A8AC8"))
    cv.text((163, 50), "24°", heavy(cv, 34), hexc("F6C86A"), anchor="mm")
    cv.text((349, 50), "A/C", heavy(cv, 30), CREAM, anchor="mm")
    return cv.result()


def cluster(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("14161E"))
    for x, n, ang in ((130, "40", -150), (382, "2", -170)):
        cv.ellipse(x, 82, 68, 68, fill=hexc("22283A"), outline=hexc("9AA4B4"), width=4)
        for k in range(11):
            a = math.radians(-210 + k * 24)
            cv.line([(x + 56 * math.cos(a), 82 + 52 * math.sin(a)), (x + 68 * math.cos(a), 82 + 62 * math.sin(a))], CREAM, 3)
        a = math.radians(ang)
        cv.line([(x, 82), (x + 52 * math.cos(a), 82 + 52 * math.sin(a))], hexc("E8584A"), 6)
        cv.ellipse(x, 82, 10, 10, fill=hexc("C9C8C4"))
        cv.text((x, 120), n, bold(cv, 24), CREAM, anchor="mm")
    cv.rect(232, 56, 280, 100, fill=hexc("243A34"))
    cv.text((256, 78), "D", heavy(cv, 32), hexc("9CE0B0"), anchor="mm")
    cv.text((256, 130), "-2°C", bold(cv, 22), hexc("9CC4E0"), anchor="mm")
    return cv.result()


def atlas_image(lang="ko"):
    global english
    english = lang == "en"
    draw = {"nav": nav, "phone": phone, "receipt": receipt, "cream": cream, "coupon": coupon,
            "debt": label(("채무상담", "DEBT RELIEF"), None), "clients": label(("내담자", "CLIENTS"), "2026"),
            "leaflet": leaflet, "idcard": idcard,
            "plate": plate, "climate": climate, "cluster": cluster, "tab": label(("상담일지", "CASE NOTES"), None)}
    img = Image.new("RGB", atlas_car.SIZE, (90, 90, 96))
    for key, (x0, y0, x1, y1) in atlas_car.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    english = False
    return img


# ---------------------------------------------------------------- the road past the windscreen

# The picture stands on a plane at x = PX, PW by PH metres, its middle at height PZ (story_car.py). It is painted as
# the passenger's eyes would see the street through that plane, so every thing in it is placed in metres.
EYE = (0.02, -0.38, 1.10)
PX, PW, PH, PZ = 5.0, 14.0, 7.0, 0.9
ROAD_W, ROAD_H = 1536, 768
GROUND = -0.35
HAZE = hexc("D6D8D8")


def pt(x, y, z):
    k = (PX - EYE[0]) / (x - EYE[0])
    yy, zz = EYE[1] + (y - EYE[1]) * k, EYE[2] + (z - EYE[2]) * k
    return ((PW / 2 - yy) / PW * ROAD_W, (PZ + PH / 2 - zz) / PH * ROAD_H)


def far(c, x):
    """A colour paling into the winter air; at night, sinking into the falling snow."""
    if night:
        if isinstance(c, Lit):
            return mix(c, hexc("3A4668"), min(0.5, max(0.0, (x - 30) / 260)))
        return mix(dim(c), hexc("2B3656"), min(0.8, max(0.0, (x - 14) / 110)))
    return mix(c, HAZE, min(0.75, max(0.0, (x - 14) / 130)))


def face(cv, x, y0, y1, z0, z1, fill, outline=True):
    """A rectangle across the street, facing the car."""
    cv.poly([pt(x, y0, z0), pt(x, y1, z0), pt(x, y1, z1), pt(x, y0, z1)], fill=far(fill, x), outline=far(INK, x) if outline else None, width=max(0.8, 30 / x))


def side(cv, y, x0, x1, z0, z1, fill, outline=True):
    """A rectangle along the street."""
    cv.poly([pt(x0, y, z0), pt(x1, y, z0), pt(x1, y, z1), pt(x0, y, z1)], fill=far(fill, x0), outline=far(INK, x0) if outline else None, width=max(0.8, 30 / x0))


def floor(cv, y0, y1, x0, x1, fill, z=GROUND):
    cv.poly([pt(x0, y0, z), pt(x0, y1, z), pt(x1, y1, z), pt(x1, y0, z)], fill=far(fill, x0))


def scale(x):
    """Pixels to a metre at this distance."""
    return (PX - EYE[0]) / (x - EYE[0]) / PW * ROAD_W


def tree(cv, x, y, rng):
    """A bare ginkgo: a straight trunk and short upward branches."""
    col = far(hexc("5A4A40"), x)
    cv.line([pt(x, y, GROUND), pt(x, y, 4.6)], col, max(1.0, 0.2 * scale(x)))
    for k in range(13):
        z = 1.7 + k * 0.27
        s = -1 if k % 2 else 1
        reach = (1.25 - k * 0.075) * rng.uniform(0.7, 1.15)
        mid = pt(x, y + s * reach * 0.55, z + 0.3)
        end = pt(x, y + s * reach, z + 0.85)
        cv.line([pt(x, y, z), mid, end], col, max(0.8, 0.055 * scale(x)))
        cv.line([mid, pt(x, y + s * reach * 0.5, z + 0.75)], col, max(0.6, 0.028 * scale(x)))


def block(cv, x0, x1, y, height, wall, rng, sign):
    """A building along the street: its wall along the road and the end that faces the car."""
    s = 1 if y > 0 else -1
    face(cv, x0, y, y + s * 9, GROUND, height, shade(wall, 1.08))
    side(cv, y, x0, x1, GROUND, height, wall)
    z = 3.3
    while z < height - 1.2:
        xx = x0 + 0.6
        while xx < x1 - 1.6:
            glass = hexc("7C93A6") if rng.random() < 0.75 else hexc("EBD9A4")
            if night:
                glass = lit("E8C880") if glass == hexc("EBD9A4") and int(xx * 7 + z * 3) % 2 else hexc("5A6E8A")
            side(cv, y, xx, xx + 1.5, z, z + 1.3, glass, x0 < 45)
            xx += 2.3
        z += 2.6
    # At night nearly every shutter is down and every sign dark.
    open_ = night and int(x0) % 5 == 0
    side(cv, y, x0 + 0.3, x1 - 0.3, GROUND + 0.05, 2.0, hexc("5E5A60"))
    xx = x0 + 0.8
    while xx < x1 - 1.5:
        pane = hexc("E8CF94") if not night else lit("E8C478") if open_ else hexc("8A929C")
        side(cv, y, xx, xx + 1.1, GROUND + 0.15, 1.75, pane, x0 < 45)
        xx += 1.6
    side(cv, y, x0 + 0.3, x1 - 0.3, 2.15, 2.95, Lit(sign) if open_ else sign)
    if night:
        side(cv, y, x0, x1, height - 0.05, height + 0.16, lit("8E9CC0"), False)
        if open_:
            lamps.append(("shop", x0 + (x1 - x0) / 2, y, 1.1, (232, 196, 120)))


def bus(cv, x, y, body, stripe, number, oncoming):
    w = 2.5
    end = x + 10.5
    inner = y - w / 2 if y > EYE[1] else y + w / 2
    side(cv, inner, x, end, 0.15, 2.95, shade(body, 0.85))
    side(cv, inner, x + 0.4, end - 0.4, 1.45, 2.45, hexc("394A5E"))
    for k in range(1, 6):
        side(cv, inner, x + k * 1.7, x + k * 1.7 + 0.12, 1.45, 2.45, body, False)
    side(cv, inner, x, end, 0.75, 1.05, stripe, False)
    face(cv, x, y - w / 2, y + w / 2, 0.15, 3.0, body)
    face(cv, x, y - w / 2 + 0.2, y + w / 2 - 0.2, 1.35, 2.4, lit("8A8670") if night else hexc("34465C"))
    face(cv, x, y - w / 2, y + w / 2, 0.75, 1.0, stripe)
    face(cv, x, y - 0.7, y + 0.7, 2.52, 2.9, hexc("1C1C22"))
    cx, cy = pt(x, y, 2.71)
    cv.text((cx, cy), number, heavy(cv, max(9, int(0.34 * scale(x)))), hexc("F6C85A"), anchor="mm")
    if night:
        for s in (-1, 1):
            lamps.append(("head" if oncoming else "tail", x, y + s * 0.95, 0.5, (255, 236, 180) if oncoming else (240, 66, 50)))
    for s in (-1, 1):
        cx, cy = pt(x, y + s * 0.95, 0.5)
        r = 0.14 * scale(x)
        cv.ellipse(cx, cy, r, r * 0.8, fill=hexc("FFF0C0") if oncoming else hexc("FF5A44" if night else "E0483A"), outline=INK, width=1)
        face(cv, x, y + s * 0.75, y + s * 1.2, GROUND, 0.18, hexc("22222A"))


def car(cv, x, y, body):
    face(cv, x, y - 0.86, y + 0.86, -0.1, 0.65, body)
    cv.poly([pt(x, y - 0.8, 0.65), pt(x, y + 0.8, 0.65), pt(x, y + 0.62, 1.12), pt(x, y - 0.62, 1.12)], fill=far(body, x), outline=INK, width=max(1, 30 / x))
    cv.poly([pt(x, y - 0.68, 0.7), pt(x, y + 0.68, 0.7), pt(x, y + 0.55, 1.04), pt(x, y - 0.55, 1.04)], fill=far(hexc("34465C"), x))
    for s in (-1, 1):
        face(cv, x, y + s * 0.52, y + s * 0.82, 0.36, 0.52, lit("FF5440") if night else hexc("D8443A"))
        if night:
            lamps.append(("tail", x, y + s * 0.67, 0.44, (240, 66, 50)))
        face(cv, x, y + s * 0.55, y + s * 0.85, GROUND, -0.05, hexc("22222A"))
    face(cv, x, y - 0.26, y + 0.26, 0.14, 0.32, hexc("EDEBE2"))


lamps = []          # what shines at night, as (kind, x, y, z, colour)


def road(w=ROAD_W, h=ROAD_H, late=False):
    """A Seoul arterial on a grey-bright, dry afternoon in early December, seen from the car's own lane. `late`: the same
    at a quarter past eleven on a snowy night."""
    global night
    night = late
    lamps.clear()
    rng = np.random.default_rng(31)
    cv = Canvas(w, h, ss=2, bg=hexc("C4CED6"))
    hy = pt(1000, 0, GROUND)[1]
    gradient(cv, 0, 0, w, hy + 4, [(0, hexc("121A30")), (0.6, hexc("222E4E")), (1, hexc("3C4668"))] if night
             else [(0, hexc("A9BCCE")), (0.6, hexc("D2D8DA")), (1, hexc("EAE4D6"))])
    for k in range(0 if night else 9):
        cv.ellipse(float(rng.uniform(0, w)), float(rng.uniform(20, hy * 0.6)), float(rng.uniform(90, 220)), float(rng.uniform(10, 24)), fill=hexc("D9DEDF"))
    # Far towers and a hill where the road runs out.
    cv.ellipse(w * 0.62, hy + 40, 330, 90, fill=hexc("1E2844" if night else "AAB6B8"))
    x = -20
    while x < w:
        bw = float(rng.uniform(26, 64))
        top = hy - float(rng.uniform(14, 80))
        tone = float(rng.random())
        cv.rect(x, top, x + bw, hy + 2, fill=mix(hexc("252E4C"), hexc("303858"), tone) if night else mix(hexc("A2AEB8"), hexc("BEBCB8"), tone))
        if night:
            for k in range(int(bw * (hy - top) / 520)):
                wx, wy = x + 4 + (k * 23 + int(tone * 90)) % max(1, int(bw - 10)), top + 5 + (k * 17) % max(1, int(hy - top - 8))
                cv.rect(wx, wy, wx + 3, wy + 3, fill=hexc("D8B878" if k % 3 else "8AA4C8"))
        x += bw + float(rng.uniform(0, 14))
    cv.rect(0, hy, w, h, fill=dim(hexc("B6B2AA")))
    # The ground: our lane, one to the right, the two of the median bus lanes, the other side, pavements.
    floor(cv, -8.0, 14.4, 1.3, 600, hexc("77767E"))
    floor(cv, -11.5, -8.0, 1.3, 600, hexc("B4ACA0"))
    floor(cv, 14.4, 18.0, 1.3, 600, hexc("B4ACA0"))
    for y0, y1 in ((-8.0, -7.8), (14.2, 14.4)):
        floor(cv, y0, y1, 1.3, 160, hexc("D2CEC4"))
    for y in (-4.8, -1.6, 11.2):
        x = 3.0
        while x < 90:
            floor(cv, y - 0.07, y + 0.07, x, x + 3.0, hexc("ECE8DC"))
            x += 8.0
    floor(cv, 1.54, 1.68, 1.3, 400, hexc("5E86B8"))
    for y in (4.75, 5.0):
        floor(cv, y - 0.06, y + 0.06, 1.3, 400, hexc("E2AE3A"))
    floor(cv, 7.9, 8.04, 1.3, 400, hexc("5E86B8"))
    # Everything standing, the farthest first.
    things = []
    walls = ["B09488", "BEB09C", "94A0A8", "C2A27E", "A6785E", "8E9A8E", "CFC4AC"]
    signs = ["B8432F", "2F4668", "4E7E7A", "D89A34", "6E4A6E", "E8DEC4"]
    for s, y in ((-1, -12.0), (1, 18.5)):
        x, i = 9.0 if s < 0 else 16.0, 0 if s < 0 else 3
        while x < 150:
            length = float(rng.uniform(7, 13))
            things.append((x + 0.01, lambda a=x, b=x + length - 0.4, yy=y, hh=float(rng.uniform(5.5, 13)), k=i:
                           block(cv, a, b, yy, hh, hexc(walls[(k * 3) % 7]), rng, hexc(signs[k % 6]))))
            x += length
            i += 1
    for i in range(14):
        things.append((11 + i * 7.5, lambda x=11 + i * 7.5: tree(cv, x, -8.7, rng)))
        things.append((14 + i * 7.5, lambda x=14 + i * 7.5: tree(cv, x, 15.2, rng)))

    def sign_board():
        x = 34.0
        for y in (-7.6, 4.9):
            cv.line([pt(x, y, GROUND), pt(x, y, 6.2)], far(hexc("6E7880"), x), 0.22 * scale(x))
        cv.line([pt(x, -7.6, 5.9), pt(x, 4.9, 5.9)], far(hexc("6E7880"), x), 0.14 * scale(x))
        face(cv, x, -5.6, 1.8, 4.2, 6.4, lit("2A5E50") if night else hexc("2E6A54"))
        cx, cy = pt(x, -1.9, 5.65)
        white = hexc("D4DCD8" if night else "FFFDF2")
        cv.text((cx, cy), "영등포역", heavy(cv, int(0.95 * scale(x))), white, anchor="mm")
        cx, cy = pt(x, -1.9, 4.7)
        cv.text((cx, cy), "Yeongdeungpo Stn. 1.2km", bold(cv, int(0.48 * scale(x))), white, anchor="mm")

    def lights():
        x = 24.0
        cv.line([pt(x, -7.7, GROUND), pt(x, -7.7, 5.0), pt(x, -3.6, 5.05)], far(hexc("555A62"), x), 0.16 * scale(x))
        face(cv, x, -4.6, -3.2, 4.55, 5.05, hexc("2A2A30"))
        for y, c in ((-3.45, "5A3030"), (-3.9, "5A4A2A"), (-4.35, "5CE08A")):
            cx, cy = pt(x, y, 4.8)
            cv.ellipse(cx, cy, 0.17 * scale(x), 0.17 * scale(x), fill=hexc(c))
        if night:
            lamps.append(("signal", x, -4.35, 4.8, (92, 224, 138)))

    def street_lamp(x, y):
        s = 1 if y < 0 else -1
        cv.line([pt(x, y, GROUND), pt(x, y, 5.7), pt(x, y + s * 1.3, 5.95)], far(hexc("4A5060"), x), max(1.0, 0.13 * scale(x)))
        cx, cy = pt(x, y + s * 1.35, 5.9)
        cv.ellipse(cx, cy, max(1.5, 0.28 * scale(x)), max(1.0, 0.13 * scale(x)), fill=far(lit("FFE6A8"), x))
        lamps.append(("street", x, y + s * 1.35, 5.9, (255, 206, 130)))
    things.append((34.0, sign_board))
    things.append((24.0, lights))
    things.append((17.0, lambda: car(cv, 17.0, 0.0, hexc("DAD6CA"))))
    things.append((31.0, lambda: car(cv, 31.0, -3.2, hexc("3C4A5E"))))
    things.append((52.0, lambda: car(cv, 52.0, 0.1, hexc("8E3B36"))))
    things.append((21.0, lambda: bus(cv, 21.0, -6.2, hexc("5E8A52"), hexc("E8E2CC"), "7612", False)))
    things.append((27.0, lambda: bus(cv, 27.0, 6.4, hexc("3F6A9E"), hexc("E8E2CC"), "260", True)))
    things.append((55.0, lambda: bus(cv, 55.0, 3.2, hexc("B8483A"), hexc("E8E2CC"), "9707", False)))
    if night:
        for i in range(8):
            for y, dx in ((-8.4, 0.0), (14.7, 4.5)):
                x = 13.0 + i * 11.0 + dx
                things.append((x - 0.02, lambda a=x, b=y: street_lamp(a, b)))
    for _, draw in sorted(things, key=lambda t: -t[0]):
        draw()
    if not night:
        return save(cv.result(), "T_St_CarRoad")
    night = False
    a = np.asarray(cv.result(), np.float64).copy()
    more = np.random.default_rng(311)
    caught = []
    for kind, x, y, z, colour in sorted(lamps, key=lambda t: -t[1]):
        px, py = pt(x, y, z)
        k = (PX - EYE[0]) / (x - EYE[0]) / PW * ROAD_W
        gx, gy = pt(x, y, GROUND)
        if kind == "street":
            halo(a, px, py, max(9, 1.25 * k), colour, 0.75)
            streak(a, gx, gy, max(14, 2.6 * k), max(4, 0.5 * k), colour, more, 0.42)
            if x < 45:
                caught.append((px, py + 0.5 * k, 1.2 * k))
        elif kind == "shop":
            halo(a, px, py, max(8, 1.6 * k), colour, 0.35)
            streak(a, gx, gy, max(10, 1.6 * k), max(5, 1.2 * k), colour, more, 0.3)
        else:
            halo(a, px, py, max(6, (0.62 if kind != "head" else 0.9) * k), colour, 0.7)
            streak(a, gx, gy + 2, max(14, 2.2 * k), max(3, 0.28 * k), colour, more, 0.62)
    snowfall(a, 850, (0.7, 2.2), more, caught)
    return save(Image.fromarray(np.uint8(np.clip(a, 0, 255) + 0.5)), "T_St_CarRoadNight")


# ---------------------------------------------------------------- the street past the side windows

SHOPS = [("국밥", "B8432F", "F2D9A0"), ("약국", "4E7E5A", "DCE8D8"), ("분식", "D8862E", "F6E0A8"), ("꽃집", "A85A72", "EAD8D0"), ("세탁", "3F6A9E", "D4E0E8"),
         ("미용실", "6E4A6E", "E4D4DC"), ("안경", "2F4668", "D8DCE0"), ("빵집", "8A5A36", "F0DCB0"), ("문구", "4E7E7A", "E0E4CC"), ("치킨", "B86A26", "F2D08A")]


def city(w=4096, h=1024, late=False):
    """Shops by day, going past: a dry pavement, bare trees. Tiles sideways. `late`: the same street on a snowy night, the
    shutters down but for one shop in five."""
    global night
    night = late
    more = np.random.default_rng(171)
    shine, caught = [], []          # halos as (x, y, r, colour, strength), and where the snow is caught
    rng = np.random.default_rng(17)
    cv = Canvas(w, h, ss=1, bg=hexc("C4CED6"))
    gradient(cv, 0, 0, w, h * 0.5, [(0, hexc("141C34")), (1, hexc("3A4466"))] if night else [(0, hexc("A6BACC")), (1, hexc("E6E2D6"))])
    walls = ["B09488", "C8B89C", "98A4AA", "C4A47E", "A8785E", "93A092", "D2C6AC"]
    x, i, joints = 0, 0, []
    while x < w - 10:
        bw = int(rng.integers(360, 470))
        if w - (x + bw) < 300:
            bw = w - x
        name, col, inside = SHOPS[i % len(SHOPS)]
        wall = hexc(walls[(i * 3) % 7])
        top = h * float(rng.uniform(0.03, 0.2))
        open_ = night and name in ("약국", "국밥") and i < len(SHOPS)
        cv.rect(x, top, x + bw, h * 0.74, fill=dim(wall), outline=INK, width=6)
        cv.rect(x - 2, top - 12, x + bw + 2, top + 8, fill=dim(shade(wall, 0.72)), outline=INK, width=4)
        if night:
            cv.rect(x - 2, top - 22, x + bw + 2, top - 10, fill=hexc("B4C0DC"), outline=INK, width=3)
        for k in range(3):
            wx = x + bw * (0.1 + 0.3 * k)
            glass = hexc("7E98AC") if rng.random() < 0.75 else hexc("EAD6A0")
            if night:
                glass = hexc("EBC67C") if glass == hexc("EAD6A0") and (i + k) % 2 == 0 else hexc("26324E")
            cv.rect(wx, h * 0.17, wx + bw * 0.2, h * 0.29, fill=glass, outline=INK, width=5)
            cv.line([(wx + bw * 0.1, h * 0.17), (wx + bw * 0.1, h * 0.29)], dim(hexc("E8E2D2")), 6, caps=False)
            cv.rect(wx - 6, h * 0.29, wx + bw * 0.2 + 6, h * 0.302, fill=dim(hexc("E8E2D2")))
        cv.rect(x + 16, h * 0.325, x + bw - 16, h * 0.435, fill=hexc(col) if open_ else dim(hexc(col)), outline=INK, width=6)
        cv.text((x + bw / 2, h * 0.38), name, heavy(cv, 84), hexc("FFF8E4") if open_ or not night else hexc("6E7894"), anchor="mm")
        shut = night and not open_
        cv.rect(x + 22, h * 0.46, x + bw - 22, h * 0.72, fill=hexc("434C66") if shut else hexc(inside), outline=INK, width=6)
        for k in (1, 2):
            kx = x + 22 + (bw - 44) * k / 3
            if not shut:
                cv.line([(kx, h * 0.46), (kx, h * 0.72)], hexc("6E5444"), 10, caps=False)
        for k in range(9):
            gx = x + 50 + float(rng.uniform(0, bw - 120))
            gy = h * float(rng.uniform(0.58, 0.68))
            box_w, tone = float(rng.uniform(16, 40)), float(rng.uniform(0.2, 0.7))
            if not shut:
                cv.rect(gx, gy, gx + box_w, h * 0.7, fill=mix(hexc(col), hexc(inside), tone))
        if shut:
            # The rolled shutter's ribs.
            for k in range(1, 11):
                cv.line([(x + 28, h * (0.46 + k * 0.0237)), (x + bw - 28, h * (0.46 + k * 0.0237))], hexc("2C344C"), 5, caps=False)
        if open_:
            shine.append((x + bw / 2, h * 0.38, bw * 0.55, hexc(inside), 0.35))
            shine.append((x + bw / 2, h * 0.6, bw * 0.62, hexc(inside), 0.35))
        # A striped awning on every other front.
        if i % 2 == 0:
            n = int((bw - 24) // 44)
            step = (bw - 24) / n
            for k in range(n):
                ax = x + 12 + k * step
                stripe = hexc(col) if k % 2 else hexc("EDE4D0")
                cv.poly([(ax, h * 0.445), (ax + step, h * 0.445), (ax + step, h * 0.497), (ax + step / 2, h * 0.515), (ax, h * 0.497)], fill=stripe if open_ else dim(stripe), outline=INK, width=2)
            if night:
                cv.rect(x + 12, h * 0.437, x + bw - 12, h * 0.449, fill=hexc("B4C0DC"), outline=INK, width=2)
        joints.append(x)
        x += bw
        i += 1
    cv.rect(0, h * 0.72, w, h * 0.81, fill=hexc("6C7796" if night else "B8B0A4"))
    cv.line([(0, h * 0.72), (w, h * 0.72)], INK, 5, caps=False)
    for k in range(32):
        cv.line([(k * w / 32, h * 0.725), (k * w / 32 - 50, h * 0.808)], hexc("5E6888" if night else "A49C90"), 4, caps=False)
    cv.rect(0, h * 0.81, w, h * 0.835, fill=hexc("A8B4D0" if night else "D8D4CA"), outline=INK, width=4)
    cv.rect(0, h * 0.835, w, h, fill=hexc("222A42" if night else "76757E"))
    cv.rect(0, h * 0.91, w, h * 0.918, fill=dim(hexc("E6E2D6")))
    for k in range(9):
        px = float(rng.uniform(60, w - 60))
        coat = hexc(("3C4A6A", "8A5A4C", "4E6E5E", "B08A3E", "2E2E38")[k % 5])
        if night and k % 3:
            continue                    # few are still out
        coat = dim(coat)
        cv.rect(px - 14, h * 0.69, px - 3, h * 0.765, fill=hexc("2A2832"))
        cv.rect(px + 3, h * 0.69, px + 14, h * 0.765, fill=hexc("2A2832"))
        cv.poly([(px - 20, h * 0.6), (px + 20, h * 0.6), (px + 27, h * 0.71), (px - 27, h * 0.71)], fill=coat, outline=INK, width=4)
        cv.ellipse(px, h * 0.575, 19, 23, fill=mix(hexc("E2B490"), NIGHT_BLUE, 0.35 if night else 0.0), outline=INK, width=3)
        cv.ellipse(px, h * 0.56, 21, 18, fill=hexc("2E2428") if k % 3 else coat)
    bark = dim(hexc("5A4A40"))
    # The trees stand between two shops, clear of their names.
    for tx in joints[1::2] + [joints[0] + 4]:
        cv.line([(tx, h * 0.79), (tx, h * 0.14)], bark, 20)
        for j in range(10):
            y = h * (0.5 - j * 0.037)
            s = -1 if j % 2 else 1
            reach = (120 - j * 8) * float(rng.uniform(0.7, 1.15))
            cv.line([(tx, y), (tx + s * reach * 0.55, y - 34), (tx + s * reach, y - 92)], bark, 8)
            cv.line([(tx + s * reach * 0.55, y - 34), (tx + s * reach * 0.5, y - 84)], bark, 4)
        cv.ellipse(tx, h * 0.792, 70, 11, fill=hexc("B4C0DC" if night else "8A8074"), outline=INK, width=4)
    if not night:
        return save(cv.result().resize((w // 2, h // 2), Image.LANCZOS), "T_St_CarCity")
    night = False
    # Street lamps at the kerb, every quarter of the picture.
    for k in range(4):
        lx = w * (k + 0.5) / 4 + 60
        cv.line([(lx, h * 0.815), (lx, h * 0.1), (lx + 54, h * 0.085)], hexc("10141F"), 13)
        cv.ellipse(lx + 62, h * 0.095, 34, 13, fill=hexc("FFE6A8"))
        shine.append((lx + 62, h * 0.105, 190, (255, 206, 130), 0.72))
        caught.append((lx + 62, h * 0.22, 150))
    a = np.asarray(cv.result(), np.float64).copy()
    for sx, sy, r, colour, k in shine:
        halo(a, sx, sy, r, colour, k)
    for sx, sy, r, colour, k in shine:
        if k > 0.5 or sy > h * 0.3:                     # the lamps and the open shops lie on the wet road
            streak(a, sx, h * 0.838, h * 0.16, 46 if k > 0.5 else r * 0.7, colour, more, 0.42)
    for k in range(3):                                  # tail lights left standing at the kerb's side
        streak(a, float(more.uniform(0, w)), h * 0.84, h * 0.13, 34, (232, 70, 52), more, 0.5)
    snowfall(a, 2600, (1.4, 4.2), more, caught)
    out = Image.fromarray(np.uint8(np.clip(a, 0, 255) + 0.5))
    return save(out.resize((w // 2, h // 2), Image.LANCZOS), "T_St_CarCityNight")


def glow():
    """What gives light in the car at night, on one sheet: the map with nowhere named on it (the top 512 x 320) and the
    instruments (below it, 512 x 160). No words, so one picture serves both languages."""
    w, h = 512, 320
    cv = Canvas(w, h, ss=2, bg=hexc("1E2A46"))
    for x0, y0, x1, y1 in ((20, 70, 110, 160), (300, 90, 420, 150), (380, 200, 500, 300), (30, 220, 130, 300)):
        cv.rect(x0, y0, x1, y1, fill=hexc("26345A"))
    cv.ellipse(450, 104, 50, 30, fill=hexc("24463E"))
    cv.line([(0, 268), (160, 238), (330, 258), (512, 222)], hexc("2C5476"), 26, caps=False)
    for pts in ([(0, 190), (512, 190)], [(150, 0), (150, 320)], [(340, 0), (360, 320)], [(0, 78), (512, 58)]):
        cv.line(pts, hexc("52648C"), 14, caps=False)
    route = [(230, 320), (230, 192), (350, 190), (344, 66), (470, 61), (512, 60)]
    cv.line(route, hexc("3C78C8"), 18)
    cv.line(route, hexc("8CC8FF"), 9)
    cv.poly([(230, 262), (212, 298), (230, 289), (248, 298)], fill=CREAM, outline=INK, width=3)
    cv.rect(0, 0, w, 40, fill=hexc("121A2E"))
    cv.text((18, 20), "23:15", heavy(cv, 28), CREAM, anchor="lm")
    cv.text((w - 18, 20), "-7°C", bold(cv, 28), hexc("9CC4E0"), anchor="rm")
    sheet_ = Image.new("RGB", (512, 512), (20, 22, 30))
    sheet_.paste(cv.result(), (0, 0))
    cv = Canvas(512, 160, ss=2, bg=hexc("10141E"))
    for x, n, ang in ((130, "40", -150), (382, "2", -170)):
        cv.ellipse(x, 82, 68, 68, fill=hexc("18233A"), outline=hexc("F0B45A"), width=5)
        for k in range(11):
            t = math.radians(-210 + k * 24)
            cv.line([(x + 56 * math.cos(t), 82 + 52 * math.sin(t)), (x + 68 * math.cos(t), 82 + 62 * math.sin(t))], hexc("FFF0CC"), 3)
        t = math.radians(ang)
        cv.line([(x, 82), (x + 52 * math.cos(t), 82 + 52 * math.sin(t))], hexc("FF6A50"), 6)
        cv.ellipse(x, 82, 10, 10, fill=hexc("F0B45A"))
        cv.text((x, 120), n, bold(cv, 24), hexc("FFF0CC"), anchor="mm")
    cv.rect(232, 56, 280, 100, fill=hexc("1E4A3C"))
    cv.text((256, 78), "D", heavy(cv, 32), hexc("B8FFD0"), anchor="mm")
    cv.text((256, 130), "-7°C", bold(cv, 22), hexc("B4DCF8"), anchor="mm")
    sheet_.paste(cv.result(), (0, 320))
    return save(sheet_, "T_St_CarGlowNight")


def signs():
    os.makedirs(FETCHED, exist_ok=True)
    atlas_image("en").save(os.path.join(FETCHED, "T_St_CarSigns_en.jpg"), quality=90, subsampling=0, optimize=True)
    return save(atlas_image(), "T_St_CarSigns")


if __name__ == "__main__":
    print("wrote", signs(), road(), city(), road(late=True), city(late=True), glow())
