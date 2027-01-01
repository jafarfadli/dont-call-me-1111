"""Textures of chapter 4's call floor: its printed atlas in both languages, the carpet tiles, and the restaurant across
the road as it is seen from the fourth floor, at dusk and late at night (no words in the view: its sign is in the atlas).

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_floor.py [name ...]

All names are fictional; 112, 119 and 1332 are real.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_floor  # noqa: E402
import tex_story as ts  # noqa: E402
from tex_story import CREAM, GREEN, NAVY, RED, T, aged, bold, gradient, hand, heavy, save  # noqa: E402
from texlib import INK, Canvas, hexc, ink_stroke, mix, shade  # noqa: E402

PEN = hexc("22242C")
REDPEN = hexc("C0302A")
PAPER = hexc("F4EEDC")


def one(cv, w, x, y, ko, en, size, colour, width=None, font=heavy, anchor="mm"):
    """One line in the atlas's language, shrunk to fit."""
    t = T(ko, en)
    cv.text((x, y), t, ts.fit(cv, font, size, t, width or w - 20), colour, anchor=anchor)


# ---------------------------------------------------------------- the atlas

def board(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F5F4EE"))
    rng = np.random.default_rng(401)
    # Ghosts of what was wiped off yesterday.
    for k in range(40):
        x, y = rng.uniform(60, w - 260), rng.uniform(60, h - 60)
        ink_stroke(cv, [(x, y), (x + rng.uniform(60, 200), y + rng.uniform(-12, 12))], hexc("E2E3E0"), rng.uniform(5, 14), rng, 3.0)
    blue = hexc("23407A")
    head = T("오늘", "Today")
    cv.text((w / 2, 76), head, hand(cv, 120), PEN, anchor="mm")
    half = cv.text_width(head, hand(cv, 120)) / 2
    ink_stroke(cv, [(w / 2 - half - 10, 142), (w / 2 + half + 10, 134)], REDPEN, 8, rng, 2.0)
    cols = (60, 300, 760, 1270)                                   # time, name, ask, booth
    for x, (ko, en) in zip(cols, (("시간", "Time"), ("이름", "Name"), ("금액", "Ask"), ("자리", "Booth"))):
        cv.text((x, 192), T(ko, en), hand(cv, 56), blue, anchor="lm")
    ink_stroke(cv, [(40, 232), (w - 40, 230)], PEN, 5, rng, 2.0)
    for x in (270, 730, 1240):
        ink_stroke(cv, [(x, 170), (x + 4, 770)], PEN, 3.5, rng, 2.0)
    rows = [("17:20", T("김*정", "Kim J."), "₩8,000,000", "5"), ("17:45", T("오*민", "Oh M."), "-", "2"),
            ("18:00", T("305호", "Room 305"), T("보고", "report"), "6"), ("18:40", T("백상호", "BAEK SANGHO"), "₩30,000,000", "6"),
            ("20:30", T("신", "SHIN"), "₩5,000,000", "6")]
    for i, (time, who, ask, booth) in enumerate(rows):
        y = 292 + i * 104
        cv.text((cols[0], y), time, hand(cv, 68), PEN, anchor="lm")
        cv.text((cols[1], y), who, ts.fit(cv, hand, 72, who, 410), PEN, anchor="lm")
        cv.text((cols[2], y), ask, ts.fit(cv, hand, 70, ask, 330 if i == 3 else 440), PEN, anchor="lm")
        cv.text((cols[3] + 60, y), booth, hand(cv, 74), PEN, anchor="mm")
        ink_stroke(cv, [(40, y + 52), (w - 40, y + 50)], hexc("9A9CA4"), 2.5, rng, 2.0)
        if i == 0:       # done: a big red tick
            ink_stroke(cv, [(1400, y - 6), (1432, y + 30), (1500, y - 44)], REDPEN, 13, rng, 2.0)
        if i == 1:       # gave up on this one
            ink_stroke(cv, [(50, y + 4), (w - 60, y - 6)], REDPEN, 10, rng, 3.0)
        if i == 3:
            cv.text((1112, y), T("(현금)", "(cash)"), hand(cv, 46), REDPEN, anchor="lm")
        if i == 4:       # circled twice
            for k, (rx, ry) in enumerate(((735, 50), (752, 60))):
                pts = [(w / 2 - 20 + rx * math.cos(a / 40 * 2 * math.pi + k), y + ry * math.sin(a / 40 * 2 * math.pi + k)) for a in range(43)]
                ink_stroke(cv, pts, REDPEN, 7, rng, 3.0, taper=False)
    total = T("목표 43,000,000", "Goal 43,000,000")
    cv.text((w / 2 - 60, h - 62), total, hand(cv, 92), PEN, anchor="mm")
    # A little smiling sun beside the sum.
    sx, sy = w / 2 + cv.text_width(total, hand(cv, 92)) / 2 + 40, h - 66
    orange = hexc("D8761E")
    ring = [(sx + 34 * math.cos(a / 30 * 2 * math.pi), sy + 34 * math.sin(a / 30 * 2 * math.pi)) for a in range(32)]
    ink_stroke(cv, ring, orange, 6, rng, 1.0, taper=False)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        ink_stroke(cv, [(sx + 44 * math.cos(a), sy + 44 * math.sin(a)), (sx + 62 * math.cos(a), sy + 62 * math.sin(a))], orange, 6, rng, 0.5)
    for s in (-1, 1):
        cv.dot(sx + s * 12, sy - 8, 5, PEN)
    ink_stroke(cv, [(sx - 16, sy + 8), (sx, sy + 20), (sx + 16, sy + 8)], PEN, 5, rng, 0.5)
    return cv.result()


def script(ko, en, colour, lines, note, seed):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=PAPER)
        cv.rect(0, 0, w, 66, fill=colour)
        one(cv, w, w / 2, 34, ko, en, 44, CREAM)
        y = 92
        for i, (lko, len_) in enumerate(lines):
            one(cv, w, 14, y, "%d. %s" % (i + 1, lko), "%d. %s" % (i + 1, len_), 19, INK, w - 24, bold, "lm")
            cv.line([(30, y + 22), (w - 30 - (i * 37) % 60, y + 22)], hexc("B0A894"), 3, caps=False)
            cv.line([(30, y + 34), (w - 70 - (i * 53) % 80, y + 34)], hexc("B0A894"), 3, caps=False)
            if i == 1:
                cv.line([(20, y + 12), (w - 36, y + 10)], REDPEN, 2.5)
            y += 50
        cv.text((w / 2, h - 18), T(*note), ts.fit(cv, hand, 28, T(*note), w - 28), REDPEN, anchor="mm")
        return aged(cv.result(), seed, 0.08)
    return draw


