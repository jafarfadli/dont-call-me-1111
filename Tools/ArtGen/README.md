# ArtGen — the bedroom, generated from code

Everything you see in `Assets/_Game/Scenes/Room.unity` comes from the scripts in this folder: textures from Python, the room model from Blender, and materials, prefab and scene from a Unity editor pipeline. Edit the scripts and rebuild; do not hand-edit the generated assets, because the next rebuild overwrites them.

The room is a small bedroom in a twenty-year-old Seoul villa, after `references/art/ref5.jpg`: damp-stained painted walls, old vinyl floor, cherry-brown door and mouldings, a sliding window over the bed. The earlier Bekasi living room is kept in `legacy/living_room` for reference and is no longer built.

## Requirements

- Python 3 with `numpy` and `Pillow`
- Blender 5.2 (`/Applications/Blender.app`)
- Unity 6000.4 with this project open

## Rebuild

1. **Textures** — writes `Assets/_Game/Art/Textures/T_*.png`
   ```
   python3 Tools/ArtGen/tex_surfaces.py
   python3 Tools/ArtGen/tex_prints.py
   ```
2. **Room model** — writes `Assets/_Game/Art/Models/SM_Bedroom.fbx`
   ```
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/ArtGen/blender/build_room.py
   ```
   Add `-- --preview <folder>` to also render quick Workbench previews of the layout.
3. **Unity** — menu **Tools → Don't Call Me → Art → Run Full Pipeline**. The numbered menu items run single steps (textures, materials, model, prefab, renderer, scene).

To check the look, use **Tools → Don't Call Me → Art → Capture Audit Views**. It renders every camera under `AuditCameras` in the Room scene to `Temp/AuditViews/`.

**Tools → Don't Call Me → Art → Remove Stale Art...** lists generated assets the pipeline no longer uses (materials missing from `materials.json`, textures no material uses, older room models and prefabs, such as the living room's) and deletes them after you confirm.

## The 2D UI

The UI (UI Toolkit) takes its art from this folder too. It reuses printed art from the room, so rebuild the textures first.

1. **UI art** — writes `Assets/_Game/UI/Sprites` (9-slice frames, buttons, chips, the phone frame, the round call buttons, the slider's track, the phone's dark gradient background, the next morning's spotlight, app icons, glyphs, the pictures of contacts that are not people, chat avatars, documents, the inside of the desk drawer, stamps, menu glyphs, the title logo, the title menu's sticker icons and the title's shade) and `slices.json` with the 9-slice borders. Pictures with writing on them also come as `*_ko` versions written in Korean (handwriting in Gaegu, from the game's fonts); the Korean days use the calendar, the receipt and the PAID stamp. `board_calendar_moved` (and `_ko`) is the calendar with the dentist crossed out on the 8th and circled on the 22nd, for the one truth of Day 3's dentist case in which Jiwoo moved the appointment (`tex_prints.calendar_image(dentist_moved_to=22)`)
   ```
   python3 Tools/ArtGen/ui_art.py
   ```
   The people are not here (see the next section). Everything is drawn in one style: flat colour, a wobbly ink line and a soft offset shadow, with halftone and grain for the retro print feel. No pixel art (a pixel-art phone and title were tried and dropped on 2026-10-01).
2. **Unity** — menu **Tools → Don't Call Me → UI → Run UI Pipeline**. It imports the sprites with their borders, builds the font assets (with Hangul fallbacks), the panel settings (with text settings that wrap Korean between words) and the `UISkin`, and sets up the Room scene: EventSystem, `GameUI`, `Flow` (`DayDirector`, `CallDirector`, the music player), the `Interactor` on the player and an `Interactable` with a box collider on each object the player can use. Those are listed in `UIPipeline.Interactables`: the newspaper, the wall calendar, the desk drawer and the laptop. The wallet, the cork board and the notebook (`UIPipeline.Scenery`) stay as props. The art pipeline's scene step runs that last part as well.
3. **Content** — **Tools → Don't Call Me → Content → Build Days** rewrites `Assets/_Game/Data/Day0..Day3` (per day, case and truth: the phone's contents, the directory of numbers and accounts the computer looks up, the room's newspaper, documents and calendar, the call, the clues, the next morning's papers and the rule, plus the echoes of earlier days) and `Resources/DayCatalog`. Every day is written twice: in English and, in a `ko` folder next to it, in Korean (listed in `Resources/DayCatalog_ko`).
   **Tools → Don't Call Me → Content → Print Desk Newspapers** writes `Tools/ArtGen/papers.json` (every front page that lies on the desk the next day), runs `python3 Tools/ArtGen/tex_prints.py papers` to print each one in the opening paper's style, with its case's photo, as a JPEG in `Assets/StreamingAssets/Papers/` (768 × 1050), which the game fetches for the day being played, and writes the prints' names into their papers. Korean front pages (`"lang": "ko"`) print as a Korean edition, `T_Paper_D*_ko` (AppleMyungjo masthead, Apple SD Gothic Neo headline, Korean columns); Day 0's room gets its own print of its opening paper in both languages, and so does the Korean Day 1 room.
