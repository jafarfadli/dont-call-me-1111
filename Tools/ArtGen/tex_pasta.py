"""Textures of chapter 5's restaurant: its printed atlas and the painted lane outside its window (both in both
languages) and the checked tablecloth.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_pasta.py [name ...]

All names are fictional.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_pasta  # noqa: E402
import tex_story as ts  # noqa: E402
from tex_story import CREAM, GREEN, NAVY, RED, T, aged, bold, gradient, hand, heavy, save  # noqa: E402
from tex_station import one  # noqa: E402
from texlib import INK, Canvas, hexc, mix, shade  # noqa: E402

PINE, OCHRE = hexc("2F5A48"), hexc("D39A45")


# ---------------------------------------------------------------- the atlas

def board(w, h):
    rng = np.random.default_rng(501)
    cv = Canvas(w, h, ss=2, bg=hexc("2C3A36"))
    for _ in range(90):             # what was wiped off
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        cv.ellipse(x, y, float(rng.uniform(20, 60)), float(rng.uniform(6, 18)), fill=hexc("2F3F3A"), rot=float(rng.uniform(-0.3, 0.3)))
    chalk, yellow = hexc("F1EEDF"), hexc("F0CE7A")
    one(cv, w, w / 2, 84, "오늘의 파스타", "Today's pasta", 106, yellow, w - 60, hand)
    cv.line([(110, 158), (360, 150), (660, 160)], chalk, 5)
    rows = ((("토마토 바질", "Tomato and basil"), "12,000"), (("봉골레", "Clam vongole"), "14,000"), (("버섯 크림", "Mushroom cream"), "13,000"))
    for i, ((ko, en), price) in enumerate(rows):
        y = 230 + i * 116
        one(cv, w, 44, y, ko, en, 66, chalk, w - 90, hand, "lm")
        one(cv, w, w - 44, y + 56, price + "원", price + " won", 52, yellow, 320, hand, "rm")
    # A tomato and a sprig in the corner.
    cv.ellipse(92, 578, 36, 32, fill=hexc("C8503C"), outline=chalk, width=4)
    for a in (-1.2, -0.3, 0.6):
        cv.line([(92, 549), (92 + math.sin(a) * 28, 549 - math.cos(a) * 18)], hexc("8FB87A"), 7)
    return cv.result()


def guest(cv, x, y, s, coat, hair, look=1, long=False):
    """Someone sitting, seen to the waist: y is the table's edge."""
    if long:
        cv.ellipse(x - 4 * look * s, y - 112 * s, 34 * s, 50 * s, fill=hair, outline=INK, width=3)
    cv.poly([(x - 48 * s, y), (x - 36 * s, y - 70 * s), (x - 14 * s, y - 86 * s), (x + 14 * s, y - 86 * s), (x + 36 * s, y - 70 * s), (x + 48 * s, y)], fill=coat, outline=INK, width=3)
    cv.ellipse(x, y - 112 * s, 24 * s, 28 * s, fill=hexc("E6B48E"), outline=INK, width=3)
    cv.ellipse(x - 5 * look * s, y - 132 * s, 27 * s, 15 * s, fill=hair)
    cv.dot(x + 8 * look * s, y - 112 * s, 3 * s, INK)
    cv.line([(x + 4 * look * s, y - 99 * s), (x + 14 * look * s, y - 101 * s)], hexc("8A3A34"), 3 * s)


