"""Textures of the Story chapter's places: the kitchen, the juice plant, the break room and the bus, and in chapter 2
the motel by the tracks and the hospital's heart ward.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_story.py [name ...]

Writes into Assets/_Game/Art/Story/Textures. The cast is drawn by portrait_art.py. All names are fictional;
112, 119 and 1332 are real. The scene holds the printed atlas in Korean; "signs" also writes it in English, as the
picture the game fetches for an English player (RoomPrints.cs); "signs2" does the same with the second atlas.
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_story  # noqa: E402
from texlib import INK, ROOT, Canvas, fbm, hexc, mix, multiply, shade, to_img  # noqa: E402

OUT = os.path.join(ROOT, "Assets", "_Game", "Art", "Story", "Textures")
FETCHED = os.path.join(ROOT, "Assets", "StreamingAssets", "Room")
GOTHIC = "AppleSDGothicNeo.ttc"
HAND = "Gaegu-Bold.ttf"
CREAM = hexc("F1E6CC")
RED, NAVY, GREEN, AMBER = hexc("B8432F"), hexc("2F4668"), hexc("4E7A4E"), hexc("E0A33A")


# The language the printed atlas is being drawn in (see signs_image).
english = False


def T(ko, en):
    return en if english else ko


def fit(cv, font, size, text, width):
    """The font at this size, or as much smaller as the text needs to stay within the width."""
    while size > 8 and cv.text_width(text, font(cv, size)) > width:
        size -= 1
    return font(cv, size)


def bold(cv, size):
    return cv.font(GOTHIC, size, index=6)


def heavy(cv, size):
    return cv.font(GOTHIC, size, index=16)


def hand(cv, size):
    return cv.font(HAND, size)


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, name + ".png"), optimize=True)
    return name


def aged(img, seed, amount=0.09):
    w, h = img.size
    return multiply(img, 1.0 - amount * fbm(w, h, seed, octaves=((3, 0.5), (8, 0.3), (24, 0.2))))


def gradient(cv, x0, y0, x1, y1, stops, bands=24):
    """Vertical colour bands between the stops [(t, colour), ...], like a printed sky."""
    for i in range(bands):
        t = (i + 0.5) / bands
        for (ta, a), (tb, b) in zip(stops, stops[1:]):
            if ta <= t <= tb:
                c = mix(a, b, (t - ta) / max(tb - ta, 1e-6))
        cv.rect(x0, y0 + (y1 - y0) * i / bands, x1, y0 + (y1 - y0) * (i + 1) / bands + 1, fill=c)


# ---------------------------------------------------------------- the printed atlas

def vending(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("B23A32"))
    cv.rect(0, 0, w, 96, fill=hexc("8E2A26"))
    cv.text((w / 2, 48), T("시원한 한 캔", "ICE COLD CANS"), heavy(cv, 48), CREAM, anchor="mm")
    cv.rect(26, 116, w - 26, 660, fill=hexc("F4E9CF"), outline=INK, width=5)
    cans = ["C8503C", "3C6E8E", "E0A33A", "4E7A4E", "7A4A7E", "D98A4A", "2F4668", "A8473A"]
    for r in range(4):
        y0 = 132 + r * 132
        cv.rect(40, y0 + 104, w - 40, y0 + 112, fill=hexc("8A7F70"))
        for c in range(6):
            x = 74 + c * 73
            col = hexc(cans[(r * 3 + c) % len(cans)])
            cv.rect(x - 22, y0 + 18, x + 22, y0 + 104, fill=col, outline=INK, width=2.5)
            cv.rect(x - 22, y0 + 22, x + 22, y0 + 30, fill=shade(col, 0.7))
            cv.ellipse(x, y0 + 62, 14, 14, fill=mix(col, CREAM, 0.72))
            cv.rect(x - 14, y0 + 114, x + 14, y0 + 124, fill=hexc("E9E1C8") if (r + c) % 5 else hexc("D2403A"))
    cv.rect(26, 690, 330, 1000, fill=hexc("8E2A26"), outline=INK, width=4)
    cv.rect(50, 860, 306, 970, fill=hexc("241C1E"), outline=INK, width=4)
    cv.text((178, 915), T("꺼내는 곳", "PICK UP"), bold(cv, 26), hexc("8A7F78"), anchor="mm")
    cv.text((178, 770), T("1,000원", "₩1,000"), heavy(cv, 62), hexc("F3D27A"), anchor="mm")
    cv.rect(356, 690, w - 26, 1000, fill=hexc("D8CDB4"), outline=INK, width=4)
    cv.rect(378, 716, w - 48, 760, fill=hexc("1E2A24"))
    cv.text((421, 738), "1000", bold(cv, 28), hexc("7CE08A"), anchor="mm")
    cv.rect(396, 790, w - 66, 802, fill=INK)
    cv.ellipse(421, 846, 18, 18, fill=hexc("8A867E"), outline=INK, width=3)
    cv.rect(396, 900, w - 66, 960, fill=hexc("3A3634"), outline=INK, width=3)
    return cv.result()


def calendar(w, h):
    """December 2026, bank calendar style: payday, the anniversary and Sunday's debt marked by hand."""
    cv = Canvas(w, h, ss=2, bg=CREAM)
    cv.rect(0, 0, w, 150, fill=GREEN)
    cv.text((34, 74), "12", heavy(cv, 120), CREAM, anchor="lm")
    cv.text((190, 56), "DECEMBER", bold(cv, 38), CREAM, anchor="lm")
    cv.text((190, 104), "2026", bold(cv, 34), mix(GREEN, CREAM, 0.7), anchor="lm")
    cv.text((w - 28, 110), T("누리은행", "Nuri Bank"), bold(cv, 28), CREAM, anchor="rm")
    cw, y0, ch = (w - 40) / 7, 206, 82
    for i, d in enumerate(T("일월화수목금토", "SMTWTFS")):
        cv.text((20 + cw * (i + 0.5), 180), d, bold(cv, 26), RED if i == 0 else NAVY if i == 6 else INK, anchor="mm")
    cv.line([(20, 200), (w - 20, 200)], INK, 2.5, caps=False)
    first = 2   # the 1st is a Tuesday; the week starts on Sunday
    for d in range(1, 32):
        k = d - 1 + first
        x, y = 20 + cw * (k % 7 + 0.5), y0 + ch * (k // 7) + 26
        cv.text((x, y), str(d), bold(cv, 34), RED if k % 7 == 0 or d == 25 else NAVY if k % 7 == 6 else INK, anchor="mm")
        if d < 4:
            cv.line([(x - 24, y + 20), (x + 24, y - 20)], hexc("8A7F78"), 3)
    pen = hexc("C23B32")
    cx = lambda d: 20 + cw * ((d - 1 + first) % 7 + 0.5)
    cy = lambda d: y0 + ch * ((d - 1 + first) // 7) + 26
    cv.ellipse(cx(4), cy(4), 30, 26, outline=pen, width=4.5)
    cv.text((cx(4), cy(4) + 40), T("월급", "Payday"), hand(cv, T(32, 24)), pen, anchor="mm")
    cv.text((cx(3), cy(3) + 40), T("♥ 2주년", "♥ 2 yrs"), cv.font(GOTHIC, 17, index=6), hexc("C2558A"), anchor="mm")
    cv.text((cx(6), cy(6) + 40), T("200만", "₩2m"), hand(cv, 27), hexc("2C4A9A"), anchor="mm")
    cv.ellipse(cx(6), cy(6), 30, 26, outline=hexc("2C4A9A"), width=4.5)
    cv.text((cx(7), cy(7) + 40), T("8만", "₩80k"), hand(cv, 27), hexc("2C4A9A"), anchor="mm")
    cv.rect(1, 1, w - 1, h - 1, outline=shade(CREAM, 0.7), width=3)
    return aged(cv.result(), 3)


def safety(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E7C34A"))
    cv.rect(16, 16, w - 16, h - 16, outline=INK, width=7)
    cv.rect(16, 16, w - 16, 130, fill=GREEN, outline=INK, width=7)
    title = T("안 전 제 일", "SAFETY FIRST")
    cv.text((w / 2, 74), title, fit(cv, heavy, 64, title, w - 72), CREAM, anchor="mm")
    # A worker's head in cap and mask.
    cx, cy = w / 2, 288
    cv.ellipse(cx, cy + 26, 92, 104, fill=hexc("E8B68E"), outline=INK, width=6)
    cv.poly([(cx - 104, cy - 8), (cx - 90, cy - 78), (cx, cy - 116), (cx + 90, cy - 78), (cx + 104, cy - 8)], fill=hexc("F4EEDD"), outline=INK, width=6)
    cv.poly([(cx - 78, cy + 40), (cx + 78, cy + 40), (cx + 60, cy + 116), (cx, cy + 134), (cx - 60, cy + 116)], fill=hexc("9CC4D4"), outline=INK, width=5)
    for s in (-1, 1):
        cv.ellipse(cx + s * 36, cy + 14, 9, 11, fill=INK)
    wear = T("모자, 마스크, 장갑", "CAP, MASK, GLOVES")
    cv.text((w / 2, h - 52), wear, fit(cv, bold, 34, wear, w - 60), INK, anchor="mm")
    return aged(cv.result(), 5, 0.12)


def roster(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F5F1E6"))
    cv.rect(0, 0, w, h, outline=hexc("8A8A88"), width=16)
    cv.text((34, 58), T("2라인 근무표", "LINE 2 SHIFTS"), heavy(cv, 44), INK, anchor="lm")
    cv.text((w - 34, 60), T("12월 1주", "Dec, week 1"), bold(cv, 28), hexc("6A6460"), anchor="rm")
    rows = T([("반장", "오창수"), ("조장", "박상민"), ("충진", "한도윤"), ("포장", "이선영, 정민호"), ("인턴", "강태민")],
             [("Manager", "Oh Changsoo"), ("Lead", "Park Sangmin"), ("Filling", "Han Doyun"),
              ("Packing", "Lee Sunyoung, Jung Minho"), ("Intern", "Kang Taemin")])
    names = T(170, 192)
    for i, (a, b) in enumerate(rows):
        y = 116 + i * 62
        cv.line([(30, y - 14), (w - 30, y - 14)], hexc("B8B2A4"), 2.4, caps=False)
        cv.text((44, y + 18), a, bold(cv, 32), hexc("2F4668"), anchor="lm")
        cv.text((names, y + 18), b, fit(cv, bold, 34, b, w - 34 - names), INK, anchor="lm")
    y = 116 + 62 + 18
    end = names + cv.text_width(rows[1][1], bold(cv, 34)) + 10
    cv.line([(names - 10, y), (end, y)], hexc("C23B32"), 5)
    new = T("월요일부터 한도윤!", "Han Doyun!")
    cv.text((end + 24, y), new, fit(cv, hand, 40, new, w - end - 44), hexc("C23B32"), anchor="lm")
    return cv.result()


def line2(w, h):
    cv = Canvas(w, h, ss=2, bg=NAVY)
    cv.rect(10, 10, w - 10, h - 10, outline=CREAM, width=5)
    cv.text((150, h / 2 + 2), "2", heavy(cv, 170), hexc("F3D27A"), anchor="mm")
    cv.text((280, h / 2 - 34), "LINE 2", heavy(cv, 74), CREAM, anchor="lm")
    cv.text((282, h / 2 + 44), T("오렌지 충진", "Orange filling"), bold(cv, 42), mix(NAVY, CREAM, 0.75), anchor="lm")
    return cv.result()


def days(w, h):
    cv = Canvas(w, h, ss=2, bg=GREEN)
    cv.rect(10, 10, w - 10, h - 10, outline=CREAM, width=4)
    cv.text((w / 2, 46), T("무재해 기록", "ACCIDENT-FREE"), heavy(cv, 42), CREAM, anchor="mm")
    for i, d in enumerate("0412"):
        x = 44 + i * 78
        cv.rect(x, 84, x + 66, 180, fill=hexc("1E1C1E"), outline=INK, width=3)
        cv.text((x + 33, 133), d, heavy(cv, 74), hexc("F3D27A"), anchor="mm")
    cv.text((w - 24, 214), T("일째", "days"), bold(cv, 36), CREAM, anchor="rm")
    return cv.result()


def fruit(cv, x, y, r):
    cv.ellipse(x, y, r, r, fill=hexc("E8912E"), outline=INK, width=r * 0.09)
    cv.ellipse(x, y, r * 0.52, r * 0.48, fill=hexc("F6D04A"))
    cv.poly([(x, y - r), (x + r * 0.5, y - r * 1.42), (x + r * 0.95, y - r * 1.2), (x + r * 0.5, y - r * 0.86)], fill=hexc("5E8C4E"), outline=INK, width=r * 0.07)


def logo(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F4EBD4"))
    fruit(cv, 92, h / 2 + 12, 60)
    cv.text((178, 66), "JOINT YOLK", heavy(cv, 62), hexc("C8641E"), anchor="lm")
    cv.text((180, 128), "DEPARTMENT FRUIT", bold(cv, 40), INK, anchor="lm")
    return cv.result()


def label(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2A33A"))
    cv.rect(0, 0, w, 22, fill=hexc("5E8C4E"))
    cv.rect(0, h - 22, w, h, fill=hexc("5E8C4E"))
    for x in (w * 0.25, w * 0.75):
        cv.ellipse(x, h / 2, 104, 64, fill=CREAM, outline=INK, width=3)
        fruit(cv, x - 58, h / 2 + 6, 24)
        cv.text((x + 26, h / 2 - 16), T("요크", "YOLK"), heavy(cv, T(40, 38)), hexc("C8641E"), anchor="mm")
        cv.text((x + 26, h / 2 + 22), T("오렌지", "ORANGE"), heavy(cv, T(34, 25)), INK, anchor="mm")
    return cv.result()


def panel(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("8E9A98"))
    cv.rect(12, 12, w - 12, h - 12, fill=hexc("AAB4B0"), outline=INK, width=5)
    for i, x in enumerate((110, 270)):
        cv.ellipse(x, 112, 72, 72, fill=CREAM, outline=INK, width=6)
        for k in range(9):
            a = math.pi * (0.8 + 1.4 * k / 8)
            cv.line([(x + math.cos(a) * 58, 112 + math.sin(a) * 58), (x + math.cos(a) * 46, 112 + math.sin(a) * 46)], INK, 4)
        a = math.pi * (1.5 + (0.14 if i else -0.2))
        cv.line([(x, 112), (x + math.cos(a) * 48, 112 + math.sin(a) * 48)], hexc("C23B32"), 6)
        cv.dot(x, 112, 8, INK)
    cv.rect(374, 44, w - 40, 176, fill=hexc("16241E"), outline=INK, width=5)
    count = T("2라인 1,840병", "LINE 2  1,840")
    cv.text((w / 2 + 164, 84), count, fit(cv, bold, 34, count, 206), hexc("7CE08A"), anchor="mm")
    cv.text((w / 2 + 164, 136), T("불량 0", "REJECTS 0"), heavy(cv, T(40, 36)), hexc("7CE08A"), anchor="mm")
    for i, (c, t) in enumerate((("4CA05A", T("운전", "RUN")), ("E0A33A", T("주의", "CAUTION")), ("C23B32", T("정지", "STOP")),
                                ("3F76C8", T("세척", "WASH")))):
        x = 100 + i * 146
        cv.ellipse(x, 256, 40, 40, fill=hexc(c), outline=INK, width=6)
        cv.ellipse(x - 12, 242, 11, 8, fill=mix(hexc(c), CREAM, 0.6))
        cv.text((x, 318), t, bold(cv, 28), INK, anchor="mm")
    return cv.result()


def envelope(w, h):
    base = hexc("C8362C")
    cv = Canvas(w, h, ss=2, bg=base)
    cv.poly([(0, 0), (w, 0), (w / 2, h * 0.56)], fill=shade(base, 1.12), outline=shade(base, 0.55), width=4)
    cv.rect(2, 2, w - 2, h - 2, outline=shade(base, 0.55), width=5)
    cv.ellipse(w / 2, h * 0.5, 34, 34, fill=hexc("7E1E1C"), outline=shade(base, 0.45), width=4)
    cv.text((w / 2, h * 0.81), T("한도윤", "Han Doyun"), hand(cv, 72), hexc("FBE7B8"), anchor="mm")
    return aged(cv.result(), 9, 0.16)


def letter(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EFE3C6"))
    pen = hexc("2A2024")
    # The words of the close-up in the morning (StoryDirector, Letter).
    for i, t in enumerate(T(("아버지가 빌렸으면", "아들이 갚는 거다.", "일요일까지 200만 원.", "동생 학교가 어딘지", "우리도 안다."),
                            ("Your father borrowed.", "You pay.", "₩2,000,000 by Sunday.", "We know your", "brother's school."))):
        cv.text((36, 56 + i * 66), t, fit(cv, hand, 52, t, w - 60), RED if i == 2 else pen, anchor="lm")
    return aged(cv.result(), 11, 0.14)


def watch(w, h):
    """The dial of Dad's old watch, without hands: those are modelled."""
    cv = Canvas(w, h, ss=3, bg=hexc("B7B2A7"))
    c = w / 2
    cv.ellipse(c, c, c - 3, c - 3, fill=hexc("EDE0BE"), outline=hexc("6A5A3E"), width=8)
    for i in range(60):
        a = i * math.pi / 30
        r0 = c - (40 if i % 5 == 0 else 27)
        cv.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * (c - 16), c + math.sin(a) * (c - 16))], INK, 5 if i % 5 == 0 else 2)
    f = cv.font("Georgia Bold.ttf", 44)
    for n in (12, 3, 6, 9):
        a = n * math.pi / 6 - math.pi / 2
        cv.text((c + math.cos(a) * (c - 66), c + math.sin(a) * (c - 66)), str(n), f, INK, anchor="mm")
    cv.text((c, c - 52), "SEIL", cv.font("Georgia Italic.ttf", 28), INK, anchor="mm")
    cv.text((c, c + 58), "17 JEWELS", cv.font("Georgia Italic.ttf", 16), INK, anchor="mm")
    return aged(cv.result(), 13, 0.14)


def tripform(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F4EEDC"))
    cv.text((w / 2, 34), T("수학여행 안내", "SCHOOL TRIP"), heavy(cv, 30), INK, anchor="mm")
    for i in range(5):
        cv.line([(24, 72 + i * 22), (w - (24 if i % 2 else 60), 72 + i * 22)], hexc("8A8480"), 3)
    cv.rect(22, 196, w - 22, 268, fill=hexc("F2D98A"), outline=INK, width=2.5)
    cv.text((w / 2, 218), T("참가비 80,000원", "Fee: ₩80,000"), bold(cv, 24), INK, anchor="mm")
    cv.text((w / 2, 248), T("12월 7일(월)까지", "due Mon, 7 Dec"), bold(cv, 21), RED, anchor="mm")
    cv.text((26, 310), T("보호자 확인", "Guardian"), bold(cv, 20), INK, anchor="lm")
    cv.line([(136, 322), (w - 24, 322)], INK, 2.4)
    return cv.result()


def pills(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("8FB4C8"))
    for i, t in enumerate(T(("아침", "점심", "저녁"), ("AM", "NOON", "PM"))):
        x = 8 + i * 82
        cv.rect(x, 8, x + 76, h - 8, fill=(hexc("E9D27A"), hexc("9CC48E"), hexc("8E9ACB"))[i], outline=INK, width=3)
        cv.text((x + 38, h / 2), t, fit(cv, heavy, 30, t, 66), INK, anchor="mm")
    return cv.result()


def microwave(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("D9D2C2"))
    cv.rect(14, 16, 270, h - 16, fill=hexc("2A2628"), outline=INK, width=5)
    cv.rect(32, 36, 252, h - 36, fill=hexc("3E3A3E"))
    cv.poly([(60, 36), (110, 36), (52, h - 36), (32, h - 36), (32, 100)], fill=hexc("4A464C"))
    cv.rect(290, 24, w - 16, 66, fill=hexc("16241E"))
    # Nobody has set its clock.
    cv.text((330, 45), "--:--", bold(cv, 28), hexc("7CE08A"), anchor="mm")
    for r in range(4):
        for c in range(3):
            cv.rect(292 + c * 27, 82 + r * 28, 312 + c * 27, 102 + r * 28, fill=hexc("8A857A"))
    return cv.result()


def ad_fss(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2C5A74"))
    cv.poly([(0, h), (0, h * 0.6), (w * 0.5, h * 0.82), (w, h * 0.55), (w, h)], fill=hexc("244A60"))
    said, never, call = T(("\"안전계좌로 옮기세요\"", "경찰도 검찰도 그런 말 안 합니다", "의심되면 끊고 1332"),
                          ("\"Move it to a safe account\"", "No police, no prosecutor says that", "HANG UP, CALL 1332"))
    cv.text((34, 60), said, fit(cv, heavy, 48, said, w - 60), hexc("F3D27A"), anchor="lm")
    cv.text((34, 126), never, fit(cv, bold, 37, never, w - 60), CREAM, anchor="lm")
    cv.text((34, 210), call, fit(cv, heavy, 60, call, w - 60), CREAM, anchor="lm")
    cv.text((36, 262), T("금융감독원", "Financial Supervisory Service"), bold(cv, 24), mix(hexc("2C5A74"), CREAM, 0.7), anchor="lm")
    return cv.result()


def ad_loan(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("D8443A"))
    cv.poly([(w * 0.62, 0), (w, 0), (w, h), (w * 0.72, h)], fill=hexc("E9C04A"))
    hurry, loan, terms = T(("급할 땐", "바로 대출", "무서류, 당일 입금, 전화 한 통"), ("In a hurry?", "LOAN NOW", "No papers, paid today, one call"))
    cv.text((34, 70), hurry, heavy(cv, 54), CREAM, anchor="lm")
    cv.text((34, 160), loan, fit(cv, heavy, 92, loan, w * 0.62 - 26), hexc("F9E7A0"), anchor="lm")
    cv.text((36, 244), terms, fit(cv, bold, 27, terms, w * 0.68 - 36), CREAM, anchor="lm")
    cv.text((w - 100, 120), "₩", bold(cv, 150), RED, anchor="mm")
    return cv.result()


def ad_pasta(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2E3C0"))
    cv.ellipse(w - 130, h / 2, 100, 92, fill=hexc("FAF4E4"), outline=INK, width=5)
    for i in range(16):
        a = i * 0.7
        cv.ellipse(w - 130 + math.cos(a) * 26, h / 2 + math.sin(a) * 20, 44, 30, outline=hexc("E0A33A"), width=6, rot=a)
    cv.ellipse(w - 130, h / 2 - 6, 22, 18, fill=RED, outline=INK, width=3)
    cv.text((32, 66), T("구로 파스타", "GURO PASTA"), heavy(cv, T(58, 54)), RED, anchor="lm")
    cv.text((34, 134), T("둘이 오면 더 맛있는", "Better for two"), bold(cv, 36), INK, anchor="lm")
    cv.text((34, 186), T("토요일 저녁 예약", "Book for Saturday"), bold(cv, 32), GREEN, anchor="lm")
    return cv.result()


def notice(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6F0E0"))
    cv.rect(0, 0, w, 52, fill=RED)
    cv.text((w / 2, 27), T("알 림", "NOTICE"), heavy(cv, 34), CREAM, anchor="mm")
    cv.text((w / 2, 92), T("회사 사칭 문자 주의", "Fake company texts"), bold(cv, 23), INK, anchor="mm")
    for i in range(6):
        cv.line([(24, 128 + i * 22), (w - (24 if i % 3 else 70), 128 + i * 22)], hexc("8A8480"), 3)
    cv.text((w / 2, 284), T("총무팀", "The office"), bold(cv, 22), hexc("6A6460"), anchor="mm")
    return cv.result()


def stop(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("D9B23C"))
    cv.ellipse(w / 2, h / 2 - 12, 92, 92, fill=hexc("C2352E"), outline=INK, width=7)
    cv.text((w / 2, h / 2 - 12), "STOP", heavy(cv, 56), CREAM, anchor="mm")
    cv.text((w / 2, h - 34), T("하차벨", "TO GET OFF"), heavy(cv, T(34, 31)), INK, anchor="mm")
    return cv.result()


def lockers(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("6F8C92"))
    names = T(["오창수", "박상민", "한도윤", "이선영", "정민호", "강태민", "김유라", "—"],
              ["OH C.S.", "PARK S.M.", "HAN D.Y.", "LEE S.Y.", "JUNG M.H.", "KANG T.M.", "KIM Y.R.", "—"])
    lw = w / 8
    for i, n in enumerate(names):
        x = i * lw
        cv.rect(x + 3, 3, x + lw - 3, h - 3, fill=hexc("7D9A9E") if i % 2 else hexc("769296"), outline=INK, width=4)
        for k in range(4):
            cv.rect(x + 34, 34 + k * 13, x + lw - 34, 39 + k * 13, fill=shade(hexc("6F8C92"), 0.55))
        cv.rect(x + 22, 108, x + lw - 22, 144, fill=CREAM, outline=INK, width=2)
        cv.text((x + lw / 2, 126), n, fit(cv, bold, 22, n, lw - 52), INK, anchor="mm")
        cv.rect(x + lw - 32, 190, x + lw - 18, 236, fill=hexc("B7B2A7"), outline=INK, width=2.5)
    # Doyun's door keeps a photo strip of the two of them.
    x = 2 * lw + 30
    cv.rect(x, 170, x + 44, 270, fill=CREAM, outline=INK, width=2)
    for k in range(3):
        cv.rect(x + 6, 176 + k * 31, x + 38, 202 + k * 31, fill=(hexc("D9A0A6"), hexc("9CC4D4"), hexc("E3C06A"))[k])
        cv.dot(x + 16, 192 + k * 31, 6, hexc("4A3024"))
        cv.dot(x + 28, 192 + k * 31, 6, hexc("2A2422"))
    return cv.result()


def menu(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6F0E0"))
    cv.rect(0, 0, w, 62, fill=hexc("C8641E"))
    cv.text((w / 2, 32), T("이번 주 식단", "THIS WEEK'S MENU"), heavy(cv, 38), CREAM, anchor="mm")
    for i, (d, m) in enumerate(T((("월", "김치찌개, 계란말이"), ("화", "제육볶음, 콩나물국"), ("수", "카레라이스"), ("목", "순두부, 감자조림"), ("금", "컵라면 데이")),
                                 (("MON", "Kimchi stew, rolled egg"), ("TUE", "Spicy pork, sprout soup"), ("WED", "Curry and rice"),
                                  ("THU", "Tofu stew, potatoes"), ("FRI", "Cup noodle day")))):
        y = 98 + i * 50
        cv.text((T(38, 50), y), d, heavy(cv, T(30, 26)), RED if i == 4 else NAVY, anchor="mm")
        cv.text((T(74, 96), y), m, fit(cv, bold, 30, m, w - T(74, 96) - 20), INK, anchor="lm")
        cv.line([(20, y + 25), (w - 20, y + 25)], hexc("C8BFA8"), 2, caps=False)
    return cv.result()


def busled(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("141216"))
    cv.text((22, h / 2), "5698", heavy(cv, 52), hexc("7CE08A"), anchor="lm")
    stop = T("다음  구로시장", "Next  Guro Market")
    cv.text((170, h / 2), stop, fit(cv, heavy, 46, stop, w - 190), hexc("FF9A3A"), anchor="lm")
    img = np.asarray(cv.result()).astype(np.float32)
    grid = np.ones((h, w))
    grid[::4, :] *= 0.45
    grid[:, ::4] *= 0.45
    return Image.fromarray(np.clip(img * grid[..., None] * 1.1, 0, 255).astype(np.uint8))


def route(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2EDDC"))
    cv.rect(0, 0, w, 70, fill=GREEN)
    cv.text((22, 36), T("5698번 노선", "BUS 5698"), heavy(cv, 36), CREAM, anchor="lm")
    stops = T(["구로공단", "디지털단지", "구로시장", "중앙병원", "남구로역", "가리봉"],
              ["Works", "Digital Park", "Guro Market", "City Hospital", "Namguro Stn", "Garibong"])
    cv.line([(50, 170), (w - 50, 170)], GREEN, 12)
    for i, s in enumerate(stops):
        x = 50 + (w - 100) * i / (len(stops) - 1)
        cv.ellipse(x, 170, 14, 14, fill=RED if i == 2 else CREAM, outline=INK, width=4)
        # The last name ends at the edge of the strip.
        half = cv.text_width(s, bold(cv, 23)) / 2
        cv.text((min(x, w - 14 - half), 212 + (i % 2) * 44), s, bold(cv, 23), RED if i == 2 else INK, anchor="mm")
    return cv.result()


def signs_image(lang="ko"):
    global english
    english = lang == "en"
    draw = {"vending": vending, "calendar": calendar, "safety": safety, "roster": roster, "line2": line2, "days": days, "logo": logo,
            "busled": busled, "watch": watch, "label": label, "panel": panel, "envelope": envelope, "letter": letter,
            "tripform": tripform, "pills": pills, "microwave": microwave, "ad_fss": ad_fss, "ad_loan": ad_loan, "ad_pasta": ad_pasta,
            "notice": notice, "stop": stop, "lockers": lockers, "menu": menu, "map": route}
    img = Image.new("RGB", atlas_story.SIZE, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_story.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    english = False
    return img


def signs():
    """The printed atlas: in Korean for the scene, in English as the JPEG the game lays over it."""
    os.makedirs(FETCHED, exist_ok=True)
    signs_image("en").save(os.path.join(FETCHED, "T_St_Signs_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(signs_image(), "T_St_Signs")


# ---------------------------------------------------------------- the television

def news(w=512, h=288):
    """Two frames side by side: the anchor with the headline, and the warning card."""
    a = Canvas(w, h, ss=3, bg=hexc("23405E"))
    for i in range(7):
        a.poly([(i * 90 - 60, 0), (i * 90 - 20, 0), (i * 90 - 100, h), (i * 90 - 140, h)], fill=hexc("2B4C6E"))
    a.rect(322, 34, 486, 156, fill=hexc("16283C"), outline=hexc("6F93B5"), width=3)
    a.rect(382, 48, 426, 142, fill=hexc("EDE6D6"), outline=INK, width=3)
    a.rect(388, 58, 420, 126, fill=hexc("C2352E"))
    a.text((404, 92), "!", heavy(a, 52), CREAM, anchor="mm")
    img = a.result()
    # The anchor: one of the game's 3D figures, cut out by portrait_art.py (name "anchor").
    anchor = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts", "anchor.png")).convert("RGBA")
    img = img.convert("RGB")
    img.paste(anchor, (44, 22), anchor)
    over = Canvas(w, h, ss=3, mode="RGBA", bg=(0, 0, 0, 0))
    over.rect(0, 206, w, h, fill=(*hexc("F1E6CC"), 255))
    over.rect(0, 206, 92, 244, fill=(*hexc("C2352E"), 255))
    over.text((46, 226), "속보", heavy(over, 26), (*CREAM, 255), anchor="mm")
    over.text((104, 226), "20대 노린 사기 전화 2배", heavy(over, 31), (*INK, 255), anchor="lm")
    over.text((14, 266), "SCAM CALLS AIMED AT 20s DOUBLE", bold(over, 24), (*hexc("4A4048"), 255), anchor="lm")
    o = over.result()
    img.paste(o, (0, 0), o)

    b = Canvas(w, h, ss=3, bg=hexc("C2352E"))
    b.rect(16, 16, w - 16, h - 16, fill=hexc("F1E6CC"), outline=INK, width=4)
    b.text((w / 2, 62), "이런 전화는 100% 사기", heavy(b, 38), hexc("C2352E"), anchor="mm")
    b.text((w / 2, 132), "\"안전계좌로 옮기세요\"", heavy(b, 44), INK, anchor="mm")
    b.text((w / 2, 190), "\"SAFE ACCOUNT\" = SCAM", bold(b, 30), hexc("4A4048"), anchor="mm")
    b.text((w / 2, 242), "신고 112  상담 1332", bold(b, 32), NAVY, anchor="mm")
    both = Image.new("RGB", (w * 2, h))
    both.paste(img, (0, 0))
    both.paste(b.result(), (w, 0))
    lines = np.ones((h, w * 2))
    lines[::3, :] = 0.88
    return save(multiply(both, lines), "T_St_News")


# ---------------------------------------------------------------- outside the windows

def phone(w=256, h=512):
    """Doyun's phone at night, a chat open on it: shapes only, the words are in the box on screen."""
    cv = Canvas(w, h, ss=2, bg=hexc("223048"))

    def block(x0, y0, x1, y1, colour, r):
        cv.d.rounded_rectangle([v * cv.ss for v in (x0, y0, x1, y1)], r * cv.ss, fill=hexc(colour))
    cv.rect(0, 0, w, 62, fill=hexc("31425F"))
    cv.ellipse(38, 38, 15, 15, fill=hexc("E7B45C"))
    block(64, 30, 150, 44, "C9D6EA", 6)
    block(w - 44, 34, w - 20, 40, "8FA3C4", 3)

    def bubble(y, wide, lines, mine):
        tall = 20 + 17 * lines
        x0 = w - 16 - wide if mine else 16
        block(x0, y, x0 + wide, y + tall, "F0C46A" if mine else "DCE6F5", 13)
        for i in range(lines):
            short = 0.62 if i == lines - 1 and lines > 1 else 1.0
            block(x0 + 14, y + 13 + i * 17, x0 + 14 + (wide - 28) * short, y + 20 + i * 17, "8A6A2E" if mine else "5B6C88", 3)
        return y + tall + 14
    y = 80
    for wide, lines, mine in ((128, 1, False), (170, 2, True), (96, 1, True), (182, 3, False), (120, 1, True), (176, 2, False)):
        y = bubble(y, wide, lines, mine)
    block(14, h - 46, w - 14, h - 16, "31425F", 14)
    cv.ellipse(w - 32, h - 31, 9, 9, fill=hexc("E7B45C"))
    return save(cv.result(), "T_St_Phone")


def building(cv, x, w, top, base, wall, rng, lit, night, floor_h=34, morning=False):
    cv.rect(x, top, x + w, base, fill=wall, outline=INK, width=2.5)
    cv.rect(x, top, x + w, top + 9, fill=shade(wall, 0.8))
    cols = max(1, int(w // 40))
    for f in range(int((base - top - 24) // floor_h)):
        for c in range(cols):
            wx = x + (w - cols * 40) / 2 + c * 40 + 8
            wy = top + 20 + f * floor_h
            on = rng.random() < lit
            col = (hexc("F6D27A") if rng.random() < 0.75 else hexc("BFE0E8")) if on else (hexc("2A3044") if night else hexc("5A7690"))
            cv.rect(wx, wy, wx + 24, wy + 18, fill=col, outline=INK if not night else shade(wall, 0.5), width=1.6)
            if on and rng.random() < 0.3:
                cv.rect(wx, wy, wx + 9, wy + 18, fill=shade(col, 0.7))
            if morning and not (on and (int(wx) // 8 + int(wy) // 6) % 7 == 0):
                # Morning glass takes the sky's colour: only a few lamps are still on.
                cv.rect(wx, wy, wx + 24, wy + 18, fill=hexc("7F98AC") if (c + f) % 3 else hexc("93AABA"), outline=shade(wall, 0.55), width=1.6)
                cv.line([(wx + 4, wy + 14), (wx + 14, wy + 4)], hexc("C3D2D8"), 2)


SHOPS = [("치킨", "D8443A"), ("약국", "4CA05A"), ("노래방", "9A4AA0"), ("편의점", "3F76C8"), ("분식", "E0863A"), ("PC방", "4AA0B0"), ("세탁소", "6A8AC0"),
         ("호프", "E0B03A"), ("미용실", "D86A8A"), ("국밥", "C8503C")]


def city(w=4096, h=1024, morning=False):
    """The street that slides past the bus, at night or on an early winter morning (the same street): far blocks, near
    shops, lamps. Tiles sideways."""
    rng = np.random.default_rng(41)
    cv = Canvas(w, h, ss=1, bg=hexc("1A2036"))
    gradient(cv, 0, 0, w, h * 0.62, [(0, hexc("8FA9C4")), (0.6, hexc("C9CCD0")), (1, hexc("F1CFA8"))] if morning
             else [(0, hexc("141A2E")), (0.6, hexc("2A2C4C")), (1, hexc("5A4458"))])
    x = 0
    while x < w - 60:
        bw = min(float(rng.integers(110, 240)), w - x)
        building(cv, x, bw, h * rng.uniform(0.16, 0.42), h * 0.72, mix(*((hexc("8E9BAE"), hexc("AAA8B4")) if morning else (hexc("232A44"), hexc("3A3450"))), rng.random()), rng, 0.38, True, 30, morning)

        x += bw
    x, i = 0, 0
    while x < w - 80:
        bw = min(float(rng.integers(250, 360)), w - x)
        if w - (x + bw) < 200:
            bw = w - x
        wall = mix(*((hexc("B08A7C"), hexc("C4A890")) if morning else (hexc("4A3E4A"), hexc("5E4E50"))), rng.random())
        top = h * rng.uniform(0.34, 0.46)
        building(cv, x, bw, top, h * 0.84, wall, rng, 0.5, True, 46, morning)
        if morning:
            cv.rect(x - 2, top - 7, x + bw + 2, top + 3, fill=hexc("E8E6E0"))
        name, col = SHOPS[i % len(SHOPS)]
        col = hexc(col)
        cv.rect(x + 14, h * 0.635, x + bw - 14, h * 0.7, fill=col, outline=INK, width=3)
        cv.text((x + bw / 2, h * 0.6675), name, heavy(cv, 46), hexc("FFF6DC"), anchor="mm")
        # In the morning most shutters are still down; the convenience shop and the soup place are open.
        shut = morning and name not in ("편의점", "국밥")
        cv.rect(x + 18, h * 0.71, x + bw - 18, h * 0.84, fill=hexc("9AA0A4") if shut else hexc("F2D08A"), outline=INK, width=3)
        if shut:
            for k in range(1, 9):
                cv.line([(x + 22, h * (0.71 + k * 0.0145)), (x + bw - 22, h * (0.71 + k * 0.0145))], hexc("7E858A"), 3, caps=False)
        for k in range(1, 4):
            kx = x + 18 + (bw - 36) * k / 4
            if not shut:
                cv.line([(kx, h * 0.71), (kx, h * 0.84)], hexc("7A5A3E"), 5, caps=False)
        if i % 3 == 0:
            cv.rect(x + bw - 46, h * 0.46, x + bw - 6, h * 0.62, fill=shade(col, 1.15), outline=INK, width=3)
            for k, ch in enumerate(name[:3]):
                cv.text((x + bw - 26, h * (0.485 + k * 0.045)), ch, heavy(cv, 32), hexc("FFF6DC"), anchor="mm")
        x += bw
        i += 1
    cv.rect(0, h * 0.84, w, h * 0.89, fill=hexc("C9C8C4") if morning else hexc("4A4650"))
    cv.rect(0, h * 0.89, w, h, fill=hexc("6E7078") if morning else hexc("2C2A34"))
    # People at a stop, parked scooters, lamps with their light on the pavement.
    for k in range(8):
        lx = w * (k + 0.5) / 8
        cv.line([(lx, h * 0.86), (lx, h * 0.3), (lx + 46, h * 0.28)], hexc("16141C"), 9)
        cv.ellipse(lx + 56, h * 0.285, 26, 10, fill=hexc("D8D6CC") if morning else hexc("FFE9A8"))
        cv.ellipse(lx + 56, h * 0.865, 110, 14, fill=hexc("E6E6E2") if morning else hexc("8A7258"))
    for k in range(14):
        px = float(rng.uniform(40, w - 40))
        coat = mix(*((hexc("3C4A6A"), hexc("8A5A4C")) if morning else (hexc("20202C"), hexc("4A3A44"))), rng.random())
        cv.rect(px - 13, h * 0.755, px + 13, h * 0.83, fill=coat)
        cv.ellipse(px, h * 0.74, 11, 13, fill=hexc("1A1618"))
        cv.rect(px - 10, h * 0.83, px + 10, h * 0.868, fill=hexc("16141C"))
    for k in range(5):
        cx0 = w * (k + 0.2) / 5 + 60
        body = (hexc("B8B2A4"), hexc("3C4A5E"), hexc("8E3B36"), hexc("DAD2C0"), hexc("2A2A30"))[k]
        cv.poly([(cx0, h * 0.93), (cx0 + 8, h * 0.885), (cx0 + 66, h * 0.875), (cx0 + 104, h * 0.83), (cx0 + 220, h * 0.83), (cx0 + 262, h * 0.878),
                 (cx0 + 312, h * 0.89), (cx0 + 316, h * 0.93)], fill=body, outline=INK, width=4)
        cv.poly([(cx0 + 82, h * 0.874), (cx0 + 112, h * 0.84), (cx0 + 214, h * 0.84), (cx0 + 244, h * 0.876)], fill=hexc("1E2434"))
        for wx in (66, 252):
            cv.ellipse(cx0 + wx, h * 0.932, 27, 27, fill=INK)
            cv.ellipse(cx0 + wx, h * 0.932, 12, 12, fill=hexc("8A867E"))
        if morning:
            cv.poly([(cx0 + 110, h * 0.829), (cx0 + 216, h * 0.829), (cx0 + 226, h * 0.838), (cx0 + 102, h * 0.838)], fill=hexc("ECEAE4"))
        cv.ellipse(cx0 + 312, h * 0.898, 8, 7, fill=hexc("FFEFB0"))
        cv.ellipse(cx0 + 6, h * 0.898, 7, 7, fill=hexc("E8453A"))
    out = cv.result().resize((w // 2, h // 2), Image.LANCZOS)
    if morning:
        # A thin winter haze lies over all of it.
        out = Image.blend(out, Image.new("RGB", out.size, hexc("EADFD2")), 0.14)
    return save(out, "T_St_CityMorning" if morning else "T_St_City")


def at_dusk(name, out, stops):
    """A night picture ten minutes after sunset: the last light of the sky lies over it (a screen of `stops`, top to
    bottom), and the lit windows stay as they are."""
    a = np.asarray(Image.open(os.path.join(OUT, name + ".png")).convert("RGB"), np.float64) / 255
    y = np.linspace(0, 1, a.shape[0])
    g = np.stack([np.interp(y, [t for t, _ in stops], [hexc(c)[k] / 255 for _, c in stops]) for k in range(3)], 1)[:, None, :]
    return save(Image.fromarray(np.uint8(np.clip(1 - (1 - a) * (1 - g), 0, 1) * 255 + 0.5)), out)


def city_dusk():
    return at_dusk("T_St_City", "T_St_CityDusk", [(0, "2E4274"), (0.3, "7A5E88"), (0.52, "B87468"), (0.68, "6E5262"), (0.85, "3E3850"), (1, "343248")])


def road_dusk():
    return at_dusk("T_St_Road", "T_St_RoadDusk", [(0, "2E4274"), (0.3, "7A5E88"), (0.52, "B87468"), (0.62, "4E4458"), (1, "343248")])


def road(w=1024, h=512, morning=False):
    """The windscreen's view, shrinking to a point: an avenue at night, or in the first light of the morning."""
    def by(night, day):
        return hexc(day if morning else night)

    rng = np.random.default_rng(6)
    cv = Canvas(w, h, ss=2, bg=by("1A2036", "8FA9C4"))
    gradient(cv, 0, 0, w, h * 0.56, [(0, by("141A2E", "9DB4CC")), (1, by("4E3E54", "F3D3AC"))])
    vx, vy = w * 0.5, h * 0.52
    cv.rect(0, vy, w, h, fill=by("3A3642", "8F8E92"))
    for s in (-1, 1):
        for k in range(9):
            t0, t1 = 0.86 ** k, 0.86 ** (k + 1)
            x0, x1 = vx + s * w * 0.62 * t0, vx + s * w * 0.62 * t1
            top0, top1 = vy - h * (0.62 + 0.2 * rng.random()) * t0, 0
            top1 = vy - (vy - top0) * t1 / t0
            wall = mix(by("2A2E48", "A8978C"), by("4A3E50", "C2AC96"), rng.random())
            cv.poly([(x0, top0), (x1, top1), (x1, vy + h * 0.06 * t1), (x0, vy + h * 0.06 * t0)], fill=wall, outline=INK, width=2)
            for j in range(3):
                yy = top0 + (vy - top0) * (0.2 + j * 0.24)
                if rng.random() < 0.8:
                    lit = by("F6D27A", "6F8798") if rng.random() < 0.7 else hexc(SHOPS[int(rng.integers(10))][1])
                    cv.poly([(x0 + (x1 - x0) * 0.2, yy), (x0 + (x1 - x0) * 0.7, yy + 2), (x0 + (x1 - x0) * 0.7, yy + 18 * t0), (x0 + (x1 - x0) * 0.2, yy + 20 * t0)], fill=lit)
    cv.poly([(vx - 6, vy), (vx + 6, vy), (w * 1.2, h), (-w * 0.2, h)], fill=by("2C2A34", "6E6D74"))
    for k in range(7):
        t0, t1 = (k / 7) ** 2, ((k + 0.5) / 7) ** 2
        cv.poly([(vx - 2 - 5 * t0, vy + (h - vy) * t0), (vx + 2 + 5 * t0, vy + (h - vy) * t0), (vx + 3 + 7 * t1, vy + (h - vy) * t1), (vx - 3 - 7 * t1, vy + (h - vy) * t1)], fill=by("D8CDB4", "F0E9D8"))
    for x, y, r, c in ((0.42, 0.56, 9, "E8453A"), (0.455, 0.56, 9, "E8453A"), (0.6, 0.6, 14, "FFEFB0"), (0.65, 0.6, 14, "FFEFB0"), (0.52, 0.53, 4, "E8453A"), (0.7, 0.24, 12, "4CE07A"), (0.3, 0.3, 13, "FFE9A8"), (0.24, 0.22, 18, "FFE9A8")):
        # The street lamps are out by now; the cars and the traffic light are not.
        if not (morning and y < 0.31 and c == "FFE9A8"):
            cv.ellipse(w * x, h * y, r, r, fill=hexc(c))
    return save(cv.result(), "T_St_RoadMorning" if morning else "T_St_Road")


def alley(night, w=1024, h=768):
    """What the kitchen window sees: the next villa's bricks, a lamp, a strip of sky."""
    rng = np.random.default_rng(8)
    cv = Canvas(w, h, ss=2, bg=hexc("1C2238"))
    if night:
        gradient(cv, 0, 0, w, h, [(0, hexc("161C32")), (1, hexc("3E3650"))])
        wall, line = hexc("4A3A42"), hexc("33282E")
    else:
        gradient(cv, 0, 0, w, h, [(0, hexc("9CBAD0")), (0.5, hexc("F0D8B4")), (1, hexc("F2C890"))])
        wall, line = hexc("B8705A"), hexc("8E5242")
    building(cv, -10, 210, h * 0.24, h + 10, shade(wall, 0.86), rng, 0.35 if night else 0.1, night, 60)
    cv.rect(300, h * 0.16, w + 10, h + 10, fill=wall, outline=INK, width=5)
    for r in range(24):
        y = h * 0.16 + r * 28
        cv.line([(300, y), (w, y)], line, 2, caps=False)
        for c in range(14):
            x = 300 + c * 58 + (29 if r % 2 else 0)
            cv.line([(x, y), (x, y + 28)], line, 2, caps=False)
    for i, (x, y) in enumerate(((390, 0.28), (690, 0.28), (390, 0.62), (690, 0.62))):
        on = night and i in (1, 2)
        cv.rect(x, h * y, x + 180, h * y + 150, fill=hexc("EDE4D0"), outline=INK, width=5)
        cv.rect(x + 14, h * y + 14, x + 166, h * y + 136, fill=hexc("F6D27A") if on else hexc("20263A") if night else hexc("7E9AB0"))
        cv.line([(x + 90, h * y + 14), (x + 90, h * y + 136)], hexc("EDE4D0"), 9, caps=False)
        for k in range(7):
            cv.line([(x + 8 + k * 27, h * y + 100), (x + 8 + k * 27, h * y + 158)], INK, 3, caps=False)
    cv.line([(248, h), (248, h * 0.1), (300, h * 0.08)], hexc("2A262C"), 13)
    cv.ellipse(312, h * 0.085, 30, 14, fill=hexc("FFE9A8") if night else hexc("E9E1C8"), outline=INK, width=3)
    for k in range(4):
        cv.line([(0, h * (0.1 + k * 0.03)), (250, h * (0.12 + k * 0.02)), (w, h * (0.05 + k * 0.04))], hexc("241F28"), 3)
    return save(cv.result().resize((w // 2, h // 2), Image.LANCZOS), "T_St_Alley_Night" if night else "T_St_Alley_Day")


def yard(w=1024, h=512):
    """Behind the break-room window: the loading yard, a truck of oranges, a winter sky."""
    cv = Canvas(w, h, ss=2, bg=hexc("B9CEDC"))
    gradient(cv, 0, 0, w, h * 0.6, [(0, hexc("9FBFD6")), (1, hexc("E6E4D4"))])
    rng = np.random.default_rng(3)
    for x, bw, top in ((0, 190, 0.3), (180, 140, 0.22), (760, 150, 0.26), (900, 140, 0.18)):
        building(cv, x, bw, h * top, h * 0.66, mix(hexc("AEB6BC"), hexc("C8C0B0"), rng.random()), rng, 0.05, False, 30)
    cv.rect(330, h * 0.3, 750, h * 0.68, fill=hexc("C9BFA8"), outline=INK, width=4)
    cv.poly([(320, h * 0.3), (540, h * 0.18), (760, h * 0.3)], fill=hexc("6F8C92"), outline=INK, width=4)
    cv.rect(420, h * 0.42, 660, h * 0.68, fill=hexc("8A8F92"), outline=INK, width=4)
    for k in range(6):
        cv.line([(420, h * (0.45 + k * 0.04)), (660, h * (0.45 + k * 0.04))], hexc("6A6F72"), 3, caps=False)
    cv.rect(0, h * 0.66, w, h, fill=hexc("A8A296"))
    for k in range(6):
        cv.line([(80 + k * 170, h), (240 + k * 110, h * 0.7)], hexc("E9E1C8"), 6)
    cv.rect(70, h * 0.5, 330, h * 0.78, fill=hexc("E8E2D2"), outline=INK, width=5)
    fruit(cv, 200, h * 0.65, 42)
    cv.poly([(330, h * 0.56), (392, h * 0.56), (420, h * 0.67), (420, h * 0.78), (330, h * 0.78)], fill=hexc("C8641E"), outline=INK, width=5)
    cv.poly([(342, h * 0.58), (386, h * 0.58), (404, h * 0.66), (342, h * 0.66)], fill=hexc("5A7690"))
    for x in (120, 280, 372):
        cv.ellipse(x, h * 0.79, 27, 27, fill=INK)
        cv.ellipse(x, h * 0.79, 11, 11, fill=hexc("B7B2A7"))
    return save(cv.result().resize((w // 2, h // 2), Image.LANCZOS), "T_St_Yard")


def yardnight(w=1024, h=512):
    """The same yard at 23:00: the shutter down, one wall lamp, the orange truck dark, snow lying and falling."""
    cv = Canvas(w, h, ss=2, bg=hexc("1C2440"))
    gradient(cv, 0, 0, w, h * 0.6, [(0, hexc("161D36")), (1, hexc("3A3F5C"))])
    rng = np.random.default_rng(3)
    for x, bw, top in ((0, 190, 0.3), (180, 140, 0.22), (760, 150, 0.26), (900, 140, 0.18)):
        building(cv, x, bw, h * top, h * 0.66, mix(hexc("232A44"), hexc("343450"), rng.random()), rng, 0.07, True, 30)
        cv.rect(x - 2, h * top - 6, x + bw + 2, h * top + 3, fill=hexc("B4BCD0"))
    cv.rect(330, h * 0.3, 750, h * 0.68, fill=hexc("56536A"), outline=INK, width=4)
    cv.poly([(320, h * 0.3), (540, h * 0.18), (760, h * 0.3)], fill=hexc("AAB2C8"), outline=INK, width=4)
    cv.rect(420, h * 0.42, 660, h * 0.68, fill=hexc("4A5064"), outline=INK, width=4)
    for k in range(1, 12):
        cv.line([(420, h * (0.42 + k * 0.022)), (660, h * (0.42 + k * 0.022))], hexc("333849"), 3, caps=False)
    cv.rect(0, h * 0.66, w, h, fill=hexc("8C93AE"))                    # the snow on the ground
    for x, y, rx in ((120, 0.9, 130), (520, 0.96, 190), (860, 0.86, 120), (700, 0.74, 90)):
        cv.ellipse(x, h * y, rx, 14, fill=hexc("AEB5CC"))
    cv.ellipse(708, h * 0.71, 130, 30, fill=hexc("D8C496"))            # what the lamp lights
    for x0 in (470, 590):
        cv.line([(x0, h * 0.7), (x0 - 70 + (x0 - 470) * 0.9, h)], hexc("6E7490"), 12)
    # The wall lamp beside the shutter.
    cv.poly([(708, h * 0.4), (662, h * 0.68), (754, h * 0.68)], fill=hexc("77687A"))
    cv.line([(708, h * 0.36), (708, h * 0.39)], INK, 5)
    cv.poly([(690, h * 0.42), (698, h * 0.385), (718, h * 0.385), (726, h * 0.42)], fill=hexc("2F4640"), outline=INK, width=3)
    cv.ellipse(708, h * 0.43, 13, 9, fill=hexc("FFEDB8"), outline=INK, width=2)
    # The truck, dark, snow on its roof.
    cv.rect(70, h * 0.5, 330, h * 0.78, fill=hexc("6C6A78"), outline=INK, width=5)
    cv.ellipse(200, h * 0.65, 42, 42, fill=hexc("7A5440"), outline=INK, width=4)
    cv.line([(200, h * 0.65 - 42), (214, h * 0.65 - 56)], hexc("3E4A3A"), 6)
    cv.poly([(330, h * 0.56), (392, h * 0.56), (420, h * 0.67), (420, h * 0.78), (330, h * 0.78)], fill=hexc("6E4030"), outline=INK, width=5)
    cv.poly([(342, h * 0.58), (386, h * 0.58), (404, h * 0.66), (342, h * 0.66)], fill=hexc("1E2840"))
    cv.rect(66, h * 0.485, 334, h * 0.51, fill=hexc("DCE0EC"), outline=INK, width=3)
    cv.rect(330, h * 0.543, 394, h * 0.563, fill=hexc("DCE0EC"), outline=INK, width=3)
    for x in (120, 280, 372):
        cv.ellipse(x, h * 0.79, 27, 27, fill=INK)
        cv.ellipse(x, h * 0.79, 11, 11, fill=hexc("6E6A70"))
    for _ in range(380):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = float(rng.uniform(1.6, 4.2))
        cv.dot(x, y, r, hexc("E4E8F0") if r > 2.8 else hexc("98A2BC"))
    return save(cv.result().resize((w // 2, h // 2), Image.LANCZOS), "T_St_YardNight")


def skies(w=256, h=256):
    """The plant's high windows: a pale morning on the left half, a low red sun on the right."""
    cv = Canvas(w, h, ss=2, bg=(255, 255, 255))
    gradient(cv, 0, 0, w / 2, h, [(0, hexc("B4CCDA")), (1, hexc("F0E8D2"))], 16)
    gradient(cv, w / 2, 0, w, h, [(0, hexc("C87A6A")), (0.5, hexc("EFA45A")), (1, hexc("F9D48A"))], 16)
    return save(cv.result(), "T_St_Sky")


# ---------------------------------------------------------------- surfaces

def tiles(size=512, n=4):
    """White kitchen tiles, a few of them with a printed flower. Tiles both ways."""
    rng = np.random.default_rng(12)
    cv = Canvas(size, size, ss=2, bg=hexc("A89C8A"))
    s = size / n
    for r in range(n):
        for c in range(n):
            base = shade(hexc("EDE6D4"), rng.uniform(0.95, 1.02))
            cv.rect(c * s + 3, r * s + 3, (c + 1) * s - 3, (r + 1) * s - 3, fill=base)
            cv.line([(c * s + 12, r * s + 14), (c * s + 46, r * s + 14)], hexc("FFFBEF"), 5)
            if (r * 3 + c) % 7 == 2:
                x, y = (c + 0.5) * s, (r + 0.5) * s
                for k in range(5):
                    a = k * 2 * math.pi / 5
                    cv.ellipse(x + math.cos(a) * 17, y + math.sin(a) * 17, 13, 13, fill=hexc("D99A7E"))
                cv.ellipse(x, y, 9, 9, fill=hexc("E0B04A"))
    return save(cv.result(), "T_St_Tiles")


def wallpaper(size=512):
    """Old embossed wallpaper, gone yellow. Tiles both ways."""
    cv = Canvas(size, size, ss=2, bg=hexc("E6D8B6"))
    for r in range(-1, 5):
        for c in range(-1, 5):
            x, y = c * 128 + (64 if r % 2 else 0), r * 128
            for k in range(4):
                a = k * math.pi / 2 + math.pi / 4
                cv.ellipse(x + math.cos(a) * 18, y + math.sin(a) * 18, 15, 7, fill=hexc("DCCBA2"), rot=a)
            cv.ellipse(x, y, 6, 6, fill=hexc("CDB98C"))
    img = cv.result()
    return save(multiply(img, 1.0 - 0.08 * fbm(size, size, 21)), "T_St_Wallpaper")


def quilt(size=1024):
    """The brothers' winter quilt: a printed peony in every other diamond of its quilting, a sprig in the ones
    between. Tiles both ways; one tile is 0.42 m."""
    base, seam, line = hexc("8E5A5E"), hexc("5E3A42"), hexc("55323A")
    cv = Canvas(size, size, ss=2, bg=base)
    half = size / 4                     # half a diamond, corner to corner
    # The cloth sinks in towards its seams.
    for width, tone in ((58, 0.965), (34, 0.925), (14, 0.87)):
        for k in range(-2, 4):
            for lean in (-1, 1):
                x = k * 2 * half
                cv.line([(x, 0), (x + lean * size, size)], shade(base, tone), width, caps=False)

    def leaf(x, y, long, turn, tone="74785C"):
        c, s = math.cos(turn), math.sin(turn)
        side = [(t_, 0.27 * math.sin(math.pi * t_ ** 0.8)) for t_ in (0, 0.12, 0.28, 0.45, 0.62, 0.8, 0.92, 1)]
        shape = side + [(a, -b) for a, b in side[-2:0:-1]]
        cv.poly([(x + (a * c - b * s) * long, y + (a * s + b * c) * long) for a, b in shape], fill=hexc(tone), outline=line, width=3)
        cv.line([(x + 0.12 * long * c, y + 0.12 * long * s), (x + 0.86 * long * c, y + 0.86 * long * s)], shade(hexc(tone), 0.72), 2.6)

    def ring(x, y, r, n, turn, tone, long, wide):
        for k in range(n):
            a = turn + k * 2 * math.pi / n
            cv.ellipse(x + math.cos(a) * r, y + math.sin(a) * r, long, wide, fill=hexc(tone), outline=line, width=3, rot=a)
            cv.line([(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75), (x + math.cos(a) * (r + long * 0.55), y + math.sin(a) * (r + long * 0.55))],
                    shade(hexc(tone), 0.86), 3)

    def peony(x, y, turn):
        for k in range(3):
            a = turn + 0.5 + k * 2 * math.pi / 3
            for d in (-0.32, 0.32):
                leaf(x + math.cos(a) * 60, y + math.sin(a) * 60, 116, a + d)
        ring(x, y, 78, 9, turn, "B47B7A", 44, 36)
        ring(x, y, 50, 7, turn + 0.3, "C9958C", 36, 29)
        ring(x, y, 25, 5, turn + 0.1, "DDB6A4", 23, 19)
        cv.ellipse(x, y, 13, 13, fill=hexc("D2A552"), outline=line, width=3)
        for k in range(6):
            cv.dot(x + math.cos(turn + k) * 7, y + math.sin(turn + k) * 7, 2.2, line)

    def sprig(x, y, turn):
        c, s = math.cos(turn), math.sin(turn)
        cv.line([(x - c * 74, y - s * 74), (x + c * 20, y + s * 20)], line, 4)
        for at, d in ((-52, 0.8), (-34, -0.8), (-14, 0.75)):
            leaf(x + c * at, y + s * at, 50, turn + d, "7E8062")
        ring(x + c * 42, y + s * 42, 20, 5, turn, "C9958C", 17, 14)
        cv.ellipse(x + c * 42, y + s * 42, 9, 9, fill=hexc("D2A552"), outline=line, width=2.6)

    for i in range(-1, 5):
        for j in range(-1, 5):
            if (i + j) % 2 == 0:
                continue
            # The same flower on both sides of the tile's edge.
            turn = ((i % 4) * 3 + (j % 4) * 5) * 0.7
            (peony if i % 2 == 0 else sprig)(i * half, j * half, turn)
    # The quilting itself, sewn over the print.
    step = size / 40
    for k in range(-2, 4):
        for lean in (-1, 1):
            for n in range(40):
                x, y = k * 2 * half + lean * n * step, n * step
                cv.line([(x, y), (x + lean * step * 0.6, y + step * 0.6)], seam, 4.2)
    return save(multiply(cv.result(), 1.0 - 0.1 * fbm(size, size, 33)), "T_St_Quilt")


def seat(size=256):
    """The bus seats' cloth. Tiles both ways."""
    rng = np.random.default_rng(2)
    cv = Canvas(size, size, ss=2, bg=hexc("3E5A86"))
    for k in range(70):
        x, y = rng.uniform(0, size, 2)
        col = (hexc("5C7CAA"), hexc("D9A93A"), hexc("2C4468"))[k % 3]
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                cv.rect(x + ox, y + oy, x + ox + 12, y + oy + 5, fill=col)
    return save(cv.result(), "T_St_Seat")


# ---------------------------------------------------------------- chapter 2: the second printed atlas

def lines_of(cv, w, x, y, step, texts, font, size, colour, width=None):
    """Lines of text centred on x, each shrunk to fit."""
    for i, t in enumerate(texts):
        cv.text((x, y + i * step), t, fit(cv, font, size, t, width or w - 60), colour, anchor="mm")


def poster(w, h):
    """The police's poster about exactly this: the question above, the answer in the lower half, which the flyer hides."""
    cv = Canvas(w, h, ss=2, bg=hexc("F2EDDC"))
    cv.rect(0, 0, w, 128, fill=NAVY)
    lines_of(cv, w, w / 2, 66, 0, [T("보이스피싱 주의보", "PHONE SCAM WARNING")], heavy, 66, CREAM)
    lines_of(cv, w, w / 2, 214, 92, T(("검사, 경찰이", "모텔에 혼자", "있으라고 합니까?"), ("Did a prosecutor", "or the police tell you", "to stay alone in a motel?")),
             heavy, T(80, 62), hexc("2A2228"))
    # A receiver with a bar through it, between the two halves.
    cv.ellipse(w / 2, 512, 36, 36, fill=hexc("E9C04A"), outline=INK, width=5)
    cv.text((w / 2, 512), "!", heavy(cv, 52), INK, anchor="mm")
    cv.rect(46, 566, w - 46, 816, fill=RED)
    lines_of(cv, w, w / 2, 628, 0, [T("100% 사기입니다.", "It is a scam.")], heavy, T(78, 80), CREAM, w - 130)
    lines_of(cv, w, w / 2, 744, 0, [T("문을 열고 나오세요.", "Open the door and walk out.")], heavy, T(62, 52), hexc("F9E7A0"), w - 130)
    cv.text((w / 2, 912), "112", heavy(cv, 150), RED, anchor="mm")
    cv.text((w / 2, 1022), T("우리 동네 경찰", "Your neighbourhood police"), bold(cv, 30), hexc("5A5458"), anchor="mm")
    return aged(cv.result(), 51, 0.1)


def flyer(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E9B93E"))
    cv.rect(0, 0, w, 120, fill=RED)
    lines_of(cv, w, w / 2, 62, 0, [T("24시 도깨비 피자", "GOBLIN PIZZA 24H")], heavy, 70, CREAM)
    x, y = 190, 300
    cv.ellipse(x, y, 150, 150, fill=hexc("C9853E"), outline=INK, width=7)
    cv.ellipse(x, y, 126, 126, fill=hexc("F4D77A"))
    for k in range(9):
        a = k * 2.4
        r = 30 + (k * 37) % 76
        cv.ellipse(x + math.cos(a) * r, y + math.sin(a) * r, 21, 21, fill=hexc("B8432F"), outline=hexc("7E2C20"), width=3)
    for k in range(8):
        a = k * math.pi / 4
        cv.line([(x, y), (x + math.cos(a) * 126, y + math.sin(a) * 126)], hexc("C9853E"), 4)
    for i, (t, size, col) in enumerate(((T("1+1", "1+1"), 120, RED), (T("페퍼로니 16,900원", "Pepperoni ₩16,900"), 44, INK), (T("모텔 방까지 배달", "To your motel room"), 40, NAVY))):
        yy = (206, 306, 372)[i]
        cv.text((520, yy), t, fit(cv, heavy, size, t, 340), col, anchor="mm")
    cv.rect(380, 420, w - 30, 486, fill=CREAM, outline=INK, width=4)
    lines_of(cv, w, (380 + w - 30) / 2, 453, 0, [T("주문 010-0000-2482", "Order 010-0000-2482")], heavy, 34, INK, 270)
    return aged(cv.result(), 53, 0.12)


def painting(w, h):
    """The motel's landscape: a pink sunset, too many mountains, a lake, two swans and a water mill."""
    cv = Canvas(w, h, ss=2, bg=hexc("E8B48A"))
    gradient(cv, 0, 0, w, h * 0.6, [(0, hexc("7FA0C0")), (0.55, hexc("E8A8A0")), (1, hexc("F6D28A"))])
    cv.ellipse(w * 0.62, h * 0.36, 48, 48, fill=hexc("FBE6A0"))
    cv.poly([(0, h * 0.56), (110, h * 0.2), (230, h * 0.56)], fill=hexc("6F7EA0"))
    cv.poly([(130, h * 0.58), (280, h * 0.12), (440, h * 0.58)], fill=hexc("5E6E96"))
    cv.poly([(238, h * 0.25), (280, h * 0.12), (325, h * 0.25), (296, h * 0.23), (280, h * 0.29), (262, h * 0.23)], fill=hexc("F2EEE4"))
    cv.poly([(350, h * 0.58), (480, h * 0.26), (w, h * 0.58)], fill=hexc("7A86A6"))
    cv.rect(0, h * 0.56, w, h, fill=hexc("6E9CA8"))
    for k in range(14):
        x, y = (k * 97) % w, h * 0.6 + (k * 29) % int(h * 0.34)
        cv.line([(x, y), (x + 46, y)], hexc("B8D4D4"), 3)
    cv.line([(w * 0.62, h * 0.6), (w * 0.62, h * 0.82)], hexc("F6D9A0"), 14)
    cv.poly([(0, h * 0.72), (130, h * 0.66), (220, h), (0, h)], fill=hexc("5E7A4A"))
    cv.poly([(w, h * 0.66), (w - 170, h * 0.72), (w - 200, h), (w, h)], fill=hexc("54704A"))
    cv.rect(44, h * 0.55, 128, h * 0.7, fill=hexc("E8DCC0"), outline=INK, width=3)
    cv.poly([(32, h * 0.56), (86, h * 0.43), (140, h * 0.56)], fill=hexc("A8503C"), outline=INK, width=3)
    cv.ellipse(138, h * 0.68, 26, 26, outline=hexc("5A3E2E"), width=7)
    for x, top, tall in ((w - 42, 0.3, 0.42), (w - 100, 0.42, 0.34), (w - 8, 0.4, 0.36), (170, 0.5, 0.2)):
        for k in range(3):
            y = h * (top + k * tall / 4)
            cv.poly([(x, y), (x + 24 + k * 9, y + h * tall / 2.4), (x - 24 - k * 9, y + h * tall / 2.4)], fill=hexc("35543E"))
    for x, s in ((w * 0.42, 1), (w * 0.53, -1)):
        y = h * 0.8
        cv.ellipse(x, y, 26, 12, fill=hexc("F6F1E6"))
        cv.line([(x + s * 18, y), (x + s * 26, y - 14), (x + s * 18, y - 26)], hexc("F6F1E6"), 7)
        cv.dot(x + s * 16, y - 25, 4, hexc("E0862A"))
    return aged(cv.result(), 55, 0.16)


def rates(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("3C2E3A"))
    cv.rect(10, 10, w - 10, h - 10, outline=hexc("C9A45A"), width=6)
    lines_of(cv, w, w / 2, 64, 0, [T("로마 모텔 요금표", "ROMA MOTEL RATES")], heavy, 46, hexc("F3D27A"))
    rows = T((("대실 3시간", "25,000원"), ("숙박", "45,000원"), ("주말 숙박", "55,000원"), ("퇴실 시간", "12:00")),
             (("3 hours", "25,000 won"), ("Overnight", "45,000 won"), ("Weekend", "55,000 won"), ("Check out", "12:00")))
    for i, (a, b) in enumerate(rows):
        y = 142 + i * 62
        cv.text((40, y), a, bold(cv, 38), CREAM, anchor="lm")
        cv.text((w - 40, y), b, heavy(cv, 38), CREAM, anchor="rm")
        cv.line([(36, y + 31), (w - 36, y + 31)], hexc("6A5A66"), 2, caps=False)
    return cv.result()


def fireplan(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F4F0E2"))
    cv.rect(0, 0, w, 66, fill=GREEN)
    lines_of(cv, w, w / 2, 34, 0, [T("화재 대피 안내도 3층", "FIRE ESCAPE PLAN 3F")], heavy, 36, CREAM)
    cv.rect(30, 190, w - 30, 244, fill=hexc("E2DCC8"), outline=INK, width=4)
    for i, n in enumerate(("301", "302", "303", "304", "305")):
        x = 30 + i * 90
        cv.rect(x, 100, x + 90, 190, fill=hexc("F3D27A") if n == "304" else None, outline=INK, width=4)
        cv.text((x + 45, 136), n, bold(cv, 28), INK, anchor="mm")
    cv.dot(345, 171, 11, RED)
    cv.line([(345, 217), (452, 217)], GREEN, 10)
    cv.poly([(452, 200), (484, 217), (452, 234)], fill=GREEN)
    cv.rect(392, 244, w - 30, 290, outline=INK, width=4)
    cv.text((436, 267), T("계단", "STAIRS"), bold(cv, 24), INK, anchor="mm")
    lines_of(cv, w, w / 2, 326, 34, T(("현재 위치 ●  불이 나면 계단으로", "119에 신고하세요"), ("You are here ●  Use the stairs", "In a fire, call 119")), bold, 28, INK)
    return cv.result()


def roomcard(w, h):
    cv = Canvas(w, h, ss=2, bg=CREAM)
    cv.rect(5, 5, w - 5, h - 5, outline=RED, width=4)
    lines_of(cv, w, w / 2, 52, 58, T(("프런트 0번", "외부 전화 9번"), ("Front desk 0", "outside line 9")), heavy, 40, INK, w - 32)
    return cv.result()


def clock_face(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("241A1E"))
    cv.text((w / 2, h / 2), "12:00", heavy(cv, 56), hexc("FF6A4A"), anchor="mm")
    return cv.result()


def extlabel(w, h):
    cv = Canvas(w, h, ss=2, bg=CREAM)
    lines_of(cv, w, w / 2, h / 2, 0, [T("소화기", "FIRE")], heavy, 38, RED, w - 16)
    return cv.result()


def plate(number):
    def draw(w, h):
        cv = Canvas(w, h, ss=3, bg=hexc("B89A58"))
        cv.rect(8, 8, w - 8, h - 8, outline=hexc("5E4A26"), width=5)
        cv.text((w / 2, h / 2 + 2), number, heavy(cv, 82), hexc("2E2418"), anchor="mm")
        return cv.result()
    return draw


def liftnum(w, h):
    cv = Canvas(w, h, ss=3, bg=hexc("1C1618"))
    cv.text((w / 2, h / 2), "3", heavy(cv, 108), hexc("FF7A4A"), anchor="mm")
    return cv.result()


def exit_sign(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2E8A56"))
    white = hexc("EEF4E6")
    cv.rect(8, 8, w - 8, h - 8, outline=white, width=5)
    # The running figure and the doorway.
    cv.rect(34, 40, 118, h - 40, outline=white, width=7)
    cv.dot(96, 66, 13, white)
    for pts in ([(92, 84), (74, 116)], [(74, 116), (100, 132), (96, 156)], [(74, 116), (58, 146), (40, 150)], [(88, 90), (112, 106)], [(86, 88), (62, 84), (50, 100)]):
        cv.line(pts, white, 10)
    cv.text((254, T(78, h / 2)), T("비상구", "EXIT"), heavy(cv, T(66, 86)), white, anchor="mm")
    if not english:
        cv.text((254, 146), "EXIT", bold(cv, 42), white, anchor="mm")
    return cv.result()


def lined(w, h):
    """A sheet torn from a notebook, half written on."""
    cv = Canvas(w, h, ss=2, bg=hexc("F4EFE0"))
    for i in range(12):
        cv.line([(0, 80 + i * 36), (w, 80 + i * 36)], hexc("A8C0D0"), 2, caps=False)
    cv.line([(46, 0), (46, h)], hexc("D89A94"), 2, caps=False)
    pen = hexc("2C3A6A")
    cv.text((62, 62), T("얘들아,", "My dears,"), hand(cv, 34), pen, anchor="lm")
    # The rest is handwriting seen from too far to read.
    rng = np.random.default_rng(17)
    for i, end in enumerate((340, 352, 318, 346, 190)):
        y, x = 108 + i * 36, 62
        while x < end:
            wide = float(rng.uniform(22, 52))
            pts = [(x + k * 4, y + float(rng.uniform(-6, 6))) for k in range(int(min(wide, end - x) // 4) + 1)]
            cv.line(pts, pen, 2.6)
            x += wide + 12
    return cv.result()


def deskcal(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6F1E2"))
    cv.rect(0, 0, w, 84, fill=RED)
    cv.text((w / 2, 44), T("12월", "DECEMBER"), heavy(cv, 48), CREAM, anchor="mm")
    cw = (w - 30) / 7
    for d in range(1, 32):
        k = d - 1 + 2  # 1 December 2026 is a Tuesday
        cv.text((15 + cw * (k % 7 + 0.5), 122 + 42 * (k // 7)), str(d), bold(cv, 24), RED if k % 7 == 0 or d == 25 else INK, anchor="mm")
    lines_of(cv, w, w / 2, h - 28, 0, [T("올 한 해 감사했습니다", "Thank you for this year")], bold, 28, NAVY)
    return cv.result()


def neon(w, h):
    """The sign outside, read from inside: backwards."""
    dark = hexc("241C30")
    cv = Canvas(w, h, ss=2, bg=dark)
    glow, tube = hexc("8E3A62"), hexc("FF8AB8")
    word = T("모 텔", "MOTEL")
    for spread, col in ((14, hexc("4E2846")), (8, glow), (3, tube)):
        for dx in (-spread, 0, spread):
            for dy in (-spread, 0, spread):
                cv.text((w / 2 + dx / 2, h / 2 + dy / 2), word, fit(cv, heavy, T(150, 140), word, w - 70), col, anchor="mm")
    cv.text((w / 2, h / 2), word, fit(cv, heavy, T(150, 140), word, w - 70), hexc("FFE0EC"), anchor="mm")
    cv.rect(14, 14, w - 14, h - 14, outline=hexc("6AD0D8"), width=8)
    return cv.result().transpose(Image.FLIP_LEFT_RIGHT)


def frontdesk(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("3C2E3A"))
    cv.rect(6, 6, w - 6, h - 6, outline=hexc("C9A45A"), width=4)
    lines_of(cv, w, w / 2, h / 2, 0, [T("프 런 트", "FRONT DESK")], heavy, 70, hexc("F3D27A"))
    return cv.result()


def keytags(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("B84A3A"))
    for i, n in enumerate(("301", "302", "303", "306", "201", "202", "203", "204")):
        x = i * w / 8
        cv.rect(x + 2, 2, x + w / 8 - 2, h - 2, outline=hexc("7E2C20"), width=3)
        cv.text((x + w / 16, h / 2), n, heavy(cv, 28), CREAM, anchor="mm")
    return cv.result()


def wardsign(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("35686E"))
    cv.rect(6, 6, w - 6, h - 6, outline=CREAM, width=3)
    cv.ellipse(62, h / 2, 40, 40, fill=CREAM)
    cv.ellipse(50, h / 2 - 8, 14, 14, fill=RED)
    cv.ellipse(74, h / 2 - 8, 14, 14, fill=RED)
    cv.poly([(37, h / 2 - 3), (87, h / 2 - 3), (62, h / 2 + 28)], fill=RED)
    lines_of(cv, w, 312, h / 2, 0, [T("심장내과 병동", "Heart ward")], heavy, 60, CREAM, w - 150)
    return cv.result()


def hospname(w, h):
    cv = Canvas(w, h, ss=3, bg=hexc("EDE8D8"))
    cv.rect(18, h / 2 - 7, 46, h / 2 + 7, fill=GREEN)
    cv.rect(25, h / 2 - 14, 39, h / 2 + 14, fill=GREEN)
    lines_of(cv, w, w / 2 + 22, h / 2, 0, [T("새봄병원", "Saebom Hospital")], heavy, 44, NAVY, w - 100)
    return cv.result()


def noticeboard(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("B8935E"))
    cv.rect(18, 18, 240, 302, fill=hexc("F6F1E2"), outline=INK, width=2)
    cv.rect(18, 18, 240, 66, fill=NAVY)
    lines_of(cv, w, 129, 42, 0, [T("면회 시간", "VISITING")], heavy, 30, CREAM, 200)
    lines_of(cv, w, 129, 104, 40, T(("평일 18시 ~ 20시", "주말 12시 ~ 20시", "밤에는 보호자 1명"), ("Weekdays 6 to 8 pm", "Weekends noon to 8 pm", "Nights: one carer")),
             bold, 24, INK, 202)
    for i in range(5):
        cv.line([(34, 222 + i * 15), (224 - (50 if i == 4 else 0), 222 + i * 15)], hexc("8A8480"), 2)
    cv.rect(262, 30, 492, 170, fill=hexc("F3D27A"), outline=INK, width=2)
    lines_of(cv, w, 377, 70, 42, T(("손을 씻어요", "감기 조심"), ("Wash your hands", "Mind your cold")), heavy, 32, INK, 208)
    cv.ellipse(377, 140, 20, 14, fill=hexc("6AA8C8"), outline=INK, width=2)
    cv.rect(262, 184, 492, 296, fill=hexc("DCE8E0"), outline=INK, width=2)
    lines_of(cv, w, 377, 214, 34, T(("낙상 주의", "침대 난간을", "올려 주세요"), ("Falls", "Please raise", "the bed rails")), bold, 27, GREEN, 208)
    for x, y in ((129, 14), (377, 26), (377, 180)):
        cv.ellipse(x, y + 4, 9, 9, fill=RED, outline=INK, width=2)
    return cv.result()


def school(w, h):
    cv = Canvas(w, h, ss=3, bg=hexc("2E3654"))
    lines_of(cv, w, w / 2, T(h / 2, 46), 0, [T("한울고", "Hanul HS")], heavy, T(92, 68), hexc("ECE8DC"), w - 30)
    if english:
        cv.line([(50, 92), (w - 50, 92)], hexc("ECE8DC"), 7)
    return cv.result()


def plate502(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EDE8D8"))
    cv.rect(5, 5, w - 5, h - 5, outline=NAVY, width=5)
    cv.text((w / 2, h / 2), "502", heavy(cv, 80), NAVY, anchor="mm")
    return cv.result()


def sanitiser(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EDE8D8"))
    cv.ellipse(w / 2, 90, 34, 46, fill=hexc("6AA8C8"))
    cv.poly([(w / 2 - 28, 66), (w / 2, 18), (w / 2 + 28, 66)], fill=hexc("6AA8C8"))
    lines_of(cv, w, w / 2, 176, 42, T(("손 소독제", "눌러 주세요"), ("HAND GEL", "Press here")), heavy, 32, NAVY, w - 20)
    return cv.result()


def vitals(w, h):
    cv = Canvas(w, h, ss=3, bg=hexc("14241E"))
    cv.text((w / 2, 42), "68", heavy(cv, 66), hexc("7CE08A"), anchor="mm")
    cv.text((w / 2, 98), "SpO2 97", bold(cv, 24), hexc("8AD0E0"), anchor="mm")
    return cv.result()


def wardcard(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6F1E2"))
    cv.rect(0, 0, w, 42, fill=hexc("35686E"))
    lines_of(cv, w, w / 2, 22, 0, [T("502호 1인실", "Room 502")], bold, 26, CREAM)
    lines_of(cv, w, w / 2, 78, 48, T(("절대 안정", "담당: 간호 2팀"), ("Complete rest", "Care: nurse team 2")), heavy, 34, INK, w - 30)
    return cv.result()


def hills(w, h):
    cv = Canvas(w, h, ss=3, bg=hexc("E4E6D8"))
    cv.ellipse(w * 0.7, h * 0.3, 17, 17, fill=hexc("E9C87A"))
    cv.ellipse(w * 0.24, h * 1.02, w * 0.56, h * 0.48, fill=hexc("9CB4A0"))
    cv.ellipse(w * 0.82, h * 1.08, w * 0.6, h * 0.44, fill=hexc("7E9C92"))
    cv.ellipse(w * 0.4, h * 1.2, w * 0.7, h * 0.4, fill=hexc("62807A"))
    cv.line([(w * 0.28, h * 0.72), (w * 0.28, h * 0.5)], hexc("5A4A40"), 4)
    cv.ellipse(w * 0.28, h * 0.43, 17, 21, fill=hexc("7A9A6E"))
    return cv.result()


def signs2_image(lang="ko"):
    global english
    english = lang == "en"
    draw = {"poster": poster, "flyer": flyer, "painting": painting, "rates": rates, "fireplan": fireplan, "roomcard": roomcard,
            "clock": clock_face, "extlabel": extlabel, "plate303": plate("303"), "plate304": plate("304"), "plate305": plate("305"),
            "plate3f": plate("3F"), "liftnum": liftnum, "exit": exit_sign, "lined": lined, "deskcal": deskcal, "neon": neon,
            "frontdesk": frontdesk, "keytags": keytags, "wardsign": wardsign, "hospname": hospname, "noticeboard": noticeboard,
            "school": school, "plate502": plate502, "sanitiser": sanitiser, "vitals": vitals, "wardcard": wardcard, "hills": hills}
    img = Image.new("RGB", atlas_story.SIZE2, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_story.SIGNS2.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    english = False
    return img


def signs2():
    os.makedirs(FETCHED, exist_ok=True)
    signs2_image("en").save(os.path.join(FETCHED, "T_St_Signs2_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(signs2_image(), "T_St_Signs2")


# ---------------------------------------------------------------- chapter 2: surfaces and views

def motel_wall(size=512):
    """The corridor's paper: faded stripes with a small gilt lozenge. Tiles both ways; one tile is 0.8 m."""
    cv = Canvas(size, size, ss=2, bg=hexc("C9AE96"))
    for k in range(8):
        x = k * 64
        cv.rect(x, 0, x + 26, size, fill=hexc("BE9C88"))
        cv.line([(x + 32, 0), (x + 32, size)], hexc("B89480"), 2, caps=False)
        for r in range(-1, 9):
            y = r * 64 + (32 if k % 2 else 0)
            cv.poly([(x + 45, y - 9), (x + 51, y), (x + 45, y + 9), (x + 39, y)], fill=hexc("D9C290"))
    return save(multiply(cv.result(), 1.0 - 0.12 * fbm(size, size, 61)), "T_St_MotelWall")


def carpet(size=512):
    """The corridor's runner, its pile worn flat. Tiles both ways; one tile is 0.9 m."""
    cv = Canvas(size, size, ss=2, bg=hexc("7A3E40"))
    s = size / 2
    for i in range(-1, 3):
        for j in range(-1, 3):
            x, y = i * s, j * s
            cv.poly([(x, y - 96), (x + 96, y), (x, y + 96), (x - 96, y)], fill=hexc("8E5248"))
            cv.poly([(x, y - 56), (x + 56, y), (x, y + 56), (x - 56, y)], fill=hexc("A87A52"))
            cv.ellipse(x, y, 22, 22, fill=hexc("5E3440"))
            x, y = x + s / 2, y + s / 2
            cv.ellipse(x, y, 30, 30, fill=hexc("4E5460"))
            cv.ellipse(x, y, 13, 13, fill=hexc("B89A70"))
    return save(multiply(cv.result(), 1.0 - 0.22 * fbm(size, size, 63)), "T_St_Carpet")


def satin(size=512):
    """The motel's quilt: loud pink satin with gold flowers and sheen. Tiles both ways."""
    cv = Canvas(size, size, ss=2, bg=hexc("B8466A"))
    for k in range(-4, 9):
        x = k * 128
        cv.line([(x, 0), (x + size, size)], hexc("C85A7C"), 30, caps=False)
        cv.line([(x + 38, 0), (x + 38 + size, size)], hexc("A83A60"), 6, caps=False)
    for i in range(-1, 3):
        for j in range(-1, 3):
            for dx, dy, r, col in ((0, 0, 1.0, "E3B44E"), (128, 128, 0.62, "E9D0A0")):
                x, y = i * 256 + 64 + dx, j * 256 + 64 + dy
                for p in range(6):
                    a = p * math.pi / 3 + dx
                    cv.ellipse(x + math.cos(a) * 30 * r, y + math.sin(a) * 30 * r, 27 * r, 15 * r, fill=hexc(col), outline=hexc("8E3050"), width=3, rot=a)
                cv.ellipse(x, y, 14 * r, 14 * r, fill=hexc("8E3050"))
    return save(cv.result(), "T_St_Satin")


def tracks(time, w=2048, h=1024):
    """Out of the motel's window: apartment blocks beyond the railway, in the afternoon, at dusk or at night."""
    rng = np.random.default_rng(71)
    cv = Canvas(w, h, ss=1, bg=hexc("1C2238"))
    sky = {"day": [(0, "9FBCD2"), (0.7, "D9DCD4"), (1, "F0DEC0")], "late": [(0, "5A6090"), (0.55, "C87A72"), (1, "F6B870")],
           "night": [(0, "151B30"), (0.7, "2A2C4C"), (1, "55425A")]}[time]
    gradient(cv, 0, 0, w, h * 0.66, [(t, hexc(c)) for t, c in sky])
    night = time == "night"
    far = {"day": ("A8B4BC", "C0BCB4"), "late": ("7A5A70", "8E6670"), "night": ("232A44", "343250")}[time]
    near = {"day": ("D8CCB4", "C4B8AC"), "late": ("A8706A", "B4806C"), "night": ("2E2E48", "403650")}[time]
    lit = {"day": 0.0, "late": 0.2, "night": 0.36}[time]
    x = 0
    while x < w:
        bw = float(rng.integers(120, 220))
        building(cv, x, bw, h * rng.uniform(0.3, 0.46), h * 0.66, mix(hexc(far[0]), hexc(far[1]), rng.random()), rng, lit, night, 34)
        x += bw + float(rng.integers(0, 60))
    for i, bx in enumerate((90, 560, 1180, 1690)):
        bw, top = 250, h * (0.2, 0.28, 0.14, 0.25)[i]
        wall = mix(hexc(near[0]), hexc(near[1]), rng.random())
        building(cv, bx, bw, top, h * 0.68, wall, rng, lit * 1.2, night, 38)
        cv.text((bx + bw - 34, top + 42), "10%d" % (i + 1), heavy(cv, 30), shade(wall, 0.55), anchor="mm")
    ground = {"day": "9A9084", "late": "7A5C58", "night": "26222E"}[time]
    cv.rect(0, h * 0.66, w, h, fill=hexc(ground))
    wallc = {"day": "B4AC9C", "late": "96706A", "night": "3A3440"}[time]
    cv.rect(0, h * 0.62, w, h * 0.665, fill=hexc(wallc), outline=INK, width=3)
    # The line: ballast, sleepers and four rails.
    cv.rect(0, h * 0.7, w, h * 0.9, fill=shade(hexc(ground), 0.82))
    for k in range(52):
        sx = k * 40
        for y0, y1 in ((0.715, 0.775), (0.82, 0.885)):
            cv.poly([(sx + 8, h * y0), (sx + 22, h * y0), (sx + 12, h * y1), (sx - 2, h * y1)], fill=shade(hexc(ground), 0.62))
    rail = hexc({"day": "D8D4C8", "late": "F2B480", "night": "8A8AA8"}[time])
    for y in (0.728, 0.762, 0.834, 0.872):
        cv.line([(0, h * y), (w, h * y)], rail, 7, caps=False)
    pole = hexc({"day": "5A5854", "late": "3A2A34", "night": "14121C"}[time])
    for px in (250, 900, 1550):
        cv.line([(px, h * 0.9), (px, h * 0.3)], pole, 12)
        cv.line([(px, h * 0.34), (px + 110, h * 0.34)], pole, 8)
        if time != "day":
            cv.ellipse(px + 110, h * 0.352, 16, 9, fill=hexc("FFE0A0"))
            cv.ellipse(px, h * 0.6, 9, 9, fill=hexc("E8453A"))
    for y in (0.34, 0.39):
        cv.line([(0, h * y), (w, h * (y + 0.012))], pole, 3, caps=False)
    # A fence on this side.
    cv.line([(0, h * 0.93), (w, h * 0.93)], pole, 7, caps=False)
    for k in range(70):
        cv.line([(k * 30, h * 0.91), (k * 30, h)], pole, 5, caps=False)
    return save(cv.result().resize((w // 2, h // 2), Image.LANCZOS), "T_St_Tracks_" + time.capitalize())


def train(w=2048, h=256):
    """A commuter train at night, lit, to be slid past the window."""
    rng = np.random.default_rng(73)
    cv = Canvas(w, h, ss=2, bg=hexc("2A2C3C"))
    cw = w / 4
    for c in range(4):
        x = c * cw
        cv.rect(x + 6, 14, x + cw - 6, h - 40, fill=hexc("6E7488"), outline=INK, width=5)
        cv.rect(x + 6, h - 92, x + cw - 6, h - 68, fill=hexc("3C7A56"))
        for k in range(5):
            wx = x + 30 + k * 96
            door = k in (1, 3)
            cv.rect(wx, 46, wx + (56 if door else 78), h - 58 if door else 138, fill=hexc("F6DC92"), outline=INK, width=4)
            if door:
                cv.line([(wx + 28, 46), (wx + 28, h - 58)], INK, 4, caps=False)
            if rng.random() < 0.65:
                px = wx + float(rng.uniform(18, 40))
                cv.ellipse(px, 98, 12, 14, fill=hexc("4A3A44"))
                cv.poly([(px - 20, 138), (px - 15, 112), (px + 15, 112), (px + 20, 138)], fill=hexc("4A3A44"))
        cv.rect(x + 40, h - 40, x + cw - 40, h - 22, fill=hexc("16141C"))
        for k in (90, 150, cw - 150, cw - 90):
            cv.ellipse(x + k, h - 24, 22, 22, fill=hexc("121018"))
    return save(cv.result().resize((w // 2, h // 2), Image.LANCZOS), "T_St_Train")


def monitor(w=1024, h=256):
    """The heart trace: four equal beats across, so that it can scroll for ever."""
    cv = Canvas(w, h, ss=3, bg=hexc("14241E"))
    for k in range(32):
        cv.line([(k * 32, 0), (k * 32, h)], hexc("1F3A2E"), 1.6, caps=False)
    for k in range(8):
        cv.line([(0, k * 32 + 16), (w, k * 32 + 16)], hexc("1F3A2E"), 1.6, caps=False)
    pts = []
    for b in range(4):
        x, base = b * 256, 160
        pts += [(x + dx, base + dy) for dx, dy in ((0, 0), (48, 0), (62, -14), (76, -20), (90, -12), (100, 0), (122, 0), (130, 16), (142, -122), (154, 46),
                                                     (164, 0), (188, -2), (204, -24), (218, -34), (232, -24), (246, 0))]
    pts.append((w, 160))
    cv.line(pts, hexc("2E6A44"), 16)
    cv.line(pts, hexc("8AF09A"), 7)
    return save(cv.result(), "T_St_Monitor")


def snow(w=512, h=512):
    """A winter night out of the hospital's windows: roofs under snow, a lamp, flakes."""
    rng = np.random.default_rng(79)
    cv = Canvas(w, h, ss=2, bg=hexc("232C48"))
    gradient(cv, 0, 0, w, h, [(0, hexc("1C2440")), (0.6, hexc("39425F")), (1, hexc("5E5A70"))])
    x = 0
    while x < w:
        bw = float(rng.integers(70, 130))
        top = h * rng.uniform(0.5, 0.68)
        building(cv, x, bw, top, h, mix(hexc("2A3048"), hexc("3A3A54"), rng.random()), rng, 0.16, True, 34)
        cv.rect(x - 2, top - 8, x + bw + 2, top + 3, fill=hexc("C4CCDA"))
        x += bw
    cv.ellipse(w * 0.3, h * 0.4, 66, 66, fill=hexc("555574"))
    cv.ellipse(w * 0.3, h * 0.4, 36, 36, fill=hexc("8E8490"))
    cv.line([(w * 0.3, h), (w * 0.3, h * 0.41)], hexc("16141C"), 8)
    cv.ellipse(w * 0.3, h * 0.4, 14, 11, fill=hexc("FFE9B8"))
    for k in range(240):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = float(rng.uniform(1.2, 3.4))
        cv.dot(x, y, r, hexc("E4E8F0") if r > 2.2 else hexc("AAB4C8"))
    return save(cv.result(), "T_St_SnowNight")


def motel_street(w=512, h=512):
    """Outside the lobby's glass door at night: the lane, the wet pavement in pink and blue."""
    rng = np.random.default_rng(83)
    cv = Canvas(w, h, ss=2, bg=hexc("1A2036"))
    gradient(cv, 0, 0, w, h * 0.7, [(0, hexc("141A2E")), (1, hexc("4A3652"))])
    building(cv, -20, 230, h * 0.18, h * 0.74, hexc("2E2E48"), rng, 0.2, True, 46)
    building(cv, 270, 260, h * 0.28, h * 0.74, hexc("3C3048"), rng, 0.3, True, 46)
    cv.rect(0, h * 0.74, w, h, fill=hexc("2C2634"))
    for x, col in ((110, "B8507A"), (360, "4A8AA8"), (250, "8A7258")):
        for k in range(9):
            y = h * 0.76 + k * 13
            cv.line([(x - 50 + k * 3, y), (x + 50 - k * 2, y)], hexc(col), 5)
    cv.rect(40, h * 0.5, 150, h * 0.56, fill=hexc("E0863A"), outline=INK, width=3)
    cv.rect(330, h * 0.55, 470, h * 0.6, fill=hexc("4CA05A"), outline=INK, width=3)
    for k in range(70):
        x, y = rng.uniform(0, w), rng.uniform(0, h * 0.8)
        cv.dot(x, y, float(rng.uniform(1, 2.4)), hexc("C4CCDA"))
    return save(cv.result(), "T_St_MotelStreet")


WORK = {"signs2": signs2, "citymorning": lambda: city(morning=True), "citydusk": city_dusk, "roaddusk": road_dusk, "motelwall": motel_wall, "carpet": carpet, "satin": satin,
        "tracks_day": lambda: tracks("day"), "tracks_late": lambda: tracks("late"), "tracks_night": lambda: tracks("night"),
        "train": train, "monitor": monitor, "snow": snow, "motelstreet": motel_street,
        "signs": signs, "news": news, "city": city, "road": road, "roadmorning": lambda: road(morning=True), "alley_day": lambda: alley(False), "alley_night": lambda: alley(True), "yard": yard, "yardnight": yardnight,
        "skies": skies, "tiles": tiles, "wallpaper": wallpaper, "seat": seat, "quilt": quilt, "phone": phone}


def run(name):
    return WORK[name]()


if __name__ == "__main__":
    names = sys.argv[1:] or list(WORK)
    with Pool(min(6, os.cpu_count() or 2)) as pool:
        print("wrote", ", ".join(pool.imap_unordered(run, names)))
