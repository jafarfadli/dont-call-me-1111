using System;
using DontCallMe.Audio;
using DontCallMe.Player;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Doyun's eyes in the Story. The chapter puts them somewhere and turns them to whoever speaks; the
    /// player can drag to look around from there. There is no walking.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class StoryCamera : MonoBehaviour
    {
        /// <summary>Points a press may slip and still be a click.</summary>
        const float DeadZone = 10f;
        const float MaxYaw = 48f;
        const float MaxPitch = 26f;
        /// <summary>How far under a face the eyes rest, for every metre between them.</summary>
        const float UnderFace = 0.2f;
        /// <summary>How much of the room there is around somebody who speaks (top to bottom, in degrees).</summary>
        public const float PersonFov = 56f;

        Camera cam;
        Vector3 fromEye, toEye;
        Quaternion fromLook = Quaternion.identity, toLook = Quaternion.identity;
        float fromFov = 62f, toFov = 62f;
        float t = 1f, seconds = 1f;
        int steps;
        // The player's own look on top: where the drag points it, and the eased way there.
        Vector2 drag, shown;
        bool pressed, dragging, pressTurned;
        Vector2 travel;
        float shake;
        float time;

        /// <summary>Set by the chapter: a press over the UI, or while a panel is up, does not turn the view.</summary>
        public Func<bool> Blocked { get; set; }

        /// <summary>The press just released turned the view, so it is not a click. (One that begins and ends within a frame turned nothing.)</summary>
        public bool PressWasDrag => pressTurned && !Pointing.Pressed;

        /// <summary>The bus: the eyes shake along with it.</summary>
        public float Rumble { get; set; }

        /// <summary>He may turn all the way round (while he looks about a room), not only a little to the sides.</summary>
        public bool AllRound { get; set; }

        public bool Moving => t < 1f;
        public Camera Camera => cam != null ? cam : cam = GetComponent<Camera>();
        public Color Background { set => Camera.backgroundColor = value; }

        /// <summary>Jumps to a place and a direction.</summary>
        public void Cut(Vector3 eye, Vector3 target, float fov = 62f)
        {
            fromEye = toEye = eye;
            fromLook = toLook = Quaternion.LookRotation(target - eye, Vector3.up);
            fromFov = toFov = fov;
            t = 1f;
            drag = shown = Vector2.zero;
            Apply();
        }

        /// <summary>Goes to a place and a direction over some seconds.</summary>
        public void Move(Vector3 eye, Vector3 target, float duration, float fov = 0f)
        {
            float k = Ease(t);
            fromEye = Vector3.Lerp(fromEye, toEye, k);
            fromLook = Quaternion.Slerp(fromLook, toLook, k) * Quaternion.Euler(shown.y, shown.x, 0f);
            // The drag is part of where the move starts, without its roll.
            fromLook = Quaternion.LookRotation(fromLook * Vector3.forward, Vector3.up);
            fromFov = Mathf.Lerp(fromFov, toFov, k);
            drag = shown = Vector2.zero;
            toEye = eye;
            toLook = Quaternion.LookRotation(target - eye, Vector3.up);
            if (fov > 0f)
                toFov = fov;
            seconds = Mathf.Max(0.05f, duration);
            steps = 0;
            t = 0f;
        }

        /// <summary>Goes there on his feet, in a hurry: the eyes drop with every one of some steps.</summary>
        public void Run(Vector3 eye, Vector3 target, float duration, float fov, int count)
        {
            Move(eye, target, duration, fov);
            steps = count;
        }

        /// <summary>Turns to something from where the eyes are.</summary>
        public void Look(Vector3 target, float duration = 0.9f, float fov = 0f) => Move(toEye, target, duration, fov);

        /// <summary>Turns to somebody from where the eyes are.</summary>
        public void See(Vector3 face, float duration = 0.9f, float fov = 0f) => Move(toEye, Below(face, toEye), duration, fov);

        /// <summary>
        /// Where to aim to see somebody: their face stands in the upper third of the picture then, and their hands
        /// above the box with the words.
        /// </summary>
        public static Vector3 Below(Vector3 face, Vector3 eye)
        {
            var way = face - eye;
            return face + Vector3.down * (new Vector2(way.x, way.z).magnitude * UnderFace);
        }

        /// <summary>A jolt that dies away.</summary>
        public void Shake(float strength) => shake = strength;

        void Update()
        {
            float dt = Time.deltaTime;
            time += dt;
            if (t < 1f)
                t = Mathf.Min(1f, t + dt / seconds);
            shake = Mathf.MoveTowards(shake, 0f, dt * 1.6f);
            Drag();
            shown = Vector2.Lerp(shown, drag, 1f - Mathf.Exp(-14f * Time.unscaledDeltaTime));
            Apply();
        }

        void Drag()
        {
            bool held = Pointing.Held;
            bool blocked = Blocked != null && Blocked();
            if (held && !pressed)
            {
                pressed = true;
                pressTurned = false;
                travel = Vector2.zero;
                dragging = !blocked;
            }
            else if (!held)
            {
                pressed = dragging = false;
                return;
            }
            if (!dragging || Time.timeScale <= 0f)
                return;
            var delta = PointerTravel.Points(Pointing.Delta);
            if (!pressTurned)
            {
                travel += delta;
                if (travel.magnitude < DeadZone)
                    return;
                pressTurned = true;
                delta = travel;
            }
            float k = PointerTravel.DegreesPerPoint * GameSettings.LookSensitivity;
            drag.x += delta.x * k;
            if (!AllRound)
                drag.x = Mathf.Clamp(drag.x, -MaxYaw, MaxYaw);
            drag.y = Mathf.Clamp(drag.y - delta.y * k, -MaxPitch, MaxPitch);
        }

        static float Ease(float x) => x * x * (3f - 2f * x);

        void Apply()
        {
            float k = Ease(t);
            var eye = Vector3.Lerp(fromEye, toEye, k);
            var turn = Quaternion.Slerp(fromLook, toLook, k);
            var angles = turn.eulerAngles;
            float pitch = Mathf.Clamp(Mathf.DeltaAngle(0f, angles.x) + shown.y, -75f, 82f);
            // Breathing, the bus, a jolt.
            float sway = Mathf.Sin(time * 0.9f) * 0.22f;
            float roll = 0f;
            eye.y += Mathf.Sin(time * 1.1f) * 0.004f;
            if (Rumble > 0f)
            {
                eye.y += (Mathf.PerlinNoise(time * 7f, 0.3f) - 0.5f) * 0.014f * Rumble;
                roll += (Mathf.PerlinNoise(time * 1.3f, 3.7f) - 0.5f) * 1.6f * Rumble;
            }
            if (steps > 0 && t < 1f)
            {
                float stride = Mathf.Sin(t * Mathf.PI * steps), much = Mathf.Sqrt(Mathf.Sin(t * Mathf.PI));
                eye.y += (Mathf.Abs(stride) - 0.5f) * 0.055f * much;
                roll += stride * 1.3f * much;
            }
            if (shake > 0f)
            {
                eye.y += Mathf.Sin(time * 46f) * 0.03f * shake;
                roll += Mathf.Sin(time * 39f) * 1.4f * shake;
            }
            transform.SetPositionAndRotation(eye, Quaternion.Euler(pitch + sway, angles.y + shown.x, roll));
            Camera.fieldOfView = Mathf.Lerp(fromFov, toFov, k);
        }
    }
}