def mirror(w, h):
    """The other half of the room as the glass gives it back: warm lamps, tables, people over their plates."""
    cv = Canvas(w, h, ss=2, bg=hexc("C89A6C"))
    gradient(cv, 0, 0, w, h, [(0, hexc("8E6450")), (0.45, hexc("D6A672")), (1, hexc("9A6A4C"))])
    cv.rect(0, 380, w, h, fill=hexc("5E7462"))          # the wainscot behind them
    cv.line([(0, 380), (w, 380)], INK, 5, caps=False)
    for x in (150, 990):                               # the far windows, blue with evening
        cv.rect(x - 70, 110, x + 70, 300, fill=hexc("35466C"), outline=PINE, width=14)
        cv.line([(x, 110), (x, 300)], PINE, 9)
        for k in range(14):
            cv.dot(x - 56 + (k * 37) % 112, 126 + (k * 53) % 156, 3, hexc("DCE4F0"))
    cv.rect(520, 140, 780, 210, fill=hexc("6E4432"), outline=INK, width=3)
    for k in range(9):
        cv.rect(534 + k * 27, 96 + (k % 3) * 8, 550 + k * 27, 140, fill=hexc(("3F6B4A", "8E2E28", "E9C97A")[k % 3]), outline=INK, width=2)
    for x in (300, 650, 1010):                         # their lamps
        cv.line([(x, 0), (x, 70)], INK, 4)
        cv.ellipse(x, 112, 76, 42, fill=hexc("E8C482"))
        cv.poly([(x - 50, 112), (x - 20, 66), (x + 20, 66), (x + 50, 112)], fill=PINE, outline=INK, width=4)
        cv.ellipse(x, 114, 20, 9, fill=hexc("FFF2C8"))
    people = ((210, 470, 1.25, "34466A", "2A2024", 1, False), (420, 462, 1.2, "C38F33", "4A2E22", -1, True),
              (590, 420, 0.95, "4E6B4A", "2A2024", 1, True), (730, 424, 0.95, "8E8A92", "5A4A40", -1, False),
              (920, 500, 1.4, "A9443A", "2A2024", 1, True), (1130, 492, 1.35, "5A4668", "3A2A26", -1, False))
    for x, y, s, coat, hair, look, long in people:
        guest(cv, x, y, s, hexc(coat), hexc(hair), look, long)
    for x, y, half in ((315, 468, 190), (660, 424, 150), (1025, 500, 200)):
        cv.poly([(x - half, y), (x + half, y), (x + half + 12, y + 62), (x - half - 12, y + 62)], fill=hexc("F1E6CC"), outline=INK, width=4)
        for k in range(1, 8):
            kx = x - half + k * half / 4
            cv.line([(kx, y + 4), (kx, y + 60)], hexc("5E7A62"), 7, caps=False)
        cv.line([(x, y + 62), (x, h)], INK, 14)
        for dx in (-half * 0.5, half * 0.45):
            cv.ellipse(x + dx, y + 12, 36, 10, fill=hexc("FBF4E0"), outline=INK, width=3)
            cv.ellipse(x + dx, y + 8, 22, 7, fill=hexc("D98A3C"))
        cv.poly([(x - 8, y - 40), (x + 12, y - 40), (x + 7, y - 18), (x - 3, y - 18)], fill=hexc("9E3A38"), outline=INK, width=2)
        cv.line([(x + 2, y - 18), (x + 2, y + 2)], INK, 3)
    for x, y in ((92, 34), (122, 44), (1236, 250)):    # the glass's own shine
        cv.line([(x, y), (x - 34, y + 118)], hexc("EBD3B0"), 5)
    return aged(cv.result(), 502, 0.08)


