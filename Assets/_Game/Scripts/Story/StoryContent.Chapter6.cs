using System.Collections.Generic;
using DontCallMe.Data;

namespace DontCallMe.Story
{
    /// <summary>Chapter 6, "The Teacher": its people, the path of its night and the card Doyun writes himself. The chapter itself is StoryDirector.Chapter6.cs.</summary>
    public static partial class StoryContent
    {
        /// <summary>Who speaks in chapter 6's rooms: face to face, or on the phone.</summary>
        public static readonly string[] RoomVoices6 =
        {
            "taemin", "doyun", "oh", "momphone", "ryuphone", "seo", "clone", "arinphone", "ryu", "arin", "hayoung", "boothcha", "mom", "seophone",
        };

        /// <param name="inside">He is in her room.</param>
        /// <param name="after">What comes after the night: "table" (Saturday, and a year), "chair" (Monday), or null while nobody knows.</param>
        public static (string time, string label)[] Beats6(bool inside, string after = null) => new[]
        {
            ("23:10", L("The plant at night", "밤의 공장")),
            ("23:17", L("Her car", "그 사람의 차")),
            inside ? ("23:32", L("The centre", "상담센터")) : ("", ""),
            inside ? ("23:40", L("The low chair", "낮은 의자")) : ("", ""),
            after switch { "table" => ("19:00", L("Saturday", "토요일")), "chair" => ("10:00", L("Monday", "월요일")), _ => ("", "") },
            after == "table" ? ("11:00", L("A year later", "1년 뒤")) : ("", ""),
        };

        /// <summary>Nobody rings him in this chapter but the people he knows.</summary>
        public static IEnumerable<ConversationData> Calls6()
        {
            yield break;
        }

        /// <summary>The ring writes a card about everybody. This one is his.</summary>
        /// <param name="know">What he has understood on the way.</param>
        public static CallCard CardSeo(IEnumerable<string> know) => new CallCard
        {
            name = L("Seo Hyejin", "서혜진"), line = L("Counsellor. Everybody likes her.", "상담사. 다들 좋아한다."), source = L("By Doyun", "작성: 도윤"),
            know = new List<string>(know).ToArray(),
            say = new[] { L("\"Teach me.\"", "\"가르쳐 주세요.\"") },
            never = new[] { L("Accuse her. She stops talking.", "따지지 말 것. 입을 닫는다.") },
        };
    }
}
