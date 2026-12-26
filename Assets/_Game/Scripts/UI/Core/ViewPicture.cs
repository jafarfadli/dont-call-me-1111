using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>Draws a view into a texture, once, with the fonts and styles of the game's own panel.</summary>
    public class ViewPicture : MonoBehaviour
    {
        /// <param name="width">In the view's own points; the picture is <paramref name="scale"/> times as large.</param>
        /// <param name="like">The panel whose theme and text settings it uses.</param>
        /// <param name="drawn">Gets the picture, which is gone when this returns.</param>
        public static void Draw(VisualElement view, int width, int height, float scale, PanelSettings like, Action<RenderTexture> drawn)
        {
            var job = new GameObject("ViewPicture").AddComponent<ViewPicture>();
            job.StartCoroutine(job.Run(view, Mathf.RoundToInt(width * scale), Mathf.RoundToInt(height * scale), scale, like, drawn));
        }

        IEnumerator Run(VisualElement view, int width, int height, float scale, PanelSettings like, Action<RenderTexture> drawn)
        {
            var picture = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
            var settings = Instantiate(like);
            settings.targetTexture = picture;
            settings.scaleMode = PanelScaleMode.ConstantPixelSize;
            settings.scale = scale;
            settings.clearColor = true;
            var document = gameObject.AddComponent<UIDocument>();
            document.panelSettings = settings;
            document.rootVisualElement.AddToClassList("dcm-root");
            document.rootVisualElement.Add(view);
            // Styles, layout, the balancing of lines and a list's way to its end each take their frame, or a moment.
            float until = Time.realtimeSinceStartup + 0.08f;
            for (int i = 0; i < 6 || Time.realtimeSinceStartup < until; i++)
                yield return null;
            // The last of those frames' drawing.
            drawn(picture);
            document.panelSettings = null;
            Destroy(settings);
            picture.Release();
            Destroy(picture);
            Destroy(gameObject);
        }
    }
}
