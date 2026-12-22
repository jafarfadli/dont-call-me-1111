"""The Story prototype's cast portraits, drawn by the game's pixel-people generator.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Prototypes/Story/tools/portraits.py [--sheet PATH]

Writes Prototypes/Story/art/pt_<key>.png (192 x 192, a 48 x 48 pixel grid), drawn exactly like the game's caller
portraits (Tools/ArtGen/ui_art.py, PORTRAITS) so the two prototypes look alike. --sheet also writes a contact sheet
of the cast with their names, for checking.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
import pixel_people as pp  # noqa: E402

ART = os.path.join(HERE, "..", "art")

# The backdrops of the game's portraits (ui_art.BG_POOL): top and bottom of the studio gradient.
BG = {"blue": ("5E6F8E", "3E4B63"), "teal": ("4E7A74", "30524F"), "rose": ("B98A86", "8A5F5E"),
      "sand": ("C9B08A", "9A8060"), "olive": ("7E8A5E", "59623F"), "dusk": ("5C5270", "3A3448")}

# key: (who, spec for pixel_people.person, backdrop)
CAST = {
    # 25, three years on Line 2, the only one bringing money home: the plant's grey work jacket, tired.
    "doyun": ("Doyun", dict(sex="m", skin="D4A27C", hair="1E1915", style="short", outfit="shirt", cloth="5F6B78",
                            collar="7B8794", expression="tired", stubble=True), "blue"),
    # His mother: a perm, a cardigan, worn out but warm.
    "mom": ("Mom", dict(sex="f", skin="D9A882", hair="3A2C26", style="perm", outfit="cardigan", cloth="7C6A86",
                        inner="E3D8C4", expression="smile", age="old"), "sand"),
    # His little brother, in his high-school uniform (the school trip money).
    "siwoo": ("Siwoo", dict(sex="m", skin="E3B996", hair="1C1714", style="short", outfit="school", cloth="E8E4DA",
                            tie="7A2E3A", expression="smile"), "olive"),
    # His girlfriend of two years.
    "arin": ("Arin", dict(sex="f", skin="E6BD9C", hair="3B2620", style="long", outfit="sweater", cloth="C49A6C",
                          expression="smile"), "rose"),
    # The college friend, now an intern at the plant's office: dyed hair, an office shirt, an easy smile.
    "taemin": ("Taemin", dict(sex="m", skin="DCAA85", hair="5A3A28", style="short", outfit="shirt", cloth="B7C6D8",
                              expression="smile"), "dusk"),
    # The foreman of Line 2: grey hair, a moustache, the plant's olive work jacket.
    "oh": ("Manager Oh", dict(sex="m", skin="C99670", hair="8E8882", style="short", outfit="shirt", cloth="66704F",
                              collar="7E8862", expression="smile", age="old", mustache=True), "blue"),
    # The debt counselor: a neat bob, glasses, a navy blazer, a practised smile.
    "seo": ("Ms. Seo", dict(sex="f", skin="E8C3A5", hair="2A1F1B", style="bob", outfit="blazer", cloth="3E4A66",
                            expression="smile", lipstick=True, glasses=True), "teal"),
    # Dad's lenders' man, in his fifties: a tight perm, a black suit, stubble, no smile.
    "gu": ("Mr. Gu", dict(sex="m", skin="C8956E", hair="1A1614", style="perm", outfit="blazer", cloth="26262C",
                          expression="neutral", stubble=True, age="old"), "dusk"),
}


def portrait(key, spec, bg):
    top, bottom = BG[bg]

    def draw(p):
        pp.backdrop_studio(p, top, bottom, spot=0.12)
        pp.person(p, p.w * 0.5, p.h * 0.42, p.h * 0.2, spec, seed=sum(map(ord, "pt_" + key)) % 97)

    return pp.render(draw, (48, 48), (192, 192), colors=40, seed=7, vignette=0.12)


def main():
    sheet_path = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else None
    os.makedirs(ART, exist_ok=True)
    made = []
    for key, (who, spec, bg) in CAST.items():
        img = portrait(key, spec, bg)
        img.save(os.path.join(ART, f"pt_{key}.png"), optimize=True)
        made.append((who, img))
        print(f"pt_{key}.png  {who}")
    if sheet_path:
        sheet = Image.new("RGB", (len(made) * 200 + 8, 230), (30, 27, 34))
        d = ImageDraw.Draw(sheet)
        for i, (who, img) in enumerate(made):
            sheet.paste(img, (8 + i * 200, 8))
            d.text((8 + i * 200, 208), who, fill=(240, 232, 214))
        sheet.save(sheet_path)
        print(sheet_path)


if __name__ == "__main__":
    main()
