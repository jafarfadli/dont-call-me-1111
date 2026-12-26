using DontCallMe.Data;
using UnityEngine;

namespace DontCallMe.Audio
{
    /// <summary>
    /// Plays the voice of whoever is on the line. One line at a time; pauses with the game
    /// (AudioListener.pause) and follows the Voice volume setting. Created on first use.
    /// </summary>
    public class VoicePlayer : MonoBehaviour
    {
        static VoicePlayer instance;
        AudioSource source;
        /// <summary>The line on the air: decoded when it is said, and out of memory when the next one starts.</summary>
        AudioClip said;

        public static bool IsSpeaking => instance != null && instance.source.isPlaying;

        /// <summary>The line said last, as the lips and the words on screen follow it; null when it had no sound.</summary>
        public static VoiceShape Shape { get; private set; }

        static VoicePlayer Instance
        {
            get
            {
                if (instance == null)
                    instance = new GameObject("VoicePlayer").AddComponent<VoicePlayer>();
                return instance;
            }
        }

        void Awake()
        {
            instance = this;
            source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.spatialBlend = 0f;
            source.ignoreListenerPause = false;
            Apply();
            GameSettings.Changed += Apply;
        }

        void OnDestroy()
        {
            GameSettings.Changed -= Apply;
            Forget();
            if (instance == this)
                instance = null;
        }

        void Apply() => source.volume = GameSettings.Voice;

        /// <summary>Says the line and returns how long it lasts (0 without its sound: it is then only read).</summary>
        public static float Play(VoiceBank.Entry line)
        {
            Shape = null;
            var samples = VoicePacks.Decode(line, out int rate);
            if (samples == null || samples.Length == 0)
                return 0f;
            Shape = new VoiceShape(samples, rate);
            var v = Instance;
            v.Forget();
            v.said = AudioClip.Create(line.voice, samples.Length, 1, rate, false);
            v.said.SetData(samples, 0);
            v.source.clip = v.said;
            v.source.Play();
            return v.said.length;
        }

        void Forget()
        {
            if (said == null)
                return;
            source.Stop();
            source.clip = null;
            Destroy(said);
            said = null;
        }

        public static void Stop()
        {
            if (instance != null)
                instance.source.Stop();
        }
    }
}
