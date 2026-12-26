using System;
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
    public static class PictureFile
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        static extern void DCM_DownloadPicture(string fileName, byte[] png, int length);
#endif

        public static string Folder => Path.Combine(Application.persistentDataPath, "Pictures");

        /// <summary>
        /// Saves <paramref name="view"/>, drawn at exactly this size with the fonts and styles of <paramref name="like"/>;
        /// then <paramref name="done"/>, with false when the file could not be written.
        /// </summary>
        public static void Save(VisualElement view, int width, int height, string fileName, PanelSettings like, Action<bool> done)
        {
            ViewPicture.Draw(view, width, height, 1f, like, picture =>
            {
                var before = RenderTexture.active;
                RenderTexture.active = picture;
                var pixels = new Texture2D(width, height, TextureFormat.RGB24, false);
                pixels.ReadPixels(new Rect(0, 0, width, height), 0, 0, false);
                RenderTexture.active = before;
                byte[] png = pixels.EncodeToPNG();
                UnityEngine.Object.Destroy(pixels);
                done(HandOver(fileName, png));
            });
        }

        static bool HandOver(string fileName, byte[] png)
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            DCM_DownloadPicture(fileName, png, png.Length);
            return true;
#else
            try
            {
                Directory.CreateDirectory(Folder);
                File.WriteAllBytes(Path.Combine(Folder, fileName), png);
                if (!Application.isBatchMode)
                    Application.OpenURL(new Uri(Folder).AbsoluteUri);
                return true;
            }
            catch (Exception e)
            {
                Debug.LogWarning("[PictureFile] Could not save " + fileName + ": " + e.Message);
                return false;
            }
#endif
        }
    }
}
