"""Textures of chapter 5's counselling room: its printed atlas in both languages, the floor, wallpaper, rug and knitted
blanket, and the street at night past the window.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/tex_centre.py [name ...]

All names and bodies are fictional; 112, 119 and 1332 are real.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas_centre  # noqa: E402
import tex_story as ts  # noqa: E402
from tex_story import AMBER, CREAM, GREEN, NAVY, RED, T, aged, bold, gradient, hand, heavy, save  # noqa: E402
from texlib import INK, Canvas, hexc, mix, shade  # noqa: E402

TEAL = hexc("3F6874")
PAPER = hexc("F4EEDC")
BLUE = hexc("2C4A9A")
BRICK = hexc("A9503E")
SAGE = hexc("8A9C7A")


def one(cv, x, y, ko, en, size, colour, width, font=heavy, anchor="mm"):
    """One line in the atlas's language, shrunk to fit."""
    t = T(ko, en)
    cv.text((x, y), t, ts.fit(cv, font, size, t, width), colour, anchor=anchor)


def rows(cv, x, y, step, lines, size, colour, width, font=bold, anchor="lm"):
    for i, (ko, en) in enumerate(lines):
        one(cv, x, y + i * step, ko, en, size, colour, width, font, anchor)


# ---------------------------------------------------------------- the atlas

