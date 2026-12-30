using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using DontCallMe.Data;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace DontCallMe.Editor.UI
{
    /// <summary>
    /// Writes the game's content as assets: the four days of the run (Data/Day0..Day3) and the
    /// catalog that lists them. Days 1 to 3 each bring one of several cases (a file per case):
    /// <list type="bullet">
    /// <item>Day 0 (tutorial): "the gas company's billing team" wants an unpaid bill. Always a scam; the guide walks through every place to check.</item>
    /// <item>Day 1: "Nuri Bank's protection team" wants the savings moved (always a scam, 2 clues on the computer);
    /// the newspaper's branch manager collects the subscription fee (1 clue, in the newspaper); the buyer of
    /// Jiwoo's old monitor wants an overpayment back (1 clue, in the bank app).</item>
    /// <item>Day 2: the landlord's son asks for the rent on a new account (3 clues); "Minjun" calls from a
    /// roommate's phone for a repair (1 clue, in the family chat).</item>
    /// <item>Day 3: a courier's customs desk asks for the duty on a parcel (4 clues); the dentist asks for a
    /// deposit for tonight's appointment (1 clue, on the calendar).</item>
    /// </list>
    /// Every case but the first of Day 1 is a scam or its legit twin. The player has three phone
    /// apps (Contacts, Chats, Nuri Bank) and four things in the room (newspaper, calendar, desk
    /// drawer, and the computer that looks up who owns a number or an account); every clue is in
    /// one of them, and in the one-clue cases the computer cannot tell the twins apart. Every day's
    /// phone, room and directory grow from one household timeline (ContentBuilder.Household.cs): a
    /// message sent on Monday reads "Mon 22:47" on Day 1 and is still there on Day 3. Each variant
    /// adds its own evidence on top. Everything is built twice, in English and in Korean
    /// (<see cref="L"/>): the Korean assets sit in a "ko" folder next to the English ones and are
    /// listed in Resources/DayCatalog_ko. Rerun to reset edits; then run the voice pipeline for new
    /// or changed lines.
    /// </summary>
    public static partial class ContentBuilder
    {
        const string Day1Dir = "Assets/_Game/Data/Day1";
        const string Day2Dir = "Assets/_Game/Data/Day2";
        const string Day3Dir = "Assets/_Game/Data/Day3";
        const string ResourcesDir = "Assets/_Game/Resources";
        public const string PhonePath = Day1Dir + "/Day1_Phone.asset";
        public const string DirectoryPath = Day1Dir + "/Day1_Directory.asset";
        public const string RoomPath = Day1Dir + "/Day1_Room.asset";
        public const string CallPath = Day1Dir + "/Day1_Call_ProtectedAccount.asset";
        public const string DayPath = Day1Dir + "/Day1.asset";
        public const string CatalogPath = ResourcesDir + "/" + DayCatalog.ResourceName + ".asset";
        const string Sprites = "Assets/_Game/UI/Sprites/";
        const string PapersJson = "Tools/ArtGen/papers.json";
        const string PrintsDir = "Assets/StreamingAssets/Papers";

        // The cases (DayVariant.scenario): a scam and its legit twin share one, and echoes name the case they follow.
        const string CaseGas = "gas";
        const string CaseProtected = "protected";
        const string CasePaper = "paper";
        const string CaseSale = "sale";
        const string CaseRent = "rent";
        const string CaseBrother = "brother";
        const string CaseParcel = "parcel";
        const string CaseDentist = "dentist";
        const string CaseYuna = "yuna";

        // The voices (macOS `say`) of the callers, per language (the other cases' are in their own files).
        static string VoiceJeon => L("Daniel", "Rocko (Korean (South Korea))");
        static string VoiceHyunwoo => L("Reed (English (US))", "Reed (Korean (South Korea))");
        static string VoiceCustoms => L("Shelley (English (UK))", "Yuna");

        /// <summary>Bump when the built content changes, so open projects rebuild it (and its voices) by themselves.</summary>
        public const int Version = 27;

        /// <summary>The language being built.</summary>
        static Lang lang = Lang.En;

        /// <summary>The English or the Korean text, for the language being built.</summary>
        static string L(string en, string ko) => lang == Lang.Ko ? ko : en;

        /// <summary>Where an asset goes for the language being built: Korean assets sit in a "ko" folder next to the English ones.</summary>
        static string Localized(string path)
        {
            if (lang == Lang.En)
                return path;
            string dir = Path.GetDirectoryName(path).Replace('\\', '/');
            return $"{dir}/ko/{Path.GetFileNameWithoutExtension(path)}_ko{Path.GetExtension(path)}";
        }

        static string CatalogFor(Lang l) => l == Lang.Ko ? ResourcesDir + "/" + DayCatalog.ResourceName + "_ko.asset" : CatalogPath;

        [InitializeOnLoadMethod]
        static void RebuildWhenOutdated()
        {
            EditorApplication.delayCall += () =>
            {
                if (EditorApplication.isPlayingOrWillChangePlaymode)
                    return;
                var day = AssetDatabase.LoadAssetAtPath<DayData>(DayPath);
                bool catalogs = AssetDatabase.LoadAssetAtPath<DayCatalog>(CatalogPath) != null && AssetDatabase.LoadAssetAtPath<DayCatalog>(CatalogFor(Lang.Ko)) != null;
                if (day == null || day.builtWith >= Version && catalogs)
                    return;
                Debug.Log($"[ContentBuilder] Content is v{day.builtWith}, updating to v{Version} (content, newspaper prints and voices).");
                Build();
                PrintPapers();
                DontCallMe.Editor.Audio.AudioPipeline.RunVoices();
            };
        }

        [MenuItem("Tools/Don't Call Me/Content/Build Days")]
        public static void Build()
        {
            EnsureFolder(Day0Dir);
            EnsureFolder(Day1Dir);
            EnsureFolder(Day2Dir);
            EnsureFolder(Day3Dir);
            EnsureFolder(Day4Dir);
            EnsureFolder(ResourcesDir);

            var built = new List<(Lang, List<DayData>)>();
            foreach (var l in new[] { Lang.En, Lang.Ko })
            {
                lang = l;
                if (l == Lang.Ko)
                    foreach (string dir in new[] { Day0Dir, Day1Dir, Day2Dir, Day3Dir, Day4Dir })
                        EnsureFolder(dir + "/ko");
                var catalog = ScriptableObject.CreateInstance<DayCatalog>();
                catalog.days = new List<DayData> { BuildDay0(), BuildDay1(), BuildDay2(), BuildDay3(), BuildDay4() };
                catalog.tricks = Tricks();
                Store(catalog, CatalogFor(l));
                built.Add((l, catalog.days));
            }
            lang = Lang.En;
            ExportPapers(built);
            AssignPrints(built);
            AssetDatabase.SaveAssets();
            Debug.Log($"[ContentBuilder] {built[0].Item2.Count} days written in English and Korean (Data/Day0..Day{built[0].Item2.Count - 1}, ko folders) and listed in Resources/DayCatalog(_ko)");
        }

        // ---------------------------------------------------------------- assets

        static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path))
                return;
            string parent = Path.GetDirectoryName(path).Replace('\\', '/');
            EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, Path.GetFileName(path));
        }

        /// <summary>Writes the asset (over the old one, so references to it survive) and returns the saved asset.</summary>
        static T Store<T>(T data, string path) where T : ScriptableObject
        {
            var existing = AssetDatabase.LoadAssetAtPath<T>(path);
            if (existing != null)
            {
                EditorUtility.CopySerialized(data, existing);
                existing.name = Path.GetFileNameWithoutExtension(path);
                EditorUtility.SetDirty(existing);
                Object.DestroyImmediate(data);
                return existing;
            }
            AssetDatabase.CreateAsset(data, path);
            return data;
        }

        /// <summary>One truth of a day's case, with its call and evidence stored as assets named after the day, the case and the truth.</summary>
        static DayVariant StoreVariant(string id, string scenario, string dir, string prefix, ConversationData call, PhoneContent phone, RoomContent room, WorldDirectory directory)
        {
            return new DayVariant
            {
                id = id,
                scenario = scenario,
                conversation = Store(call, Localized($"{dir}/{prefix}_Call.asset")),
                phone = Store(phone, Localized($"{dir}/{prefix}_Phone.asset")),
                room = Store(room, Localized($"{dir}/{prefix}_Room.asset")),
                directory = Store(directory, Localized($"{dir}/{prefix}_Directory.asset")),
            };
        }

        /// <summary>A UI picture; in Korean, its "_ko" version when there is one (notes and receipts written in Korean).</summary>
        static Texture2D Tex(string name)
        {
            var korean = lang == Lang.Ko ? AssetDatabase.LoadAssetAtPath<Texture2D>(Sprites + name + "_ko.png") : null;
            return korean != null ? korean : AssetDatabase.LoadAssetAtPath<Texture2D>(Sprites + name + ".png");
        }

        // ---------------------------------------------------------------- the paper on the desk

        /// <summary>
        /// Prints the desk newspaper for every front page that lies on the desk the next day, in both
        /// languages (Tools/ArtGen/tex_prints.py papers), and hands the prints to the papers.
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Content/Print Desk Newspapers")]
        public static void PrintPapers()
        {
            var built = new List<(Lang, List<DayData>)>();
            foreach (var l in new[] { Lang.En, Lang.Ko })
            {
                var catalog = AssetDatabase.LoadAssetAtPath<DayCatalog>(CatalogFor(l));
                if (catalog != null)
                    built.Add((l, catalog.days));
            }
            if (built.Count == 0)
            {
                Debug.LogError("[ContentBuilder] Build the days first.");
                return;
            }
            ExportPapers(built);
            if (!DontCallMe.Editor.Audio.AudioPipeline.RunPython("Tools/ArtGen/tex_prints.py papers"))
                return;
            AssetDatabase.Refresh();
            AssignPrints(built);
            AssetDatabase.SaveAssets();
        }

        static string PrintName(Lang l, int day, string what) => $"T_Paper_D{day}_{what}" + (l == Lang.Ko ? "_ko" : "");

        /// <summary>
        /// The front pages that lie on the desk the next day, for tex_prints.py, plus the own issue of
        /// the days that can open a week: Day 0 in both languages, and Day 1 in Korean (in English Day
        /// 1's is the room's own texture).
        /// </summary>
        static void ExportPapers(List<(Lang, List<DayData>)> built)
        {
            var json = new StringBuilder("[\n");
            bool first = true;
            void Add(Lang l, string name, string headline, string subhead, string photo, string caption, int issueDay)
            {
                var date = new DateTime(2026, 10, 5 + issueDay);
                string dateEn = date.ToString("dddd, MMMM d, yyyy", CultureInfo.InvariantCulture).ToUpperInvariant();
                string dateKo = $"{date.Year}년 {date.Month}월 {date.Day}일 {KoWeekday(date)}";
                json.Append(first ? "" : ",\n");
                first = false;
                json.Append($" {{\"name\": \"{name}\", \"lang\": \"{(l == Lang.Ko ? "ko" : "en")}\", \"headline\": \"{Json(headline)}\", \"subhead\": \"{Json(subhead)}\", " +
                            $"\"photo\": \"{Json(photo)}\", \"caption\": \"{Json(caption)}\", " +
                            $"\"dateEn\": \"{dateEn}\", \"dateKo\": \"{dateKo}\", \"issue\": \"제 {12407 + issueDay:N0}호\"}}");
            }
            foreach (var (l, days) in built)
                foreach (var d in days)
                {
                    var room = d.variants.Count > 0 ? d.variants[0].room : null;
                    if (HasOwnIssue(l, d.day) && room != null)
                        Add(l, PrintName(l, d.day, "issue"), room.newspaper.headline, room.newspaper.subhead, room.newspaper.photo, room.newspaper.caption, d.day);
                    if (!days.Exists(x => x != null && x.day == d.day + 1))
                        continue;
                    foreach (var v in d.variants)
                        foreach (var p in v.papers)
                            Add(l, PrintName(l, d.day, $"{v.id}_{p.outcome}"), p.headline, p.subhead, p.photo, p.photoCaption, d.day + 1);
                }
            json.Append("\n]\n");
            File.WriteAllText(PapersJson, json.ToString(), new UTF8Encoding(false));
        }

        /// <summary>Does the day's own paper need a print (the desk prop shows English Day 1's by itself)?</summary>
        static bool HasOwnIssue(Lang l, int day) => day == 0 || l == Lang.Ko && day == 1;

        static string Json(string s) => (s ?? "").Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", " ");

        /// <summary>
        /// The print's name, or empty when tex_prints.py has not made it. The papers keep the name only: the day
        /// that shows a print fetches it from StreamingAssets/Papers.
        /// </summary>
        static string PrintFor(string name) => File.Exists($"{PrintsDir}/{name}.jpg") ? name : "";

        /// <summary>Gives each paper, and the page each case starts with, its print.</summary>
        static void AssignPrints(List<(Lang, List<DayData>)> built)
        {
            foreach (var (l, days) in built)
                foreach (var d in days)
                {
                    bool changed = false;
                    foreach (var v in d.variants)
                        foreach (var p in v.papers)
                        {
                            string print = PrintFor(PrintName(l, d.day, $"{v.id}_{p.outcome}"));
                            if ((p.print ?? "") != print)
                            {
                                p.print = print;
                                changed = true;
                            }
                        }
                    if (changed)
                        EditorUtility.SetDirty(d);
                    // The page a case shows when the day before was not played is one of that day's papers, or the day's own.
                    var eve = days.Find(x => x != null && x.day == d.day - 1);
                    foreach (var v in d.variants)
                    {
                        var page = v.room.newspaper;
                        var paper = eve?.variants.SelectMany(w => w.papers).FirstOrDefault(p => p.headline == page.headline && p.subhead == page.subhead);
                        string issue = paper != null ? paper.print ?? "" : HasOwnIssue(l, d.day) ? PrintFor(PrintName(l, d.day, "issue")) : "";
                        if ((page.print ?? "") == issue)
                            continue;
                        page.print = issue;
                        EditorUtility.SetDirty(v.room);
                    }
                }
        }

        // ---------------------------------------------------------------- the calendar

        /// <summary>The day being built and the time it starts; the timeline shows what happened before then.</summary>
        static DateTime today = new DateTime(2026, 10, 6);
        static string startTime = "16:20";

        static void SetDay(int day, string start)
        {
            today = new DateTime(2026, 10, 5 + day);
            startTime = start;
        }

        /// <summary>The day of the run being built (6 October is Day 1).</summary>
        static int DayNumber => today.Day - 5;

        /// <summary>Has it happened by the time the day starts?</summary>
        static bool Seen(int month, int dom, string time = null)
        {
            var at = new DateTime(2026, month, dom);
            if (at != today)
                return at < today;
            return string.CompareOrdinal(time ?? "00:00", startTime) < 0;
        }

        /// <summary>
        /// How the phone labels a moment: "Today 09:12", "Yesterday 21:40", "Mon 22:47", "Fri 25 Sep"
        /// (in Korean: 오늘, 어제, 월요일, 9월 25일).
        /// </summary>
        static string At(int month, int dom, string time = null)
        {
            var at = new DateTime(2026, month, dom);
            int ago = (today - at).Days;
            string t = string.IsNullOrEmpty(time) ? "" : " " + time;
            string weekday = at.ToString("ddd", CultureInfo.InvariantCulture);
            if (ago == 0)
                return L("Today", "오늘") + t;
            if (ago == 1)
                return L("Yesterday", "어제") + t;
            if (ago < 7)
                return L(weekday, KoWeekday(at)) + t;
            return L($"{weekday} {at.Day} {at.ToString("MMM", CultureInfo.InvariantCulture)}", $"{at.Month}월 {at.Day}일") + t;
        }

        static readonly string[] KoWeekdays = { "일요일", "월요일", "화요일", "수요일", "목요일", "금요일", "토요일" };

        static string KoWeekday(DateTime d) => KoWeekdays[(int)d.DayOfWeek];

        /// <summary>"Tuesday, 6 October" or "10월 6일 화요일".</summary>
        static string DateLabel(DateTime d) => L(d.ToString("dddd d MMMM", CultureInfo.InvariantCulture), $"{d.Month}월 {d.Day}일 {KoWeekday(d)}");

        /// <summary>"Day 2   Wed 7 Oct" or "2일차   10월 7일 (수)", with a gap: the font's comma reads as a full stop.</summary>
        static string ShortLabel(int day, DateTime d) =>
            L($"Day {day}   {d.ToString("ddd d MMM", CultureInfo.InvariantCulture)}", $"{day}일차   {d.Month}월 {d.Day}일 ({KoWeekday(d).Substring(0, 1)})");

        /// <summary>The weekday as the phone writes it for an earlier day: "Tue" or "화요일".</summary>
        static string WeekdayLabel(DateTime d) => L(d.ToString("ddd", CultureInfo.InvariantCulture), KoWeekday(d));

        /// <summary>The date a day's paper cites, e.g. "Seoul Daily, 7 Oct" or "서울데일리, 10월 7일".</summary>
        static string PaperSource(int dom) => L($"Seoul Daily, {dom} Oct", $"서울데일리, 10월 {dom}일");

        static string Oct(int dom, string time = null) => At(10, dom, time);

        // ---------------------------------------------------------------- small builders

        static Fact F(FactKind k, string v, string label = null) => new Fact(k, v, label);

        static DocField Field(string label, string value, FactKind? fact = null) =>
            new DocField { label = label, value = value, isFact = fact.HasValue, factKind = fact ?? FactKind.Text };

        static ConvLine Say(string text, string spoken = null, float pauseAfter = 0.3f) => ConvLine.Caller(text, spoken, pauseAfter);

        static ConvLine Caller(string text, params Fact[] facts) => new ConvLine { speaker = Speaker.Caller, text = text, facts = new List<Fact>(facts) };

        static ConvLine Caller(string text, string spoken, params Fact[] facts) =>
            new ConvLine { speaker = Speaker.Caller, text = text, spoken = spoken, facts = new List<Fact>(facts) };

        static ConvNode Node(string id, string next, params ConvLine[] lines) => new ConvNode { id = id, next = next, lines = new List<ConvLine>(lines) };

        static ConvNode Decide(string id, ConvDecision d, params ConvLine[] lines) =>
            new ConvNode { id = id, hasDecision = true, decision = d, lines = new List<ConvLine>(lines) };

        static ConvNode Hold(string id, params ConvLine[] lines) => new ConvNode { id = id, holds = true, lines = new List<ConvLine>(lines) };

        static ConvDecision D(DecisionKind kind, string prompt, float seconds, string aLabel, string aNext, string bLabel, string bNext, params PressureLine[] pressure) =>
            new ConvDecision
            {
                kind = kind, prompt = prompt, patienceSeconds = seconds,
                a = new ConvOption { label = aLabel, playerLine = aLabel, next = aNext },
                b = new ConvOption { label = bLabel, playerLine = bLabel, next = bNext },
                pressure = new List<PressureLine>(pressure),
            };

        static PressureLine P(float at, string text) => new PressureLine { atPatience = at, text = text };

        static ConvQuestion Q(string label, string playerLine, string endingId, params ConvLine[] answer) =>
            new ConvQuestion { label = label, playerLine = playerLine, endingId = endingId, answer = new List<ConvLine>(answer) };

        static PressureBeat Beat(string at, ConvLine line) => new PressureBeat { at = at, line = line };

        static ClueDef Clue(string id, string text, string where, params ClueWhen[] when) =>
            new ClueDef { id = id, text = text, where = where, when = new List<ClueWhen>(when) };

        // ---------------------------------------------------------------- the case notebook

        /// <summary>A claim the caller makes; <paramref name="note"/> is the next morning's red-pen line.</summary>
        static ClaimDef Claim(string id, string text, bool truth, string note) => new ClaimDef { id = id, text = text, truth = truth, note = note };

        /// <summary>The line makes this claim: it goes into the notebook when it is said.</summary>
        static ConvLine Says(this ConvLine line, string claim)
        {
            line.claim = claim;
            return line;
        }

        /// <summary>A clue is found when this mark is circled.</summary>
        static ClueWhen Circled(string markId) => new ClueWhen(ClueEvent.Marked, markId);

        static MarkDef Mark(string id, string claim, MarkPlace place, string key) => new MarkDef { id = id, claim = claim, place = place, key = key };

        /// <summary>A field of a drawer document, by its label.</summary>
        static MarkDef MarkField(string id, string claim, string document, string label) => Mark(id, claim, MarkPlace.Drawer, $"{document}|{label}");

        /// <summary>One line of a drawer document's small print.</summary>
        static MarkDef MarkLine(string id, string claim, string document, string line) => Mark(id, claim, MarkPlace.Drawer, $"{document}|{line}");

        /// <summary>A drawer document's scanned picture (a receipt).</summary>
        static MarkDef MarkImage(string id, string claim, string document) => Mark(id, claim, MarkPlace.Drawer, $"{document}|image");

        static MarkDef MarkChat(string id, string claim, string thread, string text) => Mark(id, claim, MarkPlace.Chats, $"{thread}|{text}");

        static MarkDef MarkTx(string id, string claim, string counterparty, long amount) => Mark(id, claim, MarkPlace.Bank, $"{counterparty}|{amount}");

        /// <summary>One of Jiwoo's account cards in the bank app, with its balance.</summary>
        static MarkDef MarkBalance(string id, string claim, string account) => Mark(id, claim, MarkPlace.Bank, $"balance|{account}");

        /// <summary>A note on the calendar, by what it says.</summary>
        static MarkDef MarkNote(string id, string claim, string text) => Mark(id, claim, MarkPlace.Calendar, text);

        /// <summary>The computer's lookup of a number or an account.</summary>
        static MarkDef MarkCheck(string id, string claim, string number) => Mark(id, claim, MarkPlace.Computer, number);

        static MarkDef MarkContact(string id, string claim, string number) => Mark(id, claim, MarkPlace.Contacts, number);

        /// <summary>The newspaper: "warning", "headline", or a local item's or an ad's title.</summary>
        static MarkDef MarkNews(string id, string claim, string key) => Mark(id, claim, MarkPlace.Newspaper, key);

        /// <summary>On a video call: "face" (the caller's face as they talk), or "wave" (once a line with Act("wave") has been said).</summary>
        static MarkDef MarkVideo(string id, string claim, string key) => Mark(id, claim, MarkPlace.Video, key);

        /// <summary>A caller's answer in the transcript, by the line as said (circled with a small button on a Write day).</summary>
        static MarkDef MarkCall(string id, string claim, string line) => Mark(id, claim, MarkPlace.Call, line);

        /// <summary>The bank history's "Today: nothing received yet" row (shown only when no money came in today).</summary>
        static MarkDef MarkNoneToday(string id, string claim) => Mark(id, claim, MarkPlace.Bank, "today|none");

        /// <summary>The item settles these claims too: it is filed under each of them as well.</summary>
        static MarkDef Also(this MarkDef mark, params string[] claims)
        {
            mark.also.AddRange(claims);
            return mark;
        }

        /// <summary>What the caller does on camera while saying the line (a video call), e.g. "wave".</summary>
        static ConvLine Act(this ConvLine line, string act)
        {
            line.act = act;
            return line;
        }

        static EndPaper Paper(Outcome outcome, string headline, string subhead, string body, string note) =>
            new EndPaper { outcome = outcome, headline = headline, subhead = subhead, body = body, verdictNote = note };

        static NewsItem News(string title, string text) => new NewsItem { title = title, text = text };

        /// <summary>
        /// Gives a case's front pages their press photo (Tools/ArtGen/news_photos.py, StreamingAssets/Photos). It shows what
        /// the case is about and is true whichever way the case went.
        /// </summary>
        static List<EndPaper> WithPhoto(string photo, string caption, List<EndPaper> papers)
        {
            foreach (var paper in papers)
            {
                paper.photo = photo;
                paper.photoCaption = caption + " " + PhotoCredit;
            }
            return papers;
        }

        static string PhotoCredit => L("Photo: Seoul Daily", "사진: 서울데일리");

        /// <summary>
        /// The front page of a day's paper when no earlier day was played (the Room scene opened
        /// directly); otherwise yesterday's case, as it went, takes its place.
        /// </summary>
        static void FrontPage(RoomContent room, EndPaper paper)
        {
            var n = room.newspaper;
            n.headline = paper.headline;
            n.subhead = paper.subhead;
            n.photo = paper.photo;
            n.caption = paper.photoCaption;
            n.body = new List<string>(paper.body.Split(new[] { "\n\n" }, StringSplitOptions.RemoveEmptyEntries));
        }

        // Echoes: what an earlier day left behind.

        /// <summary>Marks the echoes as following one case of their day, so another case that day leaves them out.</summary>
        static DayEcho[] OfCase(string scenario, params DayEcho[] echoes)
        {
            foreach (var e in echoes)
                e.scenario = scenario;
            return echoes;
        }

        static DayEcho Echo(int afterDay, Truth truth, OutcomeMask outcomes, EchoKind kind) =>
            new DayEcho { afterDay = afterDay, truth = truth, outcomes = outcomes, kind = kind };

        static DayEcho EchoChat(int afterDay, Truth truth, OutcomeMask outcomes, string chat, string sender, string avatar, string when, string text, bool notify = false)
        {
            var e = Echo(afterDay, truth, outcomes, EchoKind.Chat);
            e.from = chat;
            e.sender = sender;
            e.avatar = avatar;
            e.when = when;
            e.text = text;
            e.notify = notify;
            return e;
        }

        static DayEcho EchoMine(int afterDay, Truth truth, OutcomeMask outcomes, string chat, string when, string text)
        {
            var e = Echo(afterDay, truth, outcomes, EchoKind.Chat);
            e.from = chat;
            e.when = when;
            e.text = text;
            e.outgoing = true;
            return e;
        }

        static DayEcho EchoCard(int afterDay, Truth truth, OutcomeMask outcomes, string text)
        {
            var e = Echo(afterDay, truth, outcomes, EchoKind.DayCard);
            e.text = text;
            return e;
        }

        /// <summary>
        /// A calendar note that day left: put in place of the note on the same date that reads
        /// <paramref name="replaces"/>, or added. <paramref name="picture"/> (a sprite name) becomes
        /// the calendar's picture when the note changes what is drawn on it.
        /// </summary>
        static DayEcho EchoNote(int afterDay, Truth truth, OutcomeMask outcomes, int dom, string text, string replaces = null, string picture = null)
        {
            var e = Echo(afterDay, truth, outcomes, EchoKind.Note);
            e.date = dom;
            var d = new DateTime(2026, 10, dom);
            e.when = L($"{d.ToString("ddd", CultureInfo.InvariantCulture)} {dom}", $"{dom}일 ({KoWeekday(d).Substring(0, 1)})");
            e.text = text;
            e.title = replaces;
            if (!string.IsNullOrEmpty(picture))
                e.image = Tex(picture);
            return e;
        }

        /// <summary>
        /// What an earlier day left that is still there days later: the chats, the notes, the money
        /// and the contacts, but not the day card's line; and nothing pops up again.
        /// </summary>
        static IEnumerable<DayEcho> StillThere(IEnumerable<DayEcho> echoes)
        {
            foreach (var e in echoes)
            {
                if (e.kind == EchoKind.DayCard)
                    continue;
                e.notify = false;
                yield return e;
            }
        }

        /// <summary>Money that came in (+) or went out (-) after that day: a line in the bank history, and the balance with it.</summary>
        static DayEcho EchoBank(int afterDay, Truth truth, OutcomeMask outcomes, string counterparty, string when, string memo, long amount)
        {
            var e = Echo(afterDay, truth, outcomes, EchoKind.BankTransaction);
            e.from = counterparty;
            e.when = when;
            e.title = memo;
            e.amount = amount;
            return e;
        }

        const OutcomeMask Any = OutcomeMask.Any;
        const OutcomeMask Sent = OutcomeMask.GoAlong;
        const OutcomeMask HungUp = OutcomeMask.Refuse;
        const OutcomeMask TooLate = OutcomeMask.Timeout;
        const OutcomeMask Kept = OutcomeMask.Refuse | OutcomeMask.Timeout;
    }
}
