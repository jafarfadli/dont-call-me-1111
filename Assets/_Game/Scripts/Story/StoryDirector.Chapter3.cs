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
    /// Chapter 3's script, "Hyung, it's me": the watch goes back to half past twelve only. Eleven minutes to get everybody
    /// ready, and then the ring does not lie to Doyun: it speaks as him. The way to the station is in
    /// StoryDirector.Chapter3.Way.cs, the station and the night in StoryDirector.Chapter3.Station.cs.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>What chapter 2 left that happened before half past twelve, and so is kept.</summary>
        static readonly string[] BeforeNoon = { "loanReal", "toldMom", "trip", "app", "askedBank", "askedTaemin", "namedOksoon" };

        /// <summary>The question he and his mother agree on ("dad", "school", "debt"), and whether its answer has got out.</summary>
        string question = "dad";
        bool leaked;

        /// <summary>Nuri Card Care is still on his phone: it hears him, and answers for the bank and the police.</summary>
        bool Listening => Flag("app") && !Flag("appGone");

        IEnumerator HyungItsMe()
        {
            past = StoryPast.Of(2) ?? StoryPast.UsualSecond;
            foreach (string kept in BeforeNoon)
                if (Past(kept))
                    flags[kept] = true;
            chaos = 25 + (Past("momFell") ? 10 : 0) + (Past("motel") ? 5 : 0) - (Past("arinCame") ? 5 : 0);
            bar.SetChaos(chaos, false);
            Log("start", $"lang {(Loc.Ko ? "ko" : "en")} past {string.Join(" ", past)}");
            yield return ElevenMinutes();
            yield return HisVoice();
            yield return TheWay();
            yield return WhichOne();
            yield return TheStation();
            yield return ThatEvening();
        }

        /// <summary>What came in on his phone before the watch went back to: it is there, but nobody hears it come.</summary>
        void PhoneSinceMorning()
        {
            ui.Phone.bank.Change(StoryContent.Salary);
            ui.Phone.bank.transactions.Insert(0, new BankTransaction { when = Loc.Today + " 09:00", counterparty = L("Salary, Joint Yolk Department Fruit", "급여, 조인트 요크 디파트먼트 프루트"), amount = StoryContent.Salary });
            ShowMoney();
            Thread("oh", L("Manager Oh", "오 반장님"), "pt_st_oh");
            chats.Append("oh", new ChatMessage { when = Loc.Today + " 07:02", text = L("Manager Oh, can I take the afternoon off? My mother has to go to Saebom Hospital at three.", "반장님, 오늘 오후 반차 써도 될까요? 어머니가 3시에 새봄병원에 가셔야 해서요."), outgoing = true }, true);
            chats.Append("oh", new ChatMessage { sender = L("Manager Oh", "오 반장님"), when = Loc.Today + " 07:05", text = L("Fine. Taemin will cover for you.", "그래라. 태민이가 대신 봐 줄 거다.") }, true);
            chats.Append("mom", new ChatMessage { sender = StoryContent.Name("mom"), when = Loc.Today + " 12:28", text = L("I packed my insurance card. Don't worry about me. Eat your lunch.", "건강보험증 챙겼어. 엄마 걱정 말고 점심 꼭 먹어.") }, true);
            Thread("siwoo", StoryContent.Name("siwoo"), "pt_st_siwoo");
            chats.Append("siwoo", new ChatMessage
            {
                sender = StoryContent.Name("siwoo"), when = L("Sun 16:20", "일 16:20"), text = L("New profile picture. Marks out of ten?", "프사 바꿨다. 10점 만점에 몇 점?"),
                photo = "chat_siwoo_selfie", photoCaption = L("Siwoo's profile picture", "시우 프로필 사진"),
            }, true);
            chats.Append("siwoo", new ChatMessage { when = L("Sun 16:31", "일 16:31"), text = L("Six. The letters are back to front.", "6점. 글자 다 뒤집혔어."), outgoing = true }, true);
            ui.Phone.contacts.Add(new Contact { name = L("Siwoo's school", "시우 학교"), number = StoryContent.School, portrait = "av_st_school", memo = L("Second-year office", "2학년 교무실") });
            if (Flag("app"))
                InstallCare(false);
            if (Flag("loanReal"))
                (ui.Phone.bank.notices ??= new List<string>()).Add(L("13 Nov: We received your refinancing inquiry. An adviser at the Guro branch will call you.", "11월 13일: 대환대출 문의가 접수되었습니다. 구로지점 상담사가 연락드리겠습니다."));
        }

        // ---------------------------------------------------------------- 12:30 the break room: eleven minutes

        /// <summary>When the prosecutor calls, and the time he has until then.</summary>
        const float ChaCalls = 12 * 60 + 41, Eleven = 11f;

        float lunchLeft;

        /// <summary>So many minutes are gone.</summary>
        void Spend(float spent)
        {
            lunchLeft = Mathf.Max(0f, lunchLeft - spent);
            GameClock.Set(ChaCalls - lunchLeft);
            ui.Hud.Deadline.Set("12:41", lunchLeft, lunchLeft / Eleven);
            Sfx.Play(Sfx.Tick, 0.7f);
        }

        IEnumerator ElevenMinutes()
        {
            var ev = stage.View;
            yield return Beat(0, StoryPlace.Break, "eye_break", "break", () =>
            {
                PhoneSinceMorning();
                stage.SetLunch(true);
                music.Play(calmLoop, tenseLoop, 1.5f);
            });
            Sfx.Play(Sfx.Buzz, 0.9f);
            yield return Say(null, L("12:30. The break room. The phone buzzes on the table, for the third time in your life.", "12시 30분, 휴게실. 식탁 위의 전화가 울린다. 네 인생에서 세 번째다."));
            if (Flag("loanReal"))
            {
                flags["booked"] = true;
                yield return Say(null, L("It's the bank, the real one. \"Monday at ten. ID and salary statement,\" you say, and hang up on a very surprised man.", "진짜 은행이다. \"월요일 10시요. 신분증이랑 급여명세서.\" 상담사가 놀라든 말든 끊는다."));
            }
            else
            {
                yield return Say(null, L("It's the man with the loan. You let it ring.", "그 대출 상담사다. 울리게 둔다."));
            }
            yield return Say("think", L("Siwoo is at school. Right now, this minute, he's fine.", "시우는 학교에 있다. 지금 이 순간은 아무 일도 없다."));
            yield return ArmUp("12:30:20");
            stage.Ticked += TickAloud;
            yield return new WaitForSeconds(1.8f);
            stage.Ticked -= TickAloud;
            ArmDown(stage.Mark("break"), 0.8f);
            yield return Say("think", Past("turnedBack")
                ? L("Last time I went as far as his motel, and turned round. They still took Siwoo.", "지난번엔 모텔까지 갔다가 돌아섰다. 그래도 시우를 데려갔다.")
                : Past("motel") ? L("Last time I went where he sent me. I sat in a room and counted the hours, and they took Siwoo.", "지난번엔 가라는 데로 갔다. 방에 앉아 시간만 세는 동안 시우를 데려갔다.")
                : L("Last time I hung up on him, so he called Mom. And while I was looking for her, they took Siwoo.", "지난번엔 내가 끊으니까 엄마한테 전화했다. 엄마를 찾는 동안 시우를 데려갔다."));
            lunchLeft = Eleven;
            ui.Hud.Deadline.Show(true);
            Spend(0f);
            yield return Say(null, L("The prosecutor calls at 12:41. You have eleven minutes.", "검사는 12시 41분에 전화한다. 11분 남았다."));
            yield return Say("think", L("Mom first. If I won't listen to him, she's next.", "엄마부터. 내가 안 들으면 다음은 엄마다."));
            yield return CallMomAtNoon();
            yield return SixMinutes();
            ui.Hud.Deadline.Show(false);
            yield return TwelveFortyOne();
        }

        IEnumerator CallMomAtNoon()
        {
            var ev = stage.View;
            bool heardBy = false;
            // The yard through the window, under the clock: where the eyes go during a call.
            var yard = stage.Mark("clock") + Vector3.down * 0.66f;
            if (Listening)
            {
                yield return Say("think", L("Nuri Card Care is still on my phone. It put a prosecutor into my contacts by itself. What else does it do?", "누리카드 케어가 아직 폰에 있다. 연락처에 검찰청을 제멋대로 넣은 앱이다. 또 뭘 하고 있을까?"));
                yield return ChooseNamed("momphone",
                    new Answer(L("Call her with your own phone", "내 폰으로 전화한다")),
                    new Answer(L("Use the phone on the wall", "벽 전화를 쓴다")));
                heardBy = choice == 0;
                flags["wallPhone"] = !heardBy;
            }
            if (Flag("wallPhone"))
            {
                yield return Walk("eye_wallphone", "wallphone", 1.3f, 2, 54f);
                Sfx.Play(Sfx.Handset);
                yield return Say(null, L("You take the receiver off the wall. Hers is the one number you know by heart.", "벽에 걸린 수화기를 든다. 외우고 있는 번호는 엄마 번호뿐이다."));
            }
            else
            {
                stage.Find("PROP_MyPhone")?.gameObject.SetActive(false);
                Sfx.Play(Sfx.Handset, 0.6f);
                yield return Say(null, L("You pick up your phone and call her.", "전화를 들고 엄마에게 건다."));
            }
            yield return Say("momphone", L("Doyun-ah? You never call at lunch. What is it?", "도윤아? 점심때 전화를 다 하고, 무슨 일이야?"));
            yield return Say("doyun", L("A man will call you. He'll say he's a prosecutor and I'm in trouble. Hang up on him.", "어떤 남자가 전화할 거야. 자기가 검사고, 내가 큰일 났다고 할 거야. 그냥 끊어."));
            ev.Look(yard, 1.8f, 46f);
            yield return Say("momphone", L("On the news they said they can copy a voice now. What if he calls with yours?", "뉴스 보니까 요즘은 목소리도 베낀다더라. 네 목소리로 전화하면 어떡해?"));
            yield return Say("think", L("It took her four seconds. It took me two Fridays.", "엄마는 4초 만에 알았다. 나는 금요일을 두 번 겪고서야 알았는데."));
            if (!Flag("wallPhone"))
                ev.Look(stage.Find("PROP_RedLetter").position, 1.5f, 48f);
            yield return Say("doyun", L("Then ask something only we can answer.", "그럼 우리만 아는 걸 물어봐."));
            yield return ChooseNamed("question",
                new Answer(L("\"What did Dad bring home on payday?\"", "\"아빠가 월급날 뭐 사 왔는지.\"")),
                new Answer(L("\"Which school does Siwoo go to?\"", "\"시우가 어느 학교 다니는지.\"")),
                new Answer(L("\"How much did Dad leave us to pay?\"", "\"아빠가 남긴 빚이 얼마인지.\"")));
            question = new[] { "dad", "school", "debt" }[choice];
            ev.Look(yard, 1.6f, 40f);
            flags["question"] = question;
            switch (choice)
            {
                case 0:
                    yield return Say("momphone", L("Tangerines. One in each pocket of his coat.", "귤. 외투 주머니마다 하나씩."));
                    yield return Say(null, L("Neither of you says anything for a second.", "잠깐, 둘 다 말이 없다."));
                    break;
                case 1:
                    yield return Say("momphone", L("Hanul High. That's an easy one.", "한울고. 그건 쉽네."));
                    break;
                default:
                    yield return Say("momphone", L("Thirty-eight million. I don't like that question.", "3,800만 원. 그 질문은 싫다, 얘."));
                    break;
            }
            Spend(3f);
            ev.Look(stage.Mark(Flag("wallPhone") ? "wallphone" : "break"), 1.4f, 58f);
            yield return Say("momphone", L("I'll write it to Siwoo too, for when he gets his phone back. Can I tell Ms. Seo? She worries about us so.", "시우한테도 써 놓을게. 학교 끝나면 폰 받으니까. 서 상담사님한테도 말해도 돼? 우리 걱정 많이 해 주시잖아."));
            yield return ChooseNamed("tell",
                new Answer(L("\"Only the three of us, Mom.\"", "\"우리 셋만 알자, 엄마.\"")),
                new Answer(L("\"All right. Only her.\"", "\"그래, 그분한테만.\"")));
            bool toldSeo = choice == 1;
            flags["toldSeo"] = toldSeo;
            if (toldSeo)
                yield return Say("momphone", L("She'll be glad we have a plan. Now eat something.", "우리도 방법이 생겼다고 하면 좋아하실 거야. 이제 밥 먹어."));
            else
                yield return Say("momphone", L("Only us, then. Now eat something.", "그래, 우리 셋만. 이제 밥 먹어."));
            leaked = question != "dad" || toldSeo || heardBy;
            flags["leaked"] = leaked;
            Chaos(-5, "Mom is ready");
            Spend(2f);
            stage.Find("PROP_MyPhone")?.gameObject.SetActive(true);
            Sfx.Play(Sfx.HangUp, 0.5f);
            // Taemin comes in for his coffee.
            var taemin = stage.Actor("taemin");
            var there = stage.Mark("taemin_break");
            taemin.Appear(there, comingFrom: there + new Vector3(-0.5f, 0f, -1.5f), watching: there + new Vector3(0f, 1.05f, 0.7f));
            taemin.Footfall = 0.8f;
            ev.Move(stage.Mark("eye_break"), stage.Mark("break"), 1.1f, 62f);
        }

        /// <summary>What he can still do before the prosecutor calls. It does not all fit.</summary>
        IEnumerator SixMinutes()
        {
            yield return Say("think", L("Six minutes. The school, Taemin, this phone, my list. I can't do it all.", "6분. 학교, 태민이, 이 폰, 내 목록. 다 할 수는 없다."));
            var done = new HashSet<string>();
            while (lunchLeft > 0f)
            {
                var spots = new List<Spot>();
                void Can(string key, string thing, string prompt, float minutes, System.Func<IEnumerator> act)
                {
                    if (!done.Contains(key) && minutes <= lunchLeft)
                        spots.Add(new Spot { key = key, thing = thing, prompt = Loc.F("{0} ({1} min)", prompt, minutes), act = () => Once(key, minutes, act) });
                }
                Can("school", "PROP_WallPhone", L("Call Siwoo's school from the wall phone", "벽 전화로 시우 학교에 전화하기"), 4f, CallSchool);
                Can("taemin", "counter", L("Talk to Taemin", "태민이와 얘기하기"), 3f, TaeminsCoffee);
                if (Listening)
                    Can("delete", "PROP_MyPhone", L("Delete Nuri Card Care", "누리카드 케어 지우기"), 2f, DeleteCare);
                Can("list", "PROP_RedLetter", L("Look at your list", "목록 다시 보기"), 1f, TheListAgain);
                if (spots.Count == 0)
                    break;
                yield return LookAround("lunch", L("Wait for 12:41", "12시 41분을 기다린다"), "eye_break", "break", spots.ToArray());
                if (waitNow)
                    break;
            }

            IEnumerator Once(string key, float minutes, System.Func<IEnumerator> act)
            {
                done.Add(key);
                yield return act();
                Spend(minutes);
                stage.View.Move(stage.Mark("eye_break"), stage.Mark("break"), 0.9f, 62f);
                EnoughLooking();
            }
        }

        IEnumerator CallSchool()
        {
            yield return Walk("eye_wallphone", "wallphone", 1.3f, 2, 54f);
            Sfx.Play(Sfx.Handset);
            yield return Say("teacher", L("Hanul High School, second-year office.", "한울고 2학년 교무실입니다."));
            yield return Say("doyun", L("This is Han Doyun, Siwoo's brother. Is he there?", "한시우 형 한도윤입니다. 시우 학교에 있죠?"));
            yield return Say("teacher", L("He's at lunch. Is something the matter?", "점심 먹고 있어요. 무슨 일 있으세요?"));
            yield return ChooseNamed("school",
                new Answer(L("\"Only let him go to me, in person. Not to a voice. Not even mine.\"", "\"제가 직접 가기 전엔 내보내지 마세요. 전화로는 안 돼요. 제 목소리라도요.\""), -5, true),
                new Answer(L("\"Just tell him to ring me, please.\"", "\"저한테 전화하라고만 전해 주세요.\"")));
            if (choice == 0)
            {
                flags["schoolWarned"] = true;
                yield return Say("teacher", L("Not even yours? ...All right. I'll write that down.", "형님 목소리라도요? …네, 적어 둘게요."));
            }
            else
            {
                flags["schoolCalled"] = true;
                yield return Say("teacher", L("I'll tell him after the last bell.", "종례 끝나고 전할게요."));
            }
            Sfx.Play(Sfx.HangUp, 0.5f);
        }

        IEnumerator TaeminsCoffee()
        {
            var taemin = stage.Actor("taemin");
            stage.View.Move(stage.Mark("eye_counter"), StoryCamera.Below(taemin.Face, stage.Mark("eye_counter")), 1.2f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(0.6f);
            taemin.Watch(null);
            yield return Say(null, L("Taemin is at the counter with a paper cup. Real coffee, not the machine's.", "태민이가 조리대 앞에서 종이컵을 들고 있다. 자판기 커피가 아니다."));
            yield return Say("doyun", L("Who bought you that?", "그거 누가 사 줬어?"));
            yield return Say("taemin", L("Nobody. You send people a link, a voice survey, and you get a coffee for each one.", "아무도. 음성 설문 링크를 보내면 한 명에 한 잔씩 나와."));
            yield return ChooseNamed("coffee",
                new Answer(L("\"Who did you send it to?\"", "\"누구한테 보냈는데?\""), -5),
                Past("motel")
                    ? new Answer(L("\"You're here all afternoon, aren't you?\"", "\"너 오후 내내 여기 있지?\""), -5)
                    : new Answer(L("\"Where are you going at one o'clock?\"", "\"너 1시에 어디 가?\""), -5, true));
            if (choice == 0)
            {
                flags["taeminLink"] = true;
                yield return Say("taemin", L("Everybody in my phone. Siwoo too. Why, is that bad?", "폰에 있는 사람 다. 시우한테도. 왜, 그러면 안 돼?"));
                yield return Say("think", L("Twenty sentences for a coffee. That's what Siwoo read out this morning.", "커피 한 잔에 스무 문장. 시우가 아침에 읽던 게 그거다."));
            }
            else
            {
                flags["taeminJob"] = true;
                // Only somebody who has seen this noon from the plant knows it already.
                if (Past("motel"))
                    yield return Say(null, L("He looks up at the clock. \"Only till one.\"", "태민이가 시계를 올려다본다. \"1시까지만.\""));
                yield return Say("taemin", L("...A job. People leave things in a locker, I carry them. Don't look at me like that.", "…알바. 누가 보관함에 뭘 넣어 두면 나르기만 하는 거야. 그렇게 보지 마."));
                yield return Say("think", L("He won't tell me whose things.", "누구 물건인지는 말하지 않는다."));
            }
            taemin.Watch(taemin.transform.position + new Vector3(0f, 1.05f, 0.7f));
        }

        IEnumerator DeleteCare()
        {
            yield return Say(null, L("You hold your finger on Nuri Card Care. \"Are you sure? You will no longer be protected.\"", "누리카드 케어를 길게 누른다. \"정말 삭제하시겠습니까? 더 이상 보호받을 수 없습니다.\""));
            RemoveCare();
            Chaos(-5, "deleted the app");
            yield return Say(null, L("It goes, and the Prosecutors' Office goes out of your contacts with it.", "앱이 사라진다. 연락처에 있던 검찰청도 같이 사라진다."));
        }

        IEnumerator TheListAgain()
        {
            yield return WhoKnew(L("The hospital, 07:50. Who knew?", "병원, 7시 50분. 누가 알았지?"), 0,
                (StoryContent.Name("siwoo"), L("he was there", "옆에 있었다")),
                (L("Manager Oh", "오 반장"), L("I wrote to him", "내가 보냈다")),
                (StoryContent.Name("taemin"), Past("motel") ? L("he covers for me", "나 대신 일한다") : L("leaves at one", "1시에 나간다")),
                (L("Ms. Seo", "서 상담사"), L("Mom told her", "엄마가 말했다")));
            flags["list"] = true;
            Chaos(-5, "four names");
            yield return Say("think", L("Four names. I like all of them.", "네 명. 다 내가 좋아하는 사람들이다."));
        }

        /// <summary>The app is gone from his phone, and its contact with it.</summary>
        void RemoveCare()
        {
            flags["appGone"] = true;
            ui.PhoneView.Remove(care);
            care = null;
            ui.Phone.contacts.RemoveAll(c => c.number == StoryContent.ChaMasked);
            Sfx.Play(Sfx.Pop);
        }

        IEnumerator TwelveFortyOne()
        {
            stage.Actor("taemin").Leave();
            Clock("12:41");
            Sfx.Play(Sfx.Buzz, 0.8f);
            yield return Call(StoryContent.ChaAtNoon(Listening, Past("motel")));
            bool named = result == "named";
            flags["namedCha"] = named;
            Chaos(-5, named ? "named the prosecutor" : "hung up on the prosecutor");
            Clock("12:43");
            yield return Say("think", named ? L("That's one thing he didn't have written down.", "그건 대본에 없었겠지.") : L("Mom, then. Now he rings Mom.", "이제 엄마다. 이제 엄마한테 전화한다."));
            music.SetTension(0.4f);
            yield return Message("mom", L("A prosecutor called!! I hung up on him. My hands are shaking but I did it!", "검사라는 사람한테 전화 왔어!! 바로 끊었다. 손은 떨리는데 엄마가 해냈어!"), "12:46");
            yield return Say(null, L("\"A prosecutor called!! I hung up on him. My hands are shaking but I did it!\"", "\"검사라는 사람한테 전화 왔어!! 바로 끊었다. 손은 떨리는데 엄마가 해냈어!\""));
            if (named)
            {
                yield return Message("unknown", L("How do you know about room 304?", "304호는 어떻게 알았지?"), "12:47");
                yield return Say(null, L("A second message, from no number at all. \"How do you know about room 304?\"", "이어서 한 통 더. 번호도 없이 왔다. \"304호는 어떻게 알았지?\""));
            }
            music.SetTension(0f);
            yield return Say("think", L("He tried me and he tried Mom. So what do they do now?", "나도 안 됐고 엄마도 안 됐다. 그럼 이제 뭘 하지?"));
        }

        // ---------------------------------------------------------------- 14:00 the plant: Siwoo's name on the phone

        /// <summary>He has said this since then; the same words may have been an answer earlier in the day.</summary>
        bool Said(string label, int since) => choices.Skip(since).Any(c => ((string)c).EndsWith(label));

        IEnumerator HisVoice()
        {
            var ev = stage.View;
            yield return Beat(1, StoryPlace.Plant, "eye_plant", "line", () => music.Play(dayLoop, tenseLoop, 1.5f));
            // From here on his place is what the eyes go back to.
            var gap = stage.Mark("taemin") + Vector3.up * 1.15f;
            ev.Look(gap, 1.6f, 54f);
            yield return Say(null, L("14:00. Taemin's place on the line is empty. He left at one.", "14시. 태민이 자리가 비어 있다. 1시에 나갔다."));
            ev.Look(stage.Mark("line"), 1.4f, 62f);
            yield return Say("think", L("More than an hour of nothing. Maybe that was all they had.", "한 시간 넘게 아무 일도 없었다. 어쩌면 그게 다였는지도 모른다."));
            Sfx.Play(Sfx.Buzz, 0.9f);
            music.SetTension(0.5f);
            int before = choices.Count;
            yield return Call(StoryContent.VoiceOfSiwoo(question, leaked), hint:
                              L("He is waiting. Only your brother knows some things. Ask.", "상대가 기다린다. 동생만 아는 것이 있다. 물어보자."));
            bool testedHim = Said($"\"{StoryContent.FamilyQuestion(question)}\"", before);
            bool heardHim = heard > 0;
            if (result == "see")
            {
                Clock("14:06");
                yield return Call(StoryContent.FaceOfSiwoo(), hint:
                                  L("Watch him closely, and ask him to do something a picture can't. His profile picture is in Chats.", "자세히 보고, 사진은 못 할 일을 시켜 보자. 채팅에 시우 프로필 사진이 있다."));
            }
            flags["voice"] = result;
            switch (result)
            {
                case "pay":
                    Pay(System.Math.Min(StoryContent.Ransom, Balance), L("KIM JUNHO", "김준호"), L("Seoul Savings", "서울저축은행"), StoryContent.SafeAccount);
                    Chaos(15, "paid for Siwoo");
                    yield return Say("think", L("All of it. Just come home.", "전부 보냈다. 제발 집에만 와."));
                    yield return Say(null, L("Nobody answers any more. The message with the account is gone too.", "더는 아무도 대답하지 않는다. 계좌가 적힌 메시지도 사라졌다."));
                    Clock("14:10");
                    yield return Recovery(StoryContent.RansomRecovery(scammed, Listening), L("14:10, at the plant", "14:10 공장 안"));
                    // About the money only: that he is gone, and where, nobody knows yet.
                    if (reached.Contains("arin"))
                        flags["arinKnowsMoney"] = true;
                    flags["saved"] = recovered;
                    break;
                case "hand":
                    flags["spotted"] = true;
                    Chaos(-10, "saw through the video");
                    yield return Say("think", L("A hand that goes behind a face. That was never him. So where is he?", "얼굴 뒤로 지나가는 손. 저건 시우가 아니다. 그럼 시우는 어디 있지?"));
                    break;
                default:
                    Chaos(5, "hung up on Siwoo's voice");
                    yield return Say("think", heardHim
                        ? L("\"Hyung, please.\" The same words as last time, and the same breath in the middle. It's a recording. Isn't it?", "\"형, 제발.\" 지난번이랑 말도 숨소리도 똑같다. 녹음이다. 그렇지?")
                        : L("It said Siwoo. I should have listened.", "시우라고 떴는데. 들어 볼걸."));
                    break;
            }
            if (testedHim)
                yield return Say("think", leaked
                    ? L("And it knew the answer. We only made that question up at lunch.", "게다가 답을 알고 있었다. 점심때 정한 질문인데.")
                    : L("And it couldn't tell me what Dad brought home.", "아빠가 뭘 사 왔는지는 끝내 말하지 못했다."));
            yield return CallSchoolAgain();
        }

        IEnumerator CallSchoolAgain()
        {
            Clock("14:20");
            yield return Say("think", L("The school. If he's in class, it was only a voice.", "학교. 수업 중이면, 그건 그냥 목소리였던 거다."));
            if (Listening)
            {
                yield return ChooseNamed("schoolphone",
                    new Answer(L("Call with your own phone", "내 폰으로 전화한다")),
                    new Answer(L("Run to the phone on the break room wall", "휴게실 벽 전화로 뛰어간다")));
                if (choice == 0)
                {
                    boxWanted = false;
                    Sfx.Play(Sfx.HoldTune);
                    yield return Say(null, L("A little tune plays first.", "짧은 대기음이 먼저 흐른다."));
                    yield return Say("falseschool", L("Hanul High School. Siwoo's in class, sir. Everything's fine.", "한울고입니다. 시우 학생 수업 중이에요. 걱정 마세요."));
                    flags["falseSchool"] = true;
                    Chaos(5, "the app answered for the school");
                    yield return Say("think", L("That tune. The courier's tune. The school has never had a tune.", "저 소리. 택배 기사가 돌려 줄 때 나던 소리다. 학교 전화엔 저런 게 없다."));
                }
                yield return Dark("14:24", L("Break room", "휴게실"), () =>
                {
                    stage.Go(StoryPlace.Break);
                    stage.View.Cut(stage.Mark("eye_wallphone"), stage.Mark("wallphone"), 54f);
                    Sfx.Ambience(Bed(StoryPlace.Break));
                });
                Sfx.Play(Sfx.Handset);
            }
            else
            {
                stage.View.Look(stage.Mark("late"), 1.4f);
                yield return Say(null, L("You step away from the line and ring the second-year office.", "라인에서 물러나 2학년 교무실에 전화한다."));
            }
            // The yard from the wall phone, Taemin's empty place from the line: he left at one.
            bool inBreak = stage.Place == StoryPlace.Break;
            var away = inBreak ? stage.Mark("clock") + Vector3.down * 0.66f : stage.Mark("taemin") + Vector3.up * 1.15f;
            yield return Say("teacher", L("Mr. Han? But you called us. At five past one.", "형님이세요? 아까 전화하셨잖아요. 1시 5분에."));
            if (Flag("schoolWarned"))
            {
                yield return Say("teacher", L("I said in person only, as you'd told me. So you asked to speak to him for a minute. I put him on.", "말씀하신 대로 직접 오셔야 된다고 했죠. 그랬더니 잠깐 통화만 하겠다고 하셔서 바꿔 드렸어요."));
                yield return Say("teacher", L("Ten minutes later he was gone. By the back gate.", "10분 뒤에 없어졌어요. 후문으로 나갔더라고요."));
            }
            else
            {
                yield return Say("teacher", L("You asked us to send Siwoo out to you. He took his bag and went.", "시우 좀 내보내 달라고 하셨잖아요. 가방 메고 나갔어요."));
            }
            stage.View.Look(away, 1.6f, 46f);
            yield return Say("doyun", L("That wasn't me.", "그거 저 아니에요."));
            yield return Say("teacher", L("It was your voice, Mr. Han.", "형님 목소리였어요."));
            Sfx.Play(Sfx.Heart, 0.9f);
            music.SetTension(0.6f);
            yield return Say("think", L("They didn't copy him for me. They copied me for him.", "시우 목소리로 나를 속인 게 아니다. 내 목소리로 시우를 속인 거다."));
            stage.View.Look(stage.Mark(inBreak ? "wallphone" : "line"), 1.4f, inBreak ? 54f : 62f);
            yield return Say(null, L("You turn the red letter over. There's still room on the back.", "빨간 편지를 뒤집는다. 뒷면에 아직 자리가 남아 있다."));
            yield return WhoKnew(L("My voice. Who has heard enough of it?", "내 목소리. 누가 충분히 들었지?"), 0,
                (L("The courier", "택배 기사"), L("two minutes, this morning", "오늘 아침, 2분")),
                (L("The prosecutor", "검사"), L("one minute, at lunch", "점심때 1분")),
                (L("Manager Oh", "오 반장"), L("every day for two years", "2년 동안 매일")),
                (StoryContent.Name("taemin"), Flag("taeminLink") || Flag("taeminJob") ? L("every day, and he has the link", "매일, 그리고 링크") : L("every day", "매일")),
                (L("Ms. Seo", "서 상담사"), L("records our sessions, for the file", "상담을 녹음한다, 기록용으로")));
        }
    }
}
