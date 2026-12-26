using System;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>Pieces shared by the call screens: the dimmed night backdrop and the round portrait.</summary>
    static class CallArt
    {
        public static VisualElement Screen()
        {
            var call = UIKit.Div("call");
            call.Add(UIKit.Div("call__bg"));
            call.Add(UIKit.Div("call__shade"));
            return call;
        }

        /// <summary>The caller's name; long names ("Nuri Bank customer centre") get a smaller size.</summary>
        public static Label Name(string title)
        {
            var name = UIKit.Text(title, "call__name");
            if (title != null && title.Length > 14)
                name.AddToClassList("call__name--long");
            return name;
        }

        public static VisualElement Avatar(CallerInfo caller, params string[] classes)
        {
            var avatar = UIKit.Div("call__avatar").With(classes);
            UIKit.SetImage(avatar, UISkin.Tex(caller.portrait) ?? UISkin.Tex("pt_unknown"));
            avatar.pickingMode = PickingMode.Ignore;
            return avatar;
        }
    }

    /// <summary>
    /// Incoming call: the caller's round pixel portrait with a pulsing ring, "Unknown" or the saved
    /// name, the number and one control, slide to answer. No decline.
    /// </summary>
    public class IncomingCallView : PhoneScreen
    {
        public SlideToAnswer Slider { get; }
        public override bool LightStatus => false;

        public IncomingCallView(PhoneController phone, CallerInfo caller, string title, string label = null)
            : base(phone, "", scroll: false, header: false)
        {
            var call = CallArt.Screen();
            var ring = UIKit.Div("ring-pulse");
            ring.pickingMode = PickingMode.Ignore;
            call.Add(ring);
            call.Add(CallArt.Avatar(caller));
            var info = UIKit.Div("call__info");
            info.Add(UIKit.Text(label ?? Loc.T("INCOMING CALL"), "call__label"));
            info.Add(CallArt.Name(title));
            info.Add(UIKit.Text(caller.number, "call__number"));
            call.Add(info);
            Slider = new SlideToAnswer();
            call.Add(Slider);
            Root.Add(call);

            float t = 0f;
            Root.schedule.Execute(() =>
            {
                t += 0.03f;
                float k = t % 1.4f / 1.4f;
                ring.style.scale = new Scale(new Vector2(1f + k * 0.5f, 1f + k * 0.5f));
                ring.style.opacity = 1f - k;
                // The phone shakes while it rings.
                float shake = Mathf.Sin(t * 60f) * (t % 1.2f < 0.5f ? 2.5f : 0f);
                phone.Body.style.translate = new Translate(shake, 0);
            }).Every(30);
        }

        public override void OnHide()
        {
            Phone.Body.style.translate = StyleKeyword.Null;
        }
    }

    /// <summary>
    /// The call in progress: portrait, name, call timer, a shortcut to the apps and the red
    /// hang-up button (on a case it is off until the caller has made the ask, and then it asks
    /// first, like the verdict's own). On a video call the caller's
    /// face fills the screen (<see cref="VideoFeed"/>) with Jiwoo's own picture in a corner; the face
    /// can be circled for the notebook, and so can the wave once the caller has waved.
    /// </summary>
    public class InCallView : PhoneScreen
    {
        public event Action HangUpClicked;
        public override bool LightStatus => false;

        /// <summary>The caller's face; null on a voice call.</summary>
        public VideoFeed Video { get; }

        readonly Label timer;
        readonly Label status;
        readonly VisualElement hangButton;
        readonly Label hangLabel;
        readonly VisualElement moments;
        readonly VisualElement buttons;
        SightCard sight;
        bool hangUpEnabled = true;

        public InCallView(PhoneController phone, CallerInfo caller, string title, string statusText = null, VideoCall video = null)
            : base(phone, "", scroll: false, header: false)
        {
            var call = CallArt.Screen();
            bool onVideo = video != null && !string.IsNullOrEmpty(video.face);
            if (onVideo)
            {
                call.AddToClassList("call--video");
                Video = new VideoFeed(video);
                call.Add(Video.Root);
                var self = UIKit.Div("video__self");
                UIKit.SetImage(self, UISkin.Tex("pt_jiwoo"));
                self.pickingMode = PickingMode.Ignore;
                call.Add(self);
                moments = UIKit.Div("video__moments");
                string where = Loc.T("Video call");
                // What there is to see the player has to say: a click on the face, or on the wave, asks.
                void Look(VisualElement item, string key, Sighting seen, string hint, string frame) =>
                    Markable.Attach(item, phone.UI, MarkPlace.Video, key, null, where, ask: file =>
                    {
                        bool again = sight != null && sight.Key == key;
                        CloseSight();
                        Sfx.Play(Sfx.Paper, 0.5f);
                        if (again)
                            return;
                        VisualElement still = null;
                        if (frame != null)
                            UIKit.SetImage(still = UIKit.Div("sight__still"), UISkin.Tex(frame));
                        sight = new SightCard(key, seen, video.faked, hint, still, (note, right) =>
                        {
                            CloseSight();
                            file(note, right);
                        }, CloseSight);
                        call.Add(sight);
                    });
                Look(Video.Face, "face", video.lips, Loc.T("Watch the lips while the caller talks."), null);
                Video.Waved += frame =>
                {
                    // What the wave showed stays on screen, small, to be circled. The ring goes round
                    // the picture; its name and the time stand under it.
                    var moment = UIKit.Div("video__moment");
                    var still = UIKit.Div("video__still");
                    UIKit.SetImage(still, UISkin.Tex(frame));
                    moment.Add(still);
                    foreach (string line in new[] { Loc.T("The wave"), GameClock.Now })
                    {
                        var caption = UIKit.Text(line, "video__caption");
                        caption.pickingMode = PickingMode.Ignore;
                        moment.Add(caption);
                    }
                    moments.Add(moment);
                    Look(still, "wave", video.wave, null, frame);
                };
            }
            else
            {
                call.Add(CallArt.Avatar(caller, "call__avatar--small"));
            }
            var info = UIKit.Div("call__info", onVideo ? "call__info--video" : "call__info--active");
            status = UIKit.Text(statusText ?? Loc.T("ON CALL"), "call__label");
            timer = UIKit.Text("00:00", "call__timer");
            // Over a face the box keeps low: the clock stands beside the kind of call.
            var head = onVideo ? UIKit.Div("call__info-head") : info;
            if (onVideo)
                info.Add(head);
            head.Add(status);
            if (onVideo)
                head.Add(timer);
            info.Add(CallArt.Name(title));
            info.Add(UIKit.Text(caller.number, "call__number"));
            if (!onVideo)
                info.Add(timer);
            call.Add(info);

            buttons = UIKit.Div("call__buttons");
            var grid = UIKit.Div("call__grid");
            grid.Add(Small("ic_apps", Loc.T("Apps"), phone.GoHome));
            grid.Add(Small("ic_speaker", Loc.T("Speaker"), () => Sfx.Play(Sfx.Click)));
            buttons.Add(grid);
            var hang = UIKit.Div("call__hang");
            var red = UIKit.Div("call-btn", "call-btn--red");
            red.Add(UIKit.Icon("ic_hangup"));
            red.tooltip = Loc.T("Hang up");
            red.RegisterCallback<ClickEvent>(e =>
            {
                if (hangUpEnabled)
                    HangUpClicked?.Invoke();
                e.StopPropagation();
            });
            hang.Add(red);
            hangButton = red;
            hangLabel = UIKit.Text(Loc.T("Hang up"));
            hang.Add(hangLabel);
            // Over a face, all three in one row.
            if (onVideo)
                grid.Insert(1, hang);
            else
                buttons.Add(hang);
            call.Add(buttons);
            // The wave's still stands on the buttons' band, as the last picture does in a camera.
            if (onVideo)
                call.Add(moments);
            Root.Add(call);
        }

        VisualElement Small(string icon, string label, Action onClick)
        {
            var box = UIKit.Div("call__small");
            var b = UIKit.Div("call-btn", "call-btn--dark");
            b.Add(UIKit.Icon(icon));
            b.RegisterCallback<ClickEvent>(e =>
            {
                Sfx.Play(Sfx.Click, 0.5f);
                onClick();
                e.StopPropagation();
            });
            box.Add(b);
            box.Add(UIKit.Text(label));
            return box;
        }

        void CloseSight()
        {
            sight?.RemoveFromHierarchy();
            sight = null;
        }

        public void SetTimer(string text) => timer.text = text;

        /// <summary>On a case the red button is off while the caller explains: there is nothing to decide yet.</summary>
        /// <param name="listen">Off, it asks to listen first; without that (the decision is made and the caller is saying goodbye) it is only off.</param>
        public void SetHangUpEnabled(bool on, bool listen = true)
        {
            hangUpEnabled = on;
            hangButton.EnableInClassList("call-btn--off", !on);
            hangButton.tooltip = hangLabel.text = Loc.T(on || !listen ? "Hang up" : "Listen first");
        }

        public void SetStatus(string text) => status.text = text;

        /// <summary>The line is dead: the status says so and nothing on the call can be pressed any more.</summary>
        public void SetEnded()
        {
            SetStatus(Loc.T("CALL ENDED"));
            CloseSight();
            hangUpEnabled = false;
            hangLabel.text = Loc.T("Hang up");
            buttons.AddToClassList("call__buttons--ended");
            buttons.Query().ForEach(e => e.pickingMode = PickingMode.Ignore);
        }
    }
}
