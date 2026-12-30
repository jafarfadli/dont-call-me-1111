using System;
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.Player;
using DontCallMe.UI;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UIElements;

namespace DontCallMe.Story
{
    /// <summary>
    /// The Story's chapter 1, "Payday": Doyun's Friday in six beats, from the kitchen at 06:40 to the
    /// night and back. The chapter is a script (<see cref="Chapter"/>) over a few verbs: go to a beat, say
    /// a line, offer a choice, take a call, run the recovery stage. The results file goes to Tools/Playtest/january.py.
    /// </summary>
    public class StoryDirector : MonoBehaviour
    {
        const float DeadlineSeconds = 150f;
        const float DeadlineFrom = 16 * 60 + 50, DeadlineAt = 17 * 60;
        const string LoanKey = "DCM.StoryLoan";
        /// <summary>How close the eyes look at the phone on the quilt, in degrees from top to bottom.</summary>
        public const float QuiltFov = 25f;

        [SerializeField] UIManager ui;
        [SerializeField] CallDirector director;
        [SerializeField] StoryStage stage;
        [SerializeField] MusicPlayer music;
        [SerializeField] AudioClip morningLoop;
        [SerializeField] AudioClip dayLoop;
        [SerializeField] AudioClip calmLoop;
        [SerializeField] AudioClip tenseLoop;

        /// <summary>The chapter being played (the pause menu and the tools read it); null outside the Story scene.</summary>
        public static StoryDirector Current { get; private set; }

        /// <summary>Tests: which loan call the next chapter gets. Null: the next of <see cref="LoanTurns"/>.</summary>
        public static bool? ForceLoanReal { get; set; }

        /// <summary>Tests: the next chapter begins at 23:40, after a day that left this much chaos. Null: from the morning.</summary>
        public static int? ForceNight { get; set; }

        /// <summary>
        /// What the chapter is doing, for tools and tests: "title", "beat:3", "say",
        /// "choose:2:1", "message:arin", "take:envelope", "call:ringing:ryu", "call:lines:ryu", "call:ask:ryu",
        /// "call:ended:ryu:come", "recovery:money", "recovery:dial:bank", "recovery:ended:money", "rewind", "end".
        /// In a browser it is also window.dcmStory.
        /// </summary>
        public string State { get; private set; } = "";

        StoryBar bar;
        StoryBox box;
        VisualElement note;
        BankApp bank;
        ChatsApp chats;

        // The run: what the results file holds.
        int chaos = 20;
        long scammed;
        bool frozen;
        float startedAt;
        int asked;
        // What the evening's words come back to; not in the results.
        bool talkTonight, siwooRan;
        readonly Dictionary<string, object> flags = new Dictionary<string, object>();
        readonly Dictionary<string, object> answers = new Dictionary<string, object>();
        readonly List<object> choices = new List<object>();
        readonly List<object> log = new List<object>();

        // The words on screen.
        bool boxWanted;
        bool pressed;
        bool pressOnRoom;
        bool lockedBefore;
        int choice = -1;
        StoryActor speaking;
        /// <summary>The phone on the quilt, while the night's messages come in.</summary>
        NightPhone quilt;
        ConvEnding ended;
        /// <summary>The caller's lines heard to the end in this call: Doyun's thoughts after it use only those.</summary>
        int heard;

#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void DCM_SetStory(string state, string results);
#endif

        static string L(string en, string ko) => StoryContent.L(en, ko);

        void Report(string state, string results = "")
        {
            State = state;
#if UNITY_WEBGL && !UNITY_EDITOR
            DCM_SetStory(state, results);
#endif
        }

        void Awake() => Current = this;

        void OnDestroy()
        {
            if (Current == this)
                Current = null;
            Clipboard.History.Clear();
            if (director == null)
                return;
            director.ConversationEnded -= OnCallEnded;
            director.Asked -= OnAsked;
            director.LineDone -= OnLineDone;
        }

        void Start()
        {
            bank = ui.PhoneView.App<BankApp>();
            chats = ui.PhoneView.App<ChatsApp>();
            PlaytestLog.NoDay();
            VoicePacks.Want(StoryContent.Calls());
            foreach (string who in StoryContent.RoomVoices)
                VoicePacks.Also(StoryContent.V(who));
            // What was copied in Jiwoo's days means nothing on Doyun's phone, nor the other way round (OnDestroy).
            Clipboard.History.Clear();
            director.showEndingCard = false;
            director.hangUpAnyTime = true;
            director.ConversationEnded += OnCallEnded;
            director.Asked += OnAsked;
            director.LineDone += OnLineDone;
            ui.Transcript.PlayerPortrait = "pt_st_doyun";
            ui.PhoneView.Root.AddToClassList("phone--doyun");
            ui.Hud.SetHints("Space  next", "Drag  look", "Tab  phone");
            ui.Hud.SetClock(false, true);
            ui.Hud.Toasts.AddToClassList("toasts--story");
            GameClock.DayLabel = L("Fri 4 Dec", "12월 4일 금");
            ui.Hud.SetDayLabel(GameClock.DayLabel);
            GameClock.Set(GameClock.Parse("06:40"));
            GameClock.Running = false;

            bar = new StoryBar(StoryContent.Beats);
            ui.Hud.Root.Add(bar.Root);
            box = new StoryBox();
            ui.Hud.Root.Add(box.Root);
            // A click on the paper goes on, like a click on the room.
            box.Root.RegisterCallback<ClickEvent>(e =>
            {
                if (!box.HasChoices)
                    pressed = true;
            });
            ShowMoney();
            bar.SetChaos(chaos, false);
            bar.SetBeat(0);
            stage.View.Blocked = () => ui.InputLocked || ui.IsPointerOverUI();
            stage.Go(StoryPlace.Home);
            stage.View.Cut(stage.Mark("eye_morning"), stage.Mark("table"));
            StartCoroutine(Run());
        }

        IEnumerator Run()
        {
            Report("title");
            bool start = false;
            var card = new StoryStartCard(() => start = true, ToMenu);
            ui.ShowCard(card.Root);
            music.Play(morningLoop, null, 2f);
            Sfx.Ambience(Bed(StoryPlace.Home));
            while (!start && (leaving || ui.Paused || !(Key(k => k.enterKey) || Key(k => k.spaceKey))))
                yield return null;
            ui.CloseCard(card.Root);
            startedAt = Time.realtimeSinceStartup;
            runName = PlaytestLog.TimeName();
            bool real = LoanIsReal();
            flags["loanReal"] = real;
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} loan {(real ? "real" : "scam")}");
            if (ForceNight is int left)
            {
                ForceNight = null;
                Chaos(left - chaos, "a test");
                yield return Night();
                yield break;
            }
            yield return Chapter();
        }

        /// <summary>The chapter again from the start with the same loan call (a new language, picked while paused).</summary>
        public static void Restart()
        {
            if (Current != null && Current.flags.TryGetValue("loanReal", out var real))
                keepLoan = (bool)real;
            SceneFlow.StartStory();
        }

        static bool? keepLoan;

        /// <summary>
        /// Whether the loan call is the bank, chapter after chapter. Not simply every other one: in the January
        /// test every other tester plays Training first, and then one order would always meet the scammer.
        /// </summary>
        static readonly bool[] LoanTurns = { true, false, false, true };

        /// <summary>
        /// The loan call is the bank or a scammer, by <see cref="LoanTurns"/> from a random place. Only a finished
        /// chapter counts as a turn (<see cref="TakeLoanTurn"/>), so the two stay balanced when someone stops halfway.
        /// </summary>
        static bool LoanIsReal()
        {
            bool? forced = ForceLoanReal ?? keepLoan;
            keepLoan = null;
            string url = Application.absoluteURL ?? "";
            if (url.Contains("loan=real"))
                forced = true;
            else if (url.Contains("loan=scam"))
                forced = false;
            if (forced.HasValue)
                return forced.Value;
            int turn = PlayerPrefs.GetInt(LoanKey, 0);
            if (turn < 1 || turn > LoanTurns.Length)
            {
                turn = UnityEngine.Random.Range(1, LoanTurns.Length + 1);
                PlayerPrefs.SetInt(LoanKey, turn);
            }
            return LoanTurns[turn - 1];
        }

        /// <summary>A chapter ended: the next one gets the next turn, unless a test had forced the other loan call.</summary>
        static void TakeLoanTurn(bool real)
        {
            int turn = PlayerPrefs.GetInt(LoanKey, 0);
            if (turn >= 1 && turn <= LoanTurns.Length && LoanTurns[turn - 1] == real)
                PlayerPrefs.SetInt(LoanKey, turn % LoanTurns.Length + 1);
            Saves.Write();
        }

