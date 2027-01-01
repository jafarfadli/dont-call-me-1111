using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>Where the recovery stage stands: money draining from an account, or Mom about to send hers.</summary>
    public class RecoveryDef
    {
        public string id;
        /// <summary>True: the money leaves in chunks until it is stopped. False: all of it goes when the time is up.</summary>
        public bool drains;
        public float seconds;
        public long atRisk;
        public long chunk;
        public float every;
        public string intro;
        public readonly List<RecoveryContact> contacts = new List<RecoveryContact>();
    }

    public enum RecoveryEffect
    {
        /// <summary>Nothing changes (busy, switched off).</summary>
        None,
        /// <summary>The money stops leaving.</summary>
        Stop,
        /// <summary>Doyun is not alone with it.</summary>
        Tell,
    }

    public class RecoveryContact
    {
        public string key;
        public Contact contact;
        public RecoveryEffect effect;
        /// <summary>What came of the call, for the sheet's list, after the contact's name.</summary>
        public string outcome;
        public ConversationData call;
    }

    /// <summary>
    /// Chapter 1, "Payday": who is in it, what the phone holds, the calls and the recovery stage, in both
    /// languages. The chapter itself is StoryDirector's. The voice clips are made from the calls' lines in
    /// Prototypes/Story/story.js: change a voiced line there too.
    /// </summary>
    public static partial class StoryContent
    {
        public const string Mom = "010-4127-5593", Siwoo = "010-8841-2207", Arin = "010-6620-1738", Taemin = "010-3318-9045",
                            Oh = "010-2290-4416", Seo = "010-7713-2084", Gu = "010-9054-0071", Bank = "1599-0000",
                            Station = "02-2107-4300", Ryu = "02-2107-4351", LoanScam = "070-4821-3307", FakeCop = "070-9935-1162",
                            Police = "112", Fss = "1332",
                            ScamAccount = "302-118-445920", SafeAccount = "910-402-118833";
        public const long StartBalance = 190000, Salary = 2450000, LoanAsk = 1500000, StolenMoney = 3000000, MomSavings = 4200000;

        public static string L(string en, string ko) => Loc.Ko ? ko : en;

        /// <summary>A voice id: the Korean lines have their own.</summary>
        public static string V(string name) => "Story: " + name + (Loc.Ko ? " (ko)" : "");

        /// <summary>Who speaks in the rooms, face to face (StoryDirector.Say): heard as far as the voice bank has their lines.</summary>
        public static readonly string[] RoomVoices = { "tv", "siwoo", "mom", "doyun", "oh", "taemin", "arin" };

        // ---------------------------------------------------------------- the day and its people

        public static (string time, string label)[] Beats => new[]
        {
            ("06:40", L("Home", "집")),
            ("09:10", L("The plant", "공장")),
            ("12:30", L("Break room", "휴게실")),
            ("16:50", L("A call", "전화")),
            ("19:00", L("Bus", "버스")),
            ("23:40", L("Night", "밤")),
        };

        public static string Name(string who) => who switch
        {
            "doyun" => L("Doyun", "도윤"),
            "mom" => L("Mom", "엄마"),
            "siwoo" => L("Siwoo", "시우"),
            "arin" => L("Arin", "아린"),
            "taemin" => L("Taemin", "태민"),
            "oh" => L("Manager Oh", "오 반장"),
            "seo" => L("Ms. Seo", "서 상담사"),
            "gu" => L("Mr. Gu", "구 실장"),
            "tv" => L("TV news", "TV 뉴스"),
            "note" => L("The envelope", "봉투"),
            "unknown" => L("Unknown", "알 수 없음"),
            _ => Name2(who),
        };

        public static string Portrait(string who) => who switch
        {
            "doyun" => "pt_st_doyun",
            "mom" => "pt_st_mom",
            "siwoo" => "pt_st_siwoo",
            "arin" => "pt_st_arin",
            "taemin" => "pt_st_taemin",
            "oh" => "pt_st_oh",
            "seo" => "pt_st_seo",
            "gu" => "pt_st_gu",
            "bank" => "av_st_bank",
            _ => Portrait2(who),
        };

        // ---------------------------------------------------------------- the phone

        static Contact C(string name, string number, string portrait, string memo = null) =>
            new Contact { name = name, number = number, portrait = portrait, memo = memo };

        static ChatThread Chat(string who, string avatar, params ChatMessage[] messages) =>
            new ChatThread { id = who, title = Name(who), avatar = avatar, messages = new List<ChatMessage>(messages) };

        static ChatMessage In(string who, string when, string text) => new ChatMessage { sender = Name(who), when = when, text = text };
        static ChatMessage Out(string when, string text) => new ChatMessage { when = when, text = text, outgoing = true };

        public static PhoneContent Phone()
        {
            var p = ScriptableObject.CreateInstance<PhoneContent>();
            p.name = "StoryPhone";
            p.ownerName = L("Han Doyun", "한도윤");
            p.ownerNumber = "010-5530-8214";
            p.dateLabel = L("Friday 4 December", "12월 4일 금요일");
            p.startTime = "06:40";
            p.checkFirst = true;
            p.contacts = new List<Contact>
            {
                C(L("Mom", "엄마"), Mom, "pt_st_mom"),
                C(L("Siwoo", "시우"), Siwoo, "pt_st_siwoo", L("Little brother", "남동생")),
                C(L("Arin", "아린"), Arin, "pt_st_arin", L("Two years on 5 Dec", "12월 5일 2주년")),
                C(L("Taemin", "태민"), Taemin, "pt_st_taemin", L("College friend, intern at work", "대학 동기, 회사 인턴")),
                C(L("Manager Oh", "오 반장님"), Oh, "pt_st_oh", L("Line 2", "2라인")),
                C(L("Ms. Seo (debt counsellor)", "서 상담사 (채무 상담)"), Seo, "pt_st_seo"),
                C(L("Mr. Gu", "구 실장"), Gu, "pt_st_gu", L("Dad's lenders", "아버지 빚")),
                C(L("Nuri Bank", "누리은행"), Bank, "av_st_bank"),
            };
            p.chats = new List<ChatThread>
            {
                Chat("arin", "pt_st_arin",
                    In("arin", L("Yesterday 23:10", "어제 23:10"), L("Two years on Saturday!! Can we do something nice? Nothing big.", "토요일이면 2주년이야!! 좋은 데 가자. 거창한 거 말고.")),
                    Out(L("Yesterday 23:14", "어제 23:14"), L("Anything you want.", "너 하고 싶은 거 다 해."))),
                Chat("mom", "pt_st_mom",
                    In("mom", L("Yesterday 21:40", "어제 21:40"), L("The doctor says the heart medicine has to change. The new one is 180,000 won a month. Don't worry, I'll manage.", "의사 선생님이 심장약을 바꿔야 한대. 새 약은 한 달에 18만 원이래. 걱정 마, 엄마가 알아서 할게.")),
                    Out(L("Yesterday 21:52", "어제 21:52"), L("I'll pay for it. Don't skip it.", "제가 낼게요. 빼먹지 마세요."))),
                Chat("taemin", "pt_st_taemin",
                    In("taemin", L("Wed 22:05", "수 22:05"), L("Heard the shift lead news is this week. Congrats in advance, boss.", "조장 발표 이번 주라며. 미리 축하한다, 보스."))),
                Chat("gu", "pt_st_gu",
                    In("gu", L("Wed 18:30", "수 18:30"), L("Payday is Friday. 2,000,000 by Sunday. You know what happens if not.", "금요일 월급날이지. 일요일까지 200만. 안 되면 어떻게 되는지 알지."))),
                Chat("seo", "pt_st_seo",
                    In("seo", L("Tue 15:12", "화 15:12"), L("Mr. Han, I spoke to your father's lenders. They'll accept smaller payments as long as you pay by Sunday. Hang in there.", "한도윤 님, 아버님 채권자들과 얘기해 봤어요. 일요일 약속만 지키면 분할 상환도 받아 준대요. 힘내세요."))),
            };
            p.bank = new BankData
            {
                bankName = L("Nuri Bank", "누리은행"),
                accounts = new List<BankAccount>
                {
                    new BankAccount { name = L("Everyday account", "입출금 통장"), number = "110-482-337015", balance = StartBalance },
                },
                transactions = new List<BankTransaction>
                {
                    new BankTransaction { when = L("1 Dec", "12월 1일"), counterparty = L("Rent", "월세"), amount = -450000 },
                    new BankTransaction { when = L("28 Nov", "11월 28일"), counterparty = L("Mr. Gu", "구 실장"), amount = -1000000 },
                    new BankTransaction { when = L("27 Nov", "11월 27일"), counterparty = L("Pharmacy", "약국"), amount = -62000 },
                },
            };
            return p;
        }

        /// <summary>What CheckFirst knows about numbers and accounts.</summary>
        public static WorldDirectory Directory()
        {
            var d = ScriptableObject.CreateInstance<WorldDirectory>();
            d.name = "StoryDirectory";
            DirNumber N(string number, string owner, string note, bool official, params string[] reports) =>
                new DirNumber { number = number, owner = owner, note = note, official = official, reports = new List<string>(reports) };
            string loan = L("\"Nuri Bank loans, refinancing\"", "\"누리은행 대출, 대환\"");
            string cop = L("\"Detective, financial crimes\"", "\"지능범죄수사팀 형사\"");
            d.numbers = new List<DirNumber>
            {
                N(Bank, L("Nuri Bank", "누리은행"), L("Main customer line", "대표 고객센터"), true),
                N(LoanScam, L("Unregistered", "미등록"), L("Internet phone, registered 3 days ago", "인터넷전화, 3일 전 개통"), false,
                  L("Said: ", "신고 내용: ") + loan, L("Asked to repay an old loan first", "기존 대출부터 갚으라고 함"),
                  L("Account in a person's name", "개인 명의 계좌로 입금 요구"), L("No answer when called back", "다시 걸면 받지 않음")),
                N(Ryu, L("Guro Police Station", "구로경찰서"), L("Financial crimes team, direct line", "지능범죄수사팀 직통"), true),
                N(Station, L("Guro Police Station", "구로경찰서"), L("Main line", "대표번호"), true),
                N(FakeCop, L("Unregistered", "미등록"), L("Internet phone, registered yesterday", "인터넷전화, 어제 개통"), false,
                  L("Said: ", "신고 내용: ") + cop, L("\"Move your savings to a safe account\"", "\"안전계좌로 예금을 옮기라\""),
                  L("Told me to keep it from my family", "가족에게 말하지 말라고 함"), L("Asked for my savings", "예금을 옮기라고 함"),
                  L("Said I'd be arrested", "구속된다고 겁을 줌"), L("The station says it never called", "경찰서에서는 전화한 적이 없다고 함")),
                N(Mom, L("YOON MIKYUNG", "윤미경"), L("Mobile phone", "휴대전화"), false),
                N(Taemin, L("KANG TAEMIN", "강태민"), L("Mobile phone", "휴대전화"), false),
                N(Seo, L("SEO HYEJIN", "서혜진"), L("Mobile phone, since last month", "휴대전화, 지난달 개통"), false),
                N(Gu, L("Unregistered", "미등록"), L("Prepaid phone", "선불폰"), false),
                N(Police, L("Police", "경찰"), L("Emergencies and scam reports", "긴급 신고, 사기 신고"), true),
                N(Fss, L("Financial Supervisory Service", "금융감독원"), L("Fraud hotline", "금융사기 신고와 상담"), true),
            };
            foreach (var (number, owner, note, official, reports) in System.Linq.Enumerable.Concat(System.Linq.Enumerable.Concat(Numbers2(), Numbers3()), Numbers4()))
                d.numbers.Add(N(number, owner, note, official, reports));
            d.accounts = new List<DirAccount>
            {
                new DirAccount
                {
                    bank = L("Hanbit Bank", "한빛은행"), number = ScamAccount, holder = L("CHOI MINSEOK", "최민석"),
                    note = L("Personal account, opened 2 weeks ago", "개인 계좌, 2주 전 개설"),
                    reports = new List<string> { L("Money sent for a \"loan repayment\"", "\"대출 상환\"이라며 송금 요구"), L("Never got the new loan", "새 대출은 나오지 않음") },
                },
                new DirAccount
                {
                    bank = L("Seoul Savings", "서울저축은행"), number = SafeAccount, holder = L("KIM JUNHO", "김준호"),
                    note = L("Personal account, opened yesterday", "개인 계좌, 어제 개설"),
                    reports = new List<string>
                    {
                        L("Called a \"safe account\"", "\"안전계좌\"라고 함"), L("Said it was the Financial Supervisory Service", "금융감독원이라고 함"), L("Said it was the police", "경찰이라고 함"),
                        L("The money was gone in minutes", "몇 분 만에 돈이 빠져나감"), L("The Financial Supervisory Service has no such account", "금융감독원에 그런 계좌는 없음"),
                    },
                },
            };
            return d;
        }

        // ---------------------------------------------------------------- the calls

        /// <summary>Every call of the chapter, about in the order they come: their voices are fetched as it starts.</summary>
        public static IEnumerable<ConversationData> Calls()
        {
            yield return LoanScamCall();
            yield return LoanRealCall();
            yield return RyuCall();
            yield return FakeCopCall();
            yield return MomAlarmCall();
            foreach (var recovery in new[] { MoneyRecovery(0), MomRecovery() })
                foreach (var contact in recovery.contacts)
                    yield return contact.call;
        }

        static ConvLine Says(string en, string ko, string spokenEn = null, string spokenKo = null, string account = null)
        {
            var line = ConvLine.Caller(L(en, ko), L(spokenEn, spokenKo));
            if (account != null)
                line.facts.Add(new Fact(FactKind.Account, account));
            return line;
        }

        static ConvQuestion Option(string id, ReplyTone tone, string label, string say) =>
            new ConvQuestion { label = label, playerLine = say, endingId = id, tone = tone };

        static ConvEnding Ending(string id, params ConvLine[] lines) => new ConvEnding { id = id, lines = new List<ConvLine>(lines) };

        /// <summary>A call whose lines end in a choice (or, without one, in <c>heard</c>).</summary>
        static ConversationData Call(string id, string name, string number, string portrait, string voice, string prompt, List<ConvLine> lines)
        {
            var c = ScriptableObject.CreateInstance<ConversationData>();
            c.name = c.title = id;
            c.revealAtEnd = false;
            c.caller = new CallerInfo { displayName = name, number = number, portrait = portrait, voice = voice };
            c.holdPrompt = prompt;
            c.nodes.Add(new ConvNode { id = "start", lines = lines, holds = prompt != null, next = prompt != null ? null : "heard" });
            c.hangUpEndingId = "hangup";
            c.timeoutEndingId = "timeout";
            c.endings.Add(Ending("heard"));
            c.endings.Add(Ending("hangup"));
            return c;
        }

        static string Unknown => L("Unknown", "알 수 없음");

        public static ConversationData LoanScamCall()
        {
            var c = Call("loan_scam", Unknown, LoanScam, "pt_unknown", V("loan adviser"), L("Send ₩1,500,000 to Choi Minseok?", "최민석에게 150만 원을 보낼까요?"), new List<ConvLine>
            {
                Says("Hello, is this Mr. Han Doyun? This is Park Jiho, a loan adviser at Nuri Bank.", "여보세요, 한도윤 고객님이시죠? 누리은행 대출상담사 박지호입니다."),
                Says("I'm calling about your late father's private loan. Thirty-eight million won, at forty percent a year.", "돌아가신 아버님 사채 건으로 연락드렸어요. 3,800만 원, 연 40퍼센트 이자죠."),
                Says("There's a government refinancing program at 4.9 percent, and you qualify. But your credit record needs a quick fix first.", "연 4.9퍼센트 정부 대환대출이 있는데 고객님이 대상이세요. 다만 신용 기록부터 정리하셔야 해요."),
                Says("If you repay one million five hundred thousand of the old loan today, through our settlement account, the new loan pays out on Monday.", "오늘 기존 대출 중 150만 원을 저희 정산 계좌로 상환하시면, 월요일에 새 대출이 나갑니다."),
                Says("The settlement account is under our manager's name: Choi Minseok, Hanbit Bank, 302-118-445920.", "정산 계좌는 저희 팀장님 명의예요. 한빛은행 302-118-445920, 최민석.",
                     "The settlement account is under our manager's name: Choi Minseok, Hanbit Bank, three zero two, one one eight, four four five nine two zero.", "정산 계좌는 저희 팀장님 명의예요. 한빛은행 삼공이, 일일팔, 사사오구이공, 최민석.", ScamAccount),
            });
            c.isScam = true;
            c.questions.Add(Option("send", ReplyTone.Go, L("Send it", "보낸다"), L("Okay. I'll send it now.", "네, 지금 보낼게요.")));
            c.questions.Add(Option("refuse", ReplyTone.Refuse, L("Hang up", "끊는다"), L("I'll call the bank myself.", "은행에 직접 전화해 볼게요.")));
            c.endings.Add(Ending("send", Says("Thank you, Mr. Han. You'll hear from us on Monday.", "감사합니다, 고객님. 월요일에 연락드릴게요.")));
            c.endings.Add(Ending("refuse", Says("Sir, this offer ends today. If you hang up now—", "고객님, 이 조건은 오늘까지만이에요. 지금 끊으시면—")));
            return c;
        }

        public static ConversationData LoanRealCall()
        {
            var c = Call("loan_real", L("Nuri Bank", "누리은행"), Bank, "av_st_bank", V("bank adviser"), L("Book Monday at ten?", "월요일 10시로 예약할까요?"), new List<ConvLine>
            {
                Says("Hello, is this Mr. Han Doyun? This is Park Jiho, a loan adviser at Nuri Bank's Guro branch.", "여보세요, 한도윤 고객님이시죠? 누리은행 구로지점 대출상담사 박지호입니다."),
                Says("You asked us about refinancing last month. The government's 4.9 percent program opened today, and your application qualifies.", "지난달 대환대출 문의 주셨죠. 오늘 연 4.9퍼센트 정부 대환대출이 열렸는데, 신청하신 건이 대상이에요."),
                Says("Your father's private loan can be moved into it. You'd pay far less each month.", "아버님 사채를 이 대출로 옮기실 수 있어요. 매달 내시는 돈이 훨씬 줄어요."),
                Says("There's nothing to pay today. Just bring your ID and your salary statement to the branch.", "오늘 내실 돈은 없어요. 신분증이랑 급여명세서만 가지고 지점에 오시면 돼요."),
                Says("I can book you in for Monday at ten, if you like.", "원하시면 월요일 오전 10시로 예약해 드릴게요."),
            });
            c.questions.Add(Option("book", ReplyTone.Go, L("Book it", "예약한다"), L("Yes, please book it.", "네, 예약해 주세요.")));
            c.questions.Add(Option("refuse", ReplyTone.Refuse, L("Hang up", "끊는다"), L("I don't do loans over the phone.", "전화로는 대출 얘기 안 합니다.")));
            c.endings.Add(Ending("book", Says("Done. Monday at ten, Guro branch. See you then.", "예약됐습니다. 월요일 10시, 구로지점에서 뵐게요.")));
            c.endings.Add(Ending("refuse", Says("Of course. You can always call us on 1599-0000.", "알겠습니다. 언제든 1599-0000으로 연락 주세요.")));
            return c;
        }

        public static ConversationData RyuCall()
        {
            var c = Call("ryu", Unknown, Ryu, "pt_unknown", V("detective"), L("What do you tell Detective Ryu?", "류 형사에게 뭐라고 할까요?"), new List<ConvLine>
            {
                Says("Mr. Han Doyun? Detective Ryu, Guro Police Station, financial crimes team.", "한도윤 씨죠? 구로경찰서 지능범죄수사팀 류 형사입니다."),
                Says("At 15:12 your Nuri Bank account received three million won from a Ms. Lee Oksoon. She's seventy-one. She was scammed.", "오늘 15시 12분에 한도윤 씨 누리은행 계좌로 이옥순 씨가 300만 원을 보냈습니다. 일흔한 살 어르신인데, 사기를 당하셨어요.",
                     null, "오늘 십오 시 십이 분에 한도윤 씨 누리은행 계좌로 이옥순 씨가 삼백만 원을 보냈습니다. 일흔한 살 어르신인데, 사기를 당하셨어요."),
                Says("Your account has been frozen as a fraud account. That happens automatically.", "한도윤 씨 계좌는 사기이용계좌로 지급정지됐습니다. 자동으로 그렇게 돼요."),
                Says("I'm not asking you for anything over the phone. Come to the station tomorrow at ten with your ID, and tell us how your account was used.", "전화로는 아무것도 요구하지 않습니다. 내일 오전 10시에 신분증 가지고 경찰서로 오셔서, 계좌가 어떻게 쓰였는지 말씀해 주세요."),
                Says("If you want to check I'm real, call the station's main number and ask for me. I leave at five.", "제가 진짜인지 확인하시려면 경찰서 대표번호로 전화해서 저를 찾으세요. 저는 5시에 퇴근합니다."),
            });
            c.questions.Add(Option("come", ReplyTone.Go, L("I'll come at ten", "10시에 가겠다"), L("I'll be there at ten. I didn't know.", "10시에 가겠습니다. 저는 몰랐어요.")));
            // No ending: the detective still waits afterwards.
            c.questions.Add(new ConvQuestion
            {
                label = L("Call Taemin first", "태민에게 먼저 전화한다"),
                answer = new List<ConvLine>
                {
                    new ConvLine { speaker = Speaker.System, text = L("You put the caller on hold and call Taemin.", "상대를 기다리게 하고 태민에게 전화한다."), pauseAfter = 1f },
                    new ConvLine { speaker = Speaker.System, text = L("Taemin's phone is switched off.", "태민의 휴대폰이 꺼져 있다."), pauseAfter = 1f },
                },
            });
            c.questions.Add(Option("hangup", ReplyTone.Refuse, L("Hang up: it's a scam", "끊는다: 사기다"), L("Nice try.", "수작 부리지 마세요.")));
            c.endings.Add(Ending("come", Says("Thank you. Bring every message about that money.", "감사합니다. 그 돈과 관련된 메시지는 전부 가져오세요.")));
            var late = Ending("timeout", Says("It's five. I'll send you a summons by mail, then.", "5시네요. 그럼 출석요구서를 우편으로 보내겠습니다."));
            late.timedOut = true;
            c.endings.Add(late);
            return c;
        }

        public static ConversationData FakeCopCall()
        {
            var c = Call("fakecop", Unknown, FakeCop, "pt_unknown", V("fake detective"), L("Move your savings to the safe account?", "안전계좌로 예금을 옮길까요?"), new List<ConvLine>
            {
                Says("Mr. Han Doyun? Detective Ryu, Guro Police Station, financial crimes team.", "한도윤 씨죠? 구로경찰서 지능범죄수사팀 류 형사입니다."),
                Says("Your Nuri Bank account was used by a fraud ring. A victim lost three million won into it today.", "한도윤 씨 누리은행 계좌가 사기 조직에 이용됐습니다. 오늘 피해자가 그 계좌로 300만 원을 잃었어요."),
                Says("You'll be charged as an accomplice unless you cooperate.", "협조하지 않으시면 공범으로 입건됩니다."),
                Says("To prove you're innocent, move your savings to a safe account monitored by the Financial Supervisory Service: Seoul Savings, 910-402-118833.", "무죄를 입증하시려면 금융감독원이 관리하는 안전계좌로 예금을 옮기세요. 서울저축은행 910-402-118833입니다.",
                     "To prove you're innocent, move your savings to a safe account monitored by the Financial Supervisory Service: Seoul Savings, nine one zero, four zero two, one one eight eight three three.", "무죄를 입증하시려면 금융감독원이 관리하는 안전계좌로 예금을 옮기세요. 서울저축은행 구일공, 사공이, 일일팔팔삼삼입니다.", SafeAccount),
                Says("And don't tell anyone, not even your family. It's a confidential investigation. I need it done before five.", "그리고 가족에게도 말하지 마세요. 비공개 수사입니다. 5시 전에 끝내셔야 해요."),
            });
            c.isScam = true;
            c.questions.Add(Option("move", ReplyTone.Go, L("Move it", "옮긴다"), L("Okay... I'll move it.", "네… 옮길게요.")));
            c.questions.Add(Option("hangup", ReplyTone.Refuse, L("Hang up", "끊는다"), L("I'm calling the station myself.", "경찰서에 직접 전화하겠습니다.")));
            c.endings.Add(Ending("move", Says("Good. Stay on the line until it's done.", "좋습니다. 끝날 때까지 전화 끊지 마세요.")));
            var late = Ending("timeout", Says("Hello? It's five. I'll call again.", "여보세요? 5시입니다. 다시 전화하죠.", null, "여보세요? 다섯 시입니다. 다시 전화하죠."));
            late.timedOut = true;
            c.endings.Add(late);
            return c;
        }

        public static ConversationData MomAlarmCall() =>
            Call("mom_alarm", L("Mom", "엄마"), Mom, "pt_st_mom", V("mom"), null, new List<ConvLine>
            {
                Says("Doyun-ah... a prosecutor called. He says your account is part of a crime.", "도윤아… 검사라는 사람이 전화했어. 네 계좌가 범죄에 쓰였대."),
                Says("If I move my savings to a safe account, they won't arrest you. I'm at the bank now.", "엄마 예금을 안전계좌로 옮기면 너를 안 잡아간대. 엄마 지금 은행이야."),
                Says("He says I mustn't stay on the phone with anyone. Don't be angry, okay?", "다른 사람이랑은 통화하면 안 된대. 화내지 마, 응?"),
            });

        // ---------------------------------------------------------------- the recovery stage

        /// <param name="outcome">What came of the call, as it stands after the name and a colon.</param>
        static RecoveryContact R(string key, string name, string number, string portrait, RecoveryEffect effect, string outcome, string voice, params ConvLine[] lines)
        {
            var call = Call("recovery_" + key, name, number, portrait, V(voice), null, new List<ConvLine>(lines));
            call.caller.recorded = voice == "network message";
            return new RecoveryContact
            {
                key = key, effect = effect, outcome = outcome, call = call,
                contact = new Contact { name = name, number = number, portrait = portrait },
            };
        }

        static string BankName => L("Nuri Bank", "누리은행");
        internal static string PoliceName => L("Police", "경찰");
        static string FssName => L("Fraud hotline", "금융감독원");
        static string Knows => L("told, and on the way now.", "사실을 알렸다. 오는 중.");

        /// <summary>The player's own money, leaving the account it was sent to.</summary>
        public static RecoveryDef MoneyRecovery(long sent)
        {
            var r = new RecoveryDef
            {
                id = "money", drains = true, seconds = 150f, atRisk = sent, chunk = 300000, every = 20f,
                intro = L("The money is leaving the account you sent it to, a bit at a time. Stop it, and don't carry this alone.", "보낸 돈이 그 계좌에서 조금씩 빠져나가고 있다. 막아라. 그리고 혼자 짊어지지 마라."),
            };
            r.contacts.Add(R("bank", BankName, Bank, "av_st_bank", RecoveryEffect.Stop, L("payment stop requested. Bring the police certificate within three business days.", "지급정지 요청. 경찰 확인원은 3영업일 안에 내야 한다."), "bank agent",
                Says("Nuri Bank fraud desk. I'm requesting a payment stop on the account you sent to, now.", "누리은행 사고신고센터입니다. 송금하신 계좌에 지금 바로 지급정지 요청하겠습니다."),
                Says("Report it to the police too, and bring us the certificate within three business days.", "경찰에도 신고하시고, 사건사고사실확인원을 3영업일 안에 가져와 주세요.")));
            r.contacts.Add(R("police", PoliceName, Police, "av_st_police", RecoveryEffect.Stop, L("report filed, and the bank told to freeze that account.", "신고 접수, 은행에 지급정지 요청."), "police 112",
                Says("Police. We've logged your report and asked the bank to freeze that account.", "경찰입니다. 신고 접수했고, 은행에 그 계좌 지급정지를 요청했습니다."),
                Says("Come to the station for the certificate.", "확인원은 경찰서에 오셔서 받으세요.")));
            r.contacts.Add(R("fss", FssName, Fss, "av_st_fss", RecoveryEffect.Stop, L("payment stop requested.", "지급정지 요청."), "FSS 1332",
                Says("Financial Supervisory Service. I've requested a payment stop on that account.", "금융감독원입니다. 그 계좌에 지급정지를 요청했습니다.")));
            r.contacts.Add(R("arin", Name("arin"), Arin, "pt_st_arin", RecoveryEffect.Tell, Knows, "arin",
                Says("Doyun? How much? Okay. Breathe. I'm coming over.", "도윤아? 얼마나? 알았어. 숨 쉬어. 내가 갈게.")));
            r.contacts.Add(R("mom", Name("mom"), Mom, "pt_st_mom", RecoveryEffect.Tell, L("told. \"It's only money. Come home.\"", "사실을 알렸다. \"돈은 또 벌면 돼. 집에 와.\""), "mom",
                Says("Oh, Doyun... It's only money. Come home.", "아이고, 도윤아… 돈은 또 벌면 돼. 집에 와.")));
            r.contacts.Add(R("taemin", Name("taemin"), Taemin, "pt_st_taemin", RecoveryEffect.None, L("phone switched off.", "전화기가 꺼져 있다."), "network message",
                Says("The phone you are calling is switched off.", "전화기가 꺼져 있어 연결할 수 없습니다.")));
            return r;
        }

        /// <summary>Mom at the bank with her savings, about to send them.</summary>
        public static RecoveryDef MomRecovery()
        {
            var r = new RecoveryDef
            {
                id = "mom", drains = false, seconds = 120f, atRisk = MomSavings,
                intro = L("A caller has Mom at the bank's ATMs, about to send him the money for her heart operation. Stop her in time.", "엄마가 전화 속 남자가 시키는 대로 은행 ATM에서 심장 수술비를 보내려고 한다. 그 전에 막아라."),
            };
            r.contacts.Add(R("mom", Name("mom"), Mom, "pt_st_mom", RecoveryEffect.None, L("busy. Someone is keeping her on the line.", "통화 중. 누군가 전화를 못 끊게 하고 있다."), "network message",
                Says("The number you are calling is busy.", "통화 중이어서 연결할 수 없습니다.")));
            r.contacts.Add(R("siwoo", Name("siwoo"), Siwoo, "pt_st_siwoo", RecoveryEffect.Tell, L("running to the bank.", "은행으로 뛰어가는 중."), "siwoo",
                Says("Hyung? Mom? The bank is right by school. I'm running there now!", "형? 엄마가? 은행 학교 바로 앞이야. 지금 뛰어갈게!")));
            r.contacts.Add(R("bank", BankName, Bank, "av_st_bank", RecoveryEffect.Stop, L("holding her transfers at the branch.", "지점에서 이체를 막는다."), "bank agent",
                Says("Nuri Bank. I've flagged your mother's account. The branch will hold any transfer to a new account.", "누리은행입니다. 어머님 계좌에 표시해 뒀습니다. 지점에서 새 계좌로 가는 이체를 막을 거예요.")));
            r.contacts.Add(R("police", PoliceName, Police, "av_st_police", RecoveryEffect.Stop, L("officers on their way to the branch.", "지점으로 출동했다."), "police 112",
                Says("Police. Officers are on their way to the branch. Keep trying her phone.", "경찰입니다. 경찰관이 지점으로 출동했습니다. 어머님께 계속 전화해 보세요.")));
            r.contacts.Add(R("arin", Name("arin"), Arin, "pt_st_arin", RecoveryEffect.Tell, Knows, "arin",
                Says("Your mom? Call the bank, now! I'm coming.", "어머님이? 지금 당장 은행에 전화해! 나도 갈게.")));
            return r;
        }
    }
}
