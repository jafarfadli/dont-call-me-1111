# Don't Call Me! — context for Claude sessions

Read this first. It sums up the project, how the user works and how to build and test. Details live in `docs/`:

- `docs/technical-plan.md`: the design, the source of truth (keep it updated when behaviour changes).
- `docs/game-overview.md`: every case, Training mode and Story mode in detail.
- `docs/content-guide.md`: the full rules for writing content (claims, marks, echoes, video calls, voices, fonts).
- `docs/builds-and-testing.md`: desktop and web builds, the offline compile, the UI tour, driving Unity through MCP.
- `docs/history.md`: what was built and verified when.
- Asset pipelines: `Tools/ArtGen/README.md`, `Tools/Audio/README.md`, `Prototypes/Story/README.md` (the Story's voice clips).

Keep this file under 20 KB: put long notes and history in `docs/`.

## Working with the user

- Reply to the user in Indonesian, short and direct. Code, comments, docs, commit messages: normal English.
- Work directly. No superpowers/brainstorming/spec/writing-plans ceremony, no `docs/superpowers/` files. Ask only blocking questions.
- Quality over speed. One coder (the user); teammates do art and content.
- **Commit and push to `main` without asking** once a piece of work is finished and checked (the user, 2026-12-24). Fetch first; never force-push. Never commit `.DS_Store` files. Ask before deleting assets, and before pushing work a guest asked for.
- All brands, people, accounts and phone numbers are fictional. Only 112 (police), 119 (fire/ambulance) and 1332 (FSS fraud hotline) are real.
- The user may be play-testing in Unity. Check `IsPlaying` before touching Unity, and do not stop a session that is in use.

## The game

Unity 6000.4.11f1, URP, Input System, UI Toolkit (C# builders plus USS). A first-person scam-call detective game. Jiwoo, a student living alone in Mangwon-dong, Seoul, gets a call each afternoon. While the caller holds the line the player investigates, then gives a verdict: gold "send the money" or red "hang up". The next morning's Seoul Daily reveals the truth. Full detail: `docs/game-overview.md`.

- **The room:** the newspaper, the desk drawer, the computer (CheckFirst: check a phone number or a bank account) and the wall calendar by the door. Used from 2 m; farther, a click walks Jiwoo there (`Interactor.Reach`, `FirstPersonController.WalkToward`, `WalkPath`). Everything else answers a click with a thought of Jiwoo's (`RoomWords`); none of it is evidence.
- **The phone** (Tab): Contacts, Chats, Nuri Bank, all read-only evidence. Calls can only be answered (slide to answer). Space skips a caller's line.
- **The case notebook** (N): the caller's claims (up to three); two to four things per case can be circled in panels and apps and filed under a claim; claims are stamped TRUE or FALSE, and a stamped claim folds; the morning paper checks it in red. Help drops a step a day (Guided, Hints, Plain, Write); on Write days the player pins the caller's lines.
- **Scenes:** Home (title, Choose a day, Training, Story: Payday, Case Files, Settings), Room (the day or a Training session), Story (the chapter), End (next morning, week summary). Days unlock for good; on the web all are open (`GameRun.AllOpen`), elsewhere typing DEMO on the title opens them.
- **Run:** 5 days, Mon 5 – Fri 9 Oct 2026. Day 0 is the tutorial (unpaid gas bill, always a scam, eight clues). Days 1–3 each pick one of several cases (least played first, then a truth at random); Day 4 is Yuna's video call. A run has a legit day by Day 3. Days remember earlier days through echoes.
- **Languages:** English and Korean.
- **Kept across weeks:** truths seen per case and 15 trick cards. **Playtest log:** JSON Lines from `PlaytestLog`, summarized by `Tools/Playtest/summarize.py`. The January test: the "January test kit" artifact (claude.ai/artifact/WTi7VQZRseKUZMZqpKZeR2: session order, quiz, forms, interviews) and `Tools/Playtest/january.py` (every measure and the decision rule from the testers' files and `sheet.csv`).
- **Training mode** (for the 6–9 Jan 2027 test): eight calls back to back at the desk; Space flags red flags, keys 1/2 answer the ask, H hangs up, C calls back an official number; a debrief after each call, a results card and a CSV. `TrainingDirector`; calls built by `TrainingBuilder`.
- **Story mode** (3D, scene `Story`, the title's Story: Payday row): chapter 1 "Payday" (15 minutes), 2 "Stay on the line", 3 "Hyung, it's me", 4 "The other side", 5 "Source 7" and 6 "The Teacher", the last (20 minutes each, every one takes over how the one before it ended): scripts of lines, choices, calls, rooms to look about and a rewind. `StoryDirector` (plan §17, 17.1 to 17.5). Public docs never say who the leak or the head of the ring is. itch.io has all six since 2 Jan 2027 (the user's word); the builds of 31 Dec (`Builds/…-1231a.zip`, chapters 1 and 2 only) are kept for the testers of 6 to 9 January, because they give nothing away.

## Code map (`Assets/_Game/Scripts`)

- `Data/`: `DayData` / `DayVariant` / `DayEcho` / `EndPaper`, `ClueEvent`, `RoomContent`, `PhoneContent`, `WorldDirectory`, `ConversationData`, `VoiceBank`, `RoomWords` (what Jiwoo thinks of her things), `DayCatalog` (`Load()` picks `Resources/DayCatalog_ko` in Korean), `Loc` + `LocKo`, `Facts`, `Saves` (call `Saves.Write()`, never `PlayerPrefs.Save()`: on the web it also keeps a copy that outlives a new upload), `TrainingSet`, `TrainingRules`.
- `Flow/`: `DayDirector` (phases Waiting → Intro → Seated → OnCall → CaseCard → Investigating → Ending), `DaySetup` (picks the variant, composes a day from history and echoes), `GameRun` (save in PlayerPrefs `DCM.Run`; `DCM.Played`; `ForceNextVariant(id)` for tests), `TutorialGuide`, `CaseNotebook`, `PlaytestLog`, `TrainingDirector`, `CallDirector` (`LineShown`, `LineDone`, `StartOutgoing`, `hangUpAnyTime`), `ClueTracker`, `SceneFlow`.
- `Story/`: `StoryDirector` (the verbs; `State`, `Results()`; the scripts in `.Chapter1`, `.Chapter2`, `.Chapter2.Motel`, `.Chapter2.Night`, `.Chapter3`, `.Chapter3.Way`, `.Chapter3.Station`, `.Chapter4`, `.Chapter4.Floor`, `.Chapter4.Night`, `.Chapter5`, `.Chapter5.Trap`, `.Chapter6` and `.Chapter6.Chair`; `.Rooms` for the verbs of rooms, searches and doors), `StoryPast` (what a finished chapter leaves behind), `StoryContent` (texts, phone, calls), `StoryStage` (places, hours, light), `StoryCamera`, `StoryActor`, `StoryProp`, `NightPhone` (the live chat on the phone on the quilt). UI in `UI/Story/StoryViews.cs`, `StoryPapers.cs` and `StoryBoard.cs`, `UI/Phone/CheckApp.cs` and `CareApp.cs`, `UI/Uss/Story.uss`.
- `Gameplay/`: `Interactor`, `Interactable`, `RoomThings` (what is under the pointer), `RoomCat`, `WallClock`. `Player/`: `FirstPersonController`, `WalkPath`, `Pointing` (the mouse or a finger, whichever was used last: ask it, not `Mouse.current`), `PointerTravel` (the same drag turns the view as far on every platform). **One MonoBehaviour per file**, named like the class: two in one file broke the scene's script reference and silently killed all interaction.
- `Audio/`: `MusicPlayer` (main loop plus tension layer; ducks under pause, voices and the ringtone), `VoicePlayer`, `VoiceShape` (the words on screen and the lips follow the voice), `VoicePacks` (a pack of QOA clips per caller, fetched when needed), `SfxBank`, `GameSettings`.
- `Rendering/`: `MergeStatics` (joins a set's still furniture when it wakes up), `SmoothFrames` (a smaller 3D picture on slow machines), `Highlights`, `Daylight` (each day's light and weather), `RoomPrints` and `DeskPaper` (the room's papers in the game's language). Plan §11.
- `UI/`: `UIManager` (panels, phone, pause, confirms, `ShowCard`); `Panels/RoomPanels.cs`; `Phone/` (`CommsApps`, `MoneyApps`, `CallViews`, `VideoFeed`, `PhoneController`); `Call/` (transcript, verdict); `Hud/` (HUD, `TutorialCard`, `WayView`, `ThoughtView`, `NotebookView`); `Menus/` (`TitleScreen`, `DaySelectView`, `CaseFilesView`, `CollectionViews`, `HelpCard`, `EndScreen`, `WeekPicture`); `Day/`; `Core/` (`UIKit`, `LineBreaks` (where a text may break), `UISkin`, `GameClock`, `Sfx`, `Markable`, `InkRing` (the pen's ring, drawn to the size of the thing), `Pinnable`, `ViewPicture` (a view drawn into a texture), `PictureFile`); `Training/TrainingViews.cs` (styles `UI/Uss/Training.uss`); `UITour.cs`; `PlayRobot*.cs` and `RobotFilm.cs` (editor only: the robot below).
- `Editor/`: `UI/ContentBuilder*.cs` (all game content, one file per case), `UI/UIPipeline.cs` (sprites, fonts, panel and text settings, scene UI; `Interactables` table), `Audio/AudioPipeline.cs`, `Art/RoomArtPipeline.cs`, `Scenes/ScenePipeline.cs`, `Tools/GameCapture.cs`, `Build/WebBuild.cs`, `Build/DesktopBuild.cs`, `Training/TrainingBuilder.cs`, `Story/StoryPipeline.cs` (Story's art, voices and scene; sets from `Tools/ArtGen/blender/story_sets.py`, 3D people from `story_cast.py`, `story_faces.py` and `blender/story_figures.py`, all portraits from `portrait_art.py` and `portrait_cast.py`).
- Shaders (`Assets/_Game/Art/Shaders`): `DCM_Toon` (`_Highlight`; `_PartIds`, `_ShadowLift`, `_LightLimit`, `_ShadeFloor` for the Story's people; it glows only with the keyword `_EMISSION`, set for materials with an `emission` in `materials*.json`), `DCM_InkComposite` (ink lines, yellow outline), `DCM_Rain` and `DCM_Snow`.

## Content rules (full version: `docs/content-guide.md`)

- **Content is code.** `ContentBuilder` builds every asset under `Assets/_Game/Data/Day0..Day4`, in English and in Korean (`ko/`, `*_ko.asset`). Write every string as `L("English", "한국어")`. Do not hand-edit generated assets; change the builder and rebuild. Shared names that clues point at are properties, so clue and target always match.
- Bump `ContentBuilder.Version` when built content changes (the auto-rebuild also prints papers and runs voices, which blocks the editor: build, print and voice by hand first, set `builtWith` on `Day1.asset`, then bump).
- A new case: a file with `XVariant(bool scam)`, its call, papers and echoes, added to its day's `variants`; claims (`Claim(...)`, `.Says`, `.Via(TrickX)`), marks (`MarkField`, `MarkChat`, `MarkTx`, `MarkCall`…, decoys, `.Also`), clues by `Circled(markId)`. After a rebuild run **Content → Check Notebook Content** (`ContentCheck.Run()`). From Day 1 on, never mark the day's own headline or body.
- **Training calls are code too:** `TrainingBuilder` (Content → Build Training Calls) writes `Data/Training` and `Resources/TrainingSet(_ko)`.
- **UI strings in C#:** `Loc.T("English")` / `Loc.F("… {0}", x)`; add the Korean to `Data/LocKo.cs`.
- **Voices:** ElevenLabs for all 652 lines and the Story's 1,334 (`Prototypes/Story/tools/voices.py`) (`ELEVEN` in `Tools/Audio/tts.py`, key in `ELEVENLABS_API_KEY`, the user's Starter plan; `SAY` is the macOS fallback), through a phone-line filter, levelled to -16 LUFS (`tts.py --level` re-levels clips already made). The game's voice ids keep macOS names (`Daniel`, `Tessa`, `Bae Sujin (ko)`…); Training's are roles (`Training: FSS 1332`…). Cast list: `docs/content-guide.md` and the "voice casting" artifact (claude.ai/artifact/BRxjTgR5F7tzPSw42B8hZM).
- **Music:** loops cut by `Tools/Audio/music_loops.py` from ElevenLabs Music tracks in `Tools/Audio/MusicSource`; the investigation's calm layer is the tense loop low-passed.
- **Sound effects:** recordings in `Assets/_Game/Audio/Sfx` (licences beside them, `CREDITS.md`), stingers made by `Tools/Audio/stingers.py`, levels by `Tools/Audio/sfx_levels.py` (`levels.json`), built into `Resources/SfxBank` by **Audio → Import Sound Effects**. `Sfx` keeps synthesised sounds for names the bank lacks (ringtone, call tones, the morning's drumroll).
- **Text:** no emoji, no U+2212 minus, no `é`, no `✓` (they render as boxes; `♥` is fine). No `·` between facts: brackets, a comma, a colon or a gap. Near-black ink on paper, no Regular weights for running text, exact numbers in Nanum Gothic. No pixel art anywhere: portraits, photos and Yuna's video frames come from 3D figures (`Tools/ArtGen/portrait_art.py`). The phone, the call window and the buttons were redrawn to match the room (30 Dec), the hand comes from a posed 3D hand (`Tools/ArtGen/phone_hand.py`, 31 Dec): keep them so.
- **Python:** use `/Library/Frameworks/Python.framework/Versions/Current/bin/python3` (numpy, PIL, fontTools).

## Rebuild steps (Unity menus under Tools → Don't Call Me)

1. **Content → Build Days** (`ContentBuilder.Build()`): both languages; exports `Tools/ArtGen/papers.json`.
2. **Content → Print Desk Newspapers** (or `python3 Tools/ArtGen/tex_prints.py papers`, then Build again).
3. **Voices:** `AudioPipeline.ExportLines()` → `python3 Tools/Audio/tts.py` → `AudioPipeline.PackVoices()` (or **Audio → Run Voice Pipeline**, which blocks Unity).
4. **UI art:** `python3 Tools/ArtGen/ui_art.py` → **UI → Run UI Pipeline** (pass 3 `BuildSettings()`, pass 4 `SetupScene()`).

With Unity closed, editor methods run in batchmode: `Unity -batchmode -quit -projectPath . -executeMethod <Class.Method> -logFile <log>`; afterwards revert the font-atlas noise with `git checkout -- Assets/_Game/UI/Fonts/Generated`.

## Builds and testing (full version: `docs/builds-and-testing.md`)

- **Builds:** **Build → Mac / Windows / WebGL for itch.io** (`DesktopBuild`, `WebBuild`), into `Builds/` (ignored by git). Without touching the open editor, build from an APFS clone of the project (`cp -Rc` Assets, Packages, ProjectSettings, Library) in batchmode. The itch.io page is nighthunter1137.itch.io/dont-call-me.
- **Offline compile** (no Unity focus needed; reuses Unity's `.rsp` files, outputs to a temp dir):

```bash
O=/tmp/dcm-csc; mkdir -p $O; cd <repo>
python3 - "$O" <<'EOF'
import glob, os, sys
O = sys.argv[1]
dag = os.path.dirname(glob.glob("Library/Bee/artifacts/*.dag/DontCallMe.rsp")[0])
src = sorted(glob.glob("Assets/_Game/Scripts/**/*.cs", recursive=True))
for name, files in (("DontCallMe", [f for f in src if "/Editor/" not in f]),
                    ("DontCallMe.Editor", [f for f in src if "/Editor/" in f])):
    lines = []
    for l in open(os.path.join(dag, name + ".rsp")).read().splitlines():
        if (l.startswith('"Assets/') and l.endswith('.cs"')) or l.startswith(("-out:", "-refout:")):
            continue
        lines.append(l.replace(f"{dag}/DontCallMe.ref.dll", f"{O}/DontCallMe.dll"))
    lines += [f'-out:"{O}/{name}.dll"'] + ['"%s"' % f for f in files]
    open(os.path.join(O, name + ".rsp"), "w").write("\n".join(lines) + "\n")
EOF
U=/Applications/Unity/Hub/Editor/6000.4.11f1/Unity.app/Contents
for a in DontCallMe DontCallMe.Editor; do $U/Resources/Scripting/NetCoreRuntime/dotnet $U/Resources/Scripting/DotNetSdkRoslyn/csc.dll @$O/$a.rsp > $O/$a.log 2>&1; echo "$a exit $?"; grep " error " $O/$a.log | head; done
```

- **Browser test without a window:** serve `Builds/WebGL` with `python3 -m http.server`, run Chrome `--headless=new --remote-debugging-port=… --enable-gpu --use-angle=metal`, drive it over the DevTools protocol; call `Page.bringToFront` first. Training publishes its state in `window.dcmTraining`.
- **The play robot** plays the game in a copy of the project, in batchmode, photographs every screen and reports texts that do not fit: `Tools/Robot/robot.sh en 1:scam:red:quick,training,story:scam,story2 <name>` (`story2`: chapter 2 by all eight of its ways, `story3`: chapter 3 by its six, `story4`: chapter 4 by its five, `story5`: its five, `story6`: its eleven) → `Builds/Robot/<name>`, `Tools/Robot/sheet.py` for contact sheets. It also films scenes with a moving mouse and the game's sound (`film:day`…), from which `Tools/Robot/trailer.py` cuts the trailer. Run it after any change to screens or content, and look at the pictures.
- **UI tour:** `UITourMenu.Capture()` expects 27 screenshots and 0 `[UITour] FAILED`.
- **Unity through MCP** (`Unity_RunCommand`): pause and loop `EditorApplication.Step()` to drive Play mode; screenshot with `GameCapture.Capture(...)`. All the tricks (clicks, answering calls, forcing variants, Training hooks) are in `docs/builds-and-testing.md`.
- **Leave the user's state as you found it:** back up and restore PlayerPrefs `DCM.Run`, `DCM.Played` and `DCM.Language`; delete `DCM.ForceVariant` and `DCM.Demo` if a test set them. Keep `runInBackground = false` and the Input System's background settings. The Room scene's `DayDirector` stays on Day 1 with an empty `forceVariant`. Leave the Home scene open. Do not edit C# during Play mode. Font assets under `UI/Fonts/Generated` change by themselves in Play mode: noise.

## State (2027-01-02; history in `docs/history.md`)

- `main` holds everything: the week, Training, the Story in six chapters with 3D people, the light and weather of each day, touch and any window shape, voices for every line, and the phone, call window, buttons, laptop and portraits redrawn on 30 Dec. A teammate also pushes to `main`: check `git log origin/main` first.
- Checked by the play robot (every case, every screen, both languages) and in WebGL builds in headless Chrome (`docs/history.md`).
- `README.md` is the public repository's front page; its pictures (`docs/images`) are plain files, not LFS.
- Every Korean line beside its English, for YK to check: the "Korean text check" artifact (claude.ai/artifact/FY7PzNoF8e4y7dur2mknse).
- Kept out of git on purpose: `.DS_Store` files, `.vscode/settings.json` (local), `voice-samples/` (November casting samples).
- `Builds/` holds the builds of 2 Jan 2027 with the whole Story (dated copies of older ones beside them), their store pictures and trailers. itch.io plays the same web build, with its pictures and text (how to update it: `docs/builds-and-testing.md`). Web builds write a WebGL setting into the pictures' `.meta` files: commit it. Pictures and films of older builds are deleted once new ones are made (the user, 31 Dec).
- **Nobody has listened by ear** to the new voices, music and sound effects inside the game yet; the Windows build has not been tried on a PC.
- Next: the January 6–9 tests with the target audience (Training and the Story, both in the game), then tuning.
