using System;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Along the top of the Story: the day's six beats with where Doyun is now, the money in the bank and the
    /// chaos meter. The clock is the HUD's own tag at the left.
    /// </summary>
    public class StoryBar
    {
        public VisualElement Root { get; }

        readonly List<VisualElement> nodes = new List<VisualElement>();
        readonly VisualElement money;
        readonly Label moneyLabel;
        readonly Label moneyValue;
        readonly VisualElement chaos;
        readonly VisualElement chaosFill;
        VisualElement note;

        public StoryBar(IReadOnlyList<(string time, string label)> beats)
        {
            Root = UIKit.Div("story-top");
            var path = UIKit.Div("story-path");
            foreach (var (time, label) in beats)
            {
                var node = UIKit.Div("story-path__node");
                node.Add(UIKit.Div("story-path__dot"));
                node.Add(UIKit.Text(time, "story-path__time"));
                node.Add(UIKit.Text(label, "story-path__label"));
                nodes.Add(node);
                path.Add(node);
            }
            Root.Add(path);

            var side = UIKit.Div("story-state");
            money = UIKit.Div("story-money");
            moneyLabel = UIKit.Text(Loc.T("Nuri Bank"), "story-state__label");
            moneyValue = UIKit.Text("", "story-money__value");
            money.Add(moneyLabel);
            money.Add(moneyValue);
            side.Add(money);
            chaos = UIKit.Div("story-chaos");
            chaos.Add(UIKit.Text(Loc.T("Chaos"), "story-state__label"));
            var bar = UIKit.Div("story-chaos__bar");
            chaosFill = UIKit.Div("story-chaos__fill");
            bar.Add(chaosFill);
            chaos.Add(bar);
            side.Add(chaos);
            Root.Add(side);
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
        }

        public void SetBeat(int now)
        {
            for (int i = 0; i < nodes.Count; i++)
            {
                nodes[i].EnableInClassList("story-path__node--done", i < now);
                nodes[i].EnableInClassList("story-path__node--now", i == now);
            }
        }

        /// <param name="change">What has just come in or gone out (0: nothing).</param>
        public void SetMoney(long balance, bool frozen, long change = 0)
        {
            moneyLabel.text = frozen ? Loc.T("Nuri Bank · frozen") : Loc.T("Nuri Bank");
            moneyValue.text = FactText.Won(balance);
            money.EnableInClassList("story-money--frozen", frozen);
            if (change != 0)
                Changed(money, (change > 0 ? "+" : "-") + FactText.Won(Math.Abs(change)), change > 0);
        }

        /// <param name="bump">It just changed: the meter jumps.</param>
        public void SetChaos(int value, bool bump, int change = 0)
        {
            chaosFill.style.width = Length.Percent(value);
            chaos.EnableInClassList("story-chaos--high", value >= 50);
            if (!bump)
                return;
            chaos.AddToClassList("story-chaos--bump");
            chaos.schedule.Execute(() => chaos.RemoveFromClassList("story-chaos--bump")).ExecuteLater(220);
            if (change != 0)
                Changed(chaos, (change > 0 ? "+" : "") + change, change < 0);
        }

        /// <summary>By how much a number changed: a small tag under it for as long as it takes to notice.</summary>
        static void Changed(VisualElement under, string text, bool good)
        {
            under.Q(className: "story-change")?.RemoveFromHierarchy();
            var tag = UIKit.Text(text, "story-change", good ? "story-change--good" : "story-change--bad");
            tag.pickingMode = PickingMode.Ignore;
            under.Add(tag);
            tag.schedule.Execute(() => tag.AddToClassList("story-change--on")).ExecuteLater(30);
            tag.schedule.Execute(() => tag.RemoveFromClassList("story-change--on")).ExecuteLater(3000);
            tag.schedule.Execute(tag.RemoveFromHierarchy).ExecuteLater(3400);
        }

        /// <summary>What the meter means, on a note under it, the first time it moves.</summary>
        public void Explain(string text)
        {
            note = UIKit.Div("story-note", "story-note--chaos");
            note.Add(UIKit.Balanced(UIKit.Text(text, "story-note__text")));
            note.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            Root.Add(note);
            note.schedule.Execute(() => note.AddToClassList("story-note--in")).ExecuteLater(500);
            note.schedule.Execute(() => note.RemoveFromClassList("story-note--in")).ExecuteLater(11000);
            note.schedule.Execute(DropNote).ExecuteLater(11600);
        }

        /// <summary>The raised phone has the note's place: the note moves aside, to its left.</summary>
        public void KeepClearOfPhone(bool up) => note?.EnableInClassList("story-note--beside", up);

        /// <summary>Takes the note away: the day goes on, and the phone's notices come up in its place.</summary>
        public void DropNote()
        {
            note?.RemoveFromHierarchy();
            note = null;
        }
    }

    /// <summary>
    /// The words of a scene, on paper along the lower edge: who speaks (portrait and name), the text as it is
    /// written out, and the choices. Thoughts are in Doyun's hand; what just happens has no name.
    /// </summary>
    public class StoryBox
    {
        public VisualElement Root { get; }
        public bool Typing => item != null;
        /// <summary>The writing takes a breath: at a comma or a full stop.</summary>
        public bool Resting => Typing && Time.time - lastLetter > 0.07f;
        public bool HasChoices => choices.childCount > 0;

        readonly VisualElement portrait;
        readonly Label name;
        readonly Label text;
        readonly Label more;
        readonly VisualElement choices;
        IVisualElementScheduledItem item;
        string full = "";
        /// <summary>The text has its breaks, or will have them in a moment.</summary>
        bool broken = true;
        float lastLetter;

        public StoryBox()
        {
            Root = UIKit.Div("story-box");
            portrait = UIKit.Portrait(null, "story-box__portrait");
            Root.Add(portrait);
            var col = UIKit.Div("story-box__col");
            name = UIKit.Text("", "story-box__name");
            col.Add(name);
            text = UIKit.Text("", "story-box__text");
            col.Add(text);
            choices = UIKit.Div("story-box__choices");
            col.Add(choices);
            Root.Add(col);
            more = UIKit.Text("▼", "story-box__more");
            Root.Add(more);
            SetVisible(false);
        }

        public void SetVisible(bool on) => Root.EnableInClassList("story-box--on", on);

        /// <param name="kind">"think", "narration" or null for speech.</param>
        /// <param name="pace">How many letters are there after so many seconds: <see cref="ReadingPace"/>, or the voice's (VoiceShape.Follow).</param>
        public void Say(string who, string portraitId, string line, string kind, Func<float, int> pace)
        {
            choices.Clear();
            name.text = who ?? "";
            name.Hide(string.IsNullOrEmpty(who));
            portrait.Hide(string.IsNullOrEmpty(portraitId));
            if (!string.IsNullOrEmpty(portraitId))
                UIKit.SetImage(portrait, UISkin.Tex(portraitId));
            Root.EnableInClassList("story-box--think", kind == "think");
            Root.EnableInClassList("story-box--narration", kind == "narration");
            more.RemoveFromClassList("story-box__more--on");
            Type(line, pace);
        }

        /// <summary>The pace of a line that is only read: quick, with a breath at its commas and full stops.</summary>
        public static Func<float, int> ReadingPace(string line)
        {
            const float Longest = 3f, Comma = 0.08f, Stop = 0.18f;
            var due = new float[line.Length];
            float t = 0f;
            for (int i = 0; i < line.Length; i++)
            {
                due[i] = t += Loc.Ko ? 1f / 30f : 1f / 55f;
                if (i + 1 < line.Length && char.IsWhiteSpace(line[i + 1]))
                    t += ".?!…".IndexOf(line[i]) >= 0 ? Stop : ",:;".IndexOf(line[i]) >= 0 ? Comma : 0f;
            }
            float squeeze = Mathf.Min(1f, Longest / Mathf.Max(0.01f, t));
            int n = 0;
            return seconds =>
            {
                while (n < due.Length && due[n] * squeeze <= seconds)
                    n++;
                return n;
            };
        }

        /// <summary>Writes the text out; the rest is there but clear, so the lines do not jump as they fill.</summary>
        void Type(string line, Func<float, int> pace)
        {
            Finish();
            full = LineBreaks.KeepTogether(line);
            broken = false;
            float elapsed = 0f;
            int ticks = 0, shown = 0;
            lastLetter = Time.time;
            text.style.maxWidth = StyleKeyword.Null;
            text.text = UIKit.HideAfter(full, 0);
            item = text.schedule.Execute(timer =>
            {
                // The first tick comes before the layout that gives the box its shape and hand for this speaker.
                // From the second on it has them: the lines break where a reader would pause.
                if (++ticks == 1)
                    return;
                if (ticks == 2)
                {
                    full = UIKit.Fitted(text, full);
                    broken = true;
                }
                elapsed += timer.deltaTime / 1000f * Time.timeScale;
                int n = pace(elapsed);
                if (n != shown)
                    lastLetter = Time.time;
                shown = n;
                if (n >= line.Length)
                    Finish();
                else
                    text.text = UIKit.HideAfter(full, n);
            }).Every(24);
        }

        /// <summary>All of the text at once.</summary>
        public void Finish()
        {
            item?.Pause();
            item = null;
            text.text = full;
            if (broken)
                return;
            // Cut short before the box had its shape for this speaker: the lines are broken once it has.
            broken = true;
            string said = full;
            text.schedule.Execute(() =>
            {
                if (full == said)
                    text.text = full = UIKit.Fitted(text, full);
            }).ExecuteLater(50);
        }

        /// <summary>The mark that says the player can go on.</summary>
        public void SetMore(bool on) => more.EnableInClassList("story-box__more--on", on);

        public void Ask(IReadOnlyList<string> options, Action<int> pick)
        {
            SetMore(false);
            choices.Clear();
            for (int i = 0; i < options.Count; i++)
            {
                int index = i;
                var b = new Button(() => pick(index)) { focusable = false };
                b.AddToClassList("btn");
                b.AddToClassList("option");
                b.AddToClassList("story-choice");
                b.Add(UIKit.Text((i + 1).ToString(), "option__key"));
                b.Add(UIKit.Text(options[i], "option__text"));
                choices.Add(b);
            }
        }

        public void ClearChoices() => choices.Clear();
    }

    /// <summary>The letter in the red envelope, held up to read.</summary>
    public class StoryLetter
    {
        public VisualElement Root { get; }

        public StoryLetter(string text)
        {
            Root = UIKit.Div("story-letter-shade");
            var paper = UIKit.Div("story-letter");
            paper.Add(UIKit.Div("story-letter__flap"));
            // A sentence to a line, as someone writes who wants to be understood at once.
            foreach (string line in text.Split('\n'))
                paper.Add(UIKit.Balanced(UIKit.Text(line, "story-letter__text")));
            paper.Add(UIKit.Text(Loc.T("Space  go on"), "story-letter__hint"));
            Root.Add(paper);
            Root.schedule.Execute(() => paper.AddToClassList("story-letter--in")).ExecuteLater(30);
        }
    }

    /// <summary>The black card between two beats: the hour and the place.</summary>
    public class StoryBeatCard
    {
        public VisualElement Root { get; }

        public StoryBeatCard(string time, string place)
        {
            Root = UIKit.Div("story-beat");
            Root.Add(UIKit.Text(time, "story-beat__time"));
            Root.Add(UIKit.Text(place, "story-beat__place"));
            // Presses do not go through to the room while the place changes behind it.
            Root.pickingMode = PickingMode.Position;
        }

        public void SetShown(bool on) => Root.EnableInClassList("story-beat--on", on);
    }

    /// <summary>
    /// The recovery stage at the left edge: the time left, what to do, how much is gone, stopped or at risk, and why,
    /// until the calls made so far take that place; Done once the money is stopped. The calls are made from the
    /// phone's contacts.
    /// </summary>
    public class RecoverySheet
    {
        public VisualElement Root { get; }
        public event Action DoneClicked;

        readonly Label time;
        readonly VisualElement gone;
        readonly VisualElement safe;
        readonly Label lost;
        readonly Label left;
        readonly Label status;
        readonly VisualElement calls;
        readonly Label why;
        readonly Button done;

        /// <param name="contacts">How many people can be called: number keys 1 to this one.</param>
        public RecoverySheet(string title, string intro, int contacts)
        {
            Root = UIKit.Div("story-recovery", "paper");
            Root.Add(UIKit.Text(title, "section"));
            time = UIKit.Text("", "story-recovery__time");
            Root.Add(time);
            // What to do, right under the clock that asks for it.
            status = UIKit.Balanced(UIKit.Text(Loc.F("Call from Contacts, or press 1 to {0}.", contacts), "story-recovery__status"));
            Root.Add(status);
            var bar = UIKit.Div("story-recovery__bar");
            gone = UIKit.Div("story-recovery__gone");
            safe = UIKit.Div("story-recovery__safe");
            bar.Add(gone);
            bar.Add(safe);
            Root.Add(bar);
            var legend = UIKit.Div("story-recovery__legend");
            lost = UIKit.Text("", "story-recovery__lost");
            left = UIKit.Text("", "story-recovery__left");
            legend.Add(lost);
            legend.Add(left);
            Root.Add(legend);
            why = UIKit.Balanced(UIKit.Text(intro, "story-recovery__intro"));
            Root.Add(why);
            calls = UIKit.Div("story-recovery__calls");
            calls.Hide(true);
            Root.Add(calls);
            done = UIKit.Btn(Loc.T("Done"), () => DoneClicked?.Invoke(), "btn--green");
            Root.Add(done);
            SetDone(false);
        }

        public void SetTime(float seconds, bool urgent)
        {
            int s = Mathf.CeilToInt(Mathf.Max(0f, seconds));
            time.text = $"{s / 60}:{s % 60:00}";
            time.EnableInClassList("story-recovery__time--urgent", urgent);
        }

        public void SetMoney(long atRisk, long lostNow, bool stopped)
        {
            float part = atRisk > 0 ? (float)((double)lostNow / atRisk) : 0f;
            gone.style.width = Length.Percent(part * 100f);
            safe.style.width = Length.Percent(stopped ? (1f - part) * 100f : 0f);
            lost.text = Loc.F("Lost {0}", FactText.Won(lostNow));
            left.text = Loc.F(stopped ? "Stopped {0}" : "At risk {0}", FactText.Won(atRisk - lostNow));
        }

        /// <param name="tone">"good", "bad" or null.</param>
        public void SetStatus(string text, string tone = null)
        {
            status.text = LineBreaks.KeepTogether(text);
            status.EnableInClassList("story-recovery__status--good", tone == "good");
            status.EnableInClassList("story-recovery__status--bad", tone == "bad");
        }

        /// <summary>A call that has been made: who, and what came of it. Somebody called again moves to the end of the list.</summary>
        /// <param name="tone">"good" (the money stops), "told" (someone knows) or null (nobody there).</param>
        public void AddCall(string who, string outcome, string tone)
        {
            why.Hide(true);
            calls.Hide(false);
            calls.Children().FirstOrDefault(c => (string)c.userData == who)?.RemoveFromHierarchy();
            var row = UIKit.Div("story-recovery__call");
            row.userData = who;
            row.Add(UIKit.Div("story-recovery__dot", tone != null ? "story-recovery__dot--" + tone : null));
            row.Add(UIKit.Balanced(UIKit.Text($"<b>{who}:</b> {outcome}", "story-recovery__outcome")));
            calls.Add(row);
        }

        /// <summary>The way on is not there until somebody has been called.</summary>
        public void SetDone(bool on) => done.Hide(!on);
    }

    /// <summary>The clock running back from 23:40 to the same morning.</summary>
    public class StoryRewind
    {
        public VisualElement Root { get; }
        readonly Label clock;
        readonly Label text;

        public StoryRewind()
        {
            Root = UIKit.Div("story-rewind");
            clock = UIKit.Text("23:40", "story-rewind__clock");
            Root.Add(clock);
            text = UIKit.Balanced(UIKit.Text("", "story-rewind__text"), true);
            Root.Add(text);
            Root.schedule.Execute(() => Root.AddToClassList("story-rewind--on")).ExecuteLater(20);
        }

        public void SetClock(string time) => clock.text = time;

        public void SetText(string line)
        {
            text.text = line;
            text.AddToClassList("story-rewind__text--on");
        }
    }

    /// <summary>The card before the chapter: what it is, and the keys.</summary>
    public class StoryStartCard
    {
        public VisualElement Root { get; }

        public StoryStartCard(Action onStart, Action onMenu)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "story-card");
            box.Add(UIKit.Text(Loc.T("STORY · CHAPTER 1"), "section"));
            box.Add(UIKit.Text(Loc.T("Payday"), "story-card__title"));
            box.Add(UIKit.Balanced(UIKit.Text(Loc.T("Doyun is 25 and the only one bringing money home. Today is payday."), "modal__text")));
            var keys = UIKit.Div("training-keys", "training-keys--card");
            keys.Add(UIKit.KeyRow(Loc.T("Space"), "Tap", Loc.T("Go on. A click does the same.")));
            keys.Add(UIKit.KeyRow("1 - 4", "Tap", Loc.T("Choose. What you choose stays with you.")));
            keys.Add(UIKit.KeyRow("Tab", "Your phone", Loc.T("Your phone: chats, contacts, the bank and CheckFirst.")));
            keys.Add(UIKit.KeyRow(Loc.T("Drag"), "Drag", Loc.T("Look around.")));
            box.Add(keys);
            box.Add(UIKit.Text(Loc.T("About 15 minutes, with sound."), "story-card__note"));
            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Main menu"), onMenu));
            buttons.Add(UIKit.Btn(Loc.T("Start"), onStart, "btn--green"));
            box.Add(buttons);
            Root.Add(box);
        }
    }

    /// <summary>The end of the chapter: how the day went, and the two questions of the January test.</summary>
    public class StoryEndCard
    {
        public VisualElement Root { get; }

        /// <param name="stats">How the day went: each with what it was, how it ended and why.</param>
        /// <param name="answer">Called with "chapter2", "suspect" or "notes" and the answer as shown.</param>
        public StoryEndCard(IReadOnlyList<(string label, string value, string why)> stats, Action<string, string> answer, Func<bool> save, Action again, Action menu)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "story-card", "story-end");
            box.Add(UIKit.Text(Loc.T("CHAPTER 1 · PAYDAY"), "section"));
            box.Add(UIKit.Text(Loc.T("The scammers know what you did."), "story-card__title"));
            box.Add(UIKit.Balanced(UIKit.Text(Loc.T("Chapter 2 starts on the same morning. The scams will not come back the same way."), "modal__text")));
            var grid = UIKit.Div("story-end__grid");
            foreach (var (label, value, why) in stats)
            {
                var cell = UIKit.Div("story-end__cell");
                cell.Add(UIKit.Text(label, "story-end__label"));
                cell.Add(UIKit.Text(value, "story-end__value"));
                cell.Add(UIKit.Balanced(UIKit.Text(why, "story-end__why")));
                grid.Add(cell);
            }
            box.Add(grid);
            // How the day went above; what the player is asked in a box of its own.
            var asks = UIKit.Div("story-end__asks");
            asks.Add(UIKit.Text(Loc.T("TWO QUESTIONS FROM THE PEOPLE WHO MAKE THIS GAME"), "section"));
            asks.Add(Question(Loc.T("Do you want to play chapter 2?"), "chapter2", answer, Loc.T("Yes, now"), Loc.T("Maybe later"), Loc.T("No")));
            asks.Add(Question(Loc.T("Who do you think is feeding the scammers?"), "suspect", answer,
                              Loc.T("Taemin"), Loc.T("Ms. Seo"), Loc.T("Manager Oh"), Loc.T("Arin"), Loc.T("No idea")));
            var notes = new TextField { multiline = true };
            notes.AddToClassList("story-end__notes");
            notes.textEdition.placeholder = Loc.T("Anything confusing, or anything you loved? (optional)");
            notes.RegisterValueChangedCallback(e => answer("notes", e.newValue));
            asks.Add(notes);
            box.Add(asks);
            box.Add(UIKit.Text(Loc.T("\"Save results\" writes your choices and answers to a file for the people who make this game. Nothing is sent by itself."), "story-card__note"));
            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Main menu"), menu));
            buttons.Add(UIKit.SaveBtn(Loc.T("Save results"), save, "btn--blue"));
            buttons.Add(UIKit.Btn(Loc.T("Play again"), again, "btn--green"));
            box.Add(buttons);
            Root.Add(box);
        }

        static VisualElement Question(string text, string key, Action<string, string> answer, params string[] options)
        {
            var q = UIKit.Div("story-end__question");
            q.Add(UIKit.Text(text, "story-end__ask"));
            var row = UIKit.Div("story-end__row");
            foreach (string o in options)
            {
                string option = o;
                Button b = null;
                b = UIKit.Btn(option, () =>
                {
                    row.Query<Button>().ForEach(x => x.EnableInClassList("btn--amber", x == b));
                    answer(key, option);
                }, "story-end__answer");
                row.Add(b);
            }
            q.Add(row);
            return q;
        }
    }
}
