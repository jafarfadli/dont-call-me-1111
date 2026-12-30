"""The sounds of the Story's night (StoryDirector, 23:46): the chair and the fall in the kitchen, somebody running up the
stairs, the lock on the front door, the door thrown open, wind in the doorway, the ambulance, and 1-1-9 on the phone.

Cut and mixed from CC0 recordings (SOURCES: Freesound, found through Openverse), except the tones of the lock and the
phone, which are pure tones in real life too and are made here. Written to Assets/_Game/Audio/Sfx, each with its licence
beside it; CREDITS.md lists them. Afterwards: sfx_levels.py, then Tools > Don't Call Me > Audio > Import Sound Effects.

    python3 Tools/Audio/night_sounds.py <folder with the downloads> [<folder to write to>]

The downloads are <key>.mp3 and <key>.license.json, as ~/.claude/skills/openverse saves them.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, "..", "..", "Assets", "_Game", "Audio", "Sfx")
SR = 44100
rng = np.random.default_rng(119)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").astype(np.float64)


def seconds(n):
    return int(round(n * SR))


def cut(x, a, b, fade_in=0.004, fade_out=0.06):
    y = x[seconds(a):seconds(b)].copy()
    i, o = seconds(fade_in), seconds(fade_out)
    y[:i] *= np.linspace(0, 1, i)
    y[-o:] *= np.linspace(1, 0, o) ** 2
    return y


def band(x, low=0.0, high=0.0, order=2):
    """Everything below `low` and above `high` fades away (by `order` times 6 dB an octave), without moving in time."""
    n = len(x) + SR // 2
    f = np.fft.rfftfreq(n, 1 / SR)
    k = np.ones_like(f)
    if low:
        k *= 1 / np.sqrt(1 + (low / np.maximum(f, 1e-3)) ** (2 * order))
    if high:
        k *= 1 / np.sqrt(1 + (f / high) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(x, n) * k, n)[:len(x)]


def echo(x, tail, mix, high, before=0.012):
    """The sound of a stairwell or a corridor: a tail of noise that dies away, darker than what made it."""
    t = np.arange(seconds(tail * 1.6)) / SR
    ir = band(rng.standard_normal(len(t)) * 10 ** (-3 * t / tail), 150, high)
    ir = np.concatenate([np.zeros(seconds(before)), ir])
    ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    return np.concatenate([x, np.zeros(len(ir))]) * (1 - mix) + wet * mix


def level(x, peak=0.8):
    return x * (peak / np.max(np.abs(x)))


def mix(length, *parts):
    """Each part is (sound, when it starts in seconds, gain)."""
    out = np.zeros(seconds(length))
    for x, at, gain in parts:
        a = seconds(at)
        x = x[:len(out) - a]
        out[a:a + len(x)] += x * gain
    return out


def loop(x, length, over, slack=1.0):
    """About `length` seconds of x, made to run in a circle: taken where the end sounds most like the beginning, and faded
    into it over `over` seconds."""
    hop, n = 1024, seconds(over)
    env = np.abs(np.fft.rfft(np.stack([x[i:i + 4096] * np.hanning(4096) for i in range(0, len(x) - 4096, hop)]), axis=1))[:, 10:260]
    env = np.log(env + 1e-3)
    env -= env.mean(axis=0)
    env /= np.linalg.norm(env, axis=1, keepdims=True)
    w = n // hop
    best = (-1, 0, 0)
    for i in range(0, len(env) - w - int(length * SR / hop), 2):
        for j in range(i + int((length - slack) * SR / hop), min(i + int((length + slack) * SR / hop), len(env) - w)):
            best = max(best, (np.mean(np.sum(env[i:i + w] * env[j:j + w], axis=1)), i * hop, j * hop))
    fit, start, end = best
    y = x[start:end].copy()
    t = np.linspace(0, 1, n)
    y[:n] = y[:n] * np.sqrt(t) + x[end:end + n] * np.sqrt(1 - t)
    print("  loop of %.2f s from %.2f s, fits %.2f" % (len(y) / SR, start / SR, fit))
    return y


def tone(freqs, length, edge=0.004, die=0.0):
    t = np.arange(seconds(length)) / SR
    x = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    e = np.minimum(1, np.minimum(t, length - t) / edge)
    return x * e * (np.exp(-t * die) if die else 1)


# ---------------------------------------------------------------- the sounds

def chair_fall(s):
    return level(cut(s["chair"], 4.175, 5.15, fade_out=0.3))


def stairs_run(s):
    """Up the stairs outside: dull and far at first, then right behind the door."""
    x = echo(s["stairs1"], 1.1, 0.42, 2600)[:seconds(3.2)]
    t = np.arange(len(x)) / SR
    near = np.clip(t / 2.5, 0, 1)
    y = band(x, 70, 520) * (1 - near) + band(x, 70, 1700) * near
    y *= 10 ** ((-15 + 15 * near ** 0.8) / 20)
    y[-seconds(0.4):] *= np.linspace(1, 0, seconds(0.4)) ** 2
    return level(y)


def door_code(s):
    """Four keys on the outside, pressed fast; the lock answers with its little tune and draws the bolt."""
    keys = [(band(tone((f, f * 2.01), 0.075, die=9), 0, 2600), i * 0.155, 0.36) for i, f in enumerate((1319, 1319, 1568, 1319))]
    tune = [(tone((f, f * 3.0), 0.095 if i < 2 else 0.22, die=6), 0.74 + i * 0.095, 0.30) for i, f in enumerate((1568, 2093, 2637))]
    motor = band(cut(s["keypad"], 1.25, 1.85, fade_out=0.08), 160, 6000)
    bolt = cut(s["metalpush"], 0.42, 0.70, fade_out=0.08)
    y = mix(1.75, *keys, *tune, (level(motor, 1), 0.86, 0.42), (level(bolt, 1), 1.38, 0.55))
    return level(echo(y, 0.35, 0.16, 3500)[:len(y)])


def door_burst(s):
    """A steel door pushed open so hard that it hits the wall of the landing."""
    whip = level(cut(s["aptfast"], 0.0, 0.60, fade_out=0.12), 1)
    latch = level(cut(s["metalpush"], 0.40, 0.95, fade_out=0.1), 1)
    boom = level(cut(s["metalpush"], 6.86, 7.80, fade_out=0.3), 1)
    y = mix(1.9, (latch, 0.0, 0.75), (whip, 0.03, 0.70), (boom, 0.40, 0.95))
    return level(echo(y, 0.9, 0.24, 2800)[:len(y)])


def knees(s):
    """Somebody drops to the knees on the kitchen floor."""
    x = s["body_fall"]
    fast = np.interp(np.arange(0, len(x), 1.22), np.arange(len(x)), x)
    return level(cut(band(fast, 60, 1500), 0.0, 0.34, fade_out=0.16))


def even(x, over=2.0):
    """The same loudness all the way, for a recording that comes near and goes away."""
    n = seconds(over)
    k = np.hanning(n)
    size = len(x) + n
    env = np.fft.irfft(np.fft.rfft(x ** 2, size) * np.fft.rfft(k / k.sum(), size), size)[n // 2:n // 2 + len(x)]
    return x / np.sqrt(np.maximum(env, env.max() * 0.02))


def siren(s):
    """Two whole rises and falls."""
    x = even(band(s["siren1"], 380, 2200, 3))[seconds(4.0):seconds(18.5)]
    return level(loop(x, 7.75, 0.5, 0.25), 0.5)


def wind(s):
    x = band(s["wind1"], 90, 3200)[seconds(4.5):]
    return level(loop(x, 16.0, 2.0), 0.5)


def dial_tones(s):
    """1, 1, 9 under a thumb, and the line begins to ring: heard from the phone in his hand."""
    parts = [(tone((697, 1209), 0.13), 0.0, 0.5), (tone((697, 1209), 0.13), 0.42, 0.5), (tone((852, 1477), 0.15), 0.86, 0.5), (tone((440, 480), 1.0, edge=0.02), 1.75, 0.34)]
    return level(band(mix(2.8, *parts), 320, 3300, 3))


MADE = {
    "chair_fall": (chair_fall, ("chair",), "4.18-5.15 s (the chair by the table, before Mom's fall)"),
    "stairs_run": (stairs_run, ("stairs1",), "darker and quieter at first, in a stairwell's echo (Arin on her way up)"),
    "door_code": (door_code, ("keypad", "metalpush"), "the motor and the bolt; the keys and the tune are tones made in code"),
    "door_burst": (door_burst, ("aptfast", "metalpush"), "the swing, the latch and the blow, in a corridor's echo"),
    "knees": (knees, ("body_fall",), "the first 0.34 s, faster and darker"),
    "siren": (siren, ("siren1",), "7.8 s of it looped, 380-2200 Hz, made even (the ambulance)"),
    "wind": (wind, ("wind1",), "looped, 90-3200 Hz (the open front door)"),
    "dial_tones": (dial_tones, (), "the phone network's own tones, made in code"),
}


def main(sources, out):
    s = {}
    for key in sorted({k for _, keys, _ in MADE.values() for k in keys}):
        s[key] = load(os.path.join(SFX, "body_fall.wav") if key == "body_fall" else os.path.join(sources, key + ".mp3"))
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
            with open(os.path.join(SFX, "body_fall.license.json") if key == "body_fall" else os.path.join(sources, key + ".license.json")) as f:
                info.append(json.load(f))
        with open(os.path.join(out, name + ".license.json"), "w") as f:
            json.dump({"file": name + ".wav", "made_by": "Tools/Audio/night_sounds.py", "note": note, "license": "cc0" if keys else "made in code", "sources": info,
                       "length_ms": round(len(y) / SR * 1000)}, f, indent=1, ensure_ascii=False)
        print("%-11s %5.2f s" % (name, len(y) / SR))
        print("| `%s.wav` | %s | %s |" % (name, "; ".join("Freesound via Openverse — %s (%s) %s" % (i["title"], i["creator"], i["foreign_landing_url"]) for i in info) + (": " if info else "Tools/Audio/night_sounds.py: ") + note,
                                          "CC0 1.0" if info else "made in code"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else SFX)
