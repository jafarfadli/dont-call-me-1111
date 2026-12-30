using System;
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Chapter 2, side A: he is the one in the motel. Nothing holds him there but the voice on the phone: the door of room
    /// 304 is never locked, and whoever clicks it can walk out at any hour.
    /// </summary>
    public partial class StoryDirector
    {
        const long RoomPrice = 45000;

        /// <summary>When he walked out of room 304, in minutes; 0 while he has not.</summary>
        float leftAt;
        /// <summary>The place 304 is at this hour.</summary>
        static StoryPlace MotelNow => GameClock.Minutes < 16.9f * 60f ? StoryPlace.Motel : GameClock.Minutes < 17.9f * 60f ? StoryPlace.MotelDusk : StoryPlace.MotelNight;

        /// <summary>Out of the way of the door as it opens into the room, looking at who stands in it.</summary>
        Vector3 InsideDoor => stage.Mark("eye_304_in") + new Vector3(0.05f, 0f, 0.62f);

        // ---------------------------------------------------------------- 15:40 room 304
        IEnumerator Room304()
        {
            var ev = stage.View;
            yield return Beat(4, StoryPlace.Motel, "eye_lift", "poster", () =>
            {
                music.SetTension(0.15f);
                stage.SetChain(304, false);
            });
            yield return Say(null, L("By the lift, a police poster, half under a pizza flyer.", "엘리베이터 옆에 경찰 포스터가 붙어 있다. 반은 피자 전단지에 가려져 있다."));
            bool turned = false;
            yield return LookAround("lift", null, "eye_lift", "poster",
                new Spot { key = "flyer", thing = "PROP_Flyer", prompt = L("Lift the flyer", "전단지를 걷어 본다"), act = Flyer },
                new Spot { key = "304", thing = "corr_east", prompt = L("Go to room 304", "304호로 간다"), act = Go });
            if (turned)
            {
                yield return OutOf304();
                yield break;
            }
            ev.Move(stage.Mark("eye_lift"), stage.Mark("corr_east"), 0.9f);
            yield return new WaitForSeconds(0.7f);
            yield return Walk("eye_corr", "corr_east", 2.6f, 5);
            yield return Walk("eye_door304", "door304", 1.1f, 2);
            Sfx.Play(Sfx.RoomDoorOpen);
            stage.SetDoor(304, StoryDoor.Open, 1.1f);
            yield return new WaitForSeconds(0.7f);
            yield return Walk("eye_304_in", "room304", 1.6f, 3);
            stage.SetDoor(304, StoryDoor.Shut, 0.7f);
            yield return new WaitForSeconds(0.5f);
            Sfx.Play(Sfx.RoomDoorClose);
            bank.Charge(L("Roma Motel", "로마모텔"), RoomPrice);
            ShowMoney(-RoomPrice);
            yield return Say(null, L("Room 304. One window, one bed, one door. Forty-five thousand won a night.", "304호. 창문 하나, 침대 하나, 문 하나. 하룻밤 4만 5천 원."));
            ev.Move(stage.Mark("eye_bed"), stage.Mark("window"), 1.8f);
            yield return Say("cha", L("Close the curtains. Put the phone where I can hear you. Every hour you report: the time, that you're alone, that nobody has contacted you.", "커튼을 치십시오. 소리가 들리게 전화를 가까이 두시고요. 한 시간마다 보고합니다. 시각, 혼자 있다는 것, 아무도 연락하지 않았다는 것."));
            Sfx.Play(Sfx.Curtain);
            stage.SetCurtain(true);
            yield return new WaitForSeconds(0.9f);
            ev.Look(stage.Mark("door304_in"), 1.2f);
            yield return Say("think", L("The door isn't locked. I checked twice.", "문은 잠겨 있지 않다. 두 번 확인했다."));

            foreach (var hour in new Func<IEnumerator>[] { FourOClock, FiveOClock, SixOClock, SevenOClock, EightOClock })
            {
                yield return hour();
                if (leftAt > 0f)
                    break;
            }
            yield return OutOf304();

            IEnumerator Flyer()
            {
                ev.Move(stage.Mark("eye_lift") + new Vector3(-0.42f, 0f, 0.12f), stage.Mark("poster"), 1f, 58f);
                yield return new WaitForSeconds(0.8f);
                stage.Find("PROP_Flyer").gameObject.SetActive(false);
                Sfx.Play(Sfx.Paper);
                flags["poster"] = true;
                yield return Say(null, L("\"Did a prosecutor or the police tell you to stay alone in a motel? It is a scam. Open the door and walk out.\"", "\"검사, 경찰이 모텔에 혼자 있으라고 합니까? 100% 사기입니다. 문을 열고 나오세요.\""));
                yield return Say("cha", L("Mr. Han? Why have you stopped walking?", "한도윤 씨? 왜 멈추셨습니까?"));
                yield return ChooseNamed("poster",
                    new Answer(L("Turn round. Hang up.", "돌아선다. 전화를 끊는다."), -15),
                    new Answer(L("Go in anyway. He has the name.", "그래도 들어간다. 이름은 그 사람이 안다."), 5));
                turned = choice == 0;
                EnoughLooking();
            }

            IEnumerator Go()
            {
                EnoughLooking();
                yield break;
            }
        }

        /// <summary>Another hour of the evening in room 304. The curtains stay shut.</summary>
        IEnumerator Hour(string time, string target)
        {
            yield return Dark(time, L("Room 304", "304호"), () =>
            {
                var place = MotelNow;
                if (stage.Place != place)
                    stage.Go(place);
                stage.SetChain(304, false);
                stage.SetCurtain(true);
                stage.View.Cut(stage.Mark("eye_bed"), stage.Mark(target));
            });
            Log("hour", time);
        }

        // ---------------------------------------------------------------- 16:00, the first report
        IEnumerator FourOClock()
        {
            yield return Hour("16:00", "vanity");
            yield return ChooseNamed("report",
                (L("\"16:00. I'm alone. Nobody has contacted me.\"", "\"16시. 혼자 있습니다. 아무도 연락하지 않았습니다.\""), 0),
                (L("\"When do I see the file?\"", "\"파일은 언제 보여 주시죠?\""), 0));
            if (choice == 1)
            {
                yield return Say(null, L("\"When you have reported,\" he says, and waits. You give the time. You say you are alone.", "\"보고부터 하십시오.\" 그가 말하고 기다린다. 너는 시각을 대고, 혼자 있다고 말한다."));
            }
            yield return Say("cha", L("Good. Now read me your accounts. All of them.", "좋습니다. 이제 보유하신 계좌를 불러 주십시오. 전부요."));
            yield return ChooseNamed("accounts",
                (L("Read them out.", "불러 준다."), 5),
                (L("\"You're a prosecutor. You can look them up.\"", "\"검사시면 조회하실 수 있잖아요.\""), -5));
            if (choice == 0)
            {
                flags["gaveAccounts"] = true;
                yield return Say(null, L("You read the numbers off your phone. You can hear him typing.", "폰을 보며 번호를 읽는다. 타자 치는 소리가 들린다."));
            }
            else
            {
                yield return Say(null, L("For a moment there is nothing. Then: \"Seventeen hundred, Mr. Han. Don't be late.\"", "잠시 아무 말이 없다. 그러더니. \"17시입니다, 한도윤 씨. 늦지 마십시오.\""));
            }
            if (Flag("app"))
            {
                Blocked(StoryContent.Name("mom"), 2);
                Blocked(StoryContent.Name("siwoo"), 1);
            }
            yield return FreeHour("16", L("Wait for 17:00", "17시까지 기다린다"));
        }

        // ---------------------------------------------------------------- 17:00, through the wall
        IEnumerator FiveOClock()
        {
            var ev = stage.View;
            yield return Hour("17:00", "vanity");
            ev.Look(stage.Mark("wall305"), 1.3f, 54f);
            yield return Say(null, L("Before you can speak, a young woman's voice comes through the wall.", "네가 입을 열기도 전에, 벽 너머에서 젊은 여자의 목소리가 들린다."));
            yield return Say("hayoungdoor", L("Seventeen hundred. I'm alone. Nobody has contacted me.", "17시. 혼자 있습니다. 아무도 연락하지 않았습니다."));
            flags["heard305"] = true;
            yield return Say("think", L("My words. Exactly my words.", "내가 하는 말이다. 한 글자도 다르지 않다."));
            ev.Look(stage.Mark("vanity"), 1.1f, 62f);
            yield return Say("cha", L("Your mother has called four times. You'll want to answer. That's what they're counting on.", "어머님이 네 번 전화하셨습니다. 받고 싶으실 겁니다. 그자들이 노리는 게 바로 그겁니다."));
            if (Flag("app"))
            {
                Blocked(StoryContent.Name("mom"), 4);
                Blocked(StoryContent.Name("siwoo"), 2);
            }
            else if (Flag("toldMom"))
            {
                yield return Message("siwoo", L("Hyung, pick up. They're keeping Mom overnight. She's okay. Where are you?", "형, 전화 좀 받아. 엄마 오늘 입원하래. 괜찮긴 한데 형 어디야?"), "17:03");
            }
            else
            {
                yield return Message("mom", L("Doyun-ah, the hospital wants me to stay tonight. Somebody has to sign. I'll go home and wait for you.", "도윤아, 병원에서 오늘 입원하래. 보호자가 서명해야 한대. 엄마 집에 가서 기다릴게."), "17:03");
            }
            yield return FreeHour("17", L("Wait for 18:00", "18시까지 기다린다"));
        }

        // ---------------------------------------------------------------- 18:00, the letter
        IEnumerator SixOClock()
        {
            yield return Hour("18:00", "vanity");
            yield return Say("cha", L("Now write. Everything you've done wrong, from when you were a child. The court reads these.", "이제 반성문을 쓰십시오. 어릴 때부터 잘못한 일을 전부요. 재판부가 읽습니다."));
            stage.View.Move(Vector3.Lerp(stage.Mark("eye_bed"), stage.Mark("vanity") + Vector3.up * 0.45f, 0.62f), stage.Find("PROP_Letter").position, 1.6f, 50f);
            yield return Say(null, L("There is paper on the table. Somebody has begun on it before you. \"My dears,\" it says.", "책상 위에 종이가 있다. 누가 먼저 쓰다 만 종이다. \"얘들아,\"라고 적혀 있다."));
            var regrets = new[]
            {
                L("\"I left college and told everyone I wanted to.\"", "\"대학을 그만두고, 내가 원한 거라고 했다.\""),
                L("\"I tell my brother not to worry. I worry every day.\"", "\"동생한테는 걱정하지 말라고 하고, 나는 매일 걱정한다.\""),
                L("\"I'm ashamed when Arin pays.\"", "\"아린이가 돈을 내면 부끄럽다.\""),
            };
            yield return ChooseNamed("letter", (regrets[0], 0), (regrets[1], 0), (regrets[2], 0));
            // The ring keeps it; so does the story.
            flags["regret"] = new[] { "college", "brother", "arin" }[choice];
            Sfx.Play(Sfx.Pen);
            yield return new WaitForSeconds(0.8f);
            yield return Say("cha", L("Good. Send it. We keep these on file.", "좋습니다. 보내십시오. 기록으로 보관하겠습니다."));
            yield return FreeHour("18", L("Wait for 19:00", "19시까지 기다린다"));
        }

        // ---------------------------------------------------------------- 19:00, the file, and the loan
        IEnumerator SevenOClock()
        {
            yield return Hour("19:00", "vanity");
            Sfx.Play(Sfx.Buzz, 0.8f);
            yield return Say(null, L("The phone buzzes. A photo of a page. One line is highlighted.", "전화가 울린다. 서류 한 장을 찍은 사진. 한 줄에 형광펜이 그어져 있다."));
            yield return Paper(new StoryFilePage(L("PAYMENTS TO INFORMANTS", "정보 제공자 지급 내역"), L("Case 2026-11843, page 7", "2026형제11843호, 7쪽"),
                                                 L("SHIN ARIN", "신아린"), FactText.Won(2400000), L("28 Nov", "11월 28일")).Root);
            yield return Say("think", Past("arinCame")
                ? L("Last night she ran to us without a coat. She doesn't remember it. I do.", "어젯밤 아린이는 외투도 없이 뛰어왔다. 아린이는 기억 못 한다. 나는 한다.")
                : L("Last night nobody came. I never told her anything. Would I even know?", "어젯밤엔 아무도 오지 않았다. 나는 아린이한테 아무 말도 안 했다. 그러니 내가 알 리가 있나."));
            yield return ChooseNamed("arin",
                (L("\"That isn't her.\"", "\"그럴 사람이 아닙니다.\""), -10),
                (L("\"...How long has she been doing it?\"", "\"…언제부터였습니까?\""), 10));
            if (choice == 0)
            {
                flags["trustedArin"] = true;
                yield return Say("think", L("Nobody told Arin about the hospital. And the courier knew.", "아린이한테는 병원 얘기를 한 사람이 없다. 그런데 배달 기사는 알고 있었다."));
            }
            else
            {
                flags["doubtedArin"] = true;
                yield return Say(null, L("\"That is what we will ask her,\" he says. He sounds almost kind.", "\"그건 저희가 물어볼 겁니다.\" 그가 말한다. 다정하게까지 들린다."));
            }
            yield return Say("cha", L("We have to know if they've used your credit. Apply for a loan. If it goes through, you're clean, and the treasury returns the money tomorrow.", "그자들이 한도윤 씨 신용을 썼는지 확인해야 합니다. 대출을 신청하십시오. 승인이 나면 깨끗한 겁니다. 돈은 내일 국고에서 돌려 드립니다."));
            yield return ChooseNamed("loan",
                (L("Apply for ₩12,000,000.", "1,200만 원을 신청한다."), 10),
                (L("\"No loans.\"", "\"대출은 안 받겠습니다.\""), 0));
            if (choice == 0)
            {
                flags["tookLoan"] = true;
                Clock("19:14");
                Deposit(StoryContent.Loan, L("Nuri Bank quick loan", "누리은행 비대면 대출"), "19:14");
                yield return Say(null, L("It takes four minutes. The money is there before you have put the phone down.", "4분 걸린다. 전화를 내려놓기도 전에 돈이 들어와 있다."));
            }
            else
            {
                yield return Say(null, L("He lets that hang for a while. \"Then we do it the slow way,\" he says.", "그는 한동안 대답하지 않는다. \"그럼 천천히 가죠.\" 그가 말한다."));
            }
            yield return FreeHour("19", L("Wait for 20:00", "20시까지 기다린다"));
        }

        // ---------------------------------------------------------------- 20:00, a knock
        IEnumerator EightOClock()
        {
            var ev = stage.View;
            yield return Hour("20:00", "vanity");
            Sfx.Play(Sfx.Knock);
            ev.Look(stage.Mark("door304_in"), 0.8f);
            yield return new WaitForSeconds(0.9f);
            yield return Say("cha", L("That's our officer. Put your card and the PIN in an envelope. Hand it over, and don't speak to him.", "저희 수사관입니다. 카드와 비밀번호를 봉투에 넣어 건네주십시오. 말은 걸지 마시고요."));
            yield return Walk(InsideDoor, stage.Mark("door304_in"), 1.6f, 3);
            // His eye at the peephole.
            var boy = stage.Actor("boy");
            var glass = new StoryPeephole();
            yield return Dark("", "", () =>
            {
                stage.HideDoor(304);
                boy.Appear(stage.Mark("boy"), true, watching: stage.Mark("boy") + new Vector3(0.05f, 0.75f, 0.5f));
                ev.Cut(stage.Mark("eye_peep"), stage.Mark("peep_out"), 78f);
                // Under the box with the words, which stands in the same layer.
                ui.Hud.Root.Insert(0, glass.Root);
            }, 0.2f);
            yield return Say(null, L("Through the peephole: a boy in a delivery helmet, nineteen at most, reading what to do off his phone.", "문구멍 너머에 배달 헬멧을 쓴 남자애가 있다. 많아야 열아홉. 폰을 보며 뭘 해야 하는지 읽고 있다."));
            yield return ChooseNamed("boy",
                (L("Hand him the envelope.", "봉투를 건넨다."), 15),
                (L("\"Do you know what's in this?\"", "\"이 안에 뭐가 들었는지 알아요?\""), -5));
            yield return Dark("", "", () =>
            {
                glass.Root.RemoveFromHierarchy();
                stage.SetDoor(304, StoryDoor.Open, 0f);
                boy.Watch(null);
                ev.Cut(InsideDoor, StoryCamera.Below(boy.Face, InsideDoor), StoryCamera.PersonFov);
                Sfx.Play(Sfx.RoomDoorOpen);
            }, 0.2f);
            if (choice == 0)
            {
                flags["gaveCard"] = true;
                Sfx.Play(Sfx.Paper);
                yield return Say(null, L("He takes it without looking at you. He says thank you, very quietly, as if he had brought something.", "남자애는 눈도 안 마주치고 받는다. 뭘 배달하고 가는 사람처럼, 아주 작게 고맙다고 한다."));
                boy.Leave();
                Shut();
                yield return Say("think", L("My card. I gave my card to a child.", "내 카드. 애한테 내 카드를 줬다."));
            }
            else
            {
                yield return Say("boy", L("It's a part-time job. I only pick up documents.", "알바예요. 저는 서류만 받아 가는 건데요."));
                flags["boyRan"] = true;
                boy.Leave();
                ev.Look(stage.Mark("boy") + new Vector3(-0.4f, 1.25f, 0f), 0.6f);
                for (int i = 0; i < 6; i++)
                {
                    Sfx.Play(Sfx.Footstep, 1.3f - i * 0.18f);
                    yield return new WaitForSeconds(0.19f);
                }
                yield return Say(null, L("He looks at the envelope for a long time. Then he runs, without it.", "남자애는 봉투를 한참 내려다본다. 그러더니 봉투를 두고 뛰어간다."));
                Shut();
                yield return Say("think", L("He just left. You can do that?", "그냥 가 버렸다. 그래도 되는 거였나?"));
            }
            Clock("20:08");
            // Nothing more is coming. The door gets its ring at last.
            yield return LookAround("20", null, "eye_bed", "door304_in", Spots(true));

            void Shut()
            {
                stage.SetDoor(304, StoryDoor.Shut, 0.6f);
                Sfx.Play(Sfx.RoomDoorClose);
                ev.Move(stage.Mark("eye_bed"), stage.Mark("door304_in"), 1.4f, 62f);
            }
        }

        // ---------------------------------------------------------------- the room between two reports

        IEnumerator FreeHour(string hour, string wait) => LookAround(hour, wait, "eye_bed", "vanity", Spots(false));

        /// <summary>What there is in room 304. The door answers at every hour, but nothing points at it until the end.</summary>
        Spot[] Spots(bool end)
        {
            var spots = new List<Spot>
            {
                new Spot { key = "window", thing = "window", prompt = L("The window", "창문"), act = Window },
                new Spot { key = "roomphone", thing = "PROP_RoomPhone", prompt = L("The room's phone", "객실 전화"), act = RoomPhone },
            };
            if (Flag("heard305"))
                spots.Add(new Spot { key = "wall", thing = "wall305", prompt = L("Listen at the wall", "벽에 귀를 대 본다"), act = Wall });
            spots.Add(new Spot { key = "door", thing = "door304_in", prompt = L("The door", "문"), quiet = !end, act = Door });
            return spots.ToArray();
        }

        IEnumerator Window()
        {
            var ev = stage.View;
            ev.Move(stage.Mark("eye_bed") + new Vector3(0.1f, 0.3f, 0.55f), stage.Mark("window"), 1.3f, 58f);
            yield return new WaitForSeconds(0.9f);
            Sfx.Play(Sfx.Curtain);
            stage.SetCurtain(false);
            yield return new WaitForSeconds(0.5f);
            Sfx.Play(Sfx.TrainPass);
            yield return new WaitForSeconds(0.9f);
            stage.RunTrain();
            yield return new WaitForSeconds(1.2f);
            yield return Say(null, seenTrain
                ? L("Another train. Nobody in it looks up.", "또 한 대가 지나간다. 올려다보는 사람은 없다.")
                : L("A train goes by, close enough to see faces. Everybody on it is going home.", "기차가 얼굴이 보일 만큼 가까이 지나간다. 다들 집에 가는 길이다."));
            if (!seenTrain)
                yield return Say("cha", L("I can hear a train, Mr. Han. The curtains.", "기차 소리가 들립니다, 한도윤 씨. 커튼 치십시오."));
            seenTrain = true;
            Sfx.Play(Sfx.Curtain);
            stage.SetCurtain(true);
            yield return new WaitForSeconds(0.4f);
        }

        bool seenTrain;

        IEnumerator RoomPhone()
        {
            stage.View.Move(stage.Mark("eye_bed") + new Vector3(-0.35f, 0.22f, -0.35f), stage.Mark("roomphone"), 1.3f, 46f);
            yield return Say(null, L("A card is taped to it: front desk 0, outside line 9.", "전화기에 종이가 붙어 있다. 프런트 0번, 외부 전화 9번."));
            yield return ChooseNamed("roomphone",
                (L("Press 0.", "0번을 누른다."), 0),
                (L("Press 9 and call home.", "9번을 누르고 집에 전화한다."), 0),
                (L("Leave it.", "그만둔다."), 0));
            if (choice == 2)
                yield break;
            Sfx.Play(Sfx.Handset);
            yield return new WaitForSeconds(0.5f);
            if (choice == 0)
            {
                flags["rangDesk"] = true;
                yield return Say("innphone", L("Front desk. Is there a man on your phone, dear? You don't have to answer. Just come down.", "프런트예요. 총각, 전화에 어떤 남자 있죠? 대답 안 해도 돼요. 그냥 내려와요."));
            }
            else
            {
                yield return Say("cha", L("Who are you calling, Mr. Han?", "누구한테 전화하십니까, 한도윤 씨?"));
                yield return Say(null, L("The other phone lies on the bed. It hears everything. You put the handset back.", "침대 위에 놓인 다른 전화가 모든 소리를 듣고 있다. 수화기를 내려놓는다."));
            }
            Sfx.Play(Sfx.Handset);
        }

        IEnumerator Wall()
        {
            stage.View.Move(stage.Mark("eye_bed") + new Vector3(0.85f, 0.25f, 0.1f), stage.Mark("wall305"), 1.1f, 50f);
            yield return Say(null, L("She is crying, very quietly, so that the phone won't hear.", "울고 있다. 전화가 듣지 못하게, 아주 작게."));
        }

        IEnumerator Door()
        {
            stage.View.Move(InsideDoor, stage.Mark("door304_in"), 1.3f, 58f);
            yield return Say(null, L("It opens inward. There is no lock on it but the one you could turn yourself.", "안쪽으로 열리는 문이다. 잠금장치는 네 손으로 돌리는 것 하나뿐이다."));
            yield return ChooseNamed("door",
                (L("Open it. Walk out.", "문을 연다. 나간다."), -10),
                (L("Not yet.", "아직은 아니다."), 0));
            if (choice == 1)
                yield break;
            leftAt = GameClock.Minutes;
            EnoughLooking();
        }

        // ---------------------------------------------------------------- out in the corridor

        /// <summary>He goes: out of the room, or, when he turned round at the poster, he never went in.</summary>
        IEnumerator OutOf304()
        {
            var ev = stage.View;
            bool inside = leftAt > 0f;
            if (!inside)
            {
                leftAt = GameClock.Minutes + 4f;
                flags["turnedBack"] = true;
            }
            flags["leftAt"] = GameClock.Format(leftAt);
            music.SetTension(0.4f);
            bar.SetBeats(StoryContent.Beats2(true, GameClock.Format(leftAt), GameClock.Format(leftAt + 20f)));
            if (inside)
            {
                Sfx.Play(Sfx.RoomDoorOpen);
                stage.SetDoor(304, StoryDoor.Open, 1.0f);
                yield return Say("cha", L("Mr. Han? Mr. Han. I told you to stay on the line.", "한도윤 씨? 한도윤 씨. 전화 끊지 말라고 했습니다."));
                yield return Walk("eye_corr", "corr_east", 1.7f, 3);
                yield return Say(null, L("The corridor. Nobody is there. Nobody was ever there.", "복도. 아무도 없다. 처음부터 아무도 없었다."));
            }
            else
            {
                ev.Look(stage.Mark("corr_east"), 1.2f);
                yield return Say(null, L("The call is over. It took one thumb.", "전화는 끝났다. 엄지손가락 하나면 됐다."));
            }
            stage.SetGlow(305, true);
            Step(5);
            yield return Door305(inside);
            yield return FrontDesk();
        }

        // ---------------------------------------------------------------- door 305
        /// <param name="knew">He was in there himself long enough to have said those words.</param>
        IEnumerator Door305(bool knew)
        {
            var ev = stage.View;
            yield return Walk(Vector3.Lerp(stage.Mark("eye_corr"), stage.Mark("eye_door305"), 0.55f), stage.Mark("door305"), 1.6f, 3);
            yield return Say(null, knew && leftAt >= 17 * 60
                ? L("Behind 305, a voice is saying the words you said all afternoon.", "305호 안에서, 네가 오후 내내 하던 말이 들린다.")
                : L("Behind 305, a young woman is telling somebody what time it is, and that she is alone.", "305호 안에서, 젊은 여자가 누군가에게 지금 몇 시인지, 자기가 혼자라는 걸 말하고 있다."));
            yield return ChooseNamed("305",
                (L("Knock on 305.", "305호 문을 두드린다."), 0),
                (L("Walk past. Get out of here.", "그냥 지나간다. 여기서 나가자."), 5));
            if (choice == 1)
                yield break;
            ev.Move(stage.Mark("eye_door305"), stage.Mark("door305"), 1f);
            yield return new WaitForSeconds(0.7f);
            Sfx.Play(Sfx.Knock);
            yield return new WaitForSeconds(0.9f);
            yield return Say("doyun", L("Hello? I'm from next door.", "저기요. 옆방 사람인데요."));
            yield return Say("hayoungdoor", L("He said someone would come. Please go away.", "누가 올 거라고 했어요. 제발 가 주세요."));
            var said = new List<string>();
            int trust = 0;
            while (trust < 3)
            {
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text, int change)
                {
                    if (said.Contains(key))
                        return;
                    keys.Add(key);
                    answers.Add((text, change));
                }
                Can("scam", L("\"Open up. It's a scam.\"", "\"문 열어요. 사기예요.\""), 0);
                Can("words", knew ? L("\"Seventeen hundred. I'm alone. Nobody has contacted me.\"", "\"17시. 혼자 있습니다. 아무도 연락하지 않았습니다.\"")
                                  : L("\"You report every hour. The time, and that you're alone.\"", "\"한 시간마다 보고하죠. 시각이랑, 혼자 있다는 거.\""), -5);
                Can("who", L("\"He said he'd tell me who sold me out. Who did he say sold you?\"", "\"저한테는 누가 절 팔았는지 알려 준댔어요. 그쪽은 누구래요?\""), -5);
                Can("me", Flag("gaveAccounts") || Flag("gaveCard") || Flag("tookLoan")
                    ? L("\"I gave him my accounts. I sat in there and did everything he said.\"", "\"저도 계좌를 다 불러 줬어요. 저 방에 앉아서 시키는 대로 다 했어요.\"")
                    : L("\"I came here because he told me to. I told nobody. I was ashamed.\"", "\"저도 오라고 해서 왔어요. 아무한테도 말 안 했어요. 창피해서.\""), -10);
                yield return ChooseNamed("305say", answers.ToArray());
                string key = keys[choice];
                said.Add(key);
                if (key == "scam")
                {
                    yield return Say("hayoungdoor", L("He said you'd say that.", "그렇게 말할 거라고 했어요."));
                    continue;
                }
                trust++;
                if (trust == 1)
                {
                    // The door comes open as far as its chain.
                    stage.SetDoor(305, StoryDoor.Chained, 0.5f);
                    Sfx.Play(Sfx.DoorChain);
                    ev.Move(stage.Mark("eye_gap305"), stage.Mark("gap305"), 1.3f, 50f);
                    yield return new WaitForSeconds(0.4f);
                }
                if (key == "words")
                    yield return Say("hayoungdoor", L("...Why do you know that?", "…그걸 어떻게 아세요?"));
                else if (key == "who")
                    yield return Say("hayoungdoor", L("My roommate. I haven't answered her since Wednesday.", "제 룸메이트요. 수요일부터 연락을 안 받았어요."));
                else
                    yield return Say(null, L("For a moment nobody says anything on either side of the door.", "문 이쪽도 저쪽도 잠시 말이 없다."));
            }
            boxWanted = false;
            Sfx.Play(Sfx.DoorChainOff);
            yield return new WaitForSeconds(0.9f);
            // The door swings into the room, so she stands behind its swing and steps up when it is open.
            var hayoung = stage.Actor("hayoung");
            Vector3 there = stage.Mark("hayoung"), behind = there + new Vector3(-0.04f, 0f, 0.5f);
            hayoung.Appear(behind, true);
            Sfx.Play(Sfx.RoomDoorOpen);
            stage.SetDoor(305, StoryDoor.Open, 1.3f);
            var back = stage.Mark("eye_door305");
            ev.Move(back, StoryCamera.Below(hayoung.Face, back), 1.4f, StoryCamera.PersonFov);
            flags["hayoungOut"] = true;
            yield return new WaitForSeconds(1.2f);
            hayoung.Appear(there, comingFrom: behind);
            ev.Look(StoryCamera.Below(hayoung.Face, back), 0.8f);
            yield return new WaitForSeconds(0.7f);
            yield return Say(null, L("The chain slides back. She is your age, or younger. She is wearing her coat.", "걸쇠가 풀린다. 네 또래거나 더 어리다. 외투를 입고 있다."));
            yield return Say("hayoung", L("I've been here three days.", "저 여기 사흘째예요."));
            // At the poster he hung up himself, so only her phone still talks.
            yield return Say(null, knew
                ? L("In her hand and in yours, two phones speak at the same moment, in the same voice.", "그 사람 손에서, 네 손에서, 전화 두 대가 똑같은 목소리로 동시에 말한다.")
                : L("In her hand a phone speaks. It is the voice you hung up on.", "그 사람 손에서 전화가 말한다. 네가 조금 전에 끊은 그 목소리다."));
            yield return Say("cha", L("Who are you talking to?", "누구와 얘기하고 있습니까?"));
            yield return ChooseNamed("hangup", (knew ? L("Hang up. Both of you, together.", "끊는다. 둘이 같이.") : L("\"You can hang up. I did.\"", "\"끊어도 돼요. 저도 끊었어요.\""), -5));
            Sfx.Play(Sfx.HangUp);
            yield return Say("think", L("It's so quiet.", "이렇게 조용했구나."));
        }

        // ---------------------------------------------------------------- the front desk
        IEnumerator FrontDesk()
        {
            float at = leftAt + 20f;
            bool lied = !Flag("toldMom"), card = Flag("gaveCard"), loan = Flag("tookLoan");
            yield return Beat(6, at < 16.9f * 60f ? StoryPlace.Motel : at < 17.9f * 60f ? StoryPlace.MotelDusk : StoryPlace.MotelNight, "eye_desk", "desk");
            yield return Say("inn", L("Prosecutor, was it? You're the fourth this month. Use my phone, dear. Not yours.", "검사래? 이번 달만 네 번째야. 내 전화 써요, 총각. 자기 거 말고."));
            if (!Flag("hayoungOut"))
                yield return Say(null, L("On the board behind her, one more key is missing: 305.", "그 뒤의 열쇠판에 빠진 열쇠가 하나 더 있다. 305호."));
            yield return ChooseNamed("phone",
                (L("Pick up the desk phone.", "프런트 전화를 든다."), 0),
                (L("Use my own.", "내 전화를 쓴다."), 0));
            if (choice == 1)
            {
                Sfx.Play(Sfx.Dial119);
                yield return new WaitForSeconds(0.8f);
                if (Flag("app"))
                {
                    Chaos(5, "called the ring");
                    yield return Say("cha", L("Nuri Bank, how can I... Mr. Han. Go back to your room.", "누리은행입니다, 무엇을… 한도윤 씨. 방으로 돌아가십시오."));
                    yield return Say("think", L("I called the bank. I called my own bank, and he answered.", "은행에 걸었다. 내가 직접 은행에 걸었는데, 그가 받았다."));
                }
                else
                {
                    yield return Say(null, L("Before you can dial, it rings again. The same number. It rings, and rings.", "누르기도 전에 또 울린다. 같은 번호다. 끊어도, 끊어도 울린다."));
                }
            }
            yield return AtTheDeskPhone(card, loan, lied);
            bool told = Flag("calledBank") || Flag("calledPolice") || Flag("siwooKnows") || Flag("toldArin") || Flag("called119");
            if (!told)
                Chaos(10, "told no one");
            yield return AfterTheDesk(lied);
        }

        /// <summary>Who he calls from the counter, and in which order: with his card gone, every call before the bank costs him a withdrawal.</summary>
        IEnumerator AtTheDeskPhone(bool card, bool loan, bool lied)
        {
            const long Withdrawal = 1000000;
            var ev = stage.View;
            ev.Move(stage.Mark("eye_desk") + new Vector3(0.35f, -0.02f, 0.3f), stage.Mark("deskphone"), 1.2f, 54f);
            Sfx.Play(Sfx.Handset);
            bool safe = !card;
            long gone = 0;
            if (card)
                yield return Say(null, L("Your card has been out there for twenty minutes, with its PIN.", "네 카드가 비밀번호와 함께 나간 지 20분이 지났다."));
            var called = new HashSet<string>();
            while (true)
            {
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text)
                {
                    if (called.Contains(key))
                        return;
                    keys.Add(key);
                    answers.Add((text, 0));
                }
                Can("bank", L("Nuri Bank, 1599-0000", "누리은행, 1599-0000"));
                Can("police", L("The police, 112", "경찰, 112"));
                Can("siwoo", StoryContent.Name("siwoo"));
                Can("arin", StoryContent.Name("arin"));
                if (lied)
                    Can("119", L("119, for Mom", "119, 엄마 때문에"));
                Can("done", called.Count == 0 ? L("Nobody. Just go home.", "아무 데도. 그냥 집에 간다.") : L("That's everyone.", "이제 됐다."));
                yield return ChooseNamed("desk", answers.ToArray());
                string key = keys[choice];
                if (key == "done")
                    break;
                called.Add(key);
                Sfx.Play(Sfx.Dial119, 0.7f);
                yield return new WaitForSeconds(0.9f);
                Clock(GameClock.Format(GameClock.Minutes + 4f));
                switch (key)
                {
                    case "bank":
                        flags["calledBank"] = true;
                        yield return Say("deskbank", loan ? L("Nuri Bank. I've stopped your card and every transfer since this morning. The loan too.", "누리은행입니다. 고객님 카드와 오늘 아침 이후 이체를 모두 정지했습니다. 대출도요.") : L("Nuri Bank. I've stopped your card and every transfer since this morning.", "누리은행입니다. 고객님 카드와 오늘 아침 이후 이체를 모두 정지했습니다."));
                        if (loan)
                        {
                            // What is left of it, when somebody has been at the machine already.
                            long back = Math.Min(StoryContent.Loan, Balance);
                            bank.Charge(L("Loan cancelled", "대출 취소"), back);
                            ShowMoney(-back);
                            flags["loanBack"] = true;
                        }
                        Chaos(-5, "called the bank");
                        safe = true;
                        break;
                    case "police":
                        flags["calledPolice"] = true;
                        yield return Say("deskpolice", L("Police. Switch your phone to flight mode, sir, and leave it off. Two officers are on their way to the motel.", "경찰입니다. 휴대폰은 비행기 모드로 바꾸고 그대로 두세요. 경찰관 두 명이 모텔로 출동했습니다."));
                        Chaos(-5, "called 112");
                        // They stop the card as well.
                        safe = true;
                        break;
                    case "siwoo":
                        flags["siwooKnows"] = true;
                        yield return Say("desksiwoo", L("Hyung? Where are you? Mom's been calling all day!", "형? 어디야? 엄마가 하루 종일 전화했어!"));
                        yield return Say(null, lied
                            ? L("You tell him everything. He has his shoes on before you finish. He is taking Mom back to the hospital.", "전부 말한다. 말이 끝나기도 전에 시우는 신발을 신고 있다. 엄마를 병원에 다시 모시고 간다고 한다.")
                            : L("You tell him everything. He is quiet for a while. \"Come here first,\" he says. \"To the hospital.\"", "전부 말한다. 시우는 한참 말이 없다. \"일단 이리 와. 병원으로.\""));
                        Chaos(-5, "told Siwoo");
                        break;
                    case "arin":
                        flags["toldArin"] = true;
                        yield return Say("deskarin", L("You're where? No, don't explain. I'm coming to get you.", "어디라고? 아니, 설명은 나중에. 내가 데리러 갈게."));
                        if (Flag("doubtedArin"))
                            yield return Say("think", L("Two million four hundred thousand. I should ask her. I don't.", "240만 원. 물어봐야 하는데. 묻지 않는다."));
                        Chaos(-10, "told Arin");
                        break;
                    case "119":
                        flags["called119"] = true;
                        yield return Say("doyun", L("My mother is going to collapse at 23:47.", "저희 어머니가 23시 47분에 쓰러지실 거예요."));
                        yield return Say("desk119", L("Is she unconscious now, sir?", "지금 의식이 없으신가요?"));
                        yield return Say("doyun", L("Not yet.", "아직은요."));
                        yield return Say("desk119", L("...Give me the address.", "…주소 불러 주세요."));
                        Chaos(-5, "called 119");
                        break;
                }
                if (!safe && Balance > 0)
                {
                    long took = Math.Min(Withdrawal, Balance);
                    gone += took;
                    bank.Charge(L("Cash machine, Yeongdeungpo", "영등포 현금인출기"), took);
                    scammed += took;
                    ShowMoney(-took);
                    Sfx.Play(Sfx.Error, 0.6f);
                    ui.Toast("app_bank", Loc.T("Nuri Bank"), Loc.F("Withdrawn {0}", FactText.Won(took)));
                }
            }
            if (!safe)
            {
                // Nobody stops it.
                long all = Balance;
                gone += all;
                scammed += all;
                bank.Charge(L("Cash machine, Yeongdeungpo", "영등포 현금인출기"), all);
                ShowMoney(-all);
                Chaos(15, "the card was never stopped");
            }
            lost = gone;
            Sfx.Play(Sfx.Handset);
        }

        /// <summary>Between the counter and midnight: where the evening goes, and whether anybody is with Mom.</summary>
        IEnumerator AfterTheDesk(bool lied)
        {
            stage.View.Look(stage.Mark("lobby_door"), 1.4f, 60f);
            bool police = Flag("calledPolice"), late = leftAt >= 19f * 60f + 30f;
            if (Flag("hayoungOut"))
                yield return Say(null, L("Hayoung's roommate comes in a taxi, in slippers. Neither of them says a word. They just hold on.", "하영의 룸메이트가 슬리퍼 차림으로 택시를 타고 온다. 둘 다 아무 말도 안 한다. 그냥 붙들고 서 있다."));
            else if (police)
                yield return Say(null, L("The officers go up and bring a young woman down from 305. She is wearing her coat.", "경찰이 올라가서 305호의 젊은 여자를 데리고 내려온다. 외투를 입고 있다."));
            if (police)
                yield return Say(null, late
                    ? L("You tell it from the beginning, twice. When they let you go, it is twenty past eleven.", "처음부터 두 번 진술한다. 보내 줬을 때는 11시 20분이다.")
                    : L("You tell it from the beginning, twice. It is dark when they let you go, but there are still buses.", "처음부터 두 번 진술한다. 보내 줬을 때는 이미 어둡지만, 아직 버스가 있다."));
            bool withMom = !lied || Flag("siwooKnows") || Flag("called119");
            if (withMom)
            {
                yield return Midnight(StoryPlace.Hospital);
            }
            else if (police && late)
            {
                if (Flag("toldArin"))
                    yield return Say(null, L("Arin has sat by the fish tank all that time. She runs with you as far as the last bus.", "아린이는 그동안 내내 어항 옆에 앉아 있었다. 막차 타는 데까지 같이 뛰어 준다."));
                yield return Say("think", L("Mom. She's at home. She's alone.", "엄마. 집에 계신다. 혼자."));
                yield return Midnight(StoryPlace.Night);
            }
            else
            {
                yield return Say(null, L("You find her at the kitchen table, waiting up for you with her coat on the chair. You take her to the hospital yourself.", "엄마는 부엌 식탁에서 너를 기다리고 있다. 외투는 의자에 걸려 있다. 네가 직접 병원으로 모시고 간다."));
                yield return Midnight(StoryPlace.Hospital);
            }
        }
    }
}
