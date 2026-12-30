"""Who is in the Story, and how the picture each of them wears is laid out.

Shared by the models (blender/story_figures.py) and their pictures (story_faces.py), so both agree on what is where.
Nothing here needs Blender or PIL.

Every person wears one picture, laid out on SIZE pixels square (story_faces.py saves it larger):

    +--------+--------+--------+
    | face 0 | face 1 | face 2 |    face: still, eyes shut, two ways of talking; seen from the front
    +--------+--------+--------+
    |                 | face 3 |
    |     clothes     +--------+    clothes: seen from the front, one part of the square per garment
    |                 |  hair  |    hair: strands, from the root (top) to the tip
    |                 | colours|    colours: one flat cell each
    +-----------------+--------+
"""

SIZE = 1536
TILE = 512

# Tiles from the top left: still, eyes shut, talking, talking wider.
FRAMES = [(0, 0), (1, 0), (2, 0), (2, 1)]
FACE_METRES = 0.256
FACE_LOW = -0.030

CLOTHES = (0, 512, 1024, 1024)
STRANDS = (1024, 1024, 512, 256)
STRAND_COUNT = 4
CELLS = (1024, 1280, 512, 256)
CELL = 64
CELL_COLUMNS = CELLS[2] // CELL

CAST = {
    # The little brother, in his high-school uniform, holding on to the straps of his bag.
    "siwoo": dict(
        height=1.72,
        colours=dict(skin="E8BE9B", hair="2A2422", shirt="E4DFD2", tie="7A2E3A", strap="8E3B36", bag="6E2B2A", trousers="3A4054",
                     belt="2A2320", buckle="B9A66A", shoes="E3DED2", sole="B9B2A4", badge="D9B24A"),
        clothes=dict(shirt=dict(colour="shirt", px=(0, 0, 1024, 1024), window=(-0.32, 0.92, 0.64, 0.64))),
        face=dict(eye=(30.5, 101.5), eye_w=31, eye_h=12.2, iris=6.8, lash=2.4, brow_y=119.5, nose_y=72, mouth_y=47, mouth_w=15.5, smile=1.2, blush=0.26),
    ),
    # His mother: a perm that has grown out, a cardigan over her blouse, her hands folded.
    "mom": dict(
        height=1.57,
        colours=dict(skin="DFAF8A", hair="3E2F29", cardigan="86728F", rib="6F5D7A", blouse="E6DCC6", skirt="5A4A56", button="D9CBB0",
                     slippers="B9856A", sole="6E5040", pearl="F2ECE0", crease="43343F", lining="D8B79B"),
        clothes=dict(cardigan=dict(colour="cardigan", px=(0, 0, 768, 720), window=(-0.32, 0.74, 0.64, 0.60)),
                     blouse=dict(colour="blouse", px=(768, 0, 256, 480), window=(-0.10667, 0.93, 0.21333, 0.40))),
        shine=0.14,
        face=dict(eye=(30, 101), eye_w=28, eye_h=9.8, tilt=1.0, iris=6.0, lid=0.04, fold=3.4, brow_y=118.5, brow_w=(2.0, 2.9, 2.2, 0.8), brow_arch=3.6, brow_tilt=-1.0,
                  worry=1.2, nose_y=73, nose_w=6.2, mouth_y=48.5, mouth_w=16.5, smile=2.8, lip="B9685C", age=0.5, blush=0.30),
    ),
    # The foreman of Line 2: grey hair and moustache, the plant's olive work jacket, his clipboard.
    "oh": dict(
        height=1.70,
        colours=dict(skin="CE9D77", hair="918B85", jacket="69734F", trim="828C64", stripe="DDB04A", tag="F0E8D8", tagink="3A4A6A", inner="DDD5C4", zip="C9CCC8",
                     trousers="444839", belt="2A2A26", shoes="33302F", sole="1F1D1E", board="A0714A", paper="F2ECDD", clip="B9BDC0", pen="2E4A7A", helmet="F0C24A"),
        clothes=dict(jacket=dict(colour="jacket", px=(0, 0, 1024, 1024), window=(-0.34, 0.86, 0.68, 0.68))),
        shine=0.30,
        face=dict(eye=(31.5, 104), eye_w=27, eye_h=8.8, iris=5.8, lid=0.06, fold=2.6, lash=2.2, brow_y=121, brow_w=(4.2, 5.6, 4.2, 1.4), brow_colour="77726C", brow_arch=2.6,
                  nose_y=74, nose_w=9.0, mouth_y=46.5, mouth_w=17.5, smile=2.4, age=1.0, moustache="918B85", blush=0.36),
    ),
    # The college friend, now an intern: dyed hair, an office shirt, a lanyard, a can from the machine in his hand.
    "taemin": dict(
        height=1.77,
        colours=dict(skin="E0B18C", hair="6E452E", shirt="B9C8DA", lanyard="3F6E92", card="F2EDE0", cardink="6B7A88", photo="8FA6B8", trousers="4E515C",
                     belt="3A2C22", buckle="B9BDC0", shoes="5B4030", sole="2A2420", watch="2B2D33", can="3E7D5C", label="EFE6D0"),
        clothes=dict(shirt=dict(colour="shirt", px=(0, 0, 1024, 1024), window=(-0.34, 0.94, 0.68, 0.68))),
        shine=0.20,
        face=dict(eye=(31, 103), eye_w=29.5, eye_h=10.4, tilt=3.4, iris=6.2, fold=2.6, brow_y=121, brow_w=(3.0, 4.0, 2.9, 0.9), brow_tilt=1.0, nose_y=73, mouth_y=48, mouth_w=18.5, smile=3.4),
    ),
    # His girlfriend: long hair with a fringe, a camel sweater; on her knees beside Mom, 119 on the line.
    "arin": dict(
        height=1.64,
        colours=dict(skin="E9C1A0", hair="43302A", sweater="C99E6E", rib="B4895C", jeans="4E607E", socks="E8E0D0", phone="E9E2D2", glass="3A4150", nail="D98C84"),
        clothes=dict(sweater=dict(colour="sweater", px=(0, 0, 1024, 1024), window=(-0.32, 0.22, 0.64, 0.64))),
        shine=0.16,
        # She is only seen beside Mom on the floor: her brows are drawn up in the middle and her mouth is tight.
        face=dict(eye=(30, 100.5), eye_w=31, eye_h=14.4, tilt=1.0, iris=7.0, lash=3.1, fold=2.8, brow_y=117.5, brow_in=11.5, brow_w=(3.4, 3.8, 2.8, 0.9), brow_arch=1.2, worry=8.4,
                  frown=1.0, nose_y=72.5, nose_w=5.6, mouth_y=47.0, mouth_w=13.0, smile=-3.4, lip="C9736B", blush=0.34),
    ),
    # Three passengers on the night bus, seen from behind; each has one of the strands.
    "riders": dict(
        height=1.7, faceless=True, hairs=("hair_a", "hair_b", "hair_c", "hair_c"),
        colours=dict(skin="E0B18C", hair="3A2C28", skin_a="E6BC98", hair_a="5A3A2A", coat_a="8B8A8C", skirt_a="3E3A44", scarf_a="B4574A", skin_b="CC9C78", hair_b="A39E98", coat_b="6B6350",
                     trim_b="82785F", trousers_b="4A4640", cap_b="5C5346", skin_c="DDAE88", hair_c="26232A", hoodie_c="4F6A78", trousers_c="33363F", phones_c="E8E2D6"),
        clothes={}, shine=0.16,
    ),
}


