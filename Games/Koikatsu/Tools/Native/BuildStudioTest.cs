using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;

public static class BuildStudioTest
{
    public static void Run()
    {
        if (!Application.dataPath.Replace('\\','/').EndsWith("/.work/kk/Native562/Assets"))
            throw new InvalidOperationException();
        var empty = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        const string path = "Assets/SkylineTest.unity";
        if (!EditorSceneManager.SaveScene(empty,path)) throw new Exception("Cannot save test scene");
        var output = Environment.GetEnvironmentVariable("SKYLINE_PLAYER");
        Directory.CreateDirectory(output);
        PlayerSettings.defaultScreenWidth = 480;
        PlayerSettings.defaultScreenHeight = 270;
        PlayerSettings.defaultIsFullScreen = false;
        PlayerSettings.runInBackground = true;
        PlayerSettings.displayResolutionDialog = ResolutionDialogSetting.Disabled;
        string error = BuildPipeline.BuildPlayer(new [] {path},Path.Combine(output,"SkylineCheck.exe"),
            BuildTarget.StandaloneWindows64,BuildOptions.None);
        if (!String.IsNullOrEmpty(error)) throw new Exception(error);
        Debug.Log("SKYLINE PLAYER PASS");
    }
}
