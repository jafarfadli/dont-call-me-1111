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
        /// <summary>A step down that leaves frames longer than this part of what they were did not help.</summary>
        const float Helped = 0.88f;
        /// <summary>One measurement, and the wait after a scene starts or the size changes, in seconds.</summary>
        const float Window = 1.5f, Settle = 0.4f, SceneSettle = 2f;
        /// <summary>A longer frame than this is something loading, not the picture (seconds), unless this many come in a row.</summary>
        const float Hitch = 0.15f;
        const int Hitches = 4;

        enum Mode { Watching, TryingLess, TryingMore, Off }

        UniversalRenderPipelineAsset pipeline;
        Mode mode;
        int step;
        /// <summary>The step and frame time before the step being tried.</summary>
        int from;
        float before;
        float waitUntil;
        float smoothSince;
        /// <summary>How long frames must be fine before a bigger picture is tried again; doubles each time that fails, at once or later.</summary>
        float patience = 12f;
        /// <summary>The picture has been made bigger in this scene and is still so.</summary>
        bool raised;
        float time;
        int frames;
        int hitches;
        int height;

        public static SmoothFrames Current { get; private set; }
        public int Step => step;
        /// <summary>The last measurement: an average frame in milliseconds.</summary>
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
            if (mode == Mode.Off || Time.unscaledTime < waitUntil)
                return;
            hitches = dt > Hitch ? hitches + 1 : 0;
            if (hitches > 0 && hitches < Hitches)
                return;
            time += dt;
            frames++;
            if (time < Window)
                return;
            FrameTime = time / frames * 1000f;
            time = 0f;
            frames = 0;
            Judge(FrameTime);
        }

        void Judge(float ms)
        {
            switch (mode)
            {
                case Mode.TryingLess when ms > before * Helped:
                    // The picture is not what takes the time here: back to how it was, and leave it.
                    Set(from);
                    mode = Mode.Off;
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
            if (ms > Slow)
            {
                smoothSince = Time.unscaledTime;
                if (step == Steps.Length - 1)
                    return;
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
                Set(Mathf.Min(step + 2, Steps.Length - 1));
            }
            else if (step > 0 && Time.unscaledTime - smoothSince > patience)
            {
                from = step;
                mode = Mode.TryingMore;
                Set(step - 1);
            }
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
