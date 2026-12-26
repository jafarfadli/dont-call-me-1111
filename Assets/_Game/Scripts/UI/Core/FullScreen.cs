using UnityEngine;
#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace DontCallMe.UI
{
    /// <summary>
    /// Full screen or a window. In a browser it is the page around the game that fills the screen
    /// (Assets/_Game/Plugins/WebGL/DcmDownload.jslib), which also works inside itch.io's frame; Esc
    /// leaves it there, so ask <see cref="On"/> again instead of remembering it.
    /// </summary>
    public static class FullScreen
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        static extern int DCM_IsFullScreen();
        [DllImport("__Internal")]
        static extern int DCM_CanFullScreen();
        [DllImport("__Internal")]
        static extern void DCM_SetFullScreen(int on);
        [DllImport("__Internal")]
        static extern int DCM_FrameHeight();

        /// <summary>The page allows it (a frame has to be given the right to it).</summary>
        public static bool Available => DCM_CanFullScreen() != 0;

        public static bool On => DCM_IsFullScreen() != 0;

        /// <summary>Call it from a click: a browser only fills the screen for one.</summary>
        public static void Set(bool on) => DCM_SetFullScreen(on ? 1 : 0);

        /// <summary>The game's frame sits in a page, as on itch.io, and is too small for the small print, which is made for a whole screen.</summary>
        public static bool Cramped => !On && Available && DCM_FrameHeight() < 700;
#else
        public static bool Available => true;

        public static bool On => Screen.fullScreen;

        public static bool Cramped => false;

        public static void Set(bool on)
        {
            var display = Screen.currentResolution;
            if (on)
                Screen.SetResolution(display.width, display.height, FullScreenMode.FullScreenWindow);
            else
                // A 16:9 window with some of the desktop around it.
                Screen.SetResolution(Mathf.RoundToInt(display.height * 0.8f * 16f / 9f), Mathf.RoundToInt(display.height * 0.8f), FullScreenMode.Windowed);
        }
#endif
    }
}
