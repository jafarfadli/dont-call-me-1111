#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The robot's look at the texts as they are really drawn, letter by letter: what a label measures is not always what
    /// it draws. A word wider than its bubble once gave a message one line more than its bubble had room for. Every text
    /// of more than one line is also written down as it was broken ("lines.txt"), so that all the breaks of a language
    /// can be read, and searched, in one place.
    /// </summary>
    public partial class PlayRobot
    {
        readonly Dictionary<TextElement, List<Rect>> letters = new Dictionary<TextElement, List<Rect>>();
        readonly HashSet<string> broken = new HashSet<string>();
        readonly StringBuilder lines = new StringBuilder();

        /// <summary>Asks every text on the screen where its letters go. The answers come when the next frame is drawn.</summary>
        void AskForLetters()
        {
            letters.Clear();
            if (Root == null)
                return;
            // The caller's banner waits above the screen, and changes there while nobody sees it.
            var screen = Root.panel.visualTree.worldBound;
            Root.Query<TextElement>().ForEach(t =>
            {
                if (string.IsNullOrWhiteSpace(t.text) || !Shown(t) || !t.worldBound.Overlaps(screen))
                    return;
                t.PostProcessTextVertices = glyphs =>
                {
                    var boxes = new List<Rect>();
                    foreach (var glyph in glyphs)
                    {
                        var corners = glyph.vertices;
                        Vector2 low = corners[0].position, high = low;
                        for (int i = 1; i < corners.Length; i++)
                        {
                            low = Vector2.Min(low, corners[i].position);
                            high = Vector2.Max(high, corners[i].position);
                        }
                        boxes.Add(Rect.MinMaxRect(low.x, low.y, high.x, high.y));
                    }
                    letters[t] = boxes;
                };
                t.MarkDirtyRepaint();
            });
        }

        void CheckLetters(string at)
        {
            foreach (var pair in letters)
            {
                var t = pair.Key;
                t.PostProcessTextVertices = null;
                if (pair.Value.Count == 0 || t.panel == null)
                    continue;
                string trouble = Stray(t, pair.Value) ?? WriteLines(at, t, pair.Value);
                string id = $"{PathOf(t)} \"{Plain(t.text)}\"";
                if (trouble != null && reported.Add(trouble.Split(' ')[0] + id))
                    Report($"{at}: {trouble} | {id}");
            }
            letters.Clear();
            File.WriteAllText(Path.Combine(folder, "lines.txt"), lines.ToString());
        }

        /// <summary>Letters outside the box of their text, or null. A letter's own box is a little larger than its ink.</summary>
        static string Stray(TextElement t, List<Rect> boxes)
        {
            var room = t.contentRect;
            float size = t.resolvedStyle.fontSize;
            float below = boxes.Max(b => b.yMax) - room.yMax, beside = boxes.Max(b => b.xMax) - room.xMax;
            return below > size * 0.6f ? $"DRAWN {below:0} below its box" : beside > size * 0.6f ? $"DRAWN {beside:0} beside its box" : null;
        }

        /// <summary>Writes down how a text of several lines was broken; a word torn apart is trouble.</summary>
        string WriteLines(string at, TextElement t, List<Rect> boxes)
        {
            // The letters come in reading order and a space has none, so the text says which is which.
            string text = Regex.Replace(t.text, "<[^>]+>", "");
            var seen = Enumerable.Range(0, text.Length).Where(i => !char.IsWhiteSpace(text[i])).ToList();
            if (seen.Count != boxes.Count)
                return null;
            var parts = new List<string>();
            string torn = null;
            int from = 0;
            for (int i = 1; i < boxes.Count; i++)
            {
                if (boxes[i].xMin >= boxes[i - 1].xMin - 1f)
                    continue;
                parts.Add(text.Substring(from, seen[i] - from).Trim());
                if (seen[i] == seen[i - 1] + 1 && !"-/~".Contains(text[seen[i - 1]]))
                    torn = $"TORN after \"{parts[parts.Count - 1]}\"";
                from = seen[i];
            }
            if (parts.Count == 0)
                return null;
            parts.Add(text.Substring(from).Trim());
            string whole = string.Join(" | ", parts);
            if (broken.Add(PathOf(t) + whole))
                lines.AppendLine($"{at}\t{PathOf(t)}\t{whole}");
            return torn;
        }
    }
}
#endif
