using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Potion.Boxing;
using Object = UnityEngine.Object;

public static class BuildHoneyMaps
{
    static readonly string[] Names = { "Arena", "Training", "WeighIn" };
    const string Folder = "Assets/Skyline/";

    static string Scene(string key, string slug, string input)
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var map = new GameObject("Map");
        map.layer = 11;
        var set = StudioSet.Load(input, key, 11);
        set.Root.name = "Skyline_" + key;
        set.Root.transform.SetParent(map.transform, false);
        set.Place(true, 10f);
        StudioRopes.Build(set.Root.transform, key);
        var sun = new GameObject("Directional Light_01").AddComponent<Light>();
        sun.transform.SetParent(map.transform, false);
        sun.type = LightType.Directional;
        sun.transform.rotation = Quaternion.Euler(45f, -35f, 0f);
        sun.cullingMask = 1 << 11;
        sun.intensity = .85f;
        RenderSettings.sun = sun;
        RenderSettings.skybox = null;
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.45f, .46f, .50f);
        var path = Folder + slug;
        var saved = new HashSet<Object>();
        foreach (var r in set.Root.GetComponentsInChildren<Renderer>(true))
        {
            Mesh mesh = r is SkinnedMeshRenderer ? ((SkinnedMeshRenderer)r).sharedMesh : r.GetComponent<MeshFilter>().sharedMesh;
            var mat = r.sharedMaterial;
            // Studio can supply a view-dependent environment unrelated to the
            // indoor set. Keep direct highlights, albedo, normals and emission.
            // Only change the materials we bake, never Studio's global lighting.
            if (mat.shader.name == "Standard" && mat.HasProperty("_GlossyReflections"))
            {
                mat.SetFloat("_GlossyReflections", 0f);
                mat.EnableKeyword("_GLOSSYREFLECTIONS_OFF");
                r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            }
            foreach (Object asset in new Object[] { mesh, mat, mat.mainTexture, mat.HasProperty("_BumpMap") ? mat.GetTexture("_BumpMap") : null })
            {
                if (!asset || !saved.Add(asset)) continue;
                if (asset is Texture2D) asset.name = slug + saved.Count;
                if (saved.Count == 1) AssetDatabase.CreateAsset(asset, path + ".asset");
                else AssetDatabase.AddObjectToAsset(asset, path + ".asset");
            }
        }
        AssetDatabase.SaveAssets();
        if (!EditorSceneManager.SaveScene(scene, path + ".unity")) throw new Exception(key);
        return path + ".unity";
    }

    public static void Build()
    {
        if (Application.unityVersion != "2018.4.11f1" && Application.unityVersion != "5.6.2f1") throw new Exception(Application.unityVersion);
        string input = Environment.GetEnvironmentVariable("SKYLINE_STAGE");
        string output = Path.Combine(input, "bundles");
        Directory.CreateDirectory(output);
        Directory.CreateDirectory(Folder);
        AssetDatabase.Refresh();
        var builds = new List<AssetBundleBuild>();
        foreach (var key in Names)
        {
            var slug = "skyline_boxing_" + key.ToLowerInvariant();
            builds.Add(new AssetBundleBuild
            {
                assetBundleName = "map/scene/" + slug + ".unity3d",
                assetNames = new[] { Scene(key, slug, input) }
            });
        }
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var manifest = BuildPipeline.BuildAssetBundles(output, builds.ToArray(),
            BuildAssetBundleOptions.ChunkBasedCompression | BuildAssetBundleOptions.StrictMode, BuildTarget.StandaloneWindows64);
        if (!manifest || manifest.GetAllAssetBundles().Length != 3) throw new Exception("HS2 bundle count");
        foreach (var build in builds)
        {
            if (manifest.GetAllDependencies(build.assetBundleName).Length != 0) throw new Exception("Unexpected dependency");
            var bundle = AssetBundle.LoadFromFile(Path.Combine(output, build.assetBundleName));
            if (!bundle || !bundle.isStreamedSceneAssetBundle || bundle.GetAllScenePaths().Length != 1 ||
                !String.Equals(bundle.GetAllScenePaths()[0], build.assetNames[0], StringComparison.OrdinalIgnoreCase)) throw new Exception(build.assetBundleName);
            bundle.Unload(true);
        }
        Debug.Log("SKYLINE NATIVE BUNDLES PASS");
    }
}
