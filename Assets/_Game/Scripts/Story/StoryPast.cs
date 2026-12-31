using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// What a finished chapter leaves behind for the next ones: the names of what was true at its end ("lent",
    /// "loanReal", "arinCame"...). The last time a chapter was played to its end counts.
    /// </summary>
    public static class StoryPast
    {
        static string Key(int chapter) => "DCM.Story" + chapter;

        /// <summary>Tests: chapter 1, or chapter 2, as if it had ended like this, whatever was played.</summary>
        public static string Force { get; set; }
        public static string ForceSecond { get; set; }

        /// <summary>What was true at the end of a chapter; null when it was never finished on this computer.</summary>
        public static HashSet<string> Of(int chapter)
        {
            string kept = (chapter == 1 ? Force : chapter == 2 ? ForceSecond : null) ?? PlayerPrefs.GetString(Key(chapter), "");
            return kept.Length == 0 ? null : new HashSet<string>(kept.Split(','));
        }

        /// <summary>Chapter 1 as most people play it, for somebody who begins with a later chapter: Taemin was refused, the loan call was a scam, Arin came.</summary>
        public static readonly HashSet<string> Usual = new HashSet<string> { "arinCame" };

        /// <summary>Chapter 2 likewise: he told his mother about the letter and Arin about the day, and hung up on the prosecutor.</summary>
        public static readonly HashSet<string> UsualSecond = new HashSet<string> { "toldMom", "trip", "askedBank", "toldArin", "arinCame" };

        public static void Keep(int chapter, IEnumerable<string> what, string also = null)
        {
            var all = new List<string>(what) { "played" };
            if (also != null)
                all.Add(also);
            PlayerPrefs.SetString(Key(chapter), string.Join(",", all));
            Saves.Write();
        }
    }
}
