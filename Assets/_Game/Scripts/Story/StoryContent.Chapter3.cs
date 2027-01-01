using System.Collections.Generic;
using DontCallMe.Data;

namespace DontCallMe.Story
{
    /// <summary>Chapter 3, "Hyung, it's me": its people, numbers and calls. The chapter itself is StoryDirector.Chapter3.cs.</summary>
    public static partial class StoryContent
    {
        public const string School = "02-6733-1187", WorkPhone = "02-3471-0190";
        /// <summary>What is on his account at two: they ask for all of it.</summary>
        public const long Ransom = StartBalance + Salary;

        /// <summary>Who speaks in chapter 3's rooms: face to face, or in the phone at his ear.</summary>
        public static readonly string[] RoomVoices3 =
        {
            "mom", "momphone", "teacher", "falseschool", "taemin", "doyun", "seo", "siwoophone", "siwoo", "clone", "lee", "arin", "deskpolice", "ryu",
        };

        /// <param name="car">He goes in Ms. Seo's car, by bus, or (null) nobody knows yet.</param>
        public static (string time, string label)[] Beats3(bool? car) => new[]
        {
            ("12:30", L("Break room", "휴게실")),
            ("14:00", L("A call", "전화")),
            car == null ? ("", "") : car.Value ? ("14:50", L("Ms. Seo's car", "서 상담사의 차")) : ("14:50", L("Bus", "버스")),
            car == null ? ("", "") : ("15:20", L("Siwoo", "시우")),
            car == null ? ("", "") : (car.Value ? "15:45" : "16:05", L("The station", "영등포역")),
            ("22:50", L("Home", "집")),
        };

        static string Name3(string who) => who switch
        {
            "momphone" => L("Mom", "엄마"),
            "teacher" or "falseschool" => L("Hanul High School", "한울고"),
            "siwoophone" => L("Siwoo", "시우"),
            "clone" => L("Your own voice", "내 목소리"),
            "lee" => L("The old lady", "할머니"),
            "ryu" => L("Detective Ryu", "류 형사"),
            _ => Name4(who),
        };

        static string Portrait3(string who) => who switch
        {
            "momphone" => "pt_st_mom",
            "teacher" or "falseschool" => "av_st_school",
            "siwoophone" => "pt_st_siwoo",
            "clone" => "pt_unknown",
            "lee" => "pt_st_lee",
            "ryu" => "pt_st_ryu",
            _ => Portrait4(who),
        };

        static IEnumerable<(string number, string owner, string note, bool official, string[] reports)> Numbers3()
        {
            yield return (School, L("Hanul High School", "한울고등학교"), L("Second-year office", "2학년 교무실"), true, new string[0]);
            yield return (WorkPhone, L("Unregistered", "미등록"), L("Internet phone, registered last week", "인터넷전화, 지난주 개통"), false, new string[0]);
        }

        // ---------------------------------------------------------------- what only the family knows

        /// <summary>The question he and his mother agree on at noon: "dad", "school" or "debt". Only the first is written nowhere.</summary>
        public static string FamilyQuestion(string which) => which switch
        {
            "dad" => L("What did Dad bring home on payday?", "아빠가 월급날 뭐 사 왔어?"),
            "school" => L("Which school do you go to?", "너 어느 학교 다녀?"),
            _ => L("How much did Dad leave us to pay?", "아빠가 남긴 빚이 얼마야?"),
        };

        // ---------------------------------------------------------------- the calls

        public static IEnumerable<ConversationData> Calls3()
        {
            foreach (bool app in new[] { false, true })
                yield return ChaAtNoon(app, true);
            foreach (string which in new[] { "dad", "school", "debt" })
                foreach (bool known in new[] { false, true })
                    yield return VoiceOfSiwoo(which, known);
            yield return FaceOfSiwoo();
            foreach (bool app in new[] { false, true })
                foreach (var contact in RansomRecovery(0, app).contacts)
                    yield return contact.call;
            yield return SeoOffers();
            yield return ArinLooks();
            yield return PoliceLook(false);
            yield return PoliceLook(true);
            yield return SiwooAsks();
        }

