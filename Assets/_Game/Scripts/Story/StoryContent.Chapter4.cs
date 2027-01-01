using System.Collections.Generic;
using DontCallMe.Data;

namespace DontCallMe.Story
{
    /// <summary>
    /// What the ring has written down about somebody it is going to ring, or has: who they are, which of its sources told
    /// it, what to say, and what must never be said to them.
    /// </summary>
    public class CallCard
    {
        public string name, line, source;
        public string[] know, say, never;
    }

    /// <summary>Chapter 4, "The other side": its people, numbers, cards and the one call. The chapter itself is StoryDirector.Chapter4.cs.</summary>
    public static partial class StoryContent
    {
        public const string Handler = "070-8830-4417";
        /// <summary>What they pay him for the evening, what he must ask Arin for, and what Mr. Baek has in his kimchi fridge.</summary>
        public const long DayPay = 300000, ArinAsk = 5000000, BaekCash = 30000000;

        /// <summary>Who speaks in chapter 4's rooms: face to face, or in the headset.</summary>
        public static readonly string[] RoomVoices4 =
        {
            "siwoo", "arin", "doyun", "ryuphone", "boy", "jang", "boothcha", "deskwoman", "hayoungphone", "baekphone", "arinphone", "momphone", "clone", "ryu",
        };

        /// <param name="inside">He has been up there: what the evening holds is no longer a question mark.</param>
        public static (string time, string label)[] Beats4(bool inside) => new[]
        {
            ("16:30", L("The station", "영등포역")),
            ("17:10", L("Bus", "버스")),
            inside ? ("17:40", L("Fourth floor", "4층")) : ("", ""),
            inside ? ("18:00", L("Booth six", "6번 자리")) : ("", ""),
            inside ? ("20:30", L("A call", "전화")) : ("", ""),
            inside ? ("23:30", L("The empty floor", "빈 사무실")) : ("", ""),
        };

        static string Name4(string who) => who switch
        {
            "ryuphone" => L("Detective Ryu", "류 형사"),
            "jang" => L("Team Leader Jang", "장 팀장"),
            "boothcha" => L("Booth five", "5번 자리"),
            "deskwoman" => L("Booth four", "4번 자리"),
            "hayoungphone" => L("Room 305", "305호"),
            "baekphone" => L("Mr. Baek", "백상호 씨"),
            "arinphone" => L("Arin", "아린"),
            _ => Name5(who),
        };

        static string Portrait4(string who) => who switch
        {
            "ryuphone" => "pt_st_ryu",
            "jang" => "pt_st_jang",
            "boothcha" => "pt_st_cha",
            "hayoungphone" => "pt_st_hayoung",
            "baekphone" => "pt_st_baek",
            "arinphone" => "pt_st_arin",
            _ => Portrait5(who),
        };

        static IEnumerable<(string number, string owner, string note, bool official, string[] reports)> Numbers4()
        {
            yield return (Handler, L("Unregistered", "미등록"), L("Internet phone, registered this month", "인터넷전화, 이번 달 개통"), false, new[]
            {
                L("\"One evening's work, you only have to talk\"", "\"하루 저녁, 말만 하면 되는 일\""),
            });
        }

        // ---------------------------------------------------------------- the ring's cards

        static string Source(params int[] numbers) => numbers.Length == 1 ? L($"Source {numbers[0]}", $"{numbers[0]}번 제보") : L($"Sources {numbers[0]} and {numbers[1]}", $"{numbers[0]}번, {numbers[1]}번 제보");

        public static CallCard CardHayoung() => new CallCard
        {
            name = L("Room 305", "305호"), line = L("Hayoung, 23, nursing student", "하영, 23세, 간호대생"), source = Source(4),
            know = new[] { L("Roma Motel, since Wednesday. Thinks she is under investigation.", "로마모텔, 수요일부터. 자기가 수사받는 줄 안다."), L("Rings on the hour.", "매시 정각에 전화한다.") },
            say = new[] { L("\"Well done. Stay in the room. One more day.\"", "\"잘하고 계십니다. 방에 계세요. 하루만 더요.\"") },
            never = new[] { L("The lift. There's a police poster beside it.", "엘리베이터. 옆에 경찰 포스터가 있다.") },
        };

        public static CallCard CardBaek() => new CallCard
        {
            name = L("Baek Sangho", "백상호"), line = L("78, lives alone in Gangseo", "78세, 강서구에 혼자 산다"), source = Source(5),
            know = new[] { L("₩30,000,000 in cash, in the kimchi fridge.", "현금 3,000만 원, 김치냉장고 안."), L("Thinks his bank is stealing from him.", "은행 직원이 돈을 빼 간다고 믿는다.") },
            say = new[] { L("\"Take it out. Put it in a bag. Leave it by the gate.\"", "\"꺼내세요. 가방에 넣으세요. 대문 옆에 두세요.\"") },
            never = new[] { L("Be on the line at seven. The neighbour brings his dinner.", "7시까지 통화. 옆집에서 저녁을 가져온다.") },
        };

