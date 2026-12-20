"""The Story prototype's voices: every line in tools/lines.json (from lines.mjs), said by its ElevenLabs voice
(ELEVEN; needs ELEVENLABS_API_KEY) or else a macOS `say` voice (SAY), shaped like a phone line with the game's own filter
(Tools/Audio/tts.py), levelled like the game's (tts.level: -16 LUFS), and saved as small MP3s in voices/ with
voices/manifest.json for the page. Lines already made are kept; files no line uses any more are removed.

Run: node Prototypes/Story/tools/lines.mjs && python3 Prototypes/Story/tools/voices.py
     python3 Prototypes/Story/tools/voices.py --level   (re-level the MP3s already made; renders nothing)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STORY = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(STORY, "..", "..", "Tools", "Audio"))
import tts  # noqa: E402  (the game's voice script: say, to_wav, read, phone_line, trim, write)

OUT = os.path.join(STORY, "voices")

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
}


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
    lines = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    manifest, made, kept = {}, 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for item in lines:
            voice, text = item["voice"], item["text"]
            key = f"{voice}|{text}"
            if voice in ELEVEN:
                key += f"|{ELEVEN[voice]}|{tts.ELEVEN_MODEL}|{tts.ELEVEN_TAKE}"
            h = hashlib.sha1(key.encode()).hexdigest()[:12]
            mp3 = os.path.join(OUT, h + ".mp3")
            if os.path.exists(mp3):
                kept += 1
            else:
                aiff, wav = os.path.join(tmp, "l.aiff"), os.path.join(tmp, "l.wav")
                if voice in ELEVEN:
                    tts.ELEVEN[voice] = ELEVEN[voice]
                    spoken = tts.trim(tts.eleven(voice, text))
                else:
                    tts.say(SAY[voice], text, aiff)
                    tts.to_wav(aiff, wav)
                    spoken = tts.read(wav)
                x = tts.level(tts.trim(tts.phone_line(spoken, int(h[:8], 16))))
                tts.write(wav, x)
                to_mp3(wav, mp3)
                made += 1
            manifest[f"{voice}|{text}"] = f"voices/{h}.mp3"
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
