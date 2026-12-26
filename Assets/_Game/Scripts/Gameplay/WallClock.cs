using System;
using DontCallMe.Flow;
using DontCallMe.UI;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DontCallMe.Gameplay
{
    /// <summary>
    /// The clock over the cork board tells the time: the day's own (<see cref="GameClock"/>) while a day is played, and
    /// the player's wherever else the room is shown. The second hand ticks once a second and stops with a paused day.
    /// </summary>
    public class WallClock : MonoBehaviour
    {
        /// <summary>A hand, and where the model has it: degrees clockwise from twelve (Tools/ArtGen/blender/bedroom_props.py).</summary>
        class Hand
        {
            public Transform at;
            public float drawn;
            public Vector3 from;
            public Quaternion turned;
        }

        Hand hour, minute, second;
        Vector3 middle, towardRoom;
        bool dayTime;

        /// <summary>The parts of the model that move, so they are not joined with the furniture (MergeStatics).</summary>
        public static bool Moves(string part) => part.StartsWith("Clock_") && part.EndsWith("Hand");

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Watch()
        {
            SceneManager.sceneLoaded -= Find;
            SceneManager.sceneLoaded += Find;
        }

        static void Find(Scene scene, LoadSceneMode mode)
        {
            foreach (var root in scene.GetRootGameObjects())
                foreach (var t in root.GetComponentsInChildren<Transform>())
                    if (t.name == "Clock_Hands" && t.GetComponent<WallClock>() == null)
                        t.gameObject.AddComponent<WallClock>().dayTime = scene.name == SceneFlow.Room;
        }

        void Awake()
        {
            middle = transform.position;
            // The hands stand off the wall, toward the room.
            towardRoom = (middle - transform.parent.position).normalized;
            hour = Take("Clock_HourHand", 130f);
            minute = Take("Clock_MinuteHand", 120f);
            second = Take("Clock_SecondHand", 205f);
        }

        Hand Take(string name, float drawn)
        {
            var t = transform.Find(name);
            return t == null ? null : new Hand { at = t, drawn = drawn, from = t.position - middle, turned = t.rotation };
        }

        void Update()
        {
            float minutes = dayTime ? GameClock.Minutes : (float)DateTime.Now.TimeOfDay.TotalMinutes;
            Turn(hour, minutes * 0.5f);
            Turn(minute, minutes * 6f);
            Turn(second, (dayTime ? Mathf.FloorToInt(Time.time) % 60 : DateTime.Now.Second) * 6f);
        }

        /// <summary>Seen from the room, clockwise.</summary>
        void Turn(Hand hand, float degrees)
        {
            if (hand == null)
                return;
            var turn = Quaternion.AngleAxis(degrees % 360f - hand.drawn, towardRoom);
            hand.at.SetPositionAndRotation(middle + turn * hand.from, turn * hand.turned);
        }
    }
}