        // ================================================================ the chapter

        IEnumerator Chapter()
        {
            var ev = stage.View;

            // ---------------------------------------------------------------- 06:40 home
            yield return Beat(0, StoryPlace.Home, "eye_morning", "table");
            yield return Say(null, L("Friday. Payday.", "금요일. 월급날."));
            yield return Say("think", L("Mom's pills: morning, noon, night. Dinner money for my brother Siwoo. The rent went out on the first.", "엄마 약은 아침, 점심, 저녁. 동생 시우 저녁값. 월세는 1일에 나갔다."));
            ev.Move(stage.Mark("eye_envelope"), stage.Mark("envelope"), 1.7f, 50f);
            yield return Say(null, L("A red envelope has been pushed under the door.", "현관문 아래로 빨간 봉투가 밀려 들어와 있다."));
            yield return Take("PROP_Envelope", L("Pick up the envelope", "봉투를 줍는다"), "envelope");
            yield return Letter(L("Your father borrowed. You pay.\n₩2,000,000 by Sunday.\nWe know your brother's school.", "아버지가 빌렸으면 아들이 갚는 거다.\n일요일까지 200만 원.\n동생 학교가 어딘지 우리도 안다."));
            ev.Move(stage.Mark("eye_morning"), stage.Mark("tv"), 1.3f, 50f);
            yield return Say("tv", L("...police say scam calls aimed at people in their twenties have doubled this year...", "...경찰에 따르면 20대를 노린 사기 전화가 올해 두 배로 늘었습니다..."));
            yield return Choose((L("Turn it off. No time.", "끈다. 시간 없다."), 0), (L("Keep listening.", "계속 듣는다."), 0));
            if (choice == 1)
            {
                flags["news"] = true;
                stage.SetTv(1);
                yield return Say("tv", L("...no one, not the police, not the prosecutors, not the financial regulator, will ever ask you to move your money to a \"safe account\" over the phone.", "...경찰도, 검찰도, 금융감독원도 전화해서 돈을 '안전계좌'로 옮기라고 요구하지 않습니다."));
            }
            else
            {
                stage.SetTv(-1);
                Sfx.Play(Sfx.MouseClick, 0.7f);
                yield return Say("think", L("Warnings are for people with time.", "경고는 시간 있는 사람들 얘기다."));
            }
            Enter("siwoo", "siwoo", "door");
            yield return Say("siwoo", L("Hyung. The school trip money is due Monday. Eighty thousand.", "형. 수학여행비 월요일까지래. 8만 원."));
            yield return Choose(
                (L("\"I'll handle it. Don't you worry about money.\"", "\"형이 알아서 할게. 넌 돈 걱정하지 마.\""), 5),
                (L("\"Money's tight this month. Let's talk tonight, all of us.\"", "\"이번 달은 빠듯해. 오늘 밤에 다 같이 얘기하자.\""), -5));
            talkTonight = choice == 1;
            yield return Say("siwoo", choice == 0 ? L("...You always say that.", "…형은 맨날 그렇게 말하더라.") : L("Okay. I can skip it, you know.", "응. 나 안 가도 돼, 진짜로."));
            Enter("mom", "mom");
            yield return Say("mom", L("Doyun-ah... did you eat? Take something with you.", "도윤아… 밥은 먹었니? 뭐라도 챙겨 가."));
            yield return Say("doyun", L("I'll eat at work, Mom. Take your pills.", "회사에서 먹을게요. 엄마, 약 꼭 드세요."));
            yield return Say("think", L("She has put away ₩4,200,000 for her heart operation. She thinks I don't know.", "엄마는 심장 수술비로 420만 원을 모아 뒀다. 내가 모르는 줄 안다."));

            // ---------------------------------------------------------------- 09:10 the plant
            yield return Beat(1, StoryPlace.Plant, "eye_plant", "line", () => music.Play(dayLoop, null, 1.5f));
            Deposit(StoryContent.Salary, L("Salary · Joint Yolk Department Fruit", "급여 · 조인트 요크 디파트먼트 프루트"), "09:00");
            yield return new WaitForSeconds(0.9f);
            yield return Say("think", L("My salary is in. ₩2,450,000. By Sunday, two million of it is theirs.", "월급이 들어왔다. 245만 원. 일요일이면 그중 200만 원은 그 사람들 몫이다."));
            // Both come over from the side of the vending machine.
            Enter("oh", "oh", "vending");
            yield return Say("oh", L("Han Doyun! Shift lead, starting Monday. Three years on Line 2 without a single bad batch. You earned it.", "한도윤! 월요일부터 조장이다. 2라인에서 3년 동안 불량 한 번 없었잖아. 네가 해낸 거야."));
            yield return Say("doyun", L("Thank you, Manager Oh.", "감사합니다, 반장님."));
            Enter("taemin", "taemin");
            yield return Say("taemin", L("Shift lead. Congrats, man. Never thought I'd be taking orders from you.", "조장이라. 축하한다. 내가 너한테 지시받을 줄은 몰랐네."));
            yield return Say("think", L("We started college together. He finished. I left after a year, when Dad died. Now he's the intern.", "우리는 같이 대학에 들어갔다. 태민이는 졸업했고, 나는 아버지가 돌아가신 해에 그만뒀다. 그런데 지금은 태민이가 인턴이다."));
            yield return Message("gu", L("Payday today, right? Sunday. Don't make us visit your mother.", "오늘 월급날이지? 일요일이다. 어머니 찾아가게 만들지 마라."), "09:20");
            yield return Message("arin", L("Happy payday!! Saturday, 7pm, the pasta place. I booked it!", "월급날 축하해!! 토요일 저녁 7시, 그 파스타집. 예약했어!"), "09:24");
            // They walk over to the machine: he is out of sight before he stands there.
            var taemin = stage.Actor("taemin");
            var there = stage.Mark("eye_vending");
            ev.Move(there, StoryCamera.Below(stage.Mark("taemin_vending") + (taemin.Face - taemin.transform.position), there), 1.9f);
            taemin.Leave();
            Leave("oh");
            yield return new WaitForSeconds(1.05f);
            taemin.Appear(stage.Mark("taemin_vending"), comingFrom: Vector3.Lerp(stage.Mark("taemin_vending"), stage.Mark("taemin"), 0.3f));
            yield return Say(null, L("At the vending machine, Taemin lowers his voice.", "자판기 앞에서 태민이 목소리를 낮춘다."));
            yield return Say("taemin", L("Can I ask you something weird? My bank froze my account. Some mix-up with my ID.", "좀 이상한 부탁 해도 돼? 은행이 내 계좌를 막았어. 신분증 쪽에 뭐가 꼬였대."));
            yield return Say("taemin", L("A client's paying me three million today for a logo job. Can it go into your account? I'll take it out tomorrow, in cash. Dinner's on me.", "오늘 로고 작업비 300만 원이 들어오거든. 네 계좌로 받아도 될까? 내일 현금으로 찾아갈게. 밥은 내가 살게."));
            var lend = (L("Lend him your account.", "계좌를 빌려준다."), 0);
            var no = (L("\"Sorry. I can't do that.\"", "\"미안. 그건 안 돼.\""), 0);
            yield return Choose(lend, no, (L("\"Who's the client?\"", "\"클라이언트가 누군데?\""), 0));
            if (choice == 2)
            {
                yield return Say("taemin", L("Some online shop. They found me on a freelancer site. It's legit, I swear.", "어떤 온라인 쇼핑몰. 프리랜서 사이트에서 날 찾았대. 멀쩡한 데야, 진짜로."));
                yield return Choose(lend, no);
            }
            if (choice == 0)
            {
                flags["lent"] = true;
                Chaos(20, "lent the account");
                yield return Say("taemin", L("You're a lifesaver. Seriously. I won't forget this.", "살았다. 진짜로. 이 은혜 안 잊을게."));
            }
            else
            {
                yield return Say("taemin", L("...Right. Shift lead. Sure.", "…그래. 조장님이시지. 알았어."));
            }

            // ---------------------------------------------------------------- 12:30 the break room: call 1
            yield return Beat(2, StoryPlace.Break, "eye_break", "break", () => music.Play(calmLoop, tenseLoop, 1.5f));
            yield return Say(null, L("Lunch break. Fourteen minutes left.", "점심시간. 14분 남았다."));
            yield return Message("mom", L("Doyun, Taemin's mother called yesterday and asked about your father's debt. I told her how much it was. She was so kind about it. Is that all right?", "도윤아, 어제 태민이 엄마가 전화해서 아버지 빚 얘기를 묻더라. 얼마인지 말해 줬어. 참 다정하게 들어 주더라. 괜찮은 거지?"), "12:31");
            if (Flag("loanReal"))
                (ui.Phone.bank.notices ??= new List<string>()).Add(L("13 Nov · We received your refinancing inquiry. An adviser at the Guro branch will call you.", "11월 13일 · 대환대출 문의가 접수되었습니다. 구로지점 상담사가 연락드리겠습니다."));
            yield return new WaitForSeconds(2f);
            bool real = Flag("loanReal");
            yield return Call(real ? StoryContent.LoanRealCall() : StoryContent.LoanScamCall(), hint:
                              L("The caller is waiting. Before you answer, press Apps and look things up: chats, contacts, the bank, CheckFirst.", "상대가 기다린다. 대답하기 전에 '앱'을 눌러 확인해 보자. 채팅, 연락처, 은행, 체크퍼스트."));
            if (real)
            {
                if (result == "book")
                {
                    flags["booked"] = true;
                    Chaos(-10, "booked the bank");
                }
                else
                {
                    Chaos(10, "hung up on the real bank");
                    flags["missedBank"] = true;
                }
            }
            else if (result == "send")
            {
                flags["paidLoan"] = true;
                Pay(StoryContent.LoanAsk, L("CHOI MINSEOK", "최민석"), L("Hanbit Bank", "한빛은행"), StoryContent.ScamAccount);
                Chaos(30, "sent the money");
            }
            else
            {
                Chaos(-10, "refused the scam");
            }
            if (result == "book")
                yield return Say("think", L("Monday at ten. Maybe this is the way out.", "월요일 10시. 어쩌면 이게 빠져나갈 길일지도."));
            else if (heard < (real ? 3 : 2))
                yield return Say("think", L("A loan adviser, out of nowhere. Everyone is a scammer these days.", "갑자기 대출 상담 전화라니. 요즘은 다 사기꾼이다."));
            else if (!real)
                yield return Say("think", L("Thirty-eight million. Exactly. How did a stranger know that?", "3,800만 원. 정확히. 모르는 사람이 그걸 어떻게 알았지?"));
            else
                yield return Say("think", L("A bank calling about Dad's debt. Everyone is a scammer these days.", "아버지 빚 얘기를 하는 은행 전화라니. 요즘은 다 사기꾼이다."));

            // ---------------------------------------------------------------- 16:50 call 2, against the clock
            yield return Beat(3, StoryPlace.PlantLate, "eye_late", "late", () => music.SetTension(0.3f));
            if (Flag("lent"))
            {
                Deposit(StoryContent.StolenMoney, L("LEE OKSOON", "이옥순"), "15:12");
                yield return Message("taemin", L("Did it come in?? I'll pick it up tomorrow morning. I owe you big!!", "들어왔어?? 내일 아침에 찾으러 갈게. 진짜 신세 진다!!"), "15:20");
                yield return new WaitForSeconds(1.4f);
                frozen = true;
                bank.Freeze(L("16:41 · This account is frozen: it received money reported as fraud. Call 1599-0000.", "16:41 · 사기 피해금이 입금되어 이 계좌가 지급정지되었습니다. 1599-0000으로 문의하세요."));
                Sfx.Play(Sfx.Error, 0.8f);
                ShowMoney();
                Clock("16:50");
                yield return Say("think", L("Frozen? My salary is in there.", "지급정지? 월급이 거기 있는데."));
                yield return Call(StoryContent.RyuCall(), true);
                if (result == "come")
                {
                    flags["cooperated"] = true;
                    Chaos(-10, "agreed to go to the police");
                }
                else
                {
                    flags["dodged"] = true;
                    Chaos(10, result == "timeout" ? "let the detective go" : "hung up on the police");
                }
                yield return Say("think", heard >= 2
                    ? L("Seventy-one. Her money is sitting in my account.", "일흔한 살. 그분 돈이 내 계좌에 있다.")
                    : L("Three million that isn't mine. Whose money is it?", "내 돈이 아닌 300만 원. 대체 누구 돈이지?"));
            }
            else
            {
                yield return Call(StoryContent.FakeCopCall(), true);
                if (result == "move")
                {
                    flags["movedSavings"] = true;
                    Pay(Balance, L("KIM JUNHO", "김준호"), L("Seoul Savings", "서울저축은행"), StoryContent.SafeAccount);
                    Chaos(30, "moved the savings");
                }
                else
                {
                    Chaos(-10, "hung up on the fake police");
                    yield return Say("think", heard < 4
                        ? L("A detective, on a number I don't know? If it's real, the station can tell me.", "모르는 번호로 전화한 형사? 진짜인지는 경찰서에 물어보면 알겠지.")
                        : Flag("news")
                        ? L("\"No one will ever ask you to move your money.\" The news said it this morning.", "\"전화로 돈을 옮기라고 요구하지 않습니다.\" 아침 뉴스에서 그랬다.")
                        : L("A detective who wants my savings moved. Since when do the police need my money?", "내 예금을 옮기라는 형사라니. 경찰이 언제부터 내 돈이 필요했지?"));
                }
            }

            // ---------------------------------------------------------------- 19:00 the bus: recovery
            yield return Beat(4, StoryPlace.Bus, "eye_bus", "bus", () => music.SetTension(0.6f));
            if (scammed > 0)
            {
                yield return Say("think", L("The money. It's gone. No... it's going.", "돈이… 없다. 아니, 빠져나가고 있다."));
                ev.Look(stage.Mark("bus_window"), 1.6f);
                yield return Recovery(StoryContent.MoneyRecovery(scammed));
                flags["saved"] = recovered;
                if (!told)
                    Chaos(10, "told no one");
            }
            else
            {
                yield return Call(StoryContent.MomAlarmCall());
                ev.Look(stage.Mark("bus_window"), 1.6f);
                yield return Recovery(StoryContent.MomRecovery());
                flags["momLost"] = lost > 0;
                if (lost > 0)
                    Chaos(20, "Mom's savings gone");
                if (!told)
                    Chaos(10, "told no one");
            }

            yield return Night();
        }

