using System.Collections.Generic;
using DontCallMe.Data;

namespace DontCallMe.Story
{
    /// <summary>Chapter 2, "Stay on the line": its people, numbers and calls. The chapter itself is StoryDirector.Chapter2.cs.</summary>
    public static partial class StoryContent
    {
        public const string Courier = "010-2746-8803", Cha = "070-8840-5527", ChaMasked = "02-2109-1301",
                            Hospital = "02-6711-3000", Haneul = "02-846-2210", Prince = "02-846-7745", Roma = "02-846-3040", Ambulance = "119";
        public const long Loan = 12000000;

        /// <summary>Who speaks in chapter 2's rooms: face to face, through a door, or out of a phone on the table.</summary>
        public static readonly string[] RoomVoices2 =
        {
            "tv", "siwoo", "mom", "doyun", "oh", "taemin", "cha", "hayoungdoor", "hayoung", "boy", "inn", "innphone", "momdoor", "arin",
            "deskbank", "deskpolice", "desksiwoo", "deskarin", "desk119",
        };

        /// <param name="toMotel">He goes to the motel, he looks for Mom, or (null) nobody knows yet.</param>
        /// <param name="second">When the second half of the evening began: he walked out of room 304, or got to its door.</param>
        /// <param name="third">When its last part did: the front desk.</param>
        public static (string time, string label)[] Beats2(bool? toMotel, string second = null, string third = null) => new[]
        {
            ("06:40", L("Home", "집")),
            ("07:50", L("Bus", "버스")),
            ("09:10", L("The plant", "공장")),
            ("12:30", L("Break room", "휴게실")),
            toMotel == null ? ("", "") : toMotel.Value ? ("15:40", L("Room 304", "304호")) : ("16:50", L("A call", "전화")),
            toMotel == null ? ("", "") : toMotel.Value ? (second ?? "20:10", L("Room 305", "305호")) : ("21:00", L("Night bus", "밤 버스")),
            toMotel == null ? ("", "") : toMotel.Value ? (third ?? "20:30", L("Front desk", "프런트")) : (second ?? "22:00", L("Room 304", "304호")),
            ("23:40", L("Night", "밤")),
        };

        static string Name2(string who) => who switch
        {
            "cha" => L("Prosecutor Cha", "차 검사"),
            "hayoungdoor" => L("Room 305", "305호"),
            "hayoung" => L("Hayoung", "하영"),
            "boy" => L("The boy", "남자애"),
            "inn" or "innphone" => L("The front desk", "프런트"),
            "momdoor" => L("Mom", "엄마"),
            "deskbank" => L("Nuri Bank", "누리은행"),
            "deskpolice" => L("Police", "경찰"),
            "desksiwoo" => L("Siwoo", "시우"),
            "deskarin" => L("Arin", "아린"),
            "desk119" => L("119", "119"),
            _ => Name3(who),
        };

        static string Portrait2(string who) => who switch
        {
            "hayoung" => "pt_st_hayoung",
            "inn" or "innphone" => "pt_st_innkeeper",
            "momdoor" => "pt_st_mom",
            "deskbank" => "av_st_bank",
            "deskpolice" or "desk119" => "av_st_police",
            "desksiwoo" => "pt_st_siwoo",
            "deskarin" => "pt_st_arin",
            _ => Portrait3(who),
        };

