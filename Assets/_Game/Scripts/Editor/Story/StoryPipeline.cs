using System.Collections.Generic;
using System.IO;
using System.Linq;
using DontCallMe.Audio;
using DontCallMe.Data;
using DontCallMe.Editor.Audio;
using DontCallMe.Editor.UI;
using DontCallMe.Flow;
using DontCallMe.Rendering;
using DontCallMe.Story;
using DontCallMe.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;
using DontCallMe.Editor.Art;
using RoomArt = DontCallMe.Editor.Art.RoomArtPipeline;

namespace DontCallMe.Editor.Story
{
    /// <summary>
    /// The Story's Unity side: texture settings, materials (Tools/ArtGen/materials_story.json), the sets
    /// built by Tools/ArtGen/blender/story_sets.py, the people from story_figures.py, their prefabs with lights, the
    /// voices packed from Prototypes/Story, and the Story scene. Everything is generated: change the scripts and run it
    /// again.
    /// </summary>
    public static class StoryPipeline
    {
        const string Root = "Assets/_Game/Art/Story";
        const string TextureDir = Root + "/Textures";
        const string MaterialDir = Root + "/Materials";
        const string ModelDir = Root + "/Models";
        const string PrefabDir = "Assets/_Game/Prefabs/Story";
        const string MaterialsJson = "Tools/ArtGen/materials_story.json";
        const string VoiceSource = "Prototypes/Story/voices";
        const string VoiceLines = "Prototypes/Story/tools/lines.json";
        const string VoiceBankPath = "Assets/_Game/Data/StoryVoiceBank.asset";
        public const string ScenePath = "Assets/_Game/Scenes/Story.unity";

        static readonly string[] Sets = { "Home", "Plant", "Break", "Bus", "Motel", "Hospital", "Car", "Station", "Floor", "Street", "Centre", "Pasta" };

        /// <summary>The people's models: the cast, Arin as she stands in the door at night, Mom as she lies on the floor, and the passengers of the
        /// night bus; for chapter 2 the girl from room 305, the boy who collects the cards, Mom on the motel's bed, Arin on the
        /// hospital's bench, and Doyun's own arm with the watch; for chapter 3 Ms. Seo at the wheel, Siwoo in his school coat,
        /// the old lady at the station, the people who wait there, and the man at the door; for chapter 4 the office's team leader,
        /// the man in booth five on his chair, the three who talk in the other booths, and Arin after she has waited in the lane; for chapters 5 and 6 Ms. Seo on her feet
        /// and in her own armchair, Taemin in his winter jacket, standing and on a chair, Arin across a table, and the girl from room 305 a
        /// year later.</summary>
        static readonly string[] People = { "siwoo", "mom", "oh", "taemin", "arin", "arin_door", "arin_out", "mom_down", "riders", "hayoung", "boy", "mom_seat", "arin_seat", "wrist",
            "seo_seat", "siwoo_out", "lee", "crowd", "ryu", "jang", "cha_seat", "deskers", "seo_stand", "seo_chair", "taemin_out", "taemin_seat", "arin_table", "hayoung_year" };
        static readonly string[] Tiling = { "T_St_City", "T_St_CityMorning", "T_St_CityDusk", "T_St_Tiles", "T_St_Wallpaper", "T_St_Seat", "T_St_Quilt", "T_St_MotelWall", "T_St_Carpet", "T_St_Satin", "T_St_Monitor",
            "T_St_CarCity", "T_St_Terrazzo", "T_St_StnTileLow", "T_St_StnTileUp", "T_St_StnTileOchre",
            "T_St_FlrCarpet", "T_St_StrAsphalt", "T_St_StrBrick", "T_St_StrPave", "T_St_StrTile", "T_St_CarCityNight", "T_St_CtrWood", "T_St_CtrWall", "T_St_CtrKnit" };

        /// <summary>Parts that move, change or are picked up: never joined with the others (MergeStatics).</summary>
        static readonly string[] Moving = { "Conveyor_Bottles", "PROP_", "City_", "Bus_Road", "TV_Screen", "DAY_Chair_South", "NIGHT_Chair_Fallen", "NIGHT_Phone", "Watch_", "Passenger_", "DOOR_",
            "CHAIN_", "GLOW_", "CURTAIN_", "TRAIN_", "MONITOR_", "CLOCK304_", "CLOCK305_", "CLOCKL_", "CLOCKH_", "CLOCKB_", "STOOL304", "Innkeeper",
            "WHEEL_", "FRESH_", "NAV_", "Car_Road", "BOARD_", "CLOCKS_", "Crowd_", "Landing_View", "CLOCKF_", "Caller_", "NIGHT_Van", "CLOCKC_" };

        /// <summary>Where the still face, the shut eyes and the two open mouths lie on a person's picture
        /// (Tools/ArtGen/story_cast.py, FRAMES).</summary>
        static readonly Vector2[] FaceFrames = { Vector2.zero, new Vector2(1f / 3f, 0f), new Vector2(2f / 3f, 0f), new Vector2(2f / 3f, -1f / 3f) };

        static bool Moves(Transform t) => Moving.Any(m => t.name.StartsWith(m));

        /// <summary>The hour at which StoryStage shows a thing, or null for one that is always there.</summary>
        static string Hour(Transform t) => StoryStage.Hours.FirstOrDefault(h => t.name.StartsWith(h));

        static string ProjectRoot => Path.GetDirectoryName(Application.dataPath);

        [MenuItem("Tools/Don't Call Me/Story/Run Full Pipeline")]
        public static void RunAll()
        {
            AssetDatabase.Refresh();
            ConfigureTextures();
            BuildMaterials();
            ImportModels();
            BuildPrefabs();
            PackVoices();
            BuildScene();
        }

        /// <summary>Everything from the art files to the captures, in one batchmode launch (the UI pass brings in the portraits).</summary>
        [MenuItem("Tools/Don't Call Me/Story/Run All, With Portraits and Captures")]
        public static void RunAllAndCapture()
        {
            UIPipeline.ImportSprites();
            UIPipeline.BuildSettings();
            RunAll();
            Capture();
        }

        /// <summary>The same with the views of one chapter only.</summary>
        public static void RunAllAndCaptureFourth()
        {
            UIPipeline.ImportSprites();
            UIPipeline.BuildSettings();
            RunAll();
            CaptureFourth();
        }

        public static void RunAllAndCaptureLast()
        {
            UIPipeline.ImportSprites();
            UIPipeline.BuildSettings();
            RunAll();
            CaptureLast();
        }

        [MenuItem("Tools/Don't Call Me/Story/1. Configure Textures")]
        public static void ConfigureTextures()
        {
            AssetDatabase.Refresh();
            foreach (string guid in AssetDatabase.FindAssets("t:Texture2D", new[] { TextureDir }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                string name = Path.GetFileNameWithoutExtension(path);
                bool tiles = Tiling.Contains(name);
                var importer = (TextureImporter)AssetImporter.GetAtPath(path);
                importer.textureType = TextureImporterType.Default;
                importer.sRGBTexture = true;
                importer.npotScale = TextureImporterNPOTScale.None;
                importer.alphaSource = TextureImporterAlphaSource.None;
                importer.wrapMode = tiles ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
                importer.mipmapEnabled = true;
                importer.filterMode = FilterMode.Trilinear;
                importer.anisoLevel = tiles ? 8 : 4;
                // The passengers, the people at the station and those in the booths wear plain colours and are seen from behind or afar.
                importer.maxTextureSize = name is "T_St_P_riders" or "T_St_P_crowd" or "T_St_P_deskers" ? 512 : 2048;
                importer.textureCompression = TextureImporterCompression.CompressedHQ;
                importer.SaveAndReimport();
            }
        }

        static string ModelPath(string set) => $"{ModelDir}/SM_St_{set}.fbx";
        static string PersonPath(string person) => ModelPath("P_" + person);
        static string PrefabPath(string set) => $"{PrefabDir}/PF_St_{set}.prefab";

        static Material FindMaterial(string name) =>
            AssetDatabase.LoadAssetAtPath<Material>($"{(name.StartsWith("M_St_") ? MaterialDir : RoomArt.MaterialDir)}/{name}.mat");

        [MenuItem("Tools/Don't Call Me/Story/2. Build Materials")]
        public static void BuildMaterials()
        {
            RoomArt.EnsureFolder(MaterialDir);
            var list = JsonUtility.FromJson<RoomArt.MaterialList>(File.ReadAllText(Path.Combine(ProjectRoot, MaterialsJson)));
            var toon = Shader.Find("DontCallMe/Toon");
            var glass = Shader.Find("DontCallMe/ToonGlass");
            var backdrop = Shader.Find("DontCallMe/Backdrop");
            // The sets borrow the bedroom's materials; their outline ids are taken.
            var taken = new HashSet<int>();
            foreach (string set in Sets)
                foreach (string name in RoomArt.MaterialNames(ModelPath(set)).Where(n => !n.StartsWith("M_St_")))
                {
                    var mat = FindMaterial(name);
                    if (mat != null && mat.HasFloat("_InkId"))
                        taken.Add(Mathf.RoundToInt(mat.GetFloat("_InkId") * 127f));
                }
            int id = 127;
            foreach (var spec in list.materials)
            {
                var shader = spec.shader == "glass" ? glass : spec.shader == "backdrop" ? backdrop : toon;
                string path = $"{MaterialDir}/{spec.name}.mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (mat == null)
                {
                    mat = new Material(shader);
                    AssetDatabase.CreateAsset(mat, path);
                }
                mat.shader = shader;
                if (shader == glass)
                    RoomArt.ApplyGlass(mat, spec);
                else if (shader == backdrop)
                    RoomArt.ApplyBackdrop(mat, spec);
                else
                {
                    RoomArt.ApplyToon(mat, spec);
                    // There are more materials than numbers: the last sets' share theirs with the first ones', which are
                    // never in one picture with them.
                    do
                        id = id > 6 ? id - 1 : 126;
                    while (taken.Contains(id));
                    mat.SetFloat("_InkId", id / 127f);
                }
                // The late sky is the right half of the sky painting.
                if (spec.name == "M_St_SkyDay" || spec.name == "M_St_SkyLate")
                {
                    mat.SetTextureScale("_BaseMap", new Vector2(0.5f, 1f));
                    mat.SetTextureOffset("_BaseMap", new Vector2(spec.name == "M_St_SkyLate" ? 0.5f : 0f, 0f));
                }
                EditorUtility.SetDirty(mat);
            }
            BuildPeopleMaterials(toon);
            AssetDatabase.SaveAssets();
            Debug.Log($"[StoryPipeline] {list.materials.Length} materials; the last outline id is {id} ({taken.Count} are the bedroom's)");
        }

        /// <summary>
        /// The people's: one picture each (Tools/ArtGen/story_faces.py), worn by the body, the face and the hair, which
        /// differ in how far out they read shadows. The pieces are told apart by the numbers in UV1.
        /// </summary>
        static void BuildPeopleMaterials(Shader toon)
        {
            foreach (string name in People.SelectMany(p => RoomArt.MaterialNames(PersonPath(p))).Where(n => n.StartsWith("M_St_P_")).Distinct())
            {
                string path = $"{MaterialDir}/{name}.mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (mat == null)
                {
                    mat = new Material(toon);
                    AssetDatabase.CreateAsset(mat, path);
                }
                // M_St_P_<picture>_<part>
                string[] words = name.Split('_');
                string part = words.Length > 4 ? words[4] : "Body";
                var picture = AssetDatabase.LoadAssetAtPath<Texture2D>($"{TextureDir}/T_St_P_{words[3]}.png");
                mat.shader = toon;
                mat.SetTexture("_BaseMap", picture);
                mat.SetFloat("_HatchStrength", 0f);
                mat.SetFloat("_DetailStrength", 0f);
                // The back of a hand lies flat under the lamp: without this a vein throws a blot of shade.
                mat.SetFloat("_LightThreshold", words[3] == "wrist" ? -0.2f : 0f);
                mat.SetFloat("_LightSoftness", 0.03f);
                mat.SetFloat("_Cull", (float)CullMode.Back);
                mat.SetFloat("_PartIds", 1f);
                mat.SetFloat("_InkId", 40f / 127f);
                mat.SetFloat("_ShadowLift", words[3] == "wrist" ? 0.45f : part == "Face" ? 0.12f : part == "Hair" ? 0.05f : 0.004f);
                mat.SetFloat("_LightLimit", part == "Face" ? 0.92f : 1.25f);
                // The neck, under the chin, is the face's skin and stays close to it.
                mat.SetFloat("_ShadeFloor", part == "Face" ? 0.5f : 0f);
                mat.SetTexture("_EmissionMap", null);
                mat.SetColor("_EmissionColor", Color.black);
                mat.enableInstancing = true;
                EditorUtility.SetDirty(mat);
            }
        }

        [MenuItem("Tools/Don't Call Me/Story/3. Import Sets")]
        public static void ImportModels()
        {
            foreach (string set in Sets)
                RoomArt.ImportModel(ModelPath(set), FindMaterial);
            foreach (string person in People)
                RoomArt.ImportModel(PersonPath(person), FindMaterial);
        }

        [MenuItem("Tools/Don't Call Me/Story/4. Build Set Prefabs")]
        public static void BuildPrefabs()
        {
            RoomArt.EnsureFolder(PrefabDir);
            foreach (string set in Sets)
            {
                var instance = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(ModelPath(set)));
                try
                {
                    foreach (var renderer in instance.GetComponentsInChildren<MeshRenderer>(true))
                    {
                        bool noShadow = renderer.sharedMaterials.Any(m => m != null && (m.shader.name == "DontCallMe/ToonGlass" || m.shader.name == "DontCallMe/Backdrop"));
                        renderer.shadowCastingMode = noShadow ? ShadowCastingMode.Off : ShadowCastingMode.On;
                        renderer.receiveShadows = true;
                        renderer.lightProbeUsage = LightProbeUsage.Off;
                        renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
                        bool moving = renderer.GetComponentsInParent<Transform>(true).Any(Moves);
                        GameObjectUtility.SetStaticEditorFlags(renderer.gameObject, moving ? 0 : StaticEditorFlags.BatchingStatic);
                    }
                    AddLights(set, instance.transform);
                    if (set == "Home")
                        AddSnow(instance.transform);
                    if (set == "Bus")
                        AddPassengers(instance.transform);
                    if (set == "Station")
                        AddCrowd(instance.transform);
                    if (set == "Floor")
                        AddCallers(instance.transform);
                    foreach (var t in instance.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("PROP_")).ToList())
                        MakeProp(t.gameObject);
                    MergePipeline.Fill(instance, Moves, Hour);
                    PrefabUtility.SaveAsPrefabAsset(instance, PrefabPath(set));
                }
                finally
                {
                    Object.DestroyImmediate(instance);
                }
            }
        }