        // ---------------------------------------------------------------- 23:40 night
        /// <summary>23:40: the day is over, the phone lights up beside his bed; then something falls in the kitchen.</summary>
        IEnumerator Night()
        {
            var ev = stage.View;
            // From his bed he sees Mom through the door, at the table with her pills.
            yield return Beat(5, StoryPlace.Night, "eye_night", "night_door", () =>
            {
                music.Stop(2.5f);
                stage.Actor("mom").Appear(stage.Mark("mom_night"), true, watching: stage.Mark("table"));
                quilt = NightPhone.On(stage, ui);
                quilt.Show("arin");
            });
            long usable = frozen ? 0 : Balance;
            string left = Loc.Ko ? $"{usable:N0}원" : $"₩{usable:N0}";
            yield return Say(null, frozen
                ? L("The account is frozen. ₩2,000,000 is due on Sunday, and there is nothing to pay it with.", "계좌는 막혔다. 일요일까지 200만 원인데, 낼 돈이 없다.")
                : usable >= 2000000
                    ? L($"{left} left. Enough for Mr. Gu, and not much after that.", $"남은 돈 {left}. 구 실장한테 줄 돈은 된다. 주고 나면 얼마 안 남는다.")
                    : L($"{left} left. Short of the ₩2,000,000 due on Sunday.", $"남은 돈 {left}. 일요일까지 줘야 할 200만 원에는 모자란다."));
            if (talkTonight)
                yield return Say("think", L("We were going to talk tonight, all of us. Nobody brought it up.", "오늘 밤에 다 같이 얘기하기로 했는데, 아무도 먼저 꺼내지 않았다."));
            if (siwooRan)
                yield return Say(null, L("Siwoo ran all the way to the bank. He hasn't said a word since.", "시우는 은행까지 뛰어갔다 왔다. 그 뒤로 한마디도 안 한다."));
            if (Flag("momLost"))
                yield return Say(null, L("In the kitchen, Mom is crying quietly, so Siwoo won't hear.", "부엌에서 엄마가 시우 깰까 봐 소리 죽여 울고 있다."));
            if (Flag("booked"))
                yield return Say("think", L("Monday at ten, the bank. Hold on until Monday.", "월요일 10시, 은행. 월요일까지만 버티자."));
            if (Flag("cooperated"))
                yield return Say("think", L("Tomorrow at ten, the station. And Taemin still isn't answering.", "내일 10시, 경찰서. 그리고 태민이는 아직도 전화를 안 받는다."));
            // The phone lights up beside him.
            ev.Move(stage.Mark("eye_phone"), stage.Mark("phone_night"), 1.5f, QuiltFov);
            Leave("mom");
            yield return Message("arin", L("Still on for tomorrow? I can pay this time, you know.", "내일 약속 그대로지? 이번엔 내가 내도 되는데."), "23:41", read: true);
            yield return Choose(
                (L("Tell her the truth about today.", "오늘 있었던 일을 사실대로 말한다."), -10),
                (L("\"Of course. My treat.\"", "\"당연하지. 내가 살게.\""), 10));
            if (choice == 0)
                flags["toldArin"] = true;
            yield return Reply("arin", choice == 0 ? Truth() : L("Of course. My treat.", "당연하지. 내가 살게."), "23:42");
            yield return Message("arin", choice == 0
                ? L("Why didn't you say so? Stay where you are. I'm coming over.", "왜 이제 말해. 어디 가지 말고 있어. 내가 갈게.")
                : L("Then I'm having dessert too. Sleep well, Doyun.", "그럼 나 디저트도 먹는다. 잘 자, 도윤아."), "23:43", read: true);
            yield return Message("seo", L("Mr. Han, I heard you had a hard day. Your father's lenders are difficult people. Call me anytime. I can help.", "한도윤 님, 오늘 힘든 하루였다고 들었어요. 아버님 채권자들이 만만한 사람들이 아니죠. 언제든 연락 주세요. 도와드릴 수 있어요."), "23:44", read: true);
            // Somebody knows about his day: he looks up at the window.
            ev.Move(stage.Mark("eye_window"), stage.Mark("night_window"), 1.4f, 46f);
            yield return Say("think", L("Heard? From whom?", "들었다고? 누구한테?"));
            yield return Say(null, L("Outside, it has started to snow. The alley is empty.", "창밖에 눈이 내리기 시작했다. 골목에는 아무도 없다."));
            ev.Move(stage.Mark("eye_phone"), stage.Mark("phone_night"), 1.1f, QuiltFov);
            yield return Message("unknown", L("You did well today, Doyun. Tomorrow will be harder.", "오늘 잘 버텼네, 도윤. 내일은 더 힘들 거야."), "23:46", read: true);
            yield return Fall();
        }

