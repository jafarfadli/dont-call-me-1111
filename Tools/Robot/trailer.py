"""The trailer: the play robot's films, cut to the beat of the game's music, with its own sound and cards in its lettering.

    SIZE=2560x1440 Tools/Robot/robot.sh en film:day,film:rain,film:video,film:training,film:story,film:motel,film:voice,film:floor,film:title trailer-en
    SIZE=2560x1440 Tools/Robot/robot.sh ko film:day,film:rain,film:video,film:training,film:story,film:motel,film:voice,film:floor,film:title trailer-ko
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/Robot/trailer.py en
    /Library/Frameworks/Python.framework/Versions/Current/bin/python3 Tools/Robot/trailer.py ko

Writes Builds/Trailer/trailer-<lang>.mp4 (1920x1080, 30 fps, -14 LUFS) and a contact sheet beside it.

The films are taken with the game's music off, so its voices and sounds can lie over one piece of music (Tools/Audio/
MusicSource), which steps back while somebody talks. Beside each film the robot leaves a list of what happens when;
the cuts below name those moments, so the same cut works in both languages although the voices take their own time.
From the first card on every shot lasts whole beats. Films larger than the trailer stay sharp when a shot looks closer.
Needs numpy, PIL and ffmpeg.
"""
import math
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONTS = os.path.join(ROOT, "Tools", "ArtGen", "fonts")
SFX = os.path.join(ROOT, "Assets", "_Game", "Audio", "Sfx")
MUSIC = os.path.join(ROOT, "Tools", "Audio", "MusicSource")
LOGO = os.path.join(ROOT, "Assets", "_Game", "UI", "Sprites", "title_logo.png")
OUT = os.path.join(ROOT, "Builds", "Trailer")
ADDRESS = "nighthunter1137.itch.io/dont-call-me"

W, H, FPS, SR = 1920, 1080, 30, 48000
BEAT = 60 / 104          # of investigate.mp3, whose first beat lies FIRST_BEAT seconds in
FIRST_BEAT = 0.558
INK, CREAM, RED, AMBER = (23, 18, 26), (248, 239, 218), (201, 72, 58), (245, 194, 62)


# ------------------------------------------------------------------ the films and what happens in them

class Film:
    def __init__(self, folder, name):
        self.name = name
        self.video = os.path.join(folder, name + ".mp4")
        self.notes = []
        with open(os.path.join(folder, name + ".txt"), encoding="utf-8") as f:
            for row in f:
                if "\t" in row:
                    t, what = row.rstrip("\n").split("\t", 1)
                    self.notes.append((float(t), what))
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(folder, name + ".wav"),
                              "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
        self.sound = np.frombuffer(raw, "<f4").reshape(-1, 2)
        self.length = len(self.sound) / SR
        size = subprocess.run(["ffprobe", "-loglevel", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                               self.video], check=True, capture_output=True, text=True).stdout
        self.size = tuple(int(n) for n in size.strip().split(","))

    def at(self, cue):
        """Seconds of a moment in the film's list: "ring", "ring+1.5", "line:2-0.2" (the caller's third line), "said:2" (its
        end), "ring>line" and "ring>said" (the first line after that moment)."""
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", cue)
        name, shift = m.group(1), float(m.group(2) or 0)
        if ">" in name:
            after, what = name.split(">")
            begins, lasts = next((t, float(row.split()[1])) for t, row in self.notes
                                 if t >= self.at(after) and re.match(r"line [\d.]+ Caller:", row))
            return begins + shift + (lasts if what == "said" else 0)
        if name == "start":
            return shift
        if name == "end":
            return self.length + shift
        counted = re.match(r"^(line|said):(\d+)$", name)
        if counted:
            lines = [(t, float(what.split()[1])) for t, what in self.notes if re.match(r"line [\d.]+ Caller:", what)]
            begins, lasts = lines[int(counted.group(2))]
            return begins + shift + (lasts if counted.group(1) == "said" else 0)
        times = [t for t, what in self.notes if what == name]
        if not times:
            raise SystemExit(f"{self.name}.txt has no moment called {name!r}")
        return times[0] + shift


# ------------------------------------------------------------------ the cut

FULL = (0.5, 0.5, 1.0)


class Shot:
    """A piece of a film, to a moment or so many beats long. view: where the picture looks at the start and the end, as
    (centre x, centre y, zoom). hush: how many beats at its start have no music. voice: another moment of the film whose
    sound is heard over the picture."""

    def __init__(self, film, begin, end=None, beats=None, view=(FULL, FULL), gain=1.0, hush=0, voice=None):
        self.film, self.begin, self.end, self.beats, self.view, self.gain, self.hush, self.voice = film, begin, end, beats, view, gain, hush, voice


