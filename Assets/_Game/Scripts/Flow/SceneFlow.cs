using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DontCallMe.Flow
{
    /// <summary>How a day went, handed from the Room scene to the End scene.</summary>
    public class DayResult
    {
        public DayData day;
        /// <summary>The truth the day took (its call, clues and papers).</summary>
        public DayVariant variant;
        public Outcome outcome;
        public ConvEnding ending;
        public long moneyDelta;
        public long savingsAfter;
        public readonly List<string> cluesFound = new List<string>();
        /// <summary>The notebook's stamps ("claim:T" or "claim:F") and what was circled.</summary>
        public readonly List<string> stamps = new List<string>();
        public readonly List<string> marks = new List<string>();
        /// <summary>The claims that were in the notebook at the end (on a Write day, the ones the player pinned).</summary>
        public readonly List<string> noted = new List<string>();
        /// <summary>On a Write day: the lines the player wrote down, each with the claim it makes.</summary>
        public readonly List<(string claim, string line)> written = new List<(string claim, string line)>();
        /// <summary>The claims with a wrong look at the video under them.</summary>
        public readonly List<string> misread = new List<string>();
        /// <summary>Trick cards won today for the first time (TrickDef ids).</summary>
        public readonly List<string> newTricks = new List<string>();
        /// <summary>The day this one opened for good, finished for the first time; -1 when it opened none.</summary>
        public int opensDay = -1;
        public string decidedAt;
        public float callSeconds;
        /// <summary>Game minutes from the first ring to the decision.</summary>
        public int minutesTaken;
    }

    /// <summary>The scenes (the title, the room, the next morning, the Story) and what passes between them.</summary>
    public static class SceneFlow
    {
        public const string Home = "Home";
        public const string Room = "Room";
        public const string End = "End";
        public const string Story = "Story";

        /// <summary>Set when a day ends; the End scene reads it.</summary>
        public static DayResult LastResult { get; set; }

        /// <summary>Set before loading the Home scene to open its day select at once (the week's summary asks for it).</summary>
        public static bool ShowDays { get; set; }

        /// <summary>The Room scene runs a Training session instead of a day (cleared on the way back to the title).</summary>
        public static bool Training { get; set; }

        /// <summary>Opens the Room scene on a Training session: calls back to back at the desk (<see cref="TrainingDirector"/>).</summary>
        public static void StartTraining()
        {
            Training = true;
            GameRun.PendingDay = -1;
            Load(Room);
        }

        /// <summary>Opens the Story's chapter 1, "Payday" (<see cref="DontCallMe.Story.StoryDirector"/>).</summary>
        public static void StartStory()
        {
            Training = false;
            GameRun.PendingDay = -1;
            Load(Story);
        }

        /// <summary>Opens the Room scene on the given day of the run.</summary>
        public static void PlayDay(int day)
        {
            Training = false;
            GameRun.PendingDay = Mathf.Max(GameRun.FirstDay, day);
            Load(Room);
        }

        public static void Load(string scene)
        {
            if (scene == Home)
                Training = false;
            Time.timeScale = 1f;
            AudioListener.pause = false;
            SceneManager.LoadScene(scene);
        }

        public static Outcome OutcomeOf(ConvEnding ending)
        {
            if (ending == null)
                return Outcome.Refuse;
            if (ending.timedOut)
                return Outcome.Timeout;
            return ending.verdict switch
            {
                Verdict.GoAlong => Outcome.GoAlong,
                Verdict.Verify => Outcome.Verify,
                _ => Outcome.Refuse,
            };
        }
    }
}
