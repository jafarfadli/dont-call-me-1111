using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Jiwoo's ballpoint ring round something circled for the case notebook. It is drawn for the size of the thing itself, so it
    /// runs at the same small distance from the text whether that is one row or a whole card. No two rings are alike, and a new
    /// one goes on in one stroke of the pen, thin where the pen lands and lifts.
    /// </summary>
    public class InkRing : VisualElement
    {
        /// <summary>How far beside and above the thing the pen runs, in panel units.</summary>
        const float Beside = 9f, Above = 6f;

        /// <summary>The loop closes over its own start and ends this much farther out.</summary>
        const float Overlap = 0.1f, LongestOverlap = 110f, Drift = 6f;

        /// <summary>How far out the hand may stray from its way, with the line's own width: the page needs that much room.</summary>
        const float Stray = 14f;

        /// <summary>The line at its thinnest and its heaviest, and the soft edge on either side of it.</summary>
        const float Thin = 2.6f, Heavy = 5.4f, Soft = 1f;

        static readonly Color32 Ink = new Color32(38, 66, 150, 255);

        /// <summary>The hand's own way of drawing this ring: 0 to 1 each.</summary>
        readonly float[] hand = new float[12];

        /// <summary>How much of the loop is on the paper.</summary>
        float drawn = 1f;
        IVisualElementScheduledItem pen;

        /// <summary>Where the ink is, in the ring's own space (the thing's box is at the origin).</summary>
        public Rect Inked { get; private set; }

        readonly List<Vector2> loop = new List<Vector2>();
        readonly List<Vector2> rough = new List<Vector2>();

        /// <param name="seed">The same seed draws the same ring.</param>
        public InkRing(string seed)
        {
            AddToClassList("ink-ring");
            pickingMode = PickingMode.Ignore;
            uint h = 2166136261;
            foreach (char c in seed ?? "")
                h = (h ^ c) * 16777619;
            for (int i = 0; i < hand.Length; i++)
            {
                h = h * 1664525 + 1013904223;
                hand[i] = (h >> 8) / (float)0xFFFFFF;
            }
            generateVisualContent += Paint;
        }

        /// <summary>The whole ring, at once.</summary>
        public void Show()
        {
            pen?.Pause();
            pen = null;
            drawn = 1f;
            MarkDirtyRepaint();
        }

        /// <summary>The pen goes round, a little longer round something large.</summary>
        public void Draw()
        {
            pen?.Pause();
            drawn = 0f;
            float t = 0f, seconds = Mathf.Lerp(0.3f, 0.5f, (layout.width + layout.height) / 1300f);
            pen = schedule.Execute(timer =>
            {
                t = Mathf.Clamp01(t + timer.deltaTime / 1000f / seconds);
                drawn = t * t * (3f - 2f * t);
                MarkDirtyRepaint();
            }).Every(10).Until(() => t >= 1f);
            MarkDirtyRepaint();
        }

        void Paint(MeshGenerationContext context)
        {
            float w = contentRect.width, h = contentRect.height;
            if (!(w > 2f) || !(h > 2f) || drawn <= 0f)
                return;
            Trace(w, h);
            int all = loop.Count, count = Mathf.Clamp(Mathf.CeilToInt(all * drawn), 2, all);
            var mesh = context.Allocate(count * 4, (count - 1) * 18);
            for (int i = 0; i < count; i++)
            {
                Vector2 along = loop[Mathf.Min(i + 1, all - 1)] - loop[Mathf.Max(i - 1, 0)];
                Vector2 side = new Vector2(along.y, -along.x).normalized;
                // Lightest where the pen lands and lifts.
                float press = Mathf.Pow(Mathf.Sin(Mathf.PI * Mathf.Clamp(i / (float)(all - 1) * 0.97f + 0.015f, 0f, 1f)), 0.6f);
                float half = Mathf.Lerp(Thin, Heavy, press) * 0.5f;
                var ink = Ink;
                ink.a = (byte)Mathf.Lerp(150f, 255f, press);
                var clear = ink;
                clear.a = 0;
                Put(mesh, loop[i] + side * (half + Soft), clear);
                Put(mesh, loop[i] + side * half, ink);
                Put(mesh, loop[i] - side * half, ink);
                Put(mesh, loop[i] - side * (half + Soft), clear);
            }
            // Clockwise on the screen, as the panel draws them.
            for (int i = 0; i < count - 1; i++)
                for (int k = 0; k < 3; k++)
                {
                    int a = i * 4 + k, b = a + 1, c = a + 4, d = a + 5;
                    mesh.SetNextIndex((ushort)a);
                    mesh.SetNextIndex((ushort)c);
                    mesh.SetNextIndex((ushort)d);
                    mesh.SetNextIndex((ushort)a);
                    mesh.SetNextIndex((ushort)d);
                    mesh.SetNextIndex((ushort)b);
                }
        }

        static void Put(MeshWriteData mesh, Vector2 at, Color32 ink) =>
            mesh.SetNextVertex(new Vertex { position = new Vector3(at.x, at.y, Vertex.nearZ), tint = ink });

        /// <summary>How far beside the thing the pen goes: closer where the edge of the page (a scroll box, which cuts off what is outside) is near.</summary>
        void Room(float w, out float before, out float after)
        {
            before = after = Beside;
            var page = GetFirstAncestorOfType<ScrollView>()?.contentViewport;
            if (page == null)
                return;
            var sight = this.WorldToLocal(page.worldBound);
            before = Mathf.Clamp(-sight.xMin - Stray, 0f, Beside);
            after = Mathf.Clamp(sight.xMax - w - Stray, 0f, Beside);
        }

        /// <summary>
        /// The pen's way: round a box a little larger than the thing, clockwise from the upper left, with four different
        /// corners, sides that bow a little, and a slow wobble. Rounder round a block than round a row.
        /// </summary>
        void Trace(float w, float h)
        {
            Room(w, out float before, out float after);
            float left = -before, top = -Above, right = w + after, bottom = h + Above;
            float wide = right - left, high = bottom - top, small = Mathf.Min(wide, high);
            float block = Mathf.InverseLerp(5f, 1.6f, wide / high);
            float round = Mathf.Min(small * 0.5f, Mathf.Lerp(26f, 48f, block));
            float r0 = round * Mathf.Lerp(0.7f, 1f, hand[0]), r1 = round * Mathf.Lerp(0.7f, 1f, hand[1]),
                  r2 = round * Mathf.Lerp(0.7f, 1f, hand[2]), r3 = round * Mathf.Lerp(0.7f, 1f, hand[3]);

            // Once round: the four sides and the four corners, from the end of the upper left corner.
            float quarter = Mathf.PI * 0.5f;
            var sides = new[]
            {
                (new Vector2(left + r0, top), new Vector2(right - r1, top)),
                (new Vector2(right, top + r1), new Vector2(right, bottom - r2)),
                (new Vector2(right - r2, bottom), new Vector2(left + r3, bottom)),
                (new Vector2(left, bottom - r3), new Vector2(left, top + r0)),
            };
            var corners = new[]
            {
                (new Vector2(right - r1, top + r1), r1, -quarter),
                (new Vector2(right - r2, bottom - r2), r2, 0f),
                (new Vector2(left + r3, bottom - r3), r3, quarter),
                (new Vector2(left + r0, top + r0), r0, quarter * 2f),
            };
            float once = 0f;
            for (int i = 0; i < 4; i++)
                once += Vector2.Distance(sides[i].Item1, sides[i].Item2) + corners[i].Item2 * quarter;

            Vector2 At(float s, out Vector2 outward)
            {
                s = Mathf.Repeat(s, once);
                for (int i = 0; i < 4; i++)
                {
                    float side = Vector2.Distance(sides[i].Item1, sides[i].Item2);
                    if (s <= side && side > 0f)
                    {
                        float k = s / side;
                        var along = (sides[i].Item2 - sides[i].Item1) / side;
                        outward = new Vector2(along.y, -along.x);
                        // A hand does not draw a straight line: it bows outward.
                        return Vector2.Lerp(sides[i].Item1, sides[i].Item2, k) + outward * (Mathf.Min(3.5f, side * 0.02f) * 4f * k * (1f - k));
                    }
                    s -= side;
                    var (centre, r, from) = corners[i];
                    float arc = r * quarter;
                    if (s <= arc || i == 3)
                    {
                        float angle = from + (r > 0f ? Mathf.Min(s, arc) / r : 0f);
                        outward = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
                        return centre + outward * r;
                    }
                    s -= arc;
                }
                outward = Vector2.up;
                return Vector2.zero;
            }

            float way = once + Mathf.Min(once * Overlap, LongestOverlap);
            // The pen lands on the left, in the lower half or near the upper corner.
            float start = once - r0 * quarter - (high - r0 - r3) * Mathf.Lerp(0.1f, 0.7f, hand[4]);
            float wobble = Mathf.Clamp(small * 0.025f, 1f, 3.2f), slope = Mathf.Lerp(-2f, 2f, hand[5]);
            float step = Mathf.Clamp(way / 280f, 2.5f, 8f);
            int count = Mathf.Max(8, Mathf.CeilToInt(way / step));
            loop.Clear();
            for (int i = 0; i <= count; i++)
            {
                float t = i / (float)count, turn = t * way / once * Mathf.PI * 2f;
                var p = At(start + t * way, out var outward);
                float off = Mathf.Lerp(-1.5f, Drift - 1.5f, t) + wobble * (0.6f * Mathf.Sin(turn * 2f + hand[6] * 6.28f) + 0.4f * Mathf.Sin(turn * 3f + hand[7] * 6.28f));
                p += outward * off;
                p.y += slope * (p.x - left) / wide - slope * 0.5f;
                loop.Add(p);
            }
            // The hand rounds off what the geometry leaves: no spot shows where a side turns into a corner.
            int reach = Mathf.Max(1, Mathf.RoundToInt(15f / step));
            for (int pass = 0; pass < 2; pass++)
            {
                rough.Clear();
                rough.AddRange(loop);
                for (int i = 0; i < loop.Count; i++)
                {
                    int near = Mathf.Min(reach, i, loop.Count - 1 - i);
                    var sum = Vector2.zero;
                    for (int k = i - near; k <= i + near; k++)
                        sum += rough[k];
                    loop[i] = sum / (near * 2 + 1);
                }
            }
            var min = loop[0];
            var max = loop[0];
            foreach (var p in loop)
            {
                min = Vector2.Min(min, p);
                max = Vector2.Max(max, p);
            }
            var line = Vector2.one * (Heavy * 0.5f);
            Inked = Rect.MinMaxRect(min.x - line.x, min.y - line.y, max.x + line.x, max.y + line.y);
        }
    }
}
