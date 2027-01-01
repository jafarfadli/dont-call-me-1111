"""Textures of chapter 4's street: its printed atlas in both languages, the brick, tile, asphalt and paving, the
inside of the restaurant, and the two painted ends of the lane (dusk and night).

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_street.py [name ...]

All names are fictional; 112 and 1332 are real.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_street  # noqa: E402
import tex_story as ts  # noqa: E402
from tex_story import AMBER, CREAM, GREEN, NAVY, RED, T, aged, bold, gradient, hand, heavy, save  # noqa: E402
from tex_station import one, person, tile_sheet  # noqa: E402
from texlib import INK, Canvas, hexc, mix, shade  # noqa: E402

TEAL, OCHRE, BRICK = hexc("3F6874"), hexc("D39A45"), hexc("9E4A36")


# ---------------------------------------------------------------- the atlas

def shopsign(bg, ko, en, sko, sen, fg=CREAM, seed=1, trim=None):
    """A shop's fascia: the name large, what it does small beside it."""
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc(bg))
        cv.rect(8, 8, w - 8, h - 8, outline=hexc(trim) if trim else fg, width=4)
        one(cv, w, 40, h / 2, ko, en, h * 0.56, fg, w * 0.56, anchor="lm")
        one(cv, w, w - 40, h / 2, sko, sen, h * 0.25, fg, w * 0.34, bold, "rm")
        return aged(cv.result(), seed, 0.14)
    return draw


def pasta(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2F5A48"))
    cv.rect(10, 10, w - 10, h - 10, outline=hexc("E9C97A"), width=5)
    one(cv, w, w / 2, h / 2 + 2, "파스타 모아", "PASTA MOA", 128, hexc("F6E7BC"), w - 380)
    for x in (110, w - 110):
        cv.ellipse(x, h / 2, 46, 46, fill=hexc("E9C97A"), outline=INK, width=4)
        for k in range(5):
            cv.line([(x - 26, h / 2 - 20 + k * 10), (x - 6, h / 2 - 26 + k * 12), (x + 26, h / 2 - 14 + k * 9)], hexc("A8642E"), 4)
    return cv.result()


def hanil(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("3E342E"))
    cv.rect(8, 8, w - 8, h - 8, outline=hexc("C8A860"), width=5)
    one(cv, w, w / 2, h / 2, "한 일 빌 딩", "HANIL BUILDING", 88, hexc("F6EBCB"), w - 50)
    return aged(cv.result(), 401, 0.08)


def dirtitle(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("3A3C40"))
    one(cv, w, w / 2, h / 2, "입주 안내", "DIRECTORY", 58, CREAM)
    return cv.result()


def plate(floor, ko, en, new=False, seed=0):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc("FBFBF6") if new else hexc("C7B995"))
        cv.rect(0, 0, 140, h, fill=hexc("2F4668") if new else hexc("6E6250"))
        cv.text((70, h / 2), T("%d층" % floor, "%dF" % floor), heavy(cv, 58), CREAM, anchor="mm")
        one(cv, w, 170, h / 2, ko, en, 62, hexc("14202C") if new else hexc("3A3228"), w - 210, anchor="lm")
        if new:
            cv.rect(2, 2, w - 2, h - 2, outline=hexc("2F4668"), width=4)
            for x in (w - 20,):
                for y in (18, h - 18):
                    cv.ellipse(x, y, 6, 6, fill=hexc("A8B0B8"), outline=INK, width=2)
            return cv.result()
        rng = np.random.default_rng(seed)
        for _ in range(26):
            x, y = rng.uniform(150, w), rng.uniform(0, h)
            cv.line([(x, y), (x + rng.uniform(-30, 30), y + rng.uniform(-6, 6))], hexc("A4966E"), 1.5)
        return aged(cv.result(), 402 + seed, 0.28)
    return draw


def roadsign(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2F5C86"))
    cv.rect(6, 6, w - 6, h - 6, outline=CREAM, width=5)
    cv.line([(40, h / 2), (106, h / 2)], CREAM, 16)
    cv.poly([(20, h / 2), (60, h / 2 - 34), (60, h / 2 + 34)], fill=CREAM)
    one(cv, w, (w + 110) / 2, h / 2, "영등포 방면", "To Yeongdeungpo", 66, CREAM, w - 150)
    return cv.result()


def vanside(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("ECE9E0"))
    cv.rect(0, h - 22, w, h - 10, fill=hexc("D88A34"))
    one(cv, w, w / 2, h * 0.4, "한빛익스프레스", "HANBIT EXPRESS", 66, NAVY, w - 24)
    return cv.result()


# ---- window glass

def vanplate(w, h):
    """A commercial plate: navy on yellow."""
    cv = Canvas(w, h, ss=2, bg=hexc("E9B93A"))
    cv.rect(5, 5, w - 5, h - 5, outline=NAVY, width=4)
    one(cv, w, w / 2, h / 2, "서울 81  3052", "SEOUL 81  3052", 50, NAVY, w - 30)
    return cv.result()


def glass(bg, seed, draw_extra=None):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc(bg))
        if draw_extra:
            draw_extra(cv, w, h, np.random.default_rng(seed))
        return cv.result()
    return draw


