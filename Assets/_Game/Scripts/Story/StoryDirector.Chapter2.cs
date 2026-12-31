using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Chapter 2's script, "Stay on the line": the same Friday, and Doyun remembers it. What he changes with it the ring
    /// answers: a prosecutor calls. Either Doyun goes to the motel himself (side A), or his mother does (side B). The
    /// evening of room 304 is in StoryDirector.Chapter2.Motel.cs, the search and the night in StoryDirector.Chapter2.Night.cs.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>What was true at the end of chapter 1.</summary>
        HashSet<string> past;

        bool Past(string what) => past.Contains(what);

        IEnumerator StayOnTheLine()
        {
            past = StoryPast.Of(1) ?? StoryPast.Usual;
            bool real = ForceLoanReal ?? Past("loanReal");
            flags["loanReal"] = real;
            // Nobody at his side last night: the day begins further out of his hands.
            chaos = Past("arinCame") ? 20 : 35;
            bar.SetChaos(chaos, false);
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} loan {(real ? "real" : "scam")} past {string.Join(" ", past)}");
            yield return HomeAgain();
            yield return MorningBus();
            yield return SameFavour();
            yield return Prosecutor();
            bar.SetBeats(StoryContent.Beats2(Flag("motel")));
            if (Flag("motel"))
                yield return Room304();
            else
                yield return WhereIsMom();
        }

        // ---------------------------------------------------------------- 06:40 home
        IEnumerator HomeAgain()
        {
            var ev = stage.View;
            yield return Beat(0, StoryPlace.Home, "eye_morning", "table", MomAtTheStove);
            yield return Say(null, L("Friday. Payday. Again.", "금요일. 월급날. 또다시."));
            yield return Say("think", L("Seventeen hours and seven minutes. Then Mom falls.", "17시간 7분. 그러고 나면 엄마가 쓰러진다."));
            var watch = stage.Find("PROP_Watch");
            ev.Move(Vector3.Lerp(stage.Mark("eye_morning"), stage.Mark("eye_watch"), 0.7f), watch.position, 1.7f, 46f);
            yield return Say(null, L("Dad's watch is on the table. It is running forward.", "식탁 위에 아버지 시계가 있다. 똑바로 가고 있다."));
            yield return Take("PROP_Watch", L("Put the watch on", "시계를 찬다"), "watch");
            // It stays on his arm all day.
            stage.Ticked += TickAloud;
            yield return ArmUp("06:41:12");
            yield return new WaitForSeconds(1.9f);
            stage.Ticked -= TickAloud;
            ArmDown(stage.Mark("table"), 0.8f);
            ev.Move(stage.Mark("eye_morning"), stage.Mark("tv"), 1.5f, 50f);
            yield return Say("tv", L("...police say scam calls aimed at people in their twenties...", "…경찰에 따르면 20대를 노린 사기 전화가…"));
            yield return Say("doyun", L("...have doubled this year.", "…올해 두 배로 늘었습니다."));
            yield return Say("tv", L("...have doubled this year.", "…올해 두 배로 늘었습니다."));
            ev.Move(stage.Mark("eye_envelope"), stage.Mark("envelope"), 1.5f, 50f);
            yield return Say("think", L("The red envelope is there too. Two million by Sunday, and they know Siwoo's school. I don't need to open it.", "빨간 봉투도 그대로다. 일요일까지 200만 원, 동생 학교도 안다. 열어 볼 필요도 없다."));
            stage.Find("PROP_Envelope")?.gameObject.SetActive(false);
            Sfx.Play(Sfx.Paper);
            // He looks at her back while he does it.
            ev.Move(stage.Mark("eye_room"), StoryCamera.Below(stage.Actor("mom").Face, stage.Mark("eye_room")), 1.6f, StoryCamera.PersonFov);
            yield return Say(null, L("You put it in your coat, unread.", "읽지 않고 외투 주머니에 넣는다."));
            yield return SiwooComesOut();
            yield return Say("siwoo", L("\"The weather is lovely today, so I walked to school.\" There. Twenty sentences.", "\"오늘은 날씨가 좋아서 학교까지 걸어갔습니다.\" 끝. 스무 문장."));
            yield return Say("doyun", L("What are you doing?", "뭐 하는 거야?"));
            yield return Say("siwoo", L("A voice survey. You read twenty sentences out loud and get a coffee coupon. My whole class did it.", "목소리 설문. 문장 스무 개 읽으면 커피 쿠폰 준대. 우리 반 애들 다 했어."));
            yield return Say("siwoo", L("Hyung, there's this school trip...", "형, 수학여행 있잖아…"));
            yield return ChooseNamed("trip",
                new Answer(L("\"Eighty thousand, by Monday. You're going.\"", "\"8만 원, 월요일까지. 너 가는 거야.\""), -5, true),
                new Answer(L("\"Not now, Siwoo.\"", "\"시우야, 나중에.\""), 5));
            if (choice == 0)
            {
                flags["trip"] = true;
                yield return Say("siwoo", L("...How did you know how much it is?", "…얼만지 어떻게 알았어?"));
            }
            else
            {
                yield return Say(null, L("Siwoo looks at his phone. He doesn't finish the sentence.", "시우는 폰만 내려다본다. 하던 말은 끝내지 않는다."));
            }
            yield return MomTurnsRound();
            yield return Say("mom", L("Doyun-ah... did you eat?", "도윤아… 밥은 먹었니?"));
            yield return Say("think", L("She's standing. She's standing right there.", "서 계신다. 바로 저기, 서 계신다."));
            yield return ChooseNamed("mom",
                new Answer(L("\"Mom, I saw you fall. Tonight, right here. Please see a doctor today.\"", "\"엄마가 쓰러지는 걸 봤어요. 오늘 밤에, 여기서. 제발 오늘 병원에 가요.\""), -10, true),
                new Answer(L("\"The company pays for a check-up. Yours is today, at three.\"", "\"회사에서 건강검진 해 준대요. 엄마는 오늘 3시예요.\""), 10));
            if (choice == 0)
            {
                flags["toldMom"] = true;
                yield return Say("mom", L("You look as if you've seen a ghost. All right. I'll go, if it takes that look off your face.", "너 꼭 귀신 본 얼굴이다. 알았어. 갈게, 그 얼굴 좀 풀어."));
                yield return Say("siwoo", L("I'll go with her. I can skip the last class.", "내가 같이 갈게. 마지막 수업은 빠져도 돼."));
            }
            else
            {
                yield return Say("mom", L("The company does that? What a good company. I'll go on my own. Don't bother Siwoo.", "회사에서 그런 것도 해 줘? 좋은 회사네. 엄마 혼자 갈게. 시우는 귀찮게 하지 말고."));
            }
            Thread("oh", L("Manager Oh", "오 반장님"), "pt_st_oh");
            chats.Append("oh", new ChatMessage { when = Loc.Today + " 07:02", text = L("Manager Oh, can I take the afternoon off? My mother has to go to Saebom Hospital at three.", "반장님, 오늘 오후 반차 써도 될까요? 어머니가 3시에 새봄병원에 가셔야 해서요."), outgoing = true }, true);
            Sfx.Play(Sfx.Type, 0.7f);
            yield return Say(null, L("Saebom Hospital, heart clinic, three o'clock. You write to Manager Oh for the afternoon off.", "새봄병원 심장내과, 3시. 오 반장에게 오후 반차를 쓰겠다고 보낸다."));
            yield return Message("oh", L("Fine. Taemin will cover for you.", "그래라. 태민이가 대신 봐 줄 거다."), "07:05");
            Leave("siwoo");
            ev.Move(stage.Mark("eye_envelope"), stage.Actor("mom").Face + Vector3.down * 0.25f, 1.9f, 54f);
            stage.Actor("mom").Watch(stage.Mark("tv"));
            yield return Say(null, L("Mom is on the phone before the door closes behind you. She sounds happy.", "문이 닫히기도 전에 엄마가 누군가와 통화를 시작한다. 목소리가 밝다."));
            yield return Say("think", L("Ten minutes. That's all it took to save her.", "10분. 엄마를 살리는 데 10분이면 됐다."));
        }

        // ---------------------------------------------------------------- 07:50 the bus: a call that never came
        IEnumerator MorningBus()
        {
            yield return Beat(1, StoryPlace.BusMorning, "eye_bus", "bus");
            yield return Say(null, L("The 07:50 bus. Last time, nothing happened here.", "7시 50분 버스. 지난번엔 여기서 아무 일도 없었다."));
            Sfx.Play(Sfx.Buzz, 0.9f);
            yield return Say("think", L("My phone. Nobody called at 07:50. I'm sure of it.", "전화다. 7시 50분엔 아무도 전화하지 않았다. 확실하다."));
            music.Play(calmLoop, tenseLoop, 1.5f);
            yield return Call(StoryContent.CourierCall());
            bool hospital = heard >= 2;
            switch (result)
            {
                case "myself":
                    flags["askedBank"] = true;
                    yield return CallOut(StoryContent.BankAboutCard());
                    break;
                case "install":
                    InstallCare();
                    break;
                case "noapp":
                    Chaos(-5, "refused the app");
                    break;
            }
            if (!hospital)
            {
                // He hung up before the courier had said it: then it comes in writing.
                Thread("courier", StoryContent.Courier, "pt_unknown");
                yield return Message("courier", L("Card delivery. I'll come back this evening, since you're all at the hospital later.", "카드 배송입니다. 이따 다들 병원 가신다니 저녁에 다시 오겠습니다."), "07:53");
            }
            stage.View.Look(stage.Mark("bus_window"), 1.6f);
            yield return Say("think", L("The hospital. I decided that an hour ago, in our kitchen. How does a courier know?", "병원. 한 시간 전에 우리 집 부엌에서 정한 일이다. 배달 기사가 그걸 어떻게 알지?"));
            yield return Say(null, L("You turn the lenders' letter over and write on the back.", "빚 독촉장을 뒤집어 뒷면에 적는다."));
            yield return WhoKnew(L("The hospital, 07:50. Who knew?", "병원, 7시 50분. 누가 알았지?"), 0,
                (StoryContent.Name("siwoo"), L("he was there", "옆에 있었다")),
                (L("Manager Oh", "오 반장"), L("I wrote to him", "내가 보냈다")),
                (StoryContent.Name("taemin"), L("he covers for me", "대신 봐 준다")),
                (L("Mom's phone call", "엄마의 통화"), L("with whom?", "누구랑?")));
        }

        // ---------------------------------------------------------------- 09:10 the plant: the same favour
        IEnumerator SameFavour()
        {
            var ev = stage.View;
            yield return Beat(2, StoryPlace.Plant, "eye_plant", "line", () => music.Play(dayLoop, null, 1.5f));
            Deposit(StoryContent.Salary, L("Salary, Joint Yolk Department Fruit", "급여, 조인트 요크 디파트먼트 프루트"), "09:00");
            yield return new WaitForSeconds(0.9f);
            yield return Say("think", L("Paid for the same day twice, and still short.", "같은 날 월급을 두 번 받아도 여전히 모자란다."));
            Enter("oh", "oh", "vending");
            yield return Say("oh", L("Han Doyun! Shift lead, starting...", "한도윤! 조장이다, 언제부터냐면…"));
            yield return Say("doyun", L("Monday. Thank you, Manager Oh.", "월요일부터요. 감사합니다, 반장님."));
            yield return Say("oh", L("...Who told you? I found out ten minutes ago.", "…누가 말해 줬어? 나도 10분 전에 들었는데."));
            var taemin = stage.Actor("taemin");
            var there = stage.Mark("eye_vending");
            var lift = taemin.Face - taemin.transform.position;
            ev.Move(there, StoryCamera.Below(stage.Mark("taemin_vending") + lift, there), 1.9f);
            Leave("oh");
            yield return new WaitForSeconds(0.7f);
            taemin.Appear(stage.Mark("taemin_vending"), comingFrom: Vector3.Lerp(stage.Mark("taemin_vending"), stage.Mark("taemin"), 0.3f));
            taemin.Footfall = 0.8f;
            yield return Say(null, L("At the vending machine, Taemin lowers his voice.", "자판기 앞에서 태민이 목소리를 낮춘다."));
            yield return Say("taemin", L("Can I ask you something weird?", "좀 이상한 부탁 해도 돼?"));
            var answers = new List<Answer>
            {
                new Answer(L("\"Your account's frozen. Three million, a logo job. No.\"", "\"네 계좌 막혔고, 로고 작업비 300만 원이지. 안 돼.\""), 5, true),
                new Answer(L("\"No. But tell me what's really wrong.\"", "\"안 돼. 근데 진짜 무슨 일인지 말해 봐.\""), -5, true),
            };
            // Only somebody who took that money in knows whose it was.
            if (Past("lent"))
                answers.Add(new Answer(L("\"Ask them whose money it is. Her name is Lee Oksoon. She's seventy-one.\"", "\"그게 누구 돈인지 물어봐. 이옥순 씨야. 일흔한 살.\""), -10, true));
            yield return ChooseNamed("taemin", answers.ToArray());
            switch (choice)
            {
                case 0:
                    yield return Say("taemin", L("...Have you been going through my phone?", "…너 내 폰 봤어?"));
                    break;
                case 1:
                    flags["askedTaemin"] = true;
                    yield return Say("taemin", L("If I told you, you'd have to do something about it. Forget I asked.", "말하면 네가 뭐라도 해야 되잖아. 못 들은 걸로 해."));
                    break;
                default:
                    flags["askedTaemin"] = true;
                    flags["namedOksoon"] = true;
                    yield return Say("taemin", L("Who's that? They never told me it was a person.", "그게 누군데? 사람 돈이라는 말은 없었는데."));
                    break;
            }
            Sfx.Play(Sfx.Buzz, 0.6f);
            yield return Say(null, L("His phone buzzes. He turns it face down before you can read it.", "태민의 폰이 울린다. 네가 읽기 전에 뒤집어 놓는다."));
        }

        // ---------------------------------------------------------------- 12:30 the break room: the prosecutor
        IEnumerator Prosecutor()
        {
            bool real = Flag("loanReal"), app = Flag("app");
            yield return Beat(3, StoryPlace.Break, "eye_break", "break", () => music.Play(calmLoop, tenseLoop, 1.5f));
            yield return Message("mom", L("I packed my insurance card. Don't worry about me. Eat your lunch.", "건강보험증 챙겼어. 엄마 걱정 말고 점심 꼭 먹어."), "12:28");
            if (real)
                (ui.Phone.bank.notices ??= new List<string>()).Add(L("13 Nov: We received your refinancing inquiry. An adviser at the Guro branch will call you.", "11월 13일: 대환대출 문의가 접수되었습니다. 구로지점 상담사가 연락드리겠습니다."));
            Clock("12:30");
            yield return Say(null, L("12:30. You put the phone on the table and wait for it to ring. It rings.", "12시 30분. 전화를 식탁에 올려놓고 기다린다. 전화가 울린다."));
            yield return Call(real ? StoryContent.LoanRealAgain() : StoryContent.LoanScamAgain());
            bool knew = result == "read" || result == "ready", read = result == "read";
            if (knew)
            {
                flags[read ? "readAccount" : "booked"] = true;
                Chaos(-5, "a step ahead");
            }
            yield return Say("think", knew ? L("That was almost fun.", "거의 재밌을 뻔했다.") : L("The same minute. The same voice. The same words.", "같은 시각. 같은 목소리. 같은 말."));
            // A call that did not come the first time.
            Clock("12:41");
            Sfx.Play(Sfx.Buzz, 0.8f);
            if (app)
                Blocked(L("Nuri Bank", "누리은행"), 1);
            yield return Call(StoryContent.ChaCall(app, read), hint:
                              L("He is waiting. Before you answer, press Apps and look him up: the number, your chats, what is new on the phone.", "상대가 기다린다. 대답하기 전에 '앱'을 눌러 확인해 보자. 번호, 채팅, 폰에 새로 생긴 것."));
            if (result == "go")
            {
                flags["motel"] = true;
                Chaos(15, "went to the motel");
                yield return Say("think", L("A name. Somebody has a name for me. I only have to keep quiet until tonight.", "이름. 누군지 알려 준다고 했다. 오늘 밤까지 입만 다물고 있으면 된다."));
            }
            else
            {
                Chaos(-10, "hung up on the prosecutor");
                yield return Say("think", result == "refuse"
                    ? L("Someone who listens. Who does he mean?", "말을 들어 줄 사람. 누구 얘기지?")
                    : L("A prosecutor. On a payday. That was new.", "검사라니. 월급날에. 이건 처음이다."));
            }
        }
    }
}
