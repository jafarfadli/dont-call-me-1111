using System;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Rendering;
using UnityEditor;
using UnityEngine;

namespace DontCallMe.Editor.Art
{
    /// <summary>
    /// Tells <see cref="MergeStatics"/> which parts of a set stand still and may be joined when the game runs.
    /// The art pipelines call <see cref="Fill"/> as they build a prefab; Tools → Don't Call Me → Art → List Still
    /// Furniture does it again for the prefabs as they are.
    /// </summary>
    public static class MergePipeline
    {
        /// <param name="moves">Things (with all that hangs under them) that move or change while the game runs.</param>
        /// <param name="hour">For things that are switched on and off, what they are switched on with (null: always there).
        /// Parts of the same hour are joined, and hang under the first thing of that hour.</param>
        public static void Fill(GameObject set, Func<Transform, bool> moves = null, Func<Transform, string> hour = null)
        {
            var groups = new Dictionary<string, (Transform under, List<MeshRenderer> parts)> { [""] = (set.transform, new List<MeshRenderer>()) };
            foreach (var part in set.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (part.sharedMaterials.Any(m => m == null || m.shader.name != "DontCallMe/Toon"))
                    continue;
                string key = "";
                Transform under = null;
                bool still = true;
                for (var t = part.transform; t != null && t != set.transform; t = t.parent)
                {
                    still &= moves == null || !moves(t);
                    string h = key.Length == 0 ? hour?.Invoke(t) : null;
                    if (h == null)
                        continue;
                    key = h;
                    under = t;
                }
                if (!still)
                    continue;
                if (!groups.ContainsKey(key))
                    groups[key] = (under, new List<MeshRenderer>());
                groups[key].parts.Add(part);
            }
            var merge = set.TryGetComponent<MergeStatics>(out var existing) ? existing : set.AddComponent<MergeStatics>();
            merge.Set(groups.Values.Select(g => new MergeStatics.Group { under = g.under, parts = g.parts.ToArray() }).ToArray(), Shader.Find("DontCallMe/InkShape"));
            Debug.Log($"[MergePipeline] {set.name}: {string.Join(", ", groups.Select(g => $"{g.Value.parts.Count} {(g.Key.Length == 0 ? "always" : g.Key)}"))}");
        }

        [MenuItem("Tools/Don't Call Me/Art/List Still Furniture")]
        public static void Refresh()
        {
            RoomArtPipeline.MakeReadable(RoomArtPipeline.ModelPath);
            Refresh(RoomArtPipeline.PrefabPath, set => Fill(set));
            Story.StoryPipeline.RefreshStills();
            AssetDatabase.SaveAssets();
        }

        internal static void Refresh(string prefab, Action<GameObject> fill)
        {
            using (var scope = new PrefabUtility.EditPrefabContentsScope(prefab))
                fill(scope.prefabContentsRoot);
        }
    }
}
