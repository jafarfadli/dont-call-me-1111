"""Textures of chapter 3's station: its printed atlas in both languages, the floor and wall tiles, and the two
painted views (the forecourt past the glass front, the passage behind the gates).

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_station.py [name ...]

All names are fictional; 112, 119 and 1332 are real.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_station  # noqa: E402
import tex_story as ts  # noqa: E402
from tex_story import AMBER, CREAM, GREEN, NAVY, RED, T, aged, bold, building, gradient, heavy, lines_of, save  # noqa: E402
from texlib import INK, Canvas, hexc, mix, shade  # noqa: E402

TEAL = hexc("3F6874")


def one(cv, w, x, y, ko, en, size, colour, width=None, font=heavy, anchor="mm"):
    """One line in the atlas's language, shrunk to fit."""
    t = T(ko, en)
    cv.text((x, y), t, ts.fit(cv, font, size, t, width or w - 40), colour, anchor=anchor)


# ---------------------------------------------------------------- the atlas

def lockers(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("D9A05A"))
    cw, ch = w / 8, h / 3
    for col in range(8):
        for row in range(3):
            x, y, n = col * cw, row * ch, col * 3 + row + 1
            base = hexc("E8B368") if (col + row) % 2 else hexc("E2A45C")
            cv.rect(x + 2, y + 2, x + cw - 2, y + ch - 2, fill=base)
            cv.rect(x + 11, y + 11, x + cw - 11, y + ch - 11, outline=hexc("B9793C"), width=4)
            # The number on an enamel plate, big enough to read from the hall.
            cv.rect(x + 30, y + 34, x + cw - 30, y + 136, fill=CREAM, outline=INK, width=5)
            cv.text((x + cw / 2, y + 86), str(n), heavy(cv, 82), INK, anchor="mm")
            for k in range(3):
                cv.line([(x + 48, y + 158 + k * 13), (x + cw - 48, y + 158 + k * 13)], hexc("8E5A2E"), 5)
            cv.ellipse(x + 26, y + ch / 2 + 46, 8, 8, fill=hexc("B7B2A7"), outline=INK, width=2)
            cv.line([(x + 26, y + ch / 2 + 41), (x + 26, y + ch / 2 + 51)], INK, 3, caps=False)
    return aged(cv.result(), 301, 0.1)


def board(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("14202C"))
    cv.rect(0, 0, w, 78, fill=NAVY)
    one(cv, w, 40, 40, "열차 출발 안내", "DEPARTURES", 46, CREAM, 520, anchor="lm")
    one(cv, w, w - 40, 40, "영등포역", "Yeongdeungpo", 40, hexc("F9E7A0"), 420, anchor="rm")
    cols = (40, 250, 520, 900, 1130)
    for x, (ko, en) in zip(cols, (("시각", "Time"), ("행선", "To"), ("열차", "Train"), ("타는곳", "Track"), ("", ""))):
        if ko:
            one(cv, w, x, 108, ko, en, 26, hexc("8FA8BC"), 200, bold, "lm")
    rows = [("15:52", ("수원", "Suwon"), ("급행 1206", "Rapid 1206"), "3"), ("16:04", ("천안", "Cheonan"), ("일반 1431", "Local 1431"), "4"),
            ("16:13", ("대전", "Daejeon"), ("새길 217", "Saegil 217"), "1"), ("16:26", ("부산", "Busan"), ("새길 221", "Saegil 221"), "1"),
            ("16:41", ("부산", "Busan"), ("은하 45", "Eunha 45"), "2")]
    for i, (time, to, train, track) in enumerate(rows):
        y = 152 + i * 50
        cv.rect(24, y - 23, w - 24, y + 23, fill=hexc("1D2E3E") if i % 2 == 0 else hexc("18262F"))
        amber = hexc("F4B942")
        cv.text((cols[0], y), time, heavy(cv, 40), amber, anchor="lm")
        one(cv, w, cols[1], y, to[0], to[1], 38, CREAM, 240, anchor="lm")
        one(cv, w, cols[2], y, train[0], train[1], 34, hexc("9CC8B0"), 340, bold, "lm")
        cv.text((cols[3] + 30, y), track, heavy(cv, 40), amber, anchor="mm")
        one(cv, w, w - 40, y, "정시", "On time", 30, hexc("9CC8B0"), 150, bold, "rm")
    one(cv, w, w / 2, h - 24, "2026.12.04 (금)  승차권을 확인하세요", "Fri 2026.12.04  Check your ticket", 28, hexc("F9E7A0"), font=bold)
    return cv.result()