def cert(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F3EAD0"))
    cv.rect(16, 16, w - 16, h - 16, outline=hexc("A8853C"), width=10)
    cv.rect(34, 34, w - 34, h - 34, outline=hexc("A8853C"), width=3)
    for x, y in ((34, 34), (w - 34, 34), (34, h - 34), (w - 34, h - 34)):
        cv.ellipse(x, y, 13, 13, fill=hexc("A8853C"), outline=INK, width=2)
    one(cv, w / 2, 88, "자 격 증", "CERTIFICATE", 56, INK, w - 140)
    one(cv, w / 2, 156, "한국가계회생지원협회", "Korean Family Recovery Association", 44, NAVY, w - 110)
    cv.line([(130, 192), (w - 130, 192)], hexc("A8853C"), 3)
    one(cv, w / 2, 238, "공인 상담사", "certified counsellor", 36, INK, w - 140, bold)
    one(cv, w / 2, 304, "서 혜 진", "SEO HYEJIN", 62, INK, w - 140)
    rows(cv, w / 2 - 50, 372, 34, (("위 사람은 본 협회의 상담 과정을", "has completed the Association's course"),
                              ("마쳤기에 이 증서를 드립니다.", "in counselling and may practise it.")), 24, INK, w - 300, anchor="mm")
    one(cv, 74, h - 70, "2024년 3월 2일", "2 March 2024", 22, INK, 200, bold, "lm")
    # The gold seal with its two ribbon tails.
    sx, sy = w - 122, h - 108
    for dx in (-26, 26):
        cv.poly([(sx + dx - 16, sy + 20), (sx + dx + 16, sy + 20), (sx + dx * 1.5 + 12, sy + 82), (sx + dx * 1.5, sy + 66), (sx + dx * 1.5 - 14, sy + 82)], fill=RED)
    pts = [(sx + math.cos(k * math.pi / 22) * (58 if k % 2 else 50), sy + math.sin(k * math.pi / 22) * (58 if k % 2 else 50)) for k in range(44)]
    cv.poly(pts, fill=hexc("E2B23C"), outline=hexc("8A6420"), width=4)
    cv.ellipse(sx, sy, 36, 36, outline=hexc("8A6420"), width=4)
    one(cv, sx, sy, "인증", "SEAL", 28, hexc("6A4A10"), 60)
    return aged(cv.result(), 501, 0.07)


def form(w, h, ko, en, lines, sign_ko, sign_en, seed, paper=PAPER, signed=None):
    """An A4 form. The heading sits in the top 3 cm, which is all that shows of the sheets underneath."""
    cv = Canvas(w, h, ss=2, bg=paper)
    one(cv, w / 2, 30, ko, en, 38, INK, w - 60)
    cv.line([(30, 56), (w - 30, 56)], INK, 3, caps=False)
    y = 92
    for a, b in lines:
        one(cv, 36, y, a, b, 24, INK, w - 72, bold, "lm")
        y += 36
    y += 8
    rng = np.random.default_rng(seed)
    while y < h - 156:
        x = 36.0
        while x < w - 60:
            n = float(rng.uniform(20, 70))
            cv.line([(x, y), (min(x + n, w - 36), y)], hexc("8A8274"), 5, caps=False)
            x += n + 10
        y += 24
    one(cv, 36, h - 112, "2026년 12월 4일", "4 December 2026", 22, INK, w - 72, bold, "lm")
    one(cv, 36, h - 54, sign_ko, sign_en, 24, INK, 130, heavy, "lm")
    cv.line([(176, h - 38), (w - 36, h - 38)], BLUE if signed else INK, 3, caps=False)
    if signed:
        t = T(*signed)
        cv.text((278, h - 62), t, ts.fit(cv, hand, 52, t, 200), BLUE, anchor="mm")
    else:
        one(cv, w - 50, h - 58, "(서명)", "(sign here)", 20, hexc("8A8274"), 150, bold, "rm")
    return aged(cv.result(), seed, 0.06)


def consent(w, h):
    return form(w, h, "상담 동의서", "Consent to counselling",
                (("상담 내용은 비밀이 지켜집니다.", "What you tell us stays private."), ("더 잘 돕기 위해 녹음합니다.", "We record it so as to help you."),
                 ("아래에 서명해 주세요.", "Please sign below.")), "신청인", "Your name", 502)


def promise(w, h):
    return form(w, h, "채무 변제 확약서", "Promise to pay",
                (("본인은 아래 금액을 갚겠습니다.", "I will repay the sum below."), ("금액: 30,000,000원", "Sum: 30,000,000 won"),
                 ("기한: 2027년 1월 31일", "By: 31 January 2027")), "신청인", "Your name", 503)


def statement(w, h):
    return form(w, h, "사실 확인서", "Statement",
                (("아래 내용은 모두 사실입니다.", "All that follows is true."), ("계좌는 본인이 만들었습니다.", "I opened the account myself."),
                 ("누가 시킨 일이 아닙니다.", "Nobody told me to do it.")), "신청인", "Your name", 504)


def lease(w, h):
    """The carbon copy: everything in the blue of carbon paper, on thin yellowish paper."""
    cv = Canvas(w, h, ss=2, bg=hexc("EFE6C8"))
    ink = hexc("35508C")
    one(cv, w / 2, 46, "임대차 계약서", "Lease", 52, ink, w - 60)
    cv.line([(30, 84), (w - 30, 84)], ink, 4, caps=False)
    rows(cv, 36, 126, 42, (("임차인은 아래와 같이 빌립니다.", "The tenant takes the room below."), ("보증금: 30,000,000원", "Deposit: 30,000,000 won"),
                           ("월세: 1,200,000원", "Rent: 1,200,000 won a month"), ("기간: 2년", "Term: two years"), ("위약금은 임차인이 냅니다.", "The tenant pays any penalty.")),
         24, ink, w - 72)
    for k in range(3):
        cv.line([(36, 346 + k * 24), (w - 36 - (k % 3) * 50, 352 + k * 24)], mix(ink, PAPER, 0.35), 5, caps=False)
    cv.rect(18, h - 148, w - 18, h - 18, outline=ink, width=4)
    one(cv, 36, h - 122, "임차인 서명", "Tenant's signature", 24, ink, w - 72, bold, "lm")
    t = T("한도윤", "Han Doyun")
    cv.text((w / 2, h - 72), t, ts.fit(cv, hand, 70, t, w - 90), hexc("2246B0"), anchor="mm")
    cv.line([(46, h - 38), (w - 46, h - 38)], hexc("2246B0"), 5)
    return aged(cv.result(), 505, 0.08)


def laptop(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("16222E"))
    cv.rect(0, 0, w, 54, fill=hexc("24384A"))
    for i, c in enumerate((RED, AMBER, GREEN)):
        cv.dot(28 + i * 30, 27, 9, c)
    one(cv, w - 24, 28, "목소리 보관함", "Voice store", 28, CREAM, 300, bold, "rm")
    rng = np.random.default_rng(506)
    for i, (name, time, col) in enumerate((("HAN DOYUN", "41:07", hexc("F4B942")), ("HAN SIWOO", "03:12", hexc("7CD0B8")))):
        y = 70 + i * 142
        cv.rect(22, y, w - 22, y + 128, fill=hexc("203040"), outline=hexc("3E566C"), width=3)
        cv.text((42, y + 29), name, heavy(cv, 44), CREAM, anchor="lm")
        cv.text((w - 42, y + 29), time, heavy(cv, 44), col, anchor="rm")
        for k in range(78):
            x = 44 + k * (w - 88) / 77
            a = 4 + 34 * abs(math.sin(k * 0.23 + i * 2) * math.sin(k * 0.057 + 1)) * rng.uniform(0.55, 1.0)
            cv.line([(x, y + 88 - a), (x, y + 88 + a)], col, 5)
    cv.ellipse(w / 2, h - 80, 66, 66, fill=GREEN, outline=CREAM, width=6)
    one(cv, w / 2, h - 80, "전화 걸기", "Call", T(30, 46), CREAM, 112)
    return cv.result()


def phone(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("101A28"))
    gradient(cv, 0, 0, w, h, [(0, hexc("1E3048")), (1, hexc("0C121C"))])
    one(cv, w / 2, 54, "수신 전화", "Incoming call", 30, hexc("9CC8B0"), w - 20, bold)
    cv.ellipse(w / 2, 152, 52, 52, fill=hexc("45586E"))
    cv.ellipse(w / 2, 136, 19, 19, fill=hexc("B8C8D8"))
    cv.ellipse(w / 2, 180, 31, 20, fill=hexc("B8C8D8"))
    cv.text((w / 2, 250), "070-8830-4417", ts.fit(cv, heavy, 34, "070-8830-4417", w - 16), CREAM, anchor="mm")
    one(cv, w / 2, 296, "저장되지 않은 번호", "Number not saved", 24, hexc("8FA0B4"), w - 20, bold)
    for x, col in ((62, RED), (w - 62, GREEN)):
        cv.ellipse(x, h - 82, 40, 40, fill=col)
        cv.line([(x - 18, h - 78), (x - 9, h - 90), (x + 9, h - 90), (x + 18, h - 78)], CREAM, 10)
    return cv.result()


def leaflet(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("F2E8CE"))
    cv.rect(0, 0, w, 190, fill=TEAL)
    for i, (ko, en) in enumerate((("빚,", "Alone"), ("혼자 안고", "with your"), ("계세요?", "debts?"))):
        one(cv, w / 2, 40 + i * 54, ko, en, 46, CREAM, w - 24)
    # Two hands cupped round a little house.
    cv.poly([(86, 300), (120, 266), (154, 300)], fill=BRICK, outline=INK, width=4)
    cv.rect(94, 298, 146, 344, fill=AMBER, outline=INK, width=4)
    for s in (-1, 1):
        cv.line([(w / 2 + s * 96, 296), (w / 2 + s * 76, 356), (w / 2 + s * 14, 372)], hexc("D9A47C"), 24)
    one(cv, w / 2, 418, "무료 상담", "Free advice", 44, BRICK, w - 24)
    one(cv, w / 2, 468, "채무상담센터 2층", "Debt Relief Centre, 2F", 22, INK, w - 20, bold)
    return aged(cv.result(), 507, 0.07)


def drawing(w, h):
    rng = np.random.default_rng(508)
    cv = Canvas(w, h, ss=2, bg=hexc("F8F3E4"))

    def crayon(pts, col, width=6):
        for _ in range(3):
            cv.line([(x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)) for x, y in pts], hexc(col), width * 0.6)
    crayon([(14, 232), (120, 228), (240, 236), (362, 230)], "5E9A4A", 9)
    cv.ellipse(334, 100, 26, 26, fill=hexc("F2B632"))
    for k in range(9):
        a = k * 0.7
        crayon([(334 + math.cos(a) * 34, 100 + math.sin(a) * 34), (334 + math.cos(a) * 48, 100 + math.sin(a) * 48)], "F2B632", 5)
    for x, tall, col in ((90, 1.15, "3C6EB0"), (190, 0.75, "D2443A")):
        cy = 228 - 110 * tall
        cv.ellipse(x, cy, 21, 21, outline=INK, width=4)
        crayon([(x - 8, cy + 6), (x, cy + 11), (x + 8, cy + 6)], "B8432F", 4)
        cv.dot(x - 7, cy - 4, 3, INK)
        cv.dot(x + 7, cy - 4, 3, INK)
        crayon([(x, cy + 21), (x - 30 * tall, 196), (x + 30 * tall, 196), (x, cy + 21)], col, 8)
        crayon([(x - 12, 196), (x - 16, 228)], "44342C")
        crayon([(x + 12, 196), (x + 16, 228)], "44342C")
        crayon([(x - 12, cy + 44), (x - 44 * tall, cy + 62)], "D9966A")
        crayon([(x + 12, cy + 44), (x + 48, cy + 58)], "D9966A")
    cv.poly([(266, 188), (254, 172), (262, 160), (274, 170), (286, 160), (294, 172), (282, 188), (274, 196)], fill=hexc("D2547A"))
    t = T("서 선생님 고맙습니다", "Thank you, Teacher Seo")
    cv.text((w / 2, 34), t, ts.fit(cv, hand, 46, t, w - 20), hexc("6A3A8A"), anchor="mm")
    return cv.result()