def lamps(cv, w, h, rng):
    cv.rect(0, h * 0.68, w, h, fill=hexc("D9A65A"))
    for x in (w * 0.28, w * 0.72):
        cv.line([(x, 0), (x, h * 0.2)], INK, 3)
        cv.poly([(x - 34, h * 0.28), (x - 14, h * 0.2), (x + 14, h * 0.2), (x + 34, h * 0.28)], fill=hexc("6E4A36"), outline=INK, width=3)


def billiards(cv, w, h, rng):
    lamps(cv, w, h, rng)
    cv.rect(30, h * 0.74, w - 30, h * 0.84, fill=hexc("3F7A5A"), outline=INK, width=4)
    for x, c in ((110, "D8443A"), (190, "F4EDDA"), (260, "E0B03A")):
        cv.ellipse(x, h * 0.735, 11, 11, fill=hexc(c), outline=INK, width=2)
    cv.rect(16, h * 0.36, w - 16, h * 0.62, fill=hexc("2F5A48"), outline=CREAM, width=5)
    one(cv, w, w / 2, h * 0.49, "당 구 장", "BILLIARDS", 62, CREAM, w - 50)


def tax(lit):
    def extra(cv, w, h, rng):
        if lit:
            for i in range(9):
                cv.line([(0, 14 + i * 15), (w, 14 + i * 15)], hexc("CBB88A"), 5, caps=False)
        for x in range(40, w - 60, 62):
            cv.rect(x, h * 0.72, x + 44, h, fill=hexc("7E6A52" if lit else "1E2430"), outline=INK, width=2)
        cv.rect(16, h * 0.5, w - 16, h * 0.72, fill=hexc("F4EDDA" if lit else "9AA0A4"), outline=INK, width=4)
        one(cv, w, w / 2, h * 0.61, "세 무 회 계", "TAX & ACCOUNTING", 54, NAVY if lit else hexc("2A3044"), w - 50)
    return extra


def papered(lit):
    """Newsprint and brown paper taped over the panes from inside."""
    def extra(cv, w, h, rng):
        base = hexc("E9BE6A") if lit else hexc("3A3A46")
        cv.rect(0, 0, w, h, fill=base)
        for _ in range(26):
            x, y = rng.uniform(-30, w - 40), rng.uniform(-30, h - 40)
            sw, sh = rng.uniform(70, 150), rng.uniform(60, 130)
            col = shade(base, rng.uniform(0.84, 1.1))
            cv.rect(x, y, x + sw, y + sh, fill=col, outline=shade(col, 0.72), width=2)
        for _ in range(14):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            cv.line([(x - 16, y - 8), (x + 16, y + 8)], shade(base, 0.68), 9, caps=False)
        if lit:
            cv.ellipse(w * 0.62, h * 0.4, 36, 60, fill=shade(base, 0.86))      # somebody's head against it
            cv.rect(w * 0.62 - 56, h * 0.56, w * 0.62 + 56, h, fill=shade(base, 0.86))
    return extra


def lit(cv, w, h, rng):
    lamps(cv, w, h, rng)
    cv.poly([(0, 0), (w * 0.3, 0), (w * 0.14, h), (0, h)], fill=hexc("B8604A"))
    cv.rect(w * 0.55, h * 0.45, w * 0.9, h * 0.68, fill=hexc("A8794E"), outline=INK, width=3)
    for k in range(5):
        cv.rect(w * 0.57 + k * 24, h * 0.47, w * 0.57 + k * 24 + 15, h * 0.56, fill=hexc(("B8432F", "2F4668", "4E7A4E")[k % 3]))


def lit2(cv, w, h, rng):
    cv.rect(0, h * 0.7, w, h, fill=hexc("C9B48A"))
    for s in (0, 1):
        x0 = s * w * 0.7
        cv.rect(x0, 0, x0 + w * 0.3, h, fill=hexc("D8C394"), outline=INK, width=3)
        for k in range(4):
            cv.line([(x0 + 14 + k * 28, 0), (x0 + 14 + k * 28, h)], hexc("B9A274"), 4, caps=False)
    cv.ellipse(w * 0.5, h * 0.62, 28, 34, fill=hexc("6E8A5A"), outline=INK, width=3)
    cv.rect(w * 0.44, h * 0.68, w * 0.56, h * 0.8, fill=hexc("A8533A"), outline=INK, width=3)