class Card:
    """Words alone on the dark of the game's day card, landing with a stamp."""

    def __init__(self, lines, beats=4, hit="stamp_1"):
        self.lines, self.beats, self.hit = lines, beats, hit


class End:
    def __init__(self, seconds):
        self.seconds = seconds


def cut(lang):
    """The trailer, shot by shot."""
    t = lambda en, ko: ko if lang == "ko" else en
    return [
        # The phone rings, and somebody wants money.
        Shot("day", "ring-0.3", "answered-0.1", view=((0.62, 0.5, 1.0), (0.74, 0.5, 1.3))),
        Shot("day", "line:0-0.1", "said:0+0.25", view=((0.5, 0.46, 1.0), (0.60, 0.36, 1.42))),
        Shot("day", "line:4-0.1", t("line:4+3.5", "line:4+2.95"), view=((0.42, 0.42, 1.2), (0.40, 0.44, 1.3))),
        Card([t("IS IT REALLY", "정말"), t("THE BANK?", "은행일까?")]),
        # Look for yourself while they hold the line.
        Shot("day", "newspaper+1.2", beats=4, view=((0.55, 0.45, 1.1), (0.68, 0.42, 1.45))),
        Shot("day", "number+0.5", beats=5, view=((0.47, 0.55, 1.15), (0.45, 0.62, 1.55))),
        Shot("day", "stamps+0.4", beats=6, view=((0.30, 0.42, 1.5), (0.24, 0.52, 1.75))),
        Shot("day", "verdict-0.7", beats=5, view=((0.5, 0.66, 1.15), (0.58, 0.72, 1.45))),
        # The truth comes with the paper: no music until the stamp is down.
        Shot("day", f"truth-{4 * BEAT:.3f}", beats=6, view=((0.68, 0.36, 1.2), (0.755, 0.25, 1.9)), hush=4),
        Shot("day", f"truth+{2 * BEAT:.3f}", beats=7, view=((0.5, 0.45, 1.03), (0.33, 0.42, 1.25))),
        Card([t("SOME CALLERS LIE.", "거짓말하는 전화도 있고"), t("SOME DON'T.", "아닌 전화도 있다.")]),
        # Another day, another voice: his father went into hospital this morning.
        Shot("rain", "window-2.4", beats=8, view=(FULL, (0.5, 0.46, 1.12)), voice="line:1-0.1"),
        # A face can lie too.
        Shot("video", "line:0-0.1", "said:0+0.05", view=((0.5, 0.48, 1.0), (0.61, 0.40, 1.45))),
        Card([t("IS THAT", "정말"), t("REALLY HER?", "유나일까?")], 3),
        Shot("video", "wave+0.6", beats=7, view=((0.60, 0.52, 1.25), (0.815, 0.45, 2.15))),
        Card([t("EIGHT CALLS", "전화 여덟 통"), t("BACK TO BACK", "쉬지 않고")], 3),
        Shot("training", "line:1-0.1", beats=6, view=((0.5, 0.45, 1.0), (0.34, 0.36, 1.4))),
        # The Story: his brother needs money, Arin comes, somebody has been watching, and the day starts again.
        Card([t("ONE PAYDAY", "끝나지 않는"), t("OVER AND OVER", "월급날")], 3),
        # Siwoo asks aloud, about 3.5 seconds; the choices come 0.8 after his last word.
        Shot("story", "choose:2:2-4.4", beats=7, view=(FULL, (0.5, 0.58, 1.2))),
        Shot("story", "recovery:dial:arin>line-0.15", "recovery:dial:arin>said+0.2", view=((0.5, 0.5, 1.0), (0.45, 0.40, 1.25))),
        Shot("story", "message:unknown+1.05", beats=5, view=((0.5, 0.52, 1.05), (0.47, 0.60, 1.35))),
        Shot("story", "rewind+1.1", beats=6, view=(FULL, (0.5, 0.5, 1.12))),
        # Chapter 2: the same day, and this time they want him alone in a room.
        Card([t("STAY ON", "전화를"), t("THE LINE", "끊지 마세요")], 3),
        Shot("motel", "look:17+0.2", beats=4, view=(FULL, (0.5, 0.57, 1.14))),
        Shot("motel", "choose:boy-2.2", beats=7, view=((0.5, 0.5, 1.0), (0.5, 0.58, 1.18))),
        # Chapter 3: his brother's voice, then his brother's face.
        Card([t("IS THAT", "정말"), t("HIS BROTHER?", "동생일까?")], 3),
        Shot("voice", "line:0-0.1", "said:0+0.1", view=((0.55, 0.46, 1.0), (0.66, 0.38, 1.4))),
        Shot("voice", "call:lines:face+0.35", beats=5, view=((0.72, 0.5, 1.3), (0.80, 0.42, 1.9))),
        # Chapter 4: the other end of the line. A kind man, a card for every call, and a girl who believes him.
        Card([t("NOW YOU ARE", "이번에는"), t("THE CALLER", "당신이 건다")], 3),
        Shot("floor", "beat:2+1.9", beats=4, view=(FULL, (0.5, 0.52, 1.15))),
        Shot("floor", t("choose:3:6:jang4-8.35", "choose:3:6:jang4-9.2"), beats=6, view=((0.5, 0.5, 1.0), (0.5, 0.58, 1.18))),
        Shot("floor", t("choose:4:7:hayoung4-14.2", "choose:4:7:hayoung4-13.9"), beats=t(5, 6), view=((0.5, 0.56, 1.08), (0.5, 0.60, 1.25))),
        Shot("floor", t("choose:4:7:hayoung4-10.6", "choose:4:7:hayoung4-10.1"), beats=3, view=((0.5, 0.48, 1.3), (0.5, 0.58, 1.9))),
        Shot("floor", "choose:4:7:hayoung4-2.4", beats=8, view=((0.5, 0.5, 1.0), (0.56, 0.72, 1.25))),
        Card([t("SIX CHAPTERS,", "여섯 장,"), t("THREE ENDINGS", "세 가지 결말")], 4),
        End(7.0),
    ]


