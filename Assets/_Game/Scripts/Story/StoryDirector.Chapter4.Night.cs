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
    /// Chapter 4, the call at half past eight and the night after it: Doyun has to lie to Arin in his own voice, so badly
    /// that she understands and the man beside him does not; then the office is packed into a van, and what is left of it has
    /// his name on it.
    /// </summary>
    public partial class StoryDirector
    {
        // ---------------------------------------------------------------- 20:30 Arin

        /// <summary>How much she has understood: from two on she plays along.</summary>
        int understands;

        IEnumerator HalfPastEight()
        {
            var jang = stage.Actor("jang");
            yield return Beat(4, StoryPlace.Floor, "eye_booth6", "booth6", () =>
            {
                music.Play(calmLoop, tenseLoop, 1f);
                music.SetTension(0.6f);
                PeopleOnTheFloor();
                jang.Appear(stage.Mark("jang_booth6"), true);
            });
            yield return Say(null, L("20:30. The stand on your desk is empty. Jang has the last card in the pocket of his cardigan, and he takes his time.", "20시 30분. 책상 위 받침대가 비어 있다. 마지막 카드는 장 팀장의 카디건 주머니에 있다. 그는 서두르지 않는다."));
            LookUp("jang");
            yield return Say("jang", L("Ms. Shin Arin. This one, only you can do.", "신아린 씨요. 이건 한도윤 씨만 하실 수 있어요."));
            yield return ChooseNamed("no4",
                new Answer(L("\"No.\"", "\"안 합니다.\""), -5),
                new Answer(L("\"She's saving for a deposit. It's all she has.\"", "\"보증금 모으는 거예요. 그게 전부라고요.\"")));
            yield return Say("jang", choice == 0 ? L("Of course. Nobody has to.", "그럼요. 억지로 하실 필요 없어요.") : L("Five million, yes. It's on the card.", "네, 500만 원이요. 카드에 있어요."));
            stage.View.Move(stage.Mark("eye_booth6") + Vector3.up * 0.3f, stage.Mark("voicedesk_fl") + Vector3.up * 0.25f, 1.2f, 46f);
            yield return Say(null, L("He nods towards the desk with the microphone. Somebody presses a key.", "그가 마이크 책상 쪽으로 고개를 끄덕인다. 누가 키를 하나 누른다."));
            yield return Say("clone", L("Arin-ah. It's me. Are you on your own?", "아린아. 나야. 지금 혼자 있어?"));
            Sfx.Play(Sfx.Heart, 0.9f);
            LookUp("jang");
            yield return Say("jang", L("Then it rings her. And it doesn't love her.", "그럼 저쪽이 겁니다. 저건 그분을 사랑하지 않아요."));
            yield return Say("think", L("It will never make a mistake. I can.", "저건 절대 실수하지 않는다. 나는 할 수 있다."));
            bool atMoms = Flag("heardArin");
            yield return Paper(StoryCallCard.Whole(StoryContent.CardArin(atMoms)));
            Desk();
            yield return Say("think", L("\"Anything she can check.\" Then that's what I have to give her.", "\"확인할 수 있는 말.\" 그럼 바로 그걸 줘야 한다."));
            understands = 0;
            if (Flag("toldArin4"))
            {
                if (Listening)
                {
                    yield return Say("think", L("My message never reached her. \"Sent\", it said. Not \"read\".", "내 메시지는 가지 않았다. 보냈다고만 뜨고, 읽었다는 표시는 없었다."));
                }
                else
                {
                    understands = 1;
                    yield return Say("think", L("And she has my message. \"Don't believe my voice.\" Please have read it properly.", "그리고 아린이한테는 내 메시지가 있다. \"내 목소리를 믿지 마.\" 제발 제대로 읽었기를."));
                }
            }
            if (Flag("toldArin") && understands == 0)
            {
                // What he told her in chapter 3: somebody is using his voice.
                understands = 1;
                yield return Say("think", L("She was at the station today. She knows they've got my voice.", "아린이도 오늘 역에 있었다. 그놈들한테 내 목소리가 있다는 걸 안다."));
            }
            jang.WalkTo(stage.Mark("jang_lean_fl"), 1.1f);
            jang.Watch(stage.Mark("booth6"));
            yield return Say(null, L("Jang comes round to the front of the booth, and this time he stays.", "장 팀장이 자리 앞으로 돌아온다. 이번에는 거기 서 있다."));
            Desk();
            PutCard(StoryContent.CardArin(atMoms));
            Sfx.Play(Sfx.Handset);
            yield return Say(null, L("It rings once. Twice.", "신호가 간다. 한 번. 두 번."));
            if (Flag("arinHome"))
                yield return Say("arinphone", L("Doyun-ah? I'm still at yours. Your mother's given me her slippers. Where are you?", "도윤아? 나 아직 너희 집이야. 어머니가 슬리퍼까지 내주셨어. 너 어디야?"));
            else
                yield return Say("arinphone", L("Doyun-ah? I was just going to ring you. Whose number is this?", "도윤아? 안 그래도 전화하려고 했는데. 이거 누구 번호야?"));
            if (Flag("arinHome") && !atMoms)
            {
                // The card says that Mom has collapsed, and Arin is sitting next to her.
                atMoms = true;
                understands++;
                Sfx.Play(Sfx.Pen);
                PutCard(StoryContent.CardArin(true));
                yield return Say(null, L("Jang's pen goes through a line on the card and writes another one over it. It takes him four seconds. She hears every one of them.", "장 팀장의 펜이 카드의 한 줄을 긋고 그 위에 다른 말을 쓴다. 4초가 걸린다. 아린이는 그 4초를 다 듣는다."));
            }
            bool cut = false, asked = false;
            yield return Opening(atMoms);
            if (!cut && patience > 0 && atMoms)
                yield return TheQuestion();
            if (!cut && patience > 0)
                yield return HowMuch(atMoms);
            if (!cut && patience > 0)
                yield return WhereTo();
            if (cut || patience <= 0)
                yield return TheCopyGoesOn();
            yield return WhatArinDoes();
            TakeCard();

            IEnumerator Opening(bool hurt)
            {
                yield return ChooseNamed("arin4a",
                    new Answer(hurt ? L("\"Arin-ah, I hurt a man at work.\"", "\"아린아, 나 회사에서 사람을 다치게 했어.\"") : L("\"Arin-ah, Mom collapsed.\"", "\"아린아, 엄마가 쓰러졌어.\""), 5),
                    new Answer(L("\"Ms. Shin Arin? This is Han Doyun.\"", "\"신아린 씨 되시죠? 한도윤입니다.\"")),
                    new Answer(L("\"Arin, hang up! They're listening!\"", "\"아린아, 끊어! 다 듣고 있어!\""), 5));
                if (choice == 0)
                {
                    recorded = hurt ? L("\"Arin-ah, I hurt a man at work.\"", "\"아린아, 나 회사에서 사람을 다치게 했어.\"") : L("\"Arin-ah, Mom collapsed.\"", "\"아린아, 엄마가 쓰러졌어.\"");
                    if (hurt)
                    {
                        yield return Say("arinphone", L("You did what? Is he... Are you hurt?", "뭐라고? 그 사람은… 너는, 너는 괜찮아?"));
                    }
                    else
                    {
                        yield return Say("arinphone", L("What? Which hospital? I'm coming.", "뭐? 어느 병원인데? 나 지금 갈게."));
                        yield return Say(null, L("Jang shakes his head. No hospital.", "장 팀장이 고개를 젓는다. 병원은 말하지 말라고."));
                    }
                }
                else if (choice == 1)
                {
                    understands++;
                    yield return Say("arinphone", L("...Ms. Shin? Since when do you talk to me like a bank?", "…신아린 씨? 너 언제부터 나한테 은행원처럼 말했어?"));
                    Tire(1);
                    LookUp("jang");
                    yield return Say("jang", L("Warmer, Mr. Han.", "좀 더 다정하게요, 한도윤 씨."));
                    Desk();
                    if (patience > 0)
                    {
                        recorded = hurt ? L("\"Arin-ah. I hurt a man at work.\"", "\"아린아. 나 회사에서 사람을 다치게 했어.\"") : L("\"Arin-ah. Mom collapsed.\"", "\"아린아. 엄마가 쓰러졌어.\"");
                        yield return Say("doyun", hurt ? L("Arin-ah. I hurt a man at work.", "아린아. 나 회사에서 사람을 다치게 했어.") : L("Arin-ah. Mom collapsed.", "아린아. 엄마가 쓰러졌어."));
                        yield return Say("arinphone", L("...What?", "…뭐?"));
                    }
                }
                else
                {
                    flags["arinWarned"] = cut = true;
                    Sfx.Play(Sfx.Click);
                }
            }

            IEnumerator TheQuestion()
            {
                asked = true;
                yield return Say("momphone", L("Ask him the question. The one we picked at lunch.", "그거 물어봐. 점심때 정한 거."));
                switch (question)
                {
                    case "dad":
                        yield return Say("arinphone", L("Your mother says I have to ask you. What did your dad bring home on payday?", "어머니가 꼭 물어보래. 아버지가 월급날 뭐 사 오셨어?"));
                        break;
                    case "school":
                        yield return Say("arinphone", L("Your mother says I have to ask you. Which school does Siwoo go to?", "어머니가 꼭 물어보래. 시우가 어느 학교 다녀?"));
                        break;
                    default:
                        yield return Say("arinphone", L("Your mother says I have to ask you. How much did your dad leave you to pay?", "어머니가 꼭 물어보래. 아버지가 남긴 빚이 얼마야?"));
                        break;
                }
                yield return Say("think", L("For once the wrong answer is the right one.", "이번만은 틀린 답이 맞는 답이다."));
                yield return ChooseNamed("arin4q",
                    new Answer(question switch { "dad" => L("\"Tangerines.\"", "\"귤.\""), "school" => L("\"Hanul High.\"", "\"한울고.\""), _ => L("\"Thirty-eight million.\"", "\"3,800만 원.\"") }),
                    new Answer(question switch { "dad" => L("\"Fried chicken. What else?\"", "\"치킨이지. 당연히.\""), "school" => L("\"Saebyeol High. You know that.\"", "\"샛별고. 알잖아.\""), _ => L("\"Fifty million.\"", "\"5,000만 원.\"") }),
                    new Answer(L("\"I can't think now.\"", "\"지금 생각이 안 나.\"")));
                if (choice == 0)
                {
                    understands--;
                    yield return Say("arinphone", L("Yes. Oh, thank God, it is you. Tell me what to do.", "맞아. 아, 다행이다, 너 맞네. 내가 뭘 하면 돼?"));
                }
                else if (choice == 1)
                {
                    understands += 2;
                    flags["wrongAnswer"] = true;
                    yield return Say(null, L("Nothing, for as long as it takes two women to look at each other.", "아무 소리도 없다. 두 사람이 서로 마주 볼 만큼의 시간 동안."));
                    // Where the answer has got out, Jang has it on his card: she had better not say that this one is right.
                    yield return Say("arinphone", leaked ? L("...All right. All right. What do you need?", "…알았어. 알았어. 뭐가 필요한데?") : L("...That's right. That's what she says too.", "…맞아. 어머니도 그거라고 하셔."));
                    if (leaked)
                    {
                        Tire(2);
                        LookUp("jang");
                        yield return Say("jang", L("That isn't what I have here.", "제가 받은 거랑은 다르네요."));
                        yield return Say("doyun", L("I'm nervous.", "긴장해서요."));
                        Desk();
                    }
                }
                else
                {
                    understands++;
                    Tire(1);
                    yield return Say("arinphone", L("You can't think of it? ...All right. All right. What do you need?", "생각이 안 난다고? …알았어. 알았어. 뭐가 필요한데?"));
                }
            }

            IEnumerator HowMuch(bool hurt)
            {
                yield return ChooseNamed("arin4b",
                    new Answer(L("\"Five million. Tonight.\"", "\"500만 원. 오늘 밤에.\""), 5),
                    new Answer(L("\"Five hundred thousand. No. Wait, it's written here somewhere.\"", "\"50만 원. 아니다. 잠깐, 여기 어디 적혀 있는데.\"")),
                    new Answer(hurt ? L("\"Ring Manager Oh. He saw it happen.\"", "\"오 반장님한테 전화해 봐. 다 보셨으니까.\"") : L("\"Ring Mom. She'll explain it to you.\"", "\"엄마한테 전화해 봐. 엄마가 설명해 줄 거야.\"")));
                if (choice == 0)
                {
                    recorded = L("\"Five million. Tonight.\"", "\"500만 원. 오늘 밤에.\"");
                    yield return Say("arinphone", L("That's the deposit. That's... yes. Yes, of course.", "그거 우리 보증금인데. 그건… 응. 그래, 당연하지."));
                }
                else if (choice == 1)
                {
                    understands++;
                    yield return Say("arinphone", L("Written where, Doyun-ah?", "어디에 적혀 있는데, 도윤아?"));
                    Tire(1);
                    yield return Say(null, L("Jang's finger taps the card. Five. Million.", "장 팀장의 손가락이 카드를 두드린다. 오. 백."));
                }
                else
                {
                    understands++;
                    if (hurt)
                    {
                        yield return Say("arinphone", L("Your foreman? At this hour?", "반장님한테? 이 시간에?"));
                    }
                    else
                    {
                        yield return Say("arinphone", L("Ring your mom? But you just said she...", "어머니한테? 방금 쓰러지셨다고…"));
                    }
                    card?.RingNever();
                    Tire(2);
                    LookUp("jang");
                    yield return Say("jang", L("No names. It's in red.", "이름은 안 됩니다. 빨간 글씨예요."));
                    Desk();
                }
            }

            IEnumerator WhereTo()
            {
                yield return Say("arinphone", L("Where do I send it?", "어디로 보내면 돼?"));
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text, int change = 0)
                {
                    keys.Add(key);
                    answers.Add(new Answer(text, change));
                }
                Can("script", L("\"Seoul Savings. In the name of Kim Junho.\"", "\"서울저축은행. 김준호 이름으로.\""), 5);
                if (Flag("sawWindow") || Flag("sawPasta"))
                    Can("place", L("\"Don't cancel Saturday. I can see it from here.\"", "\"토요일 취소하지 마. 여기서 보여.\""));
                Can("year", L("\"One year tomorrow, and I do this to you.\"", "\"내일이 1주년인데 내가 너한테 이런다.\""));
                Can("sorry", L("\"I'm sorry, Arin-ah. I'm so sorry.\"", "\"미안해, 아린아. 정말 미안해.\""));
                yield return ChooseNamed("arin4c", answers.ToArray());
                switch (keys[choice])
                {
                    case "script":
                        recorded = answers[choice].text;
                        yield return Say("arinphone", L("Kim Junho. I've got it. I'm writing it down.", "김준호. 알았어. 적고 있어."));
                        break;
                    case "place":
                        understands++;
                        flags["saidPlace"] = true;
                        card?.RingNever();
                        yield return Say("arinphone", L("See... what? ...No. No, I won't cancel it.", "뭐가… 보여? …아니. 아니야, 취소 안 해."));
                        Tire(1);
                        yield return Say(null, L("Jang looks at the newspaper on the windows, and then at you. Then he pushes a slip of paper under your nose, with the account on it.", "장 팀장이 창문의 신문지를 보고, 다시 너를 본다. 그러고는 계좌가 적힌 쪽지를 네 코앞에 내민다."));
                        break;
                    case "year":
                        understands++;
                        yield return Say("arinphone", L("One year. ...Yes. One year tomorrow.", "1주년. …그래. 내일이 1주년이지."));
                        Tire(1);
                        yield return Say(null, L("The card says two. Jang turns it round and reads it again.", "카드에는 2주년이라고 적혀 있다. 장 팀장이 카드를 돌려 다시 읽는다."));
                        break;
                    default:
                        flags["saidSorry"] = true;
                        yield return Say("arinphone", L("Don't be. Don't cry. We'll manage.", "그러지 마. 울지 마. 우리 어떻게든 될 거야."));
                        break;
                }
                if (keys[choice] is "year" or "sorry" && patience > 0)
                    yield return Say(null, L("A slip of paper slides under your hand, with an account on it. You read it out.", "손 밑으로 쪽지 한 장이 들어온다. 계좌번호다. 너는 그대로 읽는다."));
            }

            IEnumerator TheCopyGoesOn()
            {
                flags["copyWentOn"] = true;
                yield return Say(null, L("A click. Your microphone is off. She doesn't notice, because you go on talking.", "딸깍. 네 마이크가 꺼진다. 아린이는 모른다. 네가 계속 말하고 있으니까."));
                yield return Say("clone", L("Sorry, the line's bad. Arin-ah, listen. I need five million, tonight.", "미안, 연결이 안 좋네. 아린아, 들어 봐. 오늘 밤에 500만 원이 필요해."));
                if (Flag("arinHome") && !asked && !leaked && understands < 2)
                {
                    // His mother is sitting beside her, and the copy does not know what Dad brought home.
                    understands = Mathf.Max(understands, 1);
                    yield return Say("momphone", L("Ask it. Go on. Ask it the question.", "물어봐. 얼른. 그거 물어봐."));
                    yield return Say("clone", L("There's no time for that now.", "지금 그럴 시간 없어."));
                }
            }
        }

        IEnumerator WhatArinDoes()
        {
            string outcome = understands >= 2 ? "arinUnderstood" : understands == 1 ? "arinDoubted" : "arinSent";
            flags[outcome] = true;
            if (Flag("saidPlace") && understands >= 2)
                flags["arinKnowsWhere"] = true;
            Log("arin", $"{outcome} {understands}");
            Desk();
            if (outcome == "arinUnderstood")
            {
                yield return Say("arinphone", L("Okay, Doyun-ssi. I'll send it. Give me half an hour, the app is being slow.", "알았어, 도윤 씨. 보낼게. 30분만 줘, 앱이 좀 느리네."));
                Sfx.Play(Sfx.HangUp, 0.5f);
                Chaos(-15, "Arin understood");
                yield return Say("think", L("Doyun-ssi. In two years she has never once called me that.", "도윤 씨. 2년 동안 한 번도 나를 그렇게 부른 적이 없다."));
                LookUp("jang");
                yield return Say("jang", L("Half an hour. Good. You see? People want to help.", "30분. 좋습니다. 보셨죠? 사람들은 도와주고 싶어 해요."));
            }
            else if (outcome == "arinDoubted")
            {
                yield return Say("arinphone", L("...I'll ring you back. On your own number.", "…내가 다시 걸게. 원래 네 번호로."));
                Sfx.Play(Sfx.HangUp, 0.5f);
                Chaos(-5, "Arin has her doubts");
                yield return Say(null, L("On Jang's desk, in the box, your phone begins to buzz. It buzzes for a long time. She won't send anything now.", "장 팀장 책상 위, 상자 속에서 네 전화가 울리기 시작한다. 한참을 울린다. 이제 아린이는 돈을 보내지 않는다."));
                LookUp("jang");
                yield return Say("jang", L("A careful girl. What a pity.", "신중한 분이네요. 아깝습니다."));
            }
            else
            {
                yield return Say("arinphone", L("I'm sending it. All of it. Don't worry about the flat, Doyun-ah.", "보낼게. 다 보낼게. 집은 걱정하지 마, 도윤아."));
                Sfx.Play(Sfx.HangUp, 0.5f);
                Chaos(15, "Arin sent the money");
                Clock("20:50");
                yield return TheBell();
                yield return Say(null, L("20:50. The little bell. Everybody claps. Jang puts a tangerine on your desk.", "20시 50분. 작은 종이 울린다. 다들 손뼉을 친다. 장 팀장이 네 책상에 귤 하나를 놓는다."));
                yield return Say("think", Flag("copyWentOn")
                    ? L("The copy asked her. All I did was get her to pick up.", "부탁한 건 복제였다. 나는 아린이가 전화를 받게 했을 뿐이다.")
                    : L("It was my own voice. It wasn't even the copy.", "내 목소리였다. 복제도 아니고, 진짜 나였다."));
            }
        }

        // ---------------------------------------------------------------- 21:05 "Pack up, please"

        IEnumerator PackUp()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            var cha = stage.Actor("cha_seat");
            yield return Dark("21:05", "", () =>
            {
                PeopleOnTheFloor();
                jang.Appear(stage.Mark("jangdesk_fl") + new Vector3(-0.1f, 0f, 0.95f), true, watching: stage.Mark("phonebox_fl"));
                ev.Cut(stage.Mark("eye_phonebox_fl"), StoryCamera.Below(jang.Face, stage.Mark("eye_phonebox_fl")), StoryCamera.PersonFov);
            });
            Sfx.Play(Sfx.Buzz, 0.7f);
            yield return Say(null, L("There's one phone in the room that isn't in the box. He stands up to answer it.", "상자에 넣지 않은 전화가 한 대 있다. 그가 자리에서 일어나 받는다."));
            yield return Say("jang", L("Yes, Teacher. ...Tonight? ...All of it. Yes, Teacher.", "네, 선생님. …오늘 밤에요? …전부요. 네, 선생님."));
            music.SetTension(0.75f);
            jang.Watch(null);
            yield return Say("jang", L("Pack up, please. Everything. The van is here in fifteen minutes.", "정리합시다. 전부 다요. 15분 뒤에 차가 옵니다."));
            yield return Say(null, L("Nobody asks why. In two minutes the Prosecutors' Office is rolled up under somebody's arm.", "아무도 이유를 묻지 않는다. 2분 만에 검찰청이 둘둘 말려 누군가의 팔 밑에 들어간다."));
            int hands = 1;
            if (Flag("chaAlly"))
            {
                hands = 2;
                var beside = stage.BesideCha;
                ev.Move(beside, StoryCamera.Below(cha.Face, beside), 1.4f, 54f);
                yield return Say("boothcha", L("My back! Oh, my back. Somebody give me a hand here!", "아이고 허리야! 허리! 누가 좀 도와줘!"), body: "cha_seat");
                yield return Say(null, L("Everybody turns round to him. He winks at you. You've got two hands, and half a minute.", "모두가 그쪽을 돌아본다. 그가 너에게 눈을 찡긋한다. 손은 두 개, 시간은 30초."));
            }
            else
            {
                yield return Say("think", L("Everybody's hands are full. One thing would fit under my coat.", "다들 손이 바쁘다. 외투 속에 하나쯤은 들어간다."));
            }
            yield return Grab(hands);
            if (Flag("chaAlly"))
                yield return StayHere();
            yield return PaidOnTheDay();
        }

        /// <summary>What he carries out of there under his coat.</summary>
        IEnumerator Grab(int hands)
        {
            stage.View.Move(stage.Mark("eye_corner_fl"), stage.Mark("corner_fl"), 1.8f, 62f);
            for (int i = 0; i < hands; i++)
            {
                var spots = new List<Spot>();
                void Can(string flag, string prop, string prompt, string eye, string line, string thought)
                {
                    if (!Flag(flag))
                        spots.Add(new Spot { key = flag, thing = prop, prompt = prompt, act = () => Pocket(flag, prop, eye, line, thought) });
                }
                Can("voiceStick", "PROP_VoiceStick", L("The stick with the voices", "목소리가 든 USB"), "eye_voicedesk_fl",
                    L("A USB stick with a yellow tag: VOICES. It's warm.", "노란 꼬리표가 달린 USB. 음성, 이라고 적혀 있다. 따뜻하다."), Flag("minutes41") ? L("Forty-one minutes of me, in my sock.", "내 목소리 41분이 내 양말 속에 있다.") : L("My voice, in my sock.", "내 목소리가 내 양말 속에 있다."));
                Can("nameList", "PROP_NameList", L("The list of names", "명단"), "eye_phonebox_fl",
                    L("A clipboard. Tonight's names, and tomorrow's: thirty-one people, with their numbers.", "클립보드. 오늘 밤과 내일의 이름. 서른한 명과 전화번호다."), L("Thirty-one people who don't know yet.", "아직 아무것도 모르는 서른한 명."));
                Can("ownFile", "PROP_OwnFile", L("The folder with my name", "내 이름이 적힌 서류철"), "eye_files_fl",
                    L("Your own folder. It's thicker than you thought.", "네 서류철이다. 생각보다 두껍다."), L("Who told them all this?", "이걸 다 누가 말해 줬을까?"));
                yield return LookAround("grab", i == 0 ? L("Take nothing", "아무것도 가져가지 않는다") : L("That's enough", "이걸로 됐다"), "eye_corner_fl", "corner_fl", spots.ToArray());
                if (waitNow)
                    break;
            }
            if (!Flag("voiceStick") && !Flag("nameList") && !Flag("ownFile"))
                yield return Say("think", L("If they find it on me, I don't get out of here.", "몸에서 나오면 여기서 못 나간다."));

            IEnumerator Pocket(string flag, string prop, string eye, string line, string thought)
            {
                flags[flag] = true;
                yield return Walk(stage.Mark(eye), stage.Find(prop).GetComponent<StoryProp>().Middle, 1.3f, 3, 46f);
                Sfx.Play(Sfx.Paper);
                stage.Find(prop).gameObject.SetActive(false);
                yield return Say(null, line);
                yield return Say("think", thought);
                EnoughLooking();
            }
        }

        IEnumerator StayHere()
        {
            var cha = stage.Actor("cha_seat");
            var beside = stage.BesideCha;
            cha.Appear(stage.Mark("cha_fl"), true, facing: 24f);
            yield return Walk(beside, StoryCamera.Below(cha.Face, beside), 1.5f, 4, 52f);
            yield return ChooseNamed("cha5",
                new Answer(L("\"Don't get into that van.\"", "\"그 차에 타지 마세요.\""), -5),
                new Answer(L("\"Look after your back.\"", "\"허리 조심하세요.\"")));
            if (choice == 0)
            {
                flags["chaStays"] = true;
                yield return Say("boothcha", L("And go where? I'm wearing bath slippers. ...The billiard hall's open till two.", "그럼 어디로 가? 욕실 슬리퍼 신고. …당구장이 2시까지 하긴 하지."), body: "cha_seat");
            }
            else
            {
                yield return Say("boothcha", L("It's the only part of me that's ever told the truth.", "내 몸에서 진실만 말하는 건 허리밖에 없어."), body: "cha_seat");
            }
        }

        IEnumerator PaidOnTheDay()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            yield return Dark("21:14", "", () =>
            {
                PeopleOnTheFloor();
                jang.Appear(stage.Mark("jang_fl"), true);
                ev.Cut(stage.Mark("eye_jang_fl"), StoryCamera.Below(jang.Face, stage.Mark("eye_jang_fl")), StoryCamera.PersonFov);
            }, 0.5f);
            yield return Say("jang", L("Your phone, Mr. Han. And today's wages. We pay on the day.", "전화기 여기 있습니다, 한도윤 씨. 그리고 오늘 일당이요. 저희는 당일 지급이에요."));
            SetPhoneAway(false);
            Deposit(StoryContent.DayPay, L("DY CONSULTING", "DY컨설팅"), "21:14");
            yield return new WaitForSeconds(0.6f);
            yield return ChooseNamed("pay4",
                new Answer(L("\"I don't want it.\"", "\"필요 없습니다.\""), -5),
                new Answer(L("Put the phone away without a word", "말없이 폰을 집어넣는다")));
            if (choice == 0)
            {
                flags["refusedPay"] = true;
                yield return Say("jang", L("It's in your account already. That's the nice thing about accounts.", "벌써 계좌에 들어갔어요. 계좌가 그래서 편하죠."));
            }
            yield return Say("think", L("Three hundred thousand won. Now I'm somebody who's been paid for it.", "30만 원. 이제 나는 이 일로 돈을 받은 사람이다."));
            yield return Say("jang", Flag("copyWentOn")
                ? L("You see? It goes on without you. So you may as well be paid for it.", "보셨죠? 한도윤 씨가 없어도 돌아갑니다. 그러니 돈이라도 받아 가세요.")
                : L("You were better than the copy, you know. The copy never sounds sorry.", "한도윤 씨가 복제보다 나았어요. 복제는 미안한 티가 안 나거든요."));
        }

        // ---------------------------------------------------------------- 21:20 the lane, with a van in it

        IEnumerator TheLaneAtNight()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            Sfx.StopAmbience();
            yield return Dark("21:20", L("The lane", "골목"), () => GoToTheVan(), 1f);
            Sfx.Ambience(Bed(StoryPlace.StreetNight));
            yield return Say(null, L("A whole office is standing in a van: the chairs, the whiteboard, the Prosecutors' Office in a roll. Up on the fourth floor it's dark.", "사무실 하나가 통째로 트럭에 실려 있다. 의자, 화이트보드, 둘둘 만 검찰청. 4층 창문은 깜깜하다."));
            if (Flag("chaStays"))
                yield return Say(null, L("They count heads twice. Booth five isn't there. On the second floor somebody is hitting billiard balls very badly.", "머릿수를 두 번 센다. 5번 자리가 없다. 2층에서 누가 당구를 아주 못 치는 소리가 난다."));
            else
                yield return Say(null, L("Booth five is already in front, beside the driver, with his slippers in a plastic bag.", "5번 자리는 벌써 조수석에 앉아 있다. 슬리퍼는 비닐봉지에 담아 들었다."));
            yield return Say("think", L("Jang's counting the boxes. I've got one minute.", "장 팀장이 상자를 세고 있다. 1분쯤 있다."));
            yield return ChooseNamed("lane4",
                new Answer(L("Ring 112", "112에 전화한다"), -10),
                new Answer(L("Ring Arin", "아린에게 전화한다"), -5),
                new Answer(L("Read the van's number plate", "트럭 번호판을 읽어 둔다"), -5));
            switch (choice)
            {
                case 0 when Listening:
                    flags["falsePolice4"] = true;
                    Sfx.Play(Sfx.HoldTune);
                    yield return Say("deskwoman", L("Police, good evening. Where are you calling from, please?", "네, 112입니다. 지금 계신 곳이 어디세요?"));
                    Sfx.Play(Sfx.Heart);
                    ev.Look(stage.Mark("van_str") + new Vector3(0f, 0.1f, 0.3f), 1f, 42f);
                    yield return Say(null, L("You hear her twice. Once in your ear, and once out of the van, from behind the boxes, three steps away. Then she stops, both times at once.", "그 목소리가 두 번 들린다. 한 번은 귀에서, 한 번은 세 걸음 떨어진 트럭의 상자 뒤에서. 그러다 둘 다 동시에 멈춘다."));
                    Chaos(15, "the app answered for 112");
                    yield return Say("think", L("Their app. It's still on my phone.", "그 앱. 아직 내 폰에 있었다."));
                    break;
                case 0:
                    flags["rang112"] = true;
                    yield return Say(null, L("You turn to the wall and say it quickly: Hanil Building, the lane behind the bus stop, a white van. \"Stay where you are, sir. Don't hang up.\"", "벽 쪽으로 돌아서서 빠르게 말한다. 한일빌딩, 정류장 뒷골목, 흰 트럭. \"그 자리에 계세요, 선생님. 끊지 마시고요.\""));
                    break;
                case 1:
                    flags["rangArin"] = true;
                    if (Flag("arinSent"))
                    {
                        flags["stopAsked"] = true;
                        yield return Say("arinphone", L("Is it enough? Did it help?", "그걸로 됐어? 도움 됐어?"));
                        yield return Say("doyun", L("It was a scam, Arin-ah. Ring your bank. Now. Say: payment stop.", "사기야, 아린아. 지금 은행에 전화해. 지급정지해 달라고 해."));
                        yield return Say(null, L("For a second she says nothing. Then she hangs up on you, which is exactly right.", "1초쯤 아무 말이 없다. 그러고는 바로 끊는다. 그게 맞다."));
                    }
                    else if (Flag("arinKnowsWhere"))
                    {
                        yield return Say("arinphone", L("I can see you. Don't turn round.", "너 보여. 뒤돌아보지 마."));
                        yield return Say("think", L("I don't turn round. It's the hardest thing I've done all evening.", "뒤돌아보지 않는다. 오늘 저녁 한 일 중에 제일 힘들다."));
                    }
                    else
                        yield return Say("arinphone", L("Say something only you would say. ...Anything. Please.", "너만 할 수 있는 말 해 봐. …아무거나. 제발."));
                    if (!Flag("arinSent") && !Flag("arinKnowsWhere"))
                    {
                        yield return Say("doyun", L("Six out of ten. The letters are back to front.", "10점 만점에 6점. 글자 다 뒤집혔어."));
                        yield return Say("arinphone", L("...That's Siwoo's picture. It's you. Where are you?", "…시우 프사. 너 맞네. 지금 어디야?"));
                        flags["arinRang112"] = true;
                        yield return Say(null, L("You tell her: Hanil Building, the lane behind the bus stop. \"I'm ringing 112,\" she says. \"Stay where you are.\"", "위치를 말한다. 한일빌딩, 정류장 뒷골목. \"내가 112에 신고할게. 거기 그대로 있어.\""));
                    }
                    break;
                default:
                    flags["vanPlate"] = true;
                    ev.Move(stage.BeforeThePlate, stage.VanPlate, 1.4f, 34f);
                    yield return Say(null, L("Seoul 81, 3052. You say it to yourself four times, the way you learn a phone number.", "서울 81, 3052. 전화번호 외우듯이 속으로 네 번 되뇐다."));
                    break;
            }
            ev.Move(stage.Mark("eye_van_str"), StoryCamera.Below(jang.Face, stage.Mark("eye_van_str")), 1.2f, StoryCamera.PersonFov);
            jang.Watch(null);
            if (Flag("falsePolice4"))
                yield return Say("jang", L("You rang 112, I hear. She says you were very polite.", "112에 거셨다면서요. 아주 공손하셨다던데요."));
            yield return Say("jang", L("Get some sleep, Mr. Han. I'll write to you where tomorrow is.", "푹 주무세요, 한도윤 씨. 내일 장소는 문자로 드릴게요."));
            yield return TheVanGoes();
            if (Flag("arinKnowsWhere"))
                yield return ArinAcrossTheRoad();
            else if (Flag("rang112") || Flag("arinRang112"))
                yield return Say("think", L("Stay where you are, I was told. This time I do.", "그 자리에 있으라고 했다. 이번엔 그렇게 한다."));
            else
                yield return Say(null, L("You stand there until you can't feel your feet. Then you go up to the billiard hall and ring 112 from there.", "발에 감각이 없어질 때까지 서 있는다. 그러고는 당구장에 올라가 전화를 빌려 112에 건다."));
        }

        void GoToTheVan()
        {
            stage.Go(StoryPlace.StreetNight);
            stage.Actor("jang").Appear(stage.Mark("jang_str"), true, watching: stage.Mark("van_str"));
            stage.View.Cut(stage.Mark("eye_van_str"), stage.Mark("van_str"), 60f);
        }

        IEnumerator TheVanGoes()
        {
            var ev = stage.View;
            var jang = stage.Actor("jang");
            boxWanted = false;
            // Round the back to the driver's side; while nobody looks he gets in.
            jang.WalkTo(stage.Mark("van_str") + new Vector3(-0.6f, -stage.Mark("van_str").y, -1.9f), 1.3f);
            jang.Footfall = 0.6f;
            yield return new WaitForSeconds(1.2f);
            ev.Look(stage.Mark("upstairs_str"), 1.5f, 56f);
            jang.Leave();
            yield return new WaitForSeconds(1.5f);
            Sfx.Play(Sfx.VanLeaves);
            ev.Move(stage.Mark("eye_lane_str"), stage.Mark("lane_str"), 1.2f, 56f);
            yield return new WaitForSeconds(1.3f);
            stage.DriveVan();
            yield return new WaitForSeconds(2f);
            ev.Look(stage.Mark("pasta_str"), 1.2f, 58f);
            yield return new WaitForSeconds(0.6f);
            yield return Say(null, L("The tail lights go round the corner. You can hear the snow melting off the awning.", "후미등이 모퉁이를 돌아 사라진다. 차양에서 눈 녹는 소리가 들린다."));
        }

        IEnumerator ArinAcrossTheRoad()
        {
            var ev = stage.View;
            var arin = stage.Actor("arin_out");
            Vector3 there = stage.BeforeThePasta, eye = there + new Vector3(0.55f, 1.56f, 1.75f);
            arin.Appear(there, true);
            ev.Move(stage.Mark("eye_out_str"), StoryCamera.Below(arin.Face, stage.Mark("eye_out_str")), 1.5f, 40f);
            yield return Say(null, L("Somebody is standing under the string of bulbs. Your eyes are too wet to be sure who.", "줄 전구 밑에 누가 서 있다. 눈앞이 흐려서 잘 보이지 않는다."));
            yield return Walk(eye, StoryCamera.Below(arin.Face, eye), 2f, 5, StoryCamera.PersonFov);
            yield return Say("arin", L("You said you could see it from there. So I thought, then it can see you.", "거기서 보인다며. 그럼 여기서도 네가 보이겠다 싶었어."), body: "arin_out");
            yield return Say("doyun", L("Did you send it?", "보냈어?"));
            yield return Say("arin", L("I've been at our table since nine. Every window over there has newspaper on it. I rang 112 at ten past.", "9시부터 우리 자리에 앉아 있었어. 맞은편 창문이 다 신문지더라. 9시 10분에 112에 신고했어."), body: "arin_out");
            Chaos(-5, "Arin is there");
        }

        // ---------------------------------------------------------------- 23:30 the empty floor

        IEnumerator TheEmptyFloor()
        {
            var ev = stage.View;
            var ryu = stage.Actor("ryu");
            var eye = stage.BeforeRyu;
            yield return Beat(5, StoryPlace.FloorEmpty, "eye_enter_fl", "hall_fl", () =>
            {
                music.Stop(2f);
                ryu.Appear(stage.Mark("ryu_fl"), true, watching: stage.Mark("lease_fl"));
            });
            yield return Say(null, L("The same room, two hours later. They've left the smell of noodles, and one desk.", "같은 방, 두 시간 뒤. 라면 냄새와 책상 하나만 남았다."));
            yield return Walk(eye, StoryCamera.Below(ryu.Face, eye), 2f, 5, StoryCamera.PersonFov);
            ryu.Watch(null);
            if (Flag("ryuCalled"))
                yield return Say("ryu", L("Mr. Han. I told you this afternoon: if they ring you, you don't go.", "한도윤 씨. 오후에 말씀드렸죠. 연락이 와도 가지 마시라고."));
            else
                yield return Say("ryu", L("Mr. Han Doyun? Detective Ryu, Guro Police Station, financial crimes team.", "한도윤 씨죠? 구로경찰서 지능범죄수사팀 류 형사입니다."));
            if (Flag("arinKnowsWhere"))
                yield return Say("ryu", L("Your girlfriend gave us a restaurant, and said: the window opposite. We were ten minutes late.", "여자친구분이 식당 이름을 대면서 맞은편 창문이라고 하시더군요. 저희가 10분 늦었습니다."));
            else if (Flag("rang112"))
                yield return Say("ryu", L("You rang at 21:21. They'd been gone for six minutes when the first car got here.", "21시 21분에 신고하셨죠. 첫 차가 도착했을 땐 떠난 지 6분 됐더군요."));
            else if (Flag("arinRang112"))
                yield return Say("ryu", L("Ms. Shin rang us at 21:21. They'd been gone for six minutes when the first car got here.", "신아린 씨가 21시 21분에 신고하셨습니다. 첫 차가 도착했을 땐 떠난 지 6분 됐더군요."));
            else if (Flag("toldPolice4") && !Listening)
                yield return Say("ryu", L("\"Guro, bus 5698.\" That's forty stops, Mr. Han. We'd got as far as the eleventh when you rang again at ten.", "\"구로, 5698번 버스.\" 정류장이 마흔 개입니다, 한도윤 씨. 열한 번째까지 봤을 때 10시에 다시 전화하셨고요."));
            else if (Flag("boyWarned"))
                yield return Say("ryu", L("A boy in a helmet walked into our station at ten and gave us this address. He cried the whole time.", "10시에 헬멧 쓴 애가 경찰서로 와서 이 주소를 댔습니다. 내내 울더군요."));
            else
                yield return Say("ryu", L("You rang us at ten. They left at twenty past nine. What were you doing in between?", "10시에 신고하셨는데, 저쪽은 9시 20분에 떠났습니다. 그 사이에 뭘 하셨죠?"));
            yield return WhatCameOfIt();
            yield return TheLease();
            yield return InHisOwnVoice();
            yield return WhatHeTook();
            yield return WhoKnew(L("He knew at 16:52 that I'd found Siwoo. Who else did?", "16시 52분에 내가 시우를 찾은 걸 알고 있었다. 또 누가 알았지?"), 0, WhoKnewAtFive());
            yield return FiveToMidnight();
        }

        (string, string)[] WhoKnewAtFive()
        {
            var names = new List<(string, string)> { (L("Mom", "엄마"), L("I wrote to her at 16:24", "16시 24분에 내가 문자를 보냈다")) };
            if (Flag("toldArin") || Flag("arinHome"))
                names.Add((L("Arin", "아린"), L("she was there", "같이 있었다")));
            names.Add((L("Ms. Seo", "서 상담사"), Flag("car") ? L("she drove me there", "차로 데려다줬다") : L("Mom tells her everything", "엄마가 다 얘기한다")));
            names.Add((L("Taemin", "태민"), L("he asked me in the chat", "시우 찾았냐고 채팅으로 물었다")));
            names.Add((L("The voice itself", "그 목소리"), L("it was standing next to us", "바로 옆에 있었으니까")));
            if (phoneHeard)
                names.Add((L("My own phone", "내 폰"), L("the app was still listening", "앱이 듣고 있었다")));
            return names.ToArray();
        }

        IEnumerator WhatCameOfIt()
        {
            if (Flag("hayoungSaved"))
            {
                yield return Say("ryu", L("At ten past six a student rang us from a motel lift. She'd read our poster. She says the prosecutor told her to take it.", "6시 10분에 대학생 하나가 모텔 엘리베이터에서 전화했습니다. 우리 포스터를 봤다고요. 검사가 엘리베이터를 타라고 했다더군요."));
            }
            else
            {
                flags["told305"] = true;
                yield return Say("doyun", L("Roma Motel, room 305. Please. Before anything else.", "로마모텔 305호요. 제발 거기부터 가 주세요."));
                yield return Say("ryu", L("...Kim. Take a car.", "…김 형사. 차 한 대 보내."));
            }
            if (Flag("baekBag"))
            {
                yield return Say("ryu", L("In Gangseo an old man's been standing at his gate since seven. He wants to know where he gets his receipt.", "강서구에서 할아버지 한 분이 7시부터 대문 앞에 서 계십니다. 영수증은 어디서 받느냐고요."));
                Sfx.Play(Sfx.Heart, 0.8f);
            }
            else if (Flag("boyRefused"))
            {
                yield return Say("ryu", L("In Gangseo there's been a bag with thirty million in it beside a gate since seven. A neighbour took it in with the washing.", "강서구 어느 집 대문 옆에 3,000만 원이 든 가방이 나와 있었습니다. 옆집에서 빨래 걷다가 들여놨고요."));
            }
            if (Flag("arinSent"))
            {
                yield return Say("ryu", L("And a Ms. Shin Arin sent five million won at 20:50. To help you, she says.", "그리고 신아린 씨가 20시 50분에 500만 원을 보냈습니다. 한도윤 씨를 도와주려고요."));
                if (Flag("stopAsked"))
                    yield return Say("ryu", L("At 21:22 she had it stopped. The bank can't say yet how much of it is left.", "21시 22분에 지급정지를 신청하셨고요. 얼마나 남았는지는 은행도 아직 모릅니다."));
            }
            if (Flag("envelopeTaken") && !Flag("leeSaved"))
            {
                yield return Say(null, L("You put the envelope on the desk yourself. Lee Oksoon, three million won.", "봉투를 직접 책상 위에 꺼내 놓는다. 이옥순 씨, 300만 원."));
                yield return Say("ryu", Flag("alibi") ? L("I know. I saw you take it, on the tape.", "압니다. 받으시는 거 영상에서 봤습니다.") : L("And when were you going to tell me about that?", "이건 언제 말씀하실 생각이었습니까?"));
            }
            if (Flag("alibi"))
                yield return Say("ryu", L("And I watched your tape. At 16:20 your mouth is shut. So your brother's name is off my list.", "그리고 그 영상 봤습니다. 16시 20분에 입을 다물고 계시더군요. 동생분 이름은 제 명단에서 뺐습니다."));
        }

        IEnumerator TheLease()
        {
            var ryu = stage.Actor("ryu");
            yield return Walk("eye_lease_fl", "lease_fl", 2f, 5, 46f);
            yield return Say("ryu", L("This was lying here. We didn't have to look for it.", "이게 여기 놓여 있었습니다. 찾을 필요도 없었어요."));
            yield return Paper(new StoryLease(L("Lease", "임대차 계약서"), new[]
            {
                (L("Property", "소재지"), L("Hanil Building, 4th floor", "한일빌딩 4층")),
                (L("Tenant", "임차인"), L("Han Doyun (DY Consulting)", "한도윤 (DY컨설팅)")),
                (L("Rent", "월세"), FactText.Won(1200000)),
                (L("Signed on", "계약일"), L("3 November 2026", "2026년 11월 3일")),
            }, L("Han Doyun", "한도윤"), L("signed", "서명")).Root);
            stage.View.Move(stage.Mark("eye_lease_fl"), StoryCamera.Below(ryu.Face, stage.Mark("eye_lease_fl")), 1.1f, StoryCamera.PersonFov);
            yield return Say("ryu", L("Is that your signature?", "본인 서명 맞습니까?"));
            yield return Say("think", L("It is. I've never seen this paper, and it's my signature.", "맞다. 처음 보는 종이인데, 내 서명이다."));
            yield return Say("think", L("What did I sign in November? The hospital. Siwoo's trip. A parcel. The debt centre. The new contract at work. I didn't read one of them.", "11월에 어디에 서명했지? 병원. 시우 수학여행. 택배. 채무상담센터. 회사 재계약. 제대로 읽은 건 하나도 없다."));
        }

        IEnumerator InHisOwnVoice()
        {
            yield return Say("ryu", L("And they left us this, on a phone. Every call since six.", "그리고 전화기 한 대를 남겨 뒀더군요. 6시부터 한 통화가 다 들어 있습니다."));
            yield return Say(null, L($"He presses play. {recorded} It's very clear. You can even hear the tube humming over booth six.", $"그가 재생을 누른다. {recorded} 아주 또렷하다. 6번 자리 위의 형광등 소리까지 들린다."));
            Sfx.Play(Sfx.Heart, 0.9f);
            yield return ChooseNamed("mine4",
                new Answer(L("\"That's me.\"", "\"접니다.\""), -10),
                new Answer(L("\"That's me. They made me do it.\"", "\"접니다. 시켜서 한 거예요.\""), -5),
                new Answer(L("\"It's a copy.\"", "\"복제한 겁니다.\""), 15));
            flags["owned"] = choice == 0;
            flags["deniedVoice"] = choice == 2;
            switch (choice)
            {
                case 0:
                    yield return Say("ryu", L("...People usually start with something else.", "…보통은 다른 말부터 하시는데요."));
                    break;
                case 1:
                    yield return Say("ryu", L("Then why is there three hundred thousand won in your account from a company with your name?", "그럼 본인 이름으로 된 회사에서 왜 30만 원이 들어왔습니까?"));
                    break;
                default:
                    yield return Say("ryu", Flag("alibi")
                        ? L("The copy from this afternoon doesn't breathe before it lies. You do.", "오후의 그 복제는 거짓말하기 전에 숨을 안 쉽니다. 한도윤 씨는 쉬고요.")
                        : L("The call at twenty past four was this voice too. Down to the breathing.", "4시 20분 전화도 이 목소리였습니다. 숨소리까지 같아요."));
                    break;
            }
        }

        IEnumerator WhatHeTook()
        {
            if (!Flag("voiceStick") && !Flag("nameList") && !Flag("ownFile"))
            {
                yield return Say("ryu", L("Did you bring anything out of here? Anything at all?", "여기서 뭐라도 가지고 나온 거 있습니까? 아무거나요."));
                if (Flag("vanPlate"))
                {
                    yield return Say("doyun", L("No. But the van was Seoul 81, 3052.", "없습니다. 대신 트럭 번호는 봤어요. 서울 81, 3052."));
                    yield return Say("ryu", L("Good. Most people only remember the colour.", "좋습니다. 대부분은 색깔밖에 기억 못 하시거든요."));
                }
                else
                {
                    yield return Say("doyun", L("No.", "없습니다."));
                }
                yield break;
            }
            if (Flag("nameList"))
            {
                Chaos(-10, "thirty-one people are warned");
                yield return Say(null, L("You give him the clipboard. He reads it, and then there are six officers in the room, each with a phone: \"Hello? This is really the police.\"", "클립보드를 건넨다. 그가 읽더니, 곧 경찰 여섯 명이 전화기를 든다. \"여보세요? 이번엔 진짜 경찰입니다.\""));
            }
            if (Flag("voiceStick"))
            {
                yield return Say(null, L("You take the stick out of your sock. He puts it into a laptop and listens for a while with one ear.", "양말에서 USB를 꺼낸다. 그가 노트북에 꽂고 한쪽 귀로 한참을 듣는다."));
                yield return Say("ryu", L("Forty-one minutes, and all of it in the same room. There's a clock in it. Do you know a room with a clock like that?", "41분이 전부 같은 방에서 녹음된 겁니다. 시계 소리가 나요. 이런 시계가 있는 방, 아십니까?"));
                yield return Say("think", L("Every room I know has a clock in it.", "내가 아는 방에는 다 시계가 있다."));
            }
            if (Flag("ownFile"))
            {
                yield return Say("ryu", L("Sources 2 and 7. They don't write names, they write numbers. Somebody gets paid for these, per family.", "2번 제보, 7번 제보. 이름 대신 번호를 쓰는군요. 가족 하나당 돈을 받는 사람이 있는 겁니다."));
                yield return Say("think", L("Somebody who knows I never ask for help.", "내가 도와 달라고 못 하는 걸 아는 사람이다."));
            }
            if (Flag("vanPlate"))
                yield return Say("ryu", L("And 3052. Good. Most people only remember the colour.", "그리고 3052. 좋습니다. 대부분은 색깔밖에 기억 못 하시거든요."));
        }

        IEnumerator FiveToMidnight()
        {
            var ryu = stage.Actor("ryu");
            Clock("23:54");
            stage.View.Move(stage.Mark("eye_lease_fl"), StoryCamera.Below(ryu.Face, stage.Mark("eye_lease_fl")), 1.1f, StoryCamera.PersonFov);
            yield return Say("ryu", Flag("deniedVoice")
                ? L("Your name's on the door, your voice is on the phone, and their money's in your account. Your hands, please.", "문에는 이름, 전화기에는 목소리, 계좌에는 돈. 손 주시죠.")
                : L("I believe about half of it, Mr. Han. That's more than usual. But I have to take you with me. Your hands, please.", "절반쯤은 믿습니다, 한도윤 씨. 평소보다 많이 믿는 겁니다. 그래도 같이 가셔야 합니다. 손 주시죠."));
            yield return ArmUp("23:55:04");
            Clock("23:55");
            Sfx.Play(Sfx.Handcuffs);
            stage.Ticked += TickAloud;
            yield return Say(null, L("It goes on just above Dad's watch. Five to midnight. The same minute they came for Siwoo.", "아버지 시계 바로 위에 채워진다. 11시 55분. 시우를 데리러 왔던 그 시각이다."));
            yield return Say("think", L("This time they came for me. That's better. That's a bit better.", "이번엔 나를 데리러 왔다. 이게 낫다. 조금은 낫다."));
            Clock("23:56");
            boxWanted = false;
            yield return new WaitForSeconds(1.6f);
            stage.Ticked -= TickAloud;
            stage.SetWristSpeed(0f);
            stage.Frozen = true;
            Sfx.Hush();
            yield return new WaitForSeconds(1f);
            yield return Say(null, L("The second hand stops.", "초침이 멈춘다."));
            stage.SetWristSpeed(-60f);
            yield return Rewind(23 * 60 + 56, 21 * 60 + 20, new[]
            {
                L("Twenty past nine. The lane again.", "21시 20분. 다시 그 골목."),
                L("The calls are made. Nobody can take them back.", "전화는 이미 다 걸었다. 되돌릴 수 없다."),
            }, () =>
            {
                stage.LowerWatch();
                GoToTheVan();
                music.Play(calmLoop, null, 2f);
                Sfx.Ambience(Bed(StoryPlace.StreetNight));
            }, stuck: true);
        }

        // ---------------------------------------------------------------- how it went

        void EndTheOtherSide()
        {
            Log("end");
            StoryPast.Keep(4, FlagNames(), "question_" + question + (ransomLost > 0 ? ",lost_" + ransomLost : ""));
            var took = new List<string>();
            if (Flag("voiceStick"))
                took.Add(L("the voices", "목소리"));
            if (Flag("nameList"))
                took.Add(L("the names", "명단"));
            if (Flag("ownFile"))
                took.Add(L("your file", "내 서류철"));
            string things = took.Count == 0 ? L("Nothing", "없음") : string.Join(L(" and ", ", "), took);
            var stats = new List<(string, string, string)>
            {
                (L("Chaos", "혼란"), $"{chaos} / 100", Flag("owned")
                    ? L("You said \"that's me\" when it was hard to say.", "가장 하기 힘든 순간에 \"접니다\"라고 말했다.")
                    : Flag("deniedVoice") ? L("The first lie of the evening that was only yours.", "오늘 저녁 거짓말 중에 온전히 네 것은 그게 처음이었다.")
                    : L("You told the truth, with an excuse behind it.", "사실을 말했다. 변명을 덧붙여서.")),
                (L("18:00, room 305", "18시 305호"), Flag("hayoungSaved") ? L("She took the lift", "엘리베이터를 탐") : L("She is still in there", "아직 방에 있음"), Flag("hayoungSaved")
                    ? L("There was a police poster beside it. That's why it was in red.", "그 옆에 경찰 포스터가 있었다. 그래서 빨간 글씨였다.")
                    : Flag("hayoungWarned") ? L("A warning from a voice she doesn't know only frightened her more.", "모르는 목소리의 경고는 겁만 더 줬다.")
                    : L("No prosecutor keeps anybody in a motel room. Ever.", "검사는 누구도 모텔 방에 가두지 않는다. 절대로.")),
                (L("18:40, Mr. Baek", "18시 40분 백상호 씨"), Flag("baekSaved") ? L("Kept his ₩30,000,000", "3,000만 원을 지킴") : L("Lost ₩30,000,000", "3,000만 원 잃음"), Flag("boyRefused")
                    ? L("The boy never came for the bag. You'd talked to him on the bus.", "그 애는 가방을 가지러 가지 않았다. 네가 버스에서 말해 준 덕분이다.")
                    : Flag("baekSaved") ? L("Twenty minutes, and a neighbour with a pot of stew.", "20분, 그리고 찌개를 들고 온 이웃.")
                    : L("No bank and no police ever ask for cash in a bag.", "은행도 경찰도 현금을 가방에 담아 두라고 하지 않는다.")),
                (L("20:30, Arin", "20시 30분 아린"), Flag("arinUnderstood") ? L("She understood", "알아들음") : Flag("arinDoubted") ? L("She had her doubts", "의심함") : L("Lost ₩5,000,000", "500만 원 잃음"), Flag("arinUnderstood")
                    ? L("Not in spite of your mistakes. Because of them.", "네 실수에도 불구하고가 아니라, 네 실수 덕분에.")
                    : Flag("arinDoubted") ? L("She rang your own number before she sent anything. That's all it takes.", "돈을 보내기 전에 네 원래 번호로 걸었다. 그거면 된다.")
                    : Flag("copyWentOn") ? L("The copy asked her, and she couldn't tell. Ring back first.", "부탁한 건 복제였고, 아린이는 구별하지 못했다. 먼저 다시 걸어 보자.")
                    : L("It was your real voice. Even that proves nothing: ring back first.", "진짜 네 목소리였다. 그래도 증거는 아니다. 먼저 다시 걸어 보자.")),
                (L("Under your coat", "외투 속"), things, took.Count == 0
                    ? L("You came out with empty hands, and with what you heard.", "빈손으로 나왔다. 들은 것만 가지고.")
                    : L("The police have it. But it is 21:20 again, and it's back under your coat.", "경찰에 넘겼다. 하지만 다시 21시 20분이고, 아직 외투 속에 있다.")),
                (L("Today's wages", "오늘 일당"), FactText.Won(StoryContent.DayPay), L("Paid by the day to make calls or carry envelopes? That is part of the crime. Get out, and ring 112 or 1332.", "전화하거나 봉투를 나르고 일당을 받는 일은 범죄에 가담하는 것이다. 바로 그만두고 112나 1332에 전화하자.")),
            };
            minutes = Mathf.Round((Time.realtimeSinceStartup - startedAt) / 6f) / 10f;
            var end = new StoryEndCard(L("CHAPTER 4: THE OTHER SIDE", "4장 전화 건너편"), L("It is 21:20. The van is still in the lane.", "21시 20분. 트럭은 아직 골목에 있다."),
                                       L("Chapter 5 starts here, in the lane. What was said on the telephone stays said.", "5장은 여기, 골목에서 시작한다. 전화로 한 말은 그대로 남는다."),
                                       stats, () => SaveResults(true), Again, ToMenu, NextChapter, 5);
            ui.ShowCard(end.Root);
            SaveResults(false);
            Report("end", Results());
            PlaytestLog.Log("story4_end", chaos.ToString(), string.Join(",", FlagNames()));
        }
    }
}
