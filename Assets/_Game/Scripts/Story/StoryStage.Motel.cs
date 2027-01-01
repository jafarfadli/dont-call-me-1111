using System;
using System.Collections.Generic;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>How a door of the motel stands.</summary>
    public enum StoryDoor { Shut, Chained, Open }

    /// <summary>
    /// What chapter 2 brought to the stage: the doors of rooms 304 and 305 with their chains, the curtains, the trains
    /// past the window, the wall clocks, the monitor over Mom's bed, and Doyun's wrist with Dad's watch on it.
    /// </summary>
    public partial class StoryStage
    {
        /// <summary>The hand of a clock, modelled at 12, turned about the middle of its dial.</summary>
        class Hand
        {
            readonly Transform t;
            readonly Quaternion home;
            readonly Vector3 axis;

            /// <param name="outward">The way the dial looks.</param>
            public Hand(Transform t, Vector3 outward)
            {
                this.t = t;
                home = t.localRotation;
                axis = Quaternion.Inverse(t.rotation) * outward;
            }

            /// <summary>So many degrees clockwise from 12, as whoever reads the clock sees it.</summary>
            public void Turn(float degrees) => t.localRotation = home * Quaternion.AngleAxis(degrees, axis);
        }

        class MotelDoor
        {
            public Transform door;
            public Quaternion shut;
            public GameObject chain, glow;
            /// <summary>How wide it stands when somebody opens it, in degrees.</summary>
            public float wide;
            public float from, to, seconds = 1f, t = 1f;
        }

        /// <summary>As far as a chain lets a door go: the chain is modelled for it (ON_THE_CHAIN in story_sets.py).</summary>
        const float OnTheChain = 15f;
        const float TrainFrom = -3.6f, TrainTo = 4.6f, TrainSeconds = 3.4f;
        /// <summary>Four beats of the heart are on the monitor's picture.</summary>
        const float HeartSeconds = 1.07f, HeartsWide = 4f;

        readonly Dictionary<int, MotelDoor> rooms = new Dictionary<int, MotelDoor>();
        readonly List<Hand> hourHands = new List<Hand>(), minuteHands = new List<Hand>(), secondHands = new List<Hand>();
        Hand wristHour, wristMinute, wristSecond;
        Transform wristDial, wristEye;
        Transform train;
        Vector3 trainHome;
        float trainTime = -1f;
        Renderer monitor;
        float heartTime;
        /// <summary>Double: near midnight a float of seconds is too coarse to add a fast computer's frame to.</summary>
        double wristSeconds;
        float wristSpeed = 1f;
        Transform stool;
        Vector3 stoolHome;
        Quaternion stoolStill;
        Transform keeper;
        Quaternion keeperStill;
        float keeperTime;

        /// <summary>The machine beside Mom's bed has counted one more.</summary>
        public event Action Beeped;

        bool InMotel => Place is StoryPlace.Motel or StoryPlace.MotelDusk or StoryPlace.MotelNight;

        void PrepareMotel()
        {
            foreach (var (room, wide) in new[] { (304, 105f), (305, 75f) })
            {
                var door = Find("DOOR_" + room);
                if (door != null)
                    rooms[room] = new MotelDoor { door = door, shut = door.rotation, chain = Find("CHAIN_" + room)?.gameObject, glow = Find("GLOW_" + room)?.gameObject, wide = wide };
            }
            train = Find("TRAIN_Window");
            if (train != null)
                trainHome = train.position;
            monitor = Find("MONITOR_Screen")?.GetComponent<Renderer>();
            stool = Find("STOOL304");
            if (stool != null)
                (stoolHome, stoolStill) = (stool.position, stool.rotation);
            keeper = Find("Innkeeper");
            if (keeper != null)
                keeperStill = keeper.localRotation;
            // Room 304's clock and the lobby's hang on west walls, room 305's, the hospital's, the break room's and the office's on north ones; the station's looks west.
            foreach (var (clock, outward) in new[] { ("CLOCK304", Vector3.right), ("CLOCKL", Vector3.right), ("CLOCK305", Vector3.back), ("CLOCKH", Vector3.back), ("CLOCKB", Vector3.back), ("CLOCKS", Vector3.left), ("CLOCKF", Vector3.back), ("CLOCKC", Vector3.back) })
            {
                Add(hourHands, clock + "_Hour", outward);
                Add(minuteHands, clock + "_Minute", outward);
                Add(secondHands, clock + "_Second", outward);
            }
            if (wrist != null)
            {
                foreach (var t in wrist.GetComponentsInChildren<Transform>(true))
                    switch (t.name)
                    {
                        case "Wrist_Dial": wristDial = t; break;
                        case "Wrist_Eye": wristEye = t; break;
                        case "Wrist_Hour": wristHour = new Hand(t, Vector3.up); break;
                        case "Wrist_Minute": wristMinute = new Hand(t, Vector3.up); break;
                        case "Wrist_Second": wristSecond = new Hand(t, Vector3.up); break;
                    }
            }

            void Add(List<Hand> to, string name, Vector3 outward)
            {
                if (Find(name) != null)
                    to.Add(new Hand(Find(name), outward));
            }
        }

        /// <summary>The place as nobody has touched it yet.</summary>
        void ResetMotel()
        {
            foreach (int room in rooms.Keys)
            {
                SetDoor(room, StoryDoor.Shut, 0f);
                SetChain(room, true);
                SetGlow(room, false);
            }
            foreach (string prop in new[] { "PROP_Flyer", "PROP_Letter", "PROP_RoomPhone", "PROP_DeskPhone", "PROP_Jacket" })
                Find(prop)?.gameObject.SetActive(true);
            stool?.SetPositionAndRotation(stoolHome, stoolStill);
            SetCurtain(Place != StoryPlace.Motel);
            trainTime = -1f;
            train?.gameObject.SetActive(false);
            wrist?.SetActive(false);
            heartTime = 0f;
        }

        /// <summary>Somebody in the room opens its door, or shuts it.</summary>
        public void SetDoor(int room, StoryDoor how, float seconds)
        {
            if (!rooms.TryGetValue(room, out var d))
                return;
            d.from = Mathf.Lerp(d.from, d.to, Mathf.SmoothStep(0f, 1f, d.t));
            d.to = how switch { StoryDoor.Open => d.wide, StoryDoor.Chained => OnTheChain, _ => 0f };
            d.seconds = Mathf.Max(0.01f, seconds);
            d.t = seconds > 0f ? 0f : 1f;
            d.door.gameObject.SetActive(true);
            if (how == StoryDoor.Open)
                SetChain(room, false);
            TurnDoor(d);
        }

        /// <summary>The door is not there at all: he looks through its peephole.</summary>
        public void HideDoor(int room)
        {
            if (rooms.TryGetValue(room, out var d))
                d.door.gameObject.SetActive(false);
        }

        /// <summary>The chain is across the door.</summary>
        public void SetChain(int room, bool on)
        {
            if (rooms.TryGetValue(room, out var d))
                d.chain?.SetActive(on);
        }

        /// <summary>There is light in the room: it comes out under the door.</summary>
        public void SetGlow(int room, bool on)
        {
            if (rooms.TryGetValue(room, out var d))
                d.glow?.SetActive(on);
        }

        static void TurnDoor(MotelDoor d) =>
            d.door.rotation = Quaternion.AngleAxis(-Mathf.Lerp(d.from, d.to, Mathf.SmoothStep(0f, 1f, d.t)), Vector3.up) * d.shut;

        /// <summary>The stool of room 304 went over: it lies on its side, clear of where Mom fell, its legs towards her.</summary>
        public void TipStool()
        {
            // The seat is wider than the feet, so what stood up lies nearly level.
            var up = new Vector3(0.75f, 0.09f, -0.66f);
            stool?.SetPositionAndRotation(new Vector3(1.32f, 0.136f, 1.88f), Quaternion.FromToRotation(Vector3.up, up) * stoolStill);
        }

        /// <summary>The curtains of room 304.</summary>
        public void SetCurtain(bool shut)
        {
            Find("CURTAIN_Open")?.gameObject.SetActive(!shut);
            Find("CURTAIN_Shut")?.gameObject.SetActive(shut);
        }

        /// <summary>A train goes past the window of room 304 (Sfx.TrainPass has its noise).</summary>
        public void RunTrain() => trainTime = 0f;

        // ---------------------------------------------------------------- Dad's watch on his arm

        /// <summary>He holds the watch up to his eyes. The arm comes into the picture where the eyes will find it; look at <see cref="WatchDial"/>.</summary>
        /// <param name="eye">Where his eyes are.</param>
        /// <param name="ahead">Which way he sits.</param>
        /// <param name="seconds">What the watch says, in seconds since midnight.</param>
        /// <param name="speed">See <see cref="SetWatch"/>.</param>
        public void HoldWatch(Vector3 eye, Vector3 ahead, float seconds, float speed = 1f)
        {
            if (wrist == null || wristEye == null)
                return;
            ahead.y = 0f;
            wrist.SetActive(true);
            var at = wrist.transform;
            at.SetPositionAndRotation(Vector3.zero, Quaternion.LookRotation(ahead.normalized, Vector3.up));
            at.position = eye - wristEye.position;
            wristSeconds = seconds;
            wristSpeed = speed;
            TurnWrist();
        }

        public Vector3 WatchDial => wristDial != null ? wristDial.position : Vector3.zero;

        /// <summary>What the watch on his arm says, in seconds since midnight.</summary>
        public double WristSeconds => wristSeconds;

        public void SetWristSpeed(float speed) => wristSpeed = speed;

        public void LowerWatch() => wrist?.SetActive(false);

        void TurnWrist()
        {
            // It ticks: a step each second, unless it runs wild.
            double s = Mathf.Abs(wristSpeed) > 3f ? wristSeconds : Math.Floor(wristSeconds);
            wristSecond?.Turn(Around(s, 60) * 360f);
            wristMinute?.Turn(Around(s, 3600) * 360f);
            wristHour?.Turn(Around(s, 12 * 3600) * 360f);

            // The part of the way round, from 0 to 1, also when the time runs back past midnight.
            static float Around(double seconds, double whole) => (float)(seconds / whole - Math.Floor(seconds / whole));
        }

        // ---------------------------------------------------------------- every frame

        void TickMotel(float dt)
        {
            if (wrist != null && wrist.activeSelf && !Mathf.Approximately(wristSpeed, 0f))
            {
                double before = wristSeconds;
                wristSeconds += (double)dt * wristSpeed;
                TurnWrist();
                if (Mathf.Abs(wristSpeed) <= 3f && Math.Floor(before) != Math.Floor(wristSeconds))
                    Ticked?.Invoke();
            }
            if (!InMotel && Place != StoryPlace.Hospital && !IsBreak(Place) && Place != StoryPlace.Centre && !AtStation && !OnTheFloor)
                return;
            foreach (var d in rooms.Values)
                if (d.t < 1f)
                {
                    d.t = Mathf.Min(1f, d.t + dt / d.seconds);
                    TurnDoor(d);
                }
            foreach (var hand in hourHands)
                hand.Turn(Mathf.Repeat(GameClock.Minutes / 60f, 12f) * 30f);
            foreach (var hand in minuteHands)
                hand.Turn(Mathf.Repeat(Mathf.Floor(GameClock.Minutes), 60f) * 6f);
            if (Frozen)
                return;
            roomSeconds += dt;
            foreach (var hand in secondHands)
                hand.Turn(Mathf.Floor(Mathf.Repeat(roomSeconds, 60f)) * 6f);
            if (trainTime >= 0f && train != null)
            {
                trainTime += dt;
                float way = trainTime / TrainSeconds;
                train.gameObject.SetActive(way < 1f);
                train.position = trainHome + Vector3.right * (Mathf.Lerp(TrainFrom, TrainTo, way) - TrainFrom);
                if (way >= 1f)
                    trainTime = -1f;
            }
            if (keeper != null && InMotel)
            {
                keeperTime += dt;
                keeper.localRotation = keeperStill * Quaternion.Euler(0f, 0f, (Mathf.PerlinNoise(keeperTime * 0.35f, 2.2f) - 0.5f) * 9f);
            }
            if (monitor != null && Place == StoryPlace.Hospital)
            {
                float beats = Mathf.Floor(heartTime / HeartSeconds);
                heartTime += dt;
                if (Mathf.Floor(heartTime / HeartSeconds) != beats)
                    Beeped?.Invoke();
                monitor.GetPropertyBlock(block);
                block.SetVector(BaseMapSt, new Vector4(1f, 1f, Mathf.Repeat(heartTime / HeartSeconds / HeartsWide, 1f), 0f));
                monitor.SetPropertyBlock(block);
            }
        }

        float roomSeconds = 12f;
    }
}
