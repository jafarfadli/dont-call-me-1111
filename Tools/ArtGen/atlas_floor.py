"""Layout of chapter 4's call floor atlas (T_St_FlrSigns), shared by tex_floor.py, which draws into these
rectangles, and blender/story_floor.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (2048, 2048)

SIGNS = {
    "board": (0, 0, 1536, 896),              # the whiteboard's hand-written plan
    "script_pros": (1536, 0, 1792, 362),     # the four scripts on the panels
    "script_card": (1792, 0, 2048, 362),
    "script_bank": (1536, 362, 1792, 724),
    "script_child": (1792, 362, 2048, 724),
    "chaplate": (1536, 724, 2048, 852),
    "slogan": (0, 896, 512, 1280),
    "certificate": (512, 896, 960, 1216),
    "callcard": (960, 896, 1280, 1348),
    "lease": (1280, 896, 1664, 1440),
    "namelist": (1664, 896, 1984, 1348),
    "floor4": (1984, 896, 2048, 960),
    "tag": (1984, 968, 2048, 1032),
    "plate1": (0, 1288, 128, 1416), "plate2": (128, 1288, 256, 1416), "plate3": (256, 1288, 384, 1416),
    "plate4": (384, 1288, 512, 1416), "plate5": (512, 1288, 640, 1416), "plate6": (640, 1288, 768, 1416),
    "exit": (768, 1352, 960, 1448),
    "backdrop": (0, 1440, 608, 2048),        # the printed prosecutors' office of the video set
    "screen": (608, 1456, 1248, 1856),       # the laptop's two wave forms
    "newspaper": (1248, 1456, 1760, 2048),   # what the windows are papered with
    "stickies": (1760, 1456, 2048, 1552),    # three notes side by side
    "pasta": (1760, 1592, 2048, 1648),       # the restaurant's sign across the road
    "pasta_night": (1760, 1656, 2048, 1712),
    "filetab": (1760, 1720, 2048, 1780),
    "spines": (1760, 1790, 2048, 1850),      # a box file's label
    "noodle": (1760, 1860, 2048, 1990),      # the noodle cup's and carton's print
    "videoplate": (608, 1872, 1120, 2000),
    "phone": (1120, 1872, 1216, 2040),       # a cheap mobile's lock screen
    "kindness_small": (608, 2004, 1120, 2044),
}


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)


# The same room a year later has an atlas of its own (T_St_FlrYear), so that the one above stays as it is.
YEAR_SIZE = (2048, 1536)

YEAR = {
    "poster": (0, 0, 700, 1000),             # hang up, call back
    "card": (704, 0, 1024, 452),             # the card by the help desk's telephone
    "door": (1028, 0, 1540, 256),            # the office's plate
    "bell": (1028, 260, 1668, 420),          # the bell's new label
    "calendar": (1672, 0, 2048, 540),        # December 2027
    "screen": (704, 456, 1024, 656),         # what the two computers show
    "notepad": (1028, 460, 1228, 720),
    "y2027": (1232, 460, 1520, 556),         # a box file's label: only the year
    "y2028": (1232, 560, 1520, 656),
}
YEAR.update({"thanks%d" % i: ((i % 10) * 204, 1010 + (i // 10) * 250, (i % 10) * 204 + 200, 1250 + (i // 10) * 250) for i in range(12)})


def year_region(key):
    w, h = YEAR_SIZE
    x0, y0, x1, y1 = YEAR[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def year_aspect(key):
    x0, y0, x1, y1 = YEAR[key]
    return (x1 - x0) / (y1 - y0)
