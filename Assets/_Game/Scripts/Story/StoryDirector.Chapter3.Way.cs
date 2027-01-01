using System.Collections;
using System.Collections.Generic;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>Chapter 3: the way to the station, in a car or by bus, and the call in which Siwoo asks who he is.</summary>
    public partial class StoryDirector
    {
        // ---------------------------------------------------------------- 14:38 a dot on a map
        IEnumerator TheWay()
        {
            if (stage.Place == StoryPlace.Break)
                stage.View.Move(stage.Mark("eye_break"), stage.Mark("break"), 1.2f, 62f);
            yield return Message("mom", L("The school rang me. Siwoo's gone?? The family finder showed this, and then it went out.", "학교에서 전화 왔어. 시우가 없어졌대?? 가족 찾기에 이렇게 나오다가 꺼졌어."), "14:38");
            yield return Paper(new StoryMap(L("Family finder", "가족 찾기"), StoryContent.Name("siwoo"), L("Yeongdeungpo Station, 14:36", "영등포역, 14시 36분"), L("This phone is switched off.", "휴대폰 전원이 꺼져 있습니다.")).Root);
            yield return Say("think", L("Yeongdeungpo Station. A hundred thousand people a day.", "영등포역. 하루에 10만 명이 지나가는 곳."));
            Clock("14:44");
            yield return Call(StoryContent.SeoOffers());
            bool car = result == "car";
            flags[car ? "car" : "bus"] = true;
            bar.SetBeats(StoryContent.Beats3(car));
            if (car)
                yield return HerCar();
            else
                yield return AfternoonBus();
        }

        // ---------------------------------------------------------------- 14:50 Ms. Seo's car: quicker, and quiet
        IEnumerator HerCar()
        {
            var ev = stage.View;
            StoryActor seo = null;
            yield return Beat(2, StoryPlace.Car, "eye_car", "car", () =>
            {
                seo = stage.Actor("seo_seat");
                var seat = stage.Mark("seo_car");
                seat.y = 0f;
                seo.Appear(seat, true, facing: -90f, watching: stage.Mark("car_road"));
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.2f);
            });
            yield return Say(null, L("Her car smells of pine and old paper. She drives carefully, both hands on the wheel.", "차 안에서 솔향과 묵은 종이 냄새가 난다. 서 상담사는 두 손으로 핸들을 잡고 조심조심 운전한다."));
            yield return Say("seo", L("We'll find him. Boys that age always turn up.", "찾을 수 있어요. 그 나이 애들은 꼭 돌아와요."), body: "seo_seat");
            var asked = new HashSet<string>();
            Spot See(string key, string thing, string prompt, System.Func<IEnumerator> act) =>
                new Spot { key = key, thing = thing, prompt = prompt, act = () => Once(key, act) };
            var spots = new List<Spot>
            {
                See("coupons", "PROP_Coupons", L("The vouchers", "커피 교환권"), Vouchers),
                See("workphone", "PROP_SecondPhone", L("The phone between the seats", "좌석 사이의 휴대폰"), WorkPhone),
                See("files", "PROP_Files", L("The box on the back seat", "뒷좌석의 상자"), Files),
                See("talk", "car_seo", L("Ask Ms. Seo", "서 상담사에게 묻기"), WhatTheyWant),
            };
            while (spots.Count > 0)
            {
                yield return LookAround("car", L("Watch the road", "창밖을 본다"), "eye_car", "car", spots.ToArray());
                if (waitNow)
                    break;
                spots.RemoveAll(s => asked.Contains(s.key));
            }

            // The one thing she asked him not to do.
            ev.Move(stage.Mark("eye_car"), stage.Mark("car_window"), 1.4f, 56f);
            yield return Say("think", L("She said not to tell anybody. Arin lives twenty minutes from that station.", "아무한테도 말하지 말랬다. 아린이네 집에서 그 역까지 20분이다."));
            yield return ChooseNamed("tellarin",
                new Answer(L("Write to Arin", "아린에게 메시지를 보낸다"), -10),
                new Answer(L("Put the phone away", "폰을 집어넣는다"), 5));
            if (choice == 0)
            {
                flags["toldArin"] = true;
                Clock("15:12");
                chats.Append("arin", new ChatMessage { when = Loc.Today + " 15:12", text = L("Siwoo is at Yeongdeungpo Station. Somebody is using my voice. Please go.", "시우가 영등포역에 있어. 누가 내 목소리를 쓰고 있어. 제발 먼저 가 줘."), outgoing = true }, true);
                Sfx.Play(Sfx.Type, 0.7f);
                yield return Say(null, L("\"Siwoo is at Yeongdeungpo Station. Somebody is using my voice. Please go.\"", "\"시우가 영등포역에 있어. 누가 내 목소리를 쓰고 있어. 제발 먼저 가 줘.\""));
                ev.See(seo.Face, 1f, StoryCamera.PersonFov);
                yield return Say("seo", L("Who are you writing to?", "누구한테 보내는 거예요?"), body: "seo_seat");
                yield return Say(null, L("She hasn't taken her eyes off the road.", "서 상담사는 앞만 보고 있다."));
                yield return Message("arin", L("Putting my shoes on.", "신발 신는 중."), "15:13");
            }

            IEnumerator Once(string key, System.Func<IEnumerator> act)
            {
                asked.Add(key);
                yield return act();
                EnoughLooking();
                ev.Move(stage.Mark("eye_car"), stage.Mark("car"), 0.9f, 62f);
            }

            IEnumerator Vouchers()
            {
                flags["sawCarVouchers"] = true;
                ev.Look(stage.Mark("car_coupons"), 1.1f, 40f);
                yield return Say(null, Flag("taeminLink") || Flag("taeminJob")
                    ? L("Coffee vouchers, a whole stack with a rubber band round it. Taemin had one at lunch.", "커피 교환권. 고무줄로 묶은 한 뭉치다. 점심때 태민이가 마시던 그 커피다.")
                    : L("Coffee vouchers, a whole stack with a rubber band round it. \"30-second voice survey.\"", "커피 교환권. 고무줄로 묶은 한 뭉치다. \"30초 음성 설문.\""));
                yield return Say("seo", L("Oh, somebody hands them out at the centre. Take one.", "아, 센터에서 누가 나눠 주더라고요. 하나 가져가세요."), body: "seo_seat");
            }

            IEnumerator WorkPhone()
            {
                flags["sawCarPhone"] = true;
                stage.LightWorkPhone(true);
                Sfx.Play(Sfx.Buzz, 0.7f);
                ev.Look(stage.Mark("car_phone"), 1f, 40f);
                yield return Say(null, L("A second phone lights up between the seats. A number, no name. She turns it over without looking.", "좌석 사이에서 휴대폰 하나가 켜진다. 이름 없이 번호만 뜬다. 서 상담사가 보지도 않고 뒤집는다."));
                stage.LightWorkPhone(false);
                yield return Say("seo", L("My work phone. It never stops.", "업무용이에요. 쉬질 않네요."), body: "seo_seat");
            }

            IEnumerator Files()
            {
                flags["sawCarFiles"] = true;
                ev.Look(stage.Mark("car_files"), 1.2f, 50f);
                yield return Say(null, L("\"Debt relief. Clients 2026.\" The thickest one has your name on it.", "\"채무상담. 내담자 2026.\" 제일 두꺼운 파일에 네 이름이 있다."));
                yield return Say("seo", L("I keep everything. You never know what will help somebody.", "전 다 모아 둬요. 뭐가 도움이 될지 모르잖아요."), body: "seo_seat");
            }

            IEnumerator WhatTheyWant()
            {
                ev.See(seo.Face, 1f, StoryCamera.PersonFov);
                yield return Say("doyun", L("What do they want with a schoolboy?", "고등학생을 데려가서 뭘 하려는 거죠?"));
                yield return Say("seo", L("An old lady puts her savings in a station locker. A boy in uniform takes them out. Nobody looks twice.", "어르신이 역 보관함에 돈을 넣어요. 교복 입은 학생이 그걸 꺼내 가고요. 아무도 두 번 안 보죠."), body: "seo_seat");
                flags["knowsLockers"] = true;
                yield return Say("think", L("She knows how it works. Well, it's her job.", "수법을 잘 안다. 하긴, 그게 이 사람 일이니까."));
            }
        }

        // ---------------------------------------------------------------- 14:50 the bus: slower, but nobody listens
        IEnumerator AfternoonBus()
        {
            yield return Beat(2, StoryPlace.BusMorning, "eye_bus", "bus", () =>
            {
                music.Play(calmLoop, tenseLoop, 1.5f);
                music.SetTension(0.35f);
            });
            yield return Say(null, L("The 14:50 bus. It stops at every stop there is.", "14시 50분 버스. 정류장마다 선다."));
            var done = new HashSet<string>();
            while (done.Count < 2)
            {
                var keys = new List<string>();
                var answers = new List<Answer>();
                void Can(string key, string text, int change)
                {
                    if (done.Contains(key))
                        return;
                    keys.Add(key);
                    answers.Add(new Answer(text, change));
                }
                Can("arin", L("Call Arin", "아린에게 전화한다"), 0);
                Can("police", L("Call 112", "112에 전화한다"), 0);
                Can("none", L("Just look out of the window", "그냥 창밖을 본다"), done.Count > 0 ? 0 : 5);
                yield return ChooseNamed("buscall", answers.ToArray());
                string key = keys[choice];
                if (key == "none")
                    break;
                yield return CallOut(key == "arin" ? StoryContent.ArinLooks() : StoryContent.PoliceLook(Listening));
                // He hung up before anybody had said anything: nothing has been told, and he can ring again.
                if (heard == 0)
                    continue;
                done.Add(key);
                if (key == "arin")
                {
                    Chaos(-10, "told Arin");
                    flags["toldArin"] = flags["knowsLockers"] = true;
                    Clock("14:58");
                }
                else if (Listening)
                {
                    flags["falsePolice"] = true;
                    Chaos(5, "the app answered for 112");
                    yield return Say("think", L("They found him in one minute. The courier's tune, and then they found him.", "1분 만에 찾았다고 한다. 택배 기사가 돌려 줄 때 나던 그 소리가 나고, 바로 찾았다고 한다."));
                }
                else
                {
                    Chaos(-5, "told the police");
                    flags["reported"] = true;
                    yield return Say(null, L("You send them a photo of Siwoo from last summer. He's pulling a face in it. They're all like that.", "작년 여름에 찍은 시우 사진을 보낸다. 웃긴 표정이다. 시우 사진은 다 그렇다."));
                }
            }
            stage.View.Look(stage.Mark("bus_window"), 1.6f);
            yield return Say(null, L("Four more stops.", "네 정거장 남았다."));
        }

        // ---------------------------------------------------------------- 15:20 Siwoo: which one are you?

        /// <summary>
        /// The real Siwoo, who has been told not to believe this voice. Every answer costs him one per cent of his battery;
        /// an order or a claim moves nothing, what only the two of them know does.
        /// </summary>
        IEnumerator WhichOne()
        {
            var ev = stage.View;
            Clock("15:20");
            Step(3);
            Sfx.Play(Sfx.Buzz, 0.9f);
            music.SetTension(0.6f);
            yield return Call(StoryContent.SiwooAsks());
            if (result == "hangup")
            {
                // He cut him off; Siwoo tries once more, in writing.
                yield return Message("siwoo", L("Who has this phone", "이 폰 누가 갖고 있어요"), "15:21");
                yield return Say(null, L("\"Who has this phone.\" You ring back before he can switch it off.", "\"이 폰 누가 갖고 있어요.\" 꺼 버리기 전에 얼른 다시 건다."));
            }
            ev.Look(stage.Mark(stage.Place == StoryPlace.Car ? "car_window" : "bus_window"), 1.4f, 54f);
            yield return Say("think", L("My voice is worth nothing to him. It has to be something else.", "시우에게 내 목소리는 이제 아무 의미가 없다. 다른 게 있어야 한다."));

            // Whoever was told that a voice is not enough gives this one another chance.
            int battery = Flag("schoolWarned") ? 4 : 3, full = battery, trust = 0;
            var said = new HashSet<string>();
            ui.Hud.Deadline.Show(true);
            ShowBattery();
            while (battery > 0 && trust < 2)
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
                Can("order", L("\"Stay where you are. Don't move.\"", "\"거기 가만히 있어. 움직이지 마.\""), 5);
                Can("real", L("\"The real one. I'm your brother.\"", "\"진짜지. 내가 네 형이야.\""), 0);
                Can("question", question switch
                {
                    "dad" => L("\"Tangerines. One in each pocket of his coat.\"", "\"귤. 아빠 외투 주머니마다 하나씩.\""),
                    "school" => L("\"You go to Hanul High.\"", "\"너 한울고 다니잖아.\""),
                    _ => L("\"Dad left us thirty-eight million to pay.\"", "\"아빠가 남긴 빚이 3,800만 원이야.\""),
                }, 0);
                if (Flag("trip"))
                    Can("morning", L("\"This morning I knew what your trip cost before you'd said it.\"", "\"아침에 네가 말하기도 전에 내가 수학여행비 얼만지 알았잖아.\""), 0, true);
                else
                    Can("morning", L("\"This morning you wanted to ask about the trip, and I said not now. I'm sorry.\"", "\"아침에 수학여행 얘기하려는데 내가 나중에 하랬지. 미안해.\""), -5);
                Can("survey", L("\"You read twenty sentences out for a coffee. That's how they do it.\"", "\"너 아침에 커피 받으려고 문장 스무 개 읽었지. 그렇게 만드는 거야.\""), 0);
                Can("debt", L("\"I lied to you. We owe two million by Sunday, and I hid it.\"", "\"내가 거짓말했어. 일요일까지 200만 원 갚아야 되는데, 너한테 숨겼어.\""), -10);
                yield return ChooseNamed("which", answers.ToArray());
                string key = keys[choice];
                said.Add(key);
                battery--;
                switch (key)
                {
                    case "order":
                        yield return Say("siwoophone", L("He said that too. In the same voice.", "그 사람도 그랬어. 똑같은 목소리로."));
                        break;
                    case "real":
                        yield return Say("siwoophone", L("That's exactly what he said.", "그 사람도 똑같이 말했어."));
                        break;
                    case "question" when leaked:
                        yield return Say("siwoophone", L("Mom's question. He knew that one.", "엄마가 정한 질문이지. 그 사람도 알던데."));
                        break;
                    case "question":
                        trust += 2;
                        // Said aloud, on the seat beside her.
                        flags["seoHeard"] = Flag("car");
                        yield return Say("siwoophone", L("...I asked him that. He said he couldn't remember.", "…그 사람한테도 물어봤어. 기억 안 난다 그러더라."));
                        break;
                    case "morning":
                        trust++;
                        yield return Say("siwoophone", L("...There was nobody there but us.", "…그땐 우리밖에 없었는데."));
                        break;
                    case "survey":
                        trust++;
                        yield return Say("siwoophone", L("That's my voice. Where did they get yours?", "그건 내 목소리잖아. 형 목소리는 어디서 났는데?"));
                        break;
                    default:
                        trust += 2;
                        yield return Say("siwoophone", L("I've known since spring. I was waiting for you to say it.", "봄부터 알고 있었어. 형이 말해 주길 기다렸지."));
                        break;
                }
                ShowBattery();
                Sfx.Play(Sfx.Tick, 0.8f);
            }
            ui.Hud.Deadline.Show(false);
            Log("which", $"trust {trust} battery {battery}");
            if (trust >= 2)
            {
                flags["trusted"] = true;
                Chaos(-10, "Siwoo believed him");
                yield return Say("siwoophone", L("I'm at the lockers. Number 17. Hyung... hurry.", "나 보관함 앞이야. 17번. 형… 빨리 와."));
                Sfx.Play(Sfx.HangUp, 0.6f);
                music.SetTension(0.35f);
                yield return Say(null, battery > 0
                    ? L("He hangs up first. He's saving what's left of his battery.", "시우가 먼저 끊는다. 얼마 안 남은 배터리를 아끼는 것이다.")
                    : L("The line goes dead. That was the last of his battery.", "전화가 끊긴다. 배터리가 다 된 것이다."));
            }
            else
            {
                Chaos(10, "Siwoo did not believe him");
                yield return Say("siwoophone", L("You sound just like him. I'll do what I was told. Sorry, whoever you are.", "우리 형이랑 목소리 진짜 똑같네요. 시킨 대로 할게요. 죄송해요, 누구신진 모르겠지만."));
                Sfx.Play(Sfx.HangUp, 0.6f);
                yield return Say(null, L("The line goes dead.", "전화가 끊긴다."));
            }

            void ShowBattery()
            {
                float part = battery / (float)full;
                ui.Hud.Deadline.SetText(L("Siwoo's battery", "시우 배터리"), $"{battery}%", Mathf.Max(0.02f, part));
                music.SetTension(Mathf.Lerp(0.9f, 0.5f, part));
            }
        }
    }
}
