"""The photos people send in Chats, drawn like the rest of the game's 2D art: ink lines, flat colours, a little paper
grain and a phone camera's soft vignette. 480 x 320, shown at half that size in a message.

Run: python3 Tools/ArtGen/chat_photos.py   (writes Assets/_Game/UI/Sprites/chat_*.png)
"""
import glob
import math

import numpy as np
from PIL import Image, ImageFilter, ImageFont

from texlib import Canvas, fbm, hexc, mix, shade, wobble
from ui_art import INK, save

W, H = 480, 320
SS = 3


def canvas(bg):
    return Canvas(W, H, ss=SS, mode="RGB", bg=hexc(bg))


def font(size):
    path = sorted(glob.glob("/System/Library/Fonts/*W7*.ttc") or glob.glob("/System/Library/Fonts/*W6*.ttc"))[0]
    return ImageFont.truetype(path, int(size * SS))


def finish(cv, name, warm=0.0, seed=1):
    """Grain, a soft light from the upper left and a vignette, then the rounded picture."""
    img = np.asarray(cv.result()).astype(np.float32)
    grain = fbm(W, H, seed)[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.45) / (W * 0.72)) ** 2 + ((yy - H * 0.45) / (H * 0.78)) ** 2)[..., None]
    img *= (0.94 + 0.12 * grain) * (1.06 - 0.3 * np.clip(r, 0, 1.4) ** 2.2)
    img *= np.array([1 + warm, 1.0, 1 - warm], np.float32)
    save(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), name)


def steam(cv, x, y, h, col, w=7):
    pts = [(x + math.sin(i / 3.2) * 9, y - i * h / 16) for i in range(17)]
    cv.line(pts, col, w)


