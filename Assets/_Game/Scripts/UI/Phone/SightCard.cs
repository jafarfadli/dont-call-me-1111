using System;
using DontCallMe.Data;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// "What do you see?": a slip of notepaper over the foot of a video call, once the player clicks the caller's face or the
    /// still of the wave. It says both things that could be seen there (<see cref="Sighting"/>); the player looks, and the one
    /// they pick goes into the notebook. The game does not look for them: whether it was right, the morning's paper says.
    /// </summary>
    public class SightCard : VisualElement
    {
        /// <summary>What the slip asks about ("face" or "wave").</summary>
        public string Key { get; }

        /// <param name="hint">Where to look; null when the still shows it.</param>
        /// <param name="still">The moment to look at closely; null for the face, which is on the screen.</param>
        /// <param name="picked">The note picked, and whether it is what the picture shows.</param>
        public SightCard(string key, Sighting sight, bool faked, string hint, VisualElement still, Action<string, bool> picked, Action close)
        {
            Key = key;
            AddToClassList("sight");
            var top = UIKit.Div("sight__top");
            if (still != null)
                top.Add(still);
            var words = UIKit.Div("sight__words");
            words.Add(UIKit.Balanced(UIKit.Text(Loc.T("What do you see?"), "sight__title")));
            if (hint != null)
                words.Add(UIKit.Balanced(UIKit.Text(hint, "sight__hint")));
            top.Add(words);
            Add(top);
            Add(Note(sight.real, () => picked(sight.real, !faked)));
            Add(Note(sight.faked, () => picked(sight.faked, faked)));
            var later = new Button(close) { focusable = false, text = Loc.T("Not sure yet") };
            later.AddToClassList("sight__later");
            Add(later);
            // The slip is no part of the picture behind it.
            RegisterCallback<ClickEvent>(e => e.StopPropagation());
            schedule.Execute(() => AddToClassList("sight--in")).ExecuteLater(20);
        }

        static Button Note(string text, Action pick)
        {
            var b = new Button(pick) { focusable = false };
            b.AddToClassList("sight__note");
            var label = UIKit.Balanced(UIKit.Text(text, "sight__text"));
            label.pickingMode = PickingMode.Ignore;
            b.Add(label);
            return b;
        }
    }
}
