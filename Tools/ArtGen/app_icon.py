"""The app icon, the browser tab's icon and the web page's loading art, from the logo's parts: the red desk
telephone as a cut-out sticker, ringing, on the verdict's gold.

Writes Assets/_Game/UI/Icon/icon_mac.png (with the margin and shadow macOS expects around an icon),
icon_win.png (edge to edge) and, for the web template, Assets/WebGLTemplates/DontCallMe/favicon.png and logo.png.

Run: python3 Tools/ArtGen/app_icon.py   (after ui_art.py, which draws the logo)
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from texlib import ROOT, hexc
from ui_art import AMBER, INK, PAPER_LIGHT, RED, UI_OUT

OUT = os.path.join(ROOT, "Assets", "_Game", "UI", "Icon")
WEB = os.path.join(ROOT, "Assets", "WebGLTemplates", "DontCallMe")
FACE = "/System/Library/Fonts/Supplemental/ZapfDingbats.ttf"
S = 2048  # drawn large, scaled down at the end


def rounded(size, box):
    """A rounded square mask with the corner radius of a Mac icon."""
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=int((box[2] - box[0]) * 0.225), fill=255)
    return mask


def art():
    """The square picture, edge to edge."""
    top, bottom = np.array(hexc("F2C14E"), np.float32), np.array(AMBER, np.float32)
    t = np.linspace(0, 1, S, dtype=np.float32)[:, None, None]
    img = Image.fromarray(np.broadcast_to(top * (1 - t) + bottom * t, (S, S, 3)).astype(np.uint8)).convert("RGBA")
    # Halftone dots growing towards the lower right corner, as on the logo's shadow.
    dots = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(dots)
    step = 74
    for j, y in enumerate(range(0, S + step, step)):
        for x in range((j % 2) * step // 2, S + step, step):
            r = 30 * max(0.0, (x + y) / (2 * S) - 0.42) * 1.5
            if r > 1:
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    shade = Image.new("RGBA", (S, S), hexc("C7812B") + (255,))
    shade.putalpha(dots)
    img.alpha_composite(shade)

    font = ImageFont.truetype(FACE, 2150)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    text = "\u260E"
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font)
    at = (S / 2 - (x0 + x1) / 2 - 36, S / 2 - (y0 + y1) / 2 + 150)
    ink = INK + (255,)
    # The sticker: an ink shadow set off to the lower right, a cream rim, an ink line, the red telephone.
    d.text((at[0] + 62, at[1] + 70), text, font=font, fill=ink, stroke_width=104, stroke_fill=ink)
    d.text(at, text, font=font, fill=ink, stroke_width=104, stroke_fill=ink)
    d.text(at, text, font=font, fill=PAPER_LIGHT + (255,), stroke_width=76, stroke_fill=PAPER_LIGHT + (255,))
    # The dial's middle is a hole in the glyph: cream, not the background.
    solid = Image.new("L", (S, S), 0)
    ImageDraw.Draw(solid).text(at, text, font=font, fill=255, stroke_width=76)
    solid = solid.point(lambda v: 255 if v > 127 else 0)
    ImageDraw.floodfill(solid, (0, 0), 128)
    layer.paste(PAPER_LIGHT + (255,), (0, 0), solid.point(lambda v: 255 if v == 0 else 0))
    d.text(at, text, font=font, fill=RED + (255,), stroke_width=30, stroke_fill=ink)
    layer = layer.rotate(10, resample=Image.BICUBIC, center=(S / 2, S / 2))
    d = ImageDraw.Draw(layer)
    # Ringing.
    for r, w in ((985, 64), (1140, 64)):
        for mid in (-47, 218):
            cx0, cy0 = S / 2, S / 2 + 110
            box = [cx0 - r, cy0 - r, cx0 + r, cy0 + r]
            half = 9 if r < 1000 else 12
            d.arc(box, mid - half, mid + half, fill=ink, width=w)
            for a in (mid - half, mid + half):
                cx, cy = cx0 + (r - w / 2) * math.cos(math.radians(a)), cy0 + (r - w / 2) * math.sin(math.radians(a))
                d.ellipse([cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2], fill=ink)
    # Room for the arcs inside the rounded corners.
    k = 0.8
    small = layer.resize((int(S * k), int(S * k)), Image.LANCZOS)
    img.alpha_composite(small, ((S - small.width) // 2, (S - small.height) // 2))
    return img


def shaped(img, box, shadow):
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    mask = rounded(S, box)
    if shadow:
        soft = Image.new("L", (S, S), 0)
        soft.paste(mask, (0, 22))
        soft = soft.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * 0.38))
        dark = Image.new("RGBA", (S, S), (20, 14, 22, 255))
        dark.putalpha(soft)
        out.alpha_composite(dark)
    w = box[2] - box[0]
    body = Image.new("RGBA", (S, S), INK + (255,))
    body.putalpha(mask)
    out.alpha_composite(body)
    # The ink line around it.
    rim = 40
    inner = rounded(S, (box[0] + rim, box[1] + rim, box[2] - rim, box[3] - rim))
    face = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    face.paste(img.resize((w, w), Image.LANCZOS), (box[0], box[1]))
    out.paste(face, (0, 0), inner)
    return out


def run():
    os.makedirs(OUT, exist_ok=True)
    img = art()
    m = S * 100 // 1024
    mac = shaped(img, (m, m, S - m, S - m), True).resize((1024, 1024), Image.LANCZOS)
    mac.save(os.path.join(OUT, "icon_mac.png"), optimize=True)
    win = shaped(img, (24, 24, S - 24, S - 24), False).resize((1024, 1024), Image.LANCZOS)
    win.save(os.path.join(OUT, "icon_win.png"), optimize=True)
    win.resize((64, 64), Image.LANCZOS).save(os.path.join(WEB, "favicon.png"), optimize=True)
    logo = Image.open(os.path.join(UI_OUT, "title_logo.png"))
    w = 720
    logo.resize((w, logo.height * w // logo.width), Image.LANCZOS).quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(os.path.join(WEB, "logo.png"), optimize=True)
    return OUT


if __name__ == "__main__":
    print(run())
