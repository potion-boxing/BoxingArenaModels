using System;
using UnityEngine;

namespace Potion.Boxing
{
    // Ring space is in metres. A and B run from left to right when looking
    // in towards the centre from outside the selected side.
    public sealed class RopeRig
    {
        public static readonly string[] Rings = { "Main", "West", "East" };
        public static readonly string[] Sides = { "East", "North", "West", "South" };
        public static readonly string[] Handles = { "A", "Center", "B" };
        public static readonly Vector3[] Normal = { Vector3.right, Vector3.forward, Vector3.left, Vector3.back };
        public const float Step = 1.47f;
        public const int Spans = 24;
        public const float Pitch = 4 * Step / Spans;
        internal const float MaxContact = .48f;
        internal const float LegacyPullLimit = .85f;
        const int Count = Spans + 1;
        readonly Transform[] nodes = new Transform[16 * Count];
        // Keep contact separate so releasing never changes FK or manual pulls.
        public bool Held { get; private set; }
        internal int ContactRevision { get; private set; }
        public bool HasContact
        {
            get
            {
                foreach (var v in automatic) if (v.sqrMagnitude > 0) return true;
                return false;
            }
        }

        public void Hold()
        {
            if (HasContact) Held = true;
        }

        public void Release()
        {
            if (!Held) return;
            ReplaceContact(null);
            for (int line = 0; line < 16; ++line) ApplyLine(line);
        }

        void ReplaceContact(Vector3[] bend)
        {
            ++ContactRevision;
            Held = bend != null && bend.Length != 0;
            if (Held) Array.Copy(bend, automatic, automatic.Length);
            else Array.Clear(automatic, 0, automatic.Length);
        }

        readonly Vector3[] baseline = new Vector3[16 * Count];
        readonly Vector3[] automatic = new Vector3[16 * Count];
        readonly Vector3[] pulls = new Vector3[16 * Count];

        public static float Index(float x)
        {
            return Mathf.Clamp(x / Pitch + Spans / 2, 0, Spans);
        }

        public static Vector3 NodeRest(int side, int tier, int j)
        {
            return Rest(side, tier, 1) + (j - Spans / 2) * Pitch * Vector3.Cross(Normal[side], Vector3.up);
        }

        public const float MaxYaw = 8, MaxPitch = 2.5f;
        public const float MaxOut = .65f, MaxUp = .12f;
        // One span between posts is the safety radius for free editing.
        internal const float FreeLimit = Step * 4;
        public bool Free { get; private set; }
        public float OutRange { get { return Free ? FreeLimit : MaxOut; } }
        public float UpRange { get { return Free ? FreeLimit : MaxUp; } }
        public float YawRange { get { return Free ? 85f : MaxYaw; } }
        public float PitchRange { get { return Free ? 85f : MaxPitch; } }
        public readonly Transform Root;
        readonly Transform[] bones = new Transform[48];
        readonly Transform[] pivots = new Transform[48];
        readonly Vector4[] pose = new Vector4[48];

        public static string Section(int side, int level)
        {
            return Sides[side] + "_" + (level + 1);
        }

        public static string PivotPath(int i)
        {
            return i == 0 ? "FK_A" : i == 1 ? "FK_A/FK_Center" : "FK_A/FK_Center/FK_B";
        }

        public static Vector3 Rest(int side, int level, int handle)
        {
            Vector3 n = Normal[side];
            return 3.075f * n + (1.4f + .3f * level) * Vector3.up +
                   (handle - 1) * Step * Vector3.Cross(n, Vector3.up);
        }

#if COM3D2
        readonly Transform[] targets=new Transform[48];
        readonly Vector3[] synced=new Vector3[48];

