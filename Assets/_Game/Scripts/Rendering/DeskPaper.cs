using DontCallMe.Data;
using UnityEngine;

namespace DontCallMe.Rendering
{
    /// <summary>The folded Seoul Daily on the desk.</summary>
    public static class DeskPaper
    {
        /// <summary>
        /// Lays an issue's print on the desk. It is fetched first; until then, and when it cannot be had, the room's
        /// own front page (Day 1's, in English) lies there. Nothing happens once the owner is gone: by then the
        /// desk may belong to another day.
        /// </summary>
        public static void Show(string issue, Object owner)
        {
            if (string.IsNullOrEmpty(issue))
                return;
            Streamed.Picture($"Papers/{issue}.jpg", print =>
            {
                var paper = print != null && owner != null ? GameObject.Find("INT_Newspaper") : null;
                if (paper == null)
                    return;
                print.wrapMode = TextureWrapMode.Clamp;
                print.filterMode = FilterMode.Trilinear;
                print.anisoLevel = 4;
                foreach (var r in paper.GetComponentsInChildren<Renderer>())
                {
                    if (r.name != "News_Front")
                        continue;
                    var block = new MaterialPropertyBlock();
                    r.GetPropertyBlock(block);
                    block.SetTexture("_BaseMap", print);
                    r.SetPropertyBlock(block);
                }
            });
        }
    }
}
