using System;
using System.Collections.Generic;
using System.Globalization;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The score sheet at the left edge during Training: which call of how many, the score, the red flags
    /// caught, the keys, and the Call back and Hang up buttons.
    /// </summary>
    public class TrainingSheet
    {
        public VisualElement Root { get; }
        public event Action CallBackClicked;
        public event Action HangUpClicked;

        readonly Label call;
        readonly Label score;
        readonly Label flags;
        readonly Button callBack;
        readonly Button hangUp;
        readonly VisualElement pops;

        public TrainingSheet()
        {
            Root = UIKit.Div("training-sheet", "paper");
            Root.pickingMode = PickingMode.Position;
            Root.Add(UIKit.Text(Loc.T("TRAINING"), "section"));
            call = UIKit.Text("", "training-sheet__call");
            Root.Add(call);
            var scoreRow = UIKit.Div("training-sheet__score-row");
            score = UIKit.Text("0", "training-sheet__score");
            scoreRow.Add(score);
            pops = UIKit.Div("training-sheet__pops");
            pops.pickingMode = PickingMode.Ignore;
            scoreRow.Add(pops);
            Root.Add(scoreRow);
            flags = UIKit.Text("", "training-sheet__flags");
            Root.Add(flags);

            var keys = UIKit.Div("training-keys");
            keys.Add(UIKit.KeyRow("Space", "Tap", Loc.T("Flag the line being said")));
            keys.Add(UIKit.KeyRow("1  2", "Tap", Loc.T("Answer what the caller asks")));
            Root.Add(keys);

            var buttons = UIKit.Div("training-sheet__buttons");
            callBack = Button("C", Loc.T("Call back"), () => CallBackClicked?.Invoke(), "btn--blue");
            hangUp = Button("H", Loc.T("Hang up"), () => HangUpClicked?.Invoke(), "btn--red");
            buttons.Add(callBack);
            buttons.Add(hangUp);
            Root.Add(buttons);
            SetCall(0, 0);
            SetScore(0);
            SetFlags(0);
            SetCallActive(false);
        }

        static Button Button(string key, string label, Action onClick, string kind)
        {
            var b = new Button(() =>
            {
                Sfx.Play(Sfx.Click, 0.5f);
                onClick();
            }) { focusable = false };
            b.AddToClassList("btn");
            b.AddToClassList(kind);
            b.AddToClassList("training-btn");
            b.Add(UIKit.Text(key, "training-btn__key"));
            b.Add(UIKit.Text(label, "training-btn__text"));
            return b;
        }

        public void SetCall(int number, int total) =>
            call.text = number <= 0 ? Loc.F("{0} calls", total) : Loc.F("Call {0} of {1}", number, total);

        public void SetScore(int value) => score.text = value.ToString("N0", CultureInfo.InvariantCulture);

        public void SetFlags(int caught) => flags.text = Loc.F("Red flags caught: {0}", caught);

        /// <summary>The buttons work while a call is on.</summary>
        public void SetCallActive(bool on)
        {
            callBack.SetEnabled(on);
            hangUp.SetEnabled(on);
        }

        /// <summary>Points that float up beside the score.</summary>
        public void Pop(int points)
        {
            var pop = UIKit.Text(points > 0 ? "+" + points : points.ToString(CultureInfo.InvariantCulture), "training-pop", points > 0 ? "training-pop--good" : "training-pop--bad");
            pop.pickingMode = PickingMode.Ignore;
            pops.Add(pop);
            pop.schedule.Execute(() => pop.AddToClassList("training-pop--up")).ExecuteLater(30);
            pop.schedule.Execute(() => pop.RemoveFromHierarchy()).ExecuteLater(1300);
        }
    }

    /// <summary>The card before the first call: what the session is and the four keys.</summary>
    public class TrainingStartCard
    {
        public VisualElement Root { get; }

        /// <param name="cost">What flagging an ordinary line costs.</param>
        public TrainingStartCard(int calls, int cost, Action onStart)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "training-card");
            box.Add(UIKit.Text(Loc.T("TRAINING"), "section"));
            box.Add(UIKit.Text(Loc.F("{0} calls back to back", calls), "training-card__title"));
            box.Add(UIKit.Balanced(UIKit.Text(Loc.T("Some are scams and some are real. Catch the red flags while the caller is still talking, and refuse what a scammer asks for."), "modal__text")));
            var keys = UIKit.Div("training-keys", "training-keys--card");
            keys.Add(UIKit.KeyRow("Space", "Tap", Loc.F("Flag the line being said, or click it: the sooner, the more points. Flagging an ordinary line costs {0}.", cost)));
            keys.Add(UIKit.KeyRow("1  2", "Tap", Loc.T("Answer what the caller asks before the timer runs out.")));
            keys.Add(UIKit.KeyRow("C", "Call back", Loc.T("Hang up and call back a number you choose.")));
            keys.Add(UIKit.KeyRow("H", "Hang up", Loc.T("Hang up at any moment.")));
            box.Add(keys);
            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Start"), onStart, "btn--green"));
            box.Add(buttons);
            Root.Add(box);
        }
    }

    /// <summary>Calling back: which number to dial. The one the caller gave, or one from a place the player trusts.</summary>
    public class CallbackPicker
    {
        public VisualElement Root { get; }

        public CallbackPicker(IReadOnlyList<CallbackOption> options, Action<int> pick)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "training-card", "training-pick");
            box.Add(UIKit.Text(Loc.T("CALL BACK"), "section"));
            box.Add(UIKit.Text(Loc.T("Which number do you call?"), "training-card__title"));
            for (int i = 0; i < options.Count; i++)
            {
                int index = i;
                var o = options[i];
                var b = new Button(() =>
                {
                    Sfx.Play(Sfx.Click, 0.5f);
                    pick(index);
                }) { focusable = false };
                b.AddToClassList("btn");
                b.AddToClassList("option");
                b.AddToClassList("training-number");
                b.Add(UIKit.Text((i + 1).ToString(), "option__key"));
                var col = UIKit.Div("grow");
                col.Add(UIKit.Text(o.number, "training-number__number"));
                col.Add(UIKit.Text(o.label, "training-number__label"));
                b.Add(col);
                box.Add(b);
            }
            Root.Add(box);
        }
    }

    public enum DebriefMark { Caught, Missed, Wrong }

    /// <summary>One line of the debrief: a red flag caught or missed, or an ordinary line flagged.</summary>
    public class DebriefLine
    {
        public DebriefMark mark;
        public string text;
        public string why;
        public float seconds;
        public int rule;
        public int points;
    }

    /// <summary>What the debrief after a call shows.</summary>
    public class DebriefInfo
    {
        public bool scam;
        public string title;
        public string outcome;
        public bool good;
        /// <summary>Points for how the call ended; the flags have theirs on each line.</summary>
        public int outcomePoints;
        /// <summary>The whole call's: its end and its flags.</summary>
        public int points;
        public readonly List<DebriefLine> lines = new List<DebriefLine>();
        public readonly List<int> rules = new List<int>();
        /// <summary>The rules this call had not come to when the player ended it.</summary>
        public readonly HashSet<int> ahead = new HashSet<int>();
        public string instead;
        /// <summary>A video call: the frame that <see cref="instead"/> speaks of, the hand in front of the face.</summary>
        public string still;
        /// <summary>Something that went wrong beyond the call itself (an earlier app took the call back), in red.</summary>
        public string note;
        public bool last;
    }

    /// <summary>
    /// The card after each call: the truth stamped, what the player did and its points, the whole call's points,
    /// every red flag said (caught with its time, or missed), the ordinary lines flagged, the rules and what to
    /// do instead.
    /// </summary>
    public class DebriefCard
    {
        public VisualElement Root { get; }
        readonly Label next;
        readonly bool last;

        public DebriefCard(DebriefInfo info, Action onNext)
        {
            last = info.last;
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "training-card", "debrief");
            var head = UIKit.Div("debrief__head");
            var stamp = UIKit.Text(Loc.T(info.scam ? "SCAM" : "REAL"), "stamp", info.scam ? "stamp--red" : "stamp--green", "debrief__stamp");
            stamp.style.rotate = new Rotate(-5f);
            stamp.schedule.Execute(() =>
            {
                stamp.AddToClassList("stamp--down");
                Sfx.Play(Sfx.Stamp);
            }).ExecuteLater(250);
            head.Add(stamp);
            var titles = UIKit.Div("grow");
            titles.Add(UIKit.Text(info.title, "training-card__title"));
            titles.Add(UIKit.Text(info.outcomePoints != 0 ? $"{info.outcome} ({Points(info.outcomePoints)})" : info.outcome,
                                  "debrief__outcome", info.good ? "t-green" : "t-red"));
            head.Add(titles);
            var total = UIKit.Div("debrief__total");
            total.Add(UIKit.Text(Loc.T("This call"), "debrief__total-label"));
            total.Add(UIKit.Text(Points(info.points), "debrief__total-value"));
            head.Add(total);
            box.Add(head);

            if (info.lines.Count > 0)
            {
                // A long call (seven red flags) scrolls here, so the card stays on screen.
                var list = new ScrollView(ScrollViewMode.Vertical);
                list.AddToClassList("debrief__lines");
                list.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                foreach (var l in info.lines)
                    list.Add(Line(l));
                box.Add(list);
            }
            if (info.rules.Exists(TrainingRules.Valid))
                box.Add(UIKit.Text(Loc.T("THE FINANCIAL SUPERVISORY SERVICE'S RULES"), "section", "debrief__whose"));
            foreach (int rule in info.rules)
                if (TrainingRules.Valid(rule))
                    box.Add(Rule(rule, info.ahead.Contains(rule) ? Loc.T("You ended the call before it came to this.") : null));
            if (!string.IsNullOrEmpty(info.note))
                box.Add(UIKit.Balanced(UIKit.Text(info.note, "debrief__note")));
            if (!string.IsNullOrEmpty(info.instead))
            {
                var instead = UIKit.Div("debrief__instead");
                if (info.still != null)
                {
                    var still = UIKit.Div("debrief__still");
                    UIKit.SetImage(still, UISkin.Tex(info.still));
                    instead.Add(still);
                }
                var words = UIKit.Div("grow");
                words.Add(UIKit.Balanced(UIKit.Text(info.instead, "debrief__instead-text")));
                instead.Add(words);
                box.Add(instead);
            }
            var foot = UIKit.Div("debrief__foot");
            next = UIKit.Text("", "debrief__next");
            foot.Add(next);
            foot.Add(UIKit.Btn(Loc.T(last ? "See results" : "Next call"), onNext, "btn--green"));
            box.Add(foot);
            Root.Add(box);
        }

        /// <summary>One of the ten rules, with a line about it when it needs one.</summary>
        public static VisualElement Rule(int rule, string about = null)
        {
            var row = UIKit.Div("debrief__rule");
            row.Add(UIKit.Text(Loc.F("Rule {0}", rule), "debrief__rule-no"));
            var col = UIKit.Div("grow");
            col.Add(UIKit.Balanced(UIKit.Text(TrainingRules.Text(rule), "debrief__rule-text")));
            if (!string.IsNullOrEmpty(about))
                col.Add(UIKit.Balanced(UIKit.Text(about, "debrief__rule-about")));
            row.Add(col);
            return row;
        }

        static string Points(int p) => p > 0 ? "+" + p : p.ToString(CultureInfo.InvariantCulture);

        static VisualElement Line(DebriefLine l)
        {
            var row = UIKit.Div("debrief__line", "debrief__line--" + l.mark.ToString().ToLowerInvariant());
            string tag = l.mark switch
            {
                DebriefMark.Caught => Loc.F("{0:0.0} s", l.seconds),
                DebriefMark.Missed => Loc.T("missed"),
                _ => Loc.T("not a red flag"),
            };
            row.Add(UIKit.Text(tag, "debrief__tag"));
            var col = UIKit.Div("grow");
            col.Add(UIKit.Balanced(UIKit.Text("\"" + l.text + "\"", "debrief__quote")));
            if (!string.IsNullOrEmpty(l.why))
                col.Add(UIKit.Balanced(UIKit.Text(l.why, "debrief__why")));
            row.Add(col);
            if (l.mark != DebriefMark.Missed)
                row.Add(UIKit.Text(Points(l.points), "debrief__points"));
            else if (TrainingRules.Valid(l.rule))
                row.Add(UIKit.Text(Loc.F("Rule {0}", l.rule), "debrief__points"));
            return row;
        }

        /// <summary>The seconds before the next call rings by itself.</summary>
        public void SetCountdown(int seconds) =>
            next.text = seconds > 0 ? Loc.F(last ? "Results in {0}" : "Next call in {0}", seconds) : "";
    }

    /// <summary>What the results at the end of a session show.</summary>
    public class ResultsInfo
    {
        /// <summary>Every call in its order: what it was, and what came of it.</summary>
        public readonly List<(string title, string outcome, bool good)> list = new List<(string, string, bool)>();
        public int score;
        public int calls;
        public int safe;
        public int scammed;
        public int falseAlarms;
        public int slow;
        public int calledScammers;
        public int noAnswer;
        public int flagsCaught;
        public int flagsHeard;
        public int wrongFlags;
        public float averageReaction;
        /// <summary>The kind of call to practise (none: nothing went wrong and no red flag was missed).</summary>
        public string weakest;
        /// <summary>Calls of that kind went wrong; false when only red flags were missed in them.</summary>
        public bool weakestFailed;
        /// <summary>The rule against that kind (0: none).</summary>
        public int weakestRule;
    }

    /// <summary>
    /// The end of a session: how many calls went well and which ones did not, the red flags, the weak spot with its
    /// rule, and what to do before the next real call (rule 10).
    /// </summary>
    public class ResultsCard
    {
        public VisualElement Root { get; }

        public ResultsCard(ResultsInfo r, Action again, Action menu, Func<bool> save)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "training-card", "results");
            box.Add(UIKit.Text(Loc.T("TRAINING"), "section"));
            var top = UIKit.Div("results__top");
            top.Add(UIKit.Text(Loc.F("{0} of {1} calls safe", r.safe, r.calls), "results__safe"));
            top.Add(UIKit.Text(Loc.F("{0} points", r.score.ToString("N0", CultureInfo.InvariantCulture)), "results__score"));
            box.Add(top);

            // Read down the first column, then the second.
            var calls = UIKit.Div("results__calls");
            int half = (r.list.Count + 1) / 2;
            VisualElement column = null;
            for (int i = 0; i < r.list.Count; i++)
            {
                if (i % half == 0)
                {
                    column = UIKit.Div("results__column", i > 0 ? "results__column--next" : null);
                    calls.Add(column);
                }
                var (title, outcome, good) = r.list[i];
                var row = UIKit.Div("results__call");
                row.Add(UIKit.Text((i + 1).ToString(CultureInfo.InvariantCulture), "results__n"));
                row.Add(UIKit.Balanced(UIKit.Text(title, "results__title")));
                row.Add(UIKit.Text(outcome, "results__outcome", good ? "t-green" : "t-red"));
                column.Add(row);
            }
            box.Add(calls);

            var stats = UIKit.Div("end-card__stats");
            stats.Add(Stat(Loc.T("Red flags caught"), Loc.F("{0} of {1}", r.flagsCaught, r.flagsHeard)));
            stats.Add(Stat(Loc.T("Time to flag, on average"), r.flagsCaught > 0 ? Loc.F("{0:0.0} s", r.averageReaction) : "-"));
            stats.Add(Stat(Loc.T("Ordinary lines flagged"), r.wrongFlags.ToString(CultureInfo.InvariantCulture)));
            box.Add(stats);
            if (r.calledScammers > 0)
                box.Add(UIKit.Balanced(UIKit.Text(Loc.F("Callbacks that reached the scammers: {0}. Call a number you already have, from a phone you trust.", r.calledScammers), "results__note")));
            if (r.noAnswer > 0)
                box.Add(UIKit.Text(Loc.F("Callbacks nobody answered: {0}. Try another number you already have.", r.noAnswer), "results__note"));
            if (!string.IsNullOrEmpty(r.weakest))
            {
                var weak = UIKit.Div("results__weak");
                weak.Add(UIKit.Text(Loc.F(r.weakestFailed ? "Weakest: {0}" : "Most red flags missed: {0}", r.weakest), "results__weak-kind"));
                if (TrainingRules.Valid(r.weakestRule))
                    weak.Add(UIKit.Balanced(UIKit.Text(Loc.F("Rule {0}", r.weakestRule) + ": " + TrainingRules.Text(r.weakestRule), "results__weak-rule")));
                box.Add(weak);
            }
            box.Add(UIKit.Text(Loc.T("BEFORE THE NEXT REAL CALL"), "section", "debrief__whose"));
            box.Add(DebriefCard.Rule(10, Loc.T("It blocks new loans and accounts in your name. Sign up at your bank or in its app.")));
            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Main menu"), menu));
            if (save != null)
                buttons.Add(UIKit.SaveBtn(Loc.T("Save results"), save, "btn--blue"));
            buttons.Add(UIKit.Btn(Loc.T("Play again"), again, "btn--green"));
            box.Add(buttons);
            Root.Add(box);
        }

        static VisualElement Stat(string label, string value)
        {
            var s = UIKit.Div("end-stat");
            s.Add(UIKit.Text(label, "end-stat__label"));
            s.Add(UIKit.Text(value, "end-stat__value"));
            return s;
        }
    }
}
