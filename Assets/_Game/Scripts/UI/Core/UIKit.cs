using System;
using System.Collections.Generic;
using System.Linq;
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

        /// <summary>A label that wraps; what belongs together stays on one line (<see cref="KeepTogether"/>).</summary>
        public static Label Text(string text, params string[] classes)
        {
            var label = new Label(KeepTogether(text)).With(classes);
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
        /// The text with what belongs together kept on one line: every number, amount, date, name and "Mr." (<see cref="Groups"/>),
        /// and the last words of a longer paragraph, so that its last line is not one lonely word.
        /// <see cref="Text"/> does it by itself; this is for a text that is set later. Only for text that is shown, never
        /// for a value that is compared.
        /// </summary>
        /// <param name="wide">The box has room for a bank and its account number on one line (a chat's bubble has not).</param>
        public static string KeepTogether(string text, bool wide = false)
        {
            if (string.IsNullOrEmpty(text) || text.IndexOf(' ') < 0 || text.Contains("<nobr>"))
                return text;
            text = Grouped(text, wide);
            return text.IndexOf('\n') < 0 ? KeepEnd(text) : string.Join("\n", Array.ConvertAll(text.Split('\n'), KeepEnd));
        }

        /// <summary>The same without its end: for the first part of a text.</summary>
        public static string Grouped(string text, bool wide = false)
        {
            text = (wide ? WideGroups : Groups).Replace(text, "<nobr>$0</nobr>");
            return Leaning.Replace(text, m => m.Groups[1].Success ? $"<nobr>{m.Groups[1]}{m.Groups[2]}</nobr>" : m.Value);
        }

        /// <summary>
        /// A paragraph with its end kept whole: a short last sentence; or, when the last word is a short one, the last two
        /// words, or three when two are still a short line ("me back.", "문 앞.").
        /// </summary>
        static string KeepEnd(string text)
        {
            int one = Before(text.Length), two = Before(one), three = Before(two), sentence = 0;
            foreach (Match stop in Stop.Matches(text))
                sentence = Whole(stop.Index + stop.Length);
            int tail = sentence < one && Fits(sentence) ? sentence
                       : Width(End(one)) >= 10 ? one
                       : Width(End(two)) < 9 && Fits(three) ? three : two;
            return tail < one && Fits(tail) ? text.Substring(0, tail) + "<nobr>" + End(tail) + "</nobr>" : text;

            // A short text may stand in a narrow box, and so may one whose last words are long: those stay loose.
            bool Fits(int start)
            {
                string end = End(start);
                return Width(Plain(text.Substring(0, start))) >= 24 && Width(end) <= 22 && end.IndexOf('<') < 0;
            }

            // Where the word before this place starts.
            int Before(int place) => Whole(place > 1 ? text.LastIndexOf(' ', place - 2) + 1 : 0);

            // This place, or the start of the group it is in.
            int Whole(int start)
            {
                int group = text.LastIndexOf("<nobr>", start, StringComparison.Ordinal);
                return group >= 0 && text.IndexOf("</nobr>", group, StringComparison.Ordinal) > start ? group : start;
            }

            string End(int start) => text.Substring(start).Replace("<nobr>", "").Replace("</nobr>", "");

            // In Latin letters; one of Hangul is as wide as two.
            int Width(string part)
            {
                int width = 0;
                foreach (char c in part)
                    width += c >= 0x1100 ? 2 : 1;
                return width;
            }
        }

        // Numbers and words with hyphens, amounts, "5 p.m.", "Mr. Choi", "Day 3", "claim 1", "Mon 7 Sep", "3 weeks ago", a name in capitals,
        // the name under a message ("- Choi, 1F"), a verb and its "it" before a pause ("Stop it, and"), a short aside in
        // brackets ("(Neighbour Market)");
        // in Korean a short word with the one it belongs to ("그 전에", "제 계좌로", "최 사장님은") and the small nouns that lean on
        // what stands before them ("보내기 전에", "확인할 수", "이번 달", "오늘 안에"). A short fact in a row of them stays whole ("Not
        // registered · Prepaid phone · 4 reports"), and the dot between two facts ends a line, it never starts one.
        const string LeansOn = @"(?:그|이|저|제|내|네|한|두|세|석|몇|첫|새|안|못|더|꼭|또|좀|잘|늘|왜|푹|딱|막|곧|최|오|백|전(?= (?:과장|지국장)))";
        static readonly Regex Groups = new Regex(
            @"(?:(?<=^| · )(?!^[^·]*$)(?=[^·<>\n]{1,11}(?: · |$)|[^·<>\n가-힣]{1,18}(?: · |$))[^\s·<>]+(?: [^\s·<>]+)+(?= · |$)" +
            @"|(?<=^| )\((?:(?=[^()<>\n]{1,10}\))|(?=[^()<>\n가-힣]{1,20}\)))[^()<>\n]* [^()<>\n]*\)" +
            @"|[A-Za-z\d]+(?:-[A-Za-z\d]+)+|(?<= )- [^\s<>]+ [^\s<>]+$|× \d+|US\$ \d[\d.,]*|\d[\d,]*[만천억]* (?:원|won\b)|\d[\d:]* [ap]\.m\." +
            @"|\d[\d:]*(?:시간|개월|[시분일주년])? (?:전(?:에|까지)?|안에|이내에?|뒤에?|후에?|동안)(?![가-힣])" +
            @"|\b(?:Mrs?|Ms|Dr)\. [A-Z][a-z]+|(?:\b(?:Day|[Cc]laim|[Rr]ule)|주장) \d|\b[A-Z]{2,} [A-Z]{2,}\b" +
            @"|\b(?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) )?\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*" +
            @"|\b\d+ (?:reports?|(?:minutes?|hours?|days?|weeks?|months?|years?)(?: ago)?)\b|\d{1,2}월 \d{1,2}일" +
            @"|\b[A-Za-z]+ (?:it|me|us|him|her|them)(?=[,.!?;:])" +
            @"|(?<![^\s""'(])(?:" + LeansOn + @" )?[가-힣]{1,5} (?:전(?:에|까지)?(?! (?:과장|지국장))|뒤(?:에도?)?|후에?|때(?:는|만|마다)?|적이?|수[도는가]?|것[이은을도]?|거(?:야|예요|다)?|[건걸게]|줄은?" +
            @"|중(?:에|이다|입니다)?|측[은이의]?|씨[가는를의]?|초에?|말에?|데[서에]?|대로|채로?|뿐(?:이다|입니다)?|위[에의]?|앞에?|안에[서도]?|시(?:에[는도]?)?|종일|않(?:[은는고아게]|으면)" +
            @"|(?<=이번 |다음 |지난 )(?:달|주|날|번)[에은의도]?|(?<=[는은던] )날(?:이[야다]|이에요|인|은|에는?)?)(?![가-힣])" +
            @"|(?<![^\s""'(])" + LeansOn + @" [가-힣]{1,5}(?![가-힣])" +
            @"|[^\s<>]+(?= · ))(?: ·(?= ))?");

        // The same, and a bank with the account's number ("Nuri Bank 110-900-551207").
        static readonly Regex WideGroups = new Regex(
            @"(?:\b[A-Z][a-z]+(?: Bank)?|(?<![^\s""'(])[가-힣]{2,6}) \d+(?:-\d+)+(?!\d)(?: ·(?= ))?|" + Groups);

        // The end of a sentence that another one follows.
        static readonly Regex Stop = new Regex(@"(?<!\b(?:Mrs?|Ms|Dr|[ap]\.m))[.!?…][""')]*(?:</nobr>)? +");

        // A number with hyphens at the start of a word, with the quotation mark before it.
        static readonly Regex Hyphened = new Regex(@"^[^A-Za-z\d가-힣]*[A-Za-z\d]+(?:-[A-Za-z\d]+)+");

        // No line ends in "a", "the" or "I": they go with the word or the group after them. A group already kept is passed over.
        static readonly Regex Leaning = new Regex(
            @"<nobr>[^<]*</nobr>|(?<![^\s""'(])((?:[Aa]n?|[Tt]he|I) )(?:<nobr>(?<2>[^<]{1,20})</nobr>|(?<2>[^\s<>·]+))");

        /// <summary>A shown text as it was written, without the tags and breaks put into it here.</summary>
        public static string Plain(string shown) => shown?.Replace("<nobr>", "").Replace("</nobr>", "").Replace('\n', ' ');

        /// <summary>
        /// Breaks a wrapped text well, so that a headline does not end in one lonely word. Two lines break where a reader
        /// would pause (<see cref="InTwo"/>); more lines get the narrowest width that still needs no extra line.
        /// <paramref name="leading"/> sets two lines closer together, in percent of the font's own distance. Not for a
        /// label whose container shrinks around it: every break would narrow the container and ask for another, without
        /// end. <see cref="BalancedOnce"/> is for those.
        /// </summary>
        public static T Balanced<T>(T label, bool centred = false, int leading = 100) where T : TextElement
        {
            float outer = -1, pad = 0;
            string text = label.text, set = null;
            void Fit()
            {
                // Once per text and width of its container: the label's own width can follow from the padding set below.
                float around = label.parent?.contentRect.width ?? 0;
                if (around <= 0 || label.contentRect.width <= 0 || Mathf.Abs(around - outer) < 0.5f && set == label.text)
                    return;
                outer = around;
                // Not the text with the break put into it below.
                if (set != label.text)
                    text = label.text;
                var (broken, spare) = Compose(label, text, label.contentRect.width + pad, 2f);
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
        /// as a bubble. <paramref name="set"/> gets the text instead of the label, for a text that is still being typed.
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
                // Room for the scroll bar that may still come and take some of the width.
                string fitted = Fitted(label, text, 18f);
                if (set != null)
                    set(fitted);
                else
                    label.text = fitted;
            };
            label.RegisterCallback(first);
            return label;
        }

        /// <summary>A text as it sits best in a label that has its size by now; one of more than two lines narrows the label.</summary>
        public static string Fitted(TextElement label, string text, float margin = 2f)
        {
            var (broken, spare) = Compose(label, text, label.contentRect.width, margin);
            if (spare > 0f)
                label.style.maxWidth = label.layout.width - spare;
            return broken;
        }

        /// <summary>A text for this much room: with a break in it when it takes two lines, and the width to spare when it takes more.</summary>
        static (string text, float spare) Compose(TextElement label, string text, float room, float margin)
        {
            float Height(float width) => label.MeasureTextSize(text, width, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).y;
            Vector2 InOne(string part) => label.MeasureTextSize(part, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined);
            float Width(string part) => InOne(part).x;
            // The longest pieces that stay on one line. One that is wider than the label itself cannot: its words are set free,
            // or it would be measured in one line and drawn torn apart in two. A number with hyphens still stays whole, and what
            // Korean hangs on it goes to the next line if it has to ("620-557-301144 / 입니다").
            List<(string text, float width)> Longest() =>
                Words(text).OrderByDescending(w => Plain(w).Length).Take(4).Select(w => (w, Width(w))).ToList();
            string Loose(string piece) => string.Join(" ", piece.Replace("<nobr>", "").Replace("</nobr>", "").Split(' ').Select(Whole));
            string Whole(string word)
            {
                string number = Hyphened.Match(word).Value, rest = word.Substring(number.Length);
                return number == "" || Width(number) > room - 2f ? word
                     : Width(word) <= room - 2f ? $"<nobr>{word}</nobr>"
                     : rest.Any(char.IsLetter) ? $"<nobr>{number}</nobr>\n{rest}" : word;
            }
            foreach (var piece in Longest().Where(p => p.width > room - 2f))
                text = text.Replace(piece.text, Loose(piece.text));
            // Lines are a few pixels taller or lower than each other when their letters come from two fonts: only
            // half a line more counts as another line. A text that would fill its lines to the last pixel gets one more:
            // what just fits when it is measured does not always fit when it is drawn.
            float height = Height(room - 2f), line = InOne(Plain(text)).y;
            if (height <= line * 1.5f)
                return (text, 0f);
            // One with a break of its own has its two lines already.
            if (height < line * 2.5f && text.IndexOf('\n') < 0)
            {
                string broken = InTwo(text, Width, room - margin);
                if (broken != null)
                    return (broken, 0f);
            }
            // Never narrower than those pieces.
            float narrow = Longest().Where(p => p.width <= room - 2f).Select(p => p.width + 1f).Append(room * 0.5f).Max(), wide = room;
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

        /// <summary>The words of a text; a group kept whole (<see cref="KeepTogether"/>) counts as one.</summary>
        public static string[] Words(string text) => Regex.Split(text, @" +(?![^<]*</nobr>)");

        // Where a headline may break. A line should not end in the first group ("the / rent", "안 / 내면"), nor start with
        // the second ("한 / 뒤에도"); it starts well with the third. Tools/ArtGen/tex_prints.py prints by the same rules.
        static readonly HashSet<string> HoldNext = new HashSet<string>("a an the to of on in at by for and or but with from as if go we you i he she they it my your his her our their 안 못 더 한 두 세 석 몇 새 가짜 진짜".Split(' '));
        static readonly HashSet<string> HoldBefore = new HashSet<string>("뒤 뒤에 뒤에도 전 전에 전까지 때 적 수 것 치 않은 않는 낸 온 원 원을 원이".Split(' '));
        static readonly HashSet<string> GoodStart = new HashSet<string>("and or but that who when while after as through".Split(' '));

        /// <summary>A word that wants the next one ("a", "to", "한"): neither a line nor a shortened text ends in it.</summary>
        public static bool Leans(string word) => HoldNext.Contains(Plain(word).ToLowerInvariant());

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
            string last = Plain(words[k - 1]).ToLowerInvariant(), first = Plain(words[k]).ToLowerInvariant();
            float cost = 0f;
            if (Regex.IsMatch(last, @"[.?!][""')]*$"))
                cost -= 0.55f;
            else if (Regex.IsMatch(last, @"[,:;][""')]*$"))
                cost -= 0.35f;
            else if (Regex.IsMatch(last, "(에게|에서|에|면)$"))
                cost -= 0.1f;
            char quote = '\0';
            for (int i = 0; i < k; i++)
            {
                string word = Plain(words[i]);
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