def lay(shots, films):
    """When each shot begins and how many frames it has: the first ones as long as they talk, those from the first card
    on whole beats."""
    laid, at, beats, start = [], 0.0, 0, None
    for shot in shots:
        if isinstance(shot, Card) and start is None:
            start = at
        if isinstance(shot, End):
            seconds = shot.seconds
        elif isinstance(shot, Card) or shot.beats:
            seconds = shot.beats * BEAT
        else:
            seconds = films[shot.film].at(shot.end) - films[shot.film].at(shot.begin)
            if start is not None:
                seconds = math.ceil(seconds / BEAT - 0.08) * BEAT
        first = round(at * FPS)
        at += seconds
        laid.append((shot, first, round(at * FPS) - first))
    return laid, start


# ------------------------------------------------------------------ pictures

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def lettering(lines, size=150, spacing=1.06, max_width=1640):
    """The day card's lettering: cream with a dark edge and a hard red shadow, on nothing."""
    while True:
        f = font("DoHyeon-Regular.ttf", size)
        widths = [f.getlength(l) for l in lines]
        if max(widths) <= max_width:
            break
        size -= 4
    step = int(size * spacing)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = H / 2 - step * len(lines) / 2 + step * 0.04
    for line, width in zip(lines, widths):
        x = (W - width) / 2
        d.text((x + size * 0.055, y + size * 0.06), line, font=f, fill=RED)
        d.text((x, y), line, font=f, fill=CREAM, stroke_width=max(1, size // 70), stroke_fill=(43, 36, 48))
        y += step
    return im


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def look(frame, view, k):
    """The part of a frame the camera looks at, k of the way from the view's start to its end, at the trailer's size."""
    (x0, y0, z0), (x1, y1, z1) = view
    k = ease(k)
    z = z0 + (z1 - z0) * k
    w, h = frame.width / z, frame.height / z
    x = min(frame.width - w, max(0, (x0 + (x1 - x0) * k) * frame.width - w / 2))
    y = min(frame.height - h, max(0, (y0 + (y1 - y0) * k) * frame.height - h / 2))
    return frame.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))


def frames_of(film, begin, count):
    """Pictures of a film, at its own size; the last one stays when the film ends early."""
    size = film.size[0] * film.size[1] * 3
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{max(0, begin):.4f}", "-i", film.video, "-vf", f"fps={FPS}",
                          "-frames:v", str(count), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for _ in range(count):
        raw = p.stdout.read(size)
        if len(raw) == size:
            last = Image.frombuffer("RGB", film.size, raw, "raw", "RGB", 0, 1)
        yield last
    p.stdout.close()
    p.terminate()
    p.wait()


