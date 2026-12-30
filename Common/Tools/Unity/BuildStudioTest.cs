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
        if (!Application.dataPath.Replace('\\', '/').EndsWith("/.work/kk/Native562/Assets"))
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
        PlayerSettings.defaultIsFullScreen = false;
        PlayerSettings.runInBackground = true;
        PlayerSettings.displayResolutionDialog = ResolutionDialogSetting.Disabled;
        string error = BuildPipeline.BuildPlayer(new[] { path }, Path.Combine(output, "SkylineCheck.exe"),
            BuildTarget.StandaloneWindows64, BuildOptions.None);
        if (!String.IsNullOrEmpty(error)) throw new Exception(error);
        Debug.Log("SKYLINE PLAYER PASS");
    }
}
