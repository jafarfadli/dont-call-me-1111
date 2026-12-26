using System;
using System.Collections;
using System.IO;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Draws a view into a PNG and hands it to the player: a browser downloads it; elsewhere it goes to the
    /// "Pictures" folder beside the save, which opens.
    /// </summary>
    public class PictureFile : MonoBehaviour
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        static extern void DCM_DownloadPicture(string fileName, byte[] png, int length);
#endif

        public static string Folder => Path.Combine(Application.persistentDataPath, "Pictures");

        /// <summary>Saves <paramref name="view"/>, drawn at exactly this size with the fonts and styles of <paramref name="like"/>.</summary>
        public static void Save(VisualElement view, int width, int height, string fileName, PanelSettings like, Action done)
        {
            var job = new GameObject("PictureFile").AddComponent<PictureFile>();
            job.StartCoroutine(job.Draw(view, width, height, fileName, like, done));
        }

        IEnumerator Draw(VisualElement view, int width, int height, string fileName, PanelSettings like, Action done)
        {
            var picture = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
            var settings = Instantiate(like);
            settings.targetTexture = picture;
            settings.scaleMode = PanelScaleMode.ConstantPixelSize;
            settings.scale = 1f;
            settings.clearColor = true;
            var document = gameObject.AddComponent<UIDocument>();
            document.panelSettings = settings;
            document.rootVisualElement.AddToClassList("dcm-root");
            document.rootVisualElement.Add(view);
            // Styles, layout and the balancing of lines each take their frame; then the last frame's drawing is read.
            for (int i = 0; i < 6; i++)
                yield return null;

            var before = RenderTexture.active;
            RenderTexture.active = picture;
            var pixels = new Texture2D(width, height, TextureFormat.RGB24, false);
            pixels.ReadPixels(new Rect(0, 0, width, height), 0, 0, false);
            RenderTexture.active = before;
            byte[] png = pixels.EncodeToPNG();
            HandOver(fileName, png);

            Destroy(pixels);
            document.panelSettings = null;
            Destroy(settings);
            picture.Release();
            Destroy(picture);
            Destroy(gameObject);
            done?.Invoke();
        }

        static void HandOver(string fileName, byte[] png)
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            DCM_DownloadPicture(fileName, png, png.Length);
#else
            try
            {
                Directory.CreateDirectory(Folder);
                File.WriteAllBytes(Path.Combine(Folder, fileName), png);
                if (!Application.isBatchMode)
                    Application.OpenURL(new Uri(Folder).AbsoluteUri);
            }
            catch (Exception e)
            {
                Debug.LogWarning("[PictureFile] Could not save " + fileName + ": " + e.Message);
            }
#endif
        }
    }
}
