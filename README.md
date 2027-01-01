# Don't Call Me!

A first-person detective game about voice phishing.

Every afternoon Jiwoo's phone rings. The bank, the gas company, the landlord, a courier, a brother on a borrowed phone: each caller needs money sent today. While they hold the line, you search Jiwoo's room and phone for the truth. Then you send the money, or you hang up. The next morning's newspaper tells how it really ended.

**[Play it in the browser](https://nighthunter1137.itch.io/dont-call-me)**, in English or Korean. It is made for a computer with a keyboard and a mouse; a tablet's touch screen works too.

![Jiwoo's room on a rainy Wednesday, with the caller holding the line](docs/images/room.jpg)

## What is in it

- **The week.** Five days, nine cases, sixteen scenarios. Most cases can be a scam or the real thing, told in the very same words, so checking is the only way to know. Help drops one step a day, until you write the claims down yourself.
- **Training.** Eight calls back to back in about ten minutes: flag the red flags while the caller talks, then answer, hang up, or call back on a number you trust. A card after each call shows what gave it away.
- **Story: Payday.** Six chapters, fifteen to twenty minutes each, about a young factory worker, a family's savings, and the calls that go for both. Each takes over how the one before ended. (The build on itch.io has the first two for now.)

| The case notebook | The next morning | Payday |
| --- | --- | --- |
| ![Evidence circled and filed under the caller's claims](docs/images/notebook.jpg) | ![The newspaper checks the notebook in red](docs/images/morning.jpg) | ![The Story's kitchen](docs/images/story.jpg) |

## Controls

| | |
| --- | --- |
| Drag, click | look around, use something (Jiwoo walks over when it is far) |
| WASD, Shift | walk, walk faster |
| Tab | phone: ask the caller, make your decision |
| N | case notebook |
| Space | skip a line; in Training, flag it |
| 1, 2, C, H | Training: answer, call back, hang up |
| Esc | back, pause |

## Opening the project

1. Install [Git LFS](https://git-lfs.com) before cloning: the pictures, models, fonts and sounds are stored with it.
2. Open the folder with **Unity 6000.4.11f1** (URP). Web, Windows and Mac build support are only needed for builds.
3. Open `Assets/_Game/Scenes/Home.unity` and press Play.

Builds are made from the menu **Tools → Don't Call Me → Build** and land in `Builds/`.

## Finding your way

| Folder | What it holds |
| --- | --- |
| `Assets/_Game/Scripts` | the game's code; the editor tools that build its content, art and scenes are in `Editor` |
| `Assets/_Game/Data` | the days and calls, written by code: change `Editor/UI/ContentBuilder*.cs`, not these files |
| `Assets/StreamingAssets` | voices and newspaper prints, fetched when a day needs them |
| `Tools/ArtGen`, `Tools/Audio` | Python and Blender scripts behind the art, the voices, the music and the sounds |
| `Tools/Robot` | a robot that plays the whole game, photographs every screen and checks every text |
| `Tools/Playtest` | turns playtest logs into numbers |
| `Prototypes/Story` | the recordings of the Story's voices |
| `docs` | the design ([technical plan](docs/technical-plan.md)), the game [in detail](docs/game-overview.md), [writing content](docs/content-guide.md), [builds and testing](docs/builds-and-testing.md), [history](docs/history.md) |

## Credits

Made by JF, DT, YK and JH for the Global Start-Up Design Thinking Hackathon Day, and still in development.

Voices and music are made with ElevenLabs. Sound effects come from ElevenLabs, Kenney and Freesound, each listed with its licence in [CREDITS.md](Assets/_Game/Audio/Sfx/CREDITS.md). The fonts are under the SIL Open Font License, with the licence texts beside them in `Assets/_Game/UI/Fonts`.

Every person, company, account and phone number in the game is made up, except 112 (police), 119 (fire and ambulance) and 1332 (the Financial Supervisory Service's fraud hotline) in South Korea. If a real call worries you: hang up, then call the number you already know.
