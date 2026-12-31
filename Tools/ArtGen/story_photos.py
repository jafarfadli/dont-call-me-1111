"""The Story's flat pictures that need no Blender: the school's contact picture and the map of the family finder.

    python3 Tools/ArtGen/story_photos.py [--out DIR]

Writes av_st_school.png (192 x 192, like ui_art.story_signs), st_map.png and st_map_ko.png (640 x 800). The game draws
the dot over the station: STATION below, in parts of the picture from the top left.
"""
import math
import os
import random
import sys

from PIL import ImageFont

import ui_art
from texlib import Canvas, hexc
from ui_art import INK, rrect

W, H = 640, 800
PER_KM = 128                    # pixels to a kilometre
STATION = (334, 404)
SCHOOL = (112, 640)             # Hanul High, about 2.5 km to the south-west
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"


def save(img, name, out):
    folder = out or ui_art.UI_OUT
    os.makedirs(folder, exist_ok=True)
    img.save(os.path.join(folder, name + ".png"), optimize=True)


def school(out):
    """The school's gate: two brick posts, the iron leaves shut, the building with its clock behind."""
    cream, brick, gold = hexc("F4EAD2"), hexc("B65A45"), hexc("E3A53C")
    cv = Canvas(192, 192, ss=3, bg=hexc("2F5E6E"))
    cv.poly([(58, 74), (96, 46), (134, 74)], fill=brick, outline=INK, width=5)
    cv.poly(rrect(62, 74, 130, 148, 2), fill=cream, outline=INK, width=5)
    cv.ellipse(96, 86, 13, 13, fill=gold, outline=INK, width=4)
    cv.line([(96, 86), (96, 78)], INK, 3)
    cv.line([(96, 86), (102, 89)], INK, 3)
    for x in (72, 108):
        cv.rect(x, 104, x + 12, 118, fill=hexc("7FA6B8"), outline=INK, width=3)
    # The iron leaves of the gate, in front: low, so the school shows over them.
    cv.rect(56, 126, 136, 150, fill=hexc("3A3440"), outline=INK, width=4)
    for i in range(7):
        x = 63 + i * 11
        cv.line([(x, 130), (x, 146)], cream, 3)
    cv.line([(96, 126), (96, 150)], INK, 5)
    for x in (80, 112):
        cv.ellipse(x, 126, 5, 5, fill=gold, outline=INK, width=2.5)
    for x in (30, 136):
        cv.poly(rrect(x, 84, x + 26, 150, 2), fill=brick, outline=INK, width=5)
        for y in (102, 118, 134):
            cv.line([(x + 2, y), (x + 24, y)], hexc("8E3F33"), 3)
        cv.poly(rrect(x - 4, 74, x + 30, 86, 3), fill=cream, outline=INK, width=5)
    cv.line([(20, 152), (172, 152)], INK, 6)
    save(cv.result(), "av_st_school", out)


def smooth(points, n=10):
    """A Catmull-Rom curve through the points."""
    p = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p[i][j] + (p[i + 1][j] - p[i - 1][j]) * t
                                    + (2 * p[i - 1][j] - 5 * p[i][j] + 4 * p[i + 1][j] - p[i + 2][j]) * t * t
                                    + (3 * p[i][j] - p[i - 1][j] - 3 * p[i + 1][j] + p[i + 2][j]) * t ** 3) for j in (0, 1)))
    out.append(points[-1])
    return out


