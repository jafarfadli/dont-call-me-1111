using System;
using DontCallMe.Data;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The first steps after a real scam: whom to call and what to ask for, an app that catches calls, the papers and
    /// their deadline. Opened from the next morning's rule and from Case Files. This card speaks about the real world, so
    /// nothing on it is made up: the steps are the Financial Supervisory Service's and the police's advice for South Korea
    /// (korea.kr, checked on 26 December 2026). Check them again when they get old.
    /// </summary>
    public class HelpCard
    {
        public VisualElement Root { get; }

        public HelpCard(Action onClose)
        {
            Root = UIKit.Div("modal");
            var box = UIKit.Div("modal__box", "paper", "help-card");
            box.Add(UIKit.Text(Loc.T("OUTSIDE THE GAME"), "section"));
            box.Add(UIKit.Text(Loc.T("If it really happens to you"), "help-card__title"));

            var first = Step(1, "Call at once", "Ask them to freeze the account you sent the money to. Every minute counts.");
            var numbers = UIKit.Div("help-numbers");
            numbers.Add(Number("112", "Police"));
            numbers.Add(Number("1332", "Financial Supervisory Service"));
            numbers.Add(Number(Loc.T("Your bank"), "The number on your card"));
            first.Q(className: "help-step__body").Add(numbers);
            box.Add(first);
            box.Add(Step(2, "Did you install an app or open a link?", "Turn on flight mode and use another phone. A scam app can catch your calls, even to the police or the bank."));
            box.Add(Step(3, "Within three business days", "Get a report from the police and take it to the bank with the claim form, to ask for the money back."));
            box.Add(Step(4, "Tell someone", "It happens to careful people every day. It is not your fault, and you do not have to sort it out alone."));
            box.Add(UIKit.Balanced(UIKit.Text(Loc.T("These steps are for South Korea (checked in December 2026). In another country, call your bank first, then the police."), "help-card__note")));

            var buttons = UIKit.Div("modal__buttons");
            buttons.Add(UIKit.Btn(Loc.T("Close"), onClose, "btn--blue"));
            box.Add(buttons);
            Root.Add(box);
        }

        /// <summary>The small underlined line that opens the card.</summary>
        public static Button Link(Action onOpen, params string[] classes)
        {
            var link = UIKit.Btn(Loc.T("If it really happens to you"), onOpen, "files-log");
            link.With(classes);
            return link;
        }

        static VisualElement Step(int number, string head, string text)
        {
            var row = UIKit.Div("help-step");
            row.Add(UIKit.Text(number.ToString(), "help-step__n"));
            var body = UIKit.Div("help-step__body");
            body.Add(UIKit.Text(Loc.T(head), "help-step__head"));
            body.Add(UIKit.Balanced(UIKit.Text(Loc.T(text), "help-step__text")));
            row.Add(body);
            return row;
        }

        static VisualElement Number(string number, string whose)
        {
            var chip = UIKit.Div("help-number");
            chip.Add(UIKit.Text(number, "help-number__big"));
            chip.Add(UIKit.Text(Loc.T(whose), "help-number__whose"));
            return chip;
        }
    }
}
