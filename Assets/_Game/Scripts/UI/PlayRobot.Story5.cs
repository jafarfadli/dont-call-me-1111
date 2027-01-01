#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Story;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot in the Story's fifth chapter: "story5:quiet" and the others in <see cref="FifthWays"/>, one way through it
    /// each. A way names what chapter 4 left behind and what to do wherever the chapter waits for the player.
    /// </summary>
    public partial class PlayRobot
    {
        const string GoodEvening = "toldMom,trip,askedBank,trusted,leeSaved,toldArin,knowsLockers,car,sawCarVouchers,sawCarPhone,sawCarFiles,question_dad,ryuCalled,arinHome,boyWarned,toldArin4,hayoungSaved,baekSaved,arinUnderstood,sawPasta";

        static readonly Dictionary<string, (string past, string plan)> FifthWays = new Dictionary<string, (string, string)>
        {
            // The best evening there is: the detective first, a gate for each of them, and the right thing said three times.
            ["quiet"] = (GoodEvening + ",ownFile,arinSent", "lane5=1 forward5=0 oh5=0 board=ahead look:night5=hayoung,mom,arin,papers,baek,wait mom5=0 taeminplace=0 seoplace=1 jang5=0,1 light5=1 " +
                         "deny1=0 deny2=0 deny3=0 look:locker5=cash,vouchers,notebook seo5=0 drive5=0"),
            // The app still listens, Arin is in the lane, and he asks the man himself. He tells nobody, and both of them the same place.
            ["same"] = ("app,phoneHeard,toldMom,motel,momFell,lost_2410000,question_school,arinKnowsWhere,arinKnowsMoney,voiceStick,nameList,leaked,vanPlate", "lane5=1 mom47=1 forward5=2 oh5=1 board=back look:night5=stick,names,arin,wait " +
                        "taeminplace=2 seoplace=2 jang5=0,2 light5=0 deny1=0 deny2=2 deny3=1 look:locker5=notebook,wait seo5=1 drive5=1"),
            // The keys in the box, 112 without a name, Taemin at the sink at home, and a seat beside him in her car.
            ["home"] = ("app,appGone,trip,toldArin,question_debt,leaked,nameList,ownFile,sawPasta", "lane5=0 mom47=0 forward5=1 oh5=0 board=ahead look:night5=tag,hayoung,mom,baek,names,wait mom5=1 taeminplace=1 seoplace=0 jang5=1 light5=1 " +
                        "deny1=2 deny2=1 deny3=2 look:locker5=vouchers,cash,wait seo5=0 drive5=2"),
            // Nothing carried off and nothing learnt: he waits half an hour over his tea, and lets her drive.
            ["empty"] = ("toldMom,app,phoneHeard,question_school,momFell", "lane5=2 mom47=0 forward5=0 oh5=1 board=back look:night5=wait taeminplace=0 seoplace=0 jang5=2 light5=0 deny1=1 deny2=2 deny3=0 " +
                         "look:locker5=cash,wait seo5=1 drive5=0"),
            // Everything asked of Mom, and the lane for him alone. The call at 23:41 he cuts off.
            ["lane"] = (GoodEvening + ",boyRefused,voiceStick,nameList,ownFile,vanPlate,app,phoneHeard", "lane5=0 forward5=0 oh5=0 board=ahead look:night5=mom,papers,stick,tag,hayoung,baek,wait mom5=2 taeminplace=2 seoplace=1 jang5=0,0 light5=1 " +
                        "deny1=1 deny2=2 deny3=0 look:locker5=notebook,cash,vouchers seo5=0 drive5=2 wrongway=hang"),
        };

        IEnumerator Story5(string name)
        {
            var (past, plan) = FifthWays[name];
            StoryPast.ForceFourth = past;
            StoryDirector.ChapterNow = 5;
            yield return ByPlan(plan);
        }

        /// <summary>The list on the back of the red letter: every square of a row until the name in it is out.</summary>
        IEnumerator TheBoard(StoryDirector story, bool ahead)
        {
            yield return Wait(0.6f);
            for (int person = 0; person < 8; person++)
            {
                for (int i = 0; i < 4; i++)
                {
                    story.OnBoard(person, ahead ? i : 3 - i);
                    yield return Wait(0.25f);
                }
                if (person == 2)
                    yield return Shot("board_halfway", 0.4f);
            }
            yield return Shot("board_done", 1.4f);
            yield return Tap(UnityEngine.InputSystem.Key.Space);
        }
    }
}
#endif
