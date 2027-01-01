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

        /// <summary>Tests: chapter 1, 2 or 3, as if it had ended like this, whatever was played.</summary>
        public static string Force { get; set; }
        public static string ForceSecond { get; set; }
        public static string ForceThird { get; set; }

        /// <summary>What was true at the end of a chapter; null when it was never finished on this computer.</summary>
        public static HashSet<string> Of(int chapter)
        {
            string kept = (chapter switch { 1 => Force, 2 => ForceSecond, 3 => ForceThird, _ => null }) ?? PlayerPrefs.GetString(Key(chapter), "");
            return kept.Length == 0 ? null : new HashSet<string>(kept.Split(','));
        }

        /// <summary>Chapter 1 as most people play it, for somebody who begins with a later chapter: Taemin was refused, the loan call was a scam, Arin came.</summary>
        public static readonly HashSet<string> Usual = new HashSet<string> { "arinCame" };

        /// <summary>Chapter 2 likewise: he told his mother about the letter and Arin about the day, and hung up on the prosecutor.</summary>
        public static readonly HashSet<string> UsualSecond = new HashSet<string> { "toldMom", "trip", "askedBank", "toldArin", "arinCame" };

        /// <summary>Chapter 3 likewise: he told Arin where to go, Siwoo believed him, the old lady kept her money, and he reported the locker.</summary>
        public static readonly HashSet<string> UsualThird = new HashSet<string>
        {
            "toldMom", "trip", "askedBank", "trusted", "leeSaved", "toldArin", "knowsLockers", "reportedLocker", "car", "question_dad",
        };

        /// <summary>A sum kept under a name ("lost_2410000"); 0 when there is none.</summary>
        public static long Amount(HashSet<string> past, string name)
        {
            foreach (string kept in past)
                if (kept.StartsWith(name) && long.TryParse(kept.Substring(name.Length), out long won))
                    return won;
            return 0;
        }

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
