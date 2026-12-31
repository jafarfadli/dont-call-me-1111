using System;
using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The dark card that opens a day: DAY 1, the date, time and place, the difficulty in stars, a
    /// line of intro (the day's, or the one of the case being played), what is still on Jiwoo's mind
    /// from the days before, and NEW TODAY: what the notebook stops doing for the player today.
    /// It starts black; then today's room, with its light and weather, comes up behind the words.
    /// Click, Space or Enter to continue; it fades into the room.
    /// </summary>
    public class DayCardView
    {
        public VisualElement Root { get; }

        /// <summary>The player goes on: the card starts to fade.</summary>
        public event Action Closing;

        Action onDone;
        bool closing;

        public DayCardView(DayData day, string intro, IReadOnlyList<string> extraLines, Action onDone)
        {
            this.onDone = onDone;
            Root = UIKit.Div("daycard");
            // The room comes up behind the words: darker right behind them.
            Root.Add(new SoftShade(new Color32(18, 13, 21, 225), "daycard__shade"));
            var inner = UIKit.Div("daycard__inner");
            inner.Add(UIKit.Text($"DAY {day.day}", "daycard__day"));
            if (day.tutorial)
                inner.Add(UIKit.Text(Loc.T("TUTORIAL"), "daycard__tag"));
            inner.Add(UIKit.Div("daycard__rule"));
            inner.Add(UIKit.Text(day.dateLabel, "daycard__date"));
            inner.Add(UIKit.Text($"{day.place}, {day.startTime}", "daycard__place"));
            if (day.level > 0)
            {
                // How hard today is: filled stars out of DayData.TopLevel.
                int top = Mathf.Max(DayData.TopLevel, day.level);
                var hard = UIKit.Div("daycard__hard");
                hard.Add(UIKit.Text(Loc.T("Difficulty"), "daycard__hard-tag"));
                hard.Add(UIKit.Text(new string('★', day.level) + new string('☆', top - day.level), "daycard__level"));
                inner.Add(hard);
            }
            if (!string.IsNullOrEmpty(intro))
                inner.Add(UIKit.Balanced(UIKit.Text(intro, "daycard__intro"), true));
            if (extraLines != null)
                foreach (string line in extraLines)
                    inner.Add(UIKit.Balanced(UIKit.Text(line, "daycard__echo"), true));
            if (!string.IsNullOrEmpty(day.newToday))
            {
                var news = UIKit.Div("daycard__new");
                news.Add(UIKit.Text(Loc.T("NEW TODAY"), "daycard__new-tag"));
                news.Add(UIKit.BalancedOnce(UIKit.Text(day.newToday, "daycard__new-text")));
                inner.Add(news);
            }
            var hint = UIKit.Text(Loc.T("click to continue"), "daycard__hint");
            inner.Add(hint);
            Root.Add(inner);
            Root.RegisterCallback<ClickEvent>(_ => Close());
            Root.schedule.Execute(() => Root.AddToClassList("daycard--room")).ExecuteLater(700);
            int k = 0;
            foreach (var child in inner.Children())
            {
                var c = child;
                c.schedule.Execute(() => c.AddToClassList("daycard--in")).ExecuteLater(250 + 260 * k++);
            }
            // The card waits for the player, and its last line says so.
            hint.schedule.Execute(() => hint.ToggleInClassList("daycard__hint--dim")).Every(1000).StartingIn(250 + 260 * k + 1200);
        }

        public void Close()
        {
            if (closing)
                return;
            closing = true;
            Closing?.Invoke();
            Root.AddToClassList("daycard--out");
            Root.schedule.Execute(() =>
            {
                Root.RemoveFromHierarchy();
                onDone?.Invoke();
                onDone = null;
            }).ExecuteLater(900);
        }
    }

    /// <summary>
    /// CASE OPENED: a paper case file that lands on screen once the caller has made the ask:
    /// who they say they are, what they want, the deadline and the player's job.
    /// </summary>
    public class CaseCardView
    {
        public VisualElement Root { get; }
        Action onStart;

        public CaseCardView(int day, CaseInfo info, CallerInfo caller, string callerTitle, Action onStart)
        {
            this.onStart = onStart;
            Root = UIKit.Div("modal", "case-shade");
            var card = UIKit.Div("case-file", "paper");
            var tab = UIKit.Div("case-file__tab");
            tab.Add(UIKit.Icon("ic_case", "case-file__tab-icon"));
            tab.Add(UIKit.Text(Loc.F("CASE #{0:00}", day), "case-file__tab-text"));
            card.Add(tab);

            var head = UIKit.Div("case-file__head");
            head.Add(UIKit.Portrait(caller.portrait, "case-file__portrait"));
            var who = UIKit.Div("grow");
            who.Add(UIKit.Text(Loc.T("CASE OPENED"), "section"));
            who.Add(UIKit.Text(info.caseTitle, "case-file__title"));
            who.Add(UIKit.Text($"{callerTitle}, {caller.number}", "case-file__caller"));
            head.Add(who);
            card.Add(head);

            card.Add(Row(Loc.T("Says they are"), info.claimedIdentity));
            card.Add(Row(Loc.T("Wants you to"), info.ask));
            card.Add(Row(Loc.T("Deadline"), string.IsNullOrEmpty(info.deadlineReason) ? info.deadline : $"{info.deadline}, {info.deadlineReason}", "case-file__value--red"));

            var job = UIKit.Div("case-file__job");
            job.Add(UIKit.Text(Loc.T("YOUR JOB"), "case-file__job-title"));
            job.Add(UIKit.Balanced(UIKit.Text(info.objective, "case-file__job-text")));
            card.Add(job);

            var stamp = UIKit.Text(Loc.T("OPEN"), "stamp", "stamp--red", "case-file__stamp");
            stamp.style.whiteSpace = WhiteSpace.NoWrap;
            stamp.style.rotate = new Rotate(-9f);
            stamp.schedule.Execute(() =>
            {
                stamp.AddToClassList("stamp--down");
                Sfx.Play(Sfx.Stamp);
            }).ExecuteLater(650);
            card.Add(stamp);

            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Start investigating"), Start, "btn--green"));
            card.Add(buttons);
            Root.Add(card);
            card.schedule.Execute(() => card.AddToClassList("case-file--in")).ExecuteLater(30);
            Sfx.Play(Sfx.Paper);
        }

        /// <summary>Puts the file away and starts the investigation.</summary>
        public void Start()
        {
            Root.RemoveFromHierarchy();
            onStart?.Invoke();
            onStart = null;
        }

        static VisualElement Row(string label, string value, string valueClass = null)
        {
            var row = UIKit.Div("case-file__row");
            row.Add(UIKit.Text(label, "case-file__label"));
            row.Add(UIKit.Balanced(UIKit.Text(value, "case-file__value", valueClass)));
            return row;
        }
    }

    /// <summary>
    /// The caller's deadline under the clock: "17:00" and "12 min left" and a draining bar. Amber at
    /// half time, red and pulsing in the last quarter.
    /// </summary>
    public class DeadlineView
    {
        public VisualElement Root { get; }
        readonly Label label;
        readonly Label left;
        readonly VisualElement fill;
        float pulse;

        public DeadlineView()
        {
            Root = UIKit.Div("deadline");
            Root.pickingMode = PickingMode.Ignore;
            var top = UIKit.Div("deadline__top");
            top.Add(UIKit.Icon("ic_clock", "deadline__icon"));
            label = UIKit.Text("", "deadline__label");
            top.Add(label);
            left = UIKit.Text("", "deadline__left");
            top.Add(left);
            Root.Add(top);
            var bar = UIKit.Div("deadline__bar");
            fill = UIKit.Div("deadline__fill");
            bar.Add(fill);
            Root.Add(bar);
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            Root.Hide(true);
        }

        public void Show(bool on) => Root.Hide(!on);

        /// <param name="fraction">1 at the start of the investigation, 0 at the deadline.</param>
        public void Set(string deadline, float minutesLeft, float fraction)
        {
            int m = Mathf.CeilToInt(Mathf.Max(0f, minutesLeft));
            SetText(Loc.F("Deadline {0}", deadline), m <= 1 ? Loc.T("1 min left!") : Loc.F("{0} min left", m), fraction);
        }

        /// <summary>Something else that runs out, in its own words (the Story: Siwoo's battery).</summary>
        public void SetText(string what, string much, float fraction)
        {
            fraction = Mathf.Clamp01(fraction);
            label.text = what;
            left.text = much;
            fill.style.width = Length.Percent(fraction * 100f);
            Root.EnableInClassList("deadline--amber", fraction < 0.5f && fraction >= 0.25f);
            Root.EnableInClassList("deadline--red", fraction < 0.25f);
            if (fraction < 0.25f)
            {
                pulse += Time.deltaTime * 4f;
                Root.style.scale = new Scale(Vector2.one * (1f + 0.035f * Mathf.Abs(Mathf.Sin(pulse))));
            }
            else
            {
                Root.style.scale = StyleKeyword.Null;
            }
        }

        /// <summary>The deadline has passed: the box says so, with its bar run out, instead of leaving without a word.</summary>
        public void Over()
        {
            left.text = Loc.T("Time's up");
            fill.style.width = 0f;
            Root.RemoveFromClassList("deadline--amber");
            Root.AddToClassList("deadline--red");
            Root.style.scale = StyleKeyword.Null;
            Show(true);
        }
    }

    /// <summary>A black screen over everything, for scene changes.</summary>
    public class Fader
    {
        public VisualElement Root { get; }

        public Fader(bool startBlack)
        {
            Root = UIKit.Div("fader");
            Root.pickingMode = PickingMode.Ignore;
            Root.style.opacity = startBlack ? 1f : 0f;
        }

        public void FadeIn(float seconds = 1f) => To(0f, seconds, null);

        public void FadeOut(float seconds, Action done) => To(1f, seconds, done);

        void To(float target, float seconds, Action done)
        {
            Root.pickingMode = target > 0f ? PickingMode.Position : PickingMode.Ignore;
            float from = Root.resolvedStyle.opacity;
            float t = 0f;
            IVisualElementScheduledItem item = null;
            item = Root.schedule.Execute(timer =>
            {
                // By the scheduler's own clock: on a fast screen it skips frames, and their time would be lost.
                t += timer.deltaTime / 1000f / Mathf.Max(0.01f, seconds);
                Root.style.opacity = Mathf.Lerp(from, target, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(t)));
                if (t < 1f)
                    return;
                item.Pause();
                done?.Invoke();
            }).Every(16);
        }
    }
}