        static IEnumerable<(string number, string owner, string note, bool official, string[] reports)> Numbers2()
        {
            yield return (Courier, L("Unregistered", "미등록"), L("Prepaid phone, registered 5 days ago", "선불폰, 5일 전 개통"), false, new[]
            {
                L("\"Your new card is here\", but I never applied", "\"신청하신 카드 배송 왔습니다\", 신청한 적 없음"), L("Connected me to a \"fraud desk\"", "\"사고 접수\"로 연결해 줌"),
                L("They had me install an app", "앱을 설치하게 함"),
            });
            yield return (Cha, L("Unregistered", "미등록"), L("Internet phone, registered yesterday", "인터넷전화, 어제 개통"), false, new[]
            {
                L("\"Prosecutor\", said an account was opened in my name", "\"검사\", 내 명의로 계좌가 개설됐다고 함"), L("Told me to stay in a motel, alone", "혼자 모텔에 가 있으라고 함"),
                L("Told me to report every hour", "한 시간마다 보고하라고 함"),
            });
            // What the app shows instead of the number that really calls.
            yield return (ChaMasked, L("Prosecutors' Office", "검찰청"), L("Closed on 2 October 2026. The Public Prosecution Service took over, and it does not investigate.", "2026년 10월 2일 폐지. 공소청이 업무를 이어받았고, 직접 수사는 하지 않음"), false, new string[0]);
            yield return (Hospital, L("Saebom Hospital", "새봄병원"), L("Main line", "대표번호"), true, new string[0]);
            yield return (Haneul, L("Haneul Motel", "하늘모텔"), L("Daerim-dong, behind the market", "대림동, 시장 뒤"), false, new string[0]);
            yield return (Prince, L("Prince Motel", "프린스모텔"), L("Daerim-dong, on the main road", "대림동, 큰길가"), false, new string[0]);
            yield return (Roma, L("Roma Motel", "로마모텔"), L("Daerim-dong, beside the railway", "대림동, 철길 옆"), false, new string[0]);
            yield return (Ambulance, L("Fire and ambulance", "소방서, 구급대"), L("Emergencies", "긴급 신고"), true, new string[0]);
        }

        // ---------------------------------------------------------------- the calls

        /// <summary>Every call of the chapter, about in the order they come.</summary>
        public static IEnumerable<ConversationData> Calls2()
        {
            yield return CourierCall();
            yield return BankAboutCard();
            yield return LoanScamAgain();
            yield return LoanRealAgain();
            foreach (bool app in new[] { false, true })
                foreach (bool read in new[] { false, true })
                    yield return ChaCall(app, read);
            yield return SiwooMissesMom();
            yield return HospitalMissesMom();
            foreach (var call in SearchCalls())
                yield return call;
            yield return SiwooSomewhere();
        }

        static ConvLine Me(string en, string ko) => new ConvLine { speaker = Speaker.Player, text = L(en, ko), pauseAfter = 0.8f };

        static ConvLine Happens(string en, string ko, string act = null, float pause = 1f) =>
            new ConvLine { speaker = Speaker.System, text = L(en, ko), act = act, pauseAfter = pause };

        /// <summary>The line in somebody else's voice: the call was passed on.</summary>
        static ConvLine By(string voice, ConvLine line)
        {
            line.voice = V(voice);
            return line;
        }

        /// <summary>A little tune while the line is passed on. The ring has only this one.</summary>
        static ConvLine Tune(string en, string ko) => Happens(en, ko, "holdtune", 4.3f);

        static ConvQuestion To(string node, ReplyTone tone, string label, string say) =>
            new ConvQuestion { label = label, playerLine = say, nextNode = node, tone = tone };

        static ConvQuestion Remembered(ConvQuestion q)
        {
            q.remembers = true;
            return q;
        }

        static ConvNode Node(string id, string prompt, List<ConvLine> lines, params ConvQuestion[] replies) =>
            new ConvNode { id = id, lines = lines, holds = true, prompt = prompt, replies = new List<ConvQuestion>(replies) };

        /// <summary>A call that asks at the end of each of its nodes.</summary>
        static ConversationData Branching(string id, string name, string number, string voice, params ConvNode[] nodes)
        {
            var c = Call(id, name, number, "pt_unknown", V(voice), nodes[0].prompt, null);
            c.nodes.Clear();
            c.nodes.AddRange(nodes);
            return c;
        }