        // Solve across and above the strand. Along-strand motion is constrained by its anchors.
        public void SyncTargets()
        {
            for (int line=0;line<16;++line)
            {
                bool changed=false;
                for (int i=line*3;i<line*3+3;++i)
                {
                    var target=targets[i];
                    if (!target) continue;
                    var n=Normal[line/4];
                    var tangent=Vector3.Cross(n,Vector3.up);
                    if (target.localPosition!=synced[i])
                    {
                        var local=pivots[i].InverseTransformPoint(target.position);
                        bones[i].localPosition=Step*tangent+Mathf.Clamp(Vector3.Dot(local,n),-OutRange,OutRange)*n+
                            Mathf.Clamp(local.y,-UpRange,UpRange)*Vector3.up;
                        changed=true;
                    }
                    var dir=pivots[i].localRotation*tangent;
                    var point=bones[i].localPosition;
                    if (target.localPosition!=Root.InverseTransformPoint(bones[i].position) ||
                        Mathf.Abs(pose[i].z-Mathf.Atan2(Vector3.Dot(dir,n),Vector3.Dot(dir,tangent))*Mathf.Rad2Deg)>.001f ||
                        Mathf.Abs(pose[i].w-Mathf.Asin(Mathf.Clamp(dir.y,-1,1))*Mathf.Rad2Deg)>.001f)
                        changed=true;
                    if (changed)
                        pose[i]=new Vector4(Vector3.Dot(point,n),point.y,
                            Mathf.Atan2(Vector3.Dot(dir,n),Vector3.Dot(dir,tangent))*Mathf.Rad2Deg,
                            Mathf.Asin(Mathf.Clamp(dir.y,-1,1))*Mathf.Rad2Deg);
                }
                if (changed) ApplyLine(line);
            }
        }
#endif

        public RopeRig(Transform root)
        {
            Root = root;
            for (int i = 0; i < bones.Length; ++i)
            {
#if COM3D2
                targets[i]=root.Find(Section(i/12,i/3%4)+"/IK_"+Handles[i%3]);
                if (targets[i]) synced[i]=targets[i].localPosition;
#endif
                pivots[i] = root.Find(Section(i / 12, i / 3 % 4) + "/" + PivotPath(i % 3));
                if (pivots[i]) bones[i] = pivots[i].Find(Handles[i % 3]);
                if (!bones[i]) throw new InvalidOperationException("Missing rope control " + i);
                // A panel can reattach to a posed map after it was disabled.
                Vector3 n = Normal[i / 12], tangent = Vector3.Cross(n, Vector3.up);
                Vector3 dir = pivots[i].localRotation * tangent;
                Vector3 delta = bones[i].localPosition - Step * tangent;
                float yaw = Mathf.Atan2(Vector3.Dot(dir, n), Vector3.Dot(dir, tangent)) * Mathf.Rad2Deg;
                float pitch = Mathf.Asin(Mathf.Clamp(dir.y, -1, 1)) * Mathf.Rad2Deg;
                if (Mathf.Abs(Vector3.Dot(delta, n)) > MaxOut + .0001f || Mathf.Abs(delta.y) > MaxUp + .0001f ||
                    Mathf.Abs(yaw) > MaxYaw + .001f || Mathf.Abs(pitch) > MaxPitch + .001f) Free = true;
                pose[i] = new Vector4(Vector3.Dot(delta, n), delta.y,
                    Mathf.Clamp(yaw, -YawRange, YawRange), Mathf.Clamp(pitch, -PitchRange, PitchRange));
            }
            for (int line = 0; line < 16; ++line)
            {
                Transform section = root.Find(Section(line / 4, line % 4));
                for (int j = 0; j <= Spans; ++j)
                {
                    int id = line * Count + j;
                    nodes[id] = section.Find("Bend_" + j);
                    if (!nodes[id]) throw new InvalidOperationException("Install Skyline maps 1.2.0 for dragging.");
                    baseline[id] = nodes[id].localPosition;
                    if (j > 0 && j < Spans)
                        pulls[id] = nodes[id].localPosition - FkPoint(line, j);
                    if (pulls[id].magnitude > LegacyPullLimit + .0001f || Mathf.Abs(pulls[id].y) > MaxUp + .0001f)
                        Free = true;
                }
            }
        }

