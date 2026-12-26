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
            { "Read today's warning in the box on the right, then close the paper (Esc).", "Read today's warning in the box on the right, then close the paper." },
            { "Close this first (Esc).", "Close this first." },
            { "Lower the phone first (Tab).", "Tap the room to lower the phone first." },
            { "Press Tab to raise your phone.", "Tap the phone in the corner to raise it." },
            { "You have checked everything. Close this (Esc), then press Tab to raise your phone.", "You have checked everything. Close this, then tap the phone in the corner." },
            { "You have checked everything. Press Tab to raise your phone and give your verdict.", "You have checked everything. Tap the phone in the corner and give your verdict." },
            { "It is across the room: click it to walk over, or walk with WASD.", "It is across the room: click it to walk over." },
            { "Pick a reply: click it, or press 1 or 2.", "Pick a reply: click it." },
            { "click to continue", "tap to continue" },
            // Training's and the Story's cards: the row starts with what to tap (UIKit.KeyRow).
            { "Flag the line being said, or click it. The sooner, the more points.", "The line being said, to flag it. The sooner, the more points." },
            { "Answer what the caller asks before the timer runs out.", "An answer to what the caller asks, before the timer runs out." },
            { "Go on. A click does the same.", "To go on." },
            { "Choose. What you choose stays with you.", "An answer, to choose it. What you choose stays with you." },
            { "Your phone: chats, contacts, the bank and CheckFirst.", "In the corner: chats, contacts, the bank and CheckFirst." },
            { "Call from the phone's contacts, or with the number keys. The clock keeps running while you talk.",
              "Call from the phone's contacts. The clock keeps running while you talk." },
        };
    }
}