def warn(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F4EDDA"))
    cv.rect(8, 8, w - 8, h - 8, outline=RED, width=10)
    cv.rect(8, 8, w - 8, 118, fill=RED)
    one(cv, w, w / 2, 66, "사기 의심되면", "SUSPECT A SCAM?", 52, CREAM)
    lines_of(cv, w, w / 2, 176, 62, T(["끊고 전화"], ["HANG UP AND CALL"]), heavy, T(60, 46), INK, w - 40)
    for i, (n, ko, en, col) in enumerate((("112", "경찰", "Police", NAVY), ("119", "화재, 구급", "Fire, ambulance", RED), ("1332", "금융감독원", "Fraud hotline (FSS)", GREEN))):
        y = 262 + i * 82
        cv.rect(28, y - 34, w - 28, y + 36, fill=col)
        cv.text((48, y), n, heavy(cv, 58), CREAM, anchor="lm")
        one(cv, w, w - 46, y, ko, en, 30, CREAM, 170, bold, "rm")
    return aged(cv.result(), 302, 0.08)


def paypanel(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("3A4652"))
    one(cv, w, w / 2, 28, "이용 안내", "PAY HERE", 30, CREAM)
    cv.rect(22, 56, w - 22, 190, fill=hexc("9CC8C0"), outline=INK, width=5)
    one(cv, w, w / 2, 96, "보관함을 선택하세요", "Choose a locker", 24, INK, w - 56)
    one(cv, w, w / 2, 148, "4시간 2,000원", "4 hours 2,000 won", 24, INK, w - 56, bold)
    for r in range(4):
        for c in range(3):
            x, y = 52 + c * 56, 208 + r * 34
            cv.rect(x, y, x + 40, y + 26, fill=hexc("D8D2C0"), outline=INK, width=3)
            cv.text((x + 20, y + 13), "123456789*0#"[r * 3 + c], bold(cv, 20), INK, anchor="mm")
    cv.rect(46, 350, w - 46, 364, fill=INK)
    return cv.result()


def envelope(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("C9A064"))
    cv.line([(0, 4), (w * 0.5, h * 0.3), (w, 4)], hexc("8E6A3A"), 3)
    cv.rect(14, h * 0.4, w - 14, h - 12, fill=hexc("EFE4CD"), outline=INK, width=3)
    one(cv, w, w / 2, h * 0.56, "누리은행", "NURI BANK", 36, NAVY, w - 40)
    one(cv, w, w / 2, h * 0.8, "현금 봉투", "Cash envelope", 24, INK, w - 40, bold)
    return aged(cv.result(), 303, 0.12)


def poster1332(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2EDDC"))
    cv.rect(0, 0, w, 108, fill=NAVY)
    one(cv, w, w / 2, 56, "보이스피싱 주의", "PHONE SCAMS", 44, CREAM)
    lines_of(cv, w, w / 2, 158, 48, T(["돈을 맡기라는", "전화는 사기입니다"], ["A caller who asks for", "your money is a thief"]), heavy, T(40, 32), INK)
    # A receiver with a bar through it.
    cv.ellipse(w / 2, 300, 52, 52, fill=hexc("E9C04A"), outline=INK, width=5)
    cv.line([(w / 2 - 26, 318), (w / 2 - 12, 330), (w / 2 + 28, 290), (w / 2 + 16, 274)], INK, 14)
    cv.line([(w / 2 - 36, 264), (w / 2 + 36, 336)], RED, 10)
    cv.text((w / 2, 420), "1332", heavy(cv, 128), RED, anchor="mm")
    one(cv, w, w / 2, 502, "금융감독원 신고, 상담", "Financial Supervisory Service", 28, INK, font=bold)
    cv.rect(0, h - 30, w, h, fill=NAVY)
    return aged(cv.result(), 304, 0.08)


def ringphone(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("101820"))
    cv.ellipse(w / 2, 62, 30, 30, fill=hexc("3A4A5C"))
    cv.ellipse(w / 2, 52, 11, 11, fill=hexc("8FA0B4"))
    cv.ellipse(w / 2, 82, 20, 13, fill=hexc("8FA0B4"))
    cv.text((w / 2, 132), "07:12", heavy(cv, 36), hexc("EAF4EE"), anchor="mm")
    for i, c in enumerate(("4A5666", "4A5666", "4A5666")):
        cv.ellipse(28 + i * 36, 186, 13, 13, fill=hexc(c))
    cv.ellipse(w / 2, 236, 21, 21, fill=hexc("D2443A"))
    cv.line([(w / 2 - 11, 238), (w / 2 + 11, 238)], CREAM, 6)
    return cv.result()


def gate(ok):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc("101418"))
        if ok:
            cv.poly([(64, 14), (108, 66), (82, 66), (82, 114), (46, 114), (46, 66), (20, 66)], fill=hexc("5CE07A"))
        else:
            cv.line([(26, 26), (102, 102)], hexc("F2503C"), 22)
            cv.line([(102, 26), (26, 102)], hexc("F2503C"), 22)
        return cv.result()
    return draw


def band(bg, ko, en, size, fg=CREAM, edge=None):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=bg)
        cv.rect(7, 7, w - 7, h - 7, outline=edge or fg, width=4)
        one(cv, w, w / 2, h / 2 + 2, ko, en, size, fg, w - 50)
        return cv.result()
    return draw