def reserved(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6EFD9"))
    cv.rect(10, 10, w - 10, h - 10, outline=PINE, width=7)
    one(cv, w, w / 2, 76, "예약석", "Reserved", 88, INK, w - 50)
    cv.line([(110, 136), (w - 110, 136)], OCHRE, 5)
    cv.text((w / 2, 196), "19:00", heavy(cv, 76), RED, anchor="mm")
    return cv.result()


def tin(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("B8432F"))
    for x0 in (0, w / 2):           # twice round, so that one shows from any side
        cx = x0 + w / 4
        cv.rect(x0, 0, x0 + w / 2, 30, fill=CREAM)
        one(cv, w, cx, 17, "통조림 400g", "PEELED 400g", 24, INK, w / 2 - 24, bold)
        cv.ellipse(cx, 96, 46, 42, fill=hexc("E0663C"), outline=INK, width=4)
        for a in (-1.1, 0, 1.1):
            cv.line([(cx, 60), (cx + math.sin(a) * 30, 60 - math.cos(a) * 16)], hexc("5E8C4E"), 8)
        one(cv, w, cx, 164, "토마토", "TOMATO", 42, CREAM, w / 2 - 24)
    return cv.result()


def wine(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F0E6CA"))
    cv.rect(6, 6, w - 6, h - 6, outline=hexc("8E2E28"), width=5)
    one(cv, w, w / 2, 48, "모아", "MOA", 40, INK, w - 20)
    for k in range(3):
        cv.ellipse(w / 2 - 14 + k * 14, 88 + (k == 1) * 12, 9, 9, fill=hexc("6E2E4A"), outline=INK, width=2)
    cv.text((w / 2, 132), "2019", bold(cv, 30), hexc("8E2E28"), anchor="mm")
    return cv.result()


def dial(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2ECDA"))
    c = w / 2
    cv.ellipse(c, c, c - 4, c - 4, outline=hexc("8E9494"), width=5)
    for k in range(60):
        a = k * math.pi / 30
        r0 = c - (30 if k % 5 == 0 else 18)
        cv.line([(c + math.sin(a) * r0, c - math.cos(a) * r0), (c + math.sin(a) * (c - 10), c - math.cos(a) * (c - 10))], INK, 6 if k % 5 == 0 else 2, caps=False)
    for s, a in (("12", 0), ("3", 1), ("6", 2), ("9", 3)):
        r = c - 58
        cv.text((c + math.sin(a * math.pi / 2) * r, c - math.cos(a * math.pi / 2) * r), s, heavy(cv, 40), INK, anchor="mm")
    return cv.result()


def hills(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E9C98E"))
    gradient(cv, 0, 0, w, h, [(0, hexc("9CBBC4")), (0.6, hexc("F0D9A8")), (1, hexc("E9C98E"))])
    cv.ellipse(280, 72, 30, 30, fill=hexc("E08A3C"))
    cv.ellipse(70, 230, 230, 100, fill=hexc("8A9A5A"), outline=INK, width=4)
    cv.ellipse(320, 250, 240, 100, fill=hexc("6E8450"), outline=INK, width=4)
    for x, y in ((100, 130), (126, 142), (300, 150)):
        cv.ellipse(x, y, 10, 38, fill=hexc("3F5A40"), outline=INK, width=3)
    cv.rect(176, 140, 240, 184, fill=hexc("E8D2B0"), outline=INK, width=3)
    cv.poly([(168, 142), (208, 112), (248, 142)], fill=hexc("B0543C"), outline=INK, width=3)
    return aged(cv.result(), 503, 0.1)


def harbour(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("BFD3D4"))
    for i, col in enumerate(("C8804A", "E3C06A", "B8705A", "D8C8A8", "9E4A36")):
        x, top = 10 + i * 66, 60 + (i * 37) % 50
        cv.rect(x, top, x + 62, 170, fill=hexc(col), outline=INK, width=3)
        for k in range(3):
            cv.rect(x + 12, top + 14 + k * 28, x + 24, top + 30 + k * 28, fill=hexc("3F5A6E"))
            cv.rect(x + 38, top + 14 + k * 28, x + 50, top + 30 + k * 28, fill=hexc("3F5A6E"))
    cv.rect(0, 170, w, h, fill=hexc("4E7A8A"))
    for x in (80, 240):
        cv.poly([(x - 40, 204), (x + 40, 204), (x + 24, 224), (x - 24, 224)], fill=CREAM, outline=INK, width=3)
        cv.line([(x, 204), (x, 150)], INK, 4)
    return aged(cv.result(), 504, 0.1)


def signs_image(lang="ko"):
    ts.english = lang == "en"
    draw = {"board": board, "mirror": mirror, "reserved": reserved, "tin": tin, "wine": wine, "dial": dial, "hills": hills, "harbour": harbour}
    img = Image.new("RGB", atlas_pasta.SIZE, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_pasta.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    ts.english = False
    return img


def signs():
    os.makedirs(ts.FETCHED, exist_ok=True)
    signs_image("en").save(os.path.join(ts.FETCHED, "T_St_PasSigns_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(signs_image(), "T_St_PasSigns")


# ---------------------------------------------------------------- the lane by night, through the window

def lane_image(lang="ko"):
    """Across the lane from the window: the Hanil Building, a week after. Its fourth floor is dark, the newspaper that
    covered the panes torn down, police tape across. Snow comes down softly."""
    ts.english = lang == "en"
    w, h = atlas_pasta.LANE_SIZE
    (y0, y1), (z0, z1) = atlas_pasta.LANE_Y, atlas_pasta.LANE_Z
    k = w / (y1 - y0)
    rng = np.random.default_rng(511)
    cv = Canvas(w, h, ss=2, bg=hexc("222A4A"))

    def X(y):
        return (y - y0) * k

    def Y(z):
        return (z1 - z) * k
    gradient(cv, 0, 0, w, Y(0.4), [(0, hexc("151C36")), (0.55, hexc("28315A")), (1, hexc("4A4664"))])

    def window(ya, za, yb, zb, lit, frame="1C1A26", glow="F2CC7E"):
        cv.rect(X(ya), Y(zb), X(yb), Y(za), fill=hexc(glow if lit else "222A42"), outline=hexc(frame), width=7)
        cv.line([(X((ya + yb) / 2), Y(zb)), (X((ya + yb) / 2), Y(za))], hexc(frame), 5, caps=False)
        if not lit:
            cv.line([(X(ya) + 9, Y(za) - 12), (X(ya) + 34, Y(zb) + 12)], hexc("3C4868"), 5)
        cv.rect(X(ya) - 6, Y(za), X(yb) + 6, Y(za - 0.045), fill=hexc("E4E8F0"), outline=INK, width=2)

    def block(ya, yb, top, wall, seed):
        r = np.random.default_rng(seed)
        cv.rect(X(ya), Y(top), X(yb), Y(0.45), fill=hexc(wall), outline=INK, width=4)
        cv.rect(X(ya) - 6, Y(top + 0.07), X(yb) + 6, Y(top - 0.02), fill=hexc("C4CCDA"), outline=INK, width=3)
        z = 1.12
        while z + 0.34 < top:
            y = ya + 0.14
            while y + 0.4 < yb:
                window(y, z, y + 0.4, z + 0.3, r.random() < 0.34)
                y += 0.56
            z += 0.52
    block(-3.4, -1.05, 2.22, "3A3450", 5)
    block(2.62, 4.4, 2.88, "3C3A56", 9)
    # A shop still open on each side.
    for ya, yb, col, ko, en in ((-2.75, -1.2, "8E3A3A", "분식", "SNACKS"), (2.85, 4.05, "3F6A8A", "약국", "PHARMACY")):
        cv.rect(X(ya), Y(0.88), X(yb), Y(0.45), fill=hexc("E9BC72"), outline=INK, width=4)
        for f in (1 / 3, 2 / 3):
            cv.line([(X(ya + (yb - ya) * f), Y(0.88)), (X(ya + (yb - ya) * f), Y(0.45))], hexc("6E4432"), 6, caps=False)
        cv.rect(X(ya) - 8, Y(1.08), X(yb) + 8, Y(0.88), fill=hexc(col), outline=INK, width=4)
        one(cv, w, X((ya + yb) / 2), Y(0.98), ko, en, 34, CREAM, X(yb) - X(ya) - 12)
    # ---- the Hanil Building, brown tile
    a, b, top = -0.9, 2.45, 2.74
    cv.rect(X(a), Y(top), X(b), Y(0.45), fill=hexc("7A5040"), outline=INK, width=5)
    for i, z in enumerate(np.arange(0.5, top, 0.062)):
        cv.line([(X(a) + 3, Y(z)), (X(b) - 3, Y(z))], hexc("5A382E"), 2, caps=False)
        off = (i % 2) * 0.07
        for y in np.arange(a + 0.07 + off, b, 0.14):
            cv.line([(X(y), Y(z)), (X(y), Y(z + 0.062))], hexc("5A382E"), 2, caps=False)
    cv.rect(X(a) - 10, Y(top + 0.08), X(b) + 10, Y(top - 0.02), fill=hexc("DCE2EC"), outline=INK, width=4)
    for z in (1.04, 1.58, 2.12):        # the floors' ledges
        cv.rect(X(a), Y(z), X(b), Y(z - 0.05), fill=hexc("A88A70"), outline=INK, width=2)
    # Second floor: the billiard hall; third: the tax office, one lamp late.
    for i in range(4):
        y = a + 0.18 + i * 0.79
        window(y, 1.14, y + 0.62, 1.48, True, glow="BFDCA8")
        window(y, 1.68, y + 0.62, 2.02, i == 2)
        window(y, 2.2, y + 0.62, 2.6, False)
    one(cv, w, X(a + 0.49), Y(1.31), "당구장", "BILLIARDS", 30, hexc("2F4A38"), X(0.56) - X(0), bold)
    # The fourth floor: rags of newspaper still taped in the corners, and one sheet hanging.
    def rag(pts):
        cv.poly([(X(y), Y(z)) for y, z in pts], fill=hexc("B9B2A0"), outline=INK, width=2)
        ys, zs = [p[0] for p in pts], [p[1] for p in pts]
        for j in range(3):
            zz = min(zs) + (max(zs) - min(zs)) * (0.3 + 0.2 * j)
            cv.line([(X(min(ys) + 0.035), Y(zz)), (X(min(ys) + (max(ys) - min(ys)) * 0.55), Y(zz))], hexc("6E6860"), 2, caps=False)
    for i in range(4):
        y = a + 0.18 + i * 0.79
        rag(((y + 0.02, 2.58), (y + 0.24, 2.58), (y + 0.16, 2.47), (y + 0.09, 2.5), (y + 0.02, 2.4)))
        if i % 2:
            rag(((y + 0.6, 2.22), (y + 0.6, 2.4), (y + 0.48, 2.33), (y + 0.42, 2.22)))
        if i == 1:
            rag(((y + 0.4, 2.58), (y + 0.6, 2.58), (y + 0.56, 2.28), (y + 0.47, 2.33), (y + 0.36, 2.25)))
    for pa, pb in (((a + 0.02, 2.47), (b - 0.02, 2.31)),):
        cv.line([(X(pa[0]), Y(pa[1])), (X(pb[0]), Y(pb[1]))], hexc("3578C0"), 19, caps=False)
        for j in range(15):
            f = (j + 0.5) / 15
            x, y = X(pa[0] + (pb[0] - pa[0]) * f), Y(pa[1] + (pb[1] - pa[1]) * f)
            cv.line([(x - 12, y + 6), (x + 4, y - 7)], hexc("F1F4FA"), 5, caps=False)
    # The ground floor: the name, the printer's shutter, the door shut.
    cv.rect(X(a) + 4, Y(0.99), X(b) - 4, Y(0.84), fill=hexc("3E342E"), outline=hexc("C8A860"), width=4)
    one(cv, w, X((a + b) / 2), Y(0.915), "한 일 빌 딩", "HANIL BUILDING", 30, hexc("F6EBCB"), X(b) - X(a) - 40)
    cv.rect(X(-0.7), Y(0.81), X(0.62), Y(0.45), fill=hexc("6E7684"), outline=INK, width=4)
    for z in np.arange(0.5, 0.8, 0.045):
        cv.line([(X(-0.68), Y(z)), (X(0.6), Y(z))], hexc("4A5262"), 3, caps=False)
    one(cv, w, X(-0.04), Y(0.63), "한일인쇄", "HANIL PRINTING", 30, CREAM, X(1.1) - X(0))
    cv.rect(X(1.02), Y(0.82), X(1.76), Y(0.45), fill=hexc("4A3A34"), outline=INK, width=5)
    cv.line([(X(1.39), Y(0.82)), (X(1.39), Y(0.45))], INK, 5, caps=False)
    for y in (1.08, 1.45):
        cv.rect(X(y), Y(0.77), X(y + 0.25), Y(0.62), fill=hexc("2A3044"), outline=INK, width=3)
    for y in (1.34, 1.44):
        cv.rect(X(y) - 3, Y(0.6), X(y) + 3, Y(0.54), fill=hexc("C8B070"), outline=INK, width=1.5)
    # ---- the pavement, the kerbs white, the lane
    cv.rect(0, Y(0.45), w, Y(0.25), fill=hexc("BCC4D6"), outline=INK, width=3)
    cv.rect(0, Y(0.25), w, Y(0.17), fill=hexc("EEF1F8"), outline=INK, width=3)
    cv.rect(0, Y(0.17), w, h, fill=hexc("44465C"))
    for _ in range(70):
        x, y = rng.uniform(0, w), rng.uniform(Y(0.12), h)
        cv.ellipse(x, y, float(rng.uniform(16, 60)), float(rng.uniform(3, 9)), fill=hexc(("5A5E78", "6E748E", "383A4E")[int(rng.integers(3))]))
    cv.rect(0, Y(-0.38), w, Y(-0.47), fill=hexc("E4E8F2"), outline=INK, width=3)
    for z, n in ((0.34, 40), (0.45, 16)):       # snow lying
        for _ in range(n):
            cv.ellipse(rng.uniform(0, w), Y(z) + rng.uniform(-3, 5), float(rng.uniform(14, 40)), float(rng.uniform(4, 9)), fill=hexc("E8ECF6"))
    # ---- the lamp, and what it lights
    lx, lz = -0.6, 1.9
    cv.ellipse(X(lx + 0.15), Y(0.34), 0.66 * k, 0.075 * k, fill=hexc("F2E4BC"))
    cv.line([(X(lx), Y(0.3)), (X(lx), Y(2.02))], hexc("17151E"), 13)
    cv.line([(X(lx), Y(2.02)), (X(lx + 0.22), Y(2.02)), (X(lx + 0.22), Y(1.98))], hexc("17151E"), 9)
    cv.poly([(X(lx + 0.1), Y(1.9)), (X(lx + 0.17), Y(2.0)), (X(lx + 0.27), Y(2.0)), (X(lx + 0.34), Y(1.9))], fill=PINE, outline=INK, width=4)
    cv.ellipse(X(lx + 0.22), Y(1.88), 17, 12, fill=hexc("FFEFC0"), outline=INK, width=2)
    for _ in range(470):                # falling snow
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = float(rng.uniform(1.4, 4.0))
        cv.dot(x, y, r, hexc("EEF1F8") if r > 2.8 else hexc("AEB8D0"))
    ts.english = False
    # The lamp's halo, laid over whatever is behind it.
    img = np.array(cv.result(), dtype=float)
    gy, gx = np.mgrid[0:h, 0:w]
    far = np.hypot(gx - X(lx + 0.22), gy - Y(1.86)) / (0.5 * k)
    glow = (np.clip(1.0 - far, 0, 1) ** 2 * 0.6)[:, :, None]
    img = img * (1 - glow) + np.array(hexc("FFE2A0"), float) * glow
    return Image.fromarray(img.astype(np.uint8))


def lane():
    os.makedirs(ts.FETCHED, exist_ok=True)
    lane_image("en").save(os.path.join(ts.FETCHED, "T_St_PasLane_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(lane_image(), "T_St_PasLane")


# ---------------------------------------------------------------- the cloth

def cloth(size=1024):
    """The whole cloth, 1.05 m square (it does not tile): dark green checks woven into cream, a hem."""
    n = 15
    s = size / n
    cv = Canvas(size, size, ss=2, bg=hexc("EFE5C8"))
    img = np.array(cv.result(), dtype=float)
    band = (np.floor(np.arange(size) / s) % 2 == 0).astype(float)
    mixv = (band[None, :] + band[:, None]) * 0.5
    cream, green = np.array(hexc("EFE5C8"), float), np.array(hexc("34564A"), float)
    img = cream[None, None, :] * (1 - mixv[:, :, None]) + green[None, None, :] * mixv[:, :, None]
    img[::5] *= 0.95
    img[:, ::5] *= 0.95
    for e in (slice(14, 22), slice(size - 22, size - 14)):
        img[e, :] = cream
        img[:, e] = cream
    return save(aged(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), 505, 0.06), "T_St_PasCloth")


WORK = {"signs": signs, "lane": lane, "cloth": cloth}


if __name__ == "__main__":
    for n in sys.argv[1:] or list(WORK):
        print("wrote", WORK[n]())
