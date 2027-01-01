using System.Collections;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Chapter 6, from twenty to twelve: the low chair, what she can be brought to say in it, the last call of the night,
    /// and what becomes of everybody. There are three ways out of that room.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>What she has said aloud that nobody can take back: 0 to 3.</summary>
        int admitted;
        /// <summary>She still smiles, but she has stopped talking.</summary>
        bool sheIsSilent;
        bool signed;
        /// <summary>When the police come in: later if it was only now that somebody rang them.</summary>
        string cameAt = "23:49";

        /// <summary>The eyes on her, from the low chair.</summary>
        void AtHer(float seconds = 0.9f)
        {
            var eye = stage.Mark("eye_ce");
            stage.View.Move(eye, StoryCamera.Below(stage.Actor("seo_chair").Face, eye), seconds, StoryCamera.PersonFov);
        }

        // ---------------------------------------------------------------- 23:40 the low chair

        IEnumerator TheLowChair()
        {
            if (known.Count == 0)
                known.Add(L("Talks when she is asked nicely.", "공손하게 물으면 말해 준다."));
            cardAtTheChair = known.ToArray();
            atTheChair = string.Join(",", FlagNames().Where(k => k != "question"));
            if (patienceFull == 0)
                patienceFull = patience = 5;
            chaosAtTheChair = chaos;
            patienceAtTheChair = patience;
            admitted = 0;
            sheIsSilent = signed = false;
            bar.SetBeats(StoryContent.Beats6(true));
            yield return Beat(3, StoryPlace.Centre, "eye_ce", "seo_ce", () =>
            {
                SetPhoneAway(true);
                stage.Actor("seo_chair").Appear(stage.Mark("seo_ce"), true, facing: 0f);
                if (Flag("taeminThere"))
                    stage.Actor("taemin_out").Appear(stage.Mark("taemin_ce"), true, watching: stage.Mark("table_ce"));
                stage.SetRecorder(false);
                var eye = stage.Mark("eye_ce");
                stage.View.Cut(eye, StoryCamera.Below(stage.Actor("seo_chair").Face, eye), StoryCamera.PersonFov);
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.35f);
            });
            yield return Say(null, L("The chair is so low that your knees come up. You have to look up at her. You'd never noticed that before.", "의자가 낮아서 무릎이 솟는다. 그 사람을 올려다보게 된다. 전에는 알아차리지 못했다."));
            stage.View.Look(stage.Mark("table_ce"), 0.8f, 46f);
            yield return new WaitForSeconds(0.5f);
            Sfx.Play(Sfx.Click, 0.8f);
            stage.SetRecorder(true);
            yield return Say(null, L("She presses the little recorder. A red light comes on. The other times she'd asked you first.", "그가 작은 녹음기를 누른다. 빨간 불이 들어온다. 전에는 먼저 물어보고 켰다."));
            yield return Say("think", L("It records both of us.", "저건 우리 둘 다 녹음한다."));
            PutCard(StoryContent.CardSeo(known), foot: L("She trusts you", "너를 믿는 정도"));
            AtHer();
            yield return Say("seo", L("There. Now nobody can disturb us.", "자. 이제 아무도 방해 못 해요."), body: "seo_chair");
            yield return AboutThePaper();
            if (!sheIsSilent)
                yield return AboutListening();
            if (!sheIsSilent)
                yield return AboutTheMinute();
            yield return SignOrNot();
            TakeCard();
            if (signed)
                yield return NobodyRings();
            else
                yield return TheReceipt();
            flags["admitted" + admitted] = true;
        }

        /// <summary>He has accused her: what is left of her trust, and whether it is the end of it.</summary>
        IEnumerator SheCloses(int by)
        {
            Tire(by);
            card?.RingNever();
            if (patience > 0)
                yield break;
            sheIsSilent = true;
            yield return Say(null, L("She smiles just as before. But she has put her hands in her lap, and she isn't telling you anything any more.", "그는 아까와 똑같이 웃는다. 하지만 두 손을 무릎에 얹었고, 이제 아무것도 말해 주지 않는다."));
        }

        /// <summary>One more sentence that was said in this room, and stays said.</summary>
        void SheSaidIt(string what)
        {
            admitted++;
            flags[what] = true;
            Sfx.Play(Sfx.Clue, 0.7f);
            Log("admitted", what);
        }

        // The first: how one gets a signature.
        IEnumerator AboutThePaper()
        {
            Clock("23:41");
            yield return Say("seo", L("Three signatures, and the thirty-eight million is gone. I've talked to them for you.", "서명 세 개면 3,800만 원은 없어져요. 제가 그쪽이랑 다 얘기해 놨어요."), body: "seo_chair");
            yield return ChooseNamed("paper6",
                new Answer(L("\"Teach me. How do you get everybody to sign?\"", "\"가르쳐 주세요. 어떻게 다들 서명하게 만들어요?\"")),
                new Answer(L("\"With them? You talk to them?\"", "\"그쪽이랑요? 연락을 하세요?\"")),
                new Answer(L("\"You put a lease under the last one.\"", "\"지난번 종이 밑에 임대차 계약서를 넣으셨죠.\""), 5));
            switch (choice)
            {
                case 0:
                    yield return Say(null, L("She tilts her head. Nobody has ever asked her that.", "그가 고개를 살짝 기울인다. 그런 걸 물어본 사람은 없었다."));
                    yield return Say("seo", L("I'm kind to them. Nobody reads while somebody is being kind. The sheet that matters goes underneath, and I say: press hard, please, it has to go through.", "친절하게 대해요. 누가 친절하면 사람들은 글자를 안 읽거든요. 중요한 종이는 밑에 두고, 이렇게 말해요. 꾹 눌러 주세요, 밑에까지 배어야 해서요."), body: "seo_chair");
                    if (Flag("formFound") || Flag("sawCarbon"))
                    {
                        yield return Say("doyun", L("Like mine. On the third of November.", "제 것처럼요. 11월 3일에."));
                        yield return Say("seo", L("Like yours. You pressed beautifully. I hardly had to copy anything.", "한도윤 님 것처럼요. 아주 예쁘게 눌러 쓰셨어요. 손볼 데가 거의 없었죠."), body: "seo_chair");
                        SheSaidIt("saidLease");
                    }
                    else
                    {
                        yield return Say("seo", L("Not yours, of course. I'm only talking.", "한도윤 님 얘기는 아니고요. 그냥 그렇다는 거예요."), body: "seo_chair");
                        yield return Say("think", L("If I knew what to ask now, she'd tell me. I didn't look closely enough.", "여기서 뭘 물어야 할지 알았다면 말해 줬을 텐데. 제대로 살펴보지 않았다."));
                    }
                    break;
                case 1:
                    yield return Say("seo", L("Somebody has to. You'd rather not, would you?", "누군가는 해야죠. 직접 하고 싶진 않으시잖아요?"), body: "seo_chair");
                    yield return Say("think", L("She's good. I'd have thanked her again.", "잘한다. 하마터면 또 고맙다고 할 뻔했다."));
                    break;
                default:
                    yield return Say("seo", L("That's a serious thing to say, Mr. Han. At this hour, and in your state.", "그건 좀 심각한 말씀이네요, 한도윤 님. 이 시간에, 그런 상태로."), body: "seo_chair");
                    yield return SheCloses(2);
                    break;
            }
        }

        // The second: what she listens for.
        IEnumerator AboutListening()
        {
            Clock("23:43");
            yield return Say("seo", Flag("boyRefused")
                ? L("You'd be good at this yourself. Two sentences from you on a bus, and a boy gave up the best job he's ever had. People can hear when somebody means it.", "한도윤 님도 소질 있어요. 버스에서 두 마디 하셨는데, 그 애가 제일 잘 벌던 일을 그만뒀다면서요. 진심은 티가 나거든요.")
                : Flag("baekSaved")
                ? L("You'd be good at this yourself. You let an old man talk for twenty minutes tonight. People can hear when somebody is listening.", "한도윤 님도 소질 있어요. 오늘 저녁에 할아버지 말씀을 20분이나 들어 드렸다면서요. 들어 주는 건 티가 나거든요.")
                : L("You'd be good at this yourself. An old man gave you his funeral money tonight, and said what a polite young man you were.", "한도윤 님도 소질 있어요. 오늘 저녁에 할아버지가 장례비까지 내놓으면서, 참 공손한 청년이라고 하셨다면서요."), body: "seo_chair");
            yield return ChooseNamed("listen6",
                new Answer(L("\"Teach me. What do you listen for?\"", "\"가르쳐 주세요. 뭘 들으시는 거예요?\"")),
                new Answer(L("\"I never told you about that.\"", "\"그 얘기는 한 적이 없는데요.\"")),
                new Answer(L("\"You sold my voice.\"", "\"제 목소리를 파셨죠.\""), 5));
            switch (choice)
            {
                case 0:
                    yield return Say("seo", L("For what they're ashamed of. Fear is over in an hour. What they're ashamed of, they'll keep secret for you all their lives.", "부끄러워하는 걸 들어요. 무서운 건 한 시간이면 지나가요. 그런데 부끄러운 건, 평생 알아서 숨겨 주거든요."), body: "seo_chair");
                    if (Flag("sawDesk") || Flag("heardClock") || Flag("minutes41") || Flag("voiceStick"))
                    {
                        yield return Say("doyun", L("Forty-one minutes of it.", "41분 동안이요."));
                        yield return Say("seo", L("Forty-one. I only had to ask about your father. After that your voice could say anything to anybody.", "41분이요. 아버님 얘기만 여쭤보면 됐어요. 그걸로 그 목소리는 누구한테 무슨 말이든 할 수 있게 됐죠."), body: "seo_chair");
                        SheSaidIt("saidVoice");
                    }
                    else
                    {
                        yield return Say("think", L("She means me. But I don't know how much of me she has.", "내 얘기다. 그런데 나를 얼마나 가지고 있는지 모르겠다."));
                    }
                    break;
                case 1:
                    Tire(1);
                    yield return Say(null, L("For the first time she stops. Then she moves the cup a little nearer to you.", "처음으로 그가 말을 멈춘다. 그러고는 찻잔을 네 쪽으로 조금 밀어 준다."));
                    yield return Say("seo", L("Didn't you? Then I'll have had it from Mr. Jang. One hears so many things.", "그랬나요? 그럼 장 팀장한테 들었나 봐요. 워낙 듣는 얘기가 많아서요."), body: "seo_chair");
                    yield return Say("think", L("I've never told her that name either.", "그 이름도 말한 적이 없다."));
                    SheSaidIt("saidJang");
                    if (patience == 0)
                        yield return SheCloses(0);
                    break;
                default:
                    yield return Say("seo", L("You signed for it, Mr. Han. Consent to recording, the second paragraph.", "서명하셨잖아요, 한도윤 님. 녹음 동의, 두 번째 항목이요."), body: "seo_chair");
                    yield return SheCloses(2);
                    break;
            }
        }

        // The third: thirteen minutes to midnight.
        IEnumerator AboutTheMinute()
        {
            Clock("23:45");
            music.SetTension(0.5f);
            stage.View.Look(stage.Mark("clock_ce"), 0.9f, 44f);
            yield return Say(null, L("She looks up at the clock. It's the first time tonight that she's in a hurry.", "그가 시계를 올려다본다. 오늘 밤 처음으로 서두르는 눈치다."));
            AtHer();
            yield return Say("seo", L("It'll ring your mother in a moment. You needn't listen. I never do.", "곧 어머님께 전화가 갈 거예요. 안 들으셔도 돼요. 저도 안 들어요."), body: "seo_chair");
            var keys = new List<string>();
            var answers = new List<Answer>();
            void Can(string key, string text, int change = 0)
            {
                keys.Add(key);
                answers.Add(new Answer(text, change));
            }
            Can("teach", L("\"Teach me. Why thirteen minutes to midnight?\"", "\"가르쳐 주세요. 왜 하필 23시 47분이에요?\""));
            Can("stop", L("\"Please don't ring her.\"", "\"엄마한테는 전화하지 마세요.\""));
            if (Flag("sawDadFile"))
                Can("dad", L("\"You let my father die.\"", "\"우리 아버지를 죽게 내버려뒀어.\""), 5);
            yield return ChooseNamed("minute6", answers.ToArray());
            switch (keys[choice])
            {
                case "teach":
                    yield return Say(null, L("She doesn't answer at once. She takes a tangerine out of the bowl, and doesn't peel it.", "그가 바로 대답하지 않는다. 그릇에서 귤을 하나 집어 들고, 까지는 않는다."));
                    yield return Say("seo", L("Somebody rang me at that time once. I'd listened to people for eleven hours, and I thought: tomorrow. In the morning I heard he was dead.", "예전에 누가 그 시각에 저한테 전화했어요. 열한 시간째 사람들 얘기를 들은 날이었고, 내일 받자 했죠. 아침에 들으니 돌아가셨더라고요."), body: "seo_chair");
                    SheSaidIt("saidMinute");
                    if (Flag("sawDadFile"))
                    {
                        flags["dadTruth"] = true;
                        yield return Say("doyun", L("He brought tangerines.", "귤을 들고 왔죠."));
                        yield return Say("seo", L("...Every time. One in each pocket of his coat.", "…늘요. 외투 주머니마다 하나씩."), body: "seo_chair");
                        yield return Say(null, L("It's very quiet. Only the clock. Somebody else has been carrying him about for five years.", "아주 조용하다. 시계 소리뿐이다. 5년 동안 아버지를 품고 다닌 사람이 또 있었다."));
                        yield return Say("seo", L("For two years I'd helped him, for nothing, and it was good for nothing. That same afternoon somebody paid me four million for his file. So then I knew what listening is worth.", "2년을 그냥 도와드렸는데, 아무 소용이 없었어요. 그런데 그날 오후에 누가 그분 파일을 400만 원에 사 갔죠. 그때 알았어요. 들어 주는 게 얼마짜리인지."), body: "seo_chair");
                    }
                    else
                    {
                        yield return Say("seo", L("Since then I'm the one who rings. So that nobody waits for an answer.", "그 뒤로는 제가 걸어요. 아무도 기다리지 않게요."), body: "seo_chair");
                        yield return Say("think", L("Who was it? I think I ought to know. I think it's on that shelf.", "그게 누구였을까. 나는 알아야 할 것 같다. 저 책장에 있을 것 같다."));
                    }
                    break;
                case "stop":
                    yield return Say("seo", L("But that's up to you, Mr. Han. That's what the pen is for.", "그건 한도윤 님한테 달렸죠. 펜이 그래서 있는 거예요."), body: "seo_chair");
                    break;
                default:
                    yield return Say("seo", L("I let a telephone ring. That's all anybody ever does.", "전화가 울리게 뒀을 뿐이에요. 다들 그러잖아요."), body: "seo_chair");
                    yield return Say("think", L("The worst of it is that I know what she means. I've let it ring too.", "제일 괴로운 건, 무슨 말인지 안다는 거다. 나도 울리게 둔 적이 있다."));
                    yield return SheCloses(2);
                    break;
            }
        }

        // ---------------------------------------------------------------- 23:46 the pen

        IEnumerator SignOrNot()
        {
            Clock("23:46");
            music.SetTension(0.65f);
            stage.View.Move(stage.Mark("eye_table_ce"), stage.Mark("table_ce"), 0.9f, 46f);
            yield return Say("seo", L("Sign, and I'll switch it off. Nobody rings your mother. Only you can put this right.", "서명하시면 제가 끌게요. 어머님께 전화 안 가요. 한도윤 님만 해결할 수 있어요."), body: "seo_chair");
            yield return Say("think", Flag("ownFile") || Flag("sawFile")
                ? L("\"Only you can put this right.\" It's on my card. Word for word.", "\"한도윤 씨만 해결할 수 있습니다.\" 내 카드에 적혀 있던 말이다. 말투만 다르다.")
                : L("\"Only you can put this right.\" That will be on a card somewhere.", "\"한도윤 님만 해결할 수 있어요.\" 이 말도 어느 카드에 적혀 있을 거다."));
            yield return ChooseNamed("sign6",
                new Answer(L("Put the pen down. \"No.\"", "펜을 내려놓는다. \"싫어요.\""), -10, true),
                new Answer(L("Press hard, and sign", "꾹 눌러 서명한다"), 20, true));
            signed = choice == 1;
            AtHer();
            if (!signed)
                yield return Say("seo", L("What a pity. You were always so considerate.", "아쉽네요. 늘 남부터 생각하는 분이셨는데."), body: "seo_chair");
        }

        /// <summary>He has signed: the call is not made, and the second hand goes round as if nothing had happened.</summary>
        IEnumerator NobodyRings()
        {
            flags["signed"] = true;
            Sfx.Play(Sfx.Pen);
            yield return Say(null, L("You press hard. It has to go through.", "꾹 누른다. 밑에까지 배어야 하니까."));
            yield return Say("seo", L("Thank you, Mr. Han. There. That was all.", "감사해요, 한도윤 님. 자, 이게 다예요."), body: "seo_chair");
            if (Flag("momHeard"))
            {
                Sfx.Play(Sfx.HangUp);
                yield return Say(null, L("She shuts the laptop. Your voice stops in the middle of a word.", "그가 노트북을 덮는다. 네 목소리가 말하다 말고 끊어진다."));
            }
            else
            {
                yield return Say(null, L("She shuts the laptop. Nobody rings anybody.", "그가 노트북을 덮는다. 아무도 전화하지 않는다."));
            }
            // Whoever is waiting to hear from him hears that all is well.
            if (Flag("openLine"))
                yield return Say(null, L("In your coat you press down the lid of the other phone, until it clicks.", "외투 속에서 다른 폰의 덮개를 누른다. 딸깍 소리가 날 때까지."));
            if (Flag("arinKnowsCentre"))
                yield return Say(null, L("You ask for your phone, and write to Arin that it's all been cleared up. \"I'd already rung 112,\" she writes. \"I'll tell them it was nothing. Come home.\"", "폰을 돌려받아 아린이에게 쓴다. 다 해결됐다고. \"벌써 112에 전화했는데.\" 아린이가 답한다. \"별일 아니라고 할게. 얼른 와.\""));
            yield return TheMinuteAfter();
            AtHer();
            if (Flag("taeminSafe"))
                yield return Say("seo", L("Mr. Kang will have told them all sorts of things by now. Don't worry. There's only one name on any of it, and it isn't mine.", "태민 씨가 지금쯤 이것저것 얘기했겠네요. 걱정 마세요. 어디에도 이름은 하나뿐인데, 제 이름은 아니거든요."), body: "seo_chair");
            yield return Say("seo", L("Do you know that you never once asked me for help? You only ever asked what you had to do.", "저한테 도와 달라고 한 적이 한 번도 없으신 거 아세요? 늘 뭘 하면 되냐고만 물으셨어요."), body: "seo_chair");
            yield return Say("seo", L("I need somebody like that. Not on the telephones. In here. You listen so well.", "그런 분이 필요해요. 전화 쪽 말고요. 여기요. 정말 잘 들어 주시잖아요."), body: "seo_chair");
            yield return Say(null, L("She gets up, and offers you her chair. It is a good deal higher than yours.", "그가 일어나 자기 의자를 권한다. 네 의자보다 한참 높다."));
        }

        // ---------------------------------------------------------------- 23:47 the last call

        IEnumerator TheReceipt()
        {
            var ev = stage.View;
            var eye = stage.Mark("eye_ce");
            Clock("23:47");
            Sfx.Play(Sfx.Heart);
            ev.Look(stage.Mark("desk_ce"), 1f, 44f);
            yield return Say(null, L("23:47. On the desk the laptop dials by itself. It has the patience to let it ring.", "23시 47분. 책상 위에서 노트북이 저절로 전화를 건다. 받을 때까지 느긋하게 기다린다."));
            yield return Say("clone", L("Mom? It's me. Mom, I've done something.", "엄마? 나야. 엄마, 나 큰일 났어."));
            if (Flag("momReady"))
                yield return SheHangsUp();
            else
                yield return SheListens();
            if (signed)
                yield break;
            yield return TheMinuteAfter();
        }

        /// <summary>Mom has a rule, and keeps to it.</summary>
        IEnumerator SheHangsUp()
        {
            var ev = stage.View;
            var seo = stage.Actor("seo_chair");
            Sfx.Play(Sfx.HangUp);
            yield return Say(null, L("A click. Then the long tone.", "딸깍. 그리고 길게 이어지는 신호음."));
            AtHer();
            yield return Say(null, L("Ms. Seo looks at the laptop the way one looks at a dog that has never failed to come before.", "서 상담사가 노트북을 바라본다. 부르면 늘 오던 개가 처음으로 오지 않을 때의 눈이다."));
            boxWanted = false;
            yield return new WaitForSeconds(0.8f);
            Sfx.Play(Sfx.Ring);
            seo.Watch(stage.Mark("desk_ce") + Vector3.down * 0.5f);
            ev.Look(stage.Mark("desk_ce") + Vector3.down * 0.45f, 0.9f, 46f);
            yield return Say(null, L("Something is ringing. Not the laptop. Under the desk, in the box with the names: your own phone.", "뭔가 울린다. 노트북이 아니다. 책상 밑, 이름들이 꽂힌 상자 속. 네 폰이다."));
            Sfx.Play(Sfx.Answer);
            SetPhoneAway(false);
            yield return Say("momphone", L("Doyun-ah? Somebody rang me in your voice, and I hung up on him. Was that right?", "도윤아? 누가 네 목소리로 전화했길래 끊었어. 잘한 거지?"));
            yield return Say("doyun", L("That was exactly right, Mom.", "정말 잘했어, 엄마."));
            Chaos(-10, "Mom hung up and rang back");
            yield return Say("momphone", L("And you? Are you all right?", "너는? 너는 괜찮아?"));
            yield return ChooseNamed("help6",
                new Answer(L("\"No. Mom, I need help.\"", "\"아니. 엄마, 나 좀 도와줘.\""), -15, true),
                new Answer(L("\"I'm fine. Go to bed.\"", "\"괜찮아. 먼저 자.\"")));
            if (choice == 0)
            {
                flags["askedHelp"] = flags["reached"] = true;
                yield return Say("momphone", L("Where are you? Say it slowly. I'm writing it on my hand.", "어디야? 천천히 말해. 손바닥에 적을게."));
                yield return Say(null, Flag("arinWithMom")
                    ? L("You tell her. In the background Arin is already talking to 112.", "엄마에게 말한다. 수화기 너머에서 아린이가 벌써 112와 통화하고 있다.")
                    : L("You tell her. In the background Siwoo is already talking to 112.", "엄마에게 말한다. 수화기 너머에서 시우가 벌써 112와 통화하고 있다."));
                yield return Say("think", L("Twenty-five years old. It's the first time I've said that sentence.", "스물다섯 살이다. 그 말을 해 본 건 처음이다."));
            }
            else
            {
                yield return Say("momphone", L("...You always say that.", "…넌 맨날 괜찮다더라."));
                yield return Say(null, L("She hangs up. You did say it in your own voice, at least.", "엄마가 전화를 끊는다. 적어도 이번엔 네 목소리로 한 말이었다."));
            }
        }

        /// <summary>Nobody has told her: she listens, and the voice is very good.</summary>
        IEnumerator SheListens()
        {
            if (Flag("momAsks"))
            {
                yield return Say("momphone", L("Doyun-ah? Wait. The question first. I've got it on my hand.", "도윤아? 잠깐만. 질문부터. 손바닥에 적어 놨어."));
                if (!Flag("leaked") && !Flag("seoHeard"))
                {
                    yield return Say("clone", L("There's no time for that, Mom.", "지금 그럴 시간 없어, 엄마."));
                    yield return Say("momphone", L("There's always time for that.", "그 정도 시간은 늘 있어."));
                    Sfx.Play(Sfx.HangUp);
                    flags["momHungUp"] = true;
                    Chaos(-10, "Mom asked the question, and hung up");
                    AtHer();
                    yield return Say(null, L("The long tone. Ms. Seo looks at the laptop the way one looks at a dog that has never failed to come before.", "길게 이어지는 신호음. 서 상담사가 노트북을 바라본다. 부르면 늘 오던 개가 처음으로 오지 않을 때의 눈이다."));
                    yield return AloneWithHer();
                    yield break;
                }
                yield return Say("clone", question switch
                {
                    "dad" => L("Tangerines. One in each pocket.", "귤. 주머니마다 하나씩."),
                    "school" => L("Hanul High.", "한울고."),
                    _ => L("Thirty-eight million.", "삼천팔백만 원."),
                });
                yield return Say("think", Flag("leaked")
                    ? L("They've got the answer. Of course they have.", "답을 알고 있다. 당연히.")
                    : L("They've got the answer. I said it out loud this afternoon. In her car.", "답을 알고 있다. 오후에 내가 소리 내서 말했다. 그 사람 차 안에서."));
            }
            yield return Say("momphone", L("Doyun-ah? What is it? Are you hurt?", "도윤아? 왜 그래? 다쳤어?"));
            yield return Say("clone", L("I signed something, Mom. They want the deposit on the flat. All of it. Please.", "서명을 잘못했어, 엄마. 집 보증금을 달래. 전부 다. 제발."));
            if (Flag("arinWithMom"))
            {
                yield return Say("arinphone", L("Mother, give me that. ...At half past eight it was money as well. How much is it now? Who is this?", "어머니, 줘 보세요. …8시 반에도 돈 얘기더니. 이번엔 얼마예요? 누구세요?"));
                Sfx.Play(Sfx.HangUp);
                flags["arinSavedMom"] = true;
                Chaos(-5, "Arin took the phone off Mom");
                AtHer();
                yield return Say(null, L("The long tone. Ms. Seo looks as if somebody had put out the lamp.", "길게 이어지는 신호음. 서 상담사의 얼굴에서 불이 꺼진 것 같다."));
            }
            else
            {
                flags["momHeard"] = true;
                yield return Say("momphone", L("Don't cry. It's only money. Mom will find it. Tell me where it has to go.", "울지 마. 돈이 뭐라고. 엄마가 마련할게. 어디로 보내면 되는지 말해."));
                Chaos(5, "Mom believes the copy");
                AtHer();
                yield return Say("think", L("She believes it. She's comforting a machine, in the kitchen, in the dark.", "믿고 있다. 불 꺼진 부엌에서, 엄마가 기계를 달래고 있다."));
            }
            yield return AloneWithHer();
        }

        /// <summary>The call is going on, or over: what he says into the room.</summary>
        IEnumerator AloneWithHer()
        {
            var keys = new List<string> { "help" };
            var answers = new List<Answer> { new Answer(L("\"Help me.\"", "\"도와주세요.\""), -15, true) };
            if (Flag("momHeard"))
            {
                keys.Add("stop");
                answers.Add(new Answer(L("\"Stop it. I'll sign.\"", "\"멈춰요. 서명할게요.\""), 15, true));
            }
            keys.Add("nothing");
            answers.Add(new Answer(L("Say nothing", "아무 말도 하지 않는다"), 5));
            yield return ChooseNamed("help6", answers.ToArray());
            switch (keys[choice])
            {
                case "help":
                    yield return HelpMe();
                    break;
                case "stop":
                    signed = true;
                    yield return NobodyRings();
                    break;
                default:
                    yield return Say(null, L("You say nothing. It is what you have always done best.", "아무 말도 하지 않는다. 네가 늘 제일 잘하던 일이다."));
                    break;
            }
        }

        /// <summary>He asks for help, aloud. It depends on the evening who is there to hear it.</summary>
        IEnumerator HelpMe()
        {
            flags["askedHelp"] = true;
            yield return Say("think", L("Twenty-five years old. It's the first time I've said that sentence.", "스물다섯 살이다. 그 말을 해 본 건 처음이다."));
            if (Flag("taeminThere") && Flag("taeminTold"))
            {
                flags["taeminHelped"] = flags["reached"] = true;
                var taemin = stage.Actor("taemin_out");
                var eye = stage.Mark("eye_ce");
                stage.View.Move(eye, StoryCamera.Below(taemin.Face, eye), 1f, StoryCamera.PersonFov);
                yield return Say("taemin", L("That's enough, Teacher.", "그만하세요, 선생님."), body: "taemin_out");
                Sfx.Play(Sfx.Click);
                Sfx.Play(Sfx.HangUp);
                yield return Say(null, L("He has pulled the plug out of the wall. In his other hand he's holding his phone, and somebody in it says: \"112, what's your emergency?\"", "태민이가 벽에서 코드를 뽑았다. 다른 손에는 전화가 들려 있다. 수화기 너머에서 말한다. \"112입니다, 말씀하세요.\""));
                Chaos(-10, "Taemin pulled the plug");
            }
            else if (Flag("openLine"))
            {
                flags["reached"] = true;
                yield return Say(null, L("You don't say it to her. You say it into your coat. And downstairs a car door slams.", "그 사람에게 한 말이 아니다. 외투에 대고 한 말이다. 아래층에서 차 문 닫히는 소리가 난다."));
                Sfx.Play(Sfx.StairsRun, 0.5f);
            }
            else
            {
                stage.View.Move(stage.Mark("eye_ce"), StoryCamera.Below(stage.Actor("seo_chair").Face, stage.Mark("eye_ce")), 0.9f, StoryCamera.PersonFov);
                yield return Say(null, L("Nobody hears it but her. She looks at you for a long time.", "들은 사람은 그 사람뿐이다. 그가 오랫동안 너를 바라본다."));
                yield return Say("seo", L("He said that too. On my voicemail. I've still got it.", "그분도 그렇게 말했어요. 음성 사서함에요. 아직 가지고 있어요."), body: "seo_chair");
                flags["sheStopped"] = true;
                if (Flag("momHeard"))
                {
                    Sfx.Play(Sfx.HangUp);
                    yield return Say(null, L("She reaches over, and shuts the laptop. Your voice breaks off in the middle of a word.", "그가 손을 뻗어 노트북을 덮는다. 네 목소리가 말하다 말고 끊어진다."));
                }
            }
        }

        /// <summary>23:48, and nothing stops.</summary>
        IEnumerator TheMinuteAfter()
        {
            music.Stop(1.5f);
            yield return ArmUp("23:47:53");
            stage.Ticked += TickAloud;
            yield return new WaitForSeconds(6.4f);
            Clock("23:48");
            Sfx.Play(Sfx.Heart);
            yield return new WaitForSeconds(2.2f);
            yield return Say(null, L("23:48. The second hand goes past the top, and on.", "23시 48분. 초침이 맨 위를 지나 계속 간다."));
            stage.Ticked -= TickAloud;
            yield return Say("think", signed
                ? L("It doesn't go back for this. Why should it? Nobody was hurt.", "이걸로는 되돌아가지 않는다. 그럴 이유가 없다. 아무도 다치지 않았으니까.")
                : L("It doesn't go back. It doesn't have to any more.", "되돌아가지 않는다. 이제 그럴 필요가 없다."));
            ArmDown(stage.Mark("seo_ce") + Vector3.up * 1.1f);
            yield return new WaitForSeconds(0.9f);
        }

        // ---------------------------------------------------------------- 23:49 whoever is on the stairs

        /// <summary>What there is against her, apart from his word.</summary>
        int Proof() => admitted + new[] { "taeminSafe", "taeminHelped", "evidenceOut", "vanStopped" }.Count(Flag) + (Flag("formFound") || Flag("sawCarbon") ? 1 : 0)
                       + (Flag("keysFound") || Flag("sawStore") ? 2 : 0) + (HeardHer ? 1 : 0);

        /// <summary>The detective was on the line when she said it.</summary>
        bool HeardHer => Flag("openLine") && admitted > 0;

        /// <summary>Somebody knows where he is, and has sent for the police.</summary>
        bool SomebodyComes => Flag("reached") || Flag("openLine") || Flag("taeminSafe") || Flag("arinKnowsCentre");

        IEnumerator AfterTheNight()
        {
            if (signed)
            {
                yield return SourceEight();
                yield break;
            }
            bool arrested = SomebodyComes && Proof() >= 3;
            flags[arrested ? "arrested" : "walked"] = true;
            Log("proof", $"{Proof()} somebody {SomebodyComes}");
            if (SomebodyComes)
                yield return RyuComes(arrested);
            else
                yield return SheGoes();
            bar.SetBeats(StoryContent.Beats6(true, "table"));
            bar.SetBeat(3);
            yield return TheTableByTheWindow();
            yield return AYearLater(arrested);
        }

        IEnumerator RyuComes(bool arrested)
        {
            var ev = stage.View;
            var ryu = stage.Actor("ryu");
            var seo = stage.Actor("seo_chair");
            cameAt = Flag("openLine") || Flag("taeminSafe") || Flag("arinKnowsCentre") ? "23:49" : "23:57";
            if (cameAt == "23:57")
            {
                yield return Dark(cameAt, "", () => stage.View.Cut(stage.Mark("eye_ce"), StoryCamera.Below(seo.Face, stage.Mark("eye_ce")), StoryCamera.PersonFov), 1f);
                yield return Say(null, L("She has finished her tea. It hasn't occurred to her to run.", "그 사람은 차를 다 마셨다. 도망칠 생각은 해 보지도 않은 것 같다."));
            }
            Clock(cameAt);
            boxWanted = false;
            Sfx.Play(Sfx.StairsRun, 0.7f);
            ev.Move(stage.Mark("eye_ce") + new Vector3(0f, 0.3f, 0f), stage.Mark("door_ce"), 1.2f, 56f);
            yield return new WaitForSeconds(1.5f);
            Sfx.Play(Sfx.RoomDoorOpen);
            stage.Swing("DOOR_Centre", true, 0.6f);
            yield return new WaitForSeconds(0.4f);
            ryu.Appear(stage.Mark("ryu_ce"), comingFrom: stage.Mark("door_ce") + Vector3.down * stage.Mark("door_ce").y);
            ryu.Footfall = 0.7f;
            ryu.Watch(seo.Face);
            var eye = stage.Mark("eye_ce") + new Vector3(0f, 0.3f, 0f);
            ev.Move(eye, StoryCamera.Below(ryu.Face, eye), 1f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(1f);
            yield return Say("ryu", L("Ms. Seo Hyejin? Guro Police Station, financial crimes team.", "서혜진 씨? 구로경찰서 지능범죄수사팀입니다."));
            yield return Say("ryu", Flag("openLine")
                ? L("I've been listening to you for half an hour. You have a very pleasant voice.", "30분 동안 잘 들었습니다. 목소리가 참 좋으시더군요.")
                : Flag("taeminSafe") ? L("Mr. Kang has been telling us about you since half past eleven.", "강태민 씨가 11시 반부터 선생님 얘기를 하고 있습니다.")
                : Flag("arinKnowsCentre") ? L("A young woman gave us this address. She'd set an alarm for it.", "젊은 여자분이 이 주소를 알려 주셨습니다. 알람까지 맞춰 두셨더군요.")
                : Flag("taeminHelped") ? L("Somebody in this room rang 112 and left the phone on the floor.", "이 방에서 누가 112에 전화하고 수화기를 바닥에 놔두셨더군요.")
                : L("A mother rang us. She read the address off her hand.", "어머님 한 분이 전화하셨습니다. 손바닥에 적은 주소를 읽어 주시던데요."));
            ev.Move(stage.Mark("eye_ce"), StoryCamera.Below(seo.Face, stage.Mark("eye_ce")), 1f, StoryCamera.PersonFov);
            seo.Watch(ryu.Face);
            yield return Say("seo", L("I only ever listened to people.", "저는 사람들 얘기를 들어 드리기만 했어요."), body: "seo_chair");
            yield return Say("ryu", L("So did I.", "저도요."));
            if (arrested)
            {
                yield return Say(null, AgainstHer());
                yield return Say(null, L("He picks up the little recorder from the table. It's still running. She'd pressed the button herself.", "그가 탁자에서 작은 녹음기를 집어 든다. 아직 돌아가고 있다. 그 사람이 직접 누른 것이다."));
                Sfx.Play(Sfx.Handcuffs);
                seo.Watch(null);
                yield return Say("seo", L("And who is going to listen to them now?", "그럼 이제 누가 그 사람들 얘기를 들어 주죠?"), body: "seo_chair");
                yield return Say(null, L("You haven't got an answer to that. Not yet.", "대답할 말이 없다. 아직은."));
                Chaos(-15, "she was arrested");
            }
            else
            {
                if (HeardHer)
                    yield return Say("ryu", L("I heard it. But a judge will want more than my ears.", "저는 들었습니다. 그런데 판사는 제 귀만으로는 안 됩니다."));
                yield return Say("ryu", L("Mr. Han? Have you anything with her name on it?", "한도윤 씨? 이분 이름이 적힌 게 뭐라도 있습니까?"));
                if (Flag("keysFound") || Flag("sawStore"))
                {
                    yield return Say(null, L("You point at the door one could overlook, and at what is behind it.", "눈에 잘 띄지 않는 그 문을 가리킨다. 그 뒤에 있는 것들도."));
                    yield return Say("seo", L("The store? I let that in November. To Mr. Han. Would you like to see the lease?", "그 창고요? 11월에 세놨어요. 한도윤 님한테요. 계약서 보여 드릴까요?"), body: "seo_chair");
                }
                yield return Say(null, L("There are a hundred names in this room, and hers isn't on anything. She puts on her coat, and holds her wrists out to him, and he looks at them and lets her pass.", "이 방에는 이름이 백 개쯤 있는데, 그 사람 이름은 어디에도 없다. 외투를 입고 두 손목을 내밀어 보인다. 그가 그 손을 보다가 길을 비켜 준다."));
                yield return Say("seo", L("There's no law against listening. Good night, Mr. Han. I keep everything, you know.", "들어 주는 건 죄가 아니에요. 들어가세요, 한도윤 님. 전 다 모아 두는 거 아시죠?"), body: "seo_chair");
                flags["letGo"] = true;
            }
            yield return AboutHisLease();
        }

        /// <summary>What lies on the table in the end, and who brought it.</summary>
        string AgainstHer()
        {
            var what = new List<string>();
            if (admitted > 0)
                what.Add(L("what she said tonight", "오늘 밤 그 사람이 한 말"));
            if (Flag("taeminSafe") || Flag("taeminHelped"))
                what.Add(L("Taemin", "태민이의 진술"));
            if (Flag("evidenceOut"))
                what.Add(L("a lunch box", "도시락통 하나"));
            if (Flag("keysFound"))
                what.Add(L("your keys, in her store", "그 사람 창고에 있던 네 열쇠"));
            else if (Flag("sawStore"))
                what.Add(L("a store full of headsets", "헤드셋이 쌓인 창고"));
            if (Flag("sawCarbon") || Flag("formFound"))
                what.Add(L("a lease with a carbon", "먹지 밑의 계약서"));
            if (Flag("vanStopped"))
                what.Add(L("a white van", "흰 트럭 한 대"));
            if (HeardHer)
                what.Add(L("half an hour on an open line", "끊지 않은 전화 30분"));
            string all = string.Join(", ", what);
            return L($"{char.ToUpper(all[0])}{all.Substring(1)}. None of it would have been enough by itself.", $"{all}. 하나만으로는 어느 것도 충분하지 않았을 것이다.");
        }

        IEnumerator AboutHisLease()
        {
            var ryu = stage.Actor("ryu");
            var eye = stage.Mark("eye_ce") + new Vector3(0f, 0.3f, 0f);
            stage.View.Move(eye, StoryCamera.Below(ryu.Face, eye), 1f, StoryCamera.PersonFov);
            ryu.Watch(null);
            yield return Say("ryu", Flag("cameForward")
                ? L("You told us about the lease at half past nine, before we had it. That's why you're sleeping at home tonight.", "계약서 얘기를 9시 반에, 저희가 찾기도 전에 하셨죠. 그래서 오늘은 댁에서 주무시는 겁니다.")
                : L("About that lease, and the three calls. You'll come and see me on Monday. By yourself, and early.", "그 계약서랑 전화 세 통 얘기요. 월요일에 오세요. 부르기 전에, 직접, 일찍."));
            if (Flag("taeminSafe"))
                yield return Say("ryu", L("Your friend is still talking. He asked whether you'd really ring him afterwards.", "친구분은 아직 진술하고 있습니다. 끝나면 정말 전화할 거냐고 묻더군요."));
            yield return Say("doyun", Flag("taeminSafe") ? L("I'll ring him now.", "지금 하려고요.") : L("I'll be there.", "가겠습니다."));
        }

        /// <summary>Nobody knows where he is. She has all the time in the world.</summary>
        IEnumerator SheGoes()
        {
            var ev = stage.View;
            Clock("23:52");
            AtHer();
            yield return Say(null, L("Nobody comes. Manager Oh saw you leave. But you never told anybody where to.", "아무도 오지 않는다. 오 반장은 네가 나가는 걸 봤다. 하지만 어디로 가는지는 아무한테도 말하지 않았다."));
            yield return Dark("23:55", "", () =>
            {
                stage.Actor("seo_chair").Leave(true);
                stage.Actor("seo_stand").Appear(stage.Mark("seo_stand_ce"), true);
                stage.SetRecorder(false);
                stage.Find("PROP_Recorder")?.gameObject.SetActive(false);
                ev.Cut(stage.Mark("eye_ce") + new Vector3(0f, 0.35f, 0f), StoryCamera.Below(stage.Actor("seo_stand").Face, stage.Mark("eye_ce") + new Vector3(0f, 0.35f, 0f)), StoryCamera.PersonFov);
            });
            yield return Say("seo", L("There's no law against listening. Good night, Mr. Han. I keep everything, you know.", "들어 주는 건 죄가 아니에요. 들어가세요, 한도윤 님. 전 다 모아 두는 거 아시죠?"), body: "seo_stand");
            flags["letGo"] = true;
            Leave("seo_stand");
            ev.Move(stage.Mark("eye_ce") + new Vector3(0f, 0.35f, 0f), stage.Mark("table_ce"), 1.2f, 54f);
            Sfx.Play(Sfx.RoomDoorClose, 0.7f);
            yield return Say(null, L("She has taken her coat, the recorder and one tangerine. You run for a policeman. When you come back with one, the shelves are empty.", "그 사람은 외투와 녹음기, 그리고 귤 하나를 가져갔다. 너는 경찰을 찾아 뛰어나간다. 데리고 돌아왔을 때 책장은 이미 비어 있다."));
        }

        // ---------------------------------------------------------------- Saturday, seven o'clock

        void Today(string day)
        {
            GameClock.DayLabel = day;
            ui.Hud.SetDayLabel(day);
        }

        IEnumerator TheTableByTheWindow()
        {
            var ev = stage.View;
            var arin = stage.Actor("arin_table");
            var eye = stage.Mark("eye_ps");
            yield return Beat(4, StoryPlace.Pasta, "eye_ps", "window_ps", () =>
            {
                SetPhoneAway(false);
                Today(L("Sat 5 Dec", "12월 5일 토"));
                arin.Appear(stage.Mark("arin_ps"), true, facing: 0f);
                ev.Cut(eye, stage.Mark("window_ps"), 62f);
                music.Play(morningLoop, null, 3f);
            });
            yield return Say(null, L("Saturday, seven o'clock. Their table, by the window. Over the road the fourth floor is dark.", "토요일 저녁 7시. 창가의 그 자리. 길 건너 4층은 불이 꺼져 있다."));
            if (Flag("momHeard") && !Flag("sheStopped") && !Flag("taeminHelped"))
                yield return Say(null, L("Last night Mom had her coat on already, to go and find a cash machine. Siwoo woke up, and stood in front of the door until you were home.", "어젯밤 엄마는 현금인출기를 찾아 나서려고 벌써 외투까지 입고 있었다. 시우가 깨서, 네가 올 때까지 문 앞을 막고 서 있었다."));
            ev.Move(eye, StoryCamera.Below(arin.Face, eye), 1.3f, StoryCamera.PersonFov);
            yield return Say("arin", L("Two years. And I've found out more about you since yesterday than in all of it.", "2년이다. 그런데 어제 하루 동안 알게 된 게 더 많아."), body: "arin_table");
            yield return Say("doyun", L("I owe thirty-eight million won. I rang three people up for a gang. And I'm frightened of my own phone.", "빚이 3,800만 원 있어. 어제 사기 전화를 세 통 걸었고. 그리고 이제 내 폰이 무서워."));
            if (Flag("arinSent") && !Flag("stopped5"))
                yield return Say("doyun", L("And your five million went because of me.", "네 500만 원도 나 때문에 날아갔고."));
            yield return Say("arin", L("That's the longest thing you've ever told me about yourself. Eat something.", "네가 네 얘기 한 것 중에 제일 길다. 좀 먹어."), body: "arin_table");
            ev.Look(stage.Mark("watch_ps"), 1f, 34f);
            yield return Say(null, L("Your father's watch lies beside the plate. You've taken it off. It goes perfectly well without you.", "아버지 시계가 접시 옆에 놓여 있다. 풀어 두었다. 네가 없어도 잘만 간다."));
            ev.Move(eye, StoryCamera.Below(arin.Face, eye), 1f, StoryCamera.PersonFov);
            yield return ChooseNamed("pay6",
                new Answer(L("\"Will you pay tonight? I can't.\"", "\"오늘은 네가 내 줄래? 나 돈이 없어.\""), -5, true),
                new Answer(L("\"Tonight's on me.\"", "\"오늘은 내가 살게.\"")));
            if (choice == 0)
            {
                flags["letHerPay"] = true;
                yield return Say("arin", L("...I've waited two years to hear that.", "…그 말 듣는 데 2년 걸렸네."), body: "arin_table");
            }
            else
            {
                yield return Say("arin", L("With what? Han Doyun. We've just talked about this.", "무슨 돈으로? 한도윤. 방금 얘기했잖아."), body: "arin_table");
                yield return Say(null, L("She has the bill under her plate already. You're learning. It'll take a while.", "계산서는 벌써 아린이 접시 밑에 있다. 배우는 중이다. 시간이 좀 걸릴 것이다."));
            }
            yield return Say("arin", L("What will you do now, when nobody needs saving?", "이제 뭐 할 거야? 구해 줄 사람도 없는데."), body: "arin_table");
            yield return Say("doyun", L("Pick up the phone.", "전화 받으려고."));
            yield return Say(null, L("She thinks you're joking. It takes her until the dessert.", "아린이는 농담인 줄 안다. 디저트가 나올 때까지."));
        }

        // ---------------------------------------------------------------- a year later

        void TheFiveOfThem()
        {
            stage.Actor("cha_seat").Appear(stage.Mark("cha_year_fl"), true, facing: 180f);
            stage.Actor("hayoung_year").Appear(stage.AtTheThankYous, true, watching: stage.Mark("board_fl"));
            stage.Actor("taemin").Appear(stage.Mark("taemin_year_fl"), true, watching: stage.Mark("year_fl"));
            stage.Actor("arin_table").Appear(stage.ArinsStool, true, facing: -90f);
            stage.Actor("mom").Appear(stage.Mark("mom_year_fl"), true, watching: stage.Mark("year_fl"));
        }

        IEnumerator AYearLater(bool arrested)
        {
            var ev = stage.View;
            Sfx.StopAmbience();
            yield return Beat(5, StoryPlace.FloorYear, "eye_year_fl", "year_fl", () =>
            {
                Today(L("Sat 4 Dec 2027", "2027년 12월 4일 토"));
                bar.MakeRoomForTheYear();
                TheFiveOfThem();
                music.Play(dayLoop, null, 2f);
            });
            yield return Say(null, L("The fourth floor of the Hanil Building, a year later. Somebody has opened the windows.", "1년 뒤, 한일빌딩 4층. 누가 창문을 다 열어 두었다."));
            yield return Say(null, L("There's a new plate on the door: DOWAYO. Siwoo painted it, and the letters are the right way round. Your name is on the lease. You've read every page.", "문에 새 간판이 걸려 있다. 도와요. 시우가 그렸고, 이번엔 글자가 안 뒤집혔다. 계약서에는 네 이름이 있다. 한 장도 빠짐없이 읽었다."));
            var met = new HashSet<string>();
            while (met.Count < 4)
            {
                var spots = new List<Spot>();
                void See(string key, string who, string prompt, System.Func<IEnumerator> act)
                {
                    if (!met.Contains(key))
                        spots.Add(new Spot { key = key, thing = "year_fl", at = stage.Actor(who).Face, prompt = prompt, act = () => Once(key, act) });
                }
                See("hayoung", "hayoung_year", L("Hayoung", "하영"), Hayoung);
                See("taemin", "taemin", L("Taemin", "태민"), Taemin);
                See("cha", "cha_seat", L("Booth five", "5번 자리"), BoothFive);
                See("mom", "mom", L("Mom", "엄마"), MomAndArin);
                yield return LookAround("year6", met.Count == 0 ? null : L("A phone is ringing", "전화가 울린다"), "eye_year_fl", "year_fl", spots.ToArray());
                if (waitNow)
                    break;
            }
            boxWanted = false;
            Sfx.Play(Sfx.Ring);
            yield return Walk("eye_desk_year_fl", "desk_year_fl", 2.4f, 6, 54f);
            yield return Say(null, L("The phone on the old desk. Booth six. You sit down, and for a moment your hand lies on the receiver.", "낡은 책상 위의 전화. 6번 자리. 너는 앉아서 잠깐 수화기에 손을 얹는다."));
            Sfx.Play(Sfx.Handset);
            music.Stop(3f);
            if (arrested)
            {
                yield return Say(null, L("Somebody very young, and quite out of breath. \"They said I mustn't tell anybody.\"", "아주 어린 목소리. 숨이 차 있다. \"아무한테도 말하지 말랬는데요.\""));
                yield return Say("doyun", L("You're not in trouble. Take your time.", "혼나는 거 아니에요. 천천히 말씀하세요."));
            }
            else
            {
                yield return Say("seophone", L("Mr. Han? I heard you've had a hard year.", "한도윤 님? 힘든 한 해였다고 들었어요."));
                Sfx.Play(Sfx.Heart);
                yield return Say(null, L("You know that voice. You press the button beside the telephone, and a little red light comes on.", "아는 목소리다. 전화기 옆의 버튼을 누른다. 작은 빨간 불이 들어온다."));
                yield return Say("doyun", L("Take your time. I'm listening.", "천천히 말씀하세요. 듣고 있어요."));
            }
            boxWanted = false;
            yield return new WaitForSeconds(1.2f);

            IEnumerator Once(string key, System.Func<IEnumerator> act)
            {
                met.Add(key);
                yield return act();
                ev.Move(stage.Mark("eye_year_fl"), stage.Mark("year_fl"), 1.1f, 62f);
                EnoughLooking();
            }

            IEnumerator GoTo(string who)
            {
                var actor = stage.Actor(who);
                Vector3 face = actor.Face, from = stage.Mark("eye_year_fl") - face;
                from.y = 0f;
                var eye = face + from.normalized * 1.55f;
                eye.y = 1.5f;
                yield return Walk(eye, StoryCamera.Below(face, eye), 1.5f, 4, StoryCamera.PersonFov);
                if (who != "cha_seat")
                    actor.Watch(null);
            }

            IEnumerator Hayoung()
            {
                yield return GoTo("hayoung_year");
                if (!Flag("hayoungSaved") && !Flag("told305"))
                {
                    yield return Say("hayoung", L("Four this morning. I was in that room until the Sunday. So I tell them one thing: hang up, and go downstairs. There's always somebody at the desk.", "오늘 아침에만 네 통이요. 저는 그 방에 일요일까지 있었어요. 그래서 한 가지만 말해요. 끊고, 1층으로 내려가기. 거긴 늘 누가 있거든요."), body: "hayoung_year");
                    yield break;
                }
                yield return Say("hayoung", L("Four this morning. I only ever say one thing to them: hang up, and ring back. Then I read them the poster.", "오늘 아침에만 네 통이요. 저는 한 가지만 말해요. 끊고, 다시 걸기. 그리고 포스터를 읽어 줘요."), body: "hayoung_year");
            }

            IEnumerator Taemin()
            {
                yield return GoTo("taemin");
                yield return Say("taemin", L("Nineteen families. Fifty thousand each, and I bring it round myself. Twelve have let me in.", "열아홉 집이야. 한 집에 5만 원씩, 직접 갖다 드려. 열두 집은 문을 열어 줬어."));
                yield return Say(null, L("He did eight months. He rang every Sunday. You picked up every time.", "그는 8개월을 살고 나왔다. 일요일마다 전화를 걸어 왔고, 너는 한 번도 빠짐없이 받았다."));
            }

            IEnumerator BoothFive()
            {
                yield return GoTo("cha_seat");
                yield return Say("boothcha", L("No, sir. A real prosecutor never talks about money on the telephone. I should know. I was one for eleven months.", "아닙니다, 선생님. 진짜 검사는 전화로 돈 얘기 안 합니다. 제가 잘 압니다. 11개월 동안 그 역할을 했거든요."), body: "cha_seat");
            }

            IEnumerator MomAndArin()
            {
                yield return GoTo("mom");
                yield return Say("mom", L("There's tea, and there are tangerines. They always say they aren't hungry, and then they eat four.", "차도 있고 귤도 있어. 다들 배 안 고프다면서 네 개씩 먹더라."));
                yield return Say(null, Flag("arrested")
                    ? L("Arin has pushed a chair out for you with her foot. Manager Oh mended it. Everything here has been mended by somebody.", "아린이가 발로 의자 하나를 밀어 준다. 오 반장이 고친 의자다. 여기 있는 건 전부 누군가가 고친 것이다.")
                    : L("Arin has pushed a chair out for you with her foot. She always leaves the one from which you can see the door.", "아린이가 발로 의자 하나를 밀어 준다. 늘 문이 보이는 자리를 남겨 둔다."));
            }
        }

        // ---------------------------------------------------------------- the other chair

        /// <summary>He signed. On Monday he sits where she sat.</summary>
        IEnumerator SourceEight()
        {
            var ev = stage.View;
            bar.SetBeats(StoryContent.Beats6(true, "chair"));
            bar.SetBeat(3);
            yield return Beat(4, StoryPlace.Centre, "eye_seo_chair_ce", "eye_ce", () =>
            {
                Today(L("Mon 7 Dec", "12월 7일 월"));
                stage.SetRecorder(false);
                ev.Cut(stage.Mark("eye_seo_chair_ce"), stage.Mark("eye_ce"), 60f);
                music.Play(calmLoop, null, 3f);
            });
            yield return Say(null, L("Monday, ten o'clock. From up here the other chair looks very low.", "월요일 10시. 여기서 보니 맞은편 의자가 아주 낮다."));
            yield return Say(null, L("Mom has been told that you've found something better than the plant. She was so happy that she cried.", "엄마한테는 공장보다 나은 일을 구했다고 했다. 엄마는 좋아서 울었다."));
            ev.Look(stage.Mark("table_ce"), 1f, 48f);
            yield return Say(null, L("You put the sheet that matters underneath.", "중요한 종이는 밑에 둔다."));
            Sfx.Play(Sfx.Knock);
            ev.Move(stage.Mark("eye_seo_chair_ce"), stage.Mark("door_ce"), 1.2f, 56f);
            yield return Say(null, L("There's a knock. Somebody has brought tangerines.", "노크 소리가 난다. 누가 귤을 들고 왔다."));
            Sfx.Play(Sfx.Click, 0.8f);
            stage.SetRecorder(true);
            yield return Say("doyun", L("You're not in trouble. Take your time.", "혼나는 거 아니에요. 천천히 말씀하세요."));
            boxWanted = false;
            yield return new WaitForSeconds(1f);
        }

        // ---------------------------------------------------------------- how it went

        /// <summary>The same night again from the low chair, with everything he had done before it.</summary>
        void FromTheChair()
        {
            ForceChair = atTheChair;
            Again();
        }

        void EndTheTeacher()
        {
            Log("end");
            StoryPast.Keep(6, FlagNames(), "question_" + question);
            string ending = signed ? "signed" : Flag("arrested") ? "arrested" : "walked";
            var ready = new List<string>();
            if (Flag("taeminSafe"))
                ready.Add(L("Taemin to the police", "태민이는 경찰서로"));
            if (Flag("momReady"))
                ready.Add(L("a rule for Mom", "엄마의 규칙"));
            if (Flag("openLine"))
                ready.Add(L("an open line", "끊지 않은 전화"));
            if (Flag("evidenceOut"))
                ready.Add(L("the lunch box", "도시락통"));
            if (Flag("arinKnowsCentre"))
                ready.Add(L("Arin knew where", "아린이는 장소를 알았다"));
            var stats = new List<(string, string, string)>
            {
                (L("Ms. Seo", "서 상담사"), signed ? L("You work for her", "너는 그 밑에서 일한다") : Flag("arrested") ? L($"Arrested at {cameAt}", $"{cameAt.Replace(":", "시 ")}분 체포") : L("Free, and somewhere", "어딘가에서 자유롭게 지냄"), signed
                    ? SomebodyComes
                        ? L("Nobody forced you. And there were people who'd have come, if you hadn't told them that all was well.", "아무도 강요하지 않았다. 와 줄 사람도 있었다. 네가 괜찮다고만 하지 않았다면.")
                        : L("Nobody forced you. She asked kindly, and you were alone with it.", "아무도 강요하지 않았다. 친절하게 부탁했고, 너는 혼자였다.")
                    : Flag("arrested") ? L("Somebody came, and there was enough on the table.", "와 준 사람이 있었고, 증거도 충분했다.")
                    : SomebodyComes ? L("Somebody came, but there wasn't enough to hold her.", "와 준 사람은 있었지만, 붙잡아 둘 증거가 모자랐다.")
                    : L("Nobody knew where you were. Always tell one person.", "네가 어디 있는지 아무도 몰랐다. 한 사람에게는 꼭 말해 두자.")),
                (L("23:10, four minutes", "23시 10분, 4분"), ready.Count == 0 ? L("You waited", "그냥 기다림") : Sentence(string.Join(", ", ready)),
                    L("\"Tell nobody else\" is what they say, kindly or not. So do tell somebody.", "\"다른 사람한테는 말하지 마세요.\" 친절하게 하든 무섭게 하든, 사기꾼의 말이다. 그러니까 꼭 말하자.")),
                (L("What she said", "그 사람이 한 말"), L($"{admitted} of 3", $"3가지 중 {admitted}가지"), admitted == 3
                    ? L("You asked her to teach you, and knew what to ask next.", "가르쳐 달라고 했고, 그다음에 뭘 물을지 알고 있었다.")
                    : L("She talks to those who ask, and who have looked round the room first.", "공손하게 묻는 사람, 그리고 방을 먼저 살펴본 사람에게는 말해 준다.")),
                (L("23:47, the receipt", "23시 47분 영수증"), signed ? Flag("momHeard") ? L("It was cut off", "중간에 끊김") : L("Nobody rang", "전화는 가지 않음") : Flag("momReady") || Flag("momHungUp") ? L("Mom hung up", "엄마가 끊음") : Flag("arinSavedMom") ? L("Arin took the phone", "아린이가 전화를 받음") : Flag("sheStopped") || Flag("taeminHelped") ? L("It was cut off", "중간에 끊김") : L("Mom believed it", "엄마가 믿음"), Flag("momReady")
                    ? L("Hang up, and ring back on the number you know. If your own phone can't be trusted, from another one.", "끊고, 아는 번호로 다시 건다. 내 폰이 의심스러우면 다른 폰으로.")
                    : L("A voice proves nothing any more. Agree with your family: hang up, ring back.", "이제 목소리는 증거가 아니다. 가족과 정해 두자. 끊고, 다시 걸기.")),
                (L("\"Help me\"", "\"도와줘\""), Flag("askedHelp") ? L("You said it", "말했다") : L("You didn't say it", "말하지 못했다"), Flag("askedHelp")
                    ? L("It was the only thing that wasn't on your card.", "네 카드에 없던 단 한 가지다.")
                    : L("\"Never asks anybody for help.\" That's what the card says, and they live on it.", "\"누구에게도 도와 달라고 하지 않는다.\" 카드에 그렇게 적혀 있다. 그놈들은 그걸로 먹고산다.")),
                (L("The debt", "빚"), FactText.Won(38000000), L("Since 22 July 2025 an unregistered lender can't claim interest on a new loan. One made with threats or at over 60% a year is void. About older ones too, ring 1332: it's free.", "2025년 7월 22일 이후의 대출이면 미등록 대부업자는 이자를 받을 수 없다. 협박했거나 연 60%가 넘으면 대출 자체가 무효다. 그 전 빚도 1332에서 무료로 상담해 준다.")),
            };
            minutes = Mathf.Round((Time.realtimeSinceStartup - startedAt) / 6f) / 10f;
            var (title, words) = ending switch
            {
                "arrested" => (L($"It is {cameAt}, and then it is Saturday.", $"{cameAt.Replace(":", "시 ")}분, 그리고 토요일이 온다."), L("Don't Call Me. Or do, if you need somebody to pick up.", "전화하지 마. 아니, 받아 줄 사람이 필요하면 해.")),
                "walked" => (L("She's still out there. But now somebody is listening back.", "그 사람은 아직 어딘가에 있다. 하지만 이제 이쪽에서도 듣고 있다."), L("The night went on past 23:47. Not everything in it was won.", "밤은 23시 47분을 지나 계속됐다. 전부 이긴 건 아니다.")),
                _ => (L("Source 8", "8번 제보"), L("The night went on, and nobody was hurt. That's how it always begins.", "밤은 계속됐고, 아무도 다치지 않았다. 늘 이렇게 시작된다.")),
            };
            var end = new StoryEndCard(L("CHAPTER 6: THE TEACHER", "6장 선생님"), title, words, stats, () => SaveResults(true), Again, ToMenu,
                                       back: ending == "arrested" ? null : (L("From 23:40", "23시 40분부터"), FromTheChair));
            ui.ShowCard(end.Root);
            SaveResults(false);
            Report("end", Results());
            PlaytestLog.Log("story6_end", chaos.ToString(), string.Join(",", FlagNames()));

            static string Sentence(string s) => char.ToUpper(s[0]) + s.Substring(1);
        }
    }
}