        /// <summary>07:50: a card he never applied for, and somebody kind who can connect him.</summary>
        public static ConversationData CourierCall()
        {
            var c = Branching("courier", Unknown, Courier, "courier",
                Node("start", L("What do you tell the courier?", "기사에게 뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("Hello, is this Mr. Han Doyun? I've got your new Nuri Card to deliver.", "여보세요, 한도윤 님이시죠? 새로 발급된 누리카드 배송 왔습니다."),
                    Says("Can someone sign for it this morning? I hear you're all at the hospital later.", "오전에 받으실 분 계세요? 이따가는 다들 병원 가신다면서요."),
                    Me("I never applied for a card.", "저는 카드 신청한 적 없는데요."),
                    Says("You didn't apply for one? Huh. It was issued yesterday, in your name. The limit's ten million won.", "신청하신 적이 없다고요? 어, 어제 고객님 명의로 발급된 건데요. 한도가 천만 원이에요."),
                    Says("Honestly, I get this a lot lately. Someone's using your name. The card company can stop it before they spend it.", "요즘 이런 일 진짜 많아요. 누가 고객님 명의를 쓰는 거예요. 쓰기 전에 카드사에서 막아 줄 수 있어요."),
                    Says("I can put you through to their fraud desk. It's quicker than looking up the number.", "제가 카드사 사고 접수로 바로 돌려 드릴게요. 번호 찾으시는 것보다 빨라요."),
                },
                To("fraud", ReplyTone.Go, L("\"Put me through.\"", "\"돌려 주세요.\""), L("Yes, please. Put me through.", "네, 돌려 주세요.")),
                Option("myself", ReplyTone.Refuse, L("\"I'll call my bank myself.\"", "\"제가 은행에 직접 전화할게요.\""), L("I'll call my bank myself.", "제가 은행에 직접 전화할게요."))),
                Node("fraud", L("Install Nuri Card Care?", "누리카드 케어를 설치할까요?"), new List<ConvLine>
                {
                    Tune("The courier puts you through. A little tune plays.", "기사가 전화를 돌려 준다. 짧은 대기음이 흐른다."),
                    By("fraud desk", Says("Nuri Card fraud desk. I see the card. It was used at 07:31, to open an account in your name.", "누리카드 사고접수센터입니다. 카드 확인됩니다. 7시 31분에 고객님 명의로 계좌를 개설하는 데 쓰였네요.",
                                          "Nuri Card fraud desk. I see the card. It was used at seven thirty-one, to open an account in your name.", "누리카드 사고접수센터입니다. 카드 확인됩니다. 일곱 시 삼십일 분에 고객님 명의로 계좌를 개설하는 데 쓰였네요.")),
                    By("fraud desk", Says("I'm blocking it now. Your phone may have been copied too. Please install Nuri Card Care from the link I've just sent.", "지금 정지하겠습니다. 휴대폰도 복제됐을 수 있어요. 방금 보내 드린 링크에서 '누리카드 케어'를 설치해 주세요.")),
                    By("fraud desk", Says("It will ask to manage your calls. Press Allow. That's how it keeps the criminals out.", "전화 관리 권한을 물어보면 '허용'을 누르세요. 그래야 범인들의 전화를 막을 수 있습니다.")),
                },
                Option("install", ReplyTone.Go, L("Install Nuri Card Care", "누리카드 케어를 설치한다"), L("Okay. It's installing now.", "네, 지금 설치하고 있어요.")),
                Option("noapp", ReplyTone.Refuse, L("\"I don't install apps from links.\"", "\"링크로 온 앱은 설치 안 합니다.\""), L("I don't install apps from links.", "링크로 온 앱은 설치 안 합니다."))));
            c.isScam = true;
            c.endings.Add(Ending("myself", Says("Sure, sir. Just be quick. Once it's been used, it's yours.", "네, 그러세요. 서두르시고요. 한 번이라도 쓰이면 고객님 책임이거든요.")));
            c.endings.Add(Ending("install", By("fraud desk", Says("Thank you. You're protected now. An investigator may call you today. Please stay available.", "감사합니다. 이제 안전하십니다. 오늘 중으로 수사관이 연락드릴 수 있으니 전화를 꼭 받아 주세요."))));
            c.endings.Add(Ending("noapp", By("fraud desk", Says("I understand, sir. Then the investigator will have to call you.", "알겠습니다, 고객님. 그럼 수사관이 직접 연락드릴 겁니다."))));
            return c;
        }

        /// <summary>He asks the bank himself.</summary>
        public static ConversationData BankAboutCard() =>
            Call("bank_card", BankName, Bank, "av_st_bank", V("bank agent"), null, new List<ConvLine>
            {
                Says("Nuri Bank. There's no new card in your name, Mr. Han. Nobody has applied for one.", "누리은행입니다. 한도윤 고객님 명의로 새로 발급된 카드는 없습니다. 신청 내역도 없고요."),
                Says("If a courier offers to connect you, hang up. We hear it every day now.", "배달 기사가 연결해 주겠다고 하면 그냥 끊으세요. 요즘 매일 들어오는 신고예요."),
            });

