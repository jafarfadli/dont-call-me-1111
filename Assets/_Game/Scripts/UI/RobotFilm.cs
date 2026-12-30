#if UNITY_EDITOR
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using Unity.Collections;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;
using Debug = UnityEngine.Debug;

namespace DontCallMe.UI
{
    /// <summary>
    /// Development tool: films what <see cref="PlayRobot"/> plays, the 3D picture with the panels over it and the
    /// game's own sound. Every frame of the film is the same step of game time however long it takes to draw: Unity's
    /// time, its audio (<see cref="AudioRenderer"/>) and the panels' clock all follow the film's.
    /// Needs ffmpeg (-robotFfmpeg, set by Tools/Robot/robot.sh).
    /// </summary>
    [DefaultExecutionOrder(-10000)]
    public class RobotFilm : MonoBehaviour
    {
        const string OverShader = "Assets/_Game/Scripts/Editor/Tools/RobotOver.shader";
        const string ArrowPicture = "Assets/_Game/Scripts/Editor/Tools/RobotPointer.png";

        public static RobotFilm Current { get; private set; }

        string file, ffmpeg;
        int rate, frames;
        double panelsFrom, cutAt;
        RenderTexture panels, picture;
        Texture2D frame;
        Material over;
        Process encoder;
        Stream pictures, sound;
        object clockedPanel;

        /// <summary>Seconds of film so far.</summary>
        public float Clock => frames / (float)rate;

        /// <summary>Where the mouse is, in the film's pixels from the top left; none is drawn without it, nor for one that rests.</summary>
        public Func<Vector2> Pointer;
        Texture2D arrow;
        Vector2 pointed;
        float pointedAt;
        /// <summary>A mouse that has not moved for this many seconds fades out: it would stand in the middle of the picture.</summary>
        const float PointerRest = 1f, PointerFade = 0.25f;

        /// <summary>Starts filming into <paramref name="path"/> (an .mp4); <paramref name="ui"/> is the picture the panels draw into.</summary>
        public static RobotFilm Roll(string path, RenderTexture ui, int framesPerSecond, string ffmpegPath)
        {
            var film = new GameObject("RobotFilm").AddComponent<RobotFilm>();
            DontDestroyOnLoad(film.gameObject);
            film.file = path;
            film.panels = ui;
            film.rate = framesPerSecond;
            film.ffmpeg = ffmpegPath;
            film.Begin();
            return film;
        }

        void Begin()
        {
            Current = this;
            picture = new RenderTexture(panels.width, panels.height, 24, RenderTextureFormat.ARGB32);
            frame = new Texture2D(panels.width, panels.height, TextureFormat.RGBA32, false);
            over = new Material(AssetDatabase.LoadAssetAtPath<Shader>(OverShader));
            arrow = AssetDatabase.LoadAssetAtPath<Texture2D>(ArrowPicture);
            encoder = Process.Start(new ProcessStartInfo(ffmpeg,
                $"-y -loglevel error -f rawvideo -pixel_format rgba -video_size {panels.width}x{panels.height} -framerate {rate} -i - " +
                $"-vf vflip -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p \"{file}.video.mp4\"")
            {
                UseShellExecute = false,
                RedirectStandardInput = true,
            });
            pictures = encoder.StandardInput.BaseStream;
            sound = File.Create(file + ".f32");
            panelsFrom = Time.realtimeSinceStartupAsDouble;
            Time.captureFramerate = rate;
            AudioRenderer.Start();
        }

