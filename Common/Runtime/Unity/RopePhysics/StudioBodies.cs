using System;
using System.Collections.Generic;
using UnityEngine;

namespace Potion.Boxing
{
    // Resolve the game's component without distributing game assemblies.
    internal sealed class StudioBodies
    {
        readonly Type character = ResolveCharacter();

        static Type ResolveCharacter()
        {
#if HS1
            // StudioNEO's body animator owns the cf_J_ or cm_J_ skeleton.
            return typeof(Animator);
#elif COM3D2
            return PhotoRig.ActorType;
#else
            // StudioNEOV2 uses AIChara. The stand-alone test and KK use the global type.
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                Type candidate = assembly.GetType("AIChara.ChaControl", false);
                if (candidate != null && typeof(Component).IsAssignableFrom(candidate)) return candidate;
            }
            return Type.GetType("ChaControl, Assembly-CSharp");
#endif
        }
        readonly List<Body> bodies = new List<Body>();
        // Use a temporary index for lookups only. Keep list order for contact resolution.
        readonly Dictionary<Component, Body> completeBodies = new Dictionary<Component, Body>();
        public bool Available { get { return character != null; } }
        public int Count { get; private set; }

        public void Refresh()
        {
            if (!Available) return;
            foreach (Body body in bodies)
            {
                body.seen = false;
                if (body.Complete) completeBodies[body.owner] = body;
            }
            foreach (Component owner in UnityEngine.Object.FindObjectsOfType(character))
            {
                Body found;
                if (!completeBodies.TryGetValue(owner, out found))
                {
                    found = new Body(owner);
                    if (!found.Valid) continue; // Studio is still loading this character.
                    bodies.Add(found);
                }
                found.seen = true;
            }
            completeBodies.Clear();
            int retained = 0;
            for (int i = 0; i < bodies.Count; ++i)
                if (bodies[i].seen) bodies[retained++] = bodies[i];
            bodies.RemoveRange(retained, bodies.Count - retained);
        }

        public void Sample(RopeContact contact, Transform ring)
        {
            Count = 0;
            foreach (Body body in bodies)
            {
                if (!body.Visible) continue;
                ++Count;
                body.Sample(contact, ring);
            }
        }

        sealed class Body
        {
            public readonly Component owner;
            public bool seen;
            readonly Transform hips, spine, chest, neck, head;
            readonly Transform[] shoulder = new Transform[2], elbow = new Transform[2], hand = new Transform[2];
            readonly Transform[] foot = new Transform[2], knee = new Transform[2], thigh = new Transform[2];
#if HS2
            readonly Transform[] calf=new Transform[2], shin=new Transform[2];

            static Transform LegBone(Dictionary<string,Transform> names,string side,params string[] keys)
            {
                Transform bone;
                foreach (string key in keys)
                    if (names.TryGetValue("cf_j_"+key+side,out bone)) return bone;
                return null;
            }
#endif
            readonly SkinnedMeshRenderer[] skins;

            public bool Valid { get { return owner && hips && chest; } }
            // A body may be added before its arm bones finish loading. Retry partial rigs.
            public bool Complete
            {
                get
                {
#if HS2
                    // An actor may have both hands before Studio finishes attaching the legs.
                    if (!knee[0] || !knee[1] || !foot[0] || !foot[1]) return false;
#endif
                    return Valid && elbow[0] && elbow[1] && hand[0] && hand[1];
                }
            }
            public bool Visible
            {
                get
                {
                    if (!Valid || !hips.gameObject.activeInHierarchy || !chest.gameObject.activeInHierarchy) return false;
#if COM3D2
                    if (!PhotoRig.Visible(owner)) return false;
#endif
                    foreach (var skin in skins)
                        if (skin && skin.enabled && skin.gameObject.activeInHierarchy) return true;
                    return skins.Length == 0;
                }
            }

