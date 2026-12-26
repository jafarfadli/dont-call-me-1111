using System;
using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Gameplay;
using DontCallMe.Player;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Flow
{
    /// <summary>
    /// The guide of a tutorial day (Day 0): one thing to do at a time on the yellow note, from
    /// looking around to the verdict. Before the call it teaches looking, the newspaper and
    /// answering; once the caller holds, it walks through the day's clues in their order, with the
    /// question each answers (<see cref="ClueDef.topic"/>), first how to get to the place, then to the
    /// thing in it, then to circle it. What the last one showed stands above for a while. The note follows
    /// what has happened in the game, so doing things in another order never gets it stuck. The
    /// object a step is about is spotlit. The day's call waits for <see cref="ReadyForCall"/>.
    /// </summary>
    public class TutorialGuide : MonoBehaviour
    {
        /// <summary>Steps before the clues: look, open the newspaper, read it, answer, listen, reply, listen, the case card.</summary>
        const int Lead = 8;
        /// <summary>How long the note says what the last place showed, in seconds: time to read it; the notebook has it as well.</summary>
        const float LearnedFor = 12f;

        UIManager ui;
        CallDirector director;
        DayDirector day;
        Interactor interactor;
        Transform view;
        ClueTracker tracker;
        List<ClueDef> clues = new List<ClueDef>();

        Quaternion lastView;
        float turned;
        bool paperOpened;
        bool paperRead;
        bool sawDecision;
        bool running;
        string learned;
        float learnedAt;
        /// <summary>The clue the note is about now.</summary>
        string about;

        /// <summary>The newspaper has been read (opened and closed): the phone may ring.</summary>
        public bool ReadyForCall => paperRead;

        public void Begin(UIManager ui, CallDirector director, DayDirector day, FirstPersonController player)
        {
            this.ui = ui;
            this.director = director;
            this.day = day;
            interactor = FindAnyObjectByType<Interactor>();
            var cam = player != null ? player.GetComponentInChildren<Camera>() : Camera.main;
            view = cam != null ? cam.transform : null;
            if (view != null)
                lastView = view.rotation;
            tracker = day.Clues;
            clues = day.Plan?.variant?.clues ?? new List<ClueDef>();
            ui.PanelOpened += OnPanelOpened;
            ui.PanelClosed += OnPanelClosed;
            if (tracker != null)
                tracker.Found += OnFound;
            running = true;
        }

        void OnDestroy() => Stop();

        public void Stop()
        {
            if (!running)
                return;
            running = false;
            if (ui != null)
            {
                ui.PanelOpened -= OnPanelOpened;
                ui.PanelClosed -= OnPanelClosed;
                ui.Tutorial?.Hide();
                ui.Hud?.Way.Hide();
                ui.NotebookView?.Ask(null);
            }
            if (tracker != null)
                tracker.Found -= OnFound;
            if (interactor != null)
                interactor.Spotlight = PanelId.None;
        }

        void OnPanelOpened(PanelId id)
        {
            if (id == PanelId.Newspaper)
                paperOpened = true;
        }

        void OnPanelClosed(PanelId id)
        {
            if (id == PanelId.Newspaper && paperOpened)
                paperRead = true;
        }

        void OnFound(ClueDef clue)
        {
            learned = clue.text;
            learnedAt = Time.time;
        }

        /// <summary>What the place just checked showed, as long as the note says it.</summary>
        string Learned => learned != null && Time.time - learnedAt < LearnedFor ? learned : null;

        /// <summary>The lead, the clues after the paper, stamping the claims, the verdict.</summary>
        int Total => Lead + Mathf.Max(0, clues.Count - 1) + 2;

        void Update()
        {
            if (!running || ui == null || day == null)
                return;
            if (view != null)
            {
                turned += Quaternion.Angle(lastView, view.rotation);
                lastView = view.rotation;
            }
            if (director.HasDecision)
                sawDecision = true;

            var spot = PanelId.None;
            switch (day.Current)
            {
                case DayDirector.Phase.Seated:
                    if (turned < 25f && !paperOpened)
                        Show(1, null, "Hold the mouse button and drag to look around.");
                    else if (!paperOpened)
                    {
                        spot = PanelId.Newspaper;
                        Show(2, "Every morning's paper warns about the trick going round.", "Click the newspaper on the desk.", "Things you can use glow.");
                    }
                    else if (!paperRead)
                        Show(3, "Today's warning is in the box on the right.", "Read it, then close the paper (Esc).");
                    else
                        Show(4, null, "Keep that warning in mind: your phone is about to ring.");
                    break;
                case DayDirector.Phase.OnCall:
                    if (director.IsRinging)
                        Show(4, "Your phone is ringing.", "Drag the green button to the right to answer.");
                    else if (director.HasDecision)
                        Show(6, null, "Pick a reply: click it, or press 1 or 2.");
                    else if (sawDecision)
                        Show(7, null, "Listen to what the caller asks you to do.");
                    else
                        Show(5, null, "Listen. What the caller says appears next to the phone.", "Each claim goes into your notebook, below.");
                    break;
                case DayDirector.Phase.CaseCard:
                    Show(8, "This is the case.", "Click Start investigating.", "Her claims are in your notebook: you will check each one.");
                    break;
                case DayDirector.Phase.Investigating:
                    spot = Investigate();
                    break;
                default:
                    Stop();
                    return;
            }
            if (interactor != null)
                interactor.Spotlight = spot;
            PointTo(spot);
        }

        /// <summary>While the room can be used and the step's object is out of the view, an arrow at the edge shows the way.</summary>
        void PointTo(PanelId place)
        {
            var way = place == PanelId.None || interactor == null || ui.InputLocked ? null : interactor.WayTo(place);
            if (way == null)
                ui.Hud.Way.Hide();
            else
                ui.Hud.Way.Show(Loc.T(way.Value.thing.prompt), way.Value.side, () => interactor.Face(way.Value.thing));
        }

        /// <summary>The first clue not found yet, with how to get there from where the player is; then the verdict.</summary>
        PanelId Investigate()
        {
            int step = Lead;
            foreach (var clue in clues)
            {
                // The newspaper was the lesson before the call.
                if (IsPaper(clue))
                    continue;
                step++;
                if (tracker != null && tracker.IsFound(clue.id))
                    continue;
                var place = PlaceOf(clue, Marks);
                // The phone was put down in another app: it comes up on the call again, where the note starts from.
                if (about != clue.id && place == PanelId.None && !ui.PhoneView.IsUp)
                    ui.PhoneView.ReturnToCall();
                about = clue.id;
                var (now, more) = Next(clue, place);
                ui.Tutorial.Show(step, Total, Learned, clue.topic, now, more);
                return place;
            }
            // Every claim gets a stamp before the verdict.
            var notebook = ui.Notebook;
            if (notebook != null)
            {
                bool judging = false;
                foreach (var claim in notebook.Heard)
                    judging |= notebook.StampOf(claim.id) != Stamp.None;
                // What the last place showed has been read by then: the notebook gets its room.
                if (judging)
                    learned = null;
                foreach (var claim in notebook.Heard)
                    if (notebook.StampOf(claim.id) == Stamp.None && notebook.CanStamp(claim.id))
                    {
                        ui.NotebookView?.Ask(claim.id);
                        // Folded by the player since the note asked: it opens it by itself only once.
                        string judge = ui.NotebookView != null && ui.NotebookView.Folded ? "Open your notebook again (N)." : "Click TRUE or FALSE under the yellow claim.";
                        ui.Tutorial.Show(Total - 1, Total, Learned, Loc.T("Now judge each claim in your notebook."), Loc.T(judge),
                                         Loc.T("One false claim is enough to hang up on her."));
                        return PanelId.None;
                    }
                ui.NotebookView?.Ask(null);
            }
            var verdict = day.Plan?.Conversation?.verdict ?? new VerdictInfo();
            string last = ui.OpenPanelView != null ? Loc.T("Close this (Esc), then press Tab to raise your phone.")
                        : ui.PhoneView.IsUp ? Loc.F("Give your verdict under the conversation: \"{0}\" or \"{1}\".", verdict.goAlong, verdict.refuse)
                                            : Loc.T("Press Tab to raise your phone and give your verdict.");
            ui.Tutorial.Show(Total, Total, Learned, Loc.T("You have checked everything."), last);
            return PanelId.None;
        }

        bool IsPaper(ClueDef clue) => PlaceOf(clue, Marks) == PanelId.Newspaper;

        List<MarkDef> Marks => day.Plan?.variant?.marks ?? new List<MarkDef>();

        /// <summary>Where a clue is found: one of the room's panels, or None for the phone.</summary>
        static PanelId PlaceOf(ClueDef clue, List<MarkDef> marks)
        {
            if (clue.when.Count == 0)
                return PanelId.None;
            var first = clue.when[0];
            switch (first.kind)
            {
                case ClueEvent.PanelOpened:
                    return Enum.TryParse(first.target, out PanelId panel) ? panel : PanelId.None;
                case ClueEvent.DocumentViewed:
                    return PanelId.Drawer;
                case ClueEvent.NumberChecked:
                    return PanelId.Computer;
                case ClueEvent.Marked:
                    var mark = marks.Find(m => m.id == first.target);
                    return mark == null ? PanelId.None : mark.place switch
                    {
                        MarkPlace.Newspaper => PanelId.Newspaper,
                        MarkPlace.Drawer => PanelId.Drawer,
                        MarkPlace.Calendar => PanelId.Calendar,
                        MarkPlace.Computer => PanelId.Computer,
                        _ => PanelId.None,
                    };
                default:
                    return PanelId.None;
            }
        }

        /// <summary>
        /// The one thing to do now for a clue, and a word on why: first what stands between the player and the place (a
        /// panel to close, the phone to lower or raise, a turn, a walk), then opening it, then what to do there.
        /// </summary>
        (string now, string more) Next(ClueDef clue, PanelId place)
        {
            var open = ui.OpenPanelView;
            if (place != PanelId.None)
            {
                if (open != null)
                    return (open.Id == place ? There(clue) : Loc.T("Close this first (Esc)."), null);
                if (ui.PhoneView.IsUp)
                    return (Loc.T("Lower the phone first (Tab)."), null);
                // Out of the view: an arrow at the edge points to it (PointTo).
                if (interactor != null && !interactor.InView(place))
                    return (Loc.T("Follow the arrow: click it, or drag to turn."), null);
                return (clue.go, interactor == null || interactor.InReach(place) ? clue.why : Loc.T("It is across the room: click it to walk over, or walk with WASD."));
            }
            var phone = ui.PhoneView;
            if (open != null || !phone.IsUp)
                return (Loc.T("Press Tab to raise your phone."), clue.why);
            var app = AppOf(clue, phone);
            if (app == null || phone.AppOnTop == app)
                return (There(clue), null);
            string way = phone.AppOnTop != null ? "Go back, then open {0}."
                       : phone.Top == phone.CallView ? "On the phone, press Apps, then open {0}." : "Open {0}.";
            return (Loc.F(way, app.Name), clue.why);
        }

        /// <summary>What to do in the clue's place: get to the thing to circle and, once it is in sight, circle it.</summary>
        static string There(ClueDef clue) =>
            !string.IsNullOrEmpty(clue.circle) && clue.when.Exists(w => w.kind == ClueEvent.Marked && Markable.InSight(w.target)) ? clue.circle : clue.guide;

        /// <summary>The phone's app a clue is found in.</summary>
        PhoneApp AppOf(ClueDef clue, PhoneController phone)
        {
            var first = clue.when.Count > 0 ? clue.when[0] : null;
            var mark = first != null && first.kind == ClueEvent.Marked ? Marks.Find(m => m.id == first.target) : null;
            return mark?.place switch
            {
                MarkPlace.Contacts => phone.App<ContactsApp>(),
                MarkPlace.Chats => phone.App<ChatsApp>(),
                MarkPlace.Bank => phone.App<BankApp>(),
                _ => null,
            };
        }

        /// <summary>A step before the investigation: no "what you found" line yet, the call has not made its claim.</summary>
        void Show(int step, string about, string now, string more = null) =>
            ui.Tutorial.Show(step, Total, null, about == null ? null : Loc.T(about), Loc.T(now), more == null ? null : Loc.T(more));
    }
}
