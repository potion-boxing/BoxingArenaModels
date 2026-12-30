using System;
using System.Linq;
using UnityEngine;
using Potion.Boxing;
using Object = UnityEngine.Object;

static class StudioRopes
{
    static Transform Child(Transform parent, string name, Vector3 position)
    {
        var go = new GameObject(name);
        go.layer = parent.gameObject.layer;
        go.transform.SetParent(parent, false);
        go.transform.localPosition = position;
        return go.transform;
    }

    public static void Build(Transform room, string map)
    {
        if (map == "Arena") Bind(room, "Main", Vector3.zero);
        if (map == "Training")
        {
            Bind(room, "West", new Vector3(-5.65f, 0, 14.15f));
            Bind(room, "East", new Vector3(5.65f, 0, 14.15f));
        }
    }

    static void Bind(Transform room, string ring, Vector3 center)
    {
        Transform root = Child(room, "SkylineRopes_" + ring, center);
        for (int side = 0; side < 4; ++side)
        {
            var ties = new Transform[16];
            for (int tier = 0; tier < 4; ++tier)
            {
                var section = Child(root, RopeRig.Section(side, tier), Vector3.zero);
                var bones = new Transform[RopeRig.Spans + 1];
                var pivot = section;
                var link = RopeRig.Step * Vector3.Cross(RopeRig.Normal[side], Vector3.up);
                for (int i = 0; i < 3; ++i)
                {
                    pivot = Child(pivot, "FK_" + RopeRig.Handles[i],
                        i == 0 ? RopeRig.Rest(side, tier, 0) - link : link);
                    Child(pivot, RopeRig.Handles[i], link);
#if COM3D2
                    Child(section, "IK_"+RopeRig.Handles[i], RopeRig.Rest(side,tier,i));
#endif
                }
                for (int j = 0; j <= RopeRig.Spans; ++j)
                    bones[j] = Child(section, "Bend_" + j, RopeRig.NodeRest(side, tier, j));
                // Each strap uses the two neighbouring bones on each tier.
                for (int k = 0; k < 2; ++k)
                {
                    int start = Mathf.FloorToInt(RopeRig.Index(k == 0 ? -1.025f : 1.025f));
                    ties[tier * 4 + 2 * k] = bones[start];
                    ties[tier * 4 + 2 * k + 1] = bones[start + 1];
                }
                Skin(room, ring, center, side, tier, bones);
            }
            Skin(room, ring, center, side, 4, ties);
        }
    }

    static BoneWeight Weight(Vector3 p, int side, bool tie)
    {
        float x = Vector3.Dot(p, Vector3.Cross(RopeRig.Normal[side], Vector3.up));
        float index = RopeRig.Index(tie ? (x < 0 ? -1.025f : 1.025f) : x);
        int left = Mathf.Min(RopeRig.Spans - 1, Mathf.FloorToInt(index));
        float t = index - left;
        int a = tie ? (x < 0 ? 0 : 2) : left, b = a + 1;
        if (t > .5f) { int swap = a; a = b; b = swap; t = 1 - t; }
        if (!tie) return new BoneWeight { boneIndex0 = a, boneIndex1 = b, weight0 = 1 - t, weight1 = t };

        // Vertical straps interpolate between the two adjacent strands.
        float y = Mathf.Clamp((p.y - 1.4f) / .3f, 0, 3);
        int lo = Mathf.Min(2, Mathf.FloorToInt(y)), hi = lo + 1;
        // Keep the 52 mm wraps rigid at each strand. Stretch only the web between them.
        float f = Mathf.Clamp01(((y - lo) * .3f - .052f) / .196f);
        if (f > .5f) { int swap = lo; lo = hi; hi = swap; f = 1 - f; }
        BoneWeight w = new BoneWeight
        {
            boneIndex0 = 4 * lo + a,
            weight0 = (1 - f) * (1 - t),
            boneIndex1 = 4 * lo + b,
            weight1 = (1 - f) * t,
            boneIndex2 = 4 * hi + a,
            weight2 = f * (1 - t),
            boneIndex3 = 4 * hi + b,
            weight3 = f * t
        };
        if (w.weight2 > w.weight1)
        {
            int id = w.boneIndex1; w.boneIndex1 = w.boneIndex2; w.boneIndex2 = id;
            float v = w.weight1; w.weight1 = w.weight2; w.weight2 = v;
        }
        return w;
    }

    static void Skin(Transform room, string ring, Vector3 center, int side, int tier, Transform[] bones)
    {
        string name = "Rope_" + ring + "_" + side + "_" + tier;
        var group = room.Find(name);
        if (!group || group.childCount != 1) throw new InvalidOperationException(name);
        var part = group.GetChild(0);
        var filter = part.GetComponent<MeshFilter>();
        var mesh = filter.sharedMesh;
        var original = part.GetComponent<MeshRenderer>();
        var mat = original.sharedMaterial;
        mesh.bindposes = bones.Select(b => b.worldToLocalMatrix * part.localToWorldMatrix).ToArray();
        mesh.boneWeights = mesh.vertices.Select(p => Weight(p - center, side, tier == 4)).ToArray();
        Object.DestroyImmediate(original);
        Object.DestroyImmediate(filter);
        var skin = part.gameObject.AddComponent<SkinnedMeshRenderer>();
        skin.sharedMesh = mesh;
        skin.sharedMaterial = mat;
        skin.bones = bones;
        skin.rootBone = room;
        skin.quality = SkinQuality.Bone4;
#if COM3D2
        skin.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
        skin.receiveShadows = true;
#else
        skin.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
#endif
        var bounds = mesh.bounds;
        bounds.Expand(7f);
        skin.localBounds = bounds;
    }
}
