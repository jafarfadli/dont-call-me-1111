using System;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Audio;
using UnityEngine;

namespace DontCallMe.UI
{
    /// <summary>
    /// The game's sound effects. Recorded ones come from <see cref="SfxBank"/> (Resources/SfxBank:
    /// paper, pen, stamp, footsteps, the drawer, keys, the phone's buzz, the room's tone...), with
    /// several takes picked at random and a little pitch variation; anything the bank lacks is
    /// synthesised at start-up (the ringtone, the call tones, the morning's drumroll and reveal).
    /// A clip assigned in the inspector under the same name wins over both. One-shots keep playing
    /// while the game is paused (menu clicks); the loop (the ringtone) and the room's ambience pause
    /// with it. All follow the SFX volume setting.
    /// </summary>
    public class Sfx : MonoBehaviour
    {
        public const string Click = "click";
        public const string Ring = "ring";
        public const string Buzz = "buzz";
        public const string Pop = "pop";
        public const string Type = "type";
        public const string Answer = "answer";
        public const string HangUp = "hangup";
        public const string Heart = "heart";
        public const string Tick = "tick";
        public const string Paper = "paper";
        public const string Success = "success";
        public const string Error = "error";
        public const string Whoosh = "whoosh";
        public const string Stamp = "stamp";
        public const string Pen = "pen";
        public const string Suspense = "suspense";
        public const string Roll = "roll";
        public const string Reveal = "reveal";
        public const string RevealGood = "reveal_good";
        public const string RevealBad = "reveal_bad";
        // Recorded only (no synthesised stand-in): silent until the bank has them.
        public const string Footstep = "footstep";
        public const string DrawerOpen = "drawer_open";
        public const string DrawerClose = "drawer_close";
        public const string Key = "key";
        public const string MouseClick = "mouse_click";
        public const string Chair = "chair";
        public const string Hover = "hover";
        public const string Clue = "clue";
        public const string StampTrue = "stamp_true";
        public const string StampFalse = "stamp_false";
        public const string CallIn = "call_in";
        public const string RoomTone = "room_tone";
        /// <summary>Rain at the bedroom window, instead of the room's tone (Daylight.Rains).</summary>
        public const string Rain = "rain";
        /// <summary>The cat, petted.</summary>
        public const string Purr = "purr";
        // The Story's: its places' beds, and its night (Tools/Audio/night_sounds.py).
        public const string PlantFloor = "plant_floor";
        public const string PlantWall = "plant_wall";
        public const string BusRide = "bus_ride";
        public const string BodyFall = "body_fall";
        public const string ChairFall = "chair_fall";
        public const string StairsRun = "stairs_run";
        public const string DoorCode = "door_code";
        public const string DoorBurst = "door_burst";
        public const string Knees = "knees";
        public const string SlideDoor = "slide_door";
        /// <summary>A second bed: somebody at the stove.</summary>
        public const string Kitchen = "kitchen";
        public const string Dial119 = "dial_119";
        /// <summary>Beds: the wind in the open door, and the ambulance (<see cref="Distant"/>).</summary>
        public const string Wind = "wind";
        public const string Siren = "siren";
        // Chapter 2: the motel, the hospital, and the tune the ring plays while it passes a call on.
        public const string HoldTune = "hold_tune";
        public const string TrainPass = "train_pass";
        public const string DoorChain = "door_chain";
        public const string DoorChainOff = "door_chain_off";
        public const string Knock = "knock";
        public const string RoomDoorOpen = "motel_door_open";
        public const string RoomDoorClose = "motel_door_close";
        public const string Curtain = "curtain";
        public const string Handset = "handset";
        public const string MonitorBeep = "monitor_beep";
        public const string MotelHum = "motel_hum";
        public const string HospitalHum = "hospital_hum";
        // Chapter 3: Ms. Seo's car from the inside, the station's hall, and the door of a coin locker.
        public const string CarRide = "car_ride";
        public const string StationHall = "station_hall";
        public const string LockerDoor = "locker_door";
        /// <summary>The Story's fourth floor: many voices on the telephone, none of them to be understood; and its lane.</summary>
        public const string CallFloor = "call_floor";
        public const string LaneAir = "lane_air";
        public const string DeskBell = "desk_bell";
        public const string Clapping = "clapping";
        public const string VanLeaves = "van_leaves";
        public const string Handcuffs = "handcuffs";
        // Chapters 5 and 6: a tracker on a key ring, a kettle, a car in the yard, and two rooms with lamps in them.
        public const string TagChirp = "tag_chirp";
        public const string Kettle = "kettle";
        public const string CarArrives = "car_arrives";
        public const string LampRoom = "lamp_room";
        public const string Tables = "tables";

