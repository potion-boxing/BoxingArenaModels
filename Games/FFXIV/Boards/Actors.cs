using System.Numerics;
using Dalamud.Game.ClientState.Objects.Types;
using FFXIVClientStructs.FFXIV.Client.Graphics.Scene;
using GameObject = FFXIVClientStructs.FFXIV.Client.Game.Object.GameObject;
using static FFXIVClientStructs.Havok.Animation.Rig.hkaPose;

namespace SkylineLive;

internal sealed unsafe class Actors(Dalamud.Plugin.IDalamudPluginInterface api) : IActorSource
{
    static readonly (string Name, string? Next, float Radius)[] Joints =
    [
        ("j_kosi","j_sebo_a",.145f), ("j_sebo_a","j_sebo_b",.14f),
        ("j_sebo_b","j_sebo_c",.155f), ("j_sebo_c","j_kubi",.155f),
        ("j_kubi","j_kao",.08f), ("j_kao",null,.115f),
        ("j_ude_a_l","j_ude_b_l",.068f), ("j_ude_a_r","j_ude_b_r",.068f),
        ("j_ude_b_l","j_te_l",.057f), ("j_ude_b_r","j_te_r",.057f),
        ("j_te_l",null,.065f), ("j_te_r",null,.065f),
        ("j_asi_a_l","j_asi_b_l",.095f), ("j_asi_a_r","j_asi_b_r",.095f),
        ("j_asi_b_l","j_asi_c_l",.067f), ("j_asi_b_r","j_asi_c_r",.067f),
        ("j_asi_c_l","j_asi_d_l",.055f), ("j_asi_c_r","j_asi_d_r",.055f)
    ];
    static readonly HashSet<string> Names = Joints.SelectMany(j => new[] { j.Name, j.Next ?? "" }).ToHashSet();

    // Store only managed names and indices. Never dereference saved pose addresses.
    readonly Dictionary<nint, (nint Name, string? Key)[]> layouts = new();
    readonly Dictionary<string, Vector3> data = new(24);
    readonly Dalamud.Plugin.Ipc.ICallGateSubscriber<IGameObject[]> subscriber = api.GetIpcSubscriber<IGameObject[]>("Brio.GetAllActors.V3");

    public void Reset() { layouts.Clear(); data.Clear(); }
    public int Collect(Stage stage, List<Body> samples)
    {
        int actors = 0;
        var list = subscriber.InvokeFunc();
        var inverse = Quaternion.Inverse(stage.Rotation);
        if (list != null)
            foreach (var actor in list)
                if (actor != null && Collect(actor, stage.Origin, inverse, stage.Scale, samples)) actors++;
        return actors;
    }

    bool Collect(IGameObject actor, Vector3 origin, Quaternion inverse, Vector3 scale,
                                 List<Body> points)
    {
        if (!actor.IsValid() || actor.Address == 0) return false;
        var draw = ((GameObject*)actor.Address)->DrawObject;
        if (draw == null || draw->GetObjectType() != ObjectType.CharacterBase) return false;
        var human = (CharacterBase*)draw;
        if (human->GetModelType() != CharacterBase.ModelType.Human || human->GetTransparency() >= 1) return false;
        var sk = human->Skeleton;
        if (sk == null || sk->PartialSkeletonCount == 0 || sk->PartialSkeletons == null) return false;
        var pose = sk->PartialSkeletons[0].GetHavokPose(0);
        for (int slot = 1; slot < 4 && pose == null; slot++) pose = sk->PartialSkeletons[0].GetHavokPose(slot);
        if (pose == null || pose->Skeleton == null) return false;
        var bones = pose->Skeleton->Bones;
        if (bones.Length is < 1 or > 2048 || pose->ModelPose.Length != bones.Length) return false;
        Vector3 position = draw->Position, size = draw->Scale;
        Quaternion orientation = draw->Rotation;
        data.Clear();
        var id = (nint)pose->Skeleton;
        if (!layouts.TryGetValue(id, out var table) || table.Length != bones.Length)
        {
            if (layouts.Count >= 64) layouts.Clear();
            table = new (nint, string?)[bones.Length];
            layouts[id] = table;
        }
        for (int i = 0; i < bones.Length; i++)
        {
            var handle = (nint)bones[i].Name.StringAndFlag;
            if (table[i].Name != handle)
            {
                var raw = bones[i].Name.String;
                table[i] = (handle, raw != null && Names.Contains(raw) ? raw : null);
            }
            if (table[i].Key is not string name) continue;
            var p = pose->AccessBoneModelSpace(i, PropagateOrNot.DontPropagate);
            if (p == null) continue;
            var t = p->Translation;
            var world = position + Vector3.Transform(new Vector3(t.X, t.Y, t.Z) * size, orientation);
            var local = Vector3.Transform(world - origin, inverse) / scale;
            if (float.IsFinite(local.LengthSquared())) data[name] = local;
        }
        float ratio = size.Y / scale.Y;
        if (data.Count == 0 || !(ratio > 0 && ratio < 100)) return false;
        foreach (var joint in Joints)
        {
            if (!data.TryGetValue(joint.Name, out var a)) continue;
            float r = ratio * joint.Radius;
            points.Add(new(a, r));
            if (joint.Next == null || !data.TryGetValue(joint.Next, out var b)) continue;
            int count = Math.Clamp((int)MathF.Ceiling(Vector3.Distance(a, b) / r), 1, 12);
            for (int i = 1; i <= count; i++) points.Add(new(Vector3.Lerp(a, b, (float)i / count), r));
        }
        return true;
    }
}