        /// <summary>
        /// Mom has fallen. When Arin knows about his day, or the day was not so bad that nobody would look in, she runs over;
        /// otherwise he is alone with 119. Either way the watch on the table stops, and everything with it.
        /// </summary>
        IEnumerator Fall()
        {
            var ev = stage.View;
            boxWanted = false;
            // He reads it once more. The chair goes first.
            yield return new WaitForSeconds(1.2f);
            Sfx.Play(Sfx.ChairFall);
            yield return new WaitForSeconds(0.18f);
            Sfx.Play(Sfx.BodyFall);
            ev.Shake(1f);
            stage.SetChairFallen(true);
            stage.MomDown.SetActive(true);
            Clock("23:47");
            music.Play(tenseLoop, null, 3f);
            heart = StartCoroutine(Heartbeat());
            ev.Move(stage.Mark("eye_night"), stage.ThudView, 0.55f, 62f);
            yield return Say(null, L("A thud from the kitchen.", "부엌에서 쿵 하는 소리."));
            boxWanted = false;
            yield return RunTo("eye_fall", stage.FallView, 1.35f, 5);
            yield return Say("doyun", L("Mom? Mom!", "엄마? 엄마!"));
            Sfx.Play(Sfx.Knees, 0.7f);
            ev.Move(stage.Mark("eye_kneel"), stage.MomFace, 0.9f, 56f);
            yield return Say(null, L("Mom is on the floor, one hand on her chest. She doesn't answer.", "엄마가 가슴에 손을 얹은 채 바닥에 쓰러져 있다. 대답이 없다."));
            if (Flag("toldArin") || chaos < 50)
                yield return ArinComes();
            else
                yield return NobodyComes();
            StopHeart();
            music.Stop(1.5f);
            boxWanted = false;
            // The ambulance turns into the alley: its light goes round the kitchen.
            Sfx.Distant(Sfx.Siren, 1f, 2.5f);
            stage.Ambulance = 1f;
            stage.SetEntryLight(false);
            var watch = stage.Find("PROP_Watch");
            ev.Move(stage.Mark("eye_watch"), watch.position, 1.8f, 46f);
            Leave("arin");
            stage.SetWatch(1f);
            yield return new WaitForSeconds(1.2f);
            stage.Ticked += Tick;
            yield return new WaitForSeconds(2.6f);
            stage.Ticked -= Tick;
            // The second hand stops, and the night with it: the siren, the wind, the light on the wall.
            stage.SetWatch(0f);
            stage.Frozen = true;
            Sfx.Hush();
            yield return new WaitForSeconds(1.1f);
            yield return Say(null, L("On the table, Dad's old watch. The second hand stops.", "식탁 위, 아버지의 낡은 시계. 초침이 멈춘다."));
            stage.SetWatch(-60f);
            yield return Say(null, L("Then it starts to turn backward.", "그리고 거꾸로 돌기 시작한다."));
            yield return Rewind();
            End();

            static void Tick() => Sfx.Play(Sfx.Tick);
        }

        /// <summary>Somebody runs up the stairs, knows the code of the door, and is there.</summary>
        IEnumerator ArinComes()
        {
            var ev = stage.View;
            boxWanted = false;
            Sfx.Play(Sfx.StairsRun);
            float steps = Time.time + 3.0f;
            yield return new WaitForSeconds(0.9f);
            // The music holds its breath with him.
            music.Stop(2f);
            ev.Look(stage.DoorView, 1.1f, 50f);
            yield return Say(null, L("Someone is running up the stairs.", "누가 계단을 뛰어 올라온다."));
            boxWanted = false;
            while (Time.time < steps)
                yield return null;
            ev.Look(stage.DoorView, 1.6f, 44f);
            Sfx.Play(Sfx.DoorCode);
            yield return new WaitForSeconds(1.62f);
            // The door flies open on the snow, and she comes round it from the landing.
            Sfx.Play(Sfx.DoorBurst);
            Sfx.Ambience(Sfx.Wind);
            stage.OpenDoor();
            StopHeart();
            yield return new WaitForSeconds(0.26f);
            var runner = stage.Actor("arin_door");
            runner.Winded = true;
            runner.Appear(stage.Mark("arin_door"), comingFrom: stage.Landing, hurry: 1.7f, round: stage.Doorstep);
            yield return new WaitForSeconds(0.14f);
            ev.Shake(0.45f);
            for (int i = 0; i < 3; i++)
            {
                Sfx.Play(Sfx.Footstep, 1.4f);
                yield return new WaitForSeconds(0.16f);
            }
            yield return new WaitForSeconds(0.12f);
            stage.SetEntryLight(true);
            Sfx.Play(Sfx.MouseClick, 0.8f);
            yield return new WaitForSeconds(0.35f);
            ev.Look(stage.DoorView + Vector3.up * 0.05f, 7f, 38f);
            yield return Say("arin", L("Doyun!", "도윤아!"), body: "arin_door");
            yield return Say(null, Flag("toldArin")
                ? L("It's Arin. She read your message and ran all the way, without a coat.", "아린이다. 메시지를 읽자마자 외투도 없이 뛰어왔다.")
                : L("It's Arin. She had a feeling something was wrong, and ran all the way.", "아린이다. 왠지 불안해서 집까지 뛰어왔다고 한다."));
            // He looks down at Mom; quick feet, and Arin is on her knees beside her.
            boxWanted = false;
            var beside = stage.Mark("arin");
            ev.Look(stage.MomFace, 0.55f, 40f);
            yield return new WaitForSeconds(0.25f);
            runner.Appear(beside, comingFrom: stage.Mark("arin_door"), hurry: 1.9f);
            for (int i = 0; i < 4; i++)
            {
                Sfx.Play(Sfx.Footstep, 1.6f);
                yield return new WaitForSeconds(0.17f);
            }
            runner.Leave(true);
            var arin = stage.Actor("arin");
            arin.Winded = true;
            arin.Appear(beside, true);
            Sfx.Play(Sfx.Knees);
            yield return new WaitForSeconds(0.45f);
            ev.Look(stage.BedsideView, 1.1f, 62f);
            yield return Say("arin", L("I've got her. Hold her hand. I'm calling 119.", "내가 볼게. 손 잡아 드려. 119 부를게."));
            Sfx.Distant(Sfx.Siren, 0.22f, 5f);
            ev.Look(stage.BedsideView, 8f, 56f);
            yield return Say(null, L("You are not alone in the room. That is the only thing tonight that is not falling apart.", "이제 혼자가 아니다. 오늘 밤 무너지지 않은 건 그것 하나뿐이다."));
        }

