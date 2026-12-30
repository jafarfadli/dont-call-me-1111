using System;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>Today's case as the UI knows it: who is calling and every fact heard (offered as lookup chips on the computer).</summary>
    public class CaseFile
    {
        public CallerInfo caller;
        public string callerTitle;
        public readonly List<Fact> facts = new List<Fact>();

        public void AddFact(Fact f)
        {
            if (f == null || string.IsNullOrEmpty(f.value))
                return;
            if (facts.Exists(x => x.value == f.value))
                return;
            facts.Add(f);
        }
    }

    /// <summary>
    /// The call transcript next to the phone (references/UI/refUI1): caller lines with portrait and
    /// time on the left, the player's on the right, a typing indicator, fact chips, and at the bottom
    /// the idle "…" bar, the two responses with the decision timer, or, while the caller holds the
    /// line, one button to ask something (it opens the questions still left) above the verdict.
    /// Voiced lines are revealed as they are spoken.
    /// </summary>
    public class TranscriptPanel
    {
        public VisualElement Root { get; }

        readonly VisualElement headerPortrait;
        readonly Label nameLabel;
        readonly Label numberLabel;
        readonly Label recTime;
        readonly ScrollView log;
        readonly VisualElement footer;
        readonly VisualElement voiceBars;
        readonly Button skipButton;
        VisualElement typingRow;
        DecisionTimer timer;
        Action<int> pickHandler;
        List<ConvQuestion> holdQuestions;
        Action<ConvQuestion> askHandler;
        string callerPortrait = "pt_unknown";
        bool shown;
        float speakingLeft, speakingFor;
        VoiceShape speakingShape;
        Label revealLabel;
        VisualElement revealChips;
        string revealText;
        int revealed;
        IVisualElementScheduledItem revealItem;
        VisualElement holdBox;
        Label holdTitle;
        Button holdBack;
        string holding;
        VisualElement questionsArea;
        /// <summary>The questions wait behind one button; the Story's replies are always in sight.</summary>
        bool folds;
        bool asking;
        VisualElement verdictArea;

        /// <summary>Called by the header's Skip button (the call director cuts the current line short).</summary>
        public Action SkipClicked;

        /// <summary>Whose words the player's lines are: Jiwoo's, or Doyun's in the Story.</summary>
        public string PlayerPortrait { get; set; } = "pt_jiwoo";

        public bool HasDecision => pickHandler != null;
        public bool HasQuestions => askHandler != null && holdQuestions != null && holdQuestions.Count > 0;
        /// <summary>The holding caller can be asked (even when every question has been): nothing is being answered.</summary>
        public bool TakesQuestions => askHandler != null;

        public TranscriptPanel()
        {
            Root = UIKit.Div("transcript");
            Root.style.visibility = Visibility.Hidden;
            var header = UIKit.Div("transcript__header");
            headerPortrait = UIKit.Portrait("pt_unknown");
            header.Add(headerPortrait);
            var who = UIKit.Div("transcript__who");
            nameLabel = UIKit.Text(Loc.T("Unknown"), "transcript__name");
            numberLabel = UIKit.Text("", "transcript__number");
            who.Add(nameLabel);
            who.Add(numberLabel);
            header.Add(who);
            // Little level meter that moves while the other side is speaking.
            voiceBars = UIKit.Div("voice-bars");
            for (int i = 0; i < 5; i++)
                voiceBars.Add(UIKit.Div("voice-bars__bar"));
            voiceBars.pickingMode = PickingMode.Ignore;
            header.Add(voiceBars);
            voiceBars.schedule.Execute(AnimateVoice).Every(70);
            // Shown while a line is being said: cuts it short (Space does the same).
            skipButton = new Button(() => SkipClicked?.Invoke()) { focusable = false };
            skipButton.AddToClassList("skip-btn");
            skipButton.Add(UIKit.Text(Loc.T("Skip"), "skip-btn__text"));
            skipButton.Add(UIKit.Text(Loc.T("Space"), "skip-btn__key"));
            header.Add(skipButton);
            var rec = UIKit.Div("rec");
            rec.Add(UIKit.Div("rec__dot"));
            recTime = UIKit.Text("00:00", "rec__time");
            rec.Add(recTime);
            header.Add(rec);
            Root.Add(header);

            log = UIKit.StaysAtEnd(UIKit.SteadyWidth(new ScrollView(ScrollViewMode.Vertical)));
            log.AddToClassList("transcript__log");
            log.contentContainer.AddToClassList("transcript__content");
            log.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            // The pen line round the board, over the lines that scroll under it.
            var edge = UIKit.Div("transcript__edge");
            edge.pickingMode = PickingMode.Ignore;
            log.hierarchy.Add(UIKit.Grain());
            log.hierarchy.Add(edge);
            Root.Add(log);

            footer = UIKit.Div("decide");
            Root.Add(footer);
            ShowIdle();
        }

        public void Open(CallerInfo caller, string title)
        {
            log.Clear();
            callerPortrait = string.IsNullOrEmpty(caller.portrait) ? "pt_unknown" : caller.portrait;
            UIKit.SetImage(headerPortrait, UISkin.Tex(callerPortrait));
            nameLabel.text = title;
            numberLabel.text = caller.number;
            recTime.text = "00:00";
            ShowIdle();
        }

        /// <summary>
        /// Fades the transcript in or out. Once faded out it is also hidden from the pointer:
        /// an invisible panel in the middle of the screen would otherwise swallow drags and clicks
        /// meant for the room.
        /// </summary>
        public void SetVisible(bool on)
        {
            if (on == shown)
                return;
            shown = on;
            if (on)
                Root.style.visibility = Visibility.Visible;
            Root.EnableInClassList("transcript--open", on);
            if (!on)
                Root.schedule.Execute(() =>
                {
                    if (!shown)
                        Root.style.visibility = Visibility.Hidden;
                }).ExecuteLater(260);
        }

        public void SetCallTime(string t) => recTime.text = t;

        public void SetCaller(string title, string number, string portrait)
        {
            nameLabel.text = title;
            numberLabel.text = number;
            callerPortrait = portrait;
            UIKit.SetFace(headerPortrait, portrait);
        }

        /// <param name="reveal">Seconds over which the text appears, following its voice (<see cref="VoicePlayer.Shape"/>); 0 shows it at once.</param>
        /// <returns>The line's bubble (null for a system line).</returns>
        public VisualElement AddLine(Speaker speaker, string text, List<Fact> facts = null, string portrait = null, float reveal = 0f)
        {
            SetTyping(false);
            CompleteReveal();
            VisualElement row;
            VisualElement said = null;
            if (speaker == Speaker.System)
            {
                row = UIKit.Div("line", "line--system");
                row.Add(UIKit.Text(text, "system-tag"));
            }
            else
            {
                bool player = speaker == Speaker.Player;
                row = UIKit.Div("line", player ? "line--player" : null);
                row.Add(UIKit.Portrait(player ? PlayerPortrait : portrait ?? callerPortrait));
                var col = UIKit.Div("line__col");
                var bubble = UIKit.Div("bubble");
                string shown = LineBreaks.KeepTogether(text);
                var label = UIKit.Text(shown, "bubble__text");
                UIKit.BalancedOnce(label, fitted => SetText(label, fitted));
                bubble.Add(label);
                if (reveal > 0f && !player)
                    Reveal(label, shown, text, reveal);
                if (facts != null && facts.Count > 0)
                {
                    var chips = UIKit.Div("chip-row");
                    foreach (var f in facts)
                        chips.Add(UIKit.Chip(f));
                    bubble.Add(chips);
                    // They keep their place, and come up once the caller has said them.
                    if (label == revealLabel)
                    {
                        chips.style.visibility = Visibility.Hidden;
                        revealChips = chips;
                    }
                }
                col.Add(bubble);
                said = bubble;
                var time = UIKit.Text(GameClock.Now, "line__time");
                if (player)
                    time.style.alignSelf = Align.FlexEnd;
                col.Add(time);
                row.Add(col);
            }
            log.Add(row);
            row.schedule.Execute(() => row.AddToClassList("line--shown")).ExecuteLater(20);
            UIKit.ScrollToEnd(log);
            return said;
        }

        /// <summary>
        /// Writes the text out as the voice says it, resting where it rests. The unrevealed rest is kept
        /// (transparent) so the bubble does not grow line by line. Follows scaled time, so it waits while paused.
        /// </summary>
        void Reveal(Label label, string text, string words, float seconds)
        {
            speakingLeft = seconds;
            speakingFor = 0f;
            speakingShape = VoicePlayer.Shape;
            int letters = words.Length;
            var follow = speakingShape?.Follow(words);
            float elapsed = 0f;
            float span = Mathf.Max(0.3f, seconds * 0.9f);
            revealed = 0;
            revealLabel = label;
            SetText(label, text);
            // Timed by the scheduler's own clock (the callback does not run every frame), stopped while paused.
            revealItem = label.schedule.Execute(timer =>
            {
                elapsed += timer.deltaTime / 1000f * Time.timeScale;
                revealed = Mathf.Clamp(follow != null ? follow(elapsed) : Mathf.CeilToInt(letters * elapsed / span), 0, letters);
                if (revealed >= letters)
                    CompleteReveal();
                else
                    label.text = UIKit.HideAfter(revealText, revealed);
            }).Every(30);
        }

        /// <summary>A line's text, as far as it has been said.</summary>
        void SetText(Label label, string text)
        {
            if (label != revealLabel)
            {
                label.text = text;
                return;
            }
            revealText = text;
            label.text = UIKit.HideAfter(text, revealed);
        }

        /// <summary>Off in Training, where Space flags the line instead of cutting it short.</summary>
        public bool AllowSkip { get; set; } = true;

        /// <summary>Shows or hides the Skip button (a line is being said).</summary>
        public void SetSkippable(bool on) => skipButton.EnableInClassList("skip-btn--on", on && AllowSkip);

        /// <summary>The line was skipped: all of its text at once, and the voice meter stops.</summary>
        public void FinishLine()
        {
            CompleteReveal();
            speakingLeft = 0f;
        }

        /// <summary>Shows the rest of a line still being revealed (the next line, or a decision, is coming).</summary>
        void CompleteReveal()
        {
            revealItem?.Pause();
            revealItem = null;
            if (revealLabel != null)
                revealLabel.text = revealText;
            revealLabel = null;
            if (revealChips != null)
                revealChips.style.visibility = StyleKeyword.Null;
            revealChips = null;
        }

        void AnimateVoice(TimerState timer)
        {
            float dt = timer.deltaTime / 1000f * Time.timeScale;
            speakingLeft = Mathf.Max(0f, speakingLeft - dt);
            speakingFor += dt;
            bool on = speakingLeft > 0f;
            voiceBars.EnableInClassList("voice-bars--on", on);
            float level = !on ? 0f : speakingShape != null ? speakingShape.Level(speakingFor) : 1f;
            int i = 0;
            foreach (var bar in voiceBars.Children())
            {
                float h = 0.2f + 0.8f * level * Mathf.PerlinNoise(Time.unscaledTime * 9f, i * 3.1f);
                bar.style.scale = new Scale(new Vector2(1f, h));
                i++;
            }
        }

        public void AddSystem(string text, string kind = null)
        {
            CompleteReveal();
            var row = UIKit.Div("line", "line--system");
            row.Add(UIKit.Text(text, "system-tag", kind == null ? null : "system-tag--" + kind));
            log.Add(row);
            row.schedule.Execute(() => row.AddToClassList("line--shown")).ExecuteLater(20);
            UIKit.ScrollToEnd(log);
        }

        public void SetTyping(bool on, string portrait = null)
        {
            if (on && typingRow == null)
            {
                typingRow = UIKit.Div("line", "line--shown");
                typingRow.Add(UIKit.Portrait(portrait ?? callerPortrait));
                var bubble = UIKit.Div("bubble");
                bubble.Add(new TypingDots());
                typingRow.Add(bubble);
                log.Add(typingRow);
                UIKit.ScrollToEnd(log);
            }
            else if (!on && typingRow != null)
            {
                typingRow.RemoveFromHierarchy();
                typingRow = null;
            }
        }

        public void ShowDecision(ConvDecision d, Action<int> pick)
        {
            CompleteReveal();
            DropHold();
            footer.Clear();
            pickHandler = pick;
            var options = UIKit.Div("decide__options");
            options.Add(UIKit.Text(string.IsNullOrEmpty(d.prompt) ? Loc.T("Your answer") : d.prompt, "decide__prompt"));
            var opts = new[] { d.a, d.b };
            for (int i = 0; i < 2; i++)
            {
                int index = i;
                var b = new Button(() => Pick(index)) { focusable = false };
                b.AddToClassList("btn");
                b.AddToClassList("option");
                b.RegisterCallback<ClickEvent>(_ => Sfx.Play(Sfx.Click, 0.5f));
                b.Add(UIKit.Text((i + 1).ToString(), "option__key"));
                b.Add(UIKit.Text(opts[i].label, "option__text"));
                options.Add(b);
            }
            footer.Add(options);
            timer = new DecisionTimer();
            footer.Add(timer);
            UIKit.ScrollToEnd(log);
        }

        public void UpdateTimer(float remaining, float total) => timer?.Set(remaining, total);

        public bool Pick(int index)
        {
            if (pickHandler == null)
                return false;
            var p = pickHandler;
            ShowIdle();
            p(index);
            return true;
        }

        /// <summary>
        /// The caller is holding the line: the questions still open (null while someone is speaking)
        /// above the verdict panel. They are folded into one button until the player wants to ask, and
        /// fold again after each answer. Only the questions are rebuilt, so a verdict the player is
        /// confirming survives the caller talking over it.
        /// </summary>
        /// <param name="prompt">The Story's calls: what the player has to answer, in place of "is holding the line". Its replies do not fold.</param>
        public void ShowHold(string callerTitle, List<ConvQuestion> questions, Action<ConvQuestion> ask, string prompt = null)
        {
            pickHandler = null;
            timer = null;
            holdQuestions = questions;
            askHandler = questions != null ? ask : null;
            folds = string.IsNullOrEmpty(prompt);
            asking = false;
            string who = string.IsNullOrEmpty(callerTitle) || callerTitle == Loc.T("Unknown") ? Loc.T("The caller") : callerTitle;
            holding = folds ? Loc.F("{0} is holding the line", who) : prompt;
            if (holdBox == null || holdBox.parent != footer)
            {
                footer.Clear();
                holdBox = UIKit.Div("hold");
                var head = UIKit.Div("hold__head");
                head.Add(UIKit.Div("hold__dot"));
                holdTitle = UIKit.Text(holding, "hold__title");
                head.Add(holdTitle);
                holdBack = UIKit.Btn(Loc.T("Back"), () => CloseQuestions(), "hold__back");
                head.Add(holdBack);
                holdBox.Add(head);
                questionsArea = UIKit.Div("hold__questions");
                holdBox.Add(questionsArea);
                verdictArea = UIKit.Div("hold__verdict");
                holdBox.Add(verdictArea);
                footer.Add(holdBox);
            }
            FillQuestions();
            UIKit.ScrollToEnd(log);
        }

        void FillQuestions()
        {
            questionsArea.Clear();
            holdTitle.text = asking ? Loc.T("What do you want to ask?") : holding;
            holdBack.Hide(!asking);
            if (holdQuestions == null)
            {
                questionsArea.Add(UIKit.Text("• • •", "hold__wait"));
                return;
            }
            if (folds && !asking)
            {
                if (holdQuestions.Count == 0)
                    return;
                var open = Row("1", Loc.T("Ask a question"), () => OpenQuestions());
                open.AddToClassList("hold__ask");
                open.Add(UIKit.Text(Loc.F("{0} left", holdQuestions.Count), "hold__left"));
                questionsArea.Add(open);
                return;
            }
            for (int i = 0; i < holdQuestions.Count; i++)
            {
                int index = i;
                var q = holdQuestions[i];
                var b = Row((i + 1).ToString(), q.label, () => PickQuestion(index));
                b.AddToClassList("option--ask");
                if (q.tone != ReplyTone.Plain)
                    b.AddToClassList(q.tone == ReplyTone.Go ? "btn--amber" : "btn--red");
                if (q.remembers)
                    b.Add(UIKit.Icon("ic_watch", "story-choice__watch"));
                questionsArea.Add(b);
            }
        }

        static Button Row(string key, string text, Action onClick)
        {
            var b = new Button(onClick) { focusable = false };
            b.AddToClassList("btn");
            b.AddToClassList("option");
            b.RegisterCallback<ClickEvent>(_ => Sfx.Play(Sfx.Click, 0.5f));
            b.Add(UIKit.Text(key, "option__key"));
            b.Add(UIKit.Text(text, "option__text"));
            return b;
        }

        /// <summary>Unfolds the questions. False when there is nothing to unfold.</summary>
        public bool OpenQuestions() => Unfold(true);

        /// <summary>Folds them back into the one button. False when they were not open.</summary>
        public bool CloseQuestions() => Unfold(false);

        bool Unfold(bool on)
        {
            if (!folds || asking == on || !HasQuestions || questionsArea == null)
                return false;
            asking = on;
            FillQuestions();
            UIKit.ScrollToEnd(log);
            return true;
        }

        /// <summary>Keys 1 to 4 while the caller holds: 1 opens the questions, then each has its number.</summary>
        public bool PressQuestionKey(int index)
        {
            if (!folds || asking)
                return PickQuestion(index);
            return index == 0 && OpenQuestions();
        }

        /// <summary>Puts the verdict panel under the questions for the rest of the hold.</summary>
        public void ShowVerdict(VerdictPanel panel)
        {
            if (verdictArea == null)
                return;
            verdictArea.Clear();
            if (panel != null)
                verdictArea.Add(panel.Root);
        }

        public bool PickQuestion(int index)
        {
            if (!HasQuestions || index < 0 || index >= holdQuestions.Count)
                return false;
            var q = holdQuestions[index];
            var ask = askHandler;
            askHandler = null;
            ask(q);
            return true;
        }

        void DropHold()
        {
            holdBox = null;
            holdTitle = null;
            holdBack = null;
            asking = false;
            questionsArea = null;
            verdictArea = null;
        }

        public void ShowIdle()
        {
            pickHandler = null;
            askHandler = null;
            holdQuestions = null;
            timer = null;
            DropHold();
            footer.Clear();
            var idle = UIKit.Div("decide__idle");
            idle.Add(UIKit.Text("• • •", "decide__idle-dots"));
            idle.Add(UIKit.Div("decide__send"));
            footer.Add(idle);
        }
    }

    /// <summary>Compact call bar at the top of the screen while the phone is down.</summary>
    public class CallHud
    {
        public VisualElement Root { get; }
        readonly VisualElement portrait;
        readonly Label name;
        readonly Label line;
        /// <summary>The same line on one row, as much of it as there is room for.</summary>
        readonly Label row;
        readonly Label hint;
        readonly DecisionTimer timer;
        string idleHint = "";

        /// <summary>How long the caller's line stays on the banner before it folds to their name and the hint, in seconds.</summary>
        const float LineStays = 8f;
        /// <summary>How long the banner takes to leave the screen (the transition of .call-hud), before it comes back folded or open.</summary>
        const float Leaves = 0.3f;
        float shown, leaving;
        bool pending;

        /// <summary>
        /// The whole banner; one row, with the line in place of the hint, while a panel is open under it; or only who is
        /// holding, once the line has been up for a while.
        /// </summary>
        enum Shape { Whole, Row, Slim }
        Shape shape;

        public CallHud()
        {
            Root = UIKit.Div("call-hud");
            portrait = UIKit.Portrait("pt_unknown");
            Root.Add(portrait);
            var text = UIKit.Div("call-hud__text");
            name = UIKit.Text("", "call-hud__name");
            line = UIKit.Balanced(UIKit.Text("", "call-hud__line"));
            row = UIKit.Text("", "call-hud__row");
            row.style.whiteSpace = WhiteSpace.NoWrap;
            hint = UIKit.Text("", "call-hud__hint");
            text.Add(name);
            text.Add(line);
            text.Add(row);
            text.Add(hint);
            Root.Add(text);
            timer = new DecisionTimer(true);
            Root.Add(timer);
            timer.Hide(true);
            Root.pickingMode = PickingMode.Ignore;
            Root.RegisterCallback<ClickEvent>(e =>
            {
                Clicked?.Invoke();
                e.StopPropagation();
            });
        }

        /// <summary>The player clicked the HUD: bring the phone back up.</summary>
        public event Action Clicked;

        /// <summary>The banner is on the screen, at this place.</summary>
        public bool IsAt(Vector2 at) => Root.ClassListContains("call-hud--on") && Root.worldBound.Contains(at);

        public void Set(string title, string number, string portraitId)
        {
            name.text = $"{title}  <color=#2E2731>{number}</color>";
            UIKit.SetFace(portrait, portraitId);
            line.text = row.text = "";
            idleHint = "";
            hint.text = "";
            shown = 0f;
        }

        public void SetLine(string text)
        {
            line.text = LineBreaks.KeepTogether(text);
            row.text = text;
            shown = 0f;
            FitRow();
        }

        /// <summary>
        /// Over an open panel the banner has one row, so it is as wide as the caller's line needs: at most up to the
        /// clock and the deadline in the corner.
        /// </summary>
        void FitRow()
        {
            const float Around = 122f, Least = 560f, Most = 1110f;
            if (shape != Shape.Row)
            {
                Root.style.width = StyleKeyword.Null;
                return;
            }
            float words = row.MeasureTextSize(row.text, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined).x;
            Root.style.width = Mathf.Clamp(Mathf.Ceil(words) + Around, Least, Most);
        }

        /// <summary>A line is being said: its words stay up until it is over, however long it takes.</summary>
        public bool Speaking { get; set; }

        /// <summary>
        /// Every frame. A line that has been up for a while makes room for the desk: the banner leaves and comes back with
        /// only who is on the line. The next line, or a decision, brings the whole of it back.
        /// </summary>
        /// <param name="crowded">A panel is open, and its top edge is right under the banner's first two lines.</param>
        public void Tick(bool on, bool crowded, float dt)
        {
            shown = pending || Speaking ? 0f : shown + dt;
            var want = shown > LineStays ? Shape.Slim : crowded ? Shape.Row : Shape.Whole;
            if (want != shape)
            {
                // Out of sight it changes at once.
                bool up = Root.ClassListContains("call-hud--on");
                leaving = !on ? 0f : up ? Leaves : leaving - dt;
                on = false;
                if (leaving <= 0f)
                {
                    shape = want;
                    Root.EnableInClassList("call-hud--slim", shape == Shape.Slim);
                    Root.EnableInClassList("call-hud--row", shape == Shape.Row);
                    FitRow();
                }
            }
            // The one row says what the caller says; a decision that waits comes first.
            Root.EnableInClassList("call-hud--waiting", pending || string.IsNullOrEmpty(line.text));
            Root.EnableInClassList("call-hud--on", on);
        }

        public void SetDecision(bool pending, float remaining, float total)
        {
            this.pending = pending;
            timer.Hide(!pending);
            hint.text = pending ? Loc.T("Decision waiting (press Tab)") : idleHint;
            if (pending)
                timer.Set(remaining, total);
        }

        /// <summary>The hint under the caller's line when no decision is waiting.</summary>
        public void SetIdleHint(string text)
        {
            idleHint = text ?? "";
            if (timer.resolvedStyle.display == DisplayStyle.None || timer.style.display == DisplayStyle.None)
                hint.text = idleHint;
        }
    }

    /// <summary>Red edges that close in as patience runs out, pulsing with a heartbeat at the end.</summary>
    public class PressureOverlay
    {
        public VisualElement Root { get; }
        float beat;
        float current;

        public PressureOverlay()
        {
            Root = UIKit.Div("pressure");
            Root.pickingMode = PickingMode.Ignore;
        }

        /// <param name="patience">1 = relaxed, 0 = out of time; negative hides the overlay.</param>
        public void Tick(float patience, float dt)
        {
            float target = patience < 0f ? 0f : Mathf.Clamp01((0.6f - patience) / 0.6f);
            current = Mathf.MoveTowards(current, target, dt * 1.5f);
            float o = current * 0.8f;
            if (patience >= 0f && patience < 0.25f)
            {
                beat += dt;
                if (beat > 0.95f)
                {
                    beat = 0f;
                    Sfx.Play(Sfx.Heart, 0.9f);
                }
                o += 0.15f * Mathf.Exp(-beat * 6f);
            }
            Root.style.opacity = o;
        }
    }
}
