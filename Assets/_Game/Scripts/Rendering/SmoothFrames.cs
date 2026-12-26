using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace DontCallMe.Rendering
{
    /// <summary>
    /// Keeps the game moving on slow machines. The 3D picture is what costs: every pixel goes through the toon
    /// light, the contact shadows and the ink lines. So it is drawn with fewer pixels and stretched when frames
    /// take too long, a step at a time and only as far as it helps, and with more again when there is room.
    /// Phone, papers and all other text are drawn on top at the screen's full size and always stay sharp.
    /// Runs in players only; the editor shows the picture as it was made.
    /// </summary>
    public class SmoothFrames : MonoBehaviour
    {
        /// <summary>The picture is never drawn with more lines than this: a 4K or Retina screen shows no difference.</summary>
        const float MostLines = 1440f;
        /// <summary>The picture's height at each step, as a part of the full one.</summary>
        static readonly float[] Steps = { 1f, 0.84f, 0.7f, 0.58f, 0.47f };

        /// <summary>Longer than this on average (milliseconds) and the picture gets smaller; a bigger one is kept only below the second.</summary>
        const float Slow = 22.5f, Good = 20.3f;
        /// <summary>A browser that saves power shows 30 frames a second at most: none of its frames is longer than this.</summary>
        const float Thirty = 36f;
        /// <summary>A step down that leaves frames longer than this part of what they were did not help.</summary>
        const float Helped = 0.88f;
        /// <summary>One measurement, and the wait after a scene starts or the size changes, in seconds.</summary>
        const float Window = 1.5f, Settle = 0.4f, SceneSettle = 2f;
        /// <summary>A longer frame than this is something loading, not the picture (seconds), unless this many come in a row.</summary>
        const float Hitch = 0.15f;
        const int Hitches = 4;
        /// <summary>Of one measurement, this part may be left out: frames this many times longer than its middle one.</summary>
        const float Few = 0.1f, FarLonger = 2.5f;
        /// <summary>The full picture's last look ends after this long when it is plainly slower (seconds).</summary>
        const float Glance = 0.5f;

        enum Mode { Watching, TryingLess, TryingFull, TryingMore }

        UniversalRenderPipelineAsset pipeline;
        Mode mode;
        int step;
        /// <summary>The step and frame time (milliseconds) before the step being tried.</summary>
        int from;
        float before;
        /// <summary>No step further than this in this scene: a smaller picture did not help.</summary>
        int floor = Steps.Length - 1;
        /// <summary>The full picture has had its last look in this scene.</summary>
        bool looked;
        /// <summary>30 frames a second is all there is here, whatever is drawn. Kept from scene to scene.</summary>
        bool thirty;
        float waitUntil;
        float smoothSince;
        /// <summary>How long frames must be fine before a bigger picture is tried again; doubles each time that fails, at once or later.</summary>
        float patience = 12f;
        /// <summary>The picture has been made bigger in this scene and is still so.</summary>
        bool raised;
        /// <summary>The measurement being taken: how long it has run (seconds) and its frames (milliseconds).</summary>
        float time;
        readonly float[] times = new float[512];
        int frames;
        int hitches;
        int height;

        public static SmoothFrames Current { get; private set; }
        public int Step => step;
        /// <summary>The last measurement: a usual frame in milliseconds.</summary>
        public float FrameTime { get; private set; }

#if !UNITY_EDITOR
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Create()
        {
            var go = new GameObject("SmoothFrames") { hideFlags = HideFlags.HideInHierarchy };
            DontDestroyOnLoad(go);
            Current = go.AddComponent<SmoothFrames>();
        }
#endif

        void Awake()
        {
            pipeline = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            SceneManager.sceneLoaded += OnScene;
            Wait(SceneSettle);
            Apply();
        }

        void OnDestroy() => SceneManager.sceneLoaded -= OnScene;

        void OnScene(Scene scene, LoadSceneMode how)
        {
            // Another place, another cost: what did not help there may help here.
            mode = Mode.Watching;
            floor = Steps.Length - 1;
            looked = false;
            patience = 12f;
            raised = false;
            Wait(SceneSettle);
        }

        void Wait(float seconds)
        {
            waitUntil = Time.unscaledTime + seconds;
            smoothSince = waitUntil;
            time = 0f;
            frames = 0;
            hitches = 0;
        }

        void Update()
        {
            if (pipeline == null)
                return;
            if (Screen.height != height)
            {
                Apply();
                Wait(Settle);
            }
            float dt = Time.unscaledDeltaTime;
            if (Time.unscaledTime < waitUntil)
                return;
            hitches = dt > Hitch ? hitches + 1 : 0;
            if (hitches > 0 && hitches < Hitches)
                return;
            time += dt;
            times[frames++] = dt * 1000f;
            bool enough = time >= Window || frames == times.Length
                || mode == Mode.TryingFull && time >= Glance && time / frames * 1000f * Helped > before;
            if (!enough)
                return;
            FrameTime = Usual();
            time = 0f;
            frames = 0;
            Judge(FrameTime);
        }

        /// <summary>
        /// The average frame, without the few that are far longer than the others: something was loading then, and no
        /// smaller picture makes that faster.
        /// </summary>
        float Usual()
        {
            System.Array.Sort(times, 0, frames);
            float most = times[frames / 2] * FarLonger;
            int counted = frames;
            for (int spare = (int)(frames * Few); spare > 0 && times[counted - 1] > most; spare--)
                counted--;
            float sum = 0f;
            for (int i = 0; i < counted; i++)
                sum += times[i];
            return sum / counted;
        }

        void Judge(float ms)
        {
            switch (mode)
            {
                case Mode.TryingLess when ms > before * Helped:
                    if (from == 0 && step < floor && AboutThirty(ms))
                    {
                        // Every other frame of the display, before and after: a picture that is still a little too
                        // much looks just like a browser that shows no more than that. The smallest one tells.
                        Set(floor);
                        return;
                    }
                    // The picture is not what takes the time here: back to how it was, and no smaller again.
                    floor = from;
                    thirty |= from == 0 && AboutThirty(ms);
                    LastLook(from, before);
                    return;
                case Mode.TryingFull:
                    mode = Mode.Watching;
                    if (ms * Helped > before)
                    {
                        Set(from);
                        return;
                    }
                    floor = 0;
                    thirty |= AboutThirty(ms);
                    return;
                case Mode.TryingMore when ms > Good:
                    Set(from);
                    mode = Mode.Watching;
                    patience *= 2f;
                    return;
                case Mode.TryingMore:
                    raised = true;
                    break;
            }
            mode = Mode.Watching;
            if (ms < Good)
                thirty = false;
            if (ms > (thirty ? Thirty : Slow))
            {
                smoothSince = Time.unscaledTime;
                if (step >= floor)
                {
                    if (!looked)
                        LastLook(step, ms);
                    return;
                }
                if (raised)
                {
                    // The bigger picture did not last: a machine on the edge must not go up and down for ever.
                    raised = false;
                    patience *= 2f;
                }
                before = ms;
                from = step;
                mode = Mode.TryingLess;
                // Two steps at once: with the display's rhythm in between, one step may not show.
                Set(Mathf.Min(step + 2, floor));
            }
            else if (step > 0 && Time.unscaledTime - smoothSince > patience)
            {
                from = step;
                mode = Mode.TryingMore;
                Set(step - 1);
            }
        }

        static bool AboutThirty(float ms) => ms > Thirty * 0.85f && ms < Thirty;

        /// <summary>
        /// The picture will get no smaller than this. But an earlier step may only have seemed to help, because something
        /// else was slow when the bigger picture was measured. So the full one is looked at once more, and stays unless
        /// it is really slower.
        /// </summary>
        void LastLook(int at, float ms)
        {
            looked = true;
            from = at;
            before = ms;
            mode = at == 0 ? Mode.Watching : Mode.TryingFull;
            Set(0);
        }

        void Set(int to)
        {
            step = to;
            Apply();
            Wait(Settle);
        }

        void Apply()
        {
            height = Screen.height;
            if (pipeline != null)
                pipeline.renderScale = Mathf.Min(1f, MostLines / Mathf.Max(1, height)) * Steps[step];
        }
    }
}
