using System;
using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Story;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Chapter 5: the back of the red letter again, and this time all of it: who could have known each of the things the
    /// ring knew. A square is a question; whoever cannot have known one of them is out. The pen goes round whoever is left.
    /// </summary>
    public class StoryBoard
    {
        public VisualElement Root { get; }

        /// <summary>Everybody who can be struck out has been.</summary>
        public bool Done { get; private set; }
        /// <summary>The row the number keys work on.</summary>
        public int At { get; private set; }
        /// <summary>How many squares cleared nobody although another one in their row would have.</summary>
        public int Missed { get; private set; }

        readonly IReadOnlyList<StoryContent.Suspect> people;
        readonly List<VisualElement> rows = new List<VisualElement>();
        readonly Button[,] cells;
        readonly bool[,] asked;
        readonly bool[] struck;
        readonly Label remark;
        readonly Label hint;

        public StoryBoard(string heading, string how, IReadOnlyList<(string fact, string when)> facts, IReadOnlyList<StoryContent.Suspect> people)
        {
            this.people = people;
            cells = new Button[people.Count, facts.Count];
            asked = new bool[people.Count, facts.Count];
            struck = new bool[people.Count];
            Root = UIKit.Div("story-letter-shade");
            var paper = UIKit.Div("story-letter", "story-list", "story-board");
            paper.Add(UIKit.Div("story-letter__flap", "story-list__flap"));
            paper.Add(UIKit.Text(heading, "story-list__heading"));
            var head = UIKit.Div("story-board__row", "story-board__row--head");
            head.Add(UIKit.Div("story-board__name"));
            for (int f = 0; f < facts.Count; f++)
            {
                var cell = UIKit.Div("story-board__fact");
                cell.Add(UIKit.Text($"{f + 1}", "story-board__number"));
                cell.Add(UIKit.Text(facts[f].fact, "story-board__what"));
                cell.Add(UIKit.Text(facts[f].when, "story-board__when"));
                head.Add(cell);
            }
            paper.Add(head);
            for (int p = 0; p < people.Count; p++)
            {
                int person = p;
                var row = UIKit.Div("story-board__row");
                var name = UIKit.Div("story-board__name");
                name.Add(UIKit.Text(people[p].name, "story-board__who"));
                name.Add(UIKit.Div("story-board__line"));
                name.Add(UIKit.Div("story-board__ring"));
                row.Add(name);
                for (int f = 0; f < facts.Count; f++)
                {
                    int fact = f;
                    var b = new Button(() => Pick(person, fact)) { focusable = false, text = "" };
                    b.AddToClassList("story-board__cell");
                    row.Add(b);
                    cells[p, f] = b;
                }
                row.RegisterCallback<PointerEnterEvent>(e => Select(person));
                rows.Add(row);
                paper.Add(row);
            }
            remark = UIKit.Balanced(UIKit.Text(how, "story-board__remark"));
            paper.Add(remark);
            hint = UIKit.Text(Loc.T("Click a square, or keys 1 to 4 for the row with the mark"), "story-letter__hint");
            paper.Add(hint);
            Root.Add(paper);
            Select(0);
            Root.schedule.Execute(() => paper.AddToClassList("story-letter--in")).ExecuteLater(30);
        }

        void Select(int person)
        {
            if (Done || struck[person])
                return;
            At = person;
            for (int i = 0; i < rows.Count; i++)
                rows[i].EnableInClassList("story-board__row--at", i == person);
        }

        /// <summary>Could they have known it? The square says yes or no, and the line below says why.</summary>
        public void Pick(int person, int fact)
        {
            if (Done || person < 0 || person >= people.Count || fact < 0 || fact >= cells.GetLength(1) || struck[person])
                return;
            Select(person);
            var (knew, why) = people[person].facts[fact];
            remark.text = LineBreaks.KeepTogether($"{people[person].name}: {why}");
            if (asked[person, fact])
                return;
            asked[person, fact] = true;
            cells[person, fact].Add(new PenMark(knew));
            cells[person, fact].AddToClassList("story-board__cell--asked");
            if (knew)
            {
                Sfx.Play(Sfx.Pen, 0.5f);
                if (CanBeStruck(person))
                    Missed++;
                return;
            }
            struck[person] = true;
            rows[person].AddToClassList("story-board__row--out");
            rows[person].RemoveFromClassList("story-board__row--at");
            Sfx.Play(Sfx.Pen);
            int next = Array.FindIndex(struck, s => !s);
            for (int i = 0; i < struck.Length; i++)
                if (!struck[i] && CanBeStruck(i))
                {
                    if (next >= 0 && !CanBeStruck(next))
                        next = i;
                    Select(next);
                    return;
                }
            Finish();
        }

        bool CanBeStruck(int person) => Array.Exists(people[person].facts, f => !f.knew);

        void Finish()
        {
            Done = true;
            for (int i = 0; i < rows.Count; i++)
            {
                rows[i].RemoveFromClassList("story-board__row--at");
                if (struck[i])
                    continue;
                rows[i].AddToClassList("story-board__row--left");
                for (int f = 0; f < cells.GetLength(1); f++)
                    if (!asked[i, f])
                        cells[i, f].Add(new PenMark(true));
            }
            hint.text = Loc.T("Space  go on");
            Root.schedule.Execute(() => Sfx.Play(Sfx.Suspense, 0.5f)).ExecuteLater(350);
        }
    }

    /// <summary>A tick or a cross in red ballpoint.</summary>
    public class PenMark : VisualElement
    {
        readonly bool yes;

        public PenMark(bool yes)
        {
            this.yes = yes;
            AddToClassList("story-board__mark");
            pickingMode = PickingMode.Ignore;
            generateVisualContent += Draw;
        }

        void Draw(MeshGenerationContext context)
        {
            float w = contentRect.width, h = contentRect.height;
            if (w < 4f || h < 4f)
                return;
            var pen = context.painter2D;
            pen.lineWidth = Mathf.Max(3f, h * 0.1f);
            pen.lineCap = LineCap.Round;
            pen.lineJoin = LineJoin.Round;
            pen.strokeColor = yes ? new Color(0.18f, 0.25f, 0.36f) : new Color(0.75f, 0.22f, 0.17f);
            Vector2 P(float x, float y) => new Vector2(w * 0.5f + (x - 0.5f) * h, y * h);
            pen.BeginPath();
            if (yes)
            {
                pen.MoveTo(P(0.14f, 0.54f));
                pen.LineTo(P(0.4f, 0.84f));
                pen.BezierCurveTo(P(0.52f, 0.5f), P(0.7f, 0.28f), P(0.94f, 0.1f));
                pen.Stroke();
                return;
            }
            pen.MoveTo(P(0.16f, 0.14f));
            pen.BezierCurveTo(P(0.4f, 0.34f), P(0.66f, 0.62f), P(0.86f, 0.9f));
            pen.Stroke();
            pen.BeginPath();
            pen.MoveTo(P(0.86f, 0.12f));
            pen.BezierCurveTo(P(0.62f, 0.38f), P(0.36f, 0.66f), P(0.14f, 0.88f));
            pen.Stroke();
        }
    }
}
