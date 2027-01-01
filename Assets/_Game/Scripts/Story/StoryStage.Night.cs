using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// What the last two chapters brought to the stage: the break room and the car by night, a counselling room, a table by
    /// a window, the fourth floor a year later, and doors that swing.
    /// </summary>
    public partial class StoryStage
    {
        [SerializeField] GameObject centre;
        [SerializeField] GameObject pasta;
        [Tooltip("What the car drives past, and towards, at night.")]
        [SerializeField] Material carCityNight;
        [SerializeField] Material carRoadNight;

        /// <summary>A door on a hinge: how wide it opens, in degrees (as it was modelled, seen from above, against the clock).</summary>
        class Swinging
        {
            public Transform door;
            public Quaternion shut;
            public float wide, from, to, seconds = 1f, t = 1f;

            public void Turn() => door.rotation = Quaternion.AngleAxis(-wide * Mathf.Lerp(from, to, Mathf.SmoothStep(0f, 1f, t)), Vector3.up) * shut;
        }

        readonly Dictionary<string, Swinging> swinging = new Dictionary<string, Swinging>();
        /// <summary>What the car's pictures are by day, in the order of <see cref="carViews"/>.</summary>
        readonly List<Material> carDay = new List<Material>();
        readonly List<Renderer> carViews = new List<Renderer>();
        Transform flame;
        Vector3 flameSize;
        float flameTime;
        Renderer centrePhone;
        readonly List<Light> tubes = new List<Light>();
        /// <summary>What his hands move about in these rooms.</summary>
        static readonly string[] NightProps = { "PROP_Cash", "PROP_Vouchers", "PROP_Notebook", "PROP_Papers", "PROP_Recorder", "PROP_FileDoyun", "PROP_FileDad", "PROP_Keys", "PROP_WatchP", "PROP_PhoneP" };

        static bool IsBreak(StoryPlace place) => place is StoryPlace.Break or StoryPlace.BreakNight or StoryPlace.BreakDark;
        static bool IsCar(StoryPlace place) => place is StoryPlace.Car or StoryPlace.CarNight;

        /// <summary>The free chair's side of the round table on the floor a year later, where one stands to see all of them.</summary>
        public Vector3 AmongThem => Vector3.Lerp(Mark("eye_year_fl"), Mark("year_fl"), 0.35f) + Vector3.up * 0.1f;

        /// <summary>At the end of the bench, out of the way of whoever goes to the lockers in the dark.</summary>
        public Vector3 BehindTheTable => new Vector3(-1.25f, 1.24f, 1.25f);

        /// <summary>On his feet, a step from the chair he was sitting on.</summary>
        public Vector3 BesideHisChair => new Vector3(Mark("taemin_br").x - 0.3f, 0f, Mark("taemin_br").z - 0.42f);

        /// <summary>Before Doyun's locker in the break room.</summary>
        public Vector3 AtTheLockers => new Vector3(Mark("locker_br").x - 0.7f, 0f, Mark("locker_br").z + 0.1f);

        /// <summary>Before the letterboxes of the Hanil Building, and behind whoever stands there.</summary>
        public Vector3 AtTheLetterboxes => new Vector3(Mark("plates_str").x - 0.2f, 0f, Mark("plates_str").z - 0.55f);
        public Vector3 BehindHimInTheLane => new Vector3(Mark("plates_str").x - 1.35f, 1.58f, Mark("plates_str").z - 2.6f);

        /// <summary>Before the cork board on the floor a year later, and the stool at the round table that faces the door.</summary>
        public Vector3 AtTheThankYous => new Vector3(0.9f, 0f, -1.35f);
        public Vector3 ArinsStool => new Vector3(Mark("year_fl").x + 0.904f, 0f, 0.148f);

        void PrepareNight()
        {
            foreach (var (name, wide) in new[] { ("DOOR_Store", 100f), ("DOOR_Centre", 95f), ("DOOR_TaeminLocker", 105f) })
                if (Find(name) is Transform door)
                    swinging[name] = new Swinging { door = door, shut = door.rotation, wide = wide };
            foreach (string name in new[] { "City_CarL", "City_CarR", "City_CarB", "Car_Road" })
                if (Find(name)?.GetComponent<Renderer>() is Renderer r)
                {
                    carViews.Add(r);
                    carDay.Add(r.sharedMaterial);
                }
            flame = Find("GLOW_Flame_ps");
            if (flame != null)
                flameSize = flame.localScale;
            centrePhone = Find("CentrePhone_Screen")?.GetComponent<Renderer>();
            foreach (string name in new[] { "NIGHT_TableTube", "NIGHT_LockerTube" })
                if (Find(name)?.GetComponent<Light>() is Light tube)
                    tubes.Add(tube);
        }

        /// <summary>Somebody puts the light on in the break room, and everybody stays where they are.</summary>
        public void PutTheLightOn()
        {
            Place = StoryPlace.BreakNight;
            ApplyMood(Place);
            foreach (var tube in tubes)
                tube.enabled = true;
        }

        void ResetNight()
        {
            foreach (var tube in tubes)
                tube.enabled = Place != StoryPlace.BreakDark;
            foreach (string door in swinging.Keys)
                Swing(door, false, 0f);
            for (int i = 0; i < carViews.Count; i++)
                carViews[i].sharedMaterial = Place != StoryPlace.CarNight ? carDay[i] : carViews[i].name == "Car_Road" ? carRoadNight : carCityNight;
            foreach (string prop in NightProps)
                Find(prop)?.gameObject.SetActive(true);
            // The form lies shut until he lifts it.
            Find("PROP_Carbon")?.gameObject.SetActive(false);
            SetRecorder(true);
            LightCentrePhone(false);
        }

        /// <summary>Opens or shuts one of the doors on hinges; at once when it takes no time.</summary>
        public void Swing(string name, bool open, float seconds = 0.8f)
        {
            if (!swinging.TryGetValue(name, out var d))
                return;
            d.from = Mathf.Lerp(d.from, d.to, Mathf.SmoothStep(0f, 1f, d.t));
            d.to = open ? 1f : 0f;
            d.seconds = Mathf.Max(0.01f, seconds);
            d.t = seconds > 0f ? 0f : 1f;
            d.Turn();
        }

        /// <summary>He lifts the form, and under it lies what it has been written through to.</summary>
        public void LiftTheForm() => Find("PROP_Carbon")?.gameObject.SetActive(true);

        /// <summary>The recorder's little light.</summary>
        public void SetRecorder(bool on) => Find("GLOW_Recorder")?.gameObject.SetActive(on);

        /// <summary>Somebody rings the phone on the desk.</summary>
        public void LightCentrePhone(bool on)
        {
            if (centrePhone == null)
                return;
            centrePhone.GetPropertyBlock(block);
            block.SetColor(BaseColor, on ? Color.white : new Color(0.07f, 0.07f, 0.1f));
            block.SetColor(EmissionColor, on ? new Color(0.8f, 0.8f, 0.8f) : Color.black);
            centrePhone.SetPropertyBlock(block);
        }

        void TickNightRooms(float dt)
        {
            foreach (var d in swinging.Values)
                if (d.t < 1f)
                {
                    d.t = Mathf.Min(1f, d.t + dt / d.seconds);
                    d.Turn();
                }
            if (flame != null && Place == StoryPlace.Pasta && !Frozen)
            {
                flameTime += dt;
                float high = 1f + 0.16f * (Mathf.PerlinNoise(flameTime * 2.4f, 3.1f) - 0.5f);
                flame.localScale = Vector3.Scale(flameSize, new Vector3(1f, high, high));
            }
        }
    }
}