def mountain(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("A8C4D6"))
    gradient(cv, 0, 0, w, h, [(0, hexc("7FA6C8")), (1, hexc("E8DCC0"))])
    cv.poly([(-10, 220), (90, 100), (150, 150), (230, 58), (320, 160), (386, 128), (386, 266), (-10, 266)], fill=hexc("6C7E92"), outline=INK, width=3)
    cv.poly([(196, 98), (230, 58), (268, 102), (248, 94), (232, 112), (218, 92)], fill=hexc("F4F0E4"))
    cv.poly([(-10, 230), (110, 160), (220, 220), (300, 190), (386, 230), (386, 266), (-10, 266)], fill=hexc("4E6E56"), outline=INK, width=3)
    cv.rect(0, 234, w, h, fill=hexc("7A5A3E"))
    return aged(cv.result(), 509, 0.14)


def pane(mirrored):
    def draw(w, h):
        rng = np.random.default_rng(510)
        cv = Canvas(w, h, ss=2, bg=hexc("D6DDD6"))
        for _ in range(900):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            cv.dot(x, y, float(rng.uniform(1.5, 5)), hexc(("CBD5CF", "E2E8E0", "C4D0CC")[int(rng.integers(3))]))
        ink = hexc("3C5A58")
        one(cv, w / 2, 110, "채무상담센터", "Debt Relief Centre", 72, ink, w - 44)
        cv.line([(70, 166), (w - 70, 166)], ink, 5)
        one(cv, w / 2, 214, "무료 상담", "Free advice", 46, ink, w - 60, bold)
        img = cv.result()
        return img.transpose(Image.FLIP_LEFT_RIGHT) if mirrored else img
    return draw


