#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Story;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot in the Story's third chapter: "story3:trust" and the others in <see cref="ThirdWays"/>, one way through it
    /// each. A way names what chapter 2 left behind and what to do wherever the chapter waits for the player.
    /// </summary>
    public partial class PlayRobot
    {
        static readonly Dictionary<string, (string past, string plan)> ThirdWays = new Dictionary<string, (string, string)>
        {
            // Everybody warned, the picture seen through, the car, and the question only the family can answer.
            ["trust"] = ("toldMom,trip,askedBank,toldArin,arinCame", "question=0 tell=0 look:lunch=school,taemin,wait school=0 coffee=0 cha_again=0 voice=0,1,1 face=0,0,0 seo=0 " +
                         "look:car=coupons,workphone,files,talk,wait tellarin=0 which=2 look:hall=board,police,lockers clone=0 lee=1,1 locker=0 home=0 ryu=1"),
            // The app hears it all: the money goes, the bank and the police are the ring, and Siwoo does not believe him.
            ["app"] = ("app,toldMom,motel,momFell,loanReal", "momphone=0 question=0 tell=1 look:lunch=list,taemin,wait coffee=1 cha_again=1 voice=1 recovery=2,0 schoolphone=0 seo=1 buscall=1,1 " +
                       "which=0,0,0 look:hall=lockers envelope=1 locker=0 home=1 ryu=0"),
            // From the wall phone, the app deleted; by bus, with Arin and the real 112; the morning, and the survey.
            ["wall"] = ("app,trip,askedTaemin,namedOksoon,arinCame", "momphone=1 question=1 tell=0 look:lunch=delete,school,wait school=1 cha_again=0 voice=2 seo=1 buscall=0,0 which=3,3 " +
                        "look:hall=police,lockers clone=1 lee=0,2 locker=1 home=0 ryu=1"),
            // Nobody knows chapter 2; he pays before the picture, and tells Siwoo what he owes.
            ["debt"] = (null, "question=2 tell=0 look:lunch=wait cha_again=0 voice=0,2 face=0,3 recovery=0 seo=0 look:car=wait tellarin=1 which=5 look:hall=lockers clone=0 lee=2 locker=1 home=1 ryu=0"),
            // Too late, and the envelope goes to the railway police.
            ["police"] = ("toldMom,arinCame", "question=1 tell=0 look:lunch=school,wait school=1 cha_again=0 voice=0,0,1 face=0,2,1 seo=0 look:car=talk,wait tellarin=0 which=0,0,0 look:hall=lockers envelope=0 locker=0 home=0 ryu=1"),
            // Too late, and he takes it himself.
            ["take"] = ("motel", "question=1 tell=1 look:lunch=taemin,list,wait coffee=1 cha_again=1 voice=2 seo=1 buscall=2 which=0,0,0 look:hall=board,lockers envelope=2 locker=1 home=1 ryu=0"),
        };

        IEnumerator Story3(string name)
        {
            var (past, plan) = ThirdWays[name];
            StoryPast.ForceSecond = past;
            StoryDirector.ChapterNow = 3;
            yield return ByPlan(plan);
        }
    }
}
#endif