def city(out, ko):
    """A calm, flat map in the phone's colours: cream ground, pale roads, the river, the railway, few names."""
    ss = 3
    cv = Canvas(W, H, ss=ss, mode="RGB", bg=hexc("EFE6D2"))
    ground, block, park, water, bank = hexc("EFE6D2"), hexc("E7DCC4"), hexc("C9D6AE"), hexc("A9C9CF"), hexc("8FB3BC")
    road, edge, minor = hexc("FDF9EF"), hexc("D3C5A8"), hexc("F8F2E3")

    # Blocks of houses, then the small streets between them.
    r = random.Random(31)
    for j in range(17):
        for i in range(14):
            x, y = i * 50 - 14 + (j % 3) * 9, j * 50 - 16
            if r.random() < 0.62:
                cv.poly(rrect(x + 5, y + 5, x + 5 + r.uniform(26, 42), y + 5 + r.uniform(24, 40), 4), fill=block)
    for k in range(1, 16):
        y = k * 52 + r.uniform(-9, 9)
        cv.line([(-10, y + r.uniform(-14, 14)), (W + 10, y + r.uniform(-14, 14))], minor, 3.5)
    for k in range(1, 12):
        x = k * 56 + r.uniform(-9, 9)
        cv.line([(x + r.uniform(-18, 18), -10), (x + r.uniform(-18, 18), H + 10)], minor, 3.5)

    # Parks.
    for pts in ([(392, 116), (468, 132), (486, 176), (430, 188), (386, 160)], [(520, 566), (600, 548), (628, 610), (566, 640), (512, 614)],
                [(186, 318), (238, 308), (252, 352), (204, 366)], [(30, 512), (96, 500), (110, 548), (48, 566)]):
        cv.poly(smooth(pts + pts[:1]), fill=park)

    # The Han across the top, with Yeouido in it, and the Anyang stream coming up the west side.
    han = smooth([(-40, 26), (90, 60), (220, 76), (330, 62), (450, 80), (560, 130), (690, 190)])
    cv.line(han, bank, 96)
    cv.line(han, water, 90)
    back = smooth([(258, 74), (316, 160), (420, 214), (520, 214), (604, 160)])
    cv.line(back, bank, 24)
    cv.line(back, water, 19)
    stream = smooth([(-30, 690), (40, 600), (78, 500), (112, 390), (116, 270), (150, 160), (170, 74)])
    cv.line(stream, bank, 30)
    cv.line(stream, water, 25)
    cv.line(han, water, 88)

    # The main roads.
    mains = [[(-20, 250), (150, 262), (320, 288), (480, 300), (660, 290)], [(-20, 470), (130, 462), (300, 478), (470, 512), (660, 500)],
             [(232, -20), (238, 120), (262, 250), (272, 400), (262, 560), (240, 690), (236, 830)],
             [(470, 30), (442, 170), (410, 300), (392, 430), (420, 600), (470, 830)], [(-20, 700), (130, 650), (262, 560), (392, 430), (520, 340), (660, 232)]]
    for pts in mains:
        cv.line(smooth(pts), edge, 15)
    for pts in mains:
        cv.line(smooth(pts), road, 11)

    # The railway through the station: dark, with its cream dashes.
    rail = smooth([(-30, 722), (110, 610), (220, 500), STATION, (430, 342), (540, 292), (670, 262)], 24)
    cv.line(rail, hexc("8A8494"), 9)
    run = 0.0
    for a, b in zip(rail, rail[1:]):
        step = math.dist(a, b)
        if (run % 22) < 11:
            cv.line([a, b], hexc("F4EEDD"), 4.5, caps=False)
        run += step

    # Stations: the one in the middle is a building, the others are stops.
    for x, y in ((540, 292),):
        cv.ellipse(x, y, 9, 9, fill=road, outline=hexc("6E6878"), width=3.5)
    sx, sy = STATION
    cv.poly(rrect(sx - 24, sy - 15, sx + 24, sy + 15, 7), fill=hexc("D8CBB4"), outline=hexc("6E6878"), width=3)

    # The school: its ground and a small mark.
    x, y = SCHOOL
    cv.poly(rrect(x - 28, y - 22, x + 28, y + 22, 6), fill=hexc("E9C98C"), outline=hexc("A8814A"), width=2.5)
    cv.poly([(x - 14, y - 2), (x, y - 14), (x + 14, y - 2)], fill=hexc("B65A45"), outline=INK, width=2.5)
    cv.poly(rrect(x - 11, y - 2, x + 11, y + 12, 1), fill=hexc("FBF4E4"), outline=INK, width=2.5)
    cv.rect(x - 3, y + 3, x + 3, y + 12, fill=INK)

    def name(x, y, text, size, colour, weight=4, halo=ground):
        f = ImageFont.truetype(FONT, int(size * ss), index=weight)
        cv.d.text((x * ss, y * ss), text, font=f, fill=colour, anchor="mm", stroke_width=int(3 * ss), stroke_fill=halo)

    water_ink, soft, dark = hexc("3F6E7A"), hexc("8A7A66"), hexc("3A3440")
    name(330, 58, "한강" if ko else "Han River", 21, water_ink, 6, water)
    name(86, 362, "안양천" if ko else "Anyang Stream", 15, water_ink, 4, water)
    name(466, 152, "여의도" if ko else "Yeouido", 20, soft, 6)
    name(540, 320, "신길" if ko else "Singil", 15, soft)
    name(218, 334, "문래" if ko else "Mullae", 17, soft, 6)
    name(520, 456, "영등포동" if ko else "Yeongdeungpo-dong", 16, soft)
    name(sx, sy + 34, "영등포역" if ko else "Yeongdeungpo Station", 20, dark, 6)
    name(x + 8, y + 40, "한울고" if ko else "Hanul High", 19, hexc("8E3F33"), 6)

    # The scale and north.
    cv.line([(W - 40 - PER_KM, H - 34), (W - 40, H - 34)], dark, 3)
    for px in (W - 40 - PER_KM, W - 40):
        cv.line([(px, H - 40), (px, H - 28)], dark, 3)
    name(W - 40 - PER_KM / 2, H - 50, "1 km", 15, dark)
    cv.ellipse(600, 250 + 470, 17, 17, fill=road, outline=edge, width=2)
    cv.poly([(600, 707), (606, 724), (600, 720), (594, 724)], fill=hexc("B65A45"))
    name(600, 731, "N", 11, dark, 6, road)
    save(cv.result(), "st_map_ko" if ko else "st_map", out)


def main():
    args = sys.argv[1:]
    out = args[args.index("--out") + 1] if "--out" in args else None
    school(out)
    city(out, False)
    city(out, True)
    print("station %.3f %.3f" % (STATION[0] / W, STATION[1] / H))
    print("school %.3f %.3f (%.1f km)" % (SCHOOL[0] / W, SCHOOL[1] / H, math.dist(STATION, SCHOOL) / PER_KM))


if __name__ == "__main__":
    main()
