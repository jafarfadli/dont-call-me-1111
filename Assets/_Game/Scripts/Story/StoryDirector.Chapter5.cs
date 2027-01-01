using System.Collections;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Chapter 5's script, "Source 7": twenty past nine in the lane, and an evening to find out who has been talking. The
    /// lane, the board and half an hour on the telephone are here; the trap and what comes of it are in
    /// StoryDirector.Chapter5.Trap.cs.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>What chapter 4 left that happened after twenty past nine, and so has not happened; and what is no event at all.</summary>
        static readonly string[] AfterTwentyPastNine = { "rang112", "rangArin", "stopAsked", "arinRang112", "falsePolice4", "vanPlate", "told305", "owned", "deniedVoice", "played", "question" };

        /// <summary>He has read the van's plate once already, in an evening that is gone.</summary>
        bool knowsPlate;
        StoryBoard board;

        IEnumerator SourceSeven()
        {
            past = StoryPast.Of(4) ?? StoryPast.UsualFourth;
            foreach (string kept in past)
                if (!AfterTwentyPastNine.Contains(kept) && !kept.Contains("_"))
                    flags[kept] = true;
            question = Past("question_school") ? "school" : Past("question_debt") ? "debt" : "dad";
            flags["question"] = question;
            leaked = Past("leaked");
            ransomLost = StoryPast.Amount(past, "lost_");
            knowsPlate = Past("vanPlate");
            // She has been with his mother since five, unless she is standing in the lane by now.
            flags["arinWithMom"] = Flag("arinHome") && !Flag("arinKnowsWhere");
            chaos = 40 + (Flag("arinSent") ? 10 : 0) + (Listening ? 5 : 0) + (Flag("hayoungSaved") ? 0 : 5) - (Flag("arinUnderstood") ? 5 : 0) - (Flag("baekSaved") ? 5 : 0);
            bar.SetChaos(chaos, false);
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} past {string.Join(" ", past)}");
            yield return OneMinuteInTheLane();
            yield return ComeForward();
            yield return TheStocktake();
            yield return HalfAnHour();
            yield return TwoGates();
            yield return HeRings();
            yield return TheCatch();
            yield return NumberSeven();
            yield return Headlights();
            yield return WhoDrives();
            yield return ThirteenMinutesTo();
            EndSourceSeven();
        }

        /// <summary>The phone as he gets it back from the box: chapter 4's evening is on it.</summary>
        void PhoneAtTwentyPastNine()
        {
            PhoneAtHalfPastFour();
            if (Flag("toldArin4"))
                Sent("arin", L("If I ring tonight, don't believe my voice. Even if it's really me. I'll explain.", "오늘 밤 내가 전화하면, 내 목소리를 믿지 마. 진짜 나라도. 나중에 설명할게."), "17:19");
            bank.Deposit(StoryContent.DayPay, L("DY CONSULTING", "DY컨설팅"), null, "21:14", quiet: true);
            ShowMoney();
            Clock("21:20");
        }

        /// <summary>He has written it himself, and it stands in the chat.</summary>
        void Sent(string thread, string text, string time)
        {
            Thread(thread, StoryContent.Name(thread), StoryContent.Portrait(thread) ?? "pt_unknown");
            chats.Append(thread, new ChatMessage { when = Loc.Today + " " + time, text = text, outgoing = true }, true);
        }

        /// <summary>He writes it now.</summary>
        IEnumerator Write(string thread, string text, string time)
        {
            if (GameClock.Parse(time) > GameClock.Minutes)
                Clock(time);
            Sent(thread, text, time);
            Sfx.Play(Sfx.Type, 0.7f);
            Log("reply", thread);
            yield return new WaitForSeconds(0.4f);
        }

        // ---------------------------------------------------------------- 21:20 the lane, for the second time

        IEnumerator OneMinuteInTheLane()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            yield return Beat(0, StoryPlace.StreetNight, "eye_van_str", "van_str", () =>
            {
                GoToTheVan();
                PhoneAtTwentyPastNine();
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.3f);
            });
            yield return Say(null, L("21:20. The same van, the same boxes, the same snow on the awning. Your wrists still feel the handcuffs.", "21시 20분. 같은 트럭, 같은 상자, 차양 위의 같은 눈. 손목에는 아직 수갑의 감촉이 남아 있다."));
            yield return Say("think", L("The calls are made. What's left is two and a half hours, and whatever I can find out in them.", "전화는 이미 다 걸었다. 남은 건 두 시간 반, 그리고 그 안에 알아낼 수 있는 것뿐이다."));
            if (Flag("ownFile"))
                yield return Say(null, L("In your coat is the folder with your name on it. On its back, in felt pen: SOURCES 2 AND 7.", "외투 속에는 네 이름이 적힌 서류철이 있다. 뒷면에 사인펜으로 적혀 있다. 2번, 7번 제보."));
            else
                yield return Say(null, L("On top of the nearest box lies a folder with your name on it. On its back, in felt pen: SOURCES 2 AND 7.", "가장 가까운 상자 위에 네 이름이 적힌 서류철이 있다. 뒷면에 사인펜으로 적혀 있다. 2번, 7번 제보."));
            yield return Say("think", L("Two is on Arin's card as well. Seven is only on mine.", "2번은 아린이 카드에도 있었다. 7번은 내 것에만 있다."));
            if (knowsPlate)
            {
                flags["plate5"] = true;
                yield return Say("think", L("And the van is Seoul 81, 3052. That I still know.", "그리고 트럭은 서울 81, 3052. 그건 아직 기억한다."));
            }
            yield return Say(null, L("Jang is counting the boxes. You've got one minute.", "장 팀장이 상자를 세고 있다. 1분쯤 있다."));
            var keys = new List<string>();
            var answers = new List<Answer>();
            void Can(string key, string text, int change)
            {
                keys.Add(key);
                answers.Add(new Answer(text, change));
            }
            Can("tag", L("Drop your keys into a box. Arin's tracker is on them", "상자에 열쇠를 떨어뜨린다. 아린이가 달아 준 위치 태그가 있다"), -5);
            if (!knowsPlate)
                Can("plate", L("Read the van's number plate", "트럭 번호판을 읽어 둔다"), -5);
            Can("jang", L("\"Who is number seven?\"", "\"7번이 누굽니까?\""), 0);
            yield return ChooseNamed("lane5", answers.ToArray());
            switch (keys[choice])
            {
                case "tag":
                    flags["tag"] = true;
                    Sfx.Play(Sfx.TagChirp, 0.6f);
                    yield return Say(null, L("A round cream-coloured tag, last winter's present, because you lose your keys twice a month. They fall between two headsets without a sound.", "크림색 동그란 태그. 한 달에 두 번씩 열쇠를 잃어버린다고 작년 겨울에 아린이가 준 선물이다. 헤드셋 두 개 사이로 소리 없이 떨어진다."));
                    yield return Say("think", L("For once I've lost them on purpose.", "일부러 잃어버리는 건 처음이다."));
                    break;
                case "plate":
                    flags["plate5"] = true;
                    ev.Move(stage.BeforeThePlate, stage.VanPlate, 1.4f, 34f);
                    yield return Say(null, L("Seoul 81, 3052. You say it to yourself four times, the way you learn a phone number.", "서울 81, 3052. 전화번호 외우듯이 속으로 네 번 되뇐다."));
                    break;
                default:
                    flags["askedJang"] = true;
                    ev.Move(stage.Mark("eye_van_str"), StoryCamera.Below(jang.Face, stage.Mark("eye_van_str")), 1.2f, StoryCamera.PersonFov);
                    jang.Watch(null);
                    yield return Say("jang", L("Seven? A nice boy. He's never once asked what it's for.", "7번이요? 착한 친구예요. 뭐에 쓰는지 한 번도 안 묻더라고요."));
                    yield return Say("think", L("A boy. Somebody I've known long enough for him to be asked about me.", "친구. 나에 대해 물어보면 대답할 수 있을 만큼 나를 아는 사람."));
                    break;
            }
            ev.Move(stage.Mark("eye_van_str"), StoryCamera.Below(jang.Face, stage.Mark("eye_van_str")), 1.2f, StoryCamera.PersonFov);
            jang.Watch(null);
            yield return Say("jang", L("Get some sleep, Mr. Han. I'll write to you where tomorrow is.", "푹 주무세요, 한도윤 씨. 내일 장소는 문자로 드릴게요."));
            yield return TheVanGoes();
            if (Flag("arinKnowsWhere"))
                yield return SomebodyBesideMom();
            else if (!Flag("arinSent"))
                yield return Message("arin", L("It's gone nine. Are you out of there? Just write \"yes\".", "9시 넘었어. 거기서 나왔어? \"응\"이라고만 써."), "21:22");
        }

        /// <summary>Arin has found the window. This time he knows what to ask her for.</summary>
        IEnumerator SomebodyBesideMom()
        {
            yield return ArinAcrossTheRoad();
            yield return Say("doyun", L("Go to Mom. Please. Somebody has to be beside her at thirteen minutes to midnight.", "엄마한테 가 줘. 부탁이야. 밤 11시 47분에 누가 엄마 옆에 있어야 돼."));
            yield return Say("arin", L("Why thirteen minutes to?", "왜 11시 47분인데?"), body: "arin_out");
            yield return ChooseNamed("mom47",
                new Answer(L("\"Because I've seen it.\"", "\"내가 봤으니까.\""), -5, true),
                new Answer(L("\"Because I'm asking you.\"", "\"내가 부탁하니까.\""), -5));
            yield return Say("arin", Flag("toldArin") || Flag("arinHome")
                ? L("...Twice in one day. In two years you never asked me once. I'm going.", "…하루에 두 번째네. 2년 동안은 한 번도 없더니. 갈게.")
                : L("...You've never asked me for anything. Not once in two years. I'm going.", "…너 나한테 뭐 부탁한 적 한 번도 없어. 2년 동안 한 번도. 갈게."), body: "arin_out");
            flags["arinWithMom"] = true;
            Leave("arin_out");
            stage.View.Move(stage.Mark("eye_lane_str"), stage.Mark("lane_str"), 1.3f, 56f);
        }

        // ---------------------------------------------------------------- 21:24 before anybody finds it

        IEnumerator ComeForward()
        {
            var ev = stage.View;
            Clock("21:24");
            ev.Move(stage.Mark("eye_lane_str"), stage.Mark("pasta_str"), 1.3f, 58f);
            yield return Say("think", L("Up there my name is on a lease. At half past eleven somebody finds it, and then I say \"I never saw it before\", like everybody does.", "저 위에는 내 이름으로 된 계약서가 있다. 11시 반에 누가 그걸 찾으면, 나는 \"처음 봅니다\"라고 할 것이다. 다들 그러듯이."));
            yield return ChooseNamed("forward5",
                new Answer(L("Ring Detective Ryu now, and tell him everything first", "지금 류 형사에게 전화해, 먼저 다 말한다"), -10, true),
                new Answer(L("Ring 112, and give no name", "112에 전화한다. 이름은 말하지 않는다")),
                new Answer(L("Ring nobody", "아무에게도 전화하지 않는다"), 5));
            int way = choice;
            if (way < 2 && Listening)
            {
                yield return Say("think", L("Not on this phone. Their app is still on it, and the woman in booth four answers for 112.", "이 폰으로는 안 된다. 그 앱이 아직 깔려 있다. 112를 눌러도 4번 자리 여자가 받는다."));
                RemoveCare();
                flags["borrowed"] = true;
                yield return Say(null, Flag("chaStays")
                    ? L("You delete it, and go up to the billiard hall to be sure. Booth five pushes the telephone across the counter to you. He chalks his cue and doesn't pretend not to listen.", "앱을 지우고, 그래도 혹시 몰라 당구장으로 올라간다. 5번 자리가 카운터 너머로 전화기를 밀어 준다. 큐에 초크를 바르면서, 안 듣는 척도 하지 않는다.")
                    : L("You delete it, and go up to the billiard hall to be sure. They let you use the telephone beside the chalk.", "앱을 지우고, 그래도 혹시 몰라 당구장으로 올라간다. 초크 옆에 있는 전화기를 빌려준다."));
            }
            else if (Listening)
            {
                RemoveCare();
                yield return Say("think", L("But the app goes. They've heard enough.", "그래도 앱은 지운다. 그만큼 들었으면 됐다."));
            }
            if (way == 0)
                yield return TellRyuFirst();
            else if (way == 1)
            {
                flags["anonymous5"] = true;
                yield return Say(null, L("\"Hanil Building, fourth floor. People who ring other people.\" When she asks for your name, you hang up.", "\"한일빌딩 4층이요. 사람들한테 전화하는 데예요.\" 이름을 묻자 끊는다."));
                yield return Say("think", L("Now they'll find the lease sooner. And nobody will have told them about it.", "이제 계약서가 더 빨리 발견될 거다. 아무도 미리 말해 주지 않은 채로."));
            }
            else
                yield return Say("think", L("First I find out who it was. Then I'll have something to say.", "누군지부터 알아낸다. 그래야 할 말이 생긴다."));
        }

        IEnumerator TellRyuFirst()
        {
            flags["cameForward"] = true;
            yield return Say(null, L("You ring the station's main line, and ask for him. It takes them four minutes to find him at home.", "경찰서 대표번호로 걸어 류 형사를 찾는다. 집에 있는 그를 연결하는 데 4분이 걸린다."));
            Clock("21:28");
            yield return Say("ryuphone", Flag("ryuCalled")
                ? L("Mr. Han. I told you: if they ring you, you don't go.", "한도윤 씨. 말씀드렸죠. 연락이 와도 가지 마시라고.")
                : L("Ryu. It's half past nine at night. Who is this?", "류 형사입니다. 밤 9시 반인데, 누구시죠?"));
            yield return Say("doyun", Flag("ryuCalled")
                ? L("I went. I made three calls for them. And on the fourth floor of the Hanil Building there's a lease with my signature on it. I've never seen it before.", "갔습니다. 그놈들 대신 전화를 세 통 걸었어요. 그리고 한일빌딩 4층에 제 서명이 있는 임대차 계약서가 있습니다. 저는 본 적도 없는 계약서예요.")
                : L("My name is Han Doyun. I made three calls for a scam ring tonight. And on the fourth floor of the Hanil Building there's a lease with my signature on it. I've never seen it before.", "한도윤이라고 합니다. 오늘 저녁에 보이스피싱 조직 대신 전화를 세 통 걸었어요. 그리고 한일빌딩 4층에 제 서명이 있는 임대차 계약서가 있습니다. 저는 본 적도 없는 계약서예요."));
            yield return Say("ryuphone", L("...You're telling me that before I've found it.", "…제가 찾기도 전에 그 말씀을 하시네요."));
            yield return Say("think", L("Last time I said it afterwards. It's the same sentence. It's worth ten times as much.", "지난번엔 들키고 나서 말했다. 똑같은 말인데, 값이 열 배는 다르다."));
            if (Flag("plate5"))
            {
                flags["vanTold"] = true;
                yield return Say("doyun", L("They left six minutes ago. A white van, Seoul 81, 3052.", "6분 전에 떠났어요. 흰 트럭, 서울 81, 3052요."));
                yield return Say("ryuphone", L("That I can use tonight. Hold on. ...All right. What else?", "그건 오늘 밤에 쓸 수 있겠네요. 잠시만요. …됐습니다. 또요?"));
            }
            if (!Flag("hayoungSaved"))
            {
                flags["told305"] = true;
                yield return Say("doyun", L("And Roma Motel, room 305. There's a student in there, waiting for my next call.", "그리고 로마모텔 305호요. 학생 하나가 제 다음 전화를 기다리고 있어요."));
                yield return Say("ryuphone", L("I'll send somebody round. In this snow that's two hours. If you can get her out sooner, do.", "사람을 보내겠습니다. 눈 때문에 두 시간은 걸려요. 더 빨리 나오게 할 수 있으면 그렇게 하세요."));
            }
            yield return Say("doyun", L("Somebody sold them my whole life. Somebody I know.", "누가 제 인생을 통째로 팔았어요. 제가 아는 사람이요."));
            yield return Say("ryuphone", L("I believe half of this, Mr. Han. Bring me that somebody, and I'll believe the rest.", "저는 절반쯤 믿습니다, 한도윤 씨. 그 사람을 데려오세요. 그럼 나머지도 믿죠."));
            Sfx.Play(Sfx.HangUp, 0.6f);
        }

        // ---------------------------------------------------------------- 21:40 the plant at night

        IEnumerator TheStocktake()
        {
            var ev = stage.View;
            var oh = stage.Actor("oh");
            yield return Beat(1, StoryPlace.BreakNight, "eye_night_br", "table_br", () =>
            {
                stage.SetLunch(true);
                oh.Appear(stage.Mark("oh_br"), true, watching: stage.Mark("counter"));
                music.SetTension(0.15f);
            });
            yield return Say(null, L("The plant is dark but for one tube. It's stocktaking night, and Manager Oh is counting gloves.", "형광등 하나만 켜진 공장. 재고 조사 날이라 오 반장이 장갑을 세고 있다."));
            oh.Watch(null);
            ev.See(oh.Face, 1f, StoryCamera.PersonFov);
            yield return Say("oh", L("You asked me for the afternoon. This isn't the afternoon.", "반차를 낸다며. 지금이 오후냐."));
            yield return Say("doyun", L("At ten to eight this morning somebody knew my mother was going to hospital. At seven I'd only told you.", "오늘 아침 7시 50분에 누가 엄마 병원 가시는 걸 알고 있었어요. 7시에 제가 말한 건 반장님뿐이었고요."));
            yield return Say("oh", L("And I told one person. Taemin, at five past, so that he'd cover for you. ...What's happened?", "나도 한 사람한테만 말했어. 태민이. 7시 5분에, 네 자리 좀 봐 달라고. …무슨 일이야?"));
            yield return ChooseNamed("oh5",
                new Answer(L("Tell him everything, from the beginning", "처음부터 전부 말한다"), -10),
                new Answer(L("\"Nothing. Just wondering.\"", "\"아니에요. 그냥 궁금해서요.\""), 5));
            if (choice == 0)
            {
                flags["ohKnows"] = true;
                Clock("21:49");
                yield return Say(null, L("It takes nine minutes. He doesn't interrupt once. Halfway through he gets up and puts the kettle on.", "9분이 걸린다. 반장은 한 번도 끼어들지 않는다. 중간에 일어나서 물을 올린다."));
                Sfx.Play(Sfx.Kettle, 0.6f);
                yield return Say("oh", L("At my last place one phone call took the wages of forty people. The girl in accounts had picked it up. She cried for a week, and nobody sat down beside her. Me neither.", "전에 다니던 데서 전화 한 통에 마흔 명 월급이 날아갔어. 경리 아가씨가 받은 전화였지. 일주일을 우는데 아무도 옆에 안 앉아 줬어. 나도."));
                // Beside him is where the picture does not reach: only the table is left in it.
                ev.Look(stage.Mark("table_br"), 1f, 50f);
                yield return new WaitForSeconds(0.5f);
                oh.Leave(true);
                yield return Say(null, L("He sets a mug of tea down in front of you, and sits down beside you.", "그가 네 앞에 차를 한 잔 놓는다. 그러고는 네 옆에 앉는다."));
            }
            else
            {
                Clock("21:44");
                yield return Say("oh", L("Doyun-ah. I've had thirty years of people lying to me on that line. You're not even good at it.", "도윤아. 내가 저 라인에서 거짓말만 30년을 들었다. 넌 소질도 없어."));
                Sfx.Play(Sfx.Kettle, 0.6f);
                yield return Say(null, L("He pushes a mug of tea over to you, and waits. So you tell him half. The half with Taemin in it.", "그가 차를 밀어 주고 기다린다. 그래서 절반만 말한다. 태민이가 나오는 절반만."));
            }
            yield return Say("oh", L("When a tool goes missing, I never ask who stole it. I write down who knew where it was.", "공구가 없어지면 난 누가 훔쳤냐고 안 물어. 어디 있는지 누가 알았나, 그것만 적지."));
            Clock("21:50");
            yield return Say("think", L("The red letter is still on the table. There's room on the back.", "빨간 독촉장이 아직 식탁 위에 있다. 뒷면은 비어 있다."));
            yield return TheBoard();
            oh.Appear(stage.Mark("oh_br"), true);
            yield return Say(null, L("Two names are left.", "두 이름이 남는다."));
            yield return Say("think", L("One of them has eaten at our table since I was nineteen. The other is the only person who ever said she could help us.", "한 명은 열아홉 살 때부터 우리 집에서 밥을 먹던 놈이다. 한 명은 우리를 도와주겠다고 말해 준 유일한 사람이다."));
            ev.See(oh.Face, 1f, StoryCamera.PersonFov);
            yield return Say("oh", L("Don't write to them yet. When you're angry, it shows. Give it half an hour, and spend it on the ones you needn't suspect.", "아직 연락하지 마. 화나서 쓴 글은 티가 나. 30분만 있다가 해. 그 30분은 의심 안 해도 되는 사람들한테 써."));
        }

        /// <summary>Who could have known? Until there are only two left who could have known it all.</summary>
        IEnumerator TheBoard()
        {
            boxWanted = false;
            var people = StoryContent.Suspects(Flag("toldArin") || Flag("arinHome"), Flag("arinKnowsMoney"), Flag("car"), Flag("app"), Flag("phoneHeard"));
            board = new StoryBoard(L("What they knew. And who could have known it?", "그쪽이 알고 있던 것. 누가 알 수 있었지?"),
                                   L("Whoever can't have known one of these is out. Start with the one you'd like to cross out first.", "하나라도 알 수 없었던 사람은 지운다. 제일 먼저 지우고 싶은 사람부터."),
                                   StoryContent.RingKnew, people);
            board.Root.RegisterCallback<UnityEngine.UIElements.ClickEvent>(e => pressed = true);
            ui.AddOverlay(board.Root);
            ui.HideHints = true;
            Sfx.Play(Sfx.Paper);
            Report("board");
            yield return new WaitForSeconds(0.5f);
            float since = 0f;
            pressed = false;
            while (true)
            {
                int key = Digit();
                if (key >= 0 && Free)
                    board.Pick(board.At, key);
                since = board.Done ? since + Time.deltaTime : 0f;
                if (since < 1.2f)
                    pressed = false;
                else if (pressed)
                    break;
                yield return null;
            }
            pressed = false;
            Log("board", $"missed {board.Missed}");
            flags["boardMissed"] = board.Missed.ToString();
            board.Root.RemoveFromHierarchy();
            board = null;
            ui.HideHints = false;
            Sfx.Play(Sfx.Paper, 0.7f);
        }

        /// <summary>Tests: one square of the board.</summary>
        public void OnBoard(int person, int fact) => board?.Pick(person, fact);

        // ---------------------------------------------------------------- 21:50 to 22:20: whoever is not on the list

        IEnumerator HalfAnHour()
        {
            music.SetTension(0.25f);
            Span("22:20", 30f);
            yield return Errands("night5", L("Drink your tea and wait", "차를 마시며 기다린다"), "eye_night_br", "table_br", WhoeverIsNotOnTheList);
            if (GameClock.Minutes < GameClock.Parse("22:20"))
                Clock("22:20");
        }

        IEnumerable<Errand> WhoeverIsNotOnTheList()
        {
            yield return new Errand
            {
                key = "hayoung", thing = "PROP_WallPhone", minutes = 6f, act = RingHayoung,
                prompt = Flag("hayoungSaved") ? L("Ring the Roma Motel: is Hayoung all right?", "로마모텔에 전화하기: 하영 씨는 괜찮나?") : L("Ring room 305. She's still in there", "305호에 전화하기. 아직 그 방에 있다"),
            };
            yield return new Errand { key = "mom", thing = "PROP_MyPhone", prompt = L("Ring Mom", "엄마에게 전화하기"), minutes = 5f, act = RingMom };
            if (!Flag("arinWithMom") || Flag("arinSent"))
                yield return new Errand
                {
                    key = "arin", thing = "door_br", minutes = 5f, act = RingArin,
                    prompt = Flag("arinSent") ? L("Step outside and ring Arin: the five million", "밖에 나가 아린에게 전화하기: 500만 원") : L("Step outside and ring Arin", "밖에 나가 아린에게 전화하기"),
                };
            yield return new Errand
            {
                key = "baek", thing = "PROP_RedLetter", minutes = 3f, act = RingBaek,
                prompt = Flag("baekSaved") ? L("Mr. Baek's number, off the card", "카드에서 본 백상호 씨 번호") : L("Mr. Baek's number. He's still waiting for a receipt", "백상호 씨 번호. 아직 영수증을 기다린다"),
            };
            if (Flag("nameList"))
                yield return new Errand
                {
                    key = "names", thing = "oh_br", at = stage.Actor("oh").Face, prompt = L("The thirty-one names: ring them, with Manager Oh", "서른한 명의 명단: 오 반장과 함께 전화하기"), minutes = 12f, act = ThirtyOneNames,
                };
            yield return new Errand { key = "papers", thing = "locker_br", at = stage.Mark("locker_br") + new Vector3(-0.1f, 0.75f, 0.35f), prompt = L("Your own locker: what you signed in November", "네 사물함: 11월에 서명한 서류들"), minutes = 4f, act = NovemberPapers };
            if (Flag("voiceStick"))
                yield return new Errand { key = "stick", thing = "clock", prompt = L("Listen to the stick, with one ear on that clock", "저 시계 소리와 비교하며 USB를 듣기"), minutes = 3f, act = ListenToTheStick };
            if (Flag("tag"))
                yield return new Errand { key = "tag", thing = "window_br", prompt = L("Where are your keys by now?", "열쇠는 지금 어디 있을까?"), minutes = 2f, act = WhereAreTheKeys };
        }

        /// <summary>He stands at the wall phone.</summary>
        IEnumerator AtTheWallPhone()
        {
            yield return Walk("eye_wallphone", "wallphone", 1.3f, 3, 54f);
            Sfx.Play(Sfx.Handset);
        }

        IEnumerator RingHayoung()
        {
            yield return AtTheWallPhone();
            if (Flag("hayoungSaved"))
            {
                yield return Say(null, L("The innkeeper puts you through at once. A girl's voice, and behind it the television at the front desk.", "모텔 주인이 바로 바꿔 준다. 여자 목소리, 그리고 그 뒤로 프런트의 TV 소리."));
                yield return Say("hayoungphone", L("You're the voice. The one who said, take the lift.", "그 목소리네요. 엘리베이터 타라고 한 사람."));
                yield return Say("doyun", L("I was reading off a card. I'm sorry.", "카드에 적힌 걸 읽고 있었어요. 미안해요."));
                yield return Say("hayoungphone", L("The lift wasn't on the card, though. Was it?", "엘리베이터는 카드에 없었죠?"));
                yield return Say("doyun", L("It was. In red. ...How did they know so much about you?", "있었어요. 빨간 글씨로요. …그 사람들은 하영 씨를 어떻게 그렇게 잘 알았을까요?"));
                flags["hayoungWitness"] = true;
                yield return Say("hayoungphone", L("A lady at my college, in October. Coffee vouchers, for a study about student loans. She asked who'd come and get me if something happened. I said, nobody. And she wrote that down.", "10월에 학교에 어떤 분이 왔었어요. 학자금 대출 연구라고, 커피 교환권도 주시고요. 무슨 일이 생기면 누가 데리러 오냐고 물으셨어요. 아무도 없다고 했더니, 그걸 적으시더라고요."));
                yield return Say("think", L("A lady. So before the telephone rings, somebody sits down with you first.", "여자분. 그러니까 전화가 오기 전에, 먼저 마주 앉는 사람이 있는 거다."));
            }
            else
            {
                yield return Say("hayoungphone", L("Already? ...Did I do something wrong?", "벌써요? …제가 뭐 잘못했나요?"));
                yield return Say("doyun", L("No. There's a poster beside the lift. Go and read it out to me. I'll stay on the line.", "아니요. 엘리베이터 옆에 포스터가 있어요. 가서 저한테 읽어 주세요. 안 끊고 있을게요."));
                yield return Say(null, L("A door. Slippers on a carpet. Somebody breathing, and then somebody reading, quite slowly.", "문소리. 카펫 위의 슬리퍼 소리. 숨소리. 그리고 누가 천천히 읽기 시작한다."));
                yield return Say("hayoungphone", L("\"No prosecutor... will ever tell you... to stay in a motel.\" ...Oh.", "\"어떤 검사도… 당신에게… 모텔에 있으라고 하지 않습니다.\" …아."));
                flags["hayoungSaved"] = true;
                flags["hayoungLate"] = true;
                Chaos(-10, "Hayoung read the poster");
                yield return Say(null, L("The lift bell. The innkeeper's voice: \"Come here, love. Sit down here by me.\"", "엘리베이터 도착음. 모텔 주인의 목소리. \"이리 와, 학생. 여기 내 옆에 앉아.\""));
                yield return Say("think", L("Nearly four hours late. But she did it herself.", "네 시간 가까이 늦었다. 그래도 자기 발로 나왔다."));
            }
            Sfx.Play(Sfx.HangUp, 0.6f);
        }

        IEnumerator RingMom()
        {
            stage.View.Look(stage.Mark("table_br"), 0.9f, 50f);
            // Arin has rung her since, if the call at half past eight was the copy's, or if he has taken back his own.
            if (Flag("arinHome") && (!Flag("arinSent") || Flag("stopped5")))
            {
                yield return Say("momphone", L("Doyun-ah? Is it really you this time? Arin has told me about half past eight.", "도윤아? 이번엔 진짜 너 맞지? 8시 반 전화 얘기, 아린이한테 다 들었어."));
                yield return Say("doyun", L("This time it's me.", "이번엔 나야."));
            }
            else
            {
                yield return Say("momphone", L("Doyun-ah? Where are you? It's so late.", "도윤아? 어디야? 시간이 이렇게 늦었는데."));
            }
            yield return Say("doyun", L("I'll be late. Mom, when Taemin's mother rang yesterday, what did she sound like?", "좀 늦어. 엄마, 어제 태민이 어머니가 전화하셨을 때, 말투가 어땠어?"));
            flags["motherCall"] = true;
            yield return Say("momphone", L("Oh, very polite. Like somebody on the news. ...Isn't Taemin's mother from Busan?", "아주 공손하셨지. 아나운서처럼. …그런데 태민이 엄마, 부산 분 아니니?"));
            yield return Say("think", L("She is. She says three words, and you know it.", "부산 분이다. 세 마디만 들어도 안다."));
            yield return ChooseNamed("mom5",
                new Answer(L("\"If I ring tonight: hang up, and ring my own number back.\"", "\"오늘 밤에 내가 전화하면, 끊고 내 번호로 다시 걸어.\""), -10, true),
                new Answer(L("\"If I ring tonight, ask me the question again.\"", "\"오늘 밤에 내가 전화하면, 그 질문을 또 해.\"")),
                new Answer(L("\"Don't pick up for anybody tonight.\"", "\"오늘 밤엔 아무 전화도 받지 마.\"")));
            switch (choice)
            {
                case 0:
                    flags["momReady"] = true;
                    yield return Say("momphone", L("Even if you're crying?", "네가 울고 있어도?"));
                    yield return Say("doyun", L("Then especially.", "그러면 더."));
                    yield return Say("momphone", L("Hang up, and ring you back. I can do that. I've done it once today.", "끊고, 다시 건다. 할 수 있어. 오늘 한 번 해 봤잖아."));
                    break;
                case 1:
                    flags["momAsks"] = true;
                    yield return Say("momphone", L("The question. Yes. I've got it written on my hand.", "그 질문. 그래. 엄마 손바닥에 적어 놨어."));
                    yield return Say("think", leaked ? L("Too late I remember that they've got the answer as well.", "말하고 나서야 생각난다. 그 답은 저쪽도 안다.") : L("It held once. They've had all day to work on it.", "한 번은 통했다. 하지만 저쪽도 하루 종일 연구했을 거다."));
                    break;
                default:
                    yield return Say("momphone", L("And if it's really you?", "진짜 너면 어떡해?"));
                    yield return Say(null, L("You have no answer to that. And she'll pick up. She always picks up.", "대답할 말이 없다. 그리고 엄마는 받을 것이다. 엄마는 늘 받으니까."));
                    break;
            }
            Sfx.Play(Sfx.HangUp, 0.5f);
        }

        IEnumerator RingArin()
        {
            yield return Walk("eye_door_br", "door_br", 1.3f, 3, 56f);
            if (Flag("arinSent"))
            {
                yield return Say("arinphone", L("Is it enough? Did it help?", "그걸로 됐어? 도움 됐어?"));
                yield return Say("doyun", L("It was a scam, Arin-ah. Ring your bank. Now. Say: payment stop.", "사기야, 아린아. 지금 은행에 전화해. 지급정지해 달라고 해."));
                yield return Say(null, L("For a second she says nothing. Then she hangs up on you, which is exactly right.", "1초쯤 아무 말이 없다. 그러고는 바로 끊는다. 그게 맞다."));
                flags["stopped5"] = true;
                Chaos(-5, "Arin stopped her payment");
                if (Flag("arinWithMom"))
                {
                    yield return Message("arin", L("They've stopped it. Most of it is still there. I'm at your mom's. She's making me eat.", "막았대. 거의 다 남아 있대. 나 어머니 옆에 있어. 자꾸 먹으래."), GameClock.Format(GameClock.Minutes + 4f));
                    yield return Say(null, L("\"They've stopped it. Most of it is still there. I'm at your mom's. She's making me eat.\"", "\"막았대. 거의 다 남아 있대. 나 어머니 옆에 있어. 자꾸 먹으래.\""));
                    yield break;
                }
                yield return Message("arin", L("They've stopped it. Most of it is still there. Where do you need me?", "막았대. 거의 다 남아 있대. 나 어디로 가면 돼?"), GameClock.Format(GameClock.Minutes + 4f));
                yield return Say(null, L("\"They've stopped it. Most of it is still there. Where do you need me?\"", "\"막았대. 거의 다 남아 있대. 나 어디로 가면 돼?\""));
                yield return Write("arin", L("With Mom. Please. I'll tell you everything there.", "엄마 옆에. 부탁해. 거기서 다 얘기할게."), GameClock.Format(GameClock.Minutes));
            }
            else
            {
                yield return Say("arinphone", L("Say something only you would say. ...Anything. Please.", "너만 할 수 있는 말 해 봐. …아무거나. 제발."));
                yield return Say("doyun", L("Six out of ten. The letters are back to front.", "10점 만점에 6점. 글자 다 뒤집혔어."));
                yield return Say("arinphone", L("...That's Siwoo's picture. It's you. Where are you?", "…시우 프사. 너 맞네. 지금 어디야?"));
                yield return Say("doyun", L("With Manager Oh. I'm all right. Will you go to Mom? Somebody should be beside her tonight.", "오 반장님이랑 있어. 난 괜찮아. 엄마한테 좀 가 줄래? 오늘 밤엔 누가 옆에 있어야 돼."));
                yield return Say("arinphone", Flag("toldArin")
                    ? L("That's twice in one day you've asked me for something. ...I'm already putting my shoes on.", "너 오늘 나한테 두 번 부탁했어. …나 벌써 신발 신고 있어.")
                    : L("You're asking me for something. ...I'm already putting my shoes on.", "너 지금 나한테 부탁한 거야. …나 벌써 신발 신고 있어."));
                Chaos(-5, "asked Arin for help");
            }
            flags["arinWithMom"] = true;
        }

        IEnumerator RingBaek()
        {
            yield return AtTheWallPhone();
            if (!Flag("baekSaved"))
            {
                yield return Say("baekphone", L("Is that the Prosecutors' Office? I've put it by the gate. Where do I get my receipt?", "검찰청이오? 대문 옆에 내놨는데. 영수증은 어디서 받소?"));
                yield return Say("doyun", L("That wasn't the Prosecutors' Office, sir. It was only me. Please ring 112. Tell them the whole of it.", "거기 검찰청 아니었습니다, 어르신. 그냥 저였어요. 112에 전화하세요. 전부 말씀하시고요."));
                yield return Say(null, L("It is quiet for a very long time. \"You had such a polite voice,\" he says.", "아주 오랫동안 아무 말이 없다. \"목소리가 참 공손했는데.\" 그가 말한다."));
                flags["baekTold"] = true;
                Chaos(-5, "told Mr. Baek");
            }
            else
            {
                yield return Say("baekphone", Flag("boyRefused")
                    ? L("You again? Nobody ever came for it, young man. My neighbour brought it back in.", "또 그 젊은이오? 아무도 안 가져갔소. 옆집 아주머니가 도로 들여놔 줬지.")
                    : L("You again? You kept me talking for twenty minutes, young man. My stew went cold.", "또 그 젊은이오? 20분이나 붙잡고 있어서 찌개가 다 식었소."));
            }
            yield return Say("doyun", L("Who knew about the kimchi fridge?", "김치냉장고 얘기는 누가 알고 있었어요?"));
            flags["formsLady"] = true;
            yield return Say("baekphone", L("Nobody. Well, the lady who does our forms at the seniors' centre. Free of charge. She gives us pine sweets.", "아무도 모르오. 아, 경로당에서 서류 봐 주는 선생님은 알겠구먼. 돈도 안 받소. 솔잎 사탕도 주고."));
            yield return Say("think", L("Forms. Somebody who helps with forms, and doesn't want anything for it.", "서류. 서류를 도와주고, 아무것도 안 받는 사람."));
            Sfx.Play(Sfx.HangUp, 0.6f);
        }

        IEnumerator ThirtyOneNames()
        {
            var oh = stage.Actor("oh");
            stage.View.See(oh.Face, 0.9f, StoryCamera.PersonFov);
            flags["namesRung"] = true;
            yield return Say(null, L("You tear the list in two. He takes the wall phone, you take yours.", "명단을 반으로 찢는다. 그는 벽 전화를, 너는 네 폰을 든다."));
            yield return Say("oh", L("Good evening. You don't know me. If your bank rings you tomorrow, hang up. Then ring your bank.", "안녕하세요. 저 모르실 겁니다. 내일 은행에서 전화 오면 끊으세요. 그러고 나서 은행에 직접 거세요."));
            Chaos(-10, "thirty-one people are warned");
            yield return Say(null, L("You do seventeen, he does fourteen. Nine of them hang up on you. That's good. That's exactly how it should be.", "너는 열일곱 명, 그는 열네 명. 아홉 명은 그냥 끊어 버린다. 좋은 일이다. 바로 그렇게 해야 한다."));
        }

        IEnumerator NovemberPapers()
        {
            stage.View.Move(stage.Mark("eye_locker_br") + new Vector3(0f, 0.25f, 0f), stage.Mark("locker_br") + new Vector3(0f, 0.7f, 0.35f), 1.2f, 54f);
            Sfx.Play(Sfx.LockerDoor, 0.7f);
            yield return Say(null, L("The hospital. Siwoo's trip. A parcel. The new contract. And the debt centre: consent to counselling, 3 November.", "병원. 시우 수학여행. 택배. 재계약서. 그리고 채무상담센터의 상담 동의서, 11월 3일."));
            Sfx.Play(Sfx.Paper);
            flags["formFound"] = true;
            yield return Say(null, L("Down in the corner, in very small print: \"Sheet 1 of 2\".", "맨 아래 구석에 아주 작은 글씨로 적혀 있다. \"2매 중 1매.\""));
            yield return Say("think", L("I only ever saw one sheet. But I remember pressing hard. She'd said: press hard, please, it has to go through.", "내가 본 건 한 장뿐이다. 그런데 꾹 눌러썼던 기억은 난다. 꾹 눌러 주세요, 밑에까지 배어야 해서요. 그렇게 말했다."));
        }

        IEnumerator ListenToTheStick()
        {
            stage.View.Look(stage.Mark("clock"), 1.1f, 26f);
            flags["heardClock"] = true;
            yield return Say(null, L("You play it on the laptop from the line. Your own voice, for forty-one minutes, talking about Dad. Under it a clock, and once a kettle.", "라인에서 쓰는 노트북으로 듣는다. 네 목소리가 41분 동안 아버지 얘기를 한다. 그 밑으로 시계 소리, 그리고 한 번은 주전자 소리."));
            yield return Say("think", L("I know that clock. I've looked at it every time I didn't know where to look.", "아는 시계다. 눈 둘 곳이 없을 때마다 쳐다보던 시계다."));
        }

        IEnumerator WhereAreTheKeys()
        {
            stage.View.Look(stage.Mark("window_br"), 1f, 50f);
            flags["tagSeen"] = true;
            Sfx.Play(Sfx.TagChirp, 0.5f);
            yield return Say(null, L("The map takes a while. Then the dot stands still: an office building behind Guro Station, second floor.", "지도가 한참 만에 뜬다. 점 하나가 멈춰 있다. 구로역 뒤의 사무용 건물, 2층."));
            yield return Say("think", L("I know that building. I've drunk tea in it. And on the ground floor is the shop that prints Taemin's logos.", "아는 건물이다. 거기서 차를 마신 적이 있다. 그리고 1층은 태민이가 로고를 뽑는 인쇄소다."));
        }
    }
}
