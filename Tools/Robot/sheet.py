#!/usr/bin/env python3
"""Puts a robot run's pictures side by side, to look a whole run over quickly.

    python3 Tools/Robot/sheet.py <run> [part of a name] [--columns 4] [--width 480]

<run> is a folder under Builds/Robot (or a path); the sheets land in it as sheet_1.jpg, sheet_2.jpg...
A second run's name after --against puts the same screens of both next to each other, for instance English and Korean:

    python3 Tools/Robot/sheet.py en morning --against ko
"""
import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw

RUNS = Path(__file__).resolve().parents[2] / "Builds/Robot"


def folder(name):
    return Path(name) if Path(name).is_dir() else RUNS / name


def pictures(run, part):
    """The run's pictures by their name without the number in front, in the order they were taken."""
    found = {}
    for file in sorted(folder(run).glob("[0-9]*.jpg")):
        name = re.sub(r"^\d+_", "", file.stem)
        if part.lower() in name.lower():
            found.setdefault(name, file)
    return found


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("run")
    args.add_argument("part", nargs="?", default="")
    args.add_argument("--against")
    args.add_argument("--columns", type=int, default=4)
    args.add_argument("--width", type=int, default=480)
    args.add_argument("--rows", type=int, default=6)
    a = args.parse_args()

    mine = pictures(a.run, a.part)
    shots = [(name, file) for name, file in mine.items()]
    if a.against:
        other = pictures(a.against, a.part)
        shots = [pair for name, file in mine.items() if name in other for pair in ((name, file), (name, other[name]))]
    if not shots:
        raise SystemExit(f"No pictures with \"{a.part}\" in {folder(a.run)}")

    for old in folder(a.run).glob("sheet_*.jpg"):
        old.unlink()
    height, label, page = a.width * 9 // 16, 16, a.columns * a.rows
    for n in range(0, len(shots), page):
        some = shots[n:n + page]
        rows = -(-len(some) // a.columns)
        sheet = Image.new("RGB", (a.columns * a.width, rows * (height + label)), "#222")
        draw = ImageDraw.Draw(sheet)
        for i, (name, file) in enumerate(some):
            x, y = i % a.columns * a.width, i // a.columns * (height + label)
            sheet.paste(Image.open(file).convert("RGB").resize((a.width, height), Image.LANCZOS), (x, y + label))
            draw.text((x + 4, y + 2), f"{file.parent.name}: {name}", fill="white")
        out = folder(a.run) / f"sheet_{n // page + 1}.jpg"
        sheet.save(out, quality=88)
        print(out)


main()