        /// <summary>How long the suspense clip (the long drumroll) builds before the reveal lands on its last sample.</summary>
        public const float SuspenseSeconds = 3.2f;
        /// <summary>How long the short drumroll before the verdict runs.</summary>
        public const float RollSeconds = 0.95f;
        /// <summary>When the heartbeats under the long drumroll fall (seconds): closer and closer together.</summary>
        static readonly float[] SuspenseBeats = { 0.1f, 0.9f, 1.58f, 2.14f, 2.58f, 2.9f };

        [Serializable]
        public struct Override
        {
            public string name;
            public AudioClip clip;
        }

        /// <summary>A name's takes, its level and how much each play's pitch may wander.</summary>
        class Sound
        {
            public AudioClip[] clips;
            public float gain = 1f;
            public float jitter;
            public int last = -1;
        }

        [SerializeField] List<Override> overrides = new List<Override>();
        [SerializeField, Range(0f, 1f)] float volume = 0.6f;

        static Sfx instance;
        readonly Dictionary<string, Sound> sounds = new Dictionary<string, Sound>();
        readonly List<AudioSource> voices = new List<AudioSource>();
        AudioSource loop;
        AudioSource ambience;
        AudioSource distant;
        float loopGain = 1f;
        float ambienceGain;
        float ambienceLevel;
        float ambienceSpeed = 1f / AmbienceFade;
        float distantGain;
        float distantLevel;
        float distantSpeed;
        const float AmbienceFade = 1.5f;
        const int Rate = 44100;
        const int Voices = 8;
        System.Random noise = new System.Random(7);
        readonly System.Random pick = new System.Random();

        void Awake()
        {
            instance = this;
            for (int i = 0; i < Voices; i++)
            {
                var v = gameObject.AddComponent<AudioSource>();
                v.playOnAwake = false;
                v.ignoreListenerPause = true;
                voices.Add(v);
            }
            loop = gameObject.AddComponent<AudioSource>();
            loop.playOnAwake = false;
            loop.loop = true;
            ambience = gameObject.AddComponent<AudioSource>();
            ambience.playOnAwake = false;
            ambience.loop = true;
            distant = gameObject.AddComponent<AudioSource>();
            distant.playOnAwake = false;
            distant.loop = true;
            GameSettings.Changed += ApplyLoopVolume;
            Build();
            var bank = SfxBank.Load();
            if (bank != null)
                foreach (var e in bank.entries)
                {
                    var takes = e.clips?.Where(c => c != null).ToArray();
                    if (!string.IsNullOrEmpty(e.name) && takes != null && takes.Length > 0)
                        sounds[e.name] = new Sound { clips = takes, gain = e.gain, jitter = e.pitchJitter };
                }
            foreach (var o in overrides)
                if (o.clip != null && !string.IsNullOrEmpty(o.name))
                    sounds[o.name] = new Sound { clips = new[] { o.clip } };
        }

        void OnDestroy()
        {
            GameSettings.Changed -= ApplyLoopVolume;
            if (instance == this)
                instance = null;
        }

