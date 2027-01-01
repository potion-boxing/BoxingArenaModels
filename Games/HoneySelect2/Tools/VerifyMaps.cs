using UnityEngine;
using UnityEngine.SceneManagement;
using System;
using System.IO;
using System.Collections;
using System.Linq;
using Potion.Boxing;

public partial class VerifyStudioMaps
{
    static void CheckSwatches(Renderer[] parts, string name)
    {
        int solids = 0, triangles = 0;
        foreach (var part in parts.OfType<MeshRenderer>())
        {
            Mesh mesh = part.GetComponent<MeshFilter>().sharedMesh;
            var slots = part.sharedMaterials;
            Check(mesh.subMeshCount == slots.Length, "material count " + mesh.name);
            for (int i = 0; i < slots.Length; ++i)
            {
                var mat = slots[i];
                Check(mat && mat.mainTexture, "missing texture " + mesh.name);
                if (!mat.name.Contains(" solid "))
                {
                    Check(mat.mainTexture.filterMode != FilterMode.Point ||
                          mat.mainTexture.width * mat.mainTexture.height == 1, "static palette left " + mesh.name);
                    continue;
                }
                // Self-lit strips use constant emission without an emission texture.
                var emission = mat.GetTexture("_EmissionMap");
                Check(mat.mainTexture.width == 1 && mat.mainTexture.height == 1 &&
                      (!emission || emission == mat.mainTexture), "swatch mismatch " + mat.name);
                Check(mat.color == slots[0].color && mat.GetColor("_EmissionColor") == slots[0].GetColor("_EmissionColor"),
                      "blackout tint " + mat.name);
                var count = mesh.GetTriangles(i).Length;
                Check(count > 0 && count % 3 == 0, "empty swatch " + mat.name);
                triangles += count / 3;
                solids++;
            }
        }
        Check(solids > 0, name + " missing solid surfaces");
        Debug.Log("SKYLINE SWATCH PASS " + name + " materials=" + solids + " two-sided triangles=" + triangles);
    }

    // Compare identical views with and without a saturated environment reflection.
    // Keep direct lighting intact and measure only pixels that turn red.
    static void CheckAngles(Camera cam, Vector3 eye, Vector3 look, string name)
    {
        var mode = RenderSettings.defaultReflectionMode;
        var original = RenderSettings.customReflection;
        float strength = RenderSettings.reflectionIntensity;
        var oldTarget = cam.targetTexture;
        var oldActive = RenderTexture.active;
        var rt = RenderTexture.GetTemporary(384, 216, 24);
        var image = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
        var cube = new Cubemap(16, TextureFormat.RGBA32, false);
        int peak = 0, total = 0, visible = 0;
        try
        {
            for (int face = 0; face < 6; face++)
                cube.SetPixels(Enumerable.Repeat(face == 0 || face == 4 ? Color.red : Color.black, 256).ToArray(), (CubemapFace)face);
            cube.Apply();
            RenderSettings.defaultReflectionMode = UnityEngine.Rendering.DefaultReflectionMode.Custom;
            RenderSettings.customReflection = cube;
            cam.targetTexture = rt;
            for (int i = 0; i < 12; ++i)
            {
                cam.transform.position = look + Quaternion.Euler(0, 30 * i, 0) * (eye - look);
                cam.transform.LookAt(look);
                Color32[] before = null;
                for (int pass = 0; pass < 2; ++pass)
                {
                    RenderSettings.reflectionIntensity = pass;
                    cam.Render();
                    RenderTexture.active = rt;
                    image.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
                    var pixels = image.GetPixels32();
                    if (pass == 0)
                    {
                        before = pixels;
                        visible += pixels.Count(p => p.g > 90 && p.b > 90);
                        continue;
                    }
                    int changed = 0;
                    for (int j = 0; j < pixels.Length; j++)
                        if (pixels[j].r > before[j].r + 16 && pixels[j].r > pixels[j].g + 16) changed++;
                    peak = Math.Max(peak, changed);
                    total += changed;
                }
            }
            Debug.Log("SKYLINE ANGLES " + name + " peak=" + peak + " total=" + total);
            Check(visible > 1000 && total == 0, name + " reflection colour stability");
        }
        finally
        {
            cam.targetTexture = oldTarget;
            RenderTexture.active = oldActive;
            RenderSettings.customReflection = original;
            RenderSettings.defaultReflectionMode = mode;
            RenderSettings.reflectionIntensity = strength;
            RenderTexture.ReleaseTemporary(rt);
            Destroy(image);
            Destroy(cube);
        }
    }

