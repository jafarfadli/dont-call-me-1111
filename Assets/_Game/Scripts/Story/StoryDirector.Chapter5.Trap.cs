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
    /// Chapter 5, from twenty past ten: two people are told two different places, and somebody comes to one of them. What he
    /// has in his locker, who is waiting for him in the yard, and what the watch stops for this time.
    /// </summary>
    public partial class StoryDirector
    {
        static readonly string[] Places5 = { "plant", "home", "lane" };

        static string PlaceName(string place) => place switch
        {
            "plant" => L("The lockers", "사물함"),
            "home" => L("Home", "집"),
            _ => L("The lane", "골목"),
        };

        static string PlaceOffered(string place) => place switch
        {
            "plant" => L("In your locker at the plant, behind the gloves", "공장 사물함, 장갑 뒤"),
            "home" => L("In the rice at home", "집 쌀통 속"),
            _ => L("In the Hanil Building's letterbox, fourth floor", "한일빌딩 4층 우편함"),
        };

        /// <summary>What he writes to one of them: what he has, and where.</summary>
        static string BaitFor(string who, string place) => who == "taemin" ? place switch
        {
            "plant" => L("I took something of theirs tonight. It's in my locker at the plant, behind the gloves. Nobody knows but you.", "오늘 밤에 그놈들 물건을 하나 가지고 나왔어. 내 사물함 장갑 뒤에 있어. 너한테만 말하는 거야."),
            "home" => L("I took something of theirs tonight. It's at home, in the rice. Nobody knows but you.", "오늘 밤에 그놈들 물건을 하나 가지고 나왔어. 우리 집 쌀통에 있어. 너한테만 말하는 거야."),
            _ => L("I took something of theirs tonight. It's in the letterbox of the Hanil Building, 4th floor. Nobody knows but you.", "오늘 밤에 그놈들 물건을 하나 가지고 나왔어. 한일빌딩 4층 우편함에 있어. 너한테만 말하는 거야."),
        } : place switch
        {
            "plant" => L("I took something from those people tonight. It's in my locker at the plant, behind the gloves. I've only told you.", "오늘 밤 그 사람들 물건을 하나 가지고 나왔어요. 공장 제 사물함, 장갑 뒤에 있어요. 상담사님께만 말씀드리는 거예요."),
            "home" => L("I took something from those people tonight. It's at home, in the rice. I've only told you.", "오늘 밤 그 사람들 물건을 하나 가지고 나왔어요. 저희 집 쌀통에 있어요. 상담사님께만 말씀드리는 거예요."),
            _ => L("I took something from those people tonight. It's in the letterbox of the Hanil Building, 4th floor. I've only told you.", "오늘 밤 그 사람들 물건을 하나 가지고 나왔어요. 한일빌딩 4층 우편함에 있어요. 상담사님께만 말씀드리는 거예요."),
        };

        // ---------------------------------------------------------------- 22:20 a different gate for each of them

        IEnumerator TwoGates()
        {
            var ev = stage.View;
            var oh = stage.Actor("oh");
            ev.See(oh.Face, 1f, StoryCamera.PersonFov);
            music.SetTension(0.35f);
            yield return Say("oh", L("Some years ago somebody was selling our delivery times. So I told every driver a different gate. And then I waited to see at which one they'd turn up.", "몇 년 전에 누가 우리 출하 시간을 팔아먹은 적이 있어. 그래서 기사마다 문을 다르게 알려 줬지. 그리고 기다렸어. 어느 문으로 오나."));
            bool something = Flag("voiceStick") || Flag("nameList") || Flag("ownFile");
            yield return Say("think", something
                ? L("They don't know what I walked out with. I do. All I have to say is where it is.", "그놈들은 내가 뭘 들고 나왔는지 모른다. 어디 있는지만 말하면 된다.")
                : L("I walked out with nothing. But they don't know that. They only counted boxes.", "빈손으로 나왔다. 하지만 그놈들은 모른다. 상자만 셌으니까."));
            yield return Say(null, L("The same message for both: \"I took something of theirs tonight. Nobody knows but you.\" And then a place.", "두 사람에게 같은 메시지를 보낸다. \"오늘 밤에 그놈들 물건을 하나 가지고 나왔어. 너한테만 말하는 거야.\" 그리고 장소."));
            stage.View.Look(stage.Mark("table_br"), 1f, 50f);
            yield return Say("think", L("Taemin. Where do I tell him it is?", "태민이. 태민이한테는 어디라고 할까?"));
            yield return ChooseNamed("taeminplace", Places5.Select(p => new Answer(PlaceOffered(p), p == "home" ? 10 : 0)).ToArray());
            string his = Places5[choice];
            yield return Write("taemin", BaitFor("taemin", his), "22:21");
            yield return Say("think", L("And Ms. Seo?", "그럼 서 상담사님은?"));
            yield return ChooseNamed("seoplace", Places5.Select(p => new Answer(PlaceOffered(p), p == "home" && his != "home" ? 10 : 0)).ToArray());
            string hers = Places5[choice];
            yield return Write("seo", BaitFor("seo", hers), "22:22");
            flags["taeminplace"] = his;
            flags["seoplace"] = hers;
            flags["baitHome"] = his == "home" || hers == "home";
            flags["sameGate"] = his == hers;
            yield return Message("taemin", L("what did you take?? are you ok", "뭘 가져왔는데?? 너 괜찮아?"), "22:23");
            yield return Say(null, L("Taemin answers before you've put the phone down. \"what did you take?? are you ok\"", "폰을 내려놓기도 전에 태민이가 답한다. \"뭘 가져왔는데?? 너 괜찮아?\""));
            yield return Message("seo", L("That was brave, Mr. Han. Please don't touch it again, and tell nobody else. You have me for that.", "용감하셨네요, 한도윤 님. 이제 건드리지 마시고, 다른 분께는 말씀하지 마세요. 제가 있잖아요."), "22:25");
            yield return Say(null, L("Ms. Seo takes two minutes longer. \"That was brave, Mr. Han. Please tell nobody else. You have me for that.\"", "서 상담사는 2분 뒤에 답한다. \"용감하셨네요, 한도윤 님. 다른 분께는 말씀하지 마세요. 제가 있잖아요.\""));
            if (his == hers)
            {
                ev.See(oh.Face, 1f, StoryCamera.PersonFov);
                yield return Say("oh", L("The same gate for both? Then whoever comes, you won't know who sent them.", "두 사람 다 같은 문이야? 그럼 누가 와도 누가 말했는지 모르잖아."));
            }
        }

        // ---------------------------------------------------------------- 22:31 Jang is well informed

        IEnumerator HeRings()
        {
            Clock("22:31");
            Sfx.Play(Sfx.Buzz, 0.9f);
            bool same = Flag("sameGate");
            string his = (string)flags["taeminplace"];
            int before = choices.Count;
            yield return Call(StoryContent.JangRings(his, same));
            string who = L("\"Who told you that?\"", "\"누가 그래요?\"");
            if (heard > 1 && choices.Skip(before).Any(c => ((string)c).EndsWith(who)))
                flags["heardBoth"] = true;
            Sfx.Play(Sfx.Heart, 0.8f);
            stage.View.See(stage.Actor("oh").Face, 1f, StoryCamera.PersonFov);
            if (heard < 2)
            {
                yield return Say("think", L("I needn't hear the rest. He knew, ten minutes after I'd written it.", "더 들을 필요도 없다. 보낸 지 10분 만에 알고 있다."));
                yield return Say("oh", L("Then somebody's on the way. Get your coat.", "그럼 누가 오고 있겠네. 외투 입어."));
                yield break;
            }
            yield return Say("think", same
                ? L("Ten minutes. I've told two people in the whole world.", "10분. 세상에서 두 사람한테만 말했다.")
                : L("Ten minutes. I've told exactly one person in the whole world that it's there.", "10분. 거기 있다고 말한 사람은 세상에 딱 한 명이다."));
            yield return Say("oh", same ? L("So. One of the two. Or both.", "그래. 둘 중 하나. 아니면 둘 다.") : L("That was Taemin's gate.", "태민이 문이네."));
            if (Flag("heardBoth"))
            {
                yield return Say("oh", same ? L("He said \"twice\".", "두 번 들었다잖아.") : L("And he said two places.", "그리고 두 군데라고 했어."));
                yield return Say("think", L("Ms. Seo will have asked somebody for advice. She worries about me. ...She worries.", "서 상담사님은 누구한테 상의했을 거다. 나를 걱정하니까. …걱정하니까."));
            }
        }

        // ---------------------------------------------------------------- 22:40 somebody comes

        /// <summary>What he has been shown, and could not talk away.</summary>
        int shown;

        IEnumerator TheCatch()
        {
            var ev = stage.View;
            var taemin = stage.Actor("taemin_out");
            string where = (string)flags["taeminplace"];
            shown = 0;
            bar.SetBeats(StoryContent.Beats5(PlaceName(where)));
            bar.SetBeat(1);
            Vector3 locker = stage.Mark("locker_br") + new Vector3(0f, 0.55f, 0.3f);
            switch (where)
            {
                case "plant":
                    yield return Beat(2, StoryPlace.BreakDark, "eye_door_br", "door_br", () =>
                    {
                        stage.SetLunch(true);
                        ev.Cut(stage.BehindTheTable, locker, 60f);
                        music.SetTension(0.5f);
                    });
                    yield return Say(null, L("22:40. Manager Oh has gone to stand by the gate. You've put the light out, and you sit in the corner behind the table.", "22시 40분. 오 반장은 정문 쪽에 가 있다. 너는 불을 끄고 식탁 뒤 구석에 앉아 있다."));
                    boxWanted = false;
                    Sfx.Play(Sfx.RoomDoorOpen, 0.7f);
                    yield return new WaitForSeconds(0.7f);
                    taemin.Appear(stage.AtTheLockers, comingFrom: stage.Mark("taemin_door_br"), watching: locker);
                    taemin.Footfall = 0.6f;
                    yield return new WaitForSeconds(1.4f);
                    Sfx.Play(Sfx.LockerDoor, 0.7f);
                    yield return Say(null, L("He doesn't put the light on. He knows which locker is yours. He takes out the gloves one pair at a time, and lays them down tidily.", "불은 켜지 않는다. 네 사물함이 어느 것인지 안다. 장갑을 한 켤레씩 꺼내 가지런히 내려놓는다."));
                    break;
                case "home":
                    yield return Beat(2, StoryPlace.Night, "eye_room", "table", () =>
                    {
                        // It is on his wrist.
                        stage.Find("PROP_Watch").gameObject.SetActive(false);
                        stage.Actor("mom").Appear(stage.Mark("mom"), true, watching: stage.Mark("stove"));
                        stage.Actor("mom").Busy = true;
                        taemin.Appear(stage.SinkPlace, true, watching: stage.Mark("window") + Vector3.down * 0.8f);
                        ev.Cut(stage.Mark("eye_room"), stage.Mark("table") + Vector3.up * 0.3f, 62f);
                        music.SetTension(0.5f);
                    });
                    Sfx.Distant(Sfx.Kitchen, 0.7f, 2f);
                    if (Flag("arinWithMom"))
                        yield return Say(null, L("It's Arin who opens the door. She doesn't say a word. She only points at the kitchen.", "문은 아린이가 열어 준다. 아무 말 없이, 부엌만 가리킨다."));
                    yield return Say(null, L("Manager Oh drove the van as if it were on fire. Mom is at the stove, making ramyeon. And at the sink stands Taemin, with one arm in the rice up to the elbow.", "오 반장이 트럭을 미친 듯이 몰았다. 엄마는 라면을 끓이고 있다. 그리고 싱크대 앞에 태민이가 서 있다. 한쪽 팔을 팔꿈치까지 쌀통에 넣은 채로."));
                    yield return Say("mom", L("He's left his charger here somewhere, he says. I told him, you'll have something to eat first.", "충전기를 여기 어디 두고 갔대. 그래서 일단 뭐 좀 먹고 찾으라고 했지."));
                    break;
                default:
                    yield return Beat(2, StoryPlace.StreetNight, "eye_plates_str", "plates_str", () =>
                    {
                        taemin.Appear(stage.AtTheLetterboxes, true, watching: stage.Mark("plates_str"));
                        ev.Cut(stage.BehindHimInTheLane, stage.Mark("plates_str") + Vector3.down * 0.25f, 58f);
                        stage.HideVan();
                        music.SetTension(0.5f);
                    });
                    yield return Say(null, L("22:40. The lane is empty, the fourth floor dark. In front of the letterboxes stands somebody in a thin jacket, with one hand in number four.", "22시 40분. 골목은 비었고 4층은 깜깜하다. 우편함 앞에 얇은 점퍼를 입은 사람이 서서, 4층 우편함에 손을 넣고 있다."));
                    break;
            }
            yield return Say("think", L("Taemin.", "태민이."));
            string body = "taemin_out";
            yield return ChooseNamed("light5",
                new Answer(L("Say his name", "이름을 부른다")),
                new Answer(L("Wait, and make no sound", "숨죽이고 기다린다")));
            if (choice == 1)
            {
                flags["heardCall"] = true;
                Sfx.Play(Sfx.Buzz, 0.5f);
                yield return Say(null, L("His phone hums. He answers in a whisper, and he stands up straight to do it.", "태민이의 전화가 울린다. 속삭이듯 받으면서도 허리는 똑바로 편다."));
                yield return Say("taemin", L("Teacher? It isn't here. ...No. I've looked. ...Yes, Teacher.", "선생님? 여기 없어요. …네, 다 봤어요. …네, 선생님."), body: body);
                yield return Say(null, L("He puts the phone away. And then he notices that somebody has been breathing behind him.", "그가 전화를 집어넣는다. 그러고서야 등 뒤의 숨소리를 알아챈다."));
            }
            else
            {
                yield return Say("doyun", L("Taemin.", "태민아."));
            }
            stage.Actor("mom").Busy = false;
            if (where == "plant")
            {
                Sfx.Play(Sfx.Click, 0.9f);
                stage.PutTheLightOn();
            }
            taemin.Watch(null);
            ev.See(taemin.Face, 0.8f, StoryCamera.PersonFov);
            Sfx.Play(Sfx.Heart);
            yield return new WaitForSeconds(0.6f);
            yield return ThreeDenials(body, where);
        }

        /// <summary>He has three things to say for himself. What is true in them, Doyun knows better than he does.</summary>
        IEnumerator ThreeDenials(string body, string where)
        {
            // The first.
            yield return Say("taemin", where == "home"
                ? L("Hey. I left my charger here. That's all.", "어. 충전기를 두고 가서. 그게 다야.")
                : L("Hey. I was looking for my charger. That's all.", "어. 충전기 찾고 있었어. 그게 다야."), body: body);
            yield return Put(
                Flag("heardCall") ? (L("\"Who were you talking to just now?\"", "\"방금 누구랑 통화했어?\""), true) : default,
                (L("\"I told one person that something was here. You.\"", "\"여기 뭐가 있다고 딱 한 사람한테 말했어. 너한테.\""), !Flag("sameGate")),
                (L("\"You're lying.\"", "\"거짓말하지 마.\""), false));
            yield return Say(null, lastShown
                ? L("He opens his mouth, and nothing comes out of it. He looks at his hand as if it were somebody else's.", "입을 열지만 아무 말도 나오지 않는다. 남의 손을 보듯 자기 손을 내려다본다.")
                : Flag("sameGate") && choiceText == 1 ? L("\"Me and who else?\" he asks. And you've no answer, because there was somebody else.", "\"나 말고 또 누구한테?\" 그가 묻는다. 대답할 수가 없다. 한 명이 더 있었으니까.")
                : L("\"I'm not,\" he says. You can't do anything with that.", "\"아니야.\" 그가 말한다. 그 말로는 아무것도 할 수 없다."));

            // The second.
            yield return Say("taemin", L("They know everything, man. They know everything about everybody. Anybody could have told them.", "걔네는 다 알아. 누구 얘기든 다 안다고. 아무나 말했을 수도 있잖아."), body: body);
            yield return Put(
                (L("\"The hospital. You knew at five past seven. At ten to eight they knew.\"", "\"병원. 너는 7시 5분에 알았고, 그놈들은 7시 50분에 알았어.\""), true),
                (L("\"Only you knew about Arin's savings.\"", "\"아린이 저축은 너만 알고 있었어.\""), false),
                Flag("motherCall") ? (L("\"Somebody rang Mom as your mother. She wasn't from Busan.\"", "\"누가 너희 어머니인 척 엄마한테 전화했어. 부산 말을 안 쓰더래.\""), true) : default,
                Flag("askedJang") ? (L("\"'A nice boy. He's never once asked what it's for.'\"", "\"'착한 친구예요. 뭐에 쓰는지 한 번도 안 묻더라고요.'\""), true) : default);
            if (lastShown)
                yield return Say("taemin", L("...I never said your name. I wrote \"D.\" I thought that made it all right.", "…네 이름은 안 썼어. \"D\"라고만 썼어. 그럼 괜찮은 줄 알았어."), body: body);
            else
                yield return Say("taemin", L("No. You told me yourself, that counsellor asked you about it. \"For the form.\"", "아니지. 그 상담사도 물어봤다며. 서류에 필요하다고. 네가 그랬잖아."), body: body);

            // The third.
            yield return Say("taemin", L("I needed the money, all right? You of all people know what that's like.", "돈이 필요했어. 됐어? 그게 어떤 건지 너는 알잖아."), body: body);
            yield return ChooseNamed("deny3",
                new Answer(L("\"I do. I made three calls for them tonight. I know how kindly they ask.\"", "\"알아. 나도 오늘 밤에 그놈들 대신 전화를 세 통 걸었어. 얼마나 친절하게 시키는지 알아.\""), -10),
                new Answer(L("\"You sold my mother for it.\"", "\"그 돈 받고 우리 엄마를 팔았어.\""), 5),
                new Answer(L("\"Who's the Teacher?\"", "\"선생님이 누구야?\"")));
            bool full = choice == 0 && shown > 0;
            flags["taeminTold"] = full;
            flags["taeminHalf"] = !full;
            switch (choice)
            {
                case 0 when full:
                    yield return Say(null, L("He sits down where he is. He's shaking. You've known him for six years and you have never seen him cry.", "그가 그 자리에 주저앉는다. 떨고 있다. 6년을 알고 지냈는데, 우는 건 처음 본다."));
                    yield return Say("taemin", L("It was only questions. Every time it was only one more question.", "그냥 질문이었어. 매번 딱 하나만 더 물어보는 거였어."), body: body);
                    break;
                case 0:
                    yield return Say("taemin", L("...You too? Then don't ask me. You know I can't say.", "…너도? 그럼 묻지 마. 말 못 하는 거 알잖아."), body: body);
                    break;
                case 1:
                    yield return Say("taemin", L("I know what I did. You don't have to say it.", "내가 뭘 했는지 알아. 말 안 해 줘도 돼."), body: body);
                    yield return Say(null, L("It's true, and it shuts him up. He doesn't look at you again.", "맞는 말이다. 그리고 그 말에 그는 입을 닫는다. 다시는 너를 쳐다보지 않는다."));
                    break;
                default:
                    yield return Say("taemin", L("Don't. Please. Ask me anything else.", "그건 안 돼. 제발. 다른 건 다 물어봐."), body: body);
                    yield return Say(null, L("You've never heard anybody so afraid of such a friendly word.", "이렇게 다정한 말을 이렇게 무서워하는 사람은 처음 본다."));
                    break;
            }
            if (where == "home")
            {
                stage.Actor("mom").Watch(null);
                yield return Say("mom", L("Eat first, the two of you. Then you'll go and tell somebody.", "둘 다 일단 먹어. 먹고 나서 가서 다 말해."));
                yield return Say(null, L("She has put an egg in his. She always puts an egg in his.", "태민이 그릇에 계란을 넣어 놓았다. 늘 태민이 것에는 계란을 넣는다."));
            }

            IEnumerator Put(params (string text, bool right)[] what)
            {
                var all = what.Where(w => w.text != null).ToArray();
                yield return ChooseNamed("deny" + (++denials), all.Select(w => new Answer(w.text)).ToArray());
                lastShown = all[choice].right;
                choiceText = all[choice].text.Contains(L("one person", "딱 한 사람")) ? 1 : 0;
                if (lastShown)
                {
                    shown++;
                    Sfx.Play(Sfx.Clue, 0.7f);
                }
            }
        }

        bool lastShown;
        int choiceText, denials;

        // ---------------------------------------------------------------- 23:00 his locker

        IEnumerator NumberSeven()
        {
            var ev = stage.View;
            string where = (string)flags["taeminplace"];
            yield return Beat(3, StoryPlace.BreakNight, "eye_locker_br", "locker_br", () =>
            {
                stage.SetLunch(true);
                TaeminAndOh();
                music.SetTension(0.3f);
            });
            yield return Say(null, where == "plant"
                ? L("His own locker is two doors from yours. He gives you the key himself, and goes and sits down at the table.", "태민이의 사물함은 네 것에서 두 칸 옆이다. 그가 직접 열쇠를 내주고는 식탁에 가서 앉는다.")
                : L("He's come back to the plant with you. He hasn't said a word on the way. He gives you the key to his locker himself, and sits down at the table.", "태민이는 너를 따라 공장으로 왔다. 오는 내내 한마디도 하지 않았다. 직접 사물함 열쇠를 내주고는 식탁에 가서 앉는다."));
            Sfx.Play(Sfx.LockerDoor);
            stage.Swing("DOOR_TaeminLocker", true, 1f);
            yield return new WaitForSeconds(1.1f);
            var seen = new HashSet<string>();
            while (seen.Count < 3)
            {
                var spots = new List<Spot>();
                void See(string key, string thing, string prompt, System.Func<IEnumerator> act)
                {
                    if (!seen.Contains(key))
                        spots.Add(new Spot { key = key, thing = thing, prompt = prompt, act = () => Once(key, act) });
                }
                See("cash", "PROP_Cash", L("The envelope", "봉투"), Cash);
                See("vouchers", "PROP_Vouchers", L("The coffee vouchers", "커피 교환권"), Vouchers);
                See("notebook", "PROP_Notebook", L("The notebook", "공책"), Notebook);
                yield return LookAround("locker5", seen.Count > 0 ? L("That's enough", "이걸로 됐다") : null, "eye_locker_br", "locker_br", spots.ToArray());
                if (waitNow)
                    break;
            }
            yield return WhoIsTwo();

            IEnumerator Once(string key, System.Func<IEnumerator> act)
            {
                seen.Add(key);
                yield return act();
                ev.Move(stage.Mark("eye_locker_br"), stage.Mark("locker_br"), 0.9f, 54f);
                EnoughLooking();
            }

            IEnumerator Cash()
            {
                ev.Look(stage.Find("PROP_Cash").GetComponent<StoryProp>().Middle, 0.9f, 34f);
                flags["sawCash"] = true;
                yield return Say(null, L("Fifty-thousand-won notes, and none of them creased. He hasn't spent a single one.", "빳빳한 5만 원짜리들. 한 장도 쓰지 않았다."));
                yield return Say("taemin", L("Fifty thousand a family. They said it was market research. For a week I believed that.", "한 집에 5만 원. 시장조사라고 했어. 일주일은 진짜 그런 줄 알았어."), body: "taemin_seat");
            }

            IEnumerator Vouchers()
            {
                ev.Look(stage.Find("PROP_Vouchers").GetComponent<StoryProp>().Middle, 0.9f, 34f);
                flags["sawVouchers"] = true;
                if (Flag("sawCarVouchers"))
                {
                    yield return Say(null, L("Coffee vouchers, a whole stack, with a rubber band round it. You've seen exactly this stack before. It lay between two car seats.", "커피 교환권 한 뭉치가 고무줄로 묶여 있다. 똑같은 뭉치를 본 적이 있다. 어떤 차의 좌석 사이에서."));
                    yield return Say("think", L("\"Somebody hands them out at the centre.\" Of course. Him.", "\"센터에서 누가 나눠 주더라고요.\" 그래. 태민이였구나."));
                }
                else
                {
                    yield return Say(null, L("Coffee vouchers, a whole stack, with a rubber band round it. One for everybody who answers a voice survey.", "커피 교환권 한 뭉치가 고무줄로 묶여 있다. 음성 설문에 답한 사람마다 한 장씩."));
                    yield return Say("taemin", L("They come from upstairs. I only pass them on.", "위에서 내려오는 거야. 나는 전달만 하고."), body: "taemin_seat");
                }
            }

            IEnumerator Notebook()
            {
                ev.Look(stage.Find("PROP_Notebook").GetComponent<StoryProp>().Middle, 0.9f, 34f);
                flags["sawNotebook"] = true;
                Sfx.Play(Sfx.Paper);
                yield return Say(null, L("Addresses. Birthdays. Who is ill, and with what. On the last page today's date, and under it in capitals: 23:47, THE MOTHER, THE RECEIPT.", "주소. 생일. 누가 어디가 아픈지. 마지막 장에는 오늘 날짜가 있고, 그 밑에 크게 적혀 있다. 23시 47분, 어머니, 영수증."));
                Sfx.Play(Sfx.Heart);
                yield return Say("think", L("23:47.", "23시 47분."));
                if (Flag("taeminTold"))
                    yield return Say("taemin", L("I don't know what that means. I was told to remember it, in case somebody asks me to confirm.", "그건 나도 무슨 뜻인지 몰라. 확인 전화가 오면 그대로 말하라고만 했어."), body: "taemin_seat");
                else
                    yield return Say("taemin", L("Don't read that. Please.", "그건 읽지 마. 제발."), body: "taemin_seat");
            }
        }

        void TaeminAndOh()
        {
            stage.Actor("taemin_seat").Appear(stage.Mark("taemin_br"), true, facing: -90f, watching: stage.Mark("table_br"));
            stage.Actor("oh").Appear(stage.Mark("oh_br"), true, watching: stage.Mark("taemin_br") + Vector3.up);
        }

        IEnumerator WhoIsTwo()
        {
            var ev = stage.View;
            var taemin = stage.Actor("taemin_seat");
            var eye = stage.Mark("eye_night_br");
            ev.Move(eye, StoryCamera.Below(taemin.Face, eye), 1.3f, StoryCamera.PersonFov);
            taemin.Watch(null);
            if (Flag("taeminTold"))
            {
                yield return Say("taemin", L("I'm seven. Since September. And everything I told them, two already knew. Two was there before any of us.", "내가 7번이야. 9월부터. 그런데 내가 뭘 말해도 2번이 이미 다 알고 있었어. 2번은 우리 누구보다 먼저 있었대."), body: "taemin_seat");
                yield return Say("doyun", L("And who is two?", "2번이 누군데?"));
                yield return Say("taemin", L("You wouldn't believe me. Everybody likes the Teacher. You like the Teacher.", "말해도 안 믿을걸. 다들 선생님을 좋아해. 너도 좋아하고."), body: "taemin_seat");
            }
            else
            {
                yield return Say("taemin", L("I'll say it to the police. Not to you. You'd look at me like that.", "경찰한테 말할게. 너한테는 말고. 계속 그렇게 쳐다볼 거잖아."), body: "taemin_seat");
            }
            if (Flag("cameForward") && Flag("vanTold"))
            {
                flags["vanStopped"] = true;
                yield return Message("ryuphone", L("White van, 3052, stopped at Gaebong. Chairs, headsets, a whiteboard. No Jang. Where are you? Ryu", "흰 트럭 3052, 개봉동에서 잡았습니다. 의자, 헤드셋, 화이트보드. 장은 없음. 지금 어디십니까? 류"), "23:06");
                Chaos(-10, "the van was stopped");
                yield return Say(null, L("\"White van, 3052, stopped at Gaebong. Chairs, headsets, a whiteboard. No Jang.\" Because you told him before he asked.", "\"흰 트럭 3052, 개봉동에서 잡았습니다. 의자, 헤드셋, 화이트보드. 장은 없음.\" 묻기 전에 네가 먼저 말했기 때문이다."));
            }
            yield return Say("oh", L("Then let's go. I'll get the van keys.", "그럼 가자. 차 키 가져올게."));
        }

        // ---------------------------------------------------------------- 23:14 headlights

        IEnumerator Headlights()
        {
            var ev = stage.View;
            var seo = stage.Actor("seo_stand");
            var taemin = stage.Actor("taemin_seat");
            bar.SetBeats(StoryContent.Beats5(PlaceName((string)flags["taeminplace"]), true));
            Clock("23:14");
            Step(4);
            boxWanted = false;
            Sfx.Play(Sfx.CarArrives);
            ev.Move(stage.Mark("eye_night_br"), stage.Mark("window_br"), 1.3f, 50f);
            yield return Say(null, L("A light runs along the wall, from left to right, and goes out. Somebody has turned into the yard.", "불빛이 벽을 왼쪽에서 오른쪽으로 훑고 꺼진다. 누가 마당으로 차를 돌려 들어왔다."));
            yield return Say("oh", L("At this hour?", "이 시간에?"));
            boxWanted = false;
            Sfx.Play(Sfx.RoomDoorOpen);
            ev.Move(stage.Mark("eye_door_br"), stage.Mark("door_br"), 1f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(0.5f);
            Enter("seo_stand", "seo_br", "door_br");
            yield return new WaitForSeconds(1f);
            yield return Say("seo", L("There you are. Your mother said I'd find you here.", "여기 계셨네요. 어머님이 여기 있을 거라고 하시더라고요."), body: "seo_stand");
            yield return Say(null, Flag("formFound") || Flag("heardClock") || Flag("tagSeen")
                ? L("Ms. Seo, in her good navy coat, with snow on the shoulders. You're glad to see her. This time it takes you a moment.", "서 상담사다. 단정한 남색 코트 어깨에 눈이 앉아 있다. 반갑다. 그런데 이번에는 반갑기까지 조금 걸린다.")
                : L("Ms. Seo, in her good navy coat, with snow on the shoulders. You've never been so glad to see anybody.", "서 상담사다. 단정한 남색 코트 어깨에 눈이 앉아 있다. 누가 이렇게 반가운 건 처음이다."));
            string hers = (string)flags["seoplace"];
            if (!Flag("sameGate"))
            {
                flags["sawSign"] = true;
                yield return Say(null, hers switch
                {
                    "plant" => L("She looks round for a place to put her bag. Her eyes go along the lockers, one after the other, and stop at yours.", "가방 놓을 곳을 찾는 듯 주위를 둘러본다. 시선이 사물함을 하나씩 따라가다가 네 것에서 멈춘다."),
                    "home" => L("She takes off her gloves. Out of the left one falls a single grain of rice.", "장갑을 벗는다. 왼쪽 장갑에서 쌀알 하나가 떨어진다."),
                    _ => L("She takes off her gloves. The fingertips of the right one are brown with rust, the kind old letterboxes have.", "장갑을 벗는다. 오른쪽 장갑 손끝에 갈색 녹이 묻어 있다. 낡은 우편함에서 나오는 그런 녹이다."),
                });
            }
            seo.Watch(taemin.Face);
            yield return Say("seo", L("Mr. Kang. You're frozen through. Has anybody asked how you are?", "태민 씨. 꽁꽁 얼었네요. 괜찮냐고 물어봐 준 사람 있어요?"), body: "seo_stand");
            boxWanted = false;
            Sfx.Play(Sfx.Chair, 0.9f);
            taemin.Leave(true);
            var up = stage.Actor("taemin_out");
            up.Appear(stage.BesideHisChair, true, watching: seo.Face);
            ev.Move(stage.Mark("eye_night_br"), StoryCamera.Below(up.Face, stage.Mark("eye_night_br")), 0.7f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(0.5f);
            yield return Say(null, L("Taemin is on his feet so quickly that his chair scrapes across the floor. All the colour has gone out of his face.", "태민이가 벌떡 일어선다. 의자가 바닥을 긁는다. 얼굴에서 핏기가 싹 가셨다."));
            ev.Move(stage.Mark("eye_door_br"), StoryCamera.Below(seo.Face, stage.Mark("eye_door_br")), 1f, StoryCamera.PersonFov);
            seo.Watch(null);
            yield return ChooseNamed("seo5",
                new Answer(L("\"How do you know his name?\"", "\"태민이 이름은 어떻게 아세요?\""), -5),
                new Answer(L("\"I'm so glad you're here.\"", "\"와 주셔서 정말 다행이에요.\"")));
            if (choice == 0)
            {
                flags["askedName"] = true;
                yield return Say("seo", L("From you, Mr. Han. The third of November, you talked about him for a quarter of an hour. I write everything down, you know that.", "한도윤 님한테 들었죠. 11월 3일에요. 15분이나 얘기하셨잖아요. 저 다 적어 두는 거 아시죠?"), body: "seo_stand");
                yield return Say("think", L("Did I? I must have. She'd know.", "내가 그랬나? 그랬겠지. 나보다 잘 기억하는 분이니까."));
            }
            else
            {
                yield return Say("seo", L("I know. You've been carrying this all by yourself, all day.", "알아요. 하루 종일 혼자 다 짊어지고 계셨잖아요."), body: "seo_stand");
            }
            yield return Say("seo", L("He wants to go to the police, doesn't he? Let me drive him. They know me there. And you go home to your mother.", "경찰서 가려는 거죠? 제가 태워다 드릴게요. 거기 제가 아는 분들이 있어요. 도윤 님은 어머님께 가 보시고요."), body: "seo_stand");
        }

        // ---------------------------------------------------------------- 23:17 who drives?

        IEnumerator WhoDrives()
        {
            var ev = stage.View;
            var taemin = stage.Actor("taemin_out");
            taemin.Watch(null);
            ev.Move(stage.Mark("eye_night_br"), StoryCamera.Below(taemin.Face, stage.Mark("eye_night_br")), 1f, StoryCamera.PersonFov);
            yield return Say("taemin", L("Doyun-ah. If I don't ring you, it isn't because I forgot.", "도윤아. 내가 전화 안 하면, 까먹어서 그런 거 아니다."), body: "taemin_out");
            yield return ChooseNamed("drive5",
                new Answer(L("\"Thank you. That would help a lot.\"", "\"감사합니다. 그럼 정말 큰 도움이 돼요.\"")),
                new Answer(L("\"Manager Oh will drive him.\"", "\"오 반장님이 태워다 주실 거예요.\"")),
                new Answer(L("\"Then I'm coming too.\"", "\"그럼 저도 같이 갈게요.\"")));
            string way = new[] { "seo", "oh", "too" }[choice];
            flags["drive5"] = way;
            switch (way)
            {
                case "seo":
                    yield return Say("seo", L("Of course. Come along, Mr. Kang. It's warm in the car.", "그럼요. 가요, 태민 씨. 차 안은 따뜻해요."), body: "seo_stand");
                    Leave("seo_stand");
                    Leave("taemin_out");
                    ev.Move(stage.Mark("eye_night_br"), stage.Mark("window_br"), 1.2f, 50f);
                    Sfx.Play(Sfx.VanLeaves, 0.7f);
                    yield return Say(null, L("The light runs along the wall again, the other way. On the table stands his tea. He hasn't drunk any of it.", "불빛이 이번엔 반대쪽으로 벽을 훑고 지나간다. 식탁에는 태민이의 차가 그대로 남아 있다."));
                    break;
                case "oh":
                    yield return Say("seo", L("Even better. Then I needn't worry. Good night, Mr. Han.", "그게 더 낫겠네요. 그럼 안심이에요. 들어가세요, 한도윤 님."), body: "seo_stand");
                    Leave("seo_stand");
                    Leave("taemin_out");
                    Leave("oh");
                    yield return Dark("23:35", "", () => ev.Cut(stage.Mark("eye_night_br"), stage.Mark("window_br"), 50f));
                    Sfx.Play(Sfx.Buzz, 0.8f);
                    yield return Say("ohphone", L("Doyun-ah. At the lights by the bridge he got out. A lady's car had pulled up beside us, and he just got in. As if he'd been called.", "도윤아. 다리 앞 신호등에서 태민이가 내렸어. 옆에 여자 차가 하나 서니까 그냥 타더라고. 누가 부르기라도 한 것처럼."));
                    yield return Say("ohphone", L("A nice car. One of those pine trees on the mirror.", "좋은 차던데. 거울에 소나무 방향제 달린 거."));
                    Sfx.Play(Sfx.Heart);
                    break;
                default:
                    yield return InHerCarWithHim();
                    break;
            }
        }

        IEnumerator InHerCarWithHim()
        {
            var ev = stage.View;
            StoryActor seo = null, taemin = null;
            Sfx.StopAmbience();
            yield return Dark("23:19", "", () =>
            {
                stage.Go(StoryPlace.CarNight);
                seo = SeoAtTheWheel();
                taemin = stage.Actor("taemin_seat");
                taemin.Appear(stage.Mark("back_car"), true, facing: -90f, watching: stage.Mark("car_road"));
                ev.Cut(stage.Mark("eye_car"), stage.Mark("car"), 62f);
            }, 1f);
            Sfx.Ambience(Bed(StoryPlace.CarNight));
            yield return Say(null, L("Pine, and old paper. She has given Taemin the blanket from the back seat. She drives carefully, both hands on the wheel.", "솔향과 묵은 종이 냄새. 서 상담사가 뒷좌석의 담요를 태민이에게 건네주었다. 두 손으로 핸들을 잡고 조심조심 운전한다."));
            taemin.Watch(null);
            ev.Move(stage.Mark("eye_back_car"), StoryCamera.Below(taemin.Face, stage.Mark("eye_back_car")), 1.2f, 56f);
            yield return Say(null, L("You turn round to him. He's looking at the little box on the back seat, at the names on it. Then at you. He shakes his head, once.", "뒤를 돌아본다. 태민이는 옆자리의 상자를, 거기 적힌 이름들을 보고 있다. 그러다 너를 본다. 딱 한 번 고개를 젓는다."));
            ev.Move(stage.Mark("eye_car"), StoryCamera.Below(seo.Face, stage.Mark("eye_car")), 1f, StoryCamera.PersonFov);
            yield return Say("seo", L("He's shaking, the poor thing. Mr. Han, would you get us something hot? There's a shop open at the corner.", "태민 씨가 많이 떠네요. 한도윤 님, 따뜻한 것 좀 사다 주실래요? 저기 모퉁이 가게가 열려 있어요."), body: "seo_seat");
            Sfx.StopAmbience();
            yield return Dark("23:31", "", () =>
            {
                stage.Go(StoryPlace.StreetNight);
                stage.HideVan();
                ev.Cut(stage.Mark("eye_lane_str"), stage.Mark("lane_str"), 60f);
            }, 1f);
            Sfx.Ambience(Bed(StoryPlace.StreetNight));
            yield return Say(null, L("You come out with three cans of hot coffee. Where the car stood there's a dry patch in the snow, and it's already turning white.", "따뜻한 캔 커피 세 개를 들고 나온다. 차가 서 있던 자리만 눈이 없고, 그 자리도 벌써 하얘지고 있다."));
            Sfx.Play(Sfx.Heart);
            yield return Say("think", L("She's gone to look for a place to park. That's all. That's all it is.", "주차할 데를 찾으러 간 거다. 그것뿐이다. 그것뿐일 거다."));
        }

        /// <summary>She drives, by day or by night.</summary>
        StoryActor SeoAtTheWheel()
        {
            var seo = stage.Actor("seo_seat");
            var seat = stage.Mark("seo_car");
            seat.y = 0f;
            seo.Appear(seat, true, facing: -90f, watching: stage.Mark("car_road"));
            return seo;
        }

        // ---------------------------------------------------------------- 23:41, and 23:47

        IEnumerator ThirteenMinutesTo()
        {
            var ev = stage.View;
            Clock("23:41");
            Sfx.Play(Sfx.Buzz, 0.9f);
            music.SetTension(0.8f);
            yield return Call(StoryContent.TheWrongWay());
            music.Stop(2f);
            if (heard < 5)
            {
                // He hung up before she spoke to him: she says it in writing.
                yield return Message("taemin", L("Mr. Han? You should be in bed. I heard you had a hard day.", "한도윤 님? 주무셔야죠. 오늘 힘든 하루였다고 들었어요."), "23:44");
                yield return Say(null, L("\"Mr. Han? You should be in bed. I heard you had a hard day.\" It comes from Taemin's phone. Taemin has never in his life called you Mr. Han.", "\"한도윤 님? 주무셔야죠. 오늘 힘든 하루였다고 들었어요.\" 태민이 폰에서 온 문자다. 태민이가 너를 '한도윤 님'이라고 부른 적은 평생 한 번도 없다."));
            }
            Sfx.Play(Sfx.Heart);
            yield return Say("think", L("\"I heard you had a hard day.\" She wrote that to me once. At 23:44, on a night that hasn't happened.", "\"오늘 힘든 하루였다고 들었어요.\" 그 말을 나한테 쓴 적이 있다. 23시 44분에. 아직 일어나지도 않은 밤에."));
            if (Flag("taeminTold"))
                yield return Say("think", L("Everybody likes the Teacher.", "다들 선생님을 좋아한다."));
            else if (heard >= 3)
                yield return Say("think", L("Teacher, he called her.", "선생님이라고 불렀다."));
            yield return Say("think", Flag("minutes41") || Flag("voiceStick")
                ? L("The third of November. Press hard, please. Forty-one minutes. And tangerines on the table, because I'd told her about Dad.", "11월 3일. 꾹 눌러 주세요. 41분. 그리고 탁자 위의 귤. 내가 아버지 얘기를 했으니까.")
                : L("The third of November. Press hard, please. And tangerines on the table, because I'd told her about Dad.", "11월 3일. 꾹 눌러 주세요. 그리고 탁자 위의 귤. 내가 아버지 얘기를 했으니까."));
            yield return Say(null, L("You gave it to her yourself. All of it. And you thanked her.", "전부 네가 직접 준 것이다. 그러고는 고맙다고까지 했다."));
            Clock("23:47");
            if (Flag("momReady"))
            {
                Sfx.Play(Sfx.Buzz, 0.8f);
                yield return Say("momphone", L("Doyun-ah? You rang me just now, and you were crying. So I hung up. And now I'm ringing you. Is this you?", "도윤아? 방금 네가 울면서 전화했어. 그래서 끊었어. 그리고 엄마가 다시 거는 거야. 이번엔 너 맞니?"));
                yield return Say("doyun", L("This is me, Mom. That wasn't.", "이번엔 나야, 엄마. 아까 그건 아니고."));
                Chaos(-15, "Mom hung up and rang back");
                yield return Say("think", L("Mom is safe. She did that by herself. But nobody is sitting beside Taemin.", "엄마는 무사하다. 엄마가 스스로 해냈다. 하지만 태민이 옆에는 아무도 없다."));
            }
            else if (Flag("arinWithMom"))
            {
                yield return Say(null, L("You ring home. Busy. You ring Arin.", "집에 전화한다. 통화 중이다. 아린이에게 건다."));
                yield return Say("arinphone", L("Doyun-ah? ...But your mother's on the phone. With you.", "도윤아? …어머니 지금 통화 중이신데. 너랑."));
                Sfx.Play(Sfx.Heart);
                Chaos(5, "the copy rang Mom");
                yield return Say("doyun", L("Take it off her. Arin, take the phone off her!", "전화 뺏어. 아린아, 그 전화 뺏어!"));
            }
            else
            {
                flags["momBusy"] = true;
                yield return Say(null, L("You ring home. Busy. You ring again. Busy.", "집에 전화한다. 통화 중이다. 다시 건다. 통화 중이다."));
                Sfx.Play(Sfx.Heart);
                Chaos(10, "the copy rang Mom");
                yield return Say("think", Flag("sawNotebook")
                    ? L("The mother. The receipt. Somebody is talking to her in my voice, and Siwoo is fast asleep.", "어머니. 영수증. 누가 내 목소리로 엄마한테 말하고 있다. 시우는 자고 있을 시간이다.")
                    : L("At this hour. Somebody is talking to her, and I can guess in whose voice.", "이 시간에. 누가 엄마랑 통화하고 있다. 누구 목소리인지도 짐작이 간다."));
            }
            // The minute it happens in: the watch stops before it is over.
            yield return ArmUp("23:47:52");
            stage.Ticked += TickAloud;
            yield return new WaitForSeconds(6.6f);
            stage.Ticked -= TickAloud;
            stage.SetWristSpeed(0f);
            stage.Frozen = true;
            Sfx.Hush();
            yield return new WaitForSeconds(1f);
            yield return Say(null, L("The second hand stops.", "초침이 멈춘다."));
            yield return Say("think", Flag("momReady")
                ? L("Not because of Mom. Because of Taemin, and because I let her in.", "엄마 때문이 아니다. 태민이 때문이고, 내가 그 사람을 들였기 때문이다.")
                : L("Not only because of Mom. Because of both of them, and because I let her in.", "엄마 때문만이 아니다. 두 사람 다 때문이고, 내가 그 사람을 들였기 때문이다."));
            stage.SetWristSpeed(-60f);
            yield return Rewind(23 * 60 + 47, 23 * 60 + 10, new[]
            {
                L("Ten past eleven. The wall is still dark.", "23시 10분. 벽은 아직 어둡다."),
                L("In four minutes she'll turn into the yard.", "4분 뒤면 그 사람이 마당으로 들어온다."),
            }, () =>
            {
                stage.LowerWatch();
                stage.Go(StoryPlace.BreakNight);
                stage.SetLunch(true);
                TaeminAndOh();
                stage.View.Cut(stage.Mark("eye_night_br"), stage.Mark("window_br"), 50f);
                music.Play(calmLoop, null, 2f);
                Sfx.Ambience(Bed(StoryPlace.BreakNight));
            }, stuck: true);
        }

        // ---------------------------------------------------------------- how it went

        void EndSourceSeven()
        {
            Log("end");
            StoryPast.Keep(5, FlagNames(), $"question_{question},his_{flags["taeminplace"]},hers_{flags["seoplace"]}" + (ransomLost > 0 ? $",lost_{ransomLost}" : ""));
            bool first = Flag("cameForward");
            int missed = int.Parse((string)flags["boardMissed"]);
            string his = PlaceName((string)flags["taeminplace"]), hers = PlaceName((string)flags["seoplace"]);
            var helped = new List<string>();
            if (Flag("hayoungWitness") || Flag("hayoungLate"))
                helped.Add(L("Hayoung", "하영"));
            if (Flag("motherCall"))
                helped.Add(L("Mom", "엄마"));
            if (Flag("stopped5") || Flag("arinWithMom") && !Flag("arinHome"))
                helped.Add(L("Arin", "아린"));
            if (Flag("formsLady"))
                helped.Add(L("Mr. Baek", "백상호 씨"));
            if (Flag("namesRung"))
                helped.Add(L("31 names", "서른한 명"));
            if (Flag("formFound"))
                helped.Add(L("your own papers", "내가 서명한 서류"));
            if (Flag("heardClock"))
                helped.Add(L("a clock", "시계 소리"));
            if (Flag("tagSeen"))
                helped.Add(L("your keys", "내 열쇠"));
            var stats = new List<(string, string, string)>
            {
                (L("Chaos", "혼란"), $"{chaos} / 100", Flag("ohKnows")
                    ? L("You told Manager Oh everything. He didn't say much. He sat down beside you.", "오 반장에게 전부 말했다. 그는 별말 없이 옆에 앉았다.")
                    : L("You told Manager Oh half. He could tell, and helped you anyway.", "오 반장에게는 절반만 말했다. 그는 알면서도 도와주었다.")),
                (L("21:24, the lease", "21시 24분 계약서"), first ? L("You told them first", "먼저 말함") : Flag("anonymous5") ? L("A call without a name", "이름 없는 신고") : L("You kept it to yourself", "혼자만 알고 있음"), first
                    ? L("If you've been used, go to the police before they come to you. It counts for a great deal.", "이용당했다면, 경찰이 찾아오기 전에 먼저 찾아가자. 결과가 크게 달라진다.")
                    : L("Whoever has been used and says so first is believed sooner. Whoever waits is a suspect.", "이용당했다면 먼저 말하는 쪽을 더 믿어 준다. 기다리면 용의자가 된다.")),
                (L("The red letter", "빨간 독촉장"), L("Two names left", "남은 이름 둘"), missed == 0
                    ? L("You crossed out the others at the first try.", "나머지는 모두 한 번에 지웠다.")
                    : L("Whoever can't have known one thing is out. It works on suspicions of every kind.", "하나라도 알 수 없었던 사람은 지운다. 어떤 의심에든 쓸 수 있는 방법이다.")),
                (L("The two gates", "두 개의 문"), Flag("sameGate") ? L($"Both: {his}", $"둘 다: {his}") : L($"{his} / {hers}", $"{his} / {hers}"), Flag("sameGate")
                    ? L("The same story for both can't tell you who passed it on.", "둘에게 같은 말을 하면, 누가 옮겼는지 알 수 없다.")
                    : L("Two people, two stories. The one that comes back to you has a name on it.", "두 사람에게 두 가지 이야기. 돌아온 이야기에는 이름이 붙어 있다.")),
                (L("22:40, Taemin", "22시 40분 태민"), Flag("taeminTold") ? L("He told you", "털어놓음") : L("He told you half", "절반만 말함"), Flag("taeminTold")
                    ? L("You said \"me too\" first.", "네가 먼저 \"나도\"라고 말했다.")
                    : L("\"Just one more question.\" That's how somebody is bought for 50,000 won.", "\"딱 하나만 더.\" 사람은 그렇게 5만 원에 팔린다.")),
                (L("Half an hour", "30분 동안"), helped.Count == 0 ? L("Tea", "차 한 잔") : string.Join(", ", helped), Flag("momReady")
                    ? L("Mom hung up on your voice, and rang you back. That works however good the copy is.", "엄마는 네 목소리를 끊고, 다시 걸었다. 복제가 아무리 똑같아도 통하는 규칙이다.")
                    : L("A rule for the family: hang up, and ring back on the number you know.", "가족끼리 정해 둘 규칙: 일단 끊고, 아는 번호로 다시 건다.")),
            };
            minutes = Mathf.Round((Time.realtimeSinceStartup - startedAt) / 6f) / 10f;
            var end = new StoryEndCard(L("CHAPTER 5: SOURCE 7", "5장 7번 제보"), L("It is 23:10. The yard is still empty.", "23시 10분. 마당은 아직 비어 있다."),
                                       L("Chapter 6 starts here, and it is the last one. Four minutes until she comes in.", "6장은 여기에서 시작한다. 마지막 장이다. 들어오기까지 4분."),
                                       stats, () => SaveResults(true), Again, ToMenu, NextChapter, 6);
            ui.ShowCard(end.Root);
            SaveResults(false);
            Report("end", Results());
            PlaytestLog.Log("story5_end", chaos.ToString(), string.Join(",", FlagNames()));
        }
    }
}