        // Sample the original three FK controls at each new skin joint.
        // Positions are in section space, independent of Studio map transforms.
        Vector3 FkPoint(int line, int j)
        {
            int s = line / 4, tier = line % 4;
            Vector3 rest = NodeRest(s, tier, j);
            if (j == 0 || j == Spans) return rest;
            int a = (j - 1) / (Spans / 4), b = a + 1;
            float blend = Mathf.SmoothStep(0, 1, (float)j / (Spans / 4) - a);
            return Vector3.Lerp(Link(line, rest, a), Link(line, rest, b), blend);
        }

        Vector3 Link(int line, Vector3 rest, int link)
        {
            if (link == 0 || link == 4) return rest;
            Transform bone = bones[line * 3 + link - 1];
            Vector3 local = rest - Rest(line / 4, line % 4, link - 1);
            return Root.InverseTransformPoint(bone.TransformPoint(local));
        }

        void ApplyLine(int line)
        {
#if COM3D2
            for (int i=line*3;i<line*3+3;++i)
                if (targets[i]) synced[i]=targets[i].localPosition=Root.InverseTransformPoint(bones[i].position);
#endif
            for (int j = 1; j < Spans; ++j)
            {
                int id = line * Count + j;
                baseline[id] = FkPoint(line, j) + pulls[id];
                nodes[id].localPosition = baseline[id] + automatic[id];
            }
        }

        internal Vector3 BasePoint(int line, int j) { return baseline[line * Count + j]; }

        internal void Contact(int line, int j, Vector2 offset)
        {
            int id = line * Count + j;
            automatic[id] = Normal[line / 4] * offset.x + Vector3.up * offset.y;
            nodes[id].localPosition = baseline[id] + automatic[id];
        }

        public Vector3 Node(int line, int j) { return nodes[line * Count + j].position; }

        public Vector3[] Snapshot(int line)
        {
            var result = new Vector3[Count];
            Array.Copy(pulls, line * Count, result, 0, Count);
            return result;
        }

        public void Restore(int line, Vector3[] prior)
        {
            Array.Copy(prior, 0, pulls, line * Count, Count);
            ApplyLine(line);
        }

        public void ResetPull(int line) { Restore(line, new Vector3[Count]); }

        public Vector3 Point(int side, int level, int handle)
        {
            return Node(side * 4 + level, (handle + 1) * (Spans / 4));
        }

        public Vector4 Get(int side, int level, int handle)
        {
            return pose[side * 12 + level * 3 + handle];
        }

        public void Set(int side, int level, int handle, Vector4 offset)
        {
            int id = side * 12 + level * 3 + handle;
            offset.x = Mathf.Clamp(offset.x, -OutRange, OutRange);
            offset.y = Mathf.Clamp(offset.y, -UpRange, UpRange);
            offset.z = Mathf.Clamp(offset.z, -YawRange, YawRange);
            offset.w = Mathf.Clamp(offset.w, -PitchRange, PitchRange);
            pose[id] = offset;
            // Rotate the actual parent joint. Each downstream link inherits
            // its orientation. Fine adjustments affect only the selected tip.
            var n = Normal[side];
            pivots[id].localRotation = Quaternion.AngleAxis(offset.z, Vector3.up) *
                                       Quaternion.AngleAxis(-offset.w, n);
            bones[id].localPosition = Step * Vector3.Cross(n, Vector3.up) +
                                      offset.x * n + offset.y * Vector3.up;
            ApplyLine(id / 3);
        }

        public void Reset(int side)
        {
            if (side == -1) ReplaceContact(null);
            Array.Clear(pulls, side < 0 ? 0 : side * 4 * Count, side < 0 ? pulls.Length : 4 * Count);
            for (int i = 0; i < bones.Length; ++i)
                if (side == -1 || side == i / 12) Set(i / 12, i / 3 % 4, i % 3, Vector4.zero);
        }

