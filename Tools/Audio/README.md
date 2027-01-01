# Audio — voices and music, generated from code

Both run on macOS with Python 3 and `numpy`. The Unity menus under **Tools → Don't Call Me → Audio** run the scripts and import the results. If Unity cannot find a Python with numpy, set the EditorPrefs key `DCM.Python` to its path.

## Voices

Every voiced line comes from the content assets, so the text never lives in two places.

1. **Export**: Unity collects every line a caller speaks (the opening, the answers to questions, pressure lines, the timed beats and the closing lines), in English and in Korean, and writes `Tools/Audio/voice_lines.json` (`[{ "voice", "text" }]`). The text is the line's `spoken` field when it has one (for numbers read digit by digit), else its `text`.
2. **Generate**: `python3 Tools/Audio/tts.py` speaks each line with the caller's ElevenLabs voice (the `ELEVEN` table: the game's voice id, still named after the macOS voice it replaced, to an ElevenLabs voice id; model `eleven_multilingual_v2`) or, for a voice not in that table, with the macOS `say` voice through `afconvert`, then shapes it like a phone line: a 300 Hz to 3.4 kHz band with a presence lift, gentle compression, a little line hiss, trimmed and levelled to -16 LUFS (peaks under -1 dBFS, a soft limiter; ffmpeg measures), so no caller is louder than another. `--level` re-levels the clips already made, in place, without rendering anything. Clips land in `Tools/Audio/Voices/<voice>/<hash>.wav`, listed in `manifest.json`. Lines already generated are kept; clips no line uses any more are removed. `--force` renders everything again.
   - ElevenLabs needs `ELEVENLABS_API_KEY` in the environment, but only when a line has to be rendered. Unity's menu runs Python without it, so after changing an ElevenLabs caller's lines run `tts.py` from a shell (`source ~/.zshrc` first if the key lives there), then **Pack Voices**. The clip's name hashes the voice id, model and `ELEVEN_TAKE`, so changing a voice or bumping the take renders those lines again (each line is paid for once; about 20,500 characters for all 376 lines).
   - **Check**: `python3 Tools/Audio/check_voices.py` transcribes the ElevenLabs clips with ElevenLabs Scribe and flags lines whose transcript differs from the script, or whose pace is far from the voice's usual pace (transcripts are cached in `voice_check.json`). A Korean number word on its own (`오 분` against `5분`) can be flagged although it is right.
3. **Pack**: the clips stay in `Tools/Audio/Voices`; Unity codes them as QOA (3.2 bits a sample, about 32 dB above its own noise on these clips) into one pack per voice, `Assets/StreamingAssets/Voices/<voice>.voice` (23 MB for all 652), and lists them in `Assets/_Game/Data/VoiceBank.asset`, which the game searches by voice and text. The game fetches a caller's pack when their day starts (`VoicePacks`). The Story's 124 clips are packed the same way by **Story → 5. Pack Voices** (5 MB); how they are made: `Prototypes/Story/README.md`.

**Tools → Don't Call Me → Audio → Run Voice Pipeline** does all three. Run it after changing any line.

| Character | English voice | wpm | Korean voice | wpm |
| --- | --- | --- | --- | --- |
| Team Leader Baek, "Mapo City Gas billing team" (Day 0, the tutorial) | Samantha | 178 | Sandy (Korean (South Korea)) | 232 |
| Manager Jeon, "Nuri Bank's account protection team" (Day 1, the protected account) | Daniel | 186 | Rocko (Korean (South Korea)) | 240 |
| Oh Sangchul, the Seoul Daily's branch manager (Day 1, the subscription fee, both truths) | Grandpa (English (US)) | 172 | Grandpa (Korean (South Korea)) | 215 |
| Bae Sujin, the monitor's buyer (Day 1, the extra zero, both truths) | Tessa | 172 | Flo (Korean (South Korea)) | 232 |
| Choi Hyunwoo, "the landlord's son" (Day 2, the new rent account, both truths) | Reed (English (US)) | 178 | Reed (Korean (South Korea)) | 232 |
| "Minjun" on a roommate's phone (Day 2, Minjun's broken phone, both truths) | Eddy (English (US)) | 186 | Eddy (Korean (South Korea)) | 240 |
| Yoon Seora, "Hangang Express customs desk" (Day 3, the held parcel, both truths) | Shelley (English (UK)) | 176 | Yuna | 185 |
| Moon Jihye, the dentist's coordinator (Day 3, the dentist's deposit, both truths) | Karen | 176 | Shelley (Korean (South Korea)) | 232 |

