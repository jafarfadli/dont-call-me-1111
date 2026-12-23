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
    /// and official line that has a voice), go through Tools/Audio/tts.py (macOS `say` + a phone-line
    /// filter) and come back as a <see cref="VoiceBank"/>. Music loops come from Tools/Audio/music.py.
    /// </summary>
    public static class AudioPipeline
    {
        const string LinesJson = "Tools/Audio/voice_lines.json";
        const string ManifestPath = "Assets/_Game/Audio/Voices/manifest.json";
        const string VoicesDir = "Assets/_Game/Audio/Voices";
        const string MusicDir = "Assets/_Game/Audio/Music";
        const string SfxDir = "Assets/_Game/Audio/Sfx";
        const string SfxBankPath = "Assets/_Game/Resources/" + SfxBank.ResourceName + ".asset";
        public const string BankPath = "Assets/_Game/Data/VoiceBank.asset";

        [MenuItem("Tools/Don't Call Me/Audio/Run Voice Pipeline")]
        public static void RunVoices()
        {
            ExportLines();
            if (RunPython("Tools/Audio/tts.py"))
                ImportVoices();
        }

        [MenuItem("Tools/Don't Call Me/Audio/1. Export Voice Lines")]
        public static void ExportLines()
        {
            var lines = new List<(string voice, string text)>();
            foreach (string guid in AssetDatabase.FindAssets("t:ConversationData"))
                Collect(AssetDatabase.LoadAssetAtPath<ConversationData>(AssetDatabase.GUIDToAssetPath(guid)), lines);
            var unique = lines.Where(l => !string.IsNullOrEmpty(l.voice) && !string.IsNullOrWhiteSpace(l.text))
                              .Select(l => (l.voice, text: VoiceBank.Normalize(l.text)))
                              .Distinct()
                              .ToList();
            var json = new StringBuilder("[\n");
            for (int i = 0; i < unique.Count; i++)
                json.Append($" {{\"voice\": \"{Escape(unique[i].voice)}\", \"text\": \"{Escape(unique[i].text)}\"}}{(i < unique.Count - 1 ? "," : "")}\n");
            json.Append("]\n");
            File.WriteAllText(Path.Combine(ProjectRoot, LinesJson), json.ToString(), new UTF8Encoding(false));
            Debug.Log($"[AudioPipeline] {unique.Count} voice lines written to {LinesJson}");
        }

        static void Collect(ConversationData c, List<(string, string)> lines)
        {
            if (c == null)
                return;
            string voice = c.caller.voice;
            foreach (var node in c.nodes)
            {
                foreach (var line in node.lines)
                    Add(lines, voice, line);
                if (node.hasDecision)
                    foreach (var p in node.decision.pressure)
                        lines.Add((voice, string.IsNullOrEmpty(p.spoken) ? p.text : p.spoken));
            }
            foreach (var q in c.questions)
                foreach (var line in q.answer)
                    Add(lines, voice, line);
            foreach (var beat in c.beats)
                Add(lines, voice, beat.line);
            foreach (var ending in c.endings)
                foreach (var line in ending.lines)
                    Add(lines, voice, line);
            // Training: whoever answers when the player calls back.
            if (c.training != null)
            {
                foreach (var callback in c.training.callbacks)
                    foreach (var line in callback.lines)
                        Add(lines, callback.answeredBy?.voice, line);
                if (c.training.intercept != null)
                    foreach (var line in c.training.intercept.lines)
                        Add(lines, c.training.intercept.answeredBy?.voice, line);
            }
        }

        static void Add(List<(string, string)> lines, string voice, ConvLine line)
        {
            if (line == null || line.speaker != Speaker.Caller)
                return;
            // A line said by someone the call was passed to is in their voice.
            string v = string.IsNullOrEmpty(line.voice) ? voice : line.voice;
            if (!string.IsNullOrEmpty(v))
                lines.Add((v, line.Spoken));
        }

        [MenuItem("Tools/Don't Call Me/Audio/2. Generate Voices (TTS)")]
        public static void GenerateVoices()
        {
            if (RunPython("Tools/Audio/tts.py"))
                ImportVoices();
        }

        [MenuItem("Tools/Don't Call Me/Audio/3. Import Voices")]
        public static void ImportVoices()
        {
            AssetDatabase.Refresh();
            string manifestFile = Path.Combine(ProjectRoot, ManifestPath);
            if (!File.Exists(manifestFile))
            {
                Debug.LogError("[AudioPipeline] No voice manifest. Run Export Voice Lines and Generate Voices first.");
                return;
            }
            var entries = JsonUtility.FromJson<ManifestList>("{\"items\":" + File.ReadAllText(manifestFile) + "}");
            var bank = AssetDatabase.LoadAssetAtPath<VoiceBank>(BankPath);
            if (bank == null)
            {
                bank = ScriptableObject.CreateInstance<VoiceBank>();
                AssetDatabase.CreateAsset(bank, BankPath);
            }
            bank.entries.Clear();
            int missing = 0;
            foreach (var item in entries.items)
            {
                ConfigureVoice(item.file);
                var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(item.file);
                if (clip == null)
                {
                    missing++;
                    continue;
                }
                bank.entries.Add(new VoiceBank.Entry { voice = item.voice, text = item.text, clip = clip });
            }
            EditorUtility.SetDirty(bank);
            AssetDatabase.SaveAssets();
            Debug.Log($"[AudioPipeline] VoiceBank: {bank.entries.Count} clips" + (missing > 0 ? $", {missing} missing" : ""));
        }

        internal static void ConfigureVoice(string path)
        {
            if (!(AssetImporter.GetAtPath(path) is AudioImporter importer))
                return;
            var s = importer.defaultSampleSettings;
            if (importer.forceToMono && s.loadType == AudioClipLoadType.DecompressOnLoad && s.compressionFormat == AudioCompressionFormat.Vorbis)
                return;
            importer.forceToMono = true;
            s.loadType = AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = AudioCompressionFormat.Vorbis;
            s.quality = 0.6f;
            importer.defaultSampleSettings = s;
            importer.SaveAndReimport();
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
            ("plant_floor", Sfx.PlantFloor, 0.5f, 0f),
            ("plant_wall", Sfx.PlantWall, 0.5f, 0f),
            ("bus_ride", Sfx.BusRide, 0.5f, 0f),
            ("body_fall", Sfx.BodyFall, 1f, 0f),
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
        /// the beds (the room's tone, the Story's places) compressed in memory.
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
                    bool bed = role is "room_tone" or "plant_floor" or "plant_wall" or "bus_ride";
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