        /// <summary>He looks at the door, and it stays shut.</summary>
        IEnumerator NobodyComes()
        {
            var ev = stage.View;
            boxWanted = false;
            music.Stop(2f);
            ev.Look(stage.DoorView, 1.4f, 50f);
            yield return new WaitForSeconds(1.5f);
            yield return Say(null, L("The door stays shut. No one else is awake.", "문은 열리지 않는다. 깨어 있는 사람은 아무도 없다."));
            ev.Look(stage.MomFace, 1.1f, 50f);
            boxWanted = false;
            yield return new WaitForSeconds(0.7f);
            Sfx.Play(Sfx.Dial119);
            yield return Say(null, L("Your hands shake on the screen: 1, 1, 9.", "화면 위에서 손이 떨린다. 1, 1, 9."));
            Sfx.Distant(Sfx.Siren, 0.15f, 3f);
        }

        /// <summary>He runs there: his feet, and the eyes with them.</summary>
        IEnumerator RunTo(string mark, Vector3 target, float seconds, int steps)
        {
            stage.View.Run(stage.Mark(mark), target, seconds, 62f, steps);
            for (int i = 0; i < steps; i++)
            {
                Sfx.Play(Sfx.Footstep, 1.6f);
                yield return new WaitForSeconds(seconds / steps);
            }
        }

        Coroutine heart;

        /// <summary>His own heart in his ears, faster than at rest.</summary>
        IEnumerator Heartbeat()
        {
            yield return new WaitForSeconds(0.9f);
            while (true)
            {
                Sfx.Play(Sfx.Heart, 0.5f);
                yield return new WaitForSeconds(0.86f);
            }
        }

        void StopHeart()
        {
            if (heart != null)
                StopCoroutine(heart);
            heart = null;
        }

        /// <summary>What Doyun writes to Arin when he tells her about the day: what went wrong in it, or what hangs over him when nothing did.</summary>
        string Truth()
        {
            var said = new List<string> { L("Honestly, I'm not okay.", "솔직히 나 안 괜찮아.") };
            if (Flag("paidLoan"))
                said.Add(L("I sent ₩1,500,000 to a scammer at lunch.", "점심때 사기꾼한테 150만 원을 보냈어."));
            if (Flag("movedSavings"))
                said.Add(L("A fake detective got everything in my account.", "가짜 형사한테 속아서 통장에 있던 돈을 다 옮겼어."));
            if (scammed > 0 && recovered > 0)
                said.Add(lost > 0 ? L("The bank stopped some of it.", "은행이 일부는 막아 줬어.") : L("The bank stopped it just in time.", "은행이 겨우 막아 줬어."));
            if (Flag("lent"))
                said.Add(L("I lent Taemin my account, and now it's frozen.", "태민이한테 계좌를 빌려줬는데 지급정지됐어."));
            if (Flag("momLost"))
                said.Add(L("And Mom lost her operation money to a caller.", "엄마도 전화에 속아서 수술비를 잃었어."));
            if (said.Count == 1)
                said.Add(L("Dad's lenders want ₩2,000,000 by Sunday, and liars kept calling all day.", "일요일까지 아버지 빚 200만 원을 갚아야 하는데, 하루 종일 거짓말하는 전화만 왔어."));
            return string.Join(" ", said);
        }

        // ================================================================ the verbs

        // ---------------------------------------------------------------- places and people

        /// <summary>A black card with the hour and the place; the scene changes behind it.</summary>
        IEnumerator Beat(int index, StoryPlace place, string eye, string target, Action also = null)
        {
            boxWanted = false;
            box.SetVisible(false);
            speaking = null;
            ui.PhoneView.Raise(false);
            Sfx.StopAmbience();
            var (time, label) = StoryContent.Beats[index];
            var card = new StoryBeatCard(time, label);
            ui.AddOverlay(card.Root);
            ui.HideHints = true;
            yield return null;
            yield return null;
            card.SetShown(true);
            yield return new WaitForSeconds(0.5f);
            Clock(time);
            bar.DropNote();
            bar.SetBeat(index);
            stage.Go(place);
            stage.View.Cut(stage.Mark(eye), stage.Mark(target));
            also?.Invoke();
            Report($"beat:{index}");
            Log("beat", $"{time} {label}");
            yield return new WaitForSeconds(1.1f);
            // The last place's bed has faded out under the card by now.
            Sfx.Ambience(Bed(place));
            card.SetShown(false);
            yield return new WaitForSeconds(0.45f);
            card.Root.RemoveFromHierarchy();
            ui.HideHints = false;
        }

        /// <summary>What a place sounds like under everything else.</summary>
        static string Bed(StoryPlace place) => place switch
        {
            StoryPlace.Plant or StoryPlace.PlantLate => Sfx.PlantFloor,
            StoryPlace.Break => Sfx.PlantWall,
            StoryPlace.Bus => Sfx.BusRide,
            _ => Sfx.RoomTone,
        };

        /// <summary>Brings somebody in and turns to them.</summary>
        /// <param name="from">The mark they come walking from; without one they stood there and turn round.</param>
        void Enter(string who, string mark, string from = null)
        {
            var actor = stage.Actor(who);
            var feet = stage.Mark(mark);
            // No farther than is needed to come in from outside the picture.
            actor.Appear(feet, comingFrom: from == null ? null : feet + Vector3.ClampMagnitude(stage.Mark(from) - feet, 1.7f));
            stage.View.See(actor.Face, 0.9f, StoryCamera.PersonFov);
        }

        void Leave(string who) => stage.Actor(who)?.Leave();

        void Clock(string hhmm) => GameClock.Set(GameClock.Parse(hhmm));

        // ---------------------------------------------------------------- words

        /// <summary>One line in the box, heard if it is said aloud and the voice bank has it; goes on at the player's press.</summary>
        /// <param name="who">A person's key, "think" (Doyun, to himself), "tv", or null for what just happens.</param>
        /// <param name="body">The model that says it, when it is not the one named after them (Arin in the door).</param>
        IEnumerator Say(string who, string line, bool message = false, string body = null)
        {
            Report(message ? State : "say");
            bool think = who == "think", plain = who == null || who == "tv";
            string person = think ? "doyun" : who;
            string name = person == null ? null : StoryContent.Name(person);
            if (message)
                name += "  ·  " + L("message", "메시지");
            else if (think)
                name += "  ·  " + L("thinking", "속마음");
            var sound = message || think || who == null ? null : VoiceBank.Lookup(StoryContent.V(who), line);
            pressed = false;
            while (VoicePacks.WaitFor(sound) && !pressed)
                yield return null;
            float voice = VoicePlayer.Play(sound);
            var shape = voice > 0f ? VoicePlayer.Shape : null;
            box.Say(name, person == null ? null : StoryContent.Portrait(person) ?? (who == "tv" ? null : "pt_unknown"), line, think ? "think" : plain ? "narration" : null,
                    shape != null ? shape.Follow(line) : StoryBox.ReadingPace(line));
            boxWanted = true;
            var actor = message || think ? null : stage.Actor(body ?? who);
            if (actor != null && actor.Here)
            {
                speaking = actor;
                actor.Talk(true, shape);
                if (!stage.View.Moving)
                    TurnTo(actor);
            }
            // A press brings the rest of the text, the next one goes on.
            pressed = false;
            while (true)
            {
                voice -= Time.deltaTime;
                if (speaking != null)
                    speaking.Resting = box.Resting;
                if (!box.Typing)
                {
                    box.SetMore(true);
                    if (voice <= 0f)
                        Hush();
                }
                if (pressed)
                {
                    pressed = false;
                    if (!box.Typing)
                        break;
                    box.Finish();
                }
                yield return null;
            }
            VoicePlayer.Stop();
            Hush();
            Sfx.Play(Sfx.Hover, 0.6f);
        }

