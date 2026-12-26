#if UNITY_EDITOR
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// "store": what the store page's cover and the picture behind its Run button are put together from
    /// (Tools/Robot/store.py): the title's room without the menu, and the ringing phone by itself with nothing behind it.
    /// </summary>
    public partial class PlayRobot
    {
        IEnumerator Store()
        {
            yield return Home();
            yield return Wait(3f);
            foreach (string piece in new[] { "title-screen__left", "title-screen__shade", "title-corner", "fader" })
                Root.panel.visualTree.Query(className: piece).ForEach(e => e.style.display = DisplayStyle.None);
            var phone = Root.Q(className: "title-phone");
            // Whole and as large as the picture allows, so that its letters stay sharp.
            phone.style.scale = new Scale(Vector2.one * 1.12f);
            phone.style.rotate = new Rotate(9f);
            phone.style.right = 420;
            phone.style.top = 90;
            yield return Wait(1.5f);
            var alone = new Texture2D(width, height, TextureFormat.RGBA32, false);
            Read(uiPicture, alone);
            File.WriteAllBytes(Path.Combine(folder, "phone.png"), alone.EncodeToPNG());
            Destroy(alone);
            phone.style.display = DisplayStyle.None;
            yield return Shot("room", 1f);
        }
    }
}
#endif
