#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Flow;
using DontCallMe.Story;
using UnityEngine;
using UnityEngine.InputSystem;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot in the Story's second chapter: "story2:motel" and the others in <see cref="Ways"/>, one way through it each.
    /// A way names what chapter 1 left behind and what to do wherever the chapter waits for the player.
    /// </summary>
    public partial class PlayRobot
    {
        class Way
        {
            /// <summary>Chapter 1's end (see StoryPast); null: never played.</summary>
            public string past;
            public bool loanReal;
            /// <summary>
            /// "choice=0,1 look:16=window,wait search=siwoo,roma courier=0,1": the answers to a named choice, a call ("hang": the red button), a room
            /// to look about or the search, in the order they are wanted. Without one: the first answer, "wait" in a room
            /// (its door when there is nothing to wait for).
            /// </summary>
            public string plan;
        }

        static readonly Dictionary<string, Way> Ways = new Dictionary<string, Way>
        {
            // The whole evening in room 304, everything given away, the app on the phone; then everybody is told, the bank last.
            ["motel"] = new Way
            {
                past = "arinCame,lent", plan = "mom=1 taemin=2 courier=0,0 cha=0,0,0 look:lift=304 look:16=window,roomphone,wait roomphone=0,1 look:17=wall,roomphone,wait " +
                                               "look:18=window,wait look:19=door,wait door=1,0 look:20=door phone=1 desk=2,2,2",
            },
            // He turns round at the poster and gets Hayoung out; nobody is told.
            ["poster"] = new Way { past = "loanReal", loanReal = true, plan = "trip=1 courier=0,1 cha=1 look:lift=flyer 305say=3,1,1 desk=4" },
            // Out at five, without the app, with every other answer.
            ["five"] = new Way
            {
                past = "arinCame", plan = "mom=1 taemin=1 courier=1 cha=0,1 look:lift=flyer poster=1 report=1 accounts=1 look:16=roomphone,wait roomphone=2 " +
                                          "look:17=wall,door 305say=3,2,1 desk=2,2,2,2",
            },
            // Out at eight with the card gone, past 305; the police first, then Arin, and nobody at home told: he is home at 23:46.
            ["late"] = new Way { past = "", plan = "mom=1 courier=1 cha=1 look:lift=304 letter=2 arin=1 look:20=door 305=1 desk=1,2,3" },
            // The boy runs, and the innkeeper's phone.
            ["boy"] = new Way { past = "arinCame", plan = "courier=1 cha=1 look:lift=304 letter=0 loan=1 boy=1 desk=0,1,1,1" },
            // Side B at its quickest: Siwoo, Arin, the Roma; the two things only a son knows.
            ["search"] = new Way { past = "arinCame", plan = "courier=1 cha=2 search=siwoo,arin,call:haneul,call:prince,roma 304say=5,2" },
            // The app sends him to Bucheon, and orders do not open the door.
            ["lost"] = new Way { past = "", loanReal = true, plan = "mom=1 taemin=1 courier=0,0 cha=2 search=mom,police_app,bucheon,wait,roma 304say=0,0,0" },
            // By way of the wrong motels, with the police: he holds her when she gets up.
            ["held"] = new Way { past = "lent", plan = "mom=1 courier=1 cha=2 search=siwoo,police,haneul,call:prince,prince,mom,mom,roma 304say=1" },
        };

        IEnumerator Story2(string name)
        {
            var way = Ways[name];
            StoryPast.Force = way.past.Length > 0 ? way.past : "played";
            StoryDirector.ForceLoanReal = way.loanReal;
            StoryDirector.ChapterNow = 2;
            yield return ByPlan(way.plan);
        }

        /// <summary>Plays the chapter that is up to its end, answering as the plan says.</summary>
        /// <param name="start">False when the chapter is running already.</param>
        IEnumerator ByPlan(string words, bool start = true)
        {
            var plan = words.Split(' ').Select(p => p.Split('=')).ToDictionary(p => p[0], p => new Queue<string>(p[1].Split(',')));
            if (start)
                SceneFlow.StartStory();
            yield return null;
            yield return Until(() => StoryDirector.Current != null && StoryDirector.Current.State.Length > 0, 20f, "the Story");
            var story = StoryDirector.Current;
            var seen = new HashSet<string>();
            string last = "";
            float since = 0f, until = Time.realtimeSinceStartup + 1200f;
            int says = 0;
            string Next(string key, string without) => plan.TryGetValue(key, out var q) && q.Count > 0 ? q.Dequeue() : without;
            // A press can come too early for the game: then the same answer is given again, not the plan's next one.
            string answered = "", answer = "0";
            while (story != null && Time.realtimeSinceStartup < until)
            {
                string state = story.State;
                if (state != last)
                {
                    last = state;
                    since = Time.realtimeSinceStartup;
                }
                float age = Time.realtimeSinceStartup - since;
                var parts = state.Split(':');
                string kind = parts[0], call = string.Join(":", parts.Take(2)), id = parts.Length > 2 ? parts[2] : "";
                float settle = kind == "say" ? 0f : state.StartsWith("recovery:dial") ? 2.6f : kind == "beat" || kind == "message" ? 0.7f : kind == "look" || kind == "search" ? 1.4f : 1f;
                if (age < settle)
                {
                    yield return null;
                    continue;
                }
                if (kind == "say")
                {
                    if (says++ % 2 == 0)
                        yield return Shot($"say{says:000}", 1.1f);
                }
                else if (state != "end" && seen.Add(state))
                {
                    yield return Shot(state.Replace(':', '_'), 0.1f);
                }
                if (state == "end")
                {
                    yield return Shot("end", 1.2f);
                    yield return Save("Save results");
                    yield break;
                }
                switch (kind)
                {
                    case "title":
                        yield return Tap(Key.Enter);
                        break;
                    case "choose":
                        if (answered != state)
                        {
                            answered = state;
                            answer = Next(parts.Length > 3 ? parts[3] : "", "0");
                        }
                        yield return Tap(Key.Digit1 + int.Parse(answer));
                        break;
                    case "call" when call == "call:ask":
                        // A second question in the same call keeps the state: the lines before it are skipped like any others.
                        if (Ui.Transcript.HasQuestions)
                        {
                            yield return Shot($"call_asks_{id}", 0.8f);
                            yield return Tap(Key.Digit1 + int.Parse(Next(id, "0")));
                            yield return Wait(0.8f);
                        }
                        else
                        {
                            yield return Tap(Key.Space);
                        }
                        break;
                    case "call" when call == "call:lines" && plan.TryGetValue(id, out var calls) && calls.Count > 0 && calls.Peek() == "hang":
                        // He has heard enough: the red button in the middle of a line.
                        calls.Dequeue();
                        yield return Tap(Key.Space);
                        yield return Wait(1.2f);
                        Press(First("call-btn--red"));
                        yield return Wait(0.8f);
                        break;
                    case "look":
                        story.Visit(Next(state, parts[1] == "lift" ? "304" : parts[1] is "20" or "lane" ? "door" : parts[1] == "hall" ? "lockers" : "wait"));
                        yield return Wait(0.8f);
                        break;
                    case "recovery" when call != "recovery:dial" && call != "recovery:ended":
                        // Whoever the plan has called, one after the other; then it is done.
                        string rung = Next("recovery", "");
                        yield return Tap(rung.Length > 0 ? Key.Digit1 + int.Parse(rung) : Key.Enter);
                        yield return Wait(0.4f);
                        break;
                    case "search" when call == "search:dial":
                        yield return Tap(Key.Space);
                        break;
                    case "search":
                        string go = Next("search", "wait");
                        if (go == "wait")
                        {
                            // Until somebody writes to him.
                            float patience = Time.realtimeSinceStartup + 600f;
                            while (story.State == "search" && Time.realtimeSinceStartup < patience)
                                yield return null;
                            break;
                        }
                        // The sheet and the numbers as they are before it.
                        yield return Shot("search_before_" + go.Replace(':', '_'), 0.2f);
                        story.Visit(go);
                        yield return Wait(0.6f);
                        yield return Shot("search_" + go.Replace(':', '_'), 0.6f);
                        break;
                    case "board":
                        yield return TheBoard(story, Next("board", "ahead") == "ahead");
                        break;
                    case "beat":
                    case "rewind":
                    case "visit":
                        break;
                    default:
                        yield return Tap(Key.Space);
                        break;
                }
                yield return Wait(0.15f);
            }
            Report($"TIMEOUT {part} the end of chapter {StoryDirector.ChapterNow} (at {last})");
            yield return Shot("stuck", 0.2f);
        }
    }
}
#endif