        /// <summary>Whoever spoke has said it.</summary>
        void Hush()
        {
            if (speaking != null)
                speaking.Talk(false);
            speaking = null;
        }

        /// <summary>Turns to whoever speaks when the player has looked away, or someone else spoke before.</summary>
        void TurnTo(StoryActor actor)
        {
            var cam = stage.View.Camera;
            var p = cam.WorldToViewportPoint(actor.Face);
            if (p.z < 0f || p.x < 0.34f || p.x > 0.66f || p.y < 0.45f || p.y > 0.9f)
                stage.View.See(actor.Face, 0.8f);
        }

        /// <summary>Offers the options (a click or keys 1 to 4) under the line on screen; the pick is in <see cref="choice"/>.</summary>
        IEnumerator Choose(params (string text, int chaos)[] options)
        {
            Report($"choose:{options.Length}:{++asked}");
            choice = -1;
            var texts = new List<string>();
            foreach (var o in options)
                texts.Add(o.text);
            box.Ask(texts, i => choice = i);
            boxWanted = true;
            while (choice < 0)
            {
                int key = Digit();
                if (key >= 0 && key < options.Length && Free)
                    choice = key;
                yield return null;
            }
            box.ClearChoices();
            Sfx.Play(Sfx.Pen, 0.6f);
            var picked = options[choice];
            Picked(picked.text);
            if (picked.chaos != 0)
                Chaos(picked.chaos, picked.text);
        }

        void Picked(string text)
        {
            choices.Add($"{GameClock.Now} {text}");
            Log("choose", text);
        }

        /// <summary>Something in the room to pick up: outlined until it is clicked (Space takes it too).</summary>
        IEnumerator Take(string propName, string prompt, string id)
        {
            var t = stage.Find(propName);
            var prop = t != null ? t.GetComponent<StoryProp>() : null;
            if (prop == null)
                yield break;
            Report("take:" + id);
            boxWanted = false;
            prop.Offer(true);
            pressed = false;
            while (true)
            {
                bool over = false;
                if (Free)
                {
                    var at = Pointing.Position;
                    bool room = Pointing.Here && !ui.IsPointerOverUI();
                    bool onThing = room && prop.Under(stage.View.Camera.ScreenPointToRay(at));
                    // The words beside the thing take it too: a thing on the floor is small under a finger.
                    over = onThing || room && ui.IsOnPrompt(at);
                    if (onThing)
                        ui.ShowPrompt(prompt, at);
                    else
                        ShowPromptAt(prompt, t.position);
                }
                else
                {
                    ui.HidePrompt();
                }
                prop.Wash(true, over);
                // A click elsewhere is only a look around.
                if (pressed && (over || pressedByKey))
                    break;
                pressed = false;
                yield return null;
            }
            pressed = false;
            ui.HidePrompt();
            prop.Offer(false);
            prop.gameObject.SetActive(false);
            Sfx.Play(Sfx.Paper);
        }

        /// <summary>The prompt beside the thing itself while the cursor is elsewhere.</summary>
        void ShowPromptAt(string prompt, Vector3 world)
        {
            var p = stage.View.Camera.WorldToScreenPoint(world);
            if (p.z > 0f)
                ui.ShowPrompt(prompt, p);
            else
                ui.HidePrompt();
        }

        IEnumerator Letter(string text)
        {
            Report("say");
            var letter = new StoryLetter(text);
            letter.Root.RegisterCallback<ClickEvent>(e => pressed = true);
            ui.AddOverlay(letter.Root);
            ui.HideHints = true;
            yield return new WaitForSeconds(0.5f);
            pressed = false;
            while (!pressed)
                yield return null;
            pressed = false;
            letter.Root.RemoveFromHierarchy();
            ui.HideHints = false;
            Sfx.Play(Sfx.Paper, 0.7f);
        }

        /// <summary>A yellow note at the left edge (null takes it away).</summary>
        void ShowNote(string text)
        {
            note?.RemoveFromHierarchy();
            note = null;
            if (text == null)
                return;
            note = UIKit.Div("story-note");
            note.Add(UIKit.Balanced(UIKit.Text(text, "story-note__text")));
            note.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            note.pickingMode = PickingMode.Ignore;
            ui.AddOverlay(note);
        }

        // ---------------------------------------------------------------- the phone

        /// <summary>A chat message comes in.</summary>
        /// <param name="read">The phone is in his hand: the message is read out in the box instead of a note in the corner.</param>
        IEnumerator Message(string thread, string body, string time, bool read = false)
        {
            // One that came in while he worked is only seen now: the clock never goes back for it.
            if (GameClock.Parse(time) > GameClock.Minutes)
                Clock(time);
            if (thread == "unknown")
                chats.AddThread(new ChatThread { id = thread, title = L("Unknown", "알 수 없음"), avatar = "pt_unknown", messages = new List<ChatMessage>() });
            chats.Append(thread, new ChatMessage { sender = chats.Thread(thread).title, when = Loc.Today + " " + time, text = body }, read);
            if (read)
                quilt.Show(thread);
            Sfx.Play(Sfx.Buzz, 0.8f);
            Log("message", $"{thread}: {(body.Length > 40 ? body.Substring(0, 40) : body)}");
            Report("message:" + thread);
            yield return new WaitForSeconds(0.7f);
            if (read)
            {
                // Taken up at the buzz, the phone hides the box: its badge says where the message is.
                if (ui.PhoneView.IsUp)
                    chats.MarkUnread(thread);
                yield return Say(thread, body, true);
                chats.MarkRead(thread);
            }
        }

        /// <summary>Doyun writes back; read out in the box like the night's messages.</summary>
        IEnumerator Reply(string thread, string body, string time)
        {
            Clock(time);
            chats.Append(thread, new ChatMessage { when = Loc.Today + " " + time, text = body, outgoing = true }, true);
            quilt.Show(thread);
            Sfx.Play(Sfx.Type, 0.7f);
            Log("reply", $"{thread}: {(body.Length > 40 ? body.Substring(0, 40) : body)}");
            Report("message:reply");
            yield return Say("doyun", body, true);
        }

        long Balance => bank.Main.balance;

        /// <param name="change">What has just come in or gone out: shown beside the balance for a moment.</param>
        void ShowMoney(long change = 0) => bar.SetMoney(Balance, frozen, change);

        void Deposit(long amount, string from, string at)
        {
            bank.Deposit(amount, from, null, at);
            Sfx.Play(Sfx.Success, 0.5f);
            ShowMoney(amount);
        }

        void Pay(long amount, string holder, string bankName, string account)
        {
            bank.RecordTransfer(holder, bankName, account, amount);
            scammed += amount;
            Log("paid", $"{amount} {holder} · {bankName}");
            ShowMoney(-amount);
        }

        void Chaos(int change, string why)
        {
            chaos = Mathf.Clamp(chaos + change, 0, 100);
            Log("chaos", $"{(change > 0 ? "+" : "")}{change} {why}");
            bar.SetChaos(chaos, true, change);
            if (chaosTold)
                return;
            chaosTold = true;
            bar.Explain(L("Chaos: how far this day slips out of Doyun's hands. Lies and losses push it up. Honesty brings it down.", "혼란: 오늘 하루가 얼마나 걷잡을 수 없이 흘러가는지. 거짓말하거나 손해를 보면 오르고, 솔직하면 내려간다."));
        }

        bool chaosTold;

        // ---------------------------------------------------------------- calls

        string result;
        bool inCallScript;

        void OnCallEnded(ConvEnding ending) => ended = ending ?? new ConvEnding { id = "heard" };

        void OnAsked(ConvQuestion question)
        {
            if (inCallScript)
                Picked(question.label);
        }

