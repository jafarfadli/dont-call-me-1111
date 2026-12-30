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


# ---------------------------------------------------------------- the second atlas (T_St_Signs2): chapter 2

SIZE2 = (2048, 2048)

SIGNS2 = {
    "poster": (0, 0, 768, 1088),             # police poster by the motel's lift
    "flyer": (768, 0, 1472, 512),            # the pizza flyer stuck over its lower half
    "painting": (1472, 0, 2048, 432),        # the motel's kitsch landscape
    "rates": (1472, 448, 2048, 832),         # room rates
    "fireplan": (768, 528, 1280, 912),       # fire escape plan, inside door 304
    "roomcard": (768, 928, 1088, 1088),      # "Front desk 0, outside line 9"
    "clock": (1088, 928, 1280, 1024),        # the alarm clock's display
    "extlabel": (1088, 1024, 1280, 1088),    # fire extinguisher
    "plate303": (0, 1088, 256, 1216),
    "plate304": (256, 1088, 512, 1216),
    "plate305": (512, 1088, 768, 1216),
    "plate3f": (768, 1088, 1024, 1216),
    "liftnum": (1024, 1088, 1152, 1216),     # the lift's floor display
    "exit": (1152, 1088, 1536, 1280),
    "lined": (0, 1216, 384, 1728),           # the half-written sheet
    "deskcal": (384, 1216, 768, 1600),       # the front desk's calendar
    "neon": (768, 1280, 1280, 1536),         # the motel's neon, seen from behind
    "frontdesk": (1280, 1280, 1792, 1408),
    "keytags": (1280, 1408, 1792, 1536),     # eight key tags in a row
    "wardsign": (1536, 1088, 2048, 1216),
    "hospname": (1536, 1216, 2048, 1280),
    "noticeboard": (0, 1728, 512, 2048),
    "school": (512, 1728, 896, 1856),        # the school's name on the padded jacket
    "plate502": (896, 1728, 1152, 1856),
    "sanitiser": (1152, 1728, 1344, 1984),
    "vitals": (1344, 1728, 1472, 1856),      # the numbers beside the heart trace
    "wardcard": (1472, 1728, 1856, 1888),    # the patient's card at the ward door
    "hills": (1856, 1728, 2048, 1872),         # a quiet print in the hospital's corridor
}


def region2(key):
    """UV rectangle (u0, v0, u1, v1) in the second atlas, v up."""
    w, h = SIZE2
    x0, y0, x1, y1 = SIGNS2[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect2(key):
    x0, y0, x1, y1 = SIGNS2[key]
    return (x1 - x0) / (y1 - y0)