        /// <summary>12:41 again. This time he knows more about the prosecutor than the prosecutor does about him.</summary>
        /// <param name="went">Last time he went to the motel, and heard about the charger on the way.</param>
        public static ConversationData ChaAtNoon(bool app, bool went)
        {
            var c = Branching("cha_again", app ? L("Prosecutors' Office", "검찰청") : Unknown, app ? ChaMasked : Cha, "cha",
                Node("start", L("What do you say?", "뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("Mr. Han Doyun? I'm Prosecutor Cha Seunghyun, District Prosecutors' Office. Are you alone? Good. Please don't say my name out loud.", "한도윤 씨 되십니까? 지방검찰청 차승현 검사입니다. 혼자 계십니까? 좋습니다. 제 이름은 소리 내어 말하지 마십시오."),
                },
                Remembered(went
                    ? Option("named", ReplyTone.Go, L("\"Cha Seunghyun. Room 304. Buy a charger on the way.\"", "\"차승현. 304호. 가는 길에 충전기 하나 사고.\""), L("Cha Seunghyun. Roma Motel, room 304. Buy a charger on the way.", "차승현. 로마모텔 304호. 가는 길에 충전기 하나 사고."))
                    : Option("named", ReplyTone.Go, L("\"The Roma Motel, room 304. Is that where I'm going?\"", "\"로마모텔 304호. 이번엔 저더러 거기로 가라는 거죠?\""), L("The Roma Motel, room 304. Is that where I'm going?", "로마모텔 304호. 이번엔 저더러 거기로 가라는 거죠?"))),
                Option("refuse", ReplyTone.Refuse, L("\"I'm hanging up.\"", "\"끊겠습니다.\""), L("I'm hanging up.", "끊겠습니다."))));
            c.isScam = true;
            c.endings.Add(Ending("named", Says("...Who have you been talking to, Mr. Han?", "…누구한테 들었습니까, 한도윤 씨?")));
            c.endings.Add(Ending("refuse", Says("Then I'll call someone who listens.", "그럼 말을 들어 줄 사람에게 전화하죠.")));
            return c;
        }

        /// <summary>The same sentence each time, to the breath: it is one recording.</summary>
        static ConvLine Please(string act = null)
        {
            var line = By("siwoo", Says("Hyung, please. Just pay them.", "형, 제발. 그냥 돈 보내 줘."));
            line.act = act;
            return line;
        }

        static ConvQuestion Asks(string label, string say, params ConvLine[] answer) =>
            new ConvQuestion { label = label, playerLine = say, answer = new List<ConvLine>(answer) };

        static ConvQuestion PayUp() =>
            Option("pay", ReplyTone.Go, L("Pay ₩2,640,000", "264만 원을 보낸다"), L("I'm sending it. Don't touch him.", "지금 보낼게요. 동생은 건드리지 마세요."));

        static ConvQuestion CutOff() => Option("cut", ReplyTone.Refuse, L("Hang up", "끊는다"), null);

        /// <summary>14:00. It is Siwoo's name on the phone, and Siwoo's voice.</summary>
        /// <param name="which">The family's question.</param>
        /// <param name="known">The answer has got out, or was never a secret.</param>
        public static ConversationData VoiceOfSiwoo(string which, bool known)
        {
            string question = FamilyQuestion(which);
            var answer = !known ? Says("I can't think, hyung. They're looking at me.", "생각이 안 나, 형. 나 쳐다보고 있어.") : which switch
            {
                "dad" => Says("Tangerines.", "귤."),
                "school" => Says("Hanul High.", "한울고."),
                _ => Says("Thirty-eight million.", "3,800만 원.", null, "삼천팔백만 원."),
            };
            string say = L("What do you say?", "뭐라고 할까요?");
            var account = Happens("A message comes in: Seoul Savings 910-402-118833, KIM JUNHO.", "메시지가 온다. 서울저축은행 910-402-118833, 김준호.");
            account.facts.Add(new Fact(FactKind.Account, SafeAccount));
            var c = Branching("voice", Name("siwoo"), Siwoo, "handler",
                Node("start", say, new List<ConvLine>
                {
                    By("siwoo", Says("Hyung? Hyung, it's me. I don't know where this is. Hyung, please...", "형? 형, 나야. 여기 어딘지 모르겠어. 형, 제발…")),
                    Says("Your brother's fine, Mr. Han. He'd like to go home. Two million six hundred and forty thousand won. I know it's there.", "동생은 멀쩡합니다, 한도윤 씨. 집에 가고 싶어 하네요. 264만 원. 통장에 있는 거 압니다.",
                         null, "동생은 멀쩡합니다, 한도윤 씨. 집에 가고 싶어 하네요. 이백육십사만 원. 통장에 있는 거 압니다."),
                    Says("You have forty minutes. Not a word to the police, or to your mother.", "40분 드리죠. 경찰한테도 어머니한테도 말하지 마세요.", null, "사십 분 드리죠. 경찰한테도 어머니한테도 말하지 마세요."),
                    account,
                },
                To("boy", ReplyTone.Plain, L("\"Let me talk to my brother.\"", "\"동생 바꿔 주세요.\""), L("Let me talk to my brother.", "동생 바꿔 주세요.")), PayUp(), CutOff()),
                Node("boy", L("Ask him something, or answer the man.", "뭔가 물어보거나, 남자에게 대답하세요."), new List<ConvLine> { Please() },
                    Asks(L("\"How much is the school trip?\"", "\"수학여행비 얼마야?\""), L("How much is the school trip, Siwoo?", "시우야, 수학여행비 얼마야?"),
                         By("siwoo", Says("Eighty thousand won.", "8만 원.", null, "팔만 원.")), Please()),
                    Asks($"\"{question}\"", question, By("siwoo", answer), Please()),
                    Option("see", ReplyTone.Plain, L("\"I want to see him.\"", "\"얼굴 보여 주세요.\""), L("I want to see him.", "얼굴 보여 주세요.")), PayUp(), CutOff()));
            c.caller.portrait = "pt_st_siwoo";
            c.isScam = true;
            c.endings.Add(Ending("see", Says("You want to see him? Then pick up.", "얼굴을 보고 싶다고요? 그럼 받으세요.")));
            c.endings.Add(Ending("pay", Says("Good. Stay where you are.", "좋습니다. 거기 그대로 계세요.")));
            c.endings.Add(Ending("cut"));
            return c;
        }

