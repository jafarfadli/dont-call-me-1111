"""Layout of chapter 5's restaurant atlas (T_St_PasSigns), shared by tex_pasta.py, which draws into these rectangles, and
blender/story_pasta.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (2048, 1024)

SIGNS = {
    "board": (0, 0, 768, 640),           # today's pasta, on the little blackboard
    "mirror": (768, 0, 2048, 640),       # the guests in the mirror on the east wall
    "reserved": (0, 648, 384, 904),      # the card on their table
    "tin": (392, 648, 904, 840),         # the label round a tin of tomatoes
    "wine": (912, 648, 1040, 808),       # a bottle's label
    "dial": (1048, 648, 1304, 904),      # the watch's face
    "hills": (1312, 648, 1696, 904),     # a picture on the south wall
    "harbour": (1704, 648, 2048, 904),   # another
}


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)


# The painted lane outside the window (T_St_PasLane): how many pixels a metre, and the part of the plane it covers,
# in the room's own coordinates (y from south to north, z up).
LANE_SIZE = (1536, 900)
LANE_Y = (-3.25, 4.25)
LANE_Z = (-0.59, 3.8)
