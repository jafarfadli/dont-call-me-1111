using System;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// How far the object under the cursor is: in reach, a walk away, or out of reach for now. A Thing is only looked at
    /// (RoomThings): its name, from anywhere.
    /// </summary>
    public enum PromptReach { Near, Walk, TooFar, Thing }

    /// <summary>
    /// Always-on HUD: day and clock tag with the pause button, control hints, the phone button with the
    /// notification badge, the interact prompt at the cursor and toast notifications.
    /// </summary>
    public class HudView
    {
        public VisualElement Root { get; }
        public VisualElement Toasts { get; }

        /// <summary>The caller's deadline, under the clock, while a case is being investigated.</summary>
        public DeadlineView Deadline { get; }

        /// <summary>A notification is a glimpse: a longer chat message is cut.</summary>
        const int ToastLength = 110;

        readonly VisualElement top;
        readonly Label day;
        readonly Label time;
        readonly Button pause;
        readonly Button whole;
        readonly Label badge;
        readonly VisualElement prompt;
        readonly Label promptKey;
        readonly Label promptText;
        readonly VisualElement hints;
        readonly VisualElement buttons;
        readonly VisualElement phone;

        /// <summary>The guide's arrow to something that is out of the view.</summary>
        public WayView Way { get; }

        /// <summary>What Jiwoo thinks of something in the room.</summary>
        public ThoughtView Thought { get; }

        public HudView(Action onPhone, Action onPause)
        {
            Root = UIKit.Div("hud-root");
            Root.pickingMode = PickingMode.Ignore;

            var tag = UIKit.Div("daytag");
            tag.pickingMode = PickingMode.Ignore;
            day = UIKit.Text(GameClock.DayLabel, "daytag__day");
            time = UIKit.Text("16:20", "daytag__time");
            tag.Add(day);
            tag.Add(time);
            IgnorePointer(tag);
            top = UIKit.Div("hud-top");
            top.pickingMode = PickingMode.Ignore;
            top.Add(tag);
            // For the mouse, and because in a browser's full screen Esc only leaves the full screen.
            pause = UIKit.IconBtn("ic_pause", onPause, "hud-pause");
            top.Add(pause);
            whole = UIKit.IconBtn("ic_screen", () => FullScreen.Set(true), "hud-pause", "hud-whole");
            FullScreen.Follow(whole);
            top.Add(whole);
            Root.Add(top);
            SetClock(true, true);

            Deadline = new DeadlineView();
            Root.Add(Deadline.Root);

            hints = UIKit.Div("controls-hint");
            hints.pickingMode = PickingMode.Ignore;
            SetHints("WASD  walk", "Drag  look", "Click  interact", "Tab  phone", "Esc  back");
            Root.Add(hints);

            var hud = UIKit.Div("hud");
            phone = UIKit.IconBtn("ic_phone", onPhone, "hud-btn");
            phone.tooltip = Loc.T("Phone (Tab)");
            phone.Add(UIKit.Text("Tab", "hud-btn__key"));
            badge = UIKit.Text("", "badge");
            badge.pickingMode = PickingMode.Ignore;
            phone.Add(badge);
            hud.Add(phone);
            Root.Add(hud);
            buttons = hud;

            Thought = new ThoughtView();
            Root.Add(Thought.Root);

            Way = new WayView();
            Root.Add(Way.Root);

            prompt = UIKit.Div("prompt");
            prompt.pickingMode = PickingMode.Ignore;
            promptKey = UIKit.Text(Loc.T("Click"), "prompt__key");
            promptText = UIKit.Text("", "prompt__text");
            prompt.Add(promptKey);
            prompt.Add(promptText);
            IgnorePointer(prompt);
            prompt.Hide(true);
            Root.Add(prompt);

            Toasts = UIKit.Div("toasts");
            Toasts.pickingMode = PickingMode.Ignore;
            Root.Add(Toasts);
        }

        /// <summary>Behind the DAY card there is only the room; the clock and the buttons come back as it fades.</summary>
        public void SetAway(bool away) => Root.EnableInClassList("hud-root--away", away);

        /// <summary>What the keys do here, along the lower edge (the Story has its own: there is no walking).</summary>
        public void SetHints(params string[] keys)
        {
            hints.Clear();
            foreach (string h in keys.Select(Loc.T))
                hints.Add(UIKit.Text(h));
            IgnorePointer(hints);
        }

        /// <param name="wide">As wide as the deadline under it (a day), or only as wide as its words.</param>
        /// <param name="canPause">With the pause button beside it. Training has none: its calls are answered in one go.</param>
        public void SetClock(bool wide, bool canPause)
        {
            top.EnableInClassList("hud-top--wide", wide);
            pause.Hide(!canPause);
        }

        public void SetTime(string now) => time.text = now;

        public void SetDayLabel(string label) => day.text = label;

        public void SetDay(string label) => day.text = label;

        public void SetBadge(int n)
        {
            badge.text = n.ToString();
            badge.Hide(n <= 0);
        }

        public void SetHintsVisible(bool on) => hints.Hide(!on);

        /// <summary>The notebook or the guide's note takes the left edge: the key hints move to its right.</summary>
        public void SetHintsBeside(bool on) => hints.EnableInClassList("controls-hint--beside", on);

        /// <summary>The phone button steps aside while the phone is in Jiwoo's hand (Tab, Esc or a click on the room lowers it).</summary>
        public void SetButtonsVisible(bool on) => buttons.Hide(!on);

        /// <summary>One of these buttons is at this place (a room panel lies over them, and passes its clicks on).</summary>
        public bool PhoneAt(Vector2 at) => buttons.resolvedStyle.display != DisplayStyle.None && phone.worldBound.Contains(at);
        public bool PauseAt(Vector2 at) => pause.resolvedStyle.display != DisplayStyle.None && pause.worldBound.Contains(at);
        public bool FullScreenAt(Vector2 at) => whole.resolvedStyle.display != DisplayStyle.None && whole.worldBound.Contains(at);

        /// <summary>
        /// What a click on the object under the cursor does: open it, walk over and open it (out of
        /// reach), or nothing yet (out of reach while the player cannot walk, seated at the desk).
        /// </summary>
        public void ShowPrompt(string text, Vector2 panelPosition, PromptReach reach = PromptReach.Near)
        {
            promptKey.text = Loc.T("Click");
            promptKey.Hide(reach is PromptReach.TooFar or PromptReach.Thing);
            promptText.text = reach switch
            {
                PromptReach.Walk => Loc.F("{0} (walk over)", text),
                PromptReach.TooFar => Loc.F("{0}: too far", text),
                _ => text,
            };
            prompt.EnableInClassList("prompt--far", reach is PromptReach.Walk or PromptReach.TooFar);
            prompt.EnableInClassList("prompt--thing", reach == PromptReach.Thing);
            prompt.style.left = panelPosition.x + 26;
            prompt.style.top = panelPosition.y + 20;
            prompt.Hide(false);
        }

        public void HidePrompt() => prompt.Hide(true);

        /// <summary>The prompt is at this place (it is not a button: presses go through it to the room).</summary>
        public bool PromptAt(Vector2 at) => prompt.resolvedStyle.display != DisplayStyle.None && prompt.worldBound.Contains(at);

        /// <summary>A short shake: the click did nothing because the object is too far.</summary>
        public void NudgePrompt()
        {
            prompt.RemoveFromClassList("prompt--nudge");
            prompt.AddToClassList("prompt--nudge");
            prompt.schedule.Execute(() => prompt.RemoveFromClassList("prompt--nudge")).StartingIn(160);
        }

        /// <summary>
        /// A panel has its close button in the top right corner, where the notes come in: the ones on screen leave,
        /// and new ones come in at the bottom until it closes.
        /// </summary>
        public void KeepClearOfPanel(bool open)
        {
            if (open)
                ClearToasts();
            Toasts.EnableInClassList("toasts--low", open);
        }

        /// <summary>
        /// The raised phone has the notes' place too: they move aside, to its left. A conversation takes that place as well:
        /// the notes on screen leave when it starts (what they said is in the phone).
        /// </summary>
        public void KeepClearOfPhone(bool up, bool talking)
        {
            if (talking && !overTalk)
                ClearToasts();
            overTalk = talking;
            Toasts.EnableInClassList("toasts--beside", up && !talking);
            Toasts.EnableInClassList("toasts--over-talk", talking);
        }

        bool overTalk;

        void ClearToasts()
        {
            waiting.Clear();
            Toasts.Clear();
        }

        /// <summary>Informative text: presses go through it to the room.</summary>
        static void IgnorePointer(VisualElement e) => e.Query().ForEach(c => c.pickingMode = PickingMode.Ignore);

        /// <summary>This many notes at once; another one waits for its turn, so each stays long enough to be read.</summary>
        const int MostToasts = 2;

        readonly Queue<VisualElement> waiting = new Queue<VisualElement>();

        /// <param name="atOnce">The answer to a click: it does not wait, the oldest note makes way for it.</param>
        public void Toast(string icon, string title, string text, Action onClick = null, bool atOnce = false)
        {
            // The same note again (a number copied twice): the one on the screen makes way for it.
            string note = title + "\n" + text;
            Toasts.Children().FirstOrDefault(old => (string)old.userData == note)?.RemoveFromHierarchy();
            var t = UIKit.Div("toast");
            t.userData = note;
            t.Add(UIKit.Icon(icon, "toast__icon"));
            var col = UIKit.Div("grow");
            col.style.flexShrink = 1;
            col.Add(UIKit.Text(title, "toast__title"));
            col.Add(UIKit.Balanced(UIKit.Text(text.Length > ToastLength ? text.Substring(0, ToastLength).TrimEnd() + "…" : text, "toast__text")));
            t.Add(col);
            if (onClick != null)
                t.RegisterCallback<ClickEvent>(e =>
                {
                    onClick();
                    Leave(t);
                    e.StopPropagation();
                });
            else
                t.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            if (Toasts.childCount >= MostToasts)
            {
                if (!atOnce)
                {
                    waiting.Enqueue(t);
                    return;
                }
                Toasts.RemoveAt(Toasts.childCount - 1);
            }
            Enter(t);
        }

        void Enter(VisualElement t)
        {
            Toasts.Insert(0, t);
            t.schedule.Execute(() => t.AddToClassList("toast--on")).ExecuteLater(20);
            t.schedule.Execute(() => t.RemoveFromClassList("toast--on")).ExecuteLater(4200);
            t.schedule.Execute(() => Leave(t)).ExecuteLater(4600);
        }

        void Leave(VisualElement t)
        {
            t.RemoveFromHierarchy();
            if (waiting.Count > 0 && Toasts.childCount < MostToasts)
                Enter(waiting.Dequeue());
        }
    }

    /// <summary>
    /// What Jiwoo thinks of something in the room: a strip of paper at the lower edge, for as long as it takes to read.
    /// It never takes the pointer.
    /// </summary>
    public class ThoughtView
    {
        public VisualElement Root { get; }

        /// <summary>The words on the strip, as they were given; null once it is gone.</summary>
        public string Words { get; private set; }

        readonly VisualElement strip;
        Label text;
        float left;

        public ThoughtView()
        {
            Root = UIKit.Div("thought");
            strip = UIKit.Div("thought__strip");
            strip.Add(UIKit.Portrait("pt_jiwoo", "thought__portrait"));
            Root.Add(strip);
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
        }

        public void Say(string words)
        {
            // A new label for new words: the strip shrinks around it, so it is broken into lines once.
            text?.RemoveFromHierarchy();
            text = UIKit.BalancedOnce(UIKit.Text(LineBreaks.KeepTogether(words), "thought__text"));
            text.pickingMode = PickingMode.Ignore;
            strip.Add(text);
            Words = words;
            left = Mathf.Max(2.6f, 1.6f + words.Length * (Loc.Ko ? 0.1f : 0.055f));
            Root.AddToClassList("thought--on");
        }

        public void Hide()
        {
            Words = null;
            Root.RemoveFromClassList("thought--on");
        }

        public void Tick(float dt)
        {
            if (Words != null && (left -= dt) <= 0f)
                Hide();
        }
    }

    /// <summary>
    /// A yellow tab at the edge of the screen with an arrow and what lies that way: the tutorial's next object, while
    /// it is out of the view. A click turns the view there, so nobody has to know about dragging to find it.
    /// </summary>
    public class WayView
    {
        public enum Side { Left, Right, Up, Down }

        public VisualElement Root { get; }

        readonly Label text;
        Side? side;
        Action go;

        public WayView()
        {
            Root = UIKit.Div("way");
            Root.Add(UIKit.Icon("ic_play", "way__arrow"));
            text = UIKit.Text("", "way__text");
            Root.Add(text);
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            Root.pickingMode = PickingMode.Position;
            Root.RegisterCallback<ClickEvent>(e =>
            {
                Sfx.Play(Sfx.Click, 0.5f);
                go?.Invoke();
                e.StopPropagation();
            });
            // It nods toward the edge, so the eye finds it.
            Root.schedule.Execute(() => Root.ToggleInClassList("way--nod")).Every(520);
            Hide();
        }

        public void Show(string what, Side where, Action onClick)
        {
            text.text = what;
            go = onClick;
            if (side != where)
            {
                foreach (Side s in Enum.GetValues(typeof(Side)))
                    Root.EnableInClassList("way--" + s.ToString().ToLowerInvariant(), s == where);
                side = where;
            }
            Root.Hide(false);
        }

        public void Hide()
        {
            Root.Hide(true);
            go = null;
        }
    }

    /// <summary>
    /// The tutorial day's guide: a yellow note at the left edge with the step number, what the last
    /// thing checked showed (in green, with a tick, for a while), what the step is about, the one
    /// thing to do now in large letters, and a word on why. It never takes the pointer.
    /// </summary>
    public class TutorialCard
    {
        public VisualElement Root { get; }

        readonly Label count;
        readonly VisualElement learnedRow;
        /// <summary>The lines of the note; what each was given is kept, because the labels' own texts get line breaks.</summary>
        readonly Line learned, topic, now, aside;

        class Line
        {
            public readonly Label label;
            public string given;

            public Line(string style) => label = UIKit.Text("", style);

            /// <returns>True when the line says something else than before.</returns>
            public bool Set(string text)
            {
                if (given == text)
                    return false;
                given = text;
                if (string.IsNullOrEmpty(text))
                    return true;
                label.text = LineBreaks.KeepTogether(text);
                return true;
            }
        }

        public TutorialCard()
        {
            Root = UIKit.Div("tutorial");
            var head = UIKit.Div("tutorial__head");
            head.Add(UIKit.Icon("ic_star", "tutorial__icon"));
            head.Add(UIKit.Text(Loc.T("HOW TO PLAY"), "tutorial__title"));
            count = UIKit.Text("", "tutorial__count");
            head.Add(count);
            Root.Add(head);
            learnedRow = UIKit.Div("tutorial__learned");
            learnedRow.Add(UIKit.Icon("ic_check", "tutorial__learned-icon"));
            learned = new Line("tutorial__learned-text");
            learnedRow.Add(UIKit.Balanced(learned.label));
            learnedRow.Hide(true);
            Root.Add(learnedRow);
            topic = new Line("tutorial__topic");
            now = new Line("tutorial__text");
            aside = new Line("tutorial__aside");
            foreach (var line in new[] { topic, now, aside })
                Root.Add(UIKit.Balanced(line.label));
            topic.label.Hide(true);
            aside.label.Hide(true);
            Root.pickingMode = PickingMode.Ignore;
            Root.Query().ForEach(c => c.pickingMode = PickingMode.Ignore);
        }

        /// <summary>Shows a step; the card pops when the instruction changes.</summary>
        /// <param name="found">What the place just checked showed, or null.</param>
        /// <param name="about">What the step is about, or null.</param>
        /// <param name="instruction">The one thing to do now.</param>
        /// <param name="more">A word on why, or on what comes of it; or null.</param>
        public void Show(int step, int total, string found, string about, string instruction, string more = null)
        {
            count.text = $"{step}/{total}";
            if (learned.Set(found))
            {
                bool gone = string.IsNullOrEmpty(found);
                learnedRow.EnableInClassList("tutorial__learned--gone", gone);
                if (gone)
                    learnedRow.schedule.Execute(() => learnedRow.Hide(string.IsNullOrEmpty(learned.given))).ExecuteLater(320);
                else
                    learnedRow.Hide(false);
            }
            bool changed = now.Set(instruction);
            if (topic.Set(about))
                topic.label.Hide(string.IsNullOrEmpty(about));
            if (aside.Set(more))
                aside.label.Hide(string.IsNullOrEmpty(more));
            Root.AddToClassList("tutorial--on");
            if (!changed)
                return;
            Root.AddToClassList("tutorial--pop");
            Root.schedule.Execute(() => Root.RemoveFromClassList("tutorial--pop")).ExecuteLater(260);
        }

        public void Hide() => Root.RemoveFromClassList("tutorial--on");

        /// <summary>The note is on screen: room panels open beside it, not under it.</summary>
        public bool IsOn => Root.ClassListContains("tutorial--on");
    }

    /// <summary>A yes/no question on paper, e.g. "Restart today's case?"</summary>
    public class ModalView
    {
        public VisualElement Root { get; }

        public ModalView(string title, string text, string yes, string no, Action onYes, Action onNo)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper");
            box.Add(UIKit.Text(title, "modal__title"));
            box.Add(UIKit.Balanced(UIKit.Text(text, "modal__text")));
            var buttons = UIKit.Div("modal__buttons");
            if (!string.IsNullOrEmpty(no))
                buttons.Add(UIKit.Btn(no, onNo));
            buttons.Add(UIKit.Btn(yes, onYes, "btn--green"));
            box.Add(buttons);
            Root.Add(box);
        }
    }
}
