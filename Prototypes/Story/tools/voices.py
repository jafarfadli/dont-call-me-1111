"""The Story's voices: every line of its calls (tools/lines.json, written by Unity: Story → Export Voice Lines), said by
its ElevenLabs voice (ELEVEN; needs ELEVENLABS_API_KEY) or else a macOS `say` voice (SAY), shaped like a phone line with
the game's own filter (Tools/Audio/tts.py), levelled like the game's (tts.level: -16 LUFS), and saved as small MP3s in
voices/ with voices/manifest.json, which Unity packs (Story → 5. Pack Voices). Lines already made are kept; files no line
uses any more are removed.

What people say in the Story's rooms is read from the StoryDirector*.cs files (their Say lines). Those lines get no phone line but a little of the room they are said in; who talks out of a phone on the table
(OVER_PHONE) or through a shut door (BEHIND_DOOR) sounds like it. New ones are only made with --room: until then the game
shows them as text.

Run: python3 Prototypes/Story/tools/voices.py
     python3 Prototypes/Story/tools/voices.py --room    (the lines said in the rooms as well)
     python3 Prototypes/Story/tools/voices.py --cost    (counts what is still to be made, in characters and credits; renders nothing)
     python3 Prototypes/Story/tools/voices.py --level   (re-level the MP3s already made; renders nothing)
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STORY = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(STORY, "..", "..", "Tools", "Audio"))
import tts  # noqa: E402  (the game's voice script: say, to_wav, read, phone_line, trim, write)

OUT = os.path.join(STORY, "voices")
DIRECTOR = os.path.join(STORY, "..", "..", "Assets", "_Game", "Scripts", "Story", "StoryDirector*.cs")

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
    # Chapter 2 (cast 2026-12-30). The prosecutor and the fraud desk are Training's false ones, so whoever has done the
    # Training may know them again.
    "Story: courier": "cjVigY5qzO86Huf0OWal", "Story: courier (ko)": "PDoCXqBQFGsvfO0hNkEs",            # Eric, Chris (Korean)
    "Story: fraud desk": "FGY2WhTYpPnrIDTdsKH5", "Story: fraud desk (ko)": "sf8Bpb1IU97NI9BHSMRf",      # Laura, Rosa Oh
    "Story: cha": "JBFqnCBsd6RMkjVDRZzb", "Story: cha (ko)": "2gbExjiWDnG1DMGr81Bx",                    # George, Kyungduk Ko
    "Story: prosecution service": "SAz9YHcvj6GT2YYXdXww", "Story: prosecution service (ko)": "qs6dlWdvlGVAsMmTmeqM",  # River, So Yong
    "Story: hospital": "XrExE9yKIg1WjnnlVkGX", "Story: hospital (ko)": "ksaI0TCD9BstzEzlxj4q",          # Matilda, Seulki
    "Story: haneul motel": "pqHfZKP75CvOlQylNhV4", "Story: haneul motel (ko)": "UmYoqGlufKxhJ6NCx5Mv",  # Bill, Jang Ho
    "Story: prince motel": "nPczCjzI2devNBz1zQrb", "Story: prince motel (ko)": "s07IwTCOrCDCaETjUVjx",  # Brian, Hyunbin
    "Story: inn": "5u41aNhyCU6hXOcjPPv0", "Story: inn (ko)": "qNaZx6wRiQJf4VSKTneI",                    # Carol, Mrs. Kim
    "Story: hayoung": "m0MqfGOWTAfVVEaz4KxX", "Story: hayoung (ko)": "yPHThjxNPIguU8Vv7MiO",            # Alexandra, Lina
    "Story: boy": "DHeSUVQvhhYeIxNUbtj3", "Story: boy (ko)": "nrHAD53jYEGsNyVoQiv6",                    # Christopher, Jinho
    "Story: desk119": "nPczCjzI2devNBz1zQrb", "Story: desk119 (ko)": "OEaq3WGNtNvFJ5co9mJE",            # Brian, SangHo
    # Chapter 3 (cast 2026-12-31).
    "Story: handler": "N2lVS1w4EtoT3dr4eOWO", "Story: handler (ko)": "s07IwTCOrCDCaETjUVjx",            # Callum, Hyunbin
    "Story: seo": "DODLEQrClDo8wCz460ld", "Story: seo (ko)": "DlU3oDWG5pC5PBITbfga",                    # Lauren, Sori
    "Story: teacher": "onwK4e9ZLuTAKqWW03F9", "Story: teacher (ko)": "BbsagRO6ohd8MKPS2Ob0",            # Daniel, Jin Geon Song
    "Story: lee": "wGcFBfKz5yUQqhqr0mVy", "Story: lee (ko)": "4ZyQg1IsuTfM0CGpUQN0",                    # Maria Moody, Sense
    # Chapter 4 (cast 2027-01-01).
    "Story: baekphone": "4wk84dtCQOFL9jgz5JM6", "Story: baekphone (ko)": "5ON5Fnz24cnOozEQfGAm",        # Clauson, Namchun
}
# The same people, through a door, on a phone, or at last in the room (the clone is Doyun's own voice, stolen).
for alias, person in {"innphone": "inn", "hayoungdoor": "hayoung", "momdoor": "mom", "deskbank": "bank agent", "deskpolice": "police 112",
                      "desksiwoo": "siwoo", "deskarin": "arin", "momphone": "mom", "siwoophone": "siwoo", "clone": "doyun",
                      "falseschool": "fraud desk", "ryu": "detective", "ryuphone": "detective", "hayoungphone": "hayoung", "arinphone": "arin",
                      "jang": "handler", "boothcha": "cha", "deskwoman": "fraud desk",
                      "jangphone": "handler", "ohphone": "oh", "taeminphone": "taemin", "seophone": "seo"}.items():
    for lang in ("", " (ko)"):
        ELEVEN[f"Story: {alias}{lang}"] = ELEVEN[f"Story: {person}{lang}"]

# How long a room rings and how much of it is heard: the kitchen, or the plant's hall.
# In the car it is close and dry; the station's hall rings. The office on the fourth floor is low, with carpet and partitions.
ROOMS = {"oh": (0.9, 0.16), "taemin": (0.9, 0.14), "seo": (0.12, 0.06), "lee": (1.2, 0.14), "jang": (0.35, 0.1), "boothcha": (0.35, 0.12), "deskwoman": (0.35, 0.2)}
KITCHEN = (0.28, 0.12)
OVER_PHONE = {"cha", "innphone", "deskbank", "deskpolice", "desksiwoo", "deskarin", "desk119", "momphone", "siwoophone", "clone", "teacher", "falseschool",
              "ryuphone", "hayoungphone", "arinphone", "baekphone", "ohphone", "seophone"}
BEHIND_DOOR = {"momdoor", "hayoungdoor"}
# What ElevenLabs takes for a character of Multilingual v2 on the user's plan (measured 2027-01-02).
CREDITS = 0.4


# What the voices stumble over, and what they are given instead (English, Korean).
ALOUD = {
    "119": ("one one nine", "일일구"),          # not "a hundred and nineteen"
    "Han Doyun!": ("Han Do-yoon!", None),
    "Doyun!": ("Do-yoon!", None),
    "'안전계좌'로": (None, "안전 계좌로"),
    "네 계좌로": (None, "니 계좌로"),             # as people say it: "네" sounds like "내", my
    "네 말은 믿더라": (None, "니 말은 믿더라"),
    "네 목소리로 전화": (None, "니 목소리로 전화"),
    "네 아빠도": (None, "니 아빠도"),
    "이 은혜 안": (None, "이 은혜, 안"),
    "23:47": ("twenty-three forty-seven", None),
    "23시 47분": (None, "이십삼 시 사십칠 분"),
    "17시": (None, "십칠 시"),
    # Chapter 3's figures and times.
    "07:31": ("seven thirty-one", None),
    "7시 31분": (None, "일곱 시 삼십일 분"),
    "4시 20분": (None, "네 시 이십 분"),
    "1시 5분": (None, "한 시 오 분"),
    "10분 뒤": (None, "십 분 뒤"),
    "17번": (None, "십칠 번"),
    "2학년": (None, "이 학년"),
    "6점": (None, "육 점"),
    "3,800만": (None, "삼천팔백만"),
    "1,100만": (None, "천백만"),
    " 800만": (None, " 팔백만"),
    # Chapter 4's.
    "21:21": ("twenty-one twenty-one", None),
    "21시 21분": (None, "이십일 시 이십일 분"),
    "20:50": ("twenty fifty", None),
    "20시 50분": (None, "이십 시 오십 분"),
    "16:20": ("sixteen twenty", None),
    "16시 20분": (None, "십육 시 이십 분"),
    "18시. 혼자": (None, "십팔 시. 혼자"),
    "3052": ("three oh five two", "삼공오이"),
    "bus 5698": ("bus fifty-six ninety-eight", None),
    "5698번": (None, "오육구팔 번"),
    "8시 40분": (None, "여덟 시 사십 분"),
    "9시 20분": (None, "아홉 시 이십 분"),
    "7시 10분": (None, "일곱 시 십 분"),
    "6시 10분": (None, "여섯 시 십 분"),
    "9시까지": (None, "아홉 시까지"),
    "오늘 6시부터": (None, "오늘 여섯 시부터"),
    "6시부터 한": (None, "여섯 시부터 한"),
    "7시부터": (None, "일곱 시부터"),
    "내일 7시에 다": (None, "내일 일곱 시에 다"),
    "2시까지": (None, "두 시까지"),
    "10시에": (None, "열 시에"),
    "10분 늦": (None, "십 분 늦"),
    "10분째": (None, "십 분째"),
    "12분 쉬": (None, "십이 분 쉬"),
    "15분": (None, "십오 분"),
    "5분이면 가": (None, "오 분이면 가"),
    "5시에 퇴근": (None, "다섯 시에 퇴근"),
    "9시부터 우리": (None, "아홉 시부터 우리"),
    "I rang 112 at ten past": ("I rang one one two at ten past", None),
    "9시 10분에 112에": (None, "아홉 시 십 분에 일일이에"),
    "You rang 112, I hear": ("You rang one one two, I hear", None),
    "112에 거셨다면서요": (None, "일일이에 거셨다면서요"),
    "You ring 112 and say": ("You ring one one two and say", None),
    "112에 전화해서 제": (None, "일일이에 전화해서 제"),
    "112입니다. 지금 계신": (None, "일일이입니다. 지금 계신"),
    "At 21:22 she": ("At twenty-one twenty-two she", None),
    "21시 22분에 지급": (None, "이십일 시 이십이 분에 지급"),
    "Seoul 81": ("Seoul eighty-one", None),
    "서울 81": (None, "서울 팔십일"),
    "Sources 2 and 7": ("Sources two and seven", None),
    "30분만": (None, "삼십 분만"),
    "30분. 좋": (None, "삼십 분. 좋"),
    "41분": (None, "사십일 분"),
    "떠난 지 6분": (None, "떠난 지 육 분"),
    "9년 모은": (None, "구 년 모은"),
    "11년": (None, "십일 년"),
    "4층": (None, "사 층"),
    "10점 만점에": (None, "십 점 만점에"),
    "2번 제보, 7번 제보": (None, "이 번 제보, 칠 번 제보"),
    "1주년": (None, "일주년"),
    "1,400만": (None, "천사백만"),
    "800이었어": (None, "팔백이었어"),
    "3,800이에요": (None, "삼천팔백이에요"),
    "3,000만": (None, "삼천만"),
    " 500만": (None, " 오백만"),
    "30만 원": (None, "삼십만 원"),
    "15만 원": (None, "십오만 원"),
    "305호? 방금": (None, "삼백오 호? 방금"),
    "Room 305? That": ("Room three oh five? That", None),
    "Roma Motel, room 305. Please": ("Roma Motel, room three oh five. Please", None),
    "room 304? I hadn't": ("room three oh four? I hadn't", None),
    "304호는 어떻게 알았어": (None, "삼백사 호는 어떻게 알았어"),
    "로마모텔 305호": (None, "로마모텔 삼백오 호"),
    # Chapters 5 and 6.
    "집에 5만": (None, "집에 오만"),
    "내가 7번이야. 9월": (None, "내가 칠 번이야. 구월"),
    "말해도 2번이": (None, "말해도 이 번이"),
    "2번은 우리": (None, "이 번은 우리"),
    "2번이 누군데": (None, "이 번이 누군데"),
    "7번이요?": (None, "칠 번이요?"),
    "11월 3일": (None, "십일월 삼 일"),
    "10월에 학교": (None, "시월에 학교"),
    "11시 47분": (None, "열한 시 사십칠 분"),
    "없어. 2년 동안": (None, "없어. 이 년 동안"),
    "2년이다. 그런데": (None, "이 년이다. 그런데"),
    "듣는 데 2년": (None, "듣는 데 이 년"),
    "2년을 그냥": (None, "이 년을 그냥"),
    "9시 반": (None, "아홉 시 반"),
    "4분 전에": (None, "사 분 전에"),
    "오늘 아침 7시 50분": (None, "오늘 아침 일곱 시 오십 분"),
    "7시에 제가 말한": (None, "일곱 시에 제가 말한"),
    "7시 5분": (None, "일곱 시 오 분"),
    "30년": (None, "삼십 년"),
    "그 30분은": (None, "그 삼십 분은"),
    "Please ring 112. Tell": ("Please ring one one two. Tell", None),
    "112에 전화하세요. 전부": (None, "일일이에 전화하세요. 전부"),
    "20분이나": (None, "이십 분이나"),
    "400만 원에 사": (None, "사백만 원에 사"),
    "30분 동안 잘": (None, "삼십 분 동안 잘"),
    "rang 112 and left": ("rang one one two and left", None),
    "112에 전화하고 수화기": (None, "일일이에 전화하고 수화기"),
    "11시 반부터": (None, "열한 시 반부터"),
    "11개월": (None, "십일 개월"),
    "30분 뒤": (None, "삼십 분 뒤"),
    "두 번째네. 2년": (None, "두 번째네. 이 년"),
    "6분 전에": (None, "육 분 전에"),
    "8시 반": (None, "여덟 시 반"),
    "11월에 세": (None, "십일월에 세"),
    "1층으로": (None, "일 층으로"),
    "And Roma Motel, room 305": ("And Roma Motel, room three oh five", None),
    # "네" (your) once more, as people say it.
    "원래 네 번호로": (None, "원래 니 번호로"),
    "네 오백만 원도": (None, "니 오백만 원도"),
    "네 이름은 안 썼어": (None, "니 이름은 안 썼어"),
    "네 자리 좀 봐": (None, "니 자리 좀 봐"),
    "네가 네 얘기 한": (None, "니가 니 얘기 한"),
    # Written so that it comes out clearly: each of these was slurred in every take.
    "I hurt a man": ("I hurt... a man", None),
    "I only ever listened to": ("I only ever listened, to", None),
    "줘 보세요. …여덟 시": (None, "줘, 보세요. …여덟 시"),
    "아무도 모르오. 아,": (None, "아무도, 모르오. 아,"),
    "돈도 안 받소": (None, "돈도 안 바쏘"),
    "두 시까지 하긴": (None, "두 시까지, 하긴"),
    "진짜 너면": (None, "진짜, 너면"),
    "김 형사. 차 한 대 보내": (None, "김형사! 차, 한 대, 보내"),
    "서혜진 씨? 구로경찰서": (None, "서혜진 씨? 구로 경찰서"),
    "사십일 분이": (None, "사십일분이"),
    "늘요. 외투": (None, "늘료. 외투"),
    "다리 앞 신호등": (None, "다리앞 신호등"),
    "뒀소. …영수증은": (None, "뒀소. 영수증은"),
}


def aloud(text, voice):
    """A room line as its voice gets it. Dots at its start come out as a mumble, so they go."""
    for written, said in ALOUD.items():
        text = text.replace(written, said[voice.endswith("(ko)")] or written)
    return text.lstrip(".… ")


def room_lines():
    """Every line said in the rooms, in both languages: StoryDirector's Say("mom", L("...", "...")) and the like."""
    out = []
    script = "\n".join(open(f, encoding="utf-8").read() for f in sorted(glob.glob(DIRECTOR)))
    for who, said in re.findall(r'Say\("(\w+)", (.*?)\);', script, re.S):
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
    elif who in OVER_PHONE:
        x = tts.phone_line(x, seed)
    elif who in BEHIND_DOOR:
        # The wood takes the consonants, not the words: what is left above 600 Hz falls off gently.
        f = np.fft.rfftfreq(len(x), 1 / tts.SR)
        x = np.fft.irfft(np.fft.rfft(x) / (1 + (f / 750) ** 2) ** 0.8 * np.clip((f - 90) / 80, 0, 1), len(x))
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


