using System;
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.Player;
using DontCallMe.UI;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace DontCallMe.Story
{
    /// <summary>
    /// The Story: Doyun's Friday, in chapters. A chapter is a script over a few verbs (go to a beat, say a line, offer a
    /// choice, take a call, run the recovery stage); the verbs are here, the scripts in StoryDirector.Chapter1.cs
    /// ("Payday"), StoryDirector.Chapter2.cs ("Stay on the line"), StoryDirector.Chapter3.cs ("Hyung, it's me") and
    /// StoryDirector.Chapter4.cs ("The other side"). Chapter 1's results file goes to Tools/Playtest/january.py.
    /// </summary>
    public partial class StoryDirector : MonoBehaviour
    {
        const float DeadlineSeconds = 150f;
        const float DeadlineFrom = 16 * 60 + 50, DeadlineAt = 17 * 60;
        const string LoanKey = "DCM.StoryLoan";
        /// <summary>How close the eyes look at the phone on the quilt, in degrees from top to bottom.</summary>
        public const float QuiltFov = 25f;

        [SerializeField] UIManager ui;
        [SerializeField] CallDirector director;
        [SerializeField] StoryStage stage;
        [SerializeField] MusicPlayer music;
        [SerializeField] AudioClip morningLoop;
        [SerializeField] AudioClip dayLoop;
        [SerializeField] AudioClip calmLoop;
        [SerializeField] AudioClip tenseLoop;

        /// <summary>The chapter being played (the pause menu and the tools read it); null outside the Story scene.</summary>
        public static StoryDirector Current { get; private set; }

        /// <summary>The chapter the scene plays: the start card offers it, and changes it.</summary>
        public static int ChapterNow { get; set; } = 1;
        public const int Chapters = 6;

        /// <summary>Tests: which loan call the next chapter gets. Null: the next of <see cref="LoanTurns"/>.</summary>
        public static bool? ForceLoanReal { get; set; }

        /// <summary>Tests: the next chapter begins at 23:40, after a day that left this much chaos. Null: from the morning.</summary>
        public static int? ForceNight { get; set; }

        /// <summary>
        /// What the chapter is doing, for tools and tests: "title", "beat:3", "say",
        /// "choose:2:1", "message:arin", "take:envelope", "call:ringing:ryu", "call:lines:ryu", "call:ask:ryu",
        /// "call:ended:ryu:come", "choose:2:14:cha" (some choices have a name), "look:304", "recovery:money", "recovery:dial:bank", "recovery:ended:money", "rewind", "end".
        /// In a browser it is also window.dcmStory.
        /// </summary>
        public string State { get; private set; } = "";

        StoryBar bar;
        StoryBox box;
        VisualElement note;
        BankApp bank;
        ChatsApp chats;

        // The run: what the results file holds.
        int chaos = 20;
        long scammed;
        bool frozen;
        float startedAt;
        int asked;
        // What the evening's words come back to; not in the results.
        bool talkTonight, siwooRan;
        readonly Dictionary<string, object> flags = new Dictionary<string, object>();
        readonly List<object> choices = new List<object>();
        readonly List<object> log = new List<object>();

        // The words on screen.
        bool boxWanted;
        bool pressed;
        bool pressOnRoom;
        bool lockedBefore;
        int choice = -1;
        StoryActor speaking;
        /// <summary>The phone on the quilt, while the night's messages come in.</summary>
        NightPhone quilt;
        ConvEnding ended;
        /// <summary>The caller's lines heard to the end in this call: Doyun's thoughts after it use only those.</summary>
        int heard;

#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void DCM_SetStory(string state, string results);
#endif

        static string L(string en, string ko) => StoryContent.L(en, ko);

        void Report(string state, string results = "")
        {
            State = state;
#if UNITY_WEBGL && !UNITY_EDITOR
            DCM_SetStory(state, results);
#endif
        }

        void Awake() => Current = this;

        void OnDestroy()
        {
            if (Current == this)
                Current = null;
            Clipboard.History.Clear();
            if (director == null)
                return;
            director.ConversationEnded -= OnCallEnded;
            director.Asked -= OnAsked;
            director.LineDone -= OnLineDone;
        }

        void Start()
        {
            bank = ui.PhoneView.App<BankApp>();
            chats = ui.PhoneView.App<ChatsApp>();
            PlaytestLog.NoDay();
            // What was copied in Jiwoo's days means nothing on Doyun's phone, nor the other way round (OnDestroy).
            Clipboard.History.Clear();
            director.showEndingCard = false;
            director.hangUpAnyTime = true;
            director.ConversationEnded += OnCallEnded;
            director.Asked += OnAsked;
            director.LineDone += OnLineDone;
            ui.Transcript.PlayerPortrait = "pt_st_doyun";
            ui.PhoneView.Root.AddToClassList("phone--doyun");
            ui.Hud.SetHints("Space  next", "Drag  look", "Tab  phone");
            ui.Hud.SetClock(false, true);
            ui.Hud.Toasts.AddToClassList("toasts--story");
            GameClock.DayLabel = L("Fri 4 Dec", "12월 4일 금");
            ui.Hud.SetDayLabel(GameClock.DayLabel);
            GameClock.Set(GameClock.Parse("06:40"));
            GameClock.Running = false;

            bar = new StoryBar();
            ui.Hud.Root.Add(bar.Root);
            Prepare(ChapterNow);
            box = new StoryBox();
            ui.Hud.Root.Add(box.Root);
            // A click on the paper goes on, like a click on the room.
            box.Root.RegisterCallback<ClickEvent>(e =>
            {
                if (!box.HasChoices)
                    pressed = true;
            });
            ShowMoney();
            bar.SetChaos(chaos, false);
            bar.SetBeat(0);
            stage.View.Blocked = () => ui.InputLocked || ui.IsPointerOverUI();
            stage.Go(StoryPlace.Home);
            stage.View.Cut(stage.Mark("eye_morning"), stage.Mark("table"));
            StartCoroutine(Run());
        }

        /// <summary>The path along the top and the voices are this chapter's.</summary>
        void Prepare(int chapter)
        {
            ChapterNow = chapter;
            if (chapter != 6)
                ForceChair = null;
            bar.SetBeats(chapter switch { 2 => StoryContent.Beats2(null), 3 => StoryContent.Beats3(null), 4 => StoryContent.Beats4(false), 5 => StoryContent.Beats5(null), 6 => StoryContent.Beats6(false), _ => StoryContent.Beats });
            bar.SetBeat(0);
            VoicePacks.Want(chapter switch { 2 => StoryContent.Calls2(), 3 => StoryContent.Calls3(), 4 => StoryContent.Calls4(), 5 => StoryContent.Calls5(), 6 => StoryContent.Calls6(), _ => StoryContent.Calls() });
            foreach (string who in chapter switch { 2 => StoryContent.RoomVoices2, 3 => StoryContent.RoomVoices3, 4 => StoryContent.RoomVoices4, 5 => StoryContent.RoomVoices5, 6 => StoryContent.RoomVoices6, _ => StoryContent.RoomVoices })
                VoicePacks.Also(StoryContent.V(who));
        }

        IEnumerator Run()
        {
            Report("title");
            bool start = false;
            var card = new StoryStartCard(ChapterNow, chapter => StoryPast.Of(chapter) != null, Prepare, () => start = true, ToMenu);
            ui.ShowCard(card.Root);
            music.Play(morningLoop, null, 2f);
            Sfx.Ambience(Bed(StoryPlace.Home));
            while (!start && (leaving || ui.Paused || !(Key(k => k.enterKey) || Key(k => k.spaceKey))))
                yield return null;
            ui.CloseCard(card.Root);
            startedAt = Time.realtimeSinceStartup;
            runName = PlaytestLog.TimeName();
            if (ChapterNow == 2)
            {
                yield return StayOnTheLine();
                yield break;
            }
            if (ChapterNow == 3)
            {
                yield return HyungItsMe();
                yield break;
            }
            if (ChapterNow == 4)
            {
                yield return TheOtherSide();
                yield break;
            }
            if (ChapterNow == 5)
            {
                yield return SourceSeven();
                yield break;
            }
            if (ChapterNow == 6)
            {
                yield return TheTeacher();
                yield break;
            }
            bool real = LoanIsReal();
            flags["loanReal"] = real;
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} loan {(real ? "real" : "scam")}");
            if (ForceNight is int left)
            {
                ForceNight = null;
                Chaos(left - chaos, "a test");
                yield return Night();
                yield break;
            }
            yield return Payday();
        }

        /// <summary>The chapter again from the start with the same loan call (a new language, picked while paused).</summary>
        public static void Restart()
        {
            if (Current != null && ChapterNow == 1 && Current.flags.TryGetValue("loanReal", out var real))
                keepLoan = (bool)real;
            SceneFlow.StartStory();
        }

        static bool? keepLoan;

        /// <summary>
        /// Whether the loan call is the bank, chapter after chapter. Not simply every other one: in the January
        /// test every other tester plays Training first, and then one order would always meet the scammer.
        /// </summary>
        static readonly bool[] LoanTurns = { true, false, false, true };

        /// <summary>
        /// The loan call is the bank or a scammer, by <see cref="LoanTurns"/> from a random place. Only a finished
        /// chapter counts as a turn (<see cref="TakeLoanTurn"/>), so the two stay balanced when someone stops halfway.
        /// </summary>
        static bool LoanIsReal()
        {
            bool? forced = ForceLoanReal ?? keepLoan;
            keepLoan = null;
            string url = Application.absoluteURL ?? "";
            if (url.Contains("loan=real"))
                forced = true;
            else if (url.Contains("loan=scam"))
                forced = false;
            if (forced.HasValue)
                return forced.Value;
            int turn = PlayerPrefs.GetInt(LoanKey, 0);
            if (turn < 1 || turn > LoanTurns.Length)
            {
                turn = UnityEngine.Random.Range(1, LoanTurns.Length + 1);
                PlayerPrefs.SetInt(LoanKey, turn);
            }
            return LoanTurns[turn - 1];
        }

        /// <summary>A chapter ended: the next one gets the next turn, unless a test had forced the other loan call.</summary>
        static void TakeLoanTurn(bool real)
        {
            int turn = PlayerPrefs.GetInt(LoanKey, 0);
            if (turn >= 1 && turn <= LoanTurns.Length && LoanTurns[turn - 1] == real)
                PlayerPrefs.SetInt(LoanKey, turn % LoanTurns.Length + 1);
            Saves.Write();
        }

        // ================================================================ the verbs

        // ---------------------------------------------------------------- places and people

        /// <summary>A black card with the hour and the place; the scene changes behind it.</summary>
        IEnumerator Beat(int index, StoryPlace place, string eye, string target, Action also = null)
        {
            boxWanted = false;
            box.SetVisible(false);
            speaking = null;
            ui.PhoneView.Raise(false);
            Sfx.StopAmbience();
            var (time, label) = bar.Beats[index];
            var card = new StoryBeatCard(time, label);
            ui.AddOverlay(card.Root);
            ui.HideHints = true;
            yield return null;
            yield return null;
            card.SetShown(true);
            yield return new WaitForSeconds(0.5f);
            Clock(time);
            bar.DropNote();
            bar.SetBeat(index);
            stage.Go(place);
            stage.View.Cut(stage.Mark(eye), stage.Mark(target));
            also?.Invoke();
            Report($"beat:{index}");
            Log("beat", $"{time} {label}");
            yield return new WaitForSeconds(1.1f);
            // The last place's bed has faded out under the card by now.
            Sfx.Ambience(Bed(place));
            card.SetShown(false);
            yield return new WaitForSeconds(0.45f);
            card.Root.RemoveFromHierarchy();
            ui.HideHints = false;
        }

        /// <summary>What a place sounds like under everything else.</summary>
        static string Bed(StoryPlace place) => place switch
        {
            StoryPlace.Plant or StoryPlace.PlantLate => Sfx.PlantFloor,
            StoryPlace.Break or StoryPlace.BreakNight or StoryPlace.BreakDark => Sfx.PlantWall,
            StoryPlace.Bus or StoryPlace.BusMorning or StoryPlace.BusDusk => Sfx.BusRide,
            StoryPlace.Motel or StoryPlace.MotelDusk or StoryPlace.MotelNight => Sfx.MotelHum,
            StoryPlace.Hospital => Sfx.HospitalHum,
            StoryPlace.Car or StoryPlace.CarNight => Sfx.CarRide,
            StoryPlace.Station => Sfx.StationHall,
            StoryPlace.Floor => Sfx.CallFloor,
            StoryPlace.Centre => Sfx.LampRoom,
            StoryPlace.Pasta => Sfx.Tables,
            StoryPlace.Street or StoryPlace.StreetNight => Sfx.LaneAir,
            _ => Sfx.RoomTone,
        };

        /// <summary>Somebody walks in from that side, heard and seen, and he turns to them. Nobody is just there all of a sudden.</summary>
        void Enter(string who, string mark, string from)
        {
            var actor = stage.Actor(who);
            var feet = stage.Mark(mark);
            // No farther than is needed to come in from outside the picture.
            actor.Appear(feet, comingFrom: feet + Vector3.ClampMagnitude(stage.Mark(from) - feet, 1.8f));
            actor.Footfall = 0.8f;
            stage.View.See(actor.Face, 0.9f, StoryCamera.PersonFov);
        }

        /// <summary>06:40: Mom is at the stove, with her back to him, from the first moment.</summary>
        void MomAtTheStove()
        {
            PutMomAtTheStove();
            Sfx.Distant(Sfx.Kitchen, 1f, 2f);
        }

        void PutMomAtTheStove()
        {
            var mom = stage.Actor("mom");
            mom.Appear(stage.Mark("mom"), true, watching: stage.Mark("stove"));
            mom.Busy = true;
        }

        /// <summary>Feet behind the door of the brothers' room; Doyun turns round, the door runs open, and Siwoo comes out.</summary>
        IEnumerator SiwooComesOut()
        {
            boxWanted = false;
            var siwoo = stage.Actor("siwoo");
            Vector3 there = stage.Mark("siwoo"), eye = stage.Mark("eye_room");
            Sfx.Play(Sfx.Footstep, 0.5f);
            yield return new WaitForSeconds(0.3f);
            Sfx.Play(Sfx.Footstep, 0.6f);
            stage.View.Move(eye, StoryCamera.Below(there + (siwoo.Face - siwoo.transform.position), eye), 1.25f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(0.65f);
            // He is right behind it: his hand pushes it.
            siwoo.Appear(stage.Mark("siwoo_from"), true);
            Sfx.Play(Sfx.SlideDoor);
            stage.OpenSlide();
            yield return new WaitForSeconds(0.8f);
            siwoo.WalkTo(there, 0.8f);
            siwoo.Footfall = 0.8f;
            yield return new WaitForSeconds(0.55f);
        }

        /// <summary>Mom puts down what she has in her hands and turns round to him.</summary>
        IEnumerator MomTurnsRound()
        {
            boxWanted = false;
            var mom = stage.Actor("mom");
            stage.View.See(mom.Face, 1.2f, StoryCamera.PersonFov);
            Sfx.Distant(Sfx.Kitchen, 0f, 1.2f);
            yield return new WaitForSeconds(0.6f);
            mom.Busy = false;
            mom.Watch(null);
            yield return new WaitForSeconds(0.75f);
        }

        void Leave(string who) => stage.Actor(who)?.Leave();

        void Clock(string hhmm) => GameClock.Set(GameClock.Parse(hhmm));

        // ---------------------------------------------------------------- words

        /// <summary>One line in the box, heard if it is said aloud and the voice bank has it; goes on at the player's press.</summary>
        /// <param name="who">A person's key, "think" (Doyun, to himself), "tv", or null for what just happens.</param>
        /// <param name="body">The model that says it, when it is not the one named after them (Arin in the door).</param>
        IEnumerator Say(string who, string line, bool message = false, string body = null)
        {
            Report(message ? State : "say");
            bool think = who == "think", plain = who == null || who == "tv";
            string person = think ? "doyun" : who;
            string name = person == null ? null : StoryContent.Name(person);
            if (message)
                name += $" ({L("message", "메시지")})";
            else if (think)
                name += $" ({L("thinking", "속마음")})";
            var sound = message || think || who == null ? null : VoiceBank.Lookup(StoryContent.V(who), line);
            pressed = false;
            while (VoicePacks.WaitFor(sound) && !pressed)
                yield return null;
            float voice = VoicePlayer.Play(sound);
            var shape = voice > 0f ? VoicePlayer.Shape : null;
            box.Say(name, person == null ? null : StoryContent.Portrait(person) ?? (who == "tv" ? null : "pt_unknown"), line, think ? "think" : plain ? "narration" : null,
                    shape != null ? shape.Follow(line) : StoryBox.ReadingPace(line));
            boxWanted = true;
            var actor = message || think ? null : stage.Actor(body ?? who);
            if (actor != null && actor.Here)
            {
                speaking = actor;
                actor.Talk(true, shape);
                if (!stage.View.Moving)
                    TurnTo(actor);
            }
            // A press brings the rest of the text, the next one goes on.
            pressed = false;
            while (true)
            {
                voice -= Time.deltaTime;
                if (speaking != null)
                    speaking.Resting = box.Resting;
                if (!box.Typing)
                {
                    box.SetMore(true);
                    if (voice <= 0f)
                        Hush();
                }
                if (pressed)
                {
                    pressed = false;
                    if (!box.Typing)
                        break;
                    box.Finish();
                }
                yield return null;
            }
            VoicePlayer.Stop();
            Hush();
            Sfx.Play(Sfx.Hover, 0.6f);
        }

        /// <summary>Whoever spoke has said it.</summary>
        void Hush()
        {
            if (speaking != null)
                speaking.Talk(false);
            speaking = null;
        }

        /// <summary>Turns to whoever speaks when the player has looked away, or someone else spoke before.</summary>
        void TurnTo(StoryActor actor)
        {
            var cam = stage.View.Camera;
            var p = cam.WorldToViewportPoint(actor.Face);
            if (p.z < 0f || p.x < 0.34f || p.x > 0.66f || p.y < 0.45f || p.y > 0.9f)
                stage.View.See(actor.Face, 0.8f);
        }

        /// <summary>One of the answers the player is offered.</summary>
        readonly struct Answer
        {
            public readonly string text;
            public readonly int chaos;
            /// <summary>He can only say it because he has lived this day before: it carries a small watch.</summary>
            public readonly bool remembers;

            public Answer(string text, int chaos = 0, bool remembers = false)
            {
                this.text = text;
                this.chaos = chaos;
                this.remembers = remembers;
            }

            public static implicit operator Answer((string text, int chaos) a) => new Answer(a.text, a.chaos);
        }

        /// <summary>Offers the options (a click or keys 1 to 6) under the line on screen; the pick is in <see cref="choice"/>.</summary>
        IEnumerator Choose(params Answer[] options) => ChooseNamed(null, options);

        /// <param name="id">What <see cref="State"/> calls this choice, for tests that want a certain answer.</param>
        IEnumerator ChooseNamed(string id, params Answer[] options)
        {
            Report($"choose:{options.Length}:{++asked}" + (id != null ? ":" + id : ""));
            choice = -1;
            box.Ask(options.Length, i => options[i].text, i => options[i].remembers, i => choice = i);
            boxWanted = true;
            while (choice < 0)
            {
                int key = Digit();
                if (key >= 0 && key < options.Length && Free)
                    choice = key;
                yield return null;
            }
            box.ClearChoices();
            Sfx.Play(options[choice].remembers ? Sfx.Tick : Sfx.Pen, options[choice].remembers ? 1f : 0.6f);
            var picked = options[choice];
            Picked(picked.text);
            if (picked.chaos != 0)
                Chaos(picked.chaos, picked.text);
        }

        void Picked(string text)
        {
            choices.Add($"{GameClock.Now} {text}");
            Log("choose", text);
        }

        /// <summary>Something in the room to pick up: outlined until it is clicked (Space takes it too).</summary>
        IEnumerator Take(string propName, string prompt, string id)
        {
            var t = stage.Find(propName);
            var prop = t != null ? t.GetComponent<StoryProp>() : null;
            if (prop == null)
                yield break;
            Report("take:" + id);
            boxWanted = false;
            prop.Offer(true);
            pressed = false;
            while (true)
            {
                bool over = false;
                if (Free)
                {
                    var at = Pointing.Position;
                    bool room = Pointing.Here && !ui.IsPointerOverUI();
                    bool onThing = room && prop.Under(stage.View.Camera.ScreenPointToRay(at));
                    // The words beside the thing take it too: a thing on the floor is small under a finger.
                    over = onThing || room && ui.IsOnPrompt(at);
                    if (onThing)
                        ui.ShowPrompt(prompt, at);
                    else
                        ShowPromptAt(prompt, t.position);
                }
                else
                {
                    ui.HidePrompt();
                }
                prop.Wash(true, over);
                // A click elsewhere is only a look around.
                if (pressed && (over || pressedByKey))
                    break;
                pressed = false;
                yield return null;
            }
            pressed = false;
            ui.HidePrompt();
            prop.Offer(false);
            prop.gameObject.SetActive(false);
            Sfx.Play(Sfx.Paper);
        }

        /// <summary>The prompt beside the thing itself while the cursor is elsewhere.</summary>
        void ShowPromptAt(string prompt, Vector3 world)
        {
            var p = stage.View.Camera.WorldToScreenPoint(world);
            if (p.z > 0f)
                ui.ShowPrompt(prompt, p);
            else
                ui.HidePrompt();
        }

        IEnumerator Letter(string text)
        {
            Report("say");
            var letter = new StoryLetter(text);
            letter.Root.RegisterCallback<ClickEvent>(e => pressed = true);
            ui.AddOverlay(letter.Root);
            ui.HideHints = true;
            yield return new WaitForSeconds(0.5f);
            pressed = false;
            while (!pressed)
                yield return null;
            pressed = false;
            letter.Root.RemoveFromHierarchy();
            ui.HideHints = false;
            Sfx.Play(Sfx.Paper, 0.7f);
        }

        /// <summary>A yellow note at the left edge (null takes it away).</summary>
        void ShowNote(string text)
        {
            note?.RemoveFromHierarchy();
            note = null;
            if (text == null)
                return;
            note = UIKit.Div("story-note");
            note.Add(UIKit.Balanced(UIKit.Text(text, "story-note__text")));
            note.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            note.pickingMode = PickingMode.Ignore;
            ui.AddOverlay(note);
        }

        // ---------------------------------------------------------------- the phone

        /// <summary>A chat message comes in.</summary>
        /// <param name="read">The phone is in his hand: the message is read out in the box instead of a note in the corner.</param>
        IEnumerator Message(string thread, string body, string time, bool read = false)
        {
            // One that came in while he worked is only seen now: the clock never goes back for it.
            if (GameClock.Parse(time) > GameClock.Minutes)
                Clock(time);
            // Whoever has not written to him before (Siwoo, a number without a name) gets a chat now.
            Thread(thread, StoryContent.Name(thread), StoryContent.Portrait(thread) ?? "pt_unknown");
            chats.Append(thread, new ChatMessage { sender = chats.Thread(thread).title, when = Loc.Today + " " + time, text = body }, read);
            if (read)
                quilt.Show(thread);
            Sfx.Play(Sfx.Buzz, 0.8f);
            Log("message", $"{thread}: {(body.Length > 40 ? body.Substring(0, 40) : body)}");
            Report("message:" + thread);
            yield return new WaitForSeconds(0.7f);
            if (read)
            {
                // Taken up at the buzz, the phone hides the box: its badge says where the message is.
                if (ui.PhoneView.IsUp)
                    chats.MarkUnread(thread);
                yield return Say(thread, body, true);
                chats.MarkRead(thread);
            }
        }

        /// <summary>Doyun writes back; read out in the box like the night's messages.</summary>
        IEnumerator Reply(string thread, string body, string time)
        {
            Clock(time);
            chats.Append(thread, new ChatMessage { when = Loc.Today + " " + time, text = body, outgoing = true }, true);
            quilt.Show(thread);
            Sfx.Play(Sfx.Type, 0.7f);
            Log("reply", $"{thread}: {(body.Length > 40 ? body.Substring(0, 40) : body)}");
            Report("message:reply");
            yield return Say("doyun", body, true);
        }

        long Balance => bank.Main.balance;

        /// <param name="change">What has just come in or gone out: shown beside the balance for a moment.</param>
        void ShowMoney(long change = 0) => bar.SetMoney(Balance, frozen, change);

        void Deposit(long amount, string from, string at)
        {
            bank.Deposit(amount, from, null, at);
            Sfx.Play(Sfx.Success, 0.5f);
            ShowMoney(amount);
        }

        void Pay(long amount, string holder, string bankName, string account)
        {
            bank.RecordTransfer(holder, bankName, account, amount);
            scammed += amount;
            Log("paid", $"{amount} {holder} ({bankName})");
            ShowMoney(-amount);
        }

        void Chaos(int change, string why)
        {
            chaos = Mathf.Clamp(chaos + change, 0, 100);
            Log("chaos", $"{(change > 0 ? "+" : "")}{change} {why}");
            bar.SetChaos(chaos, true, change);
            if (chaosTold)
                return;
            chaosTold = true;
            bar.Explain(L("Chaos: how far this day slips out of Doyun's hands. Lies and losses push it up. Honesty brings it down.", "혼란: 오늘 하루가 얼마나 걷잡을 수 없이 흘러가는지. 거짓말하거나 손해를 보면 오르고, 솔직하면 내려간다."));
        }

        bool chaosTold;

        // ---------------------------------------------------------------- calls

        string result;
        bool inCallScript;

        void OnCallEnded(ConvEnding ending) => ended = ending ?? new ConvEnding { id = "heard" };

        void OnAsked(ConvQuestion question)
        {
            if (inCallScript)
                Picked(question.label);
        }

        /// <summary>
        /// A call: it rings, the caller speaks, then waits for one of the replies while the player looks things up.
        /// How it ended (a reply's id, "hangup", "timeout" or "heard") is in <see cref="result"/>.
        /// </summary>
        /// <param name="deadline">The caller goes at 17:00: the clock runs from 16:50 while they wait.</param>
        /// <param name="hint">A note from when the caller waits until the player opens an app or answers.</param>
        IEnumerator Call(ConversationData call, bool deadline = false, string hint = null)
        {
            string id = call.name;
            boxWanted = false;
            ended = null;
            heard = 0;
            inCallScript = true;
            Log("call", id);
            music.SetTension(Mathf.Max(0.35f, deadline ? 0.5f : 0f));
            director.StartCall(call);
            Report("call:ringing:" + id);
            // The press that ended the line before the call must not answer it too.
            yield return null;
            while (director.IsRinging)
            {
                if (!ui.ModalOpen && (Key(k => k.spaceKey) || Key(k => k.enterKey)))
                {
                    // A frame later, so the same press does not also skip the caller's first line.
                    yield return null;
                    (ui.PhoneView.Top as IncomingCallView)?.Slider.Complete();
                }
                yield return null;
            }
            Log("answer", id);
            Report("call:lines:" + id);
            bool waiting = false;
            float left = DeadlineSeconds;
            while (ended == null)
            {
                if (!waiting && ui.Transcript.HasQuestions)
                {
                    waiting = true;
                    Report("call:ask:" + id);
                    ui.Hud.Deadline.Show(deadline);
                    music.SetTension(deadline ? 0.6f : 0.5f);
                    ShowNote(hint);
                }
                if (note != null && (!ui.Transcript.HasQuestions || !(ui.PhoneView.Top is InCallView)))
                    ShowNote(null);
                if (waiting && deadline && director.OnHold)
                {
                    left = Mathf.Max(0f, left - Time.deltaTime);
                    float fraction = left / DeadlineSeconds;
                    GameClock.Set(Mathf.Lerp(DeadlineAt, DeadlineFrom, fraction));
                    ui.Hud.Deadline.Set("17:00", (DeadlineAt - DeadlineFrom) * fraction, fraction);
                    director.ExternalPressure = fraction < 0.5f ? fraction : -1f;
                    music.SetTension(Mathf.Lerp(1f, 0.6f, fraction));
                    // Not in the middle of an aside, or right after a reply was given.
                    if (left <= 0f && ui.Transcript.HasQuestions)
                        director.Timeout();
                }
                else
                {
                    director.ExternalPressure = -1f;
                }
                yield return null;
            }
            ShowNote(null);
            ui.Hud.Deadline.Show(false);
            director.ExternalPressure = -1f;
            result = ended.timedOut ? "timeout" : ended.id;
            Log("call_end", $"{id} {result}");
            Report($"call:ended:{id}:{result}");
            inCallScript = false;
            PutPhoneAway();
            yield return new WaitForSeconds(0.4f);
        }

        void PutPhoneAway()
        {
            director.Finish();
            ui.PhoneView.GoHome();
            ui.PhoneView.Raise(false);
        }

        // ---------------------------------------------------------------- the recovery stage

        RecoveryDef recovery;
        RecoverySheet sheet;
        RecoveryContact dialled;
        long lost, recovered;
        bool stopped, told;
        /// <summary>Who has said what they had to say in this recovery stage, by the contacts' keys.</summary>
        readonly HashSet<string> reached = new HashSet<string>();

        /// <summary>
        /// The clock runs while the player calls the bank, the police, family from the contacts. What was lost and
        /// kept, and whether anyone knows, is in <see cref="lost"/>, <see cref="recovered"/> and <see cref="told"/>.
        /// </summary>
        /// <param name="where">The hour and the place at the top of the sheet; null: chapter 1's and 2's bus.</param>
        IEnumerator Recovery(RecoveryDef def, string where = null)
        {
            recovery = def;
            reached.Clear();
            lost = recovered = 0;
            stopped = told = false;
            dialled = null;
            ended = null;
            boxWanted = false;
            bool done = false;
            Log("recovery", def.id);
            sheet = new RecoverySheet(where ?? L("19:00, on the bus", "19:00 버스 안"), def.intro, def.contacts.Count);
            sheet.DoneClicked += () => done = true;
            sheet.SetMoney(def.atRisk, 0, false);
            ui.AddOverlay(sheet.Root);
            var who = new List<Contact>();
            foreach (var c in def.contacts)
                who.Add(c.contact);
            ui.PhoneView.AllowCalls(who, contact => Dial(def.contacts.Find(c => c.contact == contact)));
            ui.PhoneView.Raise(true);
            ui.PhoneView.OpenApp<ContactsApp>();
            Report("recovery:" + def.id);
            music.SetTension(0.8f);
            // Time to read what this is about; whoever picks up the phone sooner starts the clock.
            float reading = 6f;
            float left = def.seconds, chunk = 0f, clock = GameClock.Minutes;
            while (true)
            {
                float dt = Time.deltaTime;
                if (reading > 0f)
                {
                    reading = director.IsBusy ? 0f : reading - dt;
                    dt = 0f;
                }
                left -= dt;
                clock += dt / 60f;
                GameClock.Set(clock);
                sheet.SetTime(left, left < 30f && !stopped);
                if (def.drains && !stopped && lost < def.atRisk && (chunk += dt) >= def.every)
                {
                    chunk = 0f;
                    lost = Math.Min(def.atRisk, lost + def.chunk);
                    sheet.SetMoney(def.atRisk, lost, false);
                    Sfx.Play(Sfx.Error, 0.5f);
                }
                if (ended != null)
                {
                    // Whoever it was has hung up: back to the contacts.
                    ended = null;
                    dialled = null;
                    director.Finish();
                    ui.PhoneView.OpenApp<ContactsApp>();
                    Report("recovery:" + def.id);
                }
                bool canStop = (stopped || lost >= def.atRisk) && !director.IsBusy;
                sheet.SetDone(canStop);
                if (!ui.ModalOpen && !ui.Typing)
                {
                    int key = Digit();
                    if (key >= 0 && key < def.contacts.Count)
                        Dial(def.contacts[key]);
                    if (canStop && Key(k => k.enterKey))
                        done = true;
                }
                if (left <= 0f || (done && canStop))
                    break;
                yield return null;
            }
            if (!stopped)
                lost = def.atRisk;
            recovered = stopped ? def.atRisk - lost : 0;
            dialled = null;
            PutPhoneAway();
            ui.PhoneView.AllowCalls(null, null);
            sheet.SetDone(false);
            sheet.SetTime(Mathf.Max(0f, left), false);
            sheet.SetMoney(def.atRisk, lost, stopped);
            sheet.SetStatus(lost > 0 ? L($"Lost: {FactText.Won(lost)}", $"잃은 돈: {FactText.Won(lost)}") : L("Nothing was lost.", "잃은 돈은 없다."), lost > 0 ? "bad" : "good");
            Log("recovery_end", $"{def.id} lost {lost} stopped {(stopped ? "true" : "false")} told {(told ? "true" : "false")}");
            Report("recovery:ended:" + def.id);
            yield return new WaitForSeconds(2.2f);
            sheet.Root.RemoveFromHierarchy();
            sheet = null;
            recovery = null;
        }

        void Dial(RecoveryContact contact)
        {
            if (contact == null || recovery == null || director.IsBusy)
                return;
            dialled = contact;
            Log("dial", contact.key);
            Report("recovery:dial:" + contact.key);
            director.StartOutgoing(contact.call);
        }

        /// <summary>What a call does counts once it has been said, not when it is dialled.</summary>
        void OnLineDone(ConvLine line)
        {
            if (line.speaker == Speaker.Caller)
                heard++;
            if (recovery == null || dialled == null)
                return;
            var lines = dialled.call.nodes[0].lines;
            if (line != lines[lines.Count - 1])
                return;
            reached.Add(dialled.key);
            siwooRan |= dialled.key == "siwoo";
            sheet.AddCall(dialled.contact.name, dialled.outcome, dialled.effect == RecoveryEffect.Stop ? "good" : dialled.effect == RecoveryEffect.Tell ? "told" : null);
            if (dialled.effect == RecoveryEffect.Stop && !stopped)
            {
                stopped = true;
                sheet.SetMoney(recovery.atRisk, lost, true);
                sheet.SetStatus(L("The money is stopped. You can still call someone.", "돈을 막았다. 아직 누군가에게 전화할 수 있다."), "good");
                Sfx.Play(Sfx.Success, 0.8f);
                music.SetTension(0.3f);
                Log("stopped", dialled.key);
            }
            else if (dialled.effect == RecoveryEffect.Tell && !told)
            {
                told = true;
                Sfx.Play(Sfx.Clue, 0.6f);
                Log("told", dialled.key);
                if (!stopped)
                    sheet.SetStatus(L("Someone knows now. But the money is still at risk.", "이제 혼자가 아니다. 하지만 돈은 아직 위험하다."));
            }
        }

        // ---------------------------------------------------------------- the end

        /// <summary>The clock runs back; the words come over it one after the other, and the scene changes behind them.</summary>
        /// <param name="stuck">It does not make it as far as it wants to: it slows down, shudders and stays.</param>
        IEnumerator Rewind(float from, float to, string[] words, System.Action behind, bool stuck = false)
        {
            boxWanted = false;
            Report("rewind");
            Log("rewind", GameClock.Format(to));
            var over = new StoryRewind(GameClock.Format(from));
            ui.AddOverlay(over.Root);
            ui.HideHints = true;
            Sfx.Play(Sfx.Suspense, 0.8f);
            yield return new WaitForSeconds(0.8f);
            for (float m = from; m > to;)
            {
                float near = stuck ? Mathf.Clamp01((m - to) / 150f) : 1f;
                m = Mathf.Max(to, m - Mathf.Lerp(3f, 23f, near));
                over.SetClock(GameClock.Format(m));
                GameClock.Set(m);
                Sfx.Play(Sfx.Tick, 0.5f);
                yield return new WaitForSeconds(Mathf.Lerp(0.16f, 0.045f, near));
            }
            for (int i = 0; stuck && i < 5; i++)
            {
                over.SetClock(GameClock.Format(to - (i % 2 == 0 ? 1f : 0f)));
                Sfx.Play(Sfx.Tick, 0.8f);
                yield return new WaitForSeconds(0.13f);
            }
            over.SetClock(GameClock.Format(to));
            stage.SetWatch(stuck ? 0f : 1f);
            for (int i = 0; i < words.Length; i++)
            {
                if (i > 0)
                    yield return over.ChangeText();
                over.SetText(words[i]);
                yield return new WaitForSeconds(3.2f);
            }
            behind?.Invoke();
            over.Root.RemoveFromHierarchy();
        }

        float minutes;
        string runName;

        bool SaveResults(bool open) => PlaytestLog.SaveText($"story{(ChapterNow > 1 ? ChapterNow.ToString() : "")}-{runName}.json", Results(), open);

        void Again() => LeaveTo(SceneFlow.StartStory);

        void NextChapter()
        {
            ChapterNow++;
            Again();
        }

        void ToMenu()
        {
            ChapterNow = 1;
            ForceChair = null;
            LeaveTo(() => SceneFlow.Load(SceneFlow.Home));
        }

        bool leaving;

        void LeaveTo(Action load)
        {
            if (leaving)
                return;
            leaving = true;
            music.Stop(0.8f);
            Sfx.StopAmbience();
            ui.Fade.FadeOut(0.8f, load);
        }

        // ================================================================ the results

        bool Flag(string name) => flags.TryGetValue(name, out var v) && v is bool b && b;

        IEnumerable<string> FlagNames()
        {
            foreach (var f in flags)
                if (!(f.Value is bool b) || b)
                    yield return f.Key;
        }

        void Log(string kind, string detail = "")
        {
            log.Add(new Dictionary<string, object>
            {
                ["t"] = Mathf.Round((Time.realtimeSinceStartup - startedAt) * 10f) / 10f, ["clock"] = GameClock.Now, ["kind"] = kind, ["detail"] = detail,
            });
            PlaytestLog.Log("story_" + kind, detail);
        }

        /// <summary>What happened in this chapter, as JSON (Tools/Playtest/january.py reads it).</summary>
        public string Results() => Json.Write(new Dictionary<string, object>
        {
            ["prototype"] = "story-ch" + ChapterNow, ["build"] = "unity", ["session"] = PlaytestLog.Session, ["lang"] = Loc.Ko ? "ko" : "en", ["minutes"] = minutes, ["chaos"] = chaos, ["balance"] = Balance,
            ["frozen"] = frozen, ["scammed"] = scammed, ["flags"] = flags, ["choices"] = choices, ["log"] = log,
        });

        // ================================================================ the player's presses

        bool pressedByKey;

        /// <summary>Nothing is over the scene: the words and the room have the keys.</summary>
        bool Free => !ui.InputLocked && !director.IsBusy;

        static bool Key(Func<Keyboard, UnityEngine.InputSystem.Controls.KeyControl> which) =>
            Keyboard.current != null && which(Keyboard.current).wasPressedThisFrame;

        /// <summary>The number key pressed in this frame, from 0 (-1 for none).</summary>
        static int Digit()
        {
            var kb = Keyboard.current;
            if (kb == null)
                return -1;
            for (int i = 0; i < 9; i++)
                if (kb[UnityEngine.InputSystem.Key.Digit1 + i].wasPressedThisFrame || kb[UnityEngine.InputSystem.Key.Numpad1 + i].wasPressedThisFrame)
                    return i;
            return -1;
        }

        void Update()
        {
            if (box == null)
                return;
            box.SetVisible(boxWanted && !ui.PhoneView.IsUp && !director.IsBusy && !ui.CardOpen);
            bar.KeepClearOfPhone(ui.PhoneView.IsUp);
            if (Pointing.Pressed)
                pressOnRoom = Free && !lockedBefore && !ui.IsPointerOverUI();
            if (Free)
            {
                if (Key(k => k.spaceKey) || Key(k => k.enterKey) || Key(k => k.numpadEnterKey))
                {
                    pressed = pressedByKey = true;
                }
                else if (Pointing.Released && pressOnRoom && !stage.View.PressWasDrag)
                {
                    pressed = true;
                    pressedByKey = false;
                }
            }
        }

        void LateUpdate() => lockedBefore = ui.InputLocked;
    }
}