            public Body(Component root)
            {
                owner = root;
                skins = root.GetComponentsInChildren<SkinnedMeshRenderer>(true);
#if COM3D2
                var bones=PhotoRig.Index(root);
                hips=PhotoRig.Find(bones,"Pelvis");
                spine=PhotoRig.Find(bones,"Spine0a","Spine");
                chest=PhotoRig.Find(bones,"Spine1a","Spine1","Spine");
                neck=PhotoRig.Find(bones,"Neck");
                head=PhotoRig.Find(bones,"Head");
                for (int i=0;i<2;++i)
                {
                    string side=i==0 ? "L " : "R ";
                    shoulder[i]=PhotoRig.Find(bones,side+"UpperArm");
                    elbow[i]=PhotoRig.Find(bones,side+"Forearm");
                    hand[i]=PhotoRig.Find(bones,side+"Hand");
                    thigh[i]=PhotoRig.Find(bones,side+"Thigh");
                    knee[i]=PhotoRig.Find(bones,side+"Calf");
                    foot[i]=PhotoRig.Find(bones,side+"Foot");
                }
#else
                Transform skeleton = root.transform.Find("BodyTop/p_cf_body_bone");
                if (!skeleton) skeleton = root.transform;
                var names = new Dictionary<string, Transform>(StringComparer.OrdinalIgnoreCase);
                foreach (Transform t in skeleton.GetComponentsInChildren<Transform>(true))
                {
                    string key = t.name;
#if HS2
                    if (key.StartsWith("cf_s_LegLow",StringComparison.OrdinalIgnoreCase) ||
                        key.StartsWith("cm_s_LegLow",StringComparison.OrdinalIgnoreCase))
                        key="cf_J_"+key.Substring(5);
#endif
                    if (key.StartsWith("cm_J_", StringComparison.OrdinalIgnoreCase))
                        key = "cf_J_" + key.Substring(5);
                    if (key.StartsWith("cf_j_", StringComparison.OrdinalIgnoreCase) && !names.ContainsKey(key))
                        names.Add(key, t);
                }
                if (!names.TryGetValue("cf_j_hips", out hips)) names.TryGetValue("cf_j_waist01", out hips);
                names.TryGetValue("cf_j_spine02", out spine);
                if (!names.TryGetValue("cf_j_spine03", out chest)) chest = spine;
                names.TryGetValue("cf_j_neck", out neck);
                names.TryGetValue("cf_j_head", out head);
                for (int i = 0; i < 2; ++i)
                {
                    string suffix = i == 0 ? "_L" : "_R";
                    if (!names.TryGetValue("cf_j_arm00" + suffix, out shoulder[i])) names.TryGetValue("cf_j_armup00" + suffix, out shoulder[i]);
                    if (!names.TryGetValue("cf_j_forearm01" + suffix, out elbow[i])) names.TryGetValue("cf_j_armlow01" + suffix, out elbow[i]);
                    names.TryGetValue("cf_j_hand" + suffix, out hand[i]);
                    if (!names.TryGetValue("cf_j_thigh00" + suffix, out thigh[i])) names.TryGetValue("cf_j_legup00" + suffix, out thigh[i]);
#if HS2
                    knee[i]=LegBone(names,suffix,"LegLow01","Leg01","LegLow01_s","LegLow01_h");
                    calf[i]=LegBone(names,suffix,"LegLow02","LegLow02_s","LegLow02_h");
                    shin[i]=LegBone(names,suffix,"LegLow03","LegLow03_s");
                    foot[i]=LegBone(names,suffix,"Foot","Foot01","Ankle");
#else
                    if (!names.TryGetValue("cf_j_leg01" + suffix, out knee[i])) names.TryGetValue("cf_j_leglow01" + suffix, out knee[i]);
                    names.TryGetValue("cf_j_foot" + suffix, out foot[i]);
#endif
                }
#endif
            }

            static void Limb(RopeContact contact, Transform ring, Transform a, Transform b,
                Vector3 inside, float radius, bool arm)
            {
                if (!a || !b) return;
                Vector3 start = ring.InverseTransformPoint(a.position);
                Vector3 end = ring.InverseTransformPoint(b.position);
                int n = Mathf.Clamp(Mathf.CeilToInt((end - start).magnitude / (radius * .6f)), 1, 24);
                for (int j = 0; j <= n; ++j)
                    contact.Sample(Vector3.Lerp(start, end, (float)j / n), radius, inside, arm);
            }