def tape(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("ECE9E0"))
    cv.rect(0, h - 26, w, h - 12, fill=hexc("D88A34"))
    cv.rect(0, 10, w, 16, fill=NAVY)
    one(cv, w / 2, h * 0.46, "한빛익스프레스", "HANBIT EXPRESS", 56, NAVY, w - 30)
    return cv.result()


def tin(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("2F5A48"))
    cv.ellipse(w / 2, h / 2, 112, 112, fill=hexc("EFE2BC"), outline=hexc("A8853C"), width=8)
    for half, top in ((26, 40), (40, 66), (52, 96)):
        cv.poly([(128, top), (128 + half, top + 44), (128 - half, top + 44)], fill=hexc("3E6E4E"), outline=INK, width=3)
    one(cv, w / 2, 170, "솔향 캔디", "Pine Sweets", 38, INK, 180)
    return cv.result()


def allright(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("EFE6CF"))
    for x in range(14, w - 8, 18):
        for y in (14, h - 14):
            cv.line([(x - 5, y - 5), (x + 5, y + 5)], BRICK, 4)
            cv.line([(x - 5, y + 5), (x + 5, y - 5)], BRICK, 4)
    one(cv, w / 2, 70, "괜찮아요,", "It will be", 50, TEAL, w - 40, hand)
    one(cv, w / 2, 128, "다 잘될 거예요", "all right", 46, TEAL, w - 40, hand)
    for s, col in ((-46, GREEN), (0, BRICK), (46, AMBER)):
        for k in range(5):
            a = k * math.tau / 5
            cv.dot(w / 2 + s + math.cos(a) * 9, 184 + math.sin(a) * 9, 7, col)
        cv.dot(w / 2 + s, 184, 5, CREAM)
    return cv.result()


