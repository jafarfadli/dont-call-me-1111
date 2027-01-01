using System;
using System.Collections.Generic;
using System.Linq;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The back of the lenders' red letter, where Doyun keeps his list in chapter 2: who knew what, before anybody
    /// could have known it. In his own hand.
    /// </summary>
    public class StoryList
    {
        public VisualElement Root { get; }

        /// <param name="names">Each with a remark after it; the last ones may be <paramref name="fresh"/>.</param>
        /// <param name="fresh">How many at the end he has only just written: they get his circle.</param>
        public StoryList(string heading, IReadOnlyList<(string name, string remark)> names, int fresh = 0)
        {
            Root = UIKit.Div("story-letter-shade");
            var paper = UIKit.Div("story-letter", "story-list");
            // The print of the other side shows through at the top.
            paper.Add(UIKit.Div("story-letter__flap", "story-list__flap"));
            paper.Add(UIKit.Balanced(UIKit.Text(heading, "story-list__heading")));
            for (int i = 0; i < names.Count; i++)
            {
                var (name, remark) = names[i];
                bool now = i >= names.Count - fresh;
                var row = UIKit.Div("story-list__row", now ? "story-list__row--new" : null);
                row.Add(UIKit.Text(name, "story-list__name"));
                if (!string.IsNullOrEmpty(remark))
                    row.Add(UIKit.Text(remark, "story-list__remark"));
                paper.Add(row);
            }
            paper.Add(UIKit.Text(Loc.T("Space  go on"), "story-letter__hint"));
            Root.Add(paper);
            Root.schedule.Execute(() => paper.AddToClassList("story-letter--in")).ExecuteLater(30);
        }
    }

    /// <summary>
    /// The page Prosecutor Cha sends at 19:00: a photo of a printed list, everything on it blacked out but one line under
    /// yellow marker.
    /// </summary>
    public class StoryFilePage
    {
        public VisualElement Root { get; }

        public StoryFilePage(string title, string number, string name, string amount, string date)
        {
            Root = UIKit.Div("story-letter-shade");
            var page = UIKit.Div("story-file");
            var head = UIKit.Div("story-file__head");
            head.Add(UIKit.Text(title, "story-file__title"));
            head.Add(UIKit.Text(number, "story-file__number"));
            page.Add(head);
            // How long the black bars are: names, dates and sums that are not for him.
            var bars = new[] { (0.7f, 0.8f, 0.6f), (0.5f, 0.8f, 0.9f), (0.8f, 0.8f, 0.7f), (0.6f, 0.8f, 0.5f), (0f, 0f, 0f), (0.7f, 0.8f, 0.8f), (0.5f, 0.8f, 0.6f), (0.8f, 0.8f, 0.9f) };
            foreach (var (a, b, c) in bars)
            {
                bool open = a <= 0f;
                var row = UIKit.Div("story-file__row", open ? "story-file__row--open" : null);
                Cell(name, a);
                Cell(date, b);
                Cell(amount, c);
                page.Add(row);

                void Cell(string text, float width)
                {
                    var cell = UIKit.Div("story-file__cell");
                    if (open)
                    {
                        cell.Add(UIKit.Text(text, "story-file__text"));
                    }
                    else
                    {
                        var bar = UIKit.Div("story-file__bar");
                        bar.style.width = Length.Percent(width * 100f);
                        cell.Add(bar);
                    }
                    row.Add(cell);
                }
            }
            page.Add(UIKit.Text(Loc.T("Space  go on"), "story-letter__hint"));
            Root.Add(page);
            Root.schedule.Execute(() => page.AddToClassList("story-letter--in")).ExecuteLater(30);
        }
    }

    /// <summary>
    /// Chapter 3: what the family finder shows on Mom's phone: a map of that corner of Seoul with a dot on it, whose it
    /// is, where, and since when it has been silent. Drawn by Tools/ArtGen/story_photos.py.
    /// </summary>
    public class StoryMap
    {
        /// <summary>The station on the picture, from its upper left corner.</summary>
        static readonly Vector2 Station = new Vector2(0.522f, 0.505f);

        public VisualElement Root { get; }

        public StoryMap(string title, string who, string where, string status)
        {
            Root = UIKit.Div("story-letter-shade");
            var card = UIKit.Div("story-map");
            card.Add(UIKit.Text(title, "story-map__title"));
            var picture = UIKit.Div("story-map__picture");
            UIKit.SetImage(picture, UISkin.Tex(Loc.Ko ? "st_map_ko" : "st_map"));
            var dot = UIKit.Div("story-map__dot");
            dot.style.left = Length.Percent(Station.x * 100f);
            dot.style.top = Length.Percent(Station.y * 100f);
            picture.Add(dot);
            card.Add(picture);
            var foot = UIKit.Div("story-map__foot");
            foot.Add(UIKit.Icon("pt_st_siwoo", "story-map__face"));
            var words = UIKit.Div("story-map__words");
            words.Add(UIKit.Text(who, "story-map__who"));
            words.Add(UIKit.Text(where, "story-map__where"));
            words.Add(UIKit.Text(status, "story-map__status"));
            foot.Add(words);
            card.Add(foot);
            card.Add(UIKit.Text(Loc.T("Space  go on"), "story-letter__hint"));
            Root.Add(card);
            Root.schedule.Execute(() => card.AddToClassList("story-letter--in")).ExecuteLater(30);
        }
    }

    /// <summary>
    /// Chapter 4: the ring's own card about somebody it is ringing: what it knows, from which source, what to say, and in
    /// red what must never be said. It stands at the left edge for as long as they are on the line; under it, how long the
    /// team leader will go on looking the other way.
    /// </summary>
    public class StoryCallCard
    {
        public VisualElement Root { get; }

        readonly VisualElement never;
        readonly VisualElement patience;

        /// <param name="low">A clock is running over it.</param>
        /// <param name="foot">What the dots at its foot count; null: how long Jang puts up with him.</param>
        public StoryCallCard(DontCallMe.Story.CallCard card, bool low = false, string foot = null)
        {
            Root = Sheet(card, out never);
            Root.AddToClassList("callcard--side");
            Root.EnableInClassList("callcard--low", low);
            var bottom = UIKit.Div("callcard__foot");
            bottom.Add(UIKit.Text(foot ?? Loc.T("Jang's patience"), "callcard__foot-label"));
            patience = UIKit.Div("callcard__dots");
            bottom.Add(patience);
            Root.Add(bottom);
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
            Root.pickingMode = PickingMode.Ignore;
            Root.schedule.Execute(() => Root.AddToClassList("callcard--in")).ExecuteLater(30);
        }

        static VisualElement Sheet(DontCallMe.Story.CallCard card, out VisualElement never)
        {
            var sheet = UIKit.Div("callcard");
            var head = UIKit.Div("callcard__head");
            head.Add(UIKit.Text(card.name, "callcard__name"));
            head.Add(UIKit.Text(card.source, "callcard__source"));
            sheet.Add(head);
            sheet.Add(UIKit.Balanced(UIKit.Text(card.line, "callcard__line")));
            foreach (string known in card.know)
            {
                var row = UIKit.Div("callcard__row");
                row.Add(UIKit.Div("callcard__bullet"));
                row.Add(UIKit.Balanced(UIKit.Text(known, "callcard__known")));
                sheet.Add(row);
            }
            sheet.Add(UIKit.Text(Loc.T("Say"), "callcard__label"));
            foreach (string say in card.say)
                sheet.Add(UIKit.Balanced(UIKit.Text(say, "callcard__say")));
            never = UIKit.Div("callcard__never");
            never.Add(UIKit.Text(Loc.T("Never"), "callcard__label", "callcard__label--never"));
            foreach (string red in card.never)
                never.Add(UIKit.Balanced(UIKit.Text(red, "callcard__not")));
            never.Add(UIKit.Div("callcard__ring"));
            sheet.Add(never);
            return sheet;
        }

        /// <summary>He has used it: his pen goes round what must never be said.</summary>
        public void RingNever() => never.AddToClassList("callcard__never--used");

        public void SetPatience(int left, int whole)
        {
            patience.Clear();
            for (int i = 0; i < whole; i++)
                patience.Add(UIKit.Div("callcard__dot", i < left ? "callcard__dot--left" : null));
            Root.EnableInClassList("callcard--tired", left <= 1);
        }

        /// <summary>The card in his hand, to be read before the call.</summary>
        public static VisualElement Whole(DontCallMe.Story.CallCard card)
        {
            var shade = UIKit.Div("story-letter-shade");
            var sheet = Sheet(card, out _);
            sheet.AddToClassList("callcard--whole");
            sheet.Add(UIKit.Text(Loc.T("Space  go on"), "story-letter__hint"));
            shade.Add(sheet);
            shade.schedule.Execute(() => sheet.AddToClassList("story-letter--in")).ExecuteLater(30);
            return shade;
        }
    }

    /// <summary>Chapter 4: the contract that lies on the last desk, with a signature and a seal under it.</summary>
    public class StoryLease
    {
        public VisualElement Root { get; }

        public StoryLease(string title, IReadOnlyList<(string label, string value)> rows, string signature, string signed)
        {
            Root = UIKit.Div("story-letter-shade");
            var page = UIKit.Div("story-lease");
            page.Add(UIKit.Text(title, "story-lease__title"));
            foreach (var (label, value) in rows)
            {
                var row = UIKit.Div("story-lease__row");
                row.Add(UIKit.Text(label, "story-lease__label"));
                row.Add(UIKit.Text(value, "story-lease__value"));
                page.Add(row);
            }
            // The small print nobody reads.
            for (int i = 0; i < 4; i++)
            {
                var print = UIKit.Div("story-lease__print");
                print.style.width = Length.Percent(new[] { 100f, 94f, 98f, 62f }[i]);
                page.Add(print);
            }
            var foot = UIKit.Div("story-lease__foot");
            foot.Add(UIKit.Text(signed, "story-lease__label", "story-lease__signed"));
            foot.Add(UIKit.Text(signature, "story-lease__signature"));
            var seal = UIKit.Div("story-lease__seal");
            seal.Add(UIKit.Text(Loc.Ko ? "한도윤\n인" : "HAN\nDOYUN", "story-lease__seal-text"));
            foot.Add(seal);
            page.Add(foot);
            page.Add(UIKit.Text(Loc.T("Space  go on"), "story-letter__hint"));
            Root.Add(page);
            Root.schedule.Execute(() => page.AddToClassList("story-letter--in")).ExecuteLater(30);
        }
    }

    /// <summary>The door's peephole before his eye: the corridor in a small round glass, and black around it.</summary>
    public class StoryPeephole
    {
        public VisualElement Root { get; }

        public StoryPeephole()
        {
            Root = UIKit.Div("story-peephole");
            Root.Add(UIKit.Div("story-peephole__side"));
            Root.Add(UIKit.Div("story-peephole__glass"));
            Root.Add(UIKit.Div("story-peephole__side"));
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
        }
    }

    /// <summary>
    /// The rings on what can be looked at in a room, for as long as the player may look around: they sit on the things as
    /// the view turns, and give way under the cursor.
    /// </summary>
    public class StorySpots
    {
        public VisualElement Root { get; }
        readonly List<VisualElement> rings = new List<VisualElement>();

        public StorySpots(int count)
        {
            Root = UIKit.Div("story-spots");
            for (int i = 0; i < count; i++)
            {
                var ring = UIKit.Div("story-spot");
                rings.Add(ring);
                Root.Add(ring);
            }
            Root.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
        }

        /// <param name="screen">Where the thing is on the screen, from the lower left; null: out of sight, or not to be pointed out.</param>
        public void Put(int index, Vector2? screen, bool hover)
        {
            var ring = rings[index];
            ring.Hide(!screen.HasValue || Root.panel == null);
            if (!screen.HasValue || Root.panel == null)
                return;
            var at = RuntimePanelUtils.ScreenToPanel(Root.panel, new Vector2(screen.Value.x, Screen.height - screen.Value.y));
            ring.style.left = at.x;
            ring.style.top = at.y;
            ring.EnableInClassList("story-spot--hover", hover);
        }
    }

    /// <summary>
    /// The search for Mom, at the left edge of the night bus: the hour, how long is left until 23:47, what the calls have
    /// brought, and the places he can get off for. The calls are made from the phone's contacts; every one costs
    /// minutes, and so does every way.
    /// </summary>
    public class SearchSheet
    {
        public VisualElement Root { get; }

        readonly Label time;
        readonly Label left;
        readonly Label status;
        readonly VisualElement calls;
        readonly VisualElement places;
        readonly Label placesTitle;

        public SearchSheet(string title, string what)
        {
            Root = UIKit.Div("story-recovery", "paper", "story-search");
            Root.Add(UIKit.Text(title, "section"));
            time = UIKit.Text("", "story-recovery__time");
            Root.Add(time);
            left = UIKit.Text("", "story-search__left");
            Root.Add(left);
            status = UIKit.Balanced(UIKit.Text(what, "story-recovery__status"));
            Root.Add(status);
            calls = UIKit.Div("story-recovery__calls");
            calls.Hide(true);
            Root.Add(calls);
            placesTitle = UIKit.Text(Loc.T("Get off the bus"), "section", "story-search__section");
            Root.Add(placesTitle);
            places = UIKit.Div("story-search__places");
            Root.Add(places);
            SetPlaces(Array.Empty<(string, string, string, Action)>());
        }

        public void SetTime(string now, int minutesLeft)
        {
            time.text = now;
            left.text = minutesLeft >= 60 ? Loc.F("{0} h {1} min until 23:47", minutesLeft / 60, minutesLeft % 60) : Loc.F("{0} min until 23:47", Mathf.Max(0, minutesLeft));
            time.EnableInClassList("story-recovery__time--urgent", minutesLeft < 60);
        }

        /// <param name="tone">"good", "bad" or null.</param>
        public void SetStatus(string text, string tone = null)
        {
            status.text = LineBreaks.KeepTogether(text);
            status.EnableInClassList("story-recovery__status--good", tone == "good");
            status.EnableInClassList("story-recovery__status--bad", tone == "bad");
        }

        /// <summary>A call that has been made, or a place he has been to: who or where, and what came of it.</summary>
        /// <param name="tone">"good", "told" or null.</param>
        public void Add(string who, string outcome, string tone = null)
        {
            calls.Hide(false);
            calls.Children().FirstOrDefault(c => (string)c.userData == who)?.RemoveFromHierarchy();
            var row = UIKit.Div("story-recovery__call");
            row.userData = who;
            row.Add(UIKit.Div("story-recovery__dot", tone != null ? "story-recovery__dot--" + tone : null));
            row.Add(UIKit.Balanced(UIKit.Text($"<b>{who}:</b> {outcome}", "story-recovery__outcome")));
            calls.Add(row);
        }

        /// <summary>Where he can go now, and how long it takes.</summary>
        public void SetPlaces(IReadOnlyList<(string name, string where, string minutes, Action go)> list)
        {
            places.Clear();
            placesTitle.Hide(list.Count == 0);
            foreach (var (name, where, minutes, go) in list)
            {
                var row = UIKit.Div("story-search__place");
                var text = UIKit.Div("story-search__name");
                text.Add(UIKit.Text(name, "story-search__title"));
                text.Add(UIKit.Text(where, "story-search__where"));
                row.Add(text);
                row.Add(UIKit.Btn(Loc.F("Go ({0})", minutes), go, "btn--green", "story-search__go"));
                places.Add(row);
            }
        }

        /// <summary>He is on his way, or on the phone: nowhere to go from here.</summary>
        public void SetBusy(bool on) => places.SetEnabled(!on);
    }
}