        /// <summary>12:30, the same scammer: this time he has their account number ready.</summary>
        public static ConversationData LoanScamAgain()
        {
            var c = Branching("loan_scam", Unknown, LoanScam, "loan adviser",
                Node("start", L("What do you say?", "뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("Hello, is this Mr. Han Doyun? This is Park Jiho, a loan adviser at Nuri Bank.", "여보세요, 한도윤 고객님이시죠? 누리은행 대출상담사 박지호입니다."),
                },
                Remembered(Option("read", ReplyTone.Go, L("\"Choi Minseok. Hanbit Bank, 302-118-445920.\"", "\"최민석. 한빛은행 302-118-445920.\""), L("Choi Minseok. Hanbit Bank, 302-118-445920. Opened two weeks ago.", "최민석. 한빛은행 302-118-445920. 2주 전에 만든 계좌."))),
                Option("cut", ReplyTone.Refuse, L("Hang up", "끊는다"), null)));
            c.isScam = true;
            c.endings.Add(Ending("read", Says("...Who is this? Hey. Hey, he's got the account.", "…누구세요? 야. 야, 얘 계좌 알고 있어.")));
            c.endings.Add(Ending("cut"));
            return c;
        }

        /// <summary>12:30, the real bank again: he knows what to bring.</summary>
        public static ConversationData LoanRealAgain()
        {
            var c = Branching("loan_real", BankName, Bank, "bank adviser",
                Node("start", L("What do you say?", "뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("Hello, is this Mr. Han Doyun? This is Park Jiho, a loan adviser at Nuri Bank's Guro branch.", "여보세요, 한도윤 고객님이시죠? 누리은행 구로지점 대출상담사 박지호입니다."),
                },
                Remembered(Option("ready", ReplyTone.Go, L("\"Monday at ten. ID and salary statement.\"", "\"월요일 10시. 신분증이랑 급여명세서.\""), L("Monday at ten. I'll bring my ID and my salary statement.", "월요일 10시요. 신분증이랑 급여명세서 가져갈게요."))),
                Option("cut", ReplyTone.Refuse, L("Hang up", "끊는다"), null)));
            c.caller.portrait = "av_st_bank";
            c.endings.Add(Ending("ready", Says("...That's right, sir. You're very well prepared.", "…네, 맞습니다. 준비를 정말 잘하셨네요.")));
            c.endings.Add(Ending("cut"));
            return c;
        }