def note(lines, bg, seed):
    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=hexc(bg))
        for i, (ko, en) in enumerate(lines):
            one(cv, w / 2, 50 + i * 46, ko, en, 38, INK, w - 28, hand)
        return aged(cv.result(), seed, 0.06)
    return draw


def rackhead(w, h):
    cv = Canvas(w, h, ss=2, bg=BRICK)
    one(cv, w / 2, h / 2, "하나 가져가세요", "Please take one", 44, CREAM, w - 30)
    return cv.result()


def spine(ko, en, bg=PAPER, ink=INK, seed=0):
    """A label down the back of a box file: Korean stacked upright, English read from the top down."""
    def draw(w, h):
        if ts.english:
            cv = Canvas(h, w, ss=2, bg=bg)
            cv.rect(5, 5, h - 5, w - 5, outline=ink, width=3)
            cv.text((h / 2, w / 2), en, ts.fit(cv, heavy, 60, en, h - 24), ink, anchor="mm")
            img = cv.result().rotate(-90, expand=True)
        else:
            cv = Canvas(w, h, ss=2, bg=bg)
            cv.rect(5, 5, w - 5, h - 5, outline=ink, width=3)
            chars = ko.replace(" ", "")
            step = min(78, (h - 30) / len(chars))
            for i, c in enumerate(chars):
                cv.text((w / 2, h / 2 + (i - (len(chars) - 1) / 2) * step), c, heavy(cv, step * 0.92), ink, anchor="mm")
            img = cv.result()
        return aged(img, 520 + seed, 0.08)
    return draw


def plain(w, h):
    cv = Canvas(w, h, ss=2, bg=hexc("E4DCC4"))
    cv.rect(5, 5, w - 5, h - 5, outline=hexc("6A6258"), width=3)
    for k in range(3):
        cv.line([(32 + k * 18, 40), (32 + k * 18, h - 90)], hexc("8A8274"), 7)
    cv.ellipse(w / 2, h - 46, 24, 24, fill=hexc("3A3430"))
    return cv.result()


def card_label(i):
    date = ("2026.03.11", "2026.05.02", "2026.06.19", "2026.08.07", "2026.09.23", "2026.10.15", "2026.11.08", "2026.12.04")[i]

    def draw(w, h):
        cv = Canvas(w, h, ss=2, bg=PAPER)
        cv.rect(3, 3, w - 3, h - 3, outline=TEAL, width=4)
        cv.text((w / 2, 27), date[:4], bold(cv, 27), INK, anchor="mm")
        cv.text((w / 2, 57), date[5:], heavy(cv, 34), INK, anchor="mm")
        return cv.result()
    return draw