def dusk_glass(cv, w, h, rng):
    gradient(cv, 0, 0, w, h, [(0, hexc("5A6E96")), (0.6, hexc("8A7E98")), (1, hexc("B98A80"))])
    x = 0
    while x < w:
        bw = rng.uniform(50, 100)
        cv.rect(x, h * rng.uniform(0.55, 0.85), x + bw, h, fill=hexc("44465E"))
        x += bw
    cv.line([(30, h * 0.7), (150, 30)], hexc("AAB4CC"), 8)
    cv.line([(70, h * 0.74), (170, h * 0.24)], hexc("AAB4CC"), 4)


def dark_glass(cv, w, h, rng):
    gradient(cv, 0, 0, w, h, [(0, hexc("1C2438")), (1, hexc("2E3450"))])
    cv.line([(30, h * 0.7), (150, 30)], hexc("46527A"), 8)
    cv.line([(70, h * 0.74), (170, h * 0.24)], hexc("46527A"), 4)


def frost(cv, w, h, rng):
    for _ in range(500):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        cv.ellipse(x, y, 7, 7, fill=shade(hexc("B8C4BC"), rng.uniform(0.93, 1.06)), n=8)


# ---- posters and small things

def poster1332(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2EDDC"))
    cv.rect(0, 0, w, 86, fill=NAVY)
    one(cv, w, w / 2, 44, "보이스피싱 경찰 경고", "POLICE WARNING", 34, CREAM, w - 20)
    for i, (ko, en) in enumerate((("전화로 돈을", "If a caller"), ("요구하면", "asks for money,"), ("끊으세요", "HANG UP"))):
        one(cv, w, w / 2, 130 + i * 52, ko, en, 46, RED if i == 2 else INK, w - 24)
    cv.ellipse(w / 2, 306, 36, 36, fill=hexc("E9C04A"), outline=INK, width=4)
    cv.line([(w / 2 - 18, 318), (w / 2 - 8, 326), (w / 2 + 20, 298), (w / 2 + 11, 287)], INK, 10)
    cv.line([(w / 2 - 25, 281), (w / 2 + 25, 331)], RED, 8)
    for i, (n, ko, en, col) in enumerate((("112", "경찰", "Police", NAVY), ("1332", "금융감독원", "Fraud hotline", GREEN))):
        y = 374 + i * 46
        cv.rect(14, y - 21, w - 14, y + 21, fill=col)
        cv.text((28, y), n, heavy(cv, 34), CREAM, anchor="lm")
        one(cv, w, w - 28, y, ko, en, 22, CREAM, 150, bold, "rm")
    return aged(cv.result(), 405, 0.1)


def posterfair(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E3B44E"))
    one(cv, w, w / 2, 50, "동네 겨울 장터", "WINTER MARKET", 44, INK, w - 20)
    one(cv, w, w / 2, 100, "12월 12일 토요일", "Saturday 12 December", 26, INK, w - 30, bold)
    cv.poly([(40, 220), (w / 2, 140), (w - 40, 220)], fill=RED, outline=INK, width=4)
    cv.rect(60, 220, w - 60, 320, fill=CREAM, outline=INK, width=4)
    for k in range(4):
        cv.ellipse(95 + k * 44, 292, 19, 19, fill=hexc(("D9863A", "4E7A4E", "B8432F", "D9863A")[k]), outline=INK, width=3)
    one(cv, w, w / 2, 370, "어묵, 호떡, 중고 책", "Fish cakes, pancakes, books", 26, INK, w - 30, bold)
    one(cv, w, w / 2, 412, "영신 공영주차장", "Yeongsin car park", 26, INK, w - 30, bold)
    return aged(cv.result(), 406, 0.16)


def board(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2B3430"))
    one(cv, w, w / 2, 44, "파스타 모아", "Pasta Moa", 40, hexc("F6E7BC"), w - 30)
    for i, (ko, en, p) in enumerate((("토마토", "Tomato", "11,000"), ("크림 버섯", "Mushroom cream", "13,000"), ("봉골레", "Vongole", "14,000"))):
        y = 112 + i * 44
        one(cv, w, 22, y, ko, en, 26, CREAM, 180, hand if not ts.english else bold, "lm")
        cv.text((w - 22, y), p, bold(cv, 22), CREAM, anchor="rm")
    cv.rect(16, 260, w - 16, 420, outline=hexc("F2C14E"), width=6)
    one(cv, w, w / 2, 306, "토요일 만석", "Saturday:", 54, hexc("F2C14E"), w - 56)
    one(cv, w, w / 2, 374, "감사합니다", "FULLY BOOKED", T(34, 44), T(CREAM, hexc("F2C14E")), w - 56)
    return cv.result()


def billv(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("B8432F"))
    cv.rect(6, 6, w - 6, h - 6, outline=CREAM, width=4)
    letters = T("당구장", "POOL")
    step = (h - 150) / len(letters)
    for i, c in enumerate(letters):
        cv.text((w / 2, 44 + step * (i + 0.5)), c, heavy(cv, 88 if not ts.english else 74), CREAM, anchor="mm")
    cv.ellipse(w / 2, h - 62, 32, 32, fill=CREAM, outline=INK, width=3)
    cv.text((w / 2, h - 62), "8", heavy(cv, 36), INK, anchor="mm")
    return aged(cv.result(), 407, 0.12)


def oneway(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2F5C86"))
    cv.rect(6, 6, w - 6, h - 6, outline=CREAM, width=5)
    cv.line([(44, 110), (170, 110)], CREAM, 30)
    cv.poly([(224, 110), (160, 60), (160, 160)], fill=CREAM)
    one(cv, w, w / 2, 204, "일방통행", "ONE WAY", 48, CREAM, w - 30)
    return cv.result()


def address(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2F5C86"))
    one(cv, w, w / 2, 34, "영신새길", "Yeongsin-saegil", 34, CREAM, w - 20)
    cv.text((w / 2, 70), "17", heavy(cv, 36), CREAM, anchor="mm")
    return cv.result()


def fragile(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EFE4CD"))
    cv.rect(5, 5, w - 5, h - 5, outline=RED, width=5)
    one(cv, w, w / 2, h / 2, "깨지기 쉬움", "FRAGILE", 40, RED, w - 24)
    return cv.result()


def menu(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F1E6CC"))
    one(cv, w, w / 2, 40, "차림표", "MENU", 40, INK)
    rows = (("토마토", "Tomato", "11,000"), ("크림 버섯", "Mushroom cream", "13,000"), ("봉골레", "Vongole", "14,000"), ("라자냐", "Lasagne", "15,000"),
            ("샐러드", "Salad", "7,000"), ("레모네이드", "Lemonade", "4,500"), ("와인 한 잔", "Glass of wine", "7,000"))
    for i, (ko, en, p) in enumerate(rows):
        y = 104 + i * 46
        one(cv, w, 24, y, ko, en, 25, INK, 180, bold, "lm")
        cv.text((w - 22, y), p, bold(cv, 22), INK, anchor="rm")
    one(cv, w, w / 2, h - 24, "영업 11:30 - 21:00", "Open 11:30 - 21:00", 24, RED, w - 30, bold)
    return cv.result()


def whiteboard(w, h):
    """Wiped in a hurry: boxes, lines and tallies, no words."""
    cv = Canvas(w, h, ss=2, bg=hexc("F4F4EE"))
    rng = np.random.default_rng(408)
    for i in range(1, 5):
        cv.line([(16, i * 50), (w - 16, i * 50 + rng.uniform(-3, 3))], hexc("9AA4AA"), 2)
    cv.line([(110, 16), (112, h - 16)], hexc("9AA4AA"), 2)
    for i in range(5):
        x = 24
        while x < 90:
            cv.line([(x, 26 + i * 48), (x + 14, 26 + i * 48 + rng.uniform(-8, 8))], NAVY, 4)
            x += 20
        for k in range(int(rng.integers(3, 13))):
            x = 128 + k * 18 + (k // 5) * 8
            if k % 5 == 4:
                cv.line([(x - 76, 38 + i * 48), (x - 6, 20 + i * 48)], RED, 4)
            else:
                cv.line([(x, 16 + i * 48), (x - 3, 40 + i * 48)], NAVY, 4)
    for _ in range(9):
        x, y = rng.uniform(60, w - 60), rng.uniform(40, h - 30)
        cv.line([(x, y), (x + 40, y - 6), (x + 70, y + 4)], hexc("D6D9D6"), 14)
    return cv.result()


def mail(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("8E9698"))
    for i, ko in enumerate(("101", "201", "301", "401")):
        x = i * w / 4
        cv.rect(x + 5, 6, x + w / 4 - 5, h - 6, fill=hexc("AEB6B6"), outline=INK, width=4)
        cv.rect(x + 18, 34, x + w / 4 - 18, 48, fill=INK)
        cv.rect(x + 20, 72, x + w / 4 - 20, 112, fill=hexc("FBFBF6") if i == 3 else CREAM, outline=INK, width=2)
        cv.text((x + w / 8, 92), ko, bold(cv, 30), INK, anchor="mm")
        cv.ellipse(x + w / 8, 146, 9, 9, fill=hexc("5E6468"), outline=INK, width=2)
        if i != 1:      # flyers left sticking out
            cv.poly([(x + 28, 14), (x + 72, 10), (x + 70, 40), (x + 26, 40)], fill=hexc(("E3B44E", "E3B44E", "F4EDDA", "D8887A")[i]), outline=INK, width=2)
    return aged(cv.result(), 409, 0.14)


def strip(bg, ko, en, size, fg, seed=410, font=heavy):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc(bg))
        cv.rect(5, 5, w - 5, h - 5, outline=fg, width=3)
        one(cv, w, w / 2, h / 2, ko, en, size, fg, w - 24, font)
        return aged(cv.result(), seed, 0.1)
    return draw


def signs_image(lang="ko"):
    ts.english = lang == "en"
    draw = {"pasta": pasta, "hanil": hanil, "dirtitle": dirtitle,
            "plate1": plate(1, "한일인쇄", "Hanil Printing", seed=1), "plate2": plate(2, "당구장", "Billiards", seed=2),
            "plate3": plate(3, "세무회계", "Tax and Accounting", seed=3), "plate4": plate(4, "DY컨설팅", "DY Consulting", new=True),
            "printer": shopsign("33516E", "한일인쇄", "HANIL PRINTING", "명함  전단  책자", "cards, flyers, books", seed=411),
            "hardware": shopsign("7A5A36", "동해철물", "DONGHAE HARDWARE", "공구  열쇠  배관", "tools, keys, pipes", seed=412),
            "laundry": shopsign("E4DCC4", "백조세탁", "SWAN LAUNDRY", "드라이, 수선", "cleaning, mending", fg=NAVY, seed=413),
            "noodle": shopsign("9E3E30", "골목국수", "ALLEY NOODLES", "잔치국수  칼국수", "soup noodles", seed=414),
            "tooling": shopsign("4E6468", "성일정밀", "SEONGIL TOOLING", "선반  용접  절단", "lathe, welding", seed=415),
            "office": shopsign("D39A45", "영진기획", "YEONGJIN DESIGN", "간판  현수막", "signs, banners", fg=INK, seed=416),
            "roadsign": roadsign, "vanside": vanside, "vanplate": vanplate,
            "w_billiards": glass("F2CF84", 420, billiards), "w_tax": glass("F0E2B4", 421, tax(True)), "w_paper": glass("E9BE6A", 422, papered(True)),
            "w_paperdark": glass("3A3A46", 422, papered(False)), "w_lit": glass("F6D58A", 423, lit), "w_lit2": glass("F2E0A8", 424, lit2),
            "w_dusk": glass("5A6E96", 425, dusk_glass), "w_dark": glass("1C2438", 426, dark_glass), "w_frost": glass("B8C4BC", 427, frost),
            "w_taxdark": glass("232A3C", 421, tax(False)),
            "poster1332": poster1332, "posterfair": posterfair, "board": board, "billv": billv, "oneway": oneway, "address": address,
            "fragile": fragile, "menu": menu, "whiteboard": whiteboard, "mail": mail,
            "tolet": strip("F2EDDC", "임  대", "TO LET", 70, RED),
            "reserved": strip("F6F0DE", "예약석", "Reserved", 54, INK),
            "open": strip("2F5A48", "영업 중", "OPEN", 56, CREAM),
            "closed": strip("7A3A30", "영업 종료", "CLOSED", 54, CREAM),
            "note": strip("F2EDDC", "금요일 5시에 닫습니다", "Fridays we close at 5", 30, INK, font=bold)}
    img = Image.new("RGB", atlas_street.SIZE, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_street.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    ts.english = False
    return img


def signs():
    os.makedirs(ts.FETCHED, exist_ok=True)
    signs_image("en").save(os.path.join(ts.FETCHED, "T_St_StreetSigns_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(signs_image(), "T_St_StreetSigns")


# ---------------------------------------------------------------- surfaces (all tile both ways)

def brick():
    rng = np.random.default_rng(431)
    size, nx, ny = 512, 5, 14
    cv = Canvas(size, size, ss=2, bg=hexc("C9B69A"))
    w, h = size / nx, size / ny
    for r in range(ny):
        off = (r % 2) * w / 2
        tone = [shade(BRICK, 1.0 + rng.uniform(-0.16, 0.16)) for _ in range(nx)]
        for c in range(-1, nx):
            col = tone[c % nx]
            cv.rect(c * w + off + 3, r * h + 3, (c + 1) * w + off - 3, (r + 1) * h - 3, fill=col)
            cv.line([(c * w + off + 8, r * h + 8), (c * w + off + w * 0.5, r * h + 8)], mix(col, (255, 230, 200), 0.3), 3)
    return save(aged(cv.result(), 432, 0.14), "T_St_StrBrick")


def tile():
    return tile_sheet("T_St_StrTile", 433, "84583E", "4E3428", 5, 12, size=512, vary=0.13)


def asphalt():
    rng = np.random.default_rng(434)
    size = 512
    cv = Canvas(size, size, ss=2, bg=hexc("494955"))

    def wrap(x, y, rx, ry, col):
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                if -rx < x + ox < size + rx and -ry < y + oy < size + ry:
                    cv.ellipse(x + ox, y + oy, rx, ry, fill=col, n=14)
    for _ in range(26):             # wet patches
        wrap(rng.uniform(0, size), rng.uniform(0, size), rng.uniform(20, 70), rng.uniform(10, 34), hexc("3C3D4C"))
    for _ in range(2400):
        r = rng.uniform(1.0, 2.8)
        wrap(rng.uniform(0, size), rng.uniform(0, size), r, r, hexc(("5E5C66", "37363F", "6A6870", "404048")[int(rng.integers(4))]))
    for _ in range(40):             # what the lamps leave in the wet
        x, y = rng.uniform(20, size - 60), rng.uniform(10, size - 10)
        cv.line([(x, y), (x + rng.uniform(14, 44), y)], hexc("6E7088"), 2.5)
    return save(cv.result(), "T_St_StrAsphalt")


def pave():
    return tile_sheet("T_St_StrPave", 435, "8E8880", "66625E", 4, 4, size=256, vary=0.09)


# ---------------------------------------------------------------- the restaurant's inside

def inside_day(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("D99A55"))
    floor = h * 0.74
    gradient(cv, 0, 0, w, floor, [(0, hexc("C8804A")), (0.5, hexc("EBB568")), (1, hexc("D99A55"))])
    cv.rect(0, floor, w, h, fill=hexc("8A5A3C"))
    cv.rect(0, floor - 90, w, floor, fill=hexc("6E4432"), outline=INK, width=3)
    for x0 in (36, 430):            # shelves of bottles and jars
        for y in (110, 180):
            cv.rect(x0, y, x0 + 190, y + 9, fill=hexc("6E4432"), outline=INK, width=2)
            for k in range(8):
                col = hexc(("3F6B4A", "8E2E28", "E9C97A", "4A6A7E", "F1E6CC")[(k + y // 10) % 5])
                cv.rect(x0 + 8 + k * 22, y - 34 - (k % 3) * 6, x0 + 22 + k * 22, y, fill=col, outline=INK, width=2)
    # The way to the kitchen, its cook, and the blackboard.
    cv.rect(262, 120, 390, floor - 90, fill=hexc("F8E0A0"), outline=INK, width=4)
    cv.rect(306, 214, 346, floor - 90, fill=hexc("F4F0E4"), outline=INK, width=3)
    cv.ellipse(326, 192, 18, 20, fill=hexc("E6B48E"), outline=INK, width=3)
    cv.rect(308, 152, 344, 178, fill=hexc("F4F0E4"), outline=INK, width=3)
    for x in (120, 326, 540):
        cv.line([(x, 0), (x, 44)], INK, 3)
        cv.ellipse(x, 66, 62, 34, fill=hexc("F8D88A"))
        cv.poly([(x - 34, 70), (x - 14, 42), (x + 14, 42), (x + 34, 70)], fill=hexc("2F5A48"), outline=INK, width=3)
        cv.ellipse(x, 74, 10, 8, fill=hexc("FFF6DC"))
    for x, col in ((110, "34466A"), (196, "A9443A"), (560, "4E6B4A")):       # people at the far tables
        cv.ellipse(x, floor - 112, 20, 23, fill=hexc("E6B48E"), outline=INK, width=3)
        cv.ellipse(x, floor - 128, 22, 12, fill=hexc("35272A"))
        cv.poly([(x - 34, floor - 50), (x - 22, floor - 90), (x + 22, floor - 90), (x + 34, floor - 50)], fill=hexc(col), outline=INK, width=3)
    for x in (150, 560):
        cv.rect(x - 90, floor - 56, x + 90, floor - 44, fill=hexc("F1E6CC"), outline=INK, width=3)
        cv.line([(x, floor - 44), (x, floor + 40)], INK, 7)
    return cv.result()


def inside_night(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("232639"))
    floor = h * 0.74
    cv.rect(0, floor, w, h, fill=hexc("1C1B28"))
    cv.rect(0, floor - 90, w, floor, fill=hexc("1E1E2E"), outline=hexc("10101A"), width=3)
    for x0 in (36, 430):
        for y in (110, 180):
            cv.rect(x0, y, x0 + 190, y + 9, fill=hexc("181824"))
            for k in range(8):
                cv.rect(x0 + 8 + k * 22, y - 34 - (k % 3) * 6, x0 + 22 + k * 22, y, fill=hexc("2E3450"), outline=hexc("151522"), width=2)
    cv.rect(262, 120, 390, floor - 90, fill=hexc("181A2A"), outline=hexc("10101A"), width=4)
    for x in (120, 326, 540):
        cv.line([(x, 0), (x, 44)], hexc("10101A"), 3)
        cv.poly([(x - 34, 70), (x - 14, 42), (x + 14, 42), (x + 34, 70)], fill=hexc("1C2E2C"), outline=hexc("10101A"), width=3)
    for x in (150, 560):            # chairs up on the far tables
        cv.rect(x - 90, floor - 56, x + 90, floor - 44, fill=hexc("454A64"))
        cv.line([(x, floor - 44), (x, floor + 40)], hexc("12121C"), 7)
        for s in (-48, 48):
            for d in (-26, 26):
                cv.line([(x + s + d, floor - 56), (x + s + d, floor - 118)], hexc("12121C"), 7)
            cv.rect(x + s - 32, floor - 70, x + s + 32, floor - 56, fill=hexc("12121C"))
    cv.poly([(420, h), (520, floor), (600, floor), (560, h)], fill=hexc("262A42"))     # a little of the street's light
    return cv.result()


def inside():
    img = Image.new("RGB", (1408, 448))
    img.paste(inside_day(704, 448), (0, 0))
    img.paste(inside_night(704, 448), (704, 0))
    return save(img, "T_St_StrInside")


# ---------------------------------------------------------------- the two ends of the lane

def end(night, w=1024, h=1024):
    """The lane running on, seen from its end: 14 m by 14 m, the eye 1.6 m up. No words, so it serves both languages."""
    rng = np.random.default_rng(441)
    cv = Canvas(w, h, ss=2, bg=hexc("1A2036"))
    mx, vy, k = w / 2, h * (1 - 1.6 / 14), w / 14.0
    sky = [(0, hexc("121830")), (0.6, hexc("222A4A")), (1, hexc("453E5A"))] if night else [(0, hexc("5E74A4")), (0.55, hexc("B497A4")), (1, hexc("F0B887"))]
    cv.rect(0, 0, w, vy - 520, fill=sky[0][1])      # flat at the top: the game's sky takes over from it
    gradient(cv, 0, vy - 520, w, vy, sky, 32)

    def P(x, y, z):
        """A point x m east of the lane's middle, z m up and y m further off than the picture."""
        f = 9.0 / (9.0 + y)
        return (mx + x * k * f, vy - (z - 1.6) * k * f)
    # Towers far off.
    x = 150.0
    while x < w - 150:
        bw, top = float(rng.uniform(46, 96)), vy - float(rng.uniform(70, 190))
        cv.rect(x, top, x + bw, vy, fill=hexc("2A3050") if night else hexc("8A7A96"), outline=hexc("1A2038") if night else hexc("6A5C7C"), width=2)
        for yy in np.arange(top + 10, vy - 16, 17):
            for xx in np.arange(x + 8, x + bw - 12, 16):
                if rng.random() < (0.16 if night else 0.3):
                    cv.rect(xx, yy, xx + 7, yy + 8, fill=hexc("F2CF84"))
        x += bw + float(rng.uniform(2, 30))
    cv.rect(0, vy, w, h, fill=hexc("2A2934") if night else hexc("55525E"))
    for side in (-1, 1):
        cv.poly([P(side * 2.2, 0, 0), P(side * 3.5, 0, 0), P(side * 3.5, 90, 0), P(side * 2.2, 90, 0)], fill=hexc("45424E") if night else hexc("8E8880"), outline=INK, width=2)
        cv.line([P(side * 2.05, 0, 0), P(side * 2.05, 60, 0)], hexc("7A7E98") if night else hexc("D8D8DA"), 6)
    walls = ("84583E", "C8B894", "5E7A7A", "9E4A36", "B8A888", "6E7488", "C29050")
    for side in (-1, 1):
        y = 0.0
        i = 3 if side > 0 else 0
        while y < 60:
            d, top = float(rng.uniform(3.2, 6.0)), float(rng.uniform(4.4, 7.4))
            wall = mix(hexc(walls[i % len(walls)]), hexc("1E2440") if night else hexc("8A7894"), (0.55 if night else 0.18) + min(y / 150, 0.3))
            X = side * 3.5
            cv.poly([P(X, y, 0), P(X, y, top), P(X, y + d, top), P(X, y + d, 0)], fill=wall, outline=INK, width=2.5)
            cv.poly([P(X, y, top), P(X, y, top + 0.25), P(X, y + d, top + 0.25), P(X, y + d, top)], fill=shade(wall, 0.7), outline=INK, width=2)
            for a in np.arange(y + 0.5, y + d - 1.0, 1.5):
                for z in (3.2, 5.0):
                    if z + 1.0 < top:
                        on = rng.random() < (0.22 if night else 0.45)
                        col = hexc("F6D27A") if on else hexc("232B42") if night else hexc("5F7496")
                        cv.poly([P(X, a, z), P(X, a, z + 0.9), P(X, a + 0.9, z + 0.9), P(X, a + 0.9, z)], fill=col, outline=INK, width=1.5)
            shop = hexc(("B8432F", "2F6A5A", "3F6AA0", "D39A45")[(i + (side > 0)) % 4])
            cv.poly([P(X, y + 0.2, 2.3), P(X, y + 0.2, 2.8), P(X, y + d - 0.2, 2.8), P(X, y + d - 0.2, 2.3)], fill=mix(shop, hexc("1E2440"), 0.4 if night else 0.05), outline=INK, width=2)
            shut = rng.random() < (0.9 if night else 0.35)
            cv.poly([P(X, y + 0.4, 0), P(X, y + 0.4, 2.2), P(X, y + d - 0.4, 2.2), P(X, y + d - 0.4, 0)],
                    fill=(hexc("3E4254") if night else hexc("8E949A")) if shut else hexc("F4CE7E"), outline=INK, width=2)
            if shut:
                for z in np.arange(0.25, 2.1, 0.25):
                    cv.line([P(X, y + 0.45, z), P(X, y + d - 0.45, z)], hexc("2A2E40") if night else hexc("6E747A"), 1.5, caps=False)
            y += d
            i += 1
    # Poles, their wires, and the lamps with their light on the ground.
    for j, y in enumerate((2.0, 9.0, 18.0, 30.0)):
        side = -1 if j % 2 else 1
        X = side * 2.45
        cv.line([P(X, y, 0), P(X, y, 6.6)], hexc("2E2A2E"), max(2, 9 * 9 / (9 + y)))
        for z in (6.4, 6.0, 5.6):
            cv.line([P(X, y, z), P(-side * 3.5, y + 5, z - 0.6)], INK, 1.5)
            cv.line([P(X, y, z), P(X, y + 10, z - 0.15)], INK, 1.5)
        lx, ly = P(X - side * 0.7, y, 4.2)
        cv.line([P(X, y, 4.3), (lx, ly)], hexc("2E2A2E"), 4)
        r = 9 * 9 / (9 + y)
        if night or j > 0:
            gx, gy = P(X - side * 0.9, y, 0)
            cv.ellipse(gx, gy, r * 7, r * 1.5, fill=hexc("5E5048") if night else hexc("8E7A68"))
        cv.ellipse(lx, ly, r * 1.5, r * 1.1, fill=hexc("FFE9A8"), outline=INK, width=2)
    if not night:
        for x, y, col in ((-1.4, 5.0, "34466A"), (2.6, 8.0, "A9443A"), (2.9, 8.4, "4E6B4A"), (-2.8, 14.0, "C38F33"), (0.5, 24.0, "5A4668")):
            px, py = P(x, y, 0)
            person(cv, px, py, 1.7 * k * (9 / (9 + y)) / 63.0, hexc(col))
    else:
        for x, y in ((-0.4, 22.0), (0.4, 22.0)):
            px, py = P(x, y, 0.7)
            cv.ellipse(px, py, 5, 4, fill=hexc("D8483A"))
    for side in (-1, 1):            # what is left of the morning's snow
        for j in range(30):
            y = j * 0.9 + float(rng.uniform(0, 0.6))
            px, py = P(side * 2.15, y, 0)
            s = 9 / (9 + y)
            cv.ellipse(px, py, 26 * s * float(rng.uniform(0.6, 1.2)), 6 * s, fill=hexc("8A90AC") if night else hexc("D8D8DC"))
    return save(cv.result(), "T_St_StrEndNight" if night else "T_St_StrEndDusk")


def enddusk():
    return end(False)


def endnight():
    return end(True)


WORK = {"signs": signs, "brick": brick, "tile": tile, "asphalt": asphalt, "pave": pave, "inside": inside, "enddusk": enddusk, "endnight": endnight}


if __name__ == "__main__":
    for n in sys.argv[1:] or list(WORK):
        print("wrote", WORK[n]())
