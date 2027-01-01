using System.Collections.Generic;
using DontCallMe.Data;

namespace DontCallMe.Story
{
    /// <summary>Chapter 5, "Source 7": its people, its calls and what stands on the back of the red letter. The chapter itself is StoryDirector.Chapter5.cs.</summary>
    public static partial class StoryContent
    {
        /// <summary>Who speaks in chapter 5's rooms: face to face, or on the phone.</summary>
        public static readonly string[] RoomVoices5 =
        {
            "jang", "arin", "doyun", "ryuphone", "oh", "ohphone", "hayoungphone", "momphone", "mom", "arinphone", "baekphone", "taemin", "seo",
        };

        /// <param name="where">Where Taemin comes to look for what he was told of; null: nobody knows yet.</param>
        /// <param name="late">A car has turned into the yard.</param>
        public static (string time, string label)[] Beats5(string where, bool late = false) => new[]
        {
            ("21:20", L("The lane", "골목")),
            ("21:40", L("The plant at night", "밤의 공장")),
            where == null ? ("", "") : ("22:40", where),
            where == null ? ("", "") : ("23:00", L("A locker", "사물함")),
            late ? ("23:14", L("Headlights", "헤드라이트")) : ("", ""),
        };

        static string Name5(string who) => who switch
        {
            "ohphone" => L("Manager Oh", "오 반장"),
            "seophone" => L("Ms. Seo", "서 상담사"),
            "jangphone" => L("Team Leader Jang", "장 팀장"),
            "taeminphone" => L("Taemin", "태민"),
            _ => who,
        };

        static string Portrait5(string who) => who switch
        {
            "ohphone" => "pt_st_oh",
            "seophone" => "pt_st_seo",
            "jangphone" => "pt_st_jang",
            "taeminphone" => "pt_st_taemin",
            _ => null,
        };

        // ---------------------------------------------------------------- the back of the red letter: names against facts

        /// <summary>Somebody on the board: whether they knew each of the facts, and how Doyun can tell.</summary>
        public class Suspect
        {
            public string key, name;
            public (bool knew, string why)[] facts;
        }

        /// <summary>What the ring knew before it could have known it, and the hour it let it slip.</summary>
        public static (string fact, string when)[] RingKnew => new[]
        {
            (L("Dad's debt", "아빠 빚"), L("to the won", "1원 단위까지")),
            (L("The hospital", "병원"), L("this morning, 07:50", "오늘 아침 7시 50분")),
            (L("Arin's savings", "아린이 저축"), L("in her card", "아린이 카드에")),
            (L("Siwoo is found", "시우 찾은 것"), L("at 16:52", "16시 52분")),
        };

