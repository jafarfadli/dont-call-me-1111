"""The sounds of the Story's chapter 3: Ms. Seo's car on the way to the station, the station's hall, and the door of
locker 17.

Cut from CC0 recordings (SOURCES: Freesound). Written to Assets/_Game/Audio/Sfx, each with its licence beside it;
CREDITS.md lists them. Afterwards: sfx_levels.py, then Tools > Don't Call Me > Audio > Import Sound Effects.

    python3 Tools/Audio/station_sounds.py <folder with the downloads> [<folder to write to>]

The downloads are <the sound's number on Freesound>.mp3 (the previews on its page).
"""
import json
import os
import sys
import wave

import numpy as np

from night_sounds import SFX, SR, band, cut, echo, level, load, loop, seconds

CC0 = "http://creativecommons.org/publicdomain/zero/1.0/"
SOURCES = {
    "car": (744442, "Car Interior 1", "callmethefoo"),
    "hall": (256626, "EustonStation_ST.wav", "habbis92"),
    "locker": (242227, "LockerOpenClose.wav", "ehohnke"),
}


def even(x, over=1.2):
    """Swells and dips slower than `over` seconds are flattened by half: a bed must not draw the ear."""
    n = seconds(over)
    env = np.sqrt(np.convolve(x ** 2, np.hanning(n) / np.sum(np.hanning(n)), "same") + 1e-9)
    return x * np.sqrt(np.median(env) / env)


def car_ride(s):
    """The engine and the road, from inside: little above 4 kHz, so words stay clear of it."""
    return level(loop(even(band(cut(s["car"], 4, 60, 0.05, 0.05), 45, 4200)), 22, 2.0, 0.8), 0.7)


def station_hall(s):
    """Steps and voices in a high hall. Whoever speaks there speaks English, so the words are washed out: the hall is
    laid over them twice."""
    x = band(cut(s["hall"], 19.6, 47.2, 0.05, 0.05), 110, 2600)
    x = echo(x, 1.5, 0.5, 2400, 0.03)[seconds(0.8):seconds(27.4)]
    return level(loop(even(x), 20, 2.4, 0.8), 0.7)


def locker_door(s):
    """The latch, and the thin door as it swings."""
    return level(band(cut(s["locker"], 13.13, 14.95, 0.006, 0.25), 90, 9000))


MADE = {
    "car_ride": (car_ride, "car", "4-60 s, 45-4200 Hz, about 22 s of it looped (Ms. Seo's car)"),
    "station_hall": (station_hall, "hall", "19.6-47.2 s, 110-2600 Hz, in the echo of a hall, about 20 s of it looped (Yeongdeungpo Station)"),
    "locker_door": (locker_door, "locker", "13.13-14.95 s (locker 17)"),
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
            json.dump({"file": name + ".wav", "made_by": "Tools/Audio/station_sounds.py", "note": note, "license": "cc0",
                       "sources": [{"title": title, "creator": creator, "license": "cc0", "license_url": CC0, "foreign_landing_url": url}],
                       "length_ms": round(len(y) / SR * 1000)}, f, indent=1, ensure_ascii=False)
        print("| `%s.wav` | Freesound: %s (%s) %s: %s | CC0 1.0 |" % (name, title, creator, url, note))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SFX)