        /// <summary>Lists the sets' still parts again, in the prefabs as they are.</summary>
        internal static void RefreshStills()
        {
            foreach (string set in Sets)
            {
                RoomArt.MakeReadable(ModelPath(set));
                MergePipeline.Refresh(PrefabPath(set), go => MergePipeline.Fill(go, Moves, Hour));
            }
        }

        static Light Point(Transform parent, string name, Vector3 blender, Color color, float intensity, float range)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.position = RoomArt.FromBlender(blender);
            var light = go.AddComponent<Light>();
            light.type = LightType.Point;
            light.color = color;
            light.intensity = intensity;
            light.range = range;
            light.shadows = LightShadows.None;
            return light;
        }

        static void AddLights(string set, Transform root)
        {
            var warm = new Color(1f, 0.8f, 0.52f);
            var white = new Color(0.94f, 0.98f, 1f);
            switch (set)
            {
                case "Home":
                    Point(root, "DAY_LampLight", new Vector3(0.27f, 0.42f, 1.5f), warm, 0.3f, 4.5f);
                    // At night the lamp is the only light: a cone under its shade, with shadows, and a weak glow around it.
                    var lamp = Point(root, "NIGHT_LampLight", new Vector3(0.27f, 0.42f, 1.86f), new Color(1f, 0.76f, 0.46f), 2.1f, 5f);
                    lamp.type = LightType.Spot;
                    lamp.spotAngle = 138f;
                    lamp.innerSpotAngle = 120f;
                    lamp.transform.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
                    lamp.shadows = LightShadows.Soft;
                    lamp.shadowStrength = 1f;
                    // The only one with shadows in this room, so it takes the whole of their map: its cone is wide,
                    // and their edges lie on the floor and on Mom right in front of the player.
                    var data = new SerializedObject(lamp.gameObject.AddComponent<UniversalAdditionalLightData>());
                    data.FindProperty("m_AdditionalLightsShadowResolutionTier").intValue = UniversalAdditionalLightData.AdditionalLightsShadowResolutionTierCustom;
                    data.ApplyModifiedPropertiesWithoutUndo();
                    var own = new SerializedObject(lamp);
                    own.FindProperty("m_Shadows.m_Resolution").intValue = 2048;
                    own.ApplyModifiedPropertiesWithoutUndo();
                    Point(root, "NIGHT_LampGlow", new Vector3(0.27f, 0.42f, 1.75f), warm, 0.22f, 4.5f);
                    // The phone on Doyun's quilt: a small pool of light, and a weaker one around it. They go with it
                    // when he picks it up.
                    var phone = root.GetComponentsInChildren<Transform>(true).First(t => t.name == "NIGHT_Phone");
                    Point(phone, "NIGHT_PhoneLight", new Vector3(-3.6f, -0.8f, 0.3f), new Color(0.62f, 0.8f, 1f), 0.6f, 0.2f);
                    Point(phone, "NIGHT_PhoneGlow", new Vector3(-3.6f, -0.8f, 0.3f), new Color(0.5f, 0.66f, 1f), 0.42f, 0.32f);
                    // Dark until StoryStage wants them. The landing's cold light falls in through the front door, as wide as the
                    // door itself; the one over the entry sees whoever comes in; the ambulance's comes up to the kitchen window.
                    var landing = Point(root, "NIGHT_LandingLight", new Vector3(3.15f, -0.93f, 2.05f), new Color(0.62f, 0.76f, 1f), 0f, 5.5f);
                    landing.type = LightType.Spot;
                    landing.spotAngle = 40f;
                    landing.innerSpotAngle = 34f;
                    landing.transform.rotation = Quaternion.LookRotation(RoomArt.FromBlender(new Vector3(0.75f, -0.9f, 0f)) - landing.transform.position);
                    var entry = Point(root, "NIGHT_EntryLight", new Vector3(1.24f, -0.93f, 2.24f), new Color(1f, 0.9f, 0.74f), 0f, 3.2f);
                    entry.type = LightType.Spot;
                    entry.spotAngle = 62f;
                    entry.innerSpotAngle = 44f;
                    entry.transform.rotation = Quaternion.LookRotation(RoomArt.FromBlender(new Vector3(1.52f, -0.93f, 0f)) - entry.transform.position);
                    // What falls out of the flat on somebody who stands before the open door.
                    var guest = Point(root, "NIGHT_GuestLight", new Vector3(1.42f, -0.93f, 1.95f), new Color(1f, 0.86f, 0.64f), 0f, 3f);
                    guest.type = LightType.Spot;
                    guest.spotAngle = 64f;
                    guest.innerSpotAngle = 40f;
                    guest.transform.rotation = Quaternion.LookRotation(RoomArt.FromBlender(new Vector3(2.35f, -0.93f, 1.2f)) - guest.transform.position);
                    Point(root, "NIGHT_SirenLight", new Vector3(-0.36f, 1.45f, 1.7f), new Color(1f, 0.16f, 0.12f), 0f, 4.2f);
                    break;
                case "Plant":
                    Point(root, "LATE_TubeLight", new Vector3(0.7f, 0f, 3.1f), white, 1.6f, 6f);
                    break;
                case "Bus":
                    for (int i = 0; i < 3; i++)
                        Point(root, "Bus_Light" + i, new Vector3(-0.6f + i * 2.4f, 0f, 2.02f), new Color(1f, 0.95f, 0.84f), 1.25f, 3.6f);
                    break;
                case "Motel":
                    // Two of the corridor's three lamps work.
                    Point(root, "Corr_Glow0", new Vector3(-3.6f, 0f, 2.05f), warm, 1f, 4.2f);
                    Point(root, "Corr_Glow1", new Vector3(2.4f, 0f, 2.05f), warm, 1f, 4.2f);
                    Point(root, "R304_Glow", new Vector3(0.2f, 2.6f, 2.0f), warm, 0.95f, 4.1f);
                    Point(root, "R304_BedGlow", new Vector3(-1.35f, 1.45f, 1.05f), new Color(1f, 0.66f, 0.36f), 0.7f, 1.7f);
                    Point(root, "R305_Glow", new Vector3(3.43f, 1.75f, 1.9f), warm, 0.9f, 1.8f);
                    Point(root, "Lobby_Glow0", new Vector3(-0.7f, -6.6f, 2.2f), warm, 0.9f, 3.4f);
                    Point(root, "Lobby_Glow1", new Vector3(1.3f, -6.0f, 2.2f), warm, 0.6f, 2.8f);
                    Point(root, "NIGHT_NeonGlow", new Vector3(1.7f, -6.55f, 1.7f), new Color(1f, 0.3f, 0.36f), 0.5f, 2.2f);
                    break;
                case "Hospital":
                    // Every other lamp is off for the night, and one is left on beside Mom.
                    Point(root, "Hosp_Glow0", new Vector3(-0.6f, -0.1f, 2.25f), white, 1f, 7.5f);
                    Point(root, "Hosp_Glow1", new Vector3(4.0f, -0.1f, 2.25f), white, 0.6f, 3.4f);
                    Point(root, "Ward_Glow", new Vector3(-1.2f, 3.2f, 1.25f), warm, 0.8f, 3.6f);
                    break;
                case "Car":
                    // The winter day through the windscreen, on her face and on what lies between the seats.
                    Point(root, "DAY_CarGlow", new Vector3(0.62f, 0f, 1.28f), new Color(0.93f, 0.96f, 1f), 0.5f, 1.7f);
                    // By night the instruments light her hands from below, and a street lamp her face.
                    Point(root, "NIGHT_DashGlow", new Vector3(0.66f, 0.3f, 0.98f), new Color(0.56f, 0.74f, 1f), 0.5f, 1.1f);
                    Point(root, "NIGHT_LampGlow", new Vector3(0.5f, 0.05f, 1.36f), new Color(1f, 0.82f, 0.56f), 0.5f, 1.8f);
                    break;
                case "Station":
                    // The hall's tubes, over the lockers, the middle and the gates, and the lamp behind the police window.
                    foreach (var (name, x, y) in new[] { ("West", -3.6f, 1.2f), ("Middle", 0.8f, 0.6f), ("East", 5f, 0.2f) })
                        Point(root, "Hall_Glow" + name, new Vector3(x, y, 3.3f), white, 1.1f, 6.5f);
                    Point(root, "Hall_GlowPhones", new Vector3(1.74f, -3.1f, 2.3f), warm, 0.5f, 2.2f);
                    break;
                case "Floor":
                    // The tubes over the booths and the break corner, the lamp on the team leader's desk, and the ring light before the bare wall.
                    for (int i = 0; i < 6; i++)
                        Point(root, "DAY_FloorGlow" + i, new Vector3((i % 3 - 1) * 3.3f, i < 3 ? -1.75f : 1.75f, 2.2f), new Color(0.96f, 1f, 0.93f), 0.5f, 8f);
                    Point(root, "DAY_JangGlow", new Vector3(3.6f, -1.84f, 1.1f), warm, 0.55f, 1.3f);
                    Point(root, "DAY_RingGlow", new Vector3(0.6f, 2.5f, 1.5f), new Color(1f, 0.96f, 0.86f), 0.6f, 1.7f);
                    // Cleared out: two tubes, one of them over the new one's desk, and the city in the window without its newspaper.
                    Point(root, "NIGHT_FloorGlow", new Vector3(0.9f, -0.7f, 2.2f), new Color(0.84f, 0.95f, 1f), 1.15f, 5.2f);
                    Point(root, "NIGHT_DeskGlow", new Vector3(-1.35f, -1.5f, 2.1f), new Color(0.84f, 0.95f, 1f), 0.8f, 3.6f);
                    Point(root, "NIGHT_WindowGlow", new Vector3(-4.3f, -1.3f, 1.5f), new Color(0.5f, 0.62f, 1f), 0.6f, 3f);
                    // A year later: morning in the windows, and light from both sides of the room.
                    for (int i = 0; i < 4; i++)
                        Point(root, "LATE_FloorGlow" + i, new Vector3(i % 2 == 0 ? -2.4f : 1.8f, i < 2 ? -1.6f : 1.6f, 2.25f), new Color(1f, 0.97f, 0.9f), 0.55f, 6f);
                    Point(root, "LATE_WindowSun", new Vector3(-4.2f, -1.3f, 1.7f), new Color(1f, 0.9f, 0.7f), 0.8f, 4f);
                    break;
                case "Break":
                    // The one tube that is still on, over the table, and a little of it before the lockers.
                    Point(root, "NIGHT_TableTube", new Vector3(0.1f, 0.1f, 2.1f), white, 1.1f, 4.2f);
                    Point(root, "NIGHT_LockerTube", new Vector3(1.0f, -0.7f, 2.1f), white, 0.5f, 3f);
                    break;
                case "Centre":
                    // The floor lamp, the lamp on her desk, the bulb in the store, and the corridor's tube behind the door.
                    Point(root, "Centre_FloorLamp", new Vector3(-1.1f, 1.45f, 1.62f), warm, 1.1f, 4.4f);
                    Point(root, "Centre_TableGlow", new Vector3(0.1f, 0.1f, 1.7f), warm, 0.55f, 3.2f);
                    Point(root, "Centre_DeskLamp", new Vector3(2.0f, 1.25f, 1.12f), warm, 0.6f, 1.7f);
                    Point(root, "Centre_StoreBulb", new Vector3(3.0f, -0.55f, 2.05f), new Color(1f, 0.9f, 0.7f), 0.8f, 2f);
                    Point(root, "Centre_Corridor", new Vector3(-1.6f, -2.7f, 2.1f), white, 0.7f, 2.2f);
                    break;
                case "Pasta":
                    // A lamp over each table, and the candle between them.
                    Point(root, "Pasta_Table", new Vector3(-1.15f, 0.45f, 1.75f), warm, 0.9f, 3f);
                    Point(root, "Pasta_Back", new Vector3(0.9f, 1.0f, 1.8f), warm, 0.8f, 3.4f);
                    Point(root, "Pasta_Candle", new Vector3(-1.3f, 0.46f, 0.98f), new Color(1f, 0.7f, 0.36f), 0.5f, 1.1f);
                    break;
                case "Street":
                    // Two street lamps, the restaurant's windows and bulbs, and the tube on the Hanil Building's stairs.
                    Point(root, "Lane_LampHanil", new Vector3(-3f, 1.6f, 4.2f), new Color(1f, 0.84f, 0.56f), 1.5f, 6.5f);
                    Point(root, "Lane_LampEast", new Vector3(3.35f, -1.6f, 4.2f), new Color(1f, 0.84f, 0.56f), 1.5f, 6.5f);
                    Point(root, "Lane_Pasta", new Vector3(-0.1f, -1.7f, 2.5f), new Color(1f, 0.76f, 0.44f), 1.1f, 4.4f);
                    Point(root, "Lane_Stairs", new Vector3(0f, 3.1f, 2.1f), new Color(0.8f, 0.95f, 0.88f), 0.7f, 2.6f);
                    // Its tail lights go with the van.
                    var van = root.GetComponentsInChildren<Transform>(true).First(t => t.name == "NIGHT_Van");
                    Point(van, "NIGHT_VanGlow", new Vector3(1.9f, 1.35f, 0.42f), new Color(1f, 0.24f, 0.16f), 0.5f, 1.3f);
                    // Under the awning: whoever loads the van stands in it.
                    Point(root, "NIGHT_DoorGlow", new Vector3(0.9f, 1.9f, 2.9f), new Color(1f, 0.9f, 0.72f), 0.85f, 4f);
                    break;
            }
        }

        /// <summary>The snow of the night, between the two windows of the flat and what they look out on.</summary>
        static void AddSnow(Transform root)
        {
            // The middle of the window, from Blender: the brothers' looks south, the kitchen's north.
            foreach (var (window, x, y, z, outward) in new[] { ("Room", -2.95f, 1.425f, -1.75f, -1f), ("Kitchen", -0.36f, 1.53f, 1.75f, 1f) })
            {
                Sheet(window + "_Near", new Vector3(x, y, z + outward * 0.22f), new Vector2(1.7f, 1.5f), 0.15f, 0.0085f, 0.25f, 0.42f, 0.95f);
                Sheet(window + "_Middle", new Vector3(x, y, z + outward * 0.5f), new Vector2(2.2f, 1.9f), 0.12f, 0.0066f, 0.21f, 0.5f, 0.85f);
                Sheet(window + "_Far", new Vector3(x, y, z + outward * 0.85f), new Vector2(2.6f, 1.95f), 0.1f, 0.0052f, 0.17f, 0.55f, 0.7f);
            }
            // Past the front door: over the wall of the landing, and a little that the wind blows in over it.
            Sheet("Door_Near", new Vector3(2.35f, 1.15f, -0.93f), new Vector2(2.6f, 2.4f), 0.15f, 0.0085f, 0.25f, 0.42f, 0.95f, 90f);
            Sheet("Door_Middle", new Vector3(3.55f, 1.4f, -0.93f), new Vector2(4.2f, 2.4f), 0.12f, 0.0066f, 0.21f, 0.5f, 0.85f, 90f);
            Sheet("Door_Far", new Vector3(4.1f, 1.4f, -0.93f), new Vector2(4.6f, 2.8f), 0.1f, 0.0052f, 0.17f, 0.55f, 0.7f, 90f);

            void Sheet(string name, Vector3 at, Vector2 size, float cell, float radius, float speed, float amount, float alpha, float turned = 0f)
            {
                string depth = name.Substring(name.IndexOf('_') + 1);
                string path = $"{MaterialDir}/M_St_Snow{depth}.mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (mat == null)
                {
                    mat = new Material(Shader.Find("DontCallMe/Snow"));
                    AssetDatabase.CreateAsset(mat, path);
                }
                mat.SetColor("_BaseColor", new Color(0.9f, 0.94f, 1f, alpha));
                mat.SetFloat("_Cell", cell);
                mat.SetFloat("_Radius", radius);
                mat.SetFloat("_Speed", speed);
                mat.SetFloat("_Amount", amount);
                EditorUtility.SetDirty(mat);
                var go = GameObject.CreatePrimitive(PrimitiveType.Quad);
                go.name = "NIGHT_Snow" + name;
                Object.DestroyImmediate(go.GetComponent<Collider>());
                go.transform.SetPositionAndRotation(at, Quaternion.Euler(0f, turned, 0f));
                go.transform.localScale = new Vector3(size.x, size.y, 1f);
                go.transform.SetParent(root, true);
                var r = go.GetComponent<MeshRenderer>();
                r.sharedMaterial = mat;
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.receiveShadows = false;
                r.lightProbeUsage = LightProbeUsage.Off;
                r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            }
        }

        /// <summary>
        /// A person's model inside an object of its own (the imported root keeps the turn from Blender's axes), casting
        /// and taking shadows like everything else in the room.
        /// </summary>
        static GameObject Person(string person, Transform parent)
        {
            var go = new GameObject("Person_" + person);
            go.transform.SetParent(parent, false);
            var model = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PersonPath(person)));
            model.transform.SetParent(go.transform, false);
            foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
            {
                r.shadowCastingMode = ShadowCastingMode.On;
                r.receiveShadows = true;
                r.lightProbeUsage = LightProbeUsage.Off;
                r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            }
            return go;
        }

        /// <summary>Three people on the bus, seen from behind, in the seats marked for them.</summary>
        static void AddPassengers(Transform bus)
        {
            // Made upright in the world first: the bus's own root keeps the turn from Blender's axes.
            var all = Person("riders", null);
            PrefabUtility.UnpackPrefabInstance(all.transform.GetChild(0).gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            foreach (string key in new[] { "a", "b", "c" })
            {
                var mark = bus.GetComponentsInChildren<Transform>(true).First(t => t.name == "MARK_pass_" + key);
                var p = all.GetComponentsInChildren<Transform>(true).First(t => t.name == "Rider_" + key);
                p.name = "Passenger_" + key;
                // They sit with their backs to the seat and look to the front of the bus.
                p.SetPositionAndRotation(new Vector3(mark.position.x, 0f, mark.position.z), Quaternion.Euler(0f, -90f, 0f) * p.rotation);
                p.SetParent(bus, true);
            }
            Object.DestroyImmediate(all);
        }

        /// <summary>The people who wait at the station: most of them look at the board over the gates.</summary>
        static void AddCrowd(Transform station)
        {
            var all = Person("crowd", null);
            PrefabUtility.UnpackPrefabInstance(all.transform.GetChild(0).gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            foreach (var (key, facing) in new[] { ("a", -90f), ("b", -90f), ("c", 0f), ("d", -90f), ("e", -70f), ("f", 180f) })
            {
                var mark = station.GetComponentsInChildren<Transform>(true).First(t => t.name == "MARK_crowd_" + key);
                var p = all.GetComponentsInChildren<Transform>(true).First(t => t.name == "Crowd_" + key);
                p.SetPositionAndRotation(new Vector3(mark.position.x, 0f, mark.position.z), Quaternion.Euler(0f, facing, 0f) * p.rotation);
                p.SetParent(station, true);
            }
            Object.DestroyImmediate(all);
        }

        /// <summary>The three who talk in the other booths: one looks north, the two behind the partition south.</summary>
        static void AddCallers(Transform office)
        {
            var all = Person("deskers", null);
            PrefabUtility.UnpackPrefabInstance(all.transform.GetChild(0).gameObject, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
            foreach (var (key, facing) in new[] { ("a", 180f), ("b", 0f), ("c", 0f) })
            {
                var mark = office.GetComponentsInChildren<Transform>(true).First(t => t.name == "MARK_desk_" + key);
                var p = all.GetComponentsInChildren<Transform>(true).First(t => t.name == "Desk_" + key);
                // Shown by day only: at twenty past nine the chairs are empty.
                var seat = new GameObject("DAY_Caller_" + key).transform;
                p.name = "Caller_" + key;
                p.SetPositionAndRotation(new Vector3(mark.position.x, 0f, mark.position.z), Quaternion.Euler(0f, facing, 0f) * p.rotation);
                p.SetParent(seat, true);
                seat.SetParent(office, true);
            }
            Object.DestroyImmediate(all);
        }

        static void MakeProp(GameObject go)
        {
            var filters = go.GetComponentsInChildren<MeshFilter>(true);
            var bounds = new Bounds();
            bool any = false;
            var toLocal = go.transform.worldToLocalMatrix;
            foreach (var f in filters)
            {
                var m = toLocal * f.transform.localToWorldMatrix;
                var b = f.sharedMesh.bounds;
                for (int i = 0; i < 8; i++)
                {
                    var p = m.MultiplyPoint3x4(b.center + Vector3.Scale(b.extents, new Vector3((i & 1) * 2 - 1, ((i >> 1) & 1) * 2 - 1, ((i >> 2) & 1) * 2 - 1)));
                    if (any)
                        bounds.Encapsulate(p);
                    else
                        bounds = new Bounds(p, Vector3.zero);
                    any = true;
                }
            }
            // Small things: a generous box, so the cursor finds them.
            var box = go.AddComponent<BoxCollider>();
            var pad = go.transform.InverseTransformVector(Vector3.one * 0.05f);
            box.center = bounds.center;
            box.size = bounds.size + new Vector3(Mathf.Abs(pad.x), Mathf.Abs(pad.y), Mathf.Abs(pad.z));
            var prop = go.AddComponent<StoryProp>();
            var so = new SerializedObject(prop);
            so.FindProperty("hit").objectReferenceValue = box;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- voices

        [System.Serializable]
        class VoiceFile
        {
            public string voice;
            public string text;
            public string file;
        }

        /// <summary>
        /// Lists what is said in the Story's calls, in both languages, for tools/voices.py. (What people say face to
        /// face in the rooms, that script reads out of StoryDirector's files.)
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Story/Export Voice Lines")]
        public static void ExportVoiceLines()
        {
            var spoken = new List<(string voice, string text)>();
            var before = Loc.Current;
            foreach (var lang in new[] { Lang.En, Lang.Ko })
            {
                Loc.Use(lang);
                spoken.AddRange(StoryContent.Calls().Concat(StoryContent.Calls2()).Concat(StoryContent.Calls3()).Concat(StoryContent.Calls4()).Concat(StoryContent.Calls5()).Concat(StoryContent.Calls6()).SelectMany(call => call.SpokenLines()));
            }
            Loc.Use(before);
            AudioPipeline.WriteLines(VoiceLines, spoken);
        }

        /// <summary>
        /// Packs the Story's voice clips (Prototypes/Story/voices, made by tools/voices.py there) for the game and
        /// lists them in a bank of their own: the days' bank stays as it is.
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Story/5. Pack Voices")]
        public static void PackVoices()
        {
            var files = ReadManifest(File.ReadAllText(Path.Combine(ProjectRoot, VoiceSource, "manifest.json")));
            VoicePacker.Pack(VoiceBankPath, files.OrderBy(f => f.voice).ThenBy(f => f.text).Select(f => (f.voice, f.text, $"{VoiceSource}/{f.file}")));
        }

        /// <summary>{"voice|text": "voices/file.mp3"}, as tools/voices.py writes it (JsonUtility reads no maps).</summary>
        static List<VoiceFile> ReadManifest(string json)
        {
            var list = new List<VoiceFile>();
            foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(json, "\"((?:[^\"\\\\]|\\\\.)*)\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\""))
            {
                string key = System.Text.RegularExpressions.Regex.Unescape(m.Groups[1].Value);
                int bar = key.IndexOf('|');
                list.Add(new VoiceFile { voice = key.Substring(0, bar), text = key.Substring(bar + 1), file = Path.GetFileName(m.Groups[2].Value) });
            }
            return list;
        }

        // ---------------------------------------------------------------- the scene

        [MenuItem("Tools/Don't Call Me/Story/6. Build Story Scene")]
        public static void BuildScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var stageGo = new GameObject("Stage");
            var stage = stageGo.AddComponent<StoryStage>();
            var sso = new SerializedObject(stage);
            foreach (var (field, set) in new[] { ("home", "Home"), ("plant", "Plant"), ("breakRoom", "Break"), ("bus", "Bus"), ("motel", "Motel"), ("hospital", "Hospital"), ("car", "Car"), ("station", "Station"), ("floor", "Floor"), ("lane", "Street"), ("centre", "Centre"), ("pasta", "Pasta") })
            {
                var go = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath(set)));
                go.name = "Set_" + set;
                go.transform.SetParent(stageGo.transform, false);
                go.SetActive(set == "Home");
                sso.FindProperty(field).objectReferenceValue = go;
            }

            var lighting = new GameObject("Lighting");
            var sunGo = new GameObject("Sun");
            sunGo.transform.SetParent(lighting.transform);
            var sun = sunGo.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 1f;
            sun.shadowBias = 0.02f;
            sun.shadowNormalBias = 0.2f;
            RenderSettings.sun = sun;
            var fill = new GameObject("Fill");
            fill.transform.SetParent(lighting.transform);
            var look = fill.AddComponent<DCMLook>();
            var street = Point(lighting.transform, "StreetLight", new Vector3(8f, 1.9f, 1.9f), new Color(1f, 0.72f, 0.4f), 3f, 4.5f);
            street.enabled = false;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientIntensity = 1f;
            RenderSettings.skybox = null;
            RenderSettings.fog = false;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            RenderSettings.reflectionIntensity = 0f;
            var volumeGo = new GameObject("PostFX");
            volumeGo.transform.SetParent(lighting.transform);
            var volume = volumeGo.AddComponent<Volume>();
            volume.isGlobal = true;
            // The bedroom's grade, as it is: building it again would only rewrite the file.
            volume.sharedProfile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(RoomArt.VolumeProfilePath);

            var cam = RoomArt.BuildShowCamera("StoryCamera", new Vector3(-1f, -0.72f, 1.55f), new Vector3(0.27f, 0.42f, 0.8f), 62f);
            var view = cam.gameObject.AddComponent<StoryCamera>();

            var cast = new GameObject("Cast");
            var actors = new List<StoryActor>();
            foreach (string key in new[] { "siwoo", "mom", "oh", "taemin", "arin", "arin_door", "arin_out", "hayoung", "boy", "mom_seat", "arin_seat", "seo_seat", "siwoo_out", "lee", "ryu", "jang", "cha_seat", "seo_stand", "seo_chair", "taemin_out", "taemin_seat", "arin_table", "hayoung_year" })
            {
                var go = new GameObject("Actor_" + key);
                go.transform.SetParent(cast.transform);
                var model = Person(key, go.transform);
                var head = model.GetComponentsInChildren<Transform>(true).First(t => t.name == "Head");
                var actor = go.AddComponent<StoryActor>();
                var so = new SerializedObject(actor);
                so.FindProperty("key").stringValue = key;
                so.FindProperty("model").objectReferenceValue = model.transform;
                so.FindProperty("head").objectReferenceValue = head;
                so.FindProperty("headAhead").quaternionValue = head.rotation;
                so.FindProperty("face").objectReferenceValue = model.GetComponentsInChildren<Renderer>(true).First(r => r.name == "Face");
                so.FindProperty("faceHeight").floatValue = head.position.y + 0.06f;
                var frames = so.FindProperty("frames");
                frames.arraySize = FaceFrames.Length;
                for (int i = 0; i < FaceFrames.Length; i++)
                    frames.GetArrayElementAtIndex(i).vector2Value = FaceFrames[i];
                // Long hair would go through the shoulders, and she keeps an eye on Mom.
                so.FindProperty("headTurn").floatValue = key == "arin_seat" || key.StartsWith("seo") ? 24f : key.StartsWith("arin") || key.StartsWith("hayoung") ? 14f : key.StartsWith("mom") ? 24f : 30f;
                so.FindProperty("rest").vector2Value = key == "arin" ? new Vector2(5f, 15f) : key == "mom_seat" ? new Vector2(0f, 14f) : Vector2.zero;
                so.ApplyModifiedPropertiesWithoutUndo();
                go.SetActive(false);
                actors.Add(actor);
            }
            var down = Person("mom_down", cast.transform);
            down.name = "Mom_Down";
            down.SetActive(false);
            // His arm throws no shadow: it is only there while he looks at it.
            var wrist = Person("wrist", cast.transform);
            wrist.name = "Wrist";
            foreach (var part in wrist.GetComponentsInChildren<Renderer>(true))
                part.shadowCastingMode = ShadowCastingMode.Off;
            wrist.SetActive(false);

            sso.FindProperty("sun").objectReferenceValue = sun;
            sso.FindProperty("look").objectReferenceValue = look;
            sso.FindProperty("view").objectReferenceValue = view;
            sso.FindProperty("street").objectReferenceValue = street;
            var list = sso.FindProperty("actors");
            list.arraySize = actors.Count;
            for (int i = 0; i < actors.Count; i++)
                list.GetArrayElementAtIndex(i).objectReferenceValue = actors[i];
            sso.FindProperty("momDown").objectReferenceValue = down;
            sso.FindProperty("wrist").objectReferenceValue = wrist;
            sso.FindProperty("cityMorning").objectReferenceValue = FindMaterial("M_St_CityMorning");
            sso.FindProperty("roadMorning").objectReferenceValue = FindMaterial("M_St_RoadMorning");
            sso.FindProperty("cityDusk").objectReferenceValue = FindMaterial("M_St_CityDusk");
            sso.FindProperty("roadDusk").objectReferenceValue = FindMaterial("M_St_RoadDusk");
            sso.FindProperty("carCityNight").objectReferenceValue = FindMaterial("M_St_CarCityNight");
            sso.FindProperty("carRoadNight").objectReferenceValue = FindMaterial("M_St_CarRoadNight");
            sso.ApplyModifiedPropertiesWithoutUndo();

            // Mom lies on the floor across the way to the door, her head just out of the table's shadow and her feet
            // short of the shoe cabinet.
            stage.Prepare();
            down.transform.SetPositionAndRotation(stage.Mark("mom_down"), Quaternion.Euler(0f, 30f, 0f));

            BuildUi(stage);
            stage.Go(StoryPlace.Home);
            EditorSceneManager.SaveScene(scene, ScenePath);
            var scenes = EditorBuildSettings.scenes.ToList();
            if (scenes.All(s => s.path != ScenePath))
            {
                scenes.Add(new EditorBuildSettingsScene(ScenePath, true));
                EditorBuildSettings.scenes = scenes.ToArray();
            }
            Debug.Log("[StoryPipeline] Story scene built");
        }

        static void BuildUi(StoryStage stage)
        {
            var es = new GameObject("EventSystem");
            es.AddComponent<EventSystem>();
            var module = es.AddComponent<InputSystemUIInputModule>();
            var actions = AssetDatabase.LoadAssetAtPath<InputActionAsset>(UIPipeline.InputActionsPath);
            if (actions != null)
                module.actionsAsset = actions;

            var flow = new GameObject("Flow");
            var director = flow.AddComponent<CallDirector>();
            var story = flow.AddComponent<StoryDirector>();
            var music = flow.AddComponent<MusicPlayer>();
            var mso = new SerializedObject(music);
            mso.FindProperty("playOnStart").boolValue = false;
            mso.FindProperty("level").floatValue = 0.6f;
            mso.ApplyModifiedPropertiesWithoutUndo();

            var uiGo = new GameObject("GameUI");
            var doc = uiGo.AddComponent<UIDocument>();
            doc.panelSettings = AssetDatabase.LoadAssetAtPath<PanelSettings>(UIPipeline.PanelSettingsPath);
            uiGo.AddComponent<Sfx>();
            var ui = uiGo.AddComponent<UIManager>();
            var so = new SerializedObject(ui);
            so.FindProperty("skin").objectReferenceValue = AssetDatabase.LoadAssetAtPath<UISkin>(UIPipeline.SkinPath);
            so.FindProperty("voices").objectReferenceValue = AssetDatabase.LoadAssetAtPath<VoiceBank>(VoiceBankPath);
            so.FindProperty("phoneAction").objectReferenceValue = UIPipeline.FindAction("Player", "Phone");
            so.FindProperty("backAction").objectReferenceValue = UIPipeline.FindAction("Player", "Back");
            so.FindProperty("director").objectReferenceValue = director;
            so.ApplyModifiedPropertiesWithoutUndo();

            var dso = new SerializedObject(director);
            dso.FindProperty("ui").objectReferenceValue = ui;
            dso.ApplyModifiedPropertiesWithoutUndo();

            var sso = new SerializedObject(story);
            sso.FindProperty("ui").objectReferenceValue = ui;
            sso.FindProperty("director").objectReferenceValue = director;
            sso.FindProperty("stage").objectReferenceValue = stage;
            sso.FindProperty("music").objectReferenceValue = music;
            sso.FindProperty("morningLoop").objectReferenceValue = AudioPipeline.Music("morning");
            sso.FindProperty("dayLoop").objectReferenceValue = AudioPipeline.Music("home_lofi");
            sso.FindProperty("calmLoop").objectReferenceValue = AudioPipeline.Music("investigate_calm");
            sso.FindProperty("tenseLoop").objectReferenceValue = AudioPipeline.Music("investigate_tense");
            sso.ApplyModifiedPropertiesWithoutUndo();
        }

        // ---------------------------------------------------------------- looking at it

        /// <summary>
        /// Renders every place, hour and person as the player sees them into the folder in DCM_SHOTS (else Temp/StoryShots,
        /// which Unity empties when it quits, so set DCM_SHOTS for a batchmode run),
        /// without Play mode: Unity -batchmode -executeMethod DontCallMe.Editor.Story.StoryPipeline.Capture.
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Story/Capture Views")]
        public static void Capture()
        {
            string folder = System.Environment.GetEnvironmentVariable("DCM_SHOTS");
            if (string.IsNullOrEmpty(folder))
                folder = Path.Combine(ProjectRoot, "Temp/StoryShots");
            Directory.CreateDirectory(folder);
            EditorSceneManager.OpenScene(ScenePath);
            var stage = Object.FindAnyObjectByType<StoryStage>();
            var shots = new (string name, StoryPlace place, string eye, string target, string actor, string at)[]
            {
                ("home_table", StoryPlace.Home, "eye_morning", "table", null, null),
                ("home_envelope", StoryPlace.Home, "eye_envelope", "envelope", null, null),
                ("home_tv", StoryPlace.Home, "eye_morning", "tv", null, null),
                ("home_siwoo", StoryPlace.Home, "eye_room", "@", "siwoo", "siwoo"),
                ("home_stove", StoryPlace.Home, "eye_morning", "table", "mom", "mom"),
                ("home_mom", StoryPlace.Home, "eye_room", "@", "mom", "mom"),
                ("plant_line", StoryPlace.Plant, "eye_plant", "line", null, null),
                ("plant_oh", StoryPlace.Plant, "eye_plant", "@", "oh", "oh"),
                ("plant_taemin", StoryPlace.Plant, "eye_plant", "@", "taemin", "taemin"),
                ("plant_vending", StoryPlace.Plant, "eye_vending", "@", "taemin", "taemin_vending"),
                ("break", StoryPlace.Break, "eye_break", "break", null, null),
                ("late", StoryPlace.PlantLate, "eye_late", "late", null, null),
                ("bus", StoryPlace.Bus, "eye_bus", "bus", null, null),
                ("bus_window", StoryPlace.Bus, "eye_bus", "bus_window", null, null),
                ("night_mom", StoryPlace.Night, "eye_night", "night_door", "mom", "mom_night"),
                ("night_phone", StoryPlace.Night, "eye_phone", "phone_night", null, null),
                ("night_window", StoryPlace.Night, "eye_window", "night_window", null, null),
                ("night_thud", StoryPlace.Night, "eye_night", "@thud", "down", null),
                ("night_fall", StoryPlace.Night, "eye_fall", "@down", "down", null),
                ("night_kneel", StoryPlace.Night, "eye_kneel", "@face", "down", null),
                ("night_door_shut", StoryPlace.Night, "eye_kneel", "@door", "down", null),
                ("night_door", StoryPlace.Night, "eye_kneel", "@door", "arin_door+down", "arin_door"),
                ("night_run", StoryPlace.Night, "eye_kneel", "@face", "arin_door+down", "arin"),
                ("night_arin", StoryPlace.Night, "eye_kneel", "@bedside", "arin+down", "arin"),
                ("night_watch", StoryPlace.Night, "eye_watch", "#PROP_Watch", null, null),
            };
            foreach (var s in shots)
            {
                stage.Go(s.place);
                var target = s.target == "@bedside" ? Vector3.zero : s.target == "@down" ? stage.FallView : s.target == "@thud" ? stage.ThudView : s.target == "@door" ? stage.DoorView : s.target == "@face" ? Vector3.zero : s.target.StartsWith("#") ? stage.Find(s.target.Substring(1)).position : s.target == "@" ? Vector3.zero : stage.Mark(s.target);
                if (s.actor != null && s.actor.Contains("down"))
                {
                    stage.MomDown.SetActive(true);
                    stage.SetChairFallen(true);
                }
                if (s.target == "@face")
                    target = stage.MomFace;
                bool arinIn = s.actor != null && s.actor.StartsWith("arin");
                if (arinIn)
                {
                    stage.OpenDoor(true);
                    stage.SetEntryLight(true);
                }
                if (s.name == "night_watch")
                    stage.Ambulance = 1f;
                var actor = s.at != null ? stage.Actor(s.actor.Split('+')[0]) : null;
                if (actor != null && s.target == "@")
                    target = StoryCamera.Below(stage.Mark(s.at) + (actor.Face - actor.transform.position), stage.Mark(s.eye));
                Vector3? watching = s.at == "mom_night" ? stage.Mark("table") : s.name == "home_stove" ? stage.Mark("stove") : null;
                if (s.name == "home_siwoo")
                {
                    stage.OpenSlide();
                    stage.Tick(3f);
                }
                actor?.Appear(stage.Mark(s.at), true, watching: watching);
                if (s.target == "@bedside")
                    target = stage.BedsideView;
                float fov = s.target switch { "@bedside" => 62f, "@door" => 50f, "@face" => 56f, "@" => StoryCamera.PersonFov, "envelope" => 50f, "phone_night" => StoryDirector.QuiltFov, "night_window" => 46f, _ => 62f };
                stage.View.Cut(stage.Mark(s.eye), target, fov);
                // Again, now that the camera is there for them to turn to.
                actor?.Appear(stage.Mark(s.at), true, watching: watching);
                stage.Tick(0.016f);
                // The night's lights are on their way; the ambulance's is at its brightest a quarter of a turn on.
                stage.Tick(2.0f);
                stage.Tick(0.275f + 1.1f - (2.016f % 1.1f));
                Shoot(stage.View.Camera, Path.Combine(folder, s.name + ".png"));
            }
            Debug.Log($"[StoryPipeline] {shots.Length} views in {folder}");
            Capture2(stage, folder);
            Capture3(stage, folder);
            Capture4(stage, folder);
            Capture5(stage, folder);
        }

        [MenuItem("Tools/Don't Call Me/Story/Capture Chapter 3")]
        public static void CaptureThird() => CaptureOne(Capture3);

        [MenuItem("Tools/Don't Call Me/Story/Capture Chapter 4")]
        public static void CaptureFourth() => CaptureOne(Capture4);

        [MenuItem("Tools/Don't Call Me/Story/Capture Chapters 5 and 6")]
        public static void CaptureLast() => CaptureOne(Capture5);

        static void CaptureOne(System.Action<StoryStage, string> views)
        {
            string folder = System.Environment.GetEnvironmentVariable("DCM_SHOTS");
            if (string.IsNullOrEmpty(folder))
                folder = Path.Combine(ProjectRoot, "Temp/StoryShots");
            Directory.CreateDirectory(folder);
            EditorSceneManager.OpenScene(ScenePath);
            views(Object.FindAnyObjectByType<StoryStage>(), folder);
        }

        /// <summary>Chapter 4's views: the bus with the boy, the lane at dusk and at night, the office at work and cleared out.</summary>
        static void Capture4(StoryStage stage, string folder)
        {
            int taken = 0;
            Vector3 M(string mark) => stage.Mark(mark);
            void Shot(string name, StoryPlace place, Vector3 eye, Vector3 target, float fov = 62f, System.Action prepare = null, string clock = "18:10")
            {
                GameClock.Set(GameClock.Parse(clock));
                stage.LowerWatch();
                stage.Go(place);
                // Twice: whoever has appeared turns to the camera, and the camera to their face.
                for (int i = 0; i < 2; i++)
                {
                    stage.View.Cut(eye, target, fov);
                    prepare?.Invoke();
                    stage.Tick(1.5f);
                }
                Shoot(stage.View.Camera, Path.Combine(folder, "ch4_" + name + ".png"));
                taken++;
            }
            StoryActor In(string who, Vector3 feet, float? facing = null, Vector3? watching = null)
            {
                stage.Actor(who).Appear(feet, true, facing: facing, watching: watching);
                return stage.Actor(who);
            }
            void See(string who, Vector3 eye, float fov = StoryCamera.PersonFov) => stage.View.Cut(eye, StoryCamera.Below(stage.Actor(who).Face, eye), fov);

            Shot("station_boy", StoryPlace.Station, M("eye_siwoo"), M("siwoo_st") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { In("boy", M("siwoo_st"), watching: M("locker17")); See("boy", M("eye_siwoo")); }, "16:55");
            Shot("station_ryu", StoryPlace.Station, M("eye_payphone"), M("payphone"), 54f, null, "16:40");
            Shot("bus", StoryPlace.BusDusk, M("eye_bus"), M("bus"), 62f, () => In("boy", stage.InTheAisle, watching: M("bus")), "17:10");
            Shot("bus_boy", StoryPlace.BusDusk, M("eye_bus"), M("bus"), StoryCamera.PersonFov, () => { In("boy", stage.InTheAisle); See("boy", M("eye_bus")); }, "17:12");

            foreach (var (tag, place, clock) in new[] { ("", StoryPlace.Street, "17:40"), ("_night", StoryPlace.StreetNight, "21:04") })
            {
                Shot("lane" + tag, place, M("eye_street"), M("hanil_str"), 62f, null, clock);
                Shot("up" + tag, place, M("eye_street"), M("upstairs_str"), 56f, null, clock);
                Shot("pasta" + tag, place, M("eye_pasta_str"), M("pasta_str"), 54f, null, clock);
                Shot("door" + tag, place, M("eye_door_str"), M("door_str"), 56f, null, clock);
                Shot("east" + tag, place, M("eye_lane_str"), M("lane_str"), 56f, null, clock);
            }
            Shot("lane_boy", StoryPlace.Street, M("eye_street"), M("hanil_str"), 62f, () => In("boy", M("boy_str"), watching: M("upstairs_str")), "17:40");
            Shot("lane_boy_near", StoryPlace.Street, M("eye_street"), M("hanil_str"), 34f, () => { In("boy", M("boy_str")); See("boy", M("eye_street"), 34f); }, "17:40");
            Shot("plates", StoryPlace.Street, M("eye_plates_str"), M("plates_str"), 50f, null, "17:40");
            Shot("van", StoryPlace.StreetNight, M("eye_van_str"), M("van_str"), 60f, () => In("jang", M("jang_str"), watching: M("van_str")), "21:04");
            Shot("van_jang", StoryPlace.StreetNight, M("eye_van_str"), M("van_str"), StoryCamera.PersonFov, () => { In("jang", M("jang_str")); See("jang", M("eye_van_str")); }, "21:04");
            Shot("van_plate", StoryPlace.StreetNight, stage.BeforeThePlate, stage.VanPlate, 34f, null, "21:04");
            Shot("arin_far", StoryPlace.StreetNight, M("eye_out_str"), M("pasta_str"), 40f, () => { In("arin_out", stage.BeforeThePasta); See("arin_out", M("eye_out_str"), 40f); }, "21:08");
            Shot("arin_near", StoryPlace.StreetNight, stage.BeforeThePasta + new Vector3(0.5f, 1.6f, 1.75f), M("pasta_str"), StoryCamera.PersonFov, () => { In("arin_out", stage.BeforeThePasta); See("arin_out", stage.BeforeThePasta + new Vector3(0.5f, 1.6f, 1.75f)); }, "21:08");

            void Cha(float facing = 78f) => In("cha_seat", M("cha_fl"), facing);
            void Jang(string mark) => In("jang", M(mark));
            Vector3 booth = M("eye_booth6"), papers = M("booth6") + new Vector3(0.1f, 0.26f, 0.3f);
            Shot("floor", StoryPlace.Floor, M("eye_enter_fl"), M("hall_fl"), 62f, () => Cha());
            Shot("jang", StoryPlace.Floor, M("eye_jang_fl"), M("jang_fl") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { Cha(); Jang("jang_fl"); See("jang", M("eye_jang_fl")); });
            Shot("phonebox", StoryPlace.Floor, M("eye_phonebox_fl"), M("phonebox_fl"), 54f);
            Shot("phonebox_jang", StoryPlace.Floor, M("eye_phonebox_fl"), M("phonebox_fl"), StoryCamera.PersonFov, () => { In("jang", M("jangdesk_fl") + new Vector3(0f, 0f, 1.05f)); See("jang", M("eye_phonebox_fl")); });
            Shot("booth", StoryPlace.Floor, booth, papers, 58f, () => Cha());
            Shot("booth_cha", StoryPlace.Floor, booth, papers, StoryCamera.PersonFov, () => { In("cha_seat", M("cha_fl"), 196f, M("booth6") + new Vector3(1.25f, 0.1f, 0.4f)); See("cha_seat", booth); });
            Shot("booth_cha_back", StoryPlace.Floor, booth, papers, StoryCamera.PersonFov, () => { Cha(); See("cha_seat", booth); });
            Shot("booth_jang", StoryPlace.Floor, booth, papers, StoryCamera.PersonFov, () => { Cha(); Jang("jang_booth6"); See("jang", booth); });
            Shot("booth_four", StoryPlace.Floor, stage.BesideCha + new Vector3(0.2f, 0.06f, -0.2f), M("desk_a") + Vector3.up * 1.05f, 52f, () => Cha());
            Shot("break", StoryPlace.Floor, M("eye_corner_fl"), M("corner_fl"), 62f, () => { Cha(); In("jang", M("jangdesk_fl") + new Vector3(-1.6f, 0f, 0.9f), watching: M("phonebox_fl")); });
            Shot("booth_lean", StoryPlace.Floor, booth, M("booth6") + new Vector3(-0.46f, 0.34f, 0.3f), 58f, () => { Cha(); In("jang", M("jang_lean_fl"), watching: M("booth6")); });
            Shot("board", StoryPlace.Floor, M("eye_board_fl"), M("board_fl"), 54f);
            Shot("files", StoryPlace.Floor, M("eye_files_fl"), M("files_fl"), 50f);
            Shot("voicedesk", StoryPlace.Floor, M("eye_voicedesk_fl"), M("voicedesk_fl"), 48f);
            Shot("video", StoryPlace.Floor, M("eye_video_fl"), M("video_fl"), 56f);
            Shot("window", StoryPlace.Floor, M("eye_window_fl"), M("window_fl"), 54f);
            Shot("hole", StoryPlace.Floor, M("eye_hole_fl"), M("pastaview_fl"), 46f);
            Shot("backdoor", StoryPlace.Floor, M("eye_backdoor_fl"), M("backdoor_fl"), 54f);
            Shot("clock", StoryPlace.Floor, M("eye_video_fl"), M("clock_fl"), 46f);
            var beside = stage.BesideCha;
            Shot("cha", StoryPlace.Floor, beside, papers, 52f, () => { Cha(24f); See("cha_seat", beside, 52f); }, "18:44");
            Shot("voice_from_booth", StoryPlace.Floor, booth + Vector3.up * 0.3f, M("voicedesk_fl") + Vector3.up * 0.25f, 46f, null, "20:30");

            Shot("empty", StoryPlace.FloorEmpty, M("eye_enter_fl"), M("hall_fl"), 62f, null, "21:20");
            Shot("empty_ryu", StoryPlace.FloorEmpty, M("eye_enter_fl"), M("hall_fl"), 62f, () => In("ryu", M("ryu_fl"), watching: M("lease_fl")), "21:20");
            Shot("empty_near", StoryPlace.FloorEmpty, stage.BeforeRyu, M("ryu_fl") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { In("ryu", M("ryu_fl")); See("ryu", stage.BeforeRyu); }, "21:20");
            Shot("lease", StoryPlace.FloorEmpty, M("eye_lease_fl"), M("lease_fl"), 46f, null, "21:24");
            Shot("lease_ryu", StoryPlace.FloorEmpty, M("eye_lease_fl"), M("lease_fl"), StoryCamera.PersonFov, () => { In("ryu", M("ryu_fl")); See("ryu", M("eye_lease_fl")); }, "21:24");
            Shot("empty_board", StoryPlace.FloorEmpty, M("eye_board_fl"), M("board_fl"), 54f, null, "21:22");
            Debug.Log($"[StoryPipeline] {taken} views of chapter 4 in {folder}");
        }

        /// <summary>The views of chapters 5 and 6: the break room and the car by night, the counselling room, the restaurant, the floor a year later.</summary>
        static void Capture5(StoryStage stage, string folder)
        {
            int taken = 0;
            Vector3 M(string mark) => stage.Mark(mark);
            void Shot(string name, StoryPlace place, Vector3 eye, Vector3 target, float fov = 62f, System.Action prepare = null, string clock = "21:40")
            {
                GameClock.Set(GameClock.Parse(clock));
                stage.LowerWatch();
                stage.Go(place);
                // Twice: whoever has appeared turns to the camera, and the camera to their face.
                for (int i = 0; i < 2; i++)
                {
                    stage.View.Cut(eye, target, fov);
                    prepare?.Invoke();
                    stage.Tick(1.5f);
                }
                Shoot(stage.View.Camera, Path.Combine(folder, "ch5_" + name + ".png"));
                taken++;
            }
            StoryActor In(string who, Vector3 feet, float? facing = null, Vector3? watching = null)
            {
                stage.Actor(who).Appear(feet, true, facing: facing, watching: watching);
                return stage.Actor(who);
            }
            void See(string who, Vector3 eye, float fov = StoryCamera.PersonFov) => stage.View.Cut(eye, StoryCamera.Below(stage.Actor(who).Face, eye), fov);

            Vector3 night = M("eye_night_br"), locker = M("eye_locker_br"), door = M("eye_door_br");
            void Table() { stage.SetLunch(true); }
            Shot("break", StoryPlace.BreakNight, night, M("table_br"), 62f, Table);
            Shot("break_oh", StoryPlace.BreakNight, night, M("table_br"), StoryCamera.PersonFov, () => { Table(); In("oh", M("oh_br")); See("oh", night); });
            Shot("break_door", StoryPlace.BreakNight, door, M("door_br"), 62f, null, "22:39");
            Shot("break_taemin", StoryPlace.BreakNight, door, M("door_br"), StoryCamera.PersonFov, () => { In("taemin_out", M("taemin_door_br")); See("taemin_out", door); }, "22:40");
            Shot("break_taemin_seat", StoryPlace.BreakNight, night, M("taemin_br") + Vector3.up, StoryCamera.PersonFov, () => { Table(); In("taemin_seat", M("taemin_br"), -90f); See("taemin_seat", night); }, "22:45");
            Shot("break_taemin_up", StoryPlace.BreakNight, night, M("taemin_br") + Vector3.up, StoryCamera.PersonFov, () => { Table(); In("taemin_out", stage.BesideHisChair, watching: M("seo_br") + Vector3.up * 1.5f); See("taemin_out", night); }, "23:10");
            Shot("break_seo_taemin", StoryPlace.BreakNight, door, M("door_br"), StoryCamera.PersonFov, () => { Table(); In("taemin_out", stage.BesideHisChair, watching: M("seo_br") + Vector3.up * 1.5f); In("seo_stand", M("seo_br")); See("seo_stand", door); }, "23:10");
            Shot("break_locker", StoryPlace.BreakNight, locker, M("locker_br"), 54f, null, "23:00");
            Shot("break_locker_open", StoryPlace.BreakNight, locker, M("locker_br"), 54f, () => stage.Swing("DOOR_TaeminLocker", true, 0f), "23:00");
            Shot("break_seo", StoryPlace.BreakNight, door, M("door_br"), StoryCamera.PersonFov, () => { In("seo_stand", M("seo_br")); See("seo_stand", door); }, "23:10");
            Shot("break_window", StoryPlace.BreakNight, night, M("window_br"), 50f, Table, "23:10");
            Shot("break_wallphone", StoryPlace.BreakNight, M("eye_wallphone"), M("wallphone"), 54f, null, "21:50");
            // Where somebody is caught: in the dark before the lockers, at the sink at home, at the letterboxes of the Hanil Building.
            Shot("catch_plant", StoryPlace.BreakDark, stage.BehindTheTable, stage.AtTheLockers + Vector3.up * 1.2f, 50f, () => In("taemin_out", stage.AtTheLockers, watching: locker + Vector3.back * 2f), "18:20");
            Shot("catch_home", StoryPlace.Night, M("eye_room"), M("table") + Vector3.up * 0.3f, 62f, () => { In("mom", M("mom"), watching: M("stove")); In("taemin_out", stage.SinkPlace, 180f, M("window") + Vector3.down * 0.8f); }, "22:40");
            Shot("catch_home_seen", StoryPlace.Night, M("eye_room"), M("table") + Vector3.up * 0.3f, 62f, () => { In("mom", M("mom"), watching: M("stove")); In("taemin_out", stage.SinkPlace, watching: M("eye_room")); See("taemin_out", M("eye_room")); }, "22:40");
            Shot("catch_lane", StoryPlace.StreetNight, stage.BehindHimInTheLane, stage.AtTheLetterboxes + Vector3.up * 1.3f, 50f, () => In("taemin_out", stage.AtTheLetterboxes, watching: M("plates_str")), "18:20");
            Shot("break_day", StoryPlace.Break, M("eye_break"), M("break"), 62f, () => stage.SetLunch(true), "12:34");

            void Seo() => In("seo_seat", new Vector3(M("seo_car").x, 0f, M("seo_car").z), -90f, M("car_road"));
            Shot("car", StoryPlace.CarNight, M("eye_car"), M("car"), 62f, Seo, "23:16");
            Shot("car_seo", StoryPlace.CarNight, M("eye_car"), M("car_seo"), 56f, Seo, "23:16");
            Shot("car_window", StoryPlace.CarNight, M("eye_car"), M("car_window"), 56f, Seo, "23:16");
            Shot("car_coupons", StoryPlace.CarNight, M("eye_car"), M("car_coupons"), 40f, Seo, "23:16");
            Shot("car_phone", StoryPlace.CarNight, M("eye_car"), M("car_phone"), 40f, () => { Seo(); stage.LightWorkPhone(true); }, "23:16");
            Shot("car_files", StoryPlace.CarNight, M("eye_car"), M("car_files"), 50f, Seo, "23:16");
            Shot("car_taemin", StoryPlace.CarNight, M("eye_back_car"), M("back_car") + Vector3.up * 0.9f, 56f, () => { Seo(); In("taemin_seat", M("back_car"), -90f); See("taemin_seat", M("eye_back_car"), 56f); }, "23:16");

            Shot("car_behind", StoryPlace.CarNight, M("eye_car"), Vector3.zero, 62f, () => { Seo(); In("taemin_seat", M("back_car"), -90f, M("car_road")); stage.View.Cut(M("eye_car"), Vector3.Lerp(M("car_files"), stage.Actor("taemin_seat").Face, 0.5f), 62f); }, "23:16");

            void Hers() => In("seo_chair", M("seo_ce"), 0f);
            Shot("centre", StoryPlace.Centre, M("eye_enter_ce"), M("room_ce"), 62f, Hers, "23:32");
            Shot("centre_empty", StoryPlace.Centre, M("eye_enter_ce"), M("room_ce"), 62f, null, "23:32");
            Shot("centre_seo", StoryPlace.Centre, M("eye_ce"), M("seo_ce") + Vector3.up * 1.1f, StoryCamera.PersonFov, () => { Hers(); See("seo_chair", M("eye_ce")); }, "23:40");
            Shot("centre_table", StoryPlace.Centre, M("eye_table_ce"), M("table_ce"), 50f, Hers, "23:40");
            Shot("centre_carbon", StoryPlace.Centre, M("eye_table_ce"), M("table_ce"), 40f, () => { Hers(); stage.LiftTheForm(); }, "23:40");
            Shot("centre_shelf", StoryPlace.Centre, M("eye_shelf_ce"), M("shelf_ce"), 56f, null, "23:34");
            Shot("centre_cert", StoryPlace.Centre, M("eye_cert_ce"), M("cert_ce"), 46f, null, "23:34");
            Shot("centre_desk", StoryPlace.Centre, M("eye_desk_ce"), M("desk_ce"), 54f, () => stage.LightCentrePhone(true), "23:34");
            Shot("centre_store", StoryPlace.Centre, M("eye_store_ce"), M("store_ce"), 56f, null, "23:34");
            Shot("centre_store_open", StoryPlace.Centre, M("eye_store_ce"), M("keys_ce"), 56f, () => stage.Swing("DOOR_Store", true, 0f), "23:34");
            Shot("centre_stand", StoryPlace.Centre, M("eye_store_ce") + new Vector3(-0.9f, 0f, -0.3f), M("seo_stand_ce") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { In("seo_stand", M("seo_stand_ce")); See("seo_stand", M("eye_store_ce") + new Vector3(-0.9f, 0f, -0.3f)); }, "23:35");
            Shot("centre_door", StoryPlace.Centre, M("eye_door_ce"), M("door_ce"), 56f, () => { stage.Swing("DOOR_Centre", true, 0f); In("ryu", M("ryu_ce")); See("ryu", M("eye_door_ce")); }, "23:47");
            Shot("centre_hers", StoryPlace.Centre, M("eye_seo_chair_ce"), M("eye_ce"), 60f, null, "23:40");

            Shot("pasta", StoryPlace.Pasta, M("eye_ps"), M("arin_ps") + Vector3.up * 1.1f, StoryCamera.PersonFov, () => { In("arin_table", M("arin_ps"), 0f); See("arin_table", M("eye_ps")); }, "19:04");
            Shot("pasta_table", StoryPlace.Pasta, M("eye_ps"), M("table_ps"), 56f, () => In("arin_table", M("arin_ps"), 0f), "19:04");
            Shot("pasta_window", StoryPlace.Pasta, M("eye_window_ps"), M("window_ps"), 62f, null, "19:04");
            Shot("pasta_room", StoryPlace.Pasta, M("eye_ps"), M("room_ps"), 62f, null, "19:04");
            Shot("pasta_watch", StoryPlace.Pasta, M("eye_ps"), M("watch_ps"), 30f, null, "19:04");

            void Friends()
            {
                In("cha_seat", M("cha_year_fl"), 180f);
                In("hayoung_year", stage.AtTheThankYous, watching: M("board_fl"));
                In("taemin", M("taemin_year_fl"), watching: M("year_fl"));
                In("arin_table", stage.ArinsStool, -90f);
                In("mom", M("mom_year_fl"), watching: M("year_fl"));
            }
            Shot("year", StoryPlace.FloorYear, M("eye_year_fl"), M("year_fl"), 62f, Friends, "11:00");
            Shot("year_empty", StoryPlace.FloorYear, M("eye_year_fl"), M("year_fl"), 62f, null, "11:00");
            Shot("year_desk", StoryPlace.FloorYear, M("eye_desk_year_fl"), M("desk_year_fl"), 56f, null, "11:00");
            Shot("year_board", StoryPlace.FloorYear, M("eye_board_year_fl"), M("board_fl"), 56f, null, "11:00");
            Shot("year_window", StoryPlace.FloorYear, M("eye_window_fl"), M("window_fl"), 56f, null, "11:00");
            foreach (string friend in new[] { "hayoung_year", "taemin", "cha_seat", "mom", "arin_table" })
                Shot("year_" + friend, StoryPlace.FloorYear, stage.AmongThem, M("year_fl"), StoryCamera.PersonFov, () => { Friends(); See(friend, stage.AmongThem); }, "11:00");
            Shot("floor_day", StoryPlace.Floor, M("eye_enter_fl"), M("hall_fl"), 62f, null, "18:10");
            Shot("floor_night", StoryPlace.FloorEmpty, M("eye_enter_fl"), M("hall_fl"), 62f, null, "21:20");
            Debug.Log($"[StoryPipeline] {taken} views of chapters 5 and 6 in {folder}");
        }

        /// <summary>Chapter 3's views: the lunch table, Ms. Seo's car, the station's hall, the man at the door.</summary>
        static void Capture3(StoryStage stage, string folder)
        {
            int taken = 0;
            Vector3 M(string mark) => stage.Mark(mark);
            void Shot(string name, StoryPlace place, Vector3 eye, Vector3 target, float fov = 62f, System.Action prepare = null, string clock = "16:12")
            {
                GameClock.Set(GameClock.Parse(clock));
                stage.LowerWatch();
                stage.Go(place);
                // Twice: whoever has appeared turns to the camera, and the camera to their face.
                for (int i = 0; i < 2; i++)
                {
                    stage.View.Cut(eye, target, fov);
                    prepare?.Invoke();
                    stage.Tick(1.5f);
                }
                Shoot(stage.View.Camera, Path.Combine(folder, "ch3_" + name + ".png"));
                taken++;
            }
            StoryActor In(string who, Vector3 feet, float? facing = null, Vector3? watching = null)
            {
                stage.Actor(who).Appear(feet, true, facing: facing, watching: watching);
                return stage.Actor(who);
            }
            void See(string who, Vector3 eye) => stage.View.Cut(eye, StoryCamera.Below(stage.Actor(who).Face, eye), StoryCamera.PersonFov);

            Shot("lunch", StoryPlace.Break, M("eye_break"), M("break"), 62f, () => stage.SetLunch(true), "12:34");
            Shot("lunch_taemin", StoryPlace.Break, M("eye_break"), M("break"), 62f, () =>
            {
                stage.SetLunch(true);
                In("taemin", M("taemin_break"), watching: M("taemin_break") + new Vector3(0f, 1.05f, 0.7f));
            }, "12:40");
            Shot("counter", StoryPlace.Break, M("eye_counter"), M("taemin_break") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { stage.SetLunch(true); In("taemin", M("taemin_break")); See("taemin", M("eye_counter")); }, "12:44");
            Shot("wallphone", StoryPlace.Break, M("eye_wallphone"), M("wallphone"), 54f, null, "13:12");

            void Seo() => In("seo_seat", new Vector3(M("seo_car").x, 0f, M("seo_car").z), -90f, M("car_road"));
            Shot("car", StoryPlace.Car, M("eye_car"), M("car"), 62f, Seo, "13:31");
            Shot("car_seo", StoryPlace.Car, M("eye_car"), M("car_seo"), 56f, Seo, "13:31");
            Shot("car_window", StoryPlace.Car, M("eye_car"), M("car_window"), 56f, Seo, "13:31");
            Shot("car_coupons", StoryPlace.Car, M("eye_car"), M("car_coupons"), 40f, Seo, "13:31");
            Shot("car_phone", StoryPlace.Car, M("eye_car"), M("car_phone"), 40f, () => { Seo(); stage.LightWorkPhone(true); }, "13:31");
            Shot("car_files", StoryPlace.Car, M("eye_car"), M("car_files"), 50f, Seo, "13:31");

            Shot("hall", StoryPlace.Station, M("eye_enter"), M("hall"));
            Shot("hall_siwoo", StoryPlace.Station, M("eye_siwoo"), M("siwoo_st") + Vector3.up * 1.4f, 62f, () => { stage.SetSiwoosEnvelope(true); In("siwoo_out", M("siwoo_st")); See("siwoo_out", M("eye_siwoo")); });
            Shot("lockers", StoryPlace.Station, M("eye_lockers"), M("lockers"));
            Shot("locker17", StoryPlace.Station, M("eye_locker17"), M("locker17"), 50f);
            Shot("locker17_open", StoryPlace.Station, M("eye_locker17"), M("locker17"), 50f, () => { stage.SetLocker(true, false); stage.OpenLocker(); });
            Shot("locker17_envelope", StoryPlace.Station, M("eye_locker17"), M("locker17"), 50f, () => { stage.SetLocker(false, true); stage.OpenLocker(); });
            Shot("lee", StoryPlace.Station, M("eye_lee"), M("lee_st") + Vector3.up * 1.3f, 56f, () => { In("lee", M("lee_st")); See("lee", M("eye_lee")); });
            Shot("lee_siwoo", StoryPlace.Station, M("eye_lee") + new Vector3(0f, 0f, 1.1f), M("lee_st") + Vector3.up * 1.2f, 56f, () => { In("lee", M("lee_st")); In("siwoo_out", M("siwoo_st")); });
            Shot("payphone", StoryPlace.Station, M("eye_payphone"), M("payphone"), 54f);
            Shot("board", StoryPlace.Station, M("eye_siwoo"), M("gates") + Vector3.up * 1.5f, 40f);
            Shot("clock", StoryPlace.Station, M("eye_bench_st"), M("clock_st"), 46f);
            Shot("police", StoryPlace.Station, M("eye_police"), M("police_st"), 54f);
            Shot("police_far", StoryPlace.Station, M("eye_siwoo"), M("police_st"), 36f);

            Shot("lee_near", StoryPlace.Station, M("eye_lee") + new Vector3(0f, 0f, 1.1f), M("lee_st") + Vector3.up * 1.2f, 38f, () => { In("lee", M("lee_st")); stage.View.Cut(M("eye_lee") + new Vector3(0f, 0f, 1.1f), StoryCamera.Below(stage.Actor("lee").Face, M("eye_lee") + new Vector3(0f, 0f, 1.1f)), 38f); });
            Shot("siwoo_listens", StoryPlace.Station, M("eye_siwoo"), M("siwoo_st") + Vector3.up * 1.4f, 46f, () => { stage.SetSiwoosEnvelope(false); stage.SetLocker(false, false); stage.OpenLocker(); In("siwoo_out", M("siwoo_st")); stage.View.Cut(M("eye_siwoo"), StoryCamera.Below(stage.Actor("siwoo_out").Face, M("eye_siwoo")), 46f); });
            Shot("watch", StoryPlace.Night, M("eye_room"), M("siwoo"), 31f, () =>
            {
                stage.HoldWatch(M("eye_room"), M("siwoo") - M("eye_room"), GameClock.Parse("23:57") * 60f + 6f);
                stage.View.Cut(M("eye_room"), stage.WatchDial, 31f);
            }, "23:57");
            Shot("arin_siwoo", StoryPlace.Station, M("eye_siwoo"), M("siwoo_st") + Vector3.up * 1.4f, StoryCamera.PersonFov, () =>
            {
                stage.SetSiwoosEnvelope(false);
                var siwoo = In("siwoo_out", M("siwoo_st"));
                In("arin_door", stage.BesideSiwoo, watching: siwoo.Face);
                stage.View.Cut(M("eye_siwoo"), Vector3.Lerp(siwoo.Face, stage.BesideSiwoo + Vector3.up * siwoo.Face.y, 0.4f) + Vector3.down * 0.12f, StoryCamera.PersonFov);
            });
            Shot("arin_st", StoryPlace.Station, M("eye_siwoo"), M("arin_st") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { In("arin_door", M("arin_st")); See("arin_door", M("eye_siwoo")); });
            Shot("board_in", StoryPlace.Station, stage.InTheHall, M("gates") + Vector3.up * 1.5f, 40f);
            var byLee = M("eye_lee") + new Vector3(0f, 0f, 1.1f);
            Shot("lee_arin", StoryPlace.Station, byLee, M("lee_st") + Vector3.up * 1.2f, 50f, () => { stage.SetLeesEnvelope(false); In("arin_door", M("arin_st")); In("lee", M("lee_st")); stage.View.Cut(byLee, StoryCamera.Below(stage.Actor("lee").Face, byLee), 50f); });
            Shot("cctv", StoryPlace.Station, M("eye_siwoo"), M("cctv"), 26f);
            Shot("hall_16", StoryPlace.Station, M("eye_enter"), M("hall"), 56f, null, "16:21");
            Shot("sink", StoryPlace.Night, M("eye_room"), M("mom") + Vector3.up * 1.4f, StoryCamera.PersonFov, () => { In("mom", stage.SinkPlace, 180f, M("window")); See("mom", M("eye_room")); }, "23:47");
            var eyeDoor = M("eye_envelope") + Vector3.up * 0.42f;
            Shot("ryu", StoryPlace.Night, eyeDoor, stage.Doorstep + Vector3.up * 1.5f, StoryCamera.PersonFov, () => { stage.OpenDoorSlowly(); stage.SetEntryLight(true); stage.SetGuest(true); In("ryu", stage.GuestPlace); See("ryu", eyeDoor); }, "23:55");
            Debug.Log($"[StoryPipeline] {taken} views of chapter 3 in {folder}");
        }

        /// <summary>Chapter 2's views: the motel through the day, both doors, the watch, the ward.</summary>
        static void Capture2(StoryStage stage, string folder)
        {
            int taken = 0;
            Vector3 M(string mark) => stage.Mark(mark);
            Vector3 Floor(string mark) => new Vector3(M(mark).x, 0f, M(mark).z);
            void Shot(string name, StoryPlace place, Vector3 eye, Vector3 target, float fov = 62f, System.Action prepare = null, string clock = "16:20")
            {
                GameClock.Set(GameClock.Parse(clock));
                stage.LowerWatch();
                stage.Go(place);
                // Twice: whoever has appeared turns to the camera, and the camera to their face.
                for (int i = 0; i < 2; i++)
                {
                    stage.View.Cut(eye, target, fov);
                    prepare?.Invoke();
                    stage.Tick(1.5f);
                }
                Shoot(stage.View.Camera, Path.Combine(folder, "ch2_" + name + ".png"));
                taken++;
            }
            StoryActor In(string who, Vector3 feet, float? facing = null, Vector3? watching = null)
            {
                stage.Actor(who).Appear(feet, true, facing: facing, watching: watching);
                return stage.Actor(who);
            }
            void See(string who, Vector3 eye) => stage.View.Cut(eye, StoryCamera.Below(stage.Actor(who).Face, eye), StoryCamera.PersonFov);

            Shot("bus", StoryPlace.BusMorning, M("eye_bus"), M("bus"), clock: "07:50");
            Shot("bus_window", StoryPlace.BusMorning, M("eye_bus"), M("bus_window"), clock: "07:50");
            Shot("home_watch", StoryPlace.Home, M("eye_morning"), M("table"), 40f, () =>
            {
                stage.HoldWatch(M("eye_morning"), stage.View.transform.forward, 6 * 3600 + 41 * 60 + 12);
                stage.View.Cut(M("eye_morning"), stage.WatchDial, 40f);
            }, "06:41");
            Shot("lift", StoryPlace.Motel, M("eye_lift"), M("poster"));
            Shot("poster", StoryPlace.Motel, M("eye_lift") + new Vector3(-0.42f, 0f, 0.12f), M("poster"), 58f, () => stage.Find("PROP_Flyer").gameObject.SetActive(false));
            Shot("corridor", StoryPlace.Motel, M("eye_corr"), M("corr_east"));
            Shot("door304_out", StoryPlace.Motel, M("eye_door304"), M("door304"));
            Shot("door304_open", StoryPlace.Motel, M("eye_door304"), M("door304"), 62f, () => { stage.SetChain(304, false); stage.SetDoor(304, StoryDoor.Open, 0f); });
            foreach (var (tag, place, clock) in new[] { ("day", StoryPlace.Motel, "15:44"), ("dusk", StoryPlace.MotelDusk, "17:02"), ("night", StoryPlace.MotelNight, "19:05") })
            {
                bool shut = tag != "day";
                Shot("room_" + tag, place, M("eye_304_in"), M("room304"), 62f, () => stage.SetCurtain(shut), clock);
                Shot("vanity_" + tag, place, M("eye_bed"), M("vanity"), 62f, () => stage.SetCurtain(true), clock);
                Shot("window_" + tag, place, M("eye_bed") + new Vector3(0.1f, 0.3f, 0.55f), M("window"), 58f, () => { stage.SetCurtain(false); if (tag == "night") { stage.RunTrain(); } }, clock);
            }
            Shot("roomphone", StoryPlace.MotelDusk, M("eye_bed") + new Vector3(-0.35f, 0.22f, -0.35f), M("roomphone"), 46f, () => stage.SetCurtain(true));
            Shot("wall305", StoryPlace.MotelDusk, M("eye_bed") + new Vector3(0.85f, 0.25f, 0.1f), M("wall305"), 50f, () => stage.SetCurtain(true));
            Shot("letter", StoryPlace.MotelNight, Vector3.Lerp(M("eye_bed"), M("vanity") + Vector3.up * 0.45f, 0.62f), stage.Find("PROP_Letter").position, 50f, () => stage.SetCurtain(true));
            Shot("door304_in", StoryPlace.MotelNight, M("eye_304_in") + new Vector3(0.05f, 0f, 0.62f), M("door304_in"), 62f, () => { stage.SetCurtain(true); stage.SetChain(304, false); });
            Shot("bed_to_door", StoryPlace.MotelNight, M("eye_bed"), M("door304_in"), 62f, () => stage.SetCurtain(true));
            Shot("peephole", StoryPlace.MotelNight, M("eye_peep"), M("peep_out"), 78f, () => { stage.HideDoor(304); In("boy", M("boy"), watching: M("boy") + new Vector3(0.05f, 0.75f, 0.5f)); });
            Shot("boy", StoryPlace.MotelNight, M("eye_304_in") + new Vector3(0.05f, 0f, 0.62f), M("boy") + Vector3.up * 1.4f, 62f, () => { stage.SetChain(304, false); stage.SetDoor(304, StoryDoor.Open, 0f); In("boy", M("boy")); See("boy", M("eye_304_in") + new Vector3(0.05f, 0f, 0.62f)); });
            Shot("door305_shut", StoryPlace.MotelNight, M("eye_door305"), M("door305"), 62f, () => stage.SetGlow(305, true));
            Shot("door305_chain", StoryPlace.MotelNight, M("eye_gap305"), M("gap305"), 50f, () => { stage.SetGlow(305, true); stage.SetDoor(305, StoryDoor.Chained, 0f); });
            Shot("hayoung", StoryPlace.MotelNight, M("eye_door305"), M("door305"), 62f, () => { stage.SetChain(305, false); stage.SetDoor(305, StoryDoor.Open, 0f); In("hayoung", M("hayoung")); See("hayoung", M("eye_door305")); });
            Shot("desk", StoryPlace.MotelNight, M("eye_desk"), M("desk"));
            Shot("deskphone", StoryPlace.MotelNight, M("eye_desk") + new Vector3(0.35f, -0.02f, 0.3f), M("deskphone"), 54f);
            Shot("lobby_door", StoryPlace.MotelNight, M("eye_desk"), M("lobby_door"), 60f);
            Shot("mom_304", StoryPlace.MotelNight, M("eye_304_in") + new Vector3(0.1f, -0.12f, 0.15f), M("mom_motel"), 54f, () =>
            {
                stage.SetCurtain(true);
                In("mom_seat", Floor("mom_motel"), -90f);
                stage.View.Cut(M("eye_304_in") + new Vector3(0.1f, -0.12f, 0.15f), stage.Actor("mom_seat").Face + Vector3.down * 0.16f, 54f);
            }, "22:20");
            Shot("mom_304_door", StoryPlace.MotelNight, M("eye_door304"), M("door304"), 62f, () => { stage.SetCurtain(true); stage.SetDoor(304, StoryDoor.Open, 0f); In("mom_seat", Floor("mom_motel"), -90f); }, "22:20");
            Shot("hayoung_304", StoryPlace.MotelNight, M("eye_304_in") + new Vector3(0.1f, -0.12f, 0.15f), M("boy"), 62f, () => { stage.SetDoor(304, StoryDoor.Open, 0f); In("hayoung", M("boy")); See("hayoung", M("eye_304_in") + new Vector3(0.1f, -0.12f, 0.15f)); }, "22:20");
            Shot("mom_fallen_304", StoryPlace.MotelNight, M("eye_304_in"), M("room304"), 60f, () =>
            {
                stage.SetCurtain(true);
                stage.LayMom(Floor("mom_motel") + new Vector3(0.62f, 0f, -0.42f), 30f);
                stage.TipStool();
                stage.MomDown.SetActive(true);
                stage.View.Cut(M("eye_304_in") + new Vector3(0f, -0.2f, 0f), stage.FallView, 60f);
            }, "23:47");
            Shot("ward", StoryPlace.Hospital, M("eye_bench"), M("glass"), clock: "23:40");
            Shot("ward_near", StoryPlace.Hospital, M("eye_bench"), M("glass"), 52f, clock: "23:40");
            Shot("jacket", StoryPlace.Hospital, M("eye_bench"), stage.Find("PROP_Jacket").GetComponent<StoryProp>().Middle, 54f, clock: "23:40");
            Shot("bench_empty", StoryPlace.Hospital, M("eye_bench"), M("bench_arin"), 58f, clock: "23:40");
            Shot("bench_arin", StoryPlace.Hospital, M("eye_bench"), M("bench_arin"), 62f, () => { In("arin_seat", Floor("bench_arin"), 180f, M("eye_bench")); See("arin_seat", M("eye_bench")); }, "23:40");
            Shot("ward_watch", StoryPlace.Hospital, M("eye_bench"), M("glass"), 40f, () =>
            {
                stage.HoldWatch(M("eye_bench"), stage.View.transform.forward, 23 * 3600 + 47 * 60 + 20);
                stage.View.Cut(M("eye_bench"), stage.WatchDial, 40f);
            }, "23:47");
            stage.LowerWatch();
            Debug.Log($"[StoryPipeline] {taken} views of chapter 2 in {folder}");
        }

        static void Shoot(Camera cam, string path)
        {
            var rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32);
            cam.targetTexture = rt;
            // The first render after a scene change has no history or shadows yet.
            cam.Render();
            cam.Render();
            cam.targetTexture = null;
            RenderTexture.active = rt;
            var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            tex.Apply();
            RenderTexture.active = null;
            File.WriteAllBytes(path, tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            Object.DestroyImmediate(rt);
        }
    }
}
