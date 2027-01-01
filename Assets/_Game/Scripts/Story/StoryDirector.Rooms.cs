using System;
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Player;
using DontCallMe.UI;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.Story
{
    /// <summary>
    /// The verbs chapter 2 added: look about a room for as long as one likes, let an hour pass, write on the back of the
    /// red letter, look at Dad's watch, call out, and search the city against the clock.
    /// </summary>
    public partial class StoryDirector
    {
        // ---------------------------------------------------------------- looking about

        /// <summary>Something in a room that can be looked at or used.</summary>
        class Spot
        {
            /// <summary>Its name in the log and for tests (<see cref="Visit"/>).</summary>
            public string key;
            /// <summary>The PROP_ or the mark it is.</summary>
            public string thing;
            /// <summary>Where its ring sits, when that is not at the mark: somebody's face.</summary>
            public Vector3? at;
            public string prompt;
            /// <summary>It answers a click, but nothing says so: the player has to think of it.</summary>
            public bool quiet;
            public Func<IEnumerator> act;
        }

        bool lookedEnough;
        string visit;
        bool waitNow;

        /// <summary>
        /// Tests: goes to one of the spots of the room he is looking about, by its name ("wait" lets the time pass). In the
        /// search it goes to a place, or calls somebody ("call:haneul": the motel's number, not its door).
        /// </summary>
        public void Visit(string key) => visit = key;

        /// <summary>
        /// The player looks about: the things have rings on them, a click goes to one, and it goes on until one of them
        /// calls <see cref="EnoughLooking"/> or the player lets the time pass.
        /// </summary>
        /// <param name="wait">What the button that lets the time pass says; null: only a thing ends it.</param>
        IEnumerator LookAround(string id, string wait, string eye, string target, params Spot[] spots)
        {
            boxWanted = false;
            lookedEnough = waitNow = false;
            visit = null;
            var view = stage.View;
            view.AllRound = true;
            var rings = new StorySpots(spots.Length);
            if (wait != null)
            {
                var b = UIKit.Btn("", () => waitNow = true, "story-wait");
                b.Add(UIKit.Text(wait, "story-wait__text"));
                b.Add(UIKit.Text(Loc.T("Space"), "story-wait__key"));
                rings.Root.Add(b);
            }
            ui.AddOverlay(rings.Root);
            if (!lookTold)
            {
                lookTold = true;
                ShowNote(L("Look around: drag to turn, click what has a ring.", "둘러보자. 끌어서 돌아보고, 동그라미가 있는 것을 누르면 된다."));
            }
            for (int i = 0; i < spots.Length; i++)
                Offer(spots[i], !spots[i].quiet);
            Report("look:" + id);
            pressed = false;
            // Whoever taps Space through what somebody says does not leave the room with one tap too many.
            float asked = Time.time + 0.7f;
            while (!lookedEnough && !waitNow)
            {
                if (pressedByKey && Time.time < asked)
                    pressed = false;
                int over = -1;
                if (Free)
                {
                    over = Under(spots, rings);
                    if (over >= 0 && !spots[over].quiet)
                        ui.ShowPrompt(spots[over].prompt, Pointing.Position);
                    else
                        ui.HidePrompt();
                }
                rings.Root.Hide(!Free);
                for (int i = 0; i < spots.Length; i++)
                    if (!spots[i].quiet && Prop(spots[i]) is StoryProp p)
                        p.Wash(true, i == over);
                int go = visit != null ? Array.FindIndex(spots, s => s.key == visit) : pressed && !pressedByKey ? over : -1;
                if (pressed && pressedByKey || visit == "wait")
                    waitNow = wait != null;
                pressed = false;
                visit = null;
                if (go >= 0)
                {
                    ShowNote(null);
                    ui.HidePrompt();
                    rings.Root.Hide(true);
                    for (int i = 0; i < spots.Length; i++)
                        Offer(spots[i], false);
                    view.AllRound = false;
                    Log("look", spots[go].key);
                    Report("visit:" + spots[go].key);
                    Sfx.Play(Sfx.Hover, 0.8f);
                    yield return spots[go].act();
                    boxWanted = false;
                    if (!lookedEnough)
                    {
                        // Back again, and no faster than one runs.
                        view.Move(stage.Mark(eye), stage.Mark(target), Mathf.Clamp(Vector3.Distance(view.transform.position, stage.Mark(eye)) / 4.5f, 0.9f, 2.2f), 62f);
                        view.AllRound = true;
                        for (int i = 0; i < spots.Length; i++)
                            Offer(spots[i], !spots[i].quiet);
                        Report("look:" + id);
                        asked = Time.time + 0.7f;
                    }
                    pressed = false;
                }
                yield return null;
            }
            view.AllRound = false;
            ShowNote(null);
            ui.HidePrompt();
            rings.Root.RemoveFromHierarchy();
            for (int i = 0; i < spots.Length; i++)
                Offer(spots[i], false);
        }

        bool lookTold;

        /// <summary>He has seen enough: whatever he is doing ends the looking about.</summary>
        void EnoughLooking() => lookedEnough = true;

        StoryProp Prop(Spot spot) => spot.thing.StartsWith("PROP_") ? stage.Find(spot.thing)?.GetComponent<StoryProp>() : null;

        void Offer(Spot spot, bool on) => Prop(spot)?.Offer(on);

        Vector3 Where(Spot spot) => spot.at ?? (spot.thing.StartsWith("PROP_") ? stage.Find(spot.thing).GetComponent<StoryProp>().Middle : stage.Mark(spot.thing));

        /// <summary>The spot under the pointer (-1: none), and the rings where the things are on the screen.</summary>
        int Under(Spot[] spots, StorySpots rings)
        {
            var cam = stage.View.Camera;
            bool room = Pointing.Here && !ui.IsPointerOverUI();
            var at = (Vector2)Pointing.Position;
            var ray = cam.ScreenPointToRay(at);
            int found = -1;
            float nearest = Screen.height * 0.075f;
            var places = new Vector2?[spots.Length];
            for (int i = 0; i < spots.Length; i++)
            {
                var p = cam.WorldToScreenPoint(Where(spots[i]));
                bool seen = p.z > 0f && p.x > 0f && p.x < Screen.width && p.y > 0f && p.y < Screen.height;
                places[i] = seen ? (Vector2)p : (Vector2?)null;
                if (!room)
                    continue;
                float far = seen ? Vector2.Distance(p, at) : float.MaxValue;
                if (Prop(spots[i]) is StoryProp prop && prop.Under(ray))
                    far = Mathf.Min(far, 1f);
                if (far < nearest)
                {
                    nearest = far;
                    found = i;
                }
            }
            for (int i = 0; i < spots.Length; i++)
                rings.Put(i, spots[i].quiet ? null : places[i], i == found);
            return found;
        }

        // ---------------------------------------------------------------- time and ways

        /// <summary>A short dark, with the hour and the place on it; the scene changes behind it. (A beat of the day has <see cref="Beat"/>.)</summary>
        IEnumerator Dark(string time, string label, Action behind, float hold = 0.75f)
        {
            boxWanted = false;
            box.SetVisible(false);
            speaking = null;
            ui.PhoneView.Raise(false);
            var card = new StoryBeatCard(time, label);
            ui.AddOverlay(card.Root);
            ui.HideHints = true;
            yield return null;
            yield return null;
            card.SetShown(true);
            yield return new WaitForSeconds(0.45f);
            if (!string.IsNullOrEmpty(time))
                Clock(time);
            behind?.Invoke();
            yield return new WaitForSeconds(hold);
            card.SetShown(false);
            yield return new WaitForSeconds(0.45f);
            card.Root.RemoveFromHierarchy();
            ui.HideHints = false;
        }

        /// <summary>He walks there: his feet, and the eyes with them.</summary>
        IEnumerator Walk(Vector3 eye, Vector3 target, float seconds, int steps, float fov = 62f)
        {
            stage.View.Run(eye, target, seconds, fov, steps);
            for (int i = 0; i < steps; i++)
            {
                Sfx.Play(Sfx.Footstep, 0.9f);
                yield return new WaitForSeconds(seconds / steps);
            }
        }

        IEnumerator Walk(string eye, string target, float seconds, int steps, float fov = 62f) => Walk(stage.Mark(eye), stage.Mark(target), seconds, steps, fov);

        /// <summary>The path along the top goes on to a beat without a dark card: he is still walking.</summary>
        void Step(int index)
        {
            bar.SetBeat(index);
            Report("beat:" + index);
            Log("beat", $"{GameClock.Now} {bar.Beats[index].label}");
        }

        // ---------------------------------------------------------------- papers

        IEnumerator Paper(VisualElement root)
        {
            Report("say");
            boxWanted = false;
            root.RegisterCallback<ClickEvent>(e => pressed = true);
            ui.AddOverlay(root);
            ui.HideHints = true;
            Sfx.Play(Sfx.Paper);
            yield return new WaitForSeconds(0.5f);
            pressed = false;
            while (!pressed)
                yield return null;
            pressed = false;
            root.RemoveFromHierarchy();
            ui.HideHints = false;
            Sfx.Play(Sfx.Paper, 0.7f);
        }

        /// <summary>The list on the back of the red letter; whoever is new on it gets a circle.</summary>
        IEnumerator WhoKnew(string heading, int fresh, params (string name, string remark)[] names)
        {
            Sfx.Play(Sfx.Pen, 0.8f);
            yield return Paper(new StoryList(heading, names, fresh).Root);
        }

        // ---------------------------------------------------------------- the phone

        /// <summary>He calls somebody himself, and they say what they have to say.</summary>
        IEnumerator CallOut(ConversationData call)
        {
            boxWanted = false;
            ended = null;
            heard = 0;
            Log("dial", call.name);
            Report("call:lines:" + call.name);
            director.StartOutgoing(call);
            while (ended == null)
                yield return null;
            Report($"call:ended:{call.name}:heard");
            PutPhoneAway();
            yield return new WaitForSeconds(0.4f);
        }

        /// <summary>A chat that was not on his phone this morning.</summary>
        void Thread(string id, string title, string avatar) =>
            chats.AddThread(new ChatThread { id = id, title = title, avatar = avatar, messages = new List<ChatMessage>() });

        /// <summary>Nuri Card Care is on his phone now, and with it a contact he never added.</summary>
        /// <param name="aloud">He installs it now; false: it has been there since the morning.</param>
        void InstallCare(bool aloud = true)
        {
            flags["app"] = true;
            care = new CareApp();
            ui.PhoneView.Install(care);
            ui.Phone.contacts.Add(new Contact { name = L("Prosecutors' Office", "검찰청"), number = StoryContent.ChaMasked, portrait = "av_st_police", memo = L("Added today by Nuri Card Care", "오늘 누리카드 케어가 추가함") });
            if (!aloud)
                return;
            ui.Toast("app_care", Loc.T("Nuri Card Care"), L("Installed. You are protected.", "설치되었습니다. 안전하게 보호됩니다."));
            Sfx.Play(Sfx.Success, 0.5f);
        }

        CareApp care;

        /// <summary>The app has kept this many of somebody's calls from him.</summary>
        void Blocked(string who, int calls)
        {
            if (care == null)
                return;
            care.Blocked.RemoveAll(b => b.who == who);
            care.Blocked.Add((who, calls));
        }

        // ---------------------------------------------------------------- Dad's watch

        /// <summary>He lifts his arm and looks at the watch; it stays before his eyes until <see cref="ArmDown"/>.</summary>
        IEnumerator ArmUp(string hhmmss, float speed = 1f)
        {
            boxWanted = false;
            var p = hhmmss.Split(':');
            var cam = stage.View.Camera.transform;
            stage.HoldWatch(cam.position, cam.forward, int.Parse(p[0]) * 3600 + int.Parse(p[1]) * 60 + int.Parse(p[2]), speed);
            stage.View.Move(cam.position, stage.WatchDial, 1.1f, 31f);
            yield return new WaitForSeconds(1.2f);
        }

        void ArmDown(Vector3 target, float seconds = 1f)
        {
            stage.View.Look(target, seconds, 62f);
            StartCoroutine(Later(seconds * 0.7f, stage.LowerWatch));
        }

        static IEnumerator Later(float seconds, Action what)
        {
            yield return new WaitForSeconds(seconds);
            what();
        }

        static void TickAloud() => Sfx.Play(Sfx.Tick);

        static void BeepAloud() => Sfx.Play(Sfx.MonitorBeep, 0.5f);
    }
}