        /// <summary>12:41: Prosecutor Cha offers to show him who has been selling his life.</summary>
        /// <param name="app">Nuri Card Care is on the phone: official numbers reach the ring, and it says who calls.</param>
        /// <param name="readAccount">Ten minutes ago he read a scammer his own account number.</param>
        public static ConversationData ChaCall(bool app, bool readAccount)
        {
            string ask = L("Do you go?", "갈까요?");
            var go = Option("go", ReplyTone.Go, L("\"I want to see that file. Where do I go?\"", "\"그 파일 보고 싶습니다. 어디로 가면 되죠?\""), L("I want to see that file. Where do I go?", "그 파일 보고 싶습니다. 어디로 가면 되죠?"));
            var no = Option("refuse", ReplyTone.Refuse, L("\"I'm hanging up.\"", "\"끊겠습니다.\""), L("I'm hanging up.", "끊겠습니다."));
            var wall = new ConvQuestion
            {
                label = L("Use the phone on the break room wall", "휴게실 벽 전화를 쓴다"),
                answer = new List<ConvLine>
                {
                    Happens("You leave him waiting and call the public number from the phone on the wall.", "상대를 기다리게 하고, 벽에 걸린 전화로 대표번호에 전화한다."),
                    By("prosecution service", Says("Public Prosecution Service. The Prosecutors' Office closed in October, sir, and prosecutors don't investigate people any more. Please hang up on whoever that is.",
                                                   "공소청입니다. 검찰청은 10월에 없어졌고, 이제 검사가 직접 수사하는 일도 없습니다. 누구든 그 전화는 바로 끊으세요.")),
                    Happens("The other phone is still lying on the table. He is still waiting.", "식탁 위의 전화는 아직 켜져 있다. 그는 아직 기다린다."),
                },
            };
            var check = app
                ? new List<ConvLine>
                {
                    Says("You don't. Call the office's main number and ask for me. I'll wait.", "믿지 마십시오. 검찰청 대표번호로 전화해서 저를 찾으세요. 기다리겠습니다."),
                    Happens("You put him on hold and call the number.", "그를 기다리게 하고 그 번호로 전화한다."),
                    Tune("A little tune plays. You have heard it before: this morning, on the bus.", "짧은 대기음이 흐른다. 들어 본 소리다. 오늘 아침, 버스에서."),
                    By("fraud desk", Says("District Prosecutors' Office. Prosecutor Cha? One moment, please.", "지방검찰청입니다. 차 검사님이요? 잠시만 기다려 주세요.")),
                    Says("Satisfied, Mr. Han?", "확인되셨습니까, 한도윤 씨?"),
                }
                : new List<ConvLine> { Says("Look me up later. Right now there are people listening on your line.", "나중에 찾아보십시오. 지금은 한도윤 씨 전화를 듣는 사람들이 있습니다.") };
            var c = Branching("cha", app ? L("Prosecutors' Office", "검찰청") : Unknown, app ? ChaMasked : Cha, "cha",
                Node("start", ask, new List<ConvLine>
                {
                    Says("Mr. Han Doyun? I'm Prosecutor Cha Seunghyun, District Prosecutors' Office. Are you alone? Good. Please don't say my name out loud.", "한도윤 씨 되십니까? 지방검찰청 차승현 검사입니다. 혼자 계십니까? 좋습니다. 제 이름은 소리 내어 말하지 마십시오."),
                    Says("At 07:31 an account was opened in your name. At 11:12 it received three million won from Ms. Lee Oksoon. She's seventy-one. It was all she had.", "오늘 7시 31분에 한도윤 씨 명의로 계좌가 개설됐습니다. 11시 12분에 이옥순 씨가 그 계좌로 300만 원을 보냈습니다. 일흔한 살이시고, 그게 전 재산이었습니다.",
                         "At seven thirty-one an account was opened in your name. At eleven twelve it received three million won from Ms. Lee Oksoon. She's seventy-one. It was all she had.", "오늘 일곱 시 삼십일 분에 한도윤 씨 명의로 계좌가 개설됐습니다. 열한 시 십이 분에 이옥순 씨가 그 계좌로 삼백만 원을 보냈습니다. 일흔한 살이시고, 그게 전 재산이었습니다."),
                    readAccount
                        ? Says("Ten minutes ago you read an account number to a stranger. Hanbit Bank, ending in 920. We've been after that account for a month. How did you know it, Mr. Han?", "10분 전에 모르는 사람에게 계좌번호를 불러 주셨죠. 한빛은행, 끝자리 920. 저희가 한 달째 쫓는 계좌입니다. 그 번호를 어떻게 아셨습니까?",
                               "Ten minutes ago you read an account number to a stranger. Hanbit Bank, ending in nine two zero. We've been after that account for a month. How did you know it, Mr. Han?", "십 분 전에 모르는 사람에게 계좌번호를 불러 주셨죠. 한빛은행, 끝자리 구이공. 저희가 한 달째 쫓는 계좌입니다. 그 번호를 어떻게 아셨습니까?")
                        : Says("You'll tell me you know nothing about it. Everybody does. The difference is that I believe you.", "모르는 일이라고 하시겠죠. 다들 그럽니다. 다른 점은, 저는 한도윤 씨를 믿는다는 겁니다."),
                    Says("Someone close to you has been selling your life. Your father's debt, your shifts, your mother's heart. We have the name. Tonight I can show you the file.", "가까운 사람이 한도윤 씨의 사정을 팔아 왔습니다. 아버님 빚, 근무 시간, 어머님 심장까지. 이름을 확보했습니다. 오늘 밤 그 파일을 보여 드릴 수 있습니다."),
                    Says("Until we make the arrest, you're under protection. Go to a motel, by yourself, and tell no one. If you warn them, they run, and you're the one left holding three million won.", "체포할 때까지 한도윤 씨는 보호 대상입니다. 혼자 모텔로 가시고, 아무에게도 말하지 마십시오. 알려지면 그 사람은 도망가고, 300만 원은 한도윤 씨 책임으로 남습니다."),
                },
                To("check", ReplyTone.Plain, L("\"How do I know you're a prosecutor?\"", "\"검사라는 걸 어떻게 믿죠?\""), L("How do I know you're a prosecutor?", "검사라는 걸 어떻게 믿죠?")), go, no),
                Node("check", ask, check, wall, go, no));
            c.isScam = true;
            c.endings.Add(Ending("go", Says("Roma Motel, by the tracks. Room 304. Buy a charger on the way, Mr. Han. You'll stay on the line.", "철길 옆 로마모텔, 304호입니다. 가는 길에 충전기를 하나 사십시오. 전화는 끊지 마시고요.",
                                            "Roma Motel, by the tracks. Room three oh four. Buy a charger on the way, Mr. Han. You'll stay on the line.", "철길 옆 로마모텔, 삼백사 호입니다. 가는 길에 충전기를 하나 사십시오. 전화는 끊지 마시고요.")));
            c.endings.Add(Ending("refuse", Says("Then I'll call someone who listens.", "그럼 말을 들어 줄 사람에게 전화하죠.")));
            return c;
        }

