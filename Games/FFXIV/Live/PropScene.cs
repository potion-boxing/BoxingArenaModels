using System.Numerics;
using FFXIVClientStructs.FFXIV.Client.Graphics.Scene;
using SceneObject = FFXIVClientStructs.FFXIV.Client.Graphics.Scene.Object;

namespace SkylineLive;

internal sealed unsafe class PropScene : ILiveScene
{
    readonly HashSet<nint> children = [];
    readonly nint[] pieces = new nint[Ring.Count];
    readonly ushort[] ids = new ushort[Ring.Count];
    readonly RodCache cache = new();
    static readonly int[] Samples = [0, 3, 9];
    nint stage, activeWorld;
    int created, nextMaterial;
    public int Count => created;

    static bool IsProp(SceneObject* o, ushort id)
    {
        if (o->GetObjectType() != ObjectType.CharacterBase) return false;
        var w = (Weapon*)o;
        return w->GetModelType() == CharacterBase.ModelType.Weapon && w->ModelSetId == 9001 && w->SecondaryId == id;
    }

    static ReadOnlySpan<byte> Material(Weapon* w)
    {
        if (w->SlotCount < 1 || w->Models == null || w->Models[0] == null) return default;
        var model = w->Models[0];
        if (model->MaterialCount < 1 || model->ModelResourceHandle == null || model->ModelResourceHandle->ModelData == null) return default;
        return model->ModelResourceHandle->GetMaterialFileNameBySlot(0).AsSpan();
    }

    Weapon* Find(World* world, string mode)
    {
        children.Clear();
        ushort body = (ushort)(mode == "main" ? 269 : 268);
        Weapon* result = null;
        foreach (var child in world->ChildObjects)
        {
            children.Add((nint)child);
            if ((stage != 0 && stage != (nint)child) || !IsProp(child, body)) continue;
            var candidate = (Weapon*)child;
            if (candidate->GetTransparency() > 0) continue;
            if (!Matches(candidate, mode switch { "main" => "mt_w9001b0269_live_main.mtrl"u8, "east" => "mt_w9001b0268_live_east.mtrl"u8, _ => "mt_w9001b0268_live_west.mtrl"u8 }))
                continue;
            if (result != null) throw new InvalidOperationException("Use one Live stage at a time.");
            result = candidate;
        }
        return result;
    }

    static void Place(Weapon* piece, Rod rod, Vector3 origin, Quaternion rotation, Vector3 scale)
    {
        var t = rod.Transform(origin, rotation, scale);
        piece->Position = t.Position;
        piece->Rotation = t.Rotation;
        piece->Scale = t.Scale;
        piece->IsTransformChanged = true;
        piece->NotifyTransformChanged();
        piece->UpdateTransforms(false);
    }

    static bool Matches(Weapon* w, ReadOnlySpan<byte> suffix) => MaterialName.Matches(Material(w), suffix);

    public bool TryGetStage(string mode, out Stage frame)
    {
        frame = default;
        var world = World.Instance();
        if (world == null || (activeWorld != 0 && activeWorld != (nint)world)) return false;
        var w = Find(world, mode);
        if (w == null) return false;
        activeWorld = (nint)world;
        stage = (nint)w;
        Vector3 size = w->Scale, origin = w->Position;
        Quaternion rotation = w->Rotation;
        if (!(size.Y is >= .05f and <= 20 && Math.Abs(size.X - size.Y) < .001f && Math.Abs(size.Z - size.Y) < .001f &&
             float.IsFinite(origin.LengthSquared()) && Math.Abs(rotation.LengthSquared() - 1) < .01f))
            throw new InvalidOperationException("Use uniform scale 0.05 to 20.");
        if (mode == "east") origin += Vector3.Transform(new Vector3(11.3f * size.X, 0, 0), rotation);

        frame = new Stage(origin, rotation, size);
        return true;
    }

    public void Apply(Stage frame, ReadOnlySpan<Rod> rods, long deadline)
    {
        var world = (World*)activeWorld;
        var (origin, rotation, size) = frame;
        int check = nextMaterial++ % Ring.Count;
        nextMaterial %= Ring.Count;
        for (int i = 0; i < created; i++)
        {
            var p = (Weapon*)pieces[i];
            if (!children.Contains(pieces[i]) || !IsProp((SceneObject*)p, rods[i].Id))
                throw new InvalidOperationException("Segment lost.");
            if (created == Ring.Count && i == check)
            {
                var material = Material(p);
                if (!material.IsEmpty && !MaterialName.Matches(material, "_skyrod.mtrl"u8))
                    throw new InvalidOperationException("Segment material changed. Check Penumbra.");
            }
            if (cache.Changed(i, frame, rods[i]))
            {
                Place(p, rods[i], origin, rotation, size);
                cache.Record(i, frame, rods[i]);
            }
        }
        // Load one copy of each colour before allocating the rest of the set.
        if (created >= 12 && created < Ring.Count)
        {
            foreach (int i in Samples)
            {
                var name = Material((Weapon*)pieces[i]);
                if (name.IsEmpty && Environment.TickCount64 < deadline) return;
                if (!MaterialName.Matches(name, "_skyrod.mtrl"u8))
                    throw new InvalidOperationException("Live segment material not loaded.");
            }
        }
        int until = Math.Min(created + 3, Ring.Count);
        while (created < until)
        {
            var rod = rods[created];
            var info = new WeaponCreateInfo();
            info.WeaponModelId.Id = 9001;
            info.WeaponModelId.Type = rod.Id;
            info.WeaponModelId.Variant = 1;
            var piece = Weapon.Create(&info);
            if (piece == null) throw new InvalidOperationException("Could not create segment.");
            ids[created] = rod.Id;
            pieces[created++] = (nint)piece;
            Place(piece, rod, origin, rotation, size);
            world->AddChild((SceneObject*)piece);
            piece->OnAddedToWorld();
            cache.Record(created - 1, frame, rod);
        }
    }

    public void Clear()
    {
        stage = 0;
        cache.Clear();
        var oldWorld = activeWorld;
        activeWorld = 0;
        if (created == 0) return;
        var world = World.Instance();
        if (world == null || (nint)world != oldWorld) { created = 0; return; }
        children.Clear();
        foreach (var child in world->ChildObjects) children.Add((nint)child);
        while (created > 0)
        {
            int i = --created;
            var p = (Weapon*)pieces[i];
            pieces[i] = 0;
            if (!children.Remove((nint)p) || !IsProp((SceneObject*)p, ids[i])) continue;
            p->CleanupRender();
            p->Dtor(1);
        }
    }
}
