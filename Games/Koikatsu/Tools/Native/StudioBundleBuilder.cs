using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Potion.Boxing;
using Object = UnityEngine.Object;

public static class StudioBundleBuilder
{
    static readonly string[] Maps = { "Arena", "Training", "WeighIn" };
    const string Generated = "Assets/Generated/";
    static readonly string Input = Environment.GetEnvironmentVariable("SKYLINE_STAGE");
    static readonly string Output = Environment.GetEnvironmentVariable("SKYLINE_BUNDLES");

    static void Require(bool result, string message)
    {
        if (!result) throw new InvalidOperationException(message);
    }

    static GameObject Child(Transform parent, string name)
    {
        GameObject go = new GameObject(name);
        go.transform.SetParent(parent, false);
        return go;
    }

    static void Lighting(GameObject map)
    {
        Light sun = Child(map.transform, "Sunlight").AddComponent<Light>();
        sun.gameObject.tag = "Sun";
        sun.type = LightType.Directional;
        sun.cullingMask = 1 << 11;
        sun.shadows = LightShadows.Soft;
        sun.renderMode = LightRenderMode.ForcePixel;
        sun.shadowStrength = .8f;
        sun.shadowBias = .002f;
        sun.shadowNormalBias = .8f;
        sun.shadowNearPlane = .1f;
        sun.intensity = 1f;
        sun.transform.localEulerAngles = new Vector3(57, -29, 0);
        Transform source = Child(sun.transform, "SunShaftSource").transform;
        source.localPosition = new Vector3(0, 0, -100);
        var data = map.AddComponent<SunLightInfo>();
        var serial = new SerializedObject(data);
        serial.FindProperty("_targetLight").objectReferenceValue = sun;
        var infos = serial.FindProperty("_infos");
        infos.arraySize = 1;
        infos.arraySize = infos.GetArrayElementAtIndex(0).FindPropertyRelative("type").enumNames.Length;
        for (int i = 0; i < infos.arraySize; i++)
        {
            var info = infos.GetArrayElementAtIndex(i);
            info.FindPropertyRelative("type").enumValueIndex = i;
            info.FindPropertyRelative("angle").vector3Value = sun.transform.localEulerAngles;
            info.FindPropertyRelative("color").colorValue = Color.white;
            info.FindPropertyRelative("intensity").floatValue = sun.intensity;
            info.FindPropertyRelative("fogUse").boolValue = false;
            info.FindPropertyRelative("fogEnd").floatValue = 350;
            info.FindPropertyRelative("sunShaftsTransform").objectReferenceValue = source;
            info.FindPropertyRelative("sunShaftsColor").colorValue = Color.black;
        }
        serial.ApplyModifiedProperties();
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.4f, .43f, .5f);
        RenderSettings.fog = false;
        RenderSettings.skybox = null;
    }

    static string Scene(string name, int id)
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var map = new GameObject("Map");
        var set = SkylineSet.Load(Path.Combine(Input, name + ".skymap"));
        set.Root.name = "Room";
        set.Root.transform.SetParent(map.transform, false);
        StudioRopes.Build(set.Root.transform, name);
        // Keep Map at identity so Studio can reposition it without losing the focus offset.
        string credit = "Skyline Boxing | potion-boxing | " + name;
        Child(map.transform, credit).SetActive(false);
        Lighting(map);
        string path = Generated + "Skyline" + name;
        string assets = path + ".asset";
        var saved = new HashSet<Object>();
        foreach (var part in set.Root.GetComponentsInChildren<Renderer>())
        {
            if (part.transform.parent.name == "Ring")
                part.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            Material mat = part.sharedMaterial;
            Mesh mesh = part is SkinnedMeshRenderer ? ((SkinnedMeshRenderer)part).sharedMesh : part.GetComponent<MeshFilter>().sharedMesh;
            foreach (Object obj in new Object[] { mesh, mat, mat.mainTexture, mat.HasProperty("_BumpMap") ? mat.GetTexture("_BumpMap") : null })
            {
                if (!obj || !saved.Add(obj)) continue;
                if (obj is Texture2D) obj.name = "Skyline " + name + " " + saved.Count;
                if (saved.Count == 1) AssetDatabase.CreateAsset(obj, assets);
                else AssetDatabase.AddObjectToAsset(obj, assets);
            }
        }
        AssetDatabase.SaveAssets();
        string scenePath = path + ".unity";
        Require(EditorSceneManager.SaveScene(scene, scenePath), "Cannot save " + name);
        File.WriteAllText(Path.Combine(Output, name + ".json"), set.Credits);
        // No camera masking triggers. Supply a valid, inactive map list entry.
        File.WriteAllText(Generated + "map_col_" + id + ".txt", credit + "\t" + credit);
        AssetDatabase.Refresh();
        EditorSceneManager.OpenScene(scenePath);
        var room = GameObject.Find("Map/Room");
        Require(room && room.GetComponentsInChildren<Renderer>().Length == set.Batches, name);
        int count = 0;
        foreach (var part in room.GetComponentsInChildren<Renderer>())
        {
            Mesh m = part is SkinnedMeshRenderer ? ((SkinnedMeshRenderer)part).sharedMesh : part.GetComponent<MeshFilter>().sharedMesh;
            Require(m && part.sharedMaterial && part.sharedMaterial.mainTexture && part.gameObject.layer == 11, "Invalid " + part.name);
            count += m.triangles.Length / 6;
        }
        Require(count == set.Triangles, "Geometry changed in " + name);
        Debug.Log("SKYLINE SCENE " + name + " " + count + " triangles " + set.Batches + " batches");
        return scenePath;
    }

    public static void Build()
    {
        string project = Application.dataPath.Replace('\\', '/');
        bool sunshine = project.EndsWith("/.work/kks/Native2019/Assets");
        Require(Application.unityVersion == (sunshine ? "2019.4.9f1" : "5.6.2f1"), Application.unityVersion);
        Require(sunshine || project.EndsWith("/.work/kks/Native562/Assets") || project.EndsWith("/.work/kk/Native562/Assets"), "Use isolated project");
        Require(LayerMask.NameToLayer("Map") == 11, "Missing Koikatsu layer");
        Directory.CreateDirectory(Output);
        Directory.CreateDirectory(Generated);
        AssetDatabase.Refresh();
        var jobs = new List<AssetBundleBuild>();
        var masks = new List<string>();
        for (int i = 0; i < Maps.Length; ++i)
        {
            int id = 58210 + i;
            string scene = Scene(Maps[i], id);
            jobs.Add(new AssetBundleBuild
            {
                assetBundleName = "map/scene/potion_skyline_" + Maps[i].ToLowerInvariant() + ".unity3d",
                assetNames = new[] { scene }
            });
            masks.Add(Generated + "map_col_" + id + ".txt");
        }
        jobs.Add(new AssetBundleBuild { assetBundleName = "h/list/potion_skyline.unity3d", assetNames = masks.ToArray() });
        var empty = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var manifest = BuildPipeline.BuildAssetBundles(Output, jobs.ToArray(),
            BuildAssetBundleOptions.ForceRebuildAssetBundle | BuildAssetBundleOptions.ChunkBasedCompression | BuildAssetBundleOptions.StrictMode, BuildTarget.StandaloneWindows64);
        Require(manifest != null && manifest.GetAllAssetBundles().Length == 4, "Missing bundle");
        foreach (var job in jobs)
        {
            Require(manifest.GetAllDependencies(job.assetBundleName).Length == 0, "Unexpected dependency");
            var ab = AssetBundle.LoadFromFile(Path.Combine(Output, job.assetBundleName));
            Require(ab, job.assetBundleName);
            if (job.assetBundleName.StartsWith("map/"))
                Require(ab.isStreamedSceneAssetBundle && ab.GetAllScenePaths().Single().Equals(job.assetNames[0], StringComparison.OrdinalIgnoreCase), "Scene name");
            else
                foreach (string mask in masks)
                    Require(ab.LoadAsset<TextAsset>(Path.GetFileNameWithoutExtension(mask)), "Missing mask " + mask);
            ab.Unload(true);
        }
        Debug.Log("SKYLINE BUNDLES PASS");
    }
}