        void Update()
        {
            // The beds fade in and out rather than starting or stopping on a sample.
            bool moved = Fade(ambience, ref ambienceLevel, ambienceGain, ambienceSpeed) | Fade(distant, ref distantLevel, distantGain, distantSpeed);
            if (moved)
                ApplyLoopVolume();
        }

        static bool Fade(AudioSource bed, ref float level, float to, float speed)
        {
            float target = bed.clip != null ? to : 0f;
            if (Mathf.Approximately(level, target))
                return false;
            level = Mathf.MoveTowards(level, target, Time.unscaledDeltaTime * speed);
            if (level <= 0f && bed.isPlaying)
                bed.Stop();
            return true;
        }

        void ApplyLoopVolume()
        {
            loop.volume = loopGain * volume * GameSettings.Sfx;
            ambience.volume = ambienceLevel * volume * GameSettings.Sfx;
            distant.volume = distantLevel * volume * GameSettings.Sfx;
        }

        /// <summary>One take of a sound (a random one when it has several), at its pitch for this play.</summary>
        bool Take(string name, out AudioClip clip, out float gain, out float pitch)
        {
            clip = null;
            gain = 1f;
            pitch = 1f;
            if (!sounds.TryGetValue(name, out var s) || s.clips.Length == 0)
                return false;
            int i = s.clips.Length == 1 ? 0 : pick.Next(s.clips.Length - 1);
            if (s.clips.Length > 1 && i >= s.last)
                i++;
            s.last = i;
            clip = s.clips[i];
            gain = s.gain;
            pitch = 1f + (float)(pick.NextDouble() * 2.0 - 1.0) * s.jitter;
            return true;
        }

        public static void Play(string name, float gain = 1f)
        {
            if (instance == null || !instance.Take(name, out var clip, out float level, out float pitch))
                return;
            // A free voice, or the one that has played longest.
            AudioSource voice = null;
            foreach (var v in instance.voices)
                if (!v.isPlaying)
                {
                    voice = v;
                    break;
                }
            if (voice == null)
                voice = instance.voices.OrderByDescending(v => v.time).First();
            voice.Stop();
            voice.clip = clip;
            voice.pitch = pitch;
            voice.volume = Mathf.Clamp01(gain * level * instance.volume * GameSettings.Sfx);
            voice.Play();
        }

        /// <summary>Cuts a sound off where it is (a long one that something has run ahead of).</summary>
        public static void Stop(string name)
        {
            if (instance == null || !instance.sounds.TryGetValue(name, out var s))
                return;
            foreach (var v in instance.voices)
                if (v.isPlaying && s.clips.Contains(v.clip))
                    v.Stop();
        }

        public static void Loop(string name, float gain = 1f)
        {
            if (instance == null || !instance.Take(name, out var clip, out float level, out _))
                return;
            if (instance.loop.clip == clip && instance.loop.isPlaying)
                return;
            instance.loop.clip = clip;
            instance.loopGain = gain * level;
            instance.ApplyLoopVolume();
            instance.loop.Play();
        }

        public static void StopLoop()
        {
            if (instance != null)
                instance.loop.Stop();
        }

        /// <summary>Whether the loop (the ringtone) is sounding: the music steps back under it.</summary>
        public static bool Ringing => instance != null && instance.loop.isPlaying;

        /// <summary>A quiet bed under the scene (the room's tone), faded in; it pauses with the game.</summary>
        public static void Ambience(string name, float gain = 1f)
        {
            if (instance == null || !instance.Take(name, out var clip, out float level, out _))
                return;
            var a = instance.ambience;
            instance.ambienceGain = gain * level;
            instance.ambienceSpeed = 1f / AmbienceFade;
            if (a.clip == clip && a.isPlaying)
                return;
            a.clip = clip;
            a.time = (float)(instance.pick.NextDouble() * clip.length * 0.9);
            a.Play();
        }

