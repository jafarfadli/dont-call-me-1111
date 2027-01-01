#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Story;
using UnityEngine;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot in the Story's sixth chapter: "story6:table" and the others in <see cref="SixthWays"/>, one way through it
    /// each. A way names what chapter 5 left behind, what to do wherever the chapter waits for the player, and, for one that
    /// does not end well, what he does the second time, "From 23:40".
    /// </summary>
    public partial class PlayRobot
    {
        const string GoodNight = GoodEvening + ",cameForward,plate5,vanTold,vanStopped,ohKnows,arinWithMom,motherCall,hayoungWitness,taeminTold,sawCash,sawNotebook";

        static readonly Dictionary<string, (string past, string plan, string again)> SixthWays = new Dictionary<string, (string, string, string)>
        {
            // Everybody knows where he is, he has seen her room, and she explains all of it.
            ["table"] = (GoodNight + ",momReady,ownFile,formFound,his_plant,hers_home", "look:ten=taemin,ryu,proof,arin seo6=0 look:car6=coupons,workphone,files,her look:centre6=papers,desk,shelf,store paper6=0 listen6=0 minute6=0 " +
                         "sign6=0 help6=0 pay6=0 look:year6=hayoung,taemin,cha,mom", null),
            // Nobody knows anything, he accuses her of all of it, and signs. Then once more, and this time he doesn't.
            ["signed"] = ("app,toldMom,question_school,anonymous5,sameGate,his_lane,hers_lane", "look:ten=wait seo6=1 look:car6=her,wait look:centre6=wait paper6=2 listen6=2 minute6=1 sign6=1",
                          "paper6=1 listen6=1 minute6=0 sign6=0 help6=0 pay6=1 look:year6=mom,wait"),
            // Mom knows the rule and hangs up, but he tells her that he's fine, and nobody is on the stairs.
            ["fine"] = (GoodNight + ",momReady,voiceStick,nameList,tag,his_home,hers_plant", "look:ten=proof,wait seo6=2 look:car6=files,coupons,wait look:centre6=clock,cert,store,shelf,wait paper6=1 listen6=1 minute6=2 sign6=0 help6=1 " +
                        "pay6=1 look:year6=cha,taemin,wait", null),
            // Taemin sits beside him, and he once told him the truth.
            ["taemin"] = ("trip,toldArin,question_debt,taeminTold,motherCall,arinWithMom,formsLady,baekSaved,his_plant,hers_lane", "look:ten=arin,wait seo6=0 look:car6=workphone,files,wait look:centre6=desk,clock,papers,wait paper6=0 listen6=0 " +
                          "minute6=1 sign6=0 help6=0 pay6=0 look:year6=taemin,mom,wait", null),
            // The detective has been listening all the time, and Mom believes the voice.
            ["line"] = ("toldMom,cameForward,question_dad,car,hayoungWitness,sawNotebook,his_lane,hers_home", "look:ten=ryu,proof,taemin,wait seo6=1 look:car6=coupons,wait look:centre6=shelf,papers,store,wait paper6=0 listen6=2 minute6=0 sign6=0 help6=0 " +
                        "pay6=0 look:year6=hayoung,cha,wait", null),
            // Nobody hears him: he says nothing, she lets him go, and the second time he signs to make it stop.
            ["nobody"] = ("motel,momFell,question_debt,taeminHalf,sameGate,his_home,hers_home", "look:ten=mom,wait seo6=0 look:car6=files,wait look:centre6=papers,wait paper6=0 listen6=1 minute6=1 sign6=0 help6=1 pay6=0 look:year6=mom,taemin,wait",
                          "paper6=2 listen6=2 minute6=1 sign6=1"),
            // The two other answers to a mother who believes it.
            ["stop"] = ("app,question_dad,car,taeminHalf,sameGate,his_plant,hers_plant", "look:ten=wait seo6=1 look:car6=coupons,her,wait look:centre6=clock,wait paper6=0 listen6=0 minute6=1 sign6=0 help6=1",
                        "paper6=1 listen6=0 minute6=0 sign6=0 help6=2 pay6=1 look:year6=hayoung,wait"),
            // Mom asks the family's question, and nobody but the family has the answer. He says nothing, and nobody comes.
            ["asks"] = ("toldMom,trip,toldArin,question_dad,ohKnows,taeminHalf,momAsks,formsLady,boyRefused,baekSaved,arinSent,arinWithMom,his_home,hers_lane", "look:ten=proof,wait seo6=0 look:car6=files,coupons,wait look:centre6=clock,wait paper6=0 " +
                        "listen6=1 minute6=0 sign6=0 help6=1 pay6=0 look:year6=hayoung,wait", null),
            // Only Mom knows where he is, and only since 23:47: the police take ten minutes.
            ["late"] = ("motel,question_school,leaked,lost_2410000,momReady,voiceStick,nameList,taeminHalf,his_lane,hers_home", "look:ten=wait seo6=1 look:car6=workphone,wait look:centre6=store,wait paper6=1 listen6=1 minute6=1 sign6=0 help6=0 " +
                        "pay6=1 look:year6=taemin,wait", null),
            // Everybody is waiting to hear from him, and he signs. The second time the voice has the answer, and he signs to stop it.
            ["given"] = ("cameForward,question_school,leaked,momAsks,taeminHalf,sawNotebook,his_plant,hers_home", "look:ten=taemin,ryu,arin,wait seo6=0 look:car6=her,wait look:centre6=cert,wait paper6=0 listen6=0 minute6=1 sign6=1",
                         "paper6=1 listen6=1 minute6=1 sign6=0 help6=1"),
            // The detective listens, but she says nothing, and the store behind the wall is in Doyun's name. Her car has heard the family's answer.
            ["free"] = ("toldMom,question_dad,car,seoHeard,momAsks,taeminHalf,hayoungWitness,his_lane,hers_plant", "look:ten=ryu,wait seo6=1 look:car6=files,wait look:centre6=store,wait paper6=1 listen6=2 minute6=1 sign6=0 help6=2 pay6=0 look:year6=mom,wait", null),
        };

        IEnumerator Story6(string name)
        {
            var (past, plan, again) = SixthWays[name];
            StoryPast.ForceFifth = past;
            StoryDirector.ChapterNow = 6;
            yield return ByPlan(plan);
            if (again == null)
                yield break;
            var before = StoryDirector.Current;
            Press(Loc.Ko ? "23시 40분부터" : "From 23:40");
            yield return Until(() => StoryDirector.Current != null && StoryDirector.Current != before && StoryDirector.Current.State.Length > 0, 20f, "the low chair again");
            yield return ByPlan(again, false);
        }
    }
}
#endif
