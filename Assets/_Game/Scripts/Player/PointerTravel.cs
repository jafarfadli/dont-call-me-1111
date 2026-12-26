using UnityEngine;
#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace DontCallMe.Player
{
    /// <summary>
    /// How far a hand moved the pointer, in points: the screen's own units, whatever its density. The Input System
    /// passes on what each platform reports: a Mac a quarter of the points, a browser the picture's pixels (two or
    /// more to a point on a dense screen), Windows the mouse's own steps. Taken as they come, the same drag turned
    /// the view eight times as far in a browser as in the Mac app beside it.
    /// </summary>
    public static class PointerTravel
    {
        /// <summary>How far a drag turns the view for each point it goes, at look sensitivity 1.0.</summary>
        public const float DegreesPerPoint = 0.15f;

        /// <summary>The way in points that a pointer's delta stands for.</summary>
        public static Vector2 Points(Vector2 delta) => delta * PointsPerUnit;

        /// <summary>The delta a mouse reports here when it goes so many points (for a mouse that is played, not held).</summary>
        public static Vector2 Reported(Vector2 points) => points / PointsPerUnit;

#if UNITY_EDITOR_OSX || (UNITY_STANDALONE_OSX && !UNITY_EDITOR)
        const float PointsPerUnit = 4f;
#elif UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        static extern float DCM_PixelRatio();

        static float PointsPerUnit => 1f / Mathf.Max(1f, DCM_PixelRatio());
#else
        const float PointsPerUnit = 1f;
#endif
    }
}
