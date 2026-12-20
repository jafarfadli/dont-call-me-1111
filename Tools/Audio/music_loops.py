"""The game's music loops, cut from the ElevenLabs Music tracks in Tools/Audio/MusicSource.

Each source (90 s, instrumental; the prompts are in MusicSource/prompts.json) becomes a seamless loop:
the script looks for two moments, one near the start and one near the end, where the music sounds the
same for the next few seconds, aligns them to the sample, and cuts the loop between them with a short
crossfade into what came just before the start, so the seam plays what the music itself would have.

Writes to Assets/_Game/Audio/Music (the names the scenes already use):
  home_lofi.wav          the title screen            <- title.mp3
  investigate_calm.wav   the investigation, calm     <- investigate.mp3, low-passed and a little softer
  investigate_tense.wav  the investigation, tense    <- investigate.mp3 as it is
  morning.wav            the next morning            <- morning.mp3
The two investigation layers are the same loop, so they stay on the same sample; MusicPlayer brings the
full one in as time runs out, and the music opens up (hi-hats, ticks, the melody's edge).

Run: python3 Tools/Audio/music_loops.py   (then Tools > Don't Call Me > Audio > Import Music)
Needs numpy and ffmpeg. music.py (the older loops made note by note) is kept for reference.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, "MusicSource")
OUT = os.path.join(ROOT, "Assets", "_Game", "Audio", "Music")
SR = 44100
HOP = 1024
FADE = 0.06          # seconds of crossfade at the seam
CONTEXT = 4.0        # seconds of music compared after each candidate point

# loop name -> (source, target loudness in LUFS, low-pass cutoff in Hz or None, minimum loop length in s)
LOOPS = {
    "home_lofi": ("title.mp3", -16.0, None, 55.0),
    "investigate_tense": ("investigate.mp3", -18.0, None, 55.0),
    "investigate_calm": ("investigate.mp3", -19.5, 1400.0, 55.0),
    "morning": ("morning.mp3", -16.0, None, 55.0),
}


def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)


def features(mono):
    """Log band energies per hop: what the music sounds like, moment by moment."""
    n = (len(mono) - 2048) // HOP
    win = np.hanning(2048)
    frames = np.stack([mono[i * HOP:i * HOP + 2048] * win for i in range(n)])
    mag = np.abs(np.fft.rfft(frames, axis=1))
    edges = np.geomspace(2, mag.shape[1] - 1, 33).astype(int)
    bands = np.stack([mag[:, a:b].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1)
    f = np.log1p(bands)
    return (f - f.mean(0)) / (f.std(0) + 1e-9)


def find_loop(x, min_len):
    """Start and end samples whose next CONTEXT seconds match best, the end at least min_len after the start."""
    mono = x.mean(1)
    f = features(mono)
    ctx = int(CONTEXT * SR / HOP)
    fps = SR / HOP
    g = f @ f.T                                   # similarity of every pair of moments
    sq = np.concatenate([[0.0], np.cumsum((f * f).sum(1))])
    norm = lambda i, n: np.sqrt(sq[i + ctx] - sq[i])
    best = (-1e9, 0, 0)
    for a in range(int(3 * fps), int(14 * fps)):
        lo, hi = a + int(min_len * fps), len(f) - ctx - int(2 * fps)
        if hi <= lo:
            continue
        num = sum(g[a + k, lo + k:hi + k] for k in range(ctx))
        b_idx = np.arange(lo, hi)
        s = num / (norm(a, ctx) * norm(b_idx, ctx) + 1e-9)
        i = int(np.argmax(s))
        if s[i] > best[0]:
            best = (float(s[i]), a, lo + i)
    score, a, b = best
    a, b = a * HOP, b * HOP
    # Align the end to the sample: shift it within +-25 ms to best match the waveform after the start.
    w, r = int(0.2 * SR), int(0.025 * SR)
    ref = mono[a:a + w]
    shifts = range(-r, r + 1)
    corr = [float(ref @ mono[b + s:b + s + w]) for s in shifts]
    b += list(shifts)[int(np.argmax(corr))]
    return a, b, score


def cut(x, a, b):
    """x[a:b] as a loop: its last FADE seconds blend into the music just before a, which leads into x[a]."""
    n = int(FADE * SR)
    loop = x[a:b].copy()
    t = np.linspace(0, 1, n)[:, None]
    fade_out, fade_in = np.cos(t * np.pi / 2), np.sin(t * np.pi / 2)
    loop[-n:] = x[b - n:b] * fade_out + x[a - n:a] * fade_in
    return loop


def lowpass(x, cutoff):
    """A gentle low-pass (a 2nd-order Butterworth's slope, no phase shift), done in the frequency domain
    over the whole loop, so it treats the loop as the ring it is: the seam stays seamless."""
    spec = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(spec * gain[:, None], len(x), axis=0)


def loudness(x):
    """Integrated loudness (LUFS) from ffmpeg's EBU R128 meter."""
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128", "-f", "null", "-"], input=pcm, capture_output=True)
    lines = [l for l in r.stderr.decode().splitlines() if l.strip().startswith("I:")]
    return float(lines[-1].split()[1])


def write(path, x):
    import wave
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    cache = {}
    report = {}
    for name, (src, lufs, cutoff, min_len) in LOOPS.items():
        if src not in cache:
            x = decode(os.path.join(SRC, src))
            a, b, score = find_loop(x, min_len)
            cache[src] = (cut(x, a, b), a, b, score)
        loop, a, b, score = cache[src]
        y = lowpass(loop, cutoff) if cutoff else loop
        gain = 10 ** ((lufs - loudness(y)) / 20)
        y = y * gain
        peak = np.max(np.abs(y))
        if peak > 0.89:                      # keep about 1 dB of headroom
            y *= 0.89 / peak
        write(os.path.join(OUT, name + ".wav"), y)
        report[name] = {"source": src, "start_s": round(a / SR, 3), "end_s": round(b / SR, 3),
                        "length_s": round(len(y) / SR, 2), "match": round(score, 3), "lufs": round(loudness(y), 1)}
        print(f"{name}: {src} {a / SR:.2f}-{b / SR:.2f} s ({len(y) / SR:.1f} s, match {score:.3f}), {report[name]['lufs']} LUFS")
    json.dump(report, open(os.path.join(SRC, "loops.json"), "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