        /// <summary>16:50, when Mom went to the hospital with Siwoo.</summary>
        public static ConversationData SiwooMissesMom() =>
            Call("siwoo_mom", Name("siwoo"), Siwoo, "pt_st_siwoo", V("siwoo"), null, new List<ConvLine>
            {
                Says("Hyung, is Mom with you? She went to the bathroom at the hospital and never came back.", "형, 엄마 형이랑 있어? 병원에서 화장실 간다고 하고 안 왔어."),
                Says("Her phone's been busy for an hour. And I've got her pills in my bag.", "한 시간째 통화 중이야. 엄마 약은 내 가방에 있는데."),
            });

        /// <summary>16:50, when she went alone.</summary>
        public static ConversationData HospitalMissesMom() =>
            Call("hospital_mom", Unknown, Hospital, "pt_unknown", V("hospital"), null, new List<ConvLine>
            {
                Says("Saebom Hospital, heart clinic. Ms. Yoon didn't come at three. Shall I book another day?", "새봄병원 심장내과입니다. 윤미경 님이 3시 예약에 안 오셨어요. 다른 날로 잡아 드릴까요?",
                     null, "새봄병원 심장내과입니다. 윤미경 님이 세 시 예약에 안 오셨어요. 다른 날로 잡아 드릴까요?"),
            });

        /// <summary>23:52. His jacket is still on the bench.</summary>
        public static ConversationData SiwooSomewhere() =>
            Call("siwoo_voice", Name("siwoo"), Siwoo, "pt_st_siwoo", V("siwoo"), null, new List<ConvLine>
            {
                Says("Hyung? Hyung, it's me. I don't know where this is. Hyung, please...", "형? 형, 나야. 여기 어딘지 모르겠어. 형, 제발…"),
            });

        // ---------------------------------------------------------------- the search for Mom

        /// <summary>Somebody who can be called from the night bus.</summary>
        public class SearchContact
        {
            public string key;
            public Contact contact;
            /// <summary>What came of it, for the sheet's list, after the name.</summary>
            public string outcome;
            public ConversationData call;
        }

        static SearchContact S(string key, string name, string number, string portrait, string voice, string outcome, params ConvLine[] lines)
        {
            var call = Call("search_" + key, name, number, portrait, V(voice), null, new List<ConvLine>(lines));
            call.caller.recorded = voice == "network message";
            return new SearchContact { key = key, outcome = outcome, call = call, contact = new Contact { name = name, number = number, portrait = portrait } };
        }

