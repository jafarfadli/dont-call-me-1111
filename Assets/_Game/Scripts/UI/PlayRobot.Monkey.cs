#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.Gameplay;
using DontCallMe.Story;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot as a child at the keyboard: "monkey:title", "monkey:2" (a day), "monkey:training", "monkey:story" and "monkey:story2" to "monkey:story6"
    /// (the later chapters) click, drag and press keys at random with a real mouse, wherever that leads. ":240" plays for that many seconds and ":240:7"
    /// with another throw of the dice (the same numbers do much the same things again). An error comes with the last things
    /// done before it, and a game in which nothing new shows for a minute is reported as stuck. Put a quick day after it in
    /// the plan to see that the game is still whole.
    /// </summary>
    public partial class PlayRobot
    {
        /// <summary>The game runs faster than the clock on the wall, so that a few minutes see whole days.</summary>
        const float MonkeySpeed = 2.5f;
        const float StuckAfter = 60f;

        // They would stop the robot itself, or do something to the screen it does not have.
        static readonly string[] HandsOff = { "Quit", "Full screen", "Window" };
        static readonly (Key key, int weight)[] Keys =
        {
            (Key.Space, 22), (Key.Tab, 11), (Key.Escape, 9), (Key.Enter, 9), (Key.N, 5), (Key.Digit1, 8), (Key.Digit2, 8), (Key.Digit3, 4),
            (Key.Digit4, 3), (Key.C, 3), (Key.H, 3), (Key.E, 4), (Key.W, 3), (Key.A, 2), (Key.S, 2), (Key.D, 2), (Key.Backspace, 1),
        };

        System.Random dice;
        bool monkey;
        readonly Queue<string> doings = new Queue<string>();

        IEnumerator Monkey(string where, float seconds, int seed)
        {
            dice = new System.Random(seed);
            if (Mouse.current == null)
                InputSystem.AddDevice<Mouse>();
            pointer = new Vector2(width * 0.5f, height * 0.6f);
            var language = Loc.Current;
            monkey = true;
            Begin(where);
            yield return Wait(2.5f);
            var log = new List<string>();
            var places = new Dictionary<string, int>();
            float began = Now, end = Now + seconds, changed = Now, pictured = Now, left = 0f;
            string last = "", place = "";
            while (Now < end)
            {
                yield return Fiddle();
                log.Add($"{Now - began:0.0}\t{doings.LastOrDefault()}");
                string at = Place();
                if (at != place)
                {
                    place = at;
                    places[at] = places.TryGetValue(at, out int times) ? times + 1 : 1;
                    log.Add($"{Now - began:0.0}\t-- {at}");
                }
                string now = Words();
                if (now != last)
                {
                    last = now;
                    changed = Now;
                }
                else if (Now - changed > StuckAfter)
                {
                    Report($"STUCK {part}{place}{Doings()}");
                    yield return Shot("stuck", 0.1f);
                    Begin(where);
                    yield return Wait(2.5f);
                    changed = Now;
                }
                // Out at the title: a look around there is enough, the title has a monkey of its own. So have the days: out of the
                // Story it does not stay in one of them.
                bool story = where.StartsWith("story"), away = where != "title" && place.StartsWith(SceneFlow.Home) || story && !place.StartsWith(SceneFlow.Story);
                left = away ? left == 0f ? Now : left : 0f;
                if (left > 0f && Now - left > (story ? 5f : 12f))
                {
                    left = 0f;
                    Begin(where);
                    yield return Wait(2.5f);
                }
                if (Now - pictured > 9f)
                {
                    yield return Shot(place.Replace(':', '_').Replace('/', '_'), 0f);
                    pictured = Now;
                }
            }
            File.WriteAllLines(Path.Combine(folder, $"{part.TrimEnd('_')}.txt"), log);
            Debug.Log($"[PlayRobot] {part}{doings.Count} last things, places: {string.Join(", ", places.OrderByDescending(p => p.Value).Select(p => $"{p.Key} x{p.Value}"))}");
            monkey = false;
            pressed = false;
            MouseAt(pointer);
            doings.Clear();
            Loc.Current = language;
            Time.timeScale = 1f;
        }

        void Begin(string where)
        {
            switch (where)
            {
                case "title":
                    SceneFlow.Load(SceneFlow.Home);
                    break;
                case "training":
                    SceneFlow.StartTraining();
                    break;
                case "story":
                    StartChapterOne();
                    break;
                case "story2":
                    // Another evening each time: chapter 1 as one of the ways has it.
                    var way = Ways.Values.ElementAt(dice.Next(Ways.Count));
                    StoryPast.Force = way.past.Length > 0 ? way.past : "played";
                    StoryDirector.ForceLoanReal = way.loanReal;
                    StoryDirector.ChapterNow = 2;
                    SceneFlow.StartStory();
                    break;
                case "story3":
                    StoryPast.ForceSecond = ThirdWays.Values.ElementAt(dice.Next(ThirdWays.Count)).past;
                    StoryDirector.ChapterNow = 3;
                    SceneFlow.StartStory();
                    break;
                case "story4":
                    StoryPast.ForceThird = FourthWays.Values.ElementAt(dice.Next(FourthWays.Count)).past;
                    StoryDirector.ChapterNow = 4;
                    SceneFlow.StartStory();
                    break;
                case "story5":
                    StoryPast.ForceFourth = FifthWays.Values.ElementAt(dice.Next(FifthWays.Count)).past;
                    StoryDirector.ChapterNow = 5;
                    SceneFlow.StartStory();
                    break;
                case "story6":
                    StoryPast.ForceFifth = SixthWays.Values.ElementAt(dice.Next(SixthWays.Count)).past;
                    StoryDirector.ChapterNow = 6;
                    SceneFlow.StartStory();
                    break;
                default:
                    SceneFlow.PlayDay(int.Parse(where));
                    break;
            }
        }

        /// <summary>Called every frame: the mouse needs a camera of the picture's shape, and a game that is not paused runs fast.</summary>
        void KeepMonkey()
        {
            if (monkey && Time.timeScale == 1f)
                Time.timeScale = MonkeySpeed;
        }

        /// <summary>Where the game is: the scene, and in it the moment of the day, the session or the chapter.</summary>
        static string Place()
        {
            string scene = SceneManager.GetActiveScene().name;
            string moment = StoryDirector.Current != null ? string.Join(":", StoryDirector.Current.State.Split(':').Take(2)) :
                            TrainingDirector.Current != null ? TrainingDirector.Current.State.Split(':')[0] :
                            Day != null ? Day.Current.ToString() : "";
            return $"{scene}/{moment}{(Ui != null && Ui.Paused ? "/paused" : "")}{(Ui != null && Ui.OpenPanelView != null ? "/panel" : "")}";
        }

        /// <summary>Everything written on the screen but the numbers, which change by themselves.</summary>
        static string Words()
        {
            var words = new List<string>();
            Root?.Query<TextElement>().ForEach(t =>
            {
                if (!string.IsNullOrEmpty(t.text) && Shown(t))
                    words.Add(new string(t.text.Where(c => !char.IsDigit(c)).ToArray()));
            });
            return SceneManager.GetActiveScene().name + string.Join("|", words);
        }

        string Doings() => doings.Count > 0 ? " after: " + string.Join(", ", doings) : "";

        void Did(string what)
        {
            doings.Enqueue(what);
            while (doings.Count > 12)
                doings.Dequeue();
        }

        /// <summary>One thing a hand could do.</summary>
        IEnumerator Fiddle()
        {
            int what = dice.Next(100);
            if (Ui != null && Ui.Paused && what < 30)
            {
                Did("Esc out of the pause");
                yield return Tap(Key.Escape);
            }
            else if (what < 45 && Calls != null && Calls.IsRinging && Root.Query(className: "slide__knob").ToList().Any(Shown))
            {
                Did("slide to answer");
                yield return SlideToTalk();
            }
            else if (what < 45)
            {
                var things = Things();
                if (things.Count == 0)
                    yield break;
                var thing = things[dice.Next(things.Count)];
                string says = Plain((thing as TextElement)?.text);
                if (string.IsNullOrEmpty(says))
                    says = Plain(thing.Query<TextElement>().ToList().FirstOrDefault(t => !string.IsNullOrEmpty(t.text))?.text) ?? "";
                // A button with only an icon says what it is in its tooltip.
                if (says == "")
                    says = thing.tooltip ?? "";
                if (HandsOff.Any(h => says.StartsWith(Loc.T(h))))
                    yield break;
                Did($"click {PathOf(thing)} \"{(says.Length > 40 ? says.Substring(0, 40) : says)}\"");
                yield return Hit(At(thing));
            }
            else if (what < 53)
            {
                var room = Interactable.All.Where(i => i.isActiveAndEnabled && Camera.main != null && Camera.main.WorldToViewportPoint(i.WorldBounds.center).z > 0f).ToList();
                if (room.Count == 0)
                    yield break;
                var thing = room[dice.Next(room.Count)];
                Did($"click in the room {thing.panel}");
                yield return Hit(At(thing.WorldBounds.center));
            }
            else if (what < 59)
            {
                var to = Somewhere();
                Did(FormattableString("click at", to));
                if (!Covered(to))
                    yield return Hit(to);
            }
            else if (what < 66)
            {
                var from = Somewhere();
                var to = Somewhere();
                Did(FormattableString("drag from", from) + FormattableString(" to", to));
                MouseAt(from);
                yield return null;
                pressed = true;
                MouseAt(from);
                yield return MoveTo(to, 0.15f);
                pressed = false;
                MouseAt(to);
                yield return null;
            }
            else
            {
                int roll = dice.Next(Keys.Sum(k => k.weight));
                var key = Keys.First(k => (roll -= k.weight) < 0).key;
                bool hold = key == Key.W || key == Key.A || key == Key.S || key == Key.D;
                // Tab can have taken the focus to Quit, and then Enter would press it.
                if ((key == Key.Enter || key == Key.Space) && KeepOff(Root?.panel?.focusController?.focusedElement as Button))
                    yield break;
                Did($"key {key}");
                InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState(key));
                yield return null;
                yield return null;
                if (hold)
                    yield return Wait(0.1f + (float)dice.NextDouble() * 0.5f);
                InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState());
                yield return null;
            }
            // Now and then the hand rests, and the caller gets to say something.
            if (dice.Next(12) == 0)
                yield return Wait((float)dice.NextDouble() * 1.5f);
        }

        IEnumerator Hit(Vector2 at)
        {
            MouseAt(at);
            yield return null;
            pressed = true;
            MouseAt(at);
            yield return null;
            yield return null;
            pressed = false;
            MouseAt(at);
            yield return null;
        }

        Vector2 Somewhere() => new Vector2((float)dice.NextDouble() * width, (float)dice.NextDouble() * height);

        static string FormattableString(string what, Vector2 at) => string.Format(CultureInfo.InvariantCulture, "{0} {1:0},{2:0}", what, at.x, at.y);

        /// <summary>A button to keep off lies under this point.</summary>
        bool Covered(Vector2 at)
        {
            var panel = Root?.panel;
            if (panel == null)
                return false;
            var all = panel.visualTree.layout;
            var hit = panel.Pick(new Vector2(at.x / width * all.width, at.y / height * all.height));
            return KeepOff(hit as Button ?? hit?.GetFirstAncestorOfType<Button>());
        }

        /// <summary>It is one of the buttons that would stop the robot itself.</summary>
        static bool KeepOff(Button button) =>
            button != null && button.Query<TextElement>().ToList().Append(button).Select(t => Plain(t.text ?? "")).Append(button.tooltip ?? "")
                .Any(says => HandsOff.Any(h => says.StartsWith(Loc.T(h))));

        /// <summary>What the mouse can reach: every button that works, and now and then any written word, when nothing lies over it.</summary>
        List<VisualElement> Things()
        {
            bool words = dice.Next(4) == 0;
            var screen = Root.panel.visualTree.layout;
            return Root.Query<VisualElement>().ToList().Where(e =>
            {
                if (!(e is Button || e.ClassListContains("chip") || e.ClassListContains("list-row") || e.ClassListContains("mark-handle") || words && e is TextElement))
                    return false;
                var at = e.worldBound.center;
                if (!e.enabledInHierarchy || !screen.Contains(at) || !Shown(e))
                    return false;
                var hit = e.panel.Pick(at);
                return hit != null && (hit == e || e.Contains(hit) || hit.Contains(e));
            }).ToList();
        }
    }
}
#endif
