"""The sounds of the Story's chapter 4: the office that rings people up, the lane before it, the bell on the team
leader's board, the applause after it, the van that drives off, and a pair of handcuffs.

Cut from CC0 recordings (SOURCES: Freesound). Written to Assets/_Game/Audio/Sfx, each with its licence beside it;
CREDITS.md lists them. Afterwards: sfx_levels.py, then Tools > Don't Call Me > Audio > Import Sound Effects.

    python3 Tools/Audio/floor_sounds.py <folder with the downloads> [<folder to write to>]

The downloads are <the sound's number on Freesound>.mp3 (the previews on its page).
"""
import json
import os
import sys
import wave

import numpy as np

from night_sounds import SFX, SR, band, cut, echo, level, load, loop, seconds
from station_sounds import CC0, even

SOURCES = {
    "office": (579568, "Office ambience - call center 3", "leonelmail"),
    "city": (572530, "180912 Night city rumble quiet distant traffic roof urban residential TORONTO.flac", "TRP"),
    "bell": (221515, "service bell ring", "AlaskaRobotics"),
    "clap": (763819, "CRWDApls_Unenthusiastic Clapping_ShaneVincent_GSC24_XY-AKG214-96k.wav", "ShangusBurger"),
    "van": (669211, "USPS truck drive away.wav", "duanegordon"),
    "cuffs": (562848, "Handcuffs.wav", "hollyjurbergs"),
}


def call_floor(s):
    """Several people on the phone at once, behind partitions. None of their words may be heard: two stretches of the
    recording lie over each other, darker than they were, in the echo of a low room."""
    a, c = (even(band(cut(s["office"], t, t + 32, 0.05, 0.05), 140, 2200)) for t in (20, 96))
    x = echo(a + 0.8 * c, 0.5, 0.45, 2000, 0.01)[seconds(0.5):seconds(31.5)]
    return level(loop(x, 22, 2.4, 0.8), 0.7)


def lane_air(s):
    """Far traffic over the roofs, with little in it below 70 Hz (small speakers only rattle)."""
    return level(loop(even(band(cut(s["city"], 100, 150, 0.05, 0.05), 70, 2400)), 24, 2.4, 0.8), 0.7)


def desk_bell(s):
    return level(band(cut(s["bell"], 0.16, 3.4, 0.002, 0.9), 200, 0))


def clapping(s):
    """Half a dozen people who have to."""
    x = band(cut(s["clap"], 1.45, 5.7, 0.05, 1.2), 260, 9000)
    return level(echo(x, 0.35, 0.3, 3500, 0.008)[:seconds(4.6)])


def van_leaves(s):
    """Two seconds of the engine, then it pulls away and is gone."""
    return level(band(cut(s["van"], 5.9, 14.6, 0.25, 3.0), 55, 7000))


def handcuffs(s):
    return level(band(cut(s["cuffs"], 1.36, 2.75, 0.004, 0.3), 250, 0))


MADE = {
    "call_floor": (call_floor, "office", "two stretches of 32 s over each other, 140-2200 Hz, about 22 s looped (the fourth floor)"),
    "lane_air": (lane_air, "city", "100-150 s, 70-2400 Hz, about 24 s looped (the lane)"),
    "desk_bell": (desk_bell, "bell", "0.16-3.4 s (the bell on the board)"),
    "clapping": (clapping, "clap", "1.45-5.7 s, in a small room"),
    "van_leaves": (van_leaves, "van", "5.9-14.6 s"),
    "handcuffs": (handcuffs, "cuffs", "1.36-2.75 s"),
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
            json.dump({"file": name + ".wav", "made_by": "Tools/Audio/floor_sounds.py", "note": note, "license": "cc0",
                       "sources": [{"title": title, "creator": creator, "license": "cc0", "license_url": CC0, "foreign_landing_url": url}],
                       "length_ms": round(len(y) / SR * 1000)}, f, indent=1, ensure_ascii=False)
        print("| `%s.wav` | Freesound: %s (%s) %s: %s | CC0 1.0 |" % (name, title, creator, url, note))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SFX)
