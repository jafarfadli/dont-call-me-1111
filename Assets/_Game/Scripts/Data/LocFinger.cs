using System.Collections.Generic;

namespace DontCallMe.Data
{
    /// <summary>
    /// What a text that names a key says to somebody who plays with a finger (a tablet, a laptop's touch screen):
    /// there is no Tab and no Esc on the glass. Both are English keys; the Korean of each is in LocKo.cs.
    /// </summary>
    public static partial class Loc
    {
        /// <summary>The player points with a finger (UIManager keeps this up to date).</summary>
        public static bool ByFinger { get; set; }

        static readonly Dictionary<string, string> FingerText = new Dictionary<string, string>
        {
            { "Click", "Tap" },
            { "Space  go on", "Tap to go on" },
            { "Hold the mouse button and drag to look around.", "Drag to look around." },
            { "Holding the line  ·  Tab to ask or decide", "Holding the line  ·  tap to ask or decide" },
            { "Waiting for your answer  ·  Tab", "Waiting for your answer  ·  tap here" },
            { "Decision waiting  ·  press Tab", "Decision waiting  ·  tap here" },
            { "The caller is holding. Check the room and your phone before {0}, then press Tab to decide.",
              "The caller is holding. Check the room and your phone before {0}, then raise the phone to decide." },
            { "Read it, then close the paper (Esc).", "Read it, then close the paper." },
            { "Close this first (Esc).", "Close this first." },
            { "Lower the phone first (Tab).", "Tap the room to lower the phone first." },
            { "Press Tab to raise your phone.", "Tap the phone in the corner to raise it." },
            { "Close this (Esc), then press Tab to raise your phone.", "Close this, then tap the phone in the corner." },
            { "Press Tab to raise your phone and give your verdict.", "Tap the phone in the corner and give your verdict." },
            { "It is across the room: click it to walk over, or walk with WASD.", "It is across the room: tap it to walk over." },
            { "Follow the arrow: click it, or drag to turn.", "Follow the arrow: tap it, or drag to turn." },
            { "Click the newspaper on the desk.", "Tap the newspaper on the desk." },
            { "Click Start investigating.", "Tap Start investigating." },
            { "Click TRUE or FALSE under the yellow claim.", "Tap TRUE or FALSE under the yellow claim." },
            { "Write down what the caller claims: click their lines in the transcript.", "Write down what the caller claims: tap their lines in the transcript." },
            { "Click a line the caller says to write it here.", "Tap a line the caller says to write it here." },
            { "Open your notebook again (N).", "Tap the notebook to open it again." },
            { "Pick a reply: click it, or press 1 or 2.", "Pick a reply: tap it." },
            { "click to continue", "tap to continue" },
            // Training's and the Story's cards: the row starts with what to tap (UIKit.KeyRow).
            { "Flag the line being said, or click it: the sooner, the more points. Flagging an ordinary line costs {0}.",
              "The line being said, to flag it: the sooner, the more points. Flagging an ordinary line costs {0}." },
            { "Answer what the caller asks before the timer runs out.", "An answer to what the caller asks, before the timer runs out." },
            { "Go on. A click does the same.", "To go on." },
            { "Choose. What you choose stays with you.", "An answer, to choose it. What you choose stays with you." },
            { "Your phone: chats, contacts, the bank and CheckFirst.", "In the corner: chats, contacts, the bank and CheckFirst." },
            { "Call from Contacts, or press 1 to {0}.", "Call from Contacts." },
        };
    }
}
