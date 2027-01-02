# Don't Call Me! — Technical Plan

Game concept and research: `references/idea.md`. This document describes what we build and how, for the first playable prototype.

**Goal.** Young adults in Korea who live on their own (students, first jobs) handle their own banking and are frequent targets of institution-impersonation, job and rent scams. In the game they feel a scam call's pressure in a safe place and learn to check a caller's claims against evidence before a real call arrives. The player should leave able to name the rules and, more importantly, having practised the checks that expose a scam: whose name is on the account, who really owns the number, what the landlord or the courier wrote themselves.

> The setting and the audience moved from Indonesia and Vietnam to Korea on 2026-09-30. `references/idea.md` still describes the earlier version; its structure (twin cases, newspaper as rulebook, evidence in the room) carries over.

> **Scope cut, 2026-10-01.** The prototype was reduced to what one investigation needs: three phone apps (Contacts, Chats, Nuri Bank), four things to use in the room (newspaper, wall calendar, desk drawer, and a computer with two lookups), calls only, a guided first day, and two, three and four clues on Days 1, 2 and 3. What was cut is listed in section 15.

> **Day 0 and the title, 2026-10-01.** The guide moved from Day 1 to a practice day before it, Day 0, whose case needs every tool once, so the player learns what each one is for before the week starts. The title got a new layout (a big Start button with Case Files, Settings and Quit under it). Text everywhere is near-black on paper in bold weights, so it stays readable in a small window. The phone was redrawn twice that day (pixel art, then a navy screen with answer and decline buttons) and put back as it was (the caller's portrait, slide to answer, no decline), then given a plain dark gradient background in place of the night skyline and larger call buttons.

> **The Story, 2026-12-23.** Chapter 1, "Payday", is a mode of the game, in 3D (section 17), on the title's Story: Payday row. It is the Story the January test plays. The 2D page it started as was dropped on 2026-12-24.

> **Training mode, 2026-12-15.** The team will test two modes on the same players in January: the Story's first chapter (section 17) and Training, a fast drill of calls for companies, built here as a mode of the game (section 16). Training reuses the room, the phone, the calls and voices, the transcript and the playtest log; it adds flagging red flags as they are said, a timed ask, hanging up and calling back a number of the player's choice, a debrief after each call on the official ten rules, and the results. The Phone app's calling out, cut on 2026-10-01 (section 15), comes back in Training's call back.

> **Level review, 2026-11-18 (content version 15).** The open questions of the Figma "Level Scenarios" page, worked through:
> - A circled item can be filed under **more than one claim** when it settles both (`MarkDef.also`, `.Also(...)` in the builder): the subscription notice under both of the paper's claims, Mom's message under both of Minjun's, the dentist's calendar note under all three. `ContentCheck` now asks that every claim that can be false (here or in the twin) has a mark under it that a clue counts.
> - **A caller's answer can be circled** (`MarkPlace.Call`, `MarkCall`): where one question settles it, the answer (or the dodge) is a clue. Minjun's Saturday question, Yuna's "what did we eat", the dentist's "what am I booked in for". On a Write day a click on the line pins it, so a small **Circle** button under the answer circles it.
> - The bank history shows **"Today: nothing received yet"** at the top when no money came in today; in the extra-zero scam that row is the clue (the balance card still counts, the bulbs line no longer does).
> - "Check:" lines (Hints) also cover a claim no clue settles, with the places of what is filed under it; the protected account's `login` claim got a clue of its own (the paper's description of the call, now a local news item that stays when yesterday's case takes the front page; the bank's own number on CheckFirst also counts for the caller's number).
> - **Minjun's broken phone** now has its answer from someone else in the family: Mom wrote in the family chat (scam: he just texted her from his own phone, in the library; legit: he called her from Dohyun's phone). Yuna keeps her own chat and the video. Yuna's stolen bag uses a new trick card, **Stranded abroad** (15 cards); the dentist's `clinic` claim uses the borrowed name.
> - **Picking:** among cases played equally often the day's list order decides, so a first week always plays each day's first case (2, 3, 4 clues, then the video call) and the one-clue cases come in later weeks. The legit rule lands on Day 3 at the latest (`DaySetup.LegitBy`), so Day 4 is never forced.
> - **What happened stays:** chats, calendar notes (`EchoKind.Note`, `EchoNote`) and money from earlier days are still there days later (`StillThere`: no day card line, no new notification). The rent's hospital post and note, the dentist's moved appointment (with the crossed-out picture), the monitor pickup, the Day 0 and Day 1 chats.
> - The rent scam tells one story everywhere (the light on the second floor); `pt_hr` is `pt_courier`.

> **The case notebook, 2026-11-16.** Every call is now a few **claims** (at most three, `ConversationData.claims`). They go into a notebook at the left edge as the caller says them, each at "?". In every panel and app, two to four things per case can be **circled** (`DayVariant.marks`): the item gets a blue ballpoint ring and a copy is filed under the claim it is about, so nothing has to be re-read. The player stamps each claim TRUE or FALSE, but only once something is filed under it. A clue now counts when one of its marks is circled (`ClueEvent.Marked`), not when its screen opens. The next morning the paper goes over the notebook in red ink: each claim's truth and where it could be seen. How much the notebook helps rises in steps (`DayData.help`): Day 0 guided (hints and a faint ring on everything circleable), Day 1 hints (where each claim can be checked), Days 2 and 3 plain. The design page with mockups: "The Case Notebook" artifact. Space or the transcript's Skip button cuts a caller's line short.

> **Case pools, 2026-10-01.** Days 1 to 3 no longer have one fixed case each: every day brings one of its cases, picked when the day starts, and the case the player has finished least often comes first, so another week plays differently. Four cases were added, each a scam or its legit twin with a **single clue that is not on the computer**: in the newspaper, in the bank app, in the family chat and on the calendar (6.2).

## 1. Decisions

