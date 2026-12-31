"""2D art for the UI: inked paper frames (9-slice), chat bubbles, buttons, the phone,
app and HUD icons, the contacts that are not people, wallet cards, board close-ups and the
newspaper photo. Everything lands in Assets/_Game/UI/Sprites; the Unity UI pipeline
sets the 9-slice borders listed in SLICES.

Run: python3 Tools/ArtGen/ui_art.py   (after tex_surfaces.py and tex_prints.py)
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import atlas
import tex_prints
from texlib import OUT as TEX_OUT, ROOT, Canvas, ellipse_pts, fbm, font_path, hexc, ink_stroke, mix, periodic_noise, shade, wobble

UI_OUT = os.path.join(ROOT, "Assets", "_Game", "UI", "Sprites")

INK = hexc("2B2430")
PAPER = hexc("F2E4C4")
PAPER_LIGHT = hexc("F8EFDA")
PAPER_DARK = hexc("DCC7A0")
BLUE = hexc("5D7292")
BLUE_DARK = hexc("4A5C79")
GREEN = hexc("5E9E55")
SAGE = hexc("CFE0C0")
RED = hexc("C9483A")
AMBER = hexc("E3A53C")
TAN = hexc("C79D6B")
PHONE = hexc("2A2630")
SHADOW = (40, 26, 30, 120)

SLICES = {}   # sprite name -> (left, top, right, bottom) 9-slice border in pixels


def save(img, name, slices=None):
    os.makedirs(UI_OUT, exist_ok=True)
    path = os.path.join(UI_OUT, name + ".png")
    img.save(path, optimize=True)
    if slices:
        SLICES[name] = slices
    return path


def rrect(x0, y0, x1, y1, r, n=10):
    """Rounded rectangle outline points (clockwise from the top-left corner)."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def paper_fill(w, h, base, seed, grain=0.06, fibres=True):
    """Tinted paper: mottled tone plus fine grain and a few fibres (RGB array)."""
    n = fbm(w, h, seed, octaves=((3, 0.5), (9, 0.3), (40, 0.2)))
    fine = np.random.default_rng(seed).random((h, w))
    arr = np.array(base, np.float32)[None, None, :] * (1 - grain + grain * 1.4 * n + 0.03 * (fine - 0.5))[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if fibres:
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(seed + 1)
        for _ in range(int(w * h / 900)):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            a = rng.uniform(0, math.pi)
            ln = rng.uniform(3, 9)
            d.line([(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln)], fill=shade(base, 0.9), width=1)
    return img


def flat(w, h, base):
    """One plain colour, for what the UI stretches: grain in the middle of a 9-slice sprite is drawn out into grey smears."""
    return Image.new("RGB", (w, h), base)


def framed(w, h, fill, radius=14, ink_w=3.5, shadow=(6, 7), seed=0, inner_line=None, wob=0.9, fill_img=None, margin=10):
    """RGBA frame: hard offset shadow, filled rounded rectangle, wobbly ink outline."""
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    x0, y0 = margin, margin
    x1, y1 = w - margin - shadow[0], h - margin - shadow[1]
    rng = np.random.default_rng(seed)

    def P(pts):
        return [(x * ss, y * ss) for x, y in pts]

    d = ImageDraw.Draw(img)
    if shadow != (0, 0):
        d.polygon(P([(x + shadow[0], y + shadow[1]) for x, y in rrect(x0, y0, x1, y1, radius)]), fill=SHADOW)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(P(rrect(x0, y0, x1, y1, radius)), fill=255)
    if fill_img is None:
        fill_img = flat(w, h, fill)
    fill_big = fill_img.resize(img.size, Image.BILINEAR).convert("RGBA")
    img.paste(fill_big, (0, 0), mask)
    d = ImageDraw.Draw(img)
    if inner_line:
        inset, col, width = inner_line
        pts = wobble(rrect(x0 + inset, y0 + inset, x1 - inset, y1 - inset, max(2, radius - inset * 0.6)), wob * 0.6, rng, step=3)
        d.line(P(pts + [pts[0]]), fill=col, width=int(width * ss), joint="curve")
    pen(img, rrect(x0, y0, x1, y1, radius), ink_w, INK + (255,), rng, ss, wob, 0.34)
    return img.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- brush and pen

def pen(img, pts, width, color, rng, ss, amp=0.8, vary=0.45, closed=True, breaks=0):
    """An ink line drawn with a brush pen: it swells and thins along the way, and may lift off (`breaks` times)."""
    path = wobble(list(pts) + ([pts[0]] if closed else []), amp, rng, step=2.0)
    n = len(path)
    d = ImageDraw.Draw(img)
    f = rng.uniform(1.6, 2.6, 3) * np.array([1.0, 2.7, 6.1])
    ph = rng.uniform(0, 2 * math.pi, 3)
    gaps = [(rng.uniform(0.05, 0.95), rng.uniform(0.006, 0.016)) for _ in range(breaks)]
    last = None
    for i, (x, y) in enumerate(path):
        t = i / max(1, n - 1)
        k = 1.0 + vary * sum(a * math.sin(2 * math.pi * t * ff + p) for a, ff, p in zip((0.55, 0.3, 0.15), np.round(f) if closed else f, ph))
        for at, half in gaps:
            k *= min(1.0, abs(t - at) / half)
        r = max(0.0, width * k / 2.0) * ss
        if r > 0.35 * ss:
            d.ellipse([x * ss - r, y * ss - r, x * ss + r, y * ss + r], fill=color)
            if last is not None:
                d.line([last, (x * ss, y * ss)], fill=color, width=max(1, int(round(r * 2))))
            last = (x * ss, y * ss)
        else:
            last = None


def brush_mask(w, h, seed, angle=0.0, streak=9.0, fine=1.0):
    """Dry brush: 0..1 noise drawn out along `angle` (radians), for the edge and the body of a painted tone."""
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    c, s = math.cos(angle), math.sin(angle)
    along, across = fx * c + fy * s, -fx * s + fy * c
    filt = np.exp(-(along * streak * 6.0) ** 2 - (across * fine * 3.2) ** 2) * (1 + 0.6 * np.exp(-((along ** 2 + across ** 2) * 900.0)))
    out = np.real(np.fft.ifft2(np.fft.fft2(n) * filt))
    lo, hi = np.percentile(out, (2, 98))
    return np.clip((out - lo) / (hi - lo), 0, 1)


def painted(base, tone, at, mask, rough=0.35, soft=0.05):
    """Lays the colour `tone` over the RGB array `base` where `at` (0..1) passes a half, with a dry brush's edge."""
    t = np.clip((at + (mask - 0.5) * rough - 0.5) / soft + 0.5, 0, 1)[..., None]
    return base * (1 - t) + np.array(tone, np.float32) * t


def grain():
    """The grain of the paper the room is printed on (DCM_InkComposite: T_PaperGrain, pixel for pixel), as a sheet that
    lies over the UI: dark specks and light ones."""
    g = np.asarray(Image.open(os.path.join(TEX_OUT, "T_PaperGrain.png")).convert("RGB")).astype(np.float32)[..., 0] / 255.0
    g = g[:512, :512]
    v = (g - g.mean()) / max(1e-6, np.abs(g - g.mean()).max())
    rgba = np.zeros(g.shape + (4,), np.float32)
    rgba[v < 0] = (52, 34, 30, 0)
    rgba[v >= 0] = (255, 246, 226, 0)
    rgba[..., 3] = np.abs(v) * np.where(v < 0, 44, 20)
    save(Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA"), "tile_grain")


# ---------------------------------------------------------------- frames and buttons

def frames():
    save(framed(160, 160, PAPER, seed=1, inner_line=(7, PAPER_DARK + (255,), 1.5)), "frame_paper", (44, 44, 50, 50))
    save(framed(160, 160, PAPER_LIGHT, radius=10, ink_w=3, shadow=(4, 5), seed=2), "frame_card", (36, 36, 40, 40))
    # The edge of the transcript's board: only the pen line, its middle is clear (board() lies under it).
    edge = Image.new("RGBA", (480, 480), (0, 0, 0, 0))
    pen(edge, rrect(5, 5, 155, 155, 6), 3.0, INK + (255,), np.random.default_rng(3), 3, 0.6, 0.4)
    save(edge.resize((160, 160), Image.LANCZOS), "frame_board", (22, 22, 22, 22))
    # Transcript frame: thick cream band between two ink lines, like references/UI/refUI1.
    t = framed(200, 200, PAPER, radius=8, ink_w=4, shadow=(7, 8), seed=5, inner_line=(16, INK + (255,), 2.5))
    save(t, "frame_transcript", (56, 56, 62, 62))
    save(framed(120, 90, hexc("E7D8B6"), radius=8, ink_w=3, shadow=(0, 0), seed=6, margin=4), "frame_input", (26, 26, 26, 26))


def board():
    """What the transcript's bubbles hang on: blue-grey paint on board, laid on with a wide dry brush; it repeats."""
    n = 512
    base = np.array(hexc("566A80"), np.float32)
    out = np.zeros((n, n, 3), np.float32) + base
    # Wide strokes, a hand's breadth each, and only their dry ends show the hairs of the brush.
    for tone, seed, lean in (("50647A", 61, 0.10), ("5E7287", 63, -0.06), ("52667C", 65, 0.03)):
        wide = periodic_noise(n, n, 5, seed)
        wide = np.clip((wide - 0.5) * 1.6 + 0.5 - 0.10, 0, 1)
        out = painted(out, hexc(tone), wide, brush_mask(n, n, seed + 1, lean, 16.0, 0.7), 0.42, 0.30)
    save(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB"), "tile_board")


def button(name, fill, seed, pressed=False, shadow_col=None):
    w = h = 96
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    dy = 0 if pressed else 6
    x0, y0, x1, y1 = 6, 6 + (4 if pressed else 0), w - 6, h - 12 + (4 if pressed else 0)

    def P(pts):
        return [(x * ss, y * ss) for x, y in pts]

    sc = shadow_col or shade(fill, 0.62)
    if dy:
        base = rrect(x0, y0 + dy, x1, y1 + dy, 12)
        d.polygon(P(base), fill=sc + (255,))
        d.line(P(wobble(base, 0.6, rng, step=3) + [base[0]]), fill=INK + (255,), width=int(3.2 * ss), joint="curve")
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(P(rrect(x0, y0, x1, y1, 12)), fill=255)
    img.paste(flat(*img.size, fill).convert("RGBA"), (0, 0), mask)
    d = ImageDraw.Draw(img)
    # Printed card, not jelly: a thin light line along the upper edge, a thin dark one along the lower.
    d.polygon(P(rrect(x0 + 5, y0 + 3.6, x1 - 5, y0 + 6.2, 1.2)), fill=mix(fill, (255, 246, 226), 0.38) + (255,))
    d.polygon(P(rrect(x0 + 5, y1 - 5.4, x1 - 5, y1 - 2.6, 1.2)), fill=shade(fill, 0.86) + (255,))
    pen(img, rrect(x0, y0, x1, y1, 12), 3.3, INK + (255,), rng, ss, 0.6, 0.3)
    save(img.resize((w, h), Image.LANCZOS), name, (26, 24, 26, 30))


def buttons():
    # The green, red and blue ones carry cream letters: dark enough for 4.5 to 1.
    for name, col, seed in (("button", PAPER, 11), ("button_green", hexc("3B7B40"), 12), ("button_red", hexc("BF4A39"), 13),
                            ("button_blue", hexc("48689B"), 14), ("button_amber", hexc("E9BD5E"), 15)):
        button(name, col, seed)
        button(name + "_down", col, seed, pressed=True)
    save(framed(96, 56, hexc("F4E0AE"), radius=16, ink_w=2.5, shadow=(3, 4), seed=16, margin=5), "chip", (22, 20, 24, 24))
    save(framed(96, 56, hexc("CFE0C0"), radius=16, ink_w=2.5, shadow=(3, 4), seed=17, margin=5), "chip_green", (22, 20, 24, 24))


def bubble(name, fill, tail_right, seed):
    """Speech bubble with its tail on the left edge near the top, inside an unstretched slice."""
    w, h = 180, 110
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = 30, 6, w - 12, h - 12

    def P(pts):
        return [(x * ss, y * ss) for x, y in pts]

    body = rrect(x0, y0, x1, y1, 16)
    tl = 33                     # rrect: 11 points per corner; the top-left corner starts here
    shape = body[:tl] + [(x0, y0 + 42), (x0 - 22, y0 + 26), (x0, y0 + 20)] + body[tl:]
    d = ImageDraw.Draw(img)
    d.polygon(P([(x + 4, y + 5) for x, y in shape]), fill=SHADOW)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(P(shape), fill=255)
    img.paste(flat(*img.size, fill).convert("RGBA"), (0, 0), mask)
    d = ImageDraw.Draw(img)
    pen(img, shape, 3.0, INK + (255,), rng, ss, 0.6, 0.36)
    out = img.resize((w, h), Image.LANCZOS)
    if tail_right:
        save(out.transpose(Image.FLIP_LEFT_RIGHT), name, (26, 52, 48, 28))
    else:
        save(out, name, (48, 52, 26, 28))


def bubbles():
    bubble("bubble_in", hexc("F4E7C8"), False, 21)
    bubble("bubble_out", SAGE, True, 22)


# ---------------------------------------------------------------- phone, slider, call buttons

# Two phones: Jiwoo's in a sage case, Doyun's in a scuffed navy one.
CASES = {"phone_frame": dict(case="7C9184", light="A9B9A2", dark="56695F", seed=31, wear=5),
         "phone_frame_doyun": dict(case="4E5A76", light="7683A0", dark="363F57", seed=57, wear=15)}


def phone_frame():
    """
    The phone's body with a transparent screen; the UI draws the screen underneath. A thing of the room: a flat colour
    with one light and one shaded side, both ending in a dry brush's edge, and a pen line that swells and thins.
    """
    for name, cfg in CASES.items():
        phone_body(name, **cfg)


def phone_body(name, case, light, dark, seed, wear):
    k = 1.25                            # pixels per unit of the drawing below (520 x 1040)
    w, h, ss = int(520 * k), int(1040 * k), 2
    rng = np.random.default_rng(seed)
    W, H = w * ss, h * ss
    z = k * ss

    def P(pts):
        return [(x * z, y * z) for x, y in pts]

    def mask(pts):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(P(pts), fill=255)
        return np.asarray(m).astype(np.float32)[..., None] / 255.0

    body = rrect(14, 12, 498, 1016, 60, n=20)
    inner = rrect(29, 27, 483, 1001, 47, n=20)
    screen = rrect(40, 40, 472, 988, 40, n=20)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xx, yy = xx / z, yy / z
    dry = np.asarray(Image.fromarray((brush_mask(w, h, seed, 1.35) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0

    # The case: light from the upper left like the lamp's, shade towards the lower right.
    out = np.zeros((H, W, 3), np.float32) + np.array(hexc(case), np.float32)
    out = painted(out, hexc(light), 0.5 + (22 - np.minimum(xx - 14, (yy - 12) * 1.1)) / 26.0 - np.clip((yy - 560) / 700.0, 0, 1), dry, 0.55, 0.06)
    out = painted(out, hexc(dark), 0.5 + (np.maximum(xx - 498, (yy - 1016) * 1.0) + 9.5) / 12.0, dry, 0.5, 0.06)
    # The black glass round the screen, a little lighter where it catches the window.
    glass = np.zeros_like(out) + np.array(hexc("2B2632"), np.float32)
    glass = painted(glass, hexc("4A4353"), 0.5 + (40 - xx) / 14.0 - np.abs(yy - 300) / 330.0 + 0.35, dry, 0.5, 0.06)
    m = mask(inner)
    out = out * (1 - m) + glass * m
    alpha = np.maximum(mask(body), mask([(x + 7, y + 9) for x, y in body]) * (SHADOW[3] / 255.0) * (1 - mask(body)))
    under = 1 - mask(body)
    out = out * (1 - under) + np.array(SHADOW[:3], np.float32) * under
    hole = mask(screen)
    alpha = alpha * (1 - hole)
    # On the glass over the screen: the window's reflection, two flat slanting bands, hardly there.
    slant = (xx - 40) + (yy - 40) * 0.42
    shine = np.clip(((np.abs(slant - 560) < 34) | (np.abs(slant - 632) < 12)).astype(np.float32) * (0.55 + 0.45 * dry) * 0.055, 0, 1)[..., None]
    out = out * (1 - hole) + np.array((255, 247, 230), np.float32) * hole
    alpha = alpha + hole * shine
    img = Image.fromarray(np.dstack([np.clip(out, 0, 255), np.clip(alpha[..., 0], 0, 1) * 255]).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)

    # The keys on its left side.
    for y0, y1 in ((190, 268), (298, 376)):
        side = rrect(5, y0, 17, y1, 5)
        d.polygon(P(side), fill=hexc(dark) + (255,))
        d.polygon(P(rrect(6, y0 + 2, 10, y1 - 5, 2)), fill=hexc(case) + (255,))
        pen(img, side, 2.6, INK + (255,), rng, z, 0.3)
    d = ImageDraw.Draw(img)
    # The tab with the speaker and the lens.
    notch = [(188, 36), (324, 36), (322, 47), (313, 60), (300, 64), (212, 64), (199, 60), (190, 47)]
    d.polygon(P(notch), fill=hexc("2B2632") + (255,))
    d.polygon(P(rrect(232, 46, 278, 52, 3)), fill=hexc("15121A") + (255,))
    d.ellipse([290 * z, 44 * z, 301 * z, 55 * z], fill=hexc("4A5570") + (255,))
    d.ellipse([292.5 * z, 46 * z, 296 * z, 49.5 * z], fill=hexc("C9D2DA") + (255,))

    # Wear: short scratches and rubbed corners, where a case gets them.
    spots = [(26, 70), (60, 24), (470, 26), (489, 90), (22, 960), (70, 1004), (440, 1006), (488, 940), (490, 520), (22, 560)]
    case_only = Image.new("L", (W, H), 0)
    ImageDraw.Draw(case_only).polygon(P(rrect(18, 16, 494, 1012, 56, n=20)), fill=255)
    ImageDraw.Draw(case_only).polygon(P(rrect(26, 24, 486, 1004, 50, n=20)), fill=0)
    for i in range(wear):
        x, y = spots[i % len(spots)]
        x, y = x + rng.uniform(-5, 5), y + rng.uniform(-26, 26)
        x = min(max(x, 18), 494)
        if 30 < x < 482 and 30 < y < 1000:
            continue
        a = rng.uniform(0.5, 2.2)
        ln = rng.uniform(4, 11)
        end = (x + math.cos(a) * ln * 0.4, y + math.sin(a) * ln)
        # Only on the case: at the round corners a scratch could stick out into the air or run onto the glass.
        if all(case_only.getpixel((int(px * z), int(py * z))) for px, py in ((x, y), end)):
            d.line(P([(x, y), end]), fill=(hexc(light) if i % 3 else hexc(dark)) + (255,), width=int(1.5 * z))
    # Hatching on the shaded edge below, as in the room's corners.
    for x in np.arange(300, 470, 6.5):
        y = 1003 + rng.uniform(-0.5, 1.0)
        d.line(P([(x, y), (x - 5, y + 10)]), fill=mix(hexc(dark), INK, 0.55) + (255,), width=int(1.1 * z))
    pen(img, inner, 2.2, INK + (255,), rng, z, 0.5, 0.5)
    pen(img, screen, 3.0, hexc("17131C") + (255,), rng, z, 0.35, 0.35)
    pen(img, body, 5.2, INK + (255,), rng, z, 0.8, 0.42)
    save(img.resize((w, h), Image.LANCZOS), name)


def call_buttons():
    # The "dark" one (Apps, Speaker) is a slate light enough to stand out on the phone's dark background. Flat discs of
    # paint: one shaded side with a dry edge, no shine.
    for i, (name, col) in enumerate((("circle_green", GREEN), ("circle_red", RED), ("circle_dark", hexc("6D7387")))):
        s, ss = 160, 3
        rng = np.random.default_rng(70 + i)
        S = s * ss
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / ss
        dry = np.asarray(Image.fromarray((brush_mask(s, s, 70 + i, 0.8, 5.0) * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR)).astype(np.float32) / 255.0
        out = np.zeros((S, S, 3), np.float32) + np.array(col, np.float32)
        out = painted(out, shade(col, 0.76), 0.5 + (np.hypot(xx - 71, yy - 69) - 63) / 15.0, dry, 0.45, 0.06)
        out = painted(out, mix(col, (255, 240, 214), 0.26), 0.5 + (np.hypot(xx - 88, yy - 91) - 70.5) / 9.0, dry, 0.5, 0.06)
        disc = np.hypot(xx - 80, yy - 80) < 64
        under = np.hypot(xx - 84.5, yy - 87) < 64
        a = np.where(disc, 255, np.where(under, SHADOW[3], 0))
        out[~disc] = SHADOW[:3]
        img = Image.fromarray(np.dstack([np.clip(out, 0, 255), a]).astype(np.uint8), "RGBA")
        pen(img, ellipse_pts(80, 80, 64, 64), 4.6, INK + (255,), rng, ss, 0.7, 0.42)
        save(img.resize((s, s), Image.LANCZOS), name)
    w, h = 400, 104
    track = framed(w, h, hexc("1F1C24"), radius=46, ink_w=3.5, shadow=(0, 0), seed=41, margin=6,
                   fill_img=Image.new("RGB", (w, h), hexc("1F1C24")))
    arr = np.asarray(track).copy()
    arr[..., 3] = (arr[..., 3].astype(np.float32) * 0.9).astype(np.uint8)
    save(Image.fromarray(arr), "slider_track", (52, 50, 52, 50))


def vignette():
    w, h = 480, 270
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.6
    rgba = np.zeros((h, w, 4), np.float32)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 70, 8, 12
    rgba[..., 3] = a * 235
    save(Image.fromarray(rgba.astype(np.uint8), "RGBA"), "vignette")


def peephole():
    """What an eye at a door's peephole sees round the corridor: black, with a soft round hole and a brass rim in it."""
    s = 1080
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.hypot(x - s / 2 + 0.5, y - s / 2 + 0.5) / (s / 2)
    dark = np.clip((r - 0.62) / 0.24, 0, 1) ** 1.6
    # The rim catches a little of the light at its lower edge.
    rim = np.exp(-((r - 0.90) / 0.018) ** 2) * np.clip((y / s - 0.35) * 1.2, 0, 0.55)
    rgb = np.stack([rim * c for c in (150, 112, 62)], -1)
    alpha = np.maximum(dark, (r > 0.86).astype(np.float32))
    save(Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA"), "peephole")


# ---------------------------------------------------------------- icons

def glyph_canvas(s=128):
    return Canvas(s, s, ss=4, mode="RGBA", bg=(0, 0, 0, 0))


def handset(cv, cx, cy, sc, col, rot=0.0):
    """Classic phone handset glyph."""
    ca, sa = math.cos(rot), math.sin(rot)

    def T(x, y):
        return cx + (x * ca - y * sa) * sc, cy + (x * sa + y * ca) * sc

    pts = [T(x, y) for x, y in ((-1.0, -0.55), (-0.62, -0.95), (-0.35, -0.65), (-0.52, -0.38), (0.38, 0.52), (0.65, 0.35),
                                (0.95, 0.62), (0.55, 1.0), (-0.1, 0.85), (-0.85, 0.1))]
    cv.poly(pts, fill=col)


def app_tile(name, bg, draw_glyph):
    s = 128
    cv = glyph_canvas(s)
    body = rrect(10, 10, s - 16, s - 16, 26)
    cv.poly([(x + 5, y + 6) for x, y in body], fill=SHADOW)
    cv.poly(body, fill=bg + (255,))
    # Flat like the room's things: one shaded side below, no shine.
    cv.poly([(x, y) for x, y in rrect(12, s - 34, s - 18, s - 18, 16)], fill=shade(bg, 0.86) + (255,))
    cv.poly([(12, s - 38), (s - 18, s - 41), (s - 18, s - 26), (12, s - 24)], fill=shade(bg, 0.86) + (255,))
    draw_glyph(cv, (s - 6) / 2, (s - 6) / 2)
    cv.line(body + [body[0]], INK + (255,), 4.5)
    save(cv.result(), name)


def icons():
    W = (250, 244, 232, 255)
    K = INK + (255,)

    def g_contacts(cv, cx, cy):
        cv.ellipse(cx, cy - 14, 16, 17, fill=W)
        cv.poly([(cx - 30, cy + 34), (cx - 26, cy + 10), (cx, cy + 2), (cx + 26, cy + 10), (cx + 30, cy + 34)], fill=W)

    def g_talk(cv, cx, cy):
        cv.ellipse(cx, cy - 4, 34, 27, fill=hexc("3A2E22") + (255,))
        cv.poly([(cx - 14, cy + 16), (cx - 22, cy + 32), (cx + 2, cy + 20)], fill=hexc("3A2E22") + (255,))
        for k in (-1, 0, 1):
            cv.ellipse(cx + k * 16, cy - 4, 5, 5, fill=hexc("F4D24A") + (255,))

    def g_bank(cv, cx, cy):
        cv.poly([(cx - 34, cy - 10), (cx, cy - 34), (cx + 34, cy - 10)], fill=W)
        for k in range(4):
            x = cx - 24 + k * 16
            cv.rect(x - 4, cy - 6, x + 4, cy + 22, fill=W)
        cv.rect(cx - 36, cy + 24, cx + 36, cy + 32, fill=W)
        cv.text((cx, cy - 16), "N", cv.font("Arial Black.ttf", 16), hexc("2F7A6A") + (255,), anchor="mm")

    def g_check(cv, cx, cy):
        shield = [(cx - 26, cy - 26), (cx, cy - 34), (cx + 26, cy - 26), (cx + 24, cy + 4), (cx, cy + 32), (cx - 24, cy + 4)]
        cv.poly(shield, fill=W)
        cv.ellipse(cx - 2, cy - 4, 12, 12, outline=hexc("B8453A") + (255,), width=5)
        cv.line([(cx + 7, cy + 5), (cx + 17, cy + 15)], hexc("B8453A") + (255,), 6)

    app_tile("app_contacts", hexc("D9853B"), g_contacts)
    app_tile("app_talk", hexc("F2CB3A"), g_talk)
    app_tile("app_bank", hexc("2F7A6A"), g_bank)
    app_tile("app_checkfirst", hexc("B8453A"), g_check)

    def g_care(cv, cx, cy):
        # The Story's false "card care": a shield with a card on it, friendlier than anything official.
        shield = [(cx - 28, cy - 26), (cx, cy - 36), (cx + 28, cy - 26), (cx + 26, cy + 6), (cx, cy + 34), (cx - 26, cy + 6)]
        cv.poly(shield, fill=W)
        cv.poly(rrect(cx - 17, cy - 13, cx + 17, cy + 11, 4), fill=hexc("3F6FA8") + (255,))
        cv.rect(cx - 17, cy - 7, cx + 17, cy - 2, fill=hexc("1F3654") + (255,))
        cv.rect(cx - 12, cy + 3, cx - 1, cy + 6, fill=W)

    app_tile("app_care", hexc("3F6FA8"), g_care)

    # Line glyphs for buttons, drawn in ink on transparent.
    def glyph(name, draw, s=96):
        cv = Canvas(s, s, ss=4, mode="RGBA", bg=(0, 0, 0, 0))
        draw(cv, s / 2, s / 2)
        save(cv.result(), name)

    def watch(cv, x, y):
        # Dad's watch: what Doyun can say only because he has lived this day before.
        leather, dial = hexc("6B4226") + (255,), hexc("F6EBD0") + (255,)
        for k in (-1, 1):
            cv.poly([(x - 13, y + k * 20), (x + 13, y + k * 20), (x + 10, y + k * 44), (x - 10, y + k * 44)], fill=leather, outline=K, width=4)
        cv.ellipse(x, y, 27, 27, fill=hexc("C9A24B") + (255,), outline=K, width=5)
        cv.ellipse(x, y, 19, 19, fill=dial, outline=K, width=3)
        cv.line([(x, y + 2), (x, y - 13)], K, 5)
        cv.line([(x, y + 1), (x - 10, y + 5)], K, 5)
        cv.rect(x + 27, y - 4, x + 33, y + 4, fill=K)

    glyph("ic_watch", watch)

    lw = 7
    glyph("ic_back", lambda cv, x, y: cv.line([(x + 14, y - 24), (x - 14, y), (x + 14, y + 24)], K, lw))
    glyph("ic_close", lambda cv, x, y: (cv.line([(x - 20, y - 20), (x + 20, y + 20)], K, lw), cv.line([(x + 20, y - 20), (x - 20, y + 20)], K, lw)))
    glyph("ic_copy", lambda cv, x, y: (cv.poly(rrect(x - 22, y - 26, x + 10, y + 12, 5), outline=K, width=5),
                                        cv.poly(rrect(x - 10, y - 12, x + 22, y + 26, 5), fill=(250, 244, 232, 255), outline=K, width=5)))
    glyph("ic_send", lambda cv, x, y: cv.poly([(x - 24, y - 22), (x + 26, y), (x - 24, y + 22), (x - 14, y)], fill=hexc("4A5C9E") + (255,)))
    glyph("ic_hangup", lambda cv, x, y: handset(cv, x, y + 4, 26, (250, 244, 232, 255), rot=2.36))
    glyph("ic_answer", lambda cv, x, y: handset(cv, x, y, 26, (250, 244, 232, 255), rot=0.0))
    glyph("ic_speaker", lambda cv, x, y: (cv.poly([(x - 22, y - 8), (x - 10, y - 8), (x + 4, y - 22), (x + 4, y + 22), (x - 10, y + 8),
                                                   (x - 22, y + 8)], fill=(250, 244, 232, 255)),
                                           cv.line([(x + 12, y - 12), (x + 18, y), (x + 12, y + 12)], (250, 244, 232, 255), 4)))
    glyph("ic_apps", lambda cv, x, y: [cv.poly(rrect(x - 24 + (i % 2) * 28, y - 24 + (i // 2) * 28, x - 4 + (i % 2) * 28, y - 4 + (i // 2) * 28, 5),
                                               fill=(250, 244, 232, 255)) for i in range(4)])
    glyph("ic_phone", lambda cv, x, y: (cv.poly(rrect(x - 18, y - 32, x + 18, y + 32, 7), fill=hexc("8FB6DB") + (255,), outline=K, width=5),
                                         cv.line([(x - 6, y + 24), (x + 6, y + 24)], K, 4)))
    glyph("ic_star", lambda cv, x, y: cv.poly([(x + 26 * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
                                                y + 26 * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)],
                                              fill=hexc("E3A53C") + (255,), outline=K, width=4))
    glyph("ic_lock", lambda cv, x, y: (cv.poly(rrect(x - 22, y - 4, x + 22, y + 28, 5), fill=hexc("C99A5C") + (255,), outline=K, width=5),
                                        cv.line([(x - 12, y - 4), (x - 12, y - 16), (x - 4, y - 26), (x + 4, y - 26), (x + 12, y - 16), (x + 12, y - 4)], K, 6)))


# ---------------------------------------------------------------- menus and title

def menu_glyphs():
    """Ink glyphs for the pause menu, settings rows, the day and case cards and the summary."""
    K = INK + (255,)
    P = (250, 244, 232, 255)
    R = hexc("C9483A") + (255,)
    G = hexc("4F8F47") + (255,)

    def glyph(name, draw, s=96):
        cv = Canvas(s, s, ss=4, mode="RGBA", bg=(0, 0, 0, 0))
        draw(cv, s / 2, s / 2)
        save(cv.result(), name)

    def music(cv, x, y):
        cv.line([(x - 12, y + 18), (x - 12, y - 22), (x + 20, y - 30), (x + 20, y + 10)], K, 6)
        cv.line([(x - 12, y - 10), (x + 20, y - 18)], K, 6)
        cv.ellipse(x - 20, y + 20, 10, 8, fill=K, rot=-0.4)
        cv.ellipse(x + 12, y + 12, 10, 8, fill=K, rot=-0.4)

    def speaker(cv, x, y):
        cv.poly([(x - 28, y - 9), (x - 15, y - 9), (x - 1, y - 24), (x - 1, y + 24), (x - 15, y + 9), (x - 28, y + 9)], fill=K)
        for r in (12, 22):
            pts = [(x + 2 + r * math.cos(a), y + r * math.sin(a)) for a in [(-0.9 + 1.8 * i / 12) for i in range(13)]]
            cv.line(pts, K, 5)

    def mic(cv, x, y):
        cv.poly(rrect(x - 10, y - 30, x + 10, y + 6, 10), fill=K)
        pts = [(x + 18 * math.cos(a), y - 4 + 18 * math.sin(a)) for a in [(0.1 + 2.94 * i / 14) for i in range(15)]]
        cv.line(pts, K, 5)
        cv.line([(x, y + 14), (x, y + 26)], K, 5)
        cv.line([(x - 12, y + 27), (x + 12, y + 27)], K, 5)

    def mouse(cv, x, y):
        cv.poly(rrect(x - 16, y - 26, x + 16, y + 26, 15), outline=K, width=5)
        cv.line([(x, y - 26), (x, y - 8)], K, 4)
        cv.line([(x - 16, y - 8), (x + 16, y - 8)], K, 4)
        cv.line([(x - 34, y), (x - 24, y - 7)], K, 4)
        cv.line([(x - 34, y), (x - 24, y + 7)], K, 4)
        cv.line([(x + 34, y), (x + 24, y - 7)], K, 4)
        cv.line([(x + 34, y), (x + 24, y + 7)], K, 4)

    def clock(cv, x, y):
        cv.ellipse(x, y, 30, 30, fill=P, outline=K, width=6)
        cv.line([(x, y - 18), (x, y), (x + 13, y + 8)], K, 6)

    def pause(cv, x, y):
        cv.poly(rrect(x - 20, y - 26, x - 6, y + 26, 4), fill=K)
        cv.poly(rrect(x + 6, y - 26, x + 20, y + 26, 4), fill=K)

    def play(cv, x, y, ink=K):
        cv.poly([(x - 16, y - 26), (x + 24, y), (x - 16, y + 26)], fill=ink)

    def gear(cv, x, y):
        teeth = []
        for i in range(16):
            a = i * math.pi / 8
            r = 31 if i % 2 == 0 else 23
            teeth.append((x + r * math.cos(a - 0.12), y + r * math.sin(a - 0.12)))
            teeth.append((x + r * math.cos(a + 0.12), y + r * math.sin(a + 0.12)))
        cv.poly(teeth, fill=K)
        cv.ellipse(x, y, 10, 10, fill=P)

    def exit_door(cv, x, y, ink=K):
        cv.line([(x - 4, y - 28), (x - 26, y - 28), (x - 26, y + 28), (x - 4, y + 28)], ink, 6)
        cv.line([(x - 12, y), (x + 26, y)], ink, 6)
        cv.line([(x + 14, y - 12), (x + 26, y), (x + 14, y + 12)], ink, 6)

    def check(cv, x, y):
        cv.line([(x - 24, y + 2), (x - 8, y + 20), (x + 26, y - 20)], G, 10)

    def cross(cv, x, y):
        cv.line([(x - 20, y - 20), (x + 20, y + 20)], R, 10)
        cv.line([(x + 20, y - 20), (x - 20, y + 20)], R, 10)

    def case(cv, x, y):
        cv.poly([(x - 32, y - 20), (x - 12, y - 20), (x - 6, y - 12), (x + 32, y - 12), (x + 32, y + 26), (x - 32, y + 26)],
                fill=hexc("C99A5C") + (255,), outline=K, width=5)
        cv.line([(x - 32, y - 4), (x + 32, y - 4)], K, 4)

    def globe(cv, x, y):
        cv.ellipse(x, y, 29, 29, outline=K, width=5)
        cv.ellipse(x, y, 12, 29, outline=K, width=4)
        cv.line([(x - 29, y), (x + 29, y)], K, 4)
        for dy in (-15, 15):
            half = math.sqrt(29 ** 2 - dy ** 2) - 3
            cv.line([(x - half, y + dy), (x + half, y + dy)], K, 3)

    def screen(cv, x, y):
        # Four corners pulling apart: fill the screen.
        for sx in (-1, 1):
            for sy in (-1, 1):
                cv.line([(x + sx * 28, y + sy * 8), (x + sx * 28, y + sy * 24), (x + sx * 12, y + sy * 24)], K, 7)
        cv.poly([(x - 13, y - 9), (x + 13, y - 9), (x + 13, y + 9), (x - 13, y + 9)], fill=hexc("C99A5C") + (255,), outline=K, width=5)

    def save_picture(cv, x, y):
        # An arrow down into a tray.
        cv.line([(x, y - 28), (x, y + 8)], K, 7)
        cv.line([(x - 14, y - 5), (x, y + 9), (x + 14, y - 5)], K, 7)
        cv.line([(x - 27, y + 8), (x - 27, y + 26), (x + 27, y + 26), (x + 27, y + 8)], K, 7)

    for name, fn in (("ic_music", music), ("ic_sfx", speaker), ("ic_voice", mic), ("ic_mouse", mouse), ("ic_clock", clock),
                     ("ic_pause", pause), ("ic_play", play), ("ic_gear", gear), ("ic_exit", exit_door), ("ic_check", check),
                     ("ic_cross", cross), ("ic_case", case), ("ic_globe", globe), ("ic_screen", screen), ("ic_save", save_picture)):
        glyph(name, fn)
    # The same in the colour of the words, for the green, red and blue buttons (PauseMenuView.MenuButton).
    glyph("ic_play_light", lambda cv, x, y: play(cv, x, y, P))
    glyph("ic_exit_light", lambda cv, x, y: exit_door(cv, x, y, P))


def title_icons():
    """The title menu's icons (start, choose a day, training, story, case files, settings, quit): cream with a thick ink line and
    an offset ink shadow, like the logo's letters."""
    K = INK + (255,)
    C = (248, 239, 218, 255)

    def sticker(name, draw, s=112):
        cv = Canvas(s, s, ss=4, mode="RGBA", bg=(0, 0, 0, 0))
        draw(cv, s / 2 + 2, s / 2 + 3, K, K)      # the shadow
        draw(cv, s / 2 - 3, s / 2 - 3, C, K)
        save(cv.result(), name)

    def play(cv, x, y, fill, ink):
        cv.poly([(x - 22, y - 32), (x + 32, y), (x - 22, y + 32)], fill=fill, outline=ink, width=6)

    def folder(cv, x, y, fill, ink):
        cv.poly([(x - 36, y - 26), (x - 12, y - 26), (x - 4, y - 16), (x + 36, y - 16), (x + 36, y + 28), (x - 36, y + 28)],
                fill=fill, outline=ink, width=8)
        cv.line([(x - 36, y - 4), (x + 36, y - 4)], ink, 6)

    def gear(cv, x, y, fill, ink):
        teeth = []
        for i in range(16):
            a = i * math.pi / 8
            r = 37 if i % 2 == 0 else 27
            teeth.append((x + r * math.cos(a - 0.13), y + r * math.sin(a - 0.13)))
            teeth.append((x + r * math.cos(a + 0.13), y + r * math.sin(a + 0.13)))
        cv.poly(teeth, fill=fill, outline=ink, width=7)
        cv.ellipse(x, y, 11, 11, fill=ink)

    def door(cv, x, y, fill, ink):
        for col, wd in ((ink, 17), (fill, 7)):
            cv.line([(x - 2, y - 30), (x - 30, y - 30), (x - 30, y + 30), (x - 2, y + 30)], col, wd)
            cv.line([(x - 14, y), (x + 30, y)], col, wd)
            cv.line([(x + 16, y - 15), (x + 31, y), (x + 16, y + 15)], col, wd)

    def calendar(cv, x, y, fill, ink):
        # A wall-calendar page: a red band with two rings, and the days as dots.
        cv.poly([(x - 34, y - 26), (x + 34, y - 26), (x + 34, y + 32), (x - 34, y + 32)], fill=fill, outline=ink, width=8)
        cv.poly([(x - 34, y - 26), (x + 34, y - 26), (x + 34, y - 8), (x - 34, y - 8)],
                fill=(hexc("C9483A") + (255,)) if fill != ink else ink, outline=ink, width=8)
        for rx in (-18, 18):
            cv.line([(x + rx, y - 36), (x + rx, y - 18)], ink, 9)
        for row in (6, 21):
            for col in (-19, 0, 19):
                cv.ellipse(x + col, y + row, 5, 5, fill=ink)

    def book(cv, x, y, fill, ink):
        # An open book: two pages rising from the spine, a few lines of text on each.
        for side in (-1, 1):
            cv.poly([(x, y - 18), (x + side * 16, y - 27), (x + side * 38, y - 25), (x + side * 38, y + 22),
                     (x + side * 16, y + 20), (x, y + 29)], fill=fill, outline=ink, width=8)
            for row in (-11, 1, 13):
                cv.line([(x + side * 13, y + row - 1), (x + side * 28, y + row - 2)], ink, 5)

    def target(cv, x, y, fill, ink):
        # A practice target: the red bull's-eye in two rings.
        cv.ellipse(x, y, 36, 36, fill=fill, outline=ink, width=8)
        cv.ellipse(x, y, 21, 21, fill=fill, outline=ink, width=7)
        cv.ellipse(x, y, 9, 9, fill=(hexc("C9483A") + (255,)) if fill != ink else ink)

    for name, fn in (("mi_play", play), ("mi_folder", folder), ("mi_gear", gear), ("mi_exit", door), ("mi_calendar", calendar),
                     ("mi_book", book), ("mi_target", target)):
        sticker(name, fn)


def gradients():
    """Left-to-right shade behind the title menu, so text stays readable over the room."""
    w, h = 512, 8
    x = np.linspace(0, 1, w)
    alpha = (0.82 * (1 - x) ** 1.6 * 255).astype(np.uint8)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., :3] = (20, 14, 22)
    img[..., 3] = alpha[None, :]
    save(Image.fromarray(img, "RGBA"), "grad_left")


def title_logo():
    """The title, DON'T / CALL ME!, as a chunky inked sticker: cream letters with a thick ink line,
    a red offset shadow with halftone dots, and a ringing red handset jumping off the corner."""
    ss = 2
    font_file = font_path("DoHyeon-Regular.ttf")
    cream, red, dark_red = (248, 239, 218, 255), hexc("C9483A") + (255,), hexc("8E2E24") + (255,)
    ink = INK + (255,)
    stroke = 13 * ss
    shadow = (24 * ss, 26 * ss)

    def word(text, size, angle, face=None, fill=None, shadow_fill=None):
        font = ImageFont.truetype(face or font_file, size * ss)
        probe = ImageDraw.Draw(Image.new("L", (8, 8)))
        x0, y0, x1, y1 = probe.textbbox((0, 0), text, font=font, stroke_width=stroke)
        pad = 30 * ss
        w, h = x1 - x0 + 2 * pad + shadow[0], y1 - y0 + 2 * pad + shadow[1]
        at = (pad - x0, pad - y0)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        sx, sy = at[0] + shadow[0], at[1] + shadow[1]
        d.text((sx, sy), text, font=font, fill=shadow_fill or red, stroke_width=stroke, stroke_fill=ink)
        # Halftone dots on the part of the shadow the letters leave visible, denser towards the bottom.
        shadow_fill = Image.new("L", (w, h), 0)
        ImageDraw.Draw(shadow_fill).text((sx, sy), text, font=font, fill=255)
        front = Image.new("L", (w, h), 0)
        ImageDraw.Draw(front).text(at, text, font=font, fill=255, stroke_width=stroke)
        dots = Image.new("L", (w, h), 0)
        dd = ImageDraw.Draw(dots)
        step = 11 * ss
        for yy in range(0, h, step):
            for xx in range(((yy // step) % 2) * step // 2, w, step):
                r = (1.4 + 3.0 * (yy / h)) * ss
                dd.ellipse([xx - r, yy - r, xx + r, yy + r], fill=255)
        mask = np.minimum(np.asarray(shadow_fill), np.asarray(dots)).astype(np.float32)
        mask *= 1.0 - np.asarray(front, dtype=np.float32) / 255.0
        dot_layer = Image.new("RGBA", (w, h), dark_red)
        dot_layer.putalpha(Image.fromarray(mask.astype(np.uint8)))
        img.alpha_composite(dot_layer)
        d.text(at, text, font=font, fill=fill or cream, stroke_width=stroke, stroke_fill=ink)
        return img.rotate(angle, resample=Image.BICUBIC, expand=True)

    top = word("DON'T", 205, 4)
    # One piece, so CALL and ME! share a baseline and a tilt.
    bottom = word("CALL ME!", 300, -3)
    bottom_w = bottom.width
    # A retro desk telephone (the ☎ dingbat) ringing off the corner; a drawn handset if the font is missing.
    phone_face = next((f for f in ("/System/Library/Fonts/Supplemental/ZapfDingbats.ttf", "/System/Library/Fonts/Apple Symbols.ttf")
                       if os.path.exists(f)), None)
    phone = word("\u260E", 150, 14, face=phone_face, fill=red, shadow_fill=INK + (255,)) if phone_face else None
    W = max(top.width + (phone.width if phone else 0) + 40 * ss, bottom_w + 60 * ss)
    H = top.height + bottom.height - 95 * ss
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(top, (20 * ss, 30 * ss))
    y = top.height - 75 * ss
    x = (W - bottom_w) // 2 + 30 * ss
    out.alpha_composite(bottom, (x, y))
    cv = Canvas(W // ss, H // ss, ss=ss, mode="RGBA", bg=(0, 0, 0, 0))
    if phone is not None:
        px, py = top.width + 10 * ss, 0
        out.alpha_composite(phone, (px, py))
        hx, hy = (px + phone.width * 0.48) / ss, (py + phone.height * 0.5) / ss
    else:
        hx, hy = top.width // ss + 95, top.height // ss * 0.5
        handset(cv, hx, hy, 70, red, rot=-0.5)
    # Ringing lines on both sides.
    for r in (88, 112):
        for base in (-0.95, 2.35):
            pts = [(hx + r * math.cos(base + 0.62 * i / 10), hy + r * math.sin(base + 0.62 * i / 10)) for i in range(11)]
            cv.line(pts, ink, 9)
    out.alpha_composite(cv.img.resize((W, H)))
    out = out.crop(out.getbbox())
    out = out.resize((out.width // ss, out.height // ss), Image.LANCZOS)
    save(out, "title_logo")


# ---------------------------------------------------------------- contacts that are not people

# The people (pt_*), the video call frames (vc_*) and the photographs are drawn by portrait_art.py.


def portraits():
    """The pictures of contacts that are not a person: the courier, the shop and the Story's offices."""
    s = 192
    # Notice channels in Chats: the courier (a parcel on navy) and the shop (a star on orange).
    cv = Canvas(s, s, ss=3, bg=hexc("2F4A6E"))
    cv.poly(rrect(48, 62, 144, 140, 8), fill=hexc("D9A766"), outline=INK, width=5)
    cv.line([(48, 92), (144, 92)], INK, 4)
    cv.rect(86, 62, 106, 104, fill=hexc("F4EAD2"), outline=INK, width=3)
    save(cv.result(), "av_courier")
    cv = Canvas(s, s, ss=3, bg=hexc("E0703A"))
    star = [(96 + 58 * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
             100 + 58 * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    cv.poly(star, fill=hexc("FBF4E4"), outline=INK, width=5)
    save(cv.result(), "av_shop")
    story_signs()


def story_signs():
    """The Story's contacts that are an office, not a person: Nuri Bank, the police (112) and the FSS (1332)."""
    s = 192
    cream = hexc("F4EAD2")
    cv = Canvas(s, s, ss=3, bg=hexc("2F7A6A"))
    cv.poly([(40, 80), (96, 42), (152, 80)], fill=cream, outline=INK, width=5)
    for x in (55, 83, 109, 137):
        cv.poly(rrect(x - 7, 86, x + 7, 128, 2), fill=cream, outline=INK, width=4)
    cv.poly(rrect(40, 130, 152, 146, 3), fill=cream, outline=INK, width=5)
    save(cv.result(), "av_st_bank")
    cv = Canvas(s, s, ss=3, bg=hexc("2E3F66"))
    cv.poly([(96, 36), (146, 54), (143, 100), (126, 132), (96, 154), (66, 132), (49, 100), (46, 54)], fill=hexc("E3A53C"), outline=INK, width=6)
    star = [(96 + 36 * math.cos(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
             93 + 36 * math.sin(-math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    cv.poly(star, fill=cream, outline=INK, width=4)
    save(cv.result(), "av_st_police")
    cv = Canvas(s, s, ss=3, bg=hexc("6B4A5E"))
    cv.line([(96, 48), (96, 138)], INK, 14)
    cv.line([(52, 66), (140, 66)], INK, 14)
    cv.line([(66, 142), (126, 142)], INK, 18)
    cv.line([(96, 48), (96, 138)], cream, 6)
    cv.line([(52, 66), (140, 66)], cream, 6)
    cv.line([(66, 142), (126, 142)], cream, 9)
    for x in (54, 138):
        cv.line([(x, 66), (x - 18, 102)], cream, 4)
        cv.line([(x, 66), (x + 18, 102)], cream, 4)
        cv.poly([(x - 24, 102), (x + 24, 102), (x + 13, 119), (x - 13, 119)], fill=cream, outline=INK, width=4)
    save(cv.result(), "av_st_fss")


# ---------------------------------------------------------------- documents and the calendar

def crop_atlas(tex, key, atlas_name, out_name, scale=1.0):
    return crop_image(Image.open(os.path.join(TEX_OUT, tex + ".png")).convert("RGB"), key, atlas_name, out_name, scale)


def crop_image(img, key, atlas_name, out_name, scale=1.0):
    x0, y0, x1, y1 = atlas.ATLASES[atlas_name][key]
    part = img.crop((x0, y0, x1, y1))
    if scale != 1.0:
        part = part.resize((int(part.width * scale), int(part.height * scale)), Image.LANCZOS)
    return save(part, out_name)


def print_only(img, paper):
    """A picture without the paper it is printed on: laid on that colour it looks as it did, and
    a highlighter's stroke between the two shows through the paper but not through the print."""
    rgb, base = np.asarray(img.convert("RGB")).astype(np.float32), np.array(paper, np.float32)
    alpha = np.clip(1.0 - (rgb / base).min(axis=2), 0.0, 1.0)
    ink = np.where(alpha[..., None] > 0.004, base + (rgb - base) / np.maximum(alpha, 0.004)[..., None], np.array(INK, np.float32))
    out = np.concatenate([np.clip(ink, 0, 255), alpha[..., None] * 255.0], axis=2)
    return Image.fromarray(np.round(out).astype(np.uint8), "RGBA")


def documents():
    crop_atlas("T_Notes_Atlas", "receipt", "notes", "doc_receipt")
    # The same close-ups written in Korean; ContentBuilder picks "<name>_ko" for the Korean days.
    crop_image(tex_prints.notes_image("ko"), "receipt", "notes", "doc_receipt_ko")
    # The wall calendar, its print only: the panel lays it on paper with today marked under it. "moved" is for Day 3's
    # dentist case, when Jiwoo has moved the appointment: the 8th crossed out, the 22nd circled.
    for name, how in (("board_calendar", {}), ("board_calendar_ko", {"lang": "ko"}), ("board_calendar_moved", {"dentist_moved_to": 22}),
                      ("board_calendar_moved_ko", {"lang": "ko", "dentist_moved_to": 22})):
        save(print_only(tex_prints.calendar_image(**how), tex_prints.CALENDAR_PAPER), name)

    # Stamps (the Korean one is for the Korean days' bill).
    for name, text, col in (("stamp_paid", "PAID", hexc("B8453A")), ("stamp_paid_ko", "납부완료", hexc("B8453A")),
                            ("stamp_overdue", "OVERDUE", hexc("B8453A"))):
        cv = Canvas(300, 130, ss=3, mode="RGBA", bg=(0, 0, 0, 0))
        cv.poly(rrect(8, 8, 292, 122, 16), outline=col + (255,), width=8)
        cv.poly(rrect(20, 20, 280, 110, 10), outline=col + (255,), width=3)
        if name.endswith("_ko"):
            cv.text((150, 64), text, cv.font("NanumGothic-ExtraBold.ttf", 54), col + (255,), anchor="mm")
        else:
            cv.text((150, 66), text, cv.font("Arial Black.ttf", 52 if len(text) < 6 else 40), col + (255,), anchor="mm")
        img = cv.result()
        arr = np.asarray(img).astype(np.float32)
        arr[..., 3] *= 0.88 + 0.12 * np.random.default_rng(3).random(arr.shape[:2])
        save(Image.fromarray(arr.astype(np.uint8), "RGBA").rotate(-8, expand=True, resample=Image.BICUBIC), name)

    # The newspaper's standing photo; the cases' own are in StreamingAssets (news_photos.py).
    from news_photos import printed
    save(printed("transfer", 900, 570).resize((600, 380), Image.LANCZOS), "news_photo")


def laptop():
    """
    The laptop that CheckFirst is open on (Panels.uss, .computer): its lid as the phone's case is painted, black glass
    round the screen with the lens on top, and the hinge under it. The page lies over the middle.
    """
    w, h, ss = 1252, 872, 2             # the panel is 1240 x 860; the rest is its shadow
    W, H = w * ss, h * ss
    rng = np.random.default_rng(71)
    case, light, dark = "4C4657", "6B6478", "332E3D"

    def P(pts):
        return [(x * ss, y * ss) for x, y in pts]

    def mask(pts):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(P(pts), fill=255)
        return np.asarray(m).astype(np.float32)[..., None] / 255.0

    lid, glass_edge = rrect(4, 4, 1236, 856, 30, n=20), rrect(15, 15, 1225, 832, 20, n=20)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / ss
    dry = np.asarray(Image.fromarray((brush_mask(w, h, 71, 0.05) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255.0
    out = np.zeros((H, W, 3), np.float32) + np.array(hexc(case), np.float32)
    out = painted(out, hexc(light), 0.5 + (9 - np.minimum(xx - 4, yy - 4)) / 12.0 - np.clip((xx - 700) / 900.0, 0, 1), dry, 0.55, 0.06)
    out = painted(out, hexc(dark), 0.5 + (np.maximum(xx - 1236, (yy - 856) * 0.8) + 8) / 12.0, dry, 0.5, 0.06)
    glass = np.zeros_like(out) + np.array(hexc("26222C"), np.float32)
    glass = painted(glass, hexc("413B4A"), 0.5 + (150 - (xx - 15) * 0.35 - (yy - 15)) / 90.0, dry, 0.6, 0.05)
    m = mask(glass_edge)
    out = out * (1 - m) + glass * m
    body = mask(lid)
    shade = mask([(x + 7, y + 9) for x, y in lid]) * (1 - body)
    out = out * body + np.array(SHADOW[:3], np.float32) * (1 - body)
    alpha = np.maximum(body, shade * (SHADOW[3] / 255.0))
    img = Image.fromarray(np.dstack([np.clip(out, 0, 255), np.clip(alpha[..., 0], 0, 1) * 255]).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    # The hinge, and the notch one opens it by.
    d.polygon(P(rrect(430, 838, 810, 856, 7)), fill=hexc(dark) + (255,))
    pen(img, rrect(430, 838, 810, 856, 7), 2.2, INK + (255,), rng, ss, 0.4)
    d = ImageDraw.Draw(img)
    # The lens, with the light beside it.
    d.ellipse([615 * ss, 20 * ss, 626 * ss, 31 * ss], fill=hexc("4A5570") + (255,))
    d.ellipse([618 * ss, 22 * ss, 621.5 * ss, 25.5 * ss], fill=hexc("C9D2DA") + (255,))
    d.ellipse([636 * ss, 23.5 * ss, 640 * ss, 27.5 * ss], fill=hexc("7FA58A") + (255,))
    # Rubbed corners and short scratches on the lid.
    for x, y in ((12, 60), (60, 9), (1180, 9), (1231, 130), (9, 700), (90, 846), (1130, 848), (1230, 760), (300, 845), (980, 847)):
        x, y, a, n = x + rng.uniform(-6, 6), y + rng.uniform(-3, 3), rng.uniform(-0.3, 0.3) + (1.57 if x < 20 or x > 1220 else 0), rng.uniform(7, 20)
        pen(img, [(x, y), (x + n * math.cos(a), y + n * math.sin(a))], 1.6, hexc(light) + (190,), rng, ss, 0.3, closed=False)
    pen(img, glass_edge, 2.2, INK + (255,), rng, ss, 0.4)
    pen(img, lid, 4.6, INK + (255,), rng, ss, 0.5)
    save(img.resize((w, h), Image.LANCZOS), "laptop")


# ---------------------------------------------------------------- desk drawer

def drawer():
    """The open desk drawer from above, as large as its panel: a wooden rim, a darker floor of
    three boards with inked grain, the shadow of the walls, and what gathers in a corner."""
    w, h, rim = 1240, 900, 20
    rng = np.random.default_rng(83)
    floor, dark, light = hexc("8C5E3B"), hexc("5F3B22"), hexc("A97C50")
    cv = Canvas(w, h, ss=2, mode="RGBA", bg=floor + (255,))

    boards = 3
    bh = (h - rim * 2) / boards
    for b in range(boards):
        y0 = rim + b * bh
        cv.rect(0, y0, w, y0 + bh, fill=shade(floor, (1.03, 0.96, 1.0)[b]) + (255,))
        # The grain bends round a knot or two and closes in long flat arches at the heart.
        knots = [(rng.uniform(320, w - 160), y0 + rng.uniform(0.3, 0.7) * bh, rng.uniform(9, 15))]
        heart, axis, reach = rng.uniform(200, w - 200), y0 + bh * rng.uniform(0.42, 0.58), rng.uniform(560, 760)

        def bend(x, y):
            for kx, ky, kr in knots:
                pull = math.exp(-((x - kx) / (kr * 5.0)) ** 2) * math.exp(-((y - ky) / (kr * 3.4)) ** 2)
                y += (1 if y >= ky else -1) * pull * kr * 1.5
            return y

        lines = 15
        for i in range(lines):
            v = y0 + (i + 0.5 + rng.uniform(-0.28, 0.28)) * bh / lines
            off = (v - axis) / bh
            x = rng.uniform(-60, 40)
            phase = rng.uniform(0, 6.28)
            while x < w:
                length = rng.uniform(140, 520)
                pts = []
                for px in np.arange(x, x + length, 7.0):
                    # Nearer the axis the lines pinch together away from the heart.
                    squeeze = 1.0 - 0.34 * math.exp(-((px - heart) / reach) ** 2)
                    pts.append((px, bend(px, axis + off * bh * (0.72 + 0.28 / squeeze) + 2.6 * math.sin(px * 0.0085 + phase))))
                pts = [q for q in pts if y0 + 3 < q[1] < y0 + bh - 3]
                if len(pts) > 2:
                    tone = mix(floor, dark, rng.uniform(0.45, 0.85))
                    ink_stroke(cv, pts, tone + (255,), rng.uniform(1.2, 2.5), rng, amp=0.5)
                x += length + rng.uniform(14, 90)
        for kx, ky, kr in knots:
            for ring, k in ((1.9, 0.5), (1.35, 0.7), (0.8, 0.95)):
                cv.ellipse(kx, ky, kr * ring, kr * ring * 0.52, outline=mix(floor, dark, k) + (255,), width=1.8)
            cv.ellipse(kx, ky, kr * 0.45, kr * 0.25, fill=dark + (255,))
        if b:
            joint = [(0, y0), (w, y0)]
            cv.line(wobble([(x, y + 2.6) for x, y in joint], 0.5, rng), light + (255,), 1.6)
            cv.line(wobble(joint, 0.6, rng), INK + (255,), 2.6)

    # The walls' shadow on the floor: one flat step, wide under the top and the left wall.
    dusk = Canvas(w, h, ss=2, mode="RGBA", bg=(0, 0, 0, 0))
    edge = wobble([(rim + 17, h), (rim + 17, rim + 20), (w, rim + 20)], 1.0, rng, step=9.0)
    dusk.poly([(0, h), (0, 0), (w, 0)] + edge[::-1], fill=(30, 14, 22, 92))

    # What gathers in a drawer: a pencil, an eraser, two paper clips, and what a small paper leaves in sight: a ruler,
    # a roll of tape, two coins and a rubber band.
    things, shade_ = Canvas(w, h, ss=2, mode="RGBA", bg=(0, 0, 0, 0)), Canvas(w, h, ss=2, mode="RGBA", bg=(0, 0, 0, 0))

    def turned(pts, cx, cy, deg):
        a = math.radians(deg)
        return [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]

    def piece(pts, fill, cx, cy, deg, width=2.8, cast=True):
        q = turned(pts, cx, cy, deg)
        if cast:
            shade_.poly([(x + 5, y + 7) for x, y in q], fill=(30, 14, 22, 120))
        things.poly(wobble(q + [q[0]], 0.35, rng, step=6.0), fill=fill + (255,))
        things.line(wobble(q + [q[0]], 0.35, rng, step=6.0), INK + (255,), width)

    cx, cy, deg = 150, 742, -34
    piece([(-104, -8), (70, -8), (102, 0), (70, 8), (-104, 8)], hexc("E2A63C"), cx, cy, deg)
    piece([(70, -8), (102, 0), (70, 8)], hexc("EBCB98"), cx, cy, deg, 2.2, cast=False)
    piece([(92, -2.6), (102, 0), (92, 2.6)], INK, cx, cy, deg, 1.4, cast=False)
    piece([(-104, -8), (-82, -8), (-82, 8), (-104, 8)], hexc("A9AEB6"), cx, cy, deg, 2.2, cast=False)
    piece([(-122, -7.4), (-104, -8), (-104, 8), (-122, 7.4)], hexc("D98078"), cx, cy, deg, 2.4)
    things.line(turned([(-80, -2.6), (70, -2.6)], cx, cy, deg), hexc("F3CB72") + (255,), 2.4, caps=False)
    things.line(turned([(-80, 3.2), (70, 3.2)], cx, cy, deg), hexc("B47C22") + (255,), 1.8, caps=False)

    piece(rrect(-33, -19, 33, 19, 5), hexc("F1ECE0"), 226, 806, 14)
    piece([(-33, -19), (13, -19), (13, 19), (-33, 19)], hexc("53709B"), 226, 806, 14, 2.4, cast=False)
    things.line(turned([(-24, -7), (5, -7)], 226, 806, 14), hexc("DCE4F0") + (255,), 2.4)

    for cx, cy, deg, s in ((84, 640, 28, 1.0), (124, 612, 104, 0.92)):
        loop = []
        for x0, y0, r, a0, a1 in ((-20, 0, 10, 90, 270), (20, 0, 10, -90, 90), (-13, 0, 6.6, 90, 270), (13, 1, 6.6, -90, 60)):
            loop += [(x0 * s + r * s * math.cos(math.radians(a0 + (a1 - a0) * i / 14)),
                      y0 * s + r * s * math.sin(math.radians(a0 + (a1 - a0) * i / 14))) for i in range(15)]
        q = turned(loop, cx, cy, deg)
        shade_.line([(x + 3, y + 4) for x, y in q], (30, 14, 22, 110), 4.6)
        things.line(q, INK + (255,), 5.6)
        things.line(q, hexc("C3C8D0") + (255,), 2.6)

    # The ruler lies askew: ticks along its upper edge, a longer one every fifth, and a hole at the end.
    cx, cy, deg = 716, 640, -7
    piece(rrect(-250, -27, 250, 27, 6), hexc("D9B878"), cx, cy, deg)
    things.line(turned([(-243, -13), (243, -13)], cx, cy, deg), hexc("E9CE97") + (255,), 5.0, caps=False)
    for i in range(46):
        x = -226 + i * 10
        things.line(turned([(x, -26), (x, -8 if i % 5 == 0 else -16)], cx, cy, deg), hexc("5F3B22") + (255,), 2.0 if i % 5 == 0 else 1.4, caps=False)
    things.poly(turned([(236 + 6 * math.cos(t), 8 + 6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 20)], cx, cy, deg), fill=INK + (255,))

    def disc(x, y, r, fill, width=2.8):
        round_ = [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)]
        things.poly(round_, fill=fill + (255,))
        things.line(wobble(round_, 0.35, rng, step=6.0), INK + (255,), width)

    # A roll of paper tape, seen from above, with its end sticking out.
    cx, cy = 1066, 548
    shade_.ellipse(cx + 6, cy + 8, 54, 54, fill=(30, 14, 22, 120))
    piece([(-6, -54), (58, -54), (64, -46), (58, -40), (6, -40)], hexc("8FB3A6"), cx, cy, 0, 2.4)
    disc(cx, cy, 54, hexc("8FB3A6"))
    for r in (47, 41):
        things.ellipse(cx, cy, r, r, outline=hexc("6E9488") + (255,), width=1.6)
    disc(cx, cy, 34, hexc("CFAE7E"))
    disc(cx, cy, 27, hexc("6B452B"), 2.4)
    things.poly([(cx + 27 * math.cos(t), cy + 27 * math.sin(t)) for t in np.linspace(2.6, 5.2, 24)] + [(cx + 21 * math.cos(t), cy + 23 * math.sin(t)) for t in np.linspace(5.2, 2.6, 24)],
                fill=hexc("4A2D1D") + (255,))

    # Two coins, one half over the other.
    for x, y, r, fill, rim_, mark, worth in ((430, 716, 25, "B9774A", "D49A69", "7E4826", "10"), (466, 694, 29, "C5C9CF", "E4E7EA", "767C86", "500")):
        shade_.ellipse(x + 4, y + 6, r, r, fill=(30, 14, 22, 120))
        disc(x, y, r, hexc(fill), 2.6)
        things.ellipse(x, y, r * 0.8, r * 0.8, outline=hexc(rim_) + (255,), width=1.8)
        things.text((x, y), worth, things.font("DoHyeon-Regular.ttf", r * 0.86), hexc(mark) + (255,), anchor="mm")

    # A rubber band where it fell.
    band = [(968 + 50 * math.cos(t) + 7 * math.cos(2 * t + 0.5), 726 + 22 * math.sin(t) + 6 * math.sin(2 * t + 1.1)) for t in np.linspace(0, 2 * math.pi, 60)]
    shade_.line([(x + 3, y + 4) for x, y in band], (30, 14, 22, 110), 4.4)
    things.line(band, INK + (255,), 7.0)
    things.line(band, hexc("C8574A") + (255,), 3.6)

    out = cv.result()
    out.alpha_composite(dusk.result())
    out.alpha_composite(shade_.result())
    out.alpha_composite(things.result())

    # The rim: four walls seen from above, mitred at the corners.
    walls = Canvas(w, h, ss=2, mode="RGBA", bg=(0, 0, 0, 0))
    wood = hexc("BC8A57")
    inner = [(rim, rim), (w - rim, rim), (w - rim, h - rim), (rim, h - rim)]
    outer = [(0, 0), (w, 0), (w, h), (0, h)]
    for i, k in enumerate((1.08, 0.94, 0.88, 1.02)):
        j = (i + 1) % 4
        walls.poly([outer[i], outer[j], inner[j], inner[i]], fill=shade(wood, k) + (255,))
        (ax, ay), (bx, by) = outer[i], outer[j]
        for t in (0.34, 0.68):
            ox, oy = (0, rim * t) if i == 0 else (-rim * t, 0) if i == 1 else (0, -rim * t) if i == 2 else (rim * t, 0)
            x = rng.uniform(0.02, 0.08)
            while x < 0.95:
                e = min(0.98, x + rng.uniform(0.08, 0.3))
                ink_stroke(walls, [(ax + (bx - ax) * u + ox, ay + (by - ay) * u + oy) for u in np.linspace(x, e, 24)],
                           shade(wood, k * 0.74) + (255,), 1.6, rng, amp=0.6)
                x = e + rng.uniform(0.02, 0.07)
    for a, b in zip(outer, inner):
        walls.line([a, b], INK + (255,), 2.2)
    walls.line(wobble(inner + [inner[0]], 0.6, rng, step=8.0), INK + (255,), 3.6)
    out.alpha_composite(walls.result())
    save(out.convert("RGB"), "drawer_inside")


def drawer_papers():
    """The sheets of the papers in it (DocumentKind): the gas bill and the courier's slip carry their company's colour
    and mark on a band at the top, the lease a contract's thin double border, and the landlord's seal in red."""
    def headed(name, colour, mark, seed):
        w, h, m = 220, 190, 10
        x0, y0, x1, y1, line = m, m, w - m - 4, h - m - 5, 58
        ss = 3
        img = framed(w, h, PAPER_LIGHT, radius=10, ink_w=3, shadow=(4, 5), seed=seed).resize((w * ss, h * ss), Image.LANCZOS)
        # The band lies inside the sheet's outline, which is drawn over it again.
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).polygon([(x * ss, y * ss) for x, y in rrect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, 9)], fill=255)
        ImageDraw.Draw(mask).rectangle([0, line * ss, img.width, img.height], fill=0)
        img.paste(Image.new("RGBA", img.size, colour + (255,)), (0, 0), mask)
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(seed)
        rim = wobble(rrect(x0, y0, x1, y1, 10), 0.9, rng, step=3)
        for pts in (rim + [rim[0]], [(x0, line), (x1, line)]):
            d.line([(x * ss, y * ss) for x, y in pts], fill=INK + (255,), width=3 * ss, joint="curve")
        cv = Canvas(w, h, ss=ss, mode="RGBA", bg=(0, 0, 0, 0))
        mark(cv, 40, 34)
        img.alpha_composite(cv.img)
        save(img.resize((w, h), Image.LANCZOS), name, (66, 66, 40, 40))

    def flame(cv, x, y):
        outer = [(1, -18), (1, -18), (5, -9), (11, -2), (11, 9), (4, 16), (-6, 15), (-12, 7), (-10, -3), (-6, -6), (-4, -2), (-2, -9)]
        inner = [(1, -5), (1, -5), (6, 3), (5, 11), (0, 13), (-5, 10), (-5, 4)]
        for pts, fill in ((outer, hexc("FBF4E4")), (inner, hexc("6FA0C8"))):
            # Corners cut off three times over make a curve; the tip is there twice and stays a tip.
            for _ in range(3):
                pts = [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k) for p, q in zip(pts, pts[1:] + pts[:1]) for k in (0.25, 0.75)]
            cv.poly([(x + px, y + py) for px, py in pts], fill=fill + (255,))

    def parcel(cv, x, y):
        cv.poly(rrect(x - 14, y - 12, x + 14, y + 12, 3), fill=hexc("D9A766") + (255,), outline=INK + (255,), width=2)
        cv.line([(x - 14, y - 4), (x + 14, y - 4)], INK + (255,), 1.8)
        cv.rect(x - 3, y - 12, x + 3, y, fill=hexc("F4EAD2") + (255,), outline=INK + (255,), width=1.4)

    headed("sheet_bill", hexc("B8602F"), flame, 21)
    headed("sheet_slip", hexc("2F4A6E"), parcel, 22)

    w = h = 200
    sheet = framed(w, h, PAPER_LIGHT, radius=6, ink_w=3, shadow=(4, 5), seed=23)
    d = ImageDraw.Draw(sheet)
    for inset, width, tone in ((9, 2, "A98F63"), (14, 1, "C4AE85")):
        d.rectangle([10 + inset, 10 + inset, w - 15 - inset, h - 16 - inset], outline=hexc(tone) + (255,), width=width)
    save(sheet, "sheet_contract", (44, 44, 50, 50))

    # A name seal as Korean contracts carry it: the four syllables in a ring, pressed a little unevenly.
    cv = Canvas(120, 120, ss=4, mode="RGBA", bg=(0, 0, 0, 0))
    red = hexc("B8453A") + (255,)
    cv.ellipse(60, 60, 51, 51, outline=red, width=5)
    font = cv.font("NanumMyeongjo-Bold.ttf", 40)
    for x, y, c in ((78, 41, "최"), (78, 80, "영"), (42, 41, "식"), (42, 80, "인")):
        cv.d.text((x * cv.ss, y * cv.ss), c, font=font, fill=red, anchor="mm", stroke_width=int(1.1 * cv.ss), stroke_fill=red)
    arr = np.asarray(cv.result()).astype(np.float32)
    press = fbm(120, 120, 29, octaves=((3, 0.6), (11, 0.4)))
    arr[..., 3] *= np.clip(0.55 + 0.75 * press, 0, 1) * (0.9 + 0.1 * np.random.default_rng(4).random(arr.shape[:2]))
    save(Image.fromarray(arr.astype(np.uint8), "RGBA").rotate(7, expand=True, resample=Image.BICUBIC), "seal_landlord")


# ---------------------------------------------------------------- phone wallpaper

def ridge(w, seed, base, high, cycles=(2.3, 5.2, 11.0)):
    """The outline of a range of hills: one height per column."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, w)
    y = sum(a * np.abs(((x * c + p) % 1.0) - 0.5) * 2 for c, p, a in zip(cycles, rng.uniform(0, 1, 3), (0.62, 0.28, 0.10)))
    return base - high * y


def painting(w, h, sky, sun, hills, seed, snow=False):
    """An evening in flat paint, like the picture on Jiwoo's laptop: bands of sky with dry edges, a low sun, hills with
    a pen line along the top."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dry = brush_mask(w, h, seed, 0.06, 14.0)
    out = np.zeros((h, w, 3), np.float32) + np.array(hexc(sky[0]), np.float32)
    n = len(sky)
    for i, c in enumerate(sky[1:], 1):
        out = painted(out, hexc(c), 0.5 + (yy / h - i * 0.70 / n - 0.03 * np.sin(xx / w * 5 + i * 1.7)) * 9.0, dry, 0.5, 0.10)
    if sun:
        at, r, col = sun
        out = painted(out, hexc(col), 0.5 + (r - np.hypot(xx - at[0] * w, yy - at[1] * h)) / 9.0, dry, 0.30, 0.10)
    body = brush_mask(w, h, seed + 1, 1.1, 8.0)
    pens = []
    for i, (col, lit, base, high) in enumerate(hills):
        top = ridge(w, seed + 10 + i, base * h, high * h)
        inside = np.clip(yy - top[None, :], 0, 1)[..., None]
        slope = np.gradient(top)
        slope = np.convolve(slope, np.ones(7) / 7, "same")
        tone = np.zeros_like(out) + np.array(hexc(col), np.float32)
        tone = painted(tone, hexc(lit), 0.5 + slope[None, :] * 0.9 - (yy - top[None, :]) / (0.10 * h) + 0.12, body, 0.7, 0.08)
        out = out * (1 - inside) + tone * inside
        pens.append(top)
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
    # Lines last, but only where a hill in front does not cover them.
    big = img.resize((w * 2, h * 2), Image.BILINEAR)
    rng = np.random.default_rng(seed + 5)
    for i, top in enumerate(pens):
        front = np.min(pens[i + 1:], axis=0) if i + 1 < len(pens) else np.full(w, h * 2.0)
        run = []
        for x in range(0, w, 3):
            if top[x] < front[x] - 1:
                run.append((x, top[x]))
            elif len(run) > 2:
                pen(big, run, 2.2, hexc("1D1926"), rng, 2, 0.5, 0.5, closed=False)
                run = []
        if len(run) > 2:
            pen(big, run, 2.2, hexc("1D1926"), rng, 2, 0.5, 0.5, closed=False)
    if snow:
        d = ImageDraw.Draw(big)
        for _ in range(130):
            x, y, r = rng.uniform(0, w * 2), rng.uniform(0, h * 2), rng.uniform(1.2, 3.6)
            d.ellipse([x - r, y - r, x + r, y + r], fill=hexc("D9DCE6"))
    return big.resize((w, h), Image.LANCZOS)


def wallpaper():
    """The phones' backgrounds: a painting on the home screen (Jiwoo's the evening of her laptop, Doyun's snow over the
    city's hills), and the same evening after dark behind a call."""
    w, h = 460, 1000
    save(painting(w, h, ("39344F", "4F4060", "72506A", "9A6068", "BC7863"), ((0.70, 0.60), 34, "E3A567"),
                  (("5B4A66", "7A5C70", 0.82, 0.16), ("3E3A57", "574C68", 0.90, 0.15), ("2A2A42", "3D3A55", 1.0, 0.13)), 5), "wallpaper")
    save(painting(w, h, ("2B3148", "35405A", "46536C", "5E6A80"), None,
                  (("4A5570", "66718A", 0.80, 0.13), ("353E58", "4C5670", 0.89, 0.15), ("242A40", "363E57", 1.0, 0.12)), 23, snow=True), "wallpaper_doyun")
    save(painting(w, h, ("2A2635", "2F2A3A", "352E40", "3B3345"), None,
                  (("2F2A3B", "383145", 0.84, 0.13), ("272331", "302A3C", 0.92, 0.13), ("1F1C28", "282432", 1.02, 0.12)), 41), "wallpaper_call")


def spotlight():
    """The next morning's spotlight: a dark sheet with a soft clear hole in its middle. The UI
    stretches it to a square far larger than the screen and puts the hole on the stamp's spot."""
    s = 1024
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.sqrt((xx - s / 2 + 0.5) ** 2 + (yy - s / 2 + 0.5) ** 2) / (s / 2)
    edge = np.clip((r - 0.066) / (0.12 - 0.066), 0, 1)
    edge = edge * edge * (3 - 2 * edge)
    rgba = np.zeros((s, s, 4), np.float32)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 13, 10, 17
    rgba[..., 3] = edge * 212
    save(Image.fromarray(rgba.astype(np.uint8), "RGBA"), "spotlight")


def run():
    grain()
    frames()
    board()
    buttons()
    bubbles()
    phone_frame()
    call_buttons()
    vignette()
    peephole()
    spotlight()
    icons()
    portraits()
    documents()
    laptop()
    drawer()
    drawer_papers()
    wallpaper()
    menu_glyphs()
    title_icons()
    gradients()
    title_logo()
    with open(os.path.join(UI_OUT, "slices.json"), "w") as f:
        json.dump({"slices": [{"name": k, "border": list(v)} for k, v in sorted(SLICES.items())]}, f, indent=1)
    return UI_OUT


if __name__ == "__main__":
    import sys
    # One or more steps by name (e.g. "icons") without touching the rest or slices.json.
    if len(sys.argv) > 1:
        for step in sys.argv[1:]:
            globals()[step]()
        print(UI_OUT)
    else:
        print(run())
