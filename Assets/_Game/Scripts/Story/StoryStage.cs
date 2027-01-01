using System.Collections.Generic;
using DontCallMe.Rendering;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>Where a beat of the chapter happens, and when: the same kitchen and plant look different later in the day.</summary>
    public enum StoryPlace { Home, Plant, Break, PlantLate, Bus, Night, BusMorning, Motel, MotelDusk, MotelNight, Hospital, Car, Station, BusDusk, Street, StreetNight, Floor, FloorEmpty, BreakNight, CarNight, Centre, Pasta, FloorYear, BreakDark }

    /// <summary>
    /// The Story scene's stage. It holds the sets (the family's kitchen, the juice plant, its break
    /// room, the bus; since chapter 2 the motel and the hospital, since chapter 3 a car and a station, since chapter 4 a lane and an office, since chapter 5 a counselling room and a table in a restaurant) on the same spot, shows one at a time with that hour's
    /// things (objects named DAY_, LATE_ and NIGHT_) and light, and runs what moves in them: the bottles on
    /// the line, the city past the bus windows, the TV, Dad's watch. What only the motel and the hospital have is in
    /// StoryStage.Motel.cs, the car and the station in StoryStage.Station.cs, the lane and the office in StoryStage.Floor.cs, the last rooms in StoryStage.Night.cs. Places are found by the MARK_ empties the models carry
    /// (Tools/ArtGen/blender/story_sets.py).
    /// </summary>
    public partial class StoryStage : MonoBehaviour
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
            // The same bus with the winter's low sun in its windows.
            [StoryPlace.BusMorning] = new Mood
            {
                sunDirection = new Vector3(0.45f, -0.42f, -0.75f), sun = new Color(1f, 0.87f, 0.68f), sunIntensity = 1.2f,
                fillDirection = new Vector3(0.3f, -0.6f, 0.7f), fill = new Color(0.82f, 0.9f, 1f), fillIntensity = 0.34f,
                sky = new Color(0.6f, 0.67f, 0.78f), side = new Color(0.56f, 0.6f, 0.69f), ground = new Color(0.47f, 0.46f, 0.49f),
                background = new Color(0.78f, 0.84f, 0.9f),
            },
            // Room 304 with its curtains open, on a grey afternoon; the corridor has only its lamps.
            [StoryPlace.Motel] = new Mood
            {
                sunDirection = new Vector3(0.3f, -0.5f, -0.8f), sun = new Color(1f, 0.92f, 0.8f), sunIntensity = 1.0f,
                fillDirection = new Vector3(0.25f, -0.6f, -0.75f), fill = new Color(0.86f, 0.92f, 1f), fillIntensity = 0.26f,
                sky = new Color(0.5f, 0.5f, 0.56f), side = new Color(0.5f, 0.46f, 0.48f), ground = new Color(0.46f, 0.38f, 0.36f), contact = 0.36f,
                background = new Color(0.7f, 0.76f, 0.84f),
            },
            // The curtains are shut and the sun behind them goes down.
            [StoryPlace.MotelDusk] = new Mood
            {
                sunDirection = new Vector3(0.35f, -0.34f, -0.85f), sun = new Color(1f, 0.56f, 0.3f), sunIntensity = 1.1f,
                fillDirection = new Vector3(0.3f, -0.4f, -0.85f), fill = new Color(1f, 0.62f, 0.4f), fillIntensity = 0.24f,
                sky = new Color(0.38f, 0.33f, 0.4f), side = new Color(0.41f, 0.33f, 0.36f), ground = new Color(0.38f, 0.29f, 0.29f), contact = 0.36f,
                background = new Color(0.86f, 0.54f, 0.38f),
            },
            // A bedside lamp, and the sign of the motel through the curtains.
            [StoryPlace.MotelNight] = new Mood
            {
                sunDirection = new Vector3(0.2f, -0.5f, -0.85f), sun = new Color(0.62f, 0.5f, 0.86f), sunIntensity = 0.26f,
                fillDirection = new Vector3(-0.2f, -0.7f, 0.6f), fill = new Color(1f, 0.8f, 0.62f), fillIntensity = 0.1f,
                sky = new Color(0.27f, 0.25f, 0.35f), side = new Color(0.29f, 0.25f, 0.32f), ground = new Color(0.27f, 0.21f, 0.25f), contact = 0.36f,
                background = new Color(0.05f, 0.05f, 0.1f),
            },
            // The ward after hours: every other tube is off, and it snows outside.
            [StoryPlace.Hospital] = new Mood
            {
                sunDirection = new Vector3(0.12f, -1f, 0.22f), sun = new Color(0.86f, 0.95f, 1f), sunIntensity = 0.5f,
                fillDirection = new Vector3(-0.3f, -0.5f, 0.8f), fill = new Color(0.82f, 0.94f, 1f), fillIntensity = 0.24f,
                sky = new Color(0.4f, 0.46f, 0.54f), side = new Color(0.38f, 0.45f, 0.51f), ground = new Color(0.31f, 0.36f, 0.41f), contact = 0.36f,
                background = new Color(0.05f, 0.07f, 0.13f),
            },
            // Ten to three in December: the sun stands low ahead of them, on the right.
            [StoryPlace.Car] = new Mood
            {
                sunDirection = new Vector3(-0.62f, -0.5f, 0.6f), sun = new Color(1f, 0.86f, 0.64f), sunIntensity = 1.2f,
                fillDirection = new Vector3(-0.7f, -0.5f, -0.3f), fill = new Color(0.84f, 0.91f, 1f), fillIntensity = 0.36f,
                sky = new Color(0.56f, 0.61f, 0.7f), side = new Color(0.53f, 0.55f, 0.62f), ground = new Color(0.44f, 0.41f, 0.42f), contact = 0.3f,
                background = new Color(0.8f, 0.84f, 0.88f),
            },
            // The last hour of sun comes in at the glass front, all the way to the gates.
            [StoryPlace.Station] = new Mood
            {
                sunDirection = new Vector3(0.88f, -0.34f, 0.3f), sun = new Color(1f, 0.74f, 0.46f), sunIntensity = 1.3f,
                fillDirection = new Vector3(0.35f, -0.85f, 0.4f), fill = new Color(0.95f, 0.97f, 1f), fillIntensity = 0.36f,
                sky = new Color(0.58f, 0.58f, 0.64f), side = new Color(0.55f, 0.53f, 0.57f), ground = new Color(0.47f, 0.42f, 0.41f), contact = 0.42f,
                background = new Color(0.86f, 0.74f, 0.6f),
            },
            // The same bus again, when the sun has just gone.
            [StoryPlace.BusDusk] = new Mood
            {
                sunDirection = new Vector3(0.45f, -0.42f, -0.75f), sun = new Color(1f, 0.66f, 0.5f), sunIntensity = 0.55f,
                fillDirection = new Vector3(0.15f, -1f, 0.1f), fill = new Color(0.95f, 0.97f, 1f), fillIntensity = 0.5f,
                sky = new Color(0.46f, 0.46f, 0.6f), side = new Color(0.44f, 0.41f, 0.54f), ground = new Color(0.34f, 0.32f, 0.42f),
                background = new Color(0.45f, 0.36f, 0.5f),
            },
            // Twenty to six: the sun is gone, the sky still blue, and the restaurant has put its lights on.
            [StoryPlace.Street] = new Mood
            {
                sunDirection = new Vector3(-0.4f, -0.8f, 0.45f), sun = new Color(0.72f, 0.8f, 1f), sunIntensity = 0.55f,
                fillDirection = new Vector3(0.15f, -0.35f, 0.92f), fill = new Color(1f, 0.78f, 0.52f), fillIntensity = 0.26f,
                sky = new Color(0.46f, 0.52f, 0.72f), side = new Color(0.42f, 0.44f, 0.58f), ground = new Color(0.32f, 0.31f, 0.4f), contact = 0.42f,
                background = new Color(0.369f, 0.455f, 0.643f),
            },
            // Two street lamps, a string of bulbs, and the tail lights of a van.
            [StoryPlace.StreetNight] = new Mood
            {
                sunDirection = new Vector3(-0.3f, -0.9f, 0.3f), sun = new Color(0.56f, 0.66f, 0.96f), sunIntensity = 0.3f,
                fillDirection = new Vector3(0.3f, -0.8f, -0.5f), fill = new Color(1f, 0.82f, 0.6f), fillIntensity = 0.14f,
                sky = new Color(0.27f, 0.32f, 0.52f), side = new Color(0.25f, 0.28f, 0.45f), ground = new Color(0.2f, 0.2f, 0.32f), contact = 0.42f,
                background = new Color(0.07f, 0.094f, 0.19f),
            },
            // Tubes that are never switched off behind windows that are never opened.
            [StoryPlace.Floor] = new Mood
            {
                sunDirection = new Vector3(0.18f, -0.95f, 0.26f), sun = new Color(0.97f, 1f, 0.94f), sunIntensity = 0.85f,
                fillDirection = new Vector3(-0.35f, -0.45f, 0.82f), fill = new Color(0.94f, 0.98f, 0.9f), fillIntensity = 0.34f,
                sky = new Color(0.56f, 0.58f, 0.58f), side = new Color(0.53f, 0.54f, 0.53f), ground = new Color(0.44f, 0.42f, 0.4f), contact = 0.32f,
                background = new Color(0.1f, 0.12f, 0.18f),
            },
            // One tube left on, and the night in a window without its newspaper.
            [StoryPlace.FloorEmpty] = new Mood
            {
                sunDirection = new Vector3(0.3f, -0.9f, 0.3f), sun = new Color(0.84f, 0.93f, 1f), sunIntensity = 0.5f,
                fillDirection = new Vector3(0.8f, -0.35f, 0.2f), fill = new Color(0.6f, 0.7f, 1f), fillIntensity = 0.16f,
                sky = new Color(0.37f, 0.42f, 0.5f), side = new Color(0.35f, 0.39f, 0.47f), ground = new Color(0.28f, 0.29f, 0.34f), contact = 0.36f,
                background = new Color(0.05f, 0.07f, 0.13f),
            },
            // One tube over the table and the yard's lamp in the window: everybody else has gone home.
            [StoryPlace.BreakNight] = new Mood
            {
                sunDirection = new Vector3(0.12f, -0.95f, -0.3f), sun = new Color(0.94f, 0.97f, 1f), sunIntensity = 0.5f,
                fillDirection = new Vector3(0.2f, -0.7f, -0.68f), fill = new Color(0.64f, 0.74f, 1f), fillIntensity = 0.2f,
                sky = new Color(0.38f, 0.41f, 0.52f), side = new Color(0.36f, 0.38f, 0.48f), ground = new Color(0.31f, 0.29f, 0.36f), contact = 0.28f,
                background = new Color(0.06f, 0.08f, 0.15f),
            },
            // The same with the tube off: the yard's lamp comes in through the snow, and that is all.
            [StoryPlace.BreakDark] = new Mood
            {
                sunDirection = new Vector3(0.52f, -0.5f, -0.66f), sun = new Color(0.56f, 0.66f, 0.98f), sunIntensity = 0.5f,
                fillDirection = new Vector3(0.2f, -0.7f, -0.68f), fill = new Color(0.9f, 0.74f, 0.5f), fillIntensity = 0.08f,
                sky = new Color(0.2f, 0.24f, 0.4f), side = new Color(0.19f, 0.22f, 0.36f), ground = new Color(0.16f, 0.16f, 0.26f), contact = 0.28f,
                background = new Color(0.04f, 0.05f, 0.1f),
            },
            // The dashboard, the street lamps that go past, and the snow.
            [StoryPlace.CarNight] = new Mood
            {
                sunDirection = new Vector3(-0.5f, -0.75f, 0.35f), sun = new Color(0.72f, 0.78f, 1f), sunIntensity = 0.34f,
                fillDirection = new Vector3(-0.7f, -0.5f, -0.3f), fill = new Color(1f, 0.8f, 0.56f), fillIntensity = 0.18f,
                sky = new Color(0.27f, 0.31f, 0.45f), side = new Color(0.26f, 0.28f, 0.42f), ground = new Color(0.22f, 0.21f, 0.32f), contact = 0.3f,
                background = new Color(0.05f, 0.06f, 0.12f),
            },
            // Lamplight, a rug and two soft chairs.
            [StoryPlace.Centre] = new Mood
            {
                sunDirection = new Vector3(0.25f, -0.9f, 0.35f), sun = new Color(1f, 0.84f, 0.62f), sunIntensity = 0.55f,
                fillDirection = new Vector3(-0.3f, -0.6f, 0.7f), fill = new Color(1f, 0.86f, 0.68f), fillIntensity = 0.2f,
                sky = new Color(0.44f, 0.39f, 0.42f), side = new Color(0.43f, 0.37f, 0.38f), ground = new Color(0.36f, 0.29f, 0.29f), contact = 0.34f,
                background = new Color(0.05f, 0.06f, 0.11f),
            },
            // Lamps over every table, a candle, and the lane in the window.
            [StoryPlace.Pasta] = new Mood
            {
                sunDirection = new Vector3(-0.2f, -0.92f, 0.3f), sun = new Color(1f, 0.82f, 0.58f), sunIntensity = 0.62f,
                fillDirection = new Vector3(0.5f, -0.5f, 0.6f), fill = new Color(1f, 0.82f, 0.6f), fillIntensity = 0.24f,
                sky = new Color(0.46f, 0.39f, 0.4f), side = new Color(0.45f, 0.37f, 0.36f), ground = new Color(0.37f, 0.28f, 0.27f), contact = 0.34f,
                background = new Color(0.06f, 0.07f, 0.13f),
            },
            // Eleven in the morning, and somebody has opened the windows.
            [StoryPlace.FloorYear] = new Mood
            {
                sunDirection = new Vector3(0.62f, -0.72f, 0.3f), sun = new Color(1f, 0.93f, 0.8f), sunIntensity = 1.15f,
                fillDirection = new Vector3(0.3f, -0.6f, 0.75f), fill = new Color(0.9f, 0.95f, 1f), fillIntensity = 0.4f,
                sky = new Color(0.68f, 0.69f, 0.72f), side = new Color(0.66f, 0.65f, 0.65f), ground = new Color(0.58f, 0.53f, 0.49f), contact = 0.3f,
                background = new Color(0.66f, 0.8f, 0.92f),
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
        [SerializeField] GameObject motel;
        [SerializeField] GameObject hospital;
        [SerializeField] Light sun;
        [SerializeField] DCMLook look;
        [SerializeField] StoryCamera view;
        [Tooltip("The street lights that sweep through the bus.")]
        [SerializeField] Light street;
        [SerializeField] StoryActor[] actors;
        [Tooltip("Mom, lying on the kitchen floor.")]
        [SerializeField] GameObject momDown;
        [Tooltip("Doyun's own arm with Dad's watch on it, held up to his eyes.")]
        [SerializeField] GameObject wrist;
        [Tooltip("What the bus drives past in the morning.")]
        [SerializeField] Material cityMorning;
        [SerializeField] Material cityDusk;
        [Tooltip("What it drives towards in the morning.")]
        [SerializeField] Material roadMorning;
        [SerializeField] Material roadDusk;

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
        Material cityNight, roadNight;
        Renderer road;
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
        // The front door, and the lights of the night that wait for their moment.
        Transform door;
        Quaternion doorShut;
        // The door of the brothers' room: modelled open, it runs along the wall.
        Transform slide;
        Vector3 slideOpen;
        float slideTime = -1f;
        Light landing, entry, siren;
        float doorTime = -1f;
        bool entryOn;
        float entryLevel, sirenLevel, sirenTime;

        /// <summary>How wide the front door flies open, in degrees, and when it hits the wall of the landing (Sfx.DoorBurst has the blow there).</summary>
        const float DoorAngle = 112f, DoorBlow = 0.40f;
        /// <summary>How far the brothers' sliding door runs, and when it knocks against its post (Sfx.SlideDoor has the knock there).</summary>
        const float SlideWay = 0.82f, SlideSeconds = 1.23f;
        const float SirenBeat = 1.1f;
        /// <summary>The night's extra lights at their brightest: the landing's, the entry's, the ambulance's.</summary>
        const float LandingFull = 1.7f, EntryFull = 1.6f, SirenFull = 1.9f;

        /// <summary>The bottles run, or the line stands still.</summary>
        public bool LineRunning { get; set; } = true;

        /// <summary>The ambulance's light in the kitchen window: how much of it there is, 0 to 1.</summary>
        public float Ambulance { get; set; }

        /// <summary>Nothing moves any more: the ambulance's light stays as it is.</summary>
        public bool Frozen { get; set; }

        /// <summary>The watch's second hand has gone on by a second.</summary>
        public event System.Action Ticked;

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
            foreach (var set in new[] { home, plant, breakRoom, bus, motel, hospital, car, station, floor, lane, centre, pasta })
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
            if (city.Length > 0)
                cityNight = city[0].sharedMaterial;
            road = Find("Bus_Road")?.GetComponent<Renderer>();
            roadNight = road != null ? road.sharedMaterial : null;
            tv = Find("TV_Screen")?.GetComponent<Renderer>();
            foreach (string key in new[] { "a", "b", "c" })
                if (Find("Passenger_" + key) != null)
                    passengers.Add((Find("Passenger_" + key), Find("Passenger_" + key).rotation));
            secondHand = Find("Watch_Second");
            minuteHand = Find("Watch_Minute");
            hourHand = Find("Watch_Hour");
            door = Find("DOOR_Front");
            if (door != null)
                doorShut = door.rotation;
            slide = Find("DOOR_Slide");
            // The scene is saved as it stands at 06:40, with this door shut.
            if (slide != null)
                slideOpen = Mark("slide_open");
            landing = Find("NIGHT_LandingLight")?.GetComponent<Light>();
            entry = Find("NIGHT_EntryLight")?.GetComponent<Light>();
            siren = Find("NIGHT_SirenLight")?.GetComponent<Light>();
            PrepareMotel();
            PrepareStation();
            PrepareFloor();
            PrepareNight();
        }

        /// <summary>The kitchen at the end: Mom on the floor and Arin kneeling behind her, both in the picture
        /// above the text box.</summary>
        public Vector3 BedsideView => Vector3.Lerp(MomDown.transform.position, Actor("arin").Face, 0.54f);

        /// <summary>Mom's face, as she lies there.</summary>
        public Vector3 MomFace
        {
            get
            {
                foreach (var t in MomDown.GetComponentsInChildren<Transform>(true))
                    if (t.name == "Head")
                        return t.position;
                return FallView;
            }
        }

        /// <summary>Where Mom fell, and which way she lies.</summary>
        public void LayMom(Vector3 at, float turned) => momDown.transform.SetPositionAndRotation(at, Quaternion.Euler(0f, turned, 0f));

        /// <summary>The front door from the floor beside Mom: whoever stands in it, from the head to the feet.</summary>
        public Vector3 DoorView => new Vector3(Mark("arin_door").x, 1.02f, Mark("arin_door").z);

        /// <summary>Out on the landing, on the side of the door's handle: the wall hides whoever stands there until they come in.</summary>
        public Vector3 Landing => Mark("arin_door") + new Vector3(1.10f, 0f, 0.92f);

        /// <summary>Right outside the open door.</summary>
        public Vector3 Doorstep => Mark("arin_door") + new Vector3(0.95f, 0f, 0f);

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
            breakRoom.SetActive(IsBreak(place));
            bool ride = place is StoryPlace.Bus or StoryPlace.BusMorning or StoryPlace.BusDusk;
            bus.SetActive(ride);
            foreach (var side in city)
                side.sharedMaterial = place == StoryPlace.BusMorning && cityMorning != null ? cityMorning : place == StoryPlace.BusDusk && cityDusk != null ? cityDusk : cityNight;
            if (road != null)
                road.sharedMaterial = place == StoryPlace.BusMorning && roadMorning != null ? roadMorning : place == StoryPlace.BusDusk && roadDusk != null ? roadDusk : roadNight;
            if (motel != null)
                motel.SetActive(InMotel);
            if (hospital != null)
                hospital.SetActive(place == StoryPlace.Hospital);
            if (car != null)
                car.SetActive(IsCar(place));
            if (station != null)
                station.SetActive(place == StoryPlace.Station);
            if (floor != null)
                floor.SetActive(OnTheFloor);
            if (lane != null)
                lane.SetActive(place is StoryPlace.Street or StoryPlace.StreetNight);
            if (centre != null)
                centre.SetActive(place == StoryPlace.Centre);
            if (pasta != null)
                pasta.SetActive(place == StoryPlace.Pasta);
            string hour = place switch
            {
                StoryPlace.PlantLate or StoryPlace.MotelDusk or StoryPlace.FloorYear => "LATE_",
                StoryPlace.Night or StoryPlace.MotelNight or StoryPlace.Hospital or StoryPlace.StreetNight or StoryPlace.FloorEmpty or StoryPlace.BreakNight or StoryPlace.BreakDark or StoryPlace.CarNight => "NIGHT_",
                _ => "DAY_",
            };
            foreach (var (t, h) in timed)
                t.gameObject.SetActive(h == hour);
            if (place == StoryPlace.Night)
                SetChairFallen(false);
            ShutDoor();
            // Siwoo is still getting dressed in there at 06:40.
            slideTime = -1f;
            Slide(place == StoryPlace.Home ? 0f : 1f);
            foreach (var a in actors)
                if (a != null)
                    a.Leave(true);
            if (momDown != null)
            {
                momDown.SetActive(false);
                if (place == StoryPlace.Night)
                    LayMom(Mark("mom_down"), 30f);
            }
            ResetMotel();
            ResetStation();
            ResetFloor();
            ResetNight();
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
                view.Rumble = place is StoryPlace.Bus or StoryPlace.BusMorning or StoryPlace.BusDusk ? 1f : IsCar(place) ? 0.45f : 0f;
            }
        }

        /// <summary>The chair Mom was on, standing or on its side.</summary>
        public void SetChairFallen(bool fallen)
        {
            Find("DAY_Chair_South")?.gameObject.SetActive(!fallen);
            Find("NIGHT_Chair_Fallen")?.gameObject.SetActive(fallen);
        }

        /// <summary>The front door is shut and the night's extra lights are out.</summary>
        void ShutDoor()
        {
            doorTime = -1f;
            entryOn = Frozen = false;
            entryLevel = sirenLevel = sirenTime = Ambulance = 0f;
            Door(0f);
            if (entry != null)
                entry.intensity = 0f;
            if (siren != null)
                siren.intensity = 0f;
        }

        /// <summary>Somebody throws the front door open: it hits the wall of the landing and comes back a little.</summary>
        public void OpenDoor(bool instant = false)
        {
            doorSlow = false;
            doorTime = instant ? 10f : 0f;
        }

        /// <summary>The light over the entry, which comes on by itself for whoever steps in, and goes out again.</summary>
        public void SetEntryLight(bool on) => entryOn = on;

        void Door(float open)
        {
            if (door != null)
                door.rotation = Quaternion.AngleAxis(DoorAngle * open, Vector3.up) * doorShut;
            // The light of the landing comes in as far as the door lets it.
            if (landing != null)
                landing.intensity = LandingFull * Mathf.Clamp01(open * 1.6f);
        }

        /// <summary>Siwoo pushes the door of the brothers' room open.</summary>
        public void OpenSlide() => slideTime = 0f;

        void Slide(float open)
        {
            if (slide != null)
                slide.position = slideOpen + Vector3.back * (SlideWay * (1f - open));
        }

        void TickSlide(float dt)
        {
            if (slideTime < 0f)
                return;
            slideTime += dt;
            float t = slideTime / SlideSeconds;
            // Pushed off, it runs by itself, and comes back a hair from the post.
            float after = Mathf.Max(0f, slideTime - SlideSeconds);
            Slide(t < 1f ? Mathf.Lerp(t * t, t, 0.45f) : 1f - 0.018f * Mathf.Abs(Mathf.Sin(after * 13f)) * Mathf.Exp(-after * 9f));
            if (after > 1f)
                slideTime = -1f;
        }

        void TickNight(float dt)
        {
            if (doorTime >= 0f)
            {
                doorTime += dt;
                float t = doorTime / DoorBlow;
                float after = Mathf.Max(0f, doorTime - DoorBlow);
                Door(doorSlow ? DoorAjar * Mathf.SmoothStep(0f, 1f, doorTime / DoorSeconds) : t < 1f ? Mathf.Pow(t, 1.7f) : 1f - 0.09f * Mathf.Abs(Mathf.Sin(after * 5.5f)) * Mathf.Exp(-after * 3.2f));
            }
            if (Frozen)
                return;
            if (entry != null)
            {
                entryLevel = Mathf.MoveTowards(entryLevel, entryOn ? 1f : 0f, dt * (entryOn ? 14f : 2.5f));
                entry.intensity = EntryFull * entryLevel;
            }
            if (siren != null)
            {
                // Round and round, slower than would trouble anybody's eyes.
                sirenLevel = Mathf.MoveTowards(sirenLevel, Ambulance, dt * 0.6f);
                sirenTime += dt;
                float beam = Mathf.Max(0f, Mathf.Sin(sirenTime * Mathf.PI * 2f / SirenBeat));
                siren.intensity = SirenFull * sirenLevel * beam * beam;
            }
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
            // Once it is on his wrist, that one ticks (TickMotel).
            if (secondHand != null && secondHand.gameObject.activeInHierarchy)
                TickWatch(dt);
            if (Place == StoryPlace.Night)
                TickNight(dt);
            TickSlide(dt);
            TickMotel(dt);
            TickStation(dt);
            TickFloor(dt);
            TickNightRooms(dt);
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
            if (Mathf.Abs(watchSpeed) <= 3f)
                Ticked?.Invoke();
            if (Mathf.Abs(watchSpeed) > 3f)
            {
                minuteHand?.RotateAround(secondHand.position, Vector3.up, shown * 1.5f);
                hourHand?.RotateAround(secondHand.position, Vector3.up, shown * 0.125f);
            }
        }
    }
}
