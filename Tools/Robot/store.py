"""The pictures of the store page (itch.io) and of the README, out of two runs of the play robot.

    SIZE=2560x1440 Tools/Robot/robot.sh en store store      the title's room and the phone by themselves (a minute)
    Tools/Robot/robot.sh en all en                          every screen of the game (forty minutes)
    python3 Tools/Robot/store.py Builds/itch/2026-12-27 [--pieces Builds/Robot/store] [--run Builds/Robot/en] [--readme]

Into the folder go cover.png (1260 x 1000, which itch.io shows at 630 x 500), embed-bg.jpg (960 x 540, behind the Run
button; the page's banner stands right above it, so it carries no logo) and screens/, the pictures beside the text in
the order of the page. --readme also renews docs/images. Pieces or a run that is not there are left out.
"""
import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
INK = (23, 20, 28)

# The store page's pictures, by the robot's names ("#2": the second picture of that name). None of the Story's says who did it.
SCREENS = [("01-title", "home_title"), ("02-call", "1_scam_red_asked"), ("03-investigate", "1_scam_red_marked_Newspaper"),
           ("04-rain", "2_scam_gold_window"), ("05-next-morning", "1_scam_red_morning"), ("06-video-call", "4_scam_gold_asked"),
           ("07-training", "training_call3_ask"), ("08-training-card", "training_call3_debrief"),
           ("09-story-choice", "story_scam_choose_3_3"), ("10-story-call", "story_real_call_ask_fakecop"),
           ("11-story-bus", "story_scam_recovery_money"), ("12-story-motel", "story2_motel_choose_2_*_boy"),
           ("13-story-door", "story2_search_choose_6_*_304say"),
           ("14-story-face", "story3_trust_call_asks_face#2"), ("15-story-station", "story3_trust_look_hall"),
           ("16-story-card", "story4_truth_choose_4_*_baek4"), ("17-story-lane", "story5_quiet_choose_3_1_lane5")]
# The README's, with their width.
README = [("room", "2_scam_gold_window", 1600), ("notebook", "1_scam_red_marked_Newspaper", 1200),
          ("morning", "1_scam_red_morning", 1200), ("story", "story_scam_choose_2_2", 1200)]


def shade(im, top=0.0, bottom=0.0, sides=0.0, whole=0.0):
    """Darkens the picture softly towards its edges."""
    w, h = im.size
    v, u = np.mgrid[0:h, 0:w].astype(np.float32)
    v /= h
    u = np.abs(u / w - 0.5) * 2
    a = whole + top * np.clip(1 - v / 0.55, 0, 1) ** 1.4 + bottom * np.clip((v - 0.6) / 0.4, 0, 1) ** 1.4 + sides * u ** 3
    a = np.clip(a, 0, 0.92)[..., None]
    out = np.asarray(im.convert("RGB"), np.float32) * (1 - a) + np.array(INK, np.float32) * a
    return Image.fromarray(np.uint8(np.round(out)))


def drop(base, art, at, blur, off, strength):
    """Lays a cut-out on the picture, with its shadow."""
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", art.size, INK + (255,)), (at[0] + off[0], at[1] + off[1]), art.getchannel("A").point(lambda v: v * strength // 255))
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(blur)))
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(art, at)
    base.alpha_composite(layer)


def wide(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def phone_of(path):
    """The phone alone. The game's panel is written premultiplied."""
    n = np.asarray(Image.open(path).convert("RGBA")).astype(float)
    n[..., :3] = np.clip(n[..., :3] / (np.maximum(n[..., 3:], 1) / 255), 0, 255)
    im = Image.fromarray(n.astype("uint8"))
    return im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())


def cover(room, phone, logo):
    """The window, the bed and Mandu on the left, the phone ringing on the right, the logo over both."""
    w, h = 1260, 1000
    scale = room.height / 1080
    top, tall, left = 90, 960, 470
    box = [round(v * scale) for v in (left, top, left + tall * w / h, top + tall)]
    lit = ImageEnhance.Color(ImageEnhance.Brightness(room).enhance(1.14)).enhance(1.18)
    c = shade(lit.crop(box).resize((w, h), Image.LANCZOS), top=0.42, bottom=0.18, sides=0.14).convert("RGBA")
    p = wide(phone, 500)
    drop(c, p, (w - p.width - 28, h - p.height + 156), 18, (10, 18), 150)
    drop(c, wide(logo, 1020), (34, 22), 14, (6, 12), 140)
    return c.convert("RGB")


def embed(room, phone):
    """The room dimmed, so that the page's own button stands out, and the phone on the right."""
    c = shade(room.resize((1920, 1080), Image.LANCZOS), top=0.15, bottom=0.35, sides=0.2, whole=0.2).convert("RGBA")
    p = wide(phone, 540)
    drop(c, p, (1920 - p.width - 90, 1080 - p.height + 130), 18, (10, 18), 150)
    return c.convert("RGB").resize((960, 540), Image.LANCZOS)


def shot(runs, name):
    name, _, nth = name.partition("#")
    found = [f for run in runs for f in sorted(glob.glob(os.path.join(run, f"[0-9]*_{name}.jpg")))]
    if len(found) < int(nth or 1):
        print("  MISSING", name)
        return None
    return Image.open(found[int(nth or 1) - 1]).convert("RGB")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("out")
    a.add_argument("--pieces", default=os.path.join(ROOT, "Builds/Robot/store"))
    a.add_argument("--run", nargs="+", default=[os.path.join(ROOT, "Builds/Robot/en")], help="the run, or its parts when it was played in several")
    a.add_argument("--readme", action="store_true")
    o = a.parse_args()
    os.makedirs(os.path.join(o.out, "screens"), exist_ok=True)

    rooms = glob.glob(os.path.join(o.pieces, "*_store_room.jpg"))
    if rooms:
        room = Image.open(rooms[0]).convert("RGB")
        phone = phone_of(os.path.join(o.pieces, "phone.png"))
        logo = Image.open(os.path.join(ROOT, "Assets/_Game/UI/Sprites/title_logo.png")).convert("RGBA")
        cover(room, phone, logo).save(os.path.join(o.out, "cover.png"), optimize=True)
        embed(room, phone).save(os.path.join(o.out, "embed-bg.jpg"), quality=93, subsampling=0)
        print("cover.png, embed-bg.jpg")
    else:
        print("  no pieces in", o.pieces)

    for run in o.run:
        if not os.path.isdir(run):
            sys.exit(f"no run in {run}")
    for name, screen in SCREENS:
        im = shot(o.run, screen)
        if im:
            im.save(os.path.join(o.out, "screens", name + ".jpg"), quality=92, subsampling=0)
    print(len(glob.glob(os.path.join(o.out, "screens", "*.jpg"))), "screens")
    if o.readme:
        for name, screen, w in README:
            im = shot(o.run, screen)
            if im:
                wide(im, w).save(os.path.join(ROOT, "docs/images", name + ".jpg"), quality=88, optimize=True)
        print("docs/images")


if __name__ == "__main__":
    main()
