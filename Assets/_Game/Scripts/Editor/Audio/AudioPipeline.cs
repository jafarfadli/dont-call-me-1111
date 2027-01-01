using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.UI;
using UnityEditor;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace DontCallMe.Editor.Audio
{
    /// <summary>
    /// Voices and music. Voice lines come from the content (every caller line, answer, pressure line
    /// and official line that has a voice), go through Tools/Audio/tts.py (ElevenLabs and a phone-line
    /// filter), stay as recordings in Tools/Audio/Voices and reach the game as packs in StreamingAssets
    /// with a <see cref="VoiceBank"/> (<see cref="VoicePacker"/>). Music loops come from Tools/Audio/music_loops.py.
    /// </summary>
    public static class AudioPipeline
    {
        const string LinesJson = "Tools/Audio/voice_lines.json";
        const string ManifestPath = "Tools/Audio/Voices/manifest.json";
        const string MusicDir = "Assets/_Game/Audio/Music";
        const string SfxDir = "Assets/_Game/Audio/Sfx";
        const string SfxBankPath = "Assets/_Game/Resources/" + SfxBank.ResourceName + ".asset";
        public const string BankPath = "Assets/_Game/Data/VoiceBank.asset";

        [MenuItem("Tools/Don't Call Me/Audio/Run Voice Pipeline")]
        public static void RunVoices()
        {
            ExportLines();
            if (RunPython("Tools/Audio/tts.py"))
                PackVoices();
        }

        [MenuItem("Tools/Don't Call Me/Audio/1. Export Voice Lines")]
        public static void ExportLines()
        {
            WriteLines(LinesJson, AssetDatabase.FindAssets("t:ConversationData")
                                               .Select(guid => AssetDatabase.LoadAssetAtPath<ConversationData>(AssetDatabase.GUIDToAssetPath(guid)))
                                               .SelectMany(call => call.SpokenLines()));
        }

        /// <summary>Spoken lines, each once, as the voice scripts read them: [{"voice", "text"}].</summary>
        public static void WriteLines(string path, IEnumerable<(string voice, string text)> lines)
        {
            var unique = lines.Where(l => !string.IsNullOrEmpty(l.voice) && !string.IsNullOrWhiteSpace(l.text))
                              .Select(l => (l.voice, text: VoiceBank.Normalize(l.text)))
                              .Distinct()
                              .ToList();
            var json = new StringBuilder("[\n");
            for (int i = 0; i < unique.Count; i++)
                json.Append($" {{\"voice\": \"{Escape(unique[i].voice)}\", \"text\": \"{Escape(unique[i].text)}\"}}{(i < unique.Count - 1 ? "," : "")}\n");
            json.Append("]\n");
            File.WriteAllText(Path.Combine(ProjectRoot, path), json.ToString(), new UTF8Encoding(false));
            Debug.Log($"[AudioPipeline] {unique.Count} voice lines written to {path}");
        }

        [MenuItem("Tools/Don't Call Me/Audio/2. Generate Voices (TTS)")]
        public static void GenerateVoices()
        {
            if (RunPython("Tools/Audio/tts.py"))
                PackVoices();
        }

        /// <summary>Packs tts.py's recordings for the game and lists them in the voice bank.</summary>
        [MenuItem("Tools/Don't Call Me/Audio/3. Pack Voices")]
        public static void PackVoices()
        {
            string manifestFile = Path.Combine(ProjectRoot, ManifestPath);
            if (!File.Exists(manifestFile))
            {
                Debug.LogError("[AudioPipeline] No voice manifest. Run Export Voice Lines and Generate Voices first.");
                return;
            }
            var made = JsonUtility.FromJson<ManifestList>("{\"items\":" + File.ReadAllText(manifestFile) + "}");
            VoicePacker.Pack(BankPath, made.items.Select(i => (i.voice, i.text, i.file)));
        }

        /// <summary>Cuts the music loops from the ElevenLabs Music tracks in Tools/Audio/MusicSource (music_loops.py)
        /// and imports them. Tools/Audio/music.py, the older loops made note by note, is no longer run.</summary>
        [MenuItem("Tools/Don't Call Me/Audio/Generate Music")]
        public static void GenerateMusic()
        {
            if (RunPython("Tools/Audio/music_loops.py"))
                ImportMusic();
        }

        [MenuItem("Tools/Don't Call Me/Audio/Import Music")]
        public static void ImportMusic()
        {
            AssetDatabase.Refresh();
            foreach (string guid in AssetDatabase.FindAssets("t:AudioClip", new[] { MusicDir }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                if (!(AssetImporter.GetAtPath(path) is AudioImporter importer))
                    continue;
                // The default is what the web build gets (the importer takes no override for WebGL). A
                // browser plays a streamed clip through a media element, which cannot loop without a gap
                // or start two layers on the same sample, so there the loops are decoded when they load.
                var s = importer.defaultSampleSettings;
                s.loadType = AudioClipLoadType.DecompressOnLoad;
                s.preloadAudioData = true;
                s.compressionFormat = AudioCompressionFormat.Vorbis;
                s.quality = 0.7f;
                importer.defaultSampleSettings = s;
                // On the desktop the loops stream from disk.
                var desktop = s;
                desktop.loadType = AudioClipLoadType.Streaming;
                importer.SetOverrideSampleSettings(BuildTargetGroup.Standalone, desktop);
                importer.loadInBackground = true;
                importer.SaveAndReimport();
            }
            Debug.Log("[AudioPipeline] Music imported from " + MusicDir);
        }

        // ---------------------------------------------------------------- sound effects

        /// <summary>
        /// Which recorded role (the file name before any "_n" take number, in Assets/_Game/Audio/Sfx) plays
        /// as which of Sfx's names, how loud (only a fallback: the gains Tools/Audio/sfx_levels.py measured,
        /// in the folder's levels.json, win) and how far each play's pitch may wander. A role may feed several names (a key press is also the
        /// transcript's typing).
        /// </summary>
        static readonly (string role, string name, float gain, float jitter)[] SfxRoles =
        {
            ("paper", Sfx.Paper, 0.7f, 0.06f),
            ("pen_circle", Sfx.Pen, 0.8f, 0.05f),
            ("stamp", Sfx.Stamp, 0.9f, 0.04f),
            ("drawer_open", Sfx.DrawerOpen, 0.8f, 0.03f),
            ("drawer_close", Sfx.DrawerClose, 0.8f, 0.03f),
            ("footstep", Sfx.Footstep, 0.45f, 0.08f),
            ("key", Sfx.Key, 0.5f, 0.08f),
            ("key", Sfx.Type, 0.35f, 0.1f),
            ("mouse_click", Sfx.MouseClick, 0.5f, 0.05f),
            ("phone_vibrate", Sfx.Buzz, 0.8f, 0.02f),
            ("phone_handle", Sfx.Whoosh, 0.6f, 0.05f),
            ("chair", Sfx.Chair, 0.6f, 0.04f),
            ("clock_tick", Sfx.Tick, 0.7f, 0.03f),
            ("ui_tap", Sfx.Click, 0.5f, 0.06f),
            ("hover", Sfx.Hover, 0.3f, 0.06f),
            ("room_tone", Sfx.RoomTone, 0.5f, 0f),
            ("rain_window", Sfx.Rain, 0.5f, 0f),
            ("purr", Sfx.Purr, 0.6f, 0.02f),
            ("plant_floor", Sfx.PlantFloor, 0.5f, 0f),
            ("plant_wall", Sfx.PlantWall, 0.5f, 0f),
            ("bus_ride", Sfx.BusRide, 0.5f, 0f),
            ("body_fall", Sfx.BodyFall, 1f, 0f),
            ("chair_fall", Sfx.ChairFall, 1f, 0f),
            ("stairs_run", Sfx.StairsRun, 1f, 0f),
            ("door_code", Sfx.DoorCode, 1f, 0f),
            ("door_burst", Sfx.DoorBurst, 1f, 0f),
            ("knees", Sfx.Knees, 1f, 0.03f),
            ("slide_door", Sfx.SlideDoor, 1f, 0f),
            ("kitchen", Sfx.Kitchen, 1f, 0f),
            ("dial_tones", Sfx.Dial119, 1f, 0f),
            ("siren", Sfx.Siren, 1f, 0f),
            ("wind", Sfx.Wind, 1f, 0f),
            ("hold_tune", Sfx.HoldTune, 1f, 0f),
            ("train_pass", Sfx.TrainPass, 1f, 0.02f),
            ("door_chain", Sfx.DoorChain, 1f, 0.03f),
            ("door_chain_off", Sfx.DoorChainOff, 1f, 0f),
            ("knock", Sfx.Knock, 1f, 0.02f),
            ("motel_door_open", Sfx.RoomDoorOpen, 1f, 0.02f),
            ("motel_door_close", Sfx.RoomDoorClose, 1f, 0.02f),
            ("curtain", Sfx.Curtain, 1f, 0.03f),
            ("handset", Sfx.Handset, 1f, 0.03f),
            ("monitor_beep", Sfx.MonitorBeep, 1f, 0f),
            ("motel_hum", Sfx.MotelHum, 0.5f, 0f),
            ("hospital_hum", Sfx.HospitalHum, 0.5f, 0f),
            ("car_ride", Sfx.CarRide, 0.5f, 0f),
            ("station_hall", Sfx.StationHall, 0.5f, 0f),
            ("locker_door", Sfx.LockerDoor, 1f, 0.02f),
            ("call_floor", Sfx.CallFloor, 0.5f, 0f),
            ("lane_air", Sfx.LaneAir, 0.5f, 0f),
            ("desk_bell", Sfx.DeskBell, 1f, 0f),
            ("clapping", Sfx.Clapping, 1f, 0.03f),
            ("van_leaves", Sfx.VanLeaves, 1f, 0f),
            ("handcuffs", Sfx.Handcuffs, 1f, 0f),
            ("tag_chirp", Sfx.TagChirp, 1f, 0f),
            ("kettle", Sfx.Kettle, 1f, 0f),
            ("car_arrives", Sfx.CarArrives, 1f, 0f),
            ("lamp_room", Sfx.LampRoom, 0.5f, 0f),
            ("tables", Sfx.Tables, 0.5f, 0f),
            // The stingers (Tools/Audio/stingers.py) keep their pitch: they are in the music's key.
            ("clue", Sfx.Clue, 0.7f, 0f),
            ("stamp_true", Sfx.StampTrue, 1f, 0f),
            ("stamp_false", Sfx.StampFalse, 1f, 0f),
            ("call_in", Sfx.CallIn, 1f, 0f),
        };

        /// <summary>Tools/Audio/sfx_levels.py's gains (Assets/_Game/Audio/Sfx/levels.json), measured against the music and voices.</summary>
        [System.Serializable]
        class SfxLevels
        {
            [System.Serializable]
            public class Sound
            {
                public string name;
                public float gain;
            }

            public List<Sound> sounds = new List<Sound>();
        }

        /// <summary>
        /// Builds Resources/SfxBank from the recordings in Assets/_Game/Audio/Sfx (licences beside them in
        /// *.license.json, the list in Assets/_Game/Audio/Sfx/CREDITS.md): short sounds decoded when they load,
        /// the beds (the room's tone, the rain, the Story's places) compressed in memory.
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Audio/Import Sound Effects")]
        public static void ImportSfx()
        {
            AssetDatabase.Refresh();
            var takes = new Dictionary<string, List<AudioClip>>();
            foreach (string guid in AssetDatabase.FindAssets("t:AudioClip", new[] { SfxDir }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                string role = Path.GetFileNameWithoutExtension(path);
                int us = role.LastIndexOf('_');
                if (us > 0 && int.TryParse(role.Substring(us + 1), out _))
                    role = role.Substring(0, us);
                if (AssetImporter.GetAtPath(path) is AudioImporter importer)
                {
                    bool bed = role is "room_tone" or "rain_window" or "plant_floor" or "plant_wall" or "bus_ride" or "siren" or "wind" or "motel_hum" or "hospital_hum" or "kitchen" or "car_ride" or "station_hall" or "call_floor" or "lane_air";
                    var st = importer.defaultSampleSettings;
                    st.loadType = bed ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
                    st.compressionFormat = bed ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM;
                    st.quality = 0.7f;
                    st.preloadAudioData = true;
                    importer.defaultSampleSettings = st;
                    importer.forceToMono = !bed;
                    importer.loadInBackground = false;
                    importer.SaveAndReimport();
                }
                var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(path);
                if (clip == null)
                    continue;
                if (!takes.TryGetValue(role, out var list))
                    takes[role] = list = new List<AudioClip>();
                list.Add(clip);
            }
            // Measured gains win over the table's (run Tools/Audio/sfx_levels.py after adding or changing a recording).
            var measured = new Dictionary<string, float>();
            string levelsPath = Path.Combine(ProjectRoot, SfxDir, "levels.json");
            if (File.Exists(levelsPath))
                foreach (var s in JsonUtility.FromJson<SfxLevels>(File.ReadAllText(levelsPath)).sounds)
                    measured[s.name] = s.gain;
            var bank = ScriptableObject.CreateInstance<SfxBank>();
            foreach (var (role, name, gain, jitter) in SfxRoles)
                if (takes.TryGetValue(role, out var list))
                    bank.entries.Add(new SfxBank.Entry
                    {
                        name = name, clips = list.OrderBy(c => c.name).ToArray(),
                        gain = measured.TryGetValue(name, out float g) ? g : gain, pitchJitter = jitter,
                    });
            var existing = AssetDatabase.LoadAssetAtPath<SfxBank>(SfxBankPath);
            if (existing != null)
            {
                EditorUtility.CopySerialized(bank, existing);
                existing.name = SfxBank.ResourceName;
                EditorUtility.SetDirty(existing);
                Object.DestroyImmediate(bank);
                bank = existing;
            }
            else
                AssetDatabase.CreateAsset(bank, SfxBankPath);
            AssetDatabase.SaveAssets();
            var missing = SfxRoles.Select(r => r.role).Distinct().Where(r => !takes.ContainsKey(r)).ToList();
            Debug.Log($"[AudioPipeline] SfxBank: {bank.entries.Count} sounds from {takes.Values.Sum(l => l.Count)} recordings" +
                      (missing.Count > 0 ? $"; no recording yet for {string.Join(", ", missing)}" : ""));
        }

        public static AudioClip Music(string name) => AssetDatabase.LoadAssetAtPath<AudioClip>($"{MusicDir}/{name}.wav");

        // ---------------------------------------------------------------- helpers

        static string ProjectRoot => Path.GetDirectoryName(Application.dataPath);

        /// <summary>Python 3 with numpy: the EditorPrefs "DCM.Python" path if set, else the usual install places.</summary>
        static string Python()
        {
            string custom = EditorPrefs.GetString("DCM.Python", "");
            var candidates = new[]
            {
                custom, "/Library/Frameworks/Python.framework/Versions/Current/bin/python3", "/usr/local/bin/python3",
                "/opt/homebrew/bin/python3", "/usr/bin/python3",
            };
            return candidates.FirstOrDefault(c => !string.IsNullOrEmpty(c) && File.Exists(c)) ?? "python3";
        }

        internal static bool RunPython(string script)
        {
            var info = new ProcessStartInfo(Python(), script)
            {
                WorkingDirectory = ProjectRoot,
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
            };
            info.EnvironmentVariables["PATH"] = "/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin";
            try
            {
                using (var p = Process.Start(info))
                {
                    string output = p.StandardOutput.ReadToEnd();
                    string error = p.StandardError.ReadToEnd();
                    p.WaitForExit();
                    if (p.ExitCode != 0)
                    {
                        Debug.LogError($"[AudioPipeline] {script} failed ({p.ExitCode}):\n{error}\n{output}");
                        return false;
                    }
                    Debug.Log($"[AudioPipeline] {script}: {output.Trim()}");
                    return true;
                }
            }
            catch (System.Exception e)
            {
                Debug.LogError($"[AudioPipeline] Could not run {script} with {info.FileName}: {e.Message}. Set EditorPrefs \"DCM.Python\" to a Python 3 with numpy.");
                return false;
            }
        }

        static string Escape(string s) => s.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", " ");

        [System.Serializable]
        class ManifestItem
        {
            public string voice;
            public string text;
            public string file;
        }

        [System.Serializable]
        class ManifestList
        {
            public ManifestItem[] items;
        }
    }
}