        /// <summary>
        /// A call: it rings, the caller speaks, then waits for one of the replies while the player looks things up.
        /// How it ended (a reply's id, "hangup", "timeout" or "heard") is in <see cref="result"/>.
        /// </summary>
        /// <param name="deadline">The caller goes at 17:00: the clock runs from 16:50 while they wait.</param>
        /// <param name="hint">A note from when the caller waits until the player opens an app or answers.</param>
        IEnumerator Call(ConversationData call, bool deadline = false, string hint = null)
        {
            string id = call.name;
            boxWanted = false;
            ended = null;
            heard = 0;
            inCallScript = true;
            Log("call", id);
            music.SetTension(Mathf.Max(0.35f, deadline ? 0.5f : 0f));
            director.StartCall(call);
            Report("call:ringing:" + id);
            // The press that ended the line before the call must not answer it too.
            yield return null;
            while (director.IsRinging)
            {
                if (!ui.ModalOpen && (Key(k => k.spaceKey) || Key(k => k.enterKey)))
                {
                    // A frame later, so the same press does not also skip the caller's first line.
                    yield return null;
                    (ui.PhoneView.Top as IncomingCallView)?.Slider.Complete();
                }
                yield return null;
            }
            Log("answer", id);
            Report("call:lines:" + id);
            bool waiting = false;
            float left = DeadlineSeconds;
            while (ended == null)
            {
                if (!waiting && ui.Transcript.HasQuestions)
                {
                    waiting = true;
                    Report("call:ask:" + id);
                    ui.Hud.Deadline.Show(deadline);
                    music.SetTension(deadline ? 0.6f : 0.5f);
                    ShowNote(hint);
                }
                if (note != null && (!ui.Transcript.HasQuestions || !(ui.PhoneView.Top is InCallView)))
                    ShowNote(null);
                if (waiting && deadline && director.OnHold)
                {
                    left = Mathf.Max(0f, left - Time.deltaTime);
                    float fraction = left / DeadlineSeconds;
                    GameClock.Set(Mathf.Lerp(DeadlineAt, DeadlineFrom, fraction));
                    ui.Hud.Deadline.Set("17:00", (DeadlineAt - DeadlineFrom) * fraction, fraction);
                    director.ExternalPressure = fraction < 0.5f ? fraction : -1f;
                    music.SetTension(Mathf.Lerp(1f, 0.6f, fraction));
                    // Not in the middle of an aside, or right after a reply was given.
                    if (left <= 0f && ui.Transcript.HasQuestions)
                        director.Timeout();
                }
                else
                {
                    director.ExternalPressure = -1f;
                }
                yield return null;
            }
            ShowNote(null);
            ui.Hud.Deadline.Show(false);
            director.ExternalPressure = -1f;
            result = ended.timedOut ? "timeout" : ended.id;
            Log("call_end", $"{id} {result}");
            Report($"call:ended:{id}:{result}");
            inCallScript = false;
            PutPhoneAway();
            yield return new WaitForSeconds(0.4f);
        }

        void PutPhoneAway()
        {
            director.Finish();
            ui.PhoneView.GoHome();
            ui.PhoneView.Raise(false);
        }

        // ---------------------------------------------------------------- the recovery stage

        RecoveryDef recovery;
        RecoverySheet sheet;
        RecoveryContact dialled;
        long lost, recovered;
        bool stopped, told;

        /// <summary>
        /// The clock runs while the player calls the bank, the police, family from the contacts. What was lost and
        /// kept, and whether anyone knows, is in <see cref="lost"/>, <see cref="recovered"/> and <see cref="told"/>.
        /// </summary>
        IEnumerator Recovery(RecoveryDef def)
        {
            recovery = def;
            lost = recovered = 0;
            stopped = told = false;
            dialled = null;
            ended = null;
            boxWanted = false;
            bool done = false;
            Log("recovery", def.id);
            sheet = new RecoverySheet(L("19:00 · On the bus", "19:00 · 버스 안"), def.intro, def.contacts.Count);
            sheet.DoneClicked += () => done = true;
            sheet.SetMoney(def.atRisk, 0, false);
            ui.AddOverlay(sheet.Root);
            var who = new List<Contact>();
            foreach (var c in def.contacts)
                who.Add(c.contact);
            ui.PhoneView.AllowCalls(who, contact => Dial(def.contacts.Find(c => c.contact == contact)));
            ui.PhoneView.Raise(true);
            ui.PhoneView.OpenApp<ContactsApp>();
            Report("recovery:" + def.id);
            music.SetTension(0.8f);
            // Time to read what this is about; whoever picks up the phone sooner starts the clock.
            float reading = 6f;
            float left = def.seconds, chunk = 0f, clock = GameClock.Minutes;
            while (true)
            {
                float dt = Time.deltaTime;
                if (reading > 0f)
                {
                    reading = director.IsBusy ? 0f : reading - dt;
                    dt = 0f;
                }
                left -= dt;
                clock += dt / 60f;
                GameClock.Set(clock);
                sheet.SetTime(left, left < 30f && !stopped);
                if (def.drains && !stopped && lost < def.atRisk && (chunk += dt) >= def.every)
                {
                    chunk = 0f;
                    lost = Math.Min(def.atRisk, lost + def.chunk);
                    sheet.SetMoney(def.atRisk, lost, false);
                    Sfx.Play(Sfx.Error, 0.5f);
                }
                if (ended != null)
                {
                    // Whoever it was has hung up: back to the contacts.
                    ended = null;
                    dialled = null;
                    director.Finish();
                    ui.PhoneView.OpenApp<ContactsApp>();
                    Report("recovery:" + def.id);
                }
                bool canStop = (stopped || lost >= def.atRisk) && !director.IsBusy;
                sheet.SetDone(canStop);
                if (!ui.ModalOpen && !ui.Typing)
                {
                    int key = Digit();
                    if (key >= 0 && key < def.contacts.Count)
                        Dial(def.contacts[key]);
                    if (canStop && Key(k => k.enterKey))
                        done = true;
                }
                if (left <= 0f || (done && canStop))
                    break;
                yield return null;
            }
            if (!stopped)
                lost = def.atRisk;
            recovered = stopped ? def.atRisk - lost : 0;
            dialled = null;
            PutPhoneAway();
            ui.PhoneView.AllowCalls(null, null);
            sheet.SetDone(false);
            sheet.SetTime(Mathf.Max(0f, left), false);
            sheet.SetMoney(def.atRisk, lost, stopped);
            sheet.SetStatus(lost > 0 ? L($"Lost: {FactText.Won(lost)}", $"잃은 돈: {FactText.Won(lost)}") : L("Nothing was lost.", "잃은 돈은 없다."), lost > 0 ? "bad" : "good");
            Log("recovery_end", $"{def.id} lost {lost} stopped {(stopped ? "true" : "false")} told {(told ? "true" : "false")}");
            Report("recovery:ended:" + def.id);
            yield return new WaitForSeconds(2.2f);
            sheet.Root.RemoveFromHierarchy();
            sheet = null;
            recovery = null;
        }

        void Dial(RecoveryContact contact)
        {
            if (contact == null || recovery == null || director.IsBusy)
                return;
            dialled = contact;
            Log("dial", contact.key);
            Report("recovery:dial:" + contact.key);
            director.StartOutgoing(contact.call);
        }

        /// <summary>What a call does counts once it has been said, not when it is dialled.</summary>
        void OnLineDone(ConvLine line)
        {
            if (line.speaker == Speaker.Caller)
                heard++;
            if (recovery == null || dialled == null)
                return;
            var lines = dialled.call.nodes[0].lines;
            if (line != lines[lines.Count - 1])
                return;
            siwooRan |= dialled.key == "siwoo";
            sheet.AddCall(dialled.contact.name, dialled.outcome, dialled.effect == RecoveryEffect.Stop ? "good" : dialled.effect == RecoveryEffect.Tell ? "told" : null);
            if (dialled.effect == RecoveryEffect.Stop && !stopped)
            {
                stopped = true;
                sheet.SetMoney(recovery.atRisk, lost, true);
                sheet.SetStatus(L("The money is stopped. You can still call someone.", "돈을 막았다. 아직 누군가에게 전화할 수 있다."), "good");
                Sfx.Play(Sfx.Success, 0.8f);
                music.SetTension(0.3f);
                Log("stopped", dialled.key);
            }
            else if (dialled.effect == RecoveryEffect.Tell && !told)
            {
                told = true;
                Sfx.Play(Sfx.Clue, 0.6f);
                Log("told", dialled.key);
                if (!stopped)
                    sheet.SetStatus(L("Someone knows now. But the money is still at risk.", "이제 혼자가 아니다. 하지만 돈은 아직 위험하다."));
            }
        }

        // ---------------------------------------------------------------- the end

