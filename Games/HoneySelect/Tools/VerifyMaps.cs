using UnityEngine;
using UnityEngine.SceneManagement;
using System;
using System.IO;
using System.Reflection;
using System.Collections;
using System.Linq;
using Potion.Boxing;

// Simulate the IPA extension callbacks against the actual packaged DLL.
namespace HSExtSave
{
    public static class HSExtSave
    {
        public delegate void ExtSaveSceneReadHandler(string path, System.Xml.XmlNode data);
        public delegate void ExtSaveSceneWriteHandler(string path, System.Xml.XmlTextWriter writer);
        public static ExtSaveSceneReadHandler load;
        static ExtSaveSceneWriteHandler write;

        public static bool RegisterHandler(string key, object a, object b, ExtSaveSceneReadHandler read,
            ExtSaveSceneReadHandler import, ExtSaveSceneWriteHandler save, object c, object d)
        {
            if (import != null || load != null) return false;
            load = read;
            write = save;
            return true;
        }

        public static bool UnregisterHandler(string name) { load = null; write = null; return true; }

        public static System.Xml.XmlNode Save()
        {
            var text = new StringWriter();
            using (var writer = new System.Xml.XmlTextWriter(text))
            {
                writer.WriteStartElement("test");
                write("scene.png", writer);
                writer.WriteEndElement();
            }
            var doc = new System.Xml.XmlDocument();
            doc.LoadXml(text.ToString());
            return doc.DocumentElement;
        }
    }
}

namespace Studio
{
    public sealed class Studio
    {
        static readonly Studio instance = new Studio();
        public static Studio Instance { get { return instance; } }
        public object sceneInfo = new object();
    }
}

// Simulate a rig solver scheduled after ordinary plugin LateUpdate callbacks.
[DefaultExecutionOrder(10000)]
public sealed class LatePoseProbe : MonoBehaviour
{
    public int samples, mismatch;
    int poseFrame = -1, feedFrame = -1;
    Quaternion sampled;
    public Camera studio;

    void OnEnable() { Camera.onPreCull += Observe; }
    void OnDisable() { Camera.onPreCull -= Observe; }
    void Update() { transform.localRotation = Quaternion.identity; }
    void LateUpdate()
    {
        transform.localRotation = Quaternion.Euler(0, 45 + Time.frameCount % 45, 0);
        poseFrame = Time.frameCount;
    }
    void Observe(Camera cam)
    {
        if (cam.name == "Skyline broadcast camera")
        {
            sampled = transform.localRotation;
            feedFrame = Time.frameCount;
        }
        if (cam != studio || feedFrame != Time.frameCount) return;
        ++samples;
        if (poseFrame != feedFrame || sampled != transform.localRotation) ++mismatch;
        feedFrame = -1;
    }
}

