"""Levels for the recorded sound effects (Assets/_Game/Audio/Sfx), measured against the music and the voices.

1. The takes of one sound (<role>_1.wav, <role>_2.wav...) are brought to the same loudness, the median of
   their loudest moments (EBU R128 momentary maximum), so a random take is never suddenly louder or quieter.
   Peaks stay under -1 dBFS (a soft limiter). The files are rewritten in place; takes already within 0.5 dB
   are left alone, so running it again changes nothing.
2. Each of Sfx's names gets a gain so that, played where the game plays it (its usual Sfx.Play gain, the
   scenes' Sfx volume 0.6 and the default SFX setting 0.8), its loudest moment reaches the loudness in
   TARGETS. Written to Assets/_Game/Audio/Sfx/levels.json, which Audio > Import Sound Effects reads.

The targets sit around the rest of the mix at the default settings: the callers' voices at -16 LUFS
(tts.py levels them), the investigation music at about -26 LUFS (-22 at its loudest), the title at -21.
Stingers sit just above the music, things the player does a little under it, small ticks well under.

Run: python3 Tools/Audio/sfx_levels.py   (then Tools > Don't Call Me > Audio > Import Sound Effects)
Needs numpy and ffmpeg.
"""
import glob
import json
import os
import re
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SFX = os.path.join(ROOT, "Assets", "_Game", "Audio", "Sfx")
CEILING = 0.89
CHAIN = 0.6 * 0.8          # the scenes' Sfx volume times the default SFX setting
MAX_GAIN = 4.0             # SfxBank.Entry.gain's range

# Sfx name -> (role, the gain the game usually plays it at, target loudest moment in LUFS)
TARGETS = {
    "call_in": ("call_in", 0.9, -20.0),
    "clue": ("clue", 0.8, -21.0),
    "buzz": ("phone_vibrate", 0.9, -21.0),
    "stamp": ("stamp", 0.85, -24.0),
    "stamp_true": ("stamp_true", 0.8, -24.0),
    "stamp_false": ("stamp_false", 0.8, -24.0),
    "pen": ("pen_circle", 0.9, -27.0),
    "drawer_open": ("drawer_open", 0.8, -27.0),
    "drawer_close": ("drawer_close", 0.7, -25.0),
    "paper": ("paper", 0.6, -29.0),
    "footstep": ("footstep", 0.8, -29.0),
    "chair": ("chair", 0.5, -31.0),
    "mouse_click": ("mouse_click", 1.0, -31.0),
    "whoosh": ("phone_handle", 0.5, -32.0),
    "tick": ("clock_tick", 0.8, -32.0),
    "click": ("ui_tap", 0.5, -33.0),
    "key": ("key", 0.55, -34.0),
    "type": ("key", 0.6, -36.0),
    "hover": ("hover", 0.6, -37.0),
    "room_tone": ("room_tone", 0.8, -41.0),
    # Day 2's rain at the window: heard all afternoon, so well under the voices and the music.
    "rain": ("rain_window", 0.8, -36.0),
    # The cat, close to the ear, and still under a caller who goes on talking.
    "purr": ("purr", 0.8, -29.0),
    # The Story's beds and the fall in the kitchen.
    "plant_floor": ("plant_floor", 1.0, -35.0),
    "plant_wall": ("plant_wall", 1.0, -41.0),
    "bus_ride": ("bus_ride", 1.0, -36.0),
    "body_fall": ("body_fall", 1.0, -19.0),
    # The night (night_sounds.py): the door is the loudest thing in the chapter; the siren and the wind lie under words.
    "chair_fall": ("chair_fall", 1.0, -21.0),
    "stairs_run": ("stairs_run", 1.0, -21.0),
    "door_code": ("door_code", 1.0, -24.0),
    "door_burst": ("door_burst", 1.0, -17.0),
    "knees": ("knees", 1.0, -23.0),
    "dial_119": ("dial_tones", 1.0, -26.0),
    "siren": ("siren", 1.0, -25.0),
    "wind": ("wind", 1.0, -33.0),
    # The kitchen at 06:40 (home_sounds.py): Mom's bowls lie well under the words.
    "slide_door": ("slide_door", 1.0, -25.0),
    "kitchen": ("kitchen", 1.0, -36.0),
    # Chapter 2 (motel_sounds.py): the tune is a clue and plays as loud as a voice allows; the two hums lie under words.
    "hold_tune": ("hold_tune", 1.0, -19.0),
    "train_pass": ("train_pass", 1.0, -22.0),
    "door_chain": ("door_chain", 1.0, -30.0),
    "door_chain_off": ("door_chain_off", 1.0, -26.0),
    "knock": ("knock", 1.0, -20.0),
    "motel_door_open": ("motel_door_open", 1.0, -26.0),
    "motel_door_close": ("motel_door_close", 1.0, -24.0),
    "curtain": ("curtain", 1.0, -30.0),
    "handset": ("handset", 1.0, -27.0),
    "motel_hum": ("motel_hum", 1.0, -40.0),
    "hospital_hum": ("hospital_hum", 1.0, -40.0),
    "monitor_beep": ("monitor_beep", 1.0, -30.0),
    # Chapter 3 (station_sounds.py): two beds under words, and the locker, close before him.
    "car_ride": ("car_ride", 1.0, -37.0),
    "station_hall": ("station_hall", 1.0, -36.0),
    "locker_door": ("locker_door", 1.0, -23.0),
    # Chapter 4 (floor_sounds.py): the office lies under whole phone calls; the bell and the cuffs cut through.
    "call_floor": ("call_floor", 1.0, -37.0),
    "lane_air": ("lane_air", 1.0, -37.0),
    "desk_bell": ("desk_bell", 1.0, -21.0),
    "clapping": ("clapping", 0.7, -25.0),
    "van_leaves": ("van_leaves", 1.0, -22.0),
    "handcuffs": ("handcuffs", 1.0, -24.0),
    # Chapters 5 and 6 (lamp_sounds.py): the chirp comes out of a drawer or a pocket; the clock is all there is in her room.
    "tag_chirp": ("tag_chirp", 1.0, -25.0),
    "kettle": ("kettle", 1.0, -29.0),
    "car_arrives": ("car_arrives", 1.0, -25.0),
    "lamp_room": ("lamp_room", 1.0, -39.0),
    "tables": ("tables", 1.0, -37.0),
}


