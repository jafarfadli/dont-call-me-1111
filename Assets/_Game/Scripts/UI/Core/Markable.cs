using System;
using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Makes an item in a panel or app circleable for the case notebook when today's case has a
    /// mark for it: it lights up under the pointer, a click draws an ink ring round it and files a
    /// copy under its claim, and a second click lets go of it. Items without a mark stay plain text.
    /// </summary>
    public static class Markable
    {
        /// <summary>The items in the panels and apps that are open now, and the mark each one stands for.</summary>
        static readonly List<(VisualElement item, string mark)> open = new List<(VisualElement, string)>();

        /// <summary>The item for this mark can be seen and circled now.</summary>
        public static bool InSight(string markId)
        {
            foreach (var (item, mark) in open)
                if (mark == markId && Seen(item))
                    return true;
            return false;
        }

        static bool Seen(VisualElement item)
        {
            if (item.panel == null || !(item.worldBound.height > 1f))
                return false;
            for (var e = item; e != null; e = e.hierarchy.parent)
                if (e.resolvedStyle.display == DisplayStyle.None || e.resolvedStyle.visibility == Visibility.Hidden)
                    return false;
            return true;
        }

        /// <param name="text">The item as the notebook quotes it.</param>
        /// <param name="where">Where it was, e.g. "Desk drawer: Lease contract (Unit 302)".</param>
        /// <param name="handle">
        /// A small button inside the item that circles it, when a click on the item itself already
        /// does something else (a caller's line on a Write day pins it). Null: the item is the button.
        /// </param>
        /// <param name="ask">
        /// For something the player has to judge by eye: a click asks first what they see, and hands over the way to file
        /// the answer (its words, and whether they are right). Null: the item is filed as <paramref name="text"/> says.
        /// </param>
        /// <returns>True when the item can be circled today.</returns>
        public static bool Attach(VisualElement item, UIManager ui, MarkPlace place, string key, string text, string where, VisualElement handle = null,
                                  Action<Action<string, bool>> ask = null)
        {
            var notebook = ui != null ? ui.Notebook : null;
            var mark = notebook?.Find(place, key);
            if (mark == null)
                return false;
            var button = handle ?? item;
            item.AddToClassList("markable");
            item.EnableInClassList("markable--glow", notebook.help == NotebookHelp.Guided);
            button.tooltip = Loc.T("Click to circle it for your notebook");
            var ring = new InkRing(mark.id);
            item.Add(ring);
            bool circled = notebook.IsMarked(mark.id);
            if (handle != null)
            {
                handle.AddToClassList("mark-handle");
                item.Add(handle);
            }

            void Refresh()
            {
                bool on = notebook.IsMarked(mark.id);
                item.EnableInClassList("markable--on", on);
                // Circled just now: the pen goes round. Off again, the ring is only a hint under the pointer.
                if (on && !circled)
                    ring.Draw();
                else if (on != circled)
                    ring.Show();
                circled = on;
                button.tooltip = Loc.T(on ? "Circled. Click again to remove the circle" : "Click to circle it for your notebook");
                if (handle is Label label)
                    label.text = Loc.T(on ? "Circled" : "Circle");
            }

            void Opened()
            {
                notebook.Changed += Refresh;
                open.RemoveAll(o => o.item.panel == null);
                open.Add((item, mark.id));
            }

            item.RegisterCallback<AttachToPanelEvent>(_ => Opened());
            item.RegisterCallback<DetachFromPanelEvent>(_ =>
            {
                notebook.Changed -= Refresh;
                open.RemoveAll(o => o.item == item);
            });
            if (item.panel != null)
                Opened();
            void File(string said, bool right)
            {
                bool was = notebook.IsMarked(mark.id);
                notebook.Toggle(mark, said, where, !right);
                Sfx.Play(was ? Sfx.Paper : Sfx.Pen, was ? 0.4f : 0.9f);
            }

            button.RegisterCallback<ClickEvent>(e =>
            {
                if (ask != null && !notebook.IsMarked(mark.id))
                    ask(File);
                else
                    File(text, true);
                e.StopPropagation();
            });
            Refresh();
            return true;
        }
    }
}
