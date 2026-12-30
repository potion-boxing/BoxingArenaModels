using UnityEngine;
using UnityEngine.SceneManagement;
using System;
using System.IO;
using System.Collections;
using System.Linq;
using Potion.Boxing;

// Only present in the isolated verification player, never in the mod.
public partial class VerifyStudioMaps : MonoBehaviour
{
    static string Output;
    static string Root;
    [RuntimeInitializeOnLoadMethod]
    static void Begin()
    {
        Root = Environment.GetEnvironmentVariable("SKYLINE_TEST_ROOT");
        Output = Environment.GetEnvironmentVariable("SKYLINE_CAPTURES");
        new GameObject("Bundle regression").AddComponent<VerifyStudioMaps>();
    }

    static void Check(bool value, string label)
    {
        if (!value) throw new Exception("Invalid " + label);
    }

    IEnumerator Start()
    {
        yield return new WaitForSecondsRealtime(1f);
        if (Environment.GetEnvironmentVariable("SKYLINE_EMPTY_CHECK") == "1")
        {
            Debug.Log("SKYLINE EMPTY COMPLETE");
            Application.Quit();
            yield break;
        }
        var routine = Test();
        while (true)
        {
            try { if (!routine.MoveNext()) break; }
            catch (Exception ex) { Debug.LogError("SKYLINE QA ERROR " + ex); Application.Quit(); yield break; }
            yield return routine.Current;
        }
        Debug.Log("SKYLINE QA COMPLETE");
        Application.Quit();
    }

    public static SkinnedMeshRenderer Skin(Transform room, string ring, int side, int tier)
    {
        return room.Find("Rope_" + ring + "_" + side + "_" + tier).GetComponentInChildren<SkinnedMeshRenderer>();
    }

    public static float Travel(SkinnedMeshRenderer skin, Mesh baked, bool checkEnds)
    {
        skin.BakeMesh(baked);
        var before = skin.sharedMesh.vertices;
        var after = baked.vertices;
        Check(before.Length == after.Length && before.Length > 0, "vertex count");
        float max = 0;
        var bounds = skin.sharedMesh.bounds;
        for (int i = 0; i < before.Length; ++i)
        {
            float moved = Vector3.Distance(before[i], after[i]);
            Check(!float.IsNaN(moved) && moved < 3, "finite deformation");
            max = Mathf.Max(max, moved);
            Vector3 delta = before[i] - bounds.center;
            if (checkEnds && Mathf.Max(Mathf.Abs(delta.x), Mathf.Abs(delta.z)) > 2.939f)
                Check(moved < .0001f, "fixed corner");
        }
        return max;
    }

    [Serializable]
    class LegacyPose { public Vector4[] offsets = new Vector4[48]; }

    static void CheckTension(Camera cam, RopeRig rig, int line)
    {
        // Reference displacements (metres) at the nine authored control
        // locations in SkylineRopes and ElasticRingRopes under a 30 cm load.
        float[][] expected = {
            new float[] {0,.056340f,.116268f,.204258f,.30f,.204258f,.116268f,.056340f,0},
            new float[] {0,.148008f,.30f,.223008f,.153768f,.112590f,.075f,.037500f,0},
            new float[] {0,.084029f,.199748f,.293165f,.204030f,.133989f,.087711f,.043831f,0}
        };
        float[] grips = { 12, 6, 8.6f };
        var drag = new RopeDrag(rig);
        var normal = RopeRig.Normal[line / 4];
        for (int k = 0; k < grips.Length; ++k)
        {
            var hit = new RopeDrag.Hit { line = line, index = grips[k] };
            Vector2 start = cam.WorldToScreenPoint(hit.Point(rig));
            drag.Begin(cam, hit, start, true);
            drag.Move(cam, start + Vector2.up * 500);
            var values = rig.Snapshot(line);
            for (int i = 0; i <= 8; ++i)
                Check((values[i * 3] - normal * expected[k][i]).magnitude < .0001f, "span tension " + k + "/" + i);
            drag.End(false);
            // Repeating a saturated pull must not add an extra bulge.
            drag.Begin(cam, hit, start, true);
            drag.Move(cam, start + Vector2.up * 500);
            drag.End(false);
            var again = rig.Snapshot(line);
            for (int i = 0; i <= RopeRig.Spans; ++i)
                Check((again[i] - values[i]).magnitude < .0001f, "repeated pull");
            rig.ResetPull(line);
        }
        var grip = new RopeDrag.Hit { line = line, index = 12 };
        Vector2 pixel = cam.WorldToScreenPoint(grip.Point(rig));
        drag.Begin(cam, grip, pixel, false);
        drag.Move(cam, pixel + new Vector2(400, 500));
        var delta = rig.Snapshot(line)[12];
        Check(Mathf.Abs(delta.y - .12f) < .0001f && Mathf.Abs(Vector3.Dot(normal, delta)) <= .3001f &&
            Mathf.Abs(Vector3.Dot(Vector3.Cross(normal, Vector3.up), delta)) < .0001f, "limits and axial lock");
        drag.End(true);
        grip.index = 1;
        drag.Begin(cam, grip, pixel, true);
        drag.Move(cam, pixel - Vector2.up * 500);
        Check(Mathf.Abs(Vector3.Dot(rig.Snapshot(line)[1], normal) + .10f) < .0001f, "post strain");
        drag.End(true);
    }

