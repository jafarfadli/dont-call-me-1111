"""Layout of chapter 4's street atlas (T_St_StreetSigns), shared by tex_street.py, which draws into these rectangles,
and blender/story_street.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (2048, 2048)

SIGNS = {
    "pasta": (0, 0, 1280, 200),              # the restaurant's fascia
    "hanil": (1280, 0, 2048, 140),           # the building's name over the door
    "dirtitle": (1280, 140, 2048, 230),
    "plate1": (0, 200, 640, 320),            # the directory, a plate to a floor
    "plate2": (640, 200, 1280, 320),
    "plate3": (1280, 240, 1920, 360),
    "plate4": (0, 320, 640, 440),            # the new one
    "printer": (640, 320, 1280, 440),
    "hardware": (0, 440, 960, 580),
    "laundry": (960, 440, 1920, 580),
    "noodle": (0, 580, 960, 720),
    "tooling": (960, 580, 1920, 720),
    "office": (0, 720, 960, 860),
    "roadsign": (1024, 720, 1536, 860),
    "vanside": (1536, 720, 2048, 840),
    "w_billiards": (0, 860, 384, 1180),      # window glass, 6 by 5
    "w_tax": (384, 860, 768, 1180),
    "w_paper": (768, 860, 1152, 1180),       # papered over, lit behind
    "w_paperdark": (1152, 860, 1536, 1180),
    "w_lit": (1536, 860, 1920, 1180),
    "w_lit2": (0, 1180, 384, 1500),
    "w_dusk": (384, 1180, 768, 1500),
    "w_dark": (768, 1180, 1152, 1500),
    "w_frost": (1152, 1180, 1536, 1500),
    "w_taxdark": (1536, 1180, 1920, 1500),
    "poster1332": (0, 1500, 320, 1948),
    "posterfair": (320, 1500, 640, 1948),
    "board": (640, 1500, 960, 1948),         # the restaurant's board on the pavement
    "billv": (960, 1500, 1088, 1948),        # the billiard hall's upright sign
    "oneway": (1088, 1500, 1344, 1756),
    "address": (1088, 1756, 1344, 1850),
    "fragile": (1088, 1852, 1344, 1948),
    "menu": (1344, 1500, 1664, 1948),        # the menu in the restaurant's little window
    "whiteboard": (1664, 1500, 2048, 1756),
    "mail": (1664, 1756, 2048, 1948),        # the mailboxes' fronts
    "tolet": (0, 1948, 640, 2048),
    "reserved": (640, 1948, 896, 2048),
    "open": (896, 1948, 1152, 2048),
    "closed": (1152, 1948, 1408, 2048),
    "note": (1408, 1948, 1664, 2048),        # the note on the printer's shutter
    "vanplate": (1680, 1950, 2032, 2046),
}


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)
