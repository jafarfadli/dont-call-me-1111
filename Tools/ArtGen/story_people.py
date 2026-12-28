"""The Story cast's portraits, drawn by the same generator as the game's callers.

Usage (from the repository root):
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/ArtGen/story_people.py

Writes Assets/_Game/UI/Sprites/pt_st_<key>.png (192 x 192, a 48 x 48 pixel grid) for everyone in CAST of
Prototypes/Story/tools/portraits.py. The people who stand in the rooms are 3D: story_cast.py, story_faces.py and
blender/story_figures.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "Prototypes", "Story", "tools"))
import portraits  # noqa: E402  (the cast's looks)

SPRITES = os.path.join(ROOT, "Assets", "_Game", "UI", "Sprites")

# What the game draws differently from portraits.py.
LOOK = {"arin": dict(open_neck=True)}


def look(key):
    _, spec, _ = portraits.CAST[key]
    return dict(spec, **LOOK.get(key, {}))


def main():
    for key in portraits.CAST:
        portraits.portrait(key, look(key), portraits.CAST[key][2]).save(os.path.join(SPRITES, f"pt_st_{key}.png"), optimize=True)
    print("wrote", ", ".join(f"pt_st_{key}" for key in portraits.CAST))


if __name__ == "__main__":
    main()
