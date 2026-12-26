using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Flow;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Gameplay
{
    /// <summary>
    /// The things in the room that are no evidence: the posters, the mirror, the cat. Resting the pointer on one brings
    /// up its name, a click says what Jiwoo thinks of it (<see cref="RoomWords"/>), and the cat purrs. What is under the
    /// pointer is looked up on the furniture's own triangles: a thing counts where it is seen, and what stands in front
    /// of it hides it. Only a day's room has them; Training leaves no time to look around.
    /// </summary>
    public class RoomThings : MonoBehaviour
    {
        /// <summary>The pointer has to rest this long before a name comes up, so names do not flicker by on its way (seconds).</summary>
        const float Rest = 0.3f;
        /// <summary>How often what is under the pointer is looked up while a name can be shown (seconds).</summary>
        const float Every = 0.1f;

        struct Part
        {
            public Bounds box;
            public Transform at;
            public Mesh mesh;
            public RoomWords.Thing thing;
        }

        readonly List<Part> parts = new List<Part>();
        readonly Dictionary<Mesh, (Vector3[] corners, int[] triangles)> shapes = new Dictionary<Mesh, (Vector3[], int[])>();
        readonly List<(float at, int part)> along = new List<(float, int)>();
        readonly Dictionary<string, int> clicks = new Dictionary<string, int>();

        UIManager ui;
        int day;
        RoomWords.Thing under;
        Ray last;
        float still, due;

        /// <summary>Looks through the room once for everything there is to see.</summary>
        public void Begin(UIManager ui, int day)
        {
            this.ui = ui;
            this.day = day;
            foreach (var root in gameObject.scene.GetRootGameObjects())
                foreach (var part in root.GetComponentsInChildren<MeshRenderer>())
                {
                    // The room as it was built: not the pieces MergeStatics has made of it, not the rain.
                    if (part.gameObject.hideFlags != HideFlags.None || part.name.StartsWith("Rain") ||
                        !part.TryGetComponent<MeshFilter>(out var filter) || filter.sharedMesh == null || !filter.sharedMesh.isReadable)
                        continue;
                    parts.Add(new Part { box = Box(filter.sharedMesh.bounds, part.transform.localToWorldMatrix), at = part.transform, mesh = filter.sharedMesh, thing = Owner(part.transform) });
                }
        }

        /// <summary>A part's box in the room (not Renderer.bounds: most parts do not draw themselves any more).</summary>
        static Bounds Box(Bounds own, Matrix4x4 toWorld)
        {
            Vector3 half = own.extents, x = toWorld.MultiplyVector(new Vector3(half.x, 0f, 0f)), y = toWorld.MultiplyVector(new Vector3(0f, half.y, 0f)),
                    z = toWorld.MultiplyVector(new Vector3(0f, 0f, half.z));
            return new Bounds(toWorld.MultiplyPoint3x4(own.center), 2f * new Vector3(
                Mathf.Abs(x.x) + Mathf.Abs(y.x) + Mathf.Abs(z.x), Mathf.Abs(x.y) + Mathf.Abs(y.y) + Mathf.Abs(z.y), Mathf.Abs(x.z) + Mathf.Abs(y.z) + Mathf.Abs(z.z)));
        }

        static RoomWords.Thing Owner(Transform part)
        {
            for (var t = part; t != null; t = t.parent)
                if (RoomWords.For(t.name) is { } thing)
                    return thing;
            return null;
        }

        /// <summary>
        /// Every frame the pointer is over the room and over no evidence: the thing whose name to show, or null.
        /// </summary>
        public RoomWords.Thing Point(Ray ray, bool click)
        {
            bool moved = (ray.direction - last.direction).sqrMagnitude > 1e-7f || (ray.origin - last.origin).sqrMagnitude > 1e-7f;
            last = ray;
            still = moved ? 0f : still + Time.unscaledDeltaTime;
            due -= Time.unscaledDeltaTime;
            if (click)
            {
                under = Under(ray);
                if (under != null)
                    Say(under);
            }
            else if (due <= 0f && (under != null || still >= Rest))
            {
                due = Every;
                under = Under(ray);
            }
            return under;
        }

        /// <summary>The pointer is somewhere else: the next name waits for it to rest again.</summary>
        public void Leave()
        {
            under = null;
            still = 0f;
        }

        /// <summary>Jiwoo says something about it: another thing every click.</summary>
        public void Say(RoomWords.Thing thing)
        {
            clicks.TryGetValue(thing.id, out int click);
            clicks[thing.id] = click + 1;
            string words = thing.Words(day, click);
            if (words == null)
                return;
            ui.Think(words);
            if (thing.id == "cat")
                foreach (var cat in FindObjectsByType<RoomCat>())
                    cat.Pet();
            PlaytestLog.Log("thing", thing.id);
        }

        /// <summary>The boxes of all the parts that belong to a thing: none when the room does not have it.</summary>
        public List<Bounds> BoxesOf(RoomWords.Thing thing)
        {
            var boxes = new List<Bounds>();
            foreach (var part in parts)
                if (part.thing == thing)
                    boxes.Add(part.box);
            return boxes;
        }

        /// <summary>What the first surface along the ray belongs to; null for a wall, the desk or anything without words.</summary>
        public RoomWords.Thing Under(Ray ray)
        {
            along.Clear();
            for (int i = 0; i < parts.Count; i++)
                if (parts[i].box.IntersectRay(ray, out float at))
                    along.Add((at, i));
            along.Sort((a, b) => a.at.CompareTo(b.at));
            float nearest = float.MaxValue;
            RoomWords.Thing first = null;
            foreach (var (at, i) in along)
            {
                // Everything from here on begins behind what was hit already.
                if (at >= nearest)
                    break;
                float d = Distance(parts[i], ray);
                if (d >= nearest)
                    continue;
                nearest = d;
                first = parts[i].thing;
            }
            return first;
        }

        /// <summary>How far along the ray it meets the part's surface, from either side; infinite when it does not.</summary>
        float Distance(Part part, Ray ray)
        {
            if (!shapes.TryGetValue(part.mesh, out var shape))
                shapes[part.mesh] = shape = (part.mesh.vertices, part.mesh.triangles);
            // In the part's own space, not brought to length one: distances stay the world's.
            Vector3 o = part.at.InverseTransformPoint(ray.origin), d = part.at.InverseTransformVector(ray.direction);
            var v = shape.corners;
            var t = shape.triangles;
            float nearest = float.PositiveInfinity;
            for (int i = 0; i < t.Length; i += 3)
            {
                Vector3 a = v[t[i]], e1 = v[t[i + 1]] - a, e2 = v[t[i + 2]] - a;
                var p = Vector3.Cross(d, e2);
                float det = Vector3.Dot(e1, p);
                if (det > -1e-12f && det < 1e-12f)
                    continue;
                float inv = 1f / det;
                var s = o - a;
                float u = Vector3.Dot(s, p) * inv;
                if (u < 0f || u > 1f)
                    continue;
                var q = Vector3.Cross(s, e1);
                float w = Vector3.Dot(d, q) * inv;
                if (w < 0f || u + w > 1f)
                    continue;
                float at = Vector3.Dot(e2, q) * inv;
                if (at > 0.01f && at < nearest)
                    nearest = at;
            }
            return nearest;
        }
    }
}