A scam and its legit twin share the caller's voice, so the voice never gives the truth away.

The Korean voices ship with macOS (`say -v '?' | grep ko_KR` lists them). The `Korean (South Korea)` variants speak slowly at their default rate, so they run faster. Korean lines write numbers the way they are read aloud in their `spoken` field (`일일공, 구공공…`), as the English ones do.

A character's voice is set on the conversation's caller (`caller.voice`, from `VoiceBilling`, `VoiceJeon`, `VoiceBranch`, `VoiceBuyer`, `VoiceHyunwoo`, `VoiceBrother`, `VoiceCustoms` and `VoiceDental` in `ContentBuilder`). Speeds are in `RATES` in `tts.py`: a voice is looked up by its full name, then by its first word (so `Grandpa (English (US))` uses `Grandpa`). Moira, Rishi and the Korean Grandma are still free for a new character.

The eight cases have 376 voiced lines. Per language: 19 (the gas bill), 23 (the protected account), 24 (the subscription fee), 23 (the extra zero), 27 (the rent), 25 (Minjun), 26 (the parcel) and 21 (the dentist).

## Music

Since 2026-12-17 the music comes from **ElevenLabs Music** (`music_v2_5`, instrumental, 90 s tracks, chosen by the
user on the "music A/B" artifact, claude.ai/artifact/9UBmqGw81iRyR621x54dPf). The tracks and their prompts are in
`Tools/Audio/MusicSource` (`title.mp3`, `investigate.mp3`, `morning.mp3`, `prompts.json`). Licence: the Starter plan's
Music Terms allow commercial use in an "Indie Game" (under $500,000 revenue since release, from a maker under $1M a
year), no attribution; tracks made on a plan stay usable after it is cancelled; no release on streaming services on
Starter. Prompts must not name artists or songs.

`python3 Tools/Audio/music_loops.py` (or **Generate Music**) cuts them into seamless loops in `Assets/_Game/Audio/Music`:
it finds two moments that sound the same for the next 4 s (the loops come out as whole bars), aligns them to the
sample and crossfades the seam into what came before the start. Where it cut and how well it matched is in
`MusicSource/loops.json`.

| Loop | Where | What |
| --- | --- | --- |
| `home_lofi` | Title screen | Warm lo-fi city pop: Rhodes, bass, brushed drums, a vibraphone hook, 88 BPM (65 s) |
| `investigate_calm` | Investigation | The tense loop low-passed at 1.4 kHz and 1.5 dB softer: the same music, held back |
| `investigate_tense` | Investigation, layered | Heist-like, minor, pizzicato hook, ticking woodblock, pulsing bass, 104 BPM (55 s); faded in as the deadline nears, so the music opens up |
| `morning` | Next morning | Bright city pop, major, Rhodes, vibraphone and glockenspiel, 92 BPM (73 s) |

`music.py`, which made the older loops note by note, is kept for reference and no longer run.

Every loop is levelled to a target loudness (title and morning -16 LUFS, the investigation layers -18 and -19.5) with about 1 dB of headroom, so the two layers can sound together. **Import Music** sets them to Vorbis, decoded when they load, with an override for the desktop that streams them from disk: the browser build uses the default settings (the importer takes no WebGL override), and a streamed clip there can neither loop without a gap nor start two layers together. `MusicPlayer` plays a main loop and an optional tension layer in sync; the Music setting and the pause menu (ducked) control its volume, and it steps back about 4.5 dB while a caller speaks or the phone rings (down fast, back up slowly after 0.6 s).

## Sound effects

Since 2026-12-17 the everyday sounds are recordings: CC0 / public-domain takes from Freesound, found through Openverse
and chosen and trimmed with the earshot listening tools, in `Assets/_Game/Audio/Sfx` (`<role>.wav`, or `<role>_1.wav`,
`_2`… for several takes), each with its `.license.json` and listed in `Assets/_Game/Audio/Sfx/CREDITS.md`. The clue
stingers are short figures in the investigation music's key (D minor), mixed by `Tools/Audio/stingers.py` from notes
rendered by earshot's sound bank (made in code, not recordings): `clue` (a clue found), `stamp_true` and `stamp_false`
(a claim stamped, up a fourth or down a fifth, after the stamp's thump; they follow the player's choice, not the truth)
and `call_in` (a low hit with a dark minor second when a call starts ringing).

