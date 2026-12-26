using System.Collections.Generic;
using System.Text.RegularExpressions;
using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The case notebook at the left edge, from the moment the phone rings: who is calling; then each
    /// claim as the caller makes it, with an empty place until the player stamps it TRUE or FALSE, and
    /// under it what the player circled about it. What they want, and the case's name, are
    /// written in once the caller has said so (<see cref="OpenCase"/>). N folds it. One claim at a time is
    /// open, with its notes and the buttons that judge it: the one just given something, the one clicked, the
    /// one the guide asks about, or the next to judge once a stamp has landed. The others show their words,
    /// and how much is filed under them or where to look. The words of a claim that is longer than the page
    /// stay at its top, and a claim that is scrolled out of the page is named on a strip at that edge.
    /// On a Write day it starts with three empty lines that the player fills by clicking the
    /// caller's lines in the transcript (<see cref="Pinnable"/>).
    /// </summary>
    public class NotebookView
    {
        public VisualElement Root { get; }
        public bool Folded { get; private set; }

        readonly CaseNotebook notebook;
        readonly CaseInfo info;
        readonly VisualElement body;
        readonly Label title;
        readonly VisualElement facts;
        readonly ScrollView scroll;
        readonly VisualElement claimsBox;
        readonly Label empty;
        readonly Label full;
        readonly Label rule;
        readonly Label foldKey;
        readonly Dictionary<string, List<MarkPlace>> hints;
        /// <summary>
        /// Where the page is gliding: nowhere, to a whole line (its foot, where the stamps are, if it is taller than the
        /// page), to a line's own words, to the top with the case, or to the end.
        /// </summary>
        enum Aim { None, Line, Words, Top, End }

        /// <summary>The claims on the page: what each line shows, in order.</summary>
        readonly List<(NoteEntry entry, VisualElement box)> lines = new List<(NoteEntry entry, VisualElement box)>();
        readonly More above, below;
        NoteEntry fresh;
        /// <summary>The one claim that shows its notes and the buttons that judge it.</summary>
        NoteEntry opened;
        /// <summary>The claim stamped a moment ago: it stays open until the stamp has landed.</summary>
        NoteEntry landing;
        IVisualElementScheduledItem folds;
        /// <summary>The claim the guide asks to judge now.</summary>
        string asked;
        /// <summary>The line the page is gliding to, and how long it still waits before it moves.</summary>
        NoteEntry toward;
        float glideIn;
        Aim aim;
        IVisualElementScheduledItem glide;
        IVisualElementScheduledItem fullItem;
        /// <summary>The texts and the notes on the page, and the claims' words made short: looked up once after the page is written.</summary>
        List<TextElement> texts;
        List<VisualElement> pins;
        readonly Dictionary<NoteEntry, string> brief = new Dictionary<NoteEntry, string>();

        public NotebookView(CaseNotebook notebook, int day, CaseInfo info, CallerInfo caller, string callerTitle, Dictionary<string, List<MarkPlace>> hints)
        {
            this.notebook = notebook;
            this.info = info;
            this.hints = hints ?? new Dictionary<string, List<MarkPlace>>();
            Root = UIKit.Div("notebook");

            var head = UIKit.Div("notebook__head");
            head.Add(UIKit.Text(Loc.F("CASE #{0:00}", day), "notebook__tab"));
            head.Add(UIKit.Text(Loc.T("NOTEBOOK"), "notebook__label"));
            foldKey = UIKit.Text("N", "notebook__key");
            head.Add(foldKey);
            head.RegisterCallback<ClickEvent>(e =>
            {
                Toggle();
                e.StopPropagation();
            });
            head.tooltip = Loc.T("Fold or open the notebook (N)");
            Root.Add(head);

            body = UIKit.Div("notebook__body");
            scroll = new ScrollView(ScrollViewMode.Vertical);
            scroll.AddToClassList("notebook__scroll");
            scroll.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            var c = scroll.contentContainer;
            title = UIKit.Text(Loc.T("New case"), "notebook__title");
            c.Add(title);
            facts = UIKit.Div("notebook__facts");
            facts.Add(Fact(Loc.T("Caller"), $"{callerTitle}\n{caller.number}"));
            c.Add(facts);
            if (notebook.WritesOwn)
                c.Add(UIKit.Balanced(UIKit.Text(Loc.T("Write down what the caller claims: click their lines in the transcript."), "notebook__write")));
            claimsBox = UIKit.Div("notebook__claims");
            c.Add(claimsBox);
            empty = UIKit.Text(Loc.T("Listen: what the caller claims goes here."), "notebook__empty");
            c.Add(empty);
            full = UIKit.Text(Loc.T("Three lines at most. Take one out first."), "notebook__full");
            full.Hide(true);
            c.Add(full);
            rule = UIKit.Balanced(UIKit.Text(Loc.T("One false claim is enough to hang up."), "notebook__rule"));
            c.Add(rule);
            body.Add(scroll);
            above = new More("nb-more--up", "▲", (entry, words) => GlideTo(entry, 0, entry == null ? Aim.Top : words ? Aim.Words : Aim.Line));
            below = new More("nb-more--down", "▼", (entry, words) => GlideTo(entry, 0, entry == null ? Aim.End : Aim.Line));
            above.RegisterCallback<GeometryChangedEvent>(_ => ShowMore());
            body.Add(above);
            body.Add(below);
            Root.Add(body);
            scroll.verticalScroller.valueChanged += _ => ShowMore();
            scroll.contentViewport.RegisterCallback<GeometryChangedEvent>(_ => ShowMore());
            scroll.contentContainer.RegisterCallback<GeometryChangedEvent>(_ => ShowMore());
            // The player's own scrolling comes first: the wheel, the scroll bar, a finger on the page.
            scroll.RegisterCallback<WheelEvent>(_ => aim = Aim.None, TrickleDown.TrickleDown);
            scroll.RegisterCallback<PointerDownEvent>(_ => aim = Aim.None, TrickleDown.TrickleDown);
            // The strips lie over the page: the wheel turns it under them too.
            foreach (var strip in new[] { above, below })
                strip.RegisterCallback<WheelEvent>(e =>
                {
                    aim = Aim.None;
                    scroll.scrollOffset += new Vector2(0f, e.delta.y * scroll.mouseWheelScrollSize);
                    e.StopPropagation();
                });

            notebook.Changed += Rebuild;
            notebook.EntryAdded += Flash;
            notebook.MarkFiled += f => Flash(notebook.EntryFor(f.def, opened));
            notebook.Full += ShowFull;
            Root.RegisterCallback<DetachFromPanelEvent>(_ =>
            {
                notebook.Changed -= Rebuild;
                notebook.EntryAdded -= Flash;
                notebook.Full -= ShowFull;
            });
            Rebuild();
        }

        /// <summary>The caller has made the ask: the case gets its name, and what they want and by when.</summary>
        public void OpenCase()
        {
            if (title.text == info.caseTitle)
                return;
            title.text = info.caseTitle;
            // By when is on the clock right above the notebook.
            facts.Add(Fact(Loc.T("Wants"), info.ask));
            texts = null;
            facts.AddToClassList("notebook__facts--fresh");
            facts.schedule.Execute(() => facts.RemoveFromClassList("notebook__facts--fresh")).ExecuteLater(1400);
        }

        /// <summary>A pin was refused: says why for a few seconds.</summary>
        void ShowFull()
        {
            if (Folded)
                SetFolded(false);
            full.Hide(false);
            fullItem?.Pause();
            fullItem = full.schedule.Execute(() => full.Hide(true));
            fullItem.ExecuteLater(3000);
            // It stands under the claims.
            GlideTo(null, 60, Aim.End);
        }

        static VisualElement Fact(string label, string value)
        {
            var row = UIKit.Div("notebook__fact");
            row.Add(UIKit.Text(label, "notebook__fact-label"));
            row.Add(UIKit.Balanced(UIKit.Text(LineBreaks.KeepTogether(value, wide: true), "notebook__fact-value")));
            return row;
        }

        public void Toggle() => SetFolded(!Folded);

        public void SetFolded(bool folded)
        {
            Folded = folded;
            Root.EnableInClassList("notebook--folded", folded);
            Sfx.Play(Sfx.Paper, 0.4f);
        }

        /// <summary>The guide asks about this claim (null: about none): it opens, lights up and comes into view.</summary>
        public void Ask(string claimId)
        {
            if (asked == claimId)
                return;
            asked = claimId;
            var entry = asked == null ? null : lines.Find(l => l.entry.claim?.id == asked).entry;
            if (entry != null)
                opened = entry;
            Rebuild();
            if (entry == null)
                return;
            if (Folded)
                SetFolded(false);
            GlideTo(entry, 350);
        }

        // ---------------------------------------------------------------- moving through the page

        /// <summary>Scrolls to a line in one smooth move, after a moment.</summary>
        void GlideTo(NoteEntry entry, long afterMs, Aim at = Aim.Line)
        {
            if (entry == null && (at == Aim.Line || at == Aim.Words))
                return;
            aim = at;
            toward = entry;
            glideIn = afterMs / 1000f;
            glide ??= scroll.schedule.Execute(Glide).Every(10);
            glide.Resume();
        }

        void Glide(TimerState timer)
        {
            // Folded, or opened a moment ago: the page has no size to move in.
            if (Folded || !(scroll.contentViewport.layout.height > 1f))
                return;
            float dt = Mathf.Min(timer.deltaTime / 1000f, 0.05f);
            // Not while a stamp is landing: its claim folds up right after, and everything below it moves.
            if (aim != Aim.None && ((glideIn -= dt) > 0f || landing != null))
                return;
            float now = scroll.scrollOffset.y, to = Place(now);
            if (float.IsNaN(to))
                return;
            if (Mathf.Abs(to - now) < 0.5f)
            {
                aim = Aim.None;
                toward = null;
                glide.Pause();
                return;
            }
            scroll.scrollOffset = new Vector2(0f, Mathf.Abs(to - now) < 2f ? to : Mathf.Lerp(now, to, 1f - Mathf.Exp(-9f * dt)));
        }

        /// <summary>
        /// Where the page has to stand for what it glides to. For a whole line it moves no farther than needed; a line taller
        /// than the page shows its foot, where the stamps are. NaN: the lines have just been written again and have no place yet.
        /// </summary>
        float Place(float now)
        {
            // Clear of the strips at the page's edges.
            const float Edge = 38f;
            float page = scroll.contentViewport.layout.height;
            float end = Mathf.Max(0f, scroll.contentContainer.layout.height - page);
            if (aim == Aim.Top || aim == Aim.End)
                return aim == Aim.Top ? 0f : end;
            var box = lines.Find(l => l.entry == toward).box;
            if (aim == Aim.None || box == null)
                return now;
            var (top, bottom) = Span(box);
            if (float.IsNaN(bottom))
                return float.NaN;
            if (aim == Aim.Words)
                return Mathf.Min(top, end);
            bool tall = bottom - top > page - 2f * Edge;
            float to = tall || bottom + Edge > now + page ? bottom + Edge - page
                     : top - Edge < now ? top - Edge : now;
            // This close to its end the page goes all the way: the rule at its foot is not cut in half.
            if (end - to < 80f && (tall || top - Edge >= end))
                to = end;
            return Mathf.Clamp(to, 0f, end);
        }

        /// <summary>From where to where a line stands on the page, before scrolling.</summary>
        (float top, float bottom) Span(VisualElement box)
        {
            float top = claimsBox.layout.y + box.layout.y;
            return (top, top + box.layout.height);
        }

        /// <summary>
        /// The strips at the page's edges. At the top: the words of the claim the page is in, once they have been scrolled
        /// out while its notes and stamps are still to be seen; or else the nearest claim whose stamps are above the page, or
        /// the case. At the bottom: the nearest claim whose stamps are below, or that something else is (the lines still
        /// empty, notes without a claim). A strip is as high as it takes to cut no line of text in half.
        /// </summary>
        void ShowMore()
        {
            // The strips cover at least this much of the page; a claim's row of stamps is this far from its foot.
            const float Strip = 32f, Stamps = 40f;
            float page = scroll.contentViewport.layout.height, now = scroll.scrollOffset.y;
            NoteEntry up = null, down = null, within = null;
            bool more = false;
            if (page > 0f && lines.Count > 0)
            {
                float foot = now + page;
                more = now > 6f;
                if (Span(lines[lines.Count - 1].box).bottom > foot + 1f)
                    foot -= Strip;
                foreach (var (entry, box) in lines)
                {
                    var (top, bottom) = Span(box);
                    if (more && top + 6f < now && bottom - Stamps - Strip > now + Strip)
                        within = entry;
                    if (bottom - Stamps < now + Strip && more)
                        up = entry;
                    else if (down == null && bottom > foot + 1f)
                        down = entry;
                }
            }
            float strip = Strip;
            if (within != null)
                strip = above.SetWords(Number(within), Brief(within), within, asked != null && within.claim?.id == asked);
            else
                above.Set(up != null ? Loc.F("Claim {0}", Number(up)) : more ? Loc.T("The case") : null, up);
            bool rest = down == null && page > 0f && claimsBox.childCount > lines.Count && claimsBox.layout.yMax > now + page + 12f;
            below.Set(down != null ? Loc.F("Claim {0}", Number(down)) : rest ? Loc.T("More") : null, down);
            // The rule at the foot is there as a whole or not at all.
            rule.style.opacity = page > 0f && claimsBox.layout.height > 0f && rule.layout.yMax > now + page + 1f ? 0f : 1f;
            if (more)
                above.style.height = Mathf.Min(page / 3f, Clear(now + strip, up: false) - now);
            if (down != null || rest)
                below.style.height = Mathf.Min(page / 3f, now + page - Clear(now + page - Strip, up: true));
        }

        /// <summary>The first words of a claim, for a folded one and for the strip.</summary>
        string Brief(NoteEntry entry)
        {
            if (!brief.TryGetValue(entry, out string words))
                brief[entry] = words = Brief(entry.Quotes[0]);
            return words;
        }

        /// <summary>The place nearest to this one on the page, up or down from it, where no line of text and no button is cut.</summary>
        float Clear(float place, bool up)
        {
            texts ??= scroll.contentContainer.Query<TextElement>().ToList();
            if (pins == null)
            {
                pins = scroll.contentContainer.Query(className: "nb-pin").ToList();
                pins.Add(facts);
            }
            for (int again = 0; again < 4; again++)
            {
                float before = place;
                // No sliver of white paper either: a note's, or the case's.
                const float Rim = 14f;
                foreach (var pin in pins)
                {
                    var at = pin.ChangeCoordinatesTo(scroll.contentContainer, new Rect(0f, 0f, pin.layout.width, pin.layout.height));
                    if (up && place > at.yMin && place < at.yMin + Rim)
                        place = at.yMin;
                    else if (!up && place < at.yMax && place > at.yMax - Rim)
                        place = at.yMax;
                }
                foreach (var text in texts)
                {
                    if (string.IsNullOrEmpty(text.text) || text.resolvedStyle.display == DisplayStyle.None)
                        continue;
                    var at = text.ChangeCoordinatesTo(scroll.contentContainer, new Rect(0f, 0f, text.layout.width, text.layout.height));
                    if (float.IsNaN(at.height) || at.yMin >= place - 0.5f || at.yMax <= place + 0.5f)
                        continue;
                    // Between two lines of a longer text; a button or a stamp is one piece.
                    int rows = text is Label && text.childCount == 0 ? Mathf.Max(1, Mathf.RoundToInt(at.height / (text.resolvedStyle.fontSize * 1.25f))) : 1;
                    float row = at.height / rows, cut = (place - at.yMin) / row;
                    place = at.yMin + row * (up ? Mathf.Floor(cut + 0.02f) : Mathf.Ceil(cut - 0.02f));
                }
                if (Mathf.Abs(place - before) < 0.5f)
                    break;
            }
            return place;
        }

        int Number(NoteEntry entry) => lines.FindIndex(l => l.entry == entry) + 1;

        /// <summary>After a claim: the next one that can be judged and is not yet (null: none).</summary>
        NoteEntry NextToJudge(NoteEntry entry)
        {
            int at = lines.FindIndex(l => l.entry == entry);
            for (int i = 1; i < lines.Count; i++)
            {
                var next = lines[(at + i) % lines.Count].entry;
                if (next.claim != null && notebook.CanStamp(next.claim.id) && notebook.StampOf(next.claim.id) == Stamp.None)
                    return next;
            }
            return null;
        }

        /// <summary>
        /// A strip at an edge of the page: which way, and what is there ("Claim 1", or the case at the top); or the words of
        /// the claim the page is in.
        /// </summary>
        class More : VisualElement
        {
            readonly Label text, number, words;
            readonly VisualElement claim;
            readonly string arrow;
            NoteEntry entry;
            bool worded;
            /// <summary>The claim's words on the strip, and how high they are in how much room.</summary>
            string quoted;
            float room, high;

            public More(string edge, string arrow, System.Action<NoteEntry, bool> go)
            {
                this.arrow = arrow;
                AddToClassList("nb-more");
                AddToClassList(edge);
                text = UIKit.Text("", "nb-more__text");
                text.pickingMode = PickingMode.Ignore;
                Add(text);
                claim = UIKit.Div("nb-more__claim");
                claim.pickingMode = PickingMode.Ignore;
                claim.Add(number = UIKit.Text("", "nb-claim__n"));
                claim.Add(words = UIKit.Text("", "nb-more__words"));
                claim.Add(UIKit.Text(arrow, "nb-more__way"));
                foreach (var part in claim.Children())
                    part.pickingMode = PickingMode.Ignore;
                Add(claim);
                RegisterCallback<ClickEvent>(e =>
                {
                    Sfx.Play(Sfx.Paper, 0.3f);
                    go(entry, worded);
                    e.StopPropagation();
                });
                Set(null, null);
            }

            /// <summary>What the strip names (null: no strip), and the claim it leads to (null: the top of the page).</summary>
            public void Set(string what, NoteEntry entry)
            {
                this.entry = entry;
                this.Hide(what == null);
                Wear(false, false);
                if (what != null)
                    text.text = arrow + "  " + what;
            }

            /// <summary>The strip carries a claim's own words. Returns how high it has to be for them.</summary>
            public float SetWords(int number, string quote, NoteEntry entry, bool asked)
            {
                this.entry = entry;
                this.Hide(false);
                Wear(true, asked);
                this.number.text = number.ToString();
                // The page asks at every step it scrolls; before the first layout it gets one line, and more as soon as the strip has its width.
                if (quote != quoted || words.layout.width != room)
                {
                    quoted = quote;
                    room = words.layout.width;
                    words.text = room > 1f ? UIKit.Broken(words, LineBreaks.KeepTogether(quote)) : LineBreaks.KeepTogether(quote);
                    high = room > 1f ? words.MeasureTextSize(words.text, room, MeasureMode.Exactly, 0f, MeasureMode.Undefined).y : 0f;
                }
                return Mathf.Max(24f, high) + 10f;
            }

            void Wear(bool worded, bool asked)
            {
                this.worded = worded;
                text.Hide(worded);
                claim.Hide(!worded);
                EnableInClassList("nb-more--words", worded);
                EnableInClassList("nb-more--asked", asked);
            }
        }

        /// <summary>The line just added or just given evidence pops for a moment.</summary>
        void Flash(NoteEntry entry)
        {
            if (entry == null)
                return;
            fresh = opened = entry;
            // A full notebook scrolls: bring the line that just changed into view.
            GlideTo(entry, 60);
            Root.schedule.Execute(() =>
            {
                fresh = null;
                foreach (var e in claimsBox.Children())
                    e.RemoveFromClassList("nb-claim--fresh");
            }).ExecuteLater(700);
        }

        void Rebuild()
        {
            claimsBox.Clear();
            lines.Clear();
            brief.Clear();
            texts = null;
            pins = null;
            var entries = notebook.Entries;
            empty.Hide(entries.Count > 0 || notebook.WritesOwn);
            for (int i = 0; i < entries.Count; i++)
            {
                var box = Entry(i + 1, entries[i]);
                lines.Add((entries[i], box));
                claimsBox.Add(box);
            }
            if (notebook.WritesOwn)
                for (int i = entries.Count; i < CaseNotebook.MaxEntries; i++)
                    claimsBox.Add(Slot(i + 1, i == entries.Count));
            if (entries.Count < CaseNotebook.MaxEntries)
                full.Hide(true);
            var loose = notebook.Loose();
            if (loose.Count > 0)
            {
                var box = UIKit.Div("nb-claim", "nb-claim--loose");
                box.Add(UIKit.Text(Loc.T("Other notes"), "nb-claim__quote"));
                // On other days the caller has yet to say it; here the player has yet to write it down.
                if (notebook.WritesOwn)
                    box.Add(UIKit.Balanced(UIKit.Text(Loc.T("What did the caller say about this? Write that line down."), "nb-claim__hint", "nb-claim__hint--loose")));
                foreach (var f in loose)
                    box.Add(Filed(f));
                claimsBox.Add(box);
            }
        }

        /// <summary>
        /// One numbered line: the claim (or the pinned line) and its stamp or an empty place for it. With nothing filed
        /// under it, it says where to check it (on easier days). Else it is open, with what was circled for it and the stamp
        /// buttons, or folded up to how much there is. A pinned line that claims nothing checkable says so at once.
        /// </summary>
        VisualElement Entry(int number, NoteEntry entry)
        {
            string claimId = entry.claim?.id;
            var stamp = claimId != null ? notebook.StampOf(claimId) : Stamp.None;
            var filed = claimId != null ? notebook.FiledUnder(claimId) : new List<FiledMark>();
            bool wanted = asked != null && claimId == asked;
            bool folded = filed.Count > 0 && entry != opened && entry != landing && !(wanted && stamp == Stamp.None);
            var box = UIKit.Div("nb-claim", "nb-claim--entry", wanted ? "nb-claim--asked" : null);
            if (entry == fresh)
                box.AddToClassList("nb-claim--fresh");
            var top = UIKit.Div("nb-claim__top");
            top.Add(UIKit.Text(number.ToString(), "nb-claim__n"));
            var words = UIKit.Div("nb-claim__words");
            foreach (string quote in entry.Quotes)
            {
                words.Add(UIKit.Balanced(UIKit.Text(folded ? Brief(entry) : quote, "nb-claim__quote")));
                if (folded)
                    break;
            }
            top.Add(words);
            box.Add(top);

            if (claimId != null)
            {
                var mark = stamp == Stamp.True ? UIKit.Text(Loc.T("TRUE"), "stamp", "stamp--green", "stamp--down", "nb-claim__stamp")
                         : stamp == Stamp.False ? UIKit.Text(Loc.T("FALSE"), "stamp", "stamp--red", "stamp--down", "nb-claim__stamp")
                         : UIKit.Text("?", "nb-claim__unknown");
                mark.pickingMode = PickingMode.Ignore;
                mark.style.whiteSpace = WhiteSpace.NoWrap;
                box.Add(mark);
            }

            if (filed.Count > 0)
            {
                // Folded, it opens wherever it is clicked. Open, only its own words fold it: a click that just misses a stamp does nothing.
                var fold = folded ? box : top;
                fold.AddToClassList("nb-claim--folds");
                fold.RegisterCallback<ClickEvent>(e =>
                {
                    if (entry == landing)
                        return;
                    opened = folded ? entry : null;
                    Sfx.Play(Sfx.Paper, 0.3f);
                    Rebuild();
                    if (folded)
                        GlideTo(entry, 30);
                    e.StopPropagation();
                });
            }
            if (folded)
            {
                string notes = "▼  " + (filed.Count == 1 ? Loc.T("1 note") : Loc.F("{0} notes", filed.Count));
                box.Add(UIKit.Text(stamp == Stamp.None ? $"{notes}  ·  {Loc.T("true or false?")}" : notes, "nb-claim__more"));
                return box;
            }

            bool hinted = notebook.help == NotebookHelp.Guided || notebook.help == NotebookHelp.Hints;
            List<MarkPlace> places = null;
            hinted = hinted && stamp == Stamp.None && claimId != null && hints.TryGetValue(claimId, out places) && places.Count > 0;
            if (hinted)
            {
                var names = new List<string>();
                foreach (var p in places)
                    names.Add($"<nobr>{PlaceName(p)}</nobr>");
                box.Add(UIKit.Balanced(UIKit.Text(Loc.T("Check: ") + string.Join(", ", names), "nb-claim__hint")));
            }

            foreach (var f in filed)
                box.Add(Filed(f));

            // Nothing to judge it by yet, and the line above says where to look.
            if (filed.Count == 0 && hinted)
                return box;
            var row = UIKit.Div("nb-claim__stamps");
            if (filed.Count > 0)
            {
                row.Add(StampButton(entry, Stamp.True));
                row.Add(StampButton(entry, Stamp.False));
            }
            else
                row.Add(UIKit.Text(Loc.T(claimId == null ? "Nothing here you can check." : "Circle something first"), "nb-claim__wait"));
            box.Add(row);
            if (!notebook.WritesOwn)
                return box;
            var unpin = new Button(() =>
            {
                notebook.TakeOut(entry);
                Sfx.Play(Sfx.Paper, 0.4f);
            }) { focusable = false, text = Loc.T("Take out") };
            unpin.AddToClassList("nb-unpin");
            unpin.tooltip = Loc.T("Take this line out of your notebook");
            row.Add(UIKit.Div("grow"));
            row.Add(unpin);
            return box;
        }

        /// <summary>An empty line on a Write day; the first one says how to fill it.</summary>
        static VisualElement Slot(int number, bool next)
        {
            var box = UIKit.Div("nb-claim", "nb-slot");
            var top = UIKit.Div("nb-claim__top");
            top.Add(UIKit.Text(number.ToString(), "nb-claim__n"));
            top.Add(UIKit.Balanced(UIKit.Text(next ? Loc.T("Click a line the caller says to write it here.") : " ", "nb-slot__text")));
            box.Add(top);
            box.Add(UIKit.Div("nb-slot__line"));
            return box;
        }

        Button StampButton(NoteEntry entry, Stamp stamp)
        {
            string claimId = entry.claim.id;
            var b = new Button(() =>
            {
                // The stamp before it, on this claim or another one, no longer decides what folds.
                folds?.Pause();
                landing = entry;
                notebook.SetStamp(claimId, stamp);
                Sfx.Play(Sfx.Stamp, 0.7f);
                // A short phrase after the thump when a stamp goes on (not when it comes off): up for TRUE,
                // down for FALSE. It follows the player's choice and says nothing about the truth.
                if (notebook.StampOf(claimId) != stamp)
                {
                    landing = null;
                    GlideTo(entry, 30);
                    return;
                }
                Sfx.Play(stamp == Stamp.True ? Sfx.StampTrue : Sfx.StampFalse, 0.8f);
                var next = NextToJudge(entry);
                folds = Root.schedule.Execute(() =>
                {
                    if (opened == entry)
                        opened = next;
                    landing = null;
                    Rebuild();
                });
                folds.ExecuteLater(520);
                if (next != null)
                    GlideTo(next, 550);
            }) { focusable = false, text = Loc.T(stamp == Stamp.True ? "TRUE" : "FALSE") };
            b.AddToClassList("nb-stamp-btn");
            b.AddToClassList(stamp == Stamp.True ? "nb-stamp-btn--true" : "nb-stamp-btn--false");
            b.EnableInClassList("nb-stamp-btn--on", notebook.StampOf(claimId) == stamp);
            return b;
        }

        static VisualElement Filed(FiledMark f)
        {
            var pin = UIKit.Div("nb-pin");
            pin.Add(UIKit.Balanced(UIKit.Text(LineBreaks.KeepTogether(Short(f.text), wide: true), "nb-pin__text")));
            if (!string.IsNullOrEmpty(f.where))
                pin.Add(UIKit.Balanced(UIKit.Text(f.where, "nb-pin__where")));
            return pin;
        }

        /// <summary>The first words of a caller's line, as the notebook names it when there is little room.</summary>
        public static string Brief(string quote) => Short(quote, Loc.Ko ? 30 : 56);

        /// <summary>What was circled, as one jots it down: of a long piece only the first sentences, about three lines.</summary>
        static string Short(string text) => Short(text, Loc.Ko ? 72 : 135);

        static string Short(string text, int most)
        {
            if (string.IsNullOrEmpty(text) || text.Length <= most)
                return text;
            int end = 0, space = 0;
            for (int i = 1; i < most; i++)
            {
                if (text[i] != ' ')
                    continue;
                space = i;
                // A sentence ends here, and not only "Mr."
                if (".?!".IndexOf(text[i - 1]) >= 0 && !Title.IsMatch(text.Substring(0, i)))
                    end = i;
            }
            string kept = text.Substring(0, end > most / 3 ? end : space);
            int last = kept.LastIndexOf(' ') + 1;
            // It does not stop at "to a …": such words go with what comes after them.
            while (last > most / 2 && LineBreaks.Leans(kept.Substring(last)))
            {
                kept = kept.Substring(0, last - 1);
                last = kept.LastIndexOf(' ') + 1;
            }
            // The dots stay with the last word, and what is quoted stays in its quotes.
            string close = kept.Split('"').Length % 2 == 0 ? "\"" : "";
            return $"{LineBreaks.Grouped(kept.Substring(0, last))}<nobr>{kept.Substring(last)} …{close}</nobr>";
        }

        static readonly Regex Title = new Regex(@"\b(Mr|Ms|Mrs|Dr|No)\.$");

        /// <summary>A place as the notebook names it.</summary>
        public static string PlaceName(MarkPlace place) => place switch
        {
            MarkPlace.Newspaper => Loc.T("the newspaper"),
            MarkPlace.Drawer => Loc.T("the desk drawer"),
            MarkPlace.Calendar => Loc.T("the calendar"),
            MarkPlace.Computer => Loc.T("the computer"),
            MarkPlace.Chats => Loc.T("Chats"),
            MarkPlace.Bank => Loc.T("Nuri Bank"),
            MarkPlace.Contacts => Loc.T("Contacts"),
            MarkPlace.Video => Loc.T("the video call"),
            MarkPlace.Call => Loc.T("asking the caller"),
            _ => "",
        };
    }
}
