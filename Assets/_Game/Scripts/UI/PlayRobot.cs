#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.Gameplay;
using DontCallMe.Player;
using DontCallMe.Story;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Development tool: plays the game by itself, photographs every screen and checks the text on each one
    /// (cut off, off the screen, spilling out of its frame, letters no font has), and notes every error the game
    /// logs. It runs in batchmode in a copy of the project, both made by Tools/Robot/robot.sh: the copy has a
    /// name of its own and so its own saves, which the robot wipes first. Anywhere else it does nothing.
    /// The plan is a list of parts: "home", "files" (the title with every day open), "papers" (the paper after every case and
    /// verdict), "things:2" (everything Jiwoo has words for in Day 2's room), "pauses" (the pause menu and its questions
    /// everywhere), "training", "story:scam" and "story:real" (the loan call's truth; ":others" at the end gives the other
    /// answers), "story2:motel" (chapter 2 by one of its ways, PlayRobot.Story2.cs), a day as "2:brother_scam:red" (case and verdict: "gold"
    /// sends the money; ":quick" at the end skips the panels), or every case of a day as "2" (the verdicts take turns);
    /// "film:…" films a scene instead (PlayRobot.Film.cs), "store" takes the pieces of the store's pictures
    /// (PlayRobot.Store.cs), and "monkey:…" presses anything (PlayRobot.Monkey.cs).
    /// </summary>
    public partial class PlayRobot : MonoBehaviour
    {
        public const string ProductName = "DCM Robot";
        int width = 1920, height = 1080;

        string folder, part = "";
        int shots;
        RenderTexture uiPicture, roomPicture;
        readonly StringBuilder report = new StringBuilder();
        readonly HashSet<string> reported = new HashSet<string>();

        static UIManager Ui => FindAnyObjectByType<UIManager>();
        static CallDirector Calls => FindAnyObjectByType<CallDirector>();
        static DayDirector Day => FindAnyObjectByType<DayDirector>();
        static VisualElement Root => FindAnyObjectByType<UIDocument>()?.rootVisualElement;

        static string Argument(string name, string without = "")
        {
            var all = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(all, name);
            return i >= 0 && i + 1 < all.Length ? all[i + 1] : without;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            if (Argument("-robotOut").Length == 0 || !Application.productName.StartsWith(ProductName))
                return;
            PlayerPrefs.DeleteAll();
            Loc.Current = Argument("-robotLang") == "ko" ? Lang.Ko : Lang.En;
            // Without a window nothing has the focus: the keys must reach the game all the same.
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;
            InputSystem.settings.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
            if (Keyboard.current == null)
                InputSystem.AddDevice<Keyboard>();
            // The pointer stays out of the picture, unless a film or the monkey moves it.
            if (Mouse.current == null)
                InputSystem.AddDevice<Mouse>();
            InputSystem.QueueStateEvent(Mouse.current, new MouseState { position = -Vector2.one * 100f });
            var go = new GameObject("PlayRobot");
            DontDestroyOnLoad(go);
            go.AddComponent<PlayRobot>();
        }

        void Start()
        {
            folder = Argument("-robotOut");
            Directory.CreateDirectory(folder);
            var size = Argument("-robotSize", "1920x1080").Split('x');
            width = int.Parse(size[0]);
            height = int.Parse(size[1]);
            uiPicture = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32);
            roomPicture = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32);
            Application.logMessageReceived += (message, stack, type) =>
            {
                // The editor's own search window and assistant trip over themselves in batchmode.
                if ((stack ?? "").Contains("QuickSearch") || (stack ?? "").Contains("Unity.AI."))
                    return;
                if (type == LogType.Exception || type == LogType.Error || type == LogType.Assert || message.StartsWith("[Loc]") || message.StartsWith("[VoicePacks]"))
                    Report($"LOG {type}: {message.Split('\n')[0]} @ {(stack ?? "").Split('\n').FirstOrDefault()}{Doings()}");
            };
            VoiceBank.Silent += (voice, line) =>
            {
                if (reported.Add($"voice {voice}|{line}"))
                    Report($"NO VOICE {part} {voice}: {line}");
            };
            StartCoroutine(Guard(Run()));
        }

        void Update()
        {
            // Every scene's panel draws into the robot's picture (a picture the game makes for the player has its own).
            foreach (var doc in FindObjectsByType<UIDocument>())
            {
                var panels = doc.panelSettings;
                if (panels == null || (panels.targetTexture != null && panels.targetTexture != uiPicture))
                    continue;
                panels.targetTexture = uiPicture;
                panels.clearColor = true;
                panels.colorClearValue = Color.clear;
                // The window of a batch run has another size than the picture.
                PointAtPanels(panels);
            }
            // The window of a batch run is 4:3, and what is laid over the room (the rings on its things) goes by the camera.
            if (Camera.main != null)
                Camera.main.aspect = width / (float)height;
            KeepMonkey();
        }

        /// <summary>Runs the plan and quits, whatever goes wrong on the way.</summary>
        IEnumerator Guard(IEnumerator plan)
        {
            var stack = new Stack<IEnumerator>();
            stack.Push(plan);
            while (stack.Count > 0)
            {
                object current = null;
                bool more;
                try
                {
                    more = stack.Peek().MoveNext();
                    if (more)
                        current = stack.Peek().Current;
                }
                catch (Exception e)
                {
                    Report($"ROBOT {part} {e.Message} @ {(e.StackTrace ?? "").Split('\n').FirstOrDefault()}");
                    more = false;
                }
                if (!more)
                    stack.Pop();
                else if (current is IEnumerator inner)
                    stack.Push(inner);
                else
                    yield return current;
            }
            Debug.Log($"[PlayRobot] {shots} pictures, {report.ToString().Count(c => c == '\n')} remarks in {folder}");
            File.WriteAllText(Path.Combine(folder, "report.txt"), report.ToString());
            UnityEditor.EditorApplication.Exit(0);
        }

        IEnumerator Run()
        {
            yield return Wait(1.5f);
            foreach (string item in Argument("-robotPlan", "home").Split(',').SelectMany(Cases))
            {
                var a = item.Split(':');
                part = item.Replace(':', '_') + "_";
                switch (a[0])
                {
                    case "home":
                    case "files":
                        if (a[0] == "files")
                            GameRun.Demo = true;
                        yield return Title();
                        break;
                    case "papers":
                        yield return Papers();
                        break;
                    case "things":
                        yield return RoomOnly(int.Parse(a[1]));
                        break;
                    case "pauses":
                        yield return Pauses();
                        break;
                    case "training":
                        yield return Training();
                        break;
                    case "story":
                        yield return Story(a.Length > 1 ? a[1] : "", a.Contains("others"));
                        break;
                    case "story2":
                        yield return Story2(a[1]);
                        break;
                    case "story3":
                        yield return Story3(a[1]);
                        break;
                    case "story4":
                        yield return Story4(a[1]);
                        break;
                    case "story5":
                        yield return Story5(a[1]);
                        break;
                    case "story6":
                        yield return Story6(a[1]);
                        break;
                    case "film":
                        yield return Film(a[1] == "night" ? "night_" + (a.Contains("alone") ? "alone" : a.Contains("sensed") ? "sensed" : "told") : a[1], a.Contains("music"));
                        break;
                    case "store":
                        yield return Store();
                        break;
                    case "monkey":
                        yield return Monkey(a[1], a.Length > 2 ? float.Parse(a[2]) : 240f, a.Length > 3 ? int.Parse(a[3]) : 1);
                        break;
                    default:
                        yield return PlayDay(int.Parse(a[0]), a[1], a.Contains("gold"), a.Contains("quick"));
                        break;
                }
            }
        }

        /// <summary>"2" is every case of Day 2; anything else is one part of the plan as it stands.</summary>
        static IEnumerable<string> Cases(string item)
        {
            if (!int.TryParse(item, out int day))
                return new[] { item };
            var all = DayCatalog.Load().days.First(d => d.day == day).variants;
            return all.Select((v, i) => $"{day}:{v.id}:{((day + i / 2 + i) % 2 == 0 ? "gold" : "red")}");
        }

        // ---------------------------------------------------------------- the title

        IEnumerator Title()
        {
            yield return Home();
            yield return Shot("title", 2.5f);
            foreach (string row in new[] { "Choose a day", "Case Files", "Settings" })
            {
                yield return Home();
                Press(Loc.T(row));
                yield return Shot(row, 1.6f);
                if (row == "Case Files")
                    foreach (string tab in new[] { "Cases  {0}/{1}", "Trick cards  {0}/{1}" })
                    {
                        Press(Loc.T(tab).Split('{')[0].Trim());
                        yield return Shot(tab.Split('{')[0].Trim(), 0.8f);
                    }
                if (row == "Case Files")
                    yield return Help();
                if (row != "Settings")
                    continue;
                Press(Loc.T("Credits"));
                yield return Shot("credits", 0.8f);
            }
        }

        /// <summary>The card with the real world's first steps, opened and closed again.</summary>
        IEnumerator Help()
        {
            Press(Loc.T("If it really happens to you"));
            yield return Shot("help", 0.6f);
            Press(Loc.T("Close"));
            yield return Wait(0.3f);
        }

        static IEnumerator Home()
        {
            SceneFlow.Load(SceneFlow.Home);
            yield return Wait(2.3f);
        }

        // ---------------------------------------------------------------- the pause menu

        /// <summary>
        /// The pause menu in a day, in Training and in the Story, with what it asks, and what a yes does: a new language starts
        /// the same thing again in that language, and the main menu is the title.
        /// </summary>
        IEnumerator Pauses()
        {
            var here = Loc.Current;
            var other = here == Lang.Ko ? Lang.En : Lang.Ko;
            foreach (var (name, start, runs) in new (string, Action, Func<bool>)[]
                     {
                         ("day", () => SceneFlow.PlayDay(1), () => TrainingDirector.Current == null && Day?.Plan != null),
                         ("training", SceneFlow.StartTraining, () => TrainingDirector.Current != null),
                         ("story", StartChapterOne, () => StoryDirector.Current != null && StoryDirector.Current.State.Length > 0),
                     })
            {
                start();
                yield return null;
                yield return Until(runs, 20f, name);
                yield return Wait(4f);
                yield return Tap(Key.Space);
                yield return Wait(3f);
                Ui.SetPaused(true);
                yield return Shot(name, 0.6f);
                Press(Loc.T("Settings"));
                yield return Shot(name + "_settings", 0.5f);
                Press(Loc.Name(other));
                yield return Shot(name + "_language", 0.5f);
                Press(Yes());
                yield return Until(() => Loc.Current == other && !Ui.Paused && runs(), 20f, name + " again in the other language");
                yield return Wait(4f);
                Ui.SetPaused(true);
                yield return Shot(name + "_again", 0.6f);
                // Not by its text: the Story's first card, under the menu, has a button that says the same.
                Press(Root.Q(className: "pause")?.Q<Button>(className: "btn--red"));
                yield return Shot(name + "_leave", 0.5f);
                Press(Yes());
                yield return Until(() => SceneManager.GetActiveScene().name == SceneFlow.Home, 20f, "the title");
                yield return Wait(1f);
                Loc.Current = here;
            }
        }

        /// <summary>The yes of the question on the screen.</summary>
        static Button Yes() => Root.Query(className: "modal__box").Last()?.Q<Button>(className: "btn--green");

        // ---------------------------------------------------------------- a day

        IEnumerator PlayDay(int day, string variant, bool gold, bool quick)
        {
            GameRun.ForceNextVariant(variant);
            SceneFlow.PlayDay(day);
            yield return null;
            yield return Until(() => Ui != null && Day != null && Day.Plan != null && Day.Plan.day.day == day, 20f, "the room");
            // An id the day does not have picks a case at random.
            if (Day.Plan.variant.id != variant)
                Report($"ANOTHER CASE {part}asked for {variant}, got {Day.Plan.variant.id}");
            yield return Shot("daycard", 3.4f);
            yield return Tap(Key.Space);
            yield return Shot("seated", 2.6f);
            if (Day.Plan.day.tutorial)
            {
                Ui.OpenPanel(PanelId.Newspaper);
                yield return Shot("first_paper", 0.9f);
                yield return Wait(2.5f);
                Ui.ClosePanel();
            }
            Time.timeScale = 2f;
            yield return Until(() => Calls.IsRinging, 90f, "the ring");
            Time.timeScale = 1f;
            yield return Shot("ringing", 1.3f);
            Answer();
            yield return Until(() => Calls.IsCallActive, 5f, "the call");
            yield return Shot("first_line", 2.2f);
            for (int decision = 0, i = 0; !Calls.OnHold && i < 900; i++)
            {
                if (Calls.HasDecision && Ui.Transcript.HasDecision)
                {
                    yield return Shot("ask" + decision, 0.5f);
                    Ui.Transcript.Pick(decision++ % 2);
                    yield return Wait(0.4f);
                }
                else
                {
                    Calls.SkipLine();
                    yield return Wait(0.12f);
                }
            }
            yield return Shot("casefile", 2.2f);
            yield return Tap(Key.Enter);
            yield return Shot("standing", 2.4f);
            if (Day.Plan.day.tutorial)
                yield return FollowTheArrow();
            if (!quick)
            {
                // The day's weather, from the middle of the room.
                yield return Shot("window", 0f, new Pose(MidRoom, Quaternion.LookRotation(new Vector3(-1f, -0.03f, 0.13f))));
                // The papers on the cork board, in the game's language, and the calendar as this day has it.
                yield return Shot("board", 0f, InFrontOf("INT_BulletinBoard", 0.85f));
                yield return Things(new[] { "cat", "clock", RoomWords.All[(day * 5 + 3) % RoomWords.All.Count].id });
                yield return LookAround();
            }
            yield return AskEverything();
            yield return FillNotebook(quick);

            Ui.PhoneView.Raise(true);
            yield return Wait(0.8f);
            Press(First(gold ? "verdict-btn--gold" : "verdict-btn--red"));
            yield return Shot("verdict", 0.7f);
            Press(First("verdict__go"));
            yield return Shot("decided", 1.6f);
            for (int i = 0; SceneManager.GetActiveScene().name != SceneFlow.End && i < 400; i++)
            {
                Calls?.SkipLine();
                yield return Wait(0.15f);
            }
            if (gold)
            {
                // Somebody in a hurry: a key for the truth, another for the whole page.
                yield return Wait(0.8f);
                yield return Tap(Key.Space);
                yield return Shot("morning_truth", 1f);
                yield return Tap(Key.Space);
                yield return Shot("morning", 1.2f);
                foreach (var (late, come) in TheMorning)
                    if (Root.Query(className: late).ToList().Any(e => !e.ClassListContains(come)))
                        Report($"NOT WHOLE {part}morning: {late}");
            }
            else
            {
                yield return Shot("morning_paper", 2f);
                yield return Shot("morning_wait", 2.2f);
                yield return Shot("morning", 9.5f);
            }
            NothingScrolls("morning");
            if (day == 0)
                yield return Help();
            if (day < 4)
                yield break;
            Press(Loc.T("Your week"));
            yield return Shot("week", 7f);
            yield return Save("Save as a picture");
            yield return Wait(0.5f);
            string saved = Path.Combine(PictureFile.Folder, "dont-call-me-week.png");
            if (File.Exists(saved))
                File.Copy(saved, Path.Combine(folder, $"{shots:000}_{part}week_picture.png"), true);
            else
                Report($"NO PICTURE {part}week");
        }

        /// <summary>What the next morning holds back, and what each piece has once it has come.</summary>
        static readonly (string late, string come)[] TheMorning =
        {
            ("end-caption", "end--in"), ("end-paper", "end--in"), ("end-card", "end--in"), ("end-rule", "end--in"), ("end-late", "end-late--in"),
            ("stamp", "stamp--down"), ("end-clue", "end-clue--in"), ("end-after", "end-after--in"),
        };

        /// <summary>The next morning shows its whole page at once: a scroll bar there is a story too long.</summary>
        void NothingScrolls(string at) => Root.Query<ScrollView>().ForEach(s =>
        {
            if (s.contentContainer.layout.height > s.contentViewport.layout.height + 1f)
                Report($"SCROLLS {part}{at}: {PathOf(s)} by {s.contentContainer.layout.height - s.contentViewport.layout.height:0}");
        });

        // ---------------------------------------------------------------- every paper

        /// <summary>
        /// The paper after every case, truth and verdict: the next morning, with the reveal cut short, and the same paper on the
        /// desk the day after. No day is played for it.
        /// </summary>
        IEnumerator Papers()
        {
            var catalog = DayCatalog.Load();
            var all = (from day in catalog.days from variant in day.variants from outcome in new[] { Outcome.GoAlong, Outcome.Refuse, Outcome.Timeout }
                       select (day, variant, outcome)).ToList();
            foreach (var (day, variant, outcome) in all)
            {
                part = $"paper_{day.day}_{variant.id}_";
                SceneFlow.LastResult = new DayResult { day = day, variant = variant, outcome = outcome, decidedAt = "16:48", minutesTaken = 27, savingsAfter = 4284300 };
                SceneFlow.Load(SceneFlow.End);
                yield return Wait(0.5f);
                foreach (string dark in new[] { "fader", "end-spot" })
                    Root.Query(className: dark).ForEach(e => e.style.display = DisplayStyle.None);
                foreach (var (late, come) in TheMorning)
                    Root.Query(className: late).ForEach(e => e.AddToClassList(come));
                yield return Shot("morning_" + outcome, 1.1f);
                NothingScrolls("morning_" + outcome);
            }

            part = "paper_";
            GameRun.ForceNextVariant("scam");
            SceneFlow.PlayDay(1);
            yield return null;
            yield return Until(() => Ui != null && Day != null && Day.Plan != null && Day.Plan.day.day == 1, 20f, "the room");
            yield return Wait(3.4f);
            yield return Tap(Key.Space);
            yield return Wait(2.6f);
            // Nobody rings while the clock stands still.
            Time.timeScale = 0f;
            foreach (var (day, variant, outcome) in all)
            {
                var next = catalog.Get(day.day + 1);
                if (next == null)
                    continue;
                part = $"paper_{day.day}_{variant.id}_";
                var before = new DayRecord { day = day.day, variant = variant.id, scam = variant.IsScam, outcome = outcome, decidedAt = "16:48" };
                Ui.Room.newspaper = DaySetup.Compose(next, next.variants[0], new List<DayRecord> { before }, catalog).room.newspaper;
                Ui.OpenPanel(PanelId.Newspaper);
                yield return Shot("desk_" + outcome, 0.7f);
                Ui.ClosePanel();
                yield return Wait(0.3f);
            }
            Time.timeScale = 1f;
        }

        // ---------------------------------------------------------------- a day in the room

        /// <summary>The guide's arrow: turned away from the step's object, one click on the arrow has to bring it into view.</summary>
        IEnumerator FollowTheArrow()
        {
            var eyes = FindAnyObjectByType<Interactor>();
            var player = FindAnyObjectByType<FirstPersonController>();
            var place = eyes.Spotlight;
            foreach (var (name, away) in new[] { ("way_back", Vector3.back), ("way_side", Vector3.right), ("way_up", Vector3.up * 2f + Vector3.forward) })
            {
                var view = Camera.main.transform;
                player.TurnTo(view.position + Quaternion.Euler(0f, view.eulerAngles.y, 0f) * away);
                yield return Shot(name, 2.2f);
                var arrow = First("way");
                if (eyes.InView(place) || !Shown(arrow))
                    Report($"NO ARROW {part}{name}: {place} in view {eyes.InView(place)}");
                Press(arrow);
                yield return Wait(2.2f);
                if (!eyes.InView(place) || Shown(arrow))
                    Report($"ARROW LOST {part}{name}: {place} in view {eyes.InView(place)}");
            }
        }

        /// <summary>A day's room without its case: every thing in it, every word Jiwoo has for it.</summary>
        IEnumerator RoomOnly(int day)
        {
            SceneFlow.PlayDay(day);
            yield return null;
            yield return Until(() => Ui != null && Day != null && Day.Plan != null && Day.Plan.day.day == day, 20f, "the room");
            yield return Wait(1f);
            yield return Tap(Key.Space);
            yield return Wait(2f);
            Day.Cancel();
            yield return Wait(1f);
            yield return Things(null);
        }

        /// <summary>
        /// Everything Jiwoo has words for: it is in the room, it can be pointed at from somewhere, and each of the day's
        /// lines fits its strip of paper. Pictures of the things in <paramref name="pictures"/>, or of every line (null).
        /// </summary>
        IEnumerator Things(string[] pictures)
        {
            var things = FindAnyObjectByType<RoomThings>();
            var strip = Ui.Hud.Thought;
            foreach (var thing in RoomWords.All)
            {
                var boxes = things.BoxesOf(thing);
                if (boxes.Count == 0)
                {
                    Report($"NO THING {part}{thing.id}");
                    continue;
                }
                var seen = Seen(things, thing, boxes);
                if (seen == null)
                    Report($"HIDDEN THING {part}{thing.id}");
                string first = null;
                for (int i = 0; i < 8; i++)
                {
                    things.Say(thing);
                    if (strip.Words == first)
                        break;
                    first ??= strip.Words;
                    bool picture = pictures == null || i == 0 && pictures.Contains(thing.id);
                    yield return Wait(picture ? 0.5f : 0.25f);
                    if (picture)
                        yield return Shot($"thing_{thing.id}{i}", 0f, seen);
                    else
                        CheckTexts($"{part}thing_{thing.id}");
                }
            }
            strip.Hide();
            yield return Wait(0.3f);
        }

        /// <summary>
        /// Somewhere to stand, among a few places in the room, from where the pointer finds the thing, looking at it;
        /// null when it finds it from none of them.
        /// </summary>
        static Pose? Seen(RoomThings things, RoomWords.Thing thing, List<Bounds> boxes)
        {
            foreach (var from in new[] { MidRoom, new Vector3(-0.6f, 1.5f, 0.2f), new Vector3(0.8f, 1.5f, -0.6f), new Vector3(0.8f, 1.5f, 1.4f), new Vector3(-0.8f, 1.5f, 1.4f), new Vector3(-0.8f, 1.5f, -0.9f) })
                foreach (var box in boxes)
                    for (int i = 0; i < 27; i++)
                    {
                        var at = box.center + Vector3.Scale(box.extents * 0.7f, new Vector3((i + 1) % 3 - 1, (i / 3 + 1) % 3 - 1, (i / 9 + 1) % 3 - 1));
                        if (things.Under(new Ray(from, (at - from).normalized)) != thing)
                            continue;
                        var look = (at - from).normalized;
                        float away = Mathf.Clamp(box.extents.magnitude * 3f, 0.9f, 2.4f);
                        return new Pose(Vector3.Distance(from, at) > away ? at - look * away : from, Quaternion.LookRotation(look));
                    }
            return null;
        }

        /// <summary>Every panel in the room, every lookup the computer offers, every app and chat; circles what is worth it on the way.</summary>
        IEnumerator LookAround()
        {
            Ui.OpenPanel(PanelId.Newspaper);
            yield return Shot("newspaper", 0.9f);
            yield return Circle("newspaper");
            Ui.OpenPanel(PanelId.Drawer);
            yield return Wait(0.5f);
            int papers = Root.Query(className: "drawer__tab").ToList().Count;
            for (int i = 0; i < papers; i++)
            {
                Press(Root.Query(className: "drawer__tab").ToList()[i]);
                yield return Shot("drawer" + i, 0.5f);
                yield return Circle("drawer" + i);
            }
            Ui.OpenPanel(PanelId.Calendar);
            yield return Shot("calendar", 0.8f);
            yield return Circle("calendar");
            Ui.OpenPanel(PanelId.Computer);
            yield return Shot("computer", 0.8f);
            yield return LookUp("number");
            var tabs = Root.Query(className: "check__tab").ToList();
            if (tabs.Count > 1)
            {
                Press(tabs[1]);
                yield return Wait(0.4f);
                yield return LookUp("account");
            }
            // What the computer does not offer has to be typed: a number the player knows from somewhere else.
            foreach (var mark in Day.Plan.variant.marks.Where(m => m.place == MarkPlace.Computer && !Ui.Notebook.IsMarked(m.id)).ToList())
            {
                var row = Root.Q(className: "check__field");
                row.Q<TextField>().value = mark.key;
                Press(row.Q<Button>(className: "btn--blue"));
                yield return Shot("typed", 1.2f);
                yield return Circle("typed");
            }
            Ui.ClosePanel();
            var phone = Ui.PhoneView;
            phone.Raise(true);
            yield return Wait(0.6f);
            phone.GoHome();
            yield return Shot("phone", 0.6f);
            phone.OpenApp<ContactsApp>();
            yield return Shot("contacts", 0.6f);
            foreach (var mark in Day.Plan.variant.marks.Where(m => m.place == MarkPlace.Contacts))
            {
                Press(Root.Query(className: "list-row").ToList().FirstOrDefault(r => Shown(r) && Plain(r.Q<Label>(className: "list-row__subtitle")?.text) == mark.key));
                yield return Shot("contact", 0.6f);
                yield return Circle("contact");
                phone.Back();
                yield return Wait(0.3f);
            }
            phone.OpenApp<BankApp>();
            yield return Shot("bank", 0.6f);
            yield return Circle("bank");
            phone.OpenApp<ChatsApp>();
            yield return Shot("chats", 0.6f);
            foreach (var chat in Ui.Phone.chats.ToList())
            {
                var thread = phone.App<ChatsApp>().OpenThread(chat.id);
                if (thread == null)
                    continue;
                phone.Push(thread);
                yield return Shot("chat_" + chat.id, 0.6f);
                yield return Circle("chat_" + chat.id);
                phone.Back();
                yield return Wait(0.3f);
            }
            phone.ReturnToCall();
            yield return Wait(0.4f);
            phone.Raise(false);
            yield return Wait(0.5f);
        }

        IEnumerator LookUp(string what)
        {
            List<VisualElement> Chips() => Root.Query(className: "chip").ToList().Where(Shown).ToList();
            int count = Chips().Count;
            for (int i = 0; i < count && i < Chips().Count; i++)
            {
                Press(Chips()[i]);
                yield return Shot(what + i, 1.2f);
                yield return Circle(what + i);
            }
        }

        /// <summary>
        /// Circles whatever on the screen can be circled, by a click as the player does, so the notebook quotes it in the game's
        /// words. With a name, a picture of the rings; none of them may be cut off by the edge of its page.
        /// </summary>
        /// <param name="misread">On a video call: the robot picks the note that is wrong about the face.</param>
        IEnumerator Circle(string name = null, bool misread = false)
        {
            bool any = false;
            foreach (var item in Root.Query(className: "markable").ToList())
            {
                // The face of a video call waits on the lowered phone, where nobody can click it.
                if (!Shown(item) || item.ClassListContains("markable--on") || !Ui.PhoneView.IsUp && Ui.PhoneView.Root.Contains(item))
                    continue;
                Press(item.Q(className: "mark-handle") ?? item);
                any = true;
                yield return Wait(0.25f);
                // On a video call the slip asks what the robot sees there.
                var slip = Root.Q<SightCard>();
                if (slip == null)
                    continue;
                yield return Shot("sight_" + slip.Key, 0.5f);
                var notes = slip.Query<Button>(className: "sight__note").ToList();
                Press(notes[Day.Plan.Conversation.video.faked != (misread && slip.Key == "face") ? 1 : 0]);
                yield return Wait(0.5f);
            }
            if (!any)
                yield break;
            yield return Wait(0.5f);
            foreach (var ring in Root.Query<InkRing>().ToList().Where(Shown))
            {
                var page = ring.GetFirstAncestorOfType<ScrollView>()?.contentViewport;
                if (page == null || !ring.worldBound.Overlaps(page.worldBound))
                    continue;
                var ink = ring.LocalToWorld(ring.Inked);
                float cut = Mathf.Max(page.worldBound.xMin - ink.xMin, ink.xMax - page.worldBound.xMax);
                if (cut > 1f)
                    Report($"RING CUT {part}{name}: by {cut:0} | {PathOf(ring.parent)}");
            }
            if (name != null)
                yield return Shot("ringed_" + name, 0f);
        }

        IEnumerator AskEverything()
        {
            Ui.PhoneView.Raise(true);
            yield return Shot("hold", 0.9f);
            if (Ui.Transcript.OpenQuestions())
                yield return Shot("questions", 0.5f);
            for (int q = 0; Ui.Transcript.HasQuestions && q < 5; q++)
            {
                Ui.Transcript.PickQuestion(0);
                yield return Wait(0.6f);
                for (int i = 0; !Ui.Transcript.HasQuestions && Calls.OnHold && i < 190; i++)
                {
                    Calls.SkipLine();
                    yield return Wait(0.1f);
                }
            }
            yield return Shot("asked", 0.8f);
            // The phone's own red button asks the verdict's question.
            Press(First("call-btn--red"));
            yield return Shot("hangup_asked", 0.6f);
            if (First("verdict__back") == null)
                Report($"NO QUESTION {part}the phone's red button");
            Press(First("verdict__back"));
            yield return Wait(0.3f);
        }

        /// <summary>
        /// Circles the rest (the caller's answers, the face on a video call), stamps every claim right, and looks at the papers
        /// again. A mark no click could reach is a mistake in the case; a quick visit has not been to most places, and files them by hand.
        /// </summary>
        IEnumerator FillNotebook(bool quick)
        {
            // A quick visit looks at a caller's face too quickly.
            yield return Circle(misread: quick);
            var book = Ui.Notebook;
            var variant = Day.Plan.variant;
            var talk = variant.conversation;
            if (book.WritesOwn)
            {
                foreach (var claim in talk.claims)
                {
                    string line = talk.nodes.SelectMany(n => n.lines).FirstOrDefault(l => l.claim == claim.id)?.text;
                    book.TogglePin(line ?? claim.text, claim.id);
                }
                // The caller makes the same claim again when asked: the answer joins the line that is there.
                var again = talk.questions.SelectMany(q => q.answer).FirstOrDefault(l => !string.IsNullOrEmpty(l.claim));
                if (again != null && (!book.TogglePin(again.text, again.claim) || book.Entries.Count != talk.claims.Count))
                    Report($"NOT JOINED {part}{again.claim}: {again.text}");
            }
            foreach (var mark in variant.marks)
                if (!book.IsMarked(mark.id))
                {
                    if (!quick)
                        Report($"NOT CIRCLED {part}{mark.place}: {mark.key}");
                    book.Toggle(mark, mark.key.Substring(mark.key.IndexOf('|') + 1), NotebookView.PlaceName(mark.place));
                }
            yield return Shot("notebook_full", 1.6f);
            if (!quick)
            {
                // From its top, and in the middle of a long claim.
                var sheet = Root.Q<ScrollView>(className: "notebook__scroll");
                float to = sheet.contentContainer.layout.height - sheet.contentViewport.layout.height;
                sheet.scrollOffset = Vector2.zero;
                yield return Shot("notebook_top", 0.4f);
                if (to > 60f)
                {
                    sheet.scrollOffset = new Vector2(0f, to * 0.55f);
                    yield return Shot("notebook_middle", 0.4f);
                }
            }
            // Stamped with its own buttons, one claim after the other: the page leads on to the next one by itself.
            var claims = Root.Query(className: "nb-claim--entry").ToList();
            for (int i = 0; i < claims.Count; i++)
            {
                var claim = book.Entries[i].claim;
                var stamp = claim.truth ? Stamp.True : Stamp.False;
                // One claim is open at a time: a click on a folded one opens it.
                if (Claim(i).Q(className: "nb-claim__stamps") == null)
                {
                    if (i > 0 && !quick)
                        Report($"NOT LED ON {part}claim {i + 1} is folded");
                    Press(Claim(i));
                    yield return Wait(0.4f);
                }
                Press(Claim(i).Q<Button>(className: claim.truth ? "nb-stamp-btn--true" : "nb-stamp-btn--false"));
                if (book.StampOf(claim.id) != stamp)
                    Report($"NO STAMP {part}{claim.id}");
                if (quick || i + 1 == claims.Count)
                    continue;
                yield return Wait(1.6f);
                var page = Root.Q(className: "notebook__scroll").Q(className: "unity-scroll-view__content-viewport").worldBound;
                foreach (var strip in Root.Query(className: "nb-more").ToList().Where(Shown))
                    if (strip.ClassListContains("nb-more--up"))
                        page.yMin = strip.worldBound.yMax;
                    else
                        page.yMax = strip.worldBound.yMin;
                var stamps = Claim(i + 1).Q(className: "nb-claim__stamps");
                if (stamps == null)
                    continue;
                var next = stamps.worldBound;
                if (next.yMin < page.yMin || next.yMax > page.yMax + 1f)
                    Report($"NOT LED ON {part}claim {i + 2}: {next.yMin:0}-{next.yMax:0} on a page {page.yMin:0}-{page.yMax:0}");
            }
            yield return Shot("notebook", 0.9f);
            Ui.PhoneView.Raise(false);
            yield return Shot("notebook_room", 0.9f);
            if (!quick)
                yield return Shot("banner_folded", 9f);
            foreach (var panel in new[] { PanelId.Newspaper, PanelId.Calendar })
            {
                Ui.OpenPanel(panel);
                yield return Shot("marked_" + panel, 0.8f);
                Ui.ClosePanel();
                yield return Wait(0.3f);
            }
        }

        /// <summary>The notebook's claim with this number, from 0 (a stamp builds the page again).</summary>
        static VisualElement Claim(int i) => Root.Query(className: "nb-claim--entry").ToList()[i];

        // ---------------------------------------------------------------- Training

        /// <summary>The eight calls: flags some lines, answers every other ask with each reply, hangs up once and calls back once.</summary>
        IEnumerator Training()
        {
            SceneFlow.StartTraining();
            yield return null;
            yield return Until(() => TrainingDirector.Current != null, 20f, "Training");
            yield return Shot("start", 2.5f);
            var training = TrainingDirector.Current;
            training.Continue();
            int call = 0, line = 0;
            float until = Time.realtimeSinceStartup + 700f;
            while (!training.Finished && Time.realtimeSinceStartup < until)
            {
                if (Calls.IsRinging)
                {
                    yield return Shot($"call{call}_ringing", 0.8f);
                    Answer();
                    yield return Shot($"call{call}_line", 2.2f);
                }
                else if (training.InDebrief)
                {
                    yield return Shot($"call{call++}_debrief", 1.6f);
                    training.Continue();
                    yield return Wait(0.8f);
                }
                else if (training.Picking)
                {
                    yield return Shot($"call{call}_pick", 0.7f);
                    yield return Tap(Key.Digit2);
                    yield return Wait(0.5f);
                }
                else if (Calls.HasDecision && Ui.Transcript.HasDecision)
                {
                    yield return Shot($"call{call}_ask", 0.4f);
                    if (call == 2)
                        yield return Tap(Key.C);
                    else if (call == 5)
                        yield return Tap(Key.H);
                    else
                        yield return Tap(call % 2 == 0 ? Key.Digit1 : Key.Digit2);
                    yield return Wait(0.5f);
                }
                else
                {
                    if (Calls.CanSkip)
                    {
                        if (line++ % 3 == 0)
                            training.FlagCurrent();
                        Calls.SkipLine();
                    }
                    yield return Wait(0.12f);
                }
            }
            yield return Shot("results", 3f);
            yield return Save("Save results");
        }

        // ---------------------------------------------------------------- the Story

        /// <summary>As the title's row does: a chapter 2 played before this one must not carry over.</summary>
        static void StartChapterOne()
        {
            StoryDirector.ChapterNow = 1;
            SceneFlow.StartStory();
        }

        /// <summary>
        /// The chapter by its keys, following <see cref="StoryDirector.State"/>. Choices, answers and the numbers dialled
        /// go round from one to the next, so the two truths of the loan call lead through different scenes.
        /// </summary>
        IEnumerator Story(string loan, bool others)
        {
            StoryDirector.ForceLoanReal = loan.Length > 0 ? loan == "real" : (bool?)null;
            StartChapterOne();
            yield return null;
            yield return Until(() => StoryDirector.Current != null && StoryDirector.Current.State.Length > 0, 20f, "the Story");
            var story = StoryDirector.Current;
            var seen = new HashSet<string>();
            string last = "";
            float since = 0f, until = Time.realtimeSinceStartup + 900f;
            int choice = (loan == "scam" ? 1 : 0) + (others ? 1 : 0), says = 0, rung = 0;
            bool noted = false;
            while (story != null && Time.realtimeSinceStartup < until)
            {
                string state = story.State;
                if (state != last)
                {
                    last = state;
                    since = Time.realtimeSinceStartup;
                }
                float age = Time.realtimeSinceStartup - since;
                string kind = state.Split(':')[0], call = string.Join(":", state.Split(':').Take(2));
                bool first = !seen.Contains(state);
                float settle = kind == "say" ? 0f : kind == "beat" || kind == "message" ? 0.7f : state.StartsWith("recovery:dial") ? 2.6f : 1f;
                if (age < settle)
                {
                    yield return null;
                    continue;
                }
                if (kind == "say")
                {
                    if (says++ % 4 == 0)
                        yield return Shot($"say{says:000}", 1.2f);
                }
                else if (first && state != "end")
                {
                    seen.Add(state);
                    yield return Shot(state.Replace(':', '_'), 0.1f);
                }
                if (state == "end")
                {
                    yield return Shot("end", 1.2f);
                    yield return Save("Save results");
                    yield break;
                }
                if (!noted && kind == "say" && First("story-note--in") != null)
                {
                    noted = true;
                    yield return Tap(Key.Tab);
                    yield return Shot("note_beside_phone", 1f);
                    yield return Tap(Key.Tab);
                    yield return Wait(0.6f);
                }
                switch (kind)
                {
                    case "title":
                        yield return Tap(Key.Enter);
                        break;
                    case "choose":
                        yield return Tap(Key.Digit1 + choice++ % Mathf.Max(1, int.Parse(state.Split(':')[1])));
                        break;
                    case "call" when call == "call:ask":
                        yield return Tap(Key.Digit1 + choice++ % 2);
                        yield return Wait(0.8f);
                        break;
                    case "recovery" when call != "recovery:dial" && call != "recovery:ended":
                        // One call and on; with the other answers everybody in turn.
                        if (others ? rung < 6 : seen.Add(state + "+called"))
                            yield return Tap(Key.Digit1 + (others ? rung++ : choice++ % 3));
                        else
                            yield return Tap(Key.Enter);
                        yield return Wait(0.4f);
                        break;
                    case "beat":
                    case "rewind":
                        break;
                    default:
                        yield return Tap(Key.Space);
                        break;
                }
                yield return Wait(0.15f);
            }
            Report($"TIMEOUT {part} the end of the chapter (at {last})");
            yield return Shot("stuck", 0.2f);
        }

        // ---------------------------------------------------------------- pressing and waiting

        static void Answer() => (Ui.PhoneView.Top as IncomingCallView)?.Slider.Complete();

        /// <summary>Presses a key and lets go of it a few frames later.</summary>
        static IEnumerator Tap(Key key)
        {
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState(key));
            yield return null;
            yield return null;
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState());
            yield return null;
        }

        static VisualElement First(string className) => Root.Query(className: className).First();

        static void Press(VisualElement e)
        {
            if (e == null)
                return;
            using (var click = ClickEvent.GetPooled())
            {
                click.target = e;
                e.SendEvent(click);
            }
            if (e is Button button)
                using (var submit = NavigationSubmitEvent.GetPooled())
                {
                    submit.target = button;
                    button.SendEvent(submit);
                }
        }

        /// <summary>Presses a button that saves a file: it has to say that it has.</summary>
        IEnumerator Save(string button)
        {
            Press(Loc.T(button));
            yield return Shot("saved", 1f);
            bool said = false;
            Root.Query<TextElement>().ForEach(t => said |= t.text == Loc.T("Saved") && Shown(t));
            if (!said)
                Report($"NOT SAVED {part} {button}");
        }

        /// <summary>A label's words without the marks that keep its numbers on one line.</summary>
        static string Plain(string text) => LineBreaks.Plain(text);

        /// <summary>Presses the button that says this (a tab may have a count after its name).</summary>
        void Press(string text)
        {
            TextElement found = null;
            Root.Query<TextElement>().ForEach(t =>
            {
                if (found == null && Shown(t) && (Plain(t.text) == text || (t is Button || t.ClassListContains("files-tab")) && Plain(t.text).StartsWith(text)))
                    found = t;
            });
            if (found == null)
                Report($"NO BUTTON {part} {text}");
            else
                Press(found as Button ?? found.GetFirstAncestorOfType<Button>() ?? (VisualElement)found);
        }

        static IEnumerator Wait(float seconds)
        {
            float until = Now + seconds;
            while (Now < until)
                yield return null;
        }

        IEnumerator Until(Func<bool> come, float seconds, string what)
        {
            float until = Now + seconds;
            while (!come())
            {
                if (Now > until)
                {
                    Report($"TIMEOUT {part} {what}");
                    yield break;
                }
                yield return null;
            }
        }

        // ---------------------------------------------------------------- pictures and checks

        static readonly Vector3 MidRoom = new Vector3(0.1f, 1.5f, 0.55f);

        /// <summary>Where to stand to look straight at something that hangs on a wall.</summary>
        static Pose? InFrontOf(string thing, float distance)
        {
            var parts = GameObject.Find(thing)?.GetComponentsInChildren<Renderer>(true);
            if (parts == null || parts.Length == 0)
                return null;
            var box = parts[0].bounds;
            foreach (var part in parts)
                box.Encapsulate(part.bounds);
            var inwards = MidRoom - box.center;
            var off = box.extents.x < box.extents.z ? new Vector3(Mathf.Sign(inwards.x), 0f, 0f) : new Vector3(0f, 0f, Mathf.Sign(inwards.z));
            return new Pose(box.center + off * distance, Quaternion.LookRotation(-off));
        }

        /// <summary>
        /// Waits, then saves the room and the UI over it as the player sees them, and checks the texts.
        /// <paramref name="from"/> has the room seen from somewhere else.
        /// </summary>
        IEnumerator Shot(string name, float wait, Pose? from = null)
        {
            yield return Wait(wait);
            if (!monkey)
                AskForLetters();
            yield return null;
            yield return null;
            for (int i = 0; i < 90 && BannerMoves(); i++)
                yield return null;
            var room = new Texture2D(width, height, TextureFormat.RGBA32, false);
            var ui = new Texture2D(width, height, TextureFormat.RGBA32, false);
            var cam = Camera.main;
            if (cam != null)
            {
                var before = cam.targetTexture;
                var place = new Pose(cam.transform.position, cam.transform.rotation);
                if (from.HasValue)
                    cam.transform.SetPositionAndRotation(from.Value.position, from.Value.rotation);
                cam.targetTexture = roomPicture;
                cam.Render();
                cam.targetTexture = before;
                cam.transform.SetPositionAndRotation(place.position, place.rotation);
                Read(roomPicture, room);
            }
            Read(uiPicture, ui);
            var a = room.GetPixels32();
            var b = ui.GetPixels32();
            for (int i = 0; i < a.Length; i++)
            {
                // UI Toolkit writes premultiplied colour.
                float behind = cam != null ? 1f - b[i].a / 255f : 0f;
                a[i] = new Color32((byte)Mathf.Min(255, b[i].r + a[i].r * behind), (byte)Mathf.Min(255, b[i].g + a[i].g * behind),
                                   (byte)Mathf.Min(255, b[i].b + a[i].b * behind), 255);
            }
            room.SetPixels32(a);
            room.Apply();
            File.WriteAllBytes(Path.Combine(folder, $"{++shots:000}_{part}{name.Replace(' ', '_')}.jpg"), room.EncodeToJPG(88));
            Destroy(room);
            Destroy(ui);
            // The monkey's pictures catch things on their way in or out of the screen.
            if (!monkey)
            {
                CheckTexts(part + name);
                CheckLetters(part + name);
            }
            File.WriteAllText(Path.Combine(folder, "report.txt"), report.ToString());
        }

        static void Read(RenderTexture from, Texture2D into)
        {
            var before = RenderTexture.active;
            RenderTexture.active = from;
            into.ReadPixels(new Rect(0, 0, into.width, into.height), 0, 0);
            into.Apply();
            RenderTexture.active = before;
        }

        void Report(string line) => report.AppendLine(line);

        static string PathOf(VisualElement e)
        {
            var names = new List<string>();
            for (int i = 0; e != null && i < 3; e = e.parent, i++)
                names.Insert(0, e.GetClasses().FirstOrDefault(c => !c.StartsWith("unity-")) ?? e.GetType().Name);
            return string.Join("/", names);
        }

        static bool Shown(VisualElement e)
        {
            for (; e != null; e = e.parent)
                if (e.resolvedStyle.display == DisplayStyle.None || e.resolvedStyle.visibility == Visibility.Hidden || e.resolvedStyle.opacity < 0.05f)
                    return false;
            return true;
        }

        void CheckTexts(string at)
        {
            if (Root == null)
                return;
            var screen = Root.panel.visualTree.worldBound;
            var leaving = BannerMoves() ? Root.Q(className: "call-hud") : null;
            Root.Query<TextElement>().ForEach(t =>
            {
                if (string.IsNullOrWhiteSpace(t.text) || !Shown(t) || !t.worldBound.Overlaps(screen) || leaving != null && leaving.Contains(t) || NoteMoves(t))
                    return;
                string what = Trouble(t, screen);
                if (what == null)
                    return;
                string id = $"{PathOf(t)} \"{(t.text.Length > 70 ? t.text.Substring(0, 70) + "…" : t.text).Replace("\n", "\\n")}\"";
                if (reported.Add(what.Split(' ')[0] + id))
                    Report($"{at}: {what} | {id}");
            });
        }

        /// <summary>A text in one of the corner's notes that is sliding in or out.</summary>
        static bool NoteMoves(VisualElement e)
        {
            for (; e != null; e = e.parent)
                if (e.ClassListContains("toast"))
                    return !e.ClassListContains("toast--on") || Mathf.Abs(e.resolvedStyle.translate.x) > 1f;
            return false;
        }

        /// <summary>The caller's banner leaves the screen and comes back when it folds: a picture in between shows half of it.</summary>
        bool BannerMoves()
        {
            float y = Root?.Q(className: "call-hud")?.resolvedStyle.translate.y ?? 0f;
            return y < -1f && y > -179f;
        }

        /// <summary>What is wrong with a text as it is laid out now, or null.</summary>
        static string Trouble(TextElement t, Rect screen)
        {
            var room = t.contentRect;
            if (room.width < 1f || room.height < 1f)
                return "NO ROOM at all";
            bool wraps = t.resolvedStyle.whiteSpace == WhiteSpace.Normal;
            var needs = t.MeasureTextSize(t.text, wraps ? room.width + 0.5f : float.NaN, wraps ? VisualElement.MeasureMode.AtMost : VisualElement.MeasureMode.Undefined,
                                          float.NaN, VisualElement.MeasureMode.Undefined);
            if (needs.y > room.height + 3f)
                return $"CUT needs {needs.y:0} high, has {room.height:0}";
            if (needs.x > room.width + 3f)
                return $"CUT needs {needs.x:0} wide, has {room.width:0}";
            var font = t.resolvedStyle.unityFontDefinition.fontAsset;
            if (font != null)
                foreach (char c in Regex.Replace(t.text, "<[^>]+>", ""))
                    if (c > 32 && !font.HasCharacter(c, true, true))
                        return $"NO LETTER U+{(int)c:X4} in {font.name}";
            // What scrolls may well be out of sight.
            if (t.GetFirstAncestorOfType<ScrollView>() != null)
                return null;
            var box = t.worldBound;
            if (Out(box, screen) > 2f)
                return $"OFF the screen by {Out(box, screen):0}";
            // A key cap or a count hangs over the edge of its button on purpose, and a stamp lies across things.
            bool badge = t.resolvedStyle.position == Position.Absolute && t.resolvedStyle.backgroundColor.a > 0.05f;
            if (badge || t.resolvedStyle.rotate.angle.value != 0f)
                return null;
            for (var p = t.parent; p != null; p = p.parent)
            {
                var back = p.resolvedStyle.backgroundImage;
                if (p.resolvedStyle.backgroundColor.a < 0.05f && back.texture == null && back.sprite == null)
                    continue;
                return Out(box, p.worldBound) > 3f ? $"SPILLS out of {PathOf(p)} by {Out(box, p.worldBound):0}" : null;
            }
            return null;
        }

        static float Out(Rect inner, Rect outer) =>
            Mathf.Max(outer.xMin - inner.xMin, inner.xMax - outer.xMax, outer.yMin - inner.yMin, inner.yMax - outer.yMax);
    }
}
#endif
