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
    /// Chapter 6's script, "The Teacher": ten past eleven for the second time, four minutes before she comes in. What he
    /// does in them, the ride and her room are here; the low chair and everything after it are in
    /// StoryDirector.Chapter6.Chair.cs. Nothing in this chapter is played back.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>What chapter 5 left that happened after ten past eleven, and so has not happened; and what is no event at all.</summary>
        static readonly string[] AfterTenPastEleven = { "askedName", "sawSign", "momBusy", "drive5", "boardMissed", "taeminplace", "seoplace", "played", "question" };

        /// <summary>Tests, and the end card's button: the chapter begins at 23:40 with these names true. Null: from ten past eleven.</summary>
        public static string ForceChair { get; set; }
        /// <summary>What he had written on her card by then.</summary>
        static string[] cardAtTheChair = { };
        /// <summary>How far he had it under control by then, and how much of her patience was left. No chaos: not kept.</summary>
        static int chaosAtTheChair = -1, patienceAtTheChair = 5;

        /// <summary>What was true when he sat down in the low chair: the end card can go back to it.</summary>
        string atTheChair;
        /// <summary>Where the two of them had been told to look.</summary>
        string hisPlace, hersPlace;
        /// <summary>What he has understood about her, line by line, as it stands on his card.</summary>
        readonly List<string> known = new List<string>();

        IEnumerator TheTeacher()
        {
            past = StoryPast.Of(5) ?? StoryPast.UsualFifth;
            string chair = ForceChair;
            ForceChair = null;
            if (chair != null)
                known.AddRange(cardAtTheChair);
            foreach (string kept in chair != null ? chair.Split(',') : past.Where(k => !AfterTenPastEleven.Contains(k) && !k.Contains("_")))
                flags[kept] = true;
            question = Past("question_school") ? "school" : Past("question_debt") ? "debt" : "dad";
            flags["question"] = question;
            string Place(string whose) => past.FirstOrDefault(k => k.StartsWith(whose))?.Substring(whose.Length);
            hisPlace = Place("his_") ?? "plant";
            hersPlace = Place("hers_") ?? "home";
            ransomLost = StoryPast.Amount(past, "lost_");
            chaos = 45 - (Flag("cameForward") ? 5 : 0) - (Flag("ohKnows") ? 5 : 0) - (Flag("momReady") ? 5 : 0) - (Flag("taeminTold") ? 5 : 0) + (Flag("anonymous5") ? 5 : 0);
            if (chair != null)
            {
                patienceFull = 5;
                patience = patienceAtTheChair;
                if (chaosAtTheChair >= 0)
                    chaos = chaosAtTheChair;
            }
            bar.SetChaos(chaos, false);
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} past {string.Join(" ", past)}{(chair != null ? " from the chair" : "")}");
            if (chair == null)
            {
                yield return FourMinutes();
                yield return SheComesIn();
                yield return InHerCar();
                yield return HerRoom();
            }
            else
            {
                PhoneAtTenPastEleven();
            }
            yield return TheLowChair();
            yield return AfterTheNight();
            EndTheTeacher();
        }

        /// <summary>The phone as it is at ten past eleven: chapter 5's evening is on it.</summary>
        void PhoneAtTenPastEleven()
        {
            PhoneAtTwentyPastNine();
            void From(string who, string time, string text)
            {
                Thread(who, StoryContent.Name(who), StoryContent.Portrait(who) ?? "pt_unknown");
                chats.Append(who, new ChatMessage { sender = chats.Thread(who).title, when = Loc.Today + " " + time, text = text }, true);
            }
            Sent("taemin", BaitFor("taemin", hisPlace), "22:21");
            Sent("seo", BaitFor("seo", hersPlace), "22:22");
            From("taemin", "22:23", L("what did you take?? are you ok", "뭘 가져왔는데?? 너 괜찮아?"));
            From("seo", "22:25", L("That was brave, Mr. Han. Please don't touch it again, and tell nobody else. You have me for that.", "용감하셨네요, 한도윤 님. 이제 건드리지 마시고, 다른 분께는 말씀하지 마세요. 제가 있잖아요."));
            if (Flag("vanStopped"))
                From("ryuphone", "23:06", L("White van, 3052, stopped at Gaebong. Chairs, headsets, a whiteboard. No Jang. Where are you? Ryu", "흰 트럭 3052, 개봉동에서 잡았습니다. 의자, 헤드셋, 화이트보드. 장은 없음. 지금 어디십니까? 류"));
            if (Flag("arinKnowsCentre"))
            {
                // From the low chair: this was written in the four minutes.
                Sent("arin", WhereHeGoes, "23:12");
                From("arin", "23:13", L("Got it. I've set an alarm.", "알았어. 알람 맞췄어."));
            }
            Clock("23:10");
        }

        // ---------------------------------------------------------------- 23:10 four minutes

        IEnumerator FourMinutes()
        {
            var ev = stage.View;
            var taemin = stage.Actor("taemin_seat");
            var eye = stage.Mark("eye_night_br");
            yield return Beat(0, StoryPlace.BreakNight, "eye_night_br", "window_br", () =>
            {
                stage.SetLunch(true);
                TaeminAndOh();
                PhoneAtTenPastEleven();
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.3f);
            });
            yield return Say(null, L("23:10. The wall is still dark. Taemin's tea is still steaming.", "23시 10분. 벽은 아직 어둡다. 태민이의 차에서 아직 김이 난다."));
            yield return Say("think", L("In four minutes her car turns into the yard. She'll say my mother sent her, and I'll be so glad. Not this time.", "4분 뒤에 그 사람 차가 마당으로 들어온다. 어머니한테 들었다고 할 거고, 나는 반가워할 거다. 이번엔 아니다."));
            ev.Move(eye, StoryCamera.Below(taemin.Face, eye), 1.1f, StoryCamera.PersonFov);
            taemin.Watch(null);
            yield return Say("doyun", L("It's Ms. Seo. She's the Teacher.", "서 상담사님이지. 선생님이라는 사람."));
            yield return Say("taemin", L("...Who told you?", "…누가 말해 줬어?"), body: "taemin_seat");
            yield return Say("doyun", L("You did. In half an hour.", "네가. 30분 뒤에."));
            yield return Say(null, L("He looks at you, and then at the clock. He decides not to ask.", "그가 너를 보고, 시계를 본다. 묻지 않기로 한다."));
            yield return Say("doyun", L("What happens at 23:47?", "23시 47분에 무슨 일이 있어?"));
            if (Flag("taeminTold") && Flag("sawNotebook"))
                yield return Say("taemin", L("I said I didn't know. I do. I was ashamed.", "아까 모른다고 했지. 사실은 알아. 창피해서 그랬어."), body: "taemin_seat");
            yield return Say("taemin", L("That's when a file gets closed. If somebody hasn't signed by then, the voice rings the family, and the family pays. She calls it the receipt.", "파일 하나가 끝나는 시간이야. 그때까지 서명을 안 하면, 그 목소리가 가족한테 전화해. 그럼 가족이 돈을 내. 선생님은 그걸 영수증이라고 불러."), body: "taemin_seat");
            yield return Say("doyun", L("Why that minute?", "왜 하필 그 시각인데?"));
            yield return Say("taemin", L("Nobody knows. Jang asked her once. She didn't ring him for a week.", "아무도 몰라. 장 팀장이 한번 물어봤다가, 일주일 동안 연락을 못 받았대."), body: "taemin_seat");
            var oh = stage.Actor("oh");
            ev.See(oh.Face, 0.9f, StoryCamera.PersonFov);
            oh.Watch(null);
            yield return Say("oh", L("Then ring the police, and let them wait in the yard.", "그럼 경찰 불러. 마당에서 기다리라고 해."));
            yield return Say("doyun", L("And what do I say she's done? Been kind to us? There's nothing anywhere with her name on it.", "뭐라고 하죠? 우리한테 잘해 줬다고요? 그 사람 이름이 적힌 게 아무 데도 없어요."));
            yield return Say("think", L("It has to come from her. This once, in her own voice.", "그 사람 입에서 나와야 한다. 이번 한 번은, 그 사람 목소리로."));
            Span("23:14", 4f);
            yield return Errands("ten", L("Sit down and wait for her", "앉아서 기다린다"), "eye_night_br", "table_br", BeforeSheComes);
            if (GameClock.Minutes < GameClock.Parse("23:14"))
                Clock("23:14");
        }

        IEnumerable<Errand> BeforeSheComes()
        {
            yield return new Errand
            {
                key = "taemin", thing = "taemin_br", at = stage.Actor("taemin_seat").Face, minutes = 1f, act = TaeminOutTheBack,
                prompt = L("Taemin out the back with Manager Oh, to the detective", "태민이를 오 반장과 함께 뒷문으로, 류 형사에게"),
            };
            if (!Flag("momReady"))
                yield return new Errand { key = "mom", thing = "PROP_MyPhone", prompt = L("Ring Mom, and give her a rule", "엄마에게 전화해 규칙을 정한다"), minutes = 2f, act = ARuleForMom };
            yield return new Errand
            {
                key = "ryu", thing = "oh_br", at = stage.Actor("oh").Face, minutes = Flag("cameForward") ? 1f : 2f, act = TheLineLeftOpen,
                prompt = Flag("cameForward") ? L("Manager Oh's old phone: ring Detective Ryu, and don't hang up", "오 반장의 옛날 폰: 류 형사에게 걸고 끊지 않는다")
                                             : L("Manager Oh's old phone: ring the police at last, and don't hang up", "오 반장의 옛날 폰: 이제라도 경찰에 걸고 끊지 않는다"),
            };
            if (Flag("sawNotebook") || Flag("voiceStick") || Flag("nameList") || Flag("ownFile") || Flag("formFound"))
                yield return new Errand { key = "proof", thing = "PROP_RedLetter", prompt = L("Everything you have, into Manager Oh's lunch box", "가진 것 전부를 오 반장 도시락통에"), minutes = 1f, act = IntoTheLunchBox };
            yield return new Errand { key = "arin", thing = "window_br", prompt = L("Write to Arin where you're going", "어디로 가는지 아린에게 남긴다"), minutes = 1f, act = TellArinWhere };
        }

        IEnumerator TaeminOutTheBack()
        {
            var ev = stage.View;
            var taemin = stage.Actor("taemin_seat");
            var eye = stage.Mark("eye_night_br");
            ev.Move(eye, StoryCamera.Below(taemin.Face, eye), 0.9f, StoryCamera.PersonFov);
            yield return Say("oh", L("Out by the forklift door. Keep your head down, and don't run. People who run get looked at.", "지게차 문으로 나가자. 고개 숙이고, 뛰지는 마. 뛰면 쳐다봐."));
            yield return Say("taemin", L("If I tell them everything, you won't want to know me any more.", "내가 다 말하면, 너 나 다시는 안 볼 거잖아."), body: "taemin_seat");
            yield return Say("doyun", L("Tell them everything. Then I'll ring you. You'd better pick up.", "전부 말해. 끝나면 내가 전화할게. 꼭 받아."));
            flags["taeminSafe"] = true;
            Chaos(-5, "Taemin is on his way to the police");
            // The two of them go out behind him, and only Manager Oh comes back.
            boxWanted = false;
            ev.Move(eye, stage.Mark("window_br"), 0.9f, 50f);
            yield return new WaitForSeconds(0.45f);
            taemin.Leave(true);
            stage.Actor("oh").Leave(true);
            Sfx.Play(Sfx.RoomDoorOpen, 0.6f);
            yield return Say(null, L("Behind you a door lets some snow in. Manager Oh holds it open with his foot until Taemin is through.", "뒤에서 문이 열리고 눈이 조금 들이친다. 오 반장이 태민이가 나갈 때까지 발로 문을 받치고 있다."));
            stage.Actor("oh").Appear(stage.Mark("oh_br"), true);
        }

        IEnumerator ARuleForMom()
        {
            stage.View.Look(stage.Mark("table_br"), 0.9f, 50f);
            yield return Say("doyun", L("Mom. If I ring you tonight, hang up. Then ring my own number back.", "엄마. 오늘 밤에 내가 전화하면 끊어. 그리고 내 번호로 다시 걸어."));
            yield return Say("momphone", L("Even if you're crying?", "네가 울고 있어도?"));
            yield return Say("doyun", L("Then especially.", "그러면 더."));
            yield return Say("momphone", L("Hang up, and ring you back. I can do that. I've done it once today.", "끊고, 다시 건다. 할 수 있어. 오늘 한 번 해 봤잖아."));
            flags["momReady"] = true;
            Chaos(-5, "Mom has a rule");
            Sfx.Play(Sfx.HangUp, 0.5f);
        }

        IEnumerator TheLineLeftOpen()
        {
            stage.View.See(stage.Actor("oh").Face, 0.9f, StoryCamera.PersonFov);
            yield return Say("oh", L("It's only got buttons. But the battery lasts a week.", "버튼밖에 없는 폰이야. 그래도 배터리는 일주일 가."));
            if (Flag("cameForward"))
            {
                yield return Say("ryuphone", L("I'm listening, Mr. Han. Don't say my name in there. And don't be brave.", "듣고 있습니다, 한도윤 씨. 거기서 제 이름은 부르지 마시고요. 용감해지지도 마세요."));
            }
            else
            {
                yield return Say("doyun", L("Detective Ryu? My name is on a lease in the Hanil Building. In half an hour I'm going to ask the person who put it there.", "류 형사님이죠? 한일빌딩 임대차 계약서에 제 이름이 있습니다. 30분 뒤에, 그걸 거기 올린 사람한테 직접 물어볼 거예요."));
                yield return Say("ryuphone", L("...Leave it on. I'll get my coat.", "…끊지 마세요. 외투 입겠습니다."));
            }
            flags["openLine"] = true;
            Chaos(-5, "the line is open");
            yield return Say(null, L("You put it in the inside pocket of your coat, with the lid up. It's as warm as a hand.", "덮개를 연 채로 외투 안주머니에 넣는다. 사람 손처럼 따뜻하다."));
        }

        IEnumerator IntoTheLunchBox()
        {
            stage.View.Look(stage.Mark("table_br"), 0.9f, 46f);
            var things = new List<string>();
            if (Flag("sawNotebook"))
                things.Add(L("the blue notebook", "파란 공책"));
            if (Flag("voiceStick"))
                things.Add(L("the stick with the voices", "목소리가 든 USB"));
            if (Flag("nameList"))
                things.Add(L("the list of names", "명단"));
            if (Flag("ownFile"))
                things.Add(L("your file", "네 서류철"));
            if (Flag("formFound"))
                things.Add(L("sheet 1 of 2", "2매 중 1매"));
            string all = string.Join(", ", things);
            Sfx.Play(Sfx.Paper, 0.8f);
            yield return Say(null, L($"{char.ToUpper(all[0])}{all.Substring(1)}. It all fits in, on top of the kimchi.", $"{all}. 김치 위에 전부 들어간다."));
            yield return Say("oh", L("In thirty years nobody has ever stolen my lunch.", "30년 동안 내 도시락을 훔쳐 간 놈은 없었어."));
            flags["evidenceOut"] = true;
            Chaos(-5, "the evidence is out of the house");
        }

        static string WhereHeGoes => L("I'm going with Ms. Seo now. Guro, behind the station, second floor, the debt centre. If I haven't written by twenty to twelve, send the police there.", "지금 서 상담사님이랑 나가. 구로역 뒤 건물 2층, 채무상담센터. 11시 40분까지 연락 없으면 거기로 경찰 보내 줘.");

        IEnumerator TellArinWhere()
        {
            stage.View.Look(stage.Mark("window_br"), 0.9f, 50f);
            yield return Say("think", L("\"Tell nobody else.\" That's what she says every time. So I'll tell somebody.", "\"다른 분께는 말씀하지 마세요.\" 매번 그렇게 말한다. 그러니까 말한다."));
            yield return Write("arin", WhereHeGoes, GameClock.Format(GameClock.Minutes));
            flags["arinKnowsCentre"] = true;
            Chaos(-5, "Arin knows where");
            yield return Message("arin", L("Got it. I've set an alarm.", "알았어. 알람 맞췄어."), GameClock.Format(GameClock.Minutes + 1f));
            yield return Say(null, L("\"Got it. I've set an alarm.\" She doesn't ask why. She'll ask tomorrow.", "\"알았어. 알람 맞췄어.\" 이유는 묻지 않는다. 내일 물을 것이다."));
        }

        // ---------------------------------------------------------------- 23:14 for the second time

        IEnumerator SheComesIn()
        {
            var ev = stage.View;
            var seo = stage.Actor("seo_stand");
            boxWanted = false;
            Clock("23:14");
            music.SetTension(0.45f);
            Sfx.Play(Sfx.CarArrives);
            ev.Move(stage.Mark("eye_night_br"), stage.Mark("window_br"), 1.2f, 50f);
            yield return Say(null, L("A light runs along the wall, from left to right, and goes out. Somebody has turned into the yard.", "불빛이 벽을 왼쪽에서 오른쪽으로 훑고 꺼진다. 누가 마당으로 차를 돌려 들어왔다."));
            if (Flag("taeminSafe"))
            {
                stage.Actor("oh").Leave(true);
                Sfx.Play(Sfx.RoomDoorClose, 0.5f);
                yield return Say(null, L("At the back a door clicks shut. Then the one at the front opens.", "뒤쪽에서 문이 딸깍 닫힌다. 그러고 나서 앞문이 열린다."));
            }
            boxWanted = false;
            Sfx.Play(Sfx.RoomDoorOpen);
            ev.Move(stage.Mark("eye_door_br"), stage.Mark("door_br"), 1f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(0.5f);
            Enter("seo_stand", "seo_br", "door_br");
            yield return new WaitForSeconds(1f);
            yield return Say("seo", L("There you are. Your mother said I'd find you here.", "여기 계셨네요. 어머님이 여기 있을 거라고 하시더라고요."), body: "seo_stand");
            // With both told the same place, chapter 5 showed nothing of this.
            if (!Flag("sameGate"))
            {
                yield return Say(null, hersPlace switch
                {
                    "plant" => L("Her eyes go along the lockers, and stop at yours. This time you know what they're looking for.", "시선이 사물함을 하나씩 따라가다가 네 것에서 멈춘다. 이번엔 무엇을 찾는 눈인지 안다."),
                    "home" => L("She takes off her gloves. A single grain of rice falls out of the left one. This time you know whose rice it is.", "장갑을 벗는다. 왼쪽에서 쌀알 하나가 떨어진다. 이번엔 그게 누구네 쌀인지 안다."),
                    _ => L("She takes off her gloves. The fingertips are brown with rust. This time you know which letterbox it's from.", "장갑을 벗는다. 손끝에 갈색 녹이 묻어 있다. 이번엔 어느 우편함의 녹인지 안다."),
                });
            }
            if (!Flag("taeminSafe"))
            {
                flags["taeminThere"] = true;
                seo.Watch(stage.Actor("taemin_seat").Face);
                yield return Say("seo", L("Mr. Kang. You're frozen through. Has anybody asked how you are?", "태민 씨. 꽁꽁 얼었네요. 괜찮냐고 물어봐 준 사람 있어요?"), body: "seo_stand");
                seo.Watch(null);
            }
            else
            {
                yield return Say("seo", L("Two cups? I thought you'd be on your own.", "컵이 두 개네요? 혼자 계신 줄 알았는데."), body: "seo_stand");
                yield return Say("doyun", L("I was thirsty.", "목이 말라서요."));
            }
            patienceFull = patience = 5;
            yield return ChooseNamed("seo6",
                new Answer(L("\"I'm tired. Let me sign, whatever it is.\"", "\"지쳤어요. 뭐든 그냥 서명할게요.\"")),
                new Answer(L("\"I don't know what to do any more. You always do.\"", "\"이제 어떻게 해야 할지 모르겠어요. 상담사님은 늘 아시잖아요.\"")),
                new Answer(L("\"I know who you are.\"", "\"당신이 누군지 알아요.\""), 5));
            if (choice == 2)
            {
                patience = 3;
                yield return Say("seo", L("I should hope so. After a whole month.", "그럼요. 벌써 한 달인데요."), body: "seo_stand");
                yield return Say(null, L("She laughs, quite softly. But she has stopped taking off her coat.", "그가 나직이 웃는다. 하지만 외투를 벗던 손은 멈췄다."));
                yield return Say("doyun", L("I mean it. I'm tired. Let me sign.", "정말이에요. 지쳤어요. 서명할게요."));
            }
            yield return Say("seo", L("Then come along. The kettle's still warm. Once it's signed, you can sleep.", "그럼 같이 가요. 물 아직 따뜻해요. 서명만 하고 나면 주무실 수 있어요."), body: "seo_stand");
            if (Flag("taeminThere"))
            {
                yield return Say("seo", L("And Mr. Kang can be our witness. You'd like that, wouldn't you?", "태민 씨가 증인 해 주면 되겠네요. 괜찮죠?"), body: "seo_stand");
                yield return Say(null, L("Taemin gets up and follows her, like somebody who has been doing so since September.", "태민이가 일어나 따라나선다. 9월부터 그래 온 사람처럼."));
                var oh = stage.Actor("oh");
                var eye = stage.Mark("eye_night_br");
                oh.Watch(null);
                ev.Move(eye, StoryCamera.Below(oh.Face, eye), 1f, StoryCamera.PersonFov);
                yield return Say(null, Flag("evidenceOut")
                    ? L("Manager Oh looks at you over her head, once. He has his lunch box under his arm already. He knows everything except where she's taking you.", "오 반장이 그 사람 머리 너머로 너를 한 번 쳐다본다. 도시락통은 벌써 겨드랑이에 끼고 있다. 네가 어디로 가는지만 빼고 다 안다.")
                    : L("Manager Oh looks at you over her head, once. He knows everything except where she's taking you.", "오 반장이 그 사람 머리 너머로 너를 한 번 쳐다본다. 네가 어디로 가는지만 빼고 다 안다."));
            }
        }

        // ---------------------------------------------------------------- 23:17 her car

        /// <summary>Round to the back seat: the box, and with it whoever sits beside it.</summary>
        void LookBehind()
        {
            Vector3 box = stage.Mark("car_files");
            if (Flag("taeminThere"))
                stage.View.Look(Vector3.Lerp(box, stage.Actor("taemin_seat").Face, 0.5f), 1.1f, 62f);
            else
                stage.View.Look(box, 1.1f, 50f);
        }

        IEnumerator InHerCar()
        {
            var ev = stage.View;
            StoryActor seo = null;
            yield return Beat(1, StoryPlace.CarNight, "eye_car", "car", () =>
            {
                seo = SeoAtTheWheel();
                if (Flag("taeminThere"))
                    stage.Actor("taemin_seat").Appear(stage.Mark("back_car"), true, facing: -90f, watching: stage.Mark("car_road"));
                music.SetTension(0.35f);
            });
            yield return Say(null, Flag("car")
                ? L("Pine, and old paper. This afternoon you still liked that smell.", "솔향과 묵은 종이 냄새. 오늘 오후까지만 해도 좋아하던 냄새다.")
                : L("Her car smells of pine and old paper. An hour ago you'd have liked it.", "차 안에서 솔향과 묵은 종이 냄새가 난다. 한 시간 전이었다면 좋아했을 냄새다."));
            yield return Say("seo", L("Would you put your phone in the box behind you? I ask everybody to. People talk better without one.", "폰은 뒤에 있는 상자에 좀 넣어 주실래요? 다들 그렇게 해요. 폰이 없어야 얘기가 잘 나오거든요."), body: "seo_seat");
            SetPhoneAway(true);
            LookBehind();
            Sfx.Play(Sfx.DrawerClose, 0.5f);
            yield return Say(null, Flag("openLine")
                ? L("It drops between the folders. In your coat the other one lies against your ribs, and the line is open.", "폰이 서류철 사이로 떨어진다. 외투 속에는 다른 폰이 갈비뼈에 닿아 있다. 아직 통화 중이다.")
                : L("It drops between the folders. Now there's only what you remember.", "폰이 서류철 사이로 떨어진다. 이제 남은 건 기억뿐이다."));
            yield return Say("think", L("They write a card about everybody. So I'll write one about her. I know how it's done now.", "그놈들은 누구에 대해서든 카드를 쓴다. 그럼 나도 그 사람의 카드를 쓴다. 이제 쓰는 법을 안다."));
            var asked = new HashSet<string>();
            while (asked.Count < 4)
            {
                var spots = new List<Spot>();
                void See(string key, string thing, string prompt, System.Func<IEnumerator> act)
                {
                    if (!asked.Contains(key))
                        spots.Add(new Spot { key = key, thing = thing, prompt = prompt, act = () => Once(key, act) });
                }
                See("coupons", "PROP_Coupons", L("The vouchers", "커피 교환권"), TheVouchers);
                See("workphone", "PROP_SecondPhone", L("The phone between the seats", "좌석 사이의 휴대폰"), TheWorkPhone);
                See("files", "PROP_Files", L("The box on the back seat", "뒷좌석의 상자"), TheFiles);
                See("her", "car_seo", L("Ms. Seo", "서 상담사"), TheWatchOnHisWrist);
                yield return LookAround("car6", asked.Count == 0 ? null : L("That will do for a card", "카드 한 장은 채웠다"), "eye_car", "car", spots.ToArray());
                if (waitNow)
                    break;
            }
            yield return Paper(StoryCallCard.Whole(StoryContent.CardSeo(known)));
            yield return Say("think", L("Ask her to teach you. Never accuse her. By her own rules, then.", "가르쳐 달라고 할 것. 절대 따지지 말 것. 그 사람 규칙 그대로."));

            IEnumerator Once(string key, System.Func<IEnumerator> act)
            {
                asked.Add(key);
                yield return act();
                EnoughLooking();
                ev.Move(stage.Mark("eye_car"), stage.Mark("car"), 0.9f, 62f);
            }

            IEnumerator TheVouchers()
            {
                ev.Look(stage.Mark("car_coupons"), 1.1f, 40f);
                yield return Say(null, L("Coffee vouchers, with a rubber band round them. \"30-second voice survey.\"", "고무줄로 묶은 커피 교환권. \"30초 음성 설문.\""));
                yield return Say("think", Flag("sawCarVouchers")
                    ? L("This afternoon I thought: how nice, free coffee. Siwoo's voice cost them one Americano.", "오후에는 공짜 커피라고만 생각했다. 시우 목소리 값은 아메리카노 한 잔이었다.")
                    : Flag("sawVouchers") ? L("The same stack, the same rubber band as in Taemin's locker. Siwoo's voice cost them one Americano.", "태민이 사물함에 있던 것과 똑같은 뭉치, 똑같은 고무줄. 시우 목소리 값은 아메리카노 한 잔이었다.")
                    : L("So this is where the surveys come from. Siwoo's voice cost them one Americano.", "그 설문이 여기서 나온 거였다. 시우 목소리 값은 아메리카노 한 잔이었다."));
                Know(L("Buys voices. One coffee each.", "목소리를 산다. 한 명에 커피 한 잔."));
            }

            IEnumerator TheWorkPhone()
            {
                stage.LightWorkPhone(true);
                Sfx.Play(Sfx.Buzz, 0.7f);
                ev.Look(stage.Mark("car_phone"), 1f, 40f);
                yield return Say(null, Flag("sawCarPhone")
                    ? L("The second phone lights up between the seats. She turns it over without looking, and this time you see how quickly.", "좌석 사이에서 두 번째 휴대폰이 켜진다. 보지도 않고 뒤집는다. 얼마나 빠른지가 이번엔 보인다.")
                    : L("A second phone lights up between the seats. She turns it over without looking, and very quickly.", "좌석 사이에서 두 번째 휴대폰이 켜진다. 보지도 않고, 아주 빠르게 뒤집는다."));
                stage.LightWorkPhone(false);
                yield return Say("doyun", L("Who rings you at this hour?", "이 시간에 누가 전화해요?"));
                yield return Say("seo", L("People who can't sleep.", "잠 못 드는 분들이요."), body: "seo_seat");
                Know(L("Her work phone rings all night. Jang doesn't sleep either.", "업무용 폰이 밤새 울린다. 장 팀장도 잠을 안 잔다."));
            }

            IEnumerator TheFiles()
            {
                LookBehind();
                if (Flag("hayoungWitness") || Flag("formsLady"))
                {
                    flags["oneWoman"] = true;
                    yield return Say(null, L("Jeong Hayoung. Baek Sangho. Shin Arin. Han Siwoo. Yours is the thickest.", "정하영. 백상호. 신아린. 한시우. 네 것이 제일 두껍다."));
                    if (Flag("hayoungWitness") && Flag("formsLady"))
                    {
                        yield return Say("think", L("The lady with the coffee at the college. The lady who does the forms for the old people. Three of their sources, and it's always the same woman.", "대학교에서 커피를 주던 분. 경로당에서 서류를 봐 주던 분. 제보자 번호는 세 개인데, 전부 같은 여자다."));
                        Know(L("Sources 2, 4 and 5 are one woman.", "2번, 4번, 5번 제보자는 한 사람이다."));
                    }
                    else if (Flag("hayoungWitness"))
                    {
                        yield return Say("think", L("The lady with the coffee at Hayoung's college. She has two numbers at least, and it's the same woman.", "하영 씨 학교에서 커피를 주던 분. 제보자 번호가 적어도 두 개인데, 같은 여자다."));
                        Know(L("Sources 2 and 4 are one woman.", "2번, 4번 제보자는 한 사람이다."));
                    }
                    else
                    {
                        yield return Say("think", L("The lady who does the forms for the old people. She has two numbers at least, and it's the same woman.", "경로당에서 서류를 봐 주던 분. 제보자 번호가 적어도 두 개인데, 같은 여자다."));
                        Know(L("Sources 2 and 5 are one woman.", "2번, 5번 제보자는 한 사람이다."));
                    }
                }
                else
                {
                    yield return Say(null, L("Jeong Hayoung. Baek Sangho. You read both of those names off a card tonight.", "정하영. 백상호. 오늘 저녁 카드에서 읽은 이름들이다."));
                    yield return Say("think", Flag("sawCarFiles")
                        ? L("She keeps everything. She told me so, and I thought it was a kindness.", "다 모아 둔다고 했다. 직접 말해 줬는데, 나는 그게 친절인 줄 알았다.")
                        : L("So that's where the cards come from.", "그 카드들이 여기서 나온 거였다."));
                    Know(L("Has a file on everybody I rang tonight.", "내가 오늘 전화한 사람들의 파일을 가지고 있다."));
                }
            }

            IEnumerator TheWatchOnHisWrist()
            {
                ev.Move(stage.Mark("eye_car"), StoryCamera.Below(seo.Face, stage.Mark("eye_car")), 1f, StoryCamera.PersonFov);
                yield return Say("seo", L("Is it still slow, your father's watch?", "아버님 시계, 아직도 늦어요?"), body: "seo_seat");
                flags["watchSlow"] = true;
                yield return Say(null, L("It lost four minutes a week, all through your childhood. You've never told anybody that. There was nobody to tell.", "네가 어릴 때부터 일주일에 4분씩 늦던 시계다. 아무한테도 말한 적이 없다. 말할 사람도 없었다."));
                yield return Say("think", L("She's seen it before. On another wrist.", "전에 본 적이 있는 거다. 다른 사람 손목에서."));
                Know(L("Knew Dad's watch before I wore it.", "내가 차기 전부터 아빠 시계를 알았다."));
            }

            void Know(string what)
            {
                known.Add(what);
                Sfx.Play(Sfx.Pen, 0.7f);
            }
        }

        // ---------------------------------------------------------------- 23:32 her room

        IEnumerator HerRoom()
        {
            bar.SetBeats(StoryContent.Beats6(true));
            bar.SetBeat(1);
            yield return Beat(2, StoryPlace.Centre, "eye_enter_ce", "room_ce", () =>
            {
                if (Flag("taeminThere"))
                    stage.Actor("taemin_out").Appear(stage.Mark("taemin_ce"), true, watching: stage.Mark("table_ce"));
                music.SetTension(0.25f);
            });
            yield return Say(null, L("It's the kindest room you know. Lamplight, a rug, two soft chairs. You've cried in one of them.", "네가 아는 가장 다정한 방이다. 스탠드 불빛, 러그, 푹신한 의자 두 개. 너는 저 의자에서 운 적이 있다."));
            yield return Say(null, L("She has carried the box up herself, and pushes it under the desk with her foot. Then she puts the kettle on, behind you.", "상자는 직접 들고 올라와 발로 책상 밑에 밀어 넣는다. 그러고는 네 등 뒤에서 물을 올린다."));
            Sfx.Play(Sfx.Kettle, 0.6f);
            yield return Say("seo", L("Have a look round, if you like. It calms people down. One sugar, isn't it?", "좀 둘러보셔도 돼요. 다들 그러면 진정되더라고요. 설탕 하나 맞죠?"), body: "seo_stand");
            Span("23:40", 8f);
            yield return Errands("centre6", L("Sit down in the low chair", "낮은 의자에 앉는다"), "eye_enter_ce", "room_ce", WhatIsInHerRoom);
            if (GameClock.Minutes < GameClock.Parse("23:40"))
                Clock("23:40");
        }

        IEnumerable<Errand> WhatIsInHerRoom()
        {
            yield return new Errand { key = "papers", thing = "PROP_Papers", prompt = L("What you're to sign tonight", "오늘 밤 서명할 종이들"), minutes = 2f, act = ThePapers };
            yield return new Errand { key = "shelf", thing = "PROP_FileDad", prompt = L("The shelf with the names", "이름이 꽂힌 책장"), minutes = 2f, act = TheShelf };
            yield return new Errand { key = "desk", thing = "VOICE_ScreenC", at = stage.Mark("desk_ce") + Vector3.up * 0.15f, prompt = L("Her desk", "그 사람의 책상"), minutes = 2f, act = TheDesk };
            yield return new Errand { key = "store", thing = "store_ce", prompt = Flag("tag") ? L("Something is chirping behind that wall", "저 벽 뒤에서 뭔가 삑삑거린다") : L("A door one could overlook", "눈에 잘 띄지 않는 문"), minutes = 2f, act = TheStore };
            yield return new Errand { key = "clock", thing = "clock_ce", prompt = L("The clock", "시계"), minutes = 1f, act = TheClock };
            yield return new Errand { key = "cert", thing = "cert_ce", prompt = L("The certificate", "자격증"), minutes = 1f, act = TheCertificate };
        }

        IEnumerator ThePapers()
        {
            var ev = stage.View;
            ev.Move(stage.Mark("eye_table_ce"), stage.Mark("table_ce"), 1.4f, 44f);
            yield return Say(null, L("On top: consent to counselling. Under it: a promise to pay. And at the bottom a statement.", "맨 위는 상담 동의서. 그 밑은 채무 변제 확약서. 그리고 맨 아래는 사실 확인서."));
            flags["sawStatement"] = true;
            yield return Say(null, L("\"I, Han Doyun, rented and ran the office on the fourth floor of the Hanil Building.\" It only wants a signature.", "\"본인 한도윤은 한일빌딩 4층 사무실을 임차하여 운영하였습니다.\" 서명 칸만 비어 있다."));
            boxWanted = false;
            Sfx.Play(Sfx.Paper);
            stage.LiftTheForm();
            yield return new WaitForSeconds(0.8f);
            flags["sawCarbon"] = true;
            yield return Say(null, L("You lift the consent form. There's a blue carbon under it, and under that November's lease, with your name pressed into it.", "동의서를 들춘다. 그 밑에 파란 먹지가 있고, 먹지 밑에는 11월의 임대차 계약서가 있다. 꾹 눌린 네 이름과 함께."));
            yield return Say("think", Flag("formFound") ? L("Sheet 2 of 2.", "2매 중 2매.") : L("\"Press hard, please.\" So that was why.", "\"꾹 눌러 주세요.\" 그래서였구나."));
        }

        IEnumerator TheShelf()
        {
            var ev = stage.View;
            ev.Move(stage.Mark("eye_shelf_ce"), stage.Mark("shelf_ce") + Vector3.up * 0.25f, 1.6f, 50f);
            yield return Say(null, L("Names, row upon row. Next to yours stands an older one, bleached by the sun. Han Jeongsu.", "이름들이 줄지어 꽂혀 있다. 네 것 옆에 햇볕에 바랜 오래된 파일이 하나 있다. 한정수."));
            Sfx.Play(Sfx.Heart);
            yield return Say("think", L("Dad.", "아빠."));
            stage.Find("PROP_FileDad")?.gameObject.SetActive(false);
            Sfx.Play(Sfx.Paper);
            flags["sawDadFile"] = true;
            yield return Say(null, L("Her handwriting, from seven years ago. \"Brings tangerines. Laughs when he's ashamed. His family knows nothing.\"", "7년 전 그 사람의 글씨다. \"귤을 가져온다. 부끄러우면 웃는다. 가족은 아무것도 모른다.\""));
            yield return Say(null, L("The last page has only one line. \"23:47. He rang. I didn't pick up.\"", "마지막 장에는 한 줄뿐이다. \"23시 47분. 전화가 왔다. 받지 않았다.\""));
            yield return Say("think", L("It was the night his heart stopped. And none of us knew he had anybody he could ring.", "아빠 심장이 멎은 날 밤이다. 전화할 데가 있었다는 걸 우리 중 아무도 몰랐다."));
            stage.Find("PROP_FileDad")?.gameObject.SetActive(true);
        }

        IEnumerator TheDesk()
        {
            var ev = stage.View;
            ev.Move(stage.Mark("eye_desk_ce"), stage.Mark("desk_ce"), 1.6f, 50f);
            flags["sawDesk"] = true;
            yield return Say(null, L("HAN DOYUN, 41:07. HAN SIWOO, 03:12. And under them a big round button: Call.", "한도윤, 41분 7초. 한시우, 3분 12초. 그리고 그 밑에 커다랗고 둥근 버튼. 전화 걸기."));
            stage.LightCentrePhone(true);
            Sfx.Play(Sfx.Buzz, 0.7f);
            yield return Say(null, L("The phone beside it lights up without a sound. 070-8830-4417.", "옆에 놓인 폰이 소리 없이 켜진다. 070-8830-4417."));
            yield return Say("think", L("That's Jang. He's waiting for her to tell him that I've signed.", "장 팀장이다. 내가 서명했다는 말을 기다리고 있다."));
            stage.LightCentrePhone(false);
            if (Flag("formsLady"))
                yield return Say(null, L("Beside the lamp stands a tin of pine sweets.", "스탠드 옆에 솔잎 사탕 통이 놓여 있다."));
        }

        IEnumerator TheStore()
        {
            var ev = stage.View;
            ev.Move(stage.Mark("eye_store_ce"), stage.Mark("store_ce"), 1.6f, 56f);
            yield return new WaitForSeconds(1.3f);
            Sfx.Play(Sfx.RoomDoorOpen, 0.5f);
            stage.Swing("DOOR_Store", true, 1f);
            flags["sawStore"] = true;
            if (Flag("tag"))
            {
                yield return new WaitForSeconds(0.9f);
                ev.Look(stage.Mark("keys_ce"), 0.9f, 40f);
                Sfx.Play(Sfx.TagChirp, 0.6f);
                flags["keysFound"] = true;
                yield return Say(null, L("Boxes from the fourth floor, with the mover's tape still on them. On the topmost lie your keys, chirping.", "4층에서 온 상자들. 이삿짐 테이프가 그대로다. 맨 위 상자에서 네 열쇠가 삑삑 울고 있다."));
                yield return Say("think", L("I dropped them into their van. And here they are, at hers. I leave them where they are. They're proof.", "그놈들 트럭에 떨어뜨린 열쇠다. 그게 그 사람 방에 있다. 그대로 둔다. 증거니까."));
            }
            else
            {
                yield return Say(null, L("Boxes with the mover's tape from the fourth floor, a crate of headsets, a tray of cheap phones.", "4층에서 본 이삿짐 테이프가 붙은 상자들, 헤드셋 한 상자, 싸구려 휴대폰 한 판."));
                yield return Say("think", L("So this is where other people's voices go at night.", "남의 목소리들이 밤에 돌아와 쉬는 곳이 여기였다."));
            }
            stage.Swing("DOOR_Store", false, 0.8f);
        }

        IEnumerator TheClock()
        {
            stage.View.Look(stage.Mark("clock_ce"), 1f, 40f);
            flags["knowsClock"] = true;
            yield return Say(null, Flag("heardClock")
                ? L("You shut your eyes. It's the same tick, a little slower than a second. It lies under all forty-one minutes.", "눈을 감는다. 같은 소리다. 1초보다 조금 느리다. 41분 내내 밑에 깔려 있던 소리다.")
                : L("You've looked at it every time you didn't know where to look. It has heard everything you ever said here.", "눈 둘 곳이 없을 때마다 쳐다보던 시계다. 네가 여기서 한 말을 전부 들은 시계다."));
        }

        IEnumerator TheCertificate()
        {
            stage.View.Move(stage.Mark("eye_cert_ce"), stage.Mark("cert_ce"), 1.5f, 42f);
            yield return Say(null, L("\"Korean Family Recovery Association.\" You'd only ever looked at the gold seal. You've never heard of any such association. Nobody has.", "\"한국가계회생지원협회.\" 늘 금색 도장만 봤다. 그런 협회는 들어 본 적이 없다. 아무도 없을 것이다."));
        }
    }
}