4. **Audio and scenes** — voices and music come from `Tools/Audio` (see its README). **Tools → Don't Call Me → Scenes → Build Home and End Scenes** builds the title and next-morning scenes around the same bedroom (the End scene in morning light) and sets the build order Home, Room, End.

**Tools → Don't Call Me → UI → Capture UI Tour** enters Play mode in English and saves a screenshot of every room panel and phone app, both lookups on the computer, and Day 1's call played twice (hang up, then send the money) to `Temp/UITour`. Failed checks are logged as `[UITour] FAILED`.

| What | Where |
| --- | --- |
| Colours, fonts, sizes, animation | `Assets/_Game/UI/Uss/*.uss` (colour tokens at the top of `Theme.uss`) |
| Frames, icons, cards and documents | `ui_art.py` |
| Screen layouts | C# builders in `Assets/_Game/Scripts/UI` (`Panels/` for the room, `Phone/` for the apps and call screens, `Call/` for the transcript) |
| Jiwoo's week (contacts, chats, bank, the lease and other papers, the calendar's notes, who owns which number and account) | `Assets/_Game/Scripts/Editor/UI/ContentBuilder.Household.cs` |
| Each case's call, evidence, clues, papers and echoes | One file per case: `ContentBuilder.Day0.cs` (the tutorial, with what the guide says about each clue), `ContentBuilder.Day1.cs`, `Day1Paper.cs`, `Day1Sale.cs`, `ContentBuilder.Day2.cs`, `Day2Brother.cs`, `ContentBuilder.Day3.cs`, `Day3Dentist.cs` |
| A person's portrait, Yuna's video call, the photographs | `portrait_cast.py` and `portrait_art.py` (see "Portraits and photographs"), then the UI pipeline's sprite and skin passes |
| The phone and the hand that holds it (the hand behind it, the side of the thumb in front) | `ui_art.py` (`phone_frame`) and `phone_hand.py` (a right hand painted and inked with the phone's own brush and pen from a posed 3D hand, `phone_hand.npz`; `--bare` shows it without the phone, to check its anatomy; the pose is in `blender/hand_mesh.py`, which needs Blender Studio's CC0 Human Base Meshes; `hand_back.png`, `hand_back_doyun.png` with his sleeve, `hand_front.png`). After a change also run `news_photos.py transfer videocall` and `tex_prints.py papers`: two of the paper's photos show this hand |
| Call buttons, the slider's track, app tiles | `ui_art.py` (`call_buttons`, `icons`) |
| The photos in the chats | `chat_photos.py` (writes `chat_*.png`) |
| What is written in the room when the game is in Korean (cork board, wall calendar, laptop, notebook), and the calendar with the moved appointment | `tex_prints.py room` (writes `Assets/StreamingAssets/Room/*.jpg`; `RoomPrints.cs` lays them over the English pictures of the same name). The Story's signs are the other way round: `tex_story.py signs` draws them in Korean for the scene and in English as `Room/T_St_Signs_en.jpg` |
| The newspaper's photos, one per case | `news_photos.py [name…]` (writes `Assets/StreamingAssets/Photos/*.png`, and `news_photo.png` for a paper without a case); then print the desk papers again |
| The app icons, the web page's logo and favicon | `app_icon.py` (writes `Assets/_Game/UI/Icon` and `Assets/WebGLTemplates/DontCallMe`), then **Build → Set Up Icon and Splash** |
| The title logo and the title menu's icons (the Start button is the green 9-slice button, scaled up) | `ui_art.py` (`title_logo`, `title_icons`) |
| Fonts | `Assets/_Game/UI/Fonts` (OFL, with their licences); the Korean ones are cut from the full fonts in `Tools/ArtGen/fonts` by `game_fonts.py`; the pipeline's font step builds an asset for every `.ttf` there, with fallbacks from `UIPipeline.FallbacksFor`. Reimport a style sheet that names a new font asset once the asset exists |

## Portraits and photographs

`portrait_art.py` draws every person the UI shows, from 3D figures rendered in Blender with the game's light bands and ink lines:

