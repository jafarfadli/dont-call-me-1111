"""The sounds of the Story's kitchen in the morning (StoryDirector, 06:40): the brothers' sliding door, and Mom at the
stove.

Cut from CC0 recordings (SOURCES: Freesound). Written to Assets/_Game/Audio/Sfx, each with its licence beside it;
CREDITS.md lists them. Afterwards: sfx_levels.py, then Tools > Don't Call Me > Audio > Import Sound Effects.

    python3 Tools/Audio/home_sounds.py <folder with the downloads> [<folder to write to>]

The downloads are <the sound's number on Freesound>.mp3 (the previews on its page).
"""
import json
import os
import sys
import wave

import numpy as np

from night_sounds import SFX, SR, band, cut, level, load

CC0 = "http://creativecommons.org/publicdomain/zero/1.0/"
SOURCES = {
    "slide": (368084, "Sliding doors", "Magnesus"),
    "dishes": (512511, "Kitchen Ambience", "brunoboselli"),
}


def slide_door(s):
    """A wooden door runs along its rail and knocks against the post, 1.23 s in (StoryStage.SlideSeconds)."""
    return level(band(cut(s["slide"], 12.05, 13.62, 0.12, 0.12), 60, 9000))


def kitchen(s):
    """Bowls, a spoon, a lid put down, with pauses: quiet at both ends, so it runs in a circle as it is."""
    y = band(cut(s["dishes"], 19.95, 45.95, 0.05, 0.35), 110, 6500)
    # The loudest knocks down to where the others are: somebody who does not want to wake anybody.
    ceiling = np.percentile(np.abs(y), 99.7)
    return level(np.tanh(y / ceiling) * ceiling, 0.6)


MADE = {
    "slide_door": (slide_door, "slide", "12.05-13.62 s"),
    "kitchen": (kitchen, "dishes", "19.95-45.95 s, 110-6500 Hz, its loudest knocks softened"),
}


def main(sources, out):
    s = {key: load(os.path.join(sources, "%d.mp3" % number)) for key, (number, _, _) in SOURCES.items()}
    os.makedirs(out, exist_ok=True)
    for name, (make, key, note) in MADE.items():
        y = make(s)
        with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
        number, title, creator = SOURCES[key]
        url = "https://freesound.org/people/%s/sounds/%d" % (creator, number)
        with open(os.path.join(out, name + ".license.json"), "w") as f:
            json.dump({"file": name + ".wav", "made_by": "Tools/Audio/home_sounds.py", "note": note, "license": "cc0",
                       "sources": [{"title": title, "creator": creator, "license": "cc0", "license_url": CC0, "foreign_landing_url": url}],
                       "length_ms": round(len(y) / SR * 1000)}, f, indent=1, ensure_ascii=False)
        print("| `%s.wav` | Freesound: %s (%s) %s: %s | CC0 1.0 |" % (name, title, creator, url, note))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SFX)
