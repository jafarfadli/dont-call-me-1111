using System.Globalization;
using System.Runtime.InteropServices;
using UnityEngine;

namespace DontCallMe.Data
{
    /// <summary>
    /// Writes the player's saves (PlayerPrefs) to disk. On the web it also keeps a copy that outlives the build: a
    /// browser files PlayerPrefs under the build's address, and every upload to itch.io has a new one, so after an update
    /// a returning player would start from nothing. The copy is in the page's localStorage, and a build that finds no
    /// save of its own takes it from there when it starts.
    /// </summary>
    public static class Saves
    {
        /// <summary>
        /// What a player would miss, and its kind (text, whole number, number): the week and what has been seen
        /// (GameRun), the language (Loc), the Story's next loan call and how its chapters ended (StoryDirector, StoryPast), and the
        /// settings (GameSettings).
        /// </summary>
        static readonly (string key, char kind)[] Kept =
        {
            ("DCM.Run", 's'), ("DCM.Played", 's'), ("DCM.Demo", 'i'), ("DCM.Language", 'i'), ("DCM.StoryLoan", 'i'), ("DCM.Story1", 's'), ("DCM.Story2", 's'),
            ("dcm.volume.music", 'f'), ("dcm.volume.sfx", 'f'), ("dcm.volume.voice", 'f'), ("dcm.look.sensitivity", 'f'),
        };

        /// <summary>Call this instead of PlayerPrefs.Save().</summary>
        public static void Write()
        {
            PlayerPrefs.Save();
#if UNITY_WEBGL && !UNITY_EDITOR
            foreach (var (key, kind) in Kept)
                DCM_KeepSave(key, PlayerPrefs.HasKey(key) ? Read(key, kind) : "");
#endif
        }

        static string Read(string key, char kind) => kind switch
        {
            'i' => PlayerPrefs.GetInt(key).ToString(CultureInfo.InvariantCulture),
            'f' => PlayerPrefs.GetFloat(key).ToString("R", CultureInfo.InvariantCulture),
            _ => PlayerPrefs.GetString(key),
        };

#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        static extern void DCM_KeepSave(string key, string value);
        [DllImport("__Internal")]
        static extern string DCM_KeptSave(string key);

        /// <summary>Before anything reads a save: what this build does not have comes from the copy.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void TakeOver()
        {
            bool took = false;
            foreach (var (key, kind) in Kept)
            {
                if (PlayerPrefs.HasKey(key))
                    continue;
                string kept = DCM_KeptSave(key);
                if (string.IsNullOrEmpty(kept))
                    continue;
                if (kind == 's')
                    PlayerPrefs.SetString(key, kept);
                else if (kind == 'i' && int.TryParse(kept, NumberStyles.Integer, CultureInfo.InvariantCulture, out int whole))
                    PlayerPrefs.SetInt(key, whole);
                else if (kind == 'f' && float.TryParse(kept, NumberStyles.Float, CultureInfo.InvariantCulture, out float number))
                    PlayerPrefs.SetFloat(key, number);
                took = true;
            }
            if (took)
                PlayerPrefs.Save();
        }
#endif
    }
}
