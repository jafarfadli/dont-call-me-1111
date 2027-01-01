using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Chapter 3, the station: Siwoo at locker 17, a phone that speaks with Doyun's voice, an old lady with an envelope; and
    /// the evening after it, until the watch stops once more.
    /// </summary>
    public partial class StoryDirector
    {
        // ---------------------------------------------------------------- 15:45 or 16:05 the station
        IEnumerator TheStation()
        {
            var ev = stage.View;
            bool trusted = Flag("trusted");
            var siwoo = stage.Actor("siwoo_out");
            yield return Beat(4, StoryPlace.Station, "eye_enter", "hall", () =>
            {
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.5f);
                stage.SetSiwoosEnvelope(!trusted);
                stage.SetLeesEnvelope(trusted);
                stage.SetLocker(trusted, false);
                siwoo.Appear(stage.Mark("siwoo_st"), true, watching: stage.Mark("locker17"));
            });
            if (Flag("car"))
                yield return Say(null, L("Ms. Seo stays in the car. \"Somebody has to keep the engine running.\"", "서 상담사는 차에 남는다. \"시동은 누가 켜 둬야죠.\""));
            yield return Say(null, L("Yeongdeungpo Station. The sun is low behind you, and everybody here is going somewhere.", "영등포역. 등 뒤에서 낮은 해가 비친다. 다들 어디론가 가고 있다."));
            yield return Say("think", trusted
                ? L("Locker 17.", "17번 보관함.")
                : Flag("knowsLockers") ? L("The lockers. It's always the lockers.", "보관함. 늘 보관함이라고 했다.") : L("A boy in a school coat. Where would they send him?", "교복 외투 입은 애 하나. 어디로 보냈을까?"));
            yield return LookAround("hall", null, "eye_enter", "hall",
                new Spot { key = "lockers", thing = "lockers", prompt = L("Go to the lockers", "보관함으로 가기"), act = ToTheLockers },
                new Spot { key = "board", thing = "gates", prompt = L("The departures board", "출발 안내판"), act = Board },
                new Spot { key = "police", thing = "police_st", prompt = L("The railway police", "철도경찰"), act = PoliceWindow });
            if (trusted)
                yield return TheSameBoy();
            else
                yield return TwoOfThem();
            yield return LockerSeventeen();
            yield return PeopleBelieveYou();

            IEnumerator ToTheLockers()
            {
                EnoughLooking();
                yield return Walk("eye_siwoo", "locker17", 2.4f, 5);
            }

            IEnumerator Board()
            {
                ev.Move(stage.InTheHall, stage.Mark("gates") + Vector3.up * 1.5f, 1.6f, 40f);
                yield return Say(null, L("A train every ten minutes. If that voice tells him to get on one, he'll get on.", "10분마다 기차가 떠난다. 그 목소리가 타라고 하면, 시우는 탈 것이다."));
            }

            IEnumerator PoliceWindow()
            {
                yield return Walk("eye_police", "police_st", 2.4f, 6, 54f);
                yield return Say(null, Flag("reported")
                    ? L("A light, a cap, a coat, nobody. But Siwoo is on their screen, pulling a face. They're out looking for him.", "불은 켜져 있고 모자와 외투뿐, 사람은 없다. 화면엔 웃긴 표정의 시우. 다들 시우를 찾으러 나갔다.")
                    : L("A light, a cap, a coat, and nobody behind the glass.", "불은 켜져 있고 모자와 외투가 걸려 있다. 창 안에 사람은 없다."));
            }
        }

        // ---------------------------------------------------------------- he believed him
        IEnumerator TheSameBoy()
        {
            var ev = stage.View;
            var siwoo = stage.Actor("siwoo_out");
            siwoo.Watch(null);
            ev.See(siwoo.Face, 1f, StoryCamera.PersonFov);
            yield return Say(null, L("He watches your mouth as you come, as if it might say the wrong thing.", "시우는 네 입을 본다. 거기서 엉뚱한 말이 나올까 봐."));
            yield return Say("siwoo", L("Say something.", "아무 말이나 해 봐."), body: "siwoo_out");
            yield return Say("doyun", L("Six out of ten.", "6점."));
            yield return Say(null, L("It takes him a second. Then he has hold of your sleeve, the way he did when he was small.", "1초쯤 걸린다. 그러고는 어릴 때처럼 네 소매를 꼭 잡는다."));
            yield return Say("siwoo", L("You rang me, hyung. You said you'd hurt somebody, and I had to fetch an envelope or you'd go to prison.", "형이 전화했어. 사람을 다치게 했다고, 봉투 하나만 갖다주면 감옥은 안 간다고."), body: "siwoo_out");
            yield return Say(null, L("He has the code for locker 17. He types it in for you.", "17번 보관함 비밀번호를 안다고 한다. 시우가 번호를 누른다."));
            ev.Move(stage.Mark("eye_locker17"), stage.Mark("locker17"), 1.2f, 50f);
            yield return new WaitForSeconds(0.9f);
            stage.OpenLocker();
            Sfx.Play(Sfx.LockerDoor);
            yield return new WaitForSeconds(0.9f);
            Sfx.Play(Sfx.Buzz, 0.7f);
            yield return Say(null, L("There's nothing in it but a phone, and somebody is already on it.", "안에는 휴대폰 하나뿐이다. 벌써 통화 중이다."));
            yield return Take("PROP_RingPhone", L("Pick it up", "전화를 든다"), "ringphone");
            // From here on it is Siwoo's face that matters: one voice, and two brothers.
            ev.Move(stage.Mark("eye_siwoo"), StoryCamera.Below(siwoo.Face, stage.Mark("eye_siwoo")), 1.3f, 46f);
            yield return Say("clone", L("Siwoo? Don't listen to him. He isn't me.", "시우야? 그 사람 말 듣지 마. 나 아니야."));
            yield return Say(null, L("It isn't like your voice. It is your voice.", "비슷한 목소리가 아니다. 네 목소리다."));
            yield return ChooseNamed("clone",
                new Answer(L("\"This is Han Doyun. Who are you?\"", "\"한도윤입니다. 누구세요?\""), 5),
                new Answer(L("Hang up", "끊는다")));
            if (choice == 0)
            {
                yield return Say("doyun", L("This is Han Doyun. Who are you?", "한도윤입니다. 누구세요?"));
                yield return Say("clone", L("This is Han Doyun. Who are you?", "한도윤입니다. 누구세요?"));
                yield return Say(null, L("Word for word, half a second behind you. Siwoo presses the red button for you.", "토씨 하나 안 틀리고 0.5초 뒤에 따라온다. 시우가 대신 빨간 버튼을 누른다."));
            }
            Sfx.Play(Sfx.HangUp);
            yield return OldLady();
            if (Flag("toldArin"))
            {
                Enter("arin_door", "arin_st", "eye_enter");
                yield return new WaitForSeconds(1f);
                yield return Say("arin", L("I've been up and down every platform. ...Siwoo!", "승강장을 다 돌았어. …시우야!"), body: "arin_door");
                stage.Actor("arin_door").Appear(stage.BesideSiwoo, comingFrom: stage.BesideSiwoo + new Vector3(0.5f, 0f, -1.6f), hurry: 1.6f, watching: siwoo.Face);
                ev.Move(stage.Mark("eye_siwoo"), Vector3.Lerp(siwoo.Face, stage.BesideSiwoo + Vector3.up * siwoo.Face.y, 0.4f) + Vector3.down * 0.12f, 1f, StoryCamera.PersonFov);
                yield return Say(null, L("She has him by both shoulders before he can say he's fine.", "괜찮다고 말할 틈도 없이 아린이가 시우의 두 어깨를 붙잡는다."));
            }
        }

        IEnumerator OldLady()
        {
            var ev = stage.View;
            ev.Move(stage.Mark("eye_lee") + new Vector3(0f, 0f, 1.1f), stage.Mark("lee_st") + Vector3.up * 1.2f, 1.3f, StoryCamera.PersonFov);
            Enter("lee", "lee_st", "eye_enter");
            yield return new WaitForSeconds(1.2f);
            yield return Say(null, L("An old lady has stopped in front of the lockers. She holds an envelope in both hands and reads the numbers one by one.", "할머니 한 분이 보관함 앞에 멈춰 선다. 두 손으로 봉투를 쥐고 번호를 하나씩 읽는다."));
            yield return Say("lee", L("Excuse me, dear. Which one is seventeen? My son says to put it in there.", "저기, 학생. 17번이 어디예요? 우리 아들이 거기다 넣으라고 해서."));
            yield return Say("think", L("Lee Oksoon, seventy-one. Until now she was only a name to me.", "이옥순, 일흔한 살. 여태 이름만 알았다. 얼굴은 처음 본다."));
            var said = new HashSet<string>();
            while (!Flag("leeSaved"))
            {
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text, int change, bool remembers = false)
                {
                    if (said.Contains(key))
                        return;
                    keys.Add(key);
                    answers.Add(new Answer(text, change, remembers));
                }
                Can("scam", L("\"Don't. It's a scam.\"", "\"넣지 마세요. 사기예요.\""), 0);
                Can("name", L("\"Ms. Lee Oksoon? Please don't put it in there.\"", "\"이옥순 씨죠? 거기 넣지 마세요.\""), 5, true);
                Can("ring", L("\"Ring your son. On the number you've always had.\"", "\"아드님한테 전화해 보세요. 원래 알던 번호로요.\""), -10);
                Can("siwoo", L("\"Siwoo, tell her who rang you.\"", "\"시우야, 너한테 누가 전화했는지 말씀드려.\""), -10);
                yield return ChooseNamed("lee", answers.ToArray());
                string key = keys[choice];
                said.Add(key);
                switch (key)
                {
                    case "scam":
                        yield return Say("lee", L("I know my own son's voice, young man.", "내 아들 목소리를 내가 모를까 봐요?"));
                        break;
                    case "name":
                        yield return Say("lee", L("How do you know my name? My son said somebody would try to stop me.", "내 이름을 어떻게 알아요? 누가 말릴 거라고 우리 아들이 그랬는데."));
                        break;
                    case "siwoo":
                        yield return Say("siwoo", L("My brother rang me, grandma. In his own voice. He was at work the whole time.", "할머니, 저도 형 목소리로 전화 받았어요. 근데 형은 계속 회사에 있었대요."), body: "siwoo_out");
                        yield return Say(null, L("She looks at him, and at you, and at the phone in her bag. She rings her son.", "할머니가 시우를 보고, 너를 보고, 가방 속 전화기를 본다. 그리고 아들에게 전화한다."));
                        flags["leeSaved"] = true;
                        break;
                    default:
                        flags["leeSaved"] = true;
                        break;
                }
            }
            ev.See(stage.Actor("lee").Face, 1.2f, 38f);
            yield return Say("lee", L("...He's at work. He says he hasn't rung me since Sunday.", "…회사래요. 일요일 뒤로는 전화한 적이 없대요."));
            stage.SetLeesEnvelope(false);
            Sfx.Play(Sfx.Paper);
            yield return Say(null, L("She puts the envelope back in her bag and holds the bag shut.", "할머니는 봉투를 다시 가방에 넣고, 가방을 꼭 쥔다."));
        }

        // ---------------------------------------------------------------- he did not
        IEnumerator TwoOfThem()
        {
            var ev = stage.View;
            var siwoo = stage.Actor("siwoo_out");
            siwoo.Watch(null);
            ev.See(siwoo.Face, 1f, StoryCamera.PersonFov);
            yield return Say(null, L("There. A school coat, and a thick envelope held against it.", "저기 있다. 교복 외투에, 두툼한 봉투를 안고 있다."));
            yield return Say("siwoo", L("Hyung? But you're at work. You're still on the phone with me.", "형? 회사라며. 지금도 나랑 통화하고 있잖아."), body: "siwoo_out");
            yield return Say("clone", L("Siwoo? Don't listen to him. He isn't me.", "시우야? 그 사람 말 듣지 마. 나 아니야."));
            yield return Say(null, L("Your own voice, out of the phone in his hand. It isn't his: it was in the locker. He looks at your mouth. It hasn't moved.", "시우 손에 든 전화에서 네 목소리가 나온다. 시우 폰이 아니라 보관함에 있던 폰이다. 시우가 네 입을 본다. 움직이지 않았다."));
            Sfx.Play(Sfx.HangUp);
            yield return Say("siwoo", L("An old lady put this in the locker. She was crying. I took it out, hyung.", "할머니가 울면서 넣고 갔어. 그걸 내가 꺼냈어, 형."), body: "siwoo_out");
            yield return Say("think", L("Lee Oksoon, seventy-one. Everything she has.", "이옥순, 일흔한 살. 전 재산이다."));
            if (Flag("toldArin"))
            {
                Enter("arin_door", "arin_st", "eye_enter");
                stage.Actor("lee").Appear(stage.Mark("lee_st"), comingFrom: stage.Mark("lee_st") + new Vector3(-1.6f, 0f, 0.2f), hurry: 0.8f);
                yield return new WaitForSeconds(1f);
                yield return Say("arin", L("There you are! She was sitting on the steps outside. She won't go home without it.", "여기 있었네! 이분, 밖에 계단에 앉아 계셨어. 그거 없이는 집에 못 가신대."), body: "arin_door");
                ev.See(siwoo.Face, 1.1f, 46f);
                yield return Say(null, L("Siwoo holds the envelope out with both hands. He can't look at her.", "시우가 두 손으로 봉투를 내민다. 얼굴은 못 본다."));
                stage.SetSiwoosEnvelope(false);
                stage.SetLeesEnvelope(true);
                Sfx.Play(Sfx.Paper);
                var near = stage.Mark("eye_lee") + new Vector3(0f, 0f, 1.1f);
                ev.Move(near, StoryCamera.Below(stage.Actor("lee").Face, near), 1.4f, 44f);
                yield return Say("lee", L("Oh... you're only a child.", "아이고… 너도 애구나."));
                flags["leeSaved"] = true;
                Chaos(-10, "the envelope went back to her");
                yield break;
            }
            yield return ChooseNamed("envelope",
                new Answer(L("\"We're taking it to the railway police.\"", "\"철도경찰에 맡기자.\""), -10),
                new Answer(L("\"Put it back. We're leaving.\"", "\"도로 넣어. 가자.\""), 0),
                new Answer(L("\"Give it to me.\"", "\"나한테 줘.\""), 5));
            stage.SetSiwoosEnvelope(false);
            Sfx.Play(Sfx.Paper);
            switch (choice)
            {
                case 0:
                    flags["envelopePolice"] = flags["leeSaved"] = true;
                    yield return Walk("eye_police", "police_st", 2.4f, 5);
                    yield return Say(null, L("Nobody is behind the glass. You push the envelope through the slot with a note: Lee Oksoon, seventy-one. Please ring her.", "창 안에는 아무도 없다. 쪽지와 함께 봉투를 밀어 넣는다. 이옥순 씨, 71세. 꼭 전화해 주세요."));
                    break;
                case 1:
                    flags["envelopeBack"] = true;
                    ev.Move(stage.Mark("eye_locker17"), stage.Mark("locker17"), 1.2f, 50f);
                    stage.SetLocker(false, true);
                    stage.OpenLocker();
                    Sfx.Play(Sfx.LockerDoor);
                    yield return Say(null, L("He puts it back where he found it.", "시우가 있던 자리에 도로 넣는다."));
                    stage.OpenLocker(false);
                    Sfx.Play(Sfx.LockerDoor);
                    yield return Say(null, L("The door shuts on it. Somebody will come for it, and it won't be her.", "문이 닫힌다. 누군가 가지러 올 것이다. 그 할머니는 아니다."));
                    break;
                default:
                    flags["envelopeTaken"] = true;
                    ev.Look(stage.Mark("cctv"), 1.3f, 26f);
                    yield return Say(null, L("You take it. Three million won is heavier than you thought. Above the lockers, a camera looks straight at you.", "봉투를 받아 든다. 300만 원은 생각보다 무겁다. 보관함 위에서 카메라가 너를 똑바로 내려다본다."));
                    break;
            }
        }

        // ---------------------------------------------------------------- locker 17
        IEnumerator LockerSeventeen()
        {
            Clock("16:14");
            stage.View.Move(stage.Mark("eye_lockers"), stage.Mark("lockers"), 1.5f, 58f);
            yield return Say("think", L("Somebody rented that locker. Somebody is coming back to it.", "누군가 저 보관함을 빌렸다. 누군가 다시 올 거다."));
            var keys = new List<string>();
            var answers = new List<Answer>();
            void Can(string key, string text, int change)
            {
                keys.Add(key);
                answers.Add(new Answer(text, change));
            }
            Can("own", L("Call 112 about locker 17", "112에 17번 보관함을 신고한다"), Listening ? 0 : -5);
            if (Listening)
                Can("pay", L("Call 112 from the pay phone", "공중전화로 112에 신고한다"), -5);
            Can("home", L("Take Siwoo home first", "시우부터 집에 데려간다"), 0);
            yield return ChooseNamed("locker", answers.ToArray());
            switch (keys[choice])
            {
                case "own" when Listening:
                    flags["falsePolice"] = true;
                    Sfx.Play(Sfx.HoldTune);
                    yield return Say(null, L("A little tune plays. Somebody who isn't the police thanks you, and asks for the number of the locker again.", "짧은 대기음이 흐른다. 경찰이 아닌 누군가가 고맙다며 보관함 번호를 다시 묻는다."));
                    Chaos(5, "the app answered for 112");
                    break;
                case "home":
                    yield return Say(null, L("You want him out of here. The locker can wait.", "시우를 여기서 데리고 나가는 게 먼저다. 보관함은 나중 일이다."));
                    break;
                default:
                    if (keys[choice] == "pay")
                    {
                        yield return Walk("eye_payphone", "payphone", 2.2f, 4, 54f);
                        Sfx.Play(Sfx.Handset);
                    }
                    flags["reportedLocker"] = true;
                    yield return Say("deskpolice", L("Police. Locker 17 at Yeongdeungpo Station. Please don't touch it. And your name?", "경찰입니다. 영등포역 17번 보관함이요. 손대지 마세요. 신고하시는 분 성함은요?"));
                    yield return Say("doyun", L("Han Doyun.", "한도윤입니다."));
                    break;
            }
        }

        IEnumerator PeopleBelieveYou()
        {
            var ev = stage.View;
            // Anybody here could have sent it.
            ev.Move(stage.Mark("eye_enter"), stage.Mark("hall"), 1.8f, 56f);
            yield return Message("unknown", L("Voice message (0:05)", "음성 메시지 (0:05)"), "16:21");
            yield return Say(null, L("A voice message, from no number at all. You press play.", "음성 메시지가 왔다. 번호는 없다. 재생을 누른다."));
            music.SetTension(0.7f);
            yield return Say("clone", L("People believe you, Doyun. That's all we need.", "사람들이 네 말은 믿더라, 도윤아. 우린 그거면 돼."));
            Sfx.Play(Sfx.Heart, 0.9f);
            yield return new WaitForSeconds(0.4f);
            music.SetTension(0.2f);
            Clock("16:28");
            ev.Move(stage.Mark("eye_bench_st"), stage.Mark("clock_st"), 1.8f, 46f);
            yield return Say(null, L("16:28 by the big clock. You take Siwoo by the arm and walk out into what's left of the sun.", "큰 시계가 16시 28분을 가리킨다. 시우의 팔을 잡고, 얼마 남지 않은 햇빛 속으로 나간다."));
            if (!Flag("car"))
                yield break;
            yield return Message("seo", L("I'm so glad he's safe! Something came up at the centre, so I had to go. Forgive me.", "시우가 무사해서 정말 다행이에요! 센터에 급한 일이 생겨서 먼저 가요. 미안해요."), "16:29");
            yield return Say(null, L("The car has gone. \"I'm so glad he's safe!\" writes Ms. Seo. \"Something came up at the centre.\"", "차는 가고 없다. \"시우가 무사해서 정말 다행이에요!\" 서 상담사의 메시지다. \"센터에 급한 일이 생겨서 먼저 가요.\""));
        }

        // ---------------------------------------------------------------- 22:50 home
        IEnumerator ThatEvening()
        {
            var ev = stage.View;
            yield return Beat(5, StoryPlace.Night, "eye_room", "table", () =>
            {
                // It is on his wrist.
                stage.Find("PROP_Watch").gameObject.SetActive(false);
                music.Stop(2.5f);
                stage.Actor("mom").Appear(stage.Mark("mom"), true);
                stage.Actor("siwoo").Appear(stage.Mark("siwoo"), true);
            });
            yield return Say(null, L("22:50. Three bowls of ramyeon, eaten and washed up. Mom did get to Saebom Hospital in the end: new pills, and a bed for Monday.", "22시 50분. 라면 세 그릇을 비우고 설거지까지 끝났다. 엄마는 결국 새봄병원에 다녀왔다. 새 약을 받았고, 월요일에 입원한다."));
            ev.See(stage.Actor("mom").Face, 1.1f, StoryCamera.PersonFov);
            yield return Say("mom", L("The school says you rang them. You didn't, did you?", "학교에서는 네가 전화했다던데. 너 아니지?"));
            yield return ChooseNamed("home",
                new Answer(L("\"They have my voice, Mom. And somebody who knows us gave it to them.\"", "\"그 사람들한테 내 목소리가 있어. 우리를 아는 누군가가 준 거야.\""), -10),
                new Answer(L("\"It's over now. Eat.\"", "\"이제 다 끝났어. 먹어.\""), 10));
            if (choice == 0)
            {
                flags["toldHome"] = true;
                yield return Say("mom", L("Then we ask each other. Every time, even when it's silly.", "그럼 우리끼리 매번 물어보자. 좀 우스워도."));
            }
            else
            {
                yield return Say("mom", L("Your father used to say it just like that.", "네 아빠도 꼭 그렇게 말했는데."));
            }
            ev.See(stage.Actor("siwoo").Face, 1f, StoryCamera.PersonFov);
            yield return Say(null, L("Siwoo hasn't put his bag down since the station.", "시우는 역에서 온 뒤로 가방을 한 번도 내려놓지 않았다."));
            yield return Say("siwoo", L("That survey this morning. Taemin hyung sent me the link.", "아침에 그 설문 있잖아. 태민이 형이 링크 보내 준 거야."));
            yield return Say("think", Flag("taeminLink") ? L("One coffee. He sold us for one coffee, and doesn't even know it.", "커피 한 잔. 커피 한 잔에 우리를 팔고도 본인은 모른다.") : L("Taemin. Who sent it to him?", "태민이. 그럼 태민이한테는 누가 보냈지?"));

            // The minute that killed her, once, and the minute the watch stopped at.
            yield return Dark("23:47", "", () =>
            {
                stage.Actor("siwoo").Leave(true);
                // At the sink, with her back to him.
                stage.Actor("mom").Appear(stage.SinkPlace, true, facing: 180f, watching: stage.Mark("window"));
                ev.Cut(stage.Mark("eye_room"), StoryCamera.Below(stage.Actor("mom").Face, stage.Mark("eye_room")), StoryCamera.PersonFov);
            });
            yield return Say(null, L("23:47. Mom gets up for water. You count the seconds. She drinks it, rinses the glass, and says good night.", "23시 47분. 엄마가 물을 마시러 일어난다. 너는 초를 센다. 엄마는 물을 마시고, 컵을 헹구고, 잘 자라고 한다."));
            stage.Actor("mom").Leave(true);
            ev.Move(stage.Mark("eye_room"), stage.Mark("table"), 1.2f, 62f);
            Clock("23:52");
            yield return Say(null, L("23:52. No call. Siwoo is asleep ten steps away. You can hear him snore.", "23시 52분. 전화는 오지 않는다. 시우는 열 걸음 떨어진 방에서 잔다. 코 고는 소리까지 들린다."));
            yield return Say("think", L("Everybody's home. I did it.", "다들 집에 있다. 해냈다."));
            yield return Knocking();
            yield return StopsAgain();
            EndHyungItsMe();
        }

        IEnumerator Knocking()
        {
            var ev = stage.View;
            boxWanted = false;
            yield return new WaitForSeconds(0.9f);
            Clock("23:55");
            Sfx.Play(Sfx.Knock);
            yield return new WaitForSeconds(0.8f);
            var doorstep = stage.GuestPlace;
            var eye = stage.Mark("eye_envelope") + Vector3.up * 0.42f;
            ev.Move(eye, doorstep + Vector3.up * 1.45f, 1.3f, StoryCamera.PersonFov);
            yield return Say(null, L("Somebody knocks. Three times, not loud.", "누군가 문을 두드린다. 세 번, 크지 않게."));
            boxWanted = false;
            var ryu = stage.Actor("ryu");
            ryu.Appear(doorstep, true);
            Sfx.Play(Sfx.RoomDoorOpen);
            stage.OpenDoorSlowly();
            stage.SetEntryLight(true);
            stage.SetGuest(true);
            yield return new WaitForSeconds(1f);
            ev.See(ryu.Face, 0.8f, StoryCamera.PersonFov);
            yield return Say("ryu", L("Mr. Han Doyun? Detective Ryu, Guro Police Station, financial crimes team.", "한도윤 씨죠? 구로경찰서 지능범죄수사팀 류 형사입니다."));
            yield return Say(null, Listening
                ? L("He holds up his card before you ask, and waits while you ring the station. From Mom's phone, not yours. He's real.", "묻기도 전에 신분증을 들어 보이고, 네가 경찰서에 확인하는 동안 기다린다. 네 폰이 아니라 엄마 폰으로. 진짜다.")
                : L("He holds up his card before you ask, and waits while you ring the station. He's real.", "묻기도 전에 신분증을 들어 보이고, 네가 경찰서에 확인하는 동안 기다린다. 진짜다."));
            yield return Say("ryu", L("Locker 17 at Yeongdeungpo Station was rented at 07:31 this morning, in the name of Han Siwoo.", "영등포역 17번 보관함은 오늘 아침 7시 31분에 한시우 이름으로 빌린 겁니다."));
            if (Flag("leeSaved"))
                yield return Say("ryu", L("Eight million won went through it. From six people.", "거기로 800만 원이 지나갔습니다. 피해자는 여섯 명이고요."));
            else
                yield return Say("ryu", L("Eleven million won went through it. From seven people.", "거기로 1,100만 원이 지나갔습니다. 피해자는 일곱 명이고요."));
            if (Flag("reported") || Flag("reportedLocker"))
                yield return Say("ryu", L("You rang us again at twenty past four, and gave us your brother's name.", "4시 20분에 다시 전화하셔서, 동생분 이름을 말씀하셨죠."));
            else
                yield return Say("ryu", L("You rang us at twenty past four, and gave us your brother's name.", "4시 20분에 전화하셔서, 동생분 이름을 말씀하셨죠."));
            Sfx.Play(Sfx.Heart, 0.9f);
            yield return Say("think", L("I never made that call. My voice did.", "나는 그런 전화를 한 적이 없다. 내 목소리가 했다."));
            yield return ChooseNamed("ryu",
                new Answer(L("\"That wasn't me.\"", "\"그거 저 아니에요.\"")),
                new Answer(L("\"He's seventeen. I'm coming with him.\"", "\"시우는 열일곱 살이에요. 저도 같이 갑니다.\""), -5));
            if (choice == 0)
            {
                yield return Say("ryu", L("I've listened to it four times, sir. It's you.", "저도 네 번이나 들어 봤습니다. 본인 목소리예요."));
            }
            else
            {
                flags["wentAlong"] = true;
                yield return Say("ryu", L("You'd better. He'll need somebody.", "그러시는 게 좋겠습니다. 곁에 누가 있어야죠."));
            }
            var siwoo = stage.Actor("siwoo");
            siwoo.Appear(stage.Mark("siwoo"), comingFrom: stage.Mark("siwoo_from"), hurry: 0.7f);
            siwoo.Footfall = 0.6f;
            ev.Move(stage.Mark("eye_room"), StoryCamera.Below(siwoo.Face, stage.Mark("eye_room")), 1.2f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(0.8f);
            yield return Say("siwoo", L("Hyung?", "형?"));
            yield return Say(null, L("He's in his uniform, with the bag on his back again. He heard all of it.", "교복 차림에 또 그 가방을 메고 있다. 다 들은 것이다."));
        }

        IEnumerator StopsAgain()
        {
            Clock("23:57");
            yield return ArmUp("23:57:06");
            stage.Ticked += TickAloud;
            yield return new WaitForSeconds(2.6f);
            stage.Ticked -= TickAloud;
            stage.SetWristSpeed(0f);
            stage.Frozen = true;
            Sfx.Hush();
            yield return new WaitForSeconds(1f);
            yield return Say(null, L("The second hand stops.", "초침이 멈춘다."));
            stage.SetWristSpeed(-60f);
            yield return Say("think", L("Not far enough. Every time it takes me back a little less.", "이걸로는 모자라다. 돌아갈 때마다 조금씩 덜 돌아간다."));
            yield return Rewind(23 * 60 + 57, 16 * 60 + 30, new[]
            {
                L("Half past four. The station again.", "16시 30분. 다시 영등포역."),
                L("The call in my voice was ten minutes ago.", "내 목소리로 건 신고는 10분 전에 끝났다."),
            }, () =>
            {
                stage.LowerWatch();
                stage.Go(StoryPlace.Station);
                stage.View.Cut(stage.Mark("eye_bench_st"), stage.Mark("clock_st"), 46f);
                bar.SetBeat(4);
                music.Play(calmLoop, null, 2f);
                Sfx.Ambience(Bed(StoryPlace.Station));
            }, stuck: true);
        }

        // ---------------------------------------------------------------- how it went

        void EndHyungItsMe()
        {
            Log("end");
            string voice = (string)flags["voice"];
            StoryPast.Keep(3, FlagNames(), "question_" + question + (voice == "pay" && lost > 0 ? ",lost_" + lost : ""));
            var stats = new List<(string, string, string)>
            {
                (L("Chaos", "혼란"), $"{chaos} / 100", Flag("toldArin")
                    ? L("You told Arin, and she went looking.", "아린에게 말했고, 아린이 함께 찾았다.")
                    : Flag("arinKnowsMoney") ? L("Arin heard about the money. Nobody told her about Siwoo.", "아린은 돈 얘기만 들었다. 시우 얘기는 아무도 해 주지 않았다.")
                    : L("Arin heard nothing about it today.", "오늘 아린은 아무 얘기도 듣지 못했다.")),
                (L("The family's question", "우리만의 질문"), question switch
                {
                    "dad" => L("Dad's tangerines", "아빠의 귤"),
                    "school" => L("Siwoo's school", "시우의 학교"),
                    _ => L("Dad's debt", "아빠의 빚"),
                }, !leaked && Flag("seoHeard")
                    ? L("Nobody else had the answer when it counted. Ms. Seo has heard it now.", "필요할 때까지는 아무도 답을 몰랐다. 이제 서 상담사도 들었다.")
                    : !leaked ? L("The answer was written nowhere, and nobody else heard it.", "답은 어디에도 적혀 있지 않았고, 아무도 엿듣지 못했다.")
                    : question != "dad" ? L("The lenders know that too. Ask what was never written down.", "그건 채권자들도 안다. 어디에도 적힌 적 없는 걸 물어야 한다.")
                    : L("A good question, but somebody else heard it.", "좋은 질문이었지만, 다른 사람도 알게 됐다.")),
                (L("14:00, Siwoo's voice", "14시 시우의 목소리"), voice switch
                {
                    "pay" => lost > 0 ? L($"Lost {FactText.Won(lost)}", $"{FactText.Won(lost)} 잃음") : L("Paid, and stopped in time", "보냈지만 제때 막음"),
                    "hand" => L("You saw through it", "가짜인 걸 알아챔"),
                    _ => L("You hung up", "전화를 끊음"),
                }, voice switch
                {
                    "pay" => L("Hang up and ring the person, or somebody beside them, before you send anything.", "돈을 보내기 전에 끊고, 본인이나 곁에 있는 사람에게 전화하자."),
                    "hand" => L("A hand in front of the face breaks a fake picture. A family question breaks a fake voice.", "얼굴 앞의 손은 가짜 화면을, 가족만 아는 질문은 가짜 목소리를 깨뜨린다."),
                    _ => L("Right. Then ring the person, or somebody beside them.", "잘했다. 그다음엔 본인이나 곁에 있는 사람에게 전화하면 된다."),
                }),
                (L("15:20, Siwoo himself", "15시 20분 진짜 시우"), Flag("trusted") ? L("He believed you", "너를 믿었음") : L("He did not believe you", "너를 믿지 못했음"), Flag("trusted")
                    ? L("Not for your voice. For what only the two of you know.", "목소리가 아니라 둘만 아는 이야기 덕분이었다.")
                    : L("A voice proves nothing any more. What only the two of you know does.", "이제 목소리는 증거가 아니다. 둘만 아는 이야기가 증거다.")),
                (L("Ms. Lee Oksoon", "이옥순 씨"), Flag("leeSaved") ? L("She kept her money", "돈을 지킴") : L("Lost ₩3,000,000", "300만 원 잃음"), Flag("leeSaved")
                    ? L("Her son was at work the whole time, like you.", "아들은 너처럼 계속 회사에 있었다.")
                    : L("One call to her son's own number would have been enough.", "아들의 원래 번호로 한 번만 전화했으면 됐다.")),
                (L("My voice", "내 목소리"), L("Five names", "다섯 명"), L("The courier, the prosecutor, Manager Oh, Taemin and Ms. Seo.", "택배 기사, 검사, 오 반장, 태민, 서 상담사.")),
            };
            minutes = Mathf.Round((Time.realtimeSinceStartup - startedAt) / 6f) / 10f;
            var card = new StoryEndCard(L("CHAPTER 3: HYUNG, IT'S ME", "3장 형, 나야"), L("It is 16:30. The police already have his name.", "16시 30분. 경찰은 이미 시우의 이름을 알고 있다."),
                                        L("Chapter 4 starts here, at the station. What was done before half past four stays done.", "4장은 여기, 영등포역에서 시작한다. 4시 반 전에 일어난 일은 그대로 남는다."),
                                        stats, () => SaveResults(true), Again, ToMenu, NextChapter, 4);
            ui.ShowCard(card.Root);
            SaveResults(false);
            Report("end", Results());
            PlaytestLog.Log("story3_end", chaos.ToString(), string.Join(",", FlagNames()));
        }
    }
}
