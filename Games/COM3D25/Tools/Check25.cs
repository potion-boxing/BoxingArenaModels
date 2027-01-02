using System;
using System.Collections.Generic;
using UnityEngine;
using Potion.Boxing;

class PhotoBGData
{
    public string id, category, name, create_prefab_name;
    public static List<PhotoBGData> bg_data_ = new List<PhotoBGData>();
    public static Dictionary<string, List<PhotoBGData>> category_list_ = new Dictionary<string, List<PhotoBGData>>();
}

class BgMgr
{
    public GameObject Parent = new GameObject("Background");
    public GameObject m_goBg;
    public string m_strBGName;
    public void DeleteBg()
    {
        PhotoHooks.Release(this);
        if (m_goBg) UnityEngine.Object.DestroyImmediate(m_goBg);
    }
}

static class Check25
{
    static void Require(bool ok, string key)
    {
        if (!ok) throw new Exception("SKYLINE FAIL " + key);
    }

    // Look through the axis of both feet for an actual surface, not a transform offset.
    static void CheckFoot(GameObject root, float x)
    {
        float best = float.PositiveInfinity;
        foreach (var filter in root.GetComponentsInChildren<MeshFilter>())
        {
            var mesh = filter.sharedMesh;
            var bounds = filter.GetComponent<Renderer>().bounds;
            if (x < bounds.min.x || x > bounds.max.x || bounds.min.z > 0 || bounds.max.z < 0) continue;
            var v = mesh.vertices;
            var t = mesh.triangles;
            Matrix4x4 m = filter.transform.localToWorldMatrix;
            for (int i = 0; i < t.Length; i += 3)
            {
                Vector3 a = m.MultiplyPoint3x4(v[t[i]]);
                Vector3 b = m.MultiplyPoint3x4(v[t[i + 1]]) - a;
                Vector3 c = m.MultiplyPoint3x4(v[t[i + 2]]) - a;
                float d = b.x * c.z - b.z * c.x;
                if (Math.Abs(d) < 1e-8f) continue;
                float u = ((x - a.x) * c.z + a.z * c.x) / d;
                float w = (-a.z * b.x - (x - a.x) * b.z) / d;
                if (u < -.00001f || w < -.00001f || u + w > 1.00001f) continue;
                float y = a.y + u * b.y + w * c.y;
                if (Math.Abs(y) < Math.Abs(best)) best = y;
            }
        }
        Debug.Log("SKYLINE SURFACE " + root.name + " x=" + x + " height=" + best);
        Require(Math.Abs(best) < .003f, root.name + " foot " + x + " closest height " + best);
    }

