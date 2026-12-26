using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The week as an upright picture to keep or to send to a friend: who called, who was lying, whether the player
    /// saw it, the week's stamp, and where to play. It gives nothing away: another week may tell the other truth.
    /// </summary>
    public static class WeekPicture
    {
        public const int Width = 1080, Height = 1350;
        public const string Address = "nighthunter1137.itch.io/dont-call-me";

        public static VisualElement Build(IReadOnlyList<DayRecord> days, DayCatalog catalog, int right, long lost, string rating, bool good)
        {
            var root = UIKit.Div("week-pic");
            root.Add(UIKit.Image(UISkin.Tex("title_logo"), "week-pic__logo"));
            string head = days.Count == 1 ? Loc.T(right == 1 ? "I read the call right" : "I misread the call")
                : right == days.Count ? Loc.F("I read all {0} calls right", days.Count)
                : Loc.F("I read {0} of {1} calls right", right, days.Count);
            root.Add(UIKit.Text(head, "week-pic__head"));

            var card = UIKit.Div("week-pic__card", "paper");
            foreach (var r in days)
            {
                var conv = catalog != null ? catalog.Get(r.day)?.Variant(r.variant)?.conversation : null;
                var row = UIKit.Div("week-pic__row");
                row.Add(UIKit.Portrait(conv?.caller.portrait, "week-pic__portrait"));
                row.Add(UIKit.Text(conv != null ? conv.caseInfo.caseTitle : "", "week-pic__title"));
                row.Add(UIKit.Text(Loc.T(r.scam ? "SCAM" : "REAL"), "week-row__truth", "week-pic__truth", r.scam ? "week-row__truth--scam" : "week-row__truth--real"));
                row.Add(UIKit.Icon(r.Right ? "ic_check" : "ic_cross", "week-pic__mark"));
                card.Add(row);
            }
            var foot = UIKit.Div("week-pic__foot");
            foot.Add(UIKit.Text(Loc.T("Lost to scams"), "week-pic__lost-label"));
            foot.Add(UIKit.Text(lost > 0 ? FactText.Won(-lost) : "₩0", "week-pic__lost", lost > 0 ? "amount-out" : "amount-in"));
            card.Add(foot);
            var stamp = UIKit.Text(Loc.T(rating), "stamp", "stamp--down", "week-pic__stamp", good ? "stamp--green" : "stamp--red");
            stamp.style.whiteSpace = WhiteSpace.NoWrap;
            card.Add(stamp);
            root.Add(card);

            root.Add(UIKit.Text(Loc.T("Real or a scam? Could you tell?"), "week-pic__ask"));
            root.Add(UIKit.Text(Address, "week-pic__address"));
            return root;
        }
    }
}