        /// <summary>Fades the ambience out.</summary>
        public static void StopAmbience()
        {
            if (instance == null)
                return;
            instance.ambienceGain = 0f;
            instance.ambienceSpeed = 1f / AmbienceFade;
        }

        /// <summary>
        /// A second bed on top of the ambience, for something far away that comes nearer (the ambulance): it gets to
        /// <paramref name="gain"/> over some seconds, from where it is.
        /// </summary>
        public static void Distant(string name, float gain, float seconds)
        {
            if (instance == null || !instance.Take(name, out var clip, out float level, out _))
                return;
            var d = instance.distant;
            instance.distantGain = gain * level;
            instance.distantSpeed = Mathf.Abs(instance.distantGain - instance.distantLevel) / Mathf.Max(0.05f, seconds);
            if (d.clip == clip && d.isPlaying)
                return;
            d.clip = clip;
            d.time = 0f;
            d.Play();
        }

        /// <summary>Everything falls silent at once: the beds and whatever is still sounding.</summary>
        public static void Hush()
        {
            if (instance == null)
                return;
            // Not on a sample, which would click.
            instance.ambienceGain = instance.distantGain = 0f;
            instance.ambienceSpeed = instance.distantSpeed = 40f;
            foreach (var v in instance.voices)
                v.Stop();
            instance.loop.Stop();
        }

        // ---------------------------------------------------------------- synthesis

        /// <summary>Where Build puts a synthesised sound: a one-take sound at full level.</summary>
        void Synth(string name, AudioClip clip) => sounds[name] = new Sound { clips = new[] { clip } };

        void Build()
        {
            Synth(Click, Make(0.06f, t => Sine(t, 1500) * Env(t, 0.001f, 0.05f) * 0.25f + Noise() * Env(t, 0.001f, 0.012f) * 0.15f));
            Synth(Pop, Make(0.12f, t => Sine(t, 700 + 3000 * t) * Env(t, 0.004f, 0.1f) * 0.45f));
            Synth(Type, Make(0.03f, t => Noise() * Env(t, 0.001f, 0.02f) * 0.18f));
            Synth(Tick, Make(0.05f, t => Sine(t, 1250) * Env(t, 0.001f, 0.04f) * 0.35f));
            Synth(Answer, Make(0.32f, t => (t < 0.14f ? Sine(t, 660) : Sine(t, 990)) * Env(t, 0.005f, 0.3f) * 0.4f));
            Synth(Success, Make(0.42f, t => Sine(t, new[] { 523f, 659f, 784f, 1047f }[Mathf.Min(3, (int)(t / 0.09f))]) * Env(t, 0.004f, 0.4f) * 0.35f));
            Synth(Error, Make(0.34f, t => Square(t, t < 0.15f ? 300 : 220) * Env(t, 0.004f, 0.32f) * 0.18f));
            Synth(Whoosh, Make(0.28f, t => Noise() * Mathf.Sin(Mathf.PI * t / 0.28f) * 0.18f));
            Synth(Paper, Make(0.34f, t => Noise() * Mathf.Pow(Mathf.Sin(Mathf.PI * t / 0.34f), 2) * (0.5f + 0.5f * Mathf.Sin(t * 90f)) * 0.22f));
            Synth(HangUp, Make(0.9f, t => (t % 0.3f < 0.18f ? Sine(t, 480) : 0f) * 0.3f));
            Synth(Heart, Make(0.95f, t => Thump(t) + Thump(t - 0.24f) * 0.8f));
            Synth(Stamp, Make(0.28f, t => Thump(t) * 0.8f + Noise() * Env(t, 0.001f, 0.06f) * 0.4f));
            // A ballpoint drawn round something: scratchy noise swirling a few times.
            Synth(Pen, Make(0.42f, t => Noise() * (0.55f + 0.45f * Mathf.Sin(t * 2f * Mathf.PI * 9f)) * Mathf.Sin(Mathf.PI * t / 0.42f) * 0.16f));
            Synth(Buzz, Make(0.8f, t => t < 0.45f ? Saw(t, 150) * (0.6f + 0.4f * Mathf.Sin(t * 190f)) * 0.16f : 0f));
            BuildReveal();
            // A cheerful retro ringtone: square-ish melody, then a pause.
            float[] notes = { 659f, 784f, 880f, 784f, 659f, 587f, 659f, 0f };
            Synth(Ring, Make(2.2f, t =>
            {
                int i = (int)(t / 0.16f);
                if (i >= notes.Length || notes[i] <= 0f)
                    return 0f;
                float local = t - i * 0.16f;
                float n = notes[i];
                return (Sine(t, n) * 0.7f + Sine(t, n * 3f) * 0.18f + Square(t, n) * 0.08f) * Env(local, 0.005f, 0.15f) * 0.42f
                       + Saw(t, 150) * 0.03f;
            }));
        }

