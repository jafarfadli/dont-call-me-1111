"""The sounds of the Story's chapter 2: a cheap motel by the railway (the hold tune of a call centre, the train past the
window, the door and its chain, a knock, the curtain, the desk telephone, the room's hum) and a hospital corridor at
night (its hum, a heart monitor).

Cut and mixed from CC0 recordings (Freesound), except the hold tune (our own melody) and the monitor's beep, which are
made here, as are the faint knocks of the motel's pipes. Written to Assets/_Game/Audio/Sfx, each with its licence beside
it; CREDITS.md lists them. Afterwards: sfx_levels.py, then Tools > Don't Call Me > Audio > Import Sound Effects.

    python3 Tools/Audio/motel_sounds.py <folder with the downloads> [<folder to write to>]

The downloads are <key>.mp3 and <key>.license.json, as ~/.claude/skills/openverse saves them; the Freesound number of
each key is in SOURCES.
"""
import json
import os
import sys
import wave

import numpy as np

from night_sounds import SFX, SR, band, cut, echo, level, load, loop, mix, seconds

rng = np.random.default_rng(1332)

SOURCES = {
    "tr_rl": 568483, "tr_kitchen": 669023, "ch_door": 635516, "ch_chain": 659433, "kn_wood": 383761, "dr_wood": 342873,
    "cu_521": 521218, "hs_foley": 559475, "hs_btn": 714952, "fr_small": 688898, "fr_637": 637570, "vt_soft": 393574,
    "hp_lamps": 383486, "hp_corr": 792444,
}


def fade(x, fade_in, fade_out):
    return cut(x, 0, len(x) / SR, fade_in, fade_out)


def circle(x, length, over=2.0):
    """A loop of x, not peak-levelled. `length` is about what comes out."""
    return loop(x, length, over, 1.0)


def rms(x, db):
    return x * (10 ** (db / 20) / np.sqrt(np.mean(x ** 2)))


# ---------------------------------------------------------------- the tune and the beep, made in code

def piano(freq, length):
    """A soft electric piano: a tine struck (two sines, one bending the other) and dying away."""
    t = np.arange(seconds(length)) / SR
    bend = 1.4 * np.exp(-t * 9) * np.sin(2 * np.pi * freq * t)
    x = np.sin(2 * np.pi * freq * t + bend) + 0.18 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t * 18)
    e = np.minimum(1, t / 0.006) * np.exp(-t * 4.5) * np.minimum(1, (length - t) / 0.05)
    return x * e


def hold_tune(s):
    """Eight notes in C, an answer begun again, and the line is picked up in the middle of it."""
    hz = {"C3": 130.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "C5": 523.25, "D5": 587.33, "E5": 659.26, "F#5": 739.99,
          "G5": 783.99, "A5": 880.00, "B5": 987.77, "C6": 1046.50}
    step = 0.22                                             # an eighth note
    first = [("E5", 0), ("G5", 1), ("C6", 2), ("A5", 4), ("F#5", 5), ("G5", 6), ("D5", 8), ("E5", 9)]
    again = [("E5", 14), ("G5", 15), ("C6", 16), ("B5", 18)]
    under = [("C3", 0), ("F3", 4), ("G3", 8), ("C3", 10), ("A3", 14), ("F3", 18)]
    parts = [(piano(hz[n], 0.9), 0.05 + at * step, 0.5) for n, at in first + again]
    parts += [(piano(hz[n], 0.8), 0.05 + at * step, 0.3) for n, at in under]
    x = mix(4.2, *parts)[:seconds(0.05 + 18 * step + 0.13)]
    x[-seconds(0.006):] *= np.linspace(1, 0, seconds(0.006))
    # the click of somebody picking up, then a breath of open line
    click = band(rng.standard_normal(seconds(0.012)) * np.exp(-np.arange(seconds(0.012)) / seconds(0.003)), 400, 3000)
    x = np.concatenate([x, np.zeros(seconds(0.16))])
    at = len(x) - seconds(0.13)
    x[at:at + len(click)] += click / np.max(np.abs(click)) * 0.3
    return level(phone(x))


