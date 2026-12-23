using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using Debug = UnityEngine.Debug;
using Application = UnityEngine.Application;

namespace DontCallMe.Editor.Build
{
    /// <summary>
    /// The desktop builds for playtests and demos. Tools → Don't Call Me → Build → Mac / Windows writes
    /// the player to Builds/Mac/DontCallMe.app or Builds/Windows/DontCallMe.exe and zips it as
    /// Builds/DontCallMe-Mac.zip or Builds/DontCallMe-Windows.zip, the files to hand out. The Mac app
    /// runs on Intel and Apple Silicon and is not signed: the first time, right-click it and pick Open.
    /// Windows is 64-bit, Mono, so it builds from a Mac too. From a shell:
    /// Unity -batchmode -quit -projectPath . -buildTarget OSXUniversal -executeMethod DontCallMe.Editor.Build.DesktopBuild.BuildBoth
    /// </summary>
    public static class DesktopBuild
    {
        const string Name = "DontCallMe";
        public const string MacFolder = "Builds/Mac";
        public const string WindowsFolder = "Builds/Windows";
        public const string MacZip = "Builds/DontCallMe-Mac.zip";
        public const string WindowsZip = "Builds/DontCallMe-Windows.zip";

        const string WindowsIcon = "Assets/_Game/UI/Icon/icon_win.png";
        // macOS draws its icons with a margin and a shadow of their own.
        const string MacIcon = "Assets/_Game/UI/Icon/icon_mac.png";

        static readonly string[] Scenes =
        {
            "Assets/_Game/Scenes/Home.unity", "Assets/_Game/Scenes/Room.unity", "Assets/_Game/Scenes/End.unity",
            "Assets/_Game/Scenes/Story.unity",
        };

        [MenuItem("Tools/Don't Call Me/Build/Mac")]
        public static void BuildMac() => Finish(Mac());

        [MenuItem("Tools/Don't Call Me/Build/Windows")]
        public static void BuildWindows() => Finish(Windows());

        [MenuItem("Tools/Don't Call Me/Build/Mac and Windows")]
        public static void BuildBoth() => Finish(Mac() && Windows());

        static bool Mac()
        {
#if UNITY_EDITOR_OSX
            // The Mac module ships with a Mac editor; elsewhere the build keeps its architecture setting.
            UnityEditor.OSXStandalone.UserBuildSettings.architecture = UnityEditor.Build.OSArchitecture.x64ARM64;
#endif
            string app = MacFolder + "/" + Name + ".app";
            UseIcon(MacIcon);
            bool built = Player(MacFolder, app, BuildTarget.StandaloneOSX);
            UseIcon(null);
            if (!built)
                return false;
            if (File.Exists(MacZip))
                File.Delete(MacZip);
#if UNITY_EDITOR_OSX
            // ditto keeps the app's executable bits and its bundle layout, which a plain zip loses.
            using (var ditto = Process.Start(new ProcessStartInfo("/usr/bin/ditto", $"-c -k --sequesterRsrc --keepParent \"{app}\" \"{MacZip}\"") { UseShellExecute = false }))
                ditto.WaitForExit();
#else
            ZipFile.CreateFromDirectory(MacFolder, MacZip);
#endif
            return Zipped(MacZip);
        }

        static bool Windows()
        {
            if (!Player(WindowsFolder, WindowsFolder + "/" + Name + ".exe", BuildTarget.StandaloneWindows64))
                return false;
            // Burst's debug symbols are for crash reports on this machine, not for players.
            foreach (string dir in Directory.GetDirectories(WindowsFolder, "*DoNotShip"))
                Directory.Delete(dir, true);
            if (File.Exists(WindowsZip))
                File.Delete(WindowsZip);
            ZipFile.CreateFromDirectory(WindowsFolder, WindowsZip);
            return Zipped(WindowsZip);
        }

        static bool Player(string folder, string location, BuildTarget target)
        {
            if (Directory.Exists(folder))
                Directory.Delete(folder, true);
            Directory.CreateDirectory(folder);
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = Scenes, locationPathName = location, target = target, targetGroup = BuildTargetGroup.Standalone, options = BuildOptions.None,
            });
            var summary = report.summary;
            if (summary.result == BuildResult.Succeeded)
            {
                Debug.Log($"[DesktopBuild] {target} built in {summary.totalTime.TotalSeconds:0} s.");
                return true;
            }
            Debug.LogError($"[DesktopBuild] The {target} build did not succeed: {summary.result}, {summary.totalErrors} errors.");
            return false;
        }

        /// <summary>The desktop players' icon for the next build; null goes back to the project's icon.</summary>
        static void UseIcon(string path)
        {
            var icon = path != null ? AssetDatabase.LoadAssetAtPath<Texture2D>(path) : null;
            var icons = new Texture2D[icon != null ? PlayerSettings.GetIconSizes(NamedBuildTarget.Standalone, IconKind.Any).Length : 0];
            for (int i = 0; i < icons.Length; i++)
                icons[i] = icon;
            PlayerSettings.SetIcons(NamedBuildTarget.Standalone, icons, IconKind.Any);
        }

        /// <summary>
        /// Writes how the players present themselves into the project settings: the game's icon
        /// (Tools/ArtGen/app_icon.py draws it), no Unity splash before the title, a window that can be
        /// resized. Needed again only when the icon's file is new.
        /// </summary>
        [MenuItem("Tools/Don't Call Me/Build/Set Up Icon and Splash")]
        public static void SetUp()
        {
            foreach (string path in new[] { WindowsIcon, MacIcon })
            {
                var importer = (TextureImporter)AssetImporter.GetAtPath(path);
                importer.textureType = TextureImporterType.GUI;
                importer.npotScale = TextureImporterNPOTScale.None;
                importer.mipmapEnabled = false;
                importer.alphaIsTransparency = true;
                importer.maxTextureSize = 1024;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.SaveAndReimport();
            }
            PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { AssetDatabase.LoadAssetAtPath<Texture2D>(WindowsIcon) }, IconKind.Any);
            UseIcon(null);
            PlayerSettings.SplashScreen.show = false;
            PlayerSettings.resizableWindow = true;
            AssetDatabase.SaveAssets();
            Debug.Log("[DesktopBuild] Icon and splash are set.");
        }

        static bool Zipped(string zip)
        {
            if (!File.Exists(zip))
            {
                Debug.LogError($"[DesktopBuild] {zip} was not written.");
                return false;
            }
            Debug.Log($"[DesktopBuild] {zip} ({new FileInfo(zip).Length / 1048576} MB).");
            return true;
        }

        static void Finish(bool ok)
        {
            if (Application.isBatchMode)
                EditorApplication.Exit(ok ? 0 : 1);
        }
    }
}
