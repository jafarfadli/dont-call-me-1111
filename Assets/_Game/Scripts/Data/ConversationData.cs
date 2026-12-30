using System;
using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Data
{
    public enum Speaker { Caller, Player, System }
    public enum DecisionKind { Ask, Test, Commit }
    public enum Verdict { GoAlong, Refuse, Verify }
    public enum ActionKind { Transfer, HangUp }
    /// <summary>How a reply's button is coloured: plain, going along (gold) or refusing (red), as on the verdict.</summary>
    public enum ReplyTone { Plain, Go, Refuse }

    /// <summary>
    /// One call: a small graph of nodes with two-option decisions, the hold (questions, pressure
    /// beats, the verdict) and the endings. The transfer action says what "going along" sends.
    /// </summary>
    [CreateAssetMenu(menuName = "Don't Call Me/Conversation")]
    public class ConversationData : ScriptableObject
    {
        public string title;
        public bool isScam;
        [Tooltip("Template/demo only: say right or wrong when the conversation ends. In the game the truth comes in the next morning's paper.")]
        public bool revealAtEnd = true;
        public CallerInfo caller = new CallerInfo();
        [Tooltip("What the caller claims, at most three: they go into the case notebook as they are said (ConvLine.claim), and the player stamps each true or false.")]
        public List<ClaimDef> claims = new List<ClaimDef>();
        public List<ConvNode> nodes = new List<ConvNode>();
        public List<ConvEnding> endings = new List<ConvEnding>();
        public List<ActionTrigger> actions = new List<ActionTrigger>();
        public string hangUpEndingId = "refuse";
        public string timeoutEndingId = "timeout";

        [Header("Investigation (day scenarios)")]
        [Tooltip("Shown on the CASE OPENED card when the caller starts holding the line.")]
        public CaseInfo caseInfo = new CaseInfo();
        [Tooltip("What the player can ask while the caller holds. Each can be asked once.")]
        public List<ConvQuestion> questions = new List<ConvQuestion>();
        [Tooltip("What the caller says (and sends) as the in-game clock passes, while holding.")]
        public List<PressureBeat> beats = new List<PressureBeat>();
        [Tooltip("The verdicts offered on the call while the caller holds (go along, refuse).")]
        public VerdictInfo verdict = new VerdictInfo();

        /// <summary>
        /// The Story's calls: what the player has to answer while the caller waits. The questions are then the replies,
        /// and there is no verdict panel. Built at run time, so not part of the saved calls.
        /// </summary>
        [NonSerialized] public string holdPrompt;

        [Tooltip("A video call: the caller's face on the phone (empty face: a voice call).")]
        public VideoCall video = new VideoCall();

        [Tooltip("Training mode only: the debrief, the rules the call is about and the numbers that can be called back.")]
        public TrainingInfo training = new TrainingInfo();

        public bool IsVideo => video != null && !string.IsNullOrEmpty(video.face);

        /// <summary>
        /// Every line in the call that has a voice: whose it is and the words. The voice pipeline makes a clip for
        /// each, and the game fetches the voices they need before the call.
        /// </summary>
        public IEnumerable<(string voice, string text)> SpokenLines()
        {
            foreach (var node in nodes)
            {
                foreach (var line in Voiced(node.lines, caller.voice))
                    yield return line;
                if (node.replies != null)
                    foreach (var q in node.replies)
                        foreach (var line in Voiced(q.answer, caller.voice))
                            yield return line;
                if (node.hasDecision)
                    foreach (var p in node.decision.pressure)
                        yield return (caller.voice, string.IsNullOrEmpty(p.spoken) ? p.text : p.spoken);
            }
            foreach (var q in questions)
                foreach (var line in Voiced(q.answer, caller.voice))
                    yield return line;
            foreach (var beat in beats)
                foreach (var line in Voiced(new[] { beat.line }, caller.voice))
                    yield return line;
            foreach (var ending in endings)
                foreach (var line in Voiced(ending.lines, caller.voice))
                    yield return line;
            if (training == null)
                yield break;
            // Training: whoever answers when the player calls back.
            foreach (var callback in training.callbacks)
                foreach (var line in Voiced(callback.lines, callback.answeredBy?.voice))
                    yield return line;
            if (training.intercept != null)
                foreach (var line in Voiced(training.intercept.lines, training.intercept.answeredBy?.voice))
                    yield return line;
        }

        static IEnumerable<(string, string)> Voiced(IEnumerable<ConvLine> lines, string voice)
        {
            foreach (var line in lines)
            {
                if (line == null || line.speaker != Speaker.Caller)
                    continue;
                // A line said by someone the call was passed to is in their voice.
                string v = string.IsNullOrEmpty(line.voice) ? voice : line.voice;
                if (!string.IsNullOrEmpty(v) && !string.IsNullOrWhiteSpace(line.Spoken))
                    yield return (v, line.Spoken);
            }
        }

        public ConvNode FindNode(string id) => nodes.Find(n => n.id == id);
        public ConvEnding FindEnding(string id) => endings.Find(e => e.id == id);
        public ClaimDef FindClaim(string id) => claims.Find(c => c.id == id);
    }

    /// <summary>
    /// Something the caller says that the player can check: who they are, what happened, where the
    /// money goes. One false claim is enough to hang up; when everything checkable is true, the call
    /// is real.
    /// </summary>
    [Serializable]
    public class ClaimDef
    {
        public string id;
        [Tooltip("As the notebook quotes it, short and in the caller's voice, e.g. \"I'm Choi Hyunwoo, the landlord's son.\"")]
        public string text;
        [Tooltip("Whether the claim is true in this truth of the case (every claim of a legit caller is).")]
        public bool truth;
        [Tooltip("The next morning's red-pen note: what was true, and where it could be seen.")]
        [TextArea(1, 3)] public string note;
        [Tooltip("The trick behind the claim when it is false (a TrickDef.id): stamping it FALSE wins that trick card.")]
        public string trick;
    }

    /// <summary>
    /// The caller's face on a video call, as frames in UI/Sprites: <c>&lt;face&gt;</c> (still),
    /// <c>_talk</c>, <c>_talk2</c> (the mouth open), <c>_blink</c>, <c>_wave1</c> to <c>_wave3</c> (a hand
    /// passing in front of the face); a faked face also has <c>_fake_wave1</c> to <c>_fake_wave3</c>
    /// (the face drawn over the hand) and <c>_fake_glitch</c>. The face and the wave can be circled
    /// for the notebook (<see cref="MarkPlace.Video"/>, keys "face" and "wave"); the player says what they see there.
    /// </summary>
    [Serializable]
    public class VideoCall
    {
        public string face;
        [Tooltip("Someone else's face put on the caller by software: the lips trail the voice, the edges shimmer, and a hand in front of the face does not cover it.")]
        public bool faked;
        [Tooltip("What can be seen as the caller talks: the lips with the voice, or behind it.")]
        public Sighting lips = new Sighting();
        [Tooltip("What can be seen when the hand passes in front of the face.")]
        public Sighting wave = new Sighting();
    }

    /// <summary>
    /// Two notes the player can take on something seen on a video call, one for a caller's own face and one for a face put on
    /// by software. Both are offered; the player looks and picks one, and the notebook files that.
    /// </summary>
    [Serializable]
    public class Sighting
    {
        [TextArea(1, 3)] public string real;
        [TextArea(1, 3)] public string faked;

        public bool IsSet => !string.IsNullOrEmpty(real) && !string.IsNullOrEmpty(faked);
    }

    /// <summary>
    /// What Training mode needs beyond the call: the kind of call (the results group mistakes by it), the
    /// debrief's title and advice, the official rules the call is about, and the numbers the player can
    /// hang up and call back: the caller's own and the official ones.
    /// </summary>
    [Serializable]
    public class TrainingInfo
    {
        [Tooltip("The kind of call, as the results name a weak spot, e.g. \"Agency impersonation\".")]
        public string kind;
        [Tooltip("The debrief's title, e.g. \"A card you never applied for\".")]
        public string title;
        [Tooltip("What to do instead (a scam), or what made it safe (a real call), in a sentence or two.")]
        [TextArea(1, 3)] public string instead;
        [Tooltip("The official rules (1 to 10, TrainingRules) the call is about.")]
        public List<int> rules = new List<int>();
        [Tooltip("The numbers offered when the player calls back.")]
        public List<CallbackOption> callbacks = new List<CallbackOption>();
        [Tooltip("Going along installs the caller's app: for the rest of the session, a call back to an official number reaches the scammers instead (intercept).")]
        public bool installsApp;
        [Tooltip("Who answers a call back once the app is on the phone, and what they say.")]
        public CallbackOption intercept = new CallbackOption();
    }

    /// <summary>A number the player can call back in Training, and who answers it.</summary>
    [Serializable]
    public class CallbackOption
    {
        [Tooltip("Where the number comes from, e.g. \"The number that called you\", \"On the back of your card\".")]
        public string label;
        public string number;
        [Tooltip("It reaches the real organisation or person: calling it settles the truth.")]
        public bool official;
        [Tooltip("Nobody answers (a stolen or switched-off phone): the lines are the network's message, and nothing is settled.")]
        public bool noAnswer;
        [Tooltip("Who answers (name, portrait, voice).")]
        public CallerInfo answeredBy = new CallerInfo();
        public List<ConvLine> lines = new List<ConvLine>();
    }

    [Serializable]
    public class CallerInfo
    {
        public string displayName;    // who they say they are
        public string number;
        public bool inContacts;
        public string portrait = "pt_unknown";
        [Tooltip("TTS voice (macOS `say` voice name) for the caller's lines.")]
        public string voice;
        /// <summary>The number is busy or switched off: the network's recording speaks, and nobody is there (set as the call is made).</summary>
        [NonSerialized] public bool recorded;
    }

    /// <summary>What the CASE OPENED card says once the caller has made the ask.</summary>
    [Serializable]
    public class CaseInfo
    {
        public string caseTitle;
        [Tooltip("Who the caller says they are.")]
        public string claimedIdentity;
        [TextArea(1, 3)] public string ask;
        [Tooltip("In-game time the caller set, e.g. 17:00. The investigation ends there.")]
        public string deadline = "17:00";
        public string deadlineReason;
        [TextArea(2, 4)] public string objective;
    }

    public enum VerdictKind { GoAlong, Refuse }

    /// <summary>
    /// How the verdict panel on the call words the two choices. Each kind always has the same
    /// colour (go along gold, refuse red), so the colours never hint at the answer.
    /// </summary>
    [Serializable]
    public class VerdictInfo
    {
        public string goAlong = "Send the money";
        [Tooltip("Filled from the transfer action when empty, e.g. \"₩1,200,000 to Nuri Bank 110-900-551207\".")]
        public string goAlongDetail;
        [Tooltip("Optional: the ending when going along is not a transfer (e.g. agreeing to a visit).")]
        public string goAlongEndingId;
        public string refuse = "Hang up";
        public string refuseDetail = "Say no and end the call";
        [Header("What the player says as they decide")]
        [TextArea(1, 2)] public string goAlongLine = "Okay. I'm sending it now.";
        [TextArea(1, 2)] public string refuseLine = "I'm not sending anything. Goodbye.";
    }

    /// <summary>A question the player can put to a holding caller. The answer may end the call.</summary>
    [Serializable]
    public class ConvQuestion
    {
        public string label;
        [TextArea(1, 3)] public string playerLine;
        public List<ConvLine> answer = new List<ConvLine>();
        [Tooltip("Optional: the ending that follows the answer (e.g. after saying no).")]
        public string endingId;
        /// <summary>The Story's replies: the button's colour (not part of the saved calls).</summary>
        [NonSerialized] public ReplyTone tone;
        /// <summary>The Story: where the call goes on after this reply (a <see cref="ConvNode.id"/>), instead of back to the wait or to an ending.</summary>
        [NonSerialized] public string nextNode;
        /// <summary>The Story: Doyun can only say it because he has lived this day before; it carries a small watch.</summary>
        [NonSerialized] public bool remembers;
    }

    /// <summary>A line the holding caller says (with anything it delivers) at an in-game time.</summary>
    [Serializable]
    public class PressureBeat
    {
        public string at = "16:40";
        public ConvLine line = new ConvLine();
    }

    [Serializable]
    public class ConvNode
    {
        public string id;
        public List<ConvLine> lines = new List<ConvLine>();
        public bool hasDecision;
        public ConvDecision decision = new ConvDecision();
        public string next;           // node or ending id when there is no decision
        [Tooltip("After this node's lines the caller holds the line: the case opens and the investigation starts.")]
        public bool holds;
        /// <summary>The Story: what can be answered after this node, and the question over it, when a call asks more than once.</summary>
        [NonSerialized] public List<ConvQuestion> replies;
        [NonSerialized] public string prompt;
    }

    [Serializable]
    public class ConvLine
    {
        public Speaker speaker;
        [TextArea(1, 5)] public string text;
        [Tooltip("What the voice says when it should differ from the text, e.g. an account number read digit by digit.")]
        [TextArea(1, 5)] public string spoken;
        public List<Fact> facts = new List<Fact>();
        [Tooltip("Something that arrives as the line is spoken: a chat message or a deposit.")]
        public List<Delivery> deliver = new List<Delivery>();
        public float pauseAfter = 0.4f;
        [Tooltip("The claim (ClaimDef.id) this line makes: it goes into the notebook when the line is said.")]
        public string claim;
        [Tooltip("Video calls: what the caller does on camera as the line is said, e.g. \"wave\" (a hand slowly in front of the face).")]
        public string act;
        [Tooltip("Another voice says this line (the call was passed to someone else): its voice id. Empty: the caller's voice.")]
        public string voice;
        [Tooltip("Training: why this line is a red flag, as the debrief explains it. Empty: an ordinary line.")]
        [TextArea(1, 3)] public string redFlag;
        [Tooltip("Training: the official rule (1 to 10) the red flag goes against; 0 for none.")]
        public int rule;

        public string Spoken => string.IsNullOrEmpty(spoken) ? text : spoken;
        public bool IsRedFlag => !string.IsNullOrEmpty(redFlag);

        public static ConvLine Caller(string text, string spoken = null, float pauseAfter = 0.4f) =>
            new ConvLine { speaker = Speaker.Caller, text = text, spoken = spoken, pauseAfter = pauseAfter };
    }

    public enum DeliveryKind { ChatMessage, BankDeposit }

    [Serializable]
    public class Delivery
    {
        public DeliveryKind kind;
        [Tooltip("ChatMessage: the thread id. BankDeposit: who paid.")]
        public string from;
        [Tooltip("ChatMessage: the sender's name.")]
        public string title;
        [TextArea(1, 4)] public string text;
        public long amount;
    }

    [Serializable]
    public class ConvDecision
    {
        public DecisionKind kind;
        public string prompt;
        public float patienceSeconds = 60f;
        public ConvOption a = new ConvOption();
        public ConvOption b = new ConvOption();
        public List<PressureLine> pressure = new List<PressureLine>();
    }

    [Serializable]
    public class ConvOption
    {
        public string label;
        [TextArea(1, 3)] public string playerLine;
        public string next;           // node or ending id
    }

    [Serializable]
    public class PressureLine
    {
        [Range(0f, 1f)] public float atPatience = 0.5f;
        public string text;
        public string spoken;
    }

    [Serializable]
    public class ConvEnding
    {
        public string id;
        public Verdict verdict;
        [Tooltip("Reached because the caller's deadline passed with no decision.")]
        public bool timedOut;
        public long moneyDelta;
        public List<ConvLine> lines = new List<ConvLine>();   // closing lines (caller or official line)
        [TextArea(2, 5)] public string consequence;          // for the case card and the next morning's paper
    }

    [Serializable]
    public class ActionTrigger
    {
        public ActionKind kind;
        public string target;         // the account
        public string endingId;
        public string bank;           // the bank the caller named
        public long amount;           // how much the caller asked for
    }
}
