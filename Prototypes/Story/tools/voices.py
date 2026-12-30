"""The Story's voices: every line of its calls (tools/lines.json, written by Unity: Story → Export Voice Lines), said by
its ElevenLabs voice (ELEVEN; needs ELEVENLABS_API_KEY) or else a macOS `say` voice (SAY), shaped like a phone line with
the game's own filter (Tools/Audio/tts.py), levelled like the game's (tts.level: -16 LUFS), and saved as small MP3s in
voices/ with voices/manifest.json, which Unity packs (Story → 5. Pack Voices). Lines already made are kept; files no line
uses any more are removed.

What people say face to face in the Story's rooms is read from StoryDirector.cs (its Say lines). Those lines get no
phone line but a little of the room they are said in, and new ones are only made with --room: until then the game shows
them as text.

Run: python3 Prototypes/Story/tools/voices.py
     python3 Prototypes/Story/tools/voices.py --room    (the lines said in the rooms as well)
     python3 Prototypes/Story/tools/voices.py --cost    (counts the characters still to be made; renders nothing)
     python3 Prototypes/Story/tools/voices.py --level   (re-level the MP3s already made; renders nothing)
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STORY = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(STORY, "..", "..", "Tools", "Audio"))
import tts  # noqa: E402  (the game's voice script: say, to_wav, read, phone_line, trim, write)

OUT = os.path.join(STORY, "voices")
DIRECTOR = os.path.join(STORY, "..", "..", "Assets", "_Game", "Scripts", "Story", "StoryDirector.cs")

# The `say` voice for each of the prototype's voice ids.
SAY = {
    "Story: loan adviser": "Albert", "Story: loan adviser (ko)": "Reed (Korean (South Korea))",
    "Story: bank adviser": "Kathy", "Story: bank adviser (ko)": "Sandy (Korean (South Korea))",
    "Story: detective": "Fred", "Story: detective (ko)": "Grandpa (Korean (South Korea))",
    "Story: fake detective": "Ralph", "Story: fake detective (ko)": "Rocko (Korean (South Korea))",
    "Story: bank agent": "Samantha", "Story: bank agent (ko)": "Shelley (Korean (South Korea))",
    "Story: police 112": "Grandpa (English (UK))", "Story: police 112 (ko)": "Eddy (Korean (South Korea))",
    "Story: FSS 1332": "Shelley (English (US))", "Story: FSS 1332 (ko)": "Yuna",
    "Story: mom": "Grandma (English (US))", "Story: mom (ko)": "Grandma (Korean (South Korea))",
    "Story: siwoo": "Junior", "Story: siwoo (ko)": "Eddy (Korean (South Korea))",
    "Story: arin": "Flo (English (US))", "Story: arin (ko)": "Flo (Korean (South Korea))",
    "Story: network message": "Shelley (English (UK))", "Story: network message (ko)": "Yuna",
}

# The ElevenLabs voice for each voice id (cast 2026-12-16, the "voice casting" artifact). Police 112, FSS 1332
# and the network message share Training's voices; Nuri Bank's adviser is Training's Nuri Bank agent.
ELEVEN = {
    "Story: loan adviser": "IKne3meq5aSn9XLyUdCD", "Story: loan adviser (ko)": "fHzGR8qcnsDR2uaj9r16",  # Charlie, Hojin Lim
    "Story: bank adviser": "hpp4J3VqNfWAUOO0d1Us", "Story: bank adviser (ko)": "KlstlYt9VVf3zgie2Oht",  # Bella, Sola
    "Story: detective": "pNInz6obpgDQGcFmaJgB", "Story: detective (ko)": "UmYoqGlufKxhJ6NCx5Mv",        # Adam, Jang Ho
    "Story: fake detective": "pqHfZKP75CvOlQylNhV4", "Story: fake detective (ko)": "jB1Cifc2UQbq1gR3wnb0",  # Bill, Bin
    "Story: bank agent": "EXAVITQu4vr4xnSDxMaL", "Story: bank agent (ko)": "DMkRitQrfpiddSQT5adl",      # Sarah, Jjeong
    "Story: mom": "6duWcifTK8IiauWDQntp", "Story: mom (ko)": "ZjAPD4f11zlnEnZpKDgo",                    # Michelle, Haemi
    "Story: siwoo": "TX3LPaxmHKxFdv7VOQHJ", "Story: siwoo (ko)": "yUhh6u2RvOjeCsWPEaEg",                # Liam, Dan
    "Story: arin": "cgSgspJ2msm6clMCkdW9", "Story: arin (ko)": "5DWGv3VDkihNUcbvaonB",                  # Jessica, Kelee K
    "Story: police 112": tts.ELEVEN["Training: police 112"], "Story: police 112 (ko)": tts.ELEVEN["Training: police 112 (ko)"],
    "Story: FSS 1332": tts.ELEVEN["Training: FSS 1332"], "Story: FSS 1332 (ko)": tts.ELEVEN["Training: FSS 1332 (ko)"],
    "Story: network message": tts.ELEVEN["Training: network message"],
    "Story: network message (ko)": tts.ELEVEN["Training: network message (ko)"],
    # Heard only in the rooms.
    "Story: doyun": "bIHbv24MWmeRgasZH58o", "Story: doyun (ko)": "CxErO97xpQgQXYmapDKX",                # Will, Theo
    "Story: taemin": "iP95p4xoKVk53GoZ742B", "Story: taemin (ko)": "LS3HmRGCXV8wxCAhUbTt",              # Chris, Dong
    "Story: oh": "CwhRBWXzGAHq8TQ4Fs17", "Story: oh (ko)": "AgA5UKT9OrVg7jxVBZd4",                      # Roger, Sung-ho
    "Story: tv": "Xb7hH8MSUJpSbSDYk0k2", "Story: tv (ko)": "AW5wrnG1jVizOYY7R1Oo",                      # Alice, Jiyoung
}

# How long a room rings and how much of it is heard: the kitchen, or the plant's hall.
ROOMS = {"oh": (0.9, 0.16), "taemin": (0.9, 0.14)}
KITCHEN = (0.28, 0.12)


# What the voices stumble over, and what they are given instead (English, Korean).
ALOUD = {
    "119": ("one one nine", "일일구"),          # not "a hundred and nineteen"
    "Han Doyun!": ("Han Do-yoon!", None),
    "Doyun!": ("Do-yoon!", None),
    "'안전계좌'로": (None, "안전 계좌로"),
    "네 계좌로": (None, "니 계좌로"),             # as people say it: "네" sounds like "내", my
    "이 은혜 안": (None, "이 은혜, 안"),
}


def aloud(text, voice):
    """A room line as its voice gets it. Dots at its start come out as a mumble, so they go."""
    for written, said in ALOUD.items():
        text = text.replace(written, said[voice.endswith("(ko)")] or written)
    return text.lstrip(".… ")


def room_lines():
    """Every line said face to face, in both languages: StoryDirector's Say("mom", L("...", "...")) and the like."""
    out = []
    for who, said in re.findall(r'Say\("(\w+)", (.*?)\);', open(DIRECTOR, encoding="utf-8").read()):
        if who == "think":
            continue
        for pair in re.findall(r'L\("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)', said):
            for text, lang in zip(pair, ("", " (ko)")):
                out.append({"voice": f"Story: {who}{lang}", "text": " ".join(json.loads(f'"{text}"').split()), "room": who})
    return out


