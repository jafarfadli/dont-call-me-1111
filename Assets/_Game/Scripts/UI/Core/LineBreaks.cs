using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEngine;

namespace DontCallMe.UI
{
    /// <summary>
    /// Where a text may break, in English and in Korean: what stays together on one line, and at which of the other places a
    /// reader would pause. Only words and widths; <see cref="UIKit.Balanced{T}"/> and its like ask it for the labels.
    /// </summary>
    public static class LineBreaks
    {
        /// <summary>
        /// The text with what belongs together kept on one line: every number, amount, date, name and "Mr." (<see cref="Groups"/>),
        /// and the last words of a longer paragraph, so that its last line is not one lonely word.
        /// <see cref="UIKit.Text"/> does it by itself; this is for a text that is set later. Only for text that is shown, never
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
        // the name under a message ("- Choi, 1F"), a verb and its "it" before a pause ("Stop it, and"), a short aside or a
        // sender in brackets ("(Neighbour Market)", "[Hangang Express]"), a heart and the word it is for;
        // in Korean a short word with the one it belongs to ("그 전에", "제 계좌로", "최 사장님은") and the small nouns that lean on
        // what stands before them ("보내기 전에", "확인할 수", "이번 달", "오늘 안에"). A short fact in a row of them stays whole ("Not
        // registered · Prepaid phone · 4 reports"), and the dot between two facts ends a line, it never starts one.
        const string LeansOn = @"(?:그|이|저|제|내|네|한|두|세|석|몇|첫|새|안|못|더|꼭|또|좀|잘|늘|왜|푹|딱|막|곧|최|오|백|전(?= (?:과장|지국장)))";
        static readonly Regex Groups = new Regex(
            @"(?:(?<=^| · )(?!^[^·]*$)(?=[^·<>\n]{1,11}(?: · |$)|[^·<>\n가-힣]{1,18}(?: · |$))[^\s·<>]+(?: [^\s·<>]+)+(?= · |$)" +
            @"|(?<=^| )\((?:(?=[^()<>\n]{1,10}\))|(?=[^()<>\n가-힣]{1,20}\)))[^()<>\n]* [^()<>\n]*\)" +
            @"|\[[^\[\]<>\n]{2,20}\]|[^\s<>]+ ♥" +
            @"|[A-Za-z\d]+(?:-[A-Za-z\d]+)+|(?<= )- [^\s<>]+ [^\s<>]+$|× \d+|US\$ \d[\d.,]*|\d[\d,]*[만천억]* (?:원|won\b)|\d[\d:]* [ap]\.m\." +
            @"|\d[\d:]*(?:시간|개월|[시분일주년])? (?:전(?:에|까지)?|안에|이내에?|뒤에?|후에?|동안)(?![가-힣])" +
            @"|\b(?:Mrs?|Ms|Dr)\. [A-Z][a-z]+|(?:\b(?:Day|[Cc]laim|[Rr]ule)|주장) \d|\b[A-Z]{2,} [A-Z]{2,}\b" +
            @"|\b(?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) )?\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*" +
            @"|\b\d+ (?:reports?|(?:minutes?|hours?|days?|weeks?|months?|years?)(?: ago)?)\b|\d{1,2}월 \d{1,2}일" +
            @"|\b[A-Za-z]+ (?:it|me|us|him|her|them)(?=[,.!?;:])" +
            @"|(?<![^\s""'(])(?:" + LeansOn + @" )?[가-힣]{1,5} (?:전(?:에|까지)?(?! (?:과장|지국장))|뒤(?:에도?)?|후에?|때(?:는|만|마다)?|적이?|수[도는가]?|것[이은을도]?|거(?:야|예요|다)?|[건걸게]|줄은?" +
            @"|중(?:에|이다|입니다)?|측[은이의]?|씨[가는를의]?|초에?|말에?|데[서에]?|대로|채로?|뿐(?:이다|입니다)?|위[에의]?|앞에?|안에[서도]?|시(?:에[는도]?)?|종일|않(?:[은는고아게]|으면)" +
            @"|(?<=이번 |다음 |지난 )(?:달|주|날|번)[에은의도]?|(?<=[는은던] )날(?:이[야다]|이에요|인|은|에는?)?|(?<=[는은던신] )분(?:들|에게|[이은도께])?)(?![가-힣])" +
            @"|(?<![^\s""'(])" + LeansOn + @" [가-힣]{1,5}(?![가-힣])" +
            @"|[^\s<>]+(?= · ))(?: ·(?= ))?");

        // The same, and a bank with the account's number ("Nuri Bank 110-900-551207").
        static readonly Regex WideGroups = new Regex(
            @"(?:\b[A-Z][a-z]+(?: Bank)?|(?<![^\s""'(])[가-힣]{2,6}) \d+(?:-\d+)+(?!\d)(?: ·(?= ))?|" + Groups);