    static void TestDrag(Camera cam, Transform room, string ring, RopeRig rig)
    {
        var drag = new RopeDrag(rig);
        var baked = new Mesh();
        RopeDrag.Hit hit;
        Check(!RopeDrag.Pick(cam, rig, new Vector2(-1, -1), out hit), "outside viewport");
        for (int line = 0; line < 16; ++line)
        {
            int side = line / 4, tier = line % 4;
            var skin = Skin(room, ring, side, tier);
            var n = RopeRig.Normal[side];
            cam.transform.position = rig.Root.TransformPoint(new Vector3(0, 4.6f, 0));
            cam.transform.LookAt(rig.Node(line, 12));
            CheckTension(cam, rig, line);
            var target = Vector3.Lerp(rig.Node(line, 8), rig.Node(line, 9), .37f);
            Vector2 pixel = cam.WorldToScreenPoint(target);
            Check(RopeDrag.Pick(cam, rig, pixel, out hit) && hit.line == line &&
                Mathf.Abs(hit.index - 8.37f) < .003f, "pick between bones " + ring + " " + line);
            drag.Begin(cam, hit, pixel, true);
            drag.Move(cam, pixel + Vector2.up * 60);
            var travel = hit.Point(rig) - target;
            Check(Vector3.Dot(travel, n) > .2f && Mathf.Abs(travel.y) < .001f, "depth drag");
            Check(Travel(skin, baked, true) > .2f, "pulled mesh");
            Check(Travel(Skin(room, ring, side, 4), baked, false) > .1f, "pulled strap");
            Check(Travel(Skin(room, ring, side, (tier + 1) % 4), baked, true) < .0001f, "adjacent rope");
            Check(Travel(Skin(room, ring, (side + 1) % 4, tier), baked, true) < .0001f, "adjacent side");
            drag.End(false);
            Check(drag.CanUndo && RopeDrag.Pick(cam, rig, cam.WorldToScreenPoint(hit.Point(rig)), out hit)
                && hit.line == line, "pick posed rope");
            drag.Undo();
            Check(Travel(skin, baked, true) < .0001f, "undo");
            // Directly exercise every interior bone, including the two near the posts.
            for (int j = 1; j < RopeRig.Spans; ++j)
            {
                var p = rig.Node(line, j);
                pixel = cam.WorldToScreenPoint(p);
                drag.Begin(cam, new RopeDrag.Hit { line = line, index = j }, pixel, false);
                drag.Move(cam, pixel + new Vector2(10, 30));
                Check((rig.Node(line, j) - p).magnitude > .02f, "joint " + j);
                drag.End(true);
                Check((rig.Node(line, j) - p).magnitude < .0001f, "cancel");
            }
        }
        var testHit = new RopeDrag.Hit { line = 3, index = 12 };
        Vector3 center = testHit.Point(rig);
        cam.transform.position = center - Vector3.right * 3;
        cam.transform.LookAt(center);
        Vector2 mouse = cam.WorldToScreenPoint(center);
        drag.Begin(cam, testHit, mouse, false);
        drag.Move(cam, mouse + Vector2.right * 15);
        float outward = testHit.Point(rig).x - center.x;
        Check(outward > .01f, "front horizontal");
        drag.Move(cam, mouse + new Vector2(15, 10), true);
        Check(testHit.Point(rig).x - center.x > outward && Mathf.Abs(testHit.Point(rig).y - center.y) < .001f, "live shift");
        drag.Move(cam, mouse + new Vector2(15, 15), false);
        Check(testHit.Point(rig).y > center.y, "release shift");
        drag.End(false);
        drag.Begin(cam, testHit, mouse, true);
        drag.Move(cam, mouse + Vector2.right * 15);
        drag.End(false);
        drag.Undo();
        Check(Vector3.Distance(testHit.Point(rig), center) < .0001f, "ignore no-op undo");
        cam.transform.position = center + new Vector3(-3, .65f, .87f);
        cam.transform.LookAt(center);
        mouse = cam.WorldToScreenPoint(center);
        drag.Begin(cam, testHit, mouse, false);
        Vector2 goal = cam.WorldToScreenPoint(center + new Vector3(.12f, .03f, 0));
        drag.Move(cam, goal);
        Check(Vector2.Distance(cam.WorldToScreenPoint(testHit.Point(rig)), goal) < .1f, "oblique reprojection");
        drag.End(true);
        testHit.index = 3;
        drag.Begin(cam, testHit, mouse, true);
        drag.Move(cam, mouse + Vector2.up * 500);
        drag.End(false);
        Vector3 loaded = testHit.Point(rig);
        testHit.index = 1;
        drag.Begin(cam, testHit, mouse, true);
        drag.Move(cam, mouse + Vector2.up);
        drag.End(false);
        Check(Vector3.Distance(loaded, rig.Node(3, 3)) < .0001f, "post regrab");
        rig.Reset(-1);
        rig.Set(0, 3, 0, new Vector4(.12f, 0, 3, 0));
        var grip = new RopeDrag.Hit { line = 3, index = 9.4f };
        cam.transform.LookAt(grip.Point(rig));
        Vector2 start = cam.WorldToScreenPoint(grip.Point(rig));
        drag.Begin(cam, grip, start, false);
        drag.Move(cam, start + new Vector2(20, 54));
        drag.End(false);
        var posed = grip.Point(rig);
        rig.Save();
        rig.Reset(-1);
        rig.Load();
        Check(Vector3.Distance(grip.Point(rig), posed) < .0001f, "FK and pull round trip");
        var old = new LegacyPose();
        old.offsets[10] = new Vector4(.1f, -.05f, 2, -1);
        PlayerPrefs.SetString("potion.boxing.ropes.v1." + rig.Root.name, JsonUtility.ToJson(old));
        rig.Load();
        Check(rig.Get(0, 3, 1) == old.offsets[10] && rig.Snapshot(3).All(v => v == Vector3.zero), "1.1 FK preset");
        rig.Reset(-1);
        Check(!rig.Free, "normal default");
        rig.SetFree(true);
        testHit.index = 12;
        cam.transform.position = center - Vector3.right * 3;
        cam.transform.LookAt(center);
        mouse = cam.WorldToScreenPoint(center);
        var post = rig.Node(3, 0);
        drag.Begin(cam, testHit, mouse, false);
        drag.Move(cam, cam.WorldToScreenPoint(center + cam.transform.up * 1.2f + cam.transform.right * .8f));
        drag.End(false);
        Check(testHit.Point(rig).y - center.y > 1 && testHit.Point(rig).x - center.x > .7f && post == rig.Node(3, 0), "free drag");
        drag.Undo();
        Check(Vector3.Distance(testHit.Point(rig), center) < .0001f, "free undo");
        drag.Begin(cam, testHit, mouse, false);
        drag.Move(cam, cam.WorldToScreenPoint(center - cam.transform.up * 1.2f));
        drag.End(false);
        Check(testHit.Point(rig).y - center.y < -1, "free down");
        var freePose = new Vector4(1, 1, 36, -25);
        rig.Set(0, 3, 1, freePose);
        rig.Save();
        rig.Reset(-1);
        rig.Load();
        Check(rig.Get(0, 3, 1) == freePose && rig.Snapshot(3)[12].y < -1, "free round trip");
        rig.SetFree(false);
        Check(rig.Get(0, 3, 1) == Vector4.zero && rig.Snapshot(3)[12] == Vector3.zero, "restore normal");
        rig.Load();
        Check(rig.Get(0, 3, 1) == old.offsets[10], "normal slot");
        rig.SetFree(true);
        Check(rig.Get(0, 3, 1) == freePose, "restore free");
        rig.SetFree(false);
        rig.Reset(-1);
        Debug.Log("SKYLINE FREE PASS " + ring);
        Destroy(baked);
        Debug.Log("SKYLINE DRAG PASS " + ring + " 16 tension profiles, 368 joints, fractional picks, straps, isolation, undo, restore, 1.1 migration");
    }