        /// <summary>
        /// The next morning's reveal: a snare drumroll that quickens and swells over a low drone and
        /// a heartbeat and cuts off, the hit when the truth is stamped (a boom, a rimshot and a
        /// cymbal), a short roll before the verdict, and a bright or a sinking phrase for a right or
        /// a wrong call.
        /// </summary>
        void BuildReveal()
        {
            const float len = SuspenseSeconds;
            var longRoll = Snare(len, 14f, 30f, 0.1f, 1f, 1.6f);
            Synth(Suspense, Make(len, t =>
            {
                float rise = t / len;
                // Two low voices a little apart, so the drone throbs; it swells to the end.
                float drone = (Sine(t, 55f) + Sine(t, 58.3f) * 0.8f) * (0.04f + 0.11f * rise * rise);
                float heart = 0f;
                foreach (float b in SuspenseBeats)
                    heart += Beat(t - b) + Beat(t - b - 0.17f) * 0.7f;
                // A clean cut just before the hit.
                float cut = Mathf.Clamp01((len - t) / 0.03f);
                return (longRoll(t) * 0.75f + drone + heart * 0.26f) * cut;
            }));
            var shortRoll = Snare(RollSeconds, 22f, 32f, 0.3f, 1f, 1.3f);
            Synth(Roll, Make(RollSeconds, t => shortRoll(t) * 0.6f * Mathf.Clamp01((RollSeconds - t) / 0.03f)));
            var rim = HighNoise(0.16f);
            var cymbal = HighNoise(0.55f);
            Synth(Reveal, Make(1.8f, t =>
                Mathf.Sin(2f * Mathf.PI * (38f + 64f * Mathf.Exp(-t * 18f)) * t) * Mathf.Exp(-t * 3.4f) * 0.5f
                + rim() * Env(t, 0.001f, 0.12f) * 0.34f
                + cymbal() * Mathf.Exp(-t * 3f) * 0.15f
                + (Sine(t, 110f) + Sine(t, 164.8f) * 0.6f) * Mathf.Exp(-t * 2.4f) * 0.06f));
            float[] bright = { 523.25f, 659.25f, 783.99f, 1046.5f };
            Synth(RevealGood, Make(1.7f, t =>
            {
                float sum = 0f;
                for (int i = 0; i < bright.Length; i++)
                {
                    float u = t - i * 0.08f;
                    if (u >= 0f)
                        sum += (Sine(u, bright[i]) + Sine(u, bright[i] * 2f) * 0.22f) * Mathf.Exp(-u * 3f) * Mathf.Min(1f, u / 0.004f);
                }
                return sum * 0.19f;
            }));
            Synth(RevealBad, Make(1.9f, t =>
            {
                float u = t - 0.26f;
                float first = Low(t, 174.6f) * Env(t, 0.006f, 0.3f);
                float second = u >= 0f ? Low(u, 123.5f) * Mathf.Exp(-u * 1.9f) * Mathf.Min(1f, u / 0.006f) : 0f;
                return (first * 0.8f + second) * 0.24f + Thump(t) * 0.45f + Thump(u) * 0.55f;
            }));
        }

