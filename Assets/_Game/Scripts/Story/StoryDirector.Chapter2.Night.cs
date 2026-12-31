using System;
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
    /// Chapter 2, side B: he hung up on the prosecutor, so the prosecutor called his mother. The search on the night bus,
    /// the door she will not open, and, for both sides, the minute after 23:47 and how the chapter ends.
    /// </summary>
    public partial class StoryDirector
    {
        /// <summary>When Mom gets up for water, and the latest he is at her door whatever he did on the way.</summary>
        const float MomFalls = 23 * 60 + 47, LatestAtDoor = 23 * 60 + 30;
        /// <summary>What a call costs him on the night bus, and what each thing he says at her door does.</summary>
        const float CallMinutes = 10f, DoorMinutes = 15f;

        /// <summary>When he stood at door 304, and when it opened (0: it never did).</summary>
        float foundAt, openedAt;

        // ---------------------------------------------------------------- 16:50 the plant, empty
        IEnumerator WhereIsMom()
        {
            var ev = stage.View;
            yield return Beat(4, StoryPlace.PlantLate, "eye_late", "late", () => music.Play(calmLoop, tenseLoop, 1.5f));
            yield return Say(null, L("Taemin was meant to cover for you. He left at one, without a word to anybody.", "태민이가 대신 봐 주기로 했었다. 그런데 1시에 아무 말도 없이 나갔다."));
            if (Flag("toldMom"))
                yield return Call(StoryContent.SiwooMissesMom());
            else
                yield return Call(StoryContent.HospitalMissesMom());
            if (heard == 0)
                yield return Say("think", L("Mom never got there. I should have let them finish.", "엄마가 병원에 없다. 끝까지 들을걸."));
            yield return Say("think", L("Someone who listens.", "말을 들어 줄 사람."));
            Sfx.Play(Sfx.Heart, 0.8f);
            music.SetTension(0.5f);
            yield return Message("mom", L("Doyun-ah, I'm staying at a friend's tonight. The trains are loud but the room is warm. Don't look for me. Eat something.", "도윤아, 엄마 오늘 친구 집에서 잔다. 기차 소리가 시끄럽지만 방은 따뜻해. 찾지 말고 밥 챙겨 먹어."), "16:58");
            ev.Look(stage.Mark("sun"), 1.8f);
            yield return Say("think", L("Mom has no friend who lives by the tracks.", "엄마한테 철길 옆에 사는 친구는 없다."));
            yield return Say(null, L("You run. The market, the church, the park, home. Nobody has seen her.", "뛰어나간다. 시장, 성당, 공원, 집. 엄마를 본 사람은 없다."));
            yield return NightBus();
            yield return Door304();
        }

        // ---------------------------------------------------------------- 21:00 the night bus: find her before 23:47

        /// <summary>
        /// He calls whom he likes and gets off where he likes. Every call costs ten minutes and every way more; the room is
        /// known from the Roma's front desk, from Arin once she has run there, or from the real police after an hour.
        /// </summary>
        IEnumerator NightBus()
        {
            yield return Beat(5, StoryPlace.Bus, "eye_bus", "bus", () => music.SetTension(0.6f));
            yield return Say(null, L("21:00, the night bus. At 23:47 she gets up for water, wherever she is.", "21시, 밤 버스. 23시 47분이면 엄마는 어디에 있든 물을 마시러 일어난다."));
            boxWanted = false;
            stage.View.Look(stage.Mark("bus_window"), 1.6f);
            var search = new SearchSheet(L("21:00, on the night bus", "21:00 밤 버스 안"), L("Find Mom before 23:47. Every call costs ten minutes.", "23시 47분 전에 엄마를 찾자. 전화 한 통에 10분이 간다."));
            ui.AddOverlay(search.Root);
            var people = new List<StoryContent.SearchContact>();
            var places = new List<StoryContent.SearchPlace>();
            HashSet<string> made = new HashSet<string>(), been = new HashSet<string>();
            string at = "bus", going = null, room = null;
            StoryContent.SearchContact calling = null;
            float now = 21 * 60f, arinThere = -1f, traced = -1f, thinking = 0f;
            bool desperate = false;

            void Know(params string[] keys)
            {
                foreach (string key in keys)
                    if (people.All(p => p.key != key))
                        people.Add(StoryContent.SearchFor(key));
                ui.PhoneView.AllowCalls(people.Select(p => p.contact).ToList(), contact => Ring(people.Find(p => p.contact == contact)));
            }
            void See(params string[] keys)
            {
                foreach (string key in keys)
                    if (!been.Contains(key) && places.All(p => p.key != key))
                        places.Add(StoryContent.PlaceFor(key));
                List();
            }
            // To the first place from the bus; between the three motels it is a few streets; Bucheon is another city.
            int Way(StoryContent.SearchPlace p) => at == "bus" ? p.first : at == "bucheon" ? 60 : p.later;
            void List() => search.SetPlaces(places.Select(p => (p.name, p.where, Loc.F("{0} min", Way(p)), (Action)(() => Go(p.key)))).ToList());
            void Go(string key)
            {
                if (going == null && !director.IsBusy)
                    going = key;
            }
            void Ring(StoryContent.SearchContact who)
            {
                if (who == null || calling != null || going != null || director.IsBusy)
                    return;
                calling = who;
                heard = 0;
                Log("dial", who.key);
                Report("search:dial:" + who.key);
                search.SetBusy(true);
                director.StartOutgoing(who.call);
            }
            void Pass(float minutes)
            {
                // It waits for him there: at half past eleven the night stands still until he is at her door.
                now = Mathf.Min(now + minutes, LatestAtDoor);
                GameClock.Set(now);
                search.SetTime(GameClock.Now, Mathf.CeilToInt(MomFalls - now));
            }

            ended = null;
            Know("mom", "siwoo", Flag("app") ? "police_app" : "police");
            Pass(0f);
            ui.PhoneView.Raise(true);
            ui.PhoneView.OpenApp<ContactsApp>();
            Report("search");
            visit = null;
            music.SetTension(0.7f);
            while (true)
            {
                // The night goes on while he thinks, too: a minute every eight seconds.
                if (!director.IsBusy && calling == null)
                    thinking += Time.deltaTime;
                if (thinking >= 2f)
                {
                    Pass(thinking / 8f);
                    thinking = 0f;
                }
                if (visit != null)
                {
                    string whom = visit.StartsWith("call:") ? visit.Substring(5) : null;
                    if (whom == null && places.Any(p => p.key == visit))
                        Go(visit);
                    else
                        Ring(people.Find(p => p.key == (whom ?? visit)));
                    visit = null;
                }
                if (!ui.ModalOpen && !ui.Typing && calling == null)
                {
                    int key = Digit();
                    if (key >= 0 && key < people.Count)
                        Ring(people[key]);
                }
                if (calling != null && ended != null)
                {
                    // Hung up, or said: the minutes are gone either way.
                    var who = calling;
                    calling = null;
                    ended = null;
                    director.Finish();
                    search.SetBusy(false);
                    Pass(CallMinutes);
                    bool first = heard > 0 && made.Add(who.key);
                    if (heard > 0)
                    {
                        if (first)
                            search.Add(who.contact.name, who.outcome, who.key == "roma" ? "good" : who.key is "siwoo" or "police" or "arin" ? "told" : null);
                        switch (who.key)
                        {
                            case "siwoo":
                                flags["siwooKnows"] = true;
                                Know("arin", "haneul", "prince", "roma");
                                See("haneul", "prince", "roma");
                                if (room == null)
                                    search.SetStatus(L("Three motels near Daerim Station. Arin lives two stops from there.", "대림역 근처 모텔 세 곳. 아린이네 집이 두 정거장 거리다."));
                                Sfx.Play(Sfx.Clue, 0.6f);
                                break;
                            case "police":
                                flags["calledPolice"] = true;
                                if (traced < 0f)
                                    traced = now + 50f;
                                break;
                            case "police_app":
                                flags["falsePolice"] = true;
                                See("bucheon");
                                if (room == null)
                                    search.SetStatus(L("They found her in ten minutes. Bucheon.", "10분 만에 찾았다고 한다. 부천."));
                                break;
                            case "arin":
                                flags["toldArin"] = true;
                                if (first)
                                    Chaos(-10, "told Arin");
                                if (arinThere < 0f)
                                    arinThere = now + 20f;
                                break;
                            case "roma":
                                room = "roma";
                                break;
                        }
                    }
                    heard = 0;
                    // Now, with the numbers this call gave him: the list is made when the app opens.
                    ui.PhoneView.OpenApp<ContactsApp>();
                    Report("search");
                }
                if (calling == null && room == null)
                {
                    // What others find out for him.
                    if (arinThere > 0f && now >= arinThere)
                    {
                        room = "arin";
                        yield return Message("arin", L("She's here! Roma Motel, by the tracks. Room 304. She won't open for me. Hurry.", "여기 계셔! 철길 옆 로마모텔, 304호. 나한텐 문을 안 열어 주셔. 빨리 와."), GameClock.Now);
                    }
                    else if (traced > 0f && now >= traced)
                    {
                        room = "police";
                        Thread("police", L("Police", "경찰"), "av_st_police");
                        yield return Message("police", L("Police. The phone is at Roma Motel, by the railway near Daerim Station. An officer is on the way.", "경찰입니다. 휴대폰 위치는 대림역 철길 옆 로마모텔입니다. 경찰관이 가고 있습니다."), GameClock.Now);
                    }
                    else if (!desperate && now >= 23 * 60f - 20f && going == null)
                    {
                        // Whoever is lost by now is helped by Siwoo, who has not sat still either.
                        desperate = true;
                        room = "siwoo";
                        yield return Message("siwoo", L("Hyung!! I rang every motel by the tracks. Roma Motel, room 304. Go, go!", "형!! 철길 옆 모텔에 다 전화해 봤어. 로마모텔 304호래. 빨리!"), GameClock.Now);
                    }
                    if (room != null)
                    {
                        See("roma");
                        search.Add(L("Roma Motel", "로마모텔"), L("room 304!", "304호!"), "good");
                    }
                }
                if (room != null && !toldRoom)
                {
                    toldRoom = true;
                    Sfx.Play(Sfx.Success, 0.6f);
                    search.SetStatus(L("Room 304 at the Roma Motel. Go.", "로마모텔 304호. 가자."), "good");
                    Report("search");
                }
                if (going != null)
                {
                    var place = places.Find(p => p.key == going);
                    going = null;
                    int way = Way(place);
                    at = place.key;
                    search.SetBusy(true);
                    PutPhoneAway();
                    float arrive = Mathf.Max(now, Mathf.Min(now + way, place.key == "roma" ? LatestAtDoor : LatestAtDoor - 25f));
                    Log("goes", $"{place.key} {way}");
                    yield return Dark(GameClock.Format(arrive), place.name, () =>
                    {
                        search.Root.Hide(true);
                        Sfx.Play(Sfx.Footstep, 1.2f);
                    }, 1f);
                    now = arrive;
                    if (place.key == "roma")
                        break;
                    search.Root.Hide(false);
                    places.Remove(place);
                    been.Add(place.key);
                    if (place.key == "bucheon")
                    {
                        Chaos(10, "sent to Bucheon");
                        flags["bucheon"] = true;
                        search.Add(place.name, L("nobody there had called you.", "거기서 전화한 사람은 없었다."));
                        search.SetStatus(L("The station in Bucheon has never heard of her. That was not the police.", "부천 경찰서는 엄마 이름도 모른다. 그건 경찰이 아니었다."), "bad");
                    }
                    else
                    {
                        search.Add(place.name, L("she isn't there.", "여기엔 없다."));
                    }
                    List();
                    search.SetBusy(false);
                    Pass(0f);
                    ui.PhoneView.Raise(true);
                    ui.PhoneView.OpenApp<ContactsApp>();
                    Report("search");
                }
                yield return null;
            }
            ui.PhoneView.AllowCalls(null, null);
            search.Root.RemoveFromHierarchy();
            toldRoom = false;
            foundAt = now;
            flags["foundAt"] = GameClock.Format(foundAt);
            flags["foundBy"] = room ?? "himself";
            Log("search_end", $"{GameClock.Format(foundAt)} {room ?? "himself"}");
        }

        bool toldRoom;

        // ---------------------------------------------------------------- the door of 304, from outside
        IEnumerator Door304()
        {
            var ev = stage.View;
            bar.SetBeats(StoryContent.Beats2(false, GameClock.Format(foundAt)));
            yield return Beat(6, StoryPlace.MotelNight, "eye_corr", "corr_east", () =>
            {
                stage.SetGlow(304, true);
                music.SetTension(0.55f);
            });
            if ((string)flags["foundBy"] == "himself")
                yield return Say(null, L("The woman at the desk looks at you for a moment. \"304,\" she says. \"Hurry.\"", "프런트의 아주머니가 잠깐 네 얼굴을 본다. \"304호.\" 그가 말한다. \"얼른 가 봐요.\""));
            if (Flag("toldArin"))
                yield return Say(null, L("Arin is on the stairs, out of breath. \"Go on up. I'll get them to find the key.\"", "계단에서 아린이가 숨을 몰아쉰다. \"먼저 올라가. 나는 열쇠 찾아 달라고 할게.\""));
            yield return Walk("eye_door304", "door304", 1.5f, 3);
            yield return Say(null, L("Room 304. Light under the door, and a man's voice, very low, from a phone.", "304호. 문 밑으로 불빛이 샌다. 전화기에서 남자의 낮은 목소리가 들린다."));
            Sfx.Play(Sfx.Knock);
            yield return new WaitForSeconds(0.8f);
            yield return Say("doyun", L("Mom? It's me.", "엄마? 나야."));
            yield return Say("momdoor", L("The prosecutor said someone would come with my son's voice.", "검사님이 그랬어. 우리 아들 목소리를 한 사람이 올 거라고."));

            var said = new HashSet<string>();
            int trust = 0;
            float now = GameClock.Minutes;
            ui.Hud.Deadline.Show(true);
            ShowTime();
            while (true)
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
                Can("open", L("\"Open the door, Mom. Now.\"", "\"엄마, 문 열어. 당장.\""), 5);
                Can("scam", L("\"It's a scam. It was on the news this morning.\"", "\"사기야. 아침 뉴스에도 나왔잖아.\""), 0);
                Can("savings", L("\"The 4.2 million for your operation. I've known since spring.\"", "\"수술비로 모은 420만 원. 봄부터 알고 있었어.\""), -5);
                Can("letter", L("\"There was a red letter this morning. Two million by Sunday. I hid it from you.\"", "\"아침에 빨간 편지가 왔어. 일요일까지 200만 원. 엄마한테 숨겼어.\""), -5);
                Can("arrest", L("\"He told you they'd arrest me. You're in there for me.\"", "\"나 잡아간다고 했지. 엄마 나 때문에 거기 있는 거잖아.\""), -5);
                Can("fall", L("\"At 23:47 you get up for water, and you fall. I was there. I can't do it twice, Mom.\"", "\"23시 47분에 물 마시러 일어나다가 쓰러져. 내가 거기 있었어. 엄마, 나 그거 두 번은 못 해.\""), -10, true);
                yield return ChooseNamed("304say", answers.ToArray());
                string key = keys[choice];
                said.Add(key);
                int was = trust;
                trust += key switch { "open" or "scam" => 0, "fall" => 2, _ => 1 };
                if (was == 0 && trust > 0)
                {
                    stage.SetDoor(304, StoryDoor.Chained, 0.5f);
                    Sfx.Play(Sfx.DoorChain);
                    ev.Move(stage.Mark("eye_gap304"), stage.Mark("gap304"), 1.3f, 50f);
                    yield return new WaitForSeconds(0.4f);
                }
                switch (key)
                {
                    case "open":
                        yield return Say("momdoor", L("My son doesn't shout at me.", "우리 아들은 나한테 소리 안 질러."));
                        break;
                    case "scam":
                        yield return Say("momdoor", L("He said you'd say that, too.", "그렇게 말할 거라고도 했어."));
                        break;
                    case "savings":
                        yield return Say("momdoor", L("...I never told anybody about that.", "…그건 아무한테도 말 안 했는데."));
                        break;
                    case "letter":
                        yield return Say("momdoor", L("You told me everything was fine.", "다 괜찮다고 했잖아."));
                        break;
                    case "arrest":
                        yield return Say("momdoor", L("He showed me a file. It has your name on it, Doyun-ah.", "파일을 보여 줬어. 거기 네 이름이 있어, 도윤아."));
                        break;
                    default:
                        yield return Say(null, L("The man's voice asks who is there. Nobody answers him.", "남자 목소리가 밖에 누구냐고 묻는다. 아무도 대답하지 않는다."));
                        break;
                }
                if (trust >= 3)
                    break;
                now += DoorMinutes;
                if (now >= MomFalls)
                    break;
                GameClock.Set(now);
                ShowTime();
                Sfx.Play(Sfx.Tick, 0.8f);
            }
            ui.Hud.Deadline.Show(false);
            if (trust >= 3)
            {
                openedAt = now;
                flags["openedAt"] = GameClock.Format(openedAt);
                yield return MomComesOut();
            }
            else
            {
                yield return TooLate();
            }

            void ShowTime()
            {
                float left = Mathf.Max(0f, MomFalls - now);
                float fraction = Mathf.Clamp01(left / 107f);
                ui.Hud.Deadline.Set("23:47", left, fraction);
                music.SetTension(Mathf.Lerp(1f, 0.5f, fraction));
            }
        }

        IEnumerator MomComesOut()
        {
            var ev = stage.View;
            yield return Say(null, L("For a while there is only the man's voice. Then the chain slides back.", "한동안 남자 목소리만 들린다. 그리고 걸쇠가 풀린다."));
            boxWanted = false;
            Sfx.Play(Sfx.DoorChainOff);
            yield return new WaitForSeconds(0.8f);
            var mom = stage.Actor("mom_seat");
            var seat = stage.Mark("mom_motel");
            seat.y = 0f;
            mom.Appear(seat, true, facing: -90f);
            Sfx.Play(Sfx.RoomDoorOpen);
            stage.SetDoor(304, StoryDoor.Open, 1.2f);
            yield return new WaitForSeconds(0.7f);
            yield return Walk(stage.Mark("eye_304_in") + new Vector3(0.1f, -0.12f, 0.15f), mom.Face + Vector3.down * 0.16f, 1.7f, 2, 54f);
            yield return Say(null, L("Mom sits on the edge of the bed in her coat, handbag on her knees, the phone in both hands.", "엄마가 외투를 입은 채 침대 끝에 앉아 있다. 무릎엔 손가방, 두 손엔 전화기."));
            yield return Say("cha", L("Mrs. Yoon? Mrs. Yoon, stay on the line.", "윤미경 씨? 윤미경 씨, 전화 끊지 마십시오."));
            yield return ChooseNamed("hangup", (L("Hang up for her.", "대신 끊는다."), -5));
            Sfx.Play(Sfx.HangUp);
            music.SetTension(0f);
            mom.Watch(ev.Camera.transform.position);
            yield return Say("mom", L("I was so careful. I didn't tell anyone, just like he said.", "엄마 정말 조심했어. 하라는 대로 아무한테도 말 안 했어."), body: "mom_seat");
            yield return Say(null, L("Her bankbook lies on the pillow. He had wanted it tomorrow, at nine.", "베개 위에 엄마 통장이 놓여 있다. 내일 아침 9시에 달라고 했다고 한다."));
            // The door opposite has opened too.
            var hayoung = stage.Actor("hayoung");
            boxWanted = false;
            Sfx.Play(Sfx.RoomDoorOpen, 0.7f);
            yield return new WaitForSeconds(0.55f);
            // Along the corridor from her own room, until she stands in this door.
            hayoung.Appear(stage.Mark("boy"), comingFrom: stage.Mark("boy") + Vector3.right * 1.5f, hurry: 0.8f);
            hayoung.Footfall = 0.8f;
            ev.See(hayoung.Face, 1.1f, StoryCamera.PersonFov);
            yield return new WaitForSeconds(1.35f);
            yield return Say("hayoung", L("Excuse me... is he not a real prosecutor?", "저기요… 그 사람, 진짜 검사 아니에요?"));
            yield return ChooseNamed("hayoung", (L("\"No. Come with us.\"", "\"아니에요. 우리랑 같이 가요.\""), 0));
            flags["hayoungOut"] = true;
            Sfx.Play(Sfx.HangUp, 0.7f);
            yield return Say(null, L("She looks at the phone in her hand, the same voice still in it, and presses the red button.", "그 사람은 손에 든 전화를 본다. 똑같은 목소리가 아직 흘러나온다. 그러고는 빨간 버튼을 누른다."));
            hayoung.Leave();
            if (openedAt >= 23 * 60 + 25)
                yield return Midnight(StoryPlace.MotelNight);
            else
                yield return Midnight(StoryPlace.Hospital);
        }

        /// <summary>The minute came first.</summary>
        IEnumerator TooLate()
        {
            var ev = stage.View;
            flags["momFell"] = true;
            Clock("23:47");
            boxWanted = false;
            yield return new WaitForSeconds(0.6f);
            Sfx.Play(Sfx.ChairFall);
            yield return new WaitForSeconds(0.18f);
            Sfx.Play(Sfx.BodyFall, 0.8f);
            ev.Shake(0.7f);
            Chaos(20, "Mom fell");
            heart = StartCoroutine(Heartbeat());
            yield return Say(null, L("Behind the door, a chair goes over. You know that sound.", "문 안쪽에서 의자가 넘어진다. 아는 소리다."));
            yield return Say("doyun", L("Mom? Mom!", "엄마? 엄마!"));
            yield return Say(null, L("The innkeeper runs up with her key. She cuts the chain with something from the boiler room.", "모텔 주인이 열쇠를 들고 뛰어 올라온다. 보일러실에서 가져온 공구로 걸쇠를 끊는다."));
            boxWanted = false;
            var floor = stage.Mark("mom_motel") + new Vector3(0.62f, 0f, -0.42f);
            floor.y = 0f;
            stage.LayMom(floor, 30f);
            stage.TipStool();
            stage.MomDown.SetActive(true);
            Sfx.Play(Sfx.RoomDoorOpen);
            stage.SetChain(304, false);
            stage.SetDoor(304, StoryDoor.Open, 0.7f);
            yield return new WaitForSeconds(0.4f);
            yield return Walk(stage.Mark("eye_304_in") + new Vector3(0f, -0.2f, 0f), stage.FallView, 1f, 3, 60f);
            Sfx.Play(Sfx.Knees, 0.7f);
            ev.Move(Vector3.Lerp(stage.Mark("eye_304_in"), stage.FallView, 0.3f) + Vector3.down * 0.35f, stage.MomFace, 0.9f, 58f);
            yield return Midnight(StoryPlace.MotelNight);
        }

        // ---------------------------------------------------------------- 23:47, and the minute after it

        /// <summary>Where he is when the minute comes: at the hospital with Mom asleep, in room 304 with her, or at home.</summary>
        IEnumerator Midnight(StoryPlace where)
        {
            var ev = stage.View;
            // At the ward she turns up by herself when the day was not too bad; anywhere else she has to know where.
            bool arin = Flag("toldArin") || where == StoryPlace.Hospital && chaos < 50;
            flags["arinCame"] = arin;
            if (where == StoryPlace.Hospital)
                yield return Ward(arin);
            else if (where == StoryPlace.Night)
                yield return HomeAt2346();
            else
                yield return StillInTheRoom();

            // Dad's watch, all the way round.
            yield return Say(null, L("You look at the watch.", "시계를 본다."));
            var before = ev.transform.position + ev.transform.forward * 2f;
            yield return ArmUp("23:47:00");
            Clock("23:47");
            StopHeart();
            music.Stop(1.5f);
            stage.Ticked += TickAloud;
            yield return new WaitForSeconds(2.4f);
            stage.SetWristSpeed(9f);
            while (stage.WristSeconds % 60 < 54)
                yield return null;
            stage.SetWristSpeed(1f);
            while (stage.WristSeconds < (23 * 60 + 48) * 60)
                yield return null;
            Clock("23:48");
            yield return Say(null, L("23:48. The second hand has gone all the way round.", "23시 48분. 초침이 한 바퀴를 끝까지 돌았다."));
            stage.Ticked -= TickAloud;
            yield return Say("think", L("I've never seen this minute before.", "처음 보는 1분이다."));
            ArmDown(before);
            yield return new WaitForSeconds(0.9f);

            // Somebody who knew about the hospital before the courier rang.
            bool ward = where == StoryPlace.Hospital;
            yield return Message("seo", ward
                ? L("Mr. Han, I paid the hospital deposit. Your mother and I spoke this morning, and I was worried. Pay me back whenever you can.", "한도윤 님, 병원 보증금은 제가 냈어요. 아침에 어머님과 통화하고 걱정이 돼서요. 천천히 갚으셔도 돼요.")
                : L("Mr. Han, how did it go at the hospital? Your mother told me about it this morning. If there's a deposit to pay, let me.", "한도윤 님, 병원은 잘 다녀오셨어요? 아침에 어머님께 들었어요. 보증금이 필요하면 제가 낼게요."), "23:49");
            yield return Say(null, ward
                ? L("\"I paid the hospital deposit. Your mother and I spoke this morning.\" Ms. Seo, from the debt relief centre.", "\"병원 보증금은 제가 냈어요. 아침에 어머님과 통화하고요.\" 채무상담센터의 서 상담사다.")
                : L("\"Your mother told me about it this morning.\" Ms. Seo, from the debt relief centre.", "\"아침에 어머님께 들었어요.\" 채무상담센터의 서 상담사다."));
            yield return Say("think", L("This morning. The phone call. That was her.", "아침. 그 통화. 이 사람이었구나."));
            yield return WhoKnew(L("The hospital, 07:50. Who knew?", "병원, 7시 50분. 누가 알았지?"), 3,
                (StoryContent.Name("siwoo"), L("he was there", "옆에 있었다")),
                (L("Manager Oh", "오 반장"), L("I wrote to him", "내가 보냈다")),
                (StoryContent.Name("taemin"), Flag("motel") ? L("he covers for me", "대신 봐 준다") : L("left at one", "1시에 나갔다")),
                (L("Ms. Seo", "서 상담사"), L("Mom told her", "엄마가 말했다")));
            yield return Message("unknown", L("You're learning, Doyun. So are we.", "배우는구나, 도윤. 우리도 배우고 있어."), "23:50");
            yield return Say(null, L("A second message, from no number at all. \"You're learning, Doyun. So are we.\"", "이어서 한 통 더. 번호도 없이 왔다. \"배우는구나, 도윤. 우리도 배우고 있어.\""));

            // Siwoo.
            if (!ward)
            {
                yield return Message("siwoo", L("Hyung, I'm home. I made ramyeon for all of us. Hurry up.", "형, 나 집이야. 라면 다 같이 먹게 끓여 놨어. 빨리 와."), "23:51");
                yield return new WaitForSeconds(0.6f);
            }
            Clock("23:52");
            music.Play(tenseLoop, null, 2f);
            yield return Call(StoryContent.SiwooSomewhere());
            boxWanted = false;
            Sfx.Play(Sfx.Heart, 0.9f);
            if (ward)
            {
                ev.Look(stage.Find("PROP_Jacket").GetComponent<StoryProp>().Middle, 1.2f, 50f);
                yield return Say(null, L("His jacket is still on the bench.", "시우 겉옷은 아직 벤치에 있다."));
            }
            else
            {
                yield return Say(null, L("You read his message again. \"I'm home.\" It came a minute ago.", "시우의 메시지를 다시 읽는다. \"나 집이야.\" 1분 전에 온 메시지다."));
            }
            stage.Beeped -= BeepAloud;
            yield return ArmUp("23:52:37");
            stage.Ticked += TickAloud;
            yield return new WaitForSeconds(2.6f);
            stage.Ticked -= TickAloud;
            music.Stop(0.4f);
            stage.SetWristSpeed(0f);
            stage.Frozen = true;
            Sfx.Hush();
            yield return new WaitForSeconds(1f);
            yield return Say(null, L("The second hand stops.", "초침이 멈춘다."));
            stage.SetWristSpeed(-60f);
            yield return Say(null, L("Then it turns back: the evening, the afternoon.", "그리고 거꾸로 돈다. 저녁, 오후."));
            yield return Rewind(23 * 60 + 52, 12 * 60 + 30, new[]
            {
                L("Not the morning. The watch didn't make it that far.", "아침이 아니다. 시계가 거기까지 가지 못했다."),
                L("Everything I did before lunch, I keep.", "점심 전에 한 일은, 전부 그대로 남는다."),
            }, () =>
            {
                stage.LowerWatch();
                stage.Go(StoryPlace.Break);
                stage.View.Cut(stage.Mark("eye_break"), stage.Mark("break"));
                bar.SetBeat(3);
                music.Play(calmLoop, null, 2f);
                Sfx.Ambience(Bed(StoryPlace.Break));
            }, stuck: true);
            EndStayOnTheLine(where, arin);
        }

        /// <summary>The heart ward: Mom asleep behind the glass, and the machine that counts for her.</summary>
        IEnumerator Ward(bool arin)
        {
            var ev = stage.View;
            yield return Beat(7, StoryPlace.Hospital, "eye_bench", "glass", () =>
            {
                music.Stop(2.5f);
                stage.Beeped += BeepAloud;
                if (arin)
                {
                    var bench = stage.Mark("bench_arin");
                    bench.y = 0f;
                    stage.Actor("arin_seat").Appear(bench, true, facing: 180f, watching: stage.Mark("glass"));
                }
            });
            yield return Say(null, L("Saebom Hospital. Behind the glass, Mom is asleep. The machine beside her counts, slow and even.", "새봄병원. 유리창 너머에 엄마가 잠들어 있다. 옆의 기계가 느리고 고르게 센다."));
            ev.Look(stage.Find("PROP_Jacket").GetComponent<StoryProp>().Middle, 1.3f, 54f);
            yield return Say(null, L("Siwoo has gone down to the shop for kimbap. His jacket is on the bench.", "시우는 김밥을 사러 매점에 내려갔다. 겉옷이 벤치에 놓여 있다."));
            if (arin)
            {
                var her = stage.Actor("arin_seat");
                her.Watch(ev.transform.position);
                ev.See(her.Face, 1.2f, StoryCamera.PersonFov);
                yield return new WaitForSeconds(0.5f);
                yield return Say("arin", L("You look like you've won something and you're waiting for someone to take it back.", "너 꼭 뭘 땄는데 도로 뺏길까 봐 기다리는 사람 같아."), body: "arin_seat");
                her.Watch(stage.Mark("glass"));
            }
            else
            {
                ev.Look(stage.Mark("bench_arin"), 1.2f, 58f);
                yield return Say(null, L("The other end of the bench is empty.", "벤치 반대쪽 끝은 비어 있다."));
            }
            ev.Look(stage.Mark("glass"), 1.4f, 52f);
        }

        /// <summary>Nobody was told that she was alone. He is a minute late, but he is there.</summary>
        IEnumerator HomeAt2346()
        {
            var ev = stage.View;
            yield return Beat(7, StoryPlace.Night, "arin_door", "table", () =>
            {
                music.Stop(2.5f);
                stage.Actor("mom").Appear(stage.Mark("mom_night"), true);
                ev.Cut(stage.Mark("arin_door") + new Vector3(-0.25f, 1.55f, 0f), stage.Actor("mom").Face);
            });
            Clock("23:46");
            yield return Say(null, L("You run from the last bus. 23:46. She is standing at the table with her coat on, a glass in her hand.", "막차에서 내려 뛰어온다. 23시 46분. 엄마가 외투를 입은 채 식탁 앞에 서 있다. 손에는 물컵."));
            yield return Say("mom", L("Doyun-ah... did you eat?", "도윤아… 밥은 먹었니?"));
            flags["momFell"] = true;
            boxWanted = false;
            Sfx.Play(Sfx.ChairFall);
            yield return new WaitForSeconds(0.18f);
            Sfx.Play(Sfx.BodyFall);
            ev.Shake(0.8f);
            stage.Actor("mom").Leave(true);
            stage.SetChairFallen(true);
            stage.MomDown.SetActive(true);
            Chaos(20, "Mom fell");
            heart = StartCoroutine(Heartbeat());
            ev.Move(stage.Mark("eye_fall"), stage.FallView, 0.8f, 62f);
            yield return new WaitForSeconds(0.6f);
            Sfx.Play(Sfx.Knees, 0.7f);
            ev.Move(stage.Mark("eye_kneel"), stage.MomFace, 0.8f, 56f);
            yield return Say(null, L("This time you are there before she has reached the floor. Her head is in your hands.", "이번엔 엄마가 바닥에 닿기 전에 네가 있다. 두 손으로 머리를 받친다."));
            Sfx.Play(Sfx.Dial119);
            yield return Say(null, L("119 answers at once. She is breathing. They are four minutes away.", "119가 바로 받는다. 숨은 쉬고 있다. 4분이면 온다고 한다."));
            Sfx.Distant(Sfx.Siren, 0.2f, 4f);
        }

        /// <summary>Room 304 at 23:47: he holds her when she gets up, or he came through the door too late.</summary>
        IEnumerator StillInTheRoom()
        {
            var ev = stage.View;
            Step(7);
            if (Flag("momFell"))
            {
                yield return Say(null, L("She is breathing. The innkeeper has 119 on the desk phone already.", "숨은 쉬고 있다. 모텔 주인이 벌써 프런트 전화로 119를 불렀다."));
                Sfx.Distant(Sfx.Siren, 0.2f, 4f);
                yield break;
            }
            var mom = stage.Actor("mom_seat");
            ev.Move(stage.Mark("eye_304_in") + new Vector3(0.1f, -0.3f, 0.35f), mom.Face + Vector3.down * 0.12f, 1.3f, 54f);
            Clock("23:46");
            yield return Say(null, L("You have called 119. She wants a glass of water first. She gets up.", "119를 불렀다. 엄마는 물부터 한 잔 마시고 싶다고 한다. 자리에서 일어난다."));
            Clock("23:47");
            Sfx.Play(Sfx.Heart);
            ev.Shake(0.35f);
            yield return Say(null, L("Her knees go. You have her by both arms before she knows it, and she sits down again.", "무릎이 꺾인다. 엄마가 알아채기도 전에 네가 두 팔을 붙잡는다. 엄마는 다시 앉는다."));
            Sfx.Distant(Sfx.Siren, 0.2f, 4f);
        }

        // ---------------------------------------------------------------- how it went

        void EndStayOnTheLine(StoryPlace where, bool arin)
        {
            Log("end");
            StoryPast.Keep(2, FlagNames());
            bool motel = Flag("motel"), fell = Flag("momFell");
            string money = lost > 0 ? L($" It cost {FactText.Won(lost)}.", $" {FactText.Won(lost)}을 잃었다.") : "";
            var stats = new List<(string, string, string)>
            {
                (L("Chaos", "혼란"), $"{chaos} / 100", Flag("toldArin")
                    ? L("You told Arin the truth, and she came.", "아린에게 사실대로 말했고, 아린이 와 주었다.")
                    : arin ? L("Under 50, Arin sensed something and came.", "50보다 낮아서 아린이 낌새를 채고 와 주었다.")
                    : where != StoryPlace.Hospital ? L("You told Arin nothing, so she could not know where to come.", "아린에게 말하지 않아서, 아린은 어디로 가야 할지 몰랐다.")
                           : L("At 50 or more, with Arin told nothing, no one came.", "50 이상인데 아린에게 말하지도 않아서 아무도 오지 않았다.")),
                (L("07:50, the courier", "7:50 배달 기사"), Flag("app") ? L("You installed the app", "앱을 설치함") : Flag("askedBank") ? L("You called the bank yourself", "은행에 직접 전화함") : L("You hung up", "전화를 끊음"), Flag("app")
                    ? L("It took your calls: 112 and the bank rang at the ring's desk.", "앱이 전화를 가로챘다. 112도 은행도 조직이 받았다.")
                    : L("A real courier never puts you through to anyone. Look the number up yourself.", "진짜 배달 기사는 전화를 돌려 주지 않는다. 번호는 직접 찾아 걸면 된다.")),
                (L("12:41, the prosecutor", "12:41 검사"), motel ? L("You went to the motel", "모텔로 감") : L("You hung up", "전화를 끊음"), motel
                    ? L("No prosecutor sends anyone to a motel, and no real case is a secret from your family.", "사람을 모텔로 보내는 검사는 없다. 가족에게 숨기라는 수사도 없다.")
                    : L("So he called your mother. Tell the people at home what such a call sounds like.", "그래서 엄마에게 전화했다. 이런 전화가 어떤 건지 가족에게도 알려 두자.")),
                Flag("turnedBack")
                    ? (L("Room 304", "304호"), L("You never went in", "들어가지 않음"), L("You read the poster in the corridor, hung up and turned round.", "복도에서 포스터를 읽고, 전화를 끊고, 돌아섰다."))
                : motel
                    ? (L("Room 304", "304호"), L($"You walked out at {flags["leftAt"]}", $"{flags["leftAt"]}에 나옴"), L("The door was never locked. Only the call kept you there.", "문은 한 번도 잠긴 적이 없다. 붙잡아 둔 건 전화뿐이었다.") + money)
                    : (L("The search", "엄마 찾기"), L($"At her door by {flags["foundAt"]}", $"{flags["foundAt"]} 문 앞 도착"), openedAt > 0f
                        ? L($"She opened at {flags["openedAt"]}, for what only her son knows.", $"{flags["openedAt"]}에 문이 열렸다. 아들만 아는 말 덕분이었다.")
                        : L("Orders and warnings kept the door shut. What only her son knows opens it.", "명령이나 경고로는 열리지 않는다. 아들만 아는 말이 문을 연다.")),
                ("23:47", fell ? L("Mom fell", "엄마가 쓰러짐") : where == StoryPlace.Hospital ? L("Mom was asleep in the ward", "엄마는 병실에서 자고 있었음") : L("You were holding her", "네가 붙잡고 있었음"), fell
                    ? L("Someone was with her this time. That is a minute she did not have before.", "이번엔 곁에 사람이 있었다. 지난번엔 없던 1분이다.")
                    : L("The watch went on to 23:48 for the first time.", "시계가 처음으로 23시 48분을 가리켰다.")),
                (L("Who knew about the hospital?", "병원을 알았던 사람"), L("Four names", "네 명"), L("Siwoo, Manager Oh, Taemin and Ms. Seo. Not Arin: nobody had told her.", "시우, 오 반장, 태민, 서 상담사. 아린은 아니다. 아무도 말하지 않았다.")),
            };
            minutes = Mathf.Round((Time.realtimeSinceStartup - startedAt) / 6f) / 10f;
            var card = new StoryEndCard(L("CHAPTER 2: STAY ON THE LINE", "2장 끊지 마세요"), L("It is 12:30. Siwoo is still at school.", "12시 30분. 시우는 아직 학교에 있다."),
                                        L("Chapter 3 starts here, in the break room. What was done before lunch stays done.", "3장은 여기, 휴게실에서 시작한다. 점심 전에 한 일은 그대로 남는다."),
                                        stats, () => SaveResults(true), Again, ToMenu, NextChapter, 3);
            ui.ShowCard(card.Root);
            SaveResults(false);
            Report("end", Results());
            PlaytestLog.Log("story2_end", chaos.ToString(), string.Join(",", FlagNames()));
        }
    }
}
