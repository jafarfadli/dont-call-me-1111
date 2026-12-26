using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using DontCallMe.Audio;
using DontCallMe.Data;
using UnityEditor;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace DontCallMe.Editor.Audio
{
    /// <summary>
    /// Puts spoken lines into the packs the game fetches: one file per voice in StreamingAssets/Voices, every
    /// line a .qoa file (<see cref="QoaEncoder"/>) and one after the other, and a <see cref="VoiceBank"/> that
    /// says where each lies. The recordings themselves stay outside Assets, so Unity does not import them.
    /// </summary>
    public static class VoicePacker
    {
        const string PackDir = "Assets/StreamingAssets/Voices";
        /// <summary>What tts.py renders at; an mp3 is brought to it.</summary>
        const int Rate = 22050;

        public static void Pack(string bankPath, IEnumerable<(string voice, string text, string file)> lines)
        {
            string root = Path.GetDirectoryName(Application.dataPath);
            Directory.CreateDirectory(Path.Combine(root, PackDir));
            var voices = lines.GroupBy(l => l.voice).OrderBy(g => g.Key, StringComparer.Ordinal).Select(g => (voice: g.Key, lines: g.ToList())).ToList();
            var entries = new List<VoiceBank.Entry>[voices.Count];
            var missing = new ConcurrentBag<string>();
            long bytes = 0;
            double worst = double.MaxValue;
            object sum = new object();
            Parallel.For(0, voices.Count, v =>
            {
                string name = Slug(voices[v].voice);
                var list = new List<VoiceBank.Entry>();
                using (var pack = new MemoryStream())
                {
                    foreach (var (voice, text, file) in voices[v].lines)
                    {
                        var samples = Read(Path.Combine(root, file));
                        if (samples == null || samples.Length == 0)
                        {
                            missing.Add(file);
                            continue;
                        }
                        byte[] sound = QoaEncoder.Encode(samples, Rate);
                        double clean = Cleanness(samples, Qoa.Decode(sound, 0, sound.Length, out _));
                        list.Add(new VoiceBank.Entry { voice = voice, text = text, pack = name, start = (int)pack.Length, size = sound.Length });
                        pack.Write(sound, 0, sound.Length);
                        lock (sum)
                            worst = Math.Min(worst, clean);
                    }
                    byte[] data = pack.ToArray();
                    string path = Path.Combine(root, PackDir, name + VoicePacks.Extension);
                    if (!File.Exists(path) || !File.ReadAllBytes(path).SequenceEqual(data))
                        File.WriteAllBytes(path, data);
                    lock (sum)
                        bytes += data.Length;
                }
                entries[v] = list;
            });

            var bank = AssetDatabase.LoadAssetAtPath<VoiceBank>(bankPath);
            if (bank == null)
            {
                bank = ScriptableObject.CreateInstance<VoiceBank>();
                AssetDatabase.CreateAsset(bank, bankPath);
            }
            bank.entries = entries.SelectMany(e => e).ToList();
            EditorUtility.SetDirty(bank);
            AssetDatabase.SaveAssets();
            RemoveUnused(root);
            AssetDatabase.Refresh();
            Debug.Log($"[VoicePacker] {Path.GetFileNameWithoutExtension(bankPath)}: {bank.entries.Count} lines in {voices.Count} packs, " +
                      $"{bytes / 1e6:0.0} MB, the roughest line {worst:0} dB above its coding noise" + (missing.IsEmpty ? "" : $"; {missing.Count} missing"));
            foreach (string file in missing)
                Debug.LogError($"[VoicePacker] No sound in {file}");
        }

        /// <summary>Packs no bank lists any more (the voice was renamed or dropped).</summary>
        static void RemoveUnused(string root)
        {
            var used = new HashSet<string>(AssetDatabase.FindAssets("t:VoiceBank").Select(AssetDatabase.GUIDToAssetPath)
                .Select(AssetDatabase.LoadAssetAtPath<VoiceBank>).SelectMany(b => b.entries).Select(e => e.pack));
            foreach (string file in Directory.GetFiles(Path.Combine(root, PackDir), "*" + VoicePacks.Extension))
                if (!used.Contains(Path.GetFileNameWithoutExtension(file)))
                    AssetDatabase.DeleteAsset($"{PackDir}/{Path.GetFileName(file)}");
        }

        /// <summary>The voice id's letters and digits, as tts.py names its folders.</summary>
        static string Slug(string voice) => new string(voice.Where(char.IsLetterOrDigit).ToArray());

        /// <summary>How far the sound lies above what the coding added, in dB.</summary>
        static double Cleanness(short[] sound, float[] coded)
        {
            double signal = 0, noise = 1;
            for (int i = 0; i < sound.Length; i++)
            {
                double off = sound[i] - coded[i] * 32768.0;
                signal += (double)sound[i] * sound[i];
                noise += off * off;
            }
            return 10 * Math.Log10(signal / noise);
        }

        /// <summary>A recording's samples, mono at <see cref="Rate"/>: a WAV as tts.py writes them, anything else through ffmpeg.</summary>
        static short[] Read(string path)
        {
            if (!File.Exists(path))
                return null;
            byte[] data = File.ReadAllBytes(path);
            if (path.EndsWith(".wav", StringComparison.OrdinalIgnoreCase))
            {
                bool fits = false;
                for (int at = 12; at + 8 <= data.Length;)
                {
                    string chunk = System.Text.Encoding.ASCII.GetString(data, at, 4);
                    int size = BitConverter.ToInt32(data, at + 4);
                    if (chunk == "fmt ")
                        fits = BitConverter.ToInt16(data, at + 10) == 1 && BitConverter.ToInt32(data, at + 12) == Rate && BitConverter.ToInt16(data, at + 22) == 16;
                    else if (chunk == "data" && fits)
                        return Samples(data, at + 8, Math.Min(size, data.Length - at - 8));
                    at += 8 + size + (size & 1);
                }
            }
            data = Ffmpeg(path);
            return data != null ? Samples(data, 0, data.Length) : null;
        }

        static short[] Samples(byte[] data, int start, int bytes)
        {
            var samples = new short[bytes / 2];
            Buffer.BlockCopy(data, start, samples, 0, samples.Length * 2);
            return samples;
        }

        static byte[] Ffmpeg(string path)
        {
            string exe = new[] { "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg" }.FirstOrDefault(File.Exists) ?? "ffmpeg";
            var info = new ProcessStartInfo(exe, $"-v error -i \"{path}\" -f s16le -ac 1 -ar {Rate} -")
            {
                UseShellExecute = false,
                RedirectStandardOutput = true,
                CreateNoWindow = true,
            };
            try
            {
                using (var p = Process.Start(info))
                using (var pcm = new MemoryStream())
                {
                    p.StandardOutput.BaseStream.CopyTo(pcm);
                    p.WaitForExit();
                    return p.ExitCode == 0 ? pcm.ToArray() : null;
                }
            }
            catch (Exception e)
            {
                Debug.LogError($"[VoicePacker] Could not run ffmpeg on {Path.GetFileName(path)}: {e.Message}");
                return null;
            }
        }
    }
}