    static RopeRig TestRig(Camera cam, Transform room, string ring)
    {
        var root = room.Find("SkylineRopes_" + ring);
        var rig = new RopeRig(root);
        var baked = new Mesh();
        for (int s = 0; s < 4; ++s)
            for (int t = 0; t < 4; ++t)
            {
                var skin = Skin(room, ring, s, t);
                var ties = Skin(room, ring, s, 4);
                var pvc = skin.sharedMaterial;
                Check(pvc.IsKeywordEnabled("_NORMALMAP") && pvc.GetTexture("_BumpMap") &&
                    Mathf.Abs(pvc.GetFloat("_Glossiness") - .71f) < .001f &&
                    skin.sharedMesh.tangents.Length == skin.sharedMesh.vertexCount, "PVC surface " + ring);
                Check(ties.sharedMesh.triangles.Length == 2208 * 6, "wrapped straps " + ring);
                var section = root.Find(RopeRig.Section(s, t));
                Check(skin.bones.Length == 25 && ties.bones.Length == 16, "skin bones");
                Check(Travel(skin, baked, true) < .0001f, "rest pose");
                for (int i = 0; i < 3; ++i)
                {
                    rig.Set(s, t, i, new Vector4(0, 0, 6, -2));
                    var pivot = section.Find(RopeRig.PivotPath(i));
                    Check(Quaternion.Angle(Quaternion.identity, pivot.localRotation) > 5.9f, "joint angle");
                    for (int j = 0; j < 3; ++j)
                    {
                        var offset = skin.bones[(j + 1) * 6].position - root.position - RopeRig.Rest(s, t, j);
                        Check(j < i ? offset.magnitude < .0001f :
                            Vector3.Dot(offset, RopeRig.Normal[s]) > .14f && offset.y < -.045f, "FK inheritance");
                    }
                    Check(Travel(skin, baked, true) > .13f, "FK bend");
                    Check((new RopeRig(root).Get(s, t, i) - rig.Get(s, t, i)).magnitude < .0001f, "reattach rotation");
                    Check(Travel(Skin(room, ring, s, (t + 1) % 4), baked, true) < .0001f, "height isolation");
                    Check(Travel(Skin(room, ring, (s + 1) % 4, t), baked, true) < .0001f, "side isolation");
                    if (i == 0) Check(Travel(ties, baked, false) > .06f, "ties follow");
                    rig.Set(s, t, i, new Vector4(-.32f, .09f, 0, 0));
                    Check(Travel(skin, baked, true) > .3f, "manual bend");
                    rig.Set(s, t, i, Vector4.zero);
                    Check(Travel(skin, baked, true) < .0001f, "reset");
                }
            }
        var sample = new Vector4(.24f, -.08f, 5, -1);
        rig.Set(0, 3, 1, sample);
        rig.Save();
        rig.Reset(-1);
        Check(rig.HasPose && rig.Get(0, 3, 1) == Vector4.zero, "saved");
        rig.Load();
        Check(rig.Get(0, 3, 1) == sample, "local pose");
        rig.Reset(-1);
        Destroy(baked);
        Debug.Log("SKYLINE FK PASS " + ring + " 16 sections, 48 controls, ties, corners, reset, pose");
        TestDrag(cam, room, ring, rig);
        VerifyContact.Run(cam, room, ring, rig);
        return rig;
    }

