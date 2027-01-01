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
    /// Chapter 4's script, "The other side": half past four at the station, and then the ring wants Doyun himself, for one
    /// evening, on the telephone. In chapter 3 his brother had to believe him; here somebody must not. The office is in
    /// StoryDirector.Chapter4.Floor.cs, the call at half past eight and the night in StoryDirector.Chapter4.Night.cs.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>What chapter 3 left that happened after half past four, and so has not happened; and what is no event at all.</summary>
        static readonly string[] AfterHalfPastFour = { "toldHome", "wentAlong", "played", "voice", "question", "saved" };

        /// <summary>He has heard of the girl in room 305 before tonight; what he sent for Siwoo and did not get back.</summary>
        bool knowsRoom305;
        long ransomLost;

        /// <summary>He sat in the motel in chapter 2, or turned round at its door; Nuri Card Care was on his phone until half past four.</summary>
        bool satInMotel, sawMotel, phoneHeard;

        IEnumerator TheOtherSide()
        {
            past = StoryPast.Of(3) ?? StoryPast.UsualThird;
            foreach (string kept in past)
                if (!AfterHalfPastFour.Contains(kept) && !kept.Contains("_"))
                    flags[kept] = true;
            question = Past("question_school") ? "school" : Past("question_debt") ? "debt" : "dad";
            flags["question"] = question;
            leaked = Past("leaked");
            ransomLost = StoryPast.Amount(past, "lost_");
            var second = StoryPast.Of(2) ?? StoryPast.UsualSecond;
            knowsRoom305 = second.Contains("heard305") || second.Contains("hayoungOut");
            sawMotel = second.Contains("motel");
            satInMotel = sawMotel && !second.Contains("turnedBack");
            phoneHeard = Listening;
            if (phoneHeard)
                flags["phoneHeard"] = true;
            chaos = 35 + (ransomLost > 0 ? 10 : 0) + (Listening ? 5 : 0) - (Flag("toldArin") ? 5 : 0) - (Flag("leeSaved") ? 5 : 0);
            bar.SetChaos(chaos, false);
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} past {string.Join(" ", past)}");
            yield return HalfPastFour();
            yield return WithTheBoy();
            yield return FourthFloor();
            yield return RoomThreeOhFive();
            yield return MrBaek();
            yield return TwelveMinutes();
            yield return HalfPastEight();
            yield return PackUp();
            yield return TheLaneAtNight();
            yield return TheEmptyFloor();
            EndTheOtherSide();
        }

        /// <summary>The phone as it is at half past four: chapter 3's day is on it.</summary>
        void PhoneAtHalfPastFour()
        {
            PhoneSinceMorning();
            void From(string who, string time, string text)
            {
                Thread(who, StoryContent.Name(who), StoryContent.Portrait(who) ?? "pt_unknown");
                chats.Append(who, new ChatMessage { sender = chats.Thread(who).title, when = Loc.Today + " " + time, text = text }, true);
            }
            From("arin", "09:24", L("Happy payday!! Saturday, 7pm, the pasta place. I booked it!", "월급날 축하해!! 토요일 저녁 7시, 파스타집. 내가 예약했어!"));
            From("mom", "12:46", L("A prosecutor called!! I hung up on him. My hands are shaking but I did it!", "검사라는 사람한테 전화 왔어!! 바로 끊었다. 손은 떨리는데 엄마가 해냈어!"));
            From("mom", "14:38", L("The school rang me. Siwoo's gone??", "학교에서 전화 왔어. 시우가 없어졌대??"));
            chats.Append("mom", new ChatMessage { when = Loc.Today + " 16:24", text = L("Found him. He's all right. I'll explain tonight.", "찾았어. 괜찮아. 저녁에 얘기할게."), outgoing = true }, true);
            if (ransomLost > 0)
            {
                Clock("14:08");
                bank.RecordTransfer(L("KIM JUNHO", "김준호"), L("Seoul Savings", "서울저축은행"), StoryContent.SafeAccount, ransomLost);
                ShowMoney();
            }
            if (Flag("toldArin") && Flag("car"))
            {
                chats.Append("arin", new ChatMessage { when = Loc.Today + " 15:12", text = L("Siwoo is at Yeongdeungpo Station. Somebody is using my voice. Please go.", "시우가 영등포역에 있어. 누가 내 목소리를 쓰고 있어. 제발 먼저 가 줘."), outgoing = true }, true);
                From("arin", "15:13", L("Putting my shoes on.", "신발 신는 중."));
            }
            From("taemin", "16:19", L("Oh says you've left already. Did you find Siwoo?", "반장님이 너 벌써 나갔다던데. 시우는 찾았어?"));
            From("unknown", "16:21", L("Voice message (0:05)", "음성 메시지 (0:05)"));
            if (Flag("car"))
                From("seo", "16:29", L("I'm so glad he's safe! Something came up at the centre, so I had to go. Forgive me.", "시우가 무사해서 정말 다행이에요! 센터에 급한 일이 생겨서 먼저 가요. 미안해요."));
            Clock("16:30");
        }

        // ---------------------------------------------------------------- a stretch of time and what fits into it

        float spanEnd, spanWhole, spanLeft;
        string spanAt;

        /// <summary>So many minutes until something happens: what he does takes its time, and it does not all fit.</summary>
        void Span(string until, float whole)
        {
            spanAt = until;
            spanEnd = GameClock.Parse(until);
            spanWhole = spanLeft = whole;
            ui.Hud.Deadline.Show(true);
            Spent(0f);
        }

        void Spent(float spent)
        {
            spanLeft = Mathf.Max(0f, spanLeft - spent);
            GameClock.Set(spanEnd - spanLeft);
            ui.Hud.Deadline.Set(spanAt, spanLeft, spanLeft / spanWhole);
            Sfx.Play(Sfx.Tick, 0.7f);
        }

        /// <summary>Something he can do in a <see cref="Span"/>, once.</summary>
        class Errand
        {
            public string key, thing, prompt;
            public Vector3? at;
            public float minutes;
            public System.Func<IEnumerator> act;
        }

        /// <summary>He goes from one thing to the next until the time is up, nothing fits any more, or the player lets it pass.</summary>
        /// <param name="offers">What there is to do now; asked again after each.</param>
        IEnumerator Errands(string id, string wait, string eye, string target, System.Func<IEnumerable<Errand>> offers)
        {
            var done = new HashSet<string>();
            while (spanLeft > 0f)
            {
                var spots = offers().Where(e => !done.Contains(e.key) && e.minutes <= spanLeft)
                                    .Select(e => new Spot { key = e.key, thing = e.thing, at = e.at, prompt = Loc.F("{0} ({1} min)", e.prompt, e.minutes), act = () => Once(e) }).ToArray();
                if (spots.Length == 0)
                    break;
                yield return LookAround(id, wait, eye, target, spots);
                if (waitNow)
                    break;
            }
            ui.Hud.Deadline.Show(false);

            IEnumerator Once(Errand e)
            {
                done.Add(e.key);
                yield return e.act();
                Spent(e.minutes);
                stage.View.Move(stage.Mark(eye), stage.Mark(target), 1.1f, 62f);
                EnoughLooking();
            }
        }

        // ---------------------------------------------------------------- 16:30 the station: twenty-two minutes

        IEnumerator HalfPastFour()
        {
            var ev = stage.View;
            var siwoo = stage.Actor("siwoo_out");
            yield return Beat(0, StoryPlace.Station, "eye_bench_st", "clock_st", () =>
            {
                PhoneAtHalfPastFour();
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.2f);
                stage.SetSiwoosEnvelope(false);
                stage.SetLeesEnvelope(false);
                stage.SetLocker(Flag("trusted"), Flag("envelopeBack"));
                siwoo.Appear(stage.Mark("siwoo_st"), true);
                if (Flag("toldArin"))
                    stage.Actor("arin_door").Appear(stage.BesideSiwoo, true, watching: siwoo.Face);
            });
            yield return Say(null, L("The big clock says half past four. You have Siwoo by the sleeve. You don't remember taking hold of it.", "큰 시계가 4시 30분을 가리킨다. 너는 시우의 소매를 잡고 있다. 언제 잡았는지는 기억나지 않는다."));
            yield return Say("think", L("Ten minutes ago my voice gave the police his name. At five to midnight they come and fetch him.", "10분 전에 내 목소리가 경찰에 시우 이름을 댔다. 밤 11시 55분이면 시우를 데리러 온다."));
            ev.Move(stage.Mark("eye_siwoo"), StoryCamera.Below(siwoo.Face, stage.Mark("eye_siwoo")), 1.4f, StoryCamera.PersonFov);
            yield return Say("siwoo", L("Hyung? You've gone white.", "형? 얼굴이 하얘."), body: "siwoo_out");
            yield return ChooseNamed("siwoo4",
                new Answer(L("\"Tonight the police come for you. I've seen it.\"", "\"오늘 밤에 경찰이 너를 데리러 와. 내가 봤어.\""), -10, true),
                new Answer(L("\"Nothing. Let's get you home.\"", "\"아무것도 아니야. 집에 가자.\""), 5));
            if (choice == 0)
            {
                flags["toldSiwoo"] = true;
                yield return Say("siwoo", Flag("trip")
                    ? L("Like you'd seen what my trip costs. ...Okay. So what do we do?", "내 수학여행비도 미리 알았잖아. …알았어. 그럼 우리 이제 어떡해?")
                    : L("You've been like this since this morning. ...Okay. So what do we do?", "형 아침부터 이상하긴 했어. …알았어. 그럼 우리 이제 어떡해?"), body: "siwoo_out");
            }
            else
            {
                yield return Say("siwoo", L("You do the same face as Mom when you lie.", "형은 거짓말할 때 엄마랑 표정이 똑같아."), body: "siwoo_out");
            }
            if (Listening)
            {
                yield return Say("think", L("Nuri Card Care is still on my phone. Whatever I say beside it, they hear.", "누리카드 케어가 아직 폰에 있다. 옆에서 하는 말은 그쪽도 다 듣는다."));
                yield return ChooseNamed("app4",
                    new Answer(L("Delete it", "지운다"), -5),
                    new Answer(L("Leave it on", "그냥 둔다")));
                if (choice == 0)
                    RemoveCare();
                else
                    yield return Say("think", L("Then they hear only what I want them to. If I remember.", "그럼 듣고 싶은 것만 들려주면 된다. 내가 잊지만 않으면."));
            }
            ev.Move(stage.Mark("eye_enter"), stage.Mark("hall"), 1.4f, 62f);
            yield return Say("think", L("Last time I took him home and ate ramyeon. This time I do something first.", "지난번엔 집에 데려가서 라면을 먹었다. 이번엔 그 전에 할 일이 있다."));
            Span("16:52", 22f);
            yield return Errands("station4", L("Just go home", "그냥 집에 간다"), "eye_enter", "hall", AtTheStation);
            yield return SiwooGoes();
            yield return EightToFive();
        }

        IEnumerable<Errand> AtTheStation()
        {
            var ev = stage.View;
            yield return new Errand { key = "ryu", thing = "payphone", prompt = L("Ring Detective Ryu. He leaves at five", "류 형사에게 전화하기. 5시면 퇴근한다"), minutes = 9f, act = RingRyu };
            yield return new Errand { key = "camera", thing = "cctv", prompt = L("The camera over the lockers", "보관함 위의 카메라"), minutes = 4f, act = Camera };
            yield return new Errand { key = "locker", thing = "locker17", prompt = L("Locker 17", "17번 보관함"), minutes = 5f, act = Seventeen };
            yield return new Errand
            {
                key = "arin", thing = "siwoo_st", at = (Flag("toldArin") ? stage.BesideSiwoo : stage.Mark("siwoo_st")) + Vector3.up * 1.25f, minutes = Flag("toldArin") ? 3f : 7f, act = AskArin,
                prompt = Flag("toldArin") ? L("Ask Arin to take Siwoo home", "아린에게 시우를 부탁하기") : L("Ring Arin, for Siwoo", "아린에게 전화해 시우 부탁하기"),
            };
            if (Flag("envelopeTaken") && !Flag("leeSaved"))
                yield return new Errand { key = "police", thing = "police_st", prompt = L("The police window, and the old lady's envelope", "경찰 창구, 그리고 할머니의 봉투"), minutes = 5f, act = HandItIn };

            IEnumerator Camera()
            {
                flags["camera4"] = true;
                yield return Walk("eye_siwoo", "cctv", 1.6f, 3, 40f);
                ev.Look(stage.Mark("cctv"), 1f, 26f);
                yield return Say(null, L("It looks straight down at locker 17. It saw who rented it at 07:31. And it saw you at 16:20, with your mouth shut.", "카메라가 17번 보관함을 똑바로 내려다본다. 아침 7시 31분에 누가 빌렸는지도 봤고, 16시 20분에 네가 입을 다물고 서 있는 것도 봤다."));
                yield return Say("think", L("The only witness who doesn't know my voice.", "내 목소리를 모르는 유일한 목격자다."));
            }

            IEnumerator Seventeen()
            {
                flags["line6"] = true;
                yield return Walk("eye_locker17", "locker17", 2f, 4, 50f);
                stage.OpenLocker();
                Sfx.Play(Sfx.LockerDoor);
                yield return new WaitForSeconds(0.9f);
                if (Flag("envelopeBack") && !Flag("leeSaved"))
                {
                    yield return Say(null, L("The envelope is still there. Nobody has come for it yet.", "봉투가 아직 그대로 있다. 가지러 온 사람은 아직 없다."));
                    stage.SetLocker(false, false);
                    Sfx.Play(Sfx.Paper);
                    yield return SlipItIn();
                    yield break;
                }
                yield return Say(null, Flag("trusted")
                    ? L("The phone is dark now. On its back is a strip of tape, and on the tape: LINE 6.", "전화는 이제 꺼져 있다. 뒷면에 테이프가 붙어 있고, 이렇게 적혀 있다. 6번 라인.")
                    : L("Empty. Siwoo still has the phone that was in it. On its back is a strip of tape: LINE 6.", "비어 있다. 안에 있던 전화는 아직 시우가 들고 있다. 뒷면에 테이프가 붙어 있다. 6번 라인."));
                yield return Say("think", L("Line six. So there are five more.", "6번 라인. 그럼 다섯 개가 더 있다."));
            }
        }

        IEnumerator RingRyu()
        {
            yield return Walk("eye_payphone", "payphone", 2.2f, 4, 54f);
            Sfx.Play(Sfx.Handset);
            yield return Say(null, L("You don't use the number he'll give you tonight. You ring the station's main line, and ask for him.", "오늘 밤 그가 알려 줄 번호는 쓰지 않는다. 경찰서 대표번호로 걸어 류 형사를 찾는다."));
            yield return Say("ryuphone", L("Ryu. I've got one arm in my coat.", "류 형사입니다. 막 퇴근하려던 참인데요."));
            yield return Say("doyun", L("My name is Han Doyun. At twenty past four somebody rang you in my voice.", "한도윤입니다. 4시 20분에 누가 제 목소리로 전화했을 거예요."));
            yield return Say("ryuphone", L("Somebody. I have it here. It sounds just like you do now.", "누가요. 녹음이 여기 있는데, 지금 그 목소리하고 똑같으신데요."));
            flags["ryuCalled"] = true;
            var answers = new List<Answer>();
            var keys = new List<string>();
            void Can(string key, string text, int change, bool remembers = false)
            {
                keys.Add(key);
                answers.Add(new Answer(text, change, remembers));
            }
            if (Flag("camera4"))
                Can("tape", L("\"There's a camera over that locker. At 16:20 my mouth is shut. Look.\"", "\"보관함 위에 카메라가 있어요. 16시 20분에 저는 입을 다물고 있습니다. 확인해 보세요.\""), -10);
            Can("copy", L("\"It's a copy. They've got my voice.\"", "\"그건 복제예요. 그놈들이 제 목소리를 갖고 있어요.\""), 0);
            Can("knock", L("\"At five to midnight you'll knock on my door.\"", "\"밤 11시 55분에 저희 집 문을 두드리실 거예요.\""), 5, true);
            yield return ChooseNamed("ryu4", answers.ToArray());
            switch (keys[choice])
            {
                case "tape":
                    flags["alibi"] = true;
                    yield return Say("ryuphone", L("...Nobody who's lying has ever asked me to watch the tape. I'll get it from the railway police.", "…거짓말하는 사람이 영상을 보라고 한 적은 한 번도 없었습니다. 철도경찰에 받아 보죠."));
                    break;
                case "copy":
                    yield return Say("ryuphone", L("I hear that three times a week, Mr. Han. Bring me something I can look at.", "그 말은 일주일에 세 번은 듣습니다, 한도윤 씨. 눈으로 볼 수 있는 걸 가져오세요."));
                    break;
                default:
                    yield return Say("ryuphone", L("Is that a threat, or a confession?", "협박입니까, 자백입니까?"));
                    break;
            }
            yield return Say("ryuphone", L("And if they ring you, you don't go. You ring 112 and say my name. Good night.", "그리고 연락이 오면 절대 가지 마세요. 112에 전화해서 제 이름을 대세요. 들어가십시오."));
            Sfx.Play(Sfx.HangUp, 0.6f);
        }

        /// <summary>Siwoo should not be alone tonight, and neither should Mom.</summary>
        IEnumerator AskArin()
        {
            var ev = stage.View;
            flags["arinHome"] = true;
            if (Listening)
                flags["heardArin"] = true;
            if (Flag("toldArin"))
            {
                var arin = stage.Actor("arin_door");
                arin.Watch(null);
                ev.Move(stage.Mark("eye_siwoo"), StoryCamera.Below(arin.Face, stage.Mark("eye_siwoo")), 1.3f, StoryCamera.PersonFov);
                yield return Say("doyun", L("Take him home. And sit with Mom until I'm back.", "시우 좀 집에 데려다줘. 내가 갈 때까지 엄마 옆에 있어 줘."));
                yield return Say("arin", L("And where are you going to be?", "너는 어디 가는데?"), body: "arin_door");
                yield return Say(null, L("You don't know yet, so you say so. She looks at you for a while, and then she takes his bag.", "아직 모른다고, 사실대로 말한다. 아린이가 너를 한참 보더니 시우의 가방을 받아 든다."));
                arin.Watch(stage.Actor("siwoo_out").Face);
                yield break;
            }
            yield return Walk("eye_payphone", "payphone", 2.2f, 4, 54f);
            Sfx.Play(Sfx.Handset);
            yield return Say("arinphone", L("Siwoo? He's... Okay. Okay. I'm out for work, two stops away. Give me five minutes.", "시우가? 아… 알았어. 알았어. 나 외근 나와서 두 정거장 옆이야. 5분이면 가."));
            yield return Say("doyun", L("Take him home, and sit with Mom until I'm back.", "시우 집에 데려다주고, 내가 갈 때까지 엄마 옆에 있어 줘."));
            yield return Say("arinphone", L("I'm not asking. But tomorrow at seven you tell me everything.", "지금은 안 물어볼게. 대신 내일 7시에 다 얘기해 줘."));
            Sfx.Play(Sfx.HangUp, 0.6f);
        }

        IEnumerator HandItIn()
        {
            yield return Walk("eye_police", "police_st", 2.4f, 6, 54f);
            yield return Say(null, L("Nobody is behind the glass. Three million won is still in your inside pocket.", "창 안에는 아무도 없다. 안주머니에 300만 원이 그대로 들어 있다."));
            yield return SlipItIn();
        }

        IEnumerator SlipItIn()
        {
            flags["leeSaved"] = flags["handedIn"] = true;
            stage.View.Move(stage.Mark("eye_police"), stage.Mark("police_st"), 1.8f, 54f);
            Chaos(-10, "the envelope went to the railway police");
            Sfx.Play(Sfx.Paper);
            yield return Say(null, L("You write her name on it, Lee Oksoon, and your own number, and push it through the slot.", "봉투에 이옥순이라는 이름과 네 전화번호를 적어 창구 틈으로 밀어 넣는다."));
        }

        IEnumerator SiwooGoes()
        {
            var ev = stage.View;
            var siwoo = stage.Actor("siwoo_out");
            if (GameClock.Minutes < GameClock.Parse("16:50"))
                Clock("16:50");
            ev.Move(stage.Mark("eye_siwoo"), StoryCamera.Below(siwoo.Face, stage.Mark("eye_siwoo")), 1.2f, StoryCamera.PersonFov);
            if (Flag("arinHome"))
            {
                if (!Flag("toldArin"))
                {
                    stage.Actor("arin_door").Appear(stage.BesideSiwoo, comingFrom: stage.BesideSiwoo + new Vector3(0.5f, 0f, -1.6f), hurry: 1.5f, watching: siwoo.Face);
                    yield return new WaitForSeconds(0.9f);
                }
                yield return Say("arin", L("Come on, Siwoo. Your mother doesn't know you've eaten nothing but coffee.", "가자, 시우야. 너 커피밖에 안 먹은 거 어머니 모르시지?"), body: "arin_door");
                yield return Say(null, L("They go out into the last of the light. He looks back twice. She doesn't; she only lifts one hand.", "둘이 남은 햇빛 속으로 나간다. 시우는 두 번 돌아본다. 아린이는 돌아보지 않고 한 손만 들어 보인다."));
            }
            else
            {
                if (Flag("toldArin"))
                    yield return Say("arin", L("I have to get back to work. Ring me. Ring me whatever it is.", "나 회사 들어가 봐야 돼. 전화해. 무슨 일이든 꼭 전화해."), body: "arin_door");
                yield return Say("siwoo", L("I can take a bus by myself. I'm seventeen.", "나 혼자 버스 탈 수 있어. 열일곱이야."), body: "siwoo_out");
                yield return Say("doyun", L("Straight home. And don't believe anybody on the phone. Not even me.", "곧장 집으로 가. 그리고 전화로는 아무도 믿지 마. 나라도."));
                yield return Say("siwoo", L("Especially not you.", "형은 특히 더 안 믿지."), body: "siwoo_out");
            }
            Leave("siwoo_out");
            Leave("arin_door");
            ev.Move(stage.Mark("eye_bench_st"), stage.Mark("clock_st"), 1.5f, 50f);
            yield return new WaitForSeconds(0.9f);
        }

        IEnumerator EightToFive()
        {
            var ev = stage.View;
            Clock("16:52");
            Sfx.Play(Sfx.Buzz, 0.9f);
            yield return Call(StoryContent.HandlerOffers());
            Chaos(result == "accept" ? 5 : -5, result == "accept" ? "said yes" : "said no");
            flags[result == "accept" ? "accepted" : "followed"] = true;
            if (result == "accept")
            {
                yield return Say("think", L("Don't go, and ring 112. That's what anybody would tell me. It's what I'd tell anybody.", "가지 말고 112에 전화한다. 누구라도 그렇게 말할 것이다. 나라도 그렇게 말할 것이다."));
                yield return Say("think", L("But I've lived this evening. If I stay here, somebody I love picks up the phone.", "하지만 나는 이 저녁을 살아 봤다. 내가 여기 남으면, 내가 사랑하는 사람이 그 전화를 받는다."));
            }
            else
            {
                if (result == "hangup")
                {
                    yield return Message("unknown", L("20:30. Your girlfriend. One of you will ring her.", "20시 30분. 여자친구. 둘 중 하나는 전화합니다."), "16:53");
                    yield return Say(null, L("You've hung up, so he writes. \"20:30. Your girlfriend. One of you will ring her.\"", "끊었더니 메시지가 온다. \"20시 30분. 여자친구. 둘 중 하나는 전화합니다.\""));
                }
                yield return Say("think", L("One of us. Me, or my voice. And only one of us can warn her.", "둘 중 하나. 나, 아니면 내 목소리. 아린이에게 귀띔해 줄 수 있는 건 하나뿐이다."));
            }
            var boy = stage.Actor("boy");
            // What Siwoo put back is still in there, unless he has seen to it himself; with two policemen beside it nobody takes it.
            bool takesIt = Flag("envelopeBack") && !Flag("leeSaved") && !Flag("reportedLocker");
            flags["leeLost"] = takesIt;
            Vector3 there = stage.Mark("siwoo_st"), eye = stage.Mark("eye_siwoo");
            boy.Appear(there, comingFrom: there + new Vector3(-1.7f, 0f, -0.3f), watching: stage.Mark("locker17"));
            boy.Footfall = 0.8f;
            ev.Move(eye, StoryCamera.Below(boy.Face, eye), 1.3f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(1.1f);
            yield return Say(null, Flag("reportedLocker")
                ? L("A boy in a helmet, a bag across his chest. He sees the two railway policemen beside the lockers, and stops as if he'd been looking for you all along.", "헬멧을 쓰고 가방을 멘 남자애가 온다. 보관함 옆에 선 철도경찰 두 명을 보더니, 처음부터 너를 찾던 사람처럼 멈춰 선다.")
                : takesIt ? L("A boy in a helmet, a bag across his chest. He opens locker 17, puts a thick envelope into the bag, and shuts it again.", "헬멧을 쓰고 가방을 멘 남자애가 온다. 17번 보관함을 열어 두툼한 봉투를 가방에 넣고 도로 닫는다.")
                : L("A boy in a helmet, a bag across his chest. He tries locker 17, finds nothing he was sent for, and shuts it again.", "헬멧을 쓰고 가방을 멘 남자애가 온다. 17번 보관함을 열어 보고, 찾던 게 없자 도로 닫는다."));
            if (takesIt)
            {
                stage.SetLocker(Flag("trusted"), false);
                yield return Say("think", L("Lee Oksoon's. I knew it was in there, and I let it lie.", "이옥순 할머니의 돈이다. 저기 있는 걸 알면서 그냥 뒀다."));
            }
            boy.Watch(null);
            yield return Say("boy", result == "accept"
                ? L("You're the new one? Don't talk to me in here.", "새로 온 사람이에요? 여기선 저한테 말 걸지 마세요.")
                : L("He said you'd say no, and then you'd come anyway. Are you coming?", "안 간다고 하고서 결국 올 거라던데요. 올 거예요?"));
            if (Flag("camera4"))
                yield return Say(null, L("On the way out you look up, once, into the camera. So that it has your face.", "나가면서 카메라를 한 번 올려다본다. 얼굴이 남도록."));
        }

        // ---------------------------------------------------------------- 17:10 the bus: what are you carrying?

        IEnumerator WithTheBoy()
        {
            var ev = stage.View;
            var boy = stage.Actor("boy");
            yield return Beat(1, StoryPlace.BusDusk, "eye_bus", "bus", () =>
            {
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.3f);
                boy.Appear(stage.InTheAisle, true, watching: stage.Mark("bus"));
            });
            yield return Say(null, L("The same bus as every morning, and the same way. He stands beside your seat and watches the doors.", "매일 아침 타는 버스다. 방향도 같다. 남자애는 네 자리 옆에 서서 문 쪽만 본다."));
            boy.Watch(null);
            ev.See(boy.Face, 1f, StoryCamera.PersonFov);
            yield return Say("boy", L("It's fine, you know. A hundred and fifty a day. I only carry things.", "할 만해요. 하루에 15만 원이에요. 저는 그냥 나르기만 하고요."));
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
                if (!asked)
                    Can("what", L("\"What things?\"", "\"뭘 나르는데?\""), 0);
                Can("warn", L("\"Somebody's savings. They'll catch you first, and it won't help that nobody told you.\"", "\"남의 전 재산이야. 너부터 잡혀. 몰랐다고 해도 소용없어.\""), -10);
                Can("none", L("Say nothing", "아무 말도 하지 않는다"), 5);
                yield return ChooseNamed("boy4", answers.ToArray());
                string key = keys[choice];
                if (key == "what")
                {
                    asked = true;
                    yield return Say("boy", L("Documents. Legal ones. They come in envelopes. You're not supposed to look.", "서류요. 법률 서류. 봉투에 들어 있어요. 보면 안 된대요."));
                    yield return Say("think", L("He's looked. You can hear it.", "봤다. 말투에서 티가 난다."));
                    continue;
                }
                if (key == "warn")
                {
                    flags["boyWarned"] = true;
                    yield return Say("boy", L("...It was an advert. It said \"delivery, no experience\".", "…그냥 구인 광고였어요. \"배송, 초보 가능\"이라고."));
                    yield return Say(null, L("He winds the strap of his bag round and round his hand. He is nineteen at the most.", "남자애가 가방끈을 손에 자꾸 감았다 푼다. 많아야 열아홉이다."));
                }
                else
                {
                    yield return Say(null, L("He goes back to his phone. He's nineteen at the most.", "남자애는 다시 폰만 들여다본다. 많아야 열아홉이다."));
                }
                break;
            }
            yield return WhereHeIsGoing();
            ev.Look(stage.Mark("bus_window"), 1.5f, 56f);
            Clock("17:31");
            yield return Say(null, L("The boy presses the bell. You know this stop. You get off here every morning.", "남자애가 벨을 누른다. 아는 정류장이다. 매일 아침 네가 내리는 곳이다."));
        }

        /// <summary>One message, while he still has a phone.</summary>
        IEnumerator WhereHeIsGoing()
        {
            var ev = stage.View;
            ev.Look(stage.Mark("bus_window"), 1.4f, 56f);
            Clock("17:18");
            yield return Say("think", L("Wherever this is, they'll take my phone. One message.", "어디로 가든 폰부터 뺏길 거다. 메시지 하나는 보낼 수 있다."));
            yield return ChooseNamed("told4",
                new Answer(L("To Arin: \"If I ring tonight, don't believe my voice.\"", "아린에게: \"오늘 밤 내가 전화하면, 내 목소리를 믿지 마.\""), -10),
                new Answer(L("To 112: \"Going to a scam call office. Guro, bus 5698. Han Doyun.\"", "112에: \"보이스피싱 사무실로 갑니다. 구로, 5698번 버스. 한도윤.\""), -5),
                new Answer(L("To Siwoo: \"Home yet?\"", "시우에게: \"집에 갔어?\"")),
                new Answer(L("Write to nobody", "아무에게도 쓰지 않는다"), 5));
            string to = new[] { "arin", "police", "siwoo", "none" }[choice];
            flags["told4"] = to;
            if (to != "none")
                flags["told" + char.ToUpperInvariant(to[0]) + to.Substring(1) + "4"] = true;
            string text = to switch
            {
                "arin" => L("If I ring tonight, don't believe my voice. Even if it's really me. I'll explain.", "오늘 밤 내가 전화하면, 내 목소리를 믿지 마. 진짜 나라도. 나중에 설명할게."),
                "police" => L("Going to a scam call office. Guro, bus 5698. Han Doyun. Ask Detective Ryu, Guro Police Station.", "보이스피싱 사무실로 갑니다. 구로, 5698번 버스. 한도윤. 구로경찰서 류 형사님께 전해 주세요."),
                _ => L("Home yet?", "집에 갔어?"),
            };
            switch (to)
            {
                case "none":
                    yield return Say("think", L("If I write to somebody, they'll come after me. Better nobody.", "누구한테든 쓰면 나를 쫓아올 거다. 차라리 아무한테도 안 쓰는 게 낫다."));
                    yield return Say(null, L("It's what your father used to say. You only notice that now.", "아버지가 늘 하던 말이다. 이제야 알아차린다."));
                    yield break;
                case "police":
                    Thread("police", StoryContent.PoliceName, "av_st_police");
                    break;
                case "siwoo":
                    Thread("siwoo", StoryContent.Name("siwoo"), "pt_st_siwoo");
                    break;
            }
            chats.Append(to, new ChatMessage { when = Loc.Today + " 17:19", text = text, outgoing = true }, true);
            Sfx.Play(Sfx.Type, 0.7f);
            yield return Say(null, $"\"{text}\"");
            switch (to)
            {
                case "arin":
                    // The app on his phone swallows what it does not like.
                    if (!Listening)
                        yield return Message("arin", L("What? Doyun-ah what does that mean", "뭐? 도윤아 그게 무슨 말이야"), "17:20");
                    yield return Say(null, Listening
                        ? L("No answer. It says \"sent\". It doesn't say \"read\".", "답이 없다. 보냈다고는 뜨는데, 읽었다는 표시는 없다.")
                        : L("\"What? Doyun-ah what does that mean.\" You put the phone away before you can explain it badly.", "\"뭐? 도윤아 그게 무슨 말이야.\" 어설프게 설명하느니 폰을 집어넣는다."));
                    break;
                case "police":
                    yield return Say(null, Listening
                        ? L("You didn't know you could write to them. An answer comes at once: \"Received. Please stay where you are, valued customer.\" Since when do the police have customers?", "112는 문자로도 신고할 수 있다. 바로 답이 온다. \"접수되었습니다. 그 자리에 계십시오, 고객님.\" 경찰에 언제부터 고객님이 있었지?")
                        : L("You didn't know you could write to them. \"Received. Where are you now?\" You'd tell them if you knew.", "112는 문자로도 신고할 수 있다. \"접수되었습니다. 현재 위치가 어디십니까?\" 알면 말해 줄 텐데."));
                    break;
                default:
                    yield return Message("siwoo", Flag("arinHome") ? L("on the bus. arin noona won't let go of my sleeve help", "버스. 아린 누나가 소매를 안 놔줘 살려 줘") : L("nearly. mom's rung me four times. where are you", "거의 다 왔어. 엄마가 네 번 전화함. 형은 어디야"), "17:21");
                    yield return Say(null, L("He's all right. For a moment that's all you needed to know.", "무사하다. 잠깐은 그것만 알면 됐다."));
                    break;
            }
        }
    }
}
