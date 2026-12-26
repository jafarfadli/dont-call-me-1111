using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Gameplay;
using DontCallMe.Player;
using DontCallMe.UI;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace DontCallMe.Flow
{
    /// <summary>
    /// Training mode: a session of calls back to back at the desk, phone up, no walking (the Room scene
    /// runs this instead of a day when <see cref="SceneFlow.Training"/> is set). The player flags red flags
    /// while they are said (Space, or a click on the line: the sooner, the more points), answers the
    /// caller's ask against a short timer (keys 1 and 2), and can hang up (H) or hang up and call back a
    /// number of their choice (C) at any moment. Each call ends with a debrief: the truth, every red flag
    /// said (caught with its time, or missed), the ordinary lines flagged, the official rules and what to
    /// do instead. The session ends with the results. Every flag, decision and result goes to the playtest log.
    /// </summary>
    public class TrainingDirector : MonoBehaviour
    {
        public const int FlagPoints = 100;
        public const int FlagSpeedBonus = 50;
        public const int LateFlagPoints = 50;
        public const int WrongFlagPoints = -50;
        public const int SafePoints = 200;
        public const int CheckedRealPoints = 100;
        public const int ScammedPoints = -300;
        public const int FalseAlarmPoints = -100;
        public const int SlowPoints = -100;

        /// <summary>What a call that went wrong weighs against missed red flags when the results name the weak spot.</summary>
        const int WrongCall = 100;

        /// <summary>How long after a line ends a flag still counts as on time.</summary>
        const float FlagGrace = 1.5f;
        /// <summary>How long the phone rings before the call opens by itself.</summary>
        const float RingSeconds = 1.6f;
        /// <summary>
        /// How long the debrief waits before the next call: the pace picks up in the second half, and a debrief
        /// with a lot to read waits up to <see cref="DebriefMore"/> longer.
        /// </summary>
        const float DebriefSeconds = 15f;
        const float DebriefSecondsLater = 10f;
        const float DebriefMore = 10f;

        /// <summary>
        /// How a call went. Checked: an official number called back settled it. CalledScammers: the number the
        /// caller gave was called back. Intercepted: an official number was called, but an app the player had
        /// installed sent the call to the scammers. NoAnswer: the number called back was dead.
        /// </summary>
        public enum CallOutcome { Safe, Scammed, FalseAlarm, Slow, Checked, CalledScammers, Intercepted, NoAnswer }

        enum Phase { Idle, Starting, Ringing, OnCall, Picking, CallingBack, Debrief, Results }

        /// <summary>A caller line said during the call, and whether (and how fast) it was flagged.</summary>
        class HeardLine
        {
            public ConvLine line;
            public VisualElement bubble;
            public float shownAt;
            public float endsAt;
            public bool flagged;
            public float seconds;
            public int points;
        }

        class CallRecord
        {
            public ConversationData call;
            public ConvEnding ending;
            public CallOutcome outcome;
            /// <summary>Points for how the call ended (the flags' points are on each line).</summary>
            public int points;
            public readonly List<HeardLine> heard = new List<HeardLine>();
            public CallbackOption calledBack;
            public float askShownAt = -1f;
            public float decideSeconds = -1f;
            /// <summary>Hung up, or the ask is answered: what is said now is the ending, and flags are over.</summary>
            public bool closed;
            /// <summary>The call back went to the scammers through the app installed earlier.</summary>
            public bool intercepted;

            public int Total
            {
                get
                {
                    int t = points;
                    foreach (var h in heard)
                        if (h.flagged)
                            t += h.points;
                    return t;
                }
            }
        }

        UIManager ui;
        CallDirector director;
        MusicPlayer music;
        TrainingSheet sheet;
        Phase phase;
        List<ConversationData> calls = new List<ConversationData>();
        readonly List<CallRecord> records = new List<CallRecord>();
        CallRecord current;
        ConvEnding ended;
        bool callbackEnded;
        bool callbackWanted;
        bool advance;
        float advanceFrom;
        int picked = -1;
        int score;
        /// <summary>The app the player installed for a caller, if any: it answers every later call back to an official number.</summary>
        CallbackOption interceptor;
        /// <summary>The call where the app went on the phone (1-based), for the debrief.</summary>
        int installedOnCall;

        /// <summary>The session running in the room (tools and tests read it).</summary>
        public static TrainingDirector Current { get; private set; }

        /// <summary>
        /// What the session is doing, for tools and tests: "start", "ringing:3:Training_BankFraudDesk", "call:3:...",
        /// "ask:3:...", "picking:3:...", "callingback:3:...", "debrief:3:...:Safe", "results:758". In a browser
        /// it is also window.dcmTraining.
        /// </summary>
        public string State { get; private set; } = "";

#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void DCM_SetState(string state);
#endif

        void Report(string state)
        {
            if (State == state)
                return;
            State = state;
#if UNITY_WEBGL && !UNITY_EDITOR
            DCM_SetState(state);
#endif
        }

        string Tag => $"{records.Count}:{(current != null ? current.call.name : "")}";
        public bool Finished => phase == Phase.Results;
        public int Score => score;
        public int CallNumber => records.Count;
        public int CallCount => calls.Count;
        public bool InDebrief => phase == Phase.Debrief;
        public bool Picking => phase == Phase.Picking;

        // ---------------------------------------------------------------- start

        public void Begin(UIManager ui, CallDirector director, FirstPersonController player, MusicPlayer music, AudioClip calm, AudioClip tense, Transform seat)
        {
            this.ui = ui;
            this.director = director;
            this.music = music;
            Current = this;
            var set = TrainingSet.Load();
            calls = set != null ? set.Pick(new System.Random()) : new List<ConversationData>();
            if (ui == null || director == null || calls.Count == 0)
            {
                Debug.LogError("[Training] Nothing to play: run Tools → Don't Call Me → Content → Build Training Calls.");
                return;
            }
            VoicePacks.Want(calls);
            director.showEndingCard = false;
            director.hangUpAnyTime = true;
            director.ConversationEnded += OnEnded;
            director.LineShown += OnLineShown;
            ui.SpaceOnCall = FlagNow;
            ui.Transcript.AllowSkip = false;
            // No walking and no room objects: the session happens on the phone.
            var interactor = FindAnyObjectByType<Interactor>();
            if (interactor != null)
                interactor.enabled = false;
            if (player != null && seat != null)
                player.Sit(seat.position, seat.eulerAngles.y, Mathf.DeltaAngle(0f, seat.eulerAngles.x));
            GameClock.DayLabel = Loc.T("Training");
            ui.Hud.SetDayLabel(GameClock.DayLabel);
            ui.Hud.SetClock(false, false);
            GameClock.Start("10:00");
            GameClock.Running = true;
            if (music != null && calm != null)
                music.Play(calm, tense, 1.5f);

            sheet = new TrainingSheet();
            sheet.CallBackClicked += CallBack;
            sheet.HangUpClicked += HangUp;
            sheet.SetCall(0, calls.Count);
            ui.AddOverlay(sheet.Root);
            runName = PlaytestLog.TimeName();
            PlaytestLog.NoDay();
            PlaytestLog.Log("training_start", calls.Count.ToString(), string.Join(",", calls.ConvertAll(c => c.name)));
            StartCoroutine(Session());
        }

        void OnDestroy()
        {
            if (director != null)
            {
                director.ConversationEnded -= OnEnded;
                director.LineShown -= OnLineShown;
            }
            if (ui != null && ui.SpaceOnCall == (System.Action)FlagNow)
                ui.SpaceOnCall = null;
            if (Current == this)
                Current = null;
        }

        IEnumerator Session()
        {
            phase = Phase.Starting;
            Report("start");
            advance = false;
            var start = new TrainingStartCard(calls.Count, -WrongFlagPoints, () => advance = true);
            ui.ShowCard(start.Root);
            while (!advance)
                yield return null;
            ui.CloseCard(start.Root);
            for (int i = 0; i < calls.Count; i++)
                yield return PlayCall(i);
            ShowResults();
        }

        // ---------------------------------------------------------------- one call

        IEnumerator PlayCall(int index)
        {
            var call = calls[index];
            current = new CallRecord { call = call };
            records.Add(current);
            ended = null;
            callbackWanted = false;
            sheet.SetCall(index + 1, calls.Count);
            phase = Phase.Ringing;
            Report("ringing:" + Tag);
            music?.SetTension(0.35f);
            yield return new WaitForSeconds(0.6f);
            director.StartCall(call);
            yield return new WaitForSeconds(RingSeconds);
            // The call opens by itself: Training starts in the middle of things.
            (ui.PhoneView.Top as IncomingCallView)?.Slider.Complete();
            phase = Phase.OnCall;
            Report("call:" + Tag);
            sheet.SetCallActive(true);
            PlaytestLog.Log("training_call", call.name, call.isScam ? "scam" : "real");
            while (ended == null)
            {
                TrackAsk();
                yield return null;
            }
            sheet.SetCallActive(false);
            current.ending = ended;
            director.Finish();
            if (callbackWanted && call.training.callbacks.Count > 0)
                yield return CallBackRoutine(call);
            ScoreCall(current);
            // Going along with a caller's app puts it on the phone for the rest of the session.
            if (current.outcome == CallOutcome.Scammed && call.training.installsApp && interceptor == null &&
                call.training.intercept != null && call.training.intercept.lines.Count > 0)
            {
                interceptor = call.training.intercept;
                installedOnCall = index + 1;
                PlaytestLog.Log("app_installed", call.name);
            }
            yield return Debrief(index == calls.Count - 1, index >= calls.Count / 2 ? DebriefSecondsLater : DebriefSeconds);
        }

        /// <summary>When the caller's ask came up, and how long the answer took.</summary>
        void TrackAsk()
        {
            if (director.HasDecision)
            {
                if (current.askShownAt < 0f)
                {
                    current.askShownAt = Time.time;
                    Report("ask:" + Tag);
                    music?.SetTension(1f);
                }
            }
            else if (current.askShownAt >= 0f && current.decideSeconds < 0f)
            {
                current.decideSeconds = Time.time - current.askShownAt;
                current.closed = true;
                Report("answered:" + Tag);
                music?.SetTension(0.35f);
            }
        }

        void OnEnded(ConvEnding ending)
        {
            if (phase == Phase.OnCall || phase == Phase.Ringing)
                ended = ending ?? new ConvEnding { id = "none", verdict = Verdict.Refuse };
            else if (phase == Phase.CallingBack)
                callbackEnded = true;
        }

        // ---------------------------------------------------------------- red flags

        void OnLineShown(ConvLine line, VisualElement bubble, float speaking)
        {
            if ((phase != Phase.OnCall && phase != Phase.Ringing) || current == null || current.closed || line == null || bubble == null ||
                line.speaker != Speaker.Caller)
                return;
            // Without a clip the line is on screen about as long as it would take to say.
            float said = speaking > 0f ? speaking : Mathf.Clamp(line.text.Length / 15f, 1.2f, 6f);
            var heard = new HeardLine { line = line, bubble = bubble, shownAt = Time.time, endsAt = Time.time + said };
            current.heard.Add(heard);
            bubble.AddToClassList("flaggable");
            bubble.RegisterCallback<ClickEvent>(e =>
            {
                Flag(heard);
                e.StopPropagation();
            });
        }

        /// <summary>Space: flags the line being said, or the one that has just ended.</summary>
        void FlagNow()
        {
            if (phase != Phase.OnCall || current == null || current.closed)
                return;
            for (int i = current.heard.Count - 1; i >= 0; i--)
            {
                var h = current.heard[i];
                if (Time.time > h.endsAt + FlagGrace)
                    break;
                if (!h.flagged)
                {
                    Flag(h);
                    return;
                }
            }
            Sfx.Play(Sfx.Error, 0.35f);
        }

        void Flag(HeardLine h)
        {
            if (h == null || h.flagged || phase != Phase.OnCall || current == null || current.closed)
                return;
            h.flagged = true;
            h.seconds = Time.time - h.shownAt;
            bool onTime = Time.time <= h.endsAt + FlagGrace;
            if (h.line.IsRedFlag)
            {
                float said = Mathf.Max(1f, h.endsAt - h.shownAt);
                h.points = onTime ? FlagPoints + Mathf.RoundToInt(FlagSpeedBonus * Mathf.Clamp01(1f - h.seconds / said)) : LateFlagPoints;
            }
            else
            {
                h.points = WrongFlagPoints;
            }
            score += h.points;
            sheet.SetScore(score);
            sheet.Pop(h.points);
            sheet.SetFlags(CaughtSoFar());
            MarkBubble(h);
            Sfx.Play(h.points > 0 ? Sfx.Pen : Sfx.Error, 0.6f);
            PlaytestLog.Log("flag", h.line.text, $"{h.points} {h.seconds:0.00}");
        }

        static void MarkBubble(HeardLine h)
        {
            bool good = h.points > 0;
            h.bubble.AddToClassList(good ? "bubble--flag" : "bubble--wrong-flag");
            var ring = UIKit.Div("flag-ring", good ? null : "flag-ring--wrong");
            ring.pickingMode = PickingMode.Ignore;
            h.bubble.Add(ring);
            string text = (h.points > 0 ? "+" : "") + h.points.ToString(System.Globalization.CultureInfo.InvariantCulture) + (good ? "  ·  " + Loc.F("{0:0.0} s", h.seconds) : "");
            var tag = UIKit.Text(text, "flag-tag", good ? "flag-tag--good" : "flag-tag--bad");
            tag.pickingMode = PickingMode.Ignore;
            h.bubble.Add(tag);
        }

        int CaughtSoFar()
        {
            int n = 0;
            foreach (var r in records)
                foreach (var h in r.heard)
                    if (h.flagged && h.line.IsRedFlag)
                        n++;
            return n;
        }

        // ---------------------------------------------------------------- hanging up and calling back

        void HangUp()
        {
            if ((phase != Phase.OnCall && phase != Phase.CallingBack) || !director.IsCallActive)
                return;
            if (phase == Phase.OnCall && current != null)
                current.closed = true;
            PlaytestLog.Log("hang_up");
            director.HangUp();
        }

        void CallBack()
        {
            if (phase != Phase.OnCall || !director.IsCallActive || current == null || current.call.training.callbacks.Count == 0)
                return;
            callbackWanted = true;
            current.closed = true;
            PlaytestLog.Log("call_back");
            director.HangUp();
        }

        IEnumerator CallBackRoutine(ConversationData call)
        {
            phase = Phase.Picking;
            Report("picking:" + Tag);
            var options = call.training.callbacks;
            picked = -1;
            var picker = new CallbackPicker(options, i => picked = i);
            ui.ShowCard(picker.Root);
            while (picked < 0)
                yield return null;
            ui.CloseCard(picker.Root);
            var option = options[picked];
            current.calledBack = option;
            // The app installed for an earlier caller sends a call to an official number to the scammers.
            current.intercepted = interceptor != null && option.official;
            PlaytestLog.Log("call_back_number", option.number,
                            current.intercepted ? "intercepted" : option.official ? "official" : option.noAnswer ? "no answer" : "caller");
            phase = Phase.CallingBack;
            Report("callingback:" + Tag);
            callbackEnded = false;
            var outgoing = Outgoing(option, current.intercepted ? interceptor : null);
            director.StartOutgoing(outgoing);
            while (!callbackEnded)
                yield return null;
            director.Finish();
            Destroy(outgoing);
        }

        /// <summary>
        /// The call back as a conversation of its own (a copy: play mode never edits the assets). Intercepted,
        /// the number dialled shows as usual and the scammers answer in its place.
        /// </summary>
        static ConversationData Outgoing(CallbackOption o, CallbackOption interceptedBy)
        {
            var c = ScriptableObject.CreateInstance<ConversationData>();
            c.name = "callback";
            var answers = interceptedBy ?? o;
            var who = answers.answeredBy ?? new CallerInfo();
            var shown = o.answeredBy ?? new CallerInfo();
            c.caller = new CallerInfo { displayName = shown.displayName, number = o.number, portrait = shown.portrait, voice = who.voice, inContacts = shown.inContacts, recorded = answers.noAnswer };
            c.nodes.Add(new ConvNode { id = "start", lines = new List<ConvLine>(answers.lines), next = "end" });
            c.endings.Add(new ConvEnding { id = "end", verdict = Verdict.Verify });
            c.hangUpEndingId = "end";
            c.timeoutEndingId = "end";
            return c;
        }

        // ---------------------------------------------------------------- results of a call

        void ScoreCall(CallRecord r)
        {
            bool scam = r.call.isScam;
            var ending = r.ending;
            if (r.calledBack != null)
                r.outcome = r.intercepted ? CallOutcome.Intercepted
                          : r.calledBack.official ? CallOutcome.Checked
                          : r.calledBack.noAnswer ? CallOutcome.NoAnswer
                          : CallOutcome.CalledScammers;
            else if (ending != null && ending.timedOut)
                r.outcome = CallOutcome.Slow;
            else if (ending != null && ending.verdict == Verdict.GoAlong)
                r.outcome = scam ? CallOutcome.Scammed : CallOutcome.Safe;
            else if (ending != null && ending.verdict == Verdict.Verify)
                r.outcome = CallOutcome.Checked;   // "I'll check first": safe, a step slower on a real call
            else
                r.outcome = scam ? CallOutcome.Safe : CallOutcome.FalseAlarm;
            r.points = r.outcome switch
            {
                CallOutcome.Safe => SafePoints,
                CallOutcome.Checked => scam ? SafePoints : CheckedRealPoints,
                CallOutcome.Scammed => ScammedPoints,
                CallOutcome.FalseAlarm => FalseAlarmPoints,
                CallOutcome.Slow => SlowPoints,
                _ => 0,
            };
            score += r.points;
            sheet.SetScore(score);
            if (r.points != 0)
                sheet.Pop(r.points);
            int heard = 0, caught = 0, wrong = 0;
            foreach (var h in r.heard)
            {
                if (h.line.IsRedFlag)
                {
                    heard++;
                    if (h.flagged)
                        caught++;
                }
                else if (h.flagged)
                {
                    wrong++;
                }
            }
            PlaytestLog.Log("training_result", r.call.name,
                            $"{r.outcome} points {r.Total} flags {caught}/{heard} wrong {wrong} decide {r.decideSeconds:0.0}" + (r.calledBack != null ? " called " + r.calledBack.number : ""));
        }

        string OutcomeText(CallRecord r)
        {
            bool hungUp = r.ending != null && r.ending.id == r.call.hangUpEndingId;
            return r.outcome switch
            {
                CallOutcome.Safe when !r.call.isScam => Loc.T("You dealt with a real call"),
                CallOutcome.Safe when hungUp => Loc.T("You hung up: safe"),
                CallOutcome.Safe => Loc.T("You refused: safe"),
                CallOutcome.Scammed => Loc.T("You did what the scammer asked"),
                CallOutcome.FalseAlarm => Loc.T("You hung up on a real call: a false alarm"),
                CallOutcome.Slow when !r.call.isScam => Loc.T("Too slow: the caller gave up"),
                CallOutcome.Slow => Loc.T("Too slow: the caller kept pushing"),
                CallOutcome.Checked when r.calledBack == null => Loc.T("You chose to check first: safe"),
                CallOutcome.Checked => Loc.F("You called back {0}: checked", r.calledBack.number),
                CallOutcome.CalledScammers => Loc.F("You called back {0}: the scammers answered", r.calledBack.number),
                CallOutcome.Intercepted => Loc.F("You called back {0}, but the scammers' app took the call", r.calledBack.number),
                CallOutcome.NoAnswer => Loc.F("You called back {0}: no answer", r.calledBack.number),
                _ => "",
            };
        }

        IEnumerator Debrief(bool last, float seconds)
        {
            phase = Phase.Debrief;
            Report("debrief:" + Tag + ":" + current.outcome);
            music?.SetTension(0f);
            var r = current;
            var t = r.call.training;
            var info = new DebriefInfo
            {
                scam = r.call.isScam,
                title = string.IsNullOrEmpty(t.title) ? r.call.title : t.title,
                outcome = OutcomeText(r),
                good = r.outcome == CallOutcome.Safe || r.outcome == CallOutcome.Checked,
                outcomePoints = r.points,
                points = r.Total,
                instead = t.instead,
                still = r.call.IsVideo ? VideoFeed.WaveFrame(r.call.video) : null,
                last = last,
            };
            foreach (var h in r.heard)
            {
                if (h.line.IsRedFlag)
                    info.lines.Add(new DebriefLine
                    {
                        mark = h.flagged ? DebriefMark.Caught : DebriefMark.Missed,
                        text = h.line.text,
                        why = h.line.redFlag,
                        seconds = h.seconds,
                        rule = h.line.rule,
                        points = h.points,
                    });
                else if (h.flagged)
                    info.lines.Add(new DebriefLine { mark = DebriefMark.Wrong, text = h.line.text, points = h.points });
            }
            info.rules.AddRange(t.rules);
            foreach (int rule in t.rules)
                if (r.call.nodes[0].lines.Exists(l => l.rule == rule) && !r.heard.Exists(h => h.line.rule == rule))
                    info.ahead.Add(rule);
            if (r.intercepted)
                info.note = Loc.F("The app you installed on call {0} sent your call to the scammers. Once a caller has had you install an app, call back from someone else's phone.", installedOnCall);
            advance = false;
            // Space flags on the call that just ended: a press meant for its last line does not close the card unread.
            advanceFrom = Time.unscaledTime + UIManager.CardMoment;
            var card = new DebriefCard(info, () => advance = true);
            ui.ShowCard(card.Root);
            float left = Mathf.Clamp(ReadingTime(info), seconds, seconds + DebriefMore);
            while (!advance && left > 0f)
            {
                card.SetCountdown(Mathf.CeilToInt(left));
                left -= Time.deltaTime;
                yield return null;
            }
            ui.CloseCard(card.Root);
        }

        /// <summary>Seconds to run through a debrief at a brisk pace.</summary>
        static float ReadingTime(DebriefInfo info)
        {
            int letters = info.title.Length + info.outcome.Length + (info.instead ?? "").Length + (info.note ?? "").Length;
            foreach (var l in info.lines)
                letters += l.text.Length + (l.why ?? "").Length;
            foreach (int rule in info.rules)
                letters += TrainingRules.Text(rule).Length;
            return letters / (Loc.Ko ? 14f : 35f);
        }

        // ---------------------------------------------------------------- the end

        void ShowResults()
        {
            phase = Phase.Results;
            Report("results:" + score.ToString(CultureInfo.InvariantCulture));
            music?.SetTension(0f);
            var res = new ResultsInfo { score = score, calls = records.Count };
            // The weak spot: the kind of the calls that went wrong, or of the most red flags missed when none did.
            var weight = new Dictionary<string, int>();
            var worst = new Dictionary<string, (int weight, CallRecord call)>();
            float reaction = 0f;
            foreach (var r in records)
            {
                res.list.Add((r.call.training.title is { Length: > 0 } title ? title : r.call.title, Word(r.outcome),
                              r.outcome == CallOutcome.Safe || r.outcome == CallOutcome.Checked));
                switch (r.outcome)
                {
                    case CallOutcome.Safe:
                    case CallOutcome.Checked:
                        res.safe++;
                        break;
                    case CallOutcome.Scammed:
                        res.scammed++;
                        break;
                    case CallOutcome.FalseAlarm:
                        res.falseAlarms++;
                        break;
                    case CallOutcome.Slow:
                        res.slow++;
                        break;
                    case CallOutcome.CalledScammers:
                    case CallOutcome.Intercepted:
                        res.calledScammers++;
                        break;
                    case CallOutcome.NoAnswer:
                        res.noAnswer++;
                        break;
                }
                int missed = 0;
                foreach (var h in r.heard)
                {
                    if (h.line.IsRedFlag)
                    {
                        res.flagsHeard++;
                        if (h.flagged)
                        {
                            res.flagsCaught++;
                            reaction += h.seconds;
                        }
                        else
                        {
                            missed++;
                        }
                    }
                    else if (h.flagged)
                    {
                        res.wrongFlags++;
                    }
                }
                // One call that went wrong weighs more than all the flags missed in the others.
                bool wrongCall = r.outcome != CallOutcome.Safe && r.outcome != CallOutcome.Checked;
                string kind = r.call.training.kind;
                int w = (wrongCall ? WrongCall : 0) + missed;
                if (w > 0 && !string.IsNullOrEmpty(kind))
                {
                    weight[kind] = (weight.TryGetValue(kind, out int before) ? before : 0) + w;
                    if (!worst.TryGetValue(kind, out var most) || w > most.weight)
                        worst[kind] = (w, r);
                }
            }
            res.averageReaction = res.flagsCaught > 0 ? reaction / res.flagsCaught : 0f;
            int heaviest = 0;
            foreach (var kv in weight)
            {
                if (kv.Value > heaviest)
                {
                    heaviest = kv.Value;
                    res.weakest = kv.Key;
                }
            }
            res.weakestFailed = heaviest >= WrongCall;
            if (res.weakest != null && worst[res.weakest].call.call.training.rules.Count > 0)
                res.weakestRule = worst[res.weakest].call.call.training.rules[0];
            PlaytestLog.Log("training_end", score.ToString(CultureInfo.InvariantCulture),
                            $"safe {res.safe}/{res.calls} scammed {res.scammed} false {res.falseAlarms} slow {res.slow} called-scammers {res.calledScammers} no-answer {res.noAnswer} flags {res.flagsCaught}/{res.flagsHeard} wrong {res.wrongFlags} reaction {res.averageReaction:0.00}");
            // The trainer's sheet: written beside the playtest log at once (outside a browser), handed over by Save results.
            csv = Csv();
            PlaytestLog.SaveText(CsvName, csv, false);
            // The session is over: one card in the room, without the score sheet beside it or the phone.
            sheet.Root.Hide(true);
            ui.PhoneView.Raise(false);
            var card = new ResultsCard(res, Again, Menu, SaveResults);
            ui.ShowCard(card.Root);
        }

        /// <summary>What came of a call, in a word or two.</summary>
        static string Word(CallOutcome outcome) => outcome switch
        {
            CallOutcome.Safe => Loc.T("Safe"),
            CallOutcome.Checked => Loc.T("Checked"),
            CallOutcome.Scammed => Loc.T("Scammed"),
            CallOutcome.FalseAlarm => Loc.T("False alarm"),
            CallOutcome.Slow => Loc.T("Too slow"),
            CallOutcome.NoAnswer => Loc.T("No answer"),
            _ => Loc.T("Called the scammers"),
        };

        string csv;

        string runName;
        string CsvName => $"training-{runName}.csv";

        bool SaveResults()
        {
            PlaytestLog.Log("training_saved", CsvName);
            return PlaytestLog.SaveText(CsvName, csv ?? Csv(), true);
        }

        /// <summary>
        /// One row per call for a trainer: the call, its truth, how it went, the points, the red flags (caught,
        /// heard, wrongly flagged, average seconds), the seconds to answer the ask, and any call back.
        /// </summary>
        string Csv()
        {
            var b = new StringBuilder();
            b.AppendLine("session,language,call_no,call,truth,outcome,points_call,points_flags,points_total,flags_caught,flags_heard,flags_wrong,flag_seconds_avg,ask_seconds,called_back,called_back_result");
            var inv = CultureInfo.InvariantCulture;
            for (int i = 0; i < records.Count; i++)
            {
                var r = records[i];
                int caught = 0, heard = 0, wrong = 0;
                float seconds = 0f;
                foreach (var h in r.heard)
                {
                    if (h.line.IsRedFlag)
                    {
                        heard++;
                        if (h.flagged)
                        {
                            caught++;
                            seconds += h.seconds;
                        }
                    }
                    else if (h.flagged)
                    {
                        wrong++;
                    }
                }
                string result = r.calledBack == null ? "" : r.intercepted ? "intercepted" : r.calledBack.official ? "official" : r.calledBack.noAnswer ? "no answer" : "scammers";
                b.Append(Cell(PlaytestLog.Session)).Append(',')
                 .Append(Loc.Current).Append(',')
                 .Append((i + 1).ToString(inv)).Append(',')
                 .Append(Cell(string.IsNullOrEmpty(r.call.training.title) ? r.call.title : r.call.training.title)).Append(',')
                 .Append(r.call.isScam ? "scam" : "real").Append(',')
                 .Append(r.outcome).Append(',')
                 .Append(r.points.ToString(inv)).Append(',')
                 .Append((r.Total - r.points).ToString(inv)).Append(',')
                 .Append(r.Total.ToString(inv)).Append(',')
                 .Append(caught.ToString(inv)).Append(',')
                 .Append(heard.ToString(inv)).Append(',')
                 .Append(wrong.ToString(inv)).Append(',')
                 .Append(caught > 0 ? (seconds / caught).ToString("0.00", inv) : "").Append(',')
                 .Append(r.decideSeconds >= 0f ? r.decideSeconds.ToString("0.00", inv) : "").Append(',')
                 .Append(Cell(r.calledBack?.number ?? "")).Append(',')
                 .Append(result).AppendLine();
            }
            return b.ToString();
        }

        static string Cell(string s) => s.IndexOfAny(new[] { ',', '"', '\n' }) < 0 ? s : "\"" + s.Replace("\"", "\"\"") + "\"";

        void Again()
        {
            MusicPlayer.Current?.Stop(0.6f);
            ui.Fade.FadeOut(0.6f, SceneFlow.StartTraining);
        }

        void Menu()
        {
            MusicPlayer.Current?.Stop(0.6f);
            ui.Fade.FadeOut(0.6f, () => SceneFlow.Load(SceneFlow.Home));
        }

        // ---------------------------------------------------------------- keys

        void Update()
        {
            if (ui == null || ui.Paused || phase == Phase.Idle)
                return;
            // The phone comes up with each call; put away (Esc, a click on the room), Tab brings it back.
            var kb = Keyboard.current;
            if (kb == null)
                return;
            bool go = kb.spaceKey.wasPressedThisFrame || kb.enterKey.wasPressedThisFrame || kb.numpadEnterKey.wasPressedThisFrame;
            switch (phase)
            {
                case Phase.Starting:
                case Phase.Debrief:
                    if (go && Time.unscaledTime > advanceFrom)
                        advance = true;
                    break;
                case Phase.Picking:
                    for (int i = 0; i < 3; i++)
                        if (Digit(kb, i) && current != null && i < current.call.training.callbacks.Count)
                            picked = i;
                    break;
                case Phase.OnCall:
                    if (kb.hKey.wasPressedThisFrame)
                        HangUp();
                    else if (kb.cKey.wasPressedThisFrame)
                        CallBack();
                    break;
                case Phase.CallingBack:
                    if (kb.hKey.wasPressedThisFrame)
                        HangUp();
                    break;
            }
        }

        static bool Digit(Keyboard kb, int i) => i switch
        {
            0 => kb.digit1Key.wasPressedThisFrame || kb.numpad1Key.wasPressedThisFrame,
            1 => kb.digit2Key.wasPressedThisFrame || kb.numpad2Key.wasPressedThisFrame,
            2 => kb.digit3Key.wasPressedThisFrame || kb.numpad3Key.wasPressedThisFrame,
            _ => false,
        };

        // ---------------------------------------------------------------- tools and tests

        /// <summary>Goes on from the start card or the debrief (what Space does).</summary>
        public void Continue()
        {
            if (phase == Phase.Starting || phase == Phase.Debrief)
                advance = true;
        }

        /// <summary>Flags the line being said (what Space does on a call).</summary>
        public void FlagCurrent() => FlagNow();

        /// <summary>Picks a number on the call-back card (what keys 1 to 3 do).</summary>
        public void PickNumber(int index)
        {
            if (phase == Phase.Picking && current != null && index >= 0 && index < current.call.training.callbacks.Count)
                picked = index;
        }

        /// <summary>What C and H do.</summary>
        public void PressCallBack() => CallBack();
        public void PressHangUp() => HangUp();
    }
}
