# The Story's first draft: chapter 1, "Payday"

**Not played or tested any more (since 2026-12-24).** The Story is a mode of the game, in 3D (the title's
Story: Payday row; `Assets/_Game/Scripts/Story`, plan §17). This folder stays because the game still uses
three things made here: the voice clips (`voices/`), the script that makes them (`tools/voices.py`) and the cast's
looks (`tools/portraits.py`, the pixel portraits of that page; the game's come from `Tools/ArtGen/portrait_art.py`). Everything but "Voices" describes the old 2D
page.

Doyun is 25 and the only one bringing money home. One Friday in six beats, shown on the path line at the
top: home at 06:40 (the lenders' notice, the news, Siwoo's trip money), the plant at 09:10 (shift lead;
Taemin asks to borrow his account), the break room at 12:30 (call 1: a loan adviser, a scam or the real
bank at random), 16:50 (call 2 against a clock: the real police if he lent the account, the ring posing as
them if he did not), the bus at 19:00 (the recovery stage: stop his money, or stop Mom from sending hers),
and the night at 23:40 (Arin, a kind message from Ms. Seo, an unknown number, Mom collapses, Dad's watch
runs backward). The chaos meter measures how alone he is: hiding things and being scammed raise it,
refusing and telling someone lower it; at 50 or more he is alone when Mom falls. The end card asks the
tester whether they want chapter 2 and who they think feeds the scammers, and copies the results.

## Files

- `index.html`: the page and its styles (a 1280 × 720 stage scaled to the window).
- `engine.js`: the stage, the pixel scenes (drawn on a 320 × 180 canvas), the words, the phone (Chats,
  Contacts, Nuri Bank, CheckFirst), the calls, the recovery stage, the rewind and the end card.
- `story.js`: every text (`L("English", "한국어")`), the phone's content, CheckFirst's records, the calls
  (`CALLS`), the recovery stage (`RECOVERY`) and the chapter's script (`chapter`).
- `art/`: the portraits. The cast's (`pt_doyun`, `pt_mom`, `pt_siwoo`, `pt_arin`, `pt_taemin`, `pt_oh`, `pt_seo`, `pt_gu`) are made by
  `tools/portraits.py` with the game's pixel-people generator, like the game's callers; `pt_branch` and `pt_unknown` are the game's.
  Detective Ryu and the fake detective both call from unsaved numbers, so both show the unknown caller.
- `voices/`: the calls' lines as MP3s and `manifest.json` ("voice|text" → file).
- `tools/voices.py`: makes the voices; `tools/portraits.py`: the cast's portraits.

## Run it

Serve the folder (modules and the voices need http): `python3 -m http.server 8792` in this folder, then
open http://127.0.0.1:8792/ (`?lang=ko` starts in Korean, `?loan=real` or `?loan=scam` fixes call 1's truth).

## Voices

The words come out of the game, not out of `story.js`: after changing what is said in a call (`StoryContent.cs`), run
**Story → Export Voice Lines** in Unity, which writes `tools/lines.json`; what people say to each other in the rooms
(`StoryDirector.Say`, the chapters' scripts), the script reads out of the `StoryDirector*.cs` files itself. Then, from the repository
root in a shell with `ELEVENLABS_API_KEY`:

    python3 Prototypes/Story/tools/voices.py --cost     how many characters and credits are still to be made; renders nothing
    python3 Prototypes/Story/tools/voices.py            the calls' lines
    python3 Prototypes/Story/tools/voices.py --room     the rooms' lines as well

and **Story → 5. Pack Voices** in Unity. The voice ids (`Story: loan adviser`, `Story: mom`…) are said by ElevenLabs
voices (`ELEVEN` in voices.py, cast on 2026-12-16 with Training's; police 112, FSS 1332 and the network message share
Training's), levelled like the game's voices (-16 LUFS). Calls go through the game's phone-line filter
(`Tools/Audio/tts.py`); a line said in a room gets a little of that room instead, the news a small speaker, and chapter 2 has two more
ways: out of a telephone lying in the room or on a counter (`OVER_PHONE`), and through a shut door (`BEHIND_DOOR`). `ALOUD`
holds what a voice is given in place of words it stumbles over. `SAY` (macOS voices) is the fallback. Clips already
made are kept; unused ones are removed. `--level` re-levels the MP3s already made without rendering anything.

## For tests

`window.storyState` says what the page waits for: `title`, `beat:3`, `say`, `choose:2:7` (options, then a
counter), `message:arin`, `call:ringing:ryu`, `call:lines:ryu`, `call:ended:ryu:come`, `recovery:money`,
`recovery:dial:bank`, `recovery:ended:money`, `rewind`, `end`. `window.storyRecovery.dial(key)` and
`.done()` do what the phone's Call buttons and Done do; `window.storyResults()` returns the session (choices,
chaos, money, flags, the tester's answers and a timed log).