public partial class VerifyStudioMaps
{
    // Use IPA's actual discovery and executable filter against the DLL from the ZIP.
    static IEnumerator VerifyIpa()
    {
        var sdk = Environment.GetEnvironmentVariable("SKYLINE_IPA_SDK");
        Assembly.LoadFrom(Path.Combine(sdk, "IllusionPlugin.dll"));
        var injector = Assembly.LoadFrom(Path.Combine(sdk, "IllusionInjector.dll"));
        var load = injector.GetType("IllusionInjector.PluginManager").GetMethod(
            "LoadPluginsFromFile", BindingFlags.Static | BindingFlags.NonPublic);
        var dll = Path.Combine(Path.GetDirectoryName(Root), "SkylineBoxingHS1.dll");
        object plugin = null;
        foreach (var exe in new[] { "HoneySelect_64", "StudioNEOV2", "StudioNEO_32", "StudioNEO_64" })
        {
            var found = ((IEnumerable)load.Invoke(null, new object[] { dll, exe })).Cast<object>().ToArray();
            Check(found.Length == (exe.StartsWith("StudioNEO_") ? 1 : 0), "IPA filter " + exe);
            if (found.Length == 1) plugin = found[0];
        }
        var type = plugin.GetType();
        var assembly = type.Assembly;
        Check(!assembly.GetReferencedAssemblies().Any(a => a.Name == "BepInEx"), "unexpected loader");
        var start = type.GetMethod("OnApplicationStart");
        start.Invoke(plugin, null);
        start.Invoke(plugin, null);
        var neo = assembly.GetType("Potion.Boxing.NeoStudio");
        var hosts = UnityEngine.Object.FindObjectsOfType(neo);
        Check(hosts.Length == 1, "IPA duplicate host");
        var host = (Component)hosts[0];
        foreach (var module in new[] { "RopePlugin", "LightingPlugin", "BroadcastPlugin" })
            Check(host.GetComponent(assembly.GetType("Potion.Boxing." + module)), module);
        var core = assembly.GetType("Potion.Boxing.StudioCore");
        var show = neo.GetMethod("Show", BindingFlags.Instance | BindingFlags.NonPublic);
        foreach (var map in new[] { "Arena", "Training", "WeighIn" })
        {
            show.Invoke(host, new object[] { map });
            yield return null;
            Check((string)core.GetProperty("MapName").GetValue(null, null) == map, "IPA map " + map);
            var room = (Transform)core.GetProperty("Room").GetValue(null, null);
            Check(room.localScale == Vector3.one, "IPA default scale");
            Check(room && (map == "WeighIn" || room.Find(map == "Arena" ?
                "SkylineRopes_Main" : "SkylineRopes_West")), "IPA ropes " + map);
            if (map == "Arena")
            {
                var live = host.GetComponent(assembly.GetType("Potion.Boxing.BroadcastPlugin"));
                var feed = live.GetType().GetProperty("Feed", BindingFlags.Instance | BindingFlags.NonPublic).GetValue(live, null);
                var enabledField = feed.GetType().GetField("Enabled");
                var probe = new GameObject("Late IK joint").AddComponent<LatePoseProbe>();
                probe.studio = Camera.main;
                enabledField.SetValue(feed, true);
                for (int i = 0; i < 120 && probe.samples < 4; ++i) yield return null;
                Debug.Log("SKYLINE POSE samples=" + probe.samples + " mismatches=" + probe.mismatch);
                Check(probe.samples >= 4 && probe.mismatch == 0, "broadcast pose mismatch");
                enabledField.SetValue(feed, false);
                UnityEngine.Object.Destroy(probe.gameObject);
                yield return null;
                Check(!(Camera)feed.GetType().GetProperty("Camera").GetValue(feed, null), "feed stopped");
                var panel = host.GetComponent(assembly.GetType("Potion.Boxing.RopePanel"));
                panel.GetType().GetMethod("Toggle").Invoke(panel, null);
                var control = Camera.main.gameObject.AddComponent<Studio.CameraControl>();
                var flags = BindingFlags.Instance | BindingFlags.NonPublic;
                var capture = neo.GetMethod("CaptureMenu", flags);
                var release = neo.GetMethod("ReleaseMenu", flags);
                capture.Invoke(host, new object[] { new Vector2(1, 1) });
                Check(control.enabled, "outside menu");
                capture.Invoke(host, new object[] { new Vector2(90, 100) });
                Check(!control.enabled, "menu lock");
                release.Invoke(host, null);
                Check(control.enabled, "menu unlock");
                control.enabled = false;
                capture.Invoke(host, new object[] { new Vector2(90, 100) });
                release.Invoke(host, null);
                Check(!control.enabled, "preserve external lock");
                UnityEngine.Object.Destroy(control);
            }
            if (map == "Arena")
            {
                Studio.Studio.Instance.sceneInfo = new object();
                neo.GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(host, null);
            }
            else if (map == "Training")
            {
                assembly.GetType("Potion.Boxing.SceneReset").GetMethod("AfterReset",
                    BindingFlags.Static | BindingFlags.NonPublic).Invoke(null, null);
                neo.GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(host, null);
            }
            else neo.GetMethod("Clear", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(host, null);
            Check(!room.gameObject.activeSelf && core.GetProperty("Room").GetValue(null, null) == null, "IPA clear");
        }
        Check(HSExtSave.HSExtSave.load != null, "scene extension registered");
        Check(HSExtSave.HSExtSave.Save().InnerText == "", "clear saves empty room");
        var fields = BindingFlags.NonPublic | BindingFlags.Instance;
        foreach (var name in new[] { "Arena", "Training", "WeighIn" })
        {
            neo.GetField("scale", fields).SetValue(host, 1.4f);
            show.Invoke(host, new object[] { name });
            yield return null;
            if (name == "Arena")
            {
                var room = (Transform)core.GetProperty("Room").GetValue(null, null);
                room.Find("Crowd").gameObject.SetActive(false);
                var panel = host.GetComponent(assembly.GetType("Potion.Boxing.RopePanel"));
                panel.GetType().GetMethod("SetAutomatic").Invoke(panel, new object[] { false });
                var rig = panel.GetType().GetMethod("SceneRig", fields).Invoke(panel, new object[] { 0 });
                rig.GetType().GetMethod("SetFree").Invoke(rig, new object[] { true });
                rig.GetType().GetMethod("Set").Invoke(rig, new object[] { 0, 1, 2, new Vector4(1, 0, 0, 0) });
                var lights = host.GetComponent(assembly.GetType("Potion.Boxing.LightingPlugin"));
                var photo = lights.GetType().GetField("photo", fields).GetValue(lights);
                photo.GetType().GetField("RingOnly").SetValue(photo, true);
                photo.GetType().GetField("MapPower").SetValue(photo, 1.25f);
                var broadcast = host.GetComponent(assembly.GetType("Potion.Boxing.BroadcastPlugin"));
                broadcast.GetType().GetMethod("SetQuality", fields).Invoke(broadcast, new object[] { 640, 30 });
            }
            var xml = HSExtSave.HSExtSave.Save();
            Check(xml.InnerText.Contains(name), "saved " + name);
            if (name == "Arena")
            {
                Check(xml.InnerText.Contains("1.25") && xml.InnerText.Contains("640"), "lights and feed");
                xml.InnerText = xml.InnerText.Replace("1.25", "1.75").Replace("640", "960");
            }
            neo.GetField("scale", fields).SetValue(host, 1f);
            Studio.Studio.Instance.sceneInfo = new object();
            HSExtSave.HSExtSave.load("scene.png", xml);
            yield return null;
            yield return null;
            var restored = (Transform)core.GetProperty("Room").GetValue(null, null);
            Check(restored && Mathf.Approximately(restored.localScale.x, 1.4f), "scene scale " + name);
            Check(HSExtSave.HSExtSave.Save().InnerText == xml.InnerText, "scene round trip " + name);
            HSExtSave.HSExtSave.load("legacy.png", null);
            yield return null;
            Check(core.GetProperty("Room").GetValue(null, null) == null, "legacy scene cleared");
        }
        Debug.Log("SKYLINE HS1 SCENE PASS");
        type.GetMethod("OnApplicationQuit").Invoke(plugin, null);
        Check(HSExtSave.HSExtSave.load == null, "scene extension released");
        Check(core.GetProperty("Room").GetValue(null, null) == null, "IPA cleanup");
        Debug.Log("SKYLINE IPA PASS filter, host, modules, maps, ropes, cleanup");
    }

    IEnumerator TestMaps(Camera cam)
    {
        var ipa = VerifyIpa();
        while (ipa.MoveNext()) yield return ipa.Current;
        yield return null;
        var keyLight = new GameObject("Key").AddComponent<Light>();
        keyLight.type = LightType.Directional;
        keyLight.transform.rotation = Quaternion.Euler(55, 30, 0);
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight = Color.white * .65f;
        int i = 0;
        foreach (string name in new[] { "Arena", "Training", "WeighIn" })
        {
            using (var set = StudioSet.Load(Root, name, 11))
            {
                var room = set.Root.transform;
                var foot = name == "Training" ? new Vector3(-5.65f, 1f, 14.15f) :
                    name == "WeighIn" ? new Vector3(0, .20f, 2.5f) : Vector3.up;
                foreach (float size in new[] { 1f, 10f })
                {
                    set.Place(true, size);
                    Check(room.TransformPoint(foot).magnitude < .001f, "origin " + name);
                }
                set.Place(true, 1f);
                StudioCore.SetRoom(room, name);
                VerifyRingOnly.CheckPhoto(room, name);
                Check(!room.Find("SkylineRopes_Main"), "static set without rope module");
                if (name == "Arena")
                {
                    Check(StudioCore.Arena == room, "arena independent of ropes");
                    set.Place(true, 1);
                    VerifyProduction.Run(cam, room);
                    yield return null;
                    set.Place(true, 10);
                    VerifyProduction.Run(cam, room);
                    set.Place(true, 1);
                    yield return null;
                }
                else Check(!StudioCore.Arena, "arena-only effects");
                var ropes = new RoomRopes();
                ropes.Start(gameObject);
                ropes.Stop();
                ropes.Start(gameObject);
                Check(set.Batches == new[] { 109, 75, 28 }[i++] && set.Credits.Contains("potion-boxing"), "metadata");
                Check(room.Find("Skyline Boxing | potion-boxing | " + name), "embedded credit");
                Check(Mathf.Abs(room.position.y + (name == "WeighIn" ? 0.20f : 1f)) < .001f, "floor");
                foreach (var r in room.GetComponentsInChildren<Renderer>())
                    Check(r.sharedMaterial.mainTexture && r.sharedMaterial.shader.isSupported, "material");
                yield return null;
                var eye = name == "Training" ? new Vector3(10, 3.6f, -8.45f) :
                          name == "WeighIn" ? new Vector3(-3.8f, 1.65f, -4.25f) : new Vector3(-6, 4, 8);
                var look = name == "Training" ? new Vector3(-4.6f, 1.8f, 5.4f) :
                           name == "WeighIn" ? new Vector3(.55f, 1.72f, 3) : 2 * Vector3.up;
                Capture(cam, eye + room.position, look + room.position, name);
                if (name == "Arena")
                {
                    Capture(cam, new Vector3(0, 4, -.001f), Vector3.zero, "LogoMain");
                    var rig = TestRig(cam, room, "Main");
                    var controller = cam.gameObject.AddComponent<Studio.CameraControl>();
                    foreach (float scale in new float[] { 1f, 10f })
                    {
                        set.Place(true, scale);
                        var panel = gameObject.AddComponent<RopePanel>();
                        panel.SceneryLayer = 11;
                        panel.Toggle();
                        Vector3 grip = rig.Node(3, 12);
                        cam.transform.position = grip + scale * new Vector3(-3, .5f, 1.2f);
                        cam.transform.LookAt(grip);
                        Vector2 mouse = cam.WorldToScreenPoint(grip);
                        Check(panel.Pointer(cam, EventType.MouseDown, mouse, false, false) && !controller.enabled, "pause camera");
                        Vector2 goal = cam.WorldToScreenPoint(grip + scale * new Vector3(.12f, .04f, 0));
                        panel.Pointer(cam, EventType.MouseDrag, goal, false, false);
                        Check(Vector2.Distance(cam.WorldToScreenPoint(rig.Node(3, 12)), goal) < .15f, "scaled drag");
                        panel.Pointer(cam, EventType.MouseDrag, goal + Vector2.up * 8, true, false);
                        Check((rig.Node(3, 12).x - grip.x) / scale > .12f, "scaled shift");
                        panel.enabled = false;
                        Check(controller.enabled && Vector3.Distance(grip, rig.Node(3, 12)) < .001f, "unload cancels drag");
                        DestroyImmediate(panel);
                        Debug.Log("SKYLINE HS1 CAMERA PASS " + scale);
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
            Check(!GameObject.Find("Skyline Boxing - " + name), "unload");
            Debug.Log("SKYLINE QA PASS " + name);
        }
    }
}