def phone(x):
    """A telephone line as tts.phone_line has it (band, presence, a little hiss), but with far gentler compression: a
    voice's squashes a struck note into an organ's."""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    k = np.clip((f - 250) / 120, 0, 1) * np.clip((3500 - f) / 300, 0, 1) * (1 + 0.5 * np.exp(-((f - 1900) / 700) ** 2))
    y = np.fft.irfft(np.fft.rfft(x) * k, n)
    y = np.tanh(y / np.max(np.abs(y)) * 1.1) / np.tanh(1.1)
    return y + rng.standard_normal(n) * 0.003


def monitor_beep(s):
    t = np.arange(seconds(0.2)) / SR
    x = np.sin(2 * np.pi * 932 * t) + 0.12 * np.sin(2 * np.pi * 1864 * t)
    e = np.clip(t / 0.012, 0, 1) * np.clip((0.2 - t) / 0.09, 0, 1) ** 2
    return level(band(x * e, 0, 2600), 0.6)                 # behind glass


# ---------------------------------------------------------------- the motel

def train_pass(s):
    """The train itself, dulled by the window, and the panes and shelves of a room it shakes."""
    n = seconds(8.4)
    t = np.arange(n) / SR
    train = band(s["tr_rl"][seconds(0.9):][:n], 45, 2400)
    shake = band(s["tr_kitchen"][seconds(2.6):][:n], 500, 7000)
    swell = np.interp(t, [0, 2.0, 3.3, 5.2, 6.6, 8.4], [0.0, 0.25, 1.0, 1.0, 0.3, 0.0])
    near = np.interp(t, [0, 2.0, 3.5, 5.0, 6.8, 8.4], [0.0, 0.3, 1.0, 0.9, 0.2, 0.0])
    y = rms(train, -20) * (0.35 + 0.65 * swell) + rms(shake, -27) * near
    return level(fade(y, 0.8, 1.6))


def door_chain(s):
    return level(cut(s["ch_door"], 35.6, 36.2, fade_out=0.12), 0.7)


def door_chain_off(s):
    """The chain run back along its track, then dropped against the frame."""
    run = level(cut(s["ch_chain"], 17.5, 18.2, fade_out=0.1), 1)
    drop = level(cut(s["ch_door"], 35.6, 36.2, fade_out=0.15), 1)
    return level(mix(1.1, (run, 0.0, 0.7), (drop, 0.5, 1.0)))


def knock(s):
    return level(cut(s["kn_wood"], 0.73, 1.93, fade_out=0.15))


def motel_door_open(s):
    return level(cut(s["dr_wood"], 13.86, 15.10, fade_out=0.2))


def motel_door_close(s):
    return level(cut(s["dr_wood"], 9.10, 9.95, fade_out=0.1))


def curtain(s):
    return level(cut(s["cu_521"], 1.13, 1.98, 0.03, 0.15), 0.7)


def handset(s):
    up = level(cut(s["hs_foley"], 0.0, 0.34, fade_out=0.05), 1)
    keys = level(cut(s["hs_btn"], 2.0, 3.3, fade_out=0.08), 1)
    return level(mix(2.0, (up, 0.0, 0.8), (keys, 0.62, 0.7)))


def pipe(freq, length=0.9):
    """A water pipe in the wall taking a knock: a few partials that do not agree, dulled by the plaster."""
    t = np.arange(seconds(length)) / SR
    x = sum(a * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 6), (2.76, 0.5, 10), (5.4, 0.2, 18)))
    return band(x * np.minimum(1, t / 0.003), 80, 900)