def paint(shot, films, lang, count):
    """Yields a shot's frames."""
    if isinstance(shot, Shot):
        film = films[shot.film]
        for i, frame in enumerate(frames_of(film, film.at(shot.begin), count)):
            yield look(frame, shot.view, i / max(1, count - 1))
    elif isinstance(shot, Card):
        text = lettering(shot.lines)
        for i in range(count):
            im = Image.new("RGB", (W, H), INK)
            # It lands: a little too large, then still.
            z = 1 + 0.16 * (1 - ease(i / 5)) + 0.03 * i / count
            t = text.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 * (1 - 1 / z), 0, 1 / z, H / 2 * (1 - 1 / z)), Image.BICUBIC)
            k = ease((i + 1) / 4)
            im.paste(t, (0, 0), t if k >= 1 else t.getchannel("A").point(lambda a: int(a * k)))
            yield im
    else:
        yield from ending(films, lang, count)


def ending(films, lang, count):
    """The title's room, dimmed and soft, with the logo and where to play."""
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((1000, round(logo.height * 1000 / logo.width)), Image.LANCZOS)
    head = font("DoHyeon-Regular.ttf", 62)
    small = font("DoHyeon-Regular.ttf", 50)
    free = "브라우저에서 무료로 플레이" if lang == "ko" else "Play it free in your browser"
    shade = Image.new("RGB", (W, H), INK)
    words_on = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(words_on)
    d.text((W / 2, 780), free, font=head, fill=CREAM, anchor="mm", stroke_width=3, stroke_fill=INK)
    wide = small.getlength(ADDRESS)
    d.rounded_rectangle([(W - wide) / 2 - 36, 838, (W + wide) / 2 + 36, 928], 12, fill=AMBER, outline=INK, width=4)
    d.text((W / 2, 881), ADDRESS, font=small, fill=INK, anchor="mm")
    for i, frame in enumerate(frames_of(films["title"], 0.5, count)):
        room = frame.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
        im = Image.blend(room, shade, 0.45).convert("RGBA")
        z = 1 + 0.12 * (1 - ease(i / 7))
        l = logo if z <= 1.001 else logo.resize((round(logo.width * z), round(logo.height * z)), Image.BICUBIC)
        im.alpha_composite(l, (round((W - l.width) / 2), round(390 - l.height / 2)))
        k = ease((i - 14) / 12)
        if k > 0:
            im.alpha_composite(words_on if k >= 1 else Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), words_on, k))
        out = ease((count - 1 - i) / 14)
        yield im.convert("RGB") if out >= 1 else Image.blend(shade, im.convert("RGB"), out)


def shoot(job):
    """One shot into a film of its own, without loss; returns two small pictures of it."""
    shot, first, count, folder, lang, path = job
    films = {name: Film(folder, name) for name in ({shot.film} if isinstance(shot, Shot) else {"title"} if isinstance(shot, End) else set())}
    encoder = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "0", path], stdin=subprocess.PIPE)
    small = []
    for i, frame in enumerate(paint(shot, films, lang, count)):
        encoder.stdin.write(frame.tobytes())
        if i in (count // 6, count - 1 - count // 6):
            small.append(((first + i) / FPS, frame.resize((480, 270), Image.LANCZOS)))
    encoder.stdin.close()
    encoder.wait()
    return small


# ------------------------------------------------------------------ sound

def decode(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)


def add(mix, at, sound, gain=1.0):
    n = min(len(sound), len(mix) - at)
    if n > 0:
        mix[at:at + n] += sound[:n] * gain


def soften(sound, edge=0.012):
    n = min(int(edge * SR), len(sound) // 2)
    out = sound.astype(np.float64).copy()
    ramp = np.linspace(0, 1, n)[:, None]
    out[:n] *= ramp
    out[-n:] *= ramp[::-1]
    return out


def loudness(path):
    text = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", text)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", text)[-1])