    static void TestTrainingPanel(Camera cam, Transform room, RopeRig west, RopeRig east)
    {
        var panel = new GameObject("Training pointer").AddComponent<RopePanel>();
        panel.Toggle();
        var baked = new Mesh();
        foreach (var rig in new[] { east, west })
        {
            string name = rig == east ? "East" : "West";
            string other = rig == east ? "West" : "East";
            for (int tier = 0; tier < 4; ++tier)
            {
                var center = rig.Node(tier, 12);
                cam.transform.position = center - Vector3.right * 3;
                cam.transform.LookAt(center);
                Vector2 start = cam.WorldToScreenPoint(center);
                Vector2 end = start + Vector2.right * 32;
                Check(panel.Pointer(cam, EventType.MouseDown, start, false, false), "pick " + name);
                Check(panel.Pointer(cam, EventType.MouseDrag, end, false, false), "pull " + name);
                Check(panel.Pointer(cam, EventType.MouseUp, end, false, false), "release " + name);
                Check(Travel(Skin(room, name, 0, tier), baked, true) > .01f, "movement " + name);
                Check(Travel(Skin(room, other, 0, tier), baked, true) < .0001f, "isolation " + other);
            }
            rig.Reset(-1);
        }
        DestroyImmediate(panel.gameObject);
        Destroy(baked);
        Debug.Log("SKYLINE TRAINING PANEL PASS East and West, four heights");
    }

