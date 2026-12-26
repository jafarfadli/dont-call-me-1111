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
    /// The guide of a tutorial day (Day 0): one instruction at a time on the yellow note, from
    /// looking around to the verdict. Before the call it teaches looking, the newspaper and
    /// answering; once the caller holds, it walks through the day's clues in their order, saying
    /// for each what that place is for and what to do (<see cref="ClueDef.guide"/>), and showing
    /// what the last one taught. The step follows what has happened in the game, so doing things
    /// in another order never gets it stuck. The object a step is about is spotlit. The day's call
    /// waits for <see cref="ReadyForCall"/>.
    /// </summary>
    public class TutorialGuide : MonoBehaviour
    {
        /// <summary>Steps before the clues: look, open the newspaper, read it, answer, listen, reply, listen, the case card.</summary>
        const int Lead = 8;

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

        /// <summary>What the place just checked showed stays on the note until the next find.</summary>
        void OnFound(ClueDef clue) => learned = clue.text;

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
                        Show(1, "Hold the mouse button and drag to look around.");
                    else if (!paperOpened)
                    {
                        spot = PanelId.Newspaper;
                        Show(2, "Every morning's paper warns about the trick going round. Things you can use glow: click the newspaper on the desk.");
                    }
                    else if (!paperRead)
                        Show(3, "Read today's warning in the box on the right, then close the paper (Esc).");
                    else
                        Show(4, "Keep that warning in mind: your phone is about to ring.");
                    break;
                case DayDirector.Phase.OnCall:
                    if (director.IsRinging)
                        Show(4, "Your phone is ringing. Drag the green button to the right to answer.");
                    else if (director.HasDecision)
                        Show(6, "Pick a reply: click it, or press 1 or 2.");
                    else if (sawDecision)
                        Show(7, "Listen to what the caller asks you to do.");
                    else
                        Show(5, "Listen. What the caller says appears next to the phone, and each claim goes into your notebook on the left.");
                    break;
                case DayDirector.Phase.CaseCard:
                    Show(8, "This is the case. Her claims are in your notebook: you will check each one. Click Start investigating.");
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
                ui.Tutorial.Show(step, Total, learned, Way(place) + clue.guide);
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
                        ui.Tutorial.Show(Total - 1, Total, learned, Loc.T("Now judge each claim in your notebook: click TRUE or FALSE under it. One false claim is enough to hang up."));
                        return PanelId.None;
                    }
                ui.NotebookView?.Ask(null);
            }
            string last = ui.OpenPanelView != null ? "You have checked everything. Close this (Esc), then press Tab to raise your phone."
                        : ui.PhoneView.IsUp ? "You have checked everything. Give your verdict under the conversation: send the money, or hang up."
                                            : "You have checked everything. Press Tab to raise your phone and give your verdict.";
            ui.Tutorial.Show(Total, Total, learned, Loc.T(last));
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

        /// <summary>What stands between the player and the place, said first: a panel to close, the phone to lower or raise, a walk.</summary>
        string Way(PanelId place)
        {
            var open = ui.OpenPanelView;
            if (place != PanelId.None)
            {
                if (open != null)
                    return open.Id == place ? "" : Loc.T("Close this first (Esc).") + " ";
                if (ui.PhoneView.IsUp)
                    return Loc.T("Lower the phone first (Tab).") + " ";
                if (interactor == null)
                    return "";
                // Out of the view: an arrow at the edge points to it (PointTo).
                if (!interactor.InView(place))
                    return Loc.T("Follow the arrow: click it, or drag to turn.") + " ";
                return interactor.InReach(place) ? "" : Loc.T("It is across the room: click it to walk over, or walk with WASD.") + " ";
            }
            if (open != null || !ui.PhoneView.IsUp)
                return Loc.T("Press Tab to raise your phone.") + " ";
            return "";
        }

        /// <summary>A step before the investigation: no "what you found" line yet, the call has not made its claim.</summary>
        void Show(int step, string instruction) => ui.Tutorial.Show(step, Total, null, Loc.T(instruction));
    }
}
