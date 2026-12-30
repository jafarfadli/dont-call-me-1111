using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// "Nuri Card Care", the app a caller has Doyun install in chapter 2. It says he is protected. What it does is send
    /// his calls to the ring, name its callers for him, and keep his family's calls away: it even lists those.
    /// </summary>
    public class CareApp : PhoneApp
    {
        public override string Id => "care";
        public override string Name => Loc.T("Card Care");
        public override string Icon => "app_care";

        /// <summary>Whose calls it has kept from him today, and how many.</summary>
        public readonly List<(string who, int calls)> Blocked = new List<(string, int)>();

        public override int Badge => 0;

        public override PhoneScreen CreateHome()
        {
            var s = new PhoneScreen(Phone, Loc.T("Nuri Card Care"), "#3F6FA8");
            var seal = UIKit.Div("care__seal");
            seal.Add(UIKit.Icon("app_care", "care__shield"));
            seal.Add(UIKit.Text(Loc.T("You are protected"), "care__title"));
            seal.Add(UIKit.Balanced(UIKit.Text(Loc.T("Dangerous calls are kept away from you."), "care__text"), true));
            s.Content.Add(seal);
            s.Content.Add(UIKit.Text(Loc.T("Blocked today"), "section"));
            if (Blocked.Count == 0)
                s.Content.Add(UIKit.Text(Loc.T("No calls yet."), "care__text"));
            foreach (var (who, calls) in Blocked)
                s.Content.Add(UIKit.Kv(who, Loc.F(calls == 1 ? "{0} call" : "{0} calls", calls)));
            s.Content.Add(UIKit.Text(Loc.T("Permissions"), "section"));
            foreach (string what in new[] { Loc.T("Make and manage calls"), Loc.T("Read your contacts"), Loc.T("Show over other apps") })
                s.Content.Add(UIKit.Kv(what, Loc.T("Allowed")));
            return s;
        }
    }
}
