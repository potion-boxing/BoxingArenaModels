using UnityEngine;
using UnityEngine.Rendering;
using System.IO;

public static class VerifyShadows
{
    static void RequireShadow(int count, string name) { if (count < 500) throw new System.Exception("Missing canvas shadow: " + name); }
    public static void Test(string name)
    {
        var camera = new GameObject("Camera").AddComponent<Camera>();
        camera.cullingMask = 1 << 11;
        camera.fieldOfView = 50;
        var key = new GameObject("Key").AddComponent<Light>();
        key.type = LightType.Directional;
        key.transform.rotation = Quaternion.Euler(55, 30, 0);
        key.cullingMask = 1 << 11;
        Run(camera, key, Vector3.zero, name);
        if (name == "Training") Run(camera, key, Vector3.right * 11.3f, "East");
        Object.DestroyImmediate(camera.gameObject);
        Object.DestroyImmediate(key.gameObject);
    }
    static Color32[] Read(Camera camera, RenderTexture target, string name)
    {
        camera.Render();
        RenderTexture.active = target;
        var image = new Texture2D(target.width, target.height, TextureFormat.RGB24, false);
        image.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0);
        image.Apply();
        var pixels = image.GetPixels32();
        File.WriteAllBytes(Path.Combine(System.Environment.GetEnvironmentVariable("SKYLINE_CAPTURES"), name + ".png"), image.EncodeToPNG());
        Object.DestroyImmediate(image);
        return pixels;
    }

    public static void Run(Camera camera, Light key, Vector3 center, string name)
    {
        QualitySettings.shadows = ShadowQuality.All;
        QualitySettings.shadowDistance = 40;
        QualitySettings.shadowResolution = ShadowResolution.High;
        key.shadows = LightShadows.Hard;
        key.shadowBias = .02f;
        key.shadowNormalBias = .1f;
        var prop = GameObject.CreatePrimitive(PrimitiveType.Capsule);
        prop.layer = 11;
        prop.transform.position = center + new Vector3(-.35f, .9f, 0);
        prop.transform.localScale = new Vector3(.55f, .9f, .55f);
        var caster = prop.GetComponent<Renderer>();
        camera.transform.position = center + new Vector3(0, 3.4f, -1.7f);
        camera.transform.LookAt(center);
        var prev = RenderTexture.active;
        var target = new RenderTexture(640, 360, 24);
        camera.targetTexture = target;
        // Same camera and caster, only shadow casting changes between shots.
        caster.shadowCastingMode = ShadowCastingMode.Off;
        var a = Read(camera, target, name + "FullOff");
        caster.shadowCastingMode = ShadowCastingMode.On;
        var b = Read(camera, target, name + "FullOn");
        int count = 0;
        for (int i = 0; i < a.Length; i++) if (a[i].r - b[i].r > 12) count++;
        Debug.Log("SKYLINE SHADOW " + name + " pixels " + count);
        RequireShadow(count, name);
        prop.SetActive(false);
        key.shadows = LightShadows.None;
        camera.targetTexture = null;
        RenderTexture.active = prev;
        Object.DestroyImmediate(target);
        Object.DestroyImmediate(prop);
    }
}
