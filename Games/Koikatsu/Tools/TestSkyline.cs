using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Potion.Boxing;
using Object = UnityEngine.Object;

public static class TestSkyline
{
    static void Check(bool ok, string what)
    {
        if (!ok) throw new Exception("Skyline check failed " + what);
    }

    public static void Run()
    {
        string folder = Environment.GetEnvironmentVariable("SKYLINE_STAGE");
        string output = Environment.GetEnvironmentVariable("SKYLINE_QA");
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        var cam = new GameObject("Test").AddComponent<Camera>();
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.045f, .07f, .11f);
        cam.cullingMask = 1 << 11;
        cam.nearClipPlane = .04f;
        cam.farClipPlane = 350;
        var light = new GameObject("Photo light").AddComponent<Light>();
        light.type = LightType.Directional;
        light.transform.rotation = Quaternion.Euler(57, -29, 0);
        light.intensity = .90f;
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = new Color(.42f, .44f, .5f);
        foreach (string name in new[] { "Arena", "Training", "WeighIn", "Arena" })
        {
            string path = Path.Combine(folder, name + ".skymap");
            using (var map = SkylineSet.Load(path))
            {
                Check(map.Credits.Contains("potion-boxing/BoxingArenaModels"), "credit");
                Check(map.Triangles == (name == "Arena" ? 619598 : name == "Training" ? 289723 : 34616), "triangle count");
                var renderers = map.Root.GetComponentsInChildren<MeshRenderer>();
                Check(renderers.Length == map.Batches, "batches");
                int total = 0;
                Bounds bounds = new Bounds();
                map.Place(false, 1);
                foreach (var part in renderers)
                {
                    Check(part.gameObject.layer == 11, "map layer");
                    var mat = part.sharedMaterial;
                    Check(mat && mat.shader.isSupported && mat.mainTexture, "material");
                    Mesh mesh = part.GetComponent<MeshFilter>().sharedMesh;
                    Check(mesh && mesh.vertexCount < 65535, "vertex limit");
                    total += (int)mesh.GetIndexCount(0) / 6;
                    bounds.Encapsulate(part.bounds);
                }
                Check(total == map.Triangles, "mesh index count");
                foreach (var group in new[] { "Crowd", "Walls", "Ceiling" })
                {
                    if (group == "Crowd" && name != "Arena") continue;
                    Check(map.Toggle(group), group);
                    Check(map.Root.GetComponentsInChildren<MeshRenderer>().Length < renderers.Length, "visibility");
                    Check(map.Toggle(group), "restore");
                }
                map.Place(true, 10);
                Check(map.Root.transform.localScale.x == 10, "scale");
                map.Place(true, 1);
                Vector3 offset = map.Root.transform.position;
                Check(Mathf.Abs(offset.y + (name == "WeighIn" ? .16f : 1f)) < .0001f, "focus");
                map.Place(false, 1);
                Vector3 eye = name == "Arena" ? new Vector3(-7, 6.5f, 13) :
                              name == "Training" ? new Vector3(10, 3.6f, -8.45f) : new Vector3(-3.8f, 1.65f, -4.25f);
                Vector3 look = name == "Arena" ? new Vector3(0, 1.66f, 0) :
                               name == "Training" ? new Vector3(-4.6f, 1.8f, 5.4f) : new Vector3(.55f, 1.72f, 3);
                Capture(cam, eye, look, name, output);
                map.Place(true, 1);
                Capture(cam, new Vector3(-2.5f, 1.6f, -3.5f), new Vector3(0, 1, 0), name + "Focus", output);
                Debug.Log("SKYLINE PASS " + name + " groups " + renderers.Length + " triangles " + total + " bounds " + bounds);
            }
            Check(Object.FindObjectsOfType<MeshRenderer>().Length == 0, "release");
        }
        Debug.Log("SKYLINE PASS COMPLETE");
    }

    static void Capture(Camera cam, Vector3 eye, Vector3 target, string name, string output)
    {
        cam.fieldOfView = 50;
        cam.transform.position = eye;
        cam.transform.LookAt(target);
        var rt = new RenderTexture(960, 540, 24);
        rt.antiAliasing = 4;
        cam.targetTexture = rt;
        cam.Render();
        var resolved = new RenderTexture(960, 540, 0);
        Graphics.Blit(rt, resolved);
        RenderTexture.active = resolved;
        var shot = new Texture2D(960, 540, TextureFormat.RGB24, false);
        shot.ReadPixels(new Rect(0, 0, 960, 540), 0, 0);
        shot.Apply();
        File.WriteAllBytes(Path.Combine(output, name + ".png"), shot.EncodeToPNG());
        cam.targetTexture = null;
        RenderTexture.active = null;
        Object.DestroyImmediate(shot);
        Object.DestroyImmediate(rt);
        Object.DestroyImmediate(resolved);
    }
}