```
python3 Tools/ArtGen/portrait_art.py [--out DIR] [--work DIR] [--compose] [--keep] [name ...]
```

No name means everything (about 3 minutes); a name is a file name without `.png` (`pt_jiwoo`), or `vc_yuna`, `photos`, `strip` or `anchor` (the TV newsreader, `Tools/ArtGen/parts/anchor.png`). It writes `UI/Sprites/pt_*.png` (256 x 256), `vc_yuna*.png` (11 frames, 360 x 720) and `photo_family.png`, and in `Art/Textures` the family photos (`T_Photos_Atlas.png`) and the photo booth strip inside `T_Notes_Atlas.png`. `--out DIR` writes there instead of into `Assets`; `--work` with `--compose` redoes only the 2D step from renders kept by `--keep`. `tex_prints.py` carries the strip over when it redraws the notes; after a new strip, run `tex_prints.py room` for the Korean notes.

To add a person, add an entry to `CAST` in `portrait_cast.py` with `person(...)` (skin, hair colour and style, clothes, turn of the head, backdrop) under the sprite's name (`pt_<key>`) and add that name to `PORTRAITS` in `portrait_art.py` if it is not picked up from the cast. New hair styles and outfits go in `blender/portraits.py`. Let Unity import a new picture (it makes the `.meta`), then run the UI pipeline.

## The Story's sets and people

The Story scene (`Assets/_Game/Scenes/Story.unity`) is generated the same way, into `Assets/_Game/Art/Story`, `Prefabs/Story` and `UI/Sprites/pt_st_*.png`. It reuses the bedroom's helpers, shader and conventions.

1. **People** — 3D figures in the game's ink look: Siwoo, Mom, Mom on the floor (`mom_down`), Oh, Taemin, Arin (kneeling, `arin`, in the doorway, `arin_door`, and waiting in the lane, `arin_out`) and the three passengers (`riders`); chapter 2's Hayoung, the boy with the helmet, the innkeeper (she stands behind her counter in the motel's own set), Mom and Arin sitting (`mom_seat`, `arin_seat`), and Doyun's arm with Dad's watch (`wrist`, whose hands turn); chapter 3's Siwoo in his school coat (`siwoo_out`), the old lady (`lee`), Detective Ryu (`ryu`), Ms. Seo at the wheel (`seo_seat`) and the people in the station's hall (`crowd`), modelled in `figures_seo_ryu.py` and `figures_station.py`; chapter 4's Team Leader Jang (`jang`), booth five on his chair (`cha_seat`) and three callers seen from behind (`deskers`), in `figures_floor.py`; chapters 5 and 6 add people who were there before, standing up, sitting or at their own table (`figures_taemin.py`, `figures_seo.py`); one FBX each (17,000 to 21,000 triangles). `story_cast.py` holds who they are: colours, face, height, and how the one picture each of them wears is laid out (four faces, clothes seen from the front, strands of hair, flat colours). First the pictures, then the models:
   ```
   python3 Tools/ArtGen/story_faces.py [key ...]
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/ArtGen/blender/story_figures.py -- <key> --export
   ```
   `--preview <folder>` instead of `--export` draws the figure as the game would (`ink_preview.py`: light bands, shadows, ink lines) in a few seconds, without Unity. A body is modelled as a distance field (`sdf.py`: balls, cones and lofted ovals melted together, furrows pressed in for folds) and turned into triangles; `people.py` has what lies on it: hands, locks of hair, collars, straps, pockets. Every piece carries a number in UV1 and the pen draws a line where two numbers meet. **The portraits** in the speech box and the phone are drawn from the same kind of 3D figures, by `portrait_art.py` (below). `Prototypes/Story/tools/portraits.py` now only draws for the old 2D prototype.
2. **Textures** — signs (in both languages: every text is written `T("한국어", "English")`), labels, posters, the calendar, the TV's pictures, the city past the bus windows and the screen of Doyun's phone at night (`phone`, a chat of shapes without words). `atlas_story.py` holds the atlas rectangles shared with the model's UVs. The contacts that are an office (Nuri Bank, 112, 1332) are `ui_art.py story_signs`.
   ```
   python3 Tools/ArtGen/tex_story.py
   ```
3. **Sets** — `home`, `plant`, `break`, `bus`, `motel` (the third floor's corridor, rooms 304 and 305, the front desk), `hospital` (the heart ward), `car` (Ms. Seo's, `story_car.py`), `station` (the hall with the lockers, `story_station.py`), `floor` (the call floor, at work and cleared out, `story_floor.py`) `street` (the lane before it, with a van at night, `story_street.py`), `centre` (a room with lamps, `story_centre.py`) or `pasta` (the restaurant across the lane, `story_pasta.py`), one FBX each. The last six have atlases of their own (`atlas_car.py` and `tex_car.py`, `atlas_station.py` and `tex_station.py`, `atlas_floor.py` and `tex_floor.py`, `atlas_street.py` and `tex_street.py`, `atlas_centre.py` and `tex_centre.py`, `atlas_pasta.py` and `tex_pasta.py`; `story_photos.py` draws the school's contact picture and the family finder's map). `SHOTS=gap304,bed` in front of the command draws only those of the previews. What the game moves by name in the motel and the hospital: `DOOR_304`, `CHAIN_304` (modelled for a door 15 degrees open, `ON_THE_CHAIN`), `GLOW_304`, `CURTAIN_Open` and `_Shut`, `TRAIN_Window`, the clocks' hands, `MONITOR_Screen`; in the car and the station `WHEEL_Car`, `FRESH_Leaf`, `City_CarL` and `_CarR`, `SecondPhone_Screen`, `DOOR_Locker17`; on the floor and in the lane `Caller_a` to `_c`, the clock `CLOCKF_*`, `PROP_VoiceStick`, `PROP_NameList`, `PROP_OwnFile`, `NIGHT_Van`; in the room with the lamps `DOOR_Centre`, `DOOR_Store`, the clock `CLOCKC_*`. The bus's windows and road at dusk are the night's and the afternoon's pictures mixed (`tex_story.py citydusk roaddusk`). `MARK_*` empties place the camera, what it looks at, and the people; `PROP_*` can be picked up or moves; `DAY_*`, `LATE_*` and `NIGHT_*` show only at that time.
   ```
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/ArtGen/blender/story_sets.py -- home [--preview <folder>]
   ```
4. **Unity** — **Tools → Don't Call Me → Story → Run Full Pipeline** (materials from `materials_story.json`, prefabs with their lights, voices, the scene). **Run All, With Portraits and Captures** also imports the sprites; A material gives light of its own only when it has an `emission` (the pipeline then sets the shader's keyword `_EMISSION`; without it the colour is ignored); one whose picture glows names it in `emission_map` (the phone's screen, the TV, the bus's sign). **Capture Views** renders every place to a folder (`DCM_SHOTS`; without it `Temp/StoryShots`, which Unity empties when it quits). Each place's sky, sun and ambient light are in `StoryStage.cs`; its lamps are placed in `StoryPipeline.cs`.

