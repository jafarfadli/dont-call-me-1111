using System.Collections.Generic;
using System.Linq;

namespace DontCallMe.Data
{
    /// <summary>
    /// What Jiwoo thinks of the things in the room that are no evidence: the posters, the mirror, the cat. Nothing here
    /// tells whether today's caller is real, and everything agrees with the week as the phone and the drawer have it
    /// (ContentBuilder.Household). "" is a line for any day; "2" or "01" only for those days.
    /// </summary>
    public static class RoomWords
    {
        public sealed class Thing
        {
            public readonly string id;
            /// <summary>Its parts in the room's model, by name; a star at the end stands for anything.</summary>
            public readonly string[] parts;
            readonly string en, ko;
            readonly (string days, string en, string ko)[] words;

            public Thing(string id, string parts, string en, string ko, params (string days, string en, string ko)[] words)
            {
                this.id = id;
                this.parts = parts.Split(' ');
                this.en = en;
                this.ko = ko;
                this.words = words;
            }

            public string Name => Loc.Ko ? ko : en;

            /// <summary>
            /// The words for the day's first click on it, its second and so on: what belongs to the day comes first, then
            /// the lines for any day, starting with another one each day. Null when there are none.
            /// </summary>
            public string Words(int day, int click)
            {
                var today = words.Where(w => w.days.Contains(day.ToString())).ToList();
                var always = words.Where(w => w.days.Length == 0).ToList();
                for (int i = 0; i < always.Count; i++)
                    today.Add(always[(i + day) % always.Count]);
                if (today.Count == 0)
                    return null;
                var line = today[click % today.Count];
                return Loc.Ko ? line.ko : line.en;
            }

            /// <summary>Whether a part of the model with this name belongs to it.</summary>
            public bool Has(string part) => parts.Any(p => p.EndsWith("*") ? part.StartsWith(p.Substring(0, p.Length - 1)) : part == p);
        }