        /// <param name="atMoms">She is sitting beside his mother: the story on the card has been crossed out for another.</param>
        public static CallCard CardArin(bool atMoms) => new CallCard
        {
            name = L("Shin Arin", "신아린"), line = L("25, his girlfriend, two years tomorrow", "25세, 여자친구, 내일이 2주년"), source = Source(2),
            know = new[] { L("₩5,000,000 saved for a deposit.", "보증금으로 모은 500만 원."), L("Believes whatever he says.", "그가 하는 말은 다 믿는다.") },
            say = new[] { atMoms ? L("\"I hurt a man at work. Five million, tonight.\"", "\"회사에서 사람을 다치게 했어. 500만 원, 오늘 밤.\"") : L("\"Mom collapsed. Five million, tonight.\"", "\"엄마가 쓰러졌어. 500만 원, 오늘 밤.\"") },
            never = new[] { L("Anything she can check. No names, no places.", "확인할 수 있는 말. 이름도 장소도 안 된다.") },
        };

        /// <summary>His own, in the drawer with all the others.</summary>
        public static CallCard CardDoyun() => new CallCard
        {
            name = L("Han Doyun", "한도윤"), line = L("25, the only one bringing money home", "25세, 혼자 벌어 온다"), source = Source(2, 7),
            know = new[]
            {
                L("Father's debt: ₩38,000,000.", "아버지 빚 3,800만 원."),
                L("Pays for the others first. Never asks anybody for help.", "식구들 것부터 낸다. 누구에게도 도와 달라고 하지 않는다."),
                L("Use the family.", "가족을 쓸 것."),
            },
            say = new[] { L("\"Only you can put this right.\"", "\"한도윤 씨만 해결할 수 있습니다.\"") },
            never = new[] { L("Let him sit down and talk to them.", "가족과 마주 앉아 얘기하게 두지 말 것.") },
        };

        // ---------------------------------------------------------------- the call

        public static IEnumerable<ConversationData> Calls4()
        {
            yield return HandlerOffers();
        }

        /// <summary>16:52. He has bought something this afternoon.</summary>
        public static ConversationData HandlerOffers()
        {
            var c = Branching("handler", Unknown, Handler, "handler",
                Node("start", L("What do you say?", "뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("You found your brother, Mr. Han. That was quick. Well done.", "동생을 찾으셨네요, 한도윤 씨. 빠르시던데요. 잘하셨어요."),
                    Says("I bought something this afternoon. Your father's thirty-eight million. Mr. Gu was glad to be rid of it.", "오늘 오후에 물건을 하나 샀습니다. 아버님 빚 3,800만 원이요. 구 실장이 홀가분해하더군요.",
                         null, "오늘 오후에 물건을 하나 샀습니다. 아버님 빚 삼천팔백만 원이요. 구 실장이 홀가분해하더군요."),
                    Says("So you owe it to me now. And there's a locker with your brother's name on it. I can make both of them go away tonight.", "이제 저한테 빚지신 거예요. 보관함엔 동생 이름이 올라 있고요. 둘 다 오늘 밤에 없던 일로 해 드릴 수 있습니다."),
                    Says("It's one evening's work. You only have to talk on the phone. People believe you.", "하루 저녁이면 됩니다. 전화로 말만 하시면 돼요. 사람들이 한도윤 씨 말은 믿으니까."),
                },
                Asks(L("\"Who are you?\"", "\"누구세요?\""), L("Who are you?", "누구세요?"), Says("Somebody who pays on the day.", "일당은 그날 드리는 사람이요.")),
                Option("accept", ReplyTone.Go, L("\"Where do I go?\"", "\"어디로 가면 됩니까?\""), L("Where do I go?", "어디로 가면 됩니까?")),
                Option("refuse", ReplyTone.Refuse, L("\"I won't make your calls.\"", "\"그런 전화는 안 합니다.\""), L("I won't make your calls.", "그런 전화는 안 합니다."))));
            c.isScam = true;
            c.endings.Add(Ending("accept", Says("A boy in a helmet is coming to the lockers. Go with him.", "헬멧 쓴 친구가 보관함으로 갈 겁니다. 그 친구를 따라오시면 됩니다.")));
            c.endings.Add(Ending("refuse", Says("Then stay by your phone at half past eight. You'll be ringing your girlfriend. Well. One of you will.", "그럼 저녁 8시 반에 기다려 보세요. 여자친구한테 전화하실 테니까요. 뭐, 둘 중 하나는요.",
                                                null, "그럼 저녁 여덟 시 반에 기다려 보세요. 여자친구한테 전화하실 테니까요. 뭐, 둘 중 하나는요.")));
            return c;
        }
    }
}