# Figures that wear somebody else's picture.
WEARS = {"mom_down": "mom", "arin_door": "arin"}


def colour_uv(key, name):
    """The middle of a colour's cell, v from the bottom as meshes have it."""
    i = list(CAST[key]["colours"]).index(name)
    x = CELLS[0] + (i % CELL_COLUMNS + 0.5) * CELL
    y = CELLS[1] + (i // CELL_COLUMNS + 0.5) * CELL
    return x / SIZE, 1 - y / SIZE


def face_uv(x, z):
    """Where a point of the face (metres from the middle, metres above the chin) is on the still face."""
    return (0.5 + x / FACE_METRES) * TILE / SIZE, 1 - (1 - (z - FACE_LOW) / FACE_METRES) * TILE / SIZE


def frame_offset(i):
    """How far frame i lies from the still face."""
    c, r = FRAMES[i]
    return c * TILE / SIZE, -r * TILE / SIZE


def garment_uv(key, name, x, z):
    """Where a point of a garment, seen from the front, is on its part of the picture."""
    g = CAST[key]["clothes"][name]
    px, py, pw, ph = g["px"]
    x0, z0, w, h = g["window"]
    return (CLOTHES[0] + px + (x - x0) / w * pw) / SIZE, 1 - (CLOTHES[1] + py + (1 - (z - z0) / h) * ph) / SIZE


def strand_uv(which, across, along):
    """A point on a strand of hair: across 0..1, along 0 (root) to 1 (tip)."""
    w = STRANDS[2] / STRAND_COUNT
    x = STRANDS[0] + (which % STRAND_COUNT + 0.06 + across * 0.88) * w
    y = STRANDS[1] + (0.02 + along * 0.96) * STRANDS[3]
    return x / SIZE, 1 - y / SIZE
