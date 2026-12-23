# Builds and testing

Moved out of `CLAUDE.md` on 2026-12-18 to keep that file short; `CLAUDE.md` keeps the short version.

## Builds

- **Mac and Windows:** **Build → Mac / Windows / Mac and Windows** (`DontCallMe.Editor.Build.DesktopBuild`) writes `Builds/Mac/DontCallMe.app` (Intel and Apple Silicon, ad-hoc signed only, so Gatekeeper rejects it: a copy that came through a browser, AirDrop or a chat app carries the quarantine flag and, on macOS 15 and later, right-click → Open no longer gets past it; clear it with `xattr -dr com.apple.quarantine DontCallMe.app` or System Settings → Privacy & Security → Open Anyway) and `Builds/Windows/DontCallMe.exe` (64-bit, Mono, so it builds from a Mac; SmartScreen asks once), zipped as `Builds/DontCallMe-Mac.zip` and `Builds/DontCallMe-Windows.zip` (about 165 MB each). Without touching the open editor: clone the project as for the web build and run `Unity -batchmode -quit -projectPath <clone> -buildTarget OSXUniversal -executeMethod DontCallMe.Editor.Build.DesktopBuild.BuildBoth -logFile <log>` (about 5 minutes the first time, under 2 after that), then copy `Builds/` back. Without Xcode the Mac build logs `xcrun: error: unable to find utility "metal"`: shaders are then compiled when first used, not ahead. The window title and the Mac menu say `Don't Call Me!` (`productName`; company `Don't Call Me Team`, renamed from `DefaultCompany` / `dont-call-me-1111` on 2026-12-21). A standalone keeps its own PlayerPrefs (bundle id `com.dontcallme.game`), apart from the editor's (`~/Library/Preferences/unity.Don't Call Me Team.Don't Call Me!.plist`; the old `unity.DefaultCompany.dont-call-me-1111.plist` was copied over at the rename). Its playtest log and Training CSVs are in `~/Library/Application Support/Don't Call Me Team/Don't Call Me!/playtest` (Windows: `%USERPROFILE%\AppData\LocalLow\Don't Call Me Team\Don't Call Me!\playtest`).
- **Web (itch.io):** **Build → WebGL for itch.io** (`DontCallMe.Editor.Build.WebBuild.Build()`) writes `Builds/WebGL` and `Builds/DontCallMe-WebGL.zip` (index.html at the root, about 122 MB; `Builds/` is ignored by git). Upload the zip as an HTML game.
  - From the menu the editor switches to WebGL and back, which reimports everything twice. Without touching the open editor: clone the project (`cp -Rc` of Assets, Packages, ProjectSettings and Library into a temp folder) and run `Unity -batchmode -quit -projectPath <clone> -buildTarget WebGL -executeMethod DontCallMe.Editor.Build.WebBuild.Build -logFile <log>`. About 4 minutes the first time, half a minute after that. If the run also reimported the packages (thousands of `Start importing Packages/...` lines in the log), the build can come out broken: on 2026-12-21 one lacked the fonts' source files and a URP fallback shader (about 4 MB smaller), and crashed on the title with `Unable to load font face` and `RuntimeError: null function`. Build once more in the same clone, and load every web build in headless Chrome before uploading it. The clone can be kept and brought up to date with `rsync -a --delete` of Assets, Packages and ProjectSettings: the next build then takes about 2.5 minutes.
  - The page is `Assets/WebGLTemplates/DontCallMe/index.html`: the canvas fills the frame, so itch.io's viewport size and fullscreen button decide the size.
  - The itch.io page is nighthunter1137.itch.io/dont-call-me (the user's account): the 21 Dec 2026 build (`DontCallMe-WebGL-2026-12-21.zip`, with Training) is the one played in the browser; the 4 Dec upload is kept, hidden; embedded at 960 × 540, with the theme in the game's colours (ink `#17121a`, paper `#f3e8cf`, red `#c9483a`, Do Hyeon headings) and the screenshots beside the text (Edit theme, Layout, Screenshots: Sidebar; "Auto" hides them on a page with an embedded game). The banner, background tile, embed picture, the seven screenshots and the description are in `Builds/itch` (from the game: `screens/`). The web build has no touch controls (Tab, N, Space, Esc and WASD are keys) and needs about 1 GB in the tab, so it is for desktop browsers only.
  - What differs in a browser: the build starts on the **PC** quality level (`WebBuild.UsePcQuality`; the URP template's default for WebGL is Mobile, which has no ink lines); no Quit row on the title; dragging to look does not lock the cursor (`FirstPersonController.LockCursorOnDrag`); music loops are decoded on load instead of streamed (the audio importer takes no WebGL override, so the default settings are the web's and Standalone has the override); the save lives in the browser's IndexedDB. In browser fullscreen the first Esc leaves fullscreen.
  - All 376 voice clips are decoded when the Room scene loads (about 350 MB in the browser; the tab uses about 1 GB). Loading only the day's lines would cut that, if it ever matters.
  - Testing it without a window: serve `Builds/WebGL` with `python3 -m http.server`, start Chrome with `--headless=new --remote-debugging-port=… --enable-gpu --use-angle=metal`, and drive the page over the DevTools protocol (mouse, keys, screenshots). Pick the tab by its URL and call `Page.bringToFront` first: a screenshot of a background tab never returns. To check sound, record what the game plays: before the page loads, add a script (`Page.addScriptToEvaluateOnNewDocument`) that wraps `AudioNode.prototype.connect` to copy whatever goes to the speakers into an AudioWorklet, and `AudioBufferSourceNode.prototype.start` to log each clip's length and time (run Chrome with `--mute-audio --autoplay-policy=no-user-gesture-required`). Unity starts every clip twice about 5 ms apart, but only the second start sounds. Right after Chrome updates itself it keeps opening `chrome://settings/help` as a new tab, even headless; the game's tab then goes to the background and Unity stops (a Training call stuck on `ringing:`). Close that tab (`/json/close/<id>`) and activate the game's. `Emulation.setDeviceMetricsOverride` lasts only as long as the DevTools session that set it, so a script that clicks by coordinates sets it again.
  - Headless Chrome throttles its frames (even a blank page runs at about 20 fps). To measure the game's speed, start it with `--disable-frame-rate-limit --disable-gpu-vsync --disable-background-timer-throttling --disable-renderer-backgrounding`.

## Testing

**Offline compile.** No Unity focus is needed. Unity's own `.rsp` files are reused, with outputs sent to a temp dir:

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

**UI tour.** `DontCallMe.Editor.UI.UITourMenu.Capture()` (or the menu UI → Capture UI Tour) screenshots every panel and app into `Temp/UITour` and plays Day 1's call twice; failed checks log `[UITour] FAILED`. It expects 27 screenshots and 0 failures. It needs the Room scene (which opens on Day 1) on Day 1's first case: from the menu it asks for it itself; when Play mode is already running, call `GameRun.ForceNextVariant("scam")` and load the Room scene (`GameRun.PendingDay = -1; SceneFlow.Load(SceneFlow.Room)`) before `Capture()`. It can be stepped like any play test: step until `FindAnyObjectByType<UITour>().done`. Its screenshots use `ScreenCapture`, which writes nothing while the Game view is hidden (the checks still run); `GameCapture` does not have that limit.

**Unity through MCP** (unity-mcp `Unity_RunCommand`, `Unity_ManageEditor`):

- **Domain reloads:** MCP answers "Unity not detected" for up to 20 seconds during a reload (entering Play mode reloads too). Retry once. The live log is usually `~/Library/Logs/Unity/Editor-prev.log` (look for "Tundra build success" or "error CS").
- **RunCommand quirks:**
  - The class must be `internal class CommandScript : IRunCommand`.
  - No System.Reflection and no `System.Diagnostics.Stopwatch`.
  - `result.Log` ignores `{0:F0}`-style formats, so use string interpolation.
  - A warning logged during the command (a failed tour check) makes the call report an error although it ran.
- **The live Game view is not 16:9** (about 2077 × 992 panel pixels on the user's screen), while `GameCapture` lays the UI out again at 1920 × 1080. Never place UI from `worldBound` pixels: anchor it in the layout (a child of what it belongs to), or the capture and the game disagree.
- **Driving Play mode while the editor sits in the background:**
  - Pause it with `EditorApplication.isPaused = true`.
  - Loop `EditorApplication.Step()` with `Thread.Sleep(20)`, because UI Toolkit schedules run on real time. Keep one command under about 4,000 steps.
  - Screenshot with `DontCallMe.Editor.Tools.GameCapture.Capture("Temp/X/name.png")`; add `, 1280, 720` to see what a small Game view shows.
  - Click by sending `ClickEvent` and, for Buttons, also `NavigationSubmitEvent` to the element.
  - Answer a call with `(ui.PhoneView.Top as IncomingCallView)?.Slider.Complete()`.
  - On the title screen: type with `InputSystem.QueueTextEvent(Keyboard.current, c); InputSystem.Update();` (the DEMO switch). The Start button has the class `start-btn`, the menu rows `title-row` (Choose a day, Training, Story: Payday, Case Files, Settings, Quit in that order; Choose a day is left out when Start itself opens it).
  - Training: `SceneFlow.StartTraining()`, then `TrainingDirector.Current`: `Continue()` (the start card or a debrief), `FlagCurrent()` (Space), `PressHangUp()`, `PressCallBack()`, `PickNumber(i)`; `InDebrief`, `Picking`, `Finished`, `Score`, and `State` ("start", "ringing:3:Training_BankFraudDesk", "call:…", "ask:…", "answered:…", "picking:…", "callingback:…", "debrief:3:…:Safe", "results:1482"), which a browser build also puts in `window.dcmTraining` (`DCM_SetState` in `Plugins/WebGL/DcmDownload.jslib`), so a test driving the page over the DevTools protocol can wait for each step instead of guessing times. The ask is `ui.Transcript.Pick(i)` as on any call. In headless Chrome a download (Save results) needs `Browser.setDownloadBehavior` on a browser-level session that stays open. The day select's pages have the class `day-pick` (`day-pick--next`, `day-pick--locked`) with a `day-pick__btn`; `SceneFlow.ShowDays = true` before loading Home opens it at once.
  - The Story: `SceneFlow.StartStory()`, then `StoryDirector.Current`. `State` says what it waits for ("title", "beat:3", "take:envelope", "say", "choose:2:4" (options, then a running count), "message:mom", "call:ringing|lines|ask:loan_scam", "call:ended:ryu:timeout", "recovery:money", "recovery:dial:bank", "recovery:ended:mom", "rewind", "end"), and `Results()` returns the results JSON; a browser build puts them in `window.dcmStory` and `window.dcmStoryResults`. Everything can be driven with keys: Space goes on, answers a call and skips a line; 1 to 4 choose, reply and (in the recovery) dial; Enter is Done. `?loan=scam` or `?loan=real` in the address, or `StoryDirector.ForceLoanReal`, decides the loan call. To play in Korean, headless Chrome needs `Emulation.setUserAgentOverride` with `acceptLanguage: "ko-KR"` before the page loads (`--lang` is not enough).
  - Pick a reply with `ui.Transcript.Pick(i)`; `director.HasDecision` and `director.IsRinging` tell when.
  - Start investigating: find the Button whose text is `Loc.T("Start investigating")`.
  - Clues found so far: `day.Clues.Count` / `day.Clues.Total` (`DayDirector.Clues`).
  - Walking and clicks in the room: a queued mouse button never reaches `wasReleasedThisFrame` while the editor is in the background, so drive a click through `FindAnyObjectByType<Interactor>().Use(interactable)` (opens it in reach, or walks over and opens it on arrival; step until `ui.OpenPanelView` is set). `player.WalkToward(point)` walks anywhere (`player.AutoWalking` while it goes); `Interactor.InReach(PanelId)` / `InView(PanelId)`. Queued mouse positions do work, for hovering (`InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = p }); InputSystem.Update();`).
  - Open a panel with `ui.OpenPanel(PanelId.Computer)`. On the computer, tabs have the class `check__tab` and the one-click chips `chip`; drawer documents are `drawer__tab` buttons.
  - Raise or lower the phone with `ui.PhoneView.Raise(true)`; the Apps button on the call screen is the first `call__small`'s `call-btn`, and `return-bar` goes back to the call.
  - Open a phone app with `ui.PhoneView.OpenApp<ChatsApp>()`, a thread with `phone.Push(phone.App<ChatsApp>().OpenThread("villa"))` (ids: `family`, `villa`, `yuna`, `cafe`, `hangang`, `alistar`).
  - Verdict buttons have the classes `verdict-btn--gold` / `verdict-btn--red` / `verdict__go`.
  - A later day without playing the earlier ones: write their records into PlayerPrefs `DCM.Run` before entering Play mode (`{"days":[{"day":0,"variant":"scam","scam":true,"outcome":1,…}]}`; outcome 0 = went along, 1 = refused, 3 = timeout), then press Continue.
  - Another day, case or truth: `GameRun.ForceNextVariant("brother_scam"); SceneFlow.PlayDay(2);` (ids: `scam`, `legit`, `paper_scam`, `paper_legit`, `sale_scam`, `sale_legit`, `brother_scam`, `brother_legit`, `dentist_scam`, `dentist_legit`). A forced variant skips the legit rule.
  - The call's opening goes faster with `Time.timeScale = 4f` while stepping (set it back to 1 for captures and the investigation; scene loads reset it).
  - What a later day shows after any outcome, without playing: `DaySetup.Compose(day, variant, records, catalog)` in Edit mode, then read `plan.dayCardLines`, `plan.phone` and `plan.room`.
  - Force the deadline: `GameClock.Start("16:59")` during the hold.
- **Leave the user's state as you found it:**
  - Back up PlayerPrefs `DCM.Run` (their saved week), `DCM.Played` (which cases and truths they have finished, their trick cards and which days are open) and `DCM.Language` (0 = English, 1 = Korean, unset = system language) before a test, and restore them afterwards; delete `DCM.ForceVariant` and `DCM.Demo` if a test left them set. Every finished day overwrites `DCM.Run` and counts in `DCM.Played`, and the UI tour writes `DCM.Language`. Restore them whenever you leave Play mode to edit, not only at the end: the user may press Play in between.
  - Keep `PlayerSettings.runInBackground = false`, and the Input System's `backgroundBehavior = ResetAndDisableNonBackgroundDevices` and `editorInputBehaviorInPlayMode = PointersAndKeyboardsRespectGameViewFocus`.
  - The Room scene's `DayDirector` stays on Day 1 with an empty `forceVariant`. Leave the Home scene open.
- **Editing C# during Play mode** recompiles mid-play. Finish the play test, exit Play mode, then edit.
- **Font assets** under `UI/Fonts/Generated` change by themselves in Play mode (dynamic atlases gain glyphs). That is noise, not a change to review.