    IEnumerator Test()
    {
        var cam = new GameObject("Studio camera").AddComponent<Camera>();
        cam.tag = "MainCamera";
        cam.nearClipPlane = .04f;
        cam.farClipPlane = 350f;
        cam.fieldOfView = 50f;
        cam.cullingMask = 1 << 11;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(.045f, .07f, .11f);
#if HS1 || HS2 || COM3D2
        var maps = TestMaps(cam);
        while (maps.MoveNext()) yield return maps.Current;
    }
#else
        var csv = Directory.GetFiles(Root, "Map_*.csv", SearchOption.AllDirectories).Single();
        var lines = File.ReadAllLines(csv).Skip(2).ToArray();
        Check(lines.Length == 3, "list");
        var masks = AssetBundle.LoadFromFile(Path.Combine(Root, "h/list/potion_skyline.unity3d"));
        Check(masks, "mask bundle");
        int index = 0;
        foreach (var line in lines)
        {
            var row = line.Split(',');
            string title = row[3].Substring("Skyline".Length);
            Check(masks.LoadAsset<TextAsset>(row[6]), "mask entry");
            var ab = AssetBundle.LoadFromFile(Path.Combine(Root, row[2]));
            Check(ab && ab.isStreamedSceneAssetBundle, row[2]);
            Check(Path.GetFileNameWithoutExtension(ab.GetAllScenePaths().Single()) == row[3], "scene name");
            yield return SceneManager.LoadSceneAsync(row[3], LoadSceneMode.Additive);
            yield return null;
            var scene = SceneManager.GetSceneByName(row[3]);
            Check(scene.isLoaded, "loaded " + title);
            var map = scene.GetRootGameObjects().Single(o => o.name == "Map");
            Check(map.GetComponent<SunLightInfo>() && map.transform.Find("Sunlight").CompareTag("Sun"), "sun");
            Check(map.transform.Find("Skyline Boxing | potion-boxing | " + title), "credit");
            var room = map.transform.Find("Room");
            Check(room && Mathf.Abs(room.position.y + (title == "WeighIn" ? .16f : 1f)) < .001f, "floor");
            var parts = room.GetComponentsInChildren<Renderer>();
            Check(parts.Length == new[] { 109, 75, 28 }[index], "batch count");
            foreach (var r in parts)
            {
                var mat = r.sharedMaterial;
                var mesh = r is SkinnedMeshRenderer ? ((SkinnedMeshRenderer)r).sharedMesh : r.GetComponent<MeshFilter>().sharedMesh;
                Check(r.gameObject.layer == 11 && mat && mat.mainTexture && mat.shader.isSupported &&
                      mat.shader.name == "Standard" && mesh.vertexCount > 0, r.name);
            }
            Check(!map.GetComponentsInChildren<Camera>(true).Any(), "camera");
            foreach (Transform obj in map.GetComponentsInChildren<Transform>(true))
                foreach (Component c in obj.GetComponents<Component>()) Check(c, "component on " + obj.name);
            Vector3 eye = title == "Arena" ? new Vector3(-7, 6.5f, 13) :
                title == "Training" ? new Vector3(10, 3.6f, -8.45f) : new Vector3(-3.8f, 1.65f, -4.25f);
            Vector3 look = title == "Arena" ? new Vector3(0, 1.66f, 0) :
                title == "Training" ? new Vector3(-4.6f, 1.8f, 5.4f) : new Vector3(.55f, 1.72f, 3);
            SceneManager.SetActiveScene(scene);
            yield return null;
            Capture(cam, eye + room.position, look + room.position, title);
            Capture(cam, new Vector3(-2.5f, 1.6f, -3.5f), new Vector3(0, 1, 0), title + "Focus");
            VerifyPhotoLights.Run(cam, room, title);
            Check(parts.OfType<SkinnedMeshRenderer>().Count() == new[] { 20, 40, 0 }[index], "skinned count");
            if (title == "Arena")
            {
                VerifyProduction.Run(cam, room);
                var rig = TestRig(cam, room, "Main");
                var near = new Vector3(-.18f, 4.28f, 0);
                var target = new Vector3(3.075f, 1.03f, 0);
                Capture(cam, near, target, "RopeRest");
                rig.Set(0, 3, 0, new Vector4(0, 0, 8, -1));
                rig.Set(0, 3, 1, new Vector4(0, 0, -2, 1));
                rig.Set(0, 3, 2, new Vector4(0, 0, -8, 1));
                yield return null;
                Capture(cam, near, target, "RopeFK");
                rig.Set(0, 3, 1, new Vector4(.22f, -.04f, 5, -1));
                rig.Set(0, 3, 2, new Vector4(0, 0, -8, 0));
                rig.Set(0, 2, 1, new Vector4(.17f, 0, 0, 0));
                yield return null;
                Capture(cam, near, target, "RopePose");
                var attached = new RopeRig(rig.Root);
                Check((attached.Get(0, 3, 1) - rig.Get(0, 3, 1)).magnitude < .0001f, "reattached panel values");
                rig.Reset(-1);
                var panel = gameObject.AddComponent<RopePanel>();
                panel.Toggle();
                var controller = cam.gameObject.AddComponent<Studio.CameraControl>();
                cam.transform.position = near + Vector3.forward * 2;
                cam.transform.LookAt(rig.Node(3, 9));
                Vector2 grab = cam.WorldToScreenPoint(Vector3.Lerp(rig.Node(3, 8), rig.Node(3, 9), .6f));
                Vector2 end = cam.WorldToScreenPoint(Vector3.Lerp(rig.Node(3, 8), rig.Node(3, 9), .6f) + Vector3.right * .5f);
                Check(!panel.Pointer(cam, EventType.MouseDown, grab, false, true), "panel blocks click");
                Check(panel.Pointer(cam, EventType.MouseDown, grab, false, false), "panel grab");
                Check(!controller.enabled, "camera suspended");
                var small = grab + Vector2.up * 12;
                Check(panel.Pointer(cam, EventType.MouseDrag, small, false, false), "panel drag");
                Vector2 underCursor = cam.WorldToScreenPoint(Vector3.Lerp(rig.Node(3, 8), rig.Node(3, 9), .6f));
                Check(Vector2.Distance(underCursor, small) < .1f, "cursor tracking under limit");
                Check(panel.Pointer(cam, EventType.MouseDrag, end, false, false), "saturated drag");
                yield return null;
                yield return new WaitForEndOfFrame();
                var ui = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
                ui.ReadPixels(new Rect(0, 0, Screen.width, Screen.height), 0, 0);
                ui.Apply();
                File.WriteAllBytes(Path.Combine(Output, "RopePanel.png"), ui.EncodeToPNG());
                Destroy(ui);
                Check(panel.Pointer(cam, EventType.MouseUp, end, false, false), "panel release");
                Check(controller.enabled, "camera restored");
                Vector2 repeat = cam.WorldToScreenPoint(rig.Node(3, 9));
                Check(panel.Pointer(cam, EventType.MouseDown, repeat, false, false) && !controller.enabled, "repeat camera capture");
                panel.enabled = false;
                Check(controller.enabled, "disabled panel restores camera");
                panel.enabled = true;
                Destroy(controller);
                var held = rig.Node(3, 9) - rig.Root.TransformPoint(RopeRig.NodeRest(0, 3, 9));
                Check(Mathf.Abs(held.x - .293165f) < .001f && Mathf.Abs(held.y) <= .1201f, "release held");
                Capture(cam, near, target, "RopeDrag");
                panel.Toggle();
                Destroy(panel);
                rig.Reset(-1);
                var preview = VerifyContact.Preview(cam, room, rig);
                while (preview.MoveNext()) yield return preview.Current;
            }
            if (title == "Training")
            {
                var west = TestRig(cam, room, "West");
                var east = TestRig(cam, room, "East");
                TestTrainingPanel(cam, room, west, east);
                west.Set(2, 3, 0, new Vector4(0, 0, 6, 0));
                var other = new Mesh();
                Check(Travel(Skin(room, "East", 2, 3), other, true) < .0001f, "independent training rings");
                Destroy(other);
                west.Reset(-1);
            }
            SceneManager.SetActiveScene(gameObject.scene);
            yield return SceneManager.UnloadSceneAsync(scene);
            ab.Unload(false);
            yield return Resources.UnloadUnusedAssets();
            yield return null;
            Check(!GameObject.Find("Map"), "unload");
            Debug.Log("SKYLINE QA PASS " + title + " renderers " + parts.Length);
            ++index;
        }
        masks.Unload(true);
        Destroy(cam.gameObject);
        yield return null;
        yield return Resources.UnloadUnusedAssets();
        yield return new WaitForSecondsRealtime(1f);
    }

