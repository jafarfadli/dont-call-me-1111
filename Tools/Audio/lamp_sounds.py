"""The sounds of the Story's chapters 5 and 6: a tracker on a key ring, a kettle, a car that turns into the yard, and two
rooms with lamps on (one with a clock on its wall, one where people eat).

Cut from CC0 recordings (SOURCES: Freesound); the tracker's chirp is made here. Written to Assets/_Game/Audio/Sfx, each
with its licence beside it; CREDITS.md lists them. Afterwards: sfx_levels.py, then Tools > Don't Call Me > Audio > Import
Sound Effects.

    python3 Tools/Audio/lamp_sounds.py <folder with the downloads> [<folder to write to>]

The downloads are <the sound's number on Freesound>.mp3 (the previews on its page).
"""
import json
import os
import sys
import wave

import numpy as np

from night_sounds import SFX, SR, band, cut, echo, level, load, loop, mix, seconds
from station_sounds import CC0, even

SOURCES = {
    "kettle": (390537, "Electric Kettle Boiling 170430_1487.wav", "megashroom"),
    "van": (835091, "AMBTown_Van arrives on street parks doors loads drives off_thaighaudio_2025", "thaighaudio"),
    "clock": (211192, "small clock in room", "Yuval"),
    "canteen": (210589, "staff canteen background.wav", "Agonda"),
}


def tag_chirp(_):
    """A piezo no bigger than a coin: two runs of four chirps, thin and hard, in a small room."""
    def chirp(f, length):
        t = np.arange(seconds(length)) / SR
        x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 3 * f * t) + 0.12 * np.sin(2 * np.pi * 5 * f * t)
        return x * np.minimum(1, np.minimum(t / 0.002, (length - t) / 0.008))
    parts = []
    for run in (0.0, 0.62):
        for i, f in enumerate((2780, 2780, 2780, 2780)):
            parts.append((chirp(f, 0.055), 0.02 + run + i * 0.095, 1.0))
    x = band(mix(1.25, *parts), 1800, 11000)
    return level(echo(x, 0.22, 0.16, 7000, 0.006)[:seconds(1.5)], 0.7)


def kettle(s):
    """The switch goes down, the water starts to sing, boils, and the switch jumps back."""
    k = s["kettle"]
    warm = band(cut(k, 28.2, 32.0, 1.4, 0.9), 90, 7000)
    boil = band(cut(k, 86.8, 92.4, 0.9, 1.0), 90, 8000)
    return level(mix(8.5, (cut(k, 0.24, 0.62, 0.004, 0.08), 0, 1.0), (warm, 0.15, 1.0), (boil, 2.9, 1.0)))


def car_arrives(s):
    """Heard through a window: an engine comes nearer and stops, and after a moment one door is shut."""
    v = s["van"]
    engine = cut(v, 35.2, 41.6, 2.6, 0.5) * 2.4
    door = cut(v, 54.9, 56.5, 0.02, 0.9) * 0.55
    return level(echo(band(mix(9.4, (engine, 0, 1.0), (door, 7.4, 1.0)), 55, 2600), 0.3, 0.2, 2000, 0.01)[:seconds(9.4)])


def lamp_room(s):
    """A wall clock in a room where nothing else makes a sound."""
    return level(loop(even(band(cut(s["clock"], 2, 58, 0.05, 0.05), 80, 5000)), 20, 2.0, 0.8), 0.6)


def tables(s):
    """Plates and talk at other tables. Two stretches of the recording lie over each other, so no word can be made out."""
    a, c = (even(band(cut(s["canteen"], t, t + 22, 0.05, 0.05), 140, 3000)) for t in (2, 25))
    x = echo(a + 0.8 * c, 0.45, 0.4, 2400, 0.01)[seconds(0.5):seconds(21.5)]
    return level(loop(x, 15, 2.2, 0.8), 0.7)


MADE = {
    "tag_chirp": (tag_chirp, None, "made in code: two runs of four tones at 2.78 kHz (the tracker on the key ring)"),
    "kettle": (kettle, "kettle", "the switch (0.24 s), then 28.2-32 s running into 86.8-92.4 s"),
    "car_arrives": (car_arrives, "van", "35.2-41.6 s and a door at 54.9 s, below 2.6 kHz (heard through a window)"),
    "lamp_room": (lamp_room, "clock", "80-5000 Hz, about 20 s looped (the counselling room)"),
    "tables": (tables, "canteen", "two stretches of 22 s over each other, 140-3000 Hz, about 15 s looped (the pasta place)"),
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
        about = {"file": name + ".wav", "made_by": "Tools/Audio/lamp_sounds.py", "note": note}
        if key:
            number, title, creator = SOURCES[key]
            url = "https://freesound.org/people/%s/sounds/%d" % (creator, number)
            about.update(license="cc0", sources=[{"title": title, "creator": creator, "license": "cc0", "license_url": CC0, "foreign_landing_url": url}])
            print("| `%s.wav` | Freesound: %s (%s) %s: %s | CC0 1.0 |" % (name, title, creator, url, note))
        else:
            about.update(license="own work", sources=[])
            print("| `%s.wav` | Tools/Audio/lamp_sounds.py: %s | made in code |" % (name, note))
        about["length_ms"] = round(len(y) / SR * 1000)
        with open(os.path.join(out, name + ".license.json"), "w") as f:
            json.dump(about, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SFX)
