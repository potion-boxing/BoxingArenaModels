using System;
using System.Collections;
using UnityEngine;
using Potion.Boxing;

// Test double in the isolated player only. No game components are redistributed.
#if HS1
namespace AIChara { public sealed class ChaControl : MonoBehaviour {} }

namespace Studio { public sealed class CameraControl : MonoBehaviour {} }
#elif HS2
namespace AIChara { public sealed class ChaControl : MonoBehaviour {} }

namespace Studio { public sealed class CameraControl : MonoBehaviour { public delegate bool NoCtrlFunc(); public NoCtrlFunc noCtrlCondition=delegate { return false; }; public int stops; void OnDisable() { ++stops; } } }
#elif COM3D2
public sealed class Maid : MonoBehaviour { public bool Visible {get;set;} void Awake(){ Visible=true; } }

public sealed class UltimateOrbitCamera : MonoBehaviour {}
#else
public sealed class ChaControl : MonoBehaviour { }

namespace Studio { public sealed class CameraControl : MonoBehaviour { } }
#endif

public static class VerifyContact
{
    public static void VerifyHeld(RopeRig rig)
    {
        var sim = new RopeContact(rig);
        rig.Reset(-1);
        rig.Hold();
        Check(!rig.Held, "no empty hold");
        var rest = rig.Node(3, 12);
        sim.Begin();
        sim.Sample(rig.Root.InverseTransformPoint(rest) - Vector3.right * .04f, .15f, Vector3.zero, false);
        sim.Step(1f / 30);
        var bent = rig.Node(3, 12);
        rig.Hold();
        Check(rig.Held && (bent - rest).magnitude > .01f, "hold live contact");
        sim.Clear();
        rig.Save();
        rig.SetFree(true);
        rig.Release();
        rig.SetFree(false);
        Check(rig.Held && (rig.Node(3, 12) - bent).magnitude < .0001f, "park held pose");
        rig.Release();
        rig.Load();
        Check(rig.Held && (rig.Node(3, 12) - bent).magnitude < .0001f, "saved hold");
        rig.Release();
        sim.Begin();
        sim.Step(1f / 30);
        Check(!rig.Held && (rig.Node(3, 12) - rest).magnitude < .0001f, "release held pose");
        Debug.Log("SKYLINE HOLD PASS " + rig.Root.name);
    }

    const float Dt = 1f / 60f;
    static void Check(bool value, string name)
    {
        if (!value) throw new Exception("Contact: " + name);
    }