        /// <summary>First thing in a frame: the last one is finished, the panels are drawn, and its sound is due.</summary>
        void Update()
        {
            KeepTime();
            var before = RenderTexture.active;
            var cam = Camera.main;
            if (cam != null)
            {
                // The game asks the camera what is under the mouse: it must have the film's shape at all times.
                cam.aspect = picture.width / (float)picture.height;
                var target = cam.targetTexture;
                cam.targetTexture = picture;
                cam.Render();
                cam.targetTexture = target;
            }
            else
            {
                RenderTexture.active = picture;
                GL.Clear(true, true, Color.black);
            }
            Graphics.Blit(panels, picture, over);
            RenderTexture.active = picture;
            if (Pointer != null && arrow != null)
            {
                var at = Pointer();
                if (at != pointed)
                    pointedAt = Clock;
                pointed = at;
                float seen = 1f - Mathf.Clamp01((Clock - pointedAt - PointerRest) / PointerFade), size = picture.height / 24f;
                GL.PushMatrix();
                GL.LoadPixelMatrix(0, picture.width, picture.height, 0);
                // Half grey is this function's white.
                Graphics.DrawTexture(new Rect(at.x - size * 0.09f, at.y - size * 0.05f, size, size), arrow, new Rect(0f, 0f, 1f, 1f), 0, 0, 0, 0,
                    new Color(0.5f, 0.5f, 0.5f, 0.5f * seen));
                GL.PopMatrix();
            }
            frame.ReadPixels(new Rect(0, 0, picture.width, picture.height), 0, 0, false);
            RenderTexture.active = before;
            pictures.Write(frame.GetRawTextureData());

            int samples = AudioRenderer.GetSampleCountForCaptureFrame();
            using (var heard = new NativeArray<float>(samples * 2, Allocator.Temp))
            {
                AudioRenderer.Render(heard);
                sound.Write(heard.Reinterpret<byte>(sizeof(float)).ToArray());
            }
            frames++;
        }

        /// <summary>The panels' transitions and schedules run on the clock on the wall: give them the film's (after the cut it runs on by itself).</summary>
        void KeepTime()
        {
            var panel = FindAnyObjectByType<UIDocument>()?.rootVisualElement?.panel;
            if (panel == null || ReferenceEquals(panel, clockedPanel))
                return;
            clockedPanel = panel;
            SetClock(panel, nameof(PanelClock));
        }

        double PanelClock() => panelsFrom + frames / (double)rate + (cutAt > 0 ? Time.realtimeSinceStartupAsDouble - cutAt : 0);

        void SetClock(object panel, string method)
        {
            for (var type = panel.GetType(); type != null; type = type.BaseType)
            {
                var clock = type.GetProperty("TimeSinceStartupFunc", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.DeclaredOnly);
                if (clock == null)
                    continue;
                clock.SetValue(panel, Delegate.CreateDelegate(clock.PropertyType, this, method));
                return;
            }
            Debug.LogError("[RobotFilm] This version of UI Toolkit keeps its clock somewhere else: the panels will move at the wrong speed.");
        }

        /// <summary>Ends the film and puts its picture and sound together.</summary>
        public void Cut()
        {
            AudioRenderer.Stop();
            Time.captureFramerate = 0;
            cutAt = Time.realtimeSinceStartupAsDouble;
            pictures.Close();
            sound.Close();
            encoder.WaitForExit();
            Run($"-y -loglevel error -i \"{file}.video.mp4\" -f f32le -ar {AudioSettings.outputSampleRate} -ac 2 -i \"{file}.f32\" " +
                $"-c:v copy -c:a aac -b:a 256k -movflags +faststart \"{file}\"");
            Run($"-y -loglevel error -f f32le -ar {AudioSettings.outputSampleRate} -ac 2 -i \"{file}.f32\" \"{Path.ChangeExtension(file, ".wav")}\"");
            File.Delete(file + ".video.mp4");
            File.Delete(file + ".f32");
            Debug.Log($"[PlayRobot] {frames} frames of film ({Clock:0.0} s) in {file}");
            Current = null;
            Destroy(gameObject);
        }

        void Run(string arguments)
        {
            using (var job = Process.Start(new ProcessStartInfo(ffmpeg, arguments) { UseShellExecute = false }))
                job.WaitForExit();
        }
    }
}
#endif