#endif
    public static void Capture(Camera cam, Vector3 eye, Vector3 target, string title)
    {
        cam.transform.position = eye;
        cam.transform.LookAt(target);
        var rt = new RenderTexture(1280, 720, 24);
        rt.antiAliasing = 4;
        cam.targetTexture = rt;
        cam.Render();
        var resolved = new RenderTexture(1280, 720, 0);
        Graphics.Blit(rt, resolved);
        RenderTexture.active = resolved;
        var shot = new Texture2D(1280, 720, TextureFormat.RGB24, false);
        shot.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
        shot.Apply();
#if HS1 || HS2 || COM3D2
        if (title.StartsWith("Logo"))
        {
            // A missing decal produces zero transitions, a solid quad only two per row.
            var pixels=shot.GetPixels32();
            int transitions=0;
            int row=shot.width*(shot.height/2);
            for (int x=1; x<shot.width; ++x)
                if ((pixels[row+x-1].r<70)!=(pixels[row+x].r<70)) ++transitions;
            Check(transitions>=8,"missing or opaque logo "+title);
            Debug.Log("SKYLINE LOGO PASS "+title+" edges "+transitions);
        }
#endif
        File.WriteAllBytes(Path.Combine(Output, title + ".png"), shot.EncodeToPNG());
        cam.targetTexture = null;
        RenderTexture.active = null;
        Destroy(shot);
        Destroy(rt);
        Destroy(resolved);
    }
}