## Where to change things

| What | Where |
| --- | --- |
| Colours, ink detail, hatching and glints per material | `materials.json` (names match the Blender and Unity materials) |
| Walls, window, door, mouldings, switches, air conditioner, ceiling light | `blender/bedroom_shell.py` |
| Furniture (bed, wardrobe, shelves, desk, chair, TV cabinet, ...) | `blender/bedroom_furniture.py` |
| Where everything stands, desk items, cork board, posters, photos | `blender/bedroom_props.py` |
| The view from the window (neighbour's rooftop, power lines, city) | `blender/bedroom_exterior.py`, backdrop painting in `tex_prints.backdrop` |
| Reusable small props (paper, tape, frames, drawers, plants, fan, interactables) | `blender/props.py` |
| Mandu the cat, and the picture of its coat (`T_Cat.png`, painted while the room is built) | `blender/cat.py` |
| Printed art (newspaper, calendar, notes, labels, posters, rug, clock) | `tex_prints.py` (the paper's weather box: `WEATHER`, by date) |
| Each day's light and weather (sun, fill, rain, desk lamp) | `Assets/_Game/Scripts/Rendering/Daylight.cs` (the table `Days`); the rain's sheets and the lamp's light are put in the scene by `RoomArtPipeline.AddDaylight` (**Art → 7. Add The Days' Light**) |
| The rain's look | `Assets/_Game/Art/Shaders/DCM_Rain.shader` and the four `M_Rain_*` materials in `Assets/_Game/Rendering` |
| Atlas layouts shared by the textures and the UVs | `atlas.py` |
| Surfaces (wood, plaster, vinyl floor, bedding, brick) and the wall paint with its stains | `tex_surfaces.py` (`WALL_FEATURES` places leaks, mould, grime and poster ghosts per wall) |
| Window fill light, contact shadows, hatching scale | `DCMLook` component on `Lighting/WindowFill` (set in `RoomArtPipeline.BuildScene`) |
| Sun, ambient light, player spawn, audit cameras, colliders | `RoomArtPipeline.BuildScene` and `AddColliders` |
| Outline thickness and paper grain | `Assets/_Game/Rendering/M_InkComposite.mat` (set in `RoomArtPipeline.SetupRenderer`) |
| Colour grading | `Assets/_Game/Rendering/VP_Room.asset` (set in `RoomArtPipeline.BuildVolumeProfile`) |

## How the look works

- `DontCallMe/Toon` shades in hard bands: shade (ambient), window fill, sunlight with hard shadows, plus banded SSAO (at half size) for contact shadows and world-space hatching in shade.
- A set's still furniture is drawn in a few joined pieces (`MergeStatics`; `DontCallMe/InkShape` for the shadows and ink lines of all of it). The pipelines list the parts; after changing a prefab by hand run **Tools → Don't Call Me → Art → List Still Furniture**. See the technical plan, section 11.
- The `DCM Ink` renderer feature on `PC_Renderer` draws outlines from depth, normals and a per-material ink id stored in the normals alpha, so every material boundary gets a line.
- Things the player can use glow: `Interactable.SetHighlight` sets `_Highlight` on the object's renderers (RGB adds warm light, A marks it). A marked object writes a negative ink id, and the ink pass draws a pulsing yellow outline along its silhouette (`_HighlightColor` on `M_InkComposite`).
- The Story's people use the same shader with five more values: `_PartIds` (an ink line round every numbered piece), `_ShadowLift` (shadows are read a few centimetres in front of the face, so a nose or a fringe does not streak it), `_LightLimit` (skin right under a lamp keeps its colour), `_ShadeFloor` (how much of the light still reaches a face in shadow: both the shaded and the open light are limited first, then mixed) and a little light of their own.
- A lamp in the toon shader falls off in two steps. A pool of light that shows on a surface needs a range only a little larger than its distance to it; two lamps of different ranges give two rings (the phone on the quilt).
- Dust motes (`DontCallMe/SunMote`) sample the sun's shadow map and only glow inside the sunbeam.
- The palette is retro: dusty blue paint gone yellow under the ceiling, honey vinyl floor, cherry-brown trim, blue gingham bedding, floral curtains, a navy-red-ochre rug. The volume adds a faded print grade (lifted blacks, blue shadows, warm highlights, muted greens, film grain) and the ink is dark brown on aged paper.
- Late-afternoon sun comes low through the west window, over the bed and onto the floor. Looking out, the neighbour's rooftop is backlit, as it would be.

## Player

`Player` in the Room scene is a first-person rig: `CharacterController` + `FirstPersonController` (`Assets/_Game/Scripts/Player`), camera at eye height, starting by the door. WASD or left stick to walk, Shift to walk faster. To look around, hold a mouse button and drag (the cursor hides while turning and comes back where you clicked); the right stick also turns the view. Drag sensitivity, dead zone and drag direction are on the component. Open panels and the raised phone call `SetInputLocked(true)` to stop walking, and presses that start on the UI never turn the view.

Walls, floor, ceiling and the closed door have mesh colliders. Furniture gets knee-high box colliders: they stop the player but leave a clear line of sight (and of click) to things standing on it.

## Conventions

- Blender coordinates are metres, Z up, room centre at the origin, north `+Y`; the window wall is west (`-X`). In Unity that becomes `(x, z, y)`, north `+Z`.
- Groups named `INT_*` are the desk's and the wall's things: `INT_Newspaper`, `INT_Drawer` (top desk drawer, with the bills inside), `INT_Wallet`, `INT_Rulebook`, `INT_BulletinBoard` (cork board, on the south wall beside the door since 2026-11-17, so the player walks over to read the calendar; the wall above the desk holds the class timetable and a string of photos instead). Parts inside a group are named without the prefix. The player can use four objects: `INT_Newspaper`, `INT_Drawer`, `Board_Calendar` (the calendar on the cork board) and `Laptop`; the UI pipeline gives each a trigger box 2.5 cm larger than the object on every side (rebuilt on every run, so a moved object gets a fitting box) and an `Interactable`. After moving an interactable, rebuild the model, then run Art steps 3 and 4 and UI step 4 (or the full pipelines), and point `Audit_Board` in `RoomArtPipeline.BuildScene` at the new spot.
- Wall items live in groups made by `bedroom_shell.wall_group`: local `-Y` points into the room and local `X` runs left to right as seen from inside.
- People in portraits and photographs are drawn in the game's ink look by `portrait_art.py`. The TV newsreader is one of them too: `portrait_art.py anchor` writes `parts/anchor.png`, which `tex_story.py news` lays into the picture.
- Brands, shops, people and their phone numbers are fictional. The public numbers on the notes (police 112, fire and ambulance 119, the financial fraud hotline 1332) are the real ones, on purpose.
