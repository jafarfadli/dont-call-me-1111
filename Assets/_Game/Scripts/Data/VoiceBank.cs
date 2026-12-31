using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;

namespace DontCallMe.Data
{
    /// <summary>
    /// Every generated voice line, looked up by voice and spoken text, so any line anywhere
    /// (conversation, pressure beat, question, official line) finds its sound without ids. The bank
    /// only says where the sound lies: the voices themselves are packs in StreamingAssets/Voices, one
    /// per voice, fetched when a call needs them (Audio.VoicePacks).
    /// Filled by Tools → Don't Call Me → Audio → Pack Voices from the TTS manifest.
    /// </summary>
    [CreateAssetMenu(menuName = "Don't Call Me/Voice Bank")]
    public class VoiceBank : ScriptableObject
    {
        [Serializable]
        public class Entry
        {
            public string voice;
            [TextArea(1, 4)] public string text;
            [Tooltip("The voice's file in StreamingAssets/Voices, without its extension.")]
            public string pack;
            [Tooltip("Where the line's .qoa file starts in the pack, and how many bytes it takes.")]
            public int start;
            public int size;
        }

        public List<Entry> entries = new List<Entry>();

        Dictionary<string, Entry> byKey;

        public static VoiceBank Current { get; set; }

        public static string Key(string voice, string text) => (voice ?? "").Trim() + "|" + Normalize(text);

        /// <summary>Whitespace-insensitive, so line breaks in the inspector do not break the lookup.</summary>
        public static string Normalize(string text) => Regex.Replace((text ?? "").Trim(), @"\s+", " ");

        public Entry Find(string voice, string text)
        {
            if (string.IsNullOrEmpty(voice) || string.IsNullOrEmpty(text))
                return null;
            if (byKey == null || byKey.Count != entries.Count)
            {
                byKey = new Dictionary<string, Entry>();
                foreach (var e in entries)
                    byKey[Key(e.voice, e.text)] = e;
            }
            return byKey.TryGetValue(Key(voice, text), out var entry) ? entry : null;
        }

        /// <summary>Told of every line somebody was to say aloud that has no sound (the play robot writes them down).</summary>
        public static event Action<string, string> Silent;

        public static Entry Lookup(string voice, string text)
        {
            var entry = Current != null ? Current.Find(voice, text) : null;
            if (entry == null && !string.IsNullOrEmpty(text))
                Silent?.Invoke(voice, text);
            return entry;
        }
    }
}