def banner(w, h):
    cv = Canvas(w, h, ss=2, bg=RED)
    cv.rect(0, 0, w, 14, fill=AMBER)
    cv.rect(0, h - 14, w, h, fill=AMBER)
    one(cv, w, w / 2, h / 2 + 2, "따뜻한 연말 보내세요", "WARM WISHES FOR THE YEAR END", 104, CREAM, w - 480)
    for x in (110, w - 110):
        for half, top in ((30, 22), (44, 58), (58, 94)):
            cv.poly([(x, top), (x + half, top + 58), (x - half, top + 58)], fill=GREEN, outline=INK, width=4)
        cv.rect(x - 11, 152, x + 11, 170, fill=hexc("6A4630"))
        cv.dot(x, 26, 12, hexc("F6D27A"))
        for bx, by, col in ((-16, 70, "F6D27A"), (18, 106, "F9F1DC"), (-24, 134, "E0863A"), (26, 142, "F6D27A")):
            cv.dot(x + bx, by, 8, hexc(col))
    for k in range(60):
        cv.dot(210 + k * 27.6, 24 + 6 * (k % 2), 4, hexc("F9E7A0"))
    return aged(cv.result(), 305, 0.07)


def station_map(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EFE8D4"))
    cv.rect(0, 0, w, 62, fill=TEAL)
    one(cv, w, w / 2, 32, "노선도", "ROUTE MAP", 36, CREAM)
    cv.line([(30, 120), (150, 130), (260, 220), (480, 232)], hexc("3C5A80"), 14)
    cv.line([(60, 340), (180, 270), (260, 220), (330, 130), (470, 96)], hexc("4E7A4E"), 14)
    cv.line([(30, 200), (260, 220), (330, 300), (480, 344)], hexc("C8641E"), 14)
    for x, y in ((30, 120), (150, 130), (480, 232), (60, 340), (180, 270), (330, 130), (470, 96), (30, 200), (330, 300), (480, 344)):
        cv.ellipse(x, y, 11, 11, fill=CREAM, outline=INK, width=4)
    cv.ellipse(260, 220, 20, 20, fill=RED, outline=INK, width=5)
    cv.rect(180, 248, 340, 286, fill=hexc("EFE8D4"), outline=INK, width=3)
    one(cv, w, 260, 267, "영등포", "Yeongdeungpo", 26, INK, 148)
    one(cv, w, 110, 102, "서울", "Seoul", 22, INK, 100, bold)
    one(cv, w, 430, 262, "수원", "Suwon", 22, INK, 100, bold)
    return aged(cv.result(), 306, 0.08)


def ad_bank(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2F4668"))
    one(cv, w, w / 2, 56, "누리은행", "NURI BANK", 58, CREAM)
    lines_of(cv, w, w / 2, 130, 48, T(["연말 정기적금", "연 4.2%"], ["Year-end savings", "4.2% a year"]), heavy, T(40, 34), hexc("F9E7A0"))
    # A piggy bank and its coins.
    cv.ellipse(190, 320, 110, 82, fill=hexc("D98A94"), outline=INK, width=6)
    cv.ellipse(292, 322, 30, 34, fill=hexc("E2A0A8"), outline=INK, width=5)
    for x in (130, 240):
        cv.rect(x, 386, x + 34, 426, fill=hexc("D98A94"), outline=INK, width=5)
    cv.dot(248, 292, 7, INK)
    cv.rect(156, 246, 216, 258, fill=INK)
    cv.ellipse(186, 216, 26, 26, fill=AMBER, outline=INK, width=5)
    one(cv, w, w / 2, 466, "모르는 전화에 송금하지 마세요", "Never send money to a caller", 24, CREAM, font=bold)
    return aged(cv.result(), 307, 0.09)


def ad_festival(w, h):
    rng = np.random.default_rng(31)
    cv = Canvas(w, h, ss=2, bg=hexc("1E2A4A"))
    gradient(cv, 0, 0, w, h, [(0, hexc("182242")), (1, hexc("5A4668"))])
    one(cv, w, w / 2, 56, "겨울 음악회", "Winter Concert", 62, hexc("F9E7A0"))
    one(cv, w, w / 2, 118, "12월 18일, 역 광장", "18 December, station square", 30, CREAM, font=bold)
    for half, top in ((52, 156), (80, 212), (108, 272)):
        cv.poly([(192, top), (192 + half, top + 100), (192 - half, top + 100)], fill=hexc("4E7A5A"), outline=INK, width=6)
    cv.rect(174, 374, 210, 408, fill=hexc("6A4630"), outline=INK, width=5)
    cv.dot(192, 156, 18, hexc("F6D27A"))
    for bx, by, col in ((-20, 232, "D2443A"), (26, 270, "F6D27A"), (-46, 322, "F6D27A"), (8, 336, "D2443A"), (58, 356, "8FB8D0"), (-70, 362, "8FB8D0")):
        cv.dot(192 + bx, by, 11, hexc(col))
    for k in range(70):
        x, y = rng.uniform(0, w), rng.uniform(150, 400)
        cv.dot(x, y, float(rng.uniform(1.5, 3.5)), hexc("E4E8F0"))
    one(cv, w, w / 2, 446, "누구나 무료", "Free for everyone", 30, CREAM)
    return aged(cv.result(), 308, 0.08)


def sandwich(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2E3A34"))
    cv.rect(10, 10, w - 10, h - 10, outline=hexc("B88756"), width=16)
    one(cv, w, w / 2, 70, "따끈한 어묵", "Hot fish cakes", 46, hexc("F6D27A"))
    for i, (ko, en, p) in enumerate((("어묵 1개", "Fish cake", "1,000"), ("호떡", "Hotteok", "1,500"), ("커피", "Coffee", "1,200"), ("귤 한 봉지", "Tangerines", "3,000"))):
        y = 158 + i * 66
        one(cv, w, 36, y, ko, en, 32, CREAM, 160, bold, "lm")
        cv.text((w - 36, y), p, heavy(cv, 32), CREAM, anchor="rm")
    cv.line([(110, 420), (210, 396)], hexc("B88756"), 6)
    for k in range(4):
        cv.ellipse(128 + k * 21, 416 - k * 5, 12, 18, fill=hexc("E0A33A"), rot=-0.3)
    return cv.result()


def papers(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E9E1CC"))
    for i, (ko, en, hko, hen) in enumerate((("서울일보", "Seoul Daily", "12월 4일 금요일", "Friday 4 December"), ("스포츠", "Sports", "겨울 리그 개막", "Winter league"))):
        x = i * 192
        cv.rect(x + 6, 6, x + 186, h - 6, fill=hexc("EFE8D6"), outline=INK, width=4)
        one(cv, w, x + 96, 36, ko, en, 34, NAVY if i == 0 else RED, 164)
        cv.line([(x + 18, 60), (x + 174, 60)], INK, 4, caps=False)
        one(cv, w, x + 96, 84, hko, hen, 26, INK, 164)
        cv.rect(x + 20, 106, x + 116, 176, fill=hexc("8FA0A8"), outline=INK, width=3)
        for k in range(11):
            y = 108 + k * 12
            cv.line([(x + (126 if y < 182 else 20), y), (x + 172, y)], hexc("8A8274"), 4, caps=False)
    return cv.result()


def prices(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EFE4CD"))
    cv.rect(6, 6, w - 6, h - 6, outline=TEAL, width=8)
    for i, (ko, en) in enumerate((("김밥 2,500   우유 1,400", "Kimbap 2,500   Milk 1,400"), ("생수 900   껌 700", "Water 900   Gum 700"), ("핫팩 1,000   우산 5,000", "Heat pack 1,000   Umbrella 5,000"))):
        one(cv, w, w / 2, 40 + i * 52, ko, en, 32, INK, w - 44, bold)
    return cv.result()


def phonetop(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E9E1CC"))
    for i, c in enumerate((NAVY, GREEN, RED)):
        cv.rect(8, 12 + i * 84, w - 8, 82 + i * 84, fill=c)
        cv.ellipse(w / 2, 47 + i * 84, 20, 20, fill=CREAM)
    return cv.result()


def signs_image(lang="ko"):
    ts.english = lang == "en"
    draw = {"lockers": lockers, "board": board, "warn": warn, "paypanel": paypanel, "envelope": envelope, "poster1332": poster1332,
            "ringphone": ringphone, "gate_ok": gate(True), "gate_no": gate(False),
            "lockersign": band(NAVY, "물품보관함  LOCKERS", "LOCKERS", 76),
            "kiosksign": band(TEAL, "한강 매점", "HANGANG SNACKS", 80),
            "banner": banner,
            "policesign": band(NAVY, "철도경찰  RAILWAY POLICE", "RAILWAY POLICE", 62),
            "map": station_map, "ad_bank": ad_bank, "ad_festival": ad_festival, "sandwich": sandwich, "papers": papers, "prices": prices,
            "tracksign": band(hexc("2F4668"), "타는 곳  1-4  →", "Tracks 1-4  →", 58),
            "exitsign": band(hexc("E0B53C"), "←  나가는 곳", "←  Way out", 58, INK),
            "toilets": band(TEAL, "화장실", "Restrooms", 62),
            "atm": band(NAVY, "누리은행 ATM", "NURI BANK ATM", 54),
            "phonetop": phonetop}
    img = Image.new("RGB", atlas_station.SIZE, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_station.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    ts.english = False
    return img


def signs():
    os.makedirs(ts.FETCHED, exist_ok=True)
    signs_image("en").save(os.path.join(ts.FETCHED, "T_St_StationSigns_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(signs_image(), "T_St_StationSigns")


# ---------------------------------------------------------------- surfaces (all tile both ways)

def terrazzo(size=512):
    """Old terrazzo: chips of stone in cream cement, brass strips between four slabs."""
    rng = np.random.default_rng(311)
    cv = Canvas(size, size, ss=2, bg=hexc("BCB3A0"))
    cols = [hexc(c) for c in ("8E8578", "D8CFBA", "7A6256", "9A8E74", "5E6A6C", "E4DCC8", "A8795E")]
    for k in range(1500):
        x, y, r = rng.uniform(0, size), rng.uniform(0, size), float(rng.uniform(1.6, 6.5))
        a = rng.uniform(0, 6.3)
        col = cols[int(rng.integers(len(cols)))]
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                if -8 < x + ox < size + 8 and -8 < y + oy < size + 8:
                    cv.poly([(x + ox + math.cos(a + j * 1.7) * r * (1 - 0.14 * j), y + oy + math.sin(a + j * 1.7) * r * (1 - 0.14 * j)) for j in range(4)], fill=col)
    for p in (0, size / 2, size):
        cv.line([(p, 0), (p, size)], hexc("8A7A56"), 4, caps=False)
        cv.line([(0, p), (size, p)], hexc("8A7A56"), 4, caps=False)
    return save(cv.result(), "T_St_Terrazzo")


def tile_sheet(name, seed, base, grout, nx, ny, size=256, vary=0.06):
    rng = np.random.default_rng(seed)
    cv = Canvas(size, size, ss=2, bg=hexc(grout))
    w, h = size / nx, size / ny
    for r in range(ny):
        for c in range(nx):
            col = shade(hexc(base), 1.0 + rng.uniform(-vary, vary))
            cv.rect(c * w + 2, r * h + 2, (c + 1) * w - 2, (r + 1) * h - 2, fill=col)
            cv.line([(c * w + 7, r * h + 7), (c * w + w * 0.45, r * h + 7)], mix(col, (255, 255, 255), 0.45), 3)
    return save(cv.result(), name)


def stn_low():
    return tile_sheet("T_St_StnTileLow", 312, "4E7C7A", "2E4A4C", 4, 4)


def stn_up():
    return tile_sheet("T_St_StnTileUp", 313, "E2D6B8", "B4A688", 4, 4, vary=0.035)


def stn_ochre():
    return tile_sheet("T_St_StnTileOchre", 314, "C48A45", "7E5830", 4, 8)


# ---------------------------------------------------------------- painted views

def person(cv, x, y, s, coat):
    cv.poly([(x - 9 * s, y - 40 * s), (x + 9 * s, y - 40 * s), (x + 12 * s, y - 12 * s), (x - 12 * s, y - 12 * s)], fill=coat, outline=INK, width=2)
    for side in (-1, 1):
        cv.line([(x + side * 4 * s, y - 12 * s), (x + side * 6 * s, y)], INK, 4 * s)
    cv.ellipse(x, y - 49 * s, 8 * s, 9 * s, fill=hexc("E6B48E"), outline=INK, width=2)
    cv.ellipse(x, y - 54 * s, 8.5 * s, 5 * s, fill=hexc("35272A"))


def taxi(cv, x, y, s, body):
    cv.poly([(x - 52 * s, y - 34 * s), (x - 30 * s, y - 60 * s), (x + 30 * s, y - 60 * s), (x + 56 * s, y - 34 * s)], fill=body, outline=INK, width=4)
    cv.poly([(x - 28 * s, y - 55 * s), (x - 3 * s, y - 55 * s), (x - 3 * s, y - 37 * s), (x - 42 * s, y - 37 * s)], fill=hexc("7E9AB0"))
    cv.poly([(x + 5 * s, y - 55 * s), (x + 28 * s, y - 55 * s), (x + 43 * s, y - 37 * s), (x + 5 * s, y - 37 * s)], fill=hexc("7E9AB0"))
    cv.rect(x - 76 * s, y - 36 * s, x + 76 * s, y - 8 * s, fill=body, outline=INK, width=4)
    cv.rect(x - 14 * s, y - 72 * s, x + 14 * s, y - 60 * s, fill=CREAM, outline=INK, width=3)
    for side in (-46, 46):
        cv.ellipse(x + side * s, y - 6 * s, 15 * s, 15 * s, fill=INK)
        cv.ellipse(x + side * s, y - 6 * s, 6 * s, 6 * s, fill=hexc("B7B2A7"))


def tree(cv, x, y, size, rng):
    def branch(x0, y0, angle, length, width, depth):
        x1, y1 = x0 + math.sin(angle) * length, y0 - math.cos(angle) * length
        cv.line([(x0, y0), (x1, y1)], hexc("4A3830"), width)
        if depth:
            for turn in (-0.6, 0.15, 0.7):
                branch(x1, y1, angle + turn + rng.uniform(-0.2, 0.2), length * 0.7, max(1.2, width * 0.55), depth - 1)
    branch(x, y, 0.0, size * 0.42, size * 0.07, 3)


def forecourt(w=1024, h=512):
    """Past the glass front: the forecourt in a low December sun, bare trees, taxis waiting."""
    rng = np.random.default_rng(321)
    cv = Canvas(w, h, ss=2, bg=hexc("B9CEDC"))
    hz = h * 0.56
    gradient(cv, 0, 0, w, hz, [(0, hexc("8FB2D0")), (0.65, hexc("E4DDC8")), (1, hexc("F6CE94"))])
    x = -20
    while x < w:
        bw = float(rng.integers(70, 150))
        top = hz - rng.uniform(70, 230)
        base = [hexc("C8A88A"), hexc("A8B0B8"), hexc("B8705A"), hexc("D8C8A8"), hexc("8E9AA4")][int(rng.integers(5))]
        building(cv, x, bw, top, hz, base, rng, 0.08, False, 26)
        cv.rect(x - 2, top - 5, x + bw + 2, top + 2, fill=hexc("7A7068"))
        x += bw + rng.uniform(-6, 14)
    cv.rect(0, hz, w, h * 0.66, fill=hexc("B6AE9E"))            # the far pavement
    cv.rect(0, h * 0.66, w, h * 0.80, fill=hexc("6E6A70"))      # the road
    for k in range(9):
        cv.rect(k * 130 + 20, h * 0.722, k * 130 + 90, h * 0.732, fill=hexc("E9E1C8"))
    cv.rect(0, h * 0.80, w, h, fill=hexc("C4BBA8"))             # the near pavement
    for k in range(14):
        cv.line([(k * 84 - 60, h), (k * 80, h * 0.80)], hexc("A89E8A"), 2)
    for y in (0.86, 0.93):
        cv.line([(0, h * y), (w, h * y)], hexc("A89E8A"), 2, caps=False)
    # A bus behind the taxis.
    cv.rect(610, h * 0.55, 850, h * 0.70, fill=hexc("3C6E8E"), outline=INK, width=5)
    for k in range(5):
        cv.rect(624 + k * 44, h * 0.57, 660 + k * 44, h * 0.63, fill=hexc("CBDCE4"), outline=INK, width=2)
    for x in (650, 810):
        cv.ellipse(x, h * 0.70, 17, 17, fill=INK)
    for x, s, col in ((150, 1.0, "E08A32"), (350, 1.0, "E3C06A"), (540, 0.95, "E08A32"), (930, 1.05, "D9D4C4")):
        taxi(cv, x, h * 0.785, s, hexc(col))
    for x in (60, 250, 470, 750, 985):
        cv.line([(x, h * 0.87), (x, h * 0.36)], hexc("3A3A40"), 7)
        cv.ellipse(x, h * 0.355, 12, 9, fill=hexc("E9E1C8"), outline=INK, width=3)
    for x, s, col in ((300, 0.75, "34466A"), (325, 0.7, "A9443A"), (660, 0.8, "4E6B4A"), (880, 0.72, "C38F33"), (110, 0.85, "5A4668")):
        person(cv, x, h * 0.91 if s > 0.74 else h * 0.66, s, hexc(col))
    # Bare trees along the kerb, and the last dry leaves under them.
    for tx, ty, k in ((200, 0.90, 1.0), (430, 0.665, 0.6), (900, 0.93, 1.15), (690, 0.665, 0.55)):
        tree(cv, tx, h * ty, 150 * k, rng)
    for k in range(160):
        x = rng.uniform(0, w)
        y = h * (0.81 if k % 2 else 0.66) + rng.uniform(-4, 8)
        cv.ellipse(x, y, float(rng.uniform(2, 5)), float(rng.uniform(1.2, 2.4)), fill=hexc(("A8642E", "C38F33", "7E5230")[k % 3]))
    return save(cv.result(), "T_St_Forecourt")


def passage(w=1024, h=512):
    """Behind the gates: the long passage to the platforms, its lamps running away, people going down."""
    rng = np.random.default_rng(322)
    cv = Canvas(w, h, ss=2, bg=hexc("8E8A80"))
    cx, cy = w / 2, h * 0.52
    fx0, fx1, fy0, fy1 = cx - 130, cx + 130, cy - 85, cy + 70
    cv.poly([(0, 0), (w, 0), (fx1, fy0), (fx0, fy0)], fill=hexc("C8C0AC"))
    cv.poly([(0, h), (w, h), (fx1, fy1), (fx0, fy1)], fill=hexc("9C9484"))
    cv.poly([(0, 0), (fx0, fy0), (fx0, fy1), (0, h)], fill=hexc("D8CCB0"))
    cv.poly([(w, 0), (fx1, fy0), (fx1, fy1), (w, h)], fill=hexc("C4B89C"))
    cv.rect(fx0, fy0, fx1, fy1, fill=hexc("5E7478"), outline=INK, width=4)
    for x, y in ((0, 0.62), (w, 0.62)):
        ex = fx0 if x == 0 else fx1
        cv.poly([(x, h * y), (ex, cy + 25), (ex, fy1), (x, h)], fill=hexc("4E7C7A"), outline=INK, width=3)
    for a, b in (((0, 0), (fx0, fy0)), ((w, 0), (fx1, fy0)), ((0, h), (fx0, fy1)), ((w, h), (fx1, fy1))):
        cv.line([a, b], INK, 4)
    for k in (0.12, 0.34, 0.55, 0.73, 0.88):
        x0, x1 = fx0 * k, w - (w - fx1) * k
        y0, y1 = fy0 * k, h - (h - fy1) * k
        cv.line([(x0, y0), (x0, y1)], hexc("A89878"), 5)
        cv.line([(x1, y0), (x1, y1)], hexc("A89878"), 5)
        lw = (x1 - x0) * 0.2
        cv.rect(cx - lw / 2, y0 + 6, cx + lw / 2, y0 + 6 + 16 * (1 - k) + 3, fill=hexc("FFF2D0"), outline=INK, width=2)
    # Lit boards along the walls, shapes only.
    for side in (-1, 1):
        for k0, k1, col in ((0.18, 0.36, "3C5A80"), (0.46, 0.6, "A9443A"), (0.68, 0.78, "4E7A4E")):
            xa = fx0 * k0 if side < 0 else w - (w - fx1) * k0
            xb = fx0 * k1 if side < 0 else w - (w - fx1) * k1
            ta, tb = fy0 * k0 + h * 0.2 * (1 - k0), fy0 * k1 + h * 0.2 * (1 - k1)
            ba, bb = cy - 10 + (1 - k0) * 40, cy - 10 + (1 - k1) * 40
            cv.poly([(xa, ta), (xb, tb), (xb, bb), (xa, ba)], fill=hexc(col), outline=INK, width=4)
    for x, y, s, col in ((cx - 70, fy1 + 20, 0.9, "34466A"), (cx + 40, fy1 + 6, 0.7, "A9443A"), (cx + 150, fy1 + 90, 1.5, "5A4668"),
                         (cx - 220, fy1 + 110, 1.7, "6E5A40"), (cx - 10, fy1 - 8, 0.55, "4E6B4A")):
        person(cv, x, y, s, hexc(col))
    for k in range(3):
        cv.rect(fx0 + 30 + k * 74, fy0 + 30, fx0 + 82 + k * 74, fy0 + 46, fill=hexc("E3C06A"))
    return save(cv.result(), "T_St_Passage")


WORK = {"signs": signs, "terrazzo": terrazzo, "low": stn_low, "up": stn_up, "ochre": stn_ochre, "forecourt": forecourt, "passage": passage}


if __name__ == "__main__":
    for n in sys.argv[1:] or list(WORK):
        print("wrote", WORK[n]())
