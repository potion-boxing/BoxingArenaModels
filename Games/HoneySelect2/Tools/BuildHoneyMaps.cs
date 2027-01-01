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

    // HS2: remove UV-dependent colour selection for static palette geometry.
    // Keep identical tint/emission multipliers across slots for RingOnly's
    // renderer-wide property block. Decals, screens and skinned ropes stay intact.
    static void BakeSwatches(Renderer renderer, Mesh mesh, Material source)
    {
        var palette = source.mainTexture as Texture2D;
        if (!(renderer is MeshRenderer) || !palette || palette.filterMode != FilterMode.Point ||
            palette.width * palette.height <= 1 || source.shader.name != "Standard") return;
        var colors = palette.GetPixels32();
        var uv = mesh.uv;
        var indices = mesh.triangles;
        var cells = new int[uv.Length];
        for (int i = 0; i < uv.Length; ++i)
            cells[i] = Mathf.FloorToInt(uv[i].x * palette.width) +
                       Mathf.FloorToInt(uv[i].y * palette.height) * palette.width;
        var groups = new List<int>[colors.Length];
        for (int i = 0; i < indices.Length; i += 3)
        {
            int cell = cells[indices[i]];
            if (cells[indices[i + 1]] != cell || cells[indices[i + 2]] != cell)
                throw new Exception("Mixed palette triangle " + mesh.name);
            if (groups[cell] == null) groups[cell] = new List<int>();
            for (int j = 0; j < 3; ++j) groups[cell].Add(indices[i + j]);
        }
        var materials = new List<Material>();
        mesh.subMeshCount = Array.FindAll(groups, g => g != null).Length;
        for (int i = 0; i < groups.Length; i++)
        {
            if (groups[i] == null) continue;
            var color = new Texture2D(1, 1, TextureFormat.RGBA32, false);
            color.SetPixels32(new[] { colors[i] });
            color.Apply(false);
            var mat = new Material(source) { name = source.name + " solid " + i, mainTexture = color };
            if (source.GetTexture("_EmissionMap") == palette) mat.SetTexture("_EmissionMap", color);
            mesh.SetTriangles(groups[i].ToArray(), materials.Count, false);
            materials.Add(mat);
        }
        renderer.sharedMaterials = materials.ToArray();
        if (mesh.triangles.Length != indices.Length) throw new Exception("Palette triangle loss " + mesh.name);
    }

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
            BakeSwatches(r, mesh, mat);
            foreach (var slot in r.sharedMaterials)
            foreach (Object asset in new Object[] { mesh, slot, slot.mainTexture, slot.HasProperty("_BumpMap") ? slot.GetTexture("_BumpMap") : null })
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