        /// <param name="arinAtStation">She helped to look for Siwoo.</param>
        /// <param name="arinKnowsMoney">He has told her today what they owe.</param>
        /// <param name="drove">Ms. Seo took him to the station.</param>
        /// <param name="app">Nuri Card Care was on his phone.</param>
        /// <param name="listened">It was still there at 16:52.</param>
        public static List<Suspect> Suspects(bool arinAtStation, bool arinKnowsMoney, bool drove, bool app, bool listened)
        {
            Suspect S(string key, string name, params (bool, string)[] facts) => new Suspect { key = key, name = name, facts = facts };
            (bool, string) Yes(string en, string ko) => (true, L(en, ko));
            (bool, string) No(string en, string ko) => (false, L(en, ko));
            var all = new List<Suspect>
            {
                S("oh", L("Manager Oh", "오 반장"),
                    No("He knows there is a debt. He has never asked how much.", "빚이 있는 줄만 안다. 얼마인지는 한 번도 묻지 않았다."),
                    Yes("You asked him for the afternoon at 07:02.", "7시 2분에 반차를 부탁했다."),
                    No("He has never heard of it. He calls her \"your young lady\".", "들은 적이 없다. 이름도 모르고 '네 아가씨'라고 부른다."),
                    No("He only heard it from you, just now.", "방금 너한테 듣고서야 알았다.")),
                S("family", L("Mom and Siwoo", "엄마와 시우"),
                    Yes("They live with it.", "그 빚을 안고 사는 사람들이다."),
                    Yes("It was her appointment.", "엄마 진료였다."),
                    No("Arin asked you not to tell them. You didn't.", "아린이가 말하지 말랬다. 그래서 말 안 했다."),
                    Yes("You wrote to Mom at 16:24.", "16시 24분에 엄마한테 문자를 보냈다.")),
                S("arin", L("Arin", "아린"),
                    arinKnowsMoney ? No("She has known the sum since this afternoon. They have had it for weeks.", "오늘 오후에야 알았다. 저쪽은 몇 주 전부터 알고 있었다.")
                                   : No("You only ever told her \"a bit\".", "'조금 있다'고만 말해 왔다."),
                    No("Nobody had told her. You were going to, tonight.", "아무도 말하지 않았다. 오늘 밤에 말할 생각이었다."),
                    Yes("It's hers.", "자기 돈이다."),
                    arinAtStation ? Yes("She was there.", "같이 있었다.") : No("She didn't even know he was missing.", "없어진 줄도 몰랐다.")),
                S("gu", L("Mr. Gu", "구 실장"),
                    Yes("It was his to collect.", "받아 내던 사람이 그 사람이다."),
                    No("He has never asked whether anybody is ill.", "누가 아픈지는 물어본 적도 없다."),
                    No("He doesn't know she exists.", "아린이가 있는 줄도 모른다."),
                    No("By then he had sold you and gone to dinner.", "그때는 이미 빚을 팔고 저녁 먹으러 갔다.")),
            };
            if (app)
                all.Add(S("phone", L("My own phone", "내 폰"),
                    No("Nobody ever typed that number into it.", "그 숫자는 폰에 입력한 적이 없다."),
                    No("At 07:50 their app wasn't on it yet.", "7시 50분에는 앱이 없었다."),
                    No("She told you over noodles, with the phone in your coat.", "라면 먹으면서 들은 얘기다. 폰은 외투에 있었다."),
                    listened ? Yes("It was listening.", "듣고 있었다.") : No("You'd deleted their app at lunch.", "점심때 이미 앱을 지웠다.")));
            all.Add(S("taemin", Name("taemin"),
                Yes("You told him the night of Dad's funeral.", "아빠 장례식 날 밤에 말했다."),
                Yes("Manager Oh told him at 07:05.", "7시 5분에 오 반장님이 말했다."),
                Yes("You told him in the summer. He asked how you two were getting on.", "여름에 말했다. 둘이 잘돼 가냐고 묻길래."),
                Yes("He asked at 16:19, and Mom told him.", "16시 19분에 물어봤고, 엄마가 답해 줬다.")));
            all.Add(S("seo", Name("seo"),
                Yes("It's the first thing she writes down.", "상담할 때 제일 먼저 적는 것이다."),
                Yes("Mom had rung her before breakfast.", "엄마가 아침도 먹기 전에 전화했다."),
                Yes("She asked whether anybody near you had savings. For the form.", "가까운 사람 중에 저축 있는 사람이 있냐고 물었다. 서류에 필요하다고."),
                drove ? Yes("She drove you there.", "거기까지 태워다 줬다.") : Yes("Mom tells her everything.", "엄마가 다 얘기한다.")));
            return all;
        }

        // ---------------------------------------------------------------- the calls

        /// <summary>Every call that can come: where the story goes decides which of them does.</summary>
        public static IEnumerable<ConversationData> Calls5()
        {
            foreach (string place in new[] { "plant", "home", "lane" })
            {
                yield return JangRings(place, false);
                yield return JangRings(place, true);
            }
            yield return TheWrongWay();
        }