        /// <summary>14:06, on video: his profile picture, made to talk.</summary>
        public static ConversationData FaceOfSiwoo()
        {
            ConvLine Line() => By("handler", Says("It's a bad connection. The money, Mr. Han.", "연결이 안 좋아서 그래요. 돈이나 보내세요."));
            var c = Branching("face", Name("siwoo"), Siwoo, "siwoo",
                Node("start", L("What do you say to him?", "뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("Can you see me, hyung? I'm okay.", "형, 나 보여? 나 괜찮아."),
                },
                To("waved", ReplyTone.Plain, L("\"Wave your hand in front of your face.\"", "\"얼굴 앞에서 손 흔들어 봐.\""), L("Siwoo, wave your hand in front of your face.", "시우야, 얼굴 앞에서 손 흔들어 봐.")), PayUp(), CutOff()),
                Node("waved", L("What is wrong with this picture?", "이 화면, 뭐가 이상한가요?"), new List<ConvLine> { Please("wave") },
                    Asks(L("\"You're not blinking.\"", "\"너 눈을 안 깜빡이잖아.\""), L("You're not blinking.", "너 눈을 안 깜빡이잖아."), Line()),
                    Option("hand", ReplyTone.Plain, L("\"Your hand went behind your face.\"", "\"손이 얼굴 뒤로 지나갔어.\""), L("Your hand went behind your face.", "손이 얼굴 뒤로 지나갔어.")),
                    Asks(L("\"Your lips aren't moving.\"", "\"너 입이 안 움직이잖아.\""), L("Your lips aren't moving.", "너 입이 안 움직이잖아."), Line()), PayUp(), CutOff()));
            c.caller.portrait = "pt_st_siwoo";
            c.isScam = true;
            c.video = new VideoCall { face = "vc_siwoo", faked = true };
            c.endings.Add(Ending("hand", By("handler", Says("...Clever. Then find him yourself.", "…똑똑하네. 그럼 직접 찾아봐.", "Clever. Then find him yourself."))));
            c.endings.Add(Ending("pay", By("handler", Says("Good. Stay where you are.", "좋습니다. 거기 그대로 계세요."))));
            c.endings.Add(Ending("cut"));
            return c;
        }

