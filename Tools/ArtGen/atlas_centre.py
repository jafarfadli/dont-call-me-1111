"""Layout of chapter 5's counselling-room atlas (T_St_CtrSigns), shared by tex_centre.py, which draws into these
rectangles, and blender/story_centre.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (2048, 2048)

SPINES = ("baek", "lee", "jeong", "room305", "shin", "oh", "kang", "doyun", "jeongsu", "plain")
CARDS = 8

SIGNS = {
    "cert": (0, 0, 672, 512),                # the framed certificate
    "consent": (672, 0, 1092, 594),          # the three clipped sheets
    "promise": (1092, 0, 1512, 594),
    "statement": (1512, 0, 1932, 594),
    "lease": (0, 600, 420, 1194),            # the carbon copy under the consent form
    "laptop": (420, 600, 1188, 1088),
    "phone": (1188, 600, 1428, 1112),        # an incoming call
    "leaflet": (1428, 600, 1668, 1100),
    "drawing": (1672, 600, 2048, 864),       # a child's
    "mountain": (1672, 872, 2048, 1138),
    "pane_in": (0, 1200, 480, 1500),         # the door's frosted pane from inside: the name in mirror writing
    "pane_out": (488, 1200, 968, 1500),
    "tape": (976, 1200, 1656, 1302),         # the mover's tape on the cartons
    "tin": (1664, 1200, 1920, 1456),         # the lid of the sweets
    "allright": (976, 1310, 1296, 1545),     # a framed stitched sampler
    "note1": (1304, 1310, 1592, 1500),       # thank-you cards on the pin board
    "note2": (1600, 1464, 1888, 1654),
    "rackhead": (0, 1508, 480, 1588),
}
SIGNS.update({"spine_" + k: (i * 104, 1724, i * 104 + 100, 2044) for i, k in enumerate(SPINES)})
SIGNS.update({"card%d" % i: (976 + i * 132, 1724, 976 + i * 132 + 128, 1804) for i in range(CARDS)})


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)
