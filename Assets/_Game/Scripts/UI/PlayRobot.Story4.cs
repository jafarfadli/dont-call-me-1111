#if UNITY_EDITOR
using System.Collections;
using System.Collections.Generic;
using DontCallMe.Story;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot in the Story's fourth chapter: "story4:warm" and the others in <see cref="FourthWays"/>, one way through it
    /// each. A way names what chapter 3 left behind and what to do wherever the chapter waits for the player.
    /// </summary>
    public partial class PlayRobot
    {
        static readonly Dictionary<string, (string past, string plan)> FourthWays = new Dictionary<string, (string, string)>
        {
            // The best evening there is: an alibi, room 305 let out, the old man kept talking, and Arin reads between the lines.
            ["warm"] = ("toldMom,trip,askedBank,trusted,leeSaved,toldArin,knowsLockers,reportedLocker,car,question_dad", "siwoo4=0 look:station4=camera,ryu,arin,locker,wait ryu4=0 handler=0,1 boy4=0,0 told4=0 " +
                        "look:lane=plates,pasta,door jang4=2 hayoung4=1,1 baek4=2,1,1,1,1 look:break4=board,voice,window,cha,backdoor,wait cha4=0 no4=0 arin4a=1 arin4q=1 arin4b=0 arin4c=1 " +
                        "look:grab=voiceStick,nameList,wait cha5=0 pay4=0 lane4=2 mine4=0"),
            // The app still listens: everything goes as the cards say, the old lady's envelope stays in his pocket, and the 112 he rings is the ring's.
            ["script"] = ("app,toldMom,motel,momFell,envelopeTaken,lost_2410000,question_school", "siwoo4=1 app4=1 look:station4=camera,wait handler=1 boy4=2 told4=1 look:lane=door jang4=0 hayoung4=0 baek4=0,0,0 " +
                          "look:break4=file,set,box,wait no4=1 arin4a=0 arin4q=0 arin4b=0 arin4c=0 look:grab=wait cha5=1 pay4=1 lane4=0 mine4=2"),
            // He says no to the man on the phone and the truth to everybody else, and each time booth five takes over, at half past eight the copy; what lay in locker 17 is fetched.
            ["truth"] = ("app,trip,namedOksoon,envelopeBack,question_debt", "siwoo4=0 app4=0 look:station4=ryu,wait ryu4=1 handler=2 boy4=1 told4=3 look:lane=pasta,door jang4=1 hayoung4=3 baek4=3 " +
                         "look:break4=cha,voice,board,wait cha4=1 no4=0 arin4a=2 look:grab=ownFile,wait cha5=1 pay4=0 lane4=1 mine4=1"),
            // Nobody at home with Mom; a boy who does not come for the bag; a card that is read out with the wrong year.
            ["boy"] = ("namedCha,toldArin,envelopeTaken,lost_500000", "siwoo4=1 look:station4=police,camera,wait handler=1 boy4=1 told4=2 look:lane=door jang4=0 hayoung4=2 baek4=0,0,0 " +
                       "look:break4=backdoor,cha,window,wait cha4=2 no4=1 arin4a=0 arin4b=2 arin4c=2 look:grab=nameList,ownFile,wait cha5=0 pay4=1 lane4=0 mine4=0"),
            // Arin at home with Mom and the question answered rightly, which is the wrong thing to do tonight.
            ["right"] = ("toldMom,toldArin,trusted,leeSaved,car,question_debt", "siwoo4=0 look:station4=arin,locker,wait handler=1 boy4=0,1 told4=1 look:lane=plates,door jang4=2 hayoung4=1,0 baek4=1,2,0,0,0 " +
                         "look:break4=file,voice,wait no4=0 arin4a=0 arin4q=0 arin4b=0 arin4c=2 look:grab=voiceStick,wait cha5=0 pay4=0 lane4=1 mine4=1"),
        };

        IEnumerator Story4(string name)
        {
            var (past, plan) = FourthWays[name];
            StoryPast.ForceThird = past;
            // One of them sat in room 304 in chapter 2, and heard the girl next door.
            StoryPast.ForceSecond = name == "boy" ? "motel,heard305" : null;
            StoryDirector.ChapterNow = 4;
            yield return ByPlan(plan);
        }
    }
}
#endif
