using UnityEngine;
using Potion.Boxing;

public static class VerifyClearance
{
    static void Bone(Transform parent, string name, Vector3 pos)
    {
        Transform bone = new GameObject(name).transform;
        bone.SetParent(parent, false);
        bone.localPosition = pos;
    }

    static void CheckBack(RopeRig rig, float scale)
    {
        // Independent world-space Studio character, facing away from the rope.
        var actor = new GameObject("Standing HS2 proxy");
        actor.AddComponent<AIChara.ChaControl>();
        actor.transform.localScale = Vector3.one * scale;
        actor.transform.position = rig.Root.TransformPoint(new Vector3(3.075f - .19f, 1, 0));
        Bone(actor.transform, "cf_J_Waist01", new Vector3(0, .88f, 0));
        Bone(actor.transform, "cf_J_Spine02", new Vector3(0, 1.09f, 0));
        Bone(actor.transform, "cf_J_Spine03", new Vector3(0, 1.30f, 0));
        Bone(actor.transform, "cf_J_Neck", new Vector3(0, 1.41f, 0));
        Bone(actor.transform, "cf_J_ArmUp00_L", new Vector3(0, 1.30f, -.19f));
        Bone(actor.transform, "cf_J_ArmUp00_R", new Vector3(0, 1.30f, .19f));
        var bodies = new StudioBodies();
        bodies.Refresh();
        var contact = new RopeContact(rig);
        Vector3 rest = rig.Node(3, 12);
        for (int i = 0; i < 3; i++)
        {
            actor.transform.position = rig.Root.TransformPoint(new Vector3(3.075f - (i == 1 ? .07f : .19f), 1, 0));
            for (int frame = 0; frame < 90; frame++)
            {
                contact.Begin();
                bodies.Sample(contact, rig.Root);
                contact.Step(1f / 60);
            }
            float push = (rig.Node(3, 12).x - rest.x) / scale;
            if (bodies.Count != 1 || (i == 1 ? push < .07f : Mathf.Abs(push) > .0001f))
                throw new System.Exception("HS2 back gap phase " + i + " push " + push + " scale " + scale + " actors " + bodies.Count);
        }
        contact.Clear();
        Object.DestroyImmediate(actor);
        Debug.Log("SKYLINE HS2 BACK PASS " + scale);
    }

    static void CheckCalf(RopeRig rig, float scale, string prefix, string side, bool late)
    {
        var actor = new GameObject("HS2 calf test");
        actor.AddComponent<AIChara.ChaControl>();
        var root = actor.transform;
        root.localScale = Vector3.one * scale;
        root.position = rig.Root.TransformPoint(new Vector3(2.62f, 1, RopeRig.Pitch * .5f));
        Bone(root, prefix + "Waist01", Vector3.up * .9f);
        Bone(root, prefix + "Spine03", Vector3.up * 1.32f);
        foreach (string suffix in new[] { "_L", "_R" })
        {
            Bone(root, prefix + "ArmLow01" + suffix, Vector3.up);
            Bone(root, prefix + "Hand" + suffix, Vector3.up);
        }
        var bodies = new StudioBodies();
        bodies.Refresh();
        Bone(root, prefix + "LegUp00" + side, Vector3.up * .84f);
        string extra = late ? "" : "_s";
        Bone(root, prefix + "LegLow01" + extra + side, new Vector3(.22f, .6f, 0));
        Bone(root, prefix + "LegLow02" + extra + side, new Vector3(.45f, .4f, 0));
        Bone(root, prefix + "LegLow03" + extra + side, new Vector3(.39f, .22f, 0));
        Bone(root, prefix + (late ? "Foot" : "Foot01") + side, new Vector3(.25f, .08f, 0));
        if (!late) bodies = new StudioBodies();
        bodies.Refresh();
        var contact = new RopeContact(rig);
        for (int i = 0; i < 2; i++)
        {
            if (i == 1) root.position -= Vector3.right * .4f * scale;
            for (int frame = 0; frame < 90; frame++)
            {
                contact.Begin();
                bodies.Sample(contact, rig.Root);
                contact.Step(1f / 60);
            }
            var middle = (rig.Node(0, 12) + rig.Node(0, 13)) * .5f;
            float push = rig.Root.InverseTransformPoint(middle).x - 3.075f;
            if (bodies.Count != 1 || (i == 0 ? push < .09f || contact.Loaded != 1 : Mathf.Abs(push) > .0001f || contact.Loaded != 0))
                throw new System.Exception("HS2 calf " + prefix + side + " late=" + late + " scale=" + scale + " phase=" + i + " push=" + push + " loaded=" + contact.Loaded);
        }
        contact.Clear();
        Object.DestroyImmediate(actor);
        Debug.Log("SKYLINE HS2 CALF PASS " + prefix + side + " late=" + late + " scale=" + scale);
    }

    public static void Run(RopeRig rig, float scale)
    {
        CheckBack(rig, scale);
        CheckCalf(rig, scale, "cf_J_", "_L", false);
        CheckCalf(rig, scale, "cm_J_", "_R", true);
        var sim = new RopeContact(rig);
        for (int line = 0; line < 16; line++)
        {
            Vector3 n = RopeRig.Normal[line / 4];
            Vector3 local = rig.BasePoint(line, 12);
            foreach (Vector3 delta in new[] { n * .25f, -n * .25f, n * .09f + Vector3.up * .09f })
            {
                sim.Begin();
                Vector3 world = rig.Root.TransformPoint(local) + delta * scale;
                sim.Sample(rig.Root.InverseTransformPoint(world), .07f, Vector3.zero, true);
                if (sim.Loaded != 0) throw new System.Exception("HS2 separated arm " + line + " " + delta + " scale " + scale);
            }
            sim.Begin();
            sim.Sample(local - n * .06f, .07f, Vector3.zero, true);
            if (sim.Loaded != 1) throw new System.Exception("HS2 touching arm " + line);
        }
        Debug.Log("SKYLINE HS2 GAP PASS " + scale + " 16 lines");
    }
}
