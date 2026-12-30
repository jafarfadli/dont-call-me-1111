using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace DontCallMe.Editor.Build
{
    /// <summary>
    /// The browser build for itch.io. Tools → Don't Call Me → Build → WebGL for itch.io writes the
    /// player to Builds/WebGL and zips it (index.html at the zip's root) as
    /// Builds/DontCallMe-WebGL.zip, the file to upload. It uses the page in
    /// Assets/WebGLTemplates/DontCallMe (the game fills the frame itch.io gives it), gzip with the
    /// decompression fallback, which loads on any host, the PC quality level and code made for a small
    /// download. From a shell:
    /// Unity -batchmode -quit -projectPath . -buildTarget WebGL -executeMethod DontCallMe.Editor.Build.WebBuild.Build
    /// </summary>
    public static class WebBuild
    {
        public const string Folder = "Builds/WebGL";
        public const string Zip = "Builds/DontCallMe-WebGL.zip";

        static readonly string[] Scenes =
        {
            "Assets/_Game/Scenes/Home.unity", "Assets/_Game/Scenes/Room.unity", "Assets/_Game/Scenes/End.unity",
            "Assets/_Game/Scenes/Story.unity",
        };

        [MenuItem("Tools/Don't Call Me/Build/WebGL for itch.io")]
        public static void Build()
        {
            var previousTarget = EditorUserBuildSettings.activeBuildTarget;
            var previousGroup = BuildPipeline.GetBuildTargetGroup(previousTarget);

            PlayerSettings.WebGL.template = "PROJECT:DontCallMe";
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true;
            PlayerSettings.WebGL.nameFilesAsHashes = false;
            PlayerSettings.WebGL.dataCaching = true;
            UsePcQuality();
            UseSmallCode();
            UseSmallPictures();

            if (Directory.Exists(Folder))
                Directory.Delete(Folder, true);
            Directory.CreateDirectory("Builds");
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = Scenes, locationPathName = Folder, target = BuildTarget.WebGL, targetGroup = BuildTargetGroup.WebGL, options = BuildOptions.None,
            });
            var summary = report.summary;
            if (summary.result != BuildResult.Succeeded)
            {
                Debug.LogError($"[WebBuild] The build did not succeed: {summary.result}, {summary.totalErrors} errors.");
                if (Application.isBatchMode)
                    EditorApplication.Exit(1);
                return;
            }

            if (File.Exists(Zip))
                File.Delete(Zip);
            ZipFile.CreateFromDirectory(Folder, Zip);
            Debug.Log($"[WebBuild] {Zip} ({new FileInfo(Zip).Length / 1048576} MB), built in {summary.totalTime.TotalSeconds:0} s. Upload it to itch.io as an HTML game.");

            // Building for the web moves the editor to that platform: put it back where it was.
            if (!Application.isBatchMode && previousTarget != BuildTarget.WebGL)
                EditorUserBuildSettings.SwitchActiveBuildTarget(previousGroup, previousTarget);
        }

        /// <summary>
        /// The program is a third of what a player downloads before the title. Optimized for size, with the unused parts
        /// of the engine and of .NET left out, it is 8.8 MB instead of 12.3. Optimized for speed it would be 11.5 and draw no
        /// more frames a second (127 to 135 on the title and in the room either way, headless Chrome on an M4).
        /// </summary>
        static void UseSmallCode()
        {
            PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.WebGL, ManagedStrippingLevel.Medium);
            PlayerSettings.SetIl2CppCodeGeneration(NamedBuildTarget.WebGL, Il2CppCodeGeneration.OptimizeSize);
            // The setting lives in the WebGL module, which an editor without web builds does not have.
            var optimization = AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("UnityEditor.WebGL.UserBuildSettings"))
                .FirstOrDefault(t => t != null)?.GetProperty("codeOptimization");
            optimization?.SetValue(null, Enum.Parse(optimization.PropertyType, "DiskSize"));
        }

        /// <summary>
        /// The pictures are most of the first download. In a browser the room's and the Story's textures, and the frames of
        /// Yuna's video call, are "crunched": packed once more for the way, and unpacked when they are loaded. The desktop
        /// keeps them as they are. The setting stays in each picture's .meta, so only new pictures take time here.
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Build/Pack the Pictures for the Web")]
        public static void UseSmallPictures()
        {
            int packed = 0;
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (string path in AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/_Game/Art", "Assets/_Game/UI/Sprites" }).Select(AssetDatabase.GUIDToAssetPath).Distinct())
                {
                    if (!(AssetImporter.GetAtPath(path) is TextureImporter picture))
                        continue;
                    bool frame = path.Contains("/Sprites/vc_") || path.EndsWith("/Sprites/photo_family.png");
                    bool texture = path.StartsWith("Assets/_Game/Art/") && picture.textureCompression != TextureImporterCompression.Uncompressed;
                    var web = picture.GetPlatformTextureSettings("WebGL");
                    if (!frame && !texture || web.overridden)
                        continue;
                    web.overridden = true;
                    web.maxTextureSize = picture.maxTextureSize;
                    web.format = TextureImporterFormat.Automatic;
                    web.textureCompression = TextureImporterCompression.Compressed;
                    web.crunchedCompression = true;
                    web.compressionQuality = 85;
                    picture.SetPlatformTextureSettings(web);
                    picture.SaveAndReimport();
                    packed++;
                }
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
            if (packed > 0)
                Debug.Log($"[WebBuild] {packed} pictures are packed for the web from now on: commit their .meta files.");
        }

        /// <summary>
        /// A web build starts on the quality level set for its platform, which the URP template puts
        /// on Mobile: a pipeline asset without the game's renderer (no ink lines, no hatching, no
        /// print grade). The game is made for the PC level, so the web build starts there too.
        /// </summary>
        public static void UsePcQuality()
        {
            int pc = Array.IndexOf(QualitySettings.names, "PC");
            if (pc < 0)
                return;
            var settings = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]);
            var perPlatform = settings.FindProperty("m_PerPlatformDefaultQuality");
            for (int i = 0; i < perPlatform.arraySize; i++)
            {
                var entry = perPlatform.GetArrayElementAtIndex(i);
                if (entry.FindPropertyRelative("first").stringValue == "WebGL")
                    entry.FindPropertyRelative("second").intValue = pc;
            }
            settings.ApplyModifiedPropertiesWithoutUndo();
            AssetDatabase.SaveAssets();
        }
    }
}
