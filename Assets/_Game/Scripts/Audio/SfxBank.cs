using System;
using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Audio
{
    /// <summary>
    /// The recorded sound effects (Resources/SfxBank, built by AudioPipeline.ImportSfx from
    /// Assets/_Game/Audio/Sfx). Each entry is one of <see cref="DontCallMe.UI.Sfx"/>'s names with one
    /// or more takes: a take is picked at random each time (never the same one twice in a row) and
    /// played a little higher or lower, so repeated actions do not sound copied. A name with no entry
    /// keeps the sound Sfx makes in code.
    /// </summary>
    public class SfxBank : ScriptableObject
    {
        public const string ResourceName = "SfxBank";

        [Serializable]
        public class Entry
        {
            public string name;
            public AudioClip[] clips;
            [Range(0f, 4f)] public float gain = 1f;
            [Tooltip("Each play's pitch is 1 plus or minus up to this much.")]
            [Range(0f, 0.3f)] public float pitchJitter = 0.04f;
        }

        public List<Entry> entries = new List<Entry>();

        public static SfxBank Load() => Resources.Load<SfxBank>(ResourceName);
    }
}
