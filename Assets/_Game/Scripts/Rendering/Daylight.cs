using UnityEngine;

namespace DontCallMe.Rendering
{
    /// <summary>
    /// The light and the weather in the bedroom, a different one each day: a bright holiday, a golden afternoon,
    /// a day of rain, a clear cold one, and a low red sun on the last. Sits on the Room scene's "Lighting"; the
    /// day's director sets it before the first frame. A Training session keeps the scene's own light (Day 1's).
    /// </summary>
    public sealed class Daylight : MonoBehaviour
    {
        /// <summary>One day's light. Directions are where the light goes, in world space (the window is in the -X wall).</summary>
        struct Mood
        {
            public Vector3 sunDirection;
            public Color sun, fill, sky, side, ground;
            public float sunIntensity, fillIntensity;
            /// <summary>What is painted beyond the window, tinted.</summary>
            public Color outside;
            public float outsideBrightness;
            public bool rain;
            /// <summary>The desk lamp is on. Its new bulbs come on Wednesday evening, so never before Day 3.</summary>
            public bool lamp;
        }

        static readonly Mood[] Days =
        {
            // Day 0, Monday, a holiday: high sun, white walls.
            new Mood
            {
                sunDirection = new Vector3(0.62f, -0.78f, -0.42f), sun = new Color(1f, 0.93f, 0.8f), sunIntensity = 1.55f,
                fill = new Color(0.95f, 0.94f, 0.9f), fillIntensity = 0.6f,
                sky = new Color(0.6f, 0.64f, 0.72f), side = new Color(0.64f, 0.64f, 0.66f), ground = new Color(0.78f, 0.7f, 0.6f),
                outside = Color.white, outsideBrightness = 1.05f,
            },
            // Day 1, Tuesday: the golden afternoon the scene is built with.
            new Mood
            {
                sunDirection = new Vector3(0.78f, -0.55f, -0.3f), sun = new Color(1f, 0.8f, 0.56f), sunIntensity = 1.5f,
                fill = new Color(0.98f, 0.88f, 0.74f), fillIntensity = 0.55f,
                sky = new Color(0.52f, 0.53f, 0.62f), side = new Color(0.58f, 0.56f, 0.59f), ground = new Color(0.74f, 0.63f, 0.51f),
                outside = Color.white, outsideBrightness = 1f,
            },
            // Day 2, Wednesday: rain, a grey blue room. The light falls straight down, so none comes in by the window.
            new Mood
            {
                sunDirection = new Vector3(-0.25f, -1f, 0.1f), sun = new Color(0.75f, 0.82f, 0.95f), sunIntensity = 0.22f,
                fill = new Color(0.7f, 0.8f, 0.95f), fillIntensity = 0.42f,
                sky = new Color(0.44f, 0.5f, 0.62f), side = new Color(0.46f, 0.5f, 0.6f), ground = new Color(0.5f, 0.49f, 0.5f),
                outside = new Color(0.62f, 0.68f, 0.78f), outsideBrightness = 0.8f, rain = true,
            },
            // Day 3, Thursday: washed clean, cold and clear.
            new Mood
            {
                sunDirection = new Vector3(0.8f, -0.5f, -0.05f), sun = new Color(1f, 0.88f, 0.7f), sunIntensity = 1.5f,
                fill = new Color(0.86f, 0.92f, 1f), fillIntensity = 0.5f,
                sky = new Color(0.5f, 0.57f, 0.7f), side = new Color(0.55f, 0.58f, 0.66f), ground = new Color(0.7f, 0.64f, 0.58f),
                outside = new Color(0.93f, 0.98f, 1f), outsideBrightness = 1f,
            },
            // Day 4, Friday: a low red sun, and the lamp lit early.
            new Mood
            {
                sunDirection = new Vector3(0.9f, -0.3f, -0.24f), sun = new Color(1f, 0.58f, 0.34f), sunIntensity = 1.45f,
                fill = new Color(1f, 0.72f, 0.6f), fillIntensity = 0.45f,
                sky = new Color(0.45f, 0.42f, 0.58f), side = new Color(0.53f, 0.46f, 0.55f), ground = new Color(0.68f, 0.5f, 0.42f),
                outside = new Color(1f, 0.78f, 0.66f), outsideBrightness = 0.92f, lamp = true,
            },
        };

        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        static readonly int Brightness = Shader.PropertyToID("_Brightness");
        static readonly int StreakColor = Shader.PropertyToID("_StreakColor");

        [SerializeField] Light sun;
        [SerializeField] DCMLook look;
        [Tooltip("The dust that shows in the sunbeam.")]
        [SerializeField] GameObject dust;
        [Tooltip("The painted street and sky beyond the window.")]
        [SerializeField] Renderer[] outside;
        [Tooltip("The window's panes: in the rain the sun does not glint on them.")]
        [SerializeField] Renderer[] panes;
        [Tooltip("The desk lamp's light and its lit bulb.")]
        [SerializeField] GameObject lamp;
        [Tooltip("The sheets of rain outside the window and the drops on it.")]
        [SerializeField] GameObject rain;

        /// <summary>Whether it rains all day on this day of the run (the morning after Day 1 too).</summary>
        public static bool Rains(int day) => day >= 0 && day < Days.Length && Days[day].rain;

        /// <summary>The light and the weather of a day of the run.</summary>
        public void Set(int day)
        {
            var m = Days[Mathf.Clamp(day, 0, Days.Length - 1)];
            sun.color = m.sun;
            sun.intensity = m.sunIntensity;
            sun.transform.rotation = Quaternion.LookRotation(m.sunDirection.normalized, Vector3.up);
            look.Set(look.transform.forward, m.fill, m.fillIntensity);
            RenderSettings.ambientSkyColor = m.sky;
            RenderSettings.ambientEquatorColor = m.side;
            RenderSettings.ambientGroundColor = m.ground;
            var block = new MaterialPropertyBlock();
            foreach (var r in outside)
            {
                if (r == null)
                    continue;
                r.GetPropertyBlock(block);
                block.SetColor(BaseColor, m.outside);
                block.SetFloat(Brightness, m.outsideBrightness);
                r.SetPropertyBlock(block);
            }
            foreach (var r in panes)
            {
                if (r == null)
                    continue;
                r.GetPropertyBlock(block);
                block.SetColor(StreakColor, m.rain ? new Color(0.75f, 0.84f, 1f, 0.12f) : r.sharedMaterial.GetColor(StreakColor));
                r.SetPropertyBlock(block);
            }
            if (dust != null)
                dust.SetActive(!m.rain);
            if (rain != null)
                rain.SetActive(m.rain);
            if (lamp != null)
                lamp.SetActive(m.lamp);
        }

#if UNITY_EDITOR
        /// <summary>The scene builder's way in.</summary>
        public void Wire(Light theSun, DCMLook theLook, GameObject theDust, Renderer[] theOutside, Renderer[] thePanes, GameObject theLamp, GameObject theRain)
        {
            sun = theSun;
            look = theLook;
            dust = theDust;
            outside = theOutside;
            panes = thePanes;
            lamp = theLamp;
            rain = theRain;
        }
#endif
    }
}
