using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Rendering
{
    /// <summary>
    /// Counts the things that wear the glowing outline right now (_DCM_Highlights). Most of the time there are
    /// none, and then the ink pass does not look for them at every pixel.
    /// </summary>
    public static class Highlights
    {
        static readonly int CountId = Shader.PropertyToID("_DCM_Highlights");
        static readonly HashSet<Component> worn = new HashSet<Component>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            worn.Clear();
            Shader.SetGlobalFloat(CountId, 0f);
        }

        public static void Wear(Component who, bool on)
        {
            if (on ? worn.Add(who) : worn.Remove(who))
                Shader.SetGlobalFloat(CountId, worn.Count);
        }
    }
}