**Levels.** `python3 Tools/Audio/sfx_levels.py` measures every take (EBU R128 momentary maximum), brings the takes of
one sound to the same loudness, and writes `Assets/_Game/Audio/Sfx/levels.json`: per name the gain that makes it reach
its target loudness where the game plays it (`TARGETS`, at the default settings, next to voices at -16 LUFS and the
investigation music at about -26). Import Sound Effects uses those gains over `SfxRoles`'. Run it after adding or
replacing a recording. It was checked on a mock mix of the investigation music, every sound and two caller lines at
their in-game levels (earshot timeline: every sound heard within 100 ms of its cue).

**The Story's kitchen in the morning** (2026-12-31) has two: `slide_door` (the brothers' sliding door; its knock against
the post is 1.23 s in, where `StoryStage` stops the door) and the loop `kitchen` (Mom at the stove, played by
`Sfx.Distant` on top of the room's tone), cut by `python3 Tools/Audio/home_sounds.py <folder of downloads>`.

**The Story's night** (2026-12-30) has eight sounds cut by `python3 Tools/Audio/night_sounds.py <folder of downloads>`:
`chair_fall`, `stairs_run`, `door_code`, `door_burst`, `knees`, `dial_tones`, and the loops `siren` and `wind`. The script
holds the Freesound numbers, the cuts and the seams; it writes the takes and their licence files. A role's name must not
end in a number (`dial_119` was read as take 119).

**The Story's chapter 2** (a motel by the railway, a hospital corridor) has twelve sounds made by
`python3 Tools/Audio/motel_sounds.py <folder of downloads>`: `hold_tune` (a call centre's waiting tune, our own melody,
made in code and heard over a telephone line; it is a clue), `train_pass`, `door_chain`, `door_chain_off`, `knock`,
`motel_door_open`, `motel_door_close`, `curtain`, `handset`, `monitor_beep` (made in code), and the loops `motel_hum` and
`hospital_hum`. The script holds the Freesound numbers and the cuts, and writes the takes and their licence files.

**The Story's chapter 3** (a car, a station) has three sounds cut by `python3 Tools/Audio/station_sounds.py <folder of
downloads>`: the loops `car_ride` and `station_hall`, and `locker_door`. All three are CC0 recordings from Freesound; the
script holds their numbers and the cuts, and writes the takes and their licence files.

**The Story's chapter 4** (a call floor, a lane at night) has six, cut by `python3 Tools/Audio/floor_sounds.py <folder of
downloads>`: the loops `call_floor` (many people talking, no word to be made out) and `lane_air`, and `desk_bell`, `clapping`,
`van_leaves` and `handcuffs`. All are CC0 recordings from Freesound, again with their numbers and cuts in the script.

**The Story's chapters 5 and 6** (rooms with lamps on) have five, from `python3 Tools/Audio/lamp_sounds.py <folder of
downloads>`: the loops `lamp_room` (a wall clock, nothing else) and `tables` (people eating, no word to be made out), and
`kettle`, `car_arrives` and `tag_chirp`. The chirp is made in the script, the others are CC0 recordings from Freesound.

**Tools → Don't Call Me → Audio → Import Sound Effects** (`AudioPipeline.ImportSfx`) builds `Resources/SfxBank` from
them. `SfxRoles` in `AudioPipeline` says which role plays as which of `Sfx`'s names, how loud and how much each play's
pitch may wander; a role can feed several names (`key` is also the transcript's typing, the hover tick is its own `hover` take).
`Sfx` picks a take at random (never the same twice in a row), plays it slightly higher or lower, and falls back to
its synthesised sound for any name the bank lacks (the ringtone, the call tones, the morning's drumroll and reveal
stay synthesised). New moments with sound: footsteps (`FirstPersonController`, one per half bob cycle), the chair
when Jiwoo sits or stands, a hover tick on usable things (`Interactor`), the drawer opening and closing, keys and
mouse clicks on the computer, the clue stinger (`ClueTracker.Found`), the stamp stingers (`NotebookView`), the call stinger (`CallDirector`), and the room's tone (`Sfx.Ambience`, started
by `DayDirector`, fading in, pausing with the game). On the rainy Wednesday (`Daylight.Rains`) the rain on the window
(`Sfx.Rain`, a loop of 24 s) plays in its place, and on the morning after Day 1.
