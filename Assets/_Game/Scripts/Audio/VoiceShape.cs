using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Audio
{
    /// <summary>
    /// The shape of a spoken line: how loud every moment of it is. The words on screen and the speaker's lips
    /// follow it, so both rest where the voice rests (<see cref="VoicePlayer.Shape"/> has the line on the air).
    /// </summary>
    public class VoiceShape
    {
        /// <summary>One measurement (seconds).</summary>
        const float Step = 0.02f;
        /// <summary>Quieter than this part of the line's loud moments is silence (a phone line hisses a little).</summary>
        const float Silence = 0.14f;
        /// <summary>A silence up to this long belongs to a consonant; from the second on it is a pause between phrases (seconds).</summary>
        const float Consonant = 0.1f, Pause = 0.2f;
        /// <summary>The words are on screen this much before they are heard, as good subtitles are (seconds).</summary>
        const float Ahead = 0.1f;
        /// <summary>A pause belongs to the nearest punctuation mark, if that is no farther than this from where the voice should be (letters).</summary>
        const float Reach = 11f;
        /// <summary>From these levels on the lips part, and open wide.</summary>
        const float Parted = 0.2f, Wide = 0.6f;

        readonly float[] level;
        /// <summary>How much of the line has been said by each step, 0 to 1, its pauses left out.</summary>
        readonly float[] said;
        /// <summary>The pauses inside the line: how much had been said when each began.</summary>
        readonly List<float> pauses = new List<float>();

        public VoiceShape(float[] samples, int rate)
        {
            int size = Mathf.Max(1, Mathf.RoundToInt(rate * Step));
            int n = Mathf.Max(1, samples.Length / size);
            level = new float[n];
            said = new float[n];
            for (int i = 0; i < n; i++)
            {
                float sum = 0f;
                int end = Mathf.Min(samples.Length, (i + 1) * size);
                for (int k = i * size; k < end; k++)
                    sum += samples[k] * samples[k];
                level[i] = Mathf.Sqrt(sum / size);
            }
            var sorted = (float[])level.Clone();
            System.Array.Sort(sorted);
            float loud = Mathf.Max(1e-4f, sorted[(int)(n * 0.9f)]);
            for (int i = 0; i < n; i++)
                level[i] = Mathf.Clamp01(level[i] / loud);

            int first = 0, last = n - 1;
            while (first < last && level[first] <= Silence)
                first++;
            while (last > first && level[last] <= Silence)
                last--;
            float spoken = 0f;
            var began = new List<float>();
            for (int i = 0; i < n;)
            {
                int j = i;
                bool quiet = i < first || i > last;
                if (!quiet)
                    while (j <= last && level[j] <= Silence)
                        j++;
                float gap = (j - i) * Step;
                if (gap >= Pause)
                    began.Add(spoken);
                // A pause, and what lies before the first sound and after the last, says nothing.
                bool rests = quiet || gap > Consonant;
                for (int end = Mathf.Max(j, i + 1); i < end; i++)
                {
                    if (!rests)
                        spoken++;
                    said[i] = spoken;
                }
            }
            for (int i = 0; i < n; i++)
                said[i] /= Mathf.Max(1f, spoken);
            foreach (float at in began)
                pauses.Add(at / Mathf.Max(1f, spoken));
        }

        /// <summary>How loud the voice is <paramref name="t"/> seconds into the line: 0 to 1, 1 being its loud moments.</summary>
        public float Level(float t)
        {
            int i = Mathf.FloorToInt(t / Step);
            if (i < 0 || i >= level.Length)
                return 0f;
            return (level[Mathf.Max(0, i - 1)] + level[i] + level[Mathf.Min(level.Length - 1, i + 1)]) / 3f;
        }

        /// <summary>The lips at that moment: 0 shut, 1 parted, 2 wide open.</summary>
        public int Lips(float t)
        {
            float l = Level(t);
            return l < Parted ? 0 : l < Wide ? 1 : 2;
        }

        /// <summary>
        /// Ties the line's text to its voice: the returned function says how many letters are on screen after so many
        /// seconds. A pause of the voice falls on the punctuation mark nearest to where it should be in the text.
        /// </summary>
        public System.Func<float, int> Follow(string text)
        {
            int letters = text.Length;
            var at = new List<float> { 0f };
            var shown = new List<float> { 0f };
            foreach (float pause in pauses)
            {
                float from = shown[shown.Count - 1], here = at[at.Count - 1];
                float guess = from + (letters - from) * (pause - here) / Mathf.Max(1e-4f, 1f - here);
                int mark = -1;
                for (int i = 0; i + 1 < letters; i++)
                    if (".,?!…:;".IndexOf(text[i]) >= 0 && char.IsWhiteSpace(text[i + 1]) && i + 1 > from &&
                        (mark < 0 || Mathf.Abs(i + 1 - guess) < Mathf.Abs(mark - guess)))
                        mark = i + 1;
                if (mark < 0 || Mathf.Abs(mark - guess) > Reach)
                    continue;
                at.Add(pause);
                shown.Add(mark);
            }
            at.Add(1f);
            shown.Add(letters);
            return t =>
            {
                int i = Mathf.FloorToInt((t + Ahead) / Step);
                if (i >= said.Length)
                    return letters;
                float s = said[Mathf.Max(0, i)];
                int k = 1;
                while (k < at.Count - 1 && s > at[k])
                    k++;
                return Mathf.CeilToInt(Mathf.Lerp(shown[k - 1], shown[k], Mathf.InverseLerp(at[k - 1], at[k], s)));
            };
        }
    }
}