def stew():
    cv = canvas("C9BFA6")
    rng = np.random.default_rng(4)
    # Kitchen tiles behind, the hob in front.
    for j in range(4):
        for i in range(9):
            c = mix(hexc("D9D0B8"), hexc("C3B89C"), float(rng.random()))
            cv.rect(i * 60 - 20 * (j % 2), j * 44 - 14, i * 60 + 58 - 20 * (j % 2), j * 44 + 28, fill=c)
    cv.rect(0, 150, W, H, fill=hexc("4B4650"))
    cv.line([(0, 150), (W, 150)], INK, 5)
    cv.rect(0, 150, W, 163, fill=hexc("6A6470"))
    # The burner: blue flames under the pot and the iron grate.
    cv.ellipse(240, 268, 196, 40, fill=hexc("2A2630"), outline=INK, width=4)
    for i in range(15):
        a = math.pi * (0.06 + 0.88 * i / 14)
        x, y = 240 + math.cos(a) * 146, 258 + math.sin(a) * 26
        cv.poly([(x - 9, y), (x, y - 34), (x + 9, y)], fill=hexc("4E86C9"))
        cv.poly([(x - 5, y), (x, y - 20), (x + 5, y)], fill=hexc("BFE1F2"))
    for x in (92, 388):
        cv.line([(x, 280), (x + (30 if x < 240 else -30), 250)], INK, 12)
    # The black earthenware pot.
    pot = [(74, 128), (84, 206), (128, 252), (240, 268), (352, 252), (396, 206), (406, 128)]
    cv.poly(pot, fill=hexc("3A322F"), outline=INK, width=6)
    cv.line([(98, 180), (108, 208), (140, 236)], hexc("6B5A52"), 8)
    for s in (-1, 1):
        cv.ellipse(240 + s * 172, 146, 22, 13, fill=hexc("3A322F"), outline=INK, width=5)
    cv.ellipse(240, 128, 168, 60, fill=hexc("4E433E"), outline=INK, width=6)
    cv.ellipse(240, 130, 146, 49, fill=hexc("B4702F"), outline=INK, width=4)
    cv.ellipse(232, 126, 126, 39, fill=hexc("C98439"))
    # What floats in it: bubbles, tofu, courgette, spring onion, chilli.
    for _ in range(46):
        a, r = rng.random() * 6.28, rng.random() ** 0.5
        cv.ellipse(240 + math.cos(a) * r * 134, 130 + math.sin(a) * r * 42, 4 + rng.random() * 5, 3 + rng.random() * 3, fill=hexc("E2A85A"), outline=hexc("9A5A24"), width=1.4)

    def tofu(x, y, k=1.0):
        a = [(x - 21 * k, y), (x, y - 10 * k), (x + 23 * k, y - 1), (x + 2, y + 11 * k)]
        cv.poly([(x - 21 * k, y), (x + 2, y + 11 * k), (x + 2, y + 22 * k), (x - 21 * k, y + 11 * k)], fill=hexc("D9C9A0"), outline=INK, width=2.6)
        cv.poly([(x + 23 * k, y - 1), (x + 2, y + 11 * k), (x + 2, y + 22 * k), (x + 23 * k, y + 10 * k)], fill=hexc("C9B78A"), outline=INK, width=2.6)
        cv.poly(a, fill=hexc("F7ECD0"), outline=INK, width=2.6)

    def courgette(x, y, rot):
        cv.ellipse(x, y, 25, 14, fill=hexc("6E9A4C"), outline=INK, width=2.6, rot=rot)
        cv.ellipse(x, y, 19, 10, fill=hexc("DCE3A6"), rot=rot)
        for k in range(5):
            cv.ellipse(x + math.cos(k * 1.26) * 9, y + math.sin(k * 1.26) * 4.5, 2.2, 1.4, fill=hexc("A9B56A"))

    courgette(158, 122, 0.2); courgette(306, 146, -0.3); courgette(262, 102, 0.1)
    tofu(208, 126, 1.15); tofu(262, 136, 1.1); tofu(336, 118, 1.0); tofu(180, 150, 0.9)
    for x, y in ((230, 104), (292, 116), (238, 158), (142, 140), (318, 98), (200, 106), (282, 160)):
        cv.ellipse(x, y, 9, 6, fill=hexc("4F8A3E"), outline=INK, width=2)
        cv.ellipse(x, y, 4, 2.4, fill=hexc("CFE0A8"))
    for x, y, r in ((222, 146, 0.4), (300, 128, -0.5), (166, 104, 0.2)):
        cv.ellipse(x, y, 13, 5, fill=hexc("C9382C"), outline=INK, width=2.2, rot=r)
    for x, h in ((168, 78), (232, 98), (300, 84), (346, 62)):
        steam(cv, x, 92, h, hexc("EFE7D2"))
    finish(cv, "chat_stew", warm=0.03, seed=11)


def person(cv, x, y, k, coat, hair, long=False, bag=None):
    """Someone seen from behind, feet at y."""
    c, hr = hexc(coat), hexc(hair)
    for s in (-1, 1):
        cv.rect(x + s * 10 * k - 8 * k, y - 62 * k, x + s * 10 * k + 8 * k, y - 4 * k, fill=hexc("3A3A4A"), outline=INK, width=2.6)
        cv.ellipse(x + s * 11 * k, y - 3 * k, 11 * k, 5 * k, fill=hexc("2B2430"))
    body = [(x - 25 * k, y - 122 * k), (x - 13 * k, y - 134 * k), (x + 13 * k, y - 134 * k), (x + 25 * k, y - 122 * k), (x + 28 * k, y - 50 * k), (x - 28 * k, y - 50 * k)]
    cv.poly(body, fill=c, outline=INK, width=3.4)
    for s in (-1, 1):
        cv.poly([(x + s * 23 * k, y - 122 * k), (x + s * 34 * k, y - 112 * k), (x + s * 35 * k, y - 60 * k), (x + s * 25 * k, y - 60 * k)], fill=shade(c, 0.88), outline=INK, width=3)
    cv.line([(x, y - 118 * k), (x, y - 54 * k)], shade(c, 0.72), 2.4)
    cv.rect(x - 6 * k, y - 142 * k, x + 6 * k, y - 130 * k, fill=hexc("D9A982"))
    if long:
        cv.poly([(x - 17 * k, y - 156 * k), (x + 17 * k, y - 156 * k), (x + 19 * k, y - 112 * k), (x - 19 * k, y - 112 * k)], fill=hr, outline=INK, width=3)
    cv.ellipse(x, y - 156 * k, 17 * k, 19 * k, fill=hr, outline=INK, width=3)
    if bag:
        cv.poly([(x - 17 * k, y - 118 * k), (x + 17 * k, y - 118 * k), (x + 19 * k, y - 70 * k), (x - 19 * k, y - 70 * k)], fill=hexc(bag), outline=INK, width=3)
        cv.line([(x - 12 * k, y - 88 * k), (x + 12 * k, y - 88 * k)], shade(hexc(bag), 0.7), 3)


