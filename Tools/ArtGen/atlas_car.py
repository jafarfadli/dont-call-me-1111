"""Layout of the car's printed atlas (T_St_CarSigns), shared by tex_car.py, which draws into these rectangles, and
blender/story_car.py, which maps UVs onto them. Pixels, (x0, y0, x1, y1), y down."""

SIZE = (1024, 1024)

SIGNS = {
    "nav": (0, 0, 512, 320),           # the centre screen: the way to Yeongdeungpo Station
    "phone": (512, 0, 768, 544),       # the second phone's call screen
    "receipt": (768, 0, 896, 352),     # tucked into the driver's visor
    "cream": (896, 0, 1024, 256),      # the hand cream's label
    "coupon": (0, 320, 512, 544),      # the coffee voucher with the voice survey
    "debt": (0, 544, 384, 704),        # the box file's labels
    "clients": (0, 704, 384, 864),
    "plate": (384, 544, 768, 704),     # the parking phone number on the dash
    "climate": (512, 704, 1024, 800),  # the heater's knobs
    "cluster": (0, 864, 512, 1024),    # the instruments behind the wheel
    "tab": (512, 864, 768, 960),       # the top folder's tab
    "leaflet": (768, 352, 1024, 704),  # her centre's leaflet
    "idcard": (768, 864, 1024, 1024),  # the card on her lanyard
}


def region(key):
    """UV rectangle (u0, v0, u1, v1), v up."""
    w, h = SIZE
    x0, y0, x1, y1 = SIGNS[key]
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def aspect(key):
    x0, y0, x1, y1 = SIGNS[key]
    return (x1 - x0) / (y1 - y0)
