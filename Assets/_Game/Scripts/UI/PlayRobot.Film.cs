#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.Gameplay;
using DontCallMe.Player;
using DontCallMe.Story;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UIElements;
using MouseButton = UnityEngine.InputSystem.LowLevel.MouseButton;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot in front of a camera: "film:day", "film:rain", "film:video", "film:training", "film:story", "film:night", "film:motel",
    /// "film:voice", "film:locker", "film:floor" and "film:title" play a scene the way a person does, with a mouse that moves, hovers,
    /// presses and drags, and film it with its sound (<see cref="RobotFilm"/>). Beside each film lies a list of what happens when, for whoever cuts it.
    /// "film:day:music" keeps the game's music, as loud as a new player has it; without it only voices and sounds are heard.
    /// </summary>
    public partial class PlayRobot
    {
        /// <summary>The pointer in the film's pixels, from the top left.</summary>
        Vector2 pointer;
        bool pressed;
        readonly StringBuilder log = new StringBuilder();

        /// <summary>The clock everything the robot waits for goes by: the wall's, or the film's while it rolls.</summary>
        static float Now => RobotFilm.Current != null ? RobotFilm.Current.Clock + filmBegan : Time.realtimeSinceStartup;
        static float filmBegan;

        IEnumerator Film(string scene, bool music)
        {
            GameSettings.Music = music ? 0.7f : 0f;
            switch (scene)
            {
                case "day": return FilmDay();
                case "rain": return FilmRain();
                case "video": return FilmVideo();
                case "training": return FilmTraining();
                case "story":
                case "morning":
                case "morning2":
                case "night_told":
                case "night_sensed":
                case "night_alone": return FilmStory(scene);
                case "motel": return FilmMotel();
                // Chapter 3: a voice on the telephone, then its face. Locker 17. Chapter 4: the lane, the call floor and the first card.
                case "voice": return FilmChapter(scene, 3, ThirdWays["trust"], "beat:1", "beat:2");
                case "locker": return FilmChapter(scene, 3, ThirdWays["trust"], "beat:4", "beat:5");
                case "floor": return FilmChapter(scene, 4, FourthWays["warm"], "beat:2", ":baek4");
                default: return FilmTitle();
            }
        }

        // ---------------------------------------------------------------- the camera and the mouse

        void Roll(string name)
        {
            if (Mouse.current == null)
                InputSystem.AddDevice<Mouse>();
            log.Clear();
            pointer = new Vector2(width * 0.5f, height * 0.6f);
            filmBegan = Time.realtimeSinceStartup;
            RobotFilm.Roll(Path.Combine(folder, name + ".mp4"), uiPicture, int.Parse(Argument("-robotFps", "30")), Argument("-robotFfmpeg", "ffmpeg"));
            RobotFilm.Current.Pointer = () => pointer;
            filmed = Calls;
            if (filmed != null)
            {
                filmed.LineShown += NoteLine;
                filmed.LineDone += NoteLineDone;
            }
        }

        CallDirector filmed;

        /// <summary>Every line of a call is in the list too, with the seconds its voice takes.</summary>
        void NoteLine(ConvLine line, VisualElement bubble, float seconds) => Note($"line {seconds:0.00} {line.speaker}: {line.text}");

        void NoteLineDone(ConvLine line) => Note($"said {line.text}");

        void Cut(string name)
        {
            if (filmed != null)
            {
                filmed.LineShown -= NoteLine;
                filmed.LineDone -= NoteLineDone;
            }
            File.WriteAllText(Path.Combine(folder, name + ".txt"), log.ToString());
            RobotFilm.Current.Cut();
        }

        /// <summary>Notes the moment in the film's list.</summary>
        void Note(string what) => log.AppendLine($"{RobotFilm.Current.Clock:0.00}\t{what}");

        /// <summary>Tells the game where the mouse is and whether its button is down.</summary>
        void MouseAt(Vector2 to)
        {
            var delta = to - pointer;
            pointer = to;
            var scale = new Vector2(Screen.width / (float)width, Screen.height / (float)height);
            // The way in points, as on a screen 1080 points tall.
            var way = PointerTravel.Reported(new Vector2(delta.x, -delta.y) * 1080f / height);
            var state = new MouseState { position = new Vector2(to.x * scale.x, Screen.height - to.y * scale.y), delta = way };
            InputSystem.QueueStateEvent(Mouse.current, pressed ? state.WithButton(MouseButton.Left) : state);
        }

        /// <summary>Panels ask where on them a point of the screen is: the film's picture is the whole screen.</summary>
        void PointAtPanels(PanelSettings panels) =>
            panels.SetScreenToPanelSpaceFunction(p => new Vector2(p.x / Screen.width * width, p.y / Screen.height * height));

        /// <summary>Where in the picture an element is.</summary>
        Vector2 At(VisualElement e, float x = 0.5f, float y = 0.5f)
        {
            var box = e.worldBound;
            var all = e.panel.visualTree.layout;
            return new Vector2((box.x + box.width * x) / all.width * width, (box.y + box.height * y) / all.height * height);
        }

        Vector2 At(Vector3 inTheRoom)
        {
            var v = Camera.main.WorldToViewportPoint(inTheRoom);
            return new Vector2(v.x * width, (1f - v.y) * height);
        }

        /// <summary>A hand's movement: slow, fast, slow, and a little off the straight line.</summary>
        IEnumerator MoveTo(Vector2 to, float seconds = -1f)
        {
            var from = pointer;
            float way = Vector2.Distance(from, to);
            if (seconds < 0f)
                seconds = Mathf.Clamp(0.28f + way / 2600f, 0.3f, 0.85f);
            var side = new Vector2(from.y - to.y, to.x - from.x) * 0.045f;
            float began = Now;
            for (float t = 0f; t < 1f;)
            {
                t = Mathf.Clamp01((Now - began) / seconds);
                float k = t * t * t * (t * (t * 6f - 15f) + 10f);
                MouseAt(Vector2.Lerp(from, to, k) + side * Mathf.Sin(k * Mathf.PI));
                yield return null;
            }
        }

        IEnumerator Click()
        {
            yield return Wait(0.08f);
            pressed = true;
            MouseAt(pointer);
            yield return Wait(0.1f);
            pressed = false;
            MouseAt(pointer);
            yield return null;
            yield return null;
        }

        IEnumerator Click(VisualElement e, float x = 0.5f, float y = 0.5f, float seconds = -1f)
        {
            if (e == null)
            {
                Report($"NOTHING TO CLICK {part}");
                yield break;
            }
            yield return MoveTo(At(e, x, y), seconds);
            yield return Click();
        }

        /// <summary>Clicks what opens a panel, in the room itself.</summary>
        IEnumerator Click(PanelId panel)
        {
            var thing = Interactable.All.FirstOrDefault(i => i.panel == panel);
            if (thing == null)
                yield break;
            yield return MoveTo(At(thing.WorldBounds.center));
            yield return Wait(0.25f);
            yield return Click();
            yield return Until(() => Ui.OpenPanelView != null, 6f, panel.ToString());
        }

        static VisualElement Button(string text) =>
            Root.Query<Button>().ToList().FirstOrDefault(b => Shown(b) && (Plain(b.text) == text || b.Query<TextElement>().ToList().Any(t => Plain(t.text) == text)));

        /// <summary>Circles the marks in sight, the nth ones only when a number is given.</summary>
        IEnumerator CircleFirst(int count = 1)
        {
            foreach (var item in Root.Query(className: "markable").ToList().Where(i => Shown(i) && !i.ClassListContains("markable--on")).Take(count))
            {
                yield return Click(item.Q(className: "mark-handle") ?? item, 0.4f, 0.55f);
                yield return Wait(0.9f);
            }
        }

        /// <summary>Lets the caller talk until <paramref name="until"/> comes true, choosing the first reply when asked.</summary>
        IEnumerator Listen(Func<bool> until, float most)
        {
            float end = Now + most;
            while (!until() && Now < end)
            {
                if (Calls != null && Calls.HasDecision && Ui.Transcript.HasDecision)
                {
                    Note("ask");
                    yield return Wait(1.1f);
                    yield return Click(Root.Query(className: "option").ToList().FirstOrDefault(Shown));
                    yield return Wait(0.5f);
                }
                yield return null;
            }
        }

        IEnumerator SlideToTalk()
        {
            var knob = Root.Query(className: "slide__knob").ToList().LastOrDefault(Shown);
            yield return MoveTo(At(knob));
            yield return Wait(0.15f);
            pressed = true;
            MouseAt(pointer);
            yield return Wait(0.12f);
            var slide = knob.parent;
            // Training picks up by itself, and the slide is gone.
            if (slide.panel != null)
                yield return MoveTo(At(slide, 0.97f), 0.55f);
            pressed = false;
            MouseAt(pointer);
            yield return Wait(0.2f);
        }

        // ---------------------------------------------------------------- the scenes

        IEnumerator FilmTitle()
        {
            yield return Home();
            Roll("title");
            yield return Wait(9f);
            Cut("title");
        }

        /// <summary>Opens the scam of a day, rolls the camera at the desk, lets the phone ring and answers it.</summary>
        IEnumerator Answer(int day, string film)
        {
            GameRun.ForceNextVariant("scam");
            SceneFlow.PlayDay(day);
            yield return null;
            yield return Until(() => Ui != null && Day != null && Day.Plan != null && Day.Plan.day.day == day, 20f, "the room");
            yield return Wait(3f);
            yield return Tap(Key.Space);
            yield return Wait(1.2f);
            Roll(film);
            Note("seated");
            yield return Until(() => Calls.IsRinging, 40f, "the ring");
            Note("ring");
            yield return Wait(2.2f);
            yield return SlideToTalk();
            Note("answered");
        }

        /// <summary>Day 1 from the ring to the next morning: the protected account, looked up, proved and turned down.</summary>
        IEnumerator FilmDay()
        {
            yield return Answer(1, "day");
            yield return Listen(() => Calls.OnHold, 90f);
            Note("hold");
            yield return Wait(2.6f);
            Note("case file");
            yield return Click(Button(Loc.T("Start investigating")));
            yield return Wait(2f);
            Note("standing");
            yield return Click(PanelId.Newspaper);
            Note("newspaper");
            yield return Wait(1f);
            yield return CircleFirst(2);
            Note("circled");
            yield return Tap(Key.Escape);
            yield return Wait(0.7f);
            yield return Click(PanelId.Computer);
            Note("computer");
            yield return Wait(0.7f);
            yield return Click(Root.Query(className: "chip").ToList().FirstOrDefault(Shown));
            Note("number");
            yield return Wait(1.6f);
            yield return CircleFirst();
            yield return Click(Root.Query(className: "check__tab").ToList().Last());
            yield return Wait(0.5f);
            yield return Click(Root.Query(className: "chip").ToList().FirstOrDefault(Shown));
            Note("account");
            yield return Wait(1.6f);
            yield return CircleFirst();
            yield return Tap(Key.Escape);
            yield return Wait(0.6f);
            Note("phone");
            yield return Tap(Key.Tab);
            yield return Wait(1f);
            // The caller holds the line beside the notebook while his claims are stamped.
            Note("stamps");
            for (int i = 0; i < 3; i++)
            {
                var stamp = Root.Query(className: "nb-stamp-btn--false").ToList().FirstOrDefault(b => Shown(b) && b.enabledInHierarchy && !b.ClassListContains("nb-stamp-btn--on"));
                if (stamp == null)
                    break;
                // After the first one the notebook leads on to the next claim by itself.
                if (i == 0)
                    stamp.GetFirstAncestorOfType<ScrollView>()?.ScrollTo(stamp.parent);
                yield return Wait(0.3f);
                yield return Click(stamp);
                yield return Wait(1.2f);
            }
            yield return Click(First("hold__ask"));
            yield return Wait(0.7f);
            yield return Click(Root.Query(className: "option--ask").ToList().Where(Shown).Skip(1).FirstOrDefault());
            Note("question");
            yield return Wait(1f);
            yield return Until(() => Calls.OnHold && Ui.Transcript.HasQuestions, 25f, "the answer");
            yield return Wait(0.8f);
            yield return Click(First("verdict-btn--red"));
            Note("verdict");
            yield return Wait(0.9f);
            yield return Click(First("verdict__go"));
            Note("hung up");
            yield return Until(() => UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == SceneFlow.End, 40f, "the next morning");
            Note("morning");
            yield return Until(() => Root.Query(className: "stamp--down").ToList().Count > 0, 20f, "the truth");
            Note("truth");
            yield return Until(() => Root.Query(className: "stamp--down").ToList().Count > 1, 20f, "the verdict's stamp");
            Note("right call");
            yield return Wait(11f);
            Cut("day");
        }

        /// <summary>Day 2, the rainy Wednesday: the landlord's son asks for the rent, and Jiwoo goes to the window while he holds.</summary>
        IEnumerator FilmRain()
        {
            yield return Answer(2, "rain");
            yield return Listen(() => Calls.OnHold, 90f);
            Note("hold");
            yield return Wait(1.6f);
            yield return Click(Button(Loc.T("Start investigating")));
            Note("standing");
            // Out of the picture's middle, and long enough for the note about the investigation to go.
            yield return MoveTo(new Vector2(width * 0.62f, height * 0.94f));
            yield return Wait(6f);
            Note("walk");
            var player = FindAnyObjectByType<FirstPersonController>();
            player.WalkToward(new Vector3(-1.93f, 1.5f, 0.85f));
            yield return null;
            yield return Until(() => !player.AutoWalking, 8f, "the window");
            // On her way she still looked down, as at the desk: up now, to the rain.
            var eyes = Camera.main.transform;
            player.TurnTo(eyes.position + Quaternion.Euler(0f, eyes.eulerAngles.y, 0f) * Vector3.forward * 2f);
            yield return Wait(0.7f);
            Note("window");
            yield return Wait(6f);
            Cut("rain");
        }

        /// <summary>Day 4: Yuna calls from Japan, with a face that may not be hers.</summary>
        IEnumerator FilmVideo()
        {
            yield return Answer(4, "video");
            yield return Listen(() => Calls.OnHold, 60f);
            Note("hold");
            yield return Wait(1.5f);
            yield return Click(Button(Loc.T("Start investigating")));
            yield return Wait(1.2f);
            yield return Tap(Key.Tab);
            yield return Wait(1f);
            // The first question asks for a slow wave in front of the face: a borrowed one stays on top of the hand.
            yield return Click(First("hold__ask"));
            yield return Wait(0.7f);
            yield return Click(Root.Query(className: "option--ask").ToList().FirstOrDefault(Shown));
            Note("wave");
            yield return Wait(1f);
            yield return Until(() => Calls.OnHold && Ui.Transcript.HasQuestions, 25f, "the answer");
            yield return Wait(1f);
            // What was that? The robot looks at the still and writes down what it sees.
            yield return Click(Root.Q(className: "video__still"));
            Note("sight");
            yield return Wait(1.5f);
            yield return Click(Root.Query<Button>(className: "sight__note").ToList().Skip(1).FirstOrDefault(), 0.4f);
            Note("seen");
            yield return Wait(2.5f);
            Cut("video");
        }

        /// <summary>Training's first call: red flags caught while they are said, the ask, the card after it.</summary>
        IEnumerator FilmTraining()
        {
            SceneFlow.StartTraining();
            yield return null;
            yield return Until(() => TrainingDirector.Current != null, 20f, "Training");
            yield return Wait(2f);
            Roll("training");
            Note("start card");
            yield return Wait(1f);
            var training = TrainingDirector.Current;
            training.Continue();
            yield return Until(() => Calls.IsRinging, 20f, "the ring");
            Note("ring");
            // Training answers by itself: eight calls in ten minutes.
            yield return Until(() => !Calls.IsRinging, 10f, "the answer");
            Note("answered");
            float end = Now + 60f;
            ConvLine flagged = null;
            void Heard(ConvLine line, VisualElement bubble, float seconds) => flagged = line.IsRedFlag ? line : flagged;
            Calls.LineShown += Heard;
            ConvLine done = null;
            while (!training.InDebrief && Now < end)
            {
                if (flagged != null && flagged != done)
                {
                    done = flagged;
                    yield return Wait(1.5f);
                    yield return Tap(Key.Space);
                    Note("flag");
                }
                if (Calls.HasDecision && Ui.Transcript.HasDecision)
                {
                    Note("ask");
                    yield return Wait(1.4f);
                    yield return Tap(Key.Digit2);
                    yield return Wait(0.5f);
                }
                yield return null;
            }
            Calls.LineShown -= Heard;
            Note("debrief");
            yield return Wait(6f);
            Cut("training");
        }

        /// <summary>Room 304 of chapter 2, from the lift to the boy at the door. The day before it is played quickly and not filmed.</summary>
        IEnumerator FilmMotel()
        {
            StoryPast.Force = "arinCame";
            StoryDirector.ForceLoanReal = false;
            StoryDirector.ChapterNow = 2;
            SceneFlow.StartStory();
            yield return null;
            yield return Until(() => StoryDirector.Current != null && StoryDirector.Current.State.Length > 0, 20f, "the Story");
            var story = StoryDirector.Current;
            // He tells Mom everything is fine, and answers the rest as the callers want it.
            var looks = new Dictionary<string, Queue<string>> { ["look:16"] = new Queue<string>(new[] { "window", "wait" }), ["look:17"] = new Queue<string>(new[] { "wall", "wait" }) };
            bool films = false;
            string last = "";
            float since = Now, end = Now + 900f;
            while (Now < end && story != null && story.State != "beat:5" && story.State != "end")
            {
                string state = story.State;
                var parts = state.Split(':');
                if (!films && state == "beat:4")
                {
                    films = true;
                    Roll("motel");
                }
                if (state != last)
                {
                    last = state;
                    since = Now;
                    if (films)
                        Note(parts.Length > 3 ? "choose:" + parts[3] : state);
                }
                string kind = parts[0];
                float settle = !films ? 0.4f : kind == "say" ? 2f : 1.4f;
                if (films && kind == "say" && VoicePlayer.IsSpeaking)
                    since = Now - settle + 0.6f;
                if (Now - since >= settle)
                {
                    since = Now;
                    if (kind == "title")
                        yield return Tap(Key.Enter);
                    else if (kind == "choose")
                        yield return Tap(parts.Length > 3 && parts[3] == "mom" ? Key.Digit2 : Key.Digit1);
                    else if (state.StartsWith("call:ask") && Ui.Transcript.HasQuestions)
                        yield return Tap(Key.Digit1);
                    else if (kind == "look")
                        story.Visit(looks.TryGetValue(state, out var q) && q.Count > 0 ? q.Dequeue() : parts[1] == "lift" ? "304" : parts[1] == "20" ? "door" : "wait");
                    else if (kind != "beat" && kind != "rewind")
                        yield return Tap(Key.Space);
                }
                yield return null;
            }
            Note("end");
            yield return Wait(1f);
            Cut("motel");
        }

        /// <summary>
        /// A piece of a later chapter at the pace of someone who reads, from one state to another (or to a choice, ":name"), played
        /// by one of the robot's ways. What comes before it goes quickly and is not filmed.
        /// </summary>
        IEnumerator FilmChapter(string scene, int chapter, (string past, string plan) way, string from, string to)
        {
            if (chapter == 3)
                StoryPast.ForceSecond = way.past;
            else
                StoryPast.ForceThird = way.past;
            StoryDirector.ChapterNow = chapter;
            var plan = way.plan.Split(' ').Select(p => p.Split('=')).ToDictionary(p => p[0], p => new Queue<string>(p[1].Split(',')));
            string Next(string key, string without) => plan.TryGetValue(key, out var q) && q.Count > 0 ? q.Dequeue() : without;
            SceneFlow.StartStory();
            yield return null;
            yield return Until(() => StoryDirector.Current != null && StoryDirector.Current.State.Length > 0, 20f, "the Story");
            var story = StoryDirector.Current;
            bool films = false;
            string last = "", answered = "", answer = "0";
            float since = Now, end = Now + 1500f;
            while (Now < end && story != null && story.State != "end")
            {
                string state = story.State;
                if (films && (state == to || state.EndsWith(to)))
                    break;
                if (!films && state == from)
                {
                    films = true;
                    Roll(scene);
                    end = Now + 480f;
                }
                if (state != last)
                {
                    last = state;
                    since = Now;
                    if (films)
                        Note(state);
                }
                var parts = state.Split(':');
                string kind = parts[0], id = parts.Length > 2 ? parts[2] : "";
                float settle = !films ? 0.4f : kind == "say" ? 2f : kind == "choose" ? 2.4f : 1.4f;
                // Whoever speaks is heard to the end, in the room and on the telephone.
                if (films && (kind == "say" || state.StartsWith("call:lines")) && VoicePlayer.IsSpeaking)
                    since = Now - settle + 0.6f;
                if (Now - since >= settle)
                {
                    since = Now;
                    if (kind == "title")
                    {
                        yield return Tap(Key.Enter);
                    }
                    else if (kind == "choose")
                    {
                        // A press that came too early is given again, not the plan's next one.
                        if (answered != state)
                        {
                            answered = state;
                            answer = Next(parts.Length > 3 ? parts[3] : "", "0");
                        }
                        yield return Tap(Key.Digit1 + int.Parse(answer));
                    }
                    else if (state.StartsWith("call:ask") && Ui.Transcript.HasQuestions)
                    {
                        yield return Tap(Key.Digit1 + int.Parse(Next(id, "0")));
                        yield return Wait(0.8f);
                    }
                    else if (kind == "look")
                    {
                        story.Visit(Next(state, parts[1] == "lane" ? "door" : parts[1] == "hall" ? "lockers" : "wait"));
                        yield return Wait(0.8f);
                    }
                    else if (kind != "beat" && kind != "rewind" && kind != "visit" && !(films && state.StartsWith("call:lines")))
                    {
                        yield return Tap(Key.Space);
                    }
                }
                yield return null;
            }
            if (!films)
            {
                Report($"TIMEOUT {part} the film's first moment (at {last})");
                yield break;
            }
            Note("end");
            yield return Wait(1f);
            Cut(scene);
        }

        /// <summary>
        /// The Story's whole chapter at the pace of someone who reads: the loan call is a scam and gets its money, the bank stops
        /// the money on the bus, and Arin hears about it. "night_…" is only the chapter's night: Arin was told and comes, she
        /// senses it and comes, or he is alone. "morning" is the kitchen and the plant, "morning2" chapter 2's kitchen.
        /// </summary>
        IEnumerator FilmStory(string scene)
        {
            StoryDirector.ForceLoanReal = false;
            bool night = scene.StartsWith("night");
            string stop = scene == "morning" ? "beat:2" : scene == "morning2" ? "beat:1" : "end";
            if (night)
                StoryDirector.ForceNight = scene == "night_alone" ? 70 : 20;
            if (scene == "morning2")
            {
                StoryPast.Force = "arinCame,lent";
                StoryDirector.ChapterNow = 2;
                SceneFlow.StartStory();
            }
            else
            {
                StartChapterOne();
            }
            yield return null;
            yield return Until(() => StoryDirector.Current != null && StoryDirector.Current.State.Length > 0, 20f, "the Story");
            var story = StoryDirector.Current;
            yield return Wait(1.5f);
            if (night)
            {
                yield return Tap(Key.Enter);
                yield return Until(() => story.State == "beat:5", 20f, "the night");
            }
            Roll(scene);
            string last = "";
            float since = Now, end = Now + 480f;
            int choice = night && scene != "night_told" ? 1 : 0;
            bool letter = false;
            // On the bus: the bank first, then Arin (their places in the contacts).
            var numbers = new Queue<Key>(new[] { Key.Digit1, Key.Digit4 });
            while (Now < end && story != null && story.State != stop)
            {
                string state = story.State;
                if (state != last)
                {
                    last = state;
                    since = Now;
                    Note(state);
                }
                if (letter != Shown(Root.Q(className: "story-letter")))
                {
                    letter = !letter;
                    since = Now;
                    if (letter)
                        Note("letter");
                }
                string kind = state.Split(':')[0];
                // The letter stays up until it can have been read.
                float settle = letter ? 5f : kind == "say" ? 2.2f : kind == "choose" ? 1.6f : 1.4f;
                // Somebody speaking in the room is heard to the end.
                if (kind == "say" && VoicePlayer.IsSpeaking)
                    since = Now - settle + 0.8f;
                if (Now - since >= settle)
                {
                    since = Now;
                    if (kind == "title")
                        yield return Tap(Key.Enter);
                    else if (kind == "choose")
                        yield return Tap(Key.Digit1 + choice++ % Mathf.Max(1, int.Parse(state.Split(':')[1])));
                    else if (state.StartsWith("call:ask"))
                        yield return Tap(Key.Digit1 + choice++ % 2);
                    else if (kind == "recovery" && !state.StartsWith("recovery:dial") && !state.StartsWith("recovery:ended"))
                        yield return Tap(numbers.Count > 0 ? numbers.Dequeue() : Key.Enter);
                    else if (kind != "beat" && kind != "rewind" && kind != "recovery" && !state.StartsWith("call:lines"))
                        yield return Tap(Key.Space);
                }
                yield return null;
            }
            Note("end");
            yield return Wait(3f);
            Cut(scene);
        }
    }
}
#endif
