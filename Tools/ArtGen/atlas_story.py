"""Layout of the Story chapter's printed atlas (T_St_Signs), shared by tex_story.py, which draws into these
rectangles, and blender/story_sets.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (2048, 2048)

SIGNS = {
    "vending": (0, 0, 512, 1024),        # the vending machine's whole front
    "calendar": (512, 0, 1024, 704),     # December 2026, on the kitchen wall
    "safety": (1024, 0, 1408, 512),      # safety poster
    "roster": (1408, 0, 2048, 448),      # Line 2's shift board
    "line2": (1408, 448, 2048, 640),     # the sign over the line
    "days": (1024, 512, 1408, 768),      # days without an accident
    "logo": (1408, 640, 2048, 832),      # the company's name
    "busled": (512, 704, 1024, 800),     # the bus's next-stop display
    "watch": (512, 800, 896, 1184),      # Dad's watch: the dial
    "label": (896, 800, 1408, 992),      # wraps around a bottle
    "panel": (1408, 832, 2048, 1184),    # the filler's control panel
    "envelope": (0, 1024, 512, 1312),    # the red envelope, front
    "letter": (0, 1312, 512, 1696),      # what is inside
    "tripform": (896, 992, 1152, 1344),  # Siwoo's school-trip form
    "pills": (1152, 992, 1408, 1088),    # the pill box's lids: morning, noon, night
    "microwave": (512, 1184, 896, 1408),
    "ad_fss": (512, 1408, 1152, 1696),   # bus ad: 1332
    "ad_loan": (1152, 1408, 1792, 1696), # bus ad: quick loans
    "ad_pasta": (1408, 1184, 2048, 1408),# bus ad: the pasta place
    "notice": (1152, 1088, 1408, 1408),  # break-room notice
    "stop": (1792, 1408, 2048, 1696),    # the bus's stop button
    "lockers": (0, 1696, 1024, 2048),    # eight locker doors with name cards
    "menu": (1024, 1696, 1536, 2048),    # canteen menu for the week
    "map": (1536, 1696, 2048, 2048),     # the bus's route strip
}


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)