def read(path):
    with wave.open(path) as w:
        ch, sr = w.getnchannels(), w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
    return x.reshape(-1, ch), sr


def write(path, x, sr):
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def loudest(x, sr):
    """The loudest moment (EBU R128 momentary loudness, 400 ms) in LUFS; short sounds are padded with silence."""
    pad = np.concatenate([x, np.zeros((int(0.5 * sr), x.shape[1]))])
    pcm = (np.clip(pad, -1, 1) * 32767).astype("<i2").tobytes()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-f", "s16le", "-ar", str(sr),
                        "-ac", str(x.shape[1]), "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=pcm, capture_output=True)
    m = [float(v) for v in re.findall(r"M:\s*(-?[\d.]+)", r.stderr.decode())]
    return max(m) if m else -70.0


def limit(x, knee=0.6):
    a = np.abs(x)
    over = a > knee
    y = x.copy()
    y[over] = np.sign(x[over]) * (knee + (CEILING - knee) * np.tanh((a[over] - knee) / (CEILING - knee)))
    return y


def takes():
    roles = {}
    for path in sorted(glob.glob(os.path.join(SFX, "*.wav"))):
        role = os.path.basename(path)[:-4]
        head, _, tail = role.rpartition("_")
        if head and tail.isdigit():
            role = head
        roles.setdefault(role, []).append(path)
    return roles


def main():
    roles = takes()
    level = {}
    for role, paths in roles.items():
        loud = {p: loudest(*read(p)) for p in paths}
        ref = float(np.median(list(loud.values())))
        for p, now in loud.items():
            if abs(now - ref) > 0.5:
                x, sr = read(p)
                y = limit(x * 10 ** ((ref - now) / 20))
                write(p, y, sr)
                print(f"  {os.path.basename(p)}: {now:.1f} -> {loudest(y, sr):.1f} LUFS")
        level[role] = ref
    sounds = []
    for name, (role, usual, target) in TARGETS.items():
        if role not in level:
            print(f"{name}: no recording for {role}")
            continue
        gain = 10 ** ((target - level[role]) / 20) / (usual * CHAIN)
        clipped = min(gain, MAX_GAIN)
        sounds.append({"name": name, "gain": round(clipped, 3)})
        reach = level[role] + 20 * np.log10(clipped * usual * CHAIN)
        print(f"{name:13s} {role:14s} takes at {level[role]:6.1f}  gain {clipped:5.2f}  in game {reach:6.1f} LUFS"
              + ("  (gain capped)" if gain > MAX_GAIN else ""))
    with open(os.path.join(SFX, "levels.json"), "w") as f:
        json.dump({"sounds": sounds}, f, indent=1)


if __name__ == "__main__":
    main()
