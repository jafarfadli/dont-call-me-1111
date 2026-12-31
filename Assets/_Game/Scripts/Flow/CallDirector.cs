using System;
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.Flow
{
    /// <summary>
    /// Runs one call at a time on the UI templates: the forced incoming call (slide to answer),
    /// voiced lines revealed as they are spoken, decisions with the patience timer and pressure
    /// lines (a caller who gets no answer goes on with what they want), the hold (the caller waits on the line while the player investigates and can ask
    /// questions), the verdict on the call and the endings. A <see cref="DayDirector"/> drives
    /// the hold's clock.
    /// </summary>
    public class CallDirector : MonoBehaviour
    {
        [SerializeField] UIManager ui;
        [Tooltip("Off during a day: the DayDirector shows the result the next morning instead.")]
        public bool showEndingCard = true;
        [Tooltip("Training: the phone's red button hangs up at any moment, not only through the verdict.")]
        public bool hangUpAnyTime;

        enum State { Idle, Ringing, Active, Ending }

        State state;
        ConversationData conv;
        string title;
        string voice;
        CallerInfo caller;
        float callSeconds;
        ConvDecision pending;
        float patience;
        float patienceMax;
        bool timerRunning;
        bool lineClosed;
        bool onHold;
        bool inLine;
        bool skip;
        readonly HashSet<PressureLine> firedPressure = new HashSet<PressureLine>();
        readonly HashSet<ConvQuestion> asked = new HashSet<ConvQuestion>();
        readonly Queue<ConvLine> sayQueue = new Queue<ConvLine>();
        IncomingCallView incoming;
        InCallView inCall;
        /// <summary>The verdict on the call, from the moment the caller waits for it.</summary>
        VerdictPanel verdict;
        Coroutine running;
        /// <summary>The caller fills the wait with a line of their own (<see cref="Say"/>): a question may cut it short.</summary>
        bool filling;
        /// <summary>The question that cut it short, put as soon as the caller has stopped.</summary>
        ConvQuestion next;

        /// <summary>The caller has made the ask and is holding the line.</summary>
        public event Action HoldStarted;

        /// <summary>The player put a question to the holding caller (in the Story: gave one of the replies).</summary>
        public event Action<ConvQuestion> Asked;

        /// <summary>The conversation reached an ending (after its closing lines).</summary>
        public event Action<ConvEnding> ConversationEnded;

        /// <summary>A line is on screen: its bubble (null for a system line) and how long its voice takes (0 without a clip).</summary>
        public event Action<ConvLine, VisualElement, float> LineShown;

        /// <summary>A line has been said (or skipped to its end).</summary>
        public event Action<ConvLine> LineDone;

        /// <summary>The call has been answered and is on screen.</summary>
        public bool IsCallActive => state == State.Active || state == State.Ending;
        public bool IsRinging => state == State.Ringing;
        public bool IsBusy => state != State.Idle;
        public bool OnHold => onHold && state == State.Active;
        /// <summary>The caller is waiting for one of the two replies.</summary>
        public bool HasDecision => pending != null;
        /// <summary>A line is being said (or about to be): <see cref="SkipLine"/> cuts it short.</summary>
        public bool CanSkip => inLine && !skip;

        /// <summary>A case is on the line: the phone is only for investigating and the verdict is given on the call.</summary>
        public bool IsCaseCall => conv != null && (state == State.Active || state == State.Ending);
        public ConversationData Current => conv;
        public float CallSeconds => callSeconds;

        /// <summary>Screen-edge pressure from outside a decision (the day's deadline); negative for none.</summary>
        public float ExternalPressure { get; set; } = -1f;

        PhoneController Phone => ui.PhoneView;

        void Awake()
        {
            if (ui == null)
                ui = FindAnyObjectByType<UIManager>();
        }

        // ---------------------------------------------------------------- start

        public void StartCall(ConversationData data)
        {
            if (IsBusy || data == null || ui == null)
                return;
            VoicePacks.Also(data);
            conv = data;
            caller = data.caller;
            voice = data.caller.voice;
            var contact = ui.Phone.FindContact(caller.number);
            title = contact != null ? contact.name : Loc.T("Unknown");
            OpenCase();
            state = State.Ringing;
            ui.ClosePanel();
            Phone.Raise(true);
            Phone.Locked = true;
            incoming = new IncomingCallView(Phone, caller, title, data.IsVideo ? Loc.T("INCOMING VIDEO CALL") : null);
            incoming.Slider.Answered += Answer;
            Phone.ShowOnly(incoming);
            Sfx.Play(Sfx.CallIn, 0.9f);
            Sfx.Loop(Sfx.Ring, 0.9f);
        }

        void Answer()
        {
            if (state != State.Ringing)
                return;
            Sfx.StopLoop();
            Phone.Locked = false;
            Phone.RemoveScreen(incoming);
            incoming = null;
            BeginCallScreen(caller, title, Loc.T(conv.IsVideo ? "VIDEO CALL" : "ON CALL"), allowHangUp: hangUpAnyTime, video: conv.IsVideo ? conv.video : null);
            state = State.Active;
            ui.Transcript.Open(caller, title);
            ui.Transcript.SkipClicked = SkipLine;
            ui.CallHud.Set(title, caller.number, caller.portrait);
            ui.Transcript.AddSystem(Loc.F("Call started at {0}", GameClock.Now));
            PlaytestLog.Answer();
            running = StartCoroutine(PickUp());
        }

        /// <summary>The breath after a call is picked up, before anyone speaks: the caller does not talk into the tone.</summary>
        const float PickUpBreath = 0.45f;

        IEnumerator PickUp()
        {
            yield return new WaitForSeconds(PickUpBreath);
            running = null;
            Run(conv.nodes.Count > 0 ? conv.nodes[0] : null);
        }

        /// <summary>
        /// An outgoing call (Training's call back): the number rings out for a moment, then whoever answers
        /// says the conversation's lines. The phone's red button hangs up at any time.
        /// </summary>
        public void StartOutgoing(ConversationData data)
        {
            if (IsBusy || data == null || ui == null)
                return;
            VoicePacks.Also(data);
            conv = data;
            caller = data.caller;
            voice = data.caller.voice;
            var contact = ui.Phone.FindContact(caller.number);
            title = contact != null ? contact.name : !string.IsNullOrEmpty(caller.displayName) ? caller.displayName : caller.number;
            OpenCase();
            ui.ClosePanel();
            Phone.Raise(true);
            BeginCallScreen(caller, title, Loc.T("CALLING"));
            state = State.Active;
            ui.Transcript.Open(caller, title);
            ui.Transcript.SkipClicked = SkipLine;
            ui.CallHud.Set(title, caller.number, caller.portrait);
            ui.Transcript.AddSystem(Loc.F("Calling {0}", caller.number));
            running = StartCoroutine(RingOut());
        }

        IEnumerator RingOut()
        {
            Sfx.Loop(Sfx.Ring, 0.3f);
            yield return new WaitForSeconds(1.8f);
            Sfx.StopLoop();
            Sfx.Play(Sfx.Answer, 0.6f);
            inCall?.SetStatus(Loc.T(caller.recorded ? "NOT CONNECTED" : "ON CALL"));
            yield return new WaitForSeconds(PickUpBreath);
            running = null;
            Run(conv.nodes.Count > 0 ? conv.nodes[0] : null);
        }

        /// <summary>Shows the in-call screen in place of whatever the phone showed.</summary>
        void BeginCallScreen(CallerInfo who, string name, string status, bool allowHangUp = true, VideoCall video = null)
        {
            if (inCall != null)
                Phone.RemoveScreen(inCall);
            inCall = new InCallView(Phone, who, name, status, video);
            // On a case the call ends through the verdict: the phone's red button waits for it, then asks the same question.
            verdict = null;
            inCall.HangUpClicked += () =>
            {
                if (allowHangUp)
                    HangUp();
                else
                    verdict?.AskHangUp();
            };
            inCall.SetHangUpEnabled(allowHangUp);
            Phone.CallView = inCall;
            Phone.ShowOnly(inCall);
            callSeconds = 0f;
            lineClosed = false;
        }

        void OpenCase()
        {
            ui.CurrentCase = new CaseFile { caller = caller, callerTitle = $"{title}, {caller.number}" };
            asked.Clear();
            sayQueue.Clear();
            onHold = false;
            filling = false;
            next = null;
        }

        // ---------------------------------------------------------------- playback

        void Run(ConvNode node)
        {
            if (running != null)
                StopCoroutine(running);
            running = node != null ? StartCoroutine(PlayNode(node)) : null;
        }

        IEnumerator PlayNode(ConvNode node)
        {
            foreach (var line in node.lines)
                yield return PlayLine(line, caller.portrait, voice);
            running = null;
            if (node.hasDecision)
            {
                Present(node.decision);
                yield break;
            }
            if (node.holds)
            {
                if (node.replies != null)
                {
                    conv.questions = node.replies;
                    conv.holdPrompt = node.prompt;
                    asked.Clear();
                }
                EnterHold();
                yield break;
            }
            GoTo(node.next);
        }

        /// <summary>
        /// One line. A voiced caller line is heard and its text is revealed while it is spoken;
        /// without a voice the caller "types" for a moment first. <see cref="SkipLine"/> shows the
        /// whole line at once, stops its voice and moves on.
        /// </summary>
        IEnumerator PlayLine(ConvLine line, string portrait, string voiceId)
        {
            bool fromCaller = line.speaker == Speaker.Caller;
            // A passed-on call: someone else says this line in their own voice.
            var sound = fromCaller ? VoiceBank.Lookup(string.IsNullOrEmpty(line.voice) ? voiceId : line.voice, line.Spoken) : null;
            SetSkippable(true);
            if (VoicePacks.WaitFor(sound))
            {
                // A slow connection: the caller "types" until the voice is here, or for so long.
                SetTyping(true, portrait);
                do
                    yield return null;
                while (!skip && VoicePacks.WaitFor(sound));
                SetTyping(false, portrait);
            }
            else if (fromCaller && !VoicePacks.Has(sound))
            {
                SetTyping(true, portrait);
                yield return Wait(Mathf.Clamp(line.text.Length / 32f, 0.7f, 2.4f));
                SetTyping(false, portrait);
            }
            else
            {
                yield return Wait(fromCaller ? 0.2f : 0.25f);
            }
            // A second call beeps in on the line (a system line acting "call waiting").
            if (line.speaker == Speaker.System && line.act == "callwaiting")
                Sfx.Play(Sfx.Buzz, 0.9f);
            // Put on hold: the tune plays to its end.
            bool tune = line.speaker == Speaker.System && line.act == "holdtune";
            if (tune)
                Sfx.Play(Sfx.HoldTune);
            float speaking = skip ? 0f : VoicePlayer.Play(sound);
            var face = fromCaller ? inCall?.Video : null;
            if (face != null)
            {
                // Without a voice clip the face talks as long as the line would take to say. Whoever speaks from beside the
                // camera has a voice of their own, and the lips in the picture stay as they are.
                if (string.IsNullOrEmpty(line.voice) || line.voice == voiceId)
                    face.Talk(speaking > 0f ? speaking : Mathf.Clamp(line.text.Length / 15f, 1f, 6f), VoicePlayer.Shape);
                if (!string.IsNullOrEmpty(line.act))
                    ShowFace(line.act);
            }
            var bubble = Show(line.speaker, line.text, line.facts, portrait, speaking, line.claim);
            LineShown?.Invoke(line, bubble, speaking);
            if (line.facts != null)
                foreach (var f in line.facts)
                    ui.CurrentCase?.AddFact(f);
            Deliver(line.deliver);
            if (speaking > 0f)
                yield return Wait(speaking);
            face?.Hush();
            // A wave is seen to its end before the caller goes on.
            if (face != null && !string.IsNullOrEmpty(line.act) && !skip)
                yield return Wait(VideoFeed.WaveSeconds);
            // Noted once it has been said (or skipped to the end).
            if (!string.IsNullOrEmpty(line.claim))
                ui.Notebook?.Hear(line.claim);
            if (!skip)
                yield return Wait(line.pauseAfter + (fromCaller ? 0.3f : 0.1f));
            if (skip)
            {
                VoicePlayer.Stop();
                if (tune)
                    Sfx.Stop(Sfx.HoldTune);
                ui.Transcript.FinishLine();
                yield return new WaitForSeconds(0.12f);
            }
            SetSkippable(false);
            LineDone?.Invoke(line);
        }

        /// <summary>Waits (game time), or less when the line is skipped.</summary>
        IEnumerator Wait(float seconds)
        {
            for (float t = 0f; t < seconds && !skip; t += Time.deltaTime)
                yield return null;
        }

        /// <summary>Cuts the line being said short (Space, or the transcript's Skip button).</summary>
        public void SkipLine()
        {
            if (!CanSkip || skip)
                return;
            skip = true;
            PlaytestLog.Log("skip");
        }

        void SetSkippable(bool on)
        {
            inLine = on;
            skip = false;
            ui.Transcript.SetSkippable(on);
            ui.CallHud.Speaking = on;
        }

        void SetTyping(bool on, string portrait) => ui.Transcript.SetTyping(on && !caller.recorded, portrait);

        /// <summary>The caller does something on camera: the phone comes up on the call so the player sees it.</summary>
        void ShowFace(string act)
        {
            ui.ClosePanel();
            Phone.Raise(true);
            if (Phone.Top != inCall)
                Phone.ReturnToCall();
            inCall.Video.Act(act);
        }

        /// <param name="claim">The claim the line makes, if any: on a Write day every caller line can be pinned to the notebook.</param>
        /// <returns>The line's bubble; null for a system line and for the network's recording.</returns>
        VisualElement Show(Speaker speaker, string text, List<Fact> facts, string portrait, float reveal = 0f, string claim = null)
        {
            // The network's recording is heard, but nobody says it: it stands among the call's own notices.
            bool recording = speaker == Speaker.Caller && caller.recorded;
            if (recording)
                ui.CallHud.SetLine(text);
            if (speaker == Speaker.System || recording)
            {
                ui.Transcript.AddSystem(text);
                return null;
            }
            var bubble = ui.Transcript.AddLine(speaker, text, facts, portrait, reveal);
            if (reveal <= 0f)
                Sfx.Play(Sfx.Type, 0.6f);
            if (speaker == Speaker.Caller)
            {
                ui.CallHud.SetLine(text);
                Pinnable.Attach(bubble, ui.Notebook, text, claim);
                // An answer that tells something can be circled as evidence. On a Write day a click
                // on the line pins it, so a small button circles it instead.
                if (bubble != null)
                {
                    var notebook = ui.Notebook;
                    var handle = notebook != null && notebook.WritesOwn ? new Label(Loc.T("Circle")) : null;
                    if (handle != null)
                        handle.pickingMode = PickingMode.Position;
                    if (Markable.Attach(bubble, ui, MarkPlace.Call, text, "\"" + text + "\"", Loc.T("The call"), handle))
                        bubble.parent.AddToClassList("line__col--ringed");
                }
            }
            return bubble;
        }

        public void Deliver(List<Delivery> items)
        {
            if (items == null)
                return;
            foreach (var d in items)
            {
                switch (d.kind)
                {
                    case DeliveryKind.BankDeposit:
                        Phone.App<BankApp>().Deposit(d.amount, d.from, d.text);
                        break;
                    case DeliveryKind.ChatMessage:
                        Phone.App<ChatsApp>().Append(d.from, new ChatMessage { sender = d.title, when = Loc.Today + " " + GameClock.Now, text = d.text });
                        break;
                }
            }
        }

        // ---------------------------------------------------------------- decisions

        void Present(ConvDecision d)
        {
            pending = d;
            patienceMax = Mathf.Max(5f, d.patienceSeconds);
            patience = patienceMax;
            firedPressure.Clear();
            ui.Transcript.ShowDecision(d, Pick);
            timerRunning = true;
        }

        void Pick(int index)
        {
            if (pending == null)
                return;
            var option = index == 0 ? pending.a : pending.b;
            PlaytestLog.Log("reply", (index + 1).ToString(), option.label);
            ClearDecision();
            running = StartCoroutine(AfterPick(option));
        }

        IEnumerator AfterPick(ConvOption option)
        {
            if (!string.IsNullOrEmpty(option.playerLine))
            {
                Show(Speaker.Player, option.playerLine, null, null);
                yield return new WaitForSeconds(0.5f);
            }
            running = null;
            GoTo(option.next);
        }

        void GoTo(string id)
        {
            if (conv == null)
                return;
            var node = conv.FindNode(id);
            if (node != null)
            {
                Run(node);
                return;
            }
            var ending = conv.FindEnding(id);
            if (ending != null)
            {
                EndWith(ending, caller.portrait, voice);
                return;
            }
            Debug.LogError($"[CallDirector] {conv.name}: no node or ending called '{id}'");
            Cleanup();
        }

        /// <summary>
        /// Nobody answered the caller in time. Before the ask both replies lead to the same place, so the caller goes on
        /// there, by way of what either answer would have claimed (Day 3: the parcel is held); an ask that the replies
        /// answer differently (Training) runs the call out.
        /// </summary>
        void LeftUnanswered()
        {
            ConvNode a = conv.FindNode(pending.a.next), b = conv.FindNode(pending.b.next);
            var on = a != null && b != null && a.next == b.next ? conv.FindNode(a.next) : null;
            ClearDecision();
            if (on == null)
            {
                ui.Transcript.AddSystem(Loc.T("You took too long."), "bad");
                GoTo(conv.timeoutEndingId);
                return;
            }
            PlaytestLog.Log("no_reply");
            ui.Transcript.AddSystem(Loc.T("You said nothing."));
            bool claims = a.lines.Exists(l => !string.IsNullOrEmpty(l.claim) && b.lines.Exists(m => m.claim == l.claim));
            Run(claims ? a : on);
        }

        void ClearDecision()
        {
            pending = null;
            ui.Transcript.ShowIdle();
            ui.CallHud.SetDecision(false, 0f, 1f);
        }

        // ---------------------------------------------------------------- the hold

        /// <summary>
        /// The day shows its case card once the caller has asked: the questions and the verdict come up after it, with
        /// <see cref="OpenHold"/>, so nobody is offered a choice that a card then covers.
        /// </summary>
        public bool CaseCardFirst { get; set; }

        void EnterHold()
        {
            onHold = true;
            if (!CaseCardFirst)
                OpenHold();
            HoldStarted?.Invoke();
        }

        /// <summary>Offers the questions and the verdict.</summary>
        public void OpenHold()
        {
            if (!OnHold)
                return;
            ShowHoldOptions();
            // A Story call is answered with its replies; there is no verdict to give.
            if (string.IsNullOrEmpty(conv.holdPrompt))
            {
                verdict = BuildVerdict();
                ui.Transcript.ShowVerdict(verdict);
                inCall?.SetHangUpEnabled(true);
            }
        }

        // ---------------------------------------------------------------- the verdict

        ActionTrigger TransferTrigger => conv.actions.Find(a => a.kind == ActionKind.Transfer);

        VerdictPanel BuildVerdict()
        {
            var info = conv.verdict ?? new VerdictInfo();
            var t = TransferTrigger;
            string detail = info.goAlongDetail;
            string sendTitle = (info.goAlong ?? Loc.T("GO ALONG")).ToUpperInvariant() + "?";
            string sendTo = null;
            if (t != null)
            {
                string bank = string.IsNullOrEmpty(t.bank) ? "" : t.bank + " ";
                if (string.IsNullOrEmpty(detail))
                {
                    // On two lines the amount stands on the first and where it goes on the second.
                    string won = FactText.Won(t.amount);
                    detail = Loc.F("{0} to {1}{2}", won, bank, t.target);
                    if (detail.StartsWith(won + " "))
                        detail = $"{won} <nobr>{detail.Substring(won.Length + 1)}</nobr>";
                }
                string holder = ui.Directory.FindAccount(t.target)?.holder;
                sendTitle = Loc.F("SEND {0}?", FactText.Won(t.amount));
                sendTo = string.IsNullOrEmpty(holder) ? Loc.F("To {0}{1}", bank, t.target) : Loc.F("To {0} ({1}{2})", holder, bank, t.target);
            }
            var panel = new VerdictPanel(info, detail, sendTitle, sendTo, OnVerdict);
            if (t != null)
                panel.SendShown += () => ClueEvents.Raise(ClueEvent.RecipientShown, t.target);
            return panel;
        }

        /// <summary>The verdict from the call: say it, then act on it. The caller is cut off mid-sentence.</summary>
        void OnVerdict(VerdictKind kind)
        {
            if (!OnHold)
                return;
            PlaytestLog.Log("verdict", kind.ToString());
            StopSpeech();
            ClearDecision();
            running = StartCoroutine(Decide(kind));
        }

        IEnumerator Decide(VerdictKind kind)
        {
            var info = conv.verdict ?? new VerdictInfo();
            string line = kind == VerdictKind.GoAlong ? info.goAlongLine : info.refuseLine;
            if (!string.IsNullOrEmpty(line))
            {
                Show(Speaker.Player, line, null, null);
                yield return new WaitForSeconds(0.9f);
            }
            running = null;
            if (kind == VerdictKind.GoAlong)
                SendTheMoney();
            else
                HangUp();
        }

        void SendTheMoney()
        {
            StopSpeech();
            ClearDecision();
            var t = TransferTrigger;
            var info = conv.verdict ?? new VerdictInfo();
            if (t != null)
            {
                string holder = ui.Directory.FindAccount(t.target)?.holder ?? t.target;
                Phone.App<BankApp>().RecordTransfer(holder, t.bank, t.target, t.amount);
                ui.Transcript.AddSystem(Loc.F("You sent {0} to {1} ({2} {3}).", FactText.Won(t.amount), holder, t.bank, t.target), "bad");
                Sfx.Play(Sfx.Success, 0.7f);
            }
            GoTo(!string.IsNullOrEmpty(info.goAlongEndingId) ? info.goAlongEndingId : t != null ? t.endingId : conv.hangUpEndingId);
        }

        void ShowHoldOptions()
        {
            if (!OnHold)
                return;
            var open = conv.questions.FindAll(q => !asked.Contains(q));
            ui.Transcript.ShowHold(title, open, Ask, conv.holdPrompt);
            ui.CallHud.SetIdleHint(Loc.T(string.IsNullOrEmpty(conv.holdPrompt) ? "Holding the line (Tab to ask or decide)" : "Waiting for your answer (Tab)"));
        }

        /// <summary>Put one of the conversation's questions to the holding caller, who breaks off whatever they were filling the wait with.</summary>
        public void Ask(ConvQuestion question)
        {
            if (!OnHold || running != null && !filling || question == null || asked.Contains(question))
                return;
            asked.Add(question);
            // The Story logs its replies itself: they are choices, not questions.
            if (string.IsNullOrEmpty(conv.holdPrompt))
                PlaytestLog.Log("ask", question.label);
            Asked?.Invoke(question);
            ui.Transcript.ShowHold(title, null, null, conv.holdPrompt);
            if (filling)
            {
                next = question;
                skip = true;
            }
            else
            {
                running = StartCoroutine(AskRoutine(question));
            }
        }

        IEnumerator AskRoutine(ConvQuestion question)
        {
            if (!string.IsNullOrEmpty(question.playerLine))
            {
                Show(Speaker.Player, question.playerLine, null, null);
                yield return new WaitForSeconds(0.6f);
            }
            foreach (var line in question.answer)
                yield return PlayLine(line, caller.portrait, voice);
            running = null;
            if (!string.IsNullOrEmpty(question.nextNode))
            {
                onHold = false;
                Run(conv.FindNode(question.nextNode));
                yield break;
            }
            if (!string.IsNullOrEmpty(question.endingId))
            {
                onHold = false;
                GoTo(question.endingId);
                yield break;
            }
            AfterHoldSpeech();
        }

        /// <summary>A line from the holding caller (a pressure beat). Queued behind anything being said.</summary>
        public void Say(ConvLine line)
        {
            if (!OnHold || line == null)
                return;
            sayQueue.Enqueue(line);
            if (running == null)
                running = StartCoroutine(SayRoutine());
        }

        IEnumerator SayRoutine()
        {
            filling = true;
            // The questions stay up meanwhile: a click or a key on its way to one of them is not lost.
            if (!ui.Transcript.TakesQuestions)
                ShowHoldOptions();
            while (sayQueue.Count > 0 && OnHold && next == null)
                yield return PlayLine(sayQueue.Dequeue(), caller.portrait, voice);
            filling = false;
            running = null;
            AfterHoldSpeech();
        }

        void AfterHoldSpeech()
        {
            if (!OnHold)
                return;
            if (next != null)
            {
                var question = next;
                next = null;
                running = StartCoroutine(AskRoutine(question));
            }
            else if (sayQueue.Count > 0)
            {
                running = StartCoroutine(SayRoutine());
            }
            else if (!ui.Transcript.TakesQuestions)
            {
                ShowHoldOptions();
            }
        }

        /// <summary>The caller's deadline passed with no decision.</summary>
        public void Timeout()
        {
            if (state != State.Active || conv == null)
                return;
            PlaytestLog.Log("timeout");
            StopSpeech();
            ClearDecision();
            string over = Loc.F("It's {0}. Time's up.", GameClock.Now);
            ui.Transcript.AddSystem(over, "bad");
            // The player may be in the room, with the phone down.
            ui.CallHud.SetIdleHint(over);
            GoTo(conv.timeoutEndingId);
        }

        void StopSpeech()
        {
            if (running != null)
                StopCoroutine(running);
            running = null;
            VoicePlayer.Stop();
            // Cut off in the middle of a line: the lips and the level meter stop with the voice.
            inCall?.Video?.Hush();
            ui.Transcript.FinishLine();
            // Hung up while an outgoing call was still ringing.
            Sfx.StopLoop();
            ui.Transcript.SetTyping(false, null);
            SetSkippable(false);
            onHold = false;
            filling = false;
            next = null;
            sayQueue.Clear();
        }

        void Update()
        {
            if (ui == null || ui.PhoneView == null)
                return;
            float dt = Time.deltaTime;
            if (IsCallActive && !lineClosed)
            {
                callSeconds += dt;
                string t = $"{(int)callSeconds / 60:00}:{(int)callSeconds % 60:00}";
                Phone.CallTimerText = t;
                inCall?.SetTimer(t);
                ui.Transcript.SetCallTime(t);
            }
            if (pending != null && timerRunning && state == State.Active)
            {
                patience -= dt;
                float f = Mathf.Clamp01(patience / patienceMax);
                ui.Transcript.UpdateTimer(patience, patienceMax);
                ui.CallHud.SetDecision(true, patience, patienceMax);
                foreach (var p in pending.pressure)
                {
                    if (firedPressure.Contains(p) || f > p.atPatience)
                        continue;
                    firedPressure.Add(p);
                    float said = VoicePlayer.Play(VoiceBank.Lookup(voice, string.IsNullOrEmpty(p.spoken) ? p.text : p.spoken));
                    inCall?.Video?.Talk(said > 0f ? said : Mathf.Clamp(p.text.Length / 15f, 1f, 6f), VoicePlayer.Shape);
                    Show(Speaker.Caller, p.text, null, caller.portrait, said);
                }
                if (patience <= 0f)
                    LeftUnanswered();
                ui.Pressure.Tick(f, dt);
            }
            else
            {
                ui.Pressure.Tick(ExternalPressure, dt);
            }
        }

        // ---------------------------------------------------------------- phone actions

        public void HangUp()
        {
            if (state != State.Active || conv == null)
                return;
            StopSpeech();
            ClearDecision();
            ui.Transcript.AddSystem(Loc.T("You hung up."));
            // The line is dead: the caller's ending lines are not heard.
            CloseLine();
            var ending = conv.FindEnding(conv.hangUpEndingId);
            if (ending != null)
                EndWith(ending, caller.portrait, voice, speak: false);
            else
                Cleanup();
        }

        void CloseLine()
        {
            if (lineClosed)
                return;
            lineClosed = true;
            inCall?.SetEnded();
            // Nothing to return to: the "Return to call" bar goes away.
            Phone.CallView = null;
            ui.Transcript.AddSystem(Loc.F("Call ended after {0}", Phone.CallTimerText));
            Sfx.Play(Sfx.HangUp, 0.7f);
        }

        void EndWith(ConvEnding ending, string portrait, string voiceId, bool speak = true)
        {
            if (ending == null)
            {
                Cleanup();
                return;
            }
            state = State.Ending;
            pending = null;
            onHold = false;
            inCall?.SetHangUpEnabled(false, listen: false);
            sayQueue.Clear();
            ui.Transcript.ShowIdle();
            if (running != null)
                StopCoroutine(running);
            running = StartCoroutine(PlayEnding(ending, portrait, voiceId, speak));
        }

        IEnumerator PlayEnding(ConvEnding ending, string portrait, string voiceId, bool speak)
        {
            if (speak)
                foreach (var line in ending.lines)
                    yield return PlayLine(line, portrait, voiceId);
            CloseLine();
            yield return new WaitForSeconds(1.4f);
            running = null;
            ConversationEnded?.Invoke(ending);
            if (showEndingCard)
                ShowResult(ending);
        }

        void ShowResult(ConvEnding ending)
        {
            var card = new EndingCard
            {
                caller = conv == null || string.IsNullOrEmpty(conv.caller.number) ? title : $"{title}, {conv.caller.number}",
                portrait = conv != null ? conv.caller.portrait : caller?.portrait,
                verdict = Loc.T(ending.verdict == Verdict.GoAlong ? "You went along" : ending.verdict == Verdict.Refuse ? "You refused" : "You checked first"),
                consequence = ending.consequence,
                money = ending.moneyDelta != 0 ? FactText.Won(ending.moneyDelta) : null,
                moneyIn = ending.moneyDelta > 0,
            };
            if (conv != null && conv.revealAtEnd)
            {
                bool right = ending.verdict == Verdict.Verify || (conv.isScam ? ending.verdict == Verdict.Refuse : ending.verdict == Verdict.GoAlong);
                card.truth = Loc.T(conv.isScam ? "SCAM" : "REAL");
                card.truthGood = !conv.isScam;
                card.judgement = Loc.T(right ? "RIGHT CALL" : "WRONG CALL");
                card.judgementGood = right;
            }
            else
            {
                card.subtitle = Loc.T("Tomorrow's Seoul Daily will tell you who it really was.");
            }
            ui.ShowEndingCard(card, Cleanup);
        }

        /// <summary>Close the finished conversation (the DayDirector calls this when it shows no card).</summary>
        public void Finish() => Cleanup();

        void Cleanup()
        {
            if (running != null)
                StopCoroutine(running);
            running = null;
            VoicePlayer.Stop();
            Sfx.StopLoop();
            SetSkippable(false);
            ClearDecision();
            if (inCall != null)
            {
                Phone.RemoveScreen(inCall);
                Phone.CallView = null;
                inCall = null;
            }
            if (incoming != null)
                Phone.RemoveScreen(incoming);
            Phone.Locked = false;
            incoming = null;
            state = State.Idle;
            conv = null;
            onHold = false;
            sayQueue.Clear();
        }
    }
}