        /// <summary>22:31. He has heard where it is.</summary>
        /// <param name="place">What Taemin was told: "plant", "home" or "lane".</param>
        /// <param name="same">Both of them were told the same.</param>
        public static ConversationData JangRings(string place, bool same)
        {
            var where = place switch
            {
                "plant" => Says("In your locker at the plant, I'm told. Behind the gloves.", "공장 사물함에 있다면서요. 장갑 뒤에."),
                "home" => Says("In your mother's rice, I'm told. That's a nice place for it.", "어머니 쌀통에 있다면서요. 좋은 데 두셨네요."),
                _ => Says("In our old letterbox, I'm told. Fourth floor. You've got a sense of humour.", "저희 옛날 우편함에 있다면서요. 4층. 유머 감각이 있으시네요.",
                          null, "저희 옛날 우편함에 있다면서요. 사 층. 유머 감각이 있으시네요."),
            };
            var c = Branching("jang5", Unknown, Handler, "jangphone",
                Node("start", L("What do you say?", "뭐라고 할까요?"), new List<ConvLine>
                {
                    Says("Good evening, Mr. Han. You've got something of ours.", "안녕하세요, 한도윤 씨. 저희 물건을 하나 가지고 계시네요."),
                    where,
                    Says("I'm sending somebody for it. Please don't be there. It would only be awkward for both of you.", "사람을 보낼게요. 자리를 좀 비켜 주세요. 마주치면 서로 어색하잖아요."),
                },
                Asks(L("\"Who told you that?\"", "\"누가 그래요?\""), L("Who told you that?", "누가 그래요?"), same
                    ? Says("I've been told so twice. That's what I call reliable.", "두 번이나 들었어요. 이 정도면 확실하죠.")
                    : Says("Does it matter? I've been told two places tonight, and I don't think you've got two of it.", "그게 중요한가요? 오늘 밤에 두 군데를 들었거든요. 그게 두 개는 아닐 텐데요.")),
                Option("come", ReplyTone.Go, L("\"Come and get it.\"", "\"가지러 오시든가요.\""), L("Come and get it.", "가지러 오시든가요.")),
                Option("nothing", ReplyTone.Refuse, L("\"There's nothing there.\"", "\"거기 아무것도 없어요.\""), L("There's nothing there.", "거기 아무것도 없어요."))));
            c.caller.portrait = "pt_st_jang";
            c.isScam = true;
            c.endings.Add(Ending("come", Says("Oh, he's nearly there already.", "아, 벌써 거의 다 갔어요.")));
            c.endings.Add(Ending("nothing", Says("Then he won't be long.", "그럼 금방 끝나겠네요.")));
            return c;
        }

        /// <summary>23:41, Taemin's number. He isn't speaking to Doyun.</summary>
        public static ConversationData TheWrongWay()
        {
            var c = Call("wrongway", Name("taemin"), Taemin, "pt_st_taemin", V("taeminphone"), null, new List<ConvLine>
            {
                Happens("An indicator clicks. Nobody says hello. The phone must be in his pocket.", "깜빡이 소리가 난다. 아무도 여보세요라고 하지 않는다. 주머니 속에서 건 모양이다."),
                Says("...This isn't the way to the police station.", "…이 길 경찰서 가는 길 아닌데요."),
                By("seophone", Says("No, Mr. Kang. It isn't.", "네, 태민 씨. 아니에요.")),
                Says("Teacher. Please. I didn't tell him anything.", "선생님. 제발요. 저 아무 말도 안 했어요."),
                By("seophone", Says("I know. That's all right. Give me the phone, please.", "알아요. 괜찮아요. 전화기 이리 주세요.")),
                Happens("Brakes. A door. Wind, and under it a river.", "브레이크 소리. 차 문. 바람 소리. 그 밑으로 강물 소리.", null, 1.6f),
                By("seophone", Says("Mr. Han? You should be in bed. I heard you had a hard day.", "한도윤 님? 주무셔야죠. 오늘 힘든 하루였다고 들었어요.")),
            });
            c.caller.portrait = "pt_st_taemin";
            return c;
        }
    }
}