def make(voice, text, said, who, mp3):
    """One line, from its words to its MP3. It gets its name only when it is whole, so a run that was stopped can go on."""
    with tempfile.TemporaryDirectory() as tmp:
        aiff, wav, done = (os.path.join(tmp, "l." + kind) for kind in ("aiff", "wav", "mp3"))
        if voice in ELEVEN:
            spoken = tts.trim(tts.eleven(voice, said))
        else:
            tts.say(SAY[voice], text, aiff)
            tts.to_wav(aiff, wav)
            spoken = tts.read(wav)
        seed = int(os.path.basename(mp3)[:8], 16)
        shaped = in_room(spoken, who, seed) if who else tts.phone_line(spoken, seed)
        tts.write(wav, tts.level(tts.trim(shaped)))
        to_mp3(wav, done)
        shutil.move(done, mp3)


def main():
    if "--level" in sys.argv:
        return relevel_all()
    lines = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8")) + room_lines()
    os.makedirs(OUT, exist_ok=True)
    manifest, kept, letters = {}, 0, 0
    missing, orders = set(), {}
    tts.ELEVEN.update(ELEVEN)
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
            # The same words by the same voice are made once.
            if h not in missing:
                missing.add(h)
                letters += len(said)
            continue
        else:
            orders[h] = (voice, text, said, who, mp3)
        manifest[f"{voice}|{text}"] = f"voices/{h}.mp3"
    waiting, made = len(missing), 0
    # Three at a time: the Starter plan may refuse more. The first that fails stops the rest: what is made stays made.
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(make, *order) for order in orders.values()]
        try:
            for job in jobs:
                job.result()
                made += 1
                if made % 50 == 0:
                    print(f"voices: {made} of {len(jobs)}", flush=True)
        except BaseException:
            pool.shutdown(cancel_futures=True)
            raise
    if waiting:
        print(f"voices: {waiting} lines not made yet, {letters} characters, about {letters * CREDITS:.0f} credits" + ("" if "--cost" in sys.argv else " (said in the rooms: --room makes them)"))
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
