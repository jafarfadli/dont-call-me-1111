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
    /// The Story's Unity side: texture settings, materials (Tools/ArtGen/materials_story.json), the four sets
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

        static readonly string[] Sets = { "Home", "Plant", "Break", "Bus" };

        /// <summary>The people's models: the cast, Arin as she stands in the door at night, Mom as she lies on the floor, and the passengers of the night bus.</summary>
        static readonly string[] People = { "siwoo", "mom", "oh", "taemin", "arin", "arin_door", "mom_down", "riders" };
        static readonly string[] Tiling = { "T_St_City", "T_St_Tiles", "T_St_Wallpaper", "T_St_Seat", "T_St_Quilt" };

        /// <summary>Parts that move, change or are picked up: never joined with the others (MergeStatics).</summary>
        static readonly string[] Moving = { "Conveyor_Bottles", "PROP_", "City_", "TV_Screen", "DAY_Chair_South", "NIGHT_Chair_Fallen", "NIGHT_Phone", "Watch_", "Passenger_", "DOOR_" };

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
                // The passengers wear plain colours and are seen from behind.
                importer.maxTextureSize = name == "T_St_P_riders" ? 512 : 2048;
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
                    do
                        id--;
                    while (taken.Contains(id) && id > 5);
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
            Debug.Log($"[StoryPipeline] {list.materials.Length} materials; the lowest outline id is {id} ({taken.Count} are the bedroom's)");
        }

        /// <summary>
        /// The people's: one picture each (Tools/ArtGen/story_faces.py), worn by the body, the face and the hair, which
        /// differ in how far out they read shadows. The pieces are told apart by the numbers in UV1.
        /// </summary>
        static void BuildPeopleMaterials(Shader toon)
        {
            foreach (string name in People.SelectMany(p => RoomArt.MaterialNames(PersonPath(p))).Distinct())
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
                mat.SetFloat("_LightThreshold", 0f);
                mat.SetFloat("_LightSoftness", 0.03f);
                mat.SetFloat("_Cull", (float)CullMode.Back);
                mat.SetFloat("_PartIds", 1f);
                mat.SetFloat("_InkId", 40f / 127f);
                mat.SetFloat("_ShadowLift", part == "Face" ? 0.12f : part == "Hair" ? 0.05f : 0.004f);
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
                    Point(root, "NIGHT_SirenLight", new Vector3(-0.36f, 1.45f, 1.7f), new Color(1f, 0.16f, 0.12f), 0f, 4.2f);
                    break;
                case "Plant":
                    Point(root, "LATE_TubeLight", new Vector3(0.7f, 0f, 3.1f), white, 1.6f, 6f);
                    break;
                case "Bus":
                    for (int i = 0; i < 3; i++)
                        Point(root, "Bus_Light" + i, new Vector3(-0.6f + i * 2.4f, 0f, 2.02f), new Color(1f, 0.95f, 0.84f), 1.25f, 3.6f);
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
        /// face in the rooms, that script reads out of StoryDirector.cs.)
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Story/Export Voice Lines")]
        public static void ExportVoiceLines()
        {
            var spoken = new List<(string voice, string text)>();
            var before = Loc.Current;
            foreach (var lang in new[] { Lang.En, Lang.Ko })
            {
                Loc.Use(lang);
                spoken.AddRange(StoryContent.Calls().SelectMany(call => call.SpokenLines()));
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
            foreach (var (field, set) in new[] { ("home", "Home"), ("plant", "Plant"), ("breakRoom", "Break"), ("bus", "Bus") })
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
            foreach (string key in new[] { "siwoo", "mom", "oh", "taemin", "arin", "arin_door" })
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
                so.FindProperty("headTurn").floatValue = key.StartsWith("arin") ? 14f : key == "mom" ? 24f : 30f;
                so.FindProperty("rest").vector2Value = key == "arin" ? new Vector2(5f, 15f) : Vector2.zero;
                so.ApplyModifiedPropertiesWithoutUndo();
                go.SetActive(false);
                actors.Add(actor);
            }
            var down = Person("mom_down", cast.transform);
            down.name = "Mom_Down";
            down.SetActive(false);

            sso.FindProperty("sun").objectReferenceValue = sun;
            sso.FindProperty("look").objectReferenceValue = look;
            sso.FindProperty("view").objectReferenceValue = view;
            sso.FindProperty("street").objectReferenceValue = street;
            var list = sso.FindProperty("actors");
            list.arraySize = actors.Count;
            for (int i = 0; i < actors.Count; i++)
                list.GetArrayElementAtIndex(i).objectReferenceValue = actors[i];
            sso.FindProperty("momDown").objectReferenceValue = down;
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
                ("home_siwoo", StoryPlace.Home, "eye_morning", "@", "siwoo", "siwoo"),
                ("home_mom", StoryPlace.Home, "eye_morning", "@", "mom", "mom"),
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
                Vector3? watching = s.at == "mom_night" ? stage.Mark("table") : null;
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