        // The end of a sentence that another one follows.
        static readonly Regex Stop = new Regex(@"(?<!\b(?:Mrs?|Ms|Dr|[ap]\.m))[.!?…][""')]*(?:</nobr>)? +");

        // A number with hyphens at the start of a word, with the quotation mark before it.
        internal static readonly Regex Hyphened = new Regex(@"^[^A-Za-z\d가-힣]*[A-Za-z\d]+(?:-[A-Za-z\d]+)+");

        // No line ends in "a", "the" or "I": they go with the word or the group after them. A group already kept is passed over.
        static readonly Regex Leaning = new Regex(
            @"<nobr>[^<]*</nobr>|(?<![^\s""'(])((?:[Aa]n?|[Tt]he|I) )(?:<nobr>(?<2>[^<]{1,20})</nobr>|(?<2>[^\s<>·]+))");

        /// <summary>A shown text as it was written, without the tags and breaks put into it here.</summary>
        public static string Plain(string shown) => shown?.Replace("<nobr>", "").Replace("</nobr>", "").Replace('\n', ' ');

        /// <summary>The words of a text; a group kept whole (<see cref="KeepTogether"/>) counts as one.</summary>
        public static string[] Words(string text) => Regex.Split(text, @" +(?![^<]*</nobr>)");

        // A line should not end in the first group ("the / rent", "안 / 내면"), nor start with the second ("한 / 뒤에도",
        // "신청해 / 준"); it starts well with the last. Tools/ArtGen/tex_prints.py prints headlines by the same rules
        // (break_cost): keep the two the same.
        static readonly HashSet<string> HoldNext = new HashSet<string>(("a an the to of on in at by for and or but with from as if go we you i he she they it my your his her our their " +
            "before after until into about than no not " +
            "안 못 더 한 두 세 석 몇 새 가짜 진짜 이 그 저 제 내 네 첫 다른 모든 어느 무슨 어떤 아무 여러 이런 그런 저런").Split(' '));
        static readonly HashSet<string> HoldBefore = new HashSet<string>(("뒤 뒤에 뒤에도 전 전에 전까지 때 적 수 것 치 않은 않는 낸 온 원 원을 원이 " +
            "준 준다 줄 주는 주신 주고 줘 줬다 줬어 줬어요 주었다 주세요 달라 달라는 달라고 드릴게요 드려요 드립니다 본 볼 봐 봐요 보세요 보자 보라 본다 봤다 두었다 뒀다 둔 두자 두세요 " +
            "있다 있는 있던 있고 있었다 있어요 있습니다 있음 없다 없는 없던 없고 없었다 없어요 없습니다 않다 않고 않았다 않아요 않습니다 싶다 싶은 싶으면 " +
            "한다 했다 하라 하라고 하는 하세요 합니다 했어요 된다 된 됐다 돼요 됩니다 때문에 때문인데 위해 위한 통해 대해 대한 따라 따르면 덕분에 동안 이후 사이 사이에 " +
            "것이다 것은 것을 것이 것도 것인지는 겁니다 거야 거예요 게 뿐 뿐이다 씨 씨는 씨가").Split(' '));
        // A verb that waits for another one ("may / call you"): not nice at the end of a line, but better than a noun torn from
        // its article.
        static readonly HashSet<string> Helping = new HashSet<string>("is are was were be been has have had will can could would should must may might".Split(' '));
        static readonly HashSet<string> GoodStart = new HashSet<string>("and or but that who when while after as through".Split(' '));

        /// <summary>A word that wants the next one ("a", "to", "한"): neither a line nor a shortened text ends in it.</summary>
        public static bool Leans(string word) => HoldNext.Contains(Plain(word).ToLowerInvariant());

        /// <summary>
        /// The text with a line break where it reads best among the places that leave both lines room: lines of about the
        /// same length, a pause at the end of the first, no quotation or amount torn apart. Null when no place will do.
        /// </summary>
        internal static string InTwo(string text, Func<string, float> width, float room)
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

