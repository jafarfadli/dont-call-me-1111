using UnityEngine;
using UnityEngine.InputSystem;

namespace DontCallMe.Player
{
    /// <summary>
    /// What points at the room: the mouse, or a finger or a pen on a touch screen, whichever was used last. A finger
    /// points only while it is on the glass and in the frame it leaves it, so a tap is a click and nothing stays lit
    /// under a finger that has gone. The UI hears of touches by itself.
    /// </summary>
    public static class Pointing
    {
        static Pointer Device => Pointer.current;

        static bool IsMouse(out Mouse mouse) => (mouse = Device as Mouse) != null;

        /// <summary>The last pointer was a finger.</summary>
        public static bool ByTouch => Device is Touchscreen;

        /// <summary>Something points at the screen now.</summary>
        public static bool Here => Device != null && (!ByTouch || Device.press.isPressed || Device.press.wasReleasedThisFrame);

        /// <summary>Where it points, in pixels from the lower left; outside the screen when nothing does.</summary>
        public static Vector2 Position => Here ? Device.position.ReadValue() : -Vector2.one;

        /// <summary>How far it moved since the last frame, as the device reports it (see <see cref="PointerTravel"/>).</summary>
        public static Vector2 Delta => Device != null ? Device.delta.ReadValue() : Vector2.zero;

        /// <summary>The left button, the finger or the pen's tip: down, and going down or up in this frame.</summary>
        public static bool Pressed => Device != null && Device.press.wasPressedThisFrame;
        public static bool Released => Device != null && Device.press.wasReleasedThisFrame;

        /// <summary>A press that can turn the view is held: the right button does it as well.</summary>
        public static bool Held => Device != null && (Device.press.isPressed || IsMouse(out var mouse) && mouse.rightButton.isPressed);

        public static bool RightPressed => IsMouse(out var mouse) && mouse.rightButton.wasPressedThisFrame;
        public static bool RightReleased => IsMouse(out var mouse) && mouse.rightButton.wasReleasedThisFrame;
    }
}