            public void Sample(RopeContact contact, Transform ring)
            {
                Vector3 pelvis = ring.InverseTransformPoint(hips.position);
                if (Mathf.Abs(pelvis.x) > 5 || Mathf.Abs(pelvis.z) > 5) return;
                // With no feet the pelvis is the only inside/outside reference.
                Vector3 inside = pelvis;
                // Character dimensions are world distances. The KK map scales independently.
#if HS2 || COM3D2
                const float unit=1f;
#else
                float unit = 1f / Mathf.Max(.001f, Mathf.Abs(ring.lossyScale.x));
#endif
                if (foot[0] && foot[1])
                {
                    Vector3 feet = ring.InverseTransformPoint((foot[0].position + foot[1].position) * .5f);
                    // Studio moves the entire pose through the rope, including
                    // the feet. Allow a shallow crossing before rejecting it.
                    inside.x = Mathf.Sign(feet.x) * Mathf.Max(0, Mathf.Abs(feet.x) - .22f * unit);
                    inside.z = Mathf.Sign(feet.z) * Mathf.Max(0, Mathf.Abs(feet.z) - .22f * unit);
                }
                float scale = Mathf.Clamp(Vector3.Distance(pelvis, ring.InverseTransformPoint(chest.position)) / .42f, .65f * unit, 1.4f * unit);
                if (foot[0] && foot[1])
                {
                    float leg = Vector3.Distance(pelvis, ring.InverseTransformPoint((foot[0].position + foot[1].position) * .5f));
                    scale = Mathf.Max(scale, Mathf.Clamp(leg / .88f, .8f * unit, 1.4f * unit));
                }
                Transform mid = spine ? spine : chest;
                Limb(contact, ring, hips, mid, inside, .155f * scale, false);
                float torso = .175f * scale;
#if HS2
                // Shoulder capsules cover the lateral extent separately. Estimate
                // front-to-back depth from upper arm joints, not height alone.
                if (shoulder[0] && shoulder[1])
                {
                    float width=Vector3.Distance(ring.InverseTransformPoint(shoulder[0].position),
                                                 ring.InverseTransformPoint(shoulder[1].position));
                    if (width>.2f*scale)
                        torso=Mathf.Clamp(width*.34f,.12f*scale,torso);
                }
#endif
                Limb(contact, ring, mid, chest, inside, torso, false);
                Limb(contact, ring, chest, neck, inside, .13f * scale, false);
                if (head) contact.Sample(ring.InverseTransformPoint(head.position), .11f * scale, inside, false);
                for (int i = 0; i < 2; ++i)
                {
                    Limb(contact, ring, chest, shoulder[i], inside, .105f * scale, false);
                    Limb(contact, ring, shoulder[i], elbow[i], inside, .075f * scale, true);
                    Limb(contact, ring, elbow[i], hand[i], inside, .065f * scale, true);
                    if (hand[i]) contact.Sample(ring.InverseTransformPoint(hand[i].position), .085f * scale, inside, true);
                    // Connect the pelvis to each hip. Keep a continuous proxy even
                    // while a leg joint is missing on a custom or loading rig.
                    Transform upper = thigh[i] ? thigh[i] : hips;
#if HS2
                    Transform lower=knee[i] ? knee[i] : calf[i] ? calf[i] : shin[i] ? shin[i] : foot[i];
#else
                    Transform lower = knee[i] ? knee[i] : foot[i];
#endif
                    Limb(contact, ring, hips, upper, inside, .16f * scale, false);
                    Limb(contact, ring, upper, lower, inside, .112f * scale, false);
#if HS2
                    // Follow the posed calf instead of cutting straight from knee to ankle.
                    if (calf[i] && calf[i]!=lower)
                    {
                        Limb(contact,ring,lower,calf[i],inside,.085f*scale,false);
                        lower=calf[i];
                    }
                    if (shin[i] && shin[i]!=lower)
                    {
                        Limb(contact,ring,lower,shin[i],inside,.085f*scale,false);
                        lower=shin[i];
                    }
                    if (lower!=foot[i]) Limb(contact,ring,lower,foot[i],inside,.085f*scale,false);
#else
                    Limb(contact, ring, knee[i], foot[i], inside, .085f * scale, false);
#endif
                }
            }
        }
    }
}