        [Serializable]
        class SavedPose { public Vector4[] offsets; public Vector3[] pulls; public Vector3[] contact; }

        SavedPose Capture(bool includeLive)
        {
            return new SavedPose {
                offsets = (Vector4[])pose.Clone(), pulls = (Vector3[])pulls.Clone(),
                contact = Held || (includeLive && HasContact) ? (Vector3[])automatic.Clone() : null
            };
        }

        SavedPose parked;

        public void SetFree(bool enabled)
        {
            if (Free == enabled) return;
            var incoming = parked;
            parked = Capture(false);
            Free = enabled;
            if (incoming != null) ApplyPose(incoming.pulls, incoming.offsets, incoming.contact);
            else if (!Free) Reset(-1);
            else Release();
            // First entry into Free mode starts from the current manual pose.
        }

        string Key { get { return (Free ? "potion.boxing.ropes.free.v1." : "potion.boxing.ropes.v1.") + Root.name; } }
        public bool HasPose { get { return PlayerPrefs.HasKey(Key); } }

        public void Save()
        {
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(Capture(true)));
            PlayerPrefs.Save();
        }

        public void Load()
        {
#if HS1
            ReadPose(PlayerPrefs.GetString(Key));
        }

        internal string ScenePose(bool free)
        {
            var value = free == Free ? Capture(false) : parked;
            return value == null ? "" : JsonUtility.ToJson(value);
        }

        internal void ReadPose(string json)
        {
            var saved = JsonUtility.FromJson<SavedPose>(json);
#else
            var saved = JsonUtility.FromJson<SavedPose>(PlayerPrefs.GetString(Key));
#endif
            if (saved == null || saved.offsets == null || saved.offsets.Length != pose.Length)
                throw new FormatException("Invalid pose length");
            foreach (Vector4 v in saved.offsets)
                if (!(Mathf.Abs(v.x) <= OutRange && Mathf.Abs(v.y) <= UpRange &&
                      Mathf.Abs(v.z) <= YawRange && Mathf.Abs(v.w) <= PitchRange))
                    throw new FormatException("Invalid control value");
            // A 1.1 preset only contains the FK offsets.
            var restored = saved.pulls;
            if (restored == null || restored.Length == 0) restored = new Vector3[pulls.Length];
            if (restored.Length != pulls.Length) throw new FormatException("Invalid pull count");
            for (int i = 0; i < restored.Length; ++i)
            {
                float limit = i % Count == 0 || i % Count == Spans ? 0 : (Free ? FreeLimit : LegacyPullLimit) + .0001f;
                if (!(restored[i].magnitude <= limit)) throw new FormatException("Invalid pull");
            }
            var bend = saved.contact;
            if (bend != null && bend.Length != 0)
            {
                if (bend.Length != automatic.Length) throw new FormatException("Invalid contact count");
                for (int i = 0; i < bend.Length; ++i)
                {
                    var v = bend[i];
                    var normal = Normal[i / (4 * Count)];
                    float outward = Vector3.Dot(v, normal);
                    if (!(outward >= 0 && outward <= MaxContact + .0001f &&
                          v.y <= 0 && v.y >= -MaxUp - .0001f &&
                          v.x == normal.x * outward && v.z == normal.z * outward) ||
                        ((i % Count == 0 || i % Count == Spans) && v.sqrMagnitude != 0))
                        throw new FormatException("Invalid contact");
                }
            }
            ApplyPose(restored, saved.offsets, bend);
        }

        void ApplyPose(Vector3[] restored, Vector4[] offsets, Vector3[] bend)
        {
            ReplaceContact(bend);
            Array.Copy(restored, pulls, pulls.Length);
            for (int i = 0; i < pose.Length; ++i)
                Set(i / 12, i / 3 % 4, i % 3, offsets[i]);
        }
    }
}