        public static SearchContact SearchFor(string key) => key switch
        {
            "mom" => S(key, Name("mom"), Mom, "pt_st_mom", "network message", L("busy. He is keeping her on the line.", "통화 중. 그 남자가 전화를 못 끊게 하고 있다."),
                Says("The number you are calling is busy.", "통화 중이어서 연결할 수 없습니다.")),
            "siwoo" => S(key, Name("siwoo"), Siwoo, "pt_st_siwoo", "siwoo", L("near Daerim Station. Three motels there.", "대림역 근처. 모텔이 세 곳."),
                Says("I put a family finder on her phone! Wait. It only shows the block, near Daerim Station. There are three motels on it.", "엄마 폰에 가족 찾기 깔아 놨어! 잠깐만. 대림역 근처까지만 나와. 그 블록에 모텔이 세 개야.")),
            "police" => S(key, PoliceName, Police, "av_st_police", "police 112", L("tracing her phone. About an hour.", "위치 추적 중. 한 시간쯤 걸린다."),
                Says("Police. We can trace her phone, but it takes about an hour. Stay reachable.", "경찰입니다. 휴대폰 위치 추적이 가능하지만 한 시간쯤 걸립니다. 전화 꼭 받으세요.")),
            // The app on his phone: 112 is the ring, after a little tune.
            "police_app" => S(key, PoliceName, Police, "av_st_police", "fraud desk", L("\"She's in Bucheon.\"", "\"부천에 계십니다.\""),
                Tune("A little tune plays.", "짧은 대기음이 흐른다."),
                Says("Police. We've found her, sir. She's in Bucheon. Please go there right away.", "경찰입니다. 어머님을 찾았습니다. 부천에 계십니다. 지금 바로 가 보십시오.")),
            "arin" => S(key, Name("arin"), Arin, "pt_st_arin", "arin", L("told. She is running there.", "사실을 알렸다. 뛰어가는 중."),
                Says("I'm closer than you are. Which one? No, I'll run past all three.", "내가 더 가까워. 어느 모텔? 아니다, 세 군데 다 뛰어가 볼게.")),
            "haneul" => S(key, L("Haneul Motel", "하늘모텔"), Haneul, "pt_unknown", "haneul motel", L("no lady like that.", "그런 손님 없음."),
                Says("Haneul Motel. No, no lady like that. We're all market people here.", "하늘모텔이에요. 그런 분 안 계신데. 여긴 다 시장 사람들이에요.")),
            "prince" => S(key, L("Prince Motel", "프린스모텔"), Prince, "pt_unknown", "prince motel", L("won't say.", "말해 주지 않는다."),
                Says("Prince Motel. We don't talk about our guests.", "프린스모텔입니다. 손님 얘기는 안 합니다.")),
            "roma" => S(key, L("Roma Motel", "로마모텔"), Roma, "pt_st_innkeeper", "inn", L("room 304!", "304호!"),
                Says("Roma Motel. A lady in her fifties? So polite. She asked me not to tell anyone. ...304, dear. Hurry.", "로마모텔이에요. 오십 대 아주머니? 참 점잖으시던데. 아무한테도 말하지 말랬는데. …304호예요. 얼른 와요.",
                     "Roma Motel. A lady in her fifties? So polite. She asked me not to tell anyone. ...Three oh four, dear. Hurry.", "로마모텔이에요. 오십 대 아주머니? 참 점잖으시던데. 아무한테도 말하지 말랬는데. …삼백사 호예요. 얼른 와요.")),
            _ => null,
        };

        static IEnumerable<ConversationData> SearchCalls()
        {
            foreach (string key in new[] { "mom", "siwoo", "police", "police_app", "arin", "haneul", "prince", "roma" })
                yield return SearchFor(key).call;
        }

        /// <summary>A place to get off the bus for.</summary>
        public class SearchPlace
        {
            public string key, name, where;
            /// <summary>Minutes to get there and look: from the bus, and from one of the others.</summary>
            public int first, later;
        }

        public static SearchPlace PlaceFor(string key) => key switch
        {
            "haneul" => new SearchPlace { key = key, name = L("Haneul Motel", "하늘모텔"), where = L("behind the market", "시장 뒤"), first = 40, later = 15 },
            "prince" => new SearchPlace { key = key, name = L("Prince Motel", "프린스모텔"), where = L("on the main road", "큰길가"), first = 40, later = 15 },
            "roma" => new SearchPlace { key = key, name = L("Roma Motel", "로마모텔"), where = L("by the railway", "철길 옆"), first = 30, later = 10 },
            "bucheon" => new SearchPlace { key = key, name = L("Bucheon", "부천"), where = L("where the police said", "경찰이 말한 곳"), first = 60, later = 60 },
            _ => null,
        };
    }
}
