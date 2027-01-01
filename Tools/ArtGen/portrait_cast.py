"""Who is in the portraits, the video call and the photographs, in story_cast.py's words.

Shared by blender/portraits.py (their busts) and portrait_art.py (their pictures and the finished pieces). Each entry is
a story_cast.CAST entry (height, colours, clothes, face, shine) plus how its bust is built:

    head    size, jaw, chin, neck, and wide / long (the whole head stretched sideways or downwards)
    hair    a style of blender/portraits.py and what it takes
    outfit  a piece of clothing of blender/portraits.py and what it takes
    extra   glasses, chain, earrings
    yaw     how far the body and the head are turned (degrees, positive: towards the viewer's right)
    bg      the backdrop, one of BG

Nothing here needs Blender or PIL.
"""
import story_cast as cast

# The chin of everybody built here: clothes are drawn for this height.
CHIN = 1.45

# The old portraits' backdrops (ui_art.BG_POOL), muted like the room: the flat tone, its shadow, its light.
BG = {
    "blue": ("66769A", "56648A", "7686A8"),
    "teal": ("5A8580", "4B736F", "6A948D"),
    "rose": ("BC908A", "A87C79", "CAA098"),
    "sand": ("C8B08A", "B59B76", "D5C09B"),
    "olive": ("858F66", "737D57", "959E74"),
    "dusk": ("6A607E", "594F6C", "7A708E"),
    "plum": ("6E6470", "5E5461", "7C727E"),
}

# Figures of the Story that are already made (blender/story_figures.py), as their portraits: who is built, the turn, the
# backdrop, and what changes on their face for a calm sitting. `head` is the size their head was built with.
STORY = {
    "pt_st_jang": dict(figure="jang", yaw=(10, 3), bg="teal", head=1.05, face=dict()),
    "pt_st_cha": dict(figure="cha_seat", yaw=(-13, -2), bg="plum", head=1.12, face=dict()),
    "pt_st_mom": dict(figure="mom", yaw=(12, 3), bg="sand", head=1.0, face=dict(smile=3.0, worry=0.8)),
    "pt_st_oh": dict(figure="oh", yaw=(-10, -4), bg="blue", head=1.20, face=dict(smile=3.0)),
    "pt_st_siwoo": dict(figure="siwoo", yaw=(-13, -2), bg="olive", head=1.04, face=dict(smile=2.4)),
    "pt_st_taemin": dict(figure="taemin", yaw=(10, 4), bg="dusk", head=1.02, face=dict()),
    "pt_st_arin": dict(figure="arin_door", yaw=(-11, -3), bg="rose", head=1.0,
                       face=dict(worry=0.0, frown=0.0, smile=2.2, brow_in=13.0, brow_y=119.5, brow_arch=3.2, mouth_w=15.0, blush=0.30)),
}


def garment(colour):
    """A drawing laid on the front of a piece of clothing: from 0.90 to 1.54 m, the chin at CHIN."""
    return dict(colour=colour, px=(0, 0, 1024, 1024), window=(-0.32, 0.90, 0.64, 0.64))


def person(bg, skin, hair, cloth, *, yaw=(10, 4), head=None, style=("mop", {}), outfit=("sweater", {}), face=None, extra=None, shine=0.18, stubble=0.0, **colours):
    cols = dict(skin=skin, hair=hair, cloth=cloth, inner="E9E0CF", trim="3A3440", button="E8DFC8", frame="4A3B36", metal="C9A75C")
    cols.update(colours)
    return dict(height=1.65, colours=cols, clothes=dict(cloth=garment("cloth")), face=face or {}, shine=shine,
                bg=bg, yaw=yaw, head=head or {}, hair=style, outfit=outfit, extra=extra or {}, stubble=stubble)


# Faces start from story_faces.FACE; these are the differences.
WOMAN = dict(eye=(30.5, 101.5), eye_w=30, eye_h=12.6, iris=6.8, lash=2.8, tilt=2.2, brow_w=(2.6, 3.0, 2.3, 0.8), brow_y=120, nose_w=5.6, nose_y=73, mouth_w=15.5, blush=0.28, lip="C66E69")
MAN = dict(eye=(31.5, 103), eye_w=28, eye_h=10.2, iris=6.1, lash=2.2, brow_w=(3.8, 4.8, 3.6, 1.1), brow_y=120, nose_w=7.6, mouth_w=17.5, blush=0.14)


