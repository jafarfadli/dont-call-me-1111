using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// CheckFirst on the phone (the Story's: Doyun has no computer at hand): type or pick a phone number or
    /// an account, see who owns it and what people reported. The same records as the computer's site.
    /// </summary>
    public class CheckFirstApp : PhoneApp
    {
        public override string Id => "checkfirst";
        public override string Name => Loc.T("CheckFirst");
        public override string Icon => "app_checkfirst";

        public override PhoneScreen CreateHome() => new CheckScreen(this);

        class CheckScreen : PhoneScreen
        {
            readonly CheckFirstApp app;
            readonly TextField field;
            readonly VisualElement chips;
            readonly VisualElement result;

            public CheckScreen(CheckFirstApp app) : base(app.Phone, Loc.T("CheckFirst"), "#4A6A9E")
            {
                this.app = app;
                Content.Add(UIKit.Text(Loc.T("Whose number or account is it?"), "pcheck__prompt"));
                // Tab raises and lowers the phone: it must not also land in the field, or the reply keys would be typed there.
                field = new TextField { tabIndex = -1 };
                field.AddToClassList("pcheck__field");
                field.textEdition.placeholder = Loc.T("Number or account");
                field.RegisterCallback<KeyDownEvent>(e =>
                {
                    if (e.keyCode == KeyCode.Return || e.keyCode == KeyCode.KeypadEnter)
                        Check(field.value);
                    else if (e.character != 0 || e.keyCode == KeyCode.Backspace)
                        Sfx.Play(Sfx.Key, 0.55f);
                }, TrickleDown.TrickleDown);
                Content.Add(field);
                Content.Add(UIKit.Btn(Loc.T("Check"), () => Check(field.value), "btn--blue"));
                chips = UIKit.Div("chip-row");
                Content.Add(chips);
                result = UIKit.Div("pcheck__result");
                Content.Add(result);
            }

            public override void OnShow()
            {
                chips.Clear();
                foreach (var f in app.Phone.UI.SuggestedFacts(FactKind.Phone, FactKind.Account))
                {
                    var fact = f;
                    var chip = UIKit.Div("chip");
                    var label = UIKit.Text(fact.value, "chip__label");
                    label.pickingMode = PickingMode.Ignore;
                    chip.Add(label);
                    chip.RegisterCallback<ClickEvent>(e =>
                    {
                        Check(fact.value);
                        e.StopPropagation();
                    });
                    chips.Add(chip);
                }
            }

            void Check(string query)
            {
                result.Clear();
                if (FactText.Digits(query).Length < 3)
                    return;
                field.value = query;
                Sfx.Play(Sfx.Click, 0.6f);
                PlaytestLog.Log("lookup", query);
                var number = app.Dir.FindNumber(query);
                var account = number == null ? app.Dir.FindAccount(query) : null;
                var card = UIKit.Div("pcheck__card");
                if (number == null && account == null)
                {
                    card.Add(UIKit.Text(query, "pcheck__what"));
                    card.Add(UIKit.Text(Loc.T("Nothing on record. Check the digits."), "pcheck__note"));
                    result.Add(card);
                    return;
                }
                card.Add(UIKit.Text(number != null ? number.number : $"{account.bank} {account.number}", "pcheck__what"));
                card.Add(UIKit.Text(number != null ? number.owner : account.holder, "pcheck__owner"));
                if (number != null && number.official)
                    card.Add(UIKit.Text(Loc.T("OFFICIAL NUMBER"), "pcheck__official"));
                card.Add(UIKit.Text(number != null ? number.note : account.note, "pcheck__note"));
                var reports = number != null ? number.reports : account.reports;
                int count = reports.Count;
                card.Add(UIKit.Text(count > 1 ? Loc.F("{0} reports", count) : count == 1 ? Loc.T("1 report") : Loc.T("No reports"),
                                    "pcheck__count", count > 0 ? "pcheck__count--bad" : "pcheck__count--clean"));
                foreach (string r in reports)
                    card.Add(UIKit.Text(r, "pcheck__report"));
                if (count == 0 && (number == null || !number.official))
                    card.Add(UIKit.Text(Loc.T("No reports doesn't mean safe: new numbers start clean."), "pcheck__tip"));
                result.Add(card);
                UIKit.ScrollToEnd(Body);
            }
        }
    }
}
