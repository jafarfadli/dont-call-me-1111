using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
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

        public static Label Text(string text, params string[] classes)
        {
            var label = new Label(text).With(classes);
            label.enableRichText = true;
            // The default runtime theme keeps labels on one line; ours wrap unless a class says otherwise.
            label.style.whiteSpace = WhiteSpace.Normal;
            return label;
        }

        /// <summary>
        /// The text with every phone, account and parcel number kept on one line, every amount with its "won" and every
        /// time with its "p.m.": without it a line breaks at a number's hyphens. Only for text that is shown, never for a value that is compared.
        /// </summary>
        public static string KeepNumbers(string text) =>
            string.IsNullOrEmpty(text) ? text : Regex.Replace(text, @"(?:[A-Z]+-)?\d+(?:-\d+)+(?:-[A-Z]+)?|\d[\d,]*[만천억]* (?:원|won\b)|\d[\d:]* [ap]\.m\.", "<nobr>$0</nobr>");

        /// <summary>
        /// Breaks a wrapped text well, so that a headline does not end in one lonely word. Two lines break where a reader
        /// would pause (<see cref="InTwo"/>); more lines get the narrowest width that still needs no extra line.
        /// <paramref name="leading"/> sets two lines closer together, in percent of the font's own distance.
        /// </summary>
        public static T Balanced<T>(T label, bool centred = false, int leading = 100) where T : TextElement
        {
            float outer = -1, pad = 0;
            string text = label.text, set = null;
            label.RegisterCallback<GeometryChangedEvent>(_ =>
            {
                // Once per text and width of its container: the label's own width can follow from the padding set below.
                float around = label.parent?.contentRect.width ?? 0;
                if (around <= 0 || label.contentRect.width <= 0 || Mathf.Abs(around - outer) < 0.5f && set == label.text)
                    return;
                outer = around;
                // Not the text with the break put into it below.
                if (set != label.text)
                    text = label.text;
                float full = label.contentRect.width + pad;
                float Height(float width) => label.MeasureTextSize(text, width, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).y;
                // Lines are a few pixels taller or lower than each other when their letters come from two fonts: only
                // half a line more counts as another line.
                float height = Height(full), line = Height(100000), narrow = full * 0.5f, wide = full;
                string broken = height > line * 1.5f && height < line * 2.5f
                    ? InTwo(text, part => label.MeasureTextSize(part, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x, full - 2f)
                    : null;
                if (height > line * 1.5f && broken == null)
                    for (int i = 0; i < 9; i++)
                    {
                        float mid = (narrow + wide) / 2;
                        if (Height(mid) <= height + line * 0.5f)
                            wide = mid;
                        else
                            narrow = mid;
                    }
                // Two pixels to spare, so rounding never adds a line.
                pad = Mathf.Max(0, Mathf.Floor(full - wide) - 2);
                label.style.paddingRight = centred ? pad / 2 : pad;
                if (centred)
                    label.style.paddingLeft = pad / 2;
                set = broken == null ? text : leading == 100 ? broken : $"<line-height={leading}%>{broken}</line-height>";
                if (label.text != set)
                    label.text = set;
            });
            return label;
        }

        /// <summary>A newspaper headline: well broken, its lines close together (the Latin letters' font leaves them far apart).</summary>
        public static Label Headline(string text, params string[] classes) => Balanced(Text(text, classes), leading: Loc.Ko ? 100 : 84);

        /// <summary>The words of a text; a number kept whole (<see cref="KeepNumbers"/>) counts as one.</summary>
        public static string[] Words(string text) => Regex.Split(text, @" +(?![^<]*</nobr>)");

        // Where a headline may break. A line should not end in the first group ("the / rent", "안 / 내면"), nor start with
        // the second ("한 / 뒤에도"); it starts well with the third. Tools/ArtGen/tex_prints.py prints by the same rules.
        static readonly HashSet<string> HoldNext = new HashSet<string>("a an the to of on in at by for and or but with from as if go we you i he she they it my your his her our their 안 못 더 한 두 세 석 몇 새 가짜 진짜".Split(' '));
        static readonly HashSet<string> HoldBefore = new HashSet<string>("뒤 뒤에 뒤에도 때 적 수 것 치 않은 않는 낸 온 원 원을 원이".Split(' '));
        static readonly HashSet<string> GoodStart = new HashSet<string>("and or but that who when while after as through".Split(' '));

        /// <summary>
        /// The text with a line break where it reads best among the places that leave both lines room: lines of about the
        /// same length, a pause at the end of the first, no quotation or amount torn apart. Null when no place will do.
        /// </summary>
        static string InTwo(string text, Func<string, float> width, float room)
        {
            var words = Words(text);
            string best = null;
            float least = float.MaxValue;
            for (int k = 1; k < words.Length; k++)
            {
                string a = string.Join(" ", words, 0, k), b = string.Join(" ", words, k, words.Length - k);
                float wa = width(a), wb = width(b);
                if (wa > room || wb > room)
                    continue;
                float cost = BreakCost(words, k) + Mathf.Abs(wa - wb) / room * 0.5f;
                if (cost >= least)
                    continue;
                least = cost;
                best = a + "\n" + b;
            }
            return best;
        }

        /// <summary>How badly a headline reads when it breaks before word <paramref name="k"/>: the lower, the more a reader would pause there.</summary>
        static float BreakCost(string[] words, int k)
        {
            string last = words[k - 1].ToLowerInvariant(), first = words[k].ToLowerInvariant();
            float cost = 0f;
            if (Regex.IsMatch(last, @"[,:;.?!][""')]*$"))
                cost -= 0.35f;
            else if (Regex.IsMatch(last, "(에게|에서|에|면)$"))
                cost -= 0.1f;
            char quote = '\0';
            for (int i = 0; i < k; i++)
            {
                string word = Regex.Replace(words[i], "<[^>]+>", "");
                int from = 0;
                if (quote == '\0' && word.Length > 0 && (word[0] == '"' || word[0] == '\''))
                {
                    quote = word[0];
                    from = 1;
                }
                if (quote != '\0' && word.IndexOf(quote, from) >= 0)
                    quote = '\0';
            }
            // In the middle of a quotation.
            if (quote != '\0')
                cost += 0.5f;
            if (HoldNext.Contains(last))
                cost += 0.2f;
            if (HoldBefore.Contains(first))
                cost += 0.2f;
            if (GoodStart.Contains(first))
                cost -= 0.1f;
            // "54만 / 원을", "540,000 / won".
            if (Regex.IsMatch(last, @"\d[만천억]*$") && Regex.IsMatch(first, @"^(원|won$)"))
                cost += 9f;
            return cost;
        }

        public static Button Btn(string text, Action onClick, params string[] classes)
        {
            var b = new Button(onClick) { text = text, focusable = false };
            b.style.whiteSpace = WhiteSpace.Normal;
            b.AddToClassList("btn");
            b.With(classes);
            b.RegisterCallback<ClickEvent>(_ => Sfx.Play(Sfx.Click, 0.5f));
            return b;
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
            SetImage(e, UISkin.Tex(string.IsNullOrEmpty(id) ? "pt_unknown" : id) ?? UISkin.Tex("pt_unknown"));
            return e;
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

        /// <summary>Scroll a ScrollView to its end after the next layout pass.</summary>
        public static void ScrollToEnd(ScrollView view)
        {
            view.schedule.Execute(() =>
            {
                view.scrollOffset = new Vector2(0, Mathf.Max(0, view.contentContainer.layout.height - view.contentViewport.layout.height));
            }).ExecuteLater(30);
        }
    }
}