def w(**kw):
    return {**WOMAN, **kw}


def m(**kw):
    return {**MAN, **kw}


CAST = {
    # The heroine: a dark bob with a fringe, a mustard sweater, everything open.
    "pt_jiwoo": person("rose", "EFC6A4", "33241F", "C99A42", yaw=(10, 4), head=dict(size=0.98, jaw=0.90, chin=0.86, neck=0.042, wide=1.02, long=0.97),
                       style=("bob", dict(fringe=True)), outfit=("sweater", dict(rib="B0842F", neck=0.052)), shine=0.20,
                       face=w(eye_w=32, eye_h=14.6, iris=7.6, smile=3.2, brow_y=121.5, brow_arch=3.6, mouth_w=16, blush=0.36)),
    # Her mother: a short perm, a red cardigan over cream.
    "pt_mom": person("sand", "E6B794", "3B2A24", "A04C3E", yaw=(-11, -3), head=dict(size=1.0, jaw=1.06, chin=0.90, neck=0.046, wide=1.05, long=0.95),
                     style=("perm", dict(curl=0.0185, high=0.45, drop=0.062)), outfit=("cardigan", dict(rib="86392F", collar="none")), extra=dict(earrings="F1EBDD"),
                     face=w(eye_w=28, eye_h=9.8, iris=6.0, fold=2.8, age=0.55, smile=4.2, brow_y=118.5, brow_arch=4.2, mouth_w=18, lash=2.4)),
    # Her father: tidy short hair going grey at the sides, glasses, a kind face.
    "pt_dad": person("blue", "D9A77F", "2C2522", "3F587A", yaw=(9, 3), head=dict(size=1.07, jaw=1.12, chin=1.08, neck=0.056, wide=1.01, long=1.0),
                     style=("parted", dict(part=34, lift=0.008)), outfit=("sweater", dict(rib="34496A", neck=0.062, collar="D8DCE4")),
                     extra=dict(glasses=dict(shape="round", rx=0.0245, rz=0.0185)),
                     face=m(eye_h=9.0, age=0.6, smile=4.0, brow_tilt=-2.6, brow_arch=3.8, mouth_w=18.5, fold=2.6)),
    # A boy of twenty: a shaggy mop, a green sweatshirt.
    "pt_minjun": person("olive", "EABB96", "3A281F", "5F8052", yaw=(-12, -5), head=dict(size=1.0, jaw=0.96, chin=0.92, neck=0.047, wide=1.03, long=0.95),
                        style=("shag", dict()), outfit=("sweatshirt", dict(rib="4E6B44")),
                        face=m(eye_w=30, eye_h=12.4, iris=7.0, smile=4.6, mouth_w=19, brow_y=122, brow_arch=4.0, brow_w=(4.0, 4.6, 3.6, 1.2), blush=0.30)),
    # The best friend: long chestnut hair in waves, a fringe swept aside, a light blue knit.
    "pt_yuna": person("rose", "EDC09C", "7A4630", "86A9C4", yaw=(-10, -5), head=dict(size=0.97, jaw=0.90, chin=1.02, neck=0.041, wide=0.97, long=1.01),
                      style=("long", dict(part=24, wave=0.006, bangs="swept", length=0.20)), outfit=("knit", dict(rib="6E91AC")),
                      extra=dict(earrings="E2B44C"), shine=0.28,
                      face=w(eye_w=31.5, eye_h=13.0, tilt=3.6, iris=7.1, smile=4.4, mouth_w=18.5, brow_colour="6B4534", brow_arch=4.2, lip="D0706C", blush=0.34)),
    # Mr. Choi, seventy: white hair thin on top, big white brows, a brown cardigan.
    "pt_landlord": person("sand", "D6A27C", "C9C5BE", "7A5A40", yaw=(12, 4), head=dict(size=1.03, jaw=1.10, chin=1.10, neck=0.047, wide=0.98, long=1.03, ears=1.22),
                          style=("thin", dict()), outfit=("cardigan", dict(rib="664A33", shirt=True)), extra=dict(glasses=dict(shape="half", rx=0.022, rz=0.0115, low=0.013)),
                          inner="E6DCC8", shine=0.35,
                          face=m(eye_w=25, eye_h=7.6, iris=5.4, fold=3.0, age=1.0, smile=3.2, brow_colour="D9D5CC", brow_w=(5.4, 6.6, 5.0, 1.6), brow_arch=4.6, brow_y=119.5, nose_w=9.4, mouth_w=18, moustache="CFCAC0")),
    # A man in his twenties who has not shaved: a light shirt, open.
    "pt_hyunwoo": person("blue", "DDAA83", "231C18", "A9BCD3", yaw=(11, 6), head=dict(size=1.04, jaw=1.14, chin=1.16, neck=0.054, wide=0.97, long=1.04),
                         style=("messy", dict()), outfit=("shirt", dict()), stubble=0.8,
                         face=m(eye_h=9.4, tilt=1.2, lid=0.12, smile=0.6, brow_y=118, brow_arch=2.0, brow_w=(4.6, 5.6, 4.0, 1.2))),
    # Manager Han of the cafe: cropped hair, thick square glasses, a black shirt and a brown apron.
    "pt_cafe": person("sand", "E0AE87", "2B211B", "34363F", yaw=(-10, -3), head=dict(size=1.03, jaw=1.08, chin=0.98, neck=0.052, wide=1.05, long=0.96),
                      style=("crop", dict()), outfit=("apron", dict(apron="96633F", strap="6F472C")),
                      extra=dict(glasses=dict(shape="square", rx=0.0255, rz=0.0170, r=0.0019)), frame="2A2226",
                      face=m(eye_h=10.6, smile=2.6, brow_w=(3.6, 4.4, 3.4, 1.0), brow_y=123, brow_arch=2.0)),
    # Bank manager Jeon: every hair in place, thin glasses, a dark blazer and tie, a smile that does not move.
    "pt_jeon": person("dusk", "E2AF8A", "1C1716", "2F3A52", yaw=(8, 2), head=dict(size=1.04, jaw=0.94, chin=1.12, neck=0.049, wide=0.95, long=1.06),
                      style=("parted", dict(part=30, lift=0.005, high=0.098)), outfit=("blazer", dict(shirt="E9EBF0", tie="7C3440")),
                      extra=dict(glasses=dict(shape="square", rx=0.0240, rz=0.0130, r=0.0010)), frame="8A8C96", shine=0.34,
                      face=m(eye_w=28, eye_h=7.8, tilt=2.4, iris=5.4, fold=0.0, brow_w=(2.8, 3.4, 2.6, 0.8), brow_y=119, brow_arch=1.4, nose_w=6.4, mouth_w=19, smile=2.0, blush=0.06)),
    # The courier: long hair over one shoulder, a camel blazer.
    "pt_courier": person("teal", "EDC3A0", "3C2A22", "BB976C", yaw=(12, 5), head=dict(size=0.99, jaw=1.0, chin=0.96, neck=0.043, wide=1.0, long=1.0),
                         style=("long", dict(part=-30, wave=0.006, bangs="none", length=0.21, one_side=True)), outfit=("blazer", dict(shirt="EFE8DA", lapel="AA875E")),
                         face=w(eye_w=29, eye_h=11.4, smile=3.8, mouth_w=17.5, brow_arch=2.6, lip="B8605A")),
    # "Team Leader Baek": hair put up, glasses, a navy blazer, the smile of somebody who is paid to have it.
    "pt_billing": person("olive", "EBC0A0", "4A3226", "3E5478", yaw=(-9, -3), head=dict(size=1.0, jaw=0.93, chin=1.04, neck=0.043, wide=0.99, long=1.01),
                         style=("updo", dict(part=26, bun=0.047)), outfit=("blazer", dict(shirt="F0EADC", scarf="C4574A")),
                         extra=dict(glasses=dict(shape="cat", rx=0.0240, rz=0.0150, r=0.0014), earrings="E2B44C"), frame="7A2E3A",
                         face=w(eye_w=28.5, eye_h=9.6, tilt=2.8, age=0.35, smile=4.6, mouth_w=18, brow_arch=4.4, brow_w=(2.0, 2.6, 1.9, 0.7), lip="B4484E", fold=2.4)),
    # The newspaper's branch manager, sixty: grey hair combed back, an olive work shirt.
    "pt_branch": person("blue", "C99470", "8A847E", "6B6E4C", yaw=(10, 6), head=dict(size=1.05, jaw=1.16, chin=1.02, neck=0.056, wide=1.07, long=0.95, ears=1.12),
                        style=("swept", dict()), outfit=("workshirt", dict()), shine=0.34,
                        face=m(eye_w=25.5, eye_h=8.0, iris=5.4, fold=2.8, age=0.9, smile=3.6, brow_colour="7A746E", brow_w=(4.8, 5.8, 4.4, 1.4), brow_tilt=-2.0, nose_w=9.6, mouth_w=19, blush=0.34)),
    # The monitor's buyer: long straight hair parted in the middle, a rose sweater, cool.
    "pt_buyer": person("dusk", "EEC5A6", "241A18", "B0616F", yaw=(11, 2), head=dict(size=0.98, jaw=0.88, chin=1.08, neck=0.040, wide=0.94, long=1.04),
                       style=("long", dict(part=0, wave=0.002, bangs="none", length=0.23)), outfit=("sweater", dict(rib="964F5D")), shine=0.24,
                       face=w(eye_w=30, eye_h=10.6, tilt=4.2, lid=0.10, iris=6.4, smile=0.8, brow_arch=2.0, brow_tilt=1.4, mouth_w=14.5, lip="B4505C", blush=0.22)),
    # The dentist's coordinator: hair up, parted in the middle, a mint uniform.
    "pt_dental": person("teal", "F0C8AA", "211815", "9CCDC0", yaw=(-11, -4), head=dict(size=0.98, jaw=1.04, chin=0.82, neck=0.042, wide=1.05, long=0.95),
                        style=("updo", dict(part=-4, bun=0.040, low=True)), outfit=("uniform", dict(band="5E8F86")), inner="F4F2EA",
                        face=w(eye_w=31, eye_h=13.2, iris=7.2, smile=4.0, brow_arch=3.8, brow_y=121, mouth_w=16.5)),
    # The morning news on the Story's kitchen TV: a calm newsreader facing the camera, navy suit, hair to the jaw.
    "anchor": person("blue", "EBC0A0", "2E2422", "2C3A62", yaw=(0, 0), head=dict(size=1.0, jaw=0.94, chin=0.98, neck=0.043, wide=1.0, long=1.0),
                     style=("bob", dict(fringe=False, part=26, length=0.030)), outfit=("blazer", dict(shirt="F4F1EA", tie="B83A34")), shine=0.22,
                     face=w(eye_w=31, eye_h=12.4, iris=7.0, smile=1.8, mouth_w=16.5, brow_w=(3.0, 3.6, 2.7, 0.9), lip="B8504E", blush=0.22)),
    # ---- the Story's people who have no figure yet
    # Doyun, twenty-five: tired, kind, the plant's navy work jacket over a white T-shirt.
    "pt_st_doyun": person("blue", "D8A57E", "1E1815", "34436A", yaw=(9, 4), head=dict(size=1.04, jaw=1.04, chin=1.04, neck=0.052, wide=0.99, long=1.01),
                          style=("shag", dict(short=True)), outfit=("workjacket", dict()), inner="EDEAE2", stubble=0.3,
                          face=m(eye_w=28, eye_h=9.4, lid=0.14, fold=2.6, smile=1.4, brow_tilt=-2.8, worry=1.6, brow_y=119.5, tired=0.75)),
    # Mr. Gu, who collects: hair slicked back, black leather, a thin smile.
    "pt_st_gu": person("dusk", "C9946D", "14100F", "232126", yaw=(-13, -5), head=dict(size=1.06, jaw=1.18, chin=1.14, neck=0.057, wide=1.0, long=1.02),
                       style=("slick", dict(high=0.098)), comb="4A4248", outfit=("leather", dict()), inner="6E2F36", shine=0.42, stubble=0.45,
                       face=m(eye_w=29, eye_h=6.8, tilt=4.6, iris=5.0, lid=0.10, age=0.55, smile=2.6, mouth_w=20, brow_tilt=3.2, brow_arch=1.0, brow_y=117, brow_w=(4.0, 4.4, 2.8, 0.8), blush=0.0, lip="A06055", smirk=1.0)),
    # Seo Hyejin, debt counsellor: a neat dark bob, a navy blazer, a warmth one cannot read.
    "pt_st_seo": person("teal", "EBC3A4", "241A18", "33415F", yaw=(12, 3), head=dict(size=1.01, jaw=0.98, chin=0.98, neck=0.043, wide=1.0, long=1.0),
                        style=("bob", dict(fringe=False, part=26, length=0.034)), outfit=("blazer", dict(shirt="E7D9C6")), shine=0.24,
                        face=w(eye_w=29, eye_h=9.8, age=0.3, smile=2.4, brow_arch=2.6, mouth_w=16.5, lip="A8484F", fold=2.6, blush=0.18)),
    # Hayoung, nursing student: a low ponytail, round thin glasses, a grey hoodie, frightened.
    "pt_st_hayoung": person("plum", "F1CDB0", "2E211D", "8E8E96", yaw=(-10, -4), head=dict(size=0.97, jaw=0.90, chin=0.84, neck=0.039, wide=1.0, long=0.98),
                            style=("ponytail", dict()), outfit=("hoodie", dict()), extra=dict(glasses=dict(shape="round", rx=0.0255, rz=0.0225, r=0.0008)), frame="B08A50",
                            face=w(eye_w=31, eye_h=15.0, iris=6.4, brow_y=121.5, brow_in=11.5, worry=8.0, brow_arch=1.0, smile=-3.0, mouth_w=12.0, frown=0.7, blush=0.12, lip="C98078")),
    # The motel's owner: a tight perm, reading glasses on a chain, a quilted vest.
    "pt_st_innkeeper": person("sand", "D9A582", "3A2A2C", "7C5A78", yaw=(10, 5), head=dict(size=1.03, jaw=1.16, chin=0.96, neck=0.054, wide=1.08, long=0.94),
                              style=("perm", dict(curl=0.0165, high=0.55, drop=0.085)), outfit=("vest", dict(shirt="5F7A6E", rib="694A66")),
                              extra=dict(glasses=dict(shape="half", rx=0.0240, rz=0.0125, low=0.014, chain=True), earrings="E2B44C"), frame="8A4A34",
                              face=w(eye_w=26, eye_h=8.2, iris=5.6, lid=0.14, fold=3.2, age=0.9, smile=0.4, brow_y=122, brow_arch=5.0, brow_w=(1.8, 2.2, 1.7, 0.6), nose_w=8.0, mouth_w=18, lip="A9444A", blush=0.34)),
    # Ms. Lee, seventy-one: small, a short grey perm, round glasses, a mauve quilted vest, anxious and polite.
    "pt_st_lee": person("teal", "DDB08E", "B4AEA8", "8E7388", yaw=(-9, -3), head=dict(size=0.95, jaw=0.98, chin=0.86, neck=0.040, wide=1.03, long=0.95),
                        style=("perm", dict(curl=0.0128, high=0.22, drop=0.058)), outfit=("neckerchief", dict(shirt="E9DCC8", rib="7A6478", scarf="7E8F86")),
                        extra=dict(glasses=dict(shape="round", rx=0.0235, rz=0.0215, r=0.0011)), frame="5A4048",
                        face=w(eye_w=27, eye_h=11.0, iris=5.8, fold=3.0, age=1.0, smile=0.9, worry=6.5, brow_y=122.5, brow_arch=2.2, brow_colour="7A726C",
                               brow_w=(1.8, 2.2, 1.7, 0.6), mouth_w=14.5, lash=2.2, blush=0.26)),
    # Detective Ryu, about fifty: short greying hair, stubble, a tired decent face, a brown field coat over a grey sweater.
    "pt_st_ryu": person("blue", "CF9F7A", "6E6864", "6E5238", yaw=(10, 4), head=dict(size=1.07, jaw=1.12, chin=1.08, neck=0.055, wide=1.02, long=1.0),
                        style=("parted", dict(part=32, lift=0.004, high=0.096)), outfit=("field", dict(shirt="E2DCCF", scarf="4A5560")), inner="8A8C90", stubble=0.65, shine=0.20,
                        face=m(eye_w=27, eye_h=8.8, iris=5.6, lid=0.14, fold=2.8, age=0.75, smile=1.2, tired=0.8, worry=1.0, brow_colour="4E4844",
                               brow_w=(4.4, 5.4, 4.0, 1.2), brow_y=119.5, brow_tilt=-2.2, nose_w=8.6, mouth_w=17.5)),
    # Siwoo again, for his selfie and the faked call made from it: story_cast's face as his portrait wears it, in a
    # school's navy padded coat.
    "vc_siwoo": person("olive", "E8BE9B", "2A2422", "2E3A5C", yaw=(-6, -3), head=dict(size=1.04, jaw=1.0, chin=0.94, neck=0.047),
                       style=("siwoo", dict()), outfit=("padded", dict(rib="243050")), inner="E4DFD2", metal="B9BCC4",
                       face={**cast.CAST["siwoo"]["face"], "smile": 2.4, "eye_w": 31 * 1.07, "eye_h": 12.2 * 1.12, "iris": 6.8 * 1.10}),
    # Mr. Baek, seventy-eight, who lives alone: thin white hair combed back, hollow cheeks, big ears with a hearing aid, a
    # brown checked shirt done up to the top under an olive knitted vest.
    "pt_st_baek": person("sand", "D5A583", "E4E1DA", "8A5C40", yaw=(-10, -4), head=dict(size=1.02, jaw=0.86, chin=0.98, neck=0.040, ears=1.34),
                         style=("parted", dict(part=40, lift=0.006, high=0.112)), outfit=("checked", dict(rib="56603A")), extra=dict(aid=True), vest="737B4A", aid="B9A99C", shine=0.40,
                         face=m(eye=(31, 102), eye_w=26.5, eye_h=10.4, iris=6.4, iris_colour="4A3A34", fold=3.4, age=1.0, smile=1.6, gaze=-1.0, worry=5.4, brow_y=121, brow_arch=3.0,
                                brow_colour="CFCBC3", brow_w=(3.4, 4.4, 3.6, 1.4), nose_w=8.4, mouth_w=16, blush=0.16, lip="A86A62", hollow=1.0)),
    # ---- people who are only in photographs
    "ph_halmeoni": person("sand", "D9AC88", "B4B0AA", "7A5A8A", head=dict(size=0.99, jaw=1.02, chin=0.86, neck=0.046, wide=1.04, long=0.94),
                          style=("perm", dict(curl=0.019, high=0.6, drop=0.09)), outfit=("cardigan", dict(rib="66487A")),
                          face=w(eye_w=26, eye_h=7.4, fold=3.0, age=1.0, smile=4.0, lash=2.2, brow_w=(1.8, 2.2, 1.6, 0.6))),
    "ph_grad": person("blue", "EFC6A4", "33241F", "2C2A36", head=dict(size=0.98, jaw=0.90, chin=0.86, neck=0.042, wide=1.02, long=0.97),
                      style=("bob", dict(fringe=True)), outfit=("gown", dict(stole="4B6488")), extra=dict(mortarboard=True),
                      face=w(eye_w=31.5, eye_h=13.8, iris=7.4, smile=4.2)),
    "ph_id": person("blue", "EFC6A4", "33241F", "2F3A52", head=dict(size=0.98, jaw=0.90, chin=0.86, neck=0.042, wide=1.02, long=0.97),
                    style=("bob", dict(fringe=True)), outfit=("blazer", dict(shirt="F0ECE0")),
                    face=w(eye_w=31, eye_h=12.8, iris=7.2, smile=0.4)),
    "ph_groom": person("sand", "D8A880", "1C1512", "2E2A30", head=dict(size=1.04, jaw=1.08, chin=1.06, neck=0.052),
                       style=("parted", dict(part=30, lift=0.014)), outfit=("blazer", dict(shirt="F3EFE4", tie="2A262E")),
                       face=m(smile=2.4)),
    "ph_bride": person("sand", "EEC4A2", "1E1614", "F2EBDA", head=dict(size=0.97, jaw=0.92, chin=0.90, neck=0.040),
                       style=("updo", dict(part=10, bun=0.042)), outfit=("dress", dict()), extra=dict(veil=True, earrings="F1EBDD"),
                       face=w(smile=3.6)),
}


def merge():
    """Adds everybody here to story_cast.CAST, so its atlas rules serve them too."""
    for spec in CAST.values():
        # Every colour a bust wears needs its cell on the picture, so they are all settled here.
        cols, kw = spec["colours"], spec["outfit"][1]
        for key in ("rib", "shirt", "tie", "scarf", "lapel", "apron", "strap", "band", "stole"):
            if isinstance(kw.get(key), str):
                cols[key] = kw[key]
        if kw.get("collar", "none") != "none":
            cols["collar"] = kw["collar"]
        cols.setdefault("rib", cols["cloth"])
        cols.setdefault("lapel", cols["cloth"])
        if "grey" in spec["hair"][1]:
            cols["grey"] = spec["hair"][1]["grey"]
        if "earrings" in spec["extra"]:
            cols["earring"] = spec["extra"]["earrings"]
    cast.CAST.update(CAST)
    return cast.CAST
