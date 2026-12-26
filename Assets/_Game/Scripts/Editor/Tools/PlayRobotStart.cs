using DontCallMe.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace DontCallMe.Editor.Tools
{
    /// <summary>
    /// Starts <see cref="PlayRobot"/> from a shell (Tools/Robot/robot.sh runs Unity in batchmode with
    /// -executeMethod DontCallMe.Editor.Tools.PlayRobotStart.Go). The robot wipes the saves and quits the editor when
    /// it is done, so it only starts in the copy of the project made for it.
    /// </summary>
    public static class PlayRobotStart
    {
        public static void Go()
        {
            if (!PlayerSettings.productName.StartsWith(PlayRobot.ProductName))
            {
                Debug.LogError("[PlayRobot] This is not the robot's own copy of the project: start it with Tools/Robot/robot.sh.");
                EditorApplication.Exit(1);
                return;
            }
            PlayerSettings.runInBackground = true;
            // Play mode with a fresh domain and fresh scenes, as in a build.
            EditorSettings.enterPlayModeOptionsEnabled = true;
            EditorSettings.enterPlayModeOptions = EnterPlayModeOptions.None;
            EditorSceneManager.OpenScene("Assets/_Game/Scenes/Home.unity");
            EditorApplication.EnterPlaymode();
        }
    }
}