    static Transform Child(Transform parent, string name, Vector3 offset)
    {
#if HS1
        if (name.StartsWith("cf_",StringComparison.OrdinalIgnoreCase) &&
            parent.GetComponentInParent<Animator>() != null &&
            parent.GetComponentInParent<Animator>().transform.parent.name.EndsWith("East"))
            name="cm_J_"+name.Substring(5);
        var t = new GameObject(name).transform;
#elif HS2
        if (name.StartsWith("cf_",StringComparison.OrdinalIgnoreCase) &&
                parent.GetComponentInParent<AIChara.ChaControl>() != null &&
                parent.GetComponentInParent<AIChara.ChaControl>().transform.parent.name.EndsWith("East"))
                name="cm_J_"+name.Substring(5);
            var t = new GameObject(name).transform;
#else
        var t = new GameObject(name).transform;
#endif
        t.SetParent(parent, false);
        t.localPosition = offset;
        return t;
    }

#if COM3D2
    // Inspect object identity to distinguish actual reuse from a successful rebuild.
    public static void VerifyBodyCache()
    {
        var root = new GameObject("Cache test");
        try
        {
            var actor = root.AddComponent<Maid>();
            var skeleton = Child(root.transform, "Bip01", Vector3.zero);
            var hips = Child(skeleton, "Bip01 Pelvis", Vector3.up);
            var chest = Child(hips, "Bip01 Spine1a", Vector3.up);
            foreach (string side in new[] { "L ", "R " })
            {
                var upper = Child(chest, "Bip01 " + side + "UpperArm", Vector3.zero);
                var elbow = Child(upper, "Bip01 " + side + "Forearm", Vector3.down);
                Child(elbow, "Bip01 " + side + "Hand", Vector3.down);
                var thigh = Child(hips, "Bip01 " + side + "Thigh", Vector3.zero);
                var knee = Child(thigh, "Bip01 " + side + "Calf", Vector3.down);
                Child(knee, "Bip01 " + side + "Foot", Vector3.down);
            }
            var cache = new StudioBodies();
            var field = typeof(StudioBodies).GetField("bodies",
                System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
            var entries = (IList)field.GetValue(cache);
            cache.Refresh();
            Check(entries.Count == 1, "one actor");
            object first = entries[0];
            var complete = first.GetType().GetProperty("Complete");
            Check((bool)complete.GetValue(first, null), "complete bilateral skeleton");
            cache.Refresh();
            Check(entries.Count == 1 && ReferenceEquals(first, entries[0]), "complete cache hit");

            var hand = skeleton.Find("Bip01 Pelvis/Bip01 Spine1a/Bip01 R UpperArm/Bip01 R Forearm/Bip01 R Hand");
            var parent = hand.parent;
            UnityEngine.Object.DestroyImmediate(hand.gameObject);
            cache.Refresh();
            Check(entries.Count == 1 && !(bool)complete.GetValue(entries[0], null), "missing hand invalidates cache");
            Child(parent, "Bip01 R Hand", Vector3.down);
            cache.Refresh();
            Check(entries.Count == 1 && (bool)complete.GetValue(entries[0], null), "replacement hand detected");
            object repaired = entries[0];
            root.SetActive(false);
            cache.Refresh();
            Check(entries.Count == 0, "disabled actor removed");
            root.SetActive(true);
            cache.Refresh();
            Check(entries.Count == 1 && !ReferenceEquals(repaired, entries[0]), "reactivated actor rebuilt");
            UnityEngine.Object.DestroyImmediate(actor);
            cache.Refresh();
            Check(entries.Count == 0, "destroyed owner removed");
            root.AddComponent<Maid>();
            cache.Refresh();
            Check(entries.Count == 1 && (bool)complete.GetValue(entries[0], null), "replacement owner detected");
            Debug.Log("SKYLINE BODY CACHE PASS");
        }
        finally { UnityEngine.Object.DestroyImmediate(root); }
    }
#endif

#if !COM3D25
    static void Settle(RopePanel panel)
    {
        for (int i = 0; i < 90; ++i) panel.Simulate(Dt);
    }

    static GameObject Shape(Transform parent, Material material, Vector3 size, Vector3 offset)
    {
        var proxy = GameObject.CreatePrimitive(PrimitiveType.Sphere);
        proxy.layer = 11;
        proxy.transform.SetParent(parent, false);
        proxy.transform.localPosition = offset;
        proxy.transform.localScale = size;
        proxy.GetComponent<Renderer>().sharedMaterial = material;
        return proxy;
    }

    public static IEnumerator Preview(Camera cam, Transform room, RopeRig rig)
    {
        var actor = Actor(rig);
        var root = rig.Root;
#if COM3D2
        var body=actor.Find("BodyTop/Bip01");
#else
        var body = actor.Find("BodyTop/p_cf_body_bone");
#endif
        var mat = new Material(VerifyStudioMaps.Skin(room, "Main", 0, 3).sharedMaterial);
        mat.mainTexture = Texture2D.whiteTexture;
        mat.SetTexture("_EmissionMap", Texture2D.whiteTexture);
        mat.color = new Color(.10f, .58f, .56f);
        mat.SetColor("_EmissionColor", new Color(.02f, .11f, .12f));
        var joint = new Material(mat);
        joint.color = new Color(.025f, .08f, .12f);
        joint.SetColor("_EmissionColor", new Color(.01f, .02f, .03f));
        Shape(body, mat, new Vector3(.30f, .29f, .35f), new Vector3(2.99f, 1.91f, 0));
        Shape(body, joint, new Vector3(.27f, .34f, .31f), new Vector3(3.01f, 2.075f, 0));
        Shape(body, mat, new Vector3(.34f, .32f, .44f), new Vector3(3.03f, 2.28f, 0));
        Shape(body, joint, new Vector3(.13f, .21f, .13f), new Vector3(2.99f, 2.43f, 0));
        Shape(body, mat, new Vector3(.23f, .29f, .22f), new Vector3(2.92f, 2.59f, 0));
        GameObject leftArm = null;
        for (int i = -1; i <= 1; i += 2)
        {
            Shape(body, mat, new Vector3(.15f, .44f, .15f), new Vector3(2.98f, 1.65f, i * .105f));
            Shape(body, joint, Vector3.one * .13f, new Vector3(2.96f, 1.45f, i * .105f));
            Shape(body, mat, new Vector3(.13f, .40f, .13f), new Vector3(2.96f, 1.25f, i * .105f));
            Shape(body, joint, new Vector3(.25f, .13f, .13f), new Vector3(2.89f, 1.055f, i * .105f));
            Shape(body, joint, Vector3.one * .15f, new Vector3(2.99f, 2.29f, i * .20f));
            var arm = Shape(body, mat, new Vector3(.13f, .34f, .13f), new Vector3(2.96f, 2.14f, i * .225f));
            if (i == 1) leftArm = arm;
        }
        var panel = new GameObject("Contact preview").AddComponent<RopePanel>();
        panel.Refresh();
        Settle(panel);
        yield return null;
        yield return new WaitForEndOfFrame();
        VerifyStudioMaps.Capture(cam, root.TransformPoint(new Vector3(4.72f, 4.36f, -1.45f)),
            root.TransformPoint(new Vector3(3.04f, 2.04f, 0)), "RopeContact");
        actor.localPosition = Vector3.left * .5f;
        leftArm.SetActive(false);
#if HS1 || HS2
        var elbow=Child(body,"cf_J_ArmLow01_L",new Vector3(3.27f,2.325f,.225f));
        var hand=Child(body,"cf_j_hand_L",new Vector3(3.575f,2.325f,.225f));
#elif COM3D2
        var elbow=Child(body,"Bip01 L Forearm",new Vector3(3.27f,2.325f,.225f));
        var hand=Child(body,"Bip01 L Hand",new Vector3(3.575f,2.325f,.225f));
#else
        var elbow = Child(body, "cf_j_forearm01_L", new Vector3(3.27f, 2.325f, .225f));
        var hand = Child(body, "cf_j_hand_L", new Vector3(3.575f, 2.325f, .225f));
#endif
        Shape(body, mat, new Vector3(.34f, .135f, .13f), new Vector3(3.13f, 2.31f, .225f));
        Shape(elbow, joint, Vector3.one * .13f, Vector3.zero);
        Shape(elbow, mat, new Vector3(.34f, .125f, .125f), Vector3.right * .15f);
        Shape(hand, mat, Vector3.one * .18f, Vector3.zero);
        panel.Refresh();
        Settle(panel);
        yield return null;
        yield return new WaitForEndOfFrame();
        VerifyStudioMaps.Capture(cam, root.TransformPoint(new Vector3(5.46f, 2.69f, -.85f)),
            root.TransformPoint(new Vector3(3.05f, 2.15f, .225f)), "RopeArm");
        panel.SetAutomatic(false);
        UnityEngine.Object.Destroy(panel.gameObject);
        UnityEngine.Object.Destroy(actor.gameObject);
        UnityEngine.Object.Destroy(mat);
        UnityEngine.Object.Destroy(joint);
        yield return null;
    }

    static Transform Actor(RopeRig rig)
    {
        Transform actor = Child(rig.Root, "QA character", Vector3.zero);
#if HS1
        actor.gameObject.AddComponent<Animator>();
        var body=Child(Child(actor,"BodyTop",Vector3.zero),"p_cf_body_bone",Vector3.zero);
        var hips=Child(body,"cf_J_Waist01",new Vector3(2.99f,1.90f,0));
        var spine=Child(hips,"cf_j_spine02",new Vector3(.02f,.21f,0));
        var chest=Child(spine,"cf_j_spine03",new Vector3(.02f,.21f,0));
        var neck=Child(chest,"cf_j_neck",new Vector3(-.05f,.1f,0));
        var head=Child(neck,"cf_j_head",new Vector3(-.06f,.15f,0));
#elif HS2
        actor.gameObject.AddComponent<AIChara.ChaControl>();
        var body=Child(Child(actor,"BodyTop",Vector3.zero),"p_cf_body_bone",Vector3.zero);
        var hips=Child(body,"cf_J_Waist01",new Vector3(2.99f,1.90f,0));
        var spine=Child(hips,"cf_j_spine02",new Vector3(.02f,.21f,0));
        var chest=Child(spine,"cf_j_spine03",new Vector3(.02f,.21f,0));
        var neck=Child(chest,"cf_j_neck",new Vector3(-.05f,.1f,0));
        var head=Child(neck,"cf_j_head",new Vector3(-.06f,.15f,0));
#elif COM3D2
        actor.gameObject.AddComponent<Maid>();
        var body=Child(Child(actor,"BodyTop",Vector3.zero),"Bip01",Vector3.zero);
        var hips=Child(body,"Bip01 Pelvis",new Vector3(2.99f,1.90f,0));
        var spine=Child(hips,"Bip01 Spine0a",new Vector3(.02f,.21f,0));
        var chest=Child(spine,"Bip01 Spine1a",new Vector3(.02f,.21f,0));
        var neck=Child(chest,"Bip01 Neck",new Vector3(-.05f,.1f,0));
        var head=Child(neck,"Bip01 Head",new Vector3(-.06f,.15f,0));
#else
        actor.gameObject.AddComponent<ChaControl>();
        var body = Child(Child(actor, "BodyTop", Vector3.zero), "p_cf_body_bone", Vector3.zero);
        var hips = Child(body, "cf_j_hips", new Vector3(2.99f, 1.90f, 0));
        var spine = Child(hips, "cf_j_spine02", new Vector3(.02f, .21f, 0));
        var chest = Child(spine, "cf_j_spine03", new Vector3(.02f, .21f, 0));
        var neck = Child(chest, "cf_j_neck", new Vector3(-.05f, .1f, 0));
        var head = Child(neck, "cf_j_head", new Vector3(-.06f, .15f, 0));
#endif
        return actor;
    }

    public static void Run(Camera cam, Transform room, string name, RopeRig rig)
    {
#if COM3D2
        if (name == "Main") VerifyBodyCache();
#endif
        var actor = Actor(rig);
        var root = rig.Root;
        var top = rig.Node(3, 12);
        var next = rig.Node(2, 12);
        var panel = new GameObject("Contact test").AddComponent<RopePanel>();
        panel.Refresh(); // Run with the posing panel closed.
        panel.Simulate(Dt);
        float first = rig.Node(3, 12).x - top.x;
        Check(first > .14f && first < .17f, "back cleared on first frame " + name);
        Settle(panel);
        var held = rig.Node(3, 12);
        Check(held.x - top.x > .13f && held.x - top.x < .17f && Mathf.Abs(held.y - top.y) < .0001f, "back hold " + name);
        Check(rig.Node(2, 12).x - next.x > .07f, "waist");
        Check((rig.Node(1, 12) - root.TransformPoint(RopeRig.NodeRest(0, 1, 12))).magnitude < .0001f, "untouched height");
        Check((rig.Node(7, 12) - root.TransformPoint(RopeRig.NodeRest(1, 3, 12))).magnitude < .0001f, "untouched side");
        var baked = new Mesh();
        Check(VerifyStudioMaps.Travel(VerifyStudioMaps.Skin(room, name, 0, 3), baked, true) > .13f, "skin endpoints");
        Check(VerifyStudioMaps.Travel(VerifyStudioMaps.Skin(room, name, 0, 4), baked, false) > .05f, "strap");
        if (name != "Main")
        {
            string other = name == "West" ? "East" : "West";
            Check(VerifyStudioMaps.Travel(VerifyStudioMaps.Skin(room, other, 0, 3), baked, true) < .0001f, "other ring");
        }
        Settle(panel);
        Check((rig.Node(3, 12) - held).magnitude < .0001f, "stable hold");
        var selected = panel.SceneRig(Array.IndexOf(RopeRig.Rings, name));
        selected.Hold();
        actor.localPosition = Vector3.left;
        Settle(panel);
        Check(selected.Held && (rig.Node(3, 12) - held).magnitude < .0001f, "hold after actor moves");
        panel.SetAutomatic(false);
        Check((rig.Node(3, 12) - held).magnitude < .0001f, "hold while automatic off");
        selected.Release();
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "manual after release");
        actor.localPosition = Vector3.zero;
        panel.SetAutomatic(true);
        Settle(panel);
        actor.localPosition = Vector3.left;
        panel.Simulate(Dt);
        Check(rig.Node(3, 12).x < held.x && rig.Node(3, 12).x > top.x, "damped release");
        Settle(panel);
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "release");
        actor.localPosition = Vector3.right * .15f;
        Settle(panel);
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "outside");
        actor.localPosition = Vector3.zero;
        var second = Actor(rig);
        panel.Refresh();
        Settle(panel);
        Check((rig.Node(3, 12) - held).magnitude < .0001f, "overlap does not double the force");