| Topic | Decision |
| --- | --- |
| Engine | Unity 6000.4.11f1, URP (`PC_RPAsset`), Input System, **UI Toolkit** (C# builder templates + USS theme) |
| Scenes | Home (title screen), Room (the day), End (the next morning). The same generated bedroom appears in all three |
| Platform | PC (macOS + Windows) and the browser (a WebGL build for itch.io, 13.1), mouse and keyboard, or a finger on a tablet or a touch screen |
| Camera | First person. The player walks with WASD (or clicks something across the room and walks there on their own) and turns the view by clicking and dragging; the cursor stays visible and the view eases after the drag. Things can be used from about 2 m. While any 2D panel is open, walking and turning are locked |
| World | One room: Kim Jiwoo's bedroom in a twenty-year-old villa in Mangwon-dong, Mapo, Seoul (`references/art/ref5.jpg`). No NPCs in the room; family and neighbours reach the player through the phone |
| Interactions | Four things in the room open a 2D panel: the newspaper, the wall calendar, the desk drawer and the computer. While the room can be used they wear a pulsing yellow outline, and the one under the cursor lights up |
| Phone | Carried (Tab raises and lowers it), held in a hand, with three apps: Contacts, Chats, Nuri Bank. An incoming call raises the phone by itself and can only be answered: slide to answer, no decline button, it rings until the player slides |
| Day structure | Seated at the desk → the phone rings → the caller introduces himself and makes the ask (**CASE OPENED**) → he holds the line while the player investigates against his deadline, with pressure building → the player acts → the next morning's paper reveals the truth |
| Tutorial | Day 0 is a guided practice call: a yellow note walks the player through looking around, the newspaper, answering and replying, then every tool in turn (the two lookups on the computer, the drawer, the calendar, the bank app, the chats, the contacts), saying what each is for and what it just showed, and last the verdict (2.1) |
| Conversations | Calls only. The transcript sits next to the phone. At key moments the player picks one of **two** responses, with a visible decision timer; while the caller holds, the player can put questions to him (each costs time) |
| Investigation | Callers never ask for a code or password. They ask for things legit callers also ask for (a transfer), so the verdict comes from checking evidence: who owns the account and the number (looked up on the computer), what the lease or the delivery slip says, what the landlord, the courier or family wrote in the chats, what Jiwoo noted on the calendar, what today's paper prints, what the bank history shows |
| Verdict | Given only on the call, in the **verdict panel** under the transcript while the caller holds: go along (send the money) or refuse (hang up). Each kind has a fixed colour (gold, red) so the colours never hint at the answer. The phone's own red button is off while the caller explains ("Listen first") and then asks the same question as the panel's red choice. The rest of the UI is for investigating: the bank app only shows balances and history |
| Voices | Callers are voiced with pre-generated TTS in the player's language (ElevenLabs voices, earlier macOS `say` voices, through a phone-line filter), one voice per character and language; the transcript reveals each line as it is spoken. Space, or the Skip button in the transcript's header (shown while a line is being said), cuts the line short: its whole text at once, the voice stopped, on to the next line. The player's lines are text only |
| Menus | Title screen (the sticker logo, the green Start button, which reads Continue once there is a day to go on with and Choose a day when every open day is done, Choose a day, Case Files, Settings, Quit, and a ringing phone whose slide does what Start does); the day select (7.3); pause on Esc (Resume, Settings, Main menu); Settings: language (English or 한국어), music, sound effects, voices, look sensitivity, full screen or window, and the Credits. The title's top right corner has the other language and, in the web version, Full screen |
| Scenarios | Nine cases over five days (see 6). Day 0 is always "the unpaid gas bill" (the tutorial: a scam, eight checks, one per tool). Days 1 to 3 each bring one of their cases: Day 1 "the protected account" (always a scam, 3 clues: two on the computer, one in the paper), "the subscription fee" or "the extra zero"; Day 2 "the new rent account" (3 clues) or "Minjun's broken phone"; Day 3 "the held parcel" (4 clues) or "the dentist's deposit"; Day 4 "Yuna's stolen bag", a video call (3 clues, two of them on her face). Every case but "the protected account" is a scam or its legit twin at random, and the four newer ones have one clue each, in a place that is not the computer |
| Run | 5 days (Mon 5 – Fri 9 October: the tutorial, three days of cases, then Day 4's video call), saved as the player goes (Continue on the title screen; any open day from the day select, and a day once finished opens the next one for good), ending with a week summary. A day's case is the one the player has finished least often, so a second week brings other cases. Each day's truth is revealed in the next morning's newspaper |
| Continuity | A day remembers the earlier ones without changing its case: the money that left stays gone, yesterday's case is on the desk newspaper, and **echoes** (chat messages, bank transactions, a saved contact, a line on the day card) react to how each day went |
| Content data | ScriptableObjects, written by an editor tool (`ContentBuilder`) from code |
| Language | English or Korean, chosen in Settings (title screen or pause menu; the first launch follows the system language). Everything exists in both: UI, dialogue and voices, documents, chats, lookup results and the desk newspaper prints. Korean names, places and won amounts in both. Banks, couriers, shops, companies, people and their numbers are fictional; the public numbers 112 (police), 119 (fire and ambulance) and 1332 (financial fraud hotline) are real |

## 2. A day in the game

```
Title screen (Home scene) → Start
  → DAY card: "DAY 0", "TUTORIAL", "Monday 5 October", "Mangwon-dong, Seoul, 14:10" and a line of intro, over black
    at first, then over today's room in the dark; it stays until a click or Space
  → Jiwoo sits at the desk (the view is lower and turns within a range; no walking yet)
  → Day 0: the guide asks the player to look around and read the newspaper; the phone rings once it is closed.
    Days 1 to 3: yesterday's aftermath buzzes in (chat and bank notifications), then the phone rings. It
    waits (up to a minute) while the player reads the newspaper, and rings a moment after that is closed
  → The phone jumps up and rings. Slide to answer (no decline)
  → Opening: the caller introduces himself and makes the ask (voiced, transcript beside the phone),
    with one two-choice decision on the way
  → CASE OPENED card: who he says he is, what he wants, his deadline, the player's job
  → Investigation: Jiwoo stands up. The caller holds the line until his deadline (in-game clock).
    The newspaper, calendar, drawer, computer and the phone's apps are free to use; the player can put
    questions to him (each costs time). Pressure builds: he pushes at set times, the music tightens,
    the screen edges redden, a ticking clock in the last minutes
  → The player gives the verdict on the call: send the money (go along) or hang up (refuse).
    If the deadline passes first, the caller hangs up (timeout)
  → "Call ended", fade to black
  → The next morning (End scene): the Seoul Daily reveals who really called, beside the case summary.
    The truth is held back for a few seconds: the paper lands with its headline hidden, the room goes
    dark with one spotlight on the spot of the stamp, a drumroll builds, then SCAM or REAL is stamped,
    then RIGHT or WRONG CALL, then the lights and the rest
    (money, time taken, clues found and where the missed ones were, the rule learned)
  → The next day, the same day again, or the main menu. After the last day: the week's summary
```

- A ringing call cannot be declined or ignored: the phone stays up and rings until the player slides.
- The game clock runs at 8 real seconds per minute and stops on the DAY and CASE OPENED cards and while paused. Every caller's deadline is 17:00. From Day 1 on that is about four real minutes of investigation; Day 0's call comes at 14:10, so the practice has more than twenty minutes and the deadline never presses.

### 2.1 Day 0: the guided day

Day 0 (`DayData.tutorial`) runs with `TutorialGuide`: a yellow note on the left of the screen, "HOW TO PLAY n/17", one thing to do at a time in large bold letters, with the question it answers above it and a word on why under it. Its case, "the unpaid gas bill", is written so that each tool gives one piece of the answer (6.2), and the guide takes the tools in the order the day's clues are listed.

| Step | What the note leads to |
| --- | --- |
| 1 | Hold the mouse button and drag to look around |
| 2 | Every morning's paper warns about the trick going round. Things you can use glow: click the newspaper |
| 3 | Read today's warning, then close the paper |
| 4 | Keep that warning in mind: the phone is about to ring; then: drag the green button to the right to answer |
| 5 | Listen: what the caller says appears next to the phone, and each claim goes into the notebook |
| 6 | Pick a reply (click, or 1 or 2) |
| 7 | Listen to what the caller asks you to do |
| 8 | This is the case, and her claims are in the notebook. Click Start investigating |
| 9 | Claim 1, is she the gas company? The computer shows who owns a number: click the laptop, then her number under Check a phone number |
| 10 | A company you deal with is in your contacts: on the phone, Apps, Contacts, Mapo City Gas |
| 11 | Claim 2, is the bill unpaid? Your own papers are in the desk drawer: find the gas bill and circle when it was paid |
| 12 | Your bank app shows what really left your account: circle the payment to Mapo City Gas |
| 13 | Claim 3, should the money go to her account? The computer shows whose account it is, too |
| 14 | The calendar by the door shows what day it is: circle today's note |
| 15 | People you know write to you themselves: open Chats and read the residents' chat |
| 16 | Judge each claim in the notebook: TRUE or FALSE. One false claim is enough to hang up |
| 17 | You have checked everything: give your verdict under the conversation |

- Steps 9 to 15 are data, not code: each clue of the day carries the question its place answers (`topic`: "Claim 2: is the bill unpaid?"), how to open the place (`go`), why it is worth a look (`why`), what to do there (`guide`: "Find the gas bill.") and what to do once the thing is in sight (`circle`: "Circle the line that says when it was paid."). The guide shows the first clue not found yet. The seven clues after the newspaper may be found in any order; the note then moves to the next one still open, so nobody is stuck.
- **One action at a time.** Of all that a step needs, the note says only what comes next from where the player is (`TutorialGuide.Next`): "Close this first (Esc).", "Lower the phone first (Tab).", "Follow the arrow: click it, or drag to turn.", "Click the glowing laptop.", "Click her number under Check a phone number.", "Click the result to circle it." On the phone: "Press Tab to raise your phone.", "On the phone, press Apps, then open Contacts.", "Open Mapo City Gas.", "Click the card to circle the number." (It used to say all of a step at once, in up to eight lines.)
- For twelve seconds after something is found, a green line with a tick says what it showed ("Her number is a prepaid phone opened three days ago, with four scam reports. It is not the gas company's."). That is the lesson of the day: what each tool is for. Then it folds away and leaves its room to the notebook, where the find is written down.
- While the step's object is out of the view, a yellow tab with an arrow at the edge it lies beyond names it (`WayView`); a click on it turns the view there, so nobody has to know about dragging. When a step needs the phone and the phone is down, it comes up on the call, not in the app it was left in.
- Once every place has been checked the note asks for the stamps: the notebook lights up the claim it asks about and scrolls to it, and a stamp leads on to the next claim.
- The object a step is about blinks (the newspaper, the laptop, the drawer, the calendar). Room panels open further right while the note is on screen, so it never covers them.
- The call waits until the newspaper has been opened and closed (at most 75 seconds), and the game clock stays stopped until then, so reading costs no time.
- The next morning lists the eight checks under WHAT YOU CHECKED, and the rule is the game in one line: "Check before you pay".
- Days 1 to 3 run without the guide; a toast ("Investigate: the caller is holding the line…") opens the investigation instead.

## 3. The room

3.6 × 3.8 m, 2.4 m high: the bedroom of a villa in a humid part of Seoul that was never renovated (see `Tools/ArtGen/README.md` for how it is built). Old vinyl floor, damp-stained painted walls, cherry-brown door and mouldings, a PVC window over the bed, a wall air conditioner and the ondol thermostat by the door. Late-afternoon sun comes in through the window.

| Interactable | Where | 2D panel | Evidence it holds |
| --- | --- | --- | --- |
| Newspaper (`INT_Newspaper`) | Desk, folded | Full-page *Seoul Daily*, changes daily | The front page (Day 0: the warning story; later: yesterday's case), the warning box with the day's advice, local news, ads (one for checkfirst.kr) |
| Wall calendar (`Board_Calendar`) | Cork board on the wall by the door, about 3 m from the desk | The pharmacy calendar and a list of what Jiwoo wrote on it, with today gone over in yellow highlighter on both | Today's date (Monday 5 October is a substitute holiday), rent day and the amount, the dentist, the gas check; on the day it matters, the note she made from a real notice ("Mr. Choi in hospital this week. His son Hyunwoo collects the rent", "Monitor arrives! Hangang Express", "Monitor held at customs: duty 56,600 won") |
| Desk drawer (`INT_Drawer`) | Desk, top drawer | Documents as paper, one tab each, previous and next | Lease contract (the landlord, his number, the rent account and its holder, the son's name and number, "the account changes only in writing"), the September gas bill (18,420 won, stamped PAID by auto-pay on 28 September, with Mapo City Gas's one number, 02-555-0181), delivery slip (Hangang Express's one number, 1588-5520), a receipt |
| Computer (`Laptop`) | Desk | A browser open on CheckFirst (`checkfirst.kr`, fictional) with two tabs | **Check a phone number** and **Check a bank account**. Each answers with the owner or account holder, a line about the registration ("Prepaid phone, opened 6 days ago", "Personal account, opened 3 weeks ago", OFFICIAL NUMBER), the number of fraud reports and what they say, and the reminder that no reports does not mean safe |
| Phone | Carried (Tab) | Phone + transcript | See section 4 |

The wallet, the notebook and the notes on the cork board are still in the room as props, without panels. The desk chair stands pushed back from the desk: Jiwoo starts the day seated at the desk, stands up in front of it, and can walk between the desk and the chair.

**The rest of the room answers too** (2026-12-26). 37 things that are no evidence, from the cat to the piggy bank, have a name and a few thoughts of Jiwoo's (`RoomWords`, English and Korean; some lines belong to one day, the others take turns). Resting the pointer on one for 0.3 s shows its name, and a click shows the next thought on a strip of paper at the lower edge (`ThoughtView`); it never takes the pointer, and evidence always comes first. `RoomThings` finds what is under the pointer on the furniture's own triangles, so a thing counts where it is seen. No thought says whether today's caller is real, and none contradicts the phone or the drawer. Training has none of this: its calls leave no time to look around.
- `RoomCat`: Mandu, asleep on the bed, breathes and twitches an ear now and then; a click makes the cat purr (two CC0 recordings) and look up.
- `WallClock`: the clock over the cork board shows the day's own time while a day is played, and the player's elsewhere. The second hand ticks once a second, and stops while the day is paused.
- `DeskPaper`: the paper on the desk is the day's own print, in the game's language.

**Reach and walking.** An object can be used from 2 m (`Interactor.Reach`, eye to the nearest point of its box). The newspaper, the laptop and the drawer are on the desk; the cork board with the calendar hangs on the south wall beside the door (moved there on 2026-11-17 so the player gets up and walks), within reach from the middle of the room. Pointing at something farther shows its prompt with "(walk over)" (an amber key); a click (or E) walks Jiwoo there (`FirstPersonController.WalkToward`, a route around the furniture from `WalkPath`: A* on a 10 cm floor grid, capsule checks against the walls and the furniture's knee-high boxes, straightened where the way is free, turning to face the object on the last stretch) and opens it as soon as it is in reach. Any key or drag takes over; a route blocked for half a second stops, and the prompt shakes. Seated at the desk nothing walks, so a far object's prompt says "too far". In the tutorial the guide adds "It is across the room: click it to walk over, or walk with WASD." (or "It is behind you: drag to turn around...") before a clue's place that is out of reach. Clickable boxes are triggers, 2.5 cm larger than the object on every side, so they never block walking and the cursor need not hit an edge.

**Highlight.** While the room can be used (no panel open, the phone down), `Interactor` gives every `Interactable` a thin pulsing yellow outline; the one under the cursor is also lit warm and shows its prompt ("Click", "Use the computer"), and the one the guide points at blinks. `Interactable.SetHighlight` writes `_Highlight` on the object's renderers (RGB = added light, A = mark). The toon shader writes a negative ink id for marked objects in its DepthNormals pass, and the ink pass (`DCM_InkComposite`) draws the outline where marked meets unmarked, pulsing with the global `_DCM_HighlightPulse`.

## 4. The phone

Raised with **Tab** (or the phone button in the corner), shown on the right of the screen in Jiwoo's hand, with the transcript to its left during a call. While the phone is up, the player cannot walk.

The phone is drawn in the game's inked style: a copper rim round a dark bezel with a notch, held in a hand (fingers round the left edge, the thumb on the right). The home screen shows the clock, the date and three apps on a plain dark gradient (the same background as the call screens), with a status bar (clock, signal, battery) and a home bar. **Back** (arrow, Esc or right-click) goes one screen back; **Home** returns to the home screen.

| App | What it shows | What it is for |
| --- | --- | --- |
| Contacts | Names, numbers, memos ("Choi Youngsik, 1F, rent due on the 7th"); a contact's page with the number as a chip | Is the caller's number one Jiwoo saved? |
| Chats | Messenger threads: family, Mangwon Heights residents, Yuna, the café crew, Hangang Express (delivery notices), AliStar (order messages); on later days, direct messages from the landlord or his son | What did the landlord or the courier write themselves, and when? Unread threads carry a badge |
| Nuri Bank | Accounts and balances, recent transactions | What is there to lose, and what was already paid (Day 0: the gas bill left by auto-pay a week ago). Money that left on an earlier day stays gone |

**Copy chips.** Every number, account or amount a caller says or a document shows appears as a chip. Clicking a chip copies it ("Copied: 010-9054-0071", "Paste it on the computer"). The computer's lookup field has a **Paste** button, and it offers the call's own number and account as one-click chips, so the player never has to type a 14-digit account number.

### 4.1 Calls

1. **Incoming.** The phone raises itself, rings and shakes. On the dark gradient the screen shows the caller's round portrait with a pulsing ring, "INCOMING CALL", the name if saved in contacts, otherwise "Unknown" and the number, and one control: **slide to answer** (a green knob on a dark track). There is no decline button and Tab does nothing until the player answers.
2. **In call.** The call screen (name or number, call timer, Apps, Speaker, hang-up) sits on the phone. The **transcript panel** sits to its left: the caller's lines with their portrait and time, the player's lines on the right. Lines type in; a "…" bubble shows while the caller is speaking. When a decision comes up, two response buttons and the **decision timer** appear at the bottom of the transcript.
3. **Investigating during a call.** The player can open any app (a green "Return to call (01:42)" bar stays on top) or lower the phone and walk to the computer or the drawer. With the phone down, a compact call HUD stays at the top of the screen: caller, the latest line as a subtitle and "Holding the line (Tab to ask or decide)". Eight seconds after the last line it makes room for the desk: it leaves and comes back without the line; the next line, or a decision, brings the whole of it back.
4. **Hanging up** is a verdict (refuse), and so is sending the money the caller asked for (go along). Both are given in the verdict panel (5.3). The phone's own hang-up button is off while the caller explains ("Listen first"); once he holds, it opens the same question as the panel's red choice.

### 4.2 Chats

Chats are evidence to read; nobody has to be answered. Messages that earlier days left behind (echoes) arrive as notifications while Jiwoo sits down ("Chats: Hyunwoo (landlord's son): …") and mark their thread unread. Opening a thread counts as reading it (`ClueEvent.ChatRead`). A photo is a drawn picture (`ChatMessage.photo`, a sprite's name; `photoCaption` describes it). The list shows the hour of today's messages and only the day of older ones.

## 5. Conversations

### 5.1 Structure

A conversation is a small graph of nodes. Each node plays a few lines (caller, player or system), then either continues to the next node or stops at a **decision** with exactly two options. An option says the player's line, then leads to another node or to an **ending**.

A line can carry **facts** (an account number, an amount, a phone number), which become copy chips in the transcript, and can deliver evidence as it is spoken (a chat message, a deposit in the bank app).

Decisions come in three kinds:

- **Ask**: a question that makes the caller commit to a checkable fact ("Which account, and in whose name?"). Legit callers answer plainly; scammers answer too, but their facts fail the check.
- **Test**: a request only the real party can meet. Legit callers agree or answer; scammers push back or dodge.
- **Commit**: the verdict (go along or refuse).

The **verdict panel** ends a call, and each scenario maps its choices to endings through its actions:

| Verdict | Ending |
| --- | --- |
| Send the money (the Transfer action's account, bank and amount; the confirmation shows the holder's name, like the bank's own check) | Go along |
| Hang up | Refuse |

Each verdict is said aloud first (the player's line, e.g. "I'm not sending anything. Goodbye.").

### 5.2 Example: "The protected account" (Day 1, scam)

```
[Caller 070-8844-2019, voice Daniel]
  "Hello, is this Kim Jiwoo? This is Manager Jeon from Nuri Bank's account protection team."
  "Twenty minutes ago, someone logged into your account from an unregistered device in Busan."
DECISION (Ask, 45 s)
  A: "Busan? I've been home all day."           → "A fraud ring is emptying accounts in Mapo today..."
  B: "How do I know you're really from Nuri Bank?" → "I have your account ending in 8814 on my screen..."
HOLD
  "To keep your savings safe, we'll move them to a protected account until the security reset at five."
  "Please transfer 1,200,000 won to the protected account: Nuri Bank 110-900-551207."
  "Stay on the line and don't tell anyone..."   "I'll hold while you open your bank app."
CASE OPENED   deadline 17:00 ("before the security reset")
Questions     why can't I call the bank?, whose name is on the account? (Jeong Miran, "an officer")
             , why an 070 number? ("our team's direct line")
Beats         16:34 "Are you still there?", 16:40 "I've opened a protection case for you"
             , 16:47 "They tried to log in again", 16:53 "Seven minutes", 16:57 "Three minutes!"
Actions       transfer to 110-900-551207 → go along (−₩1,200,000)
              hang up → refuse, 17:00 → timeout
Clues (2)     Computer → Check a bank account: JEONG MIRAN, a personal account, 2 fraud reports
              Computer → Check a phone number: not registered, an internet phone, 7 scam reports
```

### 5.3 The hold: questions, beats and the deadline

When a node is marked **holds**, the caller has made the ask and waits on the line. The CASE OPENED card appears (`caseInfo`: title, claimed identity, the ask, the deadline and the player's job) and the investigation starts.

- **Deadline**: an in-game time (`caseInfo.deadline`, 17:00). A widget under the clock counts down (amber at half, red and pulsing in the last quarter); at 0 it says "Time's up", the caller gives up and the timeout ending applies.
- **Questions** (`questions`): behind one button in the transcript while he holds, "Ask a question" with how many are left (key 1). It opens the list (keys 1–4; Back or Esc folds it), and the list folds again after each answer, so the hold itself shows two things: ask, or give a verdict (the user, 2026-12-30: all the questions at once were too much to read). Each can be asked once; the answer is voiced and may carry facts. Answers are written so they sound reasonable but give checkable facts away: the "protected account" is in an officer's *name*, the "new rent account" is "my wife's".
- **Pressure beats** (`beats`): lines he says at set in-game times. Beats already past when the hold starts are skipped unless they deliver something. The questions stay on the screen under such a line, and one that is asked in the middle of it cuts it short (`CallDirector.Ask`): a key pressed then is never lost.
- **The case card comes first** (`CallDirector.CaseCardFirst`, `OpenHold`): the questions appear once the CASE OPENED card is closed, not behind it.
- Screen-edge pressure, the tension layer of the music and a ticking clock follow the time left.
- The phone can go down at any time (Tab, or a press on the room): the call HUD at the top shows his latest line and "Holding the line (Tab to ask or decide)".
- **Verdict panel**: under the questions, a dark strip with YOUR VERDICT and two colour-coded buttons (gold "Send the money, ₩1,200,000 → Nuri Bank 110-900-551207", red "Hang up"). Each asks for a second click: the transfer with the recipient's name, or hanging up. The caller keeps talking over an open confirmation without closing it.

### 5.4 Patience and pressure

- Patience only drains while a decision is waiting, never while the caller is talking.
- Every decision node has its own patience time and pressure lines at thresholds. The **decision timer** shows it as a ring with seconds; it turns amber at 50%, red and pulsing at 25%.
- As patience drops, a pressure overlay darkens the screen edges and plays a heartbeat. It works whether the phone is up or down.
- At 0 on a day, the reply is left unanswered: the transcript says "You said nothing." and the caller goes on (`CallDirector.LeftUnanswered`). Both replies lead to the same place there, and somebody who reads slowly must not lose the case over small talk; only the verdict and the deadline end a day's call. In Training the ask is what the call is about: its **timeout ending** applies (too slow).

### 5.5 Endings and verdicts

Every ending has a verdict: **Go along** (did what the caller asked) or **Refuse** (hung up). Correctness follows from the truth; nobody authors it by hand:

| | Go along | Refuse | Timeout |
| --- | --- | --- | --- |
| Scam | Wrong | Right | Safe, but never decided (not right) |
| Legit | Right | Wrong | Wrong |

An ending also carries its consequence: a won amount and a line for the next morning's newspaper. The data model keeps a third verdict, **Verify** (calling a number the player looked up), for a later version with call-backs; no built day uses it.

## 6. Scenarios

### 6.1 Difficulty and design rules

A **clue** is a piece of evidence that points at the truth. Day 0 is practice: eight clues, one in every tool, each enough on its own, with the guide leading to them. From Day 1 a day brings one of its cases (6.2). Each day's first case needs one clue more than the day before and takes away one crutch.

| | Day 1 "the protected account" (Easy) | Day 2 "the new rent account" (Medium) | Day 3 "the held parcel" (Hard) |
| --- | --- | --- | --- |
| Clues | 2 | 3 | 4 |
| Where the clues are | Both on the computer, the first tool Day 0 taught | The lease in the drawer (or the number lookup), the account lookup, the residents' chat (legit: or the calendar note) | The courier's chat (or the calendar note), the shop's chat, the delivery slip (or the number lookup), the account lookup |
| What the computer says | Fraud reports on the account and the number: a lookup alone settles it | No reports on either. The names have to be compared with the lease | No reports, and the fake names sound official: the number is one digit off, the account holder a look-alike company |
| Truth | Always a scam | Scam or legit | Scam or legit |
| The day's newspaper | The matching warning ("there is no safe account") | A warning about new rent accounts: check whose name it is | A warning about parcel calls: compare the number and the account with the courier's own |

The other cases have **one clue each, and it is never on the computer**. There the number and the account come back clean and in the name the caller gives, in both truths, so a lookup cannot tell a scam from its twin. Each keeps its answer in a different place, so the player learns to use every tool instead of the browser every time:

| Case | The one clue is in | Why the computer cannot settle it |
| --- | --- | --- |
| Day 1 "the subscription fee" | Today's newspaper: the paper's own notice to its readers, in the box on the front page | The caller is a real man with an old phone and an old account. The question is whether he may still collect |
| Day 1 "the extra zero" | The bank app: did the money really come? | The buyer's phone and account are in the name she gives, whether she paid or not |
| Day 2 "Minjun's broken phone" | The family chat: what Mom wrote there that afternoon (and a question only Minjun can answer) | The phone and the account are a real "roommate's" (in the scam, a lent identity) |
| Day 3 "the dentist's deposit" | The calendar: what Jiwoo wrote about today's appointment (and whether the caller knows what it is for) | The number is a mobile phone in the name she gives; the account is a payment company's virtual account, which hides whose it is |

In these cases the box in the day's newspaper says how to check that kind of call without giving the answer (in the newspaper case the box is the notice itself), and the legit caller points at the evidence when asked while the scammer evades.

Rules for writing scenarios:

- No scenario is solved by a rule alone. Every scam asks for something its legit twin also asks for, and every twin pair shares the caller, the story and the ask.
- Nobody asks for a verification code, PIN or password. Money moves by transfer to an account the player can inspect.
- Every clue exists before the call starts, in a place the player can reach from the room or the phone.
- From Day 2 on, a single check can mislead: a clean lookup result, a caller who knows personal data, a real name on a fake account.
- A one-clue case has its clue in exactly one place. Nothing else in the day's evidence tells its twins apart.

### 6.2 The cases

| Day | Date | Case (`scenario`) | Truth | Clues |
| --- | --- | --- | --- | --- |
| 0 | Mon 5 Oct, a substitute holiday | The unpaid gas bill (`gas`): "Team Leader Baek" of Mapo City Gas's billing team says September's bill (₩18,420) is unpaid and the gas goes off at five unless it is transferred now | Scam (the guided day) | 8 |
| 1 | Tue 6 Oct | The protected account (`protected`): "Manager Jeon" of Nuri Bank's "account protection team" wants ₩1,200,000 moved to a protected account | Scam | 2 |
| 1 | | The subscription fee (`paper`): Oh Sangchul, manager of the Seoul Daily's Mapo branch, says the branch no longer collects at the door and asks for October to December (₩54,000) into an account in his own name | Scam or legit | 1 |
| 1 | | The extra zero (`sale`): Bae Sujin, who is buying Jiwoo's old monitor on Neighbour Market for ₩60,000, says she paid ₩600,000 by mistake and wants ₩540,000 back before her own rent is due | Scam or legit | 1 |
| 2 | Wed 7 Oct, rent day | The new rent account (`rent`): "Choi Hyunwoo, the landlord's son", father in hospital, this month's rent (₩450,000) to his account today | Scam or legit | 3 |
| 2 | | Minjun's broken phone (`brother`): a caller with Minjun's voice, on a number Jiwoo does not know, needs ₩280,000 for a screen repair, sent to his roommate Lee Dohyun | Scam or legit | 1 |
| 3 | Thu 8 Oct | The held parcel (`parcel`): "Yoon Seora, Hangang Express customs desk", the AliStar monitor is held for ₩56,600 duty and VAT | Scam or legit | 4 |
| 3 | | The dentist's deposit (`dentist`): Moon Jihye, coordinator at Saebom Dental, wants a ₩30,000 deposit for tonight's 18:30 appointment | Scam or legit | 1 |
| 4 | Fri 9 Oct, Hangul Day | Yuna's stolen bag (`yuna`), the first **video call**: Yuna, on holiday in Fukuoka with her cousin Somin, calls on video from Somin's number: her bag was snatched at Hakata station, and the hotel wants ₩650,000 before five, to Somin's account | Scam (a pasted face) or legit | 3 |

The twins share the caller, the voice, the opening and the ask; only the evidence and a few answers differ:

| | Scam | Legit |
| --- | --- | --- |
| Day 2 caller | 010-4127-8830: not registered, a prepaid phone opened 6 days ago | 010-2280-6614: CHOI HYUNWOO, the son's number in the lease |
| Day 2 account | Hanbit 620-118-449027: SEO JIYEON, a personal account opened 12 days ago ("my wife's") | Nuri 110-771-202358: CHOI HYUNWOO |
| Day 2 landlord | Posts in the residents' chat at 13:40 and 15:52 from home: fixing a light, rent on the usual account | Posted at 08:10 that he is in hospital and Hyunwoo collects the rent on this account; Jiwoo noted it on the calendar |
| Day 3 caller | 1588-5502: "KR Clearance Service", a business line opened 4 days ago (one digit off) | 1588-5520: Hangang Express customer centre, OFFICIAL NUMBER, the number on the delivery slip |
| Day 3 account | Hanbit 620-557-301144: KR CUSTOMS CLEARANCE, a business account opened 5 days ago | Nuri 5620-44-018830: HANGANG EXPRESS (CUSTOMS), a virtual account |
| Day 3 courier chat | "Cleared customs (taxes paid by the seller). Delivery Fri 9 Oct. Nothing to pay." | "Held at customs: ₩56,600 due", with the same account |
| Day 3 shop chat | AliStar: import taxes **included** at checkout | AliStar: import taxes **not included** |
| Day 3 calendar | Friday 9: "Monitor arrives! Hangang Express" | Thursday 8: "Monitor held at customs: duty 56,600 won, pay Hangang Express by 17:00" |

The one-clue cases differ in one place only. What the computer shows is the same in both truths:

| | Scam | Legit | The computer, either way |
| --- | --- | --- | --- |
| The subscription fee: the box in today's paper, "To our readers in Mapo" | The branch has a new manager since 1 October; Oh Sangchul no longer works for the paper; the fee is paid by giro slip only, never by a transfer over the phone | From October the branch no longer collects at the door; this week Oh Sangchul phones every reader (his number) for 54,000 won, to Nuri 110-457-803312 in his name | 010-8265-3317: OH SANGCHUL, a mobile phone since 2012. Nuri 110-457-803312: OH SANGCHUL, a personal account opened 2014. No reports |
| The extra zero: the bank history | No deposit today | Today 16:07, BAE SUJIN, +₩600,000, "Monitor (Neighbour Market)" | 010-3378-9024: BAE SUJIN, a mobile phone since 2017. Hanbit 620-481-207356: BAE SUJIN, a personal account opened 2016. No reports |
| Minjun's broken phone: the family chat | 15:52, Minjun, from his own phone: a photo of his library seat, "phone's on silent, so text me, don't call" | 15:22, Minjun, from the dorm PC: the screen is dead, he will call from his roommate Dohyun's phone; Mom: "I'm in a meeting till six, ask your sister" | 010-9046-2715: LEE DOHYUN, a mobile phone since 2021. Hanbit 620-204-771035: LEE DOHYUN, a personal account opened 2021. No reports |
| The dentist's deposit: the calendar | Thursday 8: "Dentist 18:30 → MOVED to Thu 22nd. I called them this morning" (the picture shows the 8th crossed out and the 22nd circled) | Thursday 8: "Dentist 18:30, wisdom tooth. Deposit 30,000 won: they ring this afternoon, it comes off the bill" | 010-5127-4406: MOON JIHYE, a mobile phone since 2018. Nuri 5620-71-336029: GAON PAY (payment agency), a virtual account that does not show which shop is behind it. No reports |

Each of these cases sets its own scene on the day card (`DayVariant.intro`): the Seoul Daily Dad subscribed Jiwoo to, the monitor sold on Neighbour Market, the rent already sent after class (so the day is not about the landlord), the dentist on the calendar all week.

Day 0 is small on purpose (18,420 won, a far deadline) and every tool answers it:

| Tool | What it shows on Day 0 |
| --- | --- |
| Newspaper | Today's warning: nobody collects a bill by phone |
| Computer, phone number | 010-7359-2046: not registered, a prepaid phone opened three days ago, four scam reports |
| Computer, bank account | Hanbit Bank 620-339-104772: HAN SUNGMIN, a personal account, not Mapo City Gas |
| Drawer | The September gas bill, stamped PAID (auto-pay, 28 September), with the company's real number, 02-555-0181 |
| Calendar | Today is a substitute holiday: offices are closed |
| Nuri Bank | 28 September: Mapo City Gas, 18,420 won out. The bill is paid |
| Chats | The residents' chat: unit 401 got the same call, and the landlord warns that the gas company never phones for money |
| Contacts | The caller is not there; a saved number shows its name when it rings |

Clues per variant (`DayVariant.clues`; each lists the events that count as finding it, see 7.5):

- **Day 0**: `paper`, `caller_number`, `account_owner` (the account lookup, or the name on the send step), `bill`, `calendar`, `bank`, `chat`, `contacts`, each with what the guide says about it (`topic`, `go`, `why`, `guide`, `circle`).
- **Day 1, the protected account**: `account_owner` (the account lookup, or the name on the send step), `caller_number` (the number lookup, Contacts, or the bank's own number on CheckFirst), `script` (the paper's local item describing the call).
- **Day 1, the subscription fee**: `notice` (the newspaper).
- **Day 1, the extra zero**: `deposit` (the bank app: the deposit, or in the scam the "nothing received yet today" row or the balance).
- **Day 2, the new rent account**: `number` (the lease in the drawer, or the number lookup), `account_owner`, `landlord` (the residents' chat; on the legit day also the calendar).
- **Day 2, Minjun's broken phone**: `family_chat` (Mom's message in the family chat), `quiz` (his answer, or dodge, to the Saturday question).
- **Day 3, the held parcel**: `courier_notice` (the Hangang Express chat, or the calendar), `taxes` (the AliStar chat), `number` (the delivery slip, or the number lookup), `account_owner`.
- **Day 3, the dentist's deposit**: `calendar` (the calendar), `booking` (her answer to "what am I booked in for?").
- **Day 4, Yuna's stolen bag**: `face`, `wave` (the video), `yuna_chat` (her own chat), `quiz` (her answer, or dodge, to "what did we eat after class yesterday?").

### 6.3 The household and what is always there

- **Kim Jiwoo** (22), third year at Hanbit University, barista at Mangwon Roasters on weekends, lives alone in Mangwon Heights 302.
- **Family**: Mom (Park Hyejin) and Dad (Kim Dongsu) in Suwon, brother **Minjun** (19, first year in Daejeon), Grandma in Jeonju.
- **Building**: landlord **Choi Youngsik** (1F) and his son **Choi Hyunwoo**; the residents' chat.
- **Friends**: Seo Yuna (concert), café manager Han.
- **The newer cases' people**: Oh Sangchul (58), who runs or ran the Seoul Daily's Mapo branch; Bae Sujin (31), the buyer of Jiwoo's old monitor; Lee Dohyun, Minjun's roommate (or the name on a lent account); Moon Jihye, coordinator at Saebom Dental (or the name on a lent phone).
- **Baseline evidence** (`ContentBuilder.Household`): eight contacts; six chat threads with a week of history; Nuri Bank everyday account 110-302-558814 (about ₩1.28 million) and tuition savings (₩3,000,000) with a month of transactions; the lease, the paid gas bill, a delivery slip and a receipt in the drawer; the calendar with six notes; a directory of accounts and numbers the computer can look up (the family's, the landlord's, the bank's 1599-0000, Mapo City Gas's 02-555-0181, Hangang Express's 1588-5520, 112, 1332).

## 7. The run

### 7.1 Picking the case and the truth

`DayData.variants` holds one `DayVariant` per truth of each of the day's cases (call, phone, room, directory, clues, papers, rule, and the day card's intro when the case has its own). A scam and its legit twin share a `scenario`; the ids are `scam` and `legit` for the day's first case and `paper_scam`, `sale_legit`, `brother_scam`, `dentist_legit` and so on for the others. `DaySetup.Pick` chooses when the day starts:

1. **The case.** The one the player has finished least often over all weeks (`GameRun.TimesPlayed`, kept in PlayerPrefs `DCM.Played` and not cleared by a new week); among equals, the first in the day's list, so a first week plays each day's first case and later weeks bring the others in turn. So Play again on a finished day brings another of the day's cases.
2. **The truth.** At random among the case's truths.
3. **One rule.** A run always has a legit caller: on the last day up to Day 3 (`DaySetup.LegitBy`) that has a legit variant, if every earlier day was a scam, only the legit variants are in the pool. Day 4, the finale, is never forced.

`forceVariant` on `DayDirector` plays one variant (by id) for testing, and `GameRun.ForceNextVariant(id)` does the same once for the next day started (PlayerPrefs `DCM.ForceVariant`, cleared when read); the UI tour uses it to get Day 1's first case.

### 7.2 Evidence each day

`DaySetup.Compose` builds the day on top of `ContentBuilder.Household`, one timeline of Jiwoo's week that each day shows as it stands at its start time:

1. The variant's own phone, room and directory (cloned, so play never edits the assets).
2. History from the saved earlier days: money that left on a call (the savings cover what the everyday account can't) and yesterday's front page on the desk newspaper (the 2D panel and the printed prop).
3. Echoes (`DayData.echoes`): each reacts to one earlier day, the case it played (`scenario`), its truth and its outcome. They never hold a clue for today's case. Those marked `notify` pop up as notifications while Jiwoo sits at the desk. Money that moved after a call (a fee paid a day late, an overpayment that did arrive) is an echo too, repeated in every later day's list so the balance stays right all week.

| After | Echoes |
| --- | --- |
| Day 0, sent the money | Jiwoo telling the residents' chat she paid the fake bill, and the landlord's "report it to 1332"; the day card line "18,420 won, gone"; the transfer in the bank history |
| Day 0, hung up | Jiwoo posting the caller's number in the residents' chat, and the landlord's "well done, 302" |
| Day 0, ran out of time | The day card line: the "gas company" gave up at five and the gas is still on |
| Day 1, sent the money | Mom in the family chat and Jiwoo's reply; the day card line "probably gone for good" |
| Day 1, hung up | Yuna's reaction; Jiwoo warning the residents' chat with the number, and a neighbour's thanks |
| Day 1, ran out of time | A neighbour's warning about the same number in the residents' chat |
| Day 2 scam | The landlord's warning in the residents' chat (and his thanks, if Jiwoo hung up); if the fake son got the money, a direct message from the landlord and the real rent paid again |
| Day 2 legit | Hyunwoo saved in contacts; his thanks, or his understanding reply and the rent paid a day late; the landlord posting from hospital |
| Day 1 "the subscription fee" | Scam: Dad in the family chat ("report it to 112, and read the front page next time", or "well done, I pay by giro"). Legit: Dad's thanks, or his "he's real, send him the fee tomorrow" and the fee paid on Wednesday morning |
| Day 1 "the extra zero" | Scam: Jiwoo telling Yuna, and Yuna's reply. Legit: the ₩600,000 deposit stays in the history, and, if Jiwoo kept it, the ₩540,000 returned on Wednesday morning |
| Day 2 "Minjun's broken phone" | The rent paid on Wednesday afternoon, and what Minjun and Mom wrote that afternoon. Scam: the real Minjun ("What money? My phone is fine", or "Good thing you asked"). Legit: "Phone's alive!", or "that really was me" and the roommate paid back that evening |

### 7.3 Saving

`GameRun` keeps a `DayRecord` per finished day in PlayerPrefs (`DCM.Run`): variant, outcome, money, clues, times, the caller and any transfer. Beside the week it keeps, in `DCM.Played`, which a new week does not clear: how often each case has been finished (7.1), the truths seen and trick cards won (7.7), and each day's progress (`days`: times finished, times right, and its last `DayRecord`). A save from before the day select gets its progress from this week's days the first time it is read.

**Days open for good.** Day 0 is always open; any other day opens once the day before it has been finished, in any week (`GameRun.Unlocked`). So the tutorial is never forced on a returning player. The title's **Choose a day** (`DaySelectView`, UI/Menus/DaySelectView.cs) shows the days as wall-calendar pages side by side: the date, DAY n, the difficulty stars and the notebook's help (Tutorial, Notebook hints, No hints, You write the notes), how the day went this week (the caller, the case and a tick or cross) or "Finish Day n first" with a lock, and what is left to collect there (truths seen, trick cards of its cases). A day opened but never finished is tagged NEW. The suggested day (`GameRun.Suggested`: where this week goes on, else the first open day never finished) is green, with Continue; the others read Play or Play again.

Picking a day plays it at once. Its earlier days must be in the week for the money and the echoes: any this week has not played comes back as it went the last time it was finished (`GameRun.FillBefore`). Finishing it drops this week's later days, which are played again (they were built on another outcome).

**On the web** a browser files PlayerPrefs under the build's address, and every upload to itch.io has a new one. `Saves.Write()` (used instead of `PlayerPrefs.Save()`) therefore keeps a copy of the saves and settings in the page's localStorage (`dont-call-me/<key>`), and a build that has no save of its own takes it from there when it starts: an update no longer sends a returning player back to Day 0.

**Every day open on the web** (the user, 2026-12-30): in a browser all five days can be picked from the start (`GameRun.AllOpen`), and the day select says to begin with Day 0 if one is new. Start still begins at Day 0. The Mac and Windows builds open the days one after the other.

**Demo.** In those builds, typing DEMO on the title screen opens every day on that machine (`GameRun.Demo`, PlayerPrefs `DCM.Demo`), for a booth or a pitch where the audience should jump straight to Day 3; a yellow note says so, and typing it again closes them. A week that starts in the middle knows the days it has (`GameRun.Before`): the money, the bank's history and the desk's paper go on from its first played day, only the days before that leave no echoes. Such a week may meet no scam at all: its last day then brings one (`DaySetup.Pick`), and a short week with nothing but real calls is WELL JUDGED instead of SCAM-PROOF. The playtest log marks each day with `demo`, so demo sessions can be left out.

The title's green button plays the suggested day (Start on a first visit, Continue after) and becomes Choose a day when every open day is finished. The first finish of a day says DAY n OPENED under the red pen. **Case Files** keeps this week's record (one row per day, "Not played this week" for the others) and New week, which clears the week's rows: a player who has opened more than the tutorial then picks the day to start from. The morning after offers the next day, the same day again or the menu; the week's summary offers Choose a day, the week as a picture to save, or the menu.

### 7.4 Newspaper

Each variant authors its own *Seoul Daily* (`RoomContent.newspaper`) and one front page per outcome for the next morning (`DayVariant.papers`):

- **Today's paper** (the desk panel). Day 0: the story behind today's scam. Days 1 to 3: yesterday's case as it turned out, taken from the saved day (Day 1 keeps its own warning story when no Day 0 was played, as when the Room scene is opened directly). Beside it the warning box, local news and ads.
- **The next morning** (End scene): the headline and story for what the player did, beside the case summary. Every case has its press photo (`EndPaper.photo`, a picture in `StreamingAssets/Photos` that `NewsPhoto` fetches, and its caption). The story runs beside the photo and goes on below it over the whole width, as in a real paper; it is set in 24 px type, or smaller (down to 17) until the page shows whole (`EndScreen.SetStory`).
- **The desk prop.** The folded paper on the desk is a printed texture. `Content → Print Desk Newspapers` exports every front page that lies on the desk the next day (every outcome of every variant of Days 0 to 2) to `Tools/ArtGen/papers.json`, `tex_prints.py papers` prints them in the same style as the first day's paper to `Assets/StreamingAssets/Papers` (JPEGs, `*_ko` in Korean), and each `EndPaper.print` names its print. `DayDirector` fetches the day's print while the DAY card is up and puts it on the prop.

| Rule (shown the next morning and in the week summary) | Taught by |
| --- | --- |
| Check before you pay. A caller's story is only a story. The number, the account, your own papers, your calendar, your bank and your chats tell you what is true. Check them, then decide | Day 0 |
| Banks never "protect" your money. A bank never moves it to a "safe" or "protected" account. Look up the account and the caller's number first: a stranger's name on an "official" account means stop | Day 1 |
| A new rent account? Check the lease. No reports doesn't mean safe: check the caller's number and the account holder's name against your lease, and ask the landlord's own chat | Day 2 scam |
| Checking works both ways. When the number in your lease, the landlord's own message and the name on the account all match, the change is real. Check, then act | Day 2 legit |
| Is anything due? Read the courier's own notice and check who owns the number and the account. If the courier says nothing is due, nothing is due | Day 3 scam |
| Pay duty only to the courier. Real duty shows up in the courier's own notice, with an account in the courier's name. When they match the call, paying is safe | Day 3 legit |
| A real name is not permission. Someone collecting for a company you pay? Looking him up only proves that his name is real. The company's own notice says who may collect, and how | The subscription fee, scam |
| The company's own notice settles it. When it names the collector, the amount and the account, paying him is safe. Read the notice, then act | The subscription fee, legit |
| "I sent you too much"? Open your bank. Money that never arrived cannot be returned | The extra zero, scam |
| Return it to the name it came from. When the deposit is in your own history under the caller's name, the extra is theirs | The extra zero, legit |
| Ask them where you always talk. A voice can be copied and a lookup can come back clean: ask family in the chat you already share | Minjun's broken phone, scam |
| Their own message explains the strange number. The same check clears a real call. Check, then help | Minjun's broken phone, legit |
| What did you arrange yourself? A caller who knows your appointment is not proof. If your own notes don't match the call, don't pay | The dentist's deposit, scam |
| Your own note is evidence too. When it says the same as the caller (the time, the amount, the call itself), the request is real | The dentist's deposit, legit |

The wording follows the public warnings of Korea's Financial Supervisory Service and National Police Agency.

### 7.5 The case notebook and clue tracking

`CaseNotebook` (Flow) is today's notebook, made by the day director when the call comes in and shown by `NotebookView` (UI/Hud) at the left edge, under the guide's note on Day 0 (N folds it; room panels open beside it). While the caller talks it only says who is calling ("New case"); the case's name, what they want and the deadline are written in when the case file closes, so nothing is given away before the caller has said it. It holds:

- the claims heard so far: a line with `ConvLine.claim` adds its claim once it has been said (or skipped);
- what was circled (`FiledMark`: the mark, the item's text as quoted, where it was), filed under the mark's claim and any it also settles (`MarkDef.also`). A mark none of whose claims has been heard yet waits under "Other notes";
- a stamp per claim (TRUE or FALSE), allowed only when something is filed under the claim. Letting go of the last circled item takes the stamp off too.

**One claim is open at a time**, with its words, its notes and the two buttons that judge it: the one just given something, the one clicked, the one the guide asks about, or, half a second after a stamp has landed, the next one that can be judged. The others fold to their first words, their stamp (or a "?") and the number of notes, with "true or false?" while they wait for a stamp; a claim nothing is filed under stays whole and says where to check it. That way all claims stay in sight. When the notebook is longer than its page all the same, a strip at that edge names what is scrolled out: the claim whose stamps are above or below, or the case at the top; a click leads there. Once the words of a claim have gone up while its notes and stamps are still on the page, the strip carries those words, so nobody stamps a claim without seeing it. A strip is as high as it takes to cut no line of text in half.

`Markable.Attach` (UI/Core) makes an item circleable when today's case has a `MarkDef` for it: the newspaper's headline, paragraphs, warning box, local items and ads; a drawer document's fields, body lines and scanned picture; calendar notes; a CheckFirst result card; a chat message; a bank history line, the "nothing received yet today" row or an account card; a contact's card; a caller's answer in the transcript (on a Write day through a small Circle button, since a click on the line pins it). A mark names its claim, its place (`MarkPlace`) and a key (see `MarkDef.key`). Under the pointer an item lights up with a faint ring; a click draws the full ring (`InkRing`: a pen goes round the item's own size in half a second, a little past where it began; a page with things to circle shows 20 points more on either side, `.ring-room`, because a scroll box cuts off what is outside it, and the pen keeps closer where there is less room) and plays a pen scribble; a second click lets go. On the guided day every circleable item shows the faint ring all the time. Decoys are marks too: every circleable item is filed under some claim, so filing gives nothing away.

**How much the notebook helps** is the day's `NotebookHelp`, and the difficulty climbs by taking help away one piece a day. The DAY card shows it as stars (`DayData.level`, out of `DayData.TopLevel`) and a NEW TODAY box (`DayData.newToday`):

| Day | `help` | Stars | The notebook gives | NEW TODAY |
| --- | --- | --- | --- | --- |
| 0 | `Guided` | none (TUTORIAL) | Claims written in, "Check: …" places, every circleable item glows faintly | The case notebook |
| 1 | `Hints` | 1 | Claims written in, "Check: …" places, nothing marked beforehand | What to circle is no longer marked |
| 2 | `Plain` | 2 | Claims written in, nothing else | No more hints |
| 3 | `Write` | 3 | Three empty lines | Write the claims down yourself |
| 4 | `Write` | 4 | Three empty lines, and the caller's face on a video call | Video calls: watch the lips, ask for a wave |

**Video calls (Day 4, 7.5.1).** A conversation with a `video` (`VideoCall`: the face's frames, whether it is `faked`, and what there is to see in it) rings as INCOMING VIDEO CALL and fills the phone with the caller's face (`VideoFeed`, UI/Phone), with Jiwoo's own picture in a corner, the name and timer in a dark box and the buttons in one row at the foot, so the face stays clear. The face blinks and moves its lips with the caller's voice: they open as it gets louder and shut in its pauses (`VoiceShape`). A faked face's lips do the same 0.6 s late, so they move in the pauses and go on after the voice has stopped, and its edge shimmers every few seconds. A line with `ConvLine.act = "wave"` (the answer to "wave your hand in front of your face") brings the phone up on the call and plays a wave: a real face is covered by the hand, a pasted one stays on top of it with only the fingertips showing. Two things can be circled (`MarkPlace.Video`): the face (key `face`) at any time, and once the wave is over a still of it that stays on the call screen (key `wave`). **What is there, the player says** (2026-12-27; the game used to file its own finding, which gave the answer away): a click lays a slip of notepaper over the foot of the video (`SightCard`, "What do you see?"; for the face with a word on where to look, for the wave with a larger still) with the two notes of a `Sighting` (`lips`, `wave`), first what a real face would show, then what a pasted one would, and "Not sure yet". The note picked is filed. The wrong one is filed as well, with nothing said on the spot: it finds no clue (`FiledMark.misread`), and in the morning the red pen says "You misread the video." under its claims. The frames are drawn from a 3D figure like the portraits, made by `Tools/ArtGen/portrait_art.py vc_yuna` (`vc_<name>`, `_talk`, `_talk2`, `_blink`, `_wave1..3`, and for a faked face `_fake_wave1..3` and `_fake_glitch`), all on one palette; the art team can replace them under the same names. `ContentCheck` makes sure a video call has all its frames and both notes of either sight.

On a **Write** day `Hear` adds nothing: the player fills the lines by clicking the caller's lines in the transcript (`Pinnable`, UI/Core; every caller line can be pinned, claim or not, so pinning gives nothing away). A pinned line shows as the caller said it; if its `ConvLine.claim` is set it holds that claim's evidence and stamps, otherwise nothing will ever file under it, and what is circled for an unpinned claim waits under "Other notes". At most three lines (`CaseNotebook.MaxEntries`): a fourth is refused with a note, and "Take out" frees a line (its stamp goes, its circled items move to "Other notes"). A line that repeats a claim already on the page joins it instead of taking another one, and a line that claims nothing checkable says so at once. Every line that makes a claim must be the caller's (`ContentCheck` checks it).

The day's record keeps the stamps (`claim:T` / `claim:F`), the circled marks and the claims that were in the notebook (`noted`). The next morning's card replaces the clue list with **the notebook checked by the paper**: each claim, the player's stamp (or "?"), a tick or a cross, and `ClaimDef.note` in red (the truth and where it could be seen). On a Write day it is the player's own page: the lines they pinned, in their order and words (shortened as in the notebook, `NotebookView.Brief`), then the claims they never pinned, without a number, whose notes start with "You never wrote this one down."

`ClueTracker` marks a clue as found when one of its marks is circled (`Marked`), or for the account clues when the verdict's send step shows the recipient. Panels and apps still report what the player looked at through `ClueEvents` (for the tutorial and the playtest log, 7.8):

| Event | Raised when | Target |
| --- | --- | --- |
| `PanelOpened` | A room panel opens | The panel's name, e.g. `Calendar` |
| `DocumentViewed` | A drawer document is shown | The document's title |
| `NumberChecked` | The computer looks something up | The phone number or account |
| `RecipientShown` | The verdict's send step shows who gets the money | The account |
| `ChatRead` | A chat thread opens | The thread's id |
| `BankOpened` | The bank app opens | — |
| `ContactsOpened` | The contacts app opens | — |
| `Marked` | Something is circled for the notebook | The mark's id |

Each `ClueDef` lists the events that count. Finding clues does not change the outcome; the count shows in Case Files and the week's summary.

### 7.6 Summary

After the last day (Day 4), **Your week** lists each day's case and truth (Day 0 included), what the player did, right or wrong and clues found, then right calls, money lost to scams, the savings before and after, the truths seen and trick cards won so far (7.7), a rating (Scam-proof, Careful, At risk; Well judged for a demo's short week without a scam) and the rules learned. Buttons: Choose a day (back to the title with the day select open), Main menu.

### 7.7 What carries over: truths seen and trick cards

Two collections give a reason to play another week. Both live in PlayerPrefs `DCM.Played` (with the cases' play counts) and survive New week.

- **Truths seen.** Every case has a twin (its scam and its legit truth share the caller and the words; the protected account and Day 0 have one truth). `GameRun.MarkPlayed(day, case, scam)` records which truth was played to the end. Case Files' **Cases** page (`CaseBook`, UI/Menus/CollectionViews.cs) lists every case day by day: a case not met yet shows no name and a grey portrait, each truth is a SCAM or REAL stamp when seen and a face-down "?" when not, with "1 of 2 truths seen". The next morning says the same under the red pen ("Every case has a twin. You have seen 1 of 2 truths of this one."). Older saves count this week's finished days too.
- **Trick cards.** `DayCatalog.tricks` lists 15 `TrickDef`s (`ContentBuilder.Tricks.cs`: a name, how it works, the tell), and every false claim names one (`ClaimDef.trick`, set with `.Via(...)`; several cases share a trick, the new account appears in four). Stamping a false claim FALSE wins its card (`GameRun.CatchTrick`, with the day and case where it was first caught). The next morning shows NEW TRICK CARD(S) under the red pen with a chime; Case Files' **Trick cards** page says how a card is won and shows all 15, the won ones first and the others face down. `ContentCheck` makes sure every false claim names a trick that exists and every trick can be won.

### 7.8 The playtest log

`PlaytestLog` (Flow) writes one JSON object per line for everything a player does: `day_start` (case, truth, notebook help, language), `answer`, `reply`, `ask`, `skip`, `look` (each `ClueEvent` but `Marked`: panels, documents, lookups, chats, the bank, contacts), `circle` / `uncircle` (mark, claim, place), `stamp`, `pin` / `unpin` / `pin_full`, `investigate`, `verdict`, `timeout`, and `day_end`, a summary: right or wrong, minutes, claims and false claims, false claims caught, wrong stamps, claims noted, marks circled and decoys among them (a mark no clue counts), clues found, seconds from answering to the first circle, the first place looked, new trick cards. Every line carries the session, the day, the variant, seconds since the day began and the game clock.

It goes to `playtest/<session>.jsonl` under the persistent data folder in a desktop build, to the project's `Temp/Playtest` in the editor (test runs stay out of real data), and in a browser to PlayerPrefs `DCM.Playtest` (the newest 400,000 characters). Case Files' **Save playtest log** opens the folder, or in a browser downloads the file (`Plugins/WebGL/DcmDownload.jslib`). `python3 Tools/Playtest/summarize.py <files or folders>` turns the logs into Markdown tables: right verdicts by day, per case and truth (false claims caught, wrong stamps, decoys, clues), time to the first circle, the first place looked, right verdicts of players who stamp against those who do not, the questions asked.

## 8. Architecture

### 8.1 Folders and assemblies

```
Assets/_Game/
  Scripts/
    Data/       ScriptableObject definitions (day, conversation, phone, room, directory, voice bank),
                Loc + LocKo (language, Korean UI strings), Facts (numbers and money)
    Flow/       DayDirector, DaySetup, GameRun (save), CallDirector, ClueTracker, TutorialGuide, SceneFlow
    Player/     FirstPersonController, WalkPath
    Gameplay/   Interactor, Interactable, TitleCamera
    Rendering/  DCMLook
    Story/      The Story's chapter: StoryDirector (the script), StoryContent (texts, calls, phone), StoryStage,
                StoryCamera, StoryActor, StoryProp, Json (17)
    Audio/      GameSettings (volumes, look sensitivity), MusicPlayer (loop + tension layer), VoicePlayer
    UI/         UI Toolkit views: Core (UIKit builders, shared elements, skin, clock, clipboard, SFX),
                Panels (newspaper, drawer, calendar, computer), Phone (three apps, call screens),
                Call (transcript, call HUD, verdict panel), Hud (HUD, tutorial card, toasts),
                Day (DAY card, CASE OPENED, deadline, fade), Menus (title, pause, settings, next morning),
                UIManager, UITour (development)
    Editor/     Art pipeline, UI pipeline, content builder, audio pipeline, scene pipeline, GameCapture
  UI/
    Fonts/      OFL fonts with their licences, generated font assets
    Sprites/    Generated 9-slice frames, icons, portraits, document images, the phone and the hand,
                call buttons, status icons, app tiles, the title logo and the menu icons
    Uss/        Theme.uss plus Phone, Panels, Call, Menus, Training and Story style sheets (a real Button, Slider or
                TextField with colours of its own repeats them for :enabled:hover, :enabled:active and :enabled:focus,
                or Unity's default theme repaints them)
    Settings/   Panel settings, text settings, theme style sheet, UISkin (every UI texture by name)
  Audio/
    Music/      Generated loops (Tools/Audio/music.py)
  Data/
    Day0/       One truth: phone, directory, room, the call, the day (clues, next-morning papers, rule)
    Day1..Day3/ Each day's asset plus a call, phone, room and directory per variant
                (Day1_*, Day1_Paper_Scam_*, Day1_Sale_Legit_*, Day2_Scam_*, Day2_Brother_Legit_*, Day3_Dentist_Scam_*, …)
    Day*/ko/    The same in Korean (Day0_ko, Day2_Scam_Call_ko, …)
    VoiceBank   Every voiced line by voice and text: which pack it is in, and where
  Resources/DayCatalog  The days of the run, in order (found without scene references); DayCatalog_ko in Korean
  Art/          The room model, textures, materials, shaders
  Prefabs/
  Scenes/Home.unity, Room.unity, End.unity, Story.unity
```

Assemblies: `DontCallMe` (runtime), `DontCallMe.Editor`.

### 8.2 Game flow

Four scenes; `SceneFlow` loads them and hands the day's result from Room to End.

```
Home (TitleScreen) → Room (DayDirector + CallDirector) → End (EndScreen) → Room again or Home
Home → Room (TrainingDirector) → Home        Home → Story (StoryDirector) → Home
```

`DayDirector` runs a day. `Prepare` (called by `UIManager` as it wakes up, so the phone and room show the day's content from the first frame) takes the day from `GameRun.PendingDay` (or its own field, Day 1, when the Room scene is opened directly; a run starts at `GameRun.FirstDay`, 0), picks the case and the truth and composes the evidence (7.1, 7.2). Then: the DAY card with the case's intro and the echoes' lines, the seated start (a tutorial day: the guide; other days: the echoes buzz in), the forced call, the CASE OPENED card when `CallDirector` reports the hold, the investigation against the deadline (beats, music tension, screen-edge pressure, ticking), and the fade to the End scene with a `DayResult` (outcome, ending, money, time taken, clues found), recorded in `GameRun`. `CallDirector` plays the call: voiced lines, decisions, the hold and its questions, the verdict and the endings.

### 8.3 Main classes

| Class | Responsibility |
| --- | --- |
| `DayDirector` | The phases of a day (Waiting, Intro, Seated, OnCall, CaseCard, Investigating, Ending, Done), the deadline, the pressure, the record |
| `DaySetup` | Picks the variant (the day's case, then its truth); composes the day's phone, room and directory from the variant, the history and the echoes |
| `GameRun` | The saved run: one `DayRecord` per finished day; how often each case has been finished; the variant a tool asked for |
| `CallDirector` | Plays a `ConversationData`: ring, lines with voice, decisions and patience, the hold, questions, the verdict's actions, endings |
| `ClueTracker` | Which of today's clues the player has seen (7.5) |
| `TutorialGuide` | The tutorial day's guide: the step for the current state (before the hold from the phase, during it from the first clue not found), what the last place showed, the spotlight, when the call may start (2.1) |
| `UIManager` | The UI document: panels, the phone, the transcript, HUD, cards, pause and confirmations; locks the player's input while a panel is open |
| `Interactor`, `Interactable` | What is under the cursor, the prompt, opening its panel; the outline and light on usable objects |
| `RoomThings`, `RoomWords` | The things that are no evidence: their names under the pointer and what Jiwoo thinks of them (3) |
| `Loc` | The language and the UI's Korean strings (10) |

### 8.4 Input

- Actions in `Assets/InputSystem_Actions.inputactions`: `Drag` (drag to look), `Phone` (Tab), `Back` (Esc, right mouse button in panels), `Interact` (E, plain press) and the mouse click. `1`–`4` pick a decision option or a question.
- **Fingers** (2026-12-26): on a tablet, or on a laptop's touch screen, a tap is the click and a swipe turns the view. `Pointing` is what points at the room, the mouse or a finger, whichever was used last (a finger points only while it is on the glass, and in the frame it leaves it); UI Toolkit hears of touches by itself. Texts that name a key say something else to a finger (`Loc.ByFinger`, the table in `LocFinger.cs`), and the key caps leave the screen (`.by-touch`). In a browser the page swallows the mouse that is played after every tap, or each tap would count twice.
- Looking: hold a mouse button and drag to turn, 0.15° for every point the pointer goes (the screen's own unit, whatever its density) at look sensitivity 1.0, in the room and in the Story alike. The Input System reports the way differently on each platform (a Mac a quarter of the points, a browser the picture's pixels, Windows the mouse's own steps); `PointerTravel` evens that out. Drags shorter than a few points count as clicks, and presses that start on the UI never turn the view. UI that is hidden or faded out never catches the pointer, so a press anywhere on the room always looks or interacts.
- A press on the room while the phone is up puts the phone away and the same drag turns the view; a ringing phone stays up. A click on the dimmed room around a panel closes it, and clicking the call HUD brings the phone back; the phone button, the banner and the pause button work through the dimmed room too (`UIManager.ClickBesidePanel`).
- `UIManager` keeps the open panel. Opening one calls `FirstPersonController.SetInputLocked(true)`; closing it unlocks. Esc goes back one screen in the phone, then closes the panel.
- `Interactor` raycasts from the mouse cursor and takes the nearest interactable on the ray, anywhere in the room: furniture and props on the way never block it, so whatever glows can be pointed at. It shows the prompt and, on click or E, `Use`s it: opens the panel within `Reach` (2 m), else walks the player over and opens it on arrival (see Reach and walking). A click that ended a drag (`FirstPersonController.PressWasDrag`) is ignored; a press only becomes a drag once the pointer is 10 points away from where it went down, and the view then catches up with those 10 points. The view follows the drag through a short exponential ease (`lookSmoothing`, 24 per second), so uneven mouse deltas do not judder; walking speeds up in about 0.17 s and stops a little quicker (`deceleration`), so a released key does not slide. `Interactor` and `Interactable` live in their own files: Unity only serialises a component whose class matches its file name.

## 9. Data model

```
DayCatalog (SO)        days[]   in Resources, loaded by name (DayCatalog_ko in Korean)
DayData (SO)           day, tutorial, dateLabel, shortLabel, place, startTime, intro, ringDelay, nextDateLabel, builtWith
                       variants[]   DayVariant { id (scam | legit | paper_scam | …), scenario (the case), intro,
                                    conversation, phone, room, directory,
                                    clues[] { id, text, where, topic, go, why, guide, circle (tutorial day), when[] { ClueEvent, target } },
                                    papers[] { outcome, headline, subhead, body, verdictNote, print },
                                    ruleTitle, rule, ruleSource }
                       echoes[]     DayEcho { afterDay, scenario (that day's case; empty for any),
                                    truth (Any | Scam | Legit), outcomes (flags),
                                    kind (Chat | BankTransaction | Contact | DayCard),
                                    from, sender, avatar, when, title, text, amount, outgoing, notify }

ConversationData (SO)  caller { displayName, number, inContacts, portrait, voice }, isScam
                       nodes[]      { id, lines[], decision?, next, holds }
                                    Line { speaker, text, spoken (what the voice says), facts[], deliver[] }
                                    Decision { kind (Ask | Test | Commit), patienceSeconds, a, b, pressure[] }
                       caseInfo     { caseTitle, claimedIdentity, ask, deadline, deadlineReason, objective }
                       verdict      { goAlong, goAlongDetail, refuse, refuseDetail, goAlongLine, refuseLine }
                       questions[]  { label, playerLine, answer Line[], endingId? }
                       beats[]      { at (in-game time), line }
                       endings[]    { id, verdict, timedOut, moneyDelta, lines Line[], consequence }
                       actions[]    { kind (Transfer | HangUp), target (account), bank, amount, endingId }

PhoneContent (SO)      contacts[]   { name, number, memo, portrait }
                       chats[]      ChatThread { id, title, avatar, group,
                                    messages[] { sender, avatar, when, text, outgoing, photo, photoCaption, facts[] } }
                       bank         { bankName, accounts[] { name, number, balance },
                                    transactions[] { when, counterparty, memo, amount } }

RoomContent (SO)       newspaper    { masthead, issue, dateLine, headline, subhead, photo, caption, body[],
                                    warningTitle, warningText, local[], ads[], print }
                       drawer[]     DocumentData { title, kind, issuer, fields[] { label, value, isFact, factKind },
                                    body, stamp, image }
                       calendar     { title, image, todayLabel, today, entries[] { day, label, text } }

WorldDirectory (SO)    what the computer can look up
                       accounts[]   { bank, number, holder, note, reports[] }
                       numbers[]    { number, owner, note, official, reports[] }

DayRecord (saved)      day, variant, scam, outcome, moneyDelta, savingsAfter, clues[], cluesTotal, decidedAt,
                       minutesTaken, callSeconds, callerNumber, callTime, transferTo / Bank / Account
Cases played (saved)   day, scenario, times   kept across weeks, for picking the least-played case
VoiceBank (SO)         entries[] { voice, text, AudioClip }   looked up by voice + spoken text
```

- `Fact { kind (Phone | Account | Name | Case | Url | Amount | Text), value }` is what a copy chip holds.
- `spoken` lets the voice read an account number digit by digit while the transcript shows `110-900-551207`. Voice clips are found by voice and text, so a changed line only needs the voice pipeline run again.
- Without a clip, a line stays on screen for a time that follows its length.

## 10. UI

All panels are UI Toolkit: one `UIDocument` with a panel settings asset scaled for 1920 × 1080 (screen match mode Expand: a window of another shape never gets less room than that, so nothing lies over anything else on a 16:10 laptop; the call and the phone keep to the middle of a taller window) and one theme (`Assets/_Game/UI/Uss/Theme.uss` plus per-area sheets). Templates are small C# builders (`UIKit`, `PhoneScreen`, `RoomPanel`) that only set classes and content, so a new screen or document is a few lines of layout and all styling stays in USS. The look follows `references/UI`: cream paper with hand-inked outlines, dusty blue insets, pixel-art portraits, chunky square buttons with a drop shadow.

| Panel | Notes |
| --- | --- |
| Newspaper | Paper sheet, *Seoul Daily* masthead, front page with a halftone photo, warning box, local news, ads |
| Drawer | The open drawer seen from above (rim, dark boards, a pencil, an eraser, two clips, a ruler, a roll of tape, two coins, a rubber band) with the documents in it as paper: a tab per document, previous and next; numbers and accounts as chips; a PAID stamp as an image (납부완료 in Korean). A document's `kind` picks its sheet (`.doc--bill` and its like, drawn by `ui_art.py drawer_papers`): the contract has a double border and the landlord's seal, the gas bill and the courier's slip a coloured band with the company's mark, a receipt is a narrow strip. A sheet is as tall as what stands on it, so the drawer shows around it, and it settles from a little above when it is taken out |
| Calendar | The pharmacy calendar's picture beside a paper list: today's date, then each handwritten note with its day (past days greyed, today highlighted). The month's print lies over the yellow marker, so the marked number stays as black as the others. One truth of the dentist case swaps the picture for one with the 8th crossed out and the 22nd circled |
| Computer | A laptop screen with a browser window (tab, address bar `https://checkfirst.kr`): two tabs, a field with Paste and Check, chips "from the call and your notes", and a result card (owner or holder, registration note, OFFICIAL NUMBER badge, report count in red or green, the reports, the "no reports doesn't mean safe" tip). A number pasted into the wrong tab switches tabs by itself |
| Phone | Inked frame (copper rim, dark bezel, notch) + status bar (clock, signal, battery) + home screen + three apps, held by a hand (whole behind the phone, the thumb along its right edge and four fingertips round the left one; painted from a posed 3D hand with the phone's own brush and pen, `phone_hand.py`; Jiwoo's has a mustard sleeve, Doyun's a navy one). Screens share list and detail templates; a long title ends in an ellipsis |
| Incoming call | The caller's round portrait with a pulsing ring on the phone's dark gradient, "INCOMING CALL", name or "Unknown", number, a shaking phone and slide to answer (no decline) |
| In call | The portrait, "ON CALL", the name, number and call timer, and three large buttons that stand out on the dark screen: Apps and Speaker (light slate) side by side, the red hang-up under them (dimmed until the caller has made the ask: "Listen first"); a green "Return to call" bar in the apps |
| Transcript | Chat log left of the phone: portraits, bubbles with times, typing indicator, fact chips, two decision buttons, decision timer |
| Call HUD | Top centre while the phone is down: caller, latest line, "Holding the line (Tab to ask or decide)"; without the line, and smaller, from eight seconds after it. While a panel is open under it, it is one low row above the shade, so it never lies over the paper |
| Decision timer | Ring with seconds; amber at 50%, red and pulsing at 25%; pressure overlay at the screen edges |
| HUD | Top left: day, date and clock with a pause button (in a browser's full screen Esc only leaves the full screen; Training has no button), on a web page the full screen button beside it (in Training and the Story as well, and in the corner of the next morning; `FullScreen.Follow`: lit while the page's frame is small, gone while the screen is full), and the deadline under it. Bottom right: the phone button with a notification badge (hidden while the phone is up). Bottom left: the control hints. The interact prompt at the cursor |
| Tutorial card | Day 0: a yellow note on the left: HOW TO PLAY, the step number, the step's question in small letters, one action in large bold ones and a word on why; for twelve seconds a green line with what the last place showed. It sits over the case file's shade and beside the room panels. The arrow to an object out of the view (`WayView`) is a tab in the same yellow |
| DAY card | DAY 0 (with a yellow TUTORIAL tag) or DAY 1…, the date, time and place, the difficulty in stars, a line of intro (the day's, or the case's own), the echoes' lines and a NEW TODAY box (7.5). Black at first; then the day's own room shows through in the dark, with its light and weather. It stays until a click or Space: a card that closed by itself passed the click meant for it on to the desk |
| CASE OPENED | Paper case file with a tab (CASE #01), the caller's portrait, "Says they are", "Wants you to", "Deadline", "Your job" and Start investigating |
| Deadline | Under the clock: deadline time, minutes left and a bar; amber at half, red and pulsing in the last quarter, "Time's up" when it has passed |
| Hold | The transcript footer while the caller holds: one button to ask a question, which opens the ones still left (1–4), and the verdict panel |
| Verdict | Dark strip, YOUR VERDICT, gold / red buttons with an icon, a label and a detail line; a coloured confirmation step (send: amount and recipient's name; hang up) |
| Title screen | Over the room at dusk (slow camera drift): the DON'T CALL ME! sticker logo (cream letters, red halftone shadow, a ringing red telephone), the green Start button (Continue once there is a day to go on with, Choose a day when every open day is done), Choose a day, Case Files, Settings and Quit with sticker icons, and a ringing phone whose slide does what Start does; at the top right a button with the other language's own name and, in a web page, Full screen (lit while the game's frame is small); lo-fi music |
| Choose a day | Paper card on the title screen: the days as wall-calendar pages (date band, DAY n, stars, the notebook's help, this week's result or the lock, truths and trick cards left), the suggested day in green; Back (7.3) |
| Case Files | Paper card on the title screen in three pages: This week (one row per day: portrait, day and date, case title, what it was (SCAM or REAL), what the player did, clues, right or wrong), Cases, Trick cards (7.7); Save playtest log, If it really happens to you, New week and Back |
| If it really happens to you | `HelpCard`, over Case Files and the next morning: the first steps after a real scam in South Korea (call 112, 1332 or the bank at once, flight mode after installing an app, the police report and the claim form, tell someone). Like the Credits it speaks about the real world, so nothing on it may be made up (`docs/content-guide.md`) |
| Pause and Settings | Paper card over the frozen room: Resume, Settings, Main menu; the language (English or 한국어; during a day the switch asks first, then restarts the day in the new language) and sliders for music, sound effects, voices and look sensitivity (saved); Screen: Full screen or Window (`FullScreen`: the page in a browser, the window on a desktop). From the title, Settings also opens the Credits |
| Next morning | The Seoul Daily front page for the outcome beside the case summary: SCAM or REAL as a stamp's outline and RIGHT / WRONG CALL or TOO LATE as a solid block of ink (what it was, and how the player did, must not look alike), the money he asked for and what became of it (kept, lost, paid, not sent), decided at, time taken, clues with ✓ or where they were, the rule learned, the next day, Play again and Main menu. Staged for suspense (`EndScreen`): paper and case card arrive with the headline, the stamps and everything under them hidden and the buttons off; at 2.3 s the screen goes dark except for a spotlight that narrows on the empty spot of the first stamp (a dark sheet with a clear hole, anchored in the stamps' row), where the question the stamp will answer is written ("Who really called?", then "And your call?"), while a snare drumroll quickens and swells for 3.2 s over a low drone and a heartbeat; at 5.5 s the truth stamp comes down in the light with a boom, a rimshot and a cymbal, and the headline appears; the light glides to the second spot under a short roll, and 1.3 s after the truth the verdict stamp lands with a bright phrase for a right call or a sinking one for a wrong call; then the lights come up with the story, the numbers, the clues one by one, the rule and the buttons. The morning's music only starts after the verdict. A click, Space or Enter runs ahead, first to the truth, then to the whole page |
| The week's summary | After the last day, two papers side by side. Left: the week as a table (the caller and the case, SCAM or REAL, what the player did, clues, right or wrong), one row after the other; right calls, money lost to scams, savings; what is kept for another week; the buttons Choose a day, Save as a picture and Main menu. Right: the week's stamp (SCAM-PROOF, CAREFUL, AT RISK; WELL JUDGED in a demo's week without a scam), solid like the verdict's, with one sentence, and the rules learned |
| Save as a picture | `WeekPicture`: the week as an upright picture of 1080 × 1350 to send to a friend: "I read 4 of 5 calls right", who was lying, the stamp and the address of the game. `PictureFile` makes a PNG of any view (`ViewPicture` draws it in a panel of its own); a browser downloads it, elsewhere it goes to the `Pictures` folder beside the save, which opens |
| Toasts | Top right, two at most: another one waits for its turn, unless it answers a click. Beside the phone while it is raised; low on the right while a panel is open, so they never cover its close button; gone when a conversation starts (what they said is in the phone). Informative ones never catch the pointer |

Fonts (all OFL, in `Assets/_Game/UI/Fonts` with their licences): Nanum Gothic for the UI (Bold is the base weight; ExtraBold for clocks, timers and counters, its digits all have one width), Do Hyeon for headings, names and the title menu, Gaegu Bold for handwriting, DM Serif Display and Crimson Text (SemiBold for body text) with Nanum Myeongjo Bold for the newspaper. Nanum Gothic, Do Hyeon, Gaegu and Nanum Myeongjo have Hangul; the Latin-only serifs fall back to Nanum Myeongjo for Korean text.

**Readable text.** The game is often played in a small window, where thin strokes break up and grey ink fades into the paper. So: body text is near-black (`--ink` #1A1620, `--ink-soft`, `--muted` #453C42, no mid-greys on paper) or cream on the dark screens; no Regular weights for running text (Nanum Gothic Bold, Crimson Text SemiBold, Nanum Myeongjo Bold, Gaegu Bold); numbers that must be read exactly (phone numbers, accounts, amounts) are in Nanum Gothic; instructions the player acts on (the case file's "Your job", the rule learned) use the same plain font as the rows around them, handwriting is kept for Jiwoo's own notes; the control hints sit on a dark strip. Room panels open a little right of centre, clear of the day tag, the deadline and (on Day 0) the guide's note; their close button sits beside the top right corner, a small gap from the edge, so it never covers the page.

**Language.** `Loc` (Data) holds the language (PlayerPrefs `DCM.Language`) and translates the UI's own strings: code passes the English text, `Loc.T("…")` or `Loc.F("… {0}", …)`, and gets it back in Korean from the table in `LocKo.cs` (a missing entry falls back to English and warns in the editor). The content is not translated at run time: `ContentBuilder` writes every day twice, the Korean assets in a `ko` folder next to the English ones, and `DayCatalog.Load()` picks `Resources/DayCatalog_ko` when the language is Korean. Pictures with writing on them (the calendar, the receipt) have Korean versions (`*_ko` sprites), and the desk newspaper has Korean prints. The room is written in Korean too then: the papers on the cork board, the wall calendar, the timetable and the posters, the laptop's lock screen and the notebook's label are pictures in English in the scenes, and `RoomPrints` puts the Korean ones (StreamingAssets/Room) in their place as soon as they are fetched. The Story's papers and signs (the letter, the calendar, the shift board, the notices on the bus) are one picture that its scene holds in Korean, and an English player gets the English one the same way. A poster has its small print in the other language, and shop signs and packages mix both, as they do in Seoul. Korean wraps between words (the panel's text settings use the modern Hangul line-breaking rules). Changing the language reloads the title screen, or restarts the current day after a confirmation, with the same case and truth (not another of the day's cases). Chat text avoids emoji: the UI fonts have none.

## 11. Art and audio

**Look.** Warm, cosy and lived-in, so the calls feel intrusive. Comic-book ink outlines and hatching over hard-banded toon shading, a retro print grade, sun through the window and dust in the sunbeam. People are drawn in the same ink and toon look everywhere: the callers' portraits, the photos and Yuna's video from 3D figures rendered in Blender (`portrait_art.py`; pixel art until 2026-12-30), the people who stand in the Story's rooms as 3D figures (17).

**3D and textures.** The bedroom, its props and textures are generated from code in `Tools/ArtGen` (Python for textures, Blender for the model, a Unity editor pipeline for materials, prefab and scene). See `Tools/ArtGen/README.md`. Hand-made Blender models can still replace a generated part: keep the object name, and the pipeline remaps its materials.

**Light and weather** (2026-12-26). Every day of the week has its own (`Daylight` on the Room scene's "Lighting"; the table `Days` holds the sun, the fill, the ambient colours and what is seen beyond the window):

| Day | Light |
|---|---|
| 0, Mon 5 Oct (a holiday) | High white sun |
| 1, Tue 6 Oct | The golden afternoon the scene is built with |
| 2, Wed 7 Oct | Rain all day: a grey blue room, rain beyond the window and drops on it, rain instead of the room's tone, no dust in the air |
| 3, Thu 8 Oct | Washed clean: clear and cold |
| 4, Fri 9 Oct (Hangul Day) | A low red sun, and the desk lamp lit |

The world agrees with it: the printed paper's weather box, Mom's message on Wednesday morning, the rain on the morning after Day 1. The lamp is never lit before Day 3, because the courier brings its new bulbs on Wednesday evening. Training keeps the scene's own light, so every tester sees the same room. The rain is drawn by `DCM_Rain` (slanted strokes, and drops on the pane), without any picture.

**2D.** UI frames, icons, document images, the phone and the hand that holds it, the round call buttons and the slider's track, app tiles, the title logo and the title menu's sticker icons are generated by `Tools/ArtGen/ui_art.py` in the room's style: flat paint with a dry brush's edge between light and shade, a pen line that swells and thins, an offset shadow and paper grain (over the panels too: `UIKit.Grain`). The portraits, the photos and Yuna's video frames are made by `portrait_art.py`. The UI pipeline imports the sprites.

**Audio.** See `Tools/Audio/README.md`.
- Voices: every voiced line is exported from the content in both languages (`Tools/Audio/voice_lines.json`, 376 lines), spoken by an ElevenLabs voice per caller and language (a native Korean voice for the Korean lines; callers not moved yet still use a macOS `say` voice) (eight callers; the table is in `Tools/Audio/README.md`), and shaped like a phone line (band-pass, compression, line hiss). The recordings are in `Tools/Audio/Voices/<voice>/<hash>.wav`; the game gets them as one pack per voice (`Assets/StreamingAssets/Voices/*.voice`), listed in the `VoiceBank`. A scam and its legit twin share the voice.
- Sound effects: recordings since 2026-12-17 (`Assets/_Game/Audio/Sfx`, `Resources/SfxBank`, credits in `Sfx/CREDITS.md`): paper, pen, stamp, drawer, footsteps, chair, keys, mouse, the phone's buzz and handling, a clock tick, UI taps, a hover tick, a D-minor glockenspiel stinger when a clue is found, and the room's tone under every scene in the room; several takes each, played with a little pitch variation. The ringtone, call tones and the morning's drumroll and reveal stay synthesised (`Sfx`). Since 2026-12-18: stingers for a stamp and a ringing call (`Tools/Audio/stingers.py`), measured levels for every sound (`Tools/Audio/sfx_levels.py`), voices levelled to -16 LUFS, and the music stepping back under a caller's voice and the ringtone.
- Music: loops cut from ElevenLabs Music tracks (`Tools/Audio/music_loops.py`, since 2026-12-17; the code-made loops of `music.py` before): lo-fi city pop for the title, a heist-like investigation loop whose low-passed copy is the calm layer and whose full mix fades in as the deadline nears, and a bright morning loop for the next morning, which waits for the verdict to be stamped.
- SFX (synthesised in `Sfx`, replaceable by clips of the same name): ringtone, vibration, slide-to-answer, hang-up tone, message sound, typing, paper rustle, click, heartbeat, timer tick, stamp, and the reveal's five: `suspense` (the long drumroll), `reveal` (the hit), `roll` (the short drumroll), `reveal_good` and `reveal_bad` (the verdict).

**Fast enough for a slow laptop** (2026-12-26). The room is over 600 meshes, and each was drawn four times a frame: twice into the sun's shadow, once for the ink lines, once in colour.
- `MergeStatics` (Rendering, on each set's prefab) joins the parts that stand still when the set wakes up: one mesh per material for the colour, and one for all their shadows and ink lines (`DCM_InkShape`, with each part's ink id in the mesh). The title went from 1,432 draw calls a frame to about 140, and the picture stayed the same (24 views compared, at most 0.03 % of the pixels different). Parts still have their own objects, names and colliders. Whatever can be used (`Interactable`, `StoryProp`) or moves is left out (the cat's flank and ears, the clock's hands, the Story's people); the Story's `DAY_`, `LATE_` and `NIGHT_` things are joined per hour. The art pipelines list the parts as they build a prefab (`MergePipeline.Fill`). After moving furniture by hand, run **Art → List Still Furniture**; a new thing that moves in a Story set goes in `StoryPipeline.Moving`. Unity's own static batching is off in the Player settings of every platform: it would join the same parts while building, and `MergeStatics` cannot read those.
- `SmoothFrames` (Rendering, in players only) draws the 3D picture smaller when frames take longer than 22.5 ms, down to 47 % of the height, only as long as that helps (a browser that saves power shows 30 frames a second whatever is drawn, so the full picture gets a last look before a smaller one stays), and larger again when there is room; a larger picture that does not last makes it wait twice as long before the next try. Never more than 1,440 lines. The UI is always drawn at the screen's full size.
- Contact shadows are worked out at half size; in the toon light's bands it looks the same.

**What loads when** (2026-12-26). The first download holds the code, the scenes and the room. Voices and the desk's front pages are files in `StreamingAssets`, fetched when a day, a session or the Story starts (`Streamed`, which works from disk and over the web and tries again after a failure).
- `VoicePacks` fetches one pack per voice, for the calls ahead, and decodes a line when it plays. The packs hold QOA (qoaformat.org; `Qoa` decodes, `QoaEncoder` encodes in the editor): 3.2 bits a sample and nothing to unpack beforehand, where Unity would send AAC at 100 kbps or more and unpack every line into memory. A line whose pack has not arrived shows the typing dots for up to 5 s, and then goes on as text.

**The words follow the voice** (2026-12-26). When a line plays, `VoicePlayer.Shape` holds how loud every 20 ms of it is (`VoiceShape`). The transcript writes the line out as it is said (`VoiceShape.Follow`): the time spent speaking is shared among the letters, pauses left out, and a pause is pinned to the punctuation mark nearest to where the voice should be. Measured on all 652 clips, the text stands at a punctuation mark when the voice pauses (median 0 letters off; written evenly, as before, 5 in English and 3 in Korean). The transcript's level meter, the lips on a video call and those of the Story's people use the same shape.

## 12. Testing

- **UI tour** (`Tools > Don't Call Me > UI > Capture UI Tour`): enters Play mode, screenshots every room panel and phone app into `Temp/UITour`, makes both lookups on the computer, then plays Day 1's call twice (the Room scene opens on Day 1, and the tour asks for its first case, "the protected account") (questions and hang up; send the money) and checks each step (the lookups show the right names and reports, the call rings, the hold starts, the endings say what was done). Failed checks are logged as `[UITour] FAILED`. It runs in English (it finds buttons by their English labels) and puts the chosen language back afterwards.
- **Offline compile**: both assemblies compile outside the editor with Unity's own compiler settings (the snippet is in `CLAUDE.md`), so a change can be checked while Unity is busy.
- **Play-through** (Day 0, played with a call screen that had answer and decline buttons, since replaced by the original slide to answer): Day 0 played end to end in English and in Korean at 1920 × 1080 and 1280 × 720: the guide's thirteen steps, declining the call and its ringing again, each of the eight checks, both verdicts, the next morning, and Day 1 with Day 0's echoes; then Day 3 into the week summary with four days, Case Files (Play, Play again, New week), and the UI tour (27 screenshots, no failed checks).
- **Play-through** (after the scope cut): Days 1–3 played end to end in English and in Korean, covering both truths of Days 2 and 3, all three outcomes (send the money, hang up, out of time), the week summary, Day 1's call starting by itself when the newspaper is never read, and a saved week from before the cut continuing into Day 3.
- **Play-through** (case pools): each of the four new cases played from the DAY card to the next morning by stepping the paused game, in English or Korean: "the subscription fee" (scam hung up, legit paid), "the extra zero" (legit sent back, scam out of time), "Minjun's broken phone" (scam sent, legit hung up) and "the dentist's deposit" (scam hung up, legit paid) with the week summary. In each, the clue was not found after the computer's two lookups and the other tools, and was found on opening its one place. The evidence screen of every new variant was captured in both languages; the days after every outcome of the new cases were composed and their day card, chats, bank history and desk paper read; the pick was tallied (cases even, truths even, only legit variants on Day 3 after three scams); and the UI tour ran with no failed checks.
- **Reach and walking** (2026-11-17, content version 13, by stepping the paused game on Day 0): the room rebuilt with the cork board by the door (`Board_Calendar` at x 0.08, z -1.89; its click box a trigger); out of reach from the desk (2.8 m), in reach of the desk from mid-room; the guide's step for the calendar with "It is behind you" while facing the desk and "It is across the room" once facing the board; hovering the board from the desk (prompt "Click, Look at the calendar (walk over)", amber key); a click on it walks around the chair (three points from `WalkPath`, feet never leaving the floor) and opens the calendar after about 1 s, facing the board; clicks on the drawer from the board and on the newspaper from the door side walk back and open them; the UI tour (27, 0). Not tested: real mouse input (a queued mouse button never reaches `wasReleasedThisFrame` while the editor is in the background, so the click path was driven through `Interactor.Use`), the drag ease and WASD by hand.
- **Level review** (2026-11-18, content version 15): `ContentCheck` (228 marks, 0 problems, with the new rule that every claim that can be false has a counted mark under it); in Edit mode, the pick for a fresh player (protected, rent, parcel, yuna every time), the legit rule (three scams: Day 3 only legit, Day 4 either), Day 4 composed after the extra zero, the rent's legit truth and the dentist's scam (the hospital note, the moved appointment and its picture, the pickup on Saturday, the Wednesday chat), Day 3 after Day 0 and the protected account (their chats still there); by stepping the paused game, the dentist's scam on a Write day (the Circle button under her answer circles it without pinning, a click on the line pins it, the calendar note files under all three claims), the extra zero's scam (the "nothing received yet today" row circled, the clue found; "Check:" lines on both claims) and Minjun's legit truth (his Saturday answer circled by clicking the line, Mom's message filed under both claims); the UI tour (27, 0). Not tried: these cases in Korean in Play mode, the new brother lines by ear.
- **Day 4** (2026-11-16, content version 12, by stepping the paused game): the scam truth in English from the title's Continue (with Days 0 to 3 recorded) to the week's summary: the DAY card (four stars, NEW TODAY, the parcel's echo), INCOMING VIDEO CALL, the face talking, pinning both claims, circling the face, asking for a wave (the phone comes up on the call, the pasted face over the hand), circling the wave's still and the ramen photo in Yuna's chat (3 of 3 clues), the morning (the red pen, the new trick card "The borrowed face"), five days in the week's summary; the legit truth in Korean up to the clean wave, both circles under Other notes; `ContentCheck` (218 marks, 0 problems); the day select with five days in both languages; the UI tour (27, 0).
- **Day select** (2026-11-16, by stepping the paused game): a new week with only Day 0 finished before (Start reads Continue and plays Day 1, Day 0 filled back in from its last record, echoes and all); Day 1 played to the morning (DAY 2 OPENED, the progress saved); a finished week (Start reads Choose a day, the summary's Choose a day opens the title's day select); New week on an old save (the days stay open, the day select opens); an old save's first finished day counted once; DEMO typed on an empty save (every day open, Day 3 started without earlier days) and typed again; English and Korean; the UI tour (27 screenshots, no failed checks).
- **Training** (2026-12-15, section 16, in a WebGL build driven in headless Chrome, the editor being closed): from the title's Training row, the English session of three calls: two red flags flagged on time (+135, +123), one missed, one flagged late, the ask running out (too slow, −100), the real bank call answered (+200), a red flag in the card call then C, the call-back card, the bank's official number dialled and answered, each debrief and the results (758: safe 2 of 3, too slow 1, red flags 4 of 5 at 1.7 s, weakest family impersonation); in Korean, the first call with a flag and going along to the debrief (scammed, −164; three missed flags with their rule). A closing line could be flagged in the first run; flags now end when the ask is answered or the call is hung up. Then, with all eight calls: a full English session (refused, refused, answered, the app installed, hung up, the real video call called back on Yuna's dead phone, the real supplier "check first", the prosecutor refused; 1482) and its CSV downloaded through Save results; Play again into a second session (the loan's call back to the bank intercepted by the app, with the red note; the scam video call's glitching face and wave); a full Korean session to the results (1134). Not tried yet: the session in the editor, Main menu on the results card, calling the scammers' number back, by ear.
- **Playtests with the target audience** (young adults living alone, at least five people), measuring: right verdicts on Day 1 vs Day 3; whether they look up the account and the number without being told on Days 2 and 3; whether they can name the rules after one run; where they get stuck on controls or UI.
- Later: a content validator (every clue's target exists in that day's content, every option leads somewhere, both truths of a twin share the ask) and EditMode tests for `DaySetup` and `ClueTracker`.

## 13. Build phases

| Phase | Work | State |
| --- | --- | --- |
| 1. Room and movement | Generated bedroom, first-person controller, colliders | Done |
| 2. UI templates | UI Toolkit theme and assets, interactor, room panels, phone, incoming call, transcript, decision timer, call HUD | Done |
| 3. Conversations | Day flow (seated start, CASE OPENED, the hold with questions, beats and the deadline), voiced lines, title / pause / settings / next-morning scenes | Done |
| 4. Day loop | `GameRun` (save), `DaySetup` (truth, history, echoes), clue tracking, reveal, the week summary; Days 2 and 3 with scam and legit twins | Done |
| 5. Korean | Language option, Korean content, voices, prints and line breaking | Done |
| 6. Scope cut | Three apps, four room objects, the computer's two lookups, the calendar, 2 / 3 / 4 clues, the guide, highlights, the hand | Done (2026-10-01) |
| 7. Day 0 and the title | The guided practice day that uses every tool, Case Files, the title's Start button and menu rows, readable text. A pixel-art phone and title, then a navy call screen with answer and decline buttons, were tried and dropped the same day: the phone is the original one (portrait, slide to answer), later given a plain dark gradient background and larger call buttons | Done (2026-10-01) |
| 8. Case pools | A day brings one of several cases (least played first); four one-clue cases whose clue is in the newspaper, the bank app, the family chat or the calendar; echoes per case | Done (2026-10-01) |
| 9. Browser build | A WebGL build for itch.io: its own page, the PC quality level, no Quit row, no cursor lock, music decoded on load (13.1) | Done (2026-10-01) |
| 10. Polish and playtest | Target-audience playtests, timing and difficulty tuning, ambience | Next |
| 11. Training mode | Calls back to back with red flags, the timed ask, hang up and call back, debriefs on the official rules, results and the trainer's CSV (section 16) | All eight calls (2026-12-15); ElevenLabs voices and tuning next |

### 13.1 How to build and try it

- **Content**: `Tools > Don't Call Me > Content > Build Days` writes `Assets/_Game/Data/Day0..Day3` with their Korean copies in each day's `ko` folder, `Resources/DayCatalog` and `Resources/DayCatalog_ko`; `Print Desk Newspapers` prints the desk paper for each front page in both languages (Python, see `Tools/ArtGen/README.md`). When `ContentBuilder.Version` is newer than the one recorded in `Day1.asset` (`builtWith`), the editor rebuilds the content, the prints and the voices by itself after the next compile.
- **Audio**: `Tools > Don't Call Me > Audio > Run Voice Pipeline` (export lines, TTS, import) and `Generate Music`.
- **Scenes**: `Tools > Don't Call Me > Scenes > Build Home and End Scenes` (also sets the build order Home, Room, End); the Room scene's UI, directors and interactables come from `UI > 4. Set Up Game UI in Room Scene`.
- **Play**: open Home and press Play (Start begins at the guided Day 0, Continue goes on with the suggested day, Choose a day plays any open day), or open Room to start straight at the day set on `Flow/DayDirector` (Day 1; set `forceVariant` to a variant id such as `scam`, `paper_legit` or `sale_scam` to test a case and truth; from code, `GameRun.ForceNextVariant(id)` before `SceneFlow.PlayDay(n)`). To test a later day with echoes, write earlier `DayRecord`s into PlayerPrefs `DCM.Run`. To play in Korean, pick 한국어 in Settings or set PlayerPrefs `DCM.Language` to 1 (0 is English).
- **Browser build**: `Tools > Don't Call Me > Build > WebGL for itch.io` (`WebBuild.Build()`) builds Home, Room and End for WebGL into `Builds/WebGL` and zips them as `Builds/DontCallMe-WebGL.zip`, with `index.html` at the zip's root: upload it to itch.io as an HTML game, set the viewport to 1280 × 720 and turn on the fullscreen button. The page (`Assets/WebGLTemplates/DontCallMe`) lets the canvas fill the frame it is given. The build is gzipped with Unity's decompression fallback, so it needs no server settings. From a shell, on a copy of the project while the editor is open: `Unity -batchmode -quit -projectPath <copy> -buildTarget WebGL -executeMethod DontCallMe.Editor.Build.WebBuild.Build`. In a browser the game starts on the PC quality level (the ink lines and the print grade live in that renderer), has no Quit row, leaves the cursor free while the view is dragged (a browser asks before it locks the pointer and frees it on Esc), decodes the music loops when they load (a streamed clip cannot loop without a gap there) and keeps the save in the browser's storage. In browser fullscreen the first Esc leaves fullscreen.
- **Check**: the UI tour (12). `DontCallMe.Editor.Tools.GameCapture.Capture(path)` renders a 1920 × 1080 screenshot of the paused game even when the Game view is hidden.

## 14. Risks

| Risk | Mitigation |
| --- | --- |
| Players can't find the investigation tools, or don't know what they are for | Day 0 uses every tool once on a real case and says what each one showed; usable objects glow; the computer offers the call's number and account as one-click chips |
| The lookup gives the answer away every day | Only "the protected account" has fraud reports. In the rent and parcel cases the lookup returns a clean result and a name, which only means something next to the lease, the slip or the chats. In the four one-clue cases the lookup is the same in both truths, and the answer is in the newspaper, the bank app, the family chat or the calendar |
| Checking everything is always right, so there's no tension | The caller's deadline, his pressure lines, and questions that cost time |
| Players refuse every call | A run always has one legit caller, and refusing a legit call has a visible cost in the next paper and the next day's echoes |
| Few cases after the tutorial | Days 1 to 3 draw from seven cases (thirteen truths), least played first, so a second and a third week play differently. A new case is one more file in `ContentBuilder` and one entry in its day's variants (6.2) |

## 15. Cut from the prototype

Removed on 2026-10-01 to keep one clear loop (call → look up → compare → verdict). Each can come back once the core is tested with players:

- **Phone**: the Phone app (recents, keypad, calling out and call-backs, the Verify verdict), Messages (SMS), the CheckFirst app (now the computer), Browser, Parcels, Mail, and transfers from the bank app.
- **Room**: the wallet, the cork board's notes and the notebook as panels (they remain as props).
- **Conversations**: chat scenarios (a scam that arrives as a chat), the sample chat and the demo call.
- **Run**: the 5-day run drawn from a pool (Easy, Medium, Medium, Hard, Hard, seeded, with constraints), ambient filler evidence per day, the debug menu.
- **Scenario ideas** not built: gas inspection and its "boiler emergency" twin, "Mom's broken phone" (the brother on a friend's phone is now Day 2's "Minjun's broken phone"), the courier at the door, the held card payment, "Investigator Kang" and Detective Oh, the money-mule job and the real internship. Their evidence was designed around the tools above (this file's history before 2026-10-01 has the full lists) and would need rewriting for the four tools the prototype keeps.

Also later: a mobile build.

## 16. Training mode

The mode the team compares in January with the Story (design and test plan: the "Don't Call Me! prototypes" page). It answers one question: is a fast drill of realistic scam calls fun enough that a company would pick it over its usual training video? It is aimed at employees and students aged 20 to 35 who have to finish a training, and at the HR or training staff who buy one.

**Flow.** The title's Training row (`SceneFlow.StartTraining`) opens the Room scene with `SceneFlow.Training` set; `DayDirector.Start` gives the room to `TrainingDirector` instead of starting a day. The player sits at the desk; walking and room objects are off. A start card names the session and its four keys. Each call then rings for a moment and opens by itself (Training starts in the middle of things). The caller's lines play with their voices; the player flags a red flag while it is said (Space, or a click on the line). Then the caller asks for something: the call's decision, answered with 1 (go along) or 2 (refuse, or on some calls "check first") before the timer runs out (6 s in the first four calls, 5 s after). At any moment H (or the phone's red button) hangs up and C hangs up and opens a card of numbers to call back: the number that called, and official ones (the bank on the back of the card, a contact saved earlier, the FSS's 1332). The chosen number rings out and whoever answers says a few lines (`CallDirector.StartOutgoing`): an official number gives the truth, the caller's number reaches the scammers again. A debrief card follows every call; the results card ends the session.

**Points.** A red flag flagged while it is said, or within 1.5 s after: +100, and up to +50 more the sooner it came; flagged later: +50; an ordinary line flagged: −50. Flags end when the ask is answered or the call is hung up (closing lines cannot be flagged). The call: safe +200 (a scam refused or hung up on, a real call dealt with), scammed −300, a real call hung up on −100 (a false alarm), the ask left to run out −100, checked +200 on a scam and +100 on a real call (an official number called back, or the ask's "check first" option: safe but slower), 0 for a call back that reached the scammers' own number, reached nobody (a stolen phone), or was intercepted.

**The app.** Going along with the card call installs the caller's app. From then on, a call back to an official number is answered by the scammers in its place ("the call you just had was genuine"), the outcome is intercepted, and the debrief says why in red: once a caller has had you install an app, call back from someone else's phone (the FSS's own advice).

**Debrief.** The truth stamped (SCAM, REAL), what the player did with the points of that alone, the points of the whole call beside it, each red flag heard (caught with its time, or missed; with why it is one and its rule), the ordinary lines flagged, the rules the call is about (in the game's language, under "The Financial Supervisory Service's rules"; a rule whose lines the player never heard says that the call ended before it came to this), and what to do instead (on the video call beside the frame it speaks of, the hand in front of the face). It waits 15 s (10 s in the second half of the session), up to 10 s longer when it has more to read (35 letters a second in English, 14 in Korean), or until Space; the card stands clear of the phone and shows the whole list. **Results:** how many calls ended safely, large, and the points; the eight calls in order with what became of each (Safe, Checked, Scammed, False alarm, Too slow…); red flags caught out of those heard, their average time and the ordinary lines flagged; call backs that reached the scammers or nobody; the weakest kind of call with the rule its worst call broke (a call gone wrong always weighs more than missed flags; without one it says "Most red flags missed"); and, before the next real call, rule 10: the bank's Safe Block Service, which blocks new loans and accounts in one's name. **Save results** (it says "Saved" for a moment, as every button does that writes a file) hands over the trainer's CSV (one row per call: truth, outcome, points, red flags caught, heard and wrongly flagged, their average seconds, seconds to answer the ask, the number called back and who answered), which is also written beside the playtest log when the session ends outside a browser.

**The rules.** `TrainingRules` holds the ten rules for avoiding voice phishing that the Financial Services Commission and the Financial Supervisory Service published on 10 February 2026 ("보이스피싱 피해예방 10계명"): an identity-theft or investigation call, hang up first (1); a motel, always a scam (2); family can be faked with AI, hang up and check (3); a loan repaid into someone else's account (4); a deposit for a loan (5); installing or deleting an app (6); unclear links (7); returned court mail (8); a card you never applied for (9); the Safe Block Service (10). Every call names the rules it is about.

**Data.** A Training call is a `ConversationData`: its first node's caller lines (a red flag has `redFlag`, why it is one, and `rule`; a line can be said by another `voice` when the call is passed on, the 2025 pattern of fake officials handing the victim along), its decision (the ask), four endings (`went_along`, `refused`, `hung_up` silent, `too_slow`), and `training` (`TrainingInfo`: the kind, the debrief title, what to do instead, the rules, the `CallbackOption`s with who answers and their lines). `TrainingSet` lists the session's calls in Resources (`TrainingSet`, `TrainingSet_ko`); a slot with a twin plays one of its two calls at random. `TrainingBuilder` writes all of it in both languages (see `docs/content-guide.md`).

**The calls**, in this order: (1) the brother on a new number (scam, rule 3, from Minjun's case); (2) a parcel held at the depot, from 1588-5502, one digit off Hangang Express's 1588-5520, with a link and a card number for a ₩3,000 fee (scam, 7, from the parcel case); (3) the bank's fraud desk about a blocked payment, asking for nothing (real); (4) a card you never applied for whose courier passes the call to a fake FSS investigator who wants an app installed (scam, 9, 1, 6; installs the app); (5) a 4.9% loan with a deposit and repayment to an agent's account (scam, 5, 4); (6) Yuna's video call from Japan, either truth: her face pasted on by software from a stranger's phone (the wave shows it; she says not to use KakaoTalk; a stranger's account), or really her on her cousin Somin's phone (her own phone, stolen, does not answer a call back) (3, from Yuna's case and its face frames); (7) the cafe's bean supplier with a new account, either truth: the scam keeps Jiwoo off the office line and wants it by three, the real call points to the signed letter and the number on the invoices (the call a trainer could write as a sheet); (8) the prosecutor: returned court mail, a case against the player, a motel alone tonight, a fake bank beeping in on a second line to vouch for him, and a safe account (scam, 1, 2, 8). Each slot with two truths plays one at random, so a second run differs.

**Voices.** The callers' voice ids are roles with a `say` voice each (`SAY` in `Tools/Audio/tts.py`) until they get ElevenLabs voices; the brother reuses Minjun's.

**For tests.** `TrainingDirector.State` reports each step ("ask:3:Training_BankFraudDesk", "debrief:3:…:Safe", "results:1482"); a browser build also sets `window.dcmTraining`, so a script driving the page can wait for a step instead of guessing times.

**Later.** Loading calls from a sheet a trainer fills in, team summaries for trainers, ElevenLabs voices for every caller, tuning the timers and the points with players.

## 17. The Story: "Payday"

The title's **Story: Payday** row (`SceneFlow.StartStory`) opens the scene `Story.unity`. It is chapter 1 of a story game for Steam (chapter 2: 17.1, chapter 3: 17.2, chapter 4: 17.3, chapter 5: 17.4, chapter 6, the last: 17.5), about 15 minutes in English and Korean, with the game's call-and-check gameplay on a phone (Chats, Contacts, Nuri Bank, CheckFirst): two calls (the second against a clock and decided by a favor earlier in the day), a recovery stage, a chaos meter that measures how alone the hero is, and a rewind at the end. It happens in four sets in 3D, in the game's toon and ink look, seen through Doyun's eyes.

**The stage.** One scene holds the sets on the same spot and shows one at a time: the family's kitchen (06:40, and 23:40 at night seen from the bedroom's sliding door), the juice plant (09:10, and 16:50 with a low sun), its break room (12:30) and the bus (19:00, the city passing outside). `StoryStage` switches them with that hour's light, sky and objects, and runs what moves (the bottles on the line, the city, the TV, Dad's watch, the bus's sway). `StoryCamera` cuts, turns, moves and shakes; the player can drag to look around within a limit, and the view turns back to whoever speaks. A person is framed with the face in the upper third (`StoryCamera.See`: it looks a little below the face, by a fifth of the distance), so that the hands and what they hold stay above the box with the words. The people are 3D figures in the same ink look (`StoryActor`): they breathe, shift their weight and blink, their mouths move while their line plays, and their heads follow the player's eyes and glance aside now and then. Nobody is simply there from one moment to the next: they walk in from a door or from their work, with their steps heard (`StoryDirector.Enter`, `StoryActor.Footfall`), or have been in the picture from the start and turn round, and they leave when the view has turned away; one who does not know of the player looks at something else (`StoryActor.Appear`'s `watching`: Mom and the table at night). They are made by code (`Tools/ArtGen/README.md`, People), and `DCM_Toon` has values for them: `_PartIds` draws an ink line round every numbered piece of one mesh, `_ShadowLift` reads the shadow a little in front of the face, `_LightLimit` keeps a lamp from burning the skin out, `_ShadeFloor` lets half of the light through where a face lies in shadow (a hard shadow across a face reads as a stain), and a little light of their own keeps faces readable at night. The portraits on the phone and in the speech box are drawn from 3D figures of the same kind (`Tools/ArtGen/portrait_art.py`). Things to pick up are outlined until they are clicked (`StoryProp`).

**The morning** (restaged 2026-12-31; Siwoo used to appear beside the front door, and Mom at the table). When the black card lifts, Mom is at the stove with her back to the room, stirring (`MomAtTheStove`, `StoryActor.Busy`), with the pot and the dishes heard. Feet behind the brothers' sliding door; Doyun turns to it, it runs open (`StoryStage.OpenSlide`), Siwoo stands there with his school bag and comes out (`SiwooComesOut`). Then back to the stove: Mom puts down what she has in her hands and turns round (`MomTurnsRound`). Chapter 2's morning goes the same way, and after the rewind she stands there again. At the plant the manager comes from the vending machine and Taemin from the crates.

**A beat.** `StoryDirector` plays the chapter as one script (`Chapter`): a black card with the hour and the place, lines in a paper box at the lower edge (Space or a click goes on; Doyun's thoughts are in handwriting, with "Doyun (thinking)" over them), choices (keys 1 to 4 or a click), chat messages and bank notes on the real phone, and calls. Along the top: the day's path, the money Doyun can use and the chaos meter. Every change of either shows how much, and the first time chaos moves a note says what it is.

**The calls** are ordinary `ConversationData`, built at run time by `StoryContent` and played by `CallDirector`: the call rings on the phone (slide, Space or Enter), the caller's lines play with their voices, then the caller waits while the player looks things up in Chats, Contacts, Nuri Bank and CheckFirst, which is an app here (`CheckApp`). There is no verdict panel: the replies are buttons under the transcript (`ConversationData.holdPrompt`, `ConvQuestion.tone`), and the phone's red button hangs up at any time. The 16:50 call has a deadline: the clock runs from 16:50 to 17:00 in 150 s while the caller waits.

**Recovery** (19:00): a sheet with the clock first, large, then what to do (call from Contacts, or press 1 to 6: `PhoneController.AllowCalls`), a bar that runs red with the money already gone, what is lost and what is at risk in won, and one sentence on why; each call that has been made is listed with what came of it ("Nuri Bank: payment stop requested."). A number that is busy or switched off is answered by the network's recording: it is heard, but it stands among the call's own notices, not in a bubble beside the face of the person who did not pick up (`CallerInfo.recorded`). What a call does counts when its last line has been said. Money already sent drains ₩300,000 every 20 s until the bank, 112 or 1332 stops it (150 s); Mom's savings are lost if nobody stops her within 120 s. The clock starts after 6 s, or with the first call: time to read what this is about.

**The end.** Night, in pictures: Mom at the lit table, seen from the brothers' dark room; Doyun's phone on the quilt beside the lenders' letter, the only light there, for Arin's message and Ms. Seo's (its screen shows the chat itself, `NightPhone`, and it is gone from the quilt while he holds the phone up); the window and the empty alley, where it has started to snow, while he wonders who told her ("Heard? From whom?"); the phone again for the unknown sender; a chair goes over, a thud, and the view goes to the door. **The fall** (restaged 2026-12-30; Arin used to stand in the kitchen from one moment to the next): Doyun runs in (`StoryCamera.Run`, his steps, his heart), calls Mom and drops to his knees beside her; she does not answer. When he told Arin the truth or the chaos is under 50, somebody runs up the stairs, the door's code beeps, the front door flies open on the landing and the snow (`StoryStage.OpenDoor`), Arin comes round it and stops in the doorway out of breath (`arin_door`), the entry's light clicks on ("Doyun!"), and she runs to Mom and kneels (`arin`, both in one picture, `StoryStage.BedsideView`). Otherwise he looks at the door, it stays shut, and he dials 119 himself. The ambulance's siren comes nearer and its red light goes round the kitchen (`StoryStage.Ambulance`) until the watch's second hand stops: then everything is silent and still (`Sfx.Hush`, `StoryStage.Frozen`). The rewind to 06:40, and the end card with what happened and why (what gave each caller away, what the chaos did). It asks nothing: the two questions of the January test are on the test kit's paper form. Save results writes `story-<start time>.json`, one per run (a download in a browser), which `Tools/Playtest/january.py` reads. The loan call's truth goes real, scam, scam, real, one turn per finished chapter, from a random place (PlayerPrefs `DCM.StoryLoan`; plain alternation would tie it to the test's Training-first and Story-first order; a language change restarts the chapter with the same truth; `?loan=real` or `?loan=scam` in a browser build's address, or `StoryDirector.ForceLoanReal`, decides it).

**Sound.** Each place has its own quiet bed (the kitchen's room tone, the plant's line, the same line through the break room's wall, the bus), which goes silent when the watch stops. The morning has two recordings (the sliding door, the kitchen at work; `Tools/Audio/home_sounds.py`). The night has recordings of its own (the chair, feet on the stairs, the door's code, the door, knees on the floor, the wind from the landing, the siren; `Tools/Audio/night_sounds.py`), and a second bed that comes nearer (`Sfx.Distant`). The 124 voice clips are made in `Prototypes/Story` and packed per voice like the week's, with their own bank (`StoryVoiceBank`), loaded only by this scene: 88 for the calls, through the phone line, and since 2026-12-28 the 36 lines people say face to face (`StoryDirector.Say`), with a little of the kitchen or the plant around them and the news out of a small speaker (`in_room` in `voices.py`). The words and the speaker's lips follow the voice. Doyun's thoughts and the answers the player picks are only read: they are written quickly, with a breath at their commas and full stops (`StoryBox.ReadingPace`).

**Not in it:** walking, the notebook, clues and the day save. Finishing the chapter changes nothing in the week.

### 17.1 Chapter 2: "Stay on the line" (built 2026-12-30)

The start card (`StoryStartCard`) offers every chapter; the end card of a chapter goes on to the next. It is the same Friday, and Doyun remembers it: about 20 minutes, English and Korean, 202 more voice clips. The design, with the script side by side in both languages, is the "Chapter 2 design" artifact (claude.ai/artifact/VZ1ztaicxRJ6XwM5m6Btnr). The case is the fake prosecutor who keeps people in a motel on the phone ("digital arrest", self-imposed confinement), with the malicious app and the courier that begin it.

**What it takes from chapter 1.** A finished chapter leaves the names of what was true at its end (`StoryPast`, PlayerPrefs `DCM.Story1`): whether money was lent to Taemin (then Doyun knows whose money it is), whether the loan call was the bank, whether Arin came (chaos begins at 20, otherwise at 35). Without a finished chapter 1 it plays as most people's went (`StoryPast.Usual`). Answers that Doyun can only give because he has lived this day have a small watch beside them (`Answer.remembers`).

**The day.** Home at 06:40 (Dad's watch goes on his arm and stays there), the bus at 07:50 with a call that never came the first time (a courier with a card nobody applied for, who puts him through to a "fraud desk" and an app, Nuri Card Care), the plant, the break room at 12:30 where he is a step ahead of the loan call, and at 12:41 Prosecutor Cha. With the app on the phone the call shows "Prosecutors' Office" and every number he checks from it is answered by the ring; the phone on the break room's wall is not. His answer to Cha splits the day:

- **Side A, he goes** (`StoryDirector.Chapter2.Motel.cs`): room 304 of the Roma Motel, an hour at a time from 15:40 to 20:08. Every hour he reports; every hour he can look about (`LookAround`): the window with its trains, the room's own phone, the wall to 305, the door, which is never locked. What he gives away counts later (accounts, a loan, his card to a boy at the door, seen through the peephole). He can leave at every hour, from the police poster by the lift on. Then 305 (Hayoung, three days in; she opens to three things only somebody who sat there can say), and the front desk's phone, where the order of the calls decides what the card still loses.
- **Side B, he hangs up** (`StoryDirector.Chapter2.Night.cs`): Cha rings his mother instead. The search from the night bus (`NightBus`, `SearchSheet`): every call costs ten minutes and every way more, the room is found by the Roma's front desk, by Arin (twenty minutes after she knows), by the real police (an hour), or in the end by Siwoo; with the app, 112 sends him to Bucheon. The night waits for him at 23:30: he is at the door by then whatever he did, with two things left to say. Arin, once told, is on the motel's stairs. Then the door of 304 from outside (`Door304`): six things to say, fifteen minutes each; orders and warnings do nothing, what only her son knows opens it.

Both end at 23:47 (`Midnight`), in the heart ward, in room 304 or at home, with the watch on his arm going all the way round for the first time, who knew about the hospital (the list on the back of the red letter, `StoryList`), Siwoo's call, and a rewind that stops at 12:30: chapter 3 begins there, and what was done before lunch stays done.

**The rooms** are two more sets (`story_sets.py`: `motel`, `hospital`), with doors that open, catch on their chain or show light underneath, curtains, trains, a clock in each, the ward's monitor (`StoryStage.Motel.cs`), and five more figures (`story_cast.py`: Hayoung, the boy, the innkeeper behind her counter, Mom and Arin sitting) plus Doyun's own arm with the watch. A door is on its chain at 15 degrees, and the chain is modelled for that angle.

**Results:** `story2-<start time>.json` with `prototype: story-ch2`; `Tools/Playtest/january.py` counts chapter 1 only and says so when it is given the other. For tests: `StoryPast.Force`, `StoryDirector.ChapterNow`, named choices in `State` ("choose:3:4:taemin"), and `Visit("window")` in a room or `Visit("call:haneul")` in the search. The play robot has a plan for each of eight ways through it (`story2`, `PlayRobot.Story2.cs`).

Four names knew about the hospital, and none of them is ever cleared or accused in this chapter.

### 17.2 Chapter 3: "Hyung, it's me" (built 2026-12-31)

The watch goes back only as far as 12:30, and this time nobody lies to Doyun about who they are: they speak as him. About 20 minutes, English and Korean. The case is the cloned voice, both ways round: the ransom call in a brother's voice (with a face on a video call), and the call that takes a schoolboy out of class to empty a station locker. What it teaches: a voice proves nothing, a question whose answer was never written down does; hang up and ring the person, or somebody beside them.

**What it takes from chapter 2.** `StoryPast.Of(2)`, or `UsualSecond` for somebody who starts here. What happened before half past twelve is kept (`BeforeNoon`: the app, the warnings, what he asked Taemin and the bank); the rest only sets where chaos begins (20 to 40) and what he remembers.

**Beats** (`StoryDirector.Chapter3.cs`, `.Chapter3.Way.cs`, `.Chapter3.Station.cs`; the calls in `StoryContent.Chapter3.cs`):

- **12:30, eleven minutes.** The prosecutor calls at 12:41. First the call to Mom, and the question the family will ask each other: Dad's tangerines, Siwoo's school, or the debt. Its answer gets out (`leaked`) when it is something others know, when Mom may tell somebody, or when the call went over a phone with Nuri Card Care on it. Then six minutes for things that take 1 to 4 (`SixMinutes`, over `LookAround`): warn the school, talk to Taemin, delete the app, read his list. They do not all fit.
- **14:00, Siwoo's name on the phone.** The same recorded sentence each time, a man who wants all he has, the family's question, then a video call: his profile picture made to talk, whose hand goes behind the face. He can pay (then the recovery sheet, at the plant; with the app the bank and the police are the ring, and only the wall phone is not), see through it, or hang up. The school, when he rings it: "But you called us. At five past one."
- **14:50, the way.** Ms. Seo offers to drive him; or the bus, where he can call Arin and 112. A call that is hung up before anybody has spoken has told nobody anything (`heard`), and Arin, when she was only asked for money at 14:10 (`arinKnowsMoney`), does not know about the station.
- **15:20, the real Siwoo**, who has been told not to believe this voice. Somebody who hangs up on him is written to and rings back. Three things to say (four when the school was warned), each a per cent of his battery (`DeadlineView.SetText`; he hangs up himself when some is left). Claims and orders move nothing, the family's question only if it has not got out, what only the two of them know does.
- **15:45 or 16:05, the station.** If Siwoo believed him he stands at locker 17 with nothing done yet: the phone in the locker speaks with Doyun's voice, and an old lady comes with an envelope (Lee Oksoon, whose name has been on papers since chapter 1). If not, he has already taken it out. With Arin told, she is there too. Then what to do about the locker.
- **22:50, home, and 23:55, a knock.** 23:47 passes and nothing happens. Then a real detective: the locker was rented in Siwoo's name, and a call in Doyun's voice has given it to the police. The watch goes back to 16:30, where chapter 4 will start.

**The sets** are two more: the car (`blender/story_car.py`) and the station (`blender/story_station.py`), with the front door's landing used for the visitor, and the break room's table laid for the lunch (`StoryStage.Station.cs`: the city past the car's windows, the wheel, locker 17's door, the people who wait, the hall's clock). New figures: Siwoo in his school coat, the old lady, the detective, Ms. Seo at the wheel, six people in the hall. An envelope is a mesh of its own, so it can change hands.

**Shared code it changed:** a call's own small picture is the player's portrait (`Transcript.PlayerPortrait`), apps can be taken off the phone (`PhoneController.Remove`), the recovery sheet can stand at another hour and place, a figure seen from behind bends its neck less (`StoryActor.LowestLook`), and the camera goes back to a room's place no faster than somebody runs.

**Results:** `story3-<start time>.json`, `prototype: story-ch3`. `january.py` counts chapter 1 only. For tests: `StoryPast.ForceSecond`, `StoryDirector.ChapterNow = 3`, `Visit("lockers")`; the play robot has six ways through it (`story3`, `PlayRobot.Story3.cs`), the random tester `monkey:story3`.

**Voices:** its 198 lines are voiced since 2027-01-01 (196 clips, two are said twice): 48 in the calls and 150 said in the rooms, 17 of them given to the voice in other letters than the screen shows (figures and times written out, "네" as people say it) (`ALOUD` in `voices.py`). The false brother on the phone has Doyun's own voice, and the caller who sounds like Siwoo has Siwoo's: the player cannot tell them apart by ear, only by what they know.

### 17.3 Chapter 4: "The other side" (built 2027-01-01)

The ring wants Doyun himself, for one evening, on the telephone. In chapter 3 his brother had to believe him; here somebody must not. About 20 minutes, English and Korean. The case is the call floor: "one evening's work, you only have to talk", the day's wages that make a caller out of somebody who owes, and what such a place looks like from the inside. What it teaches: who talks on the phone is often held by a debt too, being paid for it is part of the crime, and the ring's own cards say what undoes them (the neighbour, a poster, a question, a name one can check).

**What it takes from chapter 3.** `StoryPast.Of(3)`, or `UsualThird`. What happened after half past four has not happened (`AfterHalfPastFour`); the family's question, whether its answer got out, the app, the money that was sent and who was told are kept. Whether he has ever stood at the door of 305 comes from chapter 2. Chaos begins at 35, 5 or 10 more or less for those things.

**Beats** (`StoryDirector.Chapter4.cs`, `.Chapter4.Floor.cs`, `.Chapter4.Night.cs`; the cards and the one call in `StoryContent.Chapter4.cs`):

- **16:30, the station, twenty-two minutes.** The camera over the lockers, the police window, the locker, Arin: an alibi and who goes home with Siwoo (`Errands`: things that take so many minutes, over `LookAround`). At 16:52 the man who had Siwoo rings. Whatever Doyun says, the boy with the helmet stands there for him.
- **17:10, the bus.** What he says to the boy decides whether anybody fetches a bag at seven. One message before they take his phone: to Arin, to 112, to Siwoo, or to nobody.
- **17:40, the lane,** behind the bus stop he uses every morning: the plates beside the door, and the restaurant Arin has booked for tomorrow, right across the road. Then the fourth floor and Team Leader Jang, who is kind, and wears the key to the phones round his neck.
- **18:00 and 18:40, booth six.** Each call has a card (`CallCard`, `StoryCallCard`): who it is, what to say, and in red what must never be said. Reading it out costs somebody their evening. Warning them openly gets him cut off, and booth five goes on. What helps is doing the work badly in a way Jang cannot quite name; it costs his patience (six dots, `Tire`), and when that is gone he is cut off as well. Room 305 wants one wrong word, Mr. Baek twenty minutes (`Span`).
- **19:10, twelve minutes' break:** eight things in the office to look at, one to three minutes each (the whiteboard, his own folder, the voice desk, the curtain that is the Prosecutors' Office, a tear in the newspaper on the window, booth five, the phones, the back door). Some of them give him things to say later, and booth five an ally.
- **20:30, Arin,** with Jang standing over the booth. Three or four answers; each slip that only she can hear adds to what she understands (`understands`), and what was settled at half past four decides where she sits and who listens with her. If she came to the station in chapter 3, or his message from the bus got through, she starts with one: she knows somebody has his voice. From two on she plays along, at one she hangs up and sends nothing, at none she sends her five million.
- **21:05, "Pack up, please".** One thing fits under his coat, two if booth five makes a noise. The day's wages arrive on his account. In the lane one more minute: 112 (the ring's own, if the app is still on the phone), Arin, or the number plate.
- **23:30, the empty floor.** Detective Ryu, a lease with Doyun's signature, and a recording of what he said at 18:40 or 20:30 (`recorded`). What he carries, whom he kept talking and what Arin did count here. Who knew at 16:52 that he had found Siwoo goes on the list. At 23:55 they come for him; the watch goes back to 21:20, where chapter 5 will start.

**The sets** are two more: the call floor (`blender/story_floor.py`), at work and cleared out (`StoryPlace.Floor`, `FloorEmpty`), and the lane before it (`blender/story_street.py`), at dusk and at night with the van (`Street`, `StreetNight`). The bus has an hour of its own between its afternoon and its night (`BusDusk`). `StoryStage.Floor.cs` moves the people in the booths and the van. New figures: Jang, booth five on a chair that turns, three callers seen from behind (`figures_floor.py`), and Arin waiting in the lane (`arin_out`).

**Shared code it changed:** the speech box steps aside for a card (`StoryBox.SetAside`), the phone can be away (`PhoneController.Away`: no Tab, no button, no hint), the start card has a tab for every chapter, and `Say` takes the body a voice belongs to when the two have different names.

**Results:** `story4-<start time>.json`, `prototype: story-ch4`. For tests: `StoryPast.ForceThird`, `StoryDirector.ChapterNow = 4`; the play robot has five ways through it (`story4`, `PlayRobot.Story4.cs`: `warm`, `script`, `truth`, `boy`, `right`), the random tester `monkey:story4`.

**Voices:** recorded 2027-01-02 with those of chapters 5 and 6, 812 clips in the two languages. The voice on the telephone that says it is Doyun is Doyun's own once more (`clone`), and everybody who is heard over a telephone has a pack of their own (`arinphone`, `ryuphone`, `baekphone`…), with the phone line in it.

### 17.4 Chapter 5: "Source 7" (built 2027-01-01)

Somebody who knows Doyun has been telling the ring about him. Until now he was the one who was worked on; here he sets a trap himself. About 20 minutes, English and Korean. The case is how such a ring comes by what it knows: people are paid a little for a name and a worry. What it teaches: write down who knew what, and when; tell each suspect something different and see which of them comes back; go to the police before they come to you. (This file is public and the January tests ask testers whom they suspect, so neither this section nor the next says who it was. The scripts do.)

**What it takes from chapter 4.** `StoryPast.Of(4)`, or `UsualFourth`. What happened after 21:20 has not happened; what he carried out under his coat, whom he warned, what Arin understood and the money that was lost are kept. Chaos begins at 40, a little more or less for those things.

**Beats** (`StoryDirector.Chapter5.cs`, `.Chapter5.Trap.cs`; the calls and the list of suspects in `StoryContent.Chapter5.cs`):

- **21:20, the lane, one minute** with the van still there: his keys with Arin's tracker among the boxes, the number plate, or a question to Jang. Then whether somebody should sit with Mom at thirteen minutes to midnight, and whether he rings Detective Ryu before the detective finds the lease.
- **21:40, the plant at night.** Manager Oh is at the stocktake. How much he is told decides how he helps. Then the board (`StoryBoard`): the back of the red letter as a table of who knew what. A cell takes a tick or a cross, one cross strikes a person out, and two names stay.
- **Half an hour** (`Errands`, 30 minutes): Hayoung, Mom (and what they agree on for a voice on the telephone), Arin, Mr. Baek, and what he brought from the fourth floor. They do not all fit.
- **22:20, two gates.** He tells each of the two a different place where the proof lies: his locker at the plant, the rice box at home, or a letterbox in the lane. The same place for both proves nothing.
- **22:31, Jang rings** and names a place. What is asked and how long he is kept talking counts (`heard`).
- **22:40, the catch,** in the dark, at whichever place was chosen. Light at once, or listen first; then three denials, and each has one answer that nobody can talk his way round. Whether he tells everything or half of it counts from here on.
- **23:00, a locker; 23:14, headlights; 23:41, a call.** Whom Doyun believes, and who drives whom to the police. At 23:47 he knows what the hour means. The watch goes back to 23:10, where chapter 6 starts.

**The sets** are old ones at other hours, above all the break room at night with its lamp on and in the dark (`BreakNight`, `BreakDark`). The new figures are people met before, in other poses.

**Results:** `story5-<start time>.json`, `prototype: story-ch5`. For tests: `StoryPast.ForceFourth`, `StoryDirector.ChapterNow = 5`; the play robot has five ways (`story5`, `PlayRobot.Story5.cs`: `quiet`, `same`, `home`, `empty`, `lane`), the random tester `monkey:story5`.

### 17.5 Chapter 6: "The Teacher" (built 2027-01-01)

The last one: 23:10 to 23:48, about 20 minutes, English and Korean, and no rewind. The night goes on past 23:47. The case is what a signature and a recorded voice are worth to such a ring, and how politely both can be asked for. What it teaches: read what lies under the sheet you sign; an agreement with your family to hang up and ring back; never go anywhere like that without one person who knows where; and that "help me" is the one thing no card of theirs has an answer to.

**What it takes from chapter 5.** `StoryPast.Of(5)`, or `UsualFifth`. Chaos begins at 45, less for everybody who knows.

**Beats** (`StoryDirector.Chapter6.cs`, `.Chapter6.Chair.cs`; its texts in `StoryContent.Chapter6.cs`):

- **23:10, four minutes** for things that take one or two (`Errands`): a witness out by the back door, a rule for Mom, a line to the detective that stays open, the proof into Oh's lunch box, a message to Arin.
- **23:17, the way.** What he says decides how much he is trusted, on a card like the ones of chapter 4, which he writes himself this time. Four things to look at (`LookAround`), and each is a question he can ask later.
- **23:32, a room with lamps on.** Eight minutes to look round: papers, a shelf, a desk, a clock, a door one could overlook. What he has seen becomes an answer later.
- **23:40, the low chair.** Three rounds. Accusing closes the conversation, asking to be taught opens it; what is admitted is counted (`admitted`). Then sign or refuse, and at 23:47 his own voice rings his mother. What happens then comes from what was agreed, who sits with her, and whether he asks for help.
- **The ends.** Whether somebody comes (`SomebodyComes`) and whether there is enough to hold anybody (`Proof`) are two questions, so there are three ends: an arrest, somebody who walks, and a signature. After the first two come Saturday evening at the restaurant he owed Arin, with the watch off his arm, and the fourth floor a year later, where the telephones now ring for people who need somebody to pick up. The end card of the other two has a button to go back to 23:40 (`FromTheChair`), with the patience and the chaos he had there.

**The sets** are two more, with atlases of their own: the room with the lamps (`blender/story_centre.py`, `StoryPlace.Centre`) and the restaurant (`blender/story_pasta.py`, `Pasta`), and the call floor once more, a year on (`FloorYear`). `StoryStage.Night.cs` has their hours and lamps. In the year's last scene the path along the top makes room (`StoryBar.MakeRoomForTheYear`).

**Shared code the two chapters changed:** the start card holds six chapters, an end card can have a second way on, figures keep a fixed `facing` when given one, a call can be hung up by the robot (`<call id>=hang`), and a chapter that is restarted or left forgets what an end card had set up (`ForceChair`).

**The law in them** was looked up on 2027-01-01 and is said as carefully as a leaflet would: on loans made since 22 July 2025 an unregistered lender cannot claim interest, and a loan with threats or at more than 60% a year is void; new loans and accounts in one's name can be blocked at a bank; about everything else the game says to ring 1332, which is free.

**Results:** `story6-<start time>.json`, `prototype: story-ch6`. For tests: `StoryPast.ForceFifth`, `StoryDirector.ChapterNow = 6`; the play robot has eleven ways (`story6`, `PlayRobot.Story6.cs`: `table`, `signed`, `fine`, `taemin`, `line`, `nobody`, `stop`, `asks`, `late`, `given`, `free`; those that do not end well take the button back to 23:40), the random tester `monkey:story6`.

**Voices of both:** cast, not recorded yet. Nobody new speaks: everyone has the voice of the chapters before. `voices.py --room --cost` counts what is missing.
