using System.Collections.Generic;
using System.Linq;
using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    // ==================================================================== Contacts

    public class ContactsApp : PhoneApp
    {
        public override string Id => "contacts";
        public override string Name => Loc.T("Contacts");
        public override string Icon => "app_contacts";

        public override PhoneScreen CreateHome()
        {
            var s = new PhoneScreen(Phone, Loc.T("Contacts"), "#D9853B");
            ClueEvents.Raise(ClueEvent.ContactsOpened);
            // Numbers that can be called come first, with their buttons.
            var callable = Phone.Callable;
            if (callable != null)
                for (int i = 0; i < callable.Count; i++)
                    RowFor(s, callable[i], i + 1);
            foreach (var c in Data.contacts.OrderBy(c => c.name))
            {
                var contact = c;
                if (callable == null || !callable.Any(k => FactText.SameNumber(k.number, contact.number)))
                    RowFor(s, contact);
            }
            return s;
        }

        /// <param name="callKey">The key that calls this contact (and its button's number); 0: it cannot be called.</param>
        void RowFor(PhoneScreen s, Contact contact, int callKey = 0)
        {
            var row = UIKit.Div("list-row");
            var av = UIKit.Div("list-row__avatar");
            UIKit.SetImage(av, UISkin.Tex(contact.portrait ?? "pt_unknown") ?? UISkin.Tex("pt_unknown"));
            row.Add(av);
            var text = UIKit.Div("list-row__text");
            text.Add(UIKit.Text(contact.name, "list-row__title"));
            text.Add(UIKit.Text(contact.number, "list-row__subtitle"));
            row.Add(text);
            if (callKey > 0)
            {
                var call = UIKit.Div("call-chip");
                call.Add(UIKit.Text(callKey.ToString(), "call-chip__key"));
                call.Add(UIKit.Icon("ic_answer", "call-chip__icon"));
                call.Query().ForEach(e =>
                {
                    if (e != call)
                        e.pickingMode = PickingMode.Ignore;
                });
                call.RegisterCallback<ClickEvent>(e =>
                {
                    Sfx.Play(Sfx.Click, 0.5f);
                    Phone.Dial(contact);
                    e.StopPropagation();
                });
                row.Add(call);
            }
            row.RegisterCallback<ClickEvent>(e =>
            {
                Sfx.Play(Sfx.Click, 0.5f);
                Phone.Push(Detail(contact));
                e.StopPropagation();
            });
            s.Content.Add(row);
        }

        PhoneScreen Detail(Contact c)
        {
            var s = new PhoneScreen(Phone, c.name, "#D9853B");
            var d = UIKit.Div("detail");
            // The contact itself is what can be circled, not the button and the note under it.
            var who = UIKit.Div("detail__who");
            d.Add(who);
            var p = UIKit.Portrait(c.portrait, "portrait--round");
            p.style.width = 150;
            p.style.height = 150;
            p.style.borderTopLeftRadius = p.style.borderTopRightRadius = p.style.borderBottomLeftRadius = p.style.borderBottomRightRadius = 75;
            p.style.alignSelf = Align.Center;
            who.Add(p);
            who.Add(UIKit.Text(c.name, "detail__big"));
            var chips = UIKit.Div("chip-row");
            chips.style.justifyContent = Justify.Center;
            chips.Add(UIKit.Chip(c.number, FactKind.Phone));
            who.Add(chips);
            if (!string.IsNullOrEmpty(c.memo))
                who.Add(UIKit.Balanced(UIKit.Text(c.memo, "detail__line", "t-center"), centred: true));
            Markable.Attach(who, Phone.UI, MarkPlace.Contacts, c.number, $"{c.name} · {c.number}" + (string.IsNullOrEmpty(c.memo) ? "" : $" ({c.memo})"), Loc.T("Contacts"));
            var chat = Data.chats.Find(t => t.title == c.name);
            if (chat != null)
            {
                var actions = UIKit.Div("row");
                actions.style.justifyContent = Justify.Center;
                actions.Add(UIKit.Btn(Loc.T("Open chat"), () => Phone.Push(Phone.App<ChatsApp>().OpenThread(chat.id)), "btn--blue"));
                d.Add(actions);
            }
            if (Phone.UI.CaseCallActive)
                d.Add(UIKit.Balanced(UIKit.Text(Loc.T("You can't ring anyone while a caller is on the line."), "detail__line", "t-center", "detail__busy"), centred: true));
            s.Content.Add(d);
            return s;
        }
    }

    // ==================================================================== chat bubbles

    public static class Bubbles
    {
        public static VisualElement Message(string text, bool outgoing, string avatar = null, string name = null, string when = null,
                                            string photo = null, string photoCaption = null, List<Fact> facts = null)
        {
            var msg = UIKit.Div("msg");
            msg.EnableInClassList("msg--out", outgoing);
            if (!outgoing && !string.IsNullOrEmpty(avatar))
                msg.Add(UIKit.Portrait(avatar, "msg__avatar"));
            var col = UIKit.Div("msg__col");
            if (!outgoing && !string.IsNullOrEmpty(name))
                col.Add(UIKit.Text(name, "msg__name"));
            if (!string.IsNullOrEmpty(photoCaption))
            {
                // The picture, or its description in a plain frame when there is none.
                var frame = UIKit.Div("msg__photo");
                var picture = UISkin.Tex(photo);
                if (picture != null)
                    UIKit.SetImage(frame, picture);
                else
                    frame.Add(UIKit.Text(Loc.T("[Photo]") + "  " + photoCaption, "msg__photo-caption"));
                frame.tooltip = photoCaption;
                col.Add(frame);
            }
            if (!string.IsNullOrEmpty(text))
            {
                var bubble = UIKit.Div("msg__bubble");
                bubble.Add(UIKit.BalancedOnce(UIKit.Text(text)));
                if (facts != null && facts.Count > 0)
                {
                    var chips = UIKit.Div("chip-row");
                    foreach (var f in facts)
                        chips.Add(UIKit.Chip(f));
                    bubble.Add(chips);
                }
                col.Add(bubble);
            }
            if (!string.IsNullOrEmpty(when))
                col.Add(UIKit.Text(when, "msg__time"));
            msg.Add(col);
            return msg;
        }
    }

    // ==================================================================== Chats (messenger)

    /// <summary>Jiwoo's chats: family, the building's residents, friends and the notice channels of shops and couriers.</summary>
    public class ChatsApp : PhoneApp
    {
        public override string Id => "chats";
        public override string Name => Loc.T("Chats");
        public override string Icon => "app_talk";

        public override int Badge
        {
            get
            {
                int n = 0;
                foreach (var v in unread.Values)
                    n += v;
                return n;
            }
        }

        readonly Dictionary<string, int> unread = new Dictionary<string, int>();
        ThreadScreen open;

        public override PhoneScreen CreateHome()
        {
            var s = new PhoneScreen(Phone, Loc.T("Chats"), "#F2CB3A");
            foreach (var t in Data.chats)
            {
                var thread = t;
                var last = t.messages.Count > 0 ? t.messages[t.messages.Count - 1] : null;
                string snippet = last == null ? "" : !string.IsNullOrEmpty(last.photoCaption) && string.IsNullOrEmpty(last.text) ? Loc.T("[Photo]") : last.text;
                // Two lines of preview: Hangul is about twice as wide as Latin letters.
                int max = Loc.Ko ? 30 : 54;
                if (snippet != null && snippet.Length > max)
                    snippet = snippet.Substring(0, max).TrimEnd() + "…";
                unread.TryGetValue(t.id, out int n);
                var row = UIKit.Div("list-row");
                var av = UIKit.Div("list-row__avatar");
                UIKit.SetImage(av, UISkin.Tex(t.avatar) ?? UISkin.Tex("pt_unknown"));
                row.Add(av);
                var text = UIKit.Div("list-row__text");
                var top = UIKit.Div("list-row__top");
                top.Add(UIKit.Text(Named(t), "list-row__title"));
                if (last != null)
                    top.Add(UIKit.Text(ListTime(last.when), "list-row__meta"));
                text.Add(top);
                // Under the time, so that the name keeps the whole row.
                var below = UIKit.Div("list-row__top");
                below.Add(UIKit.Text(snippet, "list-row__subtitle"));
                if (n > 0)
                    below.Add(UIKit.Text(n.ToString(), "badge", "badge--row"));
                text.Add(below);
                row.Add(text);
                row.RegisterCallback<ClickEvent>(e =>
                {
                    Sfx.Play(Sfx.Click, 0.5f);
                    Phone.Push(OpenThread(thread.id));
                    e.StopPropagation();
                });
                s.Content.Add(row);
            }
            return s;
        }

        /// <summary>The list's short time, which leaves room for the chat's name: the hour today, only the day before that.</summary>
        static string ListTime(string when)
        {
            int cut = string.IsNullOrEmpty(when) ? -1 : when.LastIndexOf(' ');
            if (cut < 0 || when.IndexOf(':', cut) < 0)
                return when;
            string day = when.Substring(0, cut);
            return day == "Today" || day == "오늘" ? when.Substring(cut + 1) : day;
        }

        /// <summary>The chat's name; a group's number of people stays beside its last word.</summary>
        static string Named(ChatThread t)
        {
            int last = t.title.LastIndexOf(' ') + 1;
            return t.group ? $"{t.title.Substring(0, last)}<nobr>{t.title.Substring(last)}  <color=#453C42>{Members(t)}</color></nobr>" : t.title;
        }

        static string Members(ChatThread t)
        {
            var names = new HashSet<string>();
            foreach (var m in t.messages)
                if (!m.outgoing && !string.IsNullOrEmpty(m.sender))
                    names.Add(m.sender);
            return (names.Count + 1).ToString();
        }

        public ChatThread Thread(string id) => Data.chats.Find(t => t.id == id);

        /// <summary>The thread's screen, or null when there is no thread with that id.</summary>
        public PhoneScreen OpenThread(string chatId)
        {
            var thread = Thread(chatId);
            if (thread == null)
                return null;
            unread.Remove(chatId);
            ClueEvents.Raise(ClueEvent.ChatRead, chatId);
            open = new ThreadScreen(this, thread);
            return open;
        }

        /// <summary>The phone's screen with this chat on it as it is now, to look at only: nothing counts as read or opened.</summary>
        public VisualElement Picture(string chatId) => PhoneController.Picture(new ThreadScreen(this, Thread(chatId)));

        /// <summary>A message in it hasn't been read: one from before the day started, or one that came while another screen was open.</summary>
        public void MarkUnread(string chatId)
        {
            if (open != null && open.ChatId == chatId)
                return;
            unread.TryGetValue(chatId, out int n);
            unread[chatId] = n + 1;
        }

        /// <summary>Read somewhere else than in the chat (the Story's box).</summary>
        public void MarkRead(string chatId) => unread.Remove(chatId);

        /// <summary>A thread from someone new, before their first message (the Story's unknown number).</summary>
        public void AddThread(ChatThread thread)
        {
            if (Thread(thread.id) == null)
                Data.chats.Insert(0, thread);
        }

        /// <summary>A message arrives: stored, the thread moves to the top; shown live if it is open, else a badge and a toast.</summary>
        /// <param name="seen">The player is reading it as it comes (the Story's night): no badge and no toast.</param>
        public void Append(string chatId, ChatMessage m, bool seen = false)
        {
            var t = Thread(chatId);
            if (t == null)
                return;
            t.messages.Add(m);
            Data.chats.Remove(t);
            Data.chats.Insert(0, t);
            if (open != null && open.ChatId == chatId)
            {
                open.AddMessage(m);
            }
            else if (!m.outgoing && !seen)
            {
                unread.TryGetValue(chatId, out int n);
                unread[chatId] = n + 1;
                // In the Story, where there is no notebook to keep, a click on the note opens the chat.
                Phone.UI.Hud?.Toast("app_talk", Loc.T("Chats") + $" · {t.title}", string.IsNullOrEmpty(m.text) ? Loc.T("[Photo]") : m.text,
                                    Data.checkFirst ? () => ShowThread(chatId) : (System.Action)null);
            }
            if (!m.outgoing)
                Sfx.Play(Sfx.Pop);
        }

        /// <summary>Raises the phone on a chat.</summary>
        void ShowThread(string chatId)
        {
            if (Phone.Locked)
                return;
            Phone.Raise(true);
            Phone.OpenApp(this);
            Phone.Push(OpenThread(chatId));
        }

        class ThreadScreen : PhoneScreen
        {
            readonly ChatsApp app;
            readonly ChatThread thread;

            public string ChatId => thread.id;

            public ThreadScreen(ChatsApp app, ChatThread thread) : base(app.Phone, thread.title, "#F2CB3A")
            {
                this.app = app;
                this.thread = thread;
                UIKit.StaysAtEnd(UIKit.SteadyWidth(Body));
                foreach (var m in thread.messages)
                    AddMessage(m, false);
                UIKit.ScrollToEnd(Body);
            }

            public override void OnHide()
            {
                if (app.open == this)
                    app.open = null;
            }

            public override void OnShow()
            {
                app.open = this;
            }

            public void AddMessage(ChatMessage m, bool scroll = true)
            {
                var msg = Bubbles.Message(m.text, m.outgoing, m.avatar ?? thread.avatar, thread.group ? m.sender : null, m.when, m.photo, m.photoCaption, m.facts);
                string said = string.IsNullOrEmpty(m.text) ? Loc.T("[Photo]") + " " + m.photoCaption : m.text.Replace('\n', ' ');
                string who = m.outgoing ? Loc.T("You") : string.IsNullOrEmpty(m.sender) ? thread.title : m.sender;
                Markable.Attach(msg, app.Phone.UI, MarkPlace.Chats, $"{thread.id}|{m.text ?? m.photoCaption}", $"{who}, {m.when}: \"{said}\"", Loc.T("Chats") + " · " + thread.title);
                Content.Add(msg);
                if (scroll)
                    UIKit.ScrollToEnd(Body);
            }
        }
    }
}