        /// <summary>He has paid them. With the app on his phone, whoever he calls for help is the ring.</summary>
        public static RecoveryDef RansomRecovery(long sent, bool app)
        {
            var r = MoneyRecovery(sent);
            r.id = "ransom";
            if (!app)
                return r;
            for (int i = 0; i < r.contacts.Count; i++)
            {
                var c = r.contacts[i];
                if (c.effect == RecoveryEffect.Stop)
                    r.contacts[i] = R(c.key + "_app", c.contact.name, c.contact.number, c.contact.portrait, RecoveryEffect.None, L("\"It's been stopped.\" But the money keeps going.", "\"막았습니다.\" 그런데 돈은 계속 나간다."), "fraud desk",
                        Tune("A little tune plays.", "짧은 대기음이 흐른다."),
                        Says("It's been stopped, sir. You can relax now.", "막았습니다, 고객님. 이제 안심하세요."));
            }
            r.contacts.Insert(0, R("wall", L("Nuri Bank, from the wall phone", "누리은행 (벽 전화로)"), Bank, "av_st_bank", RecoveryEffect.Stop, L("payment stop requested, from a phone they can't hear.", "지급정지 요청. 그들이 못 듣는 전화로."), "bank agent",
                Says("Nuri Bank fraud desk. I'm requesting a payment stop on the account you sent to, now.", "누리은행 사고신고센터입니다. 송금하신 계좌에 지금 바로 지급정지 요청하겠습니다.")));
            return r;
        }

        /// <summary>14:44. She is very near.</summary>
        public static ConversationData SeoOffers()
        {
            var c = Branching("seo", Name("seo"), Seo, "seo",
                Node("start", L("How do you get there?", "어떻게 갈까요?"), new List<ConvLine>
                {
                    Says("Mr. Han? Your mother just rang me. Siwoo's missing?", "한도윤 님? 방금 어머님 전화 받았어요. 시우가 없어졌다면서요?"),
                    Says("I'm two streets from your plant. Come down, I'll drive you.", "저 지금 공장에서 두 블록 거리예요. 내려오세요, 태워 드릴게요."),
                    Says("And please, don't tell anybody else yet. Police everywhere, and he could get hurt.", "그리고 다른 사람한테는 아직 말하지 마세요. 경찰이 깔리면 시우가 다칠 수도 있어요."),
                },
                Option("car", ReplyTone.Go, L("\"Thank you. I'm coming down.\"", "\"감사합니다. 내려갈게요.\""), L("Thank you. I'm coming down.", "감사합니다. 내려갈게요.")),
                Option("bus", ReplyTone.Refuse, L("\"I'll take the bus.\"", "\"버스 타고 갈게요.\""), L("Thank you, but I'll take the bus.", "감사하지만, 버스 타고 갈게요."))));
            c.caller.portrait = "pt_st_seo";
            c.endings.Add(Ending("car"));
            c.endings.Add(Ending("bus", Says("The bus? ...All right. Ring me when you have him.", "버스요? …알겠어요. 찾으면 전화 주세요.")));
            return c;
        }

        public static ConversationData ArinLooks() =>
            Call("arin_looks", Name("arin"), Arin, "pt_st_arin", V("arin"), null, new List<ConvLine>
            {
                Says("Siwoo? At Yeongdeungpo? I'm twenty minutes away. I'll start with the lockers. On the news it's always the lockers.", "시우가? 영등포역? 나 20분이면 가. 물품보관함부터 볼게. 뉴스에서 맨날 거기더라.",
                     null, "시우가? 영등포역? 나 이십 분이면 가. 물품보관함부터 볼게. 뉴스에서 맨날 거기더라."),
            });

        /// <summary>112, for the first time today.</summary>
        /// <param name="app">Nuri Card Care is on the phone he calls with.</param>
        public static ConversationData PoliceLook(bool app) => app
            ? Call("police_app", PoliceName, Police, "av_st_police", V("fraud desk"), null, new List<ConvLine>
            {
                Tune("A little tune plays.", "짧은 대기음이 흐른다."),
                Says("Police. We've found him, sir. He's on his way home. Please go home and wait.", "경찰입니다. 동생분 찾았습니다. 집으로 가고 있으니 댁에서 기다리세요."),
            })
            : Call("police", PoliceName, Police, "av_st_police", V("police 112"), null, new List<ConvLine>
            {
                Says("Police. He left school after a phone call? Send us his picture. The railway police will watch the station.", "경찰입니다. 전화를 받고 학교에서 나갔다고요? 사진 보내 주세요. 철도경찰이 역을 살펴보겠습니다."),
            });

        /// <summary>15:20. This one is not a recording.</summary>
        public static ConversationData SiwooAsks() =>
            Call("siwoo_asks", Name("siwoo"), Siwoo, "pt_st_siwoo", V("siwoo"), null, new List<ConvLine>
            {
                Says("I wasn't supposed to call this number. He said whoever picks up would have my brother's voice.", "이 번호로 전화하지 말라 그랬어. 받는 사람이 우리 형 목소리로 말할 거라고."),
                Says("So. Which one are you?", "그래서, 넌 누군데?"),
            });
    }
}
