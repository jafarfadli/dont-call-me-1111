using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Chapter 4, the fourth floor: the lane, the office, booth six and its first two calls, and the break. Every card says what
    /// must never be said to somebody. Whoever reads what it says loses them; whoever warns them openly is cut off, and booth
    /// five goes on; what is left is to do the work badly, in a way that Team Leader Jang cannot quite put his finger on.
    /// </summary>
    public partial class StoryDirector
    {
        // ---------------------------------------------------------------- the card, and how long Jang looks on

        const int FullPatience = 6;

        int patience, patienceFull;
        StoryCallCard card;

        /// <summary>The card of whoever is on the line, at the left edge; the words move aside for it.</summary>
        /// <param name="low">The clock over it is running.</param>
        void PutCard(CallCard what, bool low = false, string foot = null)
        {
            TakeCard();
            card = new StoryCallCard(what, low, foot);
            card.SetPatience(patience, patienceFull);
            ui.AddOverlay(card.Root);
            box.SetAside(true);
            Sfx.Play(Sfx.Paper, 0.7f);
        }

        void TakeCard()
        {
            card?.Root.RemoveFromHierarchy();
            card = null;
            box.SetAside(false);
        }

        /// <summary>He notices.</summary>
        void Tire(int by)
        {
            patience = Mathf.Max(0, patience - by);
            card?.SetPatience(patience, patienceFull);
            Log("patience", patience.ToString());
        }

        /// <summary>The eyes on the desk of booth six, over the headset: that is where a voice without a face is.</summary>
        void Desk(float seconds = 1f)
        {
            // For the last call Jang stands over the booth, and is in the picture too.
            var jang = stage.Actor("jang");
            bool overHim = jang.Here && Vector3.Distance(jang.transform.position, stage.Mark("jang_lean_fl")) < 0.5f;
            stage.View.Move(stage.Mark("eye_booth6"), stage.Mark("booth6") + (overHim ? new Vector3(-0.46f, 0.34f, 0.3f) : new Vector3(0.1f, 0.26f, 0.3f)), seconds, 58f);
        }

        /// <summary>He looks up at somebody from his chair.</summary>
        void LookUp(string who, float seconds = 0.9f) => stage.View.Move(stage.Mark("eye_booth6"), StoryCamera.Below(stage.Actor(who).Face, stage.Mark("eye_booth6")), seconds, StoryCamera.PersonFov);

        /// <summary>Whoever works here in the evening; <paramref name="chaTurned"/>: booth five has turned his chair to booth six.</summary>
        void PeopleOnTheFloor(bool chaTurned = true)
        {
            var cha = stage.Actor("cha_seat");
            if (chaTurned)
                cha.Appear(stage.Mark("cha_fl"), true, facing: 78f);
            else
                cha.Appear(stage.Mark("cha_fl"), true, facing: 196f, watching: stage.Mark("booth6") + new Vector3(1.25f, 0.1f, 0.4f));
        }

        /// <summary>Somebody's money is on its way: whoever has it rings the bell, and everybody claps.</summary>
        IEnumerator TheBell()
        {
            boxWanted = false;
            Sfx.Play(Sfx.DeskBell);
            yield return new WaitForSeconds(0.7f);
            Sfx.Play(Sfx.Clapping, 0.7f);
            yield return new WaitForSeconds(1.1f);
        }

        // ---------------------------------------------------------------- 17:40 the lane, and up

        IEnumerator FourthFloor()
        {
            var ev = stage.View;
            var boy = stage.Actor("boy");
            bar.SetBeats(StoryContent.Beats4(true));
            bar.SetBeat(1);
            yield return Beat(2, StoryPlace.Street, "eye_street", "hanil_str", () =>
            {
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.35f);
                boy.Appear(stage.Mark("boy_str"), true, watching: stage.Mark("upstairs_str"));
            });
            yield return Say(null, L("A lane behind the plant's own bus stop. For three years you've walked past the end of it twice a day.", "공장 정류장 바로 뒷골목이다. 3년 동안 하루에 두 번씩 이 골목 입구를 지나다녔다."));
            boy.Watch(null);
            ev.See(boy.Face, 1.4f, 34f);
            yield return Say("boy", L("Fourth floor. I don't go up. Whoever carries never sees whoever talks.", "4층이에요. 저는 안 올라가요. 나르는 사람은 말하는 사람을 못 보게 돼 있거든요."));
            if (Flag("boyWarned"))
                yield return Say("boy", L("...You could still just walk off, you know.", "…그냥 지금 가 버리셔도 돼요."));
            ev.Look(stage.Mark("hanil_str"), 1.2f, 62f);
            yield return LookAround("lane", null, "eye_street", "hanil_str",
                new Spot { key = "plates", thing = "plates_str", prompt = L("The names beside the door", "문 옆의 입주 안내"), act = Plates },
                new Spot { key = "pasta", thing = "pasta_str", prompt = L("The restaurant across the road", "길 건너 식당"), act = Pasta },
                new Spot { key = "door", thing = "door_str", prompt = L("Go up", "올라간다"), act = Up });
            boy.Leave(true);
            Sfx.StopAmbience();
            yield return Dark("17:46", "", () =>
            {
                stage.Go(StoryPlace.Floor);
                PeopleOnTheFloor(false);
                ev.Cut(stage.Mark("eye_enter_fl"), stage.Mark("hall_fl"));
            }, 1.1f);
            Sfx.Ambience(Bed(StoryPlace.Floor));
            yield return TeamLeaderJang();

            IEnumerator Plates()
            {
                flags["sawPlates"] = true;
                yield return Walk("eye_plates_str", "plates_str", 1.7f, 4, 50f);
                yield return Say(null, L("Hanil Printing. Billiards. Tax and accounting. And on the fourth floor DY Consulting, the only plate without rust.", "한일인쇄. 당구장. 세무회계. 그리고 4층 DY컨설팅. 녹슬지 않은 명패는 그것 하나다."));
                yield return Say("think", L("DY. Like the letters on my locker at work.", "DY. 회사 사물함에 붙은 내 머리글자 같다."));
            }

            IEnumerator Pasta()
            {
                flags["sawPasta"] = true;
                yield return Walk("eye_pasta_str", "pasta_str", 1.9f, 4, 54f);
                yield return Say(null, L("Pasta Moa. Two places are laid by the window, and there's a board outside: Saturday, fully booked.", "파스타 모아. 창가에 두 사람 자리가 차려져 있다. 문 앞 칠판에는 토요일 만석이라고 적혀 있다."));
                yield return Say("think", L("This is the one. Arin sent me its menu three times. Tomorrow at seven we sit at that window.", "여기다. 아린이가 메뉴를 세 번이나 보내 준 집. 내일 7시에 우리가 저 창가에 앉는다."));
            }

            IEnumerator Up()
            {
                yield return Walk("eye_door_str", "door_str", 1.7f, 4, 56f);
                yield return Say("think", L("Everything in me says go home.", "온몸이 집에 가라고 한다."));
                EnoughLooking();
            }
        }

        IEnumerator TeamLeaderJang()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            yield return Say(null, L("It smells of instant noodles and floor polish. Somebody is on the telephone. Then you hear that everybody is.", "컵라면 냄새와 왁스 냄새가 난다. 누가 통화를 하고 있다. 잠시 뒤에야 모두가 통화 중이라는 걸 알아차린다."));
            var there = stage.Mark("jang_fl");
            jang.Appear(there, comingFrom: there + new Vector3(-0.35f, 0f, 1.7f));
            jang.Footfall = 0.5f;
            ev.Move(stage.Mark("eye_jang_fl"), StoryCamera.Below(jang.Face, stage.Mark("eye_jang_fl")), 1.3f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(1.1f);
            yield return Say("jang", L("Mr. Han Doyun. And on time. People who work shifts always are.", "한도윤 씨. 시간 딱 맞춰 오셨네요. 교대 근무 하시는 분들은 늘 그래요."));
            yield return Say("think", L("It's him. The voice that wanted money for Siwoo. It wears a cardigan.", "그 사람이다. 시우를 걸고 돈을 달라던 목소리. 카디건을 입고 있다."));
            yield return ChooseNamed("jang4",
                new Answer(L("\"You took my brother.\"", "\"당신이 내 동생을 데려갔어.\""), 5),
                new Answer(L("\"Who do I talk to, you or your boss?\"", "\"누구하고 얘기하면 됩니까? 당신입니까, 윗사람입니까?\""), -5),
                new Answer(L("Say nothing, and look round the room", "말없이 사무실을 둘러본다")));
            switch (choice)
            {
                case 0:
                    yield return Say("jang", L("Borrowed. And you have him back, don't you? I keep my word. You'll find that here.", "잠깐 빌렸죠. 그리고 돌려받으셨잖아요. 저는 약속은 지킵니다. 여기 계시면 아실 거예요."));
                    break;
                case 1:
                    yield return Say("jang", L("Me. I look after the floor: the lists, the tea, the nerves.", "저요. 여기 살림은 제가 합니다. 명단, 차, 그리고 사람들 기분."));
                    break;
                default:
                    flags["lookedRound"] = true;
                    yield return Say(null, L("Six booths, a whiteboard, windows pasted over with newspaper. The only other door has a chain on it.", "자리 여섯 개, 화이트보드, 신문지로 막은 창문. 다른 문 하나에는 쇠사슬이 걸려 있다."));
                    break;
            }
            yield return Say("jang", L("We all work for the Teacher. The Teacher never comes here, so please don't ask.", "저희는 다 선생님 밑에서 일합니다. 선생님은 여기 안 오시니까, 묻지는 마시고요."));
            yield return Say("think", L("The Teacher.", "선생님."));

            // The phones.
            yield return Walk("eye_phonebox_fl", "phonebox_fl", 1.8f, 4, 54f);
            jang.WalkTo(stage.Mark("jangdesk_fl") + new Vector3(0f, 0f, 1.05f), 1.2f);
            yield return Say("jang", L("Your phone sleeps in here until nine. So does mine. It's only fair.", "전화기는 9시까지 여기서 잡니다. 제 것도요. 그래야 공평하죠."));
            if (Listening)
            {
                flags["quoted"] = true;
                yield return Say("jang", Flag("heardArin")
                    ? L("You can switch your card care off now, we've heard plenty. \"Sit with Mom until I'm back.\" I was quite moved.", "카드 케어는 이제 끄셔도 돼요. 충분히 들었어요. \"내가 갈 때까지 엄마 옆에 있어 줘.\" 저 좀 뭉클했습니다.")
                    : L("You can switch your card care off now, we've heard plenty. \"Straight home.\" You're a good brother.", "카드 케어는 이제 끄셔도 돼요. 충분히 들었어요. \"곧장 집으로 가.\" 좋은 형이던데요."));
                // Whatever he told somebody beside that phone, or wrote on it, has come here too.
                if (Flag("toldPolice4"))
                    yield return Say("jang", L("And you wrote to the police. We answered for them, so that you wouldn't worry.", "경찰에 문자도 보내셨죠. 걱정하실까 봐 저희가 대신 답장해 드렸어요."));
                else if (Flag("ryuCalled"))
                    yield return Say("jang", L("Detective Ryu goes home at five, by the way. You may forget about him.", "참, 류 형사님은 5시에 퇴근하세요. 그분은 잊으셔도 됩니다."));
                else if (Flag("toldArin4"))
                    yield return Say("jang", L("And your message to the young lady. I'm afraid that one got lost on the way.", "여자친구분한테 쓰신 문자요. 아쉽지만 그건 가다가 없어졌네요."));
            }
            SetPhoneAway(true);
            Sfx.Play(Sfx.DrawerClose, 0.8f);
            yield return Say(null, L("The lid shuts. The key goes back on the ribbon round his neck.", "뚜껑이 닫힌다. 열쇠는 그의 목걸이 끈으로 돌아간다."));
            ev.Move(stage.Mark("eye_phonebox_fl"), StoryCamera.Below(jang.Face, stage.Mark("eye_phonebox_fl")), 1.1f, StoryCamera.PersonFov);
            yield return Say("jang", L("Three things. You read what's on the card. Nobody cries on the line, except them. And I listen to all of it.", "세 가지만요. 카드에 있는 대로 읽으세요. 통화 중에 우는 건 저쪽만 됩니다. 그리고 전부 제가 같이 듣습니다."));
            yield return Say("jang", L("What's in red, you never say. That's all. You'll be surprised how easy it is.", "빨간 글씨는 절대 말하지 마시고요. 그게 다예요. 얼마나 쉬운지 놀라실 겁니다."));

            // Booth five.
            var cha = stage.Actor("cha_seat");
            var beside = stage.BesideCha;
            yield return Walk(beside, StoryCamera.Below(cha.Face, beside), 2.4f, 5, 54f);
            yield return Say(null, L("In booth five sits a suit jacket, a burgundy tie, and under the desk a pair of tracksuit bottoms and bath slippers.", "5번 자리에는 양복 재킷과 자주색 넥타이가 앉아 있다. 책상 밑은 트레이닝 바지에 욕실 슬리퍼다."));
            yield return Say("boothcha", L("This is the Prosecutors' Office, madam. Please don't cry. It only makes the statement longer.", "검찰청입니다, 선생님. 울지 마십시오. 조서만 길어집니다."), body: "cha_seat");
            cha.Appear(stage.Mark("cha_fl"), true, facing: 20f);
            if (Flag("namedCha"))
            {
                yield return Say("boothcha", sawMotel
                    ? L("...You. At lunch. How did you know about the charger? I only ever say that at the very end.", "…너구나. 점심때. 충전기 얘기는 어떻게 알았어? 그건 맨 마지막에만 하는 말인데.")
                    : L("...You. At lunch. How did you know about room 304? I hadn't even got to the motel.", "…너구나. 점심때. 304호는 어떻게 알았어? 모텔 얘기는 꺼내지도 않았는데."), body: "cha_seat");
                yield return Say("think", satInMotel
                    ? L("Prosecutor Cha Seunghyun. I sat in a motel room once because that voice told me to.", "차승현 검사. 저 목소리가 시키는 대로 모텔 방에 앉아 있었던 적이 있다.")
                    : sawMotel ? L("Prosecutor Cha Seunghyun. I went as far as a motel door once because that voice told me to.", "차승현 검사. 저 목소리가 시키는 대로 모텔 문 앞까지 간 적이 있다.")
                    : L("Prosecutor Cha Seunghyun. That voice once kept my mother in a motel room.", "차승현 검사. 저 목소리가 엄마를 모텔 방에 가둬 둔 적이 있다."));
            }
            else
            {
                yield return Say("boothcha", L("Ah. Lunchtime. You hung up before I'd even got to the arrest warrant.", "아, 점심때 그 친구. 구속 영장 얘기는 꺼내지도 못했는데 끊더라."), body: "cha_seat");
                yield return Say("think", L("Prosecutor Cha Seunghyun. In bath slippers.", "차승현 검사. 욕실 슬리퍼를 신고 있다."));
            }
        }

        /// <summary>His phone lies in a cash box with a key: it cannot be taken out of the pocket.</summary>
        void SetPhoneAway(bool away)
        {
            if (away)
                ui.PhoneView.Raise(false);
            ui.PhoneView.Away = away;
            if (away)
                ui.Hud.SetHints("Space  next", "Drag  look");
            else
                ui.Hud.SetHints("Space  next", "Drag  look", "Tab  phone");
        }

        // ---------------------------------------------------------------- 18:00 booth six: room 305

        IEnumerator RoomThreeOhFive()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            patienceFull = FullPatience;
            patience = FullPatience - (Listening ? 1 : 0);
            yield return Beat(3, StoryPlace.Floor, "eye_booth6", "booth6", () =>
            {
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.4f);
                PeopleOnTheFloor();
                jang.Appear(stage.Mark("jang_booth6"), true);
            });
            yield return Say(null, L("Booth six. A desk, a headset, a paper cup of water. On a little stand, like the menu in a coffee shop, the first card.", "6번 자리. 책상, 헤드셋, 종이컵에 담긴 물. 그리고 카페 메뉴처럼 작은 받침대에 꽂힌 첫 번째 카드."));
            LookUp("jang");
            yield return Say("jang", L("We begin with something kind. She only wants to hear that she's doing well.", "좋은 일부터 시작하죠. 잘하고 있다는 말만 들으면 되는 아가씨예요."));
            yield return Paper(StoryCallCard.Whole(StoryContent.CardHayoung()));
            Desk();
            yield return Say("think", knowsRoom305
                ? L("Room 305. I've stood outside that door. I know how she sounds when she's trying not to.", "305호. 나는 그 문 앞에 서 본 적이 있다. 안 우는 척할 때 어떤 소리가 나는지도 안다.")
                : L("Somebody is sitting in a motel room because of this card.", "이 카드 한 장 때문에 누군가 모텔 방에 앉아 있다."));
            yield return Say("think", L("And the red line. They write down what they're afraid of.", "그리고 빨간 글씨. 자기들이 무서워하는 걸 적어 둔 거다."));
            PutCard(StoryContent.CardHayoung());
            Sfx.Play(Sfx.Handset);
            yield return Say("hayoungphone", L("Eighteen hundred. I'm alone. Nobody has contacted me.", "18시. 혼자 있습니다. 아무도 연락하지 않았습니다."));
            bool asked = false;
            while (true)
            {
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text, int change)
                {
                    keys.Add(key);
                    answers.Add(new Answer(text, change));
                }
                Can("script", L("\"Well done. Stay in the room. One more day.\"", "\"잘하고 계십니다. 방에 계세요. 하루만 더요.\""), 5);
                if (!asked)
                    Can("eaten", L("\"Have you eaten today?\"", "\"오늘 뭐 좀 드셨어요?\""), 0);
                Can("water", L("\"You may fetch some water. Take the lift, please, not the stairs.\"", "\"물은 가지러 가셔도 됩니다. 계단 말고 엘리베이터로요.\""), -10);
                Can("open", L("\"It's a lie. Nobody is investigating you. Go home!\"", "\"다 거짓말이에요. 수사 같은 거 없어요. 집에 가세요!\""), 5);
                yield return ChooseNamed("hayoung4", answers.ToArray());
                string key = keys[choice];
                if (key == "eaten")
                {
                    asked = true;
                    yield return Say("hayoungphone", L("...Half a rice ball. Yesterday. Is that allowed?", "…어제 삼각김밥 반 개요. 그래도 되는 거죠?"));
                    LookUp("jang");
                    yield return Say("jang", L("Oh, that's good. Kindness. She'll trust us for another week.", "오, 좋은데요. 친절하게. 일주일은 더 믿겠어요."));
                    Desk();
                    continue;
                }
                if (key == "script")
                {
                    flags["hayoungStays"] = true;
                    yield return Say("hayoungphone", L("Yes. Thank you, sir. Thank you.", "네. 감사합니다. 감사합니다."));
                    Sfx.Play(Sfx.HangUp, 0.5f);
                    yield return Say("think", L("She thanked me.", "나한테 고맙다고 했다."));
                }
                else if (key == "water")
                {
                    flags["hayoungSaved"] = true;
                    card.RingNever();
                    Sfx.Play(Sfx.Pen);
                    yield return Say("hayoungphone", L("The lift? He said never the lift. ...Thank you, sir.", "엘리베이터요? 절대 타지 말라고 하셨는데. …감사합니다."));
                    yield return Say(null, L("A door, and slippers on a carpet. Then she stands still for a long time, the way people do when they're reading.", "문소리, 그리고 카펫 위의 슬리퍼 소리. 그러다 한참 동안 멈춰 선다. 뭔가를 읽는 사람처럼."));
                    Sfx.Play(Sfx.HangUp, 0.5f);
                    Tire(1);
                    LookUp("jang");
                    yield return Say("jang", L("The lift, Mr. Han.", "엘리베이터라고 하셨네요, 한도윤 씨."));
                    yield return Say("doyun", L("She sounded thirsty.", "목이 많이 마른 것 같아서요."));
                    yield return Say(null, L("He looks at you over his glasses, and then he writes something down.", "그가 안경 너머로 너를 본다. 그러고는 뭔가를 적는다."));
                }
                else
                {
                    flags["hayoungWarned"] = true;
                    Sfx.Play(Sfx.Click);
                    Tire(2);
                    yield return Say(null, L("The line goes dead in your ear. Beside you, booth five has already picked her up.", "귓가의 소리가 뚝 끊긴다. 옆의 5번 자리가 벌써 전화를 이어받았다."));
                    stage.View.See(stage.Actor("cha_seat").Face, 0.9f, StoryCamera.PersonFov);
                    yield return Say("boothcha", L("Room 305? That was a test. You very nearly failed it.", "305호? 방금 건 시험이었습니다. 하마터면 떨어질 뻔했어요."), body: "cha_seat");
                    LookUp("jang");
                    yield return Say("jang", L("They all do that once. She believes us more now, not less. Please don't do it twice.", "다들 한 번은 그래요. 그러면 저쪽은 저희를 더 믿습니다. 두 번은 하지 마세요."));
                }
                break;
            }
            TakeCard();
            // She sits beyond booth five: he leans back until he sees her.
            ev.Move(stage.BesideCha + new Vector3(0.2f, 0.06f, -0.2f), stage.Mark("desk_a") + Vector3.up * 1.05f, 1.5f, 52f);
            yield return Say("deskwoman", L("Fraud reporting centre, good evening. Yes, sir. You did the right thing to ring us.", "네, 보이스피싱 신고센터입니다. 네, 선생님. 전화 잘 주셨어요."));
            yield return Say("think", Flag("falsePolice") || Flag("app")
                ? L("That's who answers when a phone with their app on it rings 112.", "그 앱이 깔린 폰으로 112를 누르면, 저 사람이 받는다.")
                : L("There's no fraud reporting centre on the fourth floor. There's only her.", "4층에 신고센터 같은 건 없다. 저 사람이 있을 뿐이다."));
        }

        // ---------------------------------------------------------------- 18:40 Mr. Baek and his kimchi fridge

        /// <summary>The line in his own voice the police will play to him at the end of the evening.</summary>
        string recorded;

        IEnumerator MrBaek()
        {
            var jang = stage.Actor("jang");
            yield return Dark("18:40", "", () =>
            {
                PeopleOnTheFloor();
                jang.Appear(stage.Mark("jang_booth6"), true);
                stage.View.Cut(stage.Mark("eye_booth6"), StoryCamera.Below(jang.Face, stage.Mark("eye_booth6")), StoryCamera.PersonFov);
            });
            yield return Say("jang", L("A grandfather. We told him on Tuesday that his bank is robbing him. Since then we're the only ones he trusts.", "할아버지 한 분이요. 화요일에 은행 직원이 돈을 빼 간다고 알려 드렸거든요. 그 뒤로는 저희만 믿으세요."));
            yield return Paper(StoryCallCard.Whole(StoryContent.CardBaek()));
            Desk();
            yield return Say("think", L("Seven o'clock. The neighbour brings his dinner. So I've got twenty minutes to keep an old man away from his own gate.", "7시. 옆집에서 저녁을 가져온다. 그러니까 20분 동안 할아버지를 대문에 못 가게 하면 된다."));
            PutCard(StoryContent.CardBaek(), true);
            Span("19:00", 20f);
            Sfx.Play(Sfx.Handset);
            yield return Say("baekphone", L("Yes? Wait, I'll turn the television down. Yes. Are you the young man from the Prosecutors' Office?", "예? 잠깐만, 텔레비전 좀 줄이고. 예. 검찰청 젊은 양반이오?"));
            // How far the money has come: out of the fridge, into the bag, to the gate.
            int step = 0, slow = 0;
            bool funeral = false, pen = false, counted = false, lostCount = false, bags = false, read = false, cut = false;
            recorded = L("\"Is the television off now, sir?\"", "\"텔레비전 끄셨어요, 어르신?\"");
            while (spanLeft > 0f && step < 3 && !cut)
            {
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text, int change = 0)
                {
                    keys.Add(key);
                    answers.Add(new Answer(text, change));
                }
                Can("script", step switch
                {
                    0 => L("\"Take the money out of the fridge, Mr. Baek.\"", "\"냉장고에서 돈을 꺼내세요, 어르신.\""),
                    1 => L("\"Put it in a bag.\"", "\"가방에 넣으세요.\""),
                    _ => L("\"Leave the bag by the gate, and go back inside.\"", "\"가방을 대문 옆에 두고 들어가세요.\""),
                }, 5);
                if (!counted)
                    Can("count", L("\"Count it first, please. Every note.\"", "\"먼저 세어 보세요. 한 장도 빠짐없이요.\""));
                else if (!lostCount)
                    Can("again", L("\"I lost count too. From the beginning, please.\"", "\"저도 놓쳤어요. 처음부터 다시요.\""));
                else if (!bags)
                    Can("bags", L("\"Not a plastic bag. A strong one. Two, one inside the other.\"", "\"비닐봉지 말고 튼튼한 걸로요. 두 장을 겹쳐서요.\""));
                if (!funeral)
                    Can("funeral", L("\"What are you saving it for?\"", "\"무슨 돈이에요, 어르신?\""));
                else if (!pen)
                    Can("pen", L("\"Fetch a pen. I'll give you your case number.\"", "\"펜 좀 가져오세요. 사건 번호를 불러 드릴게요.\""));
                else if (!read)
                    Can("read", L("\"Now read the number back to me. Slowly.\"", "\"이제 번호를 다시 읽어 주세요. 천천히요.\""));
                Can("open", L("\"We're thieves, Mr. Baek. Hang up!\"", "\"어르신, 저희 도둑이에요. 끊으세요!\""), 5);
                yield return ChooseNamed("baek4", answers.ToArray());
                string key = keys[choice];
                switch (key)
                {
                    case "script":
                        recorded = answers[choice].text;
                        step++;
                        switch (step)
                        {
                            case 1:
                                yield return Say("baekphone", L("It's very cold, this money. Thirty bundles. It smells of radish.", "돈이 아주 차갑소. 서른 다발이오. 무김치 냄새가 나네."));
                                break;
                            case 2:
                                yield return Say("baekphone", L("In the bag from the bakery. It says thank you on it.", "빵집 봉투에 넣었소. 감사합니다, 라고 적혀 있구먼."));
                                break;
                            default:
                                yield return Say("baekphone", L("It's by the gate. ...Do I get a receipt?", "대문 옆에 뒀소. …영수증은 주는 거요?"));
                                break;
                        }
                        Spent(4f);
                        break;
                    case "count":
                        counted = true;
                        slow++;
                        yield return Say("baekphone", L("Every note? My eyes aren't what they were. One. Two. Three. Four...", "한 장씩? 눈이 예전 같지 않은데. 하나. 둘. 셋. 넷…"));
                        Spent(8f);
                        Tire(1);
                        if (spanLeft > 0f)
                            yield return Say("jang", L("He's had that money for nine years, Mr. Han. He knows how much it is.", "9년 모은 돈이에요, 한도윤 씨. 얼만지는 어르신이 아십니다."));
                        break;
                    case "again":
                        lostCount = true;
                        slow++;
                        yield return Say("baekphone", L("From the beginning. You're a careful boy. My son was careful too. One. Two...", "처음부터. 꼼꼼한 총각이네. 우리 아들도 꼼꼼했는데. 하나. 둘…"));
                        Spent(7f);
                        Tire(1);
                        break;
                    case "bags":
                        bags = true;
                        slow++;
                        yield return Say("baekphone", L("Two bags. There's one in the shed. Don't go away.", "두 장이라. 하나는 광에 있소. 끊지 말고 기다려요."));
                        Spent(6f);
                        Tire(1);
                        break;
                    case "funeral":
                        funeral = true;
                        yield return Say("baekphone", L("For my funeral. So that nobody has to pay for it. There isn't anybody, you see.", "내 장례비요. 남한테 신세 안 지려고. 뭐, 남이랄 것도 없지만."));
                        Sfx.Play(Sfx.Heart, 0.7f);
                        yield return Say(null, L("Jang doesn't write anything down. For a moment nobody in the room is talking.", "장 팀장은 아무것도 적지 않는다. 잠깐, 사무실 안이 조용하다."));
                        Spent(3f);
                        break;
                    case "pen":
                        pen = true;
                        slow++;
                        yield return Say("baekphone", L("A pen. She always kept them in the... no. No. Here it is. No, that's a thermometer.", "펜이라. 집사람이 늘 여기… 아니네. 아니고. 여기 있다. 아니, 이건 체온계네."));
                        Spent(6f);
                        Tire(1);
                        break;
                    case "read":
                        read = true;
                        slow++;
                        yield return Say("baekphone", L("Two, zero, two, six... is that a seven or a one? I'll fetch my other glasses.", "이, 공, 이, 육… 이게 칠이오, 일이오? 다른 안경 좀 가져오리다."));
                        Spent(6f);
                        Tire(1);
                        break;
                    default:
                        cut = true;
                        flags["baekWarned"] = true;
                        Sfx.Play(Sfx.Click);
                        Tire(2);
                        break;
                }
                if (slow == 2 && key != "script" && spanLeft > 0f && patience > 0)
                {
                    slow++;
                    LookUp("jang");
                    yield return Say("jang", L("You're very thorough.", "참 꼼꼼하시네요."));
                    Desk();
                }
                if (patience <= 0 && spanLeft > 0f && step < 3)
                    cut = true;
            }
            ui.Hud.Deadline.Show(false);
            // At seven she is at the gate, and so may the bag be: then she finds it there.
            bool atTheGate = step >= 3;
            if (spanLeft <= 0f && !cut)
            {
                // Seven o'clock.
                flags["baekSaved"] = true;
                Clock("19:00");
                card?.RingNever();
                Chaos(-10, "kept Mr. Baek talking until seven");
                Sfx.Play(Sfx.Knock, 0.5f);
                yield return Say(null, atTheGate
                    ? L("In your ear somebody knocks, far away. A woman's voice: \"Mr. Baek? It's only me! Who's left a bag of money out by the gate?\"", "귓속 멀리서 문 두드리는 소리가 난다. 여자 목소리다. \"할아버지, 저예요! 대문 앞에 웬 돈 가방이에요?\"")
                    : L("In your ear somebody knocks, far away. A woman's voice: \"Mr. Baek? It's only me! I've made too much stew again. Why's the fridge open?\"", "귓속 멀리서 문 두드리는 소리가 난다. 여자 목소리다. \"할아버지, 저예요! 찌개를 또 많이 끓였네. 냉장고는 왜 열어 두셨어요?\""));
                yield return Say("baekphone", L("That's Mrs. Jo. She'll want to know who I'm talking to. Who shall I say?", "옆집 조 씨 아주머니구먼. 누구랑 통화하냐는데, 누구라고 하면 되오?"));
                Sfx.Play(Sfx.HangUp, 0.5f);
                yield return Say("think", L("Seven on the dot. God bless Mrs. Jo's stew.", "정각 7시. 조 씨 아주머니의 찌개가 살렸다."));
                LookUp("jang");
                yield return Say("jang", L("What a pity. And it even says so on the card.", "아깝네요. 카드에 적혀 있기까지 했는데."));
            }
            else
            {
                if (cut)
                {
                    yield return Say(null, L("A click, and the old man is gone from your ear. Booth five has him.", "딸깍, 하고 할아버지가 귀에서 사라진다. 5번 자리가 이어받았다."));
                    stage.View.See(stage.Actor("cha_seat").Face, 0.9f, StoryCamera.PersonFov);
                    yield return Say("boothcha", L("Mr. Baek, this is Prosecutor Cha. My assistant isn't well. Now, where were we? The gate.", "어르신, 차승현 검사입니다. 직원이 몸이 안 좋아서요. 어디까지 하셨죠? 대문 앞이요."), body: "cha_seat");
                }
                if (Flag("boyWarned"))
                {
                    // Nobody comes for the bag.
                    flags["baekSaved"] = flags["boyRefused"] = true;
                    LookUp("jang");
                    yield return Say("jang", L("The boy isn't answering. The bag's been out there for ten minutes and nobody's fetching it.", "그 친구가 전화를 안 받네요. 가방이 10분째 나와 있는데 가지러 가는 사람이 없어요."));
                    yield return Say("think", L("He's walked away. He really did it.", "그 애가 정말로 그만뒀다."));
                    Chaos(-5, "the boy did not fetch the bag");
                }
                else
                {
                    flags["baekBag"] = true;
                    yield return TheBell();
                    Chaos(10, "Mr. Baek's bag is gone");
                    yield return Say(null, L("Somebody rings a little brass bell by the whiteboard, and the whole room claps. For you.", "누군가 화이트보드 옆의 작은 놋쇠 종을 친다. 사무실 사람들이 다 같이 손뼉을 친다. 너에게."));
                    yield return Say("think", L("Thirty million. His whole funeral.", "3,000만 원. 그분의 장례비 전부다."));
                }
            }
            TakeCard();
        }

        // ---------------------------------------------------------------- 19:10 twelve minutes

        IEnumerator TwelveMinutes()
        {
            var jang = stage.Actor("jang");
            Clock("19:10");
            LookUp("jang");
            yield return Say("jang", L("Ten past seven. Twelve minutes for everybody. There are noodles.", "7시 10분. 다들 12분 쉬겠습니다. 라면 있어요."));
            jang.WalkTo(stage.Mark("jangdesk_fl") + new Vector3(-1.6f, 0f, 0.9f));
            jang.Watch(stage.Mark("phonebox_fl"));
            stage.View.Move(stage.Mark("eye_corner_fl"), stage.Mark("corner_fl"), 1.8f, 62f);
            music.SetTension(0.25f);
            Span("19:22", 12f);
            yield return Errands("break4", L("Sit down again", "자리로 돌아간다"), "eye_corner_fl", "corner_fl", OnTheBreak);
            yield return Dark("19:22", "", () =>
            {
                PeopleOnTheFloor();
                jang.Appear(stage.Mark("jang_booth6"), true);
                stage.View.Cut(stage.Mark("eye_booth6"), stage.Mark("booth6") + new Vector3(0.1f, 0.26f, 0.3f), 58f);
            });
            yield return Say(null, L("Four more calls. Two wrong numbers, a man who only wanted to shout at somebody, and a woman who said \"which account?\" and hung up.", "네 통을 더 건다. 두 통은 결번, 한 통은 그저 누구한테든 소리치고 싶은 남자. 마지막 여자는 \"무슨 계좌요?\" 하더니 바로 끊는다."));
            yield return Say("think", L("I'd have liked to shake her hand.", "그 여자하고 악수라도 하고 싶었다."));
            patience = Mathf.Min(patienceFull, Mathf.Max(2, patience) + (Flag("chaAlly") ? 1 : 0));
        }

        IEnumerable<Errand> OnTheBreak()
        {
            var ev = stage.View;
            yield return new Errand { key = "board", thing = "board_fl", prompt = L("The whiteboard", "화이트보드"), minutes = 2f, act = Board };
            yield return new Errand { key = "file", thing = "PROP_OwnFile", prompt = L("A drawer with names", "이름이 적힌 서랍"), minutes = 3f, act = OwnFile };
            yield return new Errand { key = "voice", thing = "voicedesk_fl", prompt = L("The desk with the microphone", "마이크가 있는 책상"), minutes = 3f, act = VoiceDesk };
            yield return new Errand { key = "set", thing = "video_fl", prompt = L("The Prosecutors' Office", "검찰청"), minutes = 2f, act = VideoSet };
            yield return new Errand { key = "window", thing = "window_fl", prompt = L("A tear in the newspaper", "신문지의 찢어진 틈"), minutes = 1f, act = Window };
            yield return new Errand { key = "cha", thing = "cha_fl", at = stage.Actor("cha_seat").Face, prompt = L("Booth five, and his noodles", "라면 먹는 5번 자리"), minutes = 3f, act = BoothFive };
            yield return new Errand { key = "box", thing = "PROP_PhoneBox", prompt = L("The box with the phones", "전화기 상자"), minutes = 1f, act = PhoneBox };
            yield return new Errand { key = "backdoor", thing = "backdoor_fl", prompt = L("The back door", "뒷문"), minutes = 1f, act = BackDoor };

            IEnumerator Board()
            {
                flags["sawBoard"] = true;
                yield return Walk("eye_board_fl", "board_fl", 1f, 1, 54f);
                yield return Say(null, L("Today, in tidy handwriting: a time, a name, a sum, a booth. One ticked, one crossed out. Somebody has drawn a little sun beside tonight's goal.", "\"오늘\"이라고 단정하게 적혀 있다. 시간, 이름, 금액, 자리. 하나는 체크, 하나는 줄이 그어져 있다. 목표 금액 옆에는 누가 작은 해를 그려 놓았다."));
                yield return Say("think", L("20:30, Shin, five million, booth six. Circled twice. That's Arin. That's me.", "20시 30분, 신, 500만 원, 6번. 동그라미가 두 번. 아린이다. 그리고 6번은 나다."));
            }

            IEnumerator OwnFile()
            {
                flags["sawFile"] = true;
                yield return Walk("eye_files_fl", "files_fl", 2f, 5, 50f);
                yield return Say(null, L("Grey cabinets, hundreds of cream-coloured folders. One is sticking out. It has your name on it.", "회색 캐비닛 안에 크림색 서류철이 수백 개다. 하나가 삐져나와 있다. 네 이름이 적혀 있다."));
                yield return Paper(StoryCallCard.Whole(StoryContent.CardDoyun()));
                yield return Say("think", L("\"Never asks anybody for help.\" You can't read that off a bank statement. Somebody told them.", "\"누구에게도 도와 달라고 하지 않는다.\" 통장만 봐서는 알 수 없는 얘기다. 누가 말해 준 거다."));
                yield return Say("think", L("Source 2. Source 7. Two people who know me are a number in here.", "2번 제보. 7번 제보. 나를 아는 사람 둘이 여기선 번호다."));
            }

            IEnumerator VoiceDesk()
            {
                flags["minutes41"] = true;
                yield return Walk("eye_voicedesk_fl", "voicedesk_fl", 2f, 5, 48f);
                yield return Say(null, L("Two voices on the screen, cut up like fish. HAN SIWOO 03:12. HAN DOYUN 41:07.", "화면에 목소리 두 개가 생선처럼 토막 나 있다. 한시우 03:12. 한도윤 41:07."));
                yield return Say("think", L("Three minutes is that survey. But forty-one? Who have I ever talked to for forty-one minutes?", "3분은 그 설문이다. 그런데 41분? 내가 누구한테 41분이나 떠든 적이 있지?"));
            }

            IEnumerator VideoSet()
            {
                flags["sawSet"] = true;
                yield return Walk("eye_video_fl", "video_fl", 1.8f, 4, 56f);
                yield return Say(null, L("The Prosecutors' Office is a curtain on a rail. The flag stands in a bucket of sand, and there's tape on the carpet for the chair.", "검찰청은 봉에 걸린 커튼 한 장이다. 깃발은 모래 양동이에 꽂혀 있고, 카펫에는 의자 자리를 표시한 테이프가 붙어 있다."));
                yield return Say("think", L("I was afraid of a curtain.", "나는 커튼을 무서워했던 거다."));
            }

            IEnumerator Window()
            {
                flags["sawWindow"] = true;
                yield return Walk("eye_window_fl", "window_fl", 1.8f, 4, 54f);
                ev.Move(stage.Mark("eye_hole_fl"), stage.Mark("pastaview_fl"), 1.2f, 46f);
                yield return Say(null, L("Somebody has torn a hole in yesterday's news, just big enough for one eye. Across the road, a green awning and a string of bulbs.", "누가 어제 신문에 구멍을 뚫어 놓았다. 눈 하나 댈 만한 크기다. 길 건너로 초록 차양과 줄 전구가 보인다."));
                yield return Say("think", Flag("sawPasta")
                    ? L("Our table. If she sat there now, she could see this window.", "우리 자리다. 지금 아린이가 저기 앉아 있으면 이 창문이 보일 텐데.")
                    : L("Pasta Moa. That's the place Arin booked for tomorrow. It's right there.", "파스타 모아. 아린이가 내일 예약한 데다. 바로 저기 있다."));
            }

            IEnumerator PhoneBox()
            {
                flags["sawBox"] = true;
                yield return Walk("eye_phonebox_fl", "phonebox_fl", 1.9f, 4, 50f);
                yield return Say(null, L("Six phones stand in a row under the wire lid. One of them lights up: Mom. Nobody here looks round. They've all seen it light up before.", "철망 뚜껑 아래 전화기 여섯 대가 나란히 서 있다. 하나에 불이 들어온다. 엄마. 아무도 돌아보지 않는다. 다들 여러 번 본 것이다."));
            }

            IEnumerator BackDoor()
            {
                flags["sawBackDoor"] = true;
                yield return Walk("eye_backdoor_fl", "backdoor_fl", 1.9f, 4, 54f);
                yield return Say(null, L("A green sign says EXIT. Under it, a chain as thick as your thumb, and a padlock.", "초록 표지판에 비상구라고 적혀 있다. 그 밑에 엄지손가락만 한 쇠사슬과 자물쇠가 걸려 있다."));
                yield return Say("think", L("It isn't to keep anybody out.", "누굴 못 들어오게 하려는 게 아니다."));
            }
        }

        IEnumerator BoothFive()
        {
            var cha = stage.Actor("cha_seat");
            var beside = stage.BesideCha;
            cha.Appear(stage.Mark("cha_fl"), true, facing: 24f);
            yield return Walk(beside, StoryCamera.Below(cha.Face, beside), 1.4f, 3, 52f);
            yield return Say("boothcha", L("Want some? It's only noodles, it isn't evidence.", "먹을래? 라면이야, 증거 아니고."), body: "cha_seat");
            yield return ChooseNamed("cha4",
                new Answer(L("\"How much do you owe?\"", "\"빚이 얼마예요?\""), -5),
                new Answer(L("\"How do you sleep?\"", "\"잠은 잘 옵니까?\"")),
                new Answer(L("\"They'll catch you, you know.\"", "\"언젠가 잡혀요.\"")));
            switch (choice)
            {
                case 0:
                    flags["chaAlly"] = true;
                    yield return Say("boothcha", L("...Nobody's asked me that here. Fourteen million. It was eight when I came. They charge me for the chair.", "…여기서 그거 물어본 사람 네가 처음이다. 1,400만. 올 때는 800이었어. 의자값까지 받더라."), body: "cha_seat");
                    yield return Say("doyun", L("Mine was thirty-eight. It wasn't even mine.", "저는 3,800이에요. 제 빚도 아니었고요."));
                    yield return Say("boothcha", L("I sold insurance for eleven years. I was good. People like a voice that sounds as if it has read the small print.", "보험만 11년 팔았어. 잘했지. 사람들은 약관 다 읽은 것 같은 목소리를 좋아하거든."), body: "cha_seat");
                    yield return Say("boothcha", L("Listen. When he plays with that key, he's stopped listening. You didn't get that from me.", "잘 들어. 팀장이 열쇠 만지작거리면 안 듣고 있는 거야. 나한테 들었다고 하지 마."), body: "cha_seat");
                    break;
                case 1:
                    yield return Say("boothcha", L("On my back. It's the slippers that give me trouble.", "똑바로 누워서. 불편한 건 이 슬리퍼지."), body: "cha_seat");
                    yield return Say(null, L("He laughs. Then he looks at his noodles for a while and doesn't eat them.", "그가 웃는다. 그러고는 라면을 한참 보기만 하고 먹지 않는다."));
                    break;
                default:
                    yield return Say("boothcha", L("Me, yes. You too, from six o'clock today. Him, no. It's always the voice they catch.", "나는 잡히지. 너도 오늘 6시부터는 그렇고. 저 사람은 안 잡혀. 잡히는 건 늘 목소리야."), body: "cha_seat");
                    break;
            }
        }
    }
}