def signs_image(lang="ko"):
    ts.english = lang == "en"
    draw = {"cert": cert, "consent": consent, "promise": promise, "statement": statement, "lease": lease, "laptop": laptop, "phone": phone,
            "leaflet": leaflet, "drawing": drawing, "mountain": mountain, "pane_in": pane(True), "pane_out": pane(False), "tape": tape, "tin": tin,
            "allright": allright, "note1": note((("선생님 덕분에", "I can sleep"), ("잠이 와요.", "at night now."), ("고맙습니다!", "Thank you!")), "F2D9C4", 511),
            "note2": note((("커피 한 잔", "A coffee on me"), ("꼭 살게요", "one day."), ("영수 드림", "Youngsoo")), "DCE6D0", 512),
            "rackhead": rackhead,
            "spine_baek": spine("백상호", "Baek Sangho", seed=1), "spine_lee": spine("이순자", "Lee Soonja", seed=2),
            "spine_jeong": spine("정하영", "Jeong Hayoung", seed=3), "spine_room305": spine("305호", "Room 305", seed=4),
            "spine_shin": spine("신미라", "Shin Mira", seed=5), "spine_oh": spine("오민석", "Oh Minseok", seed=6),
            "spine_kang": spine("강태민", "Kang Taemin", seed=7), "spine_doyun": spine("한도윤", "Han Doyun", seed=8),
            "spine_jeongsu": spine("한정수", "Han Jeongsu", hexc("E8D9A4"), hexc("7A6648"), 9), "spine_plain": plain}
    draw.update({"card%d" % i: card_label(i) for i in range(atlas_centre.CARDS)})
    img = Image.new("RGB", atlas_centre.SIZE, (200, 190, 170))
    for key, (x0, y0, x1, y1) in atlas_centre.SIGNS.items():
        img.paste(draw[key](x1 - x0, y1 - y0), (x0, y0))
    ts.english = False
    return img


def signs():
    os.makedirs(ts.FETCHED, exist_ok=True)
    signs_image("en").save(os.path.join(ts.FETCHED, "T_St_CtrSigns_en.jpg"), quality=90, subsampling=0, optimize=True)
    return save(signs_image(), "T_St_CtrSigns")


# ---------------------------------------------------------------- surfaces

def wood(size=512):
    """Honey boards, running up the picture; tiles both ways."""
    rng = np.random.default_rng(531)
    cv = Canvas(size, size, ss=2, bg=hexc("B47C46"))
    n = 10
    w = size / n
    for i in range(n):
        off = rng.uniform(0, size)
        for k in range(2):
            y0 = off + k * size / 2
            col = shade(hexc("C08850"), 1.0 + rng.uniform(-0.09, 0.09))
            grain = [(rng.uniform(4, w - 4), rng.uniform(0, size / 2 - 60), rng.uniform(30, 150)) for _ in range(5)]
            for dy in (-size, 0, size):
                cv.rect(i * w, y0 + dy, (i + 1) * w, y0 + dy + size / 2, fill=col)
                for gx, gy, gl in grain:
                    cv.line([(i * w + gx, y0 + dy + gy), (i * w + gx, y0 + dy + min(gy + gl, size / 2 - 4))], shade(col, 0.88), 1.6)
                cv.line([(i * w, y0 + dy), ((i + 1) * w, y0 + dy)], hexc("86592F"), 2.4, caps=False)
        cv.line([(i * w, 0), (i * w, size)], hexc("86592F"), 2.4, caps=False)
    return save(cv.result(), "T_St_CtrWood")