def duck(voices, floor=0.32, attack=0.06, release=0.5):
    """How loud the music may be from moment to moment: back under the voices, up again after them."""
    hop = SR // 100
    level = np.sqrt(np.mean(voices[:len(voices) // hop * hop].reshape(-1, hop, 2) ** 2, axis=(1, 2)))
    talking = level > 0.012
    gain = np.empty(len(level))
    g = 1.0
    for i, on in enumerate(talking):
        goal = floor if on else 1.0
        g += (goal - g) * (1 - np.exp(-0.01 / (attack if goal < g else release)))
        gain[i] = g
    # The music hears the voice a moment early, as a hand on the fader would.
    gain = np.concatenate([gain[8:], np.full(8, gain[-1])])
    return np.interp(np.arange(len(voices)) / hop, np.arange(len(gain)), gain)[:, None]


def score(laid, films):
    """Everything but the music: each shot's own sound and the cards' stamps."""
    mix = np.zeros((round((laid[-1][1] + laid[-1][2]) / FPS * SR), 2))
    for shot, first, count in laid:
        start = round(first / FPS * SR)
        if isinstance(shot, Shot):
            film = films[shot.film]
            a = max(0, round(film.at(shot.voice or shot.begin) * SR))
            add(mix, start, soften(film.sound[a:a + round(count / FPS * SR)]), shot.gain)
        elif isinstance(shot, Card):
            add(mix, start, decode(os.path.join(SFX, shot.hit + ".wav")), 0.9)
    return mix


def music(laid, start, voices):
    """The investigation's piece from the first card's beat on, silent where a shot asks for it, and the title's under the logo."""
    out = np.zeros_like(voices)
    begin, last = round(start * SR), round(laid[-1][1] / FPS * SR)
    tense = decode(os.path.join(MUSIC, "investigate.mp3"))
    # Its fifth bar: the piece has got going by then. After 32 bars it goes on from there again.
    a, turn = round((FIRST_BEAT + 16 * BEAT) * SR), round(32 * 4 * BEAT * SR)
    need, blend = last + round(0.3 * SR) - begin, round(0.03 * SR)
    piece = np.zeros((need, 2))
    for q in range(0, need, turn):
        part = tense[a - (blend if q else 0):a + turn].copy()
        if q:
            part[:blend] *= np.linspace(0, 1, blend)[:, None]
            piece[q - blend:q] *= np.linspace(1, 0, blend)[:, None]
        add(piece, q - (blend if q else 0), part)
    for shot, first, _ in laid:
        if isinstance(shot, Shot) and shot.hush:
            q = round(first / FPS * SR) - begin
            r = q + round(shot.hush * BEAT * SR)
            fade = round(0.12 * SR)
            piece[q:q + fade] *= np.linspace(1, 0, fade)[:, None]
            piece[q + fade:r - 200] = 0
            piece[r - 200:r] *= np.linspace(0, 1, 200)[:, None]
    add(out, begin, soften(piece, 0.02), 0.62)
    title = decode(os.path.join(MUSIC, "title.mp3"))
    piece = title[round(0.2 * SR):round(0.2 * SR) + len(voices) - last].copy()
    fade = round(1.6 * SR)
    piece[-fade:] *= np.linspace(1, 0, fade)[:, None]
    add(out, last, piece, 0.8)
    return out * duck(voices)


# ------------------------------------------------------------------ putting it together

def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "en"
    folder = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "Builds", "Robot", "trailer-" + lang)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, f"trailer-{lang}.mp4")
    shots = cut(lang)
    films = {name: Film(folder, name) for name in {s.film for s in shots if isinstance(s, Shot)} | {"title"}}
    laid, start = lay(shots, films)
    print(f"{(laid[-1][1] + laid[-1][2]) / FPS:.1f} s, {len(shots)} shots, music from {start:.1f} s")

    with tempfile.TemporaryDirectory(dir=OUT) as work:
        voices = score(laid, films)
        mix = voices + music(laid, start, voices)
        raw, wav, parts = (os.path.join(work, n) for n in ("mix.f32", "mix.wav", "parts.txt"))
        mix.astype("<f4").tofile(raw)
        pcm = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *pcm, "-c:a", "pcm_f32le", wav], check=True)
        gain = -14 - loudness(wav)[0]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *pcm, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "pcm_s24le", wav], check=True)

        jobs = [(shot, first, count, folder, lang, os.path.join(work, f"{n:02}.mkv")) for n, (shot, first, count) in enumerate(laid)]
        with ProcessPoolExecutor(5) as pool:
            sheet = [(f"{at:.1f} s  shot {n}", im) for n, small in enumerate(pool.map(shoot, jobs)) for at, im in small]
        with open(parts, "w") as f:
            f.writelines(f"file '{job[-1]}'\n" for job in jobs)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", parts, "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)

    cols = 6
    page = Image.new("RGB", (cols * 480, -(-len(sheet) // cols) * 290), "#222")
    d = ImageDraw.Draw(page)
    for i, (name, im) in enumerate(sheet):
        x, y = i % cols * 480, i // cols * 290
        page.paste(im, (x, y + 20))
        d.text((x + 6, y + 4), name, fill="white")
    page.save(out.replace(".mp4", ".jpg"), quality=88)
    print(out, "%.1f LUFS, peak %.1f dB" % loudness(out))


if __name__ == "__main__":
    main()