PROS = (("사건에 연루됐다고 한다", "Say their name is on a case"), ("절대 끊지 못하게", "Never let them hang up"), ("혼자 있게 한다", "Get them on their own"),
        ("녹음 중이라고 한다", "Say the call is recorded"), ("안전 계좌를 부른다", "Read out the safe account"))
CARD = (("카드 배송이라고 한다", "Say a card is on its way"), ("신청 안 했다면: 도용", "Never ordered it? Stolen name"), ("신고 번호를 알려 준다", "Give them our number"),
        ("팀장에게 넘긴다", "Pass them up the line"), ("앱을 깔게 한다", "Have them install the app"))
BANK = (("낮은 금리를 말한다", "Offer a low rate"), ("오늘까지라고 한다", "It ends today"), ("기존 대출부터 상환", "Old loan must be paid first"),
        ("직원이 방문한다", "A clerk will call round"), ("영수증은 나중에", "The receipt comes later"))
CHILD = (("엄마, 나 폰 고장", "Mum, my phone broke"), ("통화는 안 돼", "Cannot talk, text only"), ("지금 결제해야 해", "I have to pay right now"),
         ("신분증 사진 요청", "Ask for a photo of ID"), ("아빠한텐 비밀", "Do not tell Dad"))


def chaplate(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2A2630"))
    cv.rect(8, 8, w - 8, h - 8, outline=hexc("D8B25A"), width=5)
    one(cv, w, w / 2, h / 2 + 2, "차승현 검사", "Prosecutor Cha Seunghyun", 66, hexc("F0D690"), w - 44)
    return cv.result()


def slogan(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6EED8"))
    cv.rect(16, 16, w - 16, h - 16, outline=hexc("4E8A80"), width=8)
    # A sun over two hills, the way such posters go.
    cv.ellipse(w / 2, 104, 52, 52, fill=hexc("E9B448"), outline=INK, width=4)
    for k in range(9):
        a = math.pi + k * math.pi / 8
        cv.line([(w / 2 + 66 * math.cos(a), 104 + 66 * math.sin(a)), (w / 2 + 88 * math.cos(a), 104 + 88 * math.sin(a))], hexc("E9B448"), 8)
    for s in (-1, 1):
        cv.dot(w / 2 + s * 17, 92, 6, INK)
    cv.line([(w / 2 - 24, 114), (w / 2, 130), (w / 2 + 24, 114)], INK, 5)
    one(cv, w, w / 2, 210, "오늘도 친절하게", "Kindness,", 64, INK, w - 60)
    one(cv, w, w / 2, 280, "웃는 목소리, 좋은 하루", "every day", T(34, 60), INK if ts.english else hexc("3F6874"), w - 60, T(bold, heavy))
    one(cv, w, w / 2, 340, "새빛상사", "Saebit Trading", 24, hexc("6A6258"), font=bold)
    return aged(cv.result(), 402, 0.08)


def certificate(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6EFD6"))
    gold = hexc("B98A34")
    cv.rect(10, 10, w - 10, h - 10, outline=gold, width=12)
    cv.rect(28, 28, w - 28, h - 28, outline=gold, width=3)
    one(cv, w, w / 2, 70, "표창장", "AWARD", 52, INK)
    one(cv, w, w / 2, 132, "친절", "Kindness", 64, REDPEN)
    one(cv, w, w / 2, 190, "위 사람은 늘 친절하였기에", "To a team leader who was", 24, INK, w - 80, bold)
    one(cv, w, w / 2, 222, "이 상장을 드립니다", "always kind on the line", 24, INK, w - 80, bold)
    one(cv, w, w / 2 - 40, 270, "2026년 상반기, 새빛상사", "Saebit Trading, 2026", 22, INK, w - 140, bold)
    cv.ellipse(w - 80, 262, 32, 32, fill=hexc("C8382C"))
    cv.ellipse(w - 80, 262, 23, 23, outline=hexc("F6EFD6"), width=3)
    return cv.result()


def callcard(w, h):
    cv = Canvas(w, h, ss=2, bg=PAPER)
    cv.rect(0, 0, w, 74, fill=NAVY)
    one(cv, w, w / 2, 38, "첫 통화 카드", "FIRST CALL CARD", 36, CREAM)
    for i, (ko, en) in enumerate((("안녕하세요, 고객님", "Good evening, sir or madam"), ("택배 카드 때문에요", "I am calling about a card"), ("본인이 신청하셨나요?", "Did you order it yourself?"),
                                  ("놀라지 마시고요", "Please do not be alarmed"), ("제가 도와드릴게요", "Let me help you"), ("끊지 말고 계세요", "Stay on the line"))):
        one(cv, w, w / 2, 118 + i * 46, ko, en, 27, INK, w - 30, bold)
        cv.line([(36, 140 + i * 46), (w - 36, 140 + i * 46)], hexc("C8BEA4"), 2, caps=False)
    cv.rect(30, h - 66, w - 30, h - 18, outline=REDPEN, width=4)
    cv.text((w / 2, h - 42), T("웃으면서 말하기", "Smile as you speak"), hand(cv, 32), REDPEN, anchor="mm")
    return cv.result()


def lease(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F6F1E2"))
    one(cv, w, w / 2, 50, "임대차 계약서", "Lease", 46, INK)
    cv.line([(40, 84), (w - 40, 84)], INK, 3, caps=False)
    for i, (ko, en) in enumerate((("소재지: 한일빌딩 4층", "Property: Hanil Building, 4F"), ("임차인: 한도윤", "Tenant: Han Doyun"),
                                  ("보증금: 5,000,000원", "Deposit: 5,000,000 won"), ("월세: 1,200,000원", "Rent: 1,200,000 won a month"), ("계약일: 2026.11.03", "Signed on: 3 November 2026"))):
        one(cv, w, 30, 118 + i * 38, ko, en, 22, INK, w - 60, bold, "lm")
    for k in range(6):
        cv.line([(30, 322 + k * 17), (w - 30 - (k * 47) % 90, 322 + k * 17)], hexc("8A8478"), 4, caps=False)
    one(cv, w, 30, 452, "임차인 (서명)", "Tenant (signature)", 24, INK, 190, bold, "lm")
    cv.line([(30, 492), (210, 492)], INK, 2, caps=False)
    rng = np.random.default_rng(403)
    ink_stroke(cv, [(48, 484), (70, 466), (84, 488), (100, 470), (130, 482), (170, 472)], hexc("24366A"), 4, rng, 2.0)
    seal = hexc("C23428")
    cv.ellipse(w - 84, 466, 48, 48, outline=seal, width=7)
    one(cv, w, w - 84, 452, "한일", "HAN", 27, seal, 70)
    one(cv, w, w - 84, 482, "빌딩", "IL", 27, seal, 70)
    return aged(cv.result(), 404, 0.07)


def namelist(w, h):
    cv = Canvas(w, h, ss=2, bg=PAPER)
    one(cv, w, w / 2, 38, "오늘 밤 명단", "Tonight's list", 38, INK)
    cv.line([(20, 68), (w - 20, 68)], INK, 3, caps=False)
    rng = np.random.default_rng(405)
    names = (("김*정", "Kim J."), ("오*민", "Oh M."), ("백상호", "Baek Sangho"), ("신*자", "Shin J."), ("문*호", "Moon H."), ("배*연", "Bae Y."),
             ("권*수", "Kwon S."), ("남*희", "Nam H."), ("류*진", "Ryu J."))
    for i, (ko, en) in enumerate(names):
        y = 96 + i * 38
        one(cv, w, 24, y, ko, en, 30, PEN, 180, hand, "lm")
        cv.text((w - 26, y), ("17:20", "17:45", "18:40", "20:30", "20:50", "21:10", "21:30", "21:45", "22:00")[i], hand(cv, 26), PEN, anchor="rm")
        cv.line([(20, y + 19), (w - 20, y + 19)], hexc("B8B0A0"), 2, caps=False)
        if i in (0, 1, 4):
            ink_stroke(cv, [(20, y), (210, y - 3)], REDPEN, 3, rng, 1.5)
    return cv.result()


def plate(n):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc("EFE6CC"))
        cv.rect(7, 7, w - 7, h - 7, outline=INK, width=5)
        cv.text((w / 2, h / 2 + 2), str(n), heavy(cv, 86), INK, anchor="mm")
        return cv.result()
    return draw


def floor4(w, h):
    cv = Canvas(w, h, ss=2, bg=NAVY)
    cv.text((w / 2, h / 2 + 1), "4F", heavy(cv, 36), CREAM, anchor="mm")
    return cv.result()


def tag(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E9C034"))
    cv.ellipse(w / 2, 14, 7, 7, fill=INK)
    one(cv, w, w / 2, 42, "원본", "MASTER", 22, INK, w - 6)
    return cv.result()


def exit_sign(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2E8A56"))
    one(cv, w, 124, h / 2, "비상구", "EXIT", 42, hexc("F2FAF0"), 108)
    # The running figure.
    cv.dot(36, 24, 9, CREAM)
    for a, b in (((36, 34), (28, 58)), ((28, 58), (46, 70)), ((46, 70), (44, 86)), ((28, 58), (10, 80)), ((34, 40), (54, 48)), ((34, 40), (16, 46))):
        cv.line([a, b], CREAM, 9)
    return cv.result()


def emblem(cv, x, y, r):
    """The made-up emblem of a made-up prosecutors' office: a balance in a ring of leaves."""
    gold, navy = hexc("D8B25A"), hexc("1E2A4A")
    cv.ellipse(x, y, r, r, fill=navy, outline=gold, width=r * 0.09)
    for k in range(22):
        a = math.pi * 0.5 + (k + 1) * math.pi * 2 / 23
        cv.ellipse(x + r * 0.76 * math.cos(a), y + r * 0.76 * math.sin(a), r * 0.13, r * 0.06, fill=gold, rot=a + 1.9)
    cv.line([(x, y - r * 0.5), (x, y + r * 0.46)], gold, r * 0.08)
    cv.line([(x - r * 0.44, y - r * 0.32), (x + r * 0.44, y - r * 0.32)], gold, r * 0.07)
    cv.line([(x - r * 0.22, y + r * 0.46), (x + r * 0.22, y + r * 0.46)], gold, r * 0.1)
    for s in (-1, 1):
        cx = x + s * r * 0.44
        cv.line([(cx - r * 0.18, y + r * 0.04), (cx, y - r * 0.32), (cx + r * 0.18, y + r * 0.04)], gold, r * 0.03)
        cv.poly([(cx - r * 0.2, y + r * 0.04), (cx + r * 0.2, y + r * 0.04), (cx, y + r * 0.18)], fill=gold)


def backdrop(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("6A5240"))
    # Wood panelling behind, a navy curtain drawn to each side.
    for k in range(8):
        x = k * w / 8
        cv.rect(x + 4, 0, x + w / 8 - 4, h * 0.8, fill=hexc("7A5C44") if k % 2 else hexc("72563F"))
        cv.rect(x + 16, h * 0.08, x + w / 8 - 16, h * 0.72, outline=hexc("5A4232"), width=4)
    cv.rect(0, h * 0.8, w, h, fill=hexc("4A3830"))
    for s, x0 in ((1, 0), (-1, w)):
        for k in range(5):
            a, b = x0 + s * k * 27, x0 + s * (k + 1) * 27
            cv.poly([(a, 0), (b, 0), (b + s * 8, h), (a + s * 8, h)], fill=hexc("24345C") if k % 2 else hexc("2E4270"))
            cv.line([(b, 0), (b + s * 8, h)], hexc("182442"), 4, caps=False)
    emblem(cv, w / 2, h * 0.25, 92)
    cv.rect(w / 2 - 190, h * 0.43, w / 2 + 190, h * 0.57, fill=hexc("1E2A4A"), outline=hexc("D8B25A"), width=4)
    one(cv, w, w / 2, h * 0.478, "한빛지방검찰청", "HANBIT PROSECUTORS", 44, hexc("F0D690"), 350)
    one(cv, w, w / 2, h * 0.538, "첨단범죄수사부", "Financial Crimes Division", 22, CREAM, 340, bold)
    return aged(cv.result(), 406, 0.06)


def screen(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("141A22"))
    cv.rect(0, 0, w, 40, fill=hexc("2A3444"))
    one(cv, w, 14, 21, "음성 편집", "Voice editor", 22, CREAM, 300, bold, "lm")
    for i, c in enumerate(("D2553E", "E3B23C", "5AA86A")):
        cv.dot(w - 70 + i * 24, 20, 7, hexc(c))
    # The list of files down the side.
    cv.rect(0, 40, 170, h, fill=hexc("1E2632"))
    files = ("han_doyun.wav", "han_siwoo.wav", "mum_01.wav", "greet_a.wav", "cry_02.wav", "office_bg.wav", "ring.wav")
    for i, f in enumerate(files):
        if i < 2:
            cv.rect(6, 52 + i * 42, 164, 86 + i * 42, fill=hexc("3E5A7A"))
        cv.text((16, 69 + i * 42), f, bold(cv, 17), CREAM if i < 2 else hexc("8FA0B4"), anchor="lm")
    rng = np.random.default_rng(407)
    for k, (name, col, long) in enumerate((("HAN DOYUN  41:07", "F0B04A", 1.0), ("HAN SIWOO  03:12", "6CC8B0", 0.62))):
        top = 58 + k * 166
        cv.rect(184, top, w - 12, top + 150, fill=hexc("0E141C"), outline=hexc("3A4A5C"), width=3)
        cv.text((196, top + 24), name, heavy(cv, 30), hexc(col), anchor="lm")
        mid = top + 95
        n = int((w - 220) * long / 5)
        for j in range(n):
            a = 4 + 44 * abs(math.sin(j * 0.23 + k)) * rng.uniform(0.25, 1.0)
            cv.line([(198 + j * 5, mid - a), (198 + j * 5, mid + a)], hexc(col), 3, caps=False)
        cv.line([(198, mid), (w - 26, mid)], hexc(col), 1.5, caps=False)
    cv.line([(420, 50), (420, h - 16)], hexc("F2503C"), 3, caps=False)
    return cv.result()


def newspaper(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("D9CFB4"))
    one(cv, w, w / 2, 40, "서울일보", "SEOUL DAILY", 52, INK)
    cv.line([(12, 74), (w - 12, 74)], INK, 5, caps=False)
    one(cv, w, w / 2, 104, "올겨울 첫눈, 퇴근길 혼잡", "First snow snarls the evening rush", 32, INK, w - 30)
    cv.rect(20, 134, 320, 330, fill=hexc("8E9294"), outline=INK, width=3)
    for k in range(6):
        cv.rect(40 + k * 46, 250 - (k % 3) * 34, 72 + k * 46, 326, fill=hexc("5E6266"))
    rng = np.random.default_rng(408)
    for col, x0, y0 in ((0, 340, 138), (1, 20, 348), (2, 184, 348), (3, 348, 348)):
        y = y0
        end = 330 if col == 0 else h - 20
        while y < end:
            cv.line([(x0, y), (x0 + 146 - rng.uniform(0, 30), y)], hexc("7E786A"), 5, caps=False)
            y += 13
    return aged(cv.result(), 409, 0.16)


def stickies(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2DA6A"))
    cw = w / 3
    for i, (col, ko, en) in enumerate((("F2DA6A", "웃기!", "Smile!"), ("EFA9B8", "끊지 마", "Keep them on"), ("A9D6C8", "7시 정산", "Count at 7"))):
        cv.rect(i * cw, 0, (i + 1) * cw, h, fill=hexc(col))
        one(cv, w, i * cw + cw / 2, h / 2, ko, en, 30, INK, cw - 12, hand)
    return cv.result()


def pasta(night):
    def draw(w, h):
        bg, fg = (hexc("1A221E"), hexc("56625A")) if night else (hexc("2F5A42"), hexc("FBF0CC"))
        cv = Canvas(w, h, ss=2, bg=bg)
        cv.rect(3, 3, w - 3, h - 3, outline=fg, width=3)
        one(cv, w, w / 2, h / 2 + 1, "파스타 모아", "Pasta Moa", 40, fg, w - 24)
        return cv.result()
    return draw


def filetab(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F1E2B4"))
    one(cv, w, w / 2, h / 2 + 2, "한도윤", "HAN DOYUN", 46, INK)
    return cv.result()


def spines(w, h):
    cv = Canvas(w, h, ss=2, bg=PAPER)
    cv.rect(4, 4, w - 4, h - 4, outline=INK, width=3)
    one(cv, w, w / 2, h / 2 + 1, "2026 고객 자료", "2026 CLIENTS", 36, INK)
    return cv.result()


def noodle(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("C8382C"))
    cv.rect(0, 0, w, 16, fill=hexc("E9B448"))
    cv.rect(0, h - 16, w, h, fill=hexc("E9B448"))
    one(cv, w, w / 2, 56, "얼큰라면", "HOT NOODLES", 52, CREAM)
    one(cv, w, w / 2, 98, "큰 컵", "Big cup", 26, hexc("F9E7A0"), font=bold)
    return cv.result()


def videoplate(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2A2630"))
    cv.rect(8, 8, w - 8, h - 8, outline=hexc("D8B25A"), width=5)
    emblem(cv, 66, h / 2, 42)
    one(cv, w, w / 2 + 52, h / 2 + 2, "검사 차승현", "PROSECUTOR", 66, hexc("F0D690"), w - 160)
    return cv.result()


def phone(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("24344A"))
    cv.text((w / 2, 40), "18:21", heavy(cv, 28), CREAM, anchor="mm")
    for i in range(3):
        cv.rect(8, 70 + i * 28, w - 8, 92 + i * 28, fill=hexc("D8D2C0"))
    return cv.result()


def kindness_small(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EFE6CC"))
    one(cv, w, w / 2, h / 2, "끊기 전까지 친절하게", "Kind until they hang up", 28, INK, font=bold)
    return cv.result()


def signs_image(lang="ko"):
    ts.english = lang == "en"
    draw = {"board": board, "chaplate": chaplate, "slogan": slogan, "certificate": certificate, "callcard": callcard, "lease": lease,
            "namelist": namelist, "floor4": floor4, "tag": tag, "exit": exit_sign, "backdrop": backdrop, "screen": screen,
            "newspaper": newspaper, "stickies": stickies, "pasta": pasta(False), "pasta_night": pasta(True), "filetab": filetab,
            "spines": spines, "noodle": noodle, "videoplate": videoplate, "phone": phone, "kindness_small": kindness_small,
            "script_pros": script("검사", "Prosecutor", NAVY, PROS, ("목소리 낮게", "Keep your voice low"), 410),
            "script_card": script("카드 배송", "Card delivery", hexc("3F6874"), CARD, ("밝게, 배송 기사처럼", "Bright, like a courier"), 411),
            "script_bank": script("은행", "Bank", GREEN, BANK, ("서두르게!", "Rush them!"), 412),
            "script_child": script("자녀", "Son or daughter", hexc("A0522E"), CHILD, ("짧게, 급하게", "Short and urgent"), 413)}
    draw.update({"plate%d" % n: plate(n) for n in range(1, 7)})
    img = Image.new("RGB", atlas_floor.SIZE, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_floor.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    ts.english = False
    return img


def signs():
    os.makedirs(ts.FETCHED, exist_ok=True)
    signs_image("en").save(os.path.join(ts.FETCHED, "T_St_FlrSigns_en.jpg"), quality=88, subsampling=0, optimize=True)
    return save(signs_image(), "T_St_FlrSigns")


# ---------------------------------------------------------------- the carpet (tiles both ways: four tiles of half a metre)

def carpet(size=512):
    rng = np.random.default_rng(421)
    cv = Canvas(size, size, ss=2, bg=hexc("706558"))
    h = size / 2
    for r in range(2):
        for c in range(2):
            base = shade(hexc("766B5E" if (r + c) % 2 else "6E6458"), 1.0)
            cv.rect(c * h, r * h, (c + 1) * h, (r + 1) * h, fill=base)
            # The pile runs across in one tile and down in the next.
            for k in range(700):
                x, y = c * h + rng.uniform(3, h - 12), r * h + rng.uniform(3, h - 12)
                d = (rng.uniform(4, 9), 0) if (r + c) % 2 else (0, rng.uniform(4, 9))
                cv.line([(x, y), (x + d[0], y + d[1])], shade(base, rng.uniform(0.82, 1.16)), 2, caps=False)
    for p in (0, h, size):
        cv.line([(p, 0), (p, size)], hexc("564C42"), 2.5, caps=False)
        cv.line([(0, p), (size, p)], hexc("564C42"), 2.5, caps=False)
    return save(cv.result(), "T_St_FlrCarpet")


# ---------------------------------------------------------------- the view across the road
# A plane 4.8 x 3.6 m at 320 px a metre: x = (world y + 3.7) * 320, row = (3.0 - z) * 320. Through the torn hole only
# x 590..950, rows 655..940 are seen, so the restaurant stands there; the sign's card goes at (768, 710).

def view(night):
    w, h = 1536, 1152
    rng = np.random.default_rng(431)
    cv = Canvas(w, h, ss=2, bg=hexc("283048"))

    def c(day, dark):
        return hexc(dark if night else day)
    if night:
        gradient(cv, 0, 0, w, 420, [(0, hexc("0C1226")), (1, hexc("222C48"))])
    else:
        gradient(cv, 0, 0, w, 420, [(0, hexc("3A4A74")), (0.6, hexc("8A7896")), (1, hexc("E49A6C"))])
    # Far roofs, then the building across the road with the restaurant in its ground floor.
    x = -30
    while x < w:
        bw = rng.uniform(90, 200)
        top = rng.uniform(190, 360)
        cv.rect(x, top, x + bw, 882, fill=c("5A4E66", "141A2C"), outline=INK, width=3)
        for yy in range(int(top) + 24, 460, 46):
            for xx in range(int(x) + 18, int(x + bw) - 30, 42):
                lit = rng.random() < (0.04 if night else 0.35)
                cv.rect(xx, yy, xx + 22, yy + 24, fill=hexc("8A7A50") if lit and night else hexc("F4CC7A") if lit else c("3E3A52", "0E1322"))
        x += bw + rng.uniform(-8, 10)
    cv.rect(420, 420, 1120, 880, fill=c("A86C52", "4A343A"), outline=INK, width=5)
    cv.rect(404, 408, 1136, 430, fill=c("6E5A56", "2C2834"), outline=INK, width=4)
    for yy in (470, 580):
        for k in range(5):
            xx = 462 + k * 132
            lit = not night and (k + yy // 100) % 3 != 0
            cv.rect(xx, yy, xx + 84, yy + 72, fill=c("F2C879" if lit else "4A4660", "141828"), outline=INK, width=5)
            cv.line([(xx + 42, yy), (xx + 42, yy + 72)], INK, 4, caps=False)
            cv.rect(xx - 6, yy + 72, xx + 90, yy + 82, fill=c("D8C4A0", "3A3A48"))
    # The sign's board, the green awning seen from above (its top, then its scalloped edge).
    cv.rect(664, 686, 872, 734, fill=c("24402E", "1C2A24"), outline=INK, width=4)
    cv.rect(590, 742, 946, 852, fill=c("F6C970", "1E2232"), outline=INK, width=5)       # the shop window
    if not night:
        for k, x in enumerate((640, 730, 830, 902)):
            cv.line([(x, 742), (x, 772)], INK, 2)
            cv.ellipse(x, 800, 15, 9, fill=hexc("FFF0BE"))
        for x in (662, 760, 868):       # people's heads inside
            cv.ellipse(x, 826, 13, 15, fill=hexc("6A4038"))
            cv.ellipse(x, 854, 24, 16, fill=hexc("6A4038"))
    for x in (590, 709, 828, 946):
        cv.line([(x, 742), (x, 852)], c("5A3A2C", "0A0C14"), 10, caps=False)
    cv.rect(952, 746, 1012, 880, fill=c("5A3A2C", "18151C"), outline=INK, width=4)       # its door
    cv.rect(962, 760, 1002, 820, fill=c("E8B464", "10131E"))
    green, stripe = c("3E7E58", "254032"), c("56986C", "30503E")
    cv.poly([(606, 734), (930, 734), (978, 776), (558, 776)], fill=green, outline=INK, width=5)
    for k in range(0, 9, 2):
        cv.poly([(606 + k * 36, 736), (642 + k * 36, 736), (558 + (k + 1) * 46.7, 774), (558 + k * 46.7, 774)], fill=stripe)
    for k in range(12):
        x = 558 + k * 35 + 17.5
        cv.ellipse(x, 776, 17.5, 11, fill=stripe if k % 2 else green, outline=INK, width=3)
    # The pavement, seen at a slant.
    cv.rect(0, 880, w, 912, fill=c("B4A89C", "3A3C4C"))
    cv.poly([(590, 852), (946, 852), (1040, 912), (496, 912)], fill=c("C8A878", "33354A") if not night else hexc("33354A"))
    for x in range(40, w, 96):
        cv.line([(x, 880), (x - 18, 912)], c("8E8478", "2A2C3A"), 2)
    for x in (660, 850):             # two small tables set
        for s in (-1, 1):
            cx = x + s * 54
            cv.line([(cx, 880), (cx, 902)], INK, 5)
            cv.ellipse(cx, 878, 17, 9, fill=c("8A4A32", "221C22"), outline=INK, width=3)
            cv.line([(cx + s * 14, 878), (cx + s * 16, 850)], c("8A4A32", "221C22"), 8)
        cv.line([(x, 874), (x, 904)], INK, 6)
        cv.ellipse(x, 870, 40, 18, fill=c("F4EEDC", "4A4C5C"), outline=INK, width=4)
        if not night:
            for s in (-1, 1):
                cv.ellipse(x + s * 17, 870, 11, 5, fill=hexc("FFFFFF"), outline=hexc("8A7A68"), width=2)
            cv.line([(x, 870), (x, 856)], hexc("3E7E58"), 7)
            cv.dot(x, 854, 5, hexc("F6D27A"))
    # The string of bulbs.
    pts = [(520 + k * 31, 778 + 22 * math.sin(math.pi * (k % 6) / 6)) for k in range(17)]
    cv.line(pts, INK, 2.5)
    for x, y in pts[1::1]:
        cv.dot(x, y + 6, 6, c("FFE7A0", "3E404C"))
    # Kerb with snow, the road.
    cv.rect(0, 912, w, 928, fill=c("8E867C", "2A2C3A"))
    for k in range(60):
        x = k * 27 + rng.uniform(-8, 8)
        cv.ellipse(x, 925 + rng.uniform(-3, 4), rng.uniform(16, 30), rng.uniform(5, 10), fill=c("E8E6EC", "5C6480"))
    cv.rect(0, 933, w, h, fill=c("55525E", "181B28"))
    for k in range(9):
        cv.poly([(k * 190 + 20, 1030), (k * 190 + 110, 1030), (k * 190 + 100, 1046), (k * 190 + 10, 1046)], fill=c("D8D0B8", "4A4C58"))
    # The one street lamp: lit at night.
    if night:
        for r, col in ((150, "222A44"), (100, "2E3650")):
            cv.ellipse(1000, 900, r, r * 0.3, fill=hexc(col))
        cv.ellipse(968, 688, 34, 30, fill=hexc("5A5440"))
    cv.line([(1040, 924), (1040, 684), (972, 676)], c("34323C", "0A0C14"), 9)
    cv.ellipse(968, 684, 18, 10, fill=c("D8D2C0", "FFE9A0"), outline=INK, width=3)
    img = cv.result()
    return save(img, "T_St_FlrViewNight" if night else "T_St_FlrView")


WORK = {"signs": signs, "carpet": carpet, "view": lambda: view(False), "viewnight": lambda: view(True)}


if __name__ == "__main__":
    for n in sys.argv[1:] or list(WORK):
        print("wrote", WORK[n]())
