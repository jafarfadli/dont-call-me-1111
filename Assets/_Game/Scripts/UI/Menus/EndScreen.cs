using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.Rendering;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The next morning (End scene): the Seoul Daily reveals who really called, next to the case
    /// summary: the verdict stamp, money kept, paid or lost, when the player decided, the case
    /// notebook checked in red (each claim's truth and where it could be seen), and the rule learned. Then the next day, the same
    /// day again or the menu; after the last day, the week's summary.
    /// The truth is held back for a few seconds: the paper lands with its headline hidden, the
    /// room goes dark with one spotlight on the spot where the stamp will land, and a drumroll
    /// builds before SCAM or REAL is stamped; a short roll, the verdict, then the lights and the rest.
    /// A click, Space or Enter runs ahead: first to the truth, then to the whole page.
    /// </summary>
    [RequireComponent(typeof(UIDocument))]
    public class EndScreen : MonoBehaviour
    {
        [SerializeField] UISkin skin;
        [Tooltip("Shown when the scene is opened directly, without a finished day.")]
        [SerializeField] DayData previewDay;
        [SerializeField] Outcome previewOutcome = Outcome.Refuse;

        // The reveal, in milliseconds after the scene opens.
        const long PaperAt = 1100;
        const long CardAt = 1700;
        const long SuspenseAt = 2300;
        /// <summary>The pause between the truth (SCAM or REAL) and the verdict on the player's call.</summary>
        const long VerdictAfter = 1300;
        const long RestAfter = 650;
        /// <summary>The sheets are on the page this long before a hurried stamp comes down.</summary>
        const long SheetsLand = 450;
        /// <summary>The spotlight's dark sheet (a square, in panel pixels; the same in Menus.uss): big enough to cover the screen from any spot.</summary>
        const float SpotSize = 4400f;
        /// <summary>The least space above the page (the padding of .end-screen in Menus.uss).</summary>
        const float TopMargin = 30f;

        VisualElement root;
        VisualElement screen;
        /// <summary>The sheets on the page now: the paper and the notebook, or the week.</summary>
        VisualElement sheets;
        Fader fade;
        bool built;
        bool leaving;

        // What waits for the reveal: the headline, then everything in "late", then the clues one by one.
        readonly List<VisualElement> late = new List<VisualElement>();
        readonly List<(VisualElement line, bool got)> clueLines = new List<(VisualElement line, bool got)>();
        VisualElement headline;
        VisualElement truthStamp;
        VisualElement verdictStamp;
        VisualElement buttons;
        VisualElement spot;
        /// <summary>What the light is waiting for, written where the stamp will land.</summary>
        Label asks;
        VisualElement afterRedPen;
        HelpCard help;
        /// <summary>The morning, step by step: when each comes, in milliseconds after the page opened, and how far it has got.</summary>
        readonly List<(long at, System.Action go)> steps = new List<(long at, System.Action go)>();
        int step;
        long clock;
        long truthAt, wholeAt;
        /// <summary>Steps are being passed over at once: the sounds on the way are left out.</summary>
        bool hurried;
        // Something won under the red pen (a trick card, a day opened): it gets the success chime.
        bool wonTricks;
        bool goodCall;

        void Awake()
        {
            UISkin.Current = skin;
            Time.timeScale = 1f;
            AudioListener.pause = false;
            if (GetComponent<Sfx>() == null)
                gameObject.AddComponent<Sfx>();
        }

        void OnEnable() => Build();

        DayResult Preview()
        {
            if (previewDay == null || previewDay.variants.Count == 0)
                return null;
            var variant = previewDay.variants[0];
            var r = new DayResult { day = previewDay, variant = variant, outcome = previewOutcome, decidedAt = "16:48", callSeconds = 312f, minutesTaken = 27, savingsAfter = 4284300 };
            foreach (var c in variant.clues)
                if (r.cluesFound.Count < 4)
                    r.cluesFound.Add(c.id);
            if (previewOutcome == Outcome.GoAlong)
            {
                var transfer = variant.conversation != null ? variant.conversation.actions.Find(a => a.kind == ActionKind.Transfer) : null;
                r.moneyDelta = transfer != null ? -transfer.amount : -1200000;
                r.savingsAfter += r.moneyDelta;
            }
            return r;
        }

        void Build()
        {
            root = GetComponent<UIDocument>().rootVisualElement;
            if (root == null || built)
                return;
            built = true;
            root.AddToClassList("dcm-root");
            root.pickingMode = PickingMode.Ignore;
            var result = SceneFlow.LastResult ?? Preview();
            screen = UIKit.Div("end-screen");
            root.Add(screen);
            var whole = UIKit.IconBtn("ic_screen", () => FullScreen.Set(true), "hud-pause", "end-whole");
            FullScreen.Follow(whole);
            root.Add(whole);
            fade = new Fader(true);
            root.Add(fade.Root);
            fade.FadeIn(1.6f);
            if (result == null || result.day == null)
            {
                screen.Add(UIKit.Text(Loc.T("No day was played."), "end-caption", "end--in"));
                screen.Add(PauseMenuView.MenuButton("ic_exit", Loc.T("Main menu"), () => Leave(SceneFlow.Home), "btn--blue"));
                return;
            }

            var day = result.day;
            var variant = result.variant ?? (day.variants.Count > 0 ? day.variants[0] : null);
            var paper = variant?.Paper(result.outcome);
            // This morning's paper lies on the desk before it is held up.
            DeskPaper.Show(paper?.print, this);
            var caption = UIKit.Text(Loc.F("The next morning  ·  {0}", day.nextDateLabel), "end-caption");
            screen.Add(caption);
            var row = UIKit.Div("end-row");
            var left = UIKit.Div("end-left");
            var news = BuildPaper(day, paper);
            left.Add(news);
            var rule = BuildRule(variant);
            if (rule != null)
                left.Add(rule);
            var summary = BuildSummary(result, variant, paper);
            row.Add(left);
            row.Add(summary);
            screen.Add(row);
            screen.RegisterCallback<GeometryChangedEvent>(_ => Centre());
            Show(row);

            // The day that starts now has its own weather.
            if (Daylight.Rains(day.day + 1))
                Sfx.Ambience(Sfx.Rain, 0.8f);
            // Quiet until the truth is out: the morning's music waits for the verdict.
            var music = FindAnyObjectByType<MusicPlayer>();
            if (music != null)
                music.Hold();

            truthAt = SuspenseAt + (long)(Sfx.SuspenseSeconds * 1000f);
            long verdictAt = truthAt + VerdictAfter;
            long restAt = verdictAt + RestAfter;

            At(500, () => caption.AddToClassList("end--in"));
            At(PaperAt, () =>
            {
                news.AddToClassList("end--in");
                Sfx.Play(Sfx.Paper);
            });
            At(CardAt, () => summary.AddToClassList("end--in"));
            // The wait: the room goes dark, one light narrows on the empty spot of the stamp, and a
            // drumroll quickens and swells.
            At(SuspenseAt, () =>
            {
                Aim(truthStamp, false);
                spot.AddToClassList("end-spot--on");
                AskInTheLight(Loc.T("Who really called?"), truthStamp);
                Sound(Sfx.Suspense);
            });
            // Who really called: the stamp comes down in the light and the headline appears with it.
            At(truthAt, () =>
            {
                AskInTheLight(null);
                Slam(truthStamp);
                Sfx.Play(Sfx.Reveal);
                headline?.AddToClassList("end-late--in");
            });
            // The light moves to the second spot and a short roll leads into the verdict.
            At(verdictAt - (long)(Sfx.RollSeconds * 1000f), () =>
            {
                Aim(verdictStamp, true);
                AskInTheLight(Loc.T("And your call?"), verdictStamp);
                Sound(Sfx.Roll);
            });
            // Was the player right.
            At(verdictAt, () =>
            {
                AskInTheLight(null);
                Slam(verdictStamp);
                Sfx.Play(goodCall ? Sfx.RevealGood : Sfx.RevealBad);
            });
            // The lights come back up.
            At(verdictAt + 300, () => spot.RemoveFromClassList("end-spot--on"));
            // The story, the numbers and the buttons, and the morning's music.
            At(restAt, () =>
            {
                foreach (var e in late)
                    e.AddToClassList("end-late--in");
                buttons.SetEnabled(true);
                if (music != null)
                    music.PlayMain(3f);
            });
            for (int i = 0; i < clueLines.Count; i++)
            {
                var (line, got) = clueLines[i];
                At(restAt + 450 + 180 * i, () =>
                {
                    line.AddToClassList("end-clue--in");
                    Sound(got ? Sfx.Pop : Sfx.Tick, 0.5f);
                });
            }
            wholeAt = restAt + 450 + 180 * clueLines.Count + 500;
            if (afterRedPen != null)
                At(wholeAt - 250, () =>
                {
                    afterRedPen.AddToClassList("end-after--in");
                    if (wonTricks)
                        Sfx.Play(Sfx.Success, 0.8f);
                });
            At(wholeAt, () => rule?.AddToClassList("end--in"));
            screen.schedule.Execute(t => RunTo(clock + t.deltaTime)).Every(10);
            screen.RegisterCallback<ClickEvent>(e =>
            {
                // A press of a button is that button's, once it is there.
                if (!buttons.enabledSelf || !(e.target is VisualElement on) || !buttons.Contains(on))
                    Hurry();
            }, TrickleDown.TrickleDown);
        }

        void At(long ms, System.Action go) => steps.Add((ms, go));

        /// <summary>A sound that leads up to something: left out when the player runs ahead of it.</summary>
        void Sound(string name, float gain = 1f)
        {
            if (!hurried)
                Sfx.Play(name, gain);
        }

        void RunTo(long now)
        {
            clock = now;
            while (!leaving && step < steps.Count && steps[step].at <= clock)
                steps[step++].go();
        }

        /// <summary>
        /// The player has seen a morning before, or does not want to wait: on to the truth, then to the whole page. The
        /// paper and the card still land before the stamp does.
        /// </summary>
        void Hurry()
        {
            if (step >= steps.Count || leaving || help != null)
                return;
            bool landed = clock > CardAt + SheetsLand;
            long to = clock >= truthAt ? wholeAt : landed ? truthAt : truthAt - SheetsLand;
            if (to <= clock)
                return;
            Sfx.Stop(Sfx.Suspense);
            Sfx.Stop(Sfx.Roll);
            hurried = true;
            RunTo(to);
            hurried = false;
        }

        /// <summary>
        /// Points the spotlight at a stamp: the dark sheet is a big square with a clear hole in its
        /// middle, so its middle goes where the stamp's is (both sit in the same row). It is placed
        /// on the first stamp and glides to the second (<paramref name="glide"/>).
        /// </summary>
        void Aim(VisualElement stamp, bool glide)
        {
            var first = truthStamp.layout.center;
            if (!glide)
            {
                spot.style.left = first.x - SpotSize / 2f;
                spot.style.top = first.y - SpotSize / 2f;
                spot.style.translate = new Translate(0, 0);
                return;
            }
            var to = stamp.layout.center;
            spot.style.translate = new Translate(to.x - first.x, to.y - first.y);
        }

        /// <summary>The question a stamp is about to answer, written where it will land; null once it is there.</summary>
        void AskInTheLight(string question, VisualElement stamp = null)
        {
            asks.EnableInClassList("end-ask--in", question != null);
            if (question == null)
                return;
            asks.text = question;
            asks.style.left = stamp.layout.center.x;
            asks.style.top = stamp.layout.center.y;
        }

        VisualElement BuildRule(DayVariant variant)
        {
            if (variant == null || string.IsNullOrEmpty(variant.rule))
                return null;
            var rule = UIKit.Div("end-rule");
            rule.Add(UIKit.Text(Loc.T("RULE LEARNED"), "end-rule__title"));
            rule.Add(UIKit.Balanced(UIKit.Text(variant.rule, "end-rule__text")));
            var foot = UIKit.Div("end-rule__foot");
            foot.Add(UIKit.Text(variant.ruleSource ?? "", "end-rule__source"));
            foot.Add(HelpCard.Link(OpenHelp, "end-rule__help"));
            rule.Add(foot);
            return rule;
        }

        /// <summary>What to do after a real scam, over the morning.</summary>
        void OpenHelp()
        {
            // Its link is on the page before the page shows it: until then a click only hurries the morning.
            if (help != null || leaving || step < steps.Count)
                return;
            help = new HelpCard(CloseHelp);
            root.Add(help.Root);
        }

        void CloseHelp()
        {
            help?.Root.RemoveFromHierarchy();
            help = null;
        }

        void Update()
        {
            var keys = Keyboard.current;
            if (keys == null)
                return;
            if (help != null && keys.escapeKey.wasPressedThisFrame)
                CloseHelp();
            else if (keys.spaceKey.wasPressedThisFrame || keys.enterKey.wasPressedThisFrame || keys.numpadEnterKey.wasPressedThisFrame)
                Hurry();
        }

        VisualElement BuildPaper(DayData day, EndPaper paper)
        {
            var sheet = UIKit.Div("news", "end-paper");
            var scroll = new ScrollView(ScrollViewMode.Vertical);
            scroll.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            scroll.AddToClassList("news__scroll");
            var c = scroll.contentContainer;
            var top = UIKit.Div("news__top");
            top.Add(UIKit.Text(Loc.Ko ? "SEOUL DAILY" : "서울데일리", "news__kor"));
            top.Add(UIKit.Text(Loc.T("SEOUL DAILY"), "news__masthead"));
            top.Add(UIKit.Text(Loc.F("No. {0:N0}", 12408 + day.day), "news__issue"));
            c.Add(top);
            var date = UIKit.Div("news__dateline");
            date.Add(UIKit.Text((day.nextDateLabel ?? "").ToUpperInvariant()));
            date.Add(UIKit.Text(Loc.T("MANGWON · MAPO · SEOUL")));
            date.Add(UIKit.Text(Loc.T("1,000 won")));
            c.Add(date);
            if (paper != null)
            {
                // The headline gives the truth away: it appears with the stamp, the story after the verdict.
                headline = UIKit.Headline(paper.headline, "news__headline", "end-paper__headline", "end-late");
                c.Add(headline);
                c.Add(Late(UIKit.Balanced(UIKit.Text(paper.subhead, "news__subhead"))));
                // The story runs beside the photo and goes on below both.
                var columns = Late(UIKit.Div("end-paper__columns"));
                var beside = UIKit.Div("end-paper__story");
                var picture = UIKit.Div("end-paper__picture");
                var below = Late(UIKit.Div());
                picture.Add(NewsPhoto.View(paper.photo, "news__photo", "end-paper__photo"));
                picture.Add(UIKit.Balanced(UIKit.Text(paper.photoCaption, "news__caption")));
                columns.Add(beside);
                columns.Add(picture);
                c.Add(columns);
                c.Add(below);
                var story = (paper.body ?? "").Split(new[] { "\n\n" }, System.StringSplitOptions.RemoveEmptyEntries);
                SetStory(scroll, System.Array.ConvertAll(story, p => LineBreaks.KeepTogether(p.Trim())), columns, beside, picture, below);
            }
            sheet.Add(scroll);
            return sheet;
        }

        /// <summary>
        /// Sets the story around the photo, as a newspaper does: beside it as many lines as it is tall, and the rest below
        /// over the whole width; a paragraph that reaches the photo's foot goes on there. A long story gets smaller type, so
        /// that the whole page shows without scrolling.
        /// </summary>
        static void SetStory(ScrollView page, string[] story, VisualElement columns, VisualElement beside, VisualElement picture, VisualElement below)
        {
            const float Largest = 24f, Smallest = 17f, Between = 9f;
            // Never seen: it measures the story before it is set.
            var ruler = UIKit.Text("", "news__body");
            ruler.style.position = Position.Absolute;
            ruler.style.visibility = Visibility.Hidden;
            columns.Add(ruler);
            float Tall(string text, float width) => ruler.MeasureTextSize(text, width, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).y;

            // The words that fill this height of a column, and the words left over.
            (string, string) Part(string text, float width, float height)
            {
                var words = LineBreaks.Words(text);
                int fits = 0, most = words.Length;
                while (fits < most)
                {
                    int mid = (fits + most + 1) / 2;
                    if (Tall(string.Join(" ", words, 0, mid), width) <= height)
                        fits = mid;
                    else
                        most = mid - 1;
                }
                return (string.Join(" ", words, 0, fits), string.Join(" ", words, fits, words.Length - fits));
            }

            // A paragraph that goes on below, and the story's last one, have no space after them.
            void Print(VisualElement column, List<string> paragraphs, float size, bool closed)
            {
                column.Clear();
                for (int i = 0; i < paragraphs.Count; i++)
                {
                    var paragraph = UIKit.Text(paragraphs[i], "news__body");
                    paragraph.style.fontSize = size;
                    paragraph.style.marginBottom = closed && i == paragraphs.Count - 1 ? 0f : Between;
                    column.Add(paragraph);
                }
            }

            (float, float, float, float) done = default;
            void Set()
            {
                float room = page.contentViewport.layout.height - columns.layout.y, photo = picture.layout.height;
                float narrow = beside.contentRect.width, wide = below.contentRect.width;
                if (!(room > 0f) || !(photo > 0f) || !(narrow > 0f) || !(wide > 0f) || done == (room, photo, narrow, wide))
                    return;
                done = (room, photo, narrow, wide);
                for (float size = Largest;; size -= 0.5f)
                {
                    ruler.style.fontSize = size;
                    float line = Tall("A", wide), used = 0f, foot = 0f;
                    var column = new List<string>();
                    var rest = new List<string>();
                    bool goesOn = false;
                    foreach (string paragraph in story)
                    {
                        if (rest.Count > 0 || used >= photo)
                        {
                            rest.Add(paragraph);
                            continue;
                        }
                        // As many lines as reach the photo's foot. One line alone would look lost.
                        float whole = Tall(paragraph, narrow), lines = Mathf.Ceil((photo - used) / line) * line;
                        if (whole <= lines + 1f)
                        {
                            column.Add(paragraph);
                            used += whole + Between;
                        }
                        else if (lines < line * 1.5f)
                            rest.Add(paragraph);
                        else
                        {
                            var (start, end) = Part(paragraph, narrow, lines + 1f);
                            column.Add(start);
                            rest.Add(end);
                            used += lines;
                            goesOn = true;
                        }
                    }
                    foreach (string paragraph in rest)
                        foot += Tall(paragraph, wide) + Between;
                    if (Mathf.Max(used, photo) + foot - Between > room && size > Smallest)
                        continue;
                    Print(beside, column, size, goesOn);
                    Print(below, rest, size, true);
                    return;
                }
            }
            foreach (var part in new[] { page.contentViewport, columns, beside, picture, below })
                part.RegisterCallback<GeometryChangedEvent>(_ => Set());
        }

        VisualElement BuildSummary(DayResult result, DayVariant variant, EndPaper paper)
        {
            var day = result.day;
            var conv = variant?.conversation;
            var card = UIKit.Div("end-card", "paper");
            var head = UIKit.Div("end-card__head");
            head.Add(UIKit.Portrait(conv != null ? conv.caller.portrait : null, "end-card__portrait"));
            var who = UIKit.Div("grow");
            who.Add(UIKit.Text(Loc.F("CASE #{0:00}  ·  CLOSED", day.day), "section"));
            who.Add(UIKit.Text(conv != null ? conv.caseInfo.caseTitle : day.name, "end-card__title"));
            head.Add(who);
            card.Add(head);

            bool scam = variant == null || variant.IsScam;
            var (verdict, good) = Judge(scam, result.outcome);
            goodCall = good;
            var stamps = UIKit.Div("end-card__stamps");
            truthStamp = Stamp(Loc.T(scam ? "SCAM" : "REAL"), !scam, -6f);
            verdictStamp = Stamp(verdict, good, 5f, true);
            // The spotlight's dark sheet lives in the stamps' row, so it stays on their spot however
            // the screen is laid out; it is drawn over everything before it (the paper, the case's head).
            spot = UIKit.Div("end-spot");
            spot.pickingMode = PickingMode.Ignore;
            asks = UIKit.Text("", "end-ask");
            asks.style.whiteSpace = WhiteSpace.NoWrap;
            asks.pickingMode = PickingMode.Ignore;
            stamps.Add(spot);
            stamps.Add(asks);
            stamps.Add(truthStamp);
            stamps.Add(verdictStamp);
            card.Add(stamps);
            if (paper != null && !string.IsNullOrEmpty(paper.verdictNote))
                card.Add(Late(UIKit.Balanced(UIKit.Text(paper.verdictNote, "end-card__note"), true)));

            var stats = UIKit.Div("end-card__stats");
            // The money the caller asked for and what became of it; the week's page has the balance.
            long asked = conv?.actions.Find(a => a.kind == ActionKind.Transfer)?.amount ?? 0;
            if (result.moneyDelta < 0)
                stats.Add(Stat(Loc.T(scam ? "Lost" : "Paid"), FactText.Won(result.moneyDelta), scam ? "amount-out" : null));
            else if (asked > 0)
                stats.Add(Stat(Loc.T(scam ? "Kept" : "Not sent"), FactText.Won(asked), scam ? "amount-in" : null));
            else
                stats.Add(Stat(Loc.T("Savings"), FactText.Won(result.savingsAfter), null));
            stats.Add(Stat(Loc.T(result.outcome == Outcome.Timeout ? "Time ran out" : "Decided at"), result.decidedAt ?? "--:--", null));
            stats.Add(Stat(Loc.T("Time taken"), Loc.F("{0} min", Mathf.Max(1, result.minutesTaken)), null));
            card.Add(Late(stats));

            card.Add(Late(UIKit.Text(Loc.T("YOUR NOTEBOOK, CHECKED BY THE PAPER"), "section")));
            card.Add(BuildRedPen(conv, result));

            var catalog = DayCatalog.Load();
            // After the red pen: the case's other truth, and the trick cards won today.
            var after = UIKit.Div("end-after");
            var book = variant != null ? CaseBook.Find(catalog, day.day, variant.Scenario) : null;
            if (book != null && book.truths.Count > 1)
                after.Add(UIKit.Text(Loc.T(book.SeenCount < book.truths.Count ? "This case has two versions, a scam and a real call. You have seen one of them."
                                                                              : "You have seen both versions of this case: the scam and the real call."), "end-twin"));
            var won = TrickCards.Won(catalog, result.newTricks);
            if (won != null)
                after.Add(won);
            // The first finish of a day opens the next one for good, in the title's day select.
            if (result.opensDay >= 0)
            {
                var opened = UIKit.Div("day-opened");
                opened.Add(UIKit.Text(Loc.F("DAY {0} OPENED", result.opensDay), "day-opened__tag"));
                opened.Add(UIKit.Text(Loc.T("It stays open: start it any time from Choose a day."), "day-opened__text"));
                after.Add(opened);
            }
            wonTricks = won != null || result.opensDay >= 0;
            if (after.childCount > 0)
            {
                afterRedPen = after;
                card.Add(after);
            }
            bool hasNext = catalog != null && catalog.Get(day.day + 1) != null;
            // Nothing to press until the truth is out.
            buttons = Late(UIKit.Div("end-card__buttons"));
            buttons.SetEnabled(false);
            if (hasNext)
                buttons.Add(PauseMenuView.MenuButton("ic_play", Loc.F("Day {0}", day.day + 1), () => Leave(SceneFlow.Room, day.day + 1), "btn--green"));
            else
                buttons.Add(PauseMenuView.MenuButton("ic_star", Loc.T("Your week"), ShowWeek, "btn--green"));
            buttons.Add(PauseMenuView.MenuButton("ic_back", Loc.T("Play again"), () => Leave(SceneFlow.Room, day.day), null));
            buttons.Add(PauseMenuView.MenuButton("ic_exit", Loc.T("Main menu"), () => Leave(SceneFlow.Home), "btn--blue"));
            card.Add(buttons);
            return card;
        }

        /// <summary>
        /// The case notebook gone over by the paper: every claim the caller made, the stamp the player gave it (or
        /// "?"), a tick or a cross for the stamp, and the truth with where it could be seen, in red where the stamp was
        /// wrong. A claim left without a stamp was not wrong: it gets neither. On a Write day it is the player's own page:
        /// the lines they wrote down, in their order and words, then the claims they never did. The lines come in one by
        /// one after the verdict.
        /// </summary>
        VisualElement BuildRedPen(ConversationData conv, DayResult result)
        {
            var list = UIKit.Div("end-card__clues");
            if (conv == null)
                return list;
            // On a Write day the player chose what went into the notebook: say which claims never did.
            bool wrote = result.day != null && result.day.help == NotebookHelp.Write;
            var claims = new List<ClaimDef>(conv.claims);
            int Page(ClaimDef c)
            {
                int at = result.written.FindIndex(w => w.claim == c.id);
                return at >= 0 ? at : result.written.Count + conv.claims.IndexOf(c);
            }
            claims.Sort((a, b) => Page(a).CompareTo(Page(b)));
            for (int i = 0; i < claims.Count; i++)
            {
                var claim = claims[i];
                bool missed = wrote && !result.noted.Contains(claim.id);
                string own = result.written.Find(w => w.claim == claim.id).line;
                var stamp = CaseNotebook.ParseStamp(result.stamps, claim.id);
                bool right = stamp == (claim.truth ? Flow.Stamp.True : Flow.Stamp.False);
                bool open = stamp == Flow.Stamp.None;
                var line = UIKit.Div("end-clue", "end-claim", right ? "end-clue--found" : "end-clue--missed", right || open ? null : "end-claim--wrong");
                var top = UIKit.Div("end-claim__top");
                top.Add(UIKit.Text(missed ? "" : (i + 1).ToString(), "end-claim__n"));
                top.Add(UIKit.Text(own != null ? NotebookView.Brief("\"" + own + "\"") : claim.text, "end-claim__quote"));
                var yours = stamp == Flow.Stamp.True ? UIKit.Text(Loc.T("TRUE"), "end-claim__stamp", "end-claim__stamp--true")
                          : stamp == Flow.Stamp.False ? UIKit.Text(Loc.T("FALSE"), "end-claim__stamp", "end-claim__stamp--false")
                          : UIKit.Text("?", "end-claim__stamp");
                yours.style.whiteSpace = WhiteSpace.NoWrap;
                top.Add(yours);
                line.Add(top);
                var pen = UIKit.Div("end-claim__pen");
                pen.Add(open ? UIKit.Div("end-clue__open") : UIKit.Icon(right ? "ic_check" : "ic_cross", "end-clue__icon"));
                string before = missed ? Loc.T("You never wrote this one down.") + " " : open ? Loc.T("You left this one open.") + " " : "";
                if (result.misread.Contains(claim.id))
                    before += Loc.T("You misread the video.") + " ";
                pen.Add(UIKit.Balanced(UIKit.Text(before + claim.note, "end-claim__note")));
                line.Add(pen);
                list.Add(line);
                clueLines.Add((line, right));
            }
            return list;
        }

        static (string text, bool good) Judge(bool scam, Outcome outcome) => outcome switch
        {
            Outcome.Timeout => (Loc.T("TOO LATE"), false),
            Outcome.GoAlong => (Loc.T(scam ? "WRONG CALL" : "RIGHT CALL"), !scam),
            Outcome.Refuse => (Loc.T(scam ? "RIGHT CALL" : "WRONG CALL"), scam),
            _ => (Loc.T("BEST CALL"), true),
        };

        // ---------------------------------------------------------------- the week

        /// <summary>After the last day: every day's truth and verdict, the money, a rating and the rules learned.</summary>
        void ShowWeek()
        {
            var catalog = DayCatalog.Load();
            var days = GameRun.Days;
            // The morning may still be writing its last lines.
            step = steps.Count;
            screen.Clear();
            Sfx.Play(Sfx.Paper);

            var caption = UIKit.Text(Loc.T("YOUR WEEK  ·  WHO REALLY CALLED"), "end-caption");
            screen.Add(caption);
            var both = UIKit.Div("end-row", days.Count <= 2 ? "week--few" : null);
            screen.Add(both);
            Show(both);
            var card = UIKit.Div("week-card", "paper");
            both.Add(card);

            int right = 0;
            long lost = 0;
            var table = UIKit.Div("week-table");
            table.Add(CaseFilesView.WeekHead());
            int i = 0;
            foreach (var r in days)
            {
                var data = catalog != null ? catalog.Get(r.day) : null;
                var variant = data != null ? data.Variant(r.variant) : null;
                var conv = variant?.conversation;
                if (r.Right)
                    right++;
                if (r.scam && r.moneyDelta < 0)
                    lost += -r.moneyDelta;

                var row = UIKit.Div("week-row");
                row.Add(UIKit.Portrait(conv != null ? conv.caller.portrait : null, "week-row__portrait"));
                var name = UIKit.Div("week-row__name");
                name.Add(UIKit.Text(Loc.F("DAY {0}  ·  {1}", r.day, data != null ? data.dateLabel : ""), "week-row__day"));
                name.Add(UIKit.Text(conv != null ? conv.caseInfo.caseTitle : "", "week-row__title"));
                row.Add(name);
                row.Add(UIKit.Text(Loc.T(r.scam ? "SCAM" : "REAL"), "week-row__truth", r.scam ? "week-row__truth--scam" : "week-row__truth--real"));
                row.Add(UIKit.Text(DayRecordText.Did(r, conv), "week-row__did"));
                row.Add(UIKit.Text($"{r.clues.Count}/{r.cluesTotal}", "week-row__clues"));
                var mark = UIKit.Div("week-row__mark");
                mark.Add(UIKit.Icon(r.Right ? "ic_check" : "ic_cross", "week-row__icon"));
                row.Add(mark);
                table.Add(row);
                var captured = row;
                captured.schedule.Execute(() =>
                {
                    captured.AddToClassList("week-row--in");
                    Sfx.Play(Sfx.Tick, 0.6f);
                }).ExecuteLater(900 + 350 * i++);
            }
            card.Add(table);

            long start = StartingSavings(catalog, days);
            long end = days.Count > 0 ? days[days.Count - 1].savingsAfter : start;
            var stats = UIKit.Div("end-card__stats", "week-stats");
            stats.Add(Stat(Loc.T("Right calls"), $"{right}/{days.Count}", null));
            stats.Add(Stat(Loc.T("Lost to scams"), lost > 0 ? FactText.Won(-lost) : "₩0", lost > 0 ? "amount-out" : "amount-in"));
            stats.Add(Stat(Loc.T("Savings"), $"{FactText.Won(start)} → {FactText.Won(end)}", null));
            card.Add(stats);
            // What carries over to another week: the truths still face down, the cards still to win.
            var (seenTruths, allTruths) = CaseBook.Count(catalog);
            var (wonCards, allCards) = TrickCards.Count(catalog);
            card.Add(UIKit.Text(Loc.F("Cases seen {0} of {1}  ·  Trick cards {2} of {3}  ·  you keep both when you play another week", seenTruths, allTruths, wonCards, allCards), "week-collection"));

            // Beside the table: how the week is rated, and what it taught.
            var side = UIKit.Div("week-side");
            both.Add(side);
            bool good = Rating(right, days, out string rating);
            var verdict = UIKit.Div("week-rating", "paper");
            var stamps = UIKit.Div("end-card__stamps");
            var stamp = Stamp(Loc.T(rating), good, -4f, true);
            stamp.schedule.Execute(() => Slam(stamp)).ExecuteLater(900 + 350 * days.Count + 400);
            stamps.Add(stamp);
            verdict.Add(stamps);
            verdict.Add(UIKit.Text(right == days.Count ? Loc.T("You read every call right.") : days.Count == 1 ? Loc.T("You misread the call.") : Loc.F("You misread {0} of {1} calls.", days.Count - right, days.Count), "week-rating__note"));
            side.Add(verdict);

            var rules = UIKit.Div("end-rule", "week-rules");
            rules.Add(UIKit.Text(Loc.T("RULES YOU LEARNED"), "end-rule__title"));
            foreach (var r in days)
            {
                var variant = catalog != null ? catalog.Get(r.day)?.Variant(r.variant) : null;
                if (variant == null || string.IsNullOrEmpty(variant.rule))
                    continue;
                var line = UIKit.Div("week-rules__line");
                line.Add(UIKit.Div("week-rules__dot"));
                line.Add(UIKit.Balanced(UIKit.Text(variant.rule, "week-rules__rule")));
                rules.Add(line);
            }
            side.Add(rules);

            var weekButtons = UIKit.Div("end-card__buttons");
            // Any day can be played again from the title's day select; the tutorial is not forced on a new week.
            weekButtons.Add(PauseMenuView.MenuButton("ic_play", Loc.T("Choose a day"), () =>
            {
                SceneFlow.ShowDays = true;
                Leave(SceneFlow.Home);
            }, "btn--green"));
            Button picture = null;
            picture = PauseMenuView.MenuButton("ic_save", Loc.T("Save as a picture"), () =>
            {
                picture.SetEnabled(false);
                PictureFile.Save(WeekPicture.Build(days, catalog, right, lost, rating, good), WeekPicture.Width, WeekPicture.Height, "dont-call-me-week.png",
                    GetComponent<UIDocument>().panelSettings, saved =>
                    {
                        picture.SetEnabled(true);
                        if (saved)
                            UIKit.SaySaved(picture);
                    });
            }, null);
            weekButtons.Add(picture);
            weekButtons.Add(PauseMenuView.MenuButton("ic_exit", Loc.T("Main menu"), () => Leave(SceneFlow.Home), "btn--blue"));
            card.Add(weekButtons);

            caption.schedule.Execute(() => caption.AddToClassList("end--in")).ExecuteLater(100);
            card.schedule.Execute(() => card.AddToClassList("end--in")).ExecuteLater(350);
            verdict.schedule.Execute(() => verdict.AddToClassList("end--in")).ExecuteLater(500);
            rules.schedule.Execute(() => rules.AddToClassList("end--in")).ExecuteLater(900 + 350 * days.Count + 900);
        }

        /// <summary>The week's stamp. True for the good ones. (A demo's short week may have met no scam to be proof against.)</summary>
        static bool Rating(int right, IReadOnlyList<DayRecord> days, out string rating)
        {
            bool met = false;
            foreach (var r in days)
                met |= r.scam;
            rating = right == days.Count && right > 0 ? met ? "SCAM-PROOF" : "WELL JUDGED" : right >= days.Count - 1 && days.Count > 1 ? "CAREFUL" : "AT RISK";
            return rating != "AT RISK";
        }

        /// <summary>The money on the accounts when the week's first day began.</summary>
        static long StartingSavings(DayCatalog catalog, IReadOnlyList<DayRecord> days)
        {
            var phone = catalog != null && days.Count > 0 ? catalog.Get(days[0].day)?.Variant(days[0].variant)?.phone : null;
            long total = 0;
            if (phone != null)
                foreach (var a in phone.bank.accounts)
                    total += a.balance;
            return total;
        }

        // ---------------------------------------------------------------- helpers

        /// <summary>Makes this row of sheets the one the page is centred on.</summary>
        void Show(VisualElement row)
        {
            sheets = row;
            row.RegisterCallback<GeometryChangedEvent>(_ => Centre());
        }

        /// <summary>
        /// Hangs the page a little above the middle when there is height to spare: a week of a few days, or a
        /// window taller than 16:9. What the page measures does not depend on where it hangs, so this settles at once.
        /// </summary>
        void Centre()
        {
            float spare = screen.layout.height - (sheets.layout.yMax - screen.resolvedStyle.paddingTop);
            if (!float.IsNaN(spare))
                screen.style.paddingTop = Mathf.Max(TopMargin, Mathf.Round(spare * 0.42f));
        }

        static VisualElement Stat(string label, string value, string valueClass)
        {
            var s = UIKit.Div("end-stat");
            s.Add(UIKit.Text(label, "end-stat__label"));
            s.Add(UIKit.Text(value, "end-stat__value", valueClass));
            return s;
        }

        /// <summary>Marks an element as held back until the verdict is out.</summary>
        T Late<T>(T element) where T : VisualElement
        {
            element.AddToClassList("end-late");
            late.Add(element);
            return element;
        }

        /// <summary>
        /// A rubber stamp. The word on the player's own work is a solid block of ink: it stands apart from the
        /// truth's outline beside it. (A label with something inside it no longer measures its own text, so the
        /// block holds the word and the line around it.)
        /// </summary>
        static VisualElement Stamp(string text, bool good, float angle, bool solid = false)
        {
            VisualElement stamp = UIKit.Text(text);
            stamp.style.whiteSpace = WhiteSpace.NoWrap;
            if (solid)
            {
                var block = UIKit.Div("stamp--solid");
                block.Add(stamp);
                block.Add(UIKit.Div("stamp__line"));
                stamp = block;
            }
            stamp.AddToClassList("stamp");
            stamp.AddToClassList(good ? "stamp--green" : "stamp--red");
            stamp.style.rotate = new Rotate(angle);
            return stamp;
        }

        static void Slam(VisualElement stamp)
        {
            stamp.AddToClassList("stamp--down");
            Sfx.Play(Sfx.Stamp);
        }

        void Leave(string scene, int day = -1)
        {
            if (leaving)
                return;
            leaving = true;
            MusicPlayer.Current?.Stop(1f);
            fade.FadeOut(1f, () =>
            {
                if (scene == SceneFlow.Room)
                    SceneFlow.PlayDay(day);
                else
                    SceneFlow.Load(scene);
            });
        }
    }
}