def wallpaper(size=256):
    """Cream paper, a thin stripe and a small sprig, the sort chosen thirty years ago."""
    cv = Canvas(size, size, ss=2, bg=hexc("EBDDB8"))
    for x in (0, 64, 128, 192, 256):
        cv.line([(x, 0), (x, size)], hexc("E2D0A6"), 7, caps=False)
    for x, y in ((32, 40), (96, 168), (160, 40), (224, 168)):
        cv.line([(x, y + 12), (x, y - 4)], hexc("BFC096"), 2.4)
        for s in (-1, 1):
            cv.ellipse(x + s * 6, y + 2, 6, 3, fill=hexc("BFC096"), rot=-s * 0.6)
        cv.dot(x, y - 8, 4, hexc("D9A47C"))
    return save(cv.result(), "T_St_CtrWall")


def rug(size=1024):
    cv = Canvas(size, size, ss=2, bg=hexc("8E4A3C"))
    c = size / 2
    for r, col in ((512, "8E4A3C"), (478, "E2CFA4"), (462, "3F6874"), (400, "C98F3E"), (386, "B25A44"), (300, "E2CFA4"), (286, "B25A44"), (170, "3F6874"), (156, "E2CFA4")):
        cv.ellipse(c, c, r, r, fill=hexc(col), n=180)
    for k in range(24):
        a = k * math.tau / 24
        x, y = c + math.cos(a) * 431, c + math.sin(a) * 431
        cv.poly([(x + math.cos(a + j * math.pi / 2) * 24, y + math.sin(a + j * math.pi / 2) * 24) for j in range(4)], fill=hexc("E2CFA4"))
    for k in range(12):
        a = k * math.tau / 12
        cv.ellipse(c + math.cos(a) * 228, c + math.sin(a) * 228, 40, 20, fill=hexc("C98F3E"), rot=a)
        cv.ellipse(c + math.cos(a) * 92, c + math.sin(a) * 92, 52, 22, fill=hexc("B25A44"), rot=a)
    cv.ellipse(c, c, 38, 38, fill=hexc("C98F3E"))
    return save(aged(cv.result(), 532, 0.1), "T_St_CtrRug")


def knit(size=512):
    """Sixteen crocheted squares, no two neighbours alike, every stitch a little V."""
    rng = np.random.default_rng(533)
    cv = Canvas(size, size, ss=2, bg=hexc("E6D6B0"))
    cols = ("A9503E", "D29A3E", "3F6874", "7E9270", "C8786A")
    q = size / 4
    for r in range(4):
        for c in range(4):
            x, y = c * q + q / 2, r * q + q / 2
            first = (r * 2 + c * 3) % 5
            for k, half in enumerate((60, 44, 28, 13)):
                col = hexc("E6D6B0") if k == 0 else hexc(cols[(first + k * 2) % 5])
                cv.rect(x - half, y - half, x + half, y + half, fill=col)
            cv.rect(x - q / 2, y - q / 2, x + q / 2, y + q / 2, outline=hexc("B8A47C"), width=3)
    for yy in range(4, size, 10):
        for xx in range(4, size, 10):
            p = cv.img.getpixel((int(xx * 2), int(yy * 2)))
            d = shade(p, 0.78 + rng.uniform(-0.04, 0.04))
            cv.line([(xx - 3, yy - 3), (xx, yy + 2), (xx + 3, yy - 3)], d, 1.6)
    return save(cv.result(), "T_St_CtrKnit")


# ---------------------------------------------------------------- the street past the window

