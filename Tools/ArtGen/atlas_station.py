"""Layout of chapter 3's station atlas (T_St_StationSigns), shared by tex_station.py, which draws into these
rectangles, and blender/story_station.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (2048, 2048)

SIGNS = {
    "lockers": (0, 0, 1408, 648),            # the fronts of the 24 locker doors, 8 by 3, numbered down each column
    "board": (0, 656, 1280, 1072),           # departures
    "warn": (1408, 0, 1792, 512),            # the sheet over the public phone
    "paypanel": (1792, 0, 2048, 384),        # the lockers' payment panel
    "envelope": (1792, 392, 2048, 528),      # the bank's envelope in locker 17
    "poster1332": (1408, 520, 1792, 1080),   # the floor stand
    "ringphone": (1824, 536, 1952, 808),     # the phone in locker 17: a call's time, nothing else
    "gate_ok": (1920, 816, 2048, 944),
    "gate_no": (1920, 952, 2048, 1080),
    "lockersign": (0, 1080, 1024, 1208),
    "kiosksign": (1024, 1080, 2048, 1208),
    "banner": (0, 1216, 2048, 1400),         # the new year's banner
    "policesign": (0, 1408, 768, 1544),
    "map": (768, 1408, 1280, 1792),          # the lines through the station
    "ad_bank": (0, 1552, 384, 2048),
    "ad_festival": (384, 1552, 768, 2048),
    "sandwich": (1280, 1408, 1600, 1856),    # the kiosk's board on the floor
    "papers": (1600, 1408, 1984, 1664),      # front pages on the rack
    "prices": (1600, 1672, 2048, 1856),      # the kiosk's price list
    "tracksign": (768, 1800, 1280, 1920),
    "exitsign": (768, 1924, 1280, 2044),
    "toilets": (1280, 1864, 1664, 1992),
    "atm": (1664, 1864, 2048, 1992),
    "phonetop": (1824, 816, 1912, 1080),     # spare: a strip of card stickers on the phones
}


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)


def door(col, row):
    """UV rectangle of one locker door: column 0..7 from the left, row 0..2 from the top."""
    x0, y0, x1, y1 = SIGNS["lockers"]
    w, h = (x1 - x0) / 8, (y1 - y0) / 3
    a, b = x0 + col * w, y0 + row * h
    return ((a + 2) / SIZE[0], 1.0 - (b + h - 2) / SIZE[1], (a + w - 2) / SIZE[0], 1.0 - (b + 2) / SIZE[1])