#if COM3D2

    actor.GetComponent<Maid>().Visible=false;
    second.GetComponent<Maid>().Visible=false;
    Settle(panel);
    Check((rig.Node(3,12)-top).magnitude<.0001f,"invisible actor");
    actor.GetComponent<Maid>().Visible=true;
    second.gameObject.SetActive(false);
#else
        second.gameObject.SetActive(false);
#endif
        actor.gameObject.SetActive(false);
        Settle(panel);
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "hidden characters");
        actor.localPosition = Vector3.left * .5f;
#if HS1 || HS2
        var body=actor.Find("BodyTop/p_cf_body_bone");
        Child(body,"cf_J_ArmLow01_L",new Vector3(3.35f,2.35f,0));
        Child(body,"cf_j_hand_L",new Vector3(3.575f,2.35f,0));
#elif COM3D2
        var body=actor.Find("BodyTop/Bip01");
        Child(body,"Bip01 L Forearm",new Vector3(3.35f,2.35f,0));
        Child(body,"Bip01 L Hand",new Vector3(3.575f,2.35f,0));
#else
        var body = actor.Find("BodyTop/p_cf_body_bone");
        Child(body, "cf_j_forearm01_L", new Vector3(3.35f, 2.35f, 0));
        Child(body, "cf_j_hand_L", new Vector3(3.575f, 2.35f, 0));