    public static void Run()
    {
        VerifyBroadcastMotion.Run();
        VerifyContact.VerifyBodyCache();
        var path = Environment.GetEnvironmentVariable("SKYLINE_ROOT");
        var manager = new BgMgr();
        var seed = new PhotoBGData { category = "Studio", name = "Base" };
        PhotoBGData.bg_data_.Add(seed);
        PhotoBGData.category_list_.Add(seed.category, new List<PhotoBGData> { seed });
        SkylineSet active = null;
#if VENUE_PACKS
        var venues = new VenueCatalog();
        venues.Scan(path);
        venues.Entries.Add(new VenueCatalog.Entry { Id = 932000, Key = "Harbor", Title = "Harbor - Ring", Layout = "Ring" });
        PhotoHooks.Configure(venues);
        PhotoHooks.Install(delegate (string name) {
            active = PhotoSets.Load(path, name, 11);
            return active.Root;
        }, delegate { active.Dispose(); active = null; });
        PhotoHooks.Register();
        Require(PhotoBGData.bg_data_.Count == 7 && PhotoBGData.category_list_["Studio"].Count == 7, "catalog");
        Require(!PhotoHooks.Select(manager, "Harbor - Ring") && venues.Selected == "Harbor", "additional venue");
        Require(!PhotoHooks.Select(manager, "Skyline Boxing - Training") && venues.Selected == "", "original venue");
        Require(PhotoHooks.Select(manager, "ordinary") && active == null, "leave catalog");
        manager.DeleteBg();
        PhotoHooks.Uninstall();
        PhotoHooks.Configure(null);
        PhotoBGData.bg_data_.RemoveRange(1, 6);
        PhotoBGData.category_list_["Studio"].RemoveRange(1, 6);
        Debug.Log("SKYLINE NATIVE CATALOG PASS select ring, training, stock");
#endif
        PhotoHooks.Install(delegate (string name)
        {
            active = name == "Arena" || name == "Venue" ? PhotoSets.Load(path, name, 11) : StudioSet.Load(path, name, 11);
            PhotoSets.PlaceBackground(active, name, true, 1);
            return active.Root;
        }, delegate { active.Dispose(); active = null; });
        PhotoHooks.Register();
        Require(PhotoBGData.bg_data_.Count == 5 && PhotoBGData.category_list_["Studio"].Count == 5, "registry");
        foreach (var entry in PhotoBGData.bg_data_.GetRange(1, 4))
        {
            Require(!PhotoHooks.Select(manager, entry.create_prefab_name), "picker");
            Require(active.Root.transform.parent.gameObject == manager.m_goBg, "holder");
            Require(active.Credits.Contains("potion-boxing"), "credit");
            foreach (var r in active.Root.GetComponentsInChildren<Renderer>())
                Require(r.sharedMaterial.mainTexture && r.sharedMaterial.shader.isSupported, "material");
            StudioCore.SetRoom(active.Root.transform, active.Name);
            VerifyRingOnly.CheckPhoto(active.Root.transform, active.Name);
            StudioCore.SetRoom(null, null);
            if (active.Name == "Arena") VerifyRingOnly.Test(active.Root.transform);
            CheckFoot(active.Root, -.10f);
            CheckFoot(active.Root, .10f);
            if (entry.name.EndsWith("Venue"))
                Require(!active.Root.transform.Find("Ring").gameObject.activeSelf, "empty");
            else
            {
                if (active.Name != "WeighIn")
                {
                    VerifyShadows.Test(active.Name);
                    StudioRopes.Build(active.Root.transform, active.Name);
                    foreach (var ringName in active.Name == "Arena" ? new[] { "Main" } : new[] { "West", "East" })
                    {
                        var testRing = active.Root.transform.Find("SkylineRopes_" + ringName);
                        Require(testRing.Find(RopeRig.Section(0, 3) + "/IK_Center"), ringName);
                        var rig = new RopeRig(testRing);
                        VerifyContact.VerifyHeld(rig);
                        var pose = new Vector4(1, -1, 40, 30);
                        rig.SetFree(true);
                        var camera = new GameObject("FreeDragCheck").AddComponent<Camera>();
                        camera.pixelRect = new Rect(0, 0, 1280, 720);
                        var grip = new RopeDrag.Hit { line = 3, index = 12 };
                        var center = grip.Point(rig);
                        camera.transform.position = center - testRing.TransformVector(Vector3.right) * 3;
                        camera.transform.LookAt(center, testRing.up);
                        var drag = new RopeDrag(rig);
                        drag.Begin(camera, grip, camera.WorldToScreenPoint(center), false);
                        drag.Move(camera, camera.WorldToScreenPoint(center + testRing.TransformVector(Vector3.up)));
                        drag.End(false);
                        Require(Mathf.Abs(rig.Snapshot(3)[12].y - 1) < .001f, "free drag");
                        drag.Undo();
                        Require(rig.Snapshot(3)[12].magnitude < .001f, "free undo");
                        UnityEngine.Object.DestroyImmediate(camera.gameObject);
                        rig.Set(0, 3, 1, pose);
                        rig.SyncTargets();
                        Require((rig.Get(0, 3, 1) - pose).magnitude < .001f, "free FK");
                        rig.SetFree(false);
                        Require(rig.Get(0, 3, 1).magnitude < .001f, "restore normal");
                        Debug.Log("SKYLINE FREE PASS " + ringName);
                    }
                }
            }
            Debug.Log("SKYLINE PASS " + entry.name);
        }
        var previous = manager.m_goBg;
        PhotoHooks.Shortcut("Training");
        Require(!previous && manager.m_strBGName == "Skyline Boxing - Training" &&
            manager.m_goBg && active.Root.transform.parent.gameObject == manager.m_goBg, "shortcut after picker");
        PhotoHooks.Shortcut(null);
        Require(!manager.m_goBg && manager.m_strBGName == "" && active == null, "clear shortcut");
        PhotoHooks.Select(manager, "Skyline Boxing - Arena");
        Require(PhotoHooks.Select(manager, "other") && active == null, "unload");
        manager.DeleteBg();
        PhotoHooks.Uninstall();
        VerifyExtraItems.Run(path);
        var sets = new PhotoSets(path);
        var host = new GameObject("Rope test");
        var ring = new GameObject("skyline_boxing_ring_anchor").AddComponent<SkinnedMeshRenderer>();
        var venue = new GameObject("skyline_boxing_venue_anchor").AddComponent<SkinnedMeshRenderer>();
        sets.Scan(new[] { ring });
        var ropes = new RoomRopes();
        ropes.Start(host);
        var panel = host.GetComponent<RopePanel>();
        Require(panel && panel.enabled, "ring panel");
        panel.SetAutomatic(false);
        sets.Scan(new[] { ring, venue });
        Require(StudioCore.Venue && panel.enabled && host.GetComponents<RopePanel>().Length == 1, "venue on");
        sets.Scan(new[] { ring });
        Require(!StudioCore.Venue && panel.enabled && host.GetComponents<RopePanel>().Length == 1, "venue off");
        Require(!(bool)typeof(RopePanel).GetField("automatic", System.Reflection.BindingFlags.NonPublic |
            System.Reflection.BindingFlags.Instance).GetValue(panel), "auto setting preserved");
        UnityEngine.Object.DestroyImmediate(host);
        ropes.Stop();
        sets.Clear();
        UnityEngine.Object.DestroyImmediate(ring.gameObject);
        UnityEngine.Object.DestroyImmediate(venue.gameObject);
        Debug.Log("SKYLINE COM25 SHORTCUT AND PANEL PASS");
        UnityEngine.Object.DestroyImmediate(manager.Parent);
        Debug.Log("SKYLINE COM25 PASS");
    }
}