def motel_hum(s):
    fridge = rms(band(s["fr_small"], 45, 4000), -30)
    air = rms(band(s["fr_637"], 90, 3000), -38)[seconds(1):][:len(fridge)]
    y = circle(fridge[:len(air)] + air, 26.0)
    for at, f, g in ((5.3, 212, 1.0), (5.75, 205, 0.55), (17.9, 164, 0.7)):
        k = pipe(f)
        a = seconds(at)
        y[a:a + len(k)] += k / np.max(np.abs(k)) * np.max(np.abs(y)) * 0.22 * g
    return level(y, 0.5)


# ---------------------------------------------------------------- the hospital

def hospital_hum(s):
    air = rms(band(s["vt_soft"], 50, 2200), -30)
    room = rms(band(s["hp_lamps"], 300, 7000), -42)[seconds(1):]     # a real corridor's lamps over it
    n = min(len(air), len(room))
    y = circle(air[:n] + room[:n], 28.0)
    for (a, b), at, g in (((26.78, 28.61), 7.0, 1.0), ((0.4, 3.4), 19.5, 0.6)):
        steps = echo(band(cut(s["hp_corr"], a, b, 0.2, 0.4), 150, 1100), 1.4, 0.65, 1500)
        i = seconds(at)
        steps = steps[:len(y) - i]
        y[i:i + len(steps)] += steps / np.max(np.abs(steps)) * np.max(np.abs(y)) * 0.3 * g
    return level(y, 0.5)


MADE = {
    "hold_tune": (hold_tune, (), "our own melody on a synthesised electric piano, through a telephone line (the band of tts.phone_line, gentler compression)"),
    "train_pass": (train_pass, ("tr_rl", "tr_kitchen"), "the train below 2.4 kHz, the rattle of a room above 500 Hz"),
    "door_chain": (door_chain, ("ch_door",), "35.6-36.2 s"),
    "door_chain_off": (door_chain_off, ("ch_chain", "ch_door"), "the run along the track (17.5-18.2 s) and the drop (35.6-36.2 s)"),
    "knock": (knock, ("kn_wood",), "0.73-1.93 s"),
    "motel_door_open": (motel_door_open, ("dr_wood",), "13.86-15.1 s"),
    "motel_door_close": (motel_door_close, ("dr_wood",), "9.1-9.95 s"),
    "curtain": (curtain, ("cu_521",), "1.13-1.98 s"),
    "handset": (handset, ("hs_foley", "hs_btn"), "the handset lifted, then the keys"),
    "motel_hum": (motel_hum, ("fr_small", "fr_637"), "a small fridge and the air of a kitchen, looped; the pipe knocks are made in code"),
    "hospital_hum": (hospital_hum, ("vt_soft", "hp_lamps", "hp_corr"), "soft ventilation and a corridor's lamps, looped, with far footsteps twice"),
    "monitor_beep": (monitor_beep, (), "a sine tone made in code"),
}


def main(sources, out):
    s = {key: load(os.path.join(sources, key + ".mp3")) for key in SOURCES}
    os.makedirs(out, exist_ok=True)
    for name, (make, keys, note) in MADE.items():
        y = make(s)
        with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
        info = []
        for key in keys:
            with open(os.path.join(sources, key + ".license.json")) as f:
                info.append(json.load(f))
        with open(os.path.join(out, name + ".license.json"), "w") as f:
            json.dump({"file": name + ".wav", "made_by": "Tools/Audio/motel_sounds.py", "note": note, "license": "cc0" if keys else "made in code", "sources": info,
                       "length_ms": round(len(y) / SR * 1000)}, f, indent=1, ensure_ascii=False)
        print("%-16s %5.2f s" % (name, len(y) / SR))
        print("| `%s.wav` | %s | %s |" % (name, "; ".join("Freesound: %s (%s) %s" % (i["title"], i["creator"], i["foreign_landing_url"]) for i in info) + (": " if info else "Tools/Audio/motel_sounds.py: ") + note,
                                          "CC0 1.0" if info else "made in code"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SFX)