def in_room(x, who, seed):
    """The dry voice standing in a room: a few early reflections and a short tail; the news comes out of a small speaker."""
    if who == "tv":
        f = np.fft.rfftfreq(len(x), 1 / tts.SR)
        x = np.fft.irfft(np.fft.rfft(x) * np.clip((f - 180) / 160, 0, 1) * np.clip((5200 - f) / 900, 0, 1), len(x))
    seconds, wet = ROOMS.get(who, KITCHEN)
    n = int(seconds * tts.SR)
    t = np.arange(n) / tts.SR
    ring = np.random.default_rng(seed).standard_normal(n) * np.exp(-6.9 * t / seconds) * (t > 0.006)
    # High notes die first, as in any room with cloth or machines in it.
    ring = np.convolve(ring, np.ones(5) / 5, "same")
    ring *= wet / np.sqrt(np.sum(ring ** 2))
    size = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ring, size), size)
    y[:len(x)] += x
    return y


def to_mp3(wav, mp3):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "48k", mp3], check=True)


def relevel_all():
    """Brings every MP3 already made to tts.TARGET_LUFS (MP3s made before levelling was added)."""
    changed = 0
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "l.wav")
        for name in sorted(os.listdir(OUT)):
            if not name.endswith(".mp3"):
                continue
            mp3 = os.path.join(OUT, name)
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(tts.SR), "-"],
                                 check=True, capture_output=True).stdout
            x = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
            if abs(tts.loudness(x) - tts.TARGET_LUFS) > 0.5:
                tts.write(wav, tts.level(x))
                to_mp3(wav, mp3)
                changed += 1
    print(f"voices: {changed} MP3s levelled to {tts.TARGET_LUFS} LUFS")


def main():
    if "--level" in sys.argv:
        return relevel_all()
    lines = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8")) + room_lines()
    os.makedirs(OUT, exist_ok=True)
    manifest, made, kept, waiting, letters = {}, 0, 0, 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for item in lines:
            voice, text = item["voice"], item["text"]
            who = item.get("room")
            said = aloud(text, voice) if who else text
            key = f"{voice}|{said}"
            if voice in ELEVEN:
                key += f"|{ELEVEN[voice]}|{tts.ELEVEN_MODEL}|{tts.ELEVEN_TAKE}"
            if who:
                key += "|room"
            h = hashlib.sha1(key.encode()).hexdigest()[:12]
            mp3 = os.path.join(OUT, h + ".mp3")
            if os.path.exists(mp3):
                kept += 1
            elif "--cost" in sys.argv or (who and "--room" not in sys.argv):
                waiting += 1
                letters += len(said)
                continue
            else:
                aiff, wav = os.path.join(tmp, "l.aiff"), os.path.join(tmp, "l.wav")
                if voice in ELEVEN:
                    tts.ELEVEN[voice] = ELEVEN[voice]
                    spoken = tts.trim(tts.eleven(voice, said))
                else:
                    tts.say(SAY[voice], text, aiff)
                    tts.to_wav(aiff, wav)
                    spoken = tts.read(wav)
                seed = int(h[:8], 16)
                shaped = in_room(spoken, who, seed) if who else tts.phone_line(spoken, seed)
                tts.write(wav, tts.level(tts.trim(shaped)))
                to_mp3(wav, mp3)
                made += 1
            manifest[f"{voice}|{text}"] = f"voices/{h}.mp3"
    if waiting:
        print(f"voices: {waiting} lines not made yet, {letters} characters" + ("" if "--cost" in sys.argv else " (said in the rooms: --room makes them)"))
    if "--cost" in sys.argv:
        return
    used = {os.path.basename(f) for f in manifest.values()}
    removed = 0
    for f in os.listdir(OUT):
        if f.endswith(".mp3") and f not in used:
            os.remove(os.path.join(OUT, f))
            removed += 1
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"voices: {made} made, {kept} kept, {removed} removed, {len(manifest)} in voices/manifest.json")


if __name__ == "__main__":
    main()
