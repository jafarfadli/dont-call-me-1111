"""The game's short musical stingers, in D minor like the investigation music.

Each stinger is a few notes from the earshot sound bank (mallets, a low impact: the owner's tool, sounds
made in code), rendered at the pitches below and mixed here:
  clue          a clue found              glockenspiel A5 D6 F6 rising over a marimba D4
  stamp_true    a claim stamped TRUE      marimba and glockenspiel, up a fourth (A5 to D6)
  stamp_false   a claim stamped FALSE     marimba, down a fifth (A4 to D4), a soft glockenspiel on top
  call_in       a call starts ringing     a low impact and a sub drop on D, glockenspiel D6 against Eb6
                                          (a minor second: something is off)
The two stamp stingers wait STAMP_LEAD seconds, so the rubber stamp's thump lands first. Neither says
whether the stamp was right: they follow the player's choice, not the truth.

Writes Assets/_Game/Audio/Sfx/<name>.wav with <name>.license.json; then run sfx_levels.py and
Tools > Don't Call Me > Audio > Import Sound Effects.

Run: python3 Tools/Audio/stingers.py   (needs numpy, ffmpeg and the earshot CLI)
"""
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "Assets", "_Game", "Audio", "Sfx")
SR = 44100
STAMP_LEAD = 0.07
TAIL = 0.3

# name -> what it is, then its notes: (earshot sound, pitch, level, start in seconds)
STINGERS = {
    "clue": ("a clue found", [
        ("mallet/marimba", "D4", 0.45, 0.0),
        ("mallet/glock", "A5", 0.7, 0.0),
        ("mallet/glock", "D6", 0.8, 0.085),
        ("mallet/glock", "F6", 0.6, 0.17),
    ]),
    "stamp_true": ("a claim stamped TRUE", [
        ("mallet/marimba", "D5", 0.55, STAMP_LEAD),
        ("mallet/glock", "A5", 0.6, STAMP_LEAD),
        ("mallet/glock", "D6", 0.75, STAMP_LEAD + 0.075),
    ]),
    "stamp_false": ("a claim stamped FALSE", [
        ("mallet/marimba", "A4", 0.7, STAMP_LEAD),
        ("mallet/glock", "F5", 0.3, STAMP_LEAD),
        ("mallet/marimba", "D4", 0.85, STAMP_LEAD + 0.11),
        ("mallet/glock", "D5", 0.35, STAMP_LEAD + 0.11),
    ]),
    "call_in": ("a call starts ringing", [
        ("pro_impact/short", "D2", 1.0, 0.0),
        ("pro_sub_drop/low", "D1", 0.5, 0.0),
        ("mallet/glock", "D6", 0.35, 0.0),
        ("mallet/glock", "Eb6", 0.3, 0.0),
    ]),
}


def render(sound, pitch, tmp):
    """One note from the earshot bank, mono float at SR."""
    path = os.path.join(tmp, f"{sound.replace('/', '_')}_{pitch}.wav")
    if not os.path.exists(path):
        subprocess.run(["earshot", "sfx", "render", sound, "--pitch", pitch, "--sr", str(SR), "-o", path],
                       check=True, capture_output=True)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f4").astype(np.float64)


def mix(notes, tmp):
    parts = [(render(s, p, tmp), level, int(start * SR)) for s, p, level, start in notes]
    y = np.zeros(max(len(x) + at for x, _, at in parts) + int(TAIL * SR))
    for x, level, at in parts:
        y[at:at + len(x)] += x * level
    fade = int(0.05 * SR)
    y[-fade:] *= np.linspace(1, 0, fade)
    return y / (np.max(np.abs(y)) + 1e-12) * 10 ** (-3 / 20)


def write(name, y, what, notes):
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    lic = {
        "source": "earshot sound bank, mixed by Tools/Audio/stingers.py: " + ", ".join(f"{s} {p}" for s, p, _, _ in notes),
        "licence": "made in code by the owner's earshot tool",
        "what": what,
        "file": name + ".wav",
        "length_ms": round(len(y) / SR * 1000),
    }
    with open(os.path.join(OUT, name + ".license.json"), "w") as f:
        json.dump(lic, f, indent=1)


def main():
    names = sys.argv[1:] or list(STINGERS)
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            what, notes = STINGERS[name]
            y = mix(notes, tmp)
            write(name, y, what, notes)
            print(f"{name}.wav  {len(y) / SR:.2f} s  ({what})")


if __name__ == "__main__":
    main()
