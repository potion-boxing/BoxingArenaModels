using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;

public static class BuildStudioTest
{
    public static void Run()
    {
#if HS1 || HS2 || COM3D2
        var project = Environment.GetEnvironmentVariable("SKYLINE_TEST_PROJECT");
        if (string.IsNullOrEmpty(project) ||
            Path.GetFullPath(Application.dataPath) != Path.GetFullPath(Path.Combine(project, "Assets")))
#else
        string pathRoot = Application.dataPath.Replace('\\', '/');
        if (!pathRoot.EndsWith("/.work/kk/Native562/Assets") && !pathRoot.EndsWith("/.work/kks/Native562/Assets") &&
            !pathRoot.EndsWith("/.work/kks/Native2019/Assets"))
#endif
            throw new InvalidOperationException();
        var empty = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
#if HS1 || HS2 || COM3D2
        PlayerSettings.productName = Environment.GetEnvironmentVariable("SKYLINE_TEST_PRODUCT");
        GameObject.CreatePrimitive(PrimitiveType.Cube).SetActive(false);
#endif
        const string path = "Assets/SkylineTest.unity";
        if (!EditorSceneManager.SaveScene(empty, path)) throw new Exception("Cannot save test scene");
        var output = Environment.GetEnvironmentVariable("SKYLINE_PLAYER");
        Directory.CreateDirectory(output);
        PlayerSettings.defaultScreenWidth = 480;
        PlayerSettings.defaultScreenHeight = 270;
#if UNITY_2019_4_OR_NEWER
        PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
#else
        PlayerSettings.defaultIsFullScreen = false;
#endif
        PlayerSettings.runInBackground = true;
#if UNITY_2019_4_OR_NEWER
        var report = BuildPipeline.BuildPlayer(new[] { path }, Path.Combine(output, "SkylineCheck.exe"),
            BuildTarget.StandaloneWindows64, BuildOptions.None);
        if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            throw new Exception(report.summary.result.ToString());
#else
        PlayerSettings.displayResolutionDialog = ResolutionDialogSetting.Disabled;
        string error = BuildPipeline.BuildPlayer(new[] { path }, Path.Combine(output, "SkylineCheck.exe"),
            BuildTarget.StandaloneWindows64, BuildOptions.None);
        if (!String.IsNullOrEmpty(error)) throw new Exception(error);
#endif
        Debug.Log("SKYLINE PLAYER PASS");
    }
}