    IEnumerator TestMaps(Camera cam)
    {
        var keyLight = new GameObject("Key").AddComponent<Light>();
        keyLight.type = LightType.Directional;
        keyLight.transform.rotation = Quaternion.Euler(55, 30, 0);
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = Color.white * .65f;
        int i = 0;
        foreach (string name in new[] { "Arena", "Training", "WeighIn" })
        {
            string slug = "skyline_boxing_" + name.ToLowerInvariant();
            var bundle = AssetBundle.LoadFromFile(Path.Combine(Root, slug + ".unity3d"));
            Check(bundle && bundle.isStreamedSceneAssetBundle, "scene bundle");
            yield return SceneManager.LoadSceneAsync(slug, LoadSceneMode.Additive);
            var scene = SceneManager.GetSceneByName(slug);
            var mapObject = scene.GetRootGameObjects().Single(o => o.name == "Map");
            var set = SkylineSet.View(mapObject.transform.Find("Skyline_" + name).gameObject, name);
            Check(set.Root.transform.localScale == Vector3.one * 10, "default scale");
            set.Place(true, 1);
            {
                var room = set.Root.transform;
                StudioCore.SetRoom(room, name);
                VerifyRingOnly.CheckPhoto(room, name);
                Check(name != "Arena" || room.Find("SkylineRopes_Main"), "embedded rig");
                if (name == "Arena")
                {
                    Check(StudioCore.Arena == room, "arena independent of ropes");
                    set.Place(true, 1);
                    VerifyRingOnly.Test(room);
                    VerifyProduction.Run(cam, room);
                    yield return null;
                    set.Place(true, 10);
                    VerifyRingOnly.Test(room);
                    VerifyProduction.Run(cam, room);
                    set.Place(true, 1);
                    yield return null;
                }
                else Check(!StudioCore.Arena, "arena-only effects");
                var ropes = new RoomRopes();
                ropes.Start(gameObject);
                ropes.Stop();
                ropes.Start(gameObject);
                Check(room.GetComponentsInChildren<Renderer>().Length == new[] { 109, 75, 28 }[i++], "metadata");
                Check(room.Find("Skyline Boxing | potion-boxing | " + name), "embedded credit");
                Check(Mathf.Abs(room.position.y + (name == "WeighIn" ? 0.16f : 1f)) < .001f, "floor");
                var parts = mapObject.GetComponentsInChildren<Renderer>();
                CheckSwatches(parts, name);
                foreach (var r in parts)
                    Check(r.gameObject.layer == 11 && r.sharedMaterial.mainTexture && r.sharedMaterial.shader.isSupported, "material");
                var target = parts.First(r => r.sharedMaterial.shader.name == "Standard");
                foreach (var part in parts.Where(r => r.sharedMaterial.shader.name == "Standard"))
                    Check(part.reflectionProbeUsage == UnityEngine.Rendering.ReflectionProbeUsage.Off &&
                          part.sharedMaterial.IsKeywordEnabled("_GLOSSYREFLECTIONS_OFF") &&
                          part.sharedMaterial.GetFloat("_GlossyReflections") == 0f, name + " reflection settings");
                var original = target.sharedMaterial;
                var replacement = new Material(original);
                replacement.shader = Shader.Find("Sprites/Default");
                target.sharedMaterial = replacement;
                set.Place(true, 10);
                yield return null;
                Check(target.sharedMaterial == replacement && replacement.shader.name == "Sprites/Default", "shader override");
                target.sharedMaterial = original;
                Destroy(replacement);
                set.Place(true, 1);
                Debug.Log("SKYLINE SHADER OVERRIDE PASS " + name);
                yield return null;
                var eye = name == "Training" ? new Vector3(10, 3.6f, -8.45f) :
                          name == "WeighIn" ? new Vector3(-3.8f, 1.65f, -4.25f) : new Vector3(-6, 4, 8);
                var look = name == "Training" ? new Vector3(-4.6f, 1.8f, 5.4f) :
                           name == "WeighIn" ? new Vector3(.55f, 1.72f, 3) : 2 * Vector3.up;
                Capture(cam, eye + room.position, look + room.position, name);
                CheckAngles(cam, eye + room.position, look + room.position, name);
                if (name == "Arena")
                {
                    Capture(cam, new Vector3(0, 4, -.001f), Vector3.zero, "LogoMain");
                    var rig = TestRig(cam, room, "Main");
                    VerifyMapList.Run(); var controller = cam.gameObject.AddComponent<Studio.CameraControl>();
                    foreach (float scale in new float[] { 1f, 10f })
                    {
                        set.Place(true, scale);
                        VerifyClearance.Run(rig, scale);
                        var panel = gameObject.AddComponent<RopePanel>();
                        panel.SceneryLayer = 11;
                        panel.Toggle();
                        Vector3 grip = rig.Node(3, 12);
                        cam.transform.position = grip + scale * new Vector3(-3, .5f, 1.2f);
                        cam.transform.LookAt(grip);
                        Vector2 mouse = cam.WorldToScreenPoint(grip);
                        Check(panel.Pointer(cam, EventType.MouseDown, mouse, false, false) && controller.enabled && controller.noCtrlCondition(), "block mouse input");
                        Vector2 goal = cam.WorldToScreenPoint(grip + scale * new Vector3(.12f, .04f, 0));
                        panel.Pointer(cam, EventType.MouseDrag, goal, false, false);
                        Check(Vector2.Distance(cam.WorldToScreenPoint(rig.Node(3, 12)), goal) < .15f, "scaled drag");
                        panel.Pointer(cam, EventType.MouseDrag, goal + Vector2.up * 8, true, false);
                        Check((rig.Node(3, 12).x - grip.x) / scale > .12f, "scaled shift");
                        panel.enabled = false;
                        Check(controller.enabled && !controller.noCtrlCondition() && controller.stops == 0 && Vector3.Distance(grip, rig.Node(3, 12)) < .001f, "unload cancels drag");
                        DestroyImmediate(panel);
                        Debug.Log("SKYLINE HS2 CAMERA PASS " + scale);
                    }
                    DestroyImmediate(controller);
                    set.Place(true, 1f);
                }
                if (name == "Training")
                {
                    Capture(cam, new Vector3(0, 4, -.001f), Vector3.zero, "LogoWest");
                    Capture(cam, new Vector3(11.3f, 4, -.001f), Vector3.right * 11.3f, "LogoEast");
                }
                if (name == "Training") { TestTrainingPanel(cam, room, TestRig(cam, room, "West"), TestRig(cam, room, "East")); }
                StudioCore.SetRoom(null, null);
                ropes.Stop();
                Check(!StudioCore.Arena, "clear stage");
                Check(set.Toggle("Walls") && set.Toggle("Walls"), "hide walls");
            }
            yield return null;
            yield return SceneManager.UnloadSceneAsync(scene);
            bundle.Unload(true);
            Check(!mapObject, "unload");
            Debug.Log("SKYLINE QA PASS " + name);
        }
    }
}