def ramen():
    cv = canvas("B9C7CB")
    # The street: the shop's wooden front, the next building, the pavement.
    cv.rect(0, 0, 330, 232, fill=hexc("7A5236"))
    for i in range(12):
        cv.line([(i * 28, 0), (i * 28, 232)], hexc("654228"), 2.4)
    cv.rect(330, 0, W, 232, fill=hexc("AEB4B0"))
    for j in range(3):
        cv.rect(356, 14 + j * 62, 462, 58 + j * 62, fill=hexc("7F97A6"), outline=INK, width=3)
        cv.line([(409, 14 + j * 62), (409, 58 + j * 62)], INK, 3)
    cv.line([(330, 0), (330, 232)], INK, 5)
    cv.rect(0, 232, W, H, fill=hexc("9A948C"))
    cv.line([(0, 232), (W, 232)], INK, 5)
    for x in range(-60, W, 96):
        cv.line([(x + 60, 234), (x - 20, H)], hexc("857F78"), 2.4)
    # The sign over the door, a lit window and a steaming vent.
    cv.rect(18, 10, 312, 62, fill=hexc("F2E4C4"), outline=INK, width=5)
    cv.text((165, 36), "博多ラーメン", font(33), fill=hexc("C9483A"), anchor="mm")
    cv.rect(18, 86, 108, 172, fill=hexc("F0C56A"), outline=INK, width=5)
    cv.line([(63, 86), (63, 172)], INK, 4)
    cv.line([(18, 128), (108, 128)], INK, 4)
    cv.rect(128, 78, 304, 232, fill=hexc("E3A53C"), outline=INK, width=5)
    cv.rect(216, 126, 300, 232, fill=hexc("C98A34"))
    cv.line([(216, 126), (216, 232)], INK, 4)
    # The door curtain: ラ ー メ ン on red cloth.
    for i, ch in enumerate("らーめん"):
        x0 = 126 + i * 45
        cloth = [(x0, 80), (x0 + 43, 80), (x0 + 42, 142 + (i % 2) * 5), (x0 + 1, 142 + ((i + 1) % 2) * 5)]
        cv.poly(cloth, fill=hexc("B83A30"), outline=INK, width=3.4)
        cv.text((x0 + 21, 111), ch, font(26), fill=hexc("F8EFDA"), anchor="mm")
    cv.line([(118, 79), (314, 79)], INK, 7)
    # Paper lanterns.
    for x in (117, 318):
        cv.line([(x, 62), (x, 92)], INK, 3)
        cv.ellipse(x, 116, 17, 25, fill=hexc("D9503F"), outline=INK, width=4)
        for k in (-10, 0, 10):
            cv.line([(x - 14, 116 + k), (x + 14, 116 + k)], hexc("A83328"), 2)
        cv.rect(x - 8, 89, x + 8, 95, fill=INK)
        cv.rect(x - 8, 138, x + 8, 144, fill=INK)
    # The queue, seen from its end: small at the door, large in front of the camera.
    for args in ((206, 246, 0.62, "5E7A8C", "2B2019", True, None), (246, 252, 0.68, "8C5A4A", "1F1A18", False, "4F6F57"), (292, 262, 0.77, "4C5C46", "3A2820", False, None),
                 (340, 276, 0.88, "B98C4E", "2B2019", True, None), (392, 296, 1.02, "48506E", "1C1716", False, "A8453A"), (446, 326, 1.22, "7C6A7E", "4A2E22", True, None)):
        person(cv, *args)
    # A chalkboard by the door.
    cv.poly([(28, 190), (86, 190), (94, 262), (20, 262)], fill=hexc("3E4A40"), outline=INK, width=4)
    for k, w in enumerate((38, 30, 42)):
        cv.line([(38, 206 + k * 15), (38 + w, 206 + k * 15)], hexc("E9E4D0"), 3)
    finish(cv, "chat_ramen", warm=0.02, seed=23)


