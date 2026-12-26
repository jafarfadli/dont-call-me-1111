using System.Collections.Generic;
using DontCallMe.Rendering;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>Where a beat of the chapter happens, and when: the same kitchen and plant look different later in the day.</summary>
    public enum StoryPlace { Home, Plant, Break, PlantLate, Bus, Night }

    /// <summary>
    /// The Story scene's stage. It holds the four sets (the family's kitchen, the juice plant, its break
    /// room, the bus) on the same spot, shows one at a time with that hour's things
    /// (objects named DAY_, LATE_ and NIGHT_) and light, and runs what moves in them: the bottles on
    /// the line, the city past the bus windows, the TV, Dad's watch. Places are found by the MARK_ empties the
    /// models carry (Tools/ArtGen/blender/story_sets.py).
    /// </summary>
    public class StoryStage : MonoBehaviour
    {
        /// <summary>The light of one place and hour.</summary>
        class Mood
        {
            public Vector3 sunDirection;
            public Color sun;
            public float sunIntensity;
            public Vector3 fillDirection;
            public Color fill;
            public float fillIntensity;
            public Color sky, side, ground;
            public Color background;
            /// <summary>See <see cref="DCMLook.Set"/>: lower where the eyes are close to small things.</summary>
            public float contact = 0.45f;
        }

        static readonly Dictionary<StoryPlace, Mood> Moods = new Dictionary<StoryPlace, Mood>
        {
            // First light through the kitchen window, the lamp still on over the table.
            [StoryPlace.Home] = new Mood
            {
                sunDirection = new Vector3(0.28f, -0.62f, -0.8f), sun = new Color(1f, 0.86f, 0.68f), sunIntensity = 1.35f,
                fillDirection = new Vector3(0.45f, -0.55f, -0.7f), fill = new Color(0.82f, 0.9f, 1f), fillIntensity = 0.42f,
                sky = new Color(0.58f, 0.64f, 0.78f), side = new Color(0.58f, 0.61f, 0.7f), ground = new Color(0.58f, 0.52f, 0.48f),
                background = new Color(0.62f, 0.68f, 0.78f),
            },
            // White tubes and high windows.
            [StoryPlace.Plant] = new Mood
            {
                sunDirection = new Vector3(0.3f, -0.95f, 0.35f), sun = new Color(0.96f, 1f, 0.98f), sunIntensity = 1.1f,
                fillDirection = new Vector3(-0.35f, -0.4f, 0.8f), fill = new Color(0.9f, 0.98f, 1f), fillIntensity = 0.42f,
                sky = new Color(0.66f, 0.72f, 0.78f), side = new Color(0.63f, 0.68f, 0.71f), ground = new Color(0.55f, 0.59f, 0.58f),
                background = new Color(0.7f, 0.78f, 0.86f),
            },
            // Noon in the window behind the table.
            [StoryPlace.Break] = new Mood
            {
                sunDirection = new Vector3(-0.35f, -0.72f, -0.62f), sun = new Color(1f, 0.95f, 0.84f), sunIntensity = 1.05f,
                fillDirection = new Vector3(0.1f, -0.8f, 0.55f), fill = new Color(1f, 0.95f, 0.86f), fillIntensity = 0.4f,
                sky = new Color(0.64f, 0.67f, 0.72f), side = new Color(0.62f, 0.63f, 0.64f), ground = new Color(0.62f, 0.57f, 0.52f), contact = 0.24f,
                background = new Color(0.72f, 0.82f, 0.9f),
            },
            // The last sun, low and red, through the plant's windows; one tube left on.
            [StoryPlace.PlantLate] = new Mood
            {
                sunDirection = new Vector3(0.42f, -0.42f, -0.8f), sun = new Color(1f, 0.52f, 0.26f), sunIntensity = 1.7f,
                fillDirection = new Vector3(0.5f, -0.3f, -0.8f), fill = new Color(1f, 0.6f, 0.38f), fillIntensity = 0.2f,
                sky = new Color(0.34f, 0.3f, 0.42f), side = new Color(0.36f, 0.29f, 0.36f), ground = new Color(0.36f, 0.26f, 0.26f),
                background = new Color(0.9f, 0.56f, 0.36f),
            },
            // Tubes inside, the city outside.
            [StoryPlace.Bus] = new Mood
            {
                sunDirection = new Vector3(0.15f, -1f, 0.1f), sun = new Color(0.95f, 0.98f, 1f), sunIntensity = 0.55f,
                fillDirection = new Vector3(0.5f, -0.5f, 0.4f), fill = new Color(1f, 0.92f, 0.78f), fillIntensity = 0.2f,
                sky = new Color(0.36f, 0.4f, 0.52f), side = new Color(0.33f, 0.36f, 0.48f), ground = new Color(0.26f, 0.27f, 0.36f),
                background = new Color(0.05f, 0.06f, 0.12f),
            },
            // The lamp over the table and nothing else.
            [StoryPlace.Night] = new Mood
            {
                sunDirection = new Vector3(0.28f, -0.62f, -0.8f), sun = new Color(0.45f, 0.56f, 0.9f), sunIntensity = 0.3f,
                fillDirection = new Vector3(0.2f, -0.9f, 0.1f), fill = new Color(0.5f, 0.58f, 0.9f), fillIntensity = 0.07f,
                sky = new Color(0.2f, 0.25f, 0.44f), side = new Color(0.19f, 0.22f, 0.39f), ground = new Color(0.16f, 0.16f, 0.28f),
                background = new Color(0.03f, 0.04f, 0.08f),
            },
        };

        public static readonly string[] Hours = { "DAY_", "LATE_", "NIGHT_" };
        static readonly int BaseMapSt = Shader.PropertyToID("_BaseMap_ST");
        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        static readonly int EmissionColor = Shader.PropertyToID("_EmissionColor");

        /// <summary>How much of the TV's picture is its own light, on top of the room's.</summary>
        const float TvGlow = 0.5f;

        [SerializeField] GameObject home;
        [SerializeField] GameObject plant;
        [SerializeField] GameObject breakRoom;
        [SerializeField] GameObject bus;
        [SerializeField] Light sun;
        [SerializeField] DCMLook look;
        [SerializeField] StoryCamera view;
        [Tooltip("The street lights that sweep through the bus.")]
        [SerializeField] Light street;
        [SerializeField] StoryActor[] actors;
        [Tooltip("Mom, lying on the kitchen floor.")]
        [SerializeField] GameObject momDown;

        public StoryPlace Place { get; private set; }
        public StoryCamera View => view;
        public GameObject MomDown => momDown;

        readonly Dictionary<string, Transform> marks = new Dictionary<string, Transform>();
        readonly List<(Transform t, string hour)> timed = new List<(Transform, string)>();
        readonly Dictionary<string, Transform> named = new Dictionary<string, Transform>();
        MaterialPropertyBlock block;
        Transform bottles;
        Vector3 bottlesHome;
        Renderer[] city;
        readonly List<(Transform t, Quaternion rotation)> passengers = new List<(Transform, Quaternion)>();
        float breath;
        Renderer tv;
        Transform secondHand, minuteHand, hourHand;
        float line = 1f;
        float lineSpeed;
        float travelled;
        float tvTime;
        int tvFrame;
        bool tvOn = true;
        float watchSpeed = 1f;
        float watchSeconds;
        bool ready;

        /// <summary>The bottles run, or the line stands still.</summary>
        public bool LineRunning { get; set; } = true;

        /// <summary>How fast the bus goes, 0 to 1 (it stops at the lights).</summary>
        public float BusSpeed { get; set; } = 1f;

        void Awake() => Prepare();

        /// <summary>Finds everything the stage moves (the editor's captures call it too).</summary>
        public void Prepare()
        {
            if (ready)
                return;
            ready = true;
            block = new MaterialPropertyBlock();
            foreach (var set in new[] { home, plant, breakRoom, bus })
            {
                if (set == null)
                    continue;
                foreach (var t in set.GetComponentsInChildren<Transform>(true))
                {
                    if (t.name.StartsWith("MARK_"))
                        marks[t.name.Substring(5)] = t;
                    foreach (string hour in Hours)
                        if (t.name.StartsWith(hour))
                            timed.Add((t, hour));
                    if (!named.ContainsKey(t.name))
                        named[t.name] = t;
                }
            }
            bottles = Find("Conveyor_Bottles");
            if (bottles != null)
                bottlesHome = bottles.localPosition;
            var sides = new List<Renderer>();
            foreach (string side in new[] { "City_L", "City_R" })
                if (Find(side) != null)
                    sides.Add(Find(side).GetComponent<Renderer>());
            city = sides.ToArray();
            tv = Find("TV_Screen")?.GetComponent<Renderer>();
            foreach (string key in new[] { "a", "b", "c" })
                if (Find("Passenger_" + key) != null)
                    passengers.Add((Find("Passenger_" + key), Find("Passenger_" + key).rotation));
            secondHand = Find("Watch_Second");
            minuteHand = Find("Watch_Minute");
            hourHand = Find("Watch_Hour");
        }

        /// <summary>The kitchen at the end: Mom on the floor and Arin kneeling behind her, both in the picture
        /// above the text box.</summary>
        public Vector3 BedsideView => Vector3.Lerp(MomDown.transform.position, Actor("arin").Face, 0.42f);

        /// <summary>From the bed to the kitchen when something falls there: the floor is above the text box.</summary>
        public Vector3 ThudView => Mark("night_door") + Vector3.down * 0.4f;

        /// <summary>Mom on the floor: her face and her hands.</summary>
        public Vector3 FallView => MomDown.transform.position + new Vector3(0f, 0.1f, 0f);

        public Transform Find(string name) => named.TryGetValue(name, out var t) ? t : null;

        /// <summary>Where a MARK_ empty stands (a warning and the origin when the model has none by that name).</summary>
        public Vector3 Mark(string name)
        {
            Prepare();
            if (marks.TryGetValue(name, out var t))
                return t.position;
            Debug.LogWarning($"[Story] No mark '{name}' in the sets.");
            return Vector3.zero;
        }

        public StoryActor Actor(string key)
        {
            foreach (var a in actors)
                if (a != null && a.Key == key)
                    return a;
            return null;
        }

        public IReadOnlyList<StoryActor> Actors => actors;

        /// <summary>Shows a place at its hour, empty of people.</summary>
        public void Go(StoryPlace place)
        {
            Prepare();
            Place = place;
            bool kitchen = place == StoryPlace.Home || place == StoryPlace.Night;
            bool works = place == StoryPlace.Plant || place == StoryPlace.PlantLate;
            home.SetActive(kitchen);
            plant.SetActive(works);
            breakRoom.SetActive(place == StoryPlace.Break);
            bus.SetActive(place == StoryPlace.Bus);
            string hour = place == StoryPlace.PlantLate ? "LATE_" : place == StoryPlace.Night ? "NIGHT_" : "DAY_";
            foreach (var (t, h) in timed)
                t.gameObject.SetActive(h == hour);
            if (place == StoryPlace.Night)
                SetChairFallen(false);
            foreach (var a in actors)
                if (a != null)
                    a.Leave(true);
            if (momDown != null)
                momDown.SetActive(false);
            LineRunning = place != StoryPlace.PlantLate;
            line = lineSpeed = LineRunning ? 1f : 0f;
            BusSpeed = 1f;
            if (street != null)
                street.enabled = place == StoryPlace.Bus;
            SetTv(place == StoryPlace.Home ? 0 : -1);
            ApplyMood(place);
        }

        void ApplyMood(StoryPlace place)
        {
            var m = Moods[place];
            sun.color = m.sun;
            sun.intensity = m.sunIntensity;
            sun.transform.rotation = Quaternion.LookRotation(m.sunDirection.normalized, Vector3.up);
            look.Set(m.fillDirection, m.fill, m.fillIntensity, m.contact);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = m.sky;
            RenderSettings.ambientEquatorColor = m.side;
            RenderSettings.ambientGroundColor = m.ground;
            if (view != null)
            {
                view.Background = m.background;
                view.Rumble = place == StoryPlace.Bus ? 1f : 0f;
            }
        }

        /// <summary>The chair Mom was on, standing or on its side.</summary>
        public void SetChairFallen(bool fallen)
        {
            Find("DAY_Chair_South")?.gameObject.SetActive(!fallen);
            Find("NIGHT_Chair_Fallen")?.gameObject.SetActive(fallen);
        }

        /// <summary>What the TV shows: 0 the newsreader, 1 the warning, -1 switched off.</summary>
        public void SetTv(int frame)
        {
            tvOn = frame >= 0;
            tvFrame = Mathf.Max(0, frame);
            if (tv == null)
                return;
            tv.GetPropertyBlock(block);
            block.SetVector(BaseMapSt, new Vector4(0.5f, 1f, tvFrame * 0.5f, 0f));
            block.SetColor(BaseColor, tvOn ? Color.white : new Color(0.06f, 0.07f, 0.09f));
            block.SetColor(EmissionColor, tvOn ? new Color(TvGlow, TvGlow, TvGlow) : Color.black);
            tv.SetPropertyBlock(block);
        }

        /// <summary>Dad's watch: 1 runs, 0 stands still, below zero turns backward (at -60 the minutes fly).</summary>
        public void SetWatch(float speed) => watchSpeed = speed;

        void Update() => Tick(Time.deltaTime);

        public void Tick(float dt)
        {
            if (!ready)
                return;
            if (bottles != null && plant.activeInHierarchy)
            {
                // The line stops and starts with some weight.
                line = Mathf.SmoothDamp(line, LineRunning ? 1f : 0f, ref lineSpeed, 0.5f, 10f, Mathf.Max(0.0001f, dt));
                travelled += dt * 0.22f * line;
                // The bottles stand 0.3 m apart, so the line starts over unseen.
                bottles.position = bottles.parent.TransformPoint(bottlesHome) + Vector3.right * Mathf.Repeat(travelled, 0.3f);
            }
            if (bus.activeInHierarchy)
                TickBus(dt);
            if (tv != null && tvOn && home.activeInHierarchy)
            {
                // An old set: the picture flickers a little.
                tvTime += dt;
                float glow = TvGlow + 0.08f * (Mathf.PerlinNoise(tvTime * 9f, 0.5f) - 0.5f);
                tv.GetPropertyBlock(block);
                block.SetColor(EmissionColor, new Color(glow, glow, glow));
                tv.SetPropertyBlock(block);
            }
            if (secondHand != null && home.activeInHierarchy)
                TickWatch(dt);
            if (momDown != null && momDown.activeSelf)
            {
                // She breathes, faintly.
                breath += dt;
                momDown.transform.localScale = new Vector3(1f, 1f + 0.012f * Mathf.Max(0f, Mathf.Sin(breath * 1.5f)), 1f);
            }
        }

        float busTravel;
        float busTime;
        float busLean;
        float busNow = 1f;

        void TickBus(float dt)
        {
            float before = busNow;
            busNow = Mathf.MoveTowards(busNow, BusSpeed, dt * 0.5f);
            busTravel += dt * busNow;
            // The passengers rock with the road, and lean when the bus slows down.
            busTime += dt;
            busLean = Mathf.Lerp(busLean, dt > 0f ? Mathf.Clamp((before - busNow) / dt, -0.5f, 0.5f) * 6f : 0f, 1f - Mathf.Exp(-4f * dt));
            for (int i = 0; i < passengers.Count; i++)
            {
                float roll = (Mathf.PerlinNoise(busTime * 0.8f, 5.1f + i * 3f) - 0.5f) * 3.2f * busNow;
                float nod = (Mathf.PerlinNoise(busTime * 1.1f, 1.7f + i * 3f) - 0.5f) * 1.8f * busNow;
                passengers[i].t.rotation = Quaternion.AngleAxis(roll, Vector3.right) * Quaternion.AngleAxis(-busLean - nod, Vector3.forward) * passengers[i].rotation;
            }
            for (int i = 0; i < city.Length; i++)
            {
                // The two sides face each other, so one scrolls the other way.
                float dir = i == 0 ? 1f : -1f;
                city[i].GetPropertyBlock(block);
                block.SetVector(BaseMapSt, new Vector4(1.25f, 1f, Mathf.Repeat(dir * busTravel * 0.16f, 1f), 0f));
                city[i].SetPropertyBlock(block);
            }
            if (street != null)
            {
                // A street light comes past every four seconds, from the front to the back.
                float t = Mathf.Repeat(busTravel / 4f, 1f);
                float side = Mathf.Repeat(busTravel / 8f, 1f) < 0.5f ? 1f : -1f;
                street.transform.position = new Vector3(Mathf.Lerp(8f, -4f, t), 1.9f, side * 1.9f);
                street.intensity = 3.2f * Mathf.Sin(t * Mathf.PI);
            }
        }

        void TickWatch(float dt)
        {
            float before = watchSeconds;
            watchSeconds += dt * watchSpeed;
            // It ticks: a step each second, unless it runs wild.
            float shown = Mathf.Abs(watchSpeed) > 3f ? watchSeconds - before : Mathf.Floor(watchSeconds) - Mathf.Floor(before);
            if (Mathf.Approximately(shown, 0f))
                return;
            secondHand.Rotate(Vector3.up, shown * 6f, Space.World);
            if (Mathf.Abs(watchSpeed) > 3f)
            {
                minuteHand?.RotateAround(secondHand.position, Vector3.up, shown * 1.5f);
                hourHand?.RotateAround(secondHand.position, Vector3.up, shown * 0.125f);
            }
        }
    }
}
