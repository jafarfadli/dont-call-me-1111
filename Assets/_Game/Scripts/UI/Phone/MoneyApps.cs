using System;
using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    // ==================================================================== Nuri Bank

    /// <summary>
    /// Jiwoo's accounts and what went in and out. Money is only ever sent through the verdict on
    /// the call, which records the transfer here.
    /// </summary>
    public class BankApp : PhoneApp
    {
        public override string Id => "bank";
        public override string Name => Loc.T("Nuri Bank");
        public override string Icon => "app_bank";

        public BankAccount Main => Data.bank.accounts.Count > 0 ? Data.bank.accounts[0] : null;

        public override PhoneScreen CreateHome() => new HomeScreenView(this);

        /// <param name="at">When it came in; null: now.</param>
        public void Deposit(long amount, string from, string memo, string at = null, bool quiet = false)
        {
            if (Main != null)
                Main.balance += amount;
            Data.bank.transactions.Insert(0, new BankTransaction { when = Loc.Today + " " + (at ?? GameClock.Now), counterparty = from, memo = memo, amount = amount });
            if (quiet)
                return;
            Sfx.Play(Sfx.Pop);
            Phone.UI.Toast("app_bank", Loc.T("Nuri Bank"), $"{Loc.F("Deposit {0}", FactText.Won(amount))} ({from})");
        }

        /// <summary>Takes the money from the main account and records it (the verdict on the call sends it).</summary>
        public void RecordTransfer(string holder, string bank, string number, long won)
        {
            Data.bank.Change(-won);
            Data.bank.transactions.Insert(0, new BankTransaction
            {
                when = Loc.Today + " " + GameClock.Now, counterparty = holder, memo = $"{bank} {number}", amount = -won
            });
        }

        /// <summary>Money that goes out, or is taken back, without a transfer of his own: a room paid for, a loan cancelled.</summary>
        public void Charge(string who, long won, string memo = null)
        {
            Data.bank.Change(-won);
            Data.bank.transactions.Insert(0, new BankTransaction { when = Loc.Today + " " + GameClock.Now, counterparty = who, memo = memo, amount = -won });
        }

        /// <summary>The bank stops the account (the Story: stolen money came in).</summary>
        public void Freeze(string note)
        {
            Data.bank.frozen = note;
            Phone.UI.Toast("app_bank", Loc.T("Nuri Bank"), note);
        }

        class HomeScreenView : PhoneScreen
        {
            readonly BankApp app;

            public HomeScreenView(BankApp app) : base(app.Phone, Loc.T("Nuri Bank"), "#2F7A6A")
            {
                this.app = app;
            }

            public override void OnShow()
            {
                ClueEvents.Raise(ClueEvent.BankOpened);
                Content.Clear();
                var data = app.Data.bank;
                for (int i = 0; i < data.accounts.Count; i++)
                {
                    var a = data.accounts[i];
                    var card = UIKit.Div("bank-card", i > 0 ? "bank-card--savings" : null);
                    card.Add(UIKit.Text(a.name, "bank-card__name"));
                    card.Add(UIKit.Text(a.number, "bank-card__number"));
                    card.Add(UIKit.Text(FactText.Won(a.balance), "bank-card__balance"));
                    Markable.Attach(card, app.Phone.UI, MarkPlace.Bank, $"balance|{a.number}", $"{a.name} {a.number}: {FactText.Won(a.balance)}", Loc.T("Nuri Bank"));
                    Content.Add(card);
                }
                if (!string.IsNullOrEmpty(data.frozen))
                    Content.Add(UIKit.Text(data.frozen, "bank-note", "bank-note--frozen"));
                if (data.notices != null)
                    foreach (string notice in data.notices)
                        Content.Add(UIKit.Text(notice, "bank-note"));
                Section(Loc.T("History"));
                // Nothing has come in today: the history says so at the top, so the absence can be circled.
                if (!data.transactions.Exists(t => IsToday(t.when) && t.amount > 0))
                {
                    var row = UIKit.Div("list-row", "list-row--today");
                    var text = UIKit.Div("list-row__text");
                    text.Add(UIKit.Text(Loc.Today, "list-row__title"));
                    text.Add(UIKit.Text(Loc.T("Nothing received yet today"), "list-row__subtitle"));
                    row.Add(text);
                    Markable.Attach(row, app.Phone.UI, MarkPlace.Bank, "today|none", Loc.T("Today: nothing received yet"), $"{Loc.T("Nuri Bank")}: {Loc.T("History")}");
                    Content.Add(row);
                }
                foreach (var t in data.transactions)
                    TxRow(t, Content, app.Phone.UI);
                if (!app.Data.checkFirst)
                    Content.Add(UIKit.Balanced(UIKit.Text(Loc.T("Transfers show the recipient's name before you confirm."), "t-muted", "t-center"), centred: true));
            }

            static bool IsToday(string when) =>
                !string.IsNullOrEmpty(when) && (when.StartsWith("Today", StringComparison.Ordinal) || when.StartsWith("오늘", StringComparison.Ordinal));

            static void TxRow(BankTransaction t, VisualElement parent, UIManager ui)
            {
                // Who and how much on one line, when and what for on the line under it.
                var row = UIKit.Div("list-row");
                var text = UIKit.Div("list-row__text");
                var top = UIKit.Div("list-row__top");
                top.Add(UIKit.Text(t.counterparty, "list-row__title"));
                top.Add(UIKit.Text((t.amount > 0 ? "+" : "") + FactText.Won(t.amount), "list-row__amount", t.amount > 0 ? "amount-in" : "amount-out"));
                text.Add(top);
                text.Add(UIKit.Text(t.when + (string.IsNullOrEmpty(t.memo) ? "" : $", {t.memo}"), "list-row__subtitle"));
                row.Add(text);
                string amount = (t.amount > 0 ? "+" : "") + FactText.Won(t.amount);
                Markable.Attach(row, ui, MarkPlace.Bank, $"{t.counterparty}|{t.amount}", $"{t.counterparty} {amount}, {t.when}" + (string.IsNullOrEmpty(t.memo) ? "" : $", {t.memo}"),
                                $"{Loc.T("Nuri Bank")}: {Loc.T("History")}");
                parent.Add(row);
            }
        }
    }
}