def street_image(w=1024, h=768):
    """Half past eleven in Guro: the bank branch across the road shut for the night, the shop next door lit, snow."""
    rng = np.random.default_rng(541)
    cv = Canvas(w, h, ss=2, bg=hexc("1C2440"))
    gradient(cv, 0, 0, w, h * 0.5, [(0, hexc("141B34")), (1, hexc("4A4A68"))])
    x = -30
    while x < w:
        bw, top = float(rng.integers(100, 190)), float(rng.uniform(110, 260))
        cv.rect(x, top, x + bw, 480, fill=hexc(("252C48", "2C3250", "222840")[int(rng.integers(3))]))
        for wy in range(int(top) + 16, 300, 34):
            for wx in range(int(x) + 14, int(x + bw) - 24, 36):
                cv.rect(wx, wy, wx + 18, wy + 20, fill=hexc("E8C472") if rng.random() < 0.1 else hexc("161C34"))
        x += bw + 6
    # The bank branch: shutter down, sign dark.
    cv.rect(30, 250, 510, 560, fill=hexc("4A4654"), outline=INK, width=5)
    cv.rect(50, 272, 490, 344, fill=hexc("26324E"), outline=INK, width=4)
    one(cv, 270, 309, "누리은행 구로지점", "NURI BANK, GURO BRANCH", 40, hexc("8A92AA"), 410)
    cv.rect(70, 362, 470, 556, fill=hexc("6A6A76"), outline=INK, width=5)
    for y in range(378, 556, 17):
        cv.line([(72, y), (468, y)], hexc("525260"), 5, caps=False)
    cv.rect(206, 420, 336, 476, fill=hexc("D8D0BC"), outline=INK, width=3)
    one(cv, 271, 448, "영업 종료", "CLOSED", 30, INK, 118)
    # The all-night shop, the one warm thing out there.
    cv.rect(540, 270, 1000, 560, fill=hexc("3A4A48"), outline=INK, width=5)
    cv.rect(556, 288, 984, 362, fill=hexc("2E8A72"), outline=INK, width=4)
    one(cv, 770, 325, "24시 편의점", "24-HOUR SHOP", 48, hexc("FFF4D8"), 400)
    cv.rect(568, 380, 972, 556, fill=hexc("FFE6A8"), outline=INK, width=5)
    for y in (430, 482):
        for k in range(15):
            bx = 586 + k * 25
            cv.rect(bx, y - float(rng.uniform(16, 32)), bx + 17, y, fill=hexc(("C8503C", "3C6E8E", "E0A33A", "4E7A4E", "F4F0E4")[int(rng.integers(5))]))
        cv.line([(572, y + 2), (968, y + 2)], hexc("8A6A46"), 6, caps=False)
    for bx in (700, 836):
        cv.line([(bx, 382), (bx, 554)], hexc("5A5048"), 7, caps=False)
    # Pavement, wet road, the lights lying in it.
    cv.rect(0, 560, w, 606, fill=hexc("8A8A9C"))
    cv.rect(0, 606, w, h, fill=hexc("23283E"))
    for x0, x1, col in ((575, 965, "C8A868"), (556, 984, "2E7A68"), (130, 150, "8A92C0"), (880, 905, "E0C890")):
        for k in range(46):
            y = 614 + k * 3.4
            a = rng.uniform(x0, x1)
            cv.line([(a, y), (min(x1, a + rng.uniform(16, 110)), y)], mix(hexc(col), hexc("23283E"), k / 60), 3)
    for x in range(20, w, 170):
        cv.rect(x, 672, x + 80, 682, fill=hexc("9A9AAC"))
    # A street lamp and its glow of snow.
    cv.line([(520, 600), (520, 236), (548, 222)], hexc("10121C"), 10)
    cv.ellipse(556, 226, 18, 11, fill=hexc("FFEFC0"), outline=INK, width=3)
    for _ in range(620):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        cv.dot(x, y, float(rng.uniform(1.4, 4.2)), hexc("E4E8F4") if rng.random() < 0.6 else hexc("A8B0C8"))
    return cv.result()


def street():
    ts.english = True
    street_image().save(os.path.join(ts.FETCHED, "T_St_CtrStreet_en.jpg"), quality=90, subsampling=0, optimize=True)
    ts.english = False
    return save(street_image(), "T_St_CtrStreet")


WORK = {"signs": signs, "wood": wood, "wall": wallpaper, "rug": rug, "knit": knit, "street": street}


if __name__ == "__main__":
    for n in sys.argv[1:] or list(WORK):
        print("wrote", WORK[n]())