        IEnumerator Rewind()
        {
            boxWanted = false;
            Report("rewind");
            Log("rewind");
            var over = new StoryRewind();
            ui.AddOverlay(over.Root);
            ui.HideHints = true;
            Sfx.Play(Sfx.Suspense, 0.8f);
            yield return new WaitForSeconds(0.8f);
            const int to = 6 * 60 + 40;
            for (int m = 23 * 60 + 40; m > to;)
            {
                m = Mathf.Max(to, m - 23);
                over.SetClock(GameClock.Format(m));
                GameClock.Set(m);
                Sfx.Play(Sfx.Tick, 0.5f);
                yield return new WaitForSeconds(0.045f);
            }
            stage.SetWatch(1f);
            over.SetText(L("Friday. Payday. Again. And you remember everything.", "금요일. 월급날. 다시. 그리고 모든 게 기억난다."));
            yield return new WaitForSeconds(3.2f);
            stage.Go(StoryPlace.Home);
            stage.View.Cut(stage.Mark("eye_morning"), stage.Mark("table"));
            bar.SetBeat(0);
            music.Play(morningLoop, null, 2f);
            Sfx.Ambience(Bed(StoryPlace.Home));
            over.Root.RemoveFromHierarchy();
        }

        void End()
        {
            Log("end");
            bool real = Flag("loanReal"), lent = Flag("lent");
            TakeLoanTurn(real);
            // How it went, and why: what the chaos did, and what gave each caller away.
            var stats = new List<(string, string, string)>
            {
                (L("Chaos", "혼란"), $"{chaos} / 100", Flag("toldArin")
                    ? L("You told Arin the truth, and she came.", "아린에게 사실대로 말했고, 아린이 와 주었다.")
                    : chaos < 50 ? L("Under 50, Arin sensed something and came.", "50보다 낮아서 아린이 낌새를 채고 와 주었다.")
                                 : L("At 50 or more, with Arin told nothing, no one came.", "50 이상인데 아린에게 말하지도 않아서 아무도 오지 않았다.")),
                (L("Money you can use", "쓸 수 있는 돈"), frozen ? L("Frozen", "지급정지") : FactText.Won(Balance), frozen
                    ? L("Stolen money came in. A bank freezes any account it reaches.", "사기 피해금이 들어온 계좌는 은행이 바로 막는다.")
                    : L("₩2,000,000 is due on Sunday.", "일요일까지 200만 원을 줘야 한다.")),
                (L("Taemin's favour", "태민의 부탁"), lent ? L("You lent your account", "계좌를 빌려줬다") : L("You said no", "거절했다"),
                    L("Lending an account is a crime, even to a friend.", "친구에게라도 계좌를 빌려주는 건 불법이다.")),
                (L("12:30, the loan call", "12:30 대출 전화"), real
                    ? Flag("booked") ? L("The real bank: booked", "진짜 은행: 상담 예약함") : L("The real bank: hung up", "진짜 은행: 전화를 끊음")
                    : Flag("paidLoan") ? L("A scam: you paid", "사기: 돈을 보냄") : L("A scam: you hung up", "사기: 전화를 끊음"), real
                    ? L("It knew your inquiry and asked for no money. In doubt, hang up and call 1599-0000 yourself.", "내 문의를 알고 있었고 돈도 요구하지 않았다. 의심되면 끊고 1599-0000으로 직접 걸면 된다.")
                    : L("A three-day-old 070 number, and a repayment into a person's account. No bank works that way.", "개통 3일 된 070 번호에, 개인 계좌로 갚으라는 말. 그런 은행은 없다.")),
                (L("16:50, the police call", "16:50 경찰 전화"), lent
                    ? Flag("cooperated") ? L("The real police: you'll go", "진짜 경찰: 가기로 함") : L("The real police: you dodged", "진짜 경찰: 피함")
                    : Flag("movedSavings") ? L("A fake: you moved your savings", "가짜: 예금을 옮김") : L("A fake: you hung up", "가짜: 전화를 끊음"), lent
                    ? L("The detective asked for nothing by phone, only that you come in. In doubt, call the station yourself.", "전화로는 아무것도 요구하지 않고 직접 오라고만 했다. 의심되면 경찰서로 직접 걸어 보면 된다.")
                    : L("Real police never have you move money or keep a secret from your family.", "진짜 경찰은 돈을 옮기라고도, 가족에게 숨기라고도 하지 않는다.")),
                (L("19:00, the money", "19:00 돈"), Flag("momLost") ? L("Mom's savings are gone", "엄마의 예금을 잃음")
                    : flags.ContainsKey("saved") ? recovered > 0
                        ? L($"Stopped {FactText.Won(recovered)}", $"{FactText.Won(recovered)} 막음") : L($"Lost {FactText.Won(lost)}", $"{FactText.Won(lost)} 잃음") : L("Mom's savings are safe", "엄마의 예금을 지킴"),
                    L("The bank, 112 and 1332 can stop a payment. The first minutes count.", "은행, 112, 1332가 송금을 막을 수 있다. 처음 몇 분이 중요하다.")),
            };
            minutes = Mathf.Round((Time.realtimeSinceStartup - startedAt) / 6f) / 10f;
            var card = new StoryEndCard(stats, Answer, () => SaveResults(true), Again, ToMenu);
            ui.ShowCard(card.Root);
            SaveResults(false);
            Report("end", Results());
            PlaytestLog.Log("story_end", chaos.ToString(), string.Join(",", FlagNames()));
        }

        float minutes;
        string runName;

        void Answer(string key, string value)
        {
            answers[key] = value;
            SaveResults(false);
            Report("end", Results());
        }

        bool SaveResults(bool open) => PlaytestLog.SaveText($"story-{runName}.json", Results(), open);

        void Again() => LeaveTo(SceneFlow.StartStory);

        void ToMenu() => LeaveTo(() => SceneFlow.Load(SceneFlow.Home));

        bool leaving;

        void LeaveTo(Action load)
        {
            if (leaving)
                return;
            leaving = true;
            music.Stop(0.8f);
            Sfx.StopAmbience();
            ui.Fade.FadeOut(0.8f, load);
        }

        // ================================================================ the results

        bool Flag(string name) => flags.TryGetValue(name, out var v) && v is bool b && b;

        IEnumerable<string> FlagNames()
        {
            foreach (var f in flags)
                if (!(f.Value is bool b) || b)
                    yield return f.Key;
        }

        void Log(string kind, string detail = "")
        {
            log.Add(new Dictionary<string, object>
            {
                ["t"] = Mathf.Round((Time.realtimeSinceStartup - startedAt) * 10f) / 10f, ["clock"] = GameClock.Now, ["kind"] = kind, ["detail"] = detail,
            });
            PlaytestLog.Log("story_" + kind, detail);
        }

        /// <summary>What happened in this chapter, as JSON (Tools/Playtest/january.py reads it).</summary>
        public string Results() => Json.Write(new Dictionary<string, object>
        {
            ["prototype"] = "story-ch1", ["build"] = "unity", ["session"] = PlaytestLog.Session, ["lang"] = Loc.Ko ? "ko" : "en", ["minutes"] = minutes, ["chaos"] = chaos, ["balance"] = Balance,
            ["frozen"] = frozen, ["scammed"] = scammed, ["flags"] = flags, ["answers"] = answers, ["choices"] = choices, ["log"] = log,
        });

        // ================================================================ the player's presses

        bool pressedByKey;

        /// <summary>Nothing is over the scene: the words and the room have the keys.</summary>
        bool Free => !ui.InputLocked && !director.IsBusy;

        static bool Key(Func<Keyboard, UnityEngine.InputSystem.Controls.KeyControl> which) =>
            Keyboard.current != null && which(Keyboard.current).wasPressedThisFrame;

        /// <summary>The number key pressed in this frame, from 0 (-1 for none).</summary>
        static int Digit()
        {
            var kb = Keyboard.current;
            if (kb == null)
                return -1;
            for (int i = 0; i < 6; i++)
                if (kb[UnityEngine.InputSystem.Key.Digit1 + i].wasPressedThisFrame || kb[UnityEngine.InputSystem.Key.Numpad1 + i].wasPressedThisFrame)
                    return i;
            return -1;
        }

        void Update()
        {
            if (box == null)
                return;
            box.SetVisible(boxWanted && !ui.PhoneView.IsUp && !director.IsBusy && !ui.CardOpen);
            bar.KeepClearOfPhone(ui.PhoneView.IsUp);
            if (Pointing.Pressed)
                pressOnRoom = Free && !lockedBefore && !ui.IsPointerOverUI();
            if (Free)
            {
                if (Key(k => k.spaceKey) || Key(k => k.enterKey) || Key(k => k.numpadEnterKey))
                {
                    pressed = pressedByKey = true;
                }
                else if (Pointing.Released && pressOnRoom && !stage.View.PressWasDrag)
                {
                    pressed = true;
                    pressedByKey = false;
                }
            }
        }

        void LateUpdate() => lockedBefore = ui.InputLocked;
    }
}