def airport():
    cv = canvas("C9D2D2")
    # The hall: a tall window with an aircraft's tail, the ceiling, a shining floor.
    cv.rect(0, 0, W, 64, fill=hexc("E3E1D6"))
    for x in range(-40, W + 60, 80):
        cv.line([(W / 2 + (x - W / 2) * 0.55, 64), (x, 0)], hexc("C2BFB2"), 3)
    cv.rect(0, 64, W, 214, fill=hexc("9CC2D4"))
    cv.rect(0, 176, W, 214, fill=hexc("8E9A8E"))
    cv.poly([(330, 176), (378, 92), (408, 92), (414, 176)], fill=hexc("F4F0E4"), outline=INK, width=4)
    cv.poly([(352, 138), (378, 92), (408, 92), (411, 138)], fill=hexc("C9483A"), outline=INK, width=3)
    cv.poly([(196, 170), (420, 162), (446, 176), (430, 190), (196, 190)], fill=hexc("F4F0E4"), outline=INK, width=4)
    for i in range(9):
        cv.ellipse(226 + i * 18, 178, 4, 4.6, fill=hexc("4B5B6B"))
    for x in range(0, W + 1, 96):
        cv.line([(x, 64), (x, 214)], INK, 5)
    cv.line([(0, 128), (W, 128)], INK, 3)
    cv.line([(0, 64), (W, 64)], INK, 5)
    cv.rect(0, 214, W, H, fill=hexc("CFC9BA"))
    cv.line([(0, 214), (W, 214)], INK, 5)
    for x in range(-200, W + 200, 100):
        cv.line([(W / 2 + (x - W / 2) * 0.6, 214), (x, H)], hexc("B5AE9E"), 2.6)
    # The hanging sign.
    for x in (118, 362):
        cv.line([(x, 0), (x, 28)], INK, 5)
    cv.rect(84, 26, 396, 98, fill=hexc("2B3440"), outline=INK, width=5)
    cv.rect(92, 34, 152, 90, fill=hexc("F2C230"))
    cv.poly([(106, 46), (138, 46), (138, 56), (126, 56), (142, 74), (134, 82), (118, 64), (118, 76), (106, 76)], fill=INK)
    cv.text((166, 48), "到着  Arrivals", font(24), fill=hexc("F8EFDA"), anchor="lm")
    cv.text((166, 78), "福岡空港  Fukuoka Airport", font(14.5), fill=hexc("F2C230"), anchor="lm")
    # Travellers walking out, a trolley case beside each.
    for x, y, k, coat, hair, long, bag in ((150, 252, 0.72, "6E7F5C", "2B2019", False, None), (322, 260, 0.8, "8A6F9A", "1F1A18", True, None), (236, 304, 1.1, "7FA0B8", "4A2E22", True, "E3A53C")):
        person(cv, x, y, k, coat, hair, long, bag)
        cx = x + 46 * k
        cv.line([(cx, y - 88 * k), (cx, y - 48 * k)], INK, 4)
        cv.line([(cx - 9 * k, y - 88 * k), (cx + 9 * k, y - 88 * k)], INK, 5)
        cv.poly([(cx - 17 * k, y - 50 * k), (cx + 17 * k, y - 50 * k), (cx + 17 * k, y - 4 * k), (cx - 17 * k, y - 4 * k)], fill=hexc("B8503F" if k > 1 else "56707E"), outline=INK, width=3.4)
        for g in (-7, 7):
            cv.line([(cx + g * k, y - 43 * k), (cx + g * k, y - 12 * k)], INK, 2)
    finish(cv, "chat_airport", warm=-0.01, seed=31)


if __name__ == "__main__":
    stew()
    ramen()
    airport()