        public static readonly IReadOnlyList<Thing> All = new[]
        {
            // ---- on the bed
            new Thing("cat", "Cat", "Mandu", "만두",
                ("", "Mandu sleeps through every call. Teach me.", "만두는 전화가 아무리 울려도 잘 잔다. 좀 배우고 싶다."),
                ("", "The lease says nothing about cats. I checked twice.", "계약서에 고양이 얘기는 없다. 두 번이나 확인했다."),
                ("", "No account number, no deadline. Just purring.", "계좌번호도 없고, 마감도 없다. 그냥 골골골."),
                ("2", "Mandu hasn't looked at the rain once. Weather is for people.", "만두는 비를 한 번도 안 쳐다봤다. 날씨는 사람들이나 신경 쓰는 거다.")),
            new Thing("bear", "TeddyBear", "Bear", "곰돌이",
                ("", "Bear has heard a lot of phone calls. Bear has never sent anybody money.", "곰돌이는 내 통화를 참 많이 들었다. 그래도 돈을 보낸 적은 없다."),
                ("", "From Grandma, when I was four. Still the best listener I know.", "네 살 때 할머니가 사 주셨다. 지금도 내 얘기를 제일 잘 들어 준다.")),
            new Thing("bed", "Bed", "Bed", "침대",
                ("", "Not now. If I lie down, I get up tomorrow.", "지금은 안 된다. 누우면 내일 일어난다.")),
            // ---- on the walls
            new Thing("photos", "PhotoGarland* Polaroid_*", "Photos", "사진",
                ("", "Dad, Grandma, Mom and me, under the maples. Minjun took it, so he isn't in it.", "아빠, 할머니, 엄마, 나. 단풍 보러 갔을 때다. 민준이는 찍느라 사진에 없다."),
                ("", "If one of them ever asks me for money on the phone, I'll ask something only we know.", "가족이 전화로 돈을 달라고 하면, 우리만 아는 걸 물어볼 거다.")),
            new Thing("timetable", "Timetable*", "Timetable", "시간표",
                ("0", "Mondays are statistics and design. Not today. I love substitute holidays.", "월요일은 통계학이랑 디자인. 오늘은 없다. 대체공휴일 만세."),
                ("1", "Literature and English. Both done for today.", "국문학이랑 영어. 오늘 수업은 끝났다."),
                ("2", "First period statistics, in the rain. I went. I want that on record.", "비 오는 날 1교시 통계학. 갔다. 이건 기록에 남겨야 한다."),
                ("3", "Literature, design, then tteokbokki with Yuna. A good day, until the phone rang.", "국문학, 디자인, 그리고 유나랑 떡볶이. 전화가 울리기 전까지는 좋은 하루였다."),
                ("4", "The seminar is off for Hangul Day. Thank you, King Sejong.", "한글날이라 세미나는 쉰다. 세종대왕님, 감사합니다.")),
            new Thing("concert", "Poster_Concert*", "Concert poster", "공연 포스터",
                ("", "The Rainy Seasons, 7 November. Yuna got the tickets. I still owe her 55,000 won.", "비 오는 계절, 11월 7일. 유나가 표를 구했다. 나는 아직 5만 5천 원을 못 줬다."),
                ("2", "The Rainy Seasons. They would like today.", "비 오는 계절. 오늘 같은 날을 좋아할 밴드다.")),
            new Thing("movie", "Poster_Movie*", "Film poster", "영화 포스터",
                ("", "Midnight Taxi, this winter. I've seen the trailer eleven times.", "심야택시, 올겨울 개봉. 예고편만 열한 번 봤다."),
                ("", "It's about a driver who never picks up the phone. I respect that.", "전화를 절대 안 받는 택시 기사 이야기다. 존경한다.")),
            new Thing("jeju", "Poster_Jeju*", "Jeju poster", "제주 포스터",
                ("", "Jeju, one day. The savings are for tuition. The poster is for me.", "제주도, 언젠가는. 적금은 등록금 몫이고, 포스터는 내 몫이다.")),
            new Thing("clock", "WallClock", "Clock", "시계",
                ("", "If it's really urgent, it will still be true in ten minutes.", "정말 급한 일이라면, 10분 뒤에도 사실일 거다."),
                ("", "Every call comes with a deadline. The clock knows nothing about it.", "전화마다 마감이 딸려 온다. 시계는 그런 거 모른다.")),
            new Thing("window", "Window Exterior", "Window", "창문",
                ("0", "A holiday, and the sun is out. Everybody is down there but me.", "쉬는 날에 날씨까지 좋다. 나만 빼고 다 밖에 있다."),
                ("1", "The best light of the day. It lasts about twenty minutes.", "하루 중에 빛이 제일 예쁜 시간이다. 한 20분쯤 간다."),
                ("2", "It hasn't stopped all day. Mom was right about the umbrella.", "하루 종일 그칠 생각이 없다. 우산은 엄마 말이 맞았다."),
                ("3", "Washed clean after yesterday. You can see every antenna.", "어제 비에 다 씻겼다. 지붕 위 안테나까지 다 보인다."),
                ("4", "The sky has gone red over the rooftops. I wonder what it looks like in Fukuoka.", "지붕 위로 하늘이 빨갛다. 후쿠오카 하늘은 어떨까.")),
            new Thing("door", "Door", "Door", "문",
                ("", "Locked. Dad asks every time.", "잠갔다. 아빠가 매번 물어본다."),
                ("", "Nobody rings the doorbell any more. Everybody phones.", "요즘은 아무도 초인종을 안 누른다. 다들 전화를 하지.")),
            new Thing("heating", "OndolThermostat", "Floor heating", "보일러",
                ("", "The floor heating. In two months it will be my favourite thing in here.", "보일러. 두 달 뒤에는 이 방에서 제일 사랑하는 물건이 된다.")),
            new Thing("aircon", "AirConditioner", "Air conditioner", "에어컨",
                ("", "Off until next summer. The electricity bill and I have an agreement.", "내년 여름까지는 안 켠다. 전기요금이랑 그렇게 합의했다.")),
            new Thing("backpack", "HookRail", "Backpack", "가방",
                ("", "Statistics book, charger, half a gimbap. Let's not ask how old.", "통계학 책, 충전기, 김밥 반 줄. 언제 산 건지는 묻지 말자."),
                ("2", "Still damp. Without the umbrella it would be soup.", "아직 축축하다. 우산이 없었으면 국이 됐을 거다.")),
            // ---- on the shelves
            new Thing("graduation", "Frame_Graduation", "Graduation photo", "졸업 사진",
                ("", "High school graduation. My eyes are closed. Mom framed it anyway.", "고등학교 졸업식. 눈을 감았는데 엄마가 그냥 액자에 넣었다.")),
            new Thing("piggy", "PiggyBank", "Piggy bank", "저금통",
                ("", "23,400 won in coins. The only account nobody has ever phoned me about.", "동전으로 2만 3,400원. 아무도 전화해서 묻지 않는 유일한 계좌다.")),
            new Thing("plant", "ShelfPlant CShelfPlant DeskPlant", "Plant", "화분",
                ("", "I watered you on Sunday. One of the Sundays.", "일요일에 물을 줬다. 어느 일요일인지는 모르겠다."),
                ("2", "All that rain out there, and you still need me.", "밖에 비가 저렇게 오는데, 너는 또 물을 달라고 하네.")),
            new Thing("cactus", "CShelfCactus Cactus_Body", "Cactus", "선인장",
                ("", "The only one in here that never asks me for anything.", "이 방에서 나한테 아무것도 안 바라는 건 얘뿐이다.")),
            new Thing("speaker", "Speaker", "Speaker", "스피커",
                ("", "The Rainy Seasons, on repeat. 202 must know the words by now.", "비 오는 계절 무한 반복. 202호도 이제 가사를 다 외웠을 거다.")),
            new Thing("boxes", "ShelfBoxA CShelf_ShoeBox CShelf_Basket CShelf_Box StorageBox", "Box", "상자",
                ("", "Cables. I don't know what any of them are for. I'll need one the day I throw them out.", "케이블이 들어 있다. 뭐에 쓰는 건지는 모르지만, 버리면 꼭 필요해진다.")),
            new Thing("books", "Bookshelf ShelfBooks* CShelfBooks* CShelfMags* DeskBooks", "Books", "책",
                ("", "Half of these are from the library. The other half are overdue.", "절반은 도서관 책이다. 나머지 절반은 연체된 도서관 책이다."),
                ("", "Statistics for Beginners. Chapter one looks very well read.", "통계학 첫걸음. 1장에만 손때가 묻어 있다.")),
            // ---- on the desk
            new Thing("lamp", "DeskLamp", "Desk lamp", "스탠드",
                ("01", "The bulb went on Sunday. New ones are on their way.", "일요일에 전구가 나갔다. 새 전구가 오는 중이다."),
                ("2", "Still no bulb. The courier said between four and six.", "아직 전구가 없다. 택배는 4시에서 6시 사이에 온다고 했다."),
                ("3", "New bulb, since last night. I feel like an adult.", "어젯밤에 새 전구로 갈았다. 어른이 된 기분이다."),
                ("4", "New bulb. It makes the whole desk look like I study.", "새 전구. 책상만 보면 공부하는 사람 같다.")),
            new Thing("mug", "Mug", "Mug", "머그컵",
                ("", "This morning's coffee. It's more of an ornament now.", "아침에 내린 커피. 이제는 장식품이다.")),
            new Thing("milk", "BananaMilk", "Banana milk", "바나나우유",
                ("", "Banana milk. For emergencies.", "바나나우유. 비상용이다.")),
            new Thing("pens", "PenCup", "Pens", "펜",
                ("", "A cup full of pens. Two of them write.", "펜이 한가득이다. 나오는 건 두 자루뿐이다.")),
            new Thing("rules", "INT_Rulebook", "Rule book", "규칙 수첩",
                ("", "My rules. Number one: look it up before you send anything.", "내가 정한 규칙. 1번, 보내기 전에 찾아볼 것.")),
            new Thing("wallet", "INT_Wallet", "Wallet", "지갑",
                ("", "4,000 won and nine coffee stamps. One more and the next cup is free.", "현금 4천 원, 커피 도장 아홉 개. 하나만 더 찍으면 한 잔이 공짜다.")),
            // ---- by the television
            new Thing("tv", "CRT_TV VideoPlayer VHS_*", "TV", "텔레비전",
                ("", "It came with the flat. One channel, mostly snow.", "집에 딸려 온 텔레비전. 채널은 하나뿐인데, 그마저 거의 지지직거린다."),
                ("", "Four video tapes in the cabinet, none of them mine. I've watched all four.", "TV장 안에 비디오테이프가 네 개 있다. 내 건 하나도 없다. 네 개 다 봤다.")),
            new Thing("ramyun", "CupRamyun", "Cup ramyun", "컵라면",
                ("0", "Breakfast. It's a holiday.", "아침밥이다. 쉬는 날이니까."),
                ("1234", "I told Mom I made kimchi stew. This is the kimchi stew.", "엄마한테 김치찌개 해 먹었다고 했다. 이게 그 김치찌개다.")),
            new Thing("wedding", "Frame_Wedding", "Wedding photo", "결혼사진",
                ("", "Grandma and Grandpa. She says he was shaking. He always said it was the cold.", "할머니 할아버지 결혼사진. 할머니는 할아버지가 떨었다고 하시고, 할아버지는 늘 추워서 그랬다고 하셨다.")),
            // ---- standing around
            new Thing("mirror", "FloorMirror", "Mirror", "거울",
                ("", "The face of somebody who would never fall for it. I suppose they all had that face.", "절대 안 속을 것 같은 얼굴이다. 속은 사람들도 다 이런 얼굴이었겠지.")),
            new Thing("suitcase", "Suitcase", "Suitcase", "여행 가방",
                ("", "There's still sand in it from Sokcho.", "아직도 속초 모래가 들어 있다.")),
            new Thing("wardrobe", "Wardrobe", "Wardrobe", "옷장",
                ("", "As long as it stays closed, it's tidy.", "안 열면 정리된 거다.")),
            new Thing("fan", "StandingFan", "Fan", "선풍기",
                ("", "Summer is over. Nobody has told the fan.", "여름은 끝났다. 선풍기한테는 아직 말 못 했다.")),
            new Thing("dehumidifier", "Dehumidifier", "Dehumidifier", "제습기",
                ("", "It drinks more water than I do.", "나보다 물을 많이 마신다."),
                ("2", "Today it finally earns its place.", "드디어 밥값 하는 날이다.")),
            new Thing("bin", "TrashBin", "Bin", "쓰레기통",
                ("", "Ramyun lids, mostly.", "거의 다 라면 뚜껑이다.")),
            new Thing("slippers", "Slipper_*", "Slippers", "슬리퍼",
                ("", "Slippers for one. Guests get socks.", "슬리퍼는 한 켤레뿐이다. 손님은 양말로 버텨야 한다.")),
        };

        /// <summary>What a part of the model belongs to, or null.</summary>
        public static Thing For(string part)
        {
            foreach (var thing in All)
                if (thing.Has(part))
                    return thing;
            return null;
        }
    }
}
