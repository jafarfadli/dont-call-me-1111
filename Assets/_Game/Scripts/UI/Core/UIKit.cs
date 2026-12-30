using System;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Small builders for UI Toolkit elements, so panels and apps read like layout templates.
    /// All styling lives in the USS theme (Assets/_Game/UI/Uss); these only set classes and content.
    /// </summary>
    public static class UIKit
    {
        public static VisualElement Div(params string[] classes) => new VisualElement().With(classes);

        /// <summary>The grain of the paper the rooms are printed on, over a picture that has none of its own (the phone's screen, the transcript's board).</summary>
        public static VisualElement Grain()
        {
            var grain = Div("grain");
            grain.pickingMode = PickingMode.Ignore;
            return grain;
        }

        /// <summary>A label that wraps; what belongs together stays on one line (<see cref="LineBreaks.KeepTogether"/>).</summary>
        public static Label Text(string text, params string[] classes)
        {
            var label = new Label(LineBreaks.KeepTogether(text)).With(classes);
            label.enableRichText = true;
            // The default runtime theme keeps labels on one line; ours wrap unless a class says otherwise.
            label.style.whiteSpace = WhiteSpace.Normal;
            return label;
        }

        /// <summary>
        /// A line of a card's keys: the key and what it does. Somebody who plays with a finger has no keys and reads
        /// what to tap instead (an English key of LocKo.cs; what the label says to them is in LocFinger.cs).
        /// </summary>
        public static VisualElement KeyRow(string key, string tap, string label)
        {
            var row = Div("training-key");
            row.Add(Text(Loc.ByFinger ? Loc.T(tap) : key, "training-key__cap"));
            row.Add(Text(label, "training-key__label"));
            return row;
        }

        /// <summary>
        /// Breaks a wrapped text well, so that a headline does not end in one lonely word: its lines end where a reader would
        /// pause (<see cref="LineBreaks"/>). Where that cannot be done it gets the narrowest width that
        /// still needs no extra line.
        /// <paramref name="leading"/> sets two lines closer together, in percent of the font's own distance. Not for a
        /// label whose container shrinks around it: every break would narrow the container and ask for another, without
        /// end. <see cref="BalancedOnce"/> is for those.
        /// </summary>
        public static T Balanced<T>(T label, bool centred = false, int leading = 100) where T : TextElement
        {
            float outer = -1, pad = 0, first = 0, natural = 0;
            string text = label.text, set = null;
            bool free = false;
            void Fit()
            {
                // Once per text and width of its container: the label's own width can follow from the padding set below.
                float around = label.parent?.contentRect.width ?? 0;
                if (around <= 0 || label.contentRect.width <= 0 || Mathf.Abs(around - outer) < 0.5f && set == label.text)
                    return;
                outer = around;
                float room = label.contentRect.width + pad, left = Left(label) + pad;
                // With room beside it the label is only as wide as its longest line.
                bool hugs = left > room + 2f;
                // Not the text with the breaks put into it below.
                if (set != label.text)
                {
                    text = label.text;
                    first = around;
                    natural = room;
                    // It could have all that is left, unless something else holds it: then the same text would lie otherwise there.
                    free = hugs && Mathf.Abs(label.MeasureTextSize(text, left, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).x - room) < 1.5f;
                }
                // Once broken, its longest line says nothing about its room any more.
                if (free)
                    (room, hugs) = (left, false);
                else if (hugs)
                    room = natural + Mathf.Min(0f, around - first);
                var (broken, spare) = Compose(label, text, room, hugs);
                pad = spare;
                label.style.paddingRight = centred ? pad / 2 : pad;
                if (centred)
                    label.style.paddingLeft = pad / 2;
                set = broken == text || leading == 100 ? broken : $"<line-height={leading}%>{broken}</line-height>";
                if (label.text != set)
                    label.text = set;
            }
            label.RegisterCallback<GeometryChangedEvent>(_ => Fit());
            // A new text that takes the same room changes no geometry.
            label.RegisterCallback<ChangeEvent<string>>(_ => label.schedule.Execute(Fit));
            return label;
        }

        /// <summary>
        /// The same, once and for all, when the label gets its first size: for one whose container shrinks around it, such
        /// as a bubble. The room it is given must stay: a scroll bar that comes later has its strip kept free
        /// (<see cref="SteadyWidth{T}"/>). <paramref name="set"/> gets the text instead of the label, for a text that is
        /// still being typed.
        /// </summary>
        public static T BalancedOnce<T>(T label, Action<string> set = null) where T : TextElement
        {
            string text = label.text;
            EventCallback<GeometryChangedEvent> first = null;
            first = _ =>
            {
                if (label.contentRect.width <= 0)
                    return;
                label.UnregisterCallback(first);
                string fitted = Fitted(label, text, hugs: true);
                if (set != null)
                    set(fitted);
                else
                    label.text = fitted;
            };
            label.RegisterCallback(first);
            return label;
        }

        /// <summary>A text as it sits best in a label that has its size by now; one that breaks nowhere well narrows the label.</summary>
        /// <param name="hugs">The label is as wide as its longest line, no wider.</param>
        public static string Fitted(TextElement label, string text, bool hugs = false)
        {
            var (broken, spare) = Compose(label, text, label.contentRect.width, hugs);
            if (spare > 0f)
                label.style.maxWidth = label.layout.width - spare;
            return broken;
        }

        /// <summary>
        /// A label of one line that fills its row: a text too long for it is set smaller, down to four fifths of its size,
        /// and only then ends in an ellipsis.
        /// </summary>
        public static T OneLine<T>(T label) where T : TextElement
        {
            float full = 0f;
            label.style.whiteSpace = WhiteSpace.NoWrap;
            label.RegisterCallback<GeometryChangedEvent>(_ =>
            {
                float size = label.resolvedStyle.fontSize, room = label.contentRect.width - 2f;
                if (room <= 0f || size <= 0f)
                    return;
                full = Mathf.Max(full, size);
                float needs = label.MeasureTextSize(label.text, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x * full / size;
                float fits = Mathf.Clamp(Mathf.Floor(full * room / needs), full * 0.8f, full);
                if (Mathf.Abs(fits - size) > 0.1f)
                    label.style.fontSize = fits;
            });
            return label;
        }

        /// <summary>A text with the breaks that read best in a label that has its width by now, and keeps it whatever is in it.</summary>
        public static string Broken(TextElement label, string text) => Compose(label, text, label.contentRect.width, false).text;

        /// <summary>The width a label's container has for its text: all of its own, less what stands beside the label in a row. A spacer gives way.</summary>
        static float Left(VisualElement label)
        {
            var way = label.parent.resolvedStyle.flexDirection;
            bool row = way == FlexDirection.Row || way == FlexDirection.RowReverse;
            float left = label.parent.contentRect.width - (label.layout.width - label.contentRect.width);
            foreach (var e in label.parent.Children())
            {
                var style = e.resolvedStyle;
                if (e != label && !row || style.display == DisplayStyle.None || style.position == Position.Absolute)
                    continue;
                left -= style.marginLeft + style.marginRight;
                bool spacer = style.flexGrow > 0f && e.childCount == 0 && !(e is TextElement);
                if (e != label && !spacer)
                    left -= e.layout.width;
            }
            return left;
        }

        // What came out before, by text, room and type: the notebook is built again after every stamp and circle.
        static readonly Dictionary<(string, int, bool, FontDefinition, FontStyle, float, float), (string, float)> composed =
            new Dictionary<(string, int, bool, FontDefinition, FontStyle, float, float), (string, float)>();

        /// <summary>A text for this much room: with breaks in it, or with the width to spare when no good ones are to be had.</summary>
        static (string text, float spare) Compose(TextElement label, string text, float room, bool hugs)
        {
            var type = label.resolvedStyle;
            var key = (text, Mathf.RoundToInt(room * 8f), hugs, type.unityFontDefinition, type.unityFontStyleAndWeight, type.fontSize, type.letterSpacing);
            if (composed.TryGetValue(key, out var known))
                return known;
            if (composed.Count > 2000)
                composed.Clear();
            return composed[key] = Composed(label, text, room, hugs);
        }

        static (string text, float spare) Composed(TextElement label, string text, float room, bool hugs)
        {
            // Paragraph by paragraph.
            if (text.IndexOf('\n') >= 0)
            {
                var all = Array.ConvertAll(text.Split('\n'), p => Compose(label, p, room, hugs));
                return (string.Join("\n", all.Select(p => p.text)), all.Min(p => p.spare));
            }
            // A text that would fill its lines to the last pixel gets one more: what just fits when it is measured does not
            // always fit when it is drawn. A label as wide as its longest line holds what it holds.
            float full = hugs ? room + 1f : room - 2f;
            float HeightOf(string all, float width) => label.MeasureTextSize(all, width, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).y;
            float Height(float width) => HeightOf(text, width);
            Vector2 InOne(string part) => label.MeasureTextSize(part, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined);
            float Width(string part) => InOne(part).x;
            // The longest pieces that stay on one line. One that is wider than the label itself cannot: its words are set free,
            // or it would be measured in one line and drawn torn apart in two. A number with hyphens still stays whole, and what
            // Korean hangs on it goes to the next line if it has to ("620-557-301144 / 입니다").
            List<(string text, float width)> Longest() =>
                LineBreaks.Words(text).OrderByDescending(w => LineBreaks.Plain(w).Length).Take(4).Select(w => (w, Width(w))).ToList();
            string Loose(string piece) => string.Join(" ", piece.Replace("<nobr>", "").Replace("</nobr>", "").Split(' ').Select(Whole));
            string Whole(string word)
            {
                string number = LineBreaks.Hyphened.Match(word).Value, rest = word.Substring(number.Length);
                return number == "" || Width(number) > full ? word
                     : Width(word) <= full ? $"<nobr>{word}</nobr>"
                     : rest.Any(char.IsLetter) ? $"<nobr>{number}</nobr>\n{rest}" : word;
            }
            foreach (var piece in Longest().Where(p => p.width > full))
                text = text.Replace(piece.text, Loose(piece.text));
            // Lines are a few pixels taller or lower than each other when their letters come from two fonts: only
            // half a line more counts as another line.
            float height = Height(full), line = InOne(LineBreaks.Plain(text)).y;
            if (height <= line * 1.5f)
                return (text, 0f);
            // One that was torn apart above has its lines already.
            if (text.IndexOf('\n') < 0)
            {
                // Never to the last pixel.
                string broken = height < line * 2.5f ? LineBreaks.InTwo(text, Width, room - 2f) : LineBreaks.InLines(text, Width, room - 2f);
                if (broken != null && HeightOf(broken, full) < height + line * 0.5f)
                    return (broken, 0f);
            }
            // Never narrower than those pieces.
            float narrow = Longest().Where(p => p.width <= full).Select(p => p.width + 1f).Append(room * 0.5f).Max(), wide = room;
            for (int i = 0; i < 9; i++)
            {
                float mid = (narrow + wide) / 2;
                if (Height(mid) <= height + line * 0.5f)
                    wide = mid;
                else
                    narrow = mid;
            }
            // Two pixels to spare, so rounding never adds a line.
            return (text, Mathf.Max(0, Mathf.Floor(room - wide) - 2));
        }

        /// <summary>The text with everything after its first n letters transparent; a tag does not count as letters.</summary>
        public static string HideAfter(string text, int n)
        {
            int at = 0;
            for (int seen = 0; at < text.Length && seen < n;)
            {
                int end = text[at] == '<' ? text.IndexOf('>', at) : -1;
                if (end > 0)
                    at = end + 1;
                else
                {
                    at++;
                    seen++;
                }
            }
            return text.Substring(0, at) + "<alpha=#00>" + text.Substring(at);
        }

        /// <summary>A newspaper headline: well broken, its lines close together (the Latin letters' font leaves them far apart).</summary>
        public static Label Headline(string text, params string[] classes) => Balanced(Text(text, classes), leading: Loc.Ko ? 100 : 84);

        public static Button Btn(string text, Action onClick, params string[] classes)
        {
            var b = new Button(onClick) { text = text, focusable = false };
            b.style.whiteSpace = WhiteSpace.Normal;
            b.AddToClassList("btn");
            b.With(classes);
            b.RegisterCallback<ClickEvent>(_ => Sfx.Play(Sfx.Click, 0.5f));
            return b;
        }

        /// <summary>A button that saves a file, and says that it has: a browser's download is easy to miss.</summary>
        /// <param name="save">Saves; false when it could not.</param>
        public static Button SaveBtn(string text, Func<bool> save, params string[] classes)
        {
            Button b = null;
            b = Btn(text, () =>
            {
                if (save())
                    SaySaved(b);
            }, classes);
            return b;
        }

        /// <summary>"Saved" on the button for as long as it takes to see it; the button keeps its width.</summary>
        public static void SaySaved(Button b)
        {
            var words = b.Q<Label>() ?? (TextElement)b;
            string saved = Loc.T("Saved"), before = words.text;
            if (before == saved)
                return;
            b.style.minWidth = b.resolvedStyle.width;
            words.text = saved;
            words.schedule.Execute(() => words.text = before).ExecuteLater(2500);
        }

        public static Button IconBtn(string icon, Action onClick, params string[] classes)
        {
            var b = Btn("", onClick, "btn-icon");
            b.With(classes);
            b.Add(Icon(icon));
            return b;
        }

        public static VisualElement Icon(string name, params string[] classes)
        {
            var e = Div("icon").With(classes);
            e.pickingMode = PickingMode.Ignore;
            SetImage(e, UISkin.Tex(name));
            return e;
        }

        public static VisualElement Image(Texture2D tex, params string[] classes)
        {
            var e = Div(classes);
            SetImage(e, tex);
            return e;
        }

        public static VisualElement Portrait(string id, params string[] classes)
        {
            var e = Div("portrait").With(classes);
            SetFace(e, id);
            return e;
        }

        /// <summary>
        /// Who somebody is, in a frame of any shape. An office has an app's icon for a face: that is a square with a border of
        /// its own, so it is drawn larger than the frame and only its ground is seen.
        /// </summary>
        public static void SetFace(VisualElement e, string id)
        {
            var tex = string.IsNullOrEmpty(id) ? null : UISkin.Tex(id);
            SetImage(e, tex ?? UISkin.Tex("pt_unknown"));
            if (tex != null && id.StartsWith("app_"))
                e.style.backgroundSize = new BackgroundSize(Length.Percent(124f), Length.Percent(124f));
            else
                e.style.backgroundSize = StyleKeyword.Null;
        }

        public static void SetImage(VisualElement e, Texture2D tex)
        {
            e.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
        }

        public static FactChip Chip(Fact fact) => new FactChip(fact);

        public static FactChip Chip(string value, FactKind kind, string label = null) => new FactChip(new Fact(kind, value, label));

        /// <summary>A key/value row; the value becomes a copy chip when it is a fact.</summary>
        public static VisualElement Kv(string key, string value, FactKind? factKind = null)
        {
            var row = Div("kv");
            row.Add(Text(key, "kv__key"));
            if (factKind.HasValue)
                row.Add(Chip(value, factKind.Value));
            else
                row.Add(Text(value, "kv__value"));
            return row;
        }

        public static T With<T>(this T element, params string[] classes) where T : VisualElement
        {
            if (classes == null)
                return element;
            foreach (string c in classes)
                if (!string.IsNullOrEmpty(c))
                    element.AddToClassList(c);
            return element;
        }

        public static T Hide<T>(this T element, bool hidden) where T : VisualElement
        {
            element.style.display = hidden ? DisplayStyle.None : DisplayStyle.Flex;
            return element;
        }

        public static void IgnorePicking(this VisualElement element) => element.pickingMode = PickingMode.Ignore;

        /// <summary>
        /// For a page of bubbles, which are broken once for the room they get (<see cref="BalancedOnce"/>): the scroll bar
        /// has its strip from the start and takes no room when it comes.
        /// </summary>
        public static T SteadyWidth<T>(T view) where T : ScrollView => view.With("scroll--steady");

        /// <summary>Scroll a ScrollView to its end after the next layout pass.</summary>
        public static void ScrollToEnd(ScrollView view)
        {
            view.schedule.Execute(() =>
            {
                view.scrollOffset = new Vector2(0, Mathf.Max(0, view.contentContainer.layout.height - view.contentViewport.layout.height));
            }).ExecuteLater(30);
        }

        /// <summary>
        /// Keeps the end of a ScrollView in sight when something in it grows (a line gets a tag) or its window gets smaller,
        /// unless the player has scrolled away from the end.
        /// </summary>
        public static T StaysAtEnd<T>(T view) where T : ScrollView
        {
            float end = 0f;
            void Follow(GeometryChangedEvent _)
            {
                bool there = view.scrollOffset.y >= end - 4f;
                end = Mathf.Max(0f, view.contentContainer.layout.height - view.contentViewport.layout.height);
                if (there && end > view.scrollOffset.y)
                    ScrollToEnd(view);
            }
            view.contentContainer.RegisterCallback<GeometryChangedEvent>(Follow);
            view.contentViewport.RegisterCallback<GeometryChangedEvent>(Follow);
            return view;
        }
    }
}
