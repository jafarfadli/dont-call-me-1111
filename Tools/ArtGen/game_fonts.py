#!/usr/bin/env python3
"""The game's Korean fonts, cut to what the game needs.

The full fonts (SIL Open Font License) are in Tools/ArtGen/fonts, and the texture scripts draw
with those. The game downloads smaller ones, written to Assets/_Game/UI/Fonts:

- No hinting instructions: the UI draws letters from their outlines, unhinted.
- The heavy weights keep every letter and sign, and the 2,350 syllables of KS X 1001, which cover
  everyday Korean. A rarer syllable falls back to Nanum Gothic Regular, which keeps all 11,172.
- Glyph numbers stay as they were, so the glyph tables in UI/Fonts/Generated stay right.
- The licence reserves the Nanum names for the original fonts, so a cut font calls itself "DCM ...".

Run it after changing a font:  python3 Tools/ArtGen/game_fonts.py
"""
import os

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = os.path.join(HERE, "fonts")
GAME = os.path.join(HERE, "..", "..", "Assets", "_Game", "UI", "Fonts")

# File name: the name the cut font carries, and whether its rare syllables go.
FONTS = {
    "NanumGothic-Regular": ("DCM Gothic", False),
    "NanumGothic-Bold": ("DCM Gothic Bold", True),
    "NanumGothic-ExtraBold": ("DCM Gothic ExtraBold", True),
    "NanumMyeongjo-Bold": ("DCM Myeongjo Bold", True),
    "Gaegu-Bold": ("DCM Hand Bold", False),
    "DoHyeon-Regular": ("DCM Display", False),
}


def everyday_syllables():
    """The Hangul syllables of KS X 1001 (EUC-KR rows 0xB0 to 0xC8)."""
    rows = (bytes([row, cell]) for row in range(0xB0, 0xC9) for cell in range(0xA1, 0xFF))
    return {ord(pair.decode("euc-kr")) for pair in rows}


def rename(font, name):
    """Names 1, 4, 6 and 16 are what a font menu shows; the copyright, trademark and licence lines stay."""
    for record in list(font["name"].names):
        if record.nameID in (1, 4, 16):
            record.string = name
        elif record.nameID == 6:
            record.string = name.replace(" ", "")
        elif record.nameID == 3:
            record.string = name + ", cut for Don't Call Me!"


def cut(file, name, drop_rare, everyday):
    source = os.path.join(FULL, file + ".ttf")
    font = TTFont(source)
    keep = [c for c in font.getBestCmap() if not (drop_rare and 0xAC00 <= c <= 0xD7A3 and c not in everyday)]
    options = subset.Options()
    options.retain_gids = True
    options.hinting = False
    options.notdef_outline = True
    options.legacy_kern = True
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    options.recalc_timestamp = False
    cutter = subset.Subsetter(options)
    cutter.populate(unicodes=keep)
    cutter.subset(font)
    rename(font, name)
    target = os.path.join(GAME, file + ".ttf")
    font.save(target)
    print(f"{file}: {len(keep)} characters, {os.path.getsize(source) / 1e6:.2f} -> {os.path.getsize(target) / 1e6:.2f} MB")


if __name__ == "__main__":
    syllables = everyday_syllables()
    for file, (name, drop_rare) in FONTS.items():
        cut(file, name, drop_rare, syllables)
