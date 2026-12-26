using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;

namespace DontCallMe.Audio
{
    /// <summary>
    /// The voices, fetched when they are about to be heard. Each voice's lines are one pack in
    /// StreamingAssets/Voices (<see cref="VoiceBank"/> says where in it a line lies); whoever starts a day, a
    /// training session or the chapter says which calls are coming, and their packs arrive while the player
    /// still reads the day's card or lets the phone ring. A line whose pack is not here yet waits for it for a
    /// moment (<see cref="WaitFor"/>) and is otherwise only read.
    /// </summary>
    public static class VoicePacks
    {
        const string Folder = "Voices/";
        public const string Extension = ".voice";
        /// <summary>How long a voice's lines wait, all together, for a pack that is still on its way (seconds).</summary>
        const float Patience = 5f;
        /// <summary>How many packs are fetched at the same time.</summary>
        const int AtOnce = 3;

        static readonly Dictionary<string, byte[]> packs = new Dictionary<string, byte[]>();
        static readonly List<string> queue = new List<string>();
        static readonly HashSet<string> fetching = new HashSet<string>();
        static readonly HashSet<string> wanted = new HashSet<string>();
        /// <summary>How long lines have waited for each pack so far.</summary>
        static readonly Dictionary<string, float> waited = new Dictionary<string, float>();

        /// <summary>Packs asked for and not here yet (tests wait for zero).</summary>
        public static int Missing => queue.Count + fetching.Count;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            packs.Clear();
            queue.Clear();
            fetching.Clear();
            wanted.Clear();
            waited.Clear();
        }

        /// <summary>These calls are coming, in this order: their voices are fetched, and voices none of them has leave memory.</summary>
        public static void Want(IEnumerable<ConversationData> calls)
        {
            wanted.Clear();
            queue.Clear();
            waited.Clear();
            foreach (var call in calls)
                Also(call);
            foreach (string old in new List<string>(packs.Keys))
                if (!wanted.Contains(old))
                    packs.Remove(old);
        }

        /// <summary>This call too: a call the scene did not announce still finds its voices.</summary>
        public static void Also(ConversationData call)
        {
            if (call != null)
                foreach (var (voice, text) in call.SpokenLines())
                    Ask(VoiceBank.Lookup(voice, text));
            Next();
        }

        /// <summary>This voice too, by its name: somebody who speaks outside a call.</summary>
        public static void Also(string voice)
        {
            if (VoiceBank.Current != null)
                Ask(VoiceBank.Current.entries.Find(e => e.voice == voice));
            Next();
        }

        static void Ask(VoiceBank.Entry line)
        {
            if (line == null || string.IsNullOrEmpty(line.pack) || !wanted.Add(line.pack))
                return;
            if (!packs.ContainsKey(line.pack) && !fetching.Contains(line.pack))
                queue.Add(line.pack);
        }

        static void Next()
        {
            while (queue.Count > 0 && fetching.Count < AtOnce)
            {
                string pack = queue[0];
                queue.RemoveAt(0);
                fetching.Add(pack);
                Streamed.Bytes(Folder + pack + Extension, data =>
                {
                    fetching.Remove(pack);
                    if (data == null)
                        // Not to be had now: the next line that needs it asks again (WaitFor).
                        wanted.Remove(pack);
                    else if (wanted.Contains(pack))
                        packs[pack] = data;
                    Next();
                });
            }
        }

        public static bool Has(VoiceBank.Entry line) => line != null && packs.ContainsKey(line.pack);

        static bool IsComing(VoiceBank.Entry line) => line != null && (fetching.Contains(line.pack) || queue.Contains(line.pack));

        /// <summary>
        /// Asked every frame by a line that is about to be said: should it wait a little longer for its voice?
        /// A slow connection holds up a call once, not at every line of it. A pack that was given up is asked for
        /// again, so a call whose connection comes back gets its voice back.
        /// </summary>
        public static bool WaitFor(VoiceBank.Entry line)
        {
            if (line != null && !Has(line) && !IsComing(line))
            {
                Ask(line);
                Next();
            }
            if (!IsComing(line))
                return false;
            waited.TryGetValue(line.pack, out float so);
            if (so >= Patience)
                return false;
            waited[line.pack] = so + Time.deltaTime;
            return true;
        }

        /// <summary>The line's sound, decoded; null without its pack.</summary>
        public static float[] Decode(VoiceBank.Entry line, out int rate)
        {
            rate = 0;
            return Has(line) ? Qoa.Decode(packs[line.pack], line.start, line.size, out rate) : null;
        }
    }
}