#endif
        actor.gameObject.SetActive(true);
        panel.Refresh();
        Settle(panel);
        Check(top.y - rig.Node(3, 12).y > .05f && top.y - rig.Node(3, 12).y <= .1201f, "arm presses down");
        panel.SetAutomatic(false);
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "off restores");
        Settle(panel);
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "off stays manual");
        panel.SetAutomatic(true);
        Settle(panel);
        Check(top.y - rig.Node(3, 12).y > .05f, "reenable without opening panel");
        panel.enabled = false;
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "disable removes contact");
        UnityEngine.Object.DestroyImmediate(panel.gameObject);
        actor.gameObject.SetActive(false);
        UnityEngine.Object.Destroy(actor.gameObject);
        UnityEngine.Object.Destroy(second.gameObject);
        UnityEngine.Object.Destroy(baked);

        // Recreate a Studio translation across the edge, between two joints.
        var standing = Actor(rig);
#if COM3D2
        var skeleton=standing.Find("BodyTop/Bip01");
#else
        var skeleton = standing.Find("BodyTop/p_cf_body_bone");
#endif
        foreach (string suffix in new[] { "_L", "_R" })
        {
            float z = suffix == "_L" ? -.09f : .09f;
#if HS1 || HS2
            Child(skeleton,"cf_J_LegUp00"+suffix,new Vector3(3,1.83f,z));
            Child(skeleton,"cf_J_LegLow01"+suffix,new Vector3(3,1.45f,z));
            Child(skeleton,"cf_j_foot"+suffix,new Vector3(3,1.03f,z));
#elif COM3D2
            Child(skeleton,"Bip01 "+suffix.Substring(1)+" Thigh",new Vector3(3,1.83f,z));
            Child(skeleton,"Bip01 "+suffix.Substring(1)+" Calf",new Vector3(3,1.45f,z));
            Child(skeleton,"Bip01 "+suffix.Substring(1)+" Foot",new Vector3(3,1.03f,z));
#else
            Child(skeleton, "cf_j_thigh00" + suffix, new Vector3(3, 1.83f, z));
            Child(skeleton, "cf_j_leg01" + suffix, new Vector3(3, 1.45f, z));
            Child(skeleton, "cf_j_foot" + suffix, new Vector3(3, 1.03f, z));
#endif
        }
        var probe = new GameObject("Moving pose").AddComponent<RopePanel>();
        probe.Refresh();
        standing.localPosition = new Vector3(.19f, 0, RopeRig.Pitch * .5f);
        probe.Simulate(Dt);
        for (int tier = 0; tier < 4; ++tier)
        {
            var mesh = new Mesh();
            var skin = VerifyStudioMaps.Skin(room, name, 0, tier);
            skin.BakeMesh(mesh);
            int inspected = 0;
            foreach (Vector3 vertex in mesh.vertices)
            {
                Vector3 local = root.InverseTransformPoint(skin.transform.TransformPoint(vertex));
                if (Mathf.Abs(local.z - RopeRig.Pitch * .5f) > .125f) continue;
                ++inspected;
                Check(local.x > 3.19f + (tier < 2 ? .085f : .13f), "skin clearance " + name + " " + tier + " " + local);
            }
            Check(inspected > 0, "sampled skin");
            UnityEngine.Object.Destroy(mesh);
            Vector3 point = root.InverseTransformPoint(Vector3.Lerp(rig.Node(tier, 12), rig.Node(tier, 13), .5f));
            Check(point.x > 3.19f + (tier < 2 ? .11f : .15f), "first frame clearance " + name + " " + tier + " " + point);
        }
        standing.localPosition = Vector3.right * .65f;
        Settle(probe);
        Check((rig.Node(3, 12) - top).magnitude < .0001f, "far outside");
        UnityEngine.Object.DestroyImmediate(probe.gameObject);
        UnityEngine.Object.DestroyImmediate(standing.gameObject);
        Debug.Log("SKYLINE FOUR HEIGHTS PASS " + name);

        VerifyHeld(rig);
        var sim = new RopeContact(rig);
        for (int line = 0; line < 16; ++line)
        {
            var n = RopeRig.Normal[line / 4];
            rig.Set(line / 4, line % 4, 1, new Vector4(.04f, 0, 1, 0));
            var prior = rig.Snapshot(line);
            prior[12] = n * .03f;
            rig.Restore(line, prior);
            var original = rig.Node(line, 12);
            var local = root.InverseTransformPoint(original);
            for (int i = 0; i < 50; ++i)
            {
                sim.Begin();
                sim.Sample(local - n * .04f, .15f, Vector3.zero, false);
                sim.Step(1f / 30);
            }
            Check(Vector3.Dot(rig.Node(line, 12) - original, n) > .13f, "manual plus contact " + line);
            var live = rig.Node(line, 12);
            rig.Save();
            Check(!rig.Held, "saving does not pause contact");
            for (int i = 0; i < 60; ++i) { sim.Begin(); sim.Step(1f / 30); }
            Check((rig.Node(line, 12) - original).magnitude < .0001f, "returns to manual " + line);
            rig.Reset(-1);
            rig.Load();
            sim.Begin();
            sim.Step(1f / 30);
            Check(rig.Held && (rig.Node(line, 12) - live).magnitude < .0001f, "live preset");
            rig.Release();
            Check((rig.Node(line, 12) - original).magnitude < .0001f, "release retains manual pose");
            rig.Reset(-1);
        }
#if HS1
        Debug.Log("SKYLINE CONTACT PASS "+name+" mock Animator, torso, arm, multiple, disable, manual, 16 spans");
#elif COM3D2
        Debug.Log("SKYLINE CONTACT PASS "+name+" mock Maid, torso, arm, multiple, disable, manual, 16 spans");
#else
        Debug.Log("SKYLINE CONTACT PASS " + name + " mock ChaControl, torso, arm, multiple, disable, manual, 16 spans");
#endif
    }
#endif
}