        /// <summary>
        /// A snare roll, sample by sample: the strokes go from <paramref name="fromRate"/> to
        /// <paramref name="toRate"/> a second, hands alternating, and the level from
        /// <paramref name="fromLevel"/> to <paramref name="toLevel"/>. Call it with rising times.
        /// </summary>
        Func<float, float> Snare(float seconds, float fromRate, float toRate, float fromLevel, float toLevel, float curve)
        {
            var wires = HighNoise(0.16f);
            return t =>
            {
                float rise = Mathf.Clamp01(t / seconds);
                float rate = Mathf.Lerp(fromRate, toRate, rise);
                // How many strokes so far (the rate's integral), and the time since the last one.
                float strokes = fromRate * t + (toRate - fromRate) * t * t / (2f * seconds);
                float since = (strokes - Mathf.Floor(strokes)) / rate;
                float hand = ((int)strokes & 1) == 0 ? 1f : 0.8f;
                float head = Mathf.Sin(2f * Mathf.PI * 185f * since) * Mathf.Exp(-since * 65f);
                float stroke = (wires() * 0.5f + head * 0.6f) * Mathf.Exp(-since * 50f) * hand;
                return stroke * Mathf.Lerp(fromLevel, toLevel, Mathf.Pow(rise, curve));
            };
        }

        /// <summary>Noise with the lows taken out (snare wires, a cymbal): the higher <paramref name="amount"/>, the thinner.</summary>
        Func<float> HighNoise(float amount)
        {
            float low = 0f;
            return () =>
            {
                float n = Noise();
                low += (n - low) * amount;
                return n - low;
            };
        }

        /// <summary>One half of a heartbeat: the low thump with a little body above it, so small speakers carry it.</summary>
        static float Beat(float t)
        {
            if (t < 0f)
                return 0f;
            return Thump(t) + Mathf.Sin(2f * Mathf.PI * (104f + 70f * Mathf.Exp(-t * 30f)) * t) * Mathf.Exp(-t * 20f) * 0.32f;
        }

        /// <summary>A dull low voice with a second one slightly off, for the sinking phrase.</summary>
        static float Low(float t, float hz) => Sine(t, hz) + Sine(t, hz * 1.008f) * 0.55f + Sine(t, hz * 3f) * 0.2f + Sine(t, hz * 5f) * 0.07f;

        AudioClip Make(float seconds, Func<float, float> f)
        {
            int n = Mathf.CeilToInt(seconds * Rate);
            var data = new float[n];
            for (int i = 0; i < n; i++)
                data[i] = Mathf.Clamp(f(i / (float)Rate), -1f, 1f);
            var clip = AudioClip.Create("sfx", n, 1, Rate, false);
            clip.SetData(data, 0);
            return clip;
        }

        static float Sine(float t, float hz) => Mathf.Sin(2f * Mathf.PI * hz * t);
        static float Square(float t, float hz) => Mathf.Sign(Mathf.Sin(2f * Mathf.PI * hz * t));
        static float Saw(float t, float hz) => 2f * (t * hz - Mathf.Floor(t * hz + 0.5f));
        float Noise() => (float)(noise.NextDouble() * 2.0 - 1.0);

        static float Env(float t, float attack, float release)
        {
            if (t < 0f)
                return 0f;
            if (t < attack)
                return t / attack;
            return Mathf.Clamp01(1f - (t - attack) / Mathf.Max(release, 1e-4f));
        }

        static float Thump(float t)
        {
            if (t < 0f)
                return 0f;
            return Mathf.Sin(2f * Mathf.PI * (52f + 40f * Mathf.Exp(-t * 30f)) * t) * Mathf.Exp(-t * 16f) * 0.9f;
        }
    }
}
