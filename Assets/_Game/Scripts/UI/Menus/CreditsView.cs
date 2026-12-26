using System;
using DontCallMe.Data;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// Who made the game and what it is made with, on paper, opened from the title screen's
    /// Settings. Sources and licences in full: Assets/_Game/Audio/Sfx/CREDITS.md and the OFL files
    /// beside the fonts.
    /// </summary>
    public class CreditsView
    {
        public VisualElement Root { get; }

        public CreditsView(Action onBack)
        {
            Root = UIKit.Div("menu-card", "paper", "credits");
            Root.Add(UIKit.Text(Loc.T("CREDITS"), "menu-card__title"));
            Root.Add(UIKit.Div("rule"));
            Root.Add(Row(Loc.T("Made by"), "Don't Call Me Team  ·  JF  ·  DT  ·  YK  ·  JH", true));
            Root.Add(Row(Loc.T("Voices and music"), Loc.T("Made with ElevenLabs")));
            Root.Add(Row(Loc.T("Sound effects"), Loc.T("ElevenLabs, Kenney (kenney.nl), and from Freesound: C-V, deleted_user_2104797, Geoff-Bremner-Audio, guidofm, OwlStorm, silencyo, swidmark, Vrymaa (all CC0)")));
            Root.Add(Row(Loc.T("Fonts"), Loc.T("Do Hyeon, Nanum Gothic, Nanum Myeongjo, Gaegu, DM Serif Display, Crimson Text (SIL Open Font License)")));
            Root.Add(Row(Loc.T("Engine"), Loc.T("Made with Unity")));
            var note = UIKit.Div("credits__note");
            note.Add(UIKit.Balanced(UIKit.Text(Loc.T("Every person, company, account and phone number in this game is made up. Only 112 (police), 119 (fire and ambulance) and 1332 (financial fraud) are real."), "credits__note-text")));
            note.Add(UIKit.Text(Loc.T("If a real call worries you: hang up, then call the number you already know."), "credits__note-text", "credits__note-text--strong"));
            Root.Add(note);
            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Back"), onBack, "btn--blue"));
            Root.Add(buttons);
        }

        static VisualElement Row(string label, string value, bool big = false)
        {
            var row = UIKit.Div("credits__row");
            row.Add(UIKit.Text(label, "credits__label"));
            row.Add(UIKit.Balanced(UIKit.Text(value, "credits__value", big ? "credits__value--big" : null)));
            return row;
        }
    }
}