        /// <summary>
        /// The same for a text that takes more lines: the breaks that read best together, in no more lines than it takes
        /// anyway. Null when the lines cannot be told from the widths of the words.
        /// </summary>
        internal static string InLines(string text, Func<string, float> width, float room)
        {
            var words = Words(text);
            int n = words.Length;
            if (n > 90)
                return null;
            // A line is as wide as its words and the spaces between them.
            var upTo = new float[n + 1];
            var breaks = new float[n];
            for (int k = 0; k < n; k++)
            {
                upTo[k + 1] = upTo[k] + width(words[k]);
                breaks[k] = k > 0 ? BreakCost(words, k) : 0f;
            }
            float space = width("a a") - width("aa");
            float Line(int from, int to) => upTo[to] - upTo[from] + space * (to - from - 1);
            // As many lines as it takes when each is filled as far as it goes.
            int lines = 1;
            for (int k = 1, from = 0; k <= n; k++)
                if (Line(from, k) > room)
                {
                    if (k - 1 == from)
                        return null;
                    from = --k;
                    lines++;
                }
            float even = (upTo[n] + space * (n - lines)) / lines;
            // The least cost of the first k words in so many lines, and the word the last of these lines starts with.
            var least = new float[lines + 1, n + 1];
            var start = new int[lines + 1, n + 1];
            for (int l = 0; l <= lines; l++)
                for (int k = 0; k <= n; k++)
                    least[l, k] = l + k == 0 ? 0f : float.PositiveInfinity;
            for (int l = 1; l <= lines; l++)
                for (int k = l; k <= n; k++)
                    for (int i = k - 1; i >= l - 1; i--)
                    {
                        float w = Line(i, k);
                        if (w > room)
                            break;
                        float cost = least[l - 1, i] + breaks[i] + Mathf.Abs(w - even) / room * 0.5f;
                        if (cost >= least[l, k])
                            continue;
                        least[l, k] = cost;
                        start[l, k] = i;
                    }
            if (float.IsPositiveInfinity(least[lines, n]))
                return null;
            var parts = new string[lines];
            for (int l = lines, k = n; l > 0; k = start[l, k], l--)
                parts[l - 1] = string.Join(" ", words, start[l, k], k - start[l, k]);
            // Words side by side can be a little wider than one by one.
            return parts.All(p => width(p) <= room) ? string.Join("\n", parts) : null;
        }

        // The end of a sentence, and any pause (not the dot of "Mr." or "p.m.").
        static readonly Regex Ends = new Regex(@"(?<!\b(?:mrs?|ms|dr|[ap]\.m))[.?!][""')]*$", RegexOptions.IgnoreCase),
                              Pauses = new Regex(@"[,:;][""')]*$");

        // A line ends well after an aside in brackets, and in Korean after a place, a time, a person and a verb that goes on
        // ("-고", "-면"); badly between an object and its verb or a describing word and its noun ("Tab을 / 눌러", "받는 /
        // 택시"). A name stays whole.
        static readonly Regex GoesOn = new Regex("(?:에게|에서|에|으로|(?<![신사광경창최재])고|(?<![약지찰청인부문고])서|며|(?<![화라정측반장])면|지만|는데|니까|도록|\\))$"),
                              Wants = new Regex("(?:[을를]|(?:하|되|있|없|받|않|싶|찾|묻|믿|맞|모르|보내|나오|부르|(?<!아)내)는|[한된던]|적힌|실린|받은|찍힌|만든)$"),
                              NameGoesOn = new Regex(@"^[""'(]*(?:[A-Z][a-z]+ [A-Z][a-z]|(?:[A-Z][a-z]+ )?(?:Bank|[가-힣]+은행) \d+-)");

        /// <summary>How badly a text reads when it breaks before word <paramref name="k"/>: the lower, the more a reader would pause there.</summary>
        static float BreakCost(string[] words, int k)
        {
            string last = Plain(words[k - 1]).ToLowerInvariant(), first = Plain(words[k]).ToLowerInvariant();
            float cost = 0f;
            if (Ends.IsMatch(last))
                cost -= 0.55f;
            else if (Pauses.IsMatch(last))
                cost -= 0.35f;
            else
            {
                if (GoesOn.IsMatch(last))
                    cost -= 0.1f;
                else if (Wants.IsMatch(last))
                    cost += 0.1f;
                // "Choi / Hyunwoo", "Nuri / Bank", "Nuri Bank / 110-771-202358".
                if (NameGoesOn.IsMatch(Plain(words[k - 1]) + " " + Plain(words[k])))
                    cost += 0.25f;
                // The first word of a sentence left behind at the end of a line, or its last one alone at the start of the next.
                if (k > 1 && Ends.IsMatch(Plain(words[k - 2])))
                    cost += 0.25f;
                if (k + 1 < words.Length && Ends.IsMatch(first))
                    cost += 0.2f;
            }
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
            else if (Helping.Contains(last))
                cost += 0.1f;
            if (HoldBefore.Contains(first))
                cost += 0.2f;
            if (GoodStart.Contains(first))
                cost -= 0.1f;
            // "54만 / 원을", "540,000 / won".
            if (Regex.IsMatch(last, @"\d[만천억]*$") && Regex.IsMatch(first, @"^(원|won$)"))
                cost += 9f;
            return cost;
        }
    }
}
