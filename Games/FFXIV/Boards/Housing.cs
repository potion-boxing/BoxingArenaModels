using System.Numerics;
using FFXIVClientStructs.FFXIV.Client.Graphics.Scene;
using SkylineLive;

namespace SkylineBoards;

// Only use native objects observed in the current framework update.
internal sealed unsafe class Housing(IActorSource actors)
{
    readonly Room[] rooms = [new("0756"), new("0758"), new("0759")];
    readonly HashSet<nint> children = new();
    nint worldId;
    long nextScan, nextStatus;
    public string BoardStatus => rooms[0].Detection;
    public Arena? ArenaPose => rooms[0].Frame;
    public readonly ScreenTexture Screen = new();
    public string Status { get; private set; } = "Waiting for GPose";
    public bool Active => worldId != 0;

    internal static void Place(BgObject* obj, Vector3 scale)
    {
        obj->Scale = scale;
        obj->IsTransformChanged = true;
        obj->UpdateTransforms(false);
        obj->UpdateCulling();
    }

    void Scan(World* world)
    {
        children.Clear();
        foreach (var room in rooms) room.Begin();
        Visit((FFXIVClientStructs.FFXIV.Client.Graphics.Scene.Object*)world, 0);
    }

    void Visit(FFXIVClientStructs.FFXIV.Client.Graphics.Scene.Object* parent, int depth)
    {
        foreach (var child in parent->ChildObjects)
        {
            if (depth < 8 && child->ChildObject != null) Visit(child, depth + 1);
            if (child->GetObjectType() != ObjectType.BgObject) continue;
            children.Add((nint)child);
            var bg = (BgObject*)child;
            var model = bg->ModelResourceHandle;
            if (model == null || model->LoadState != 7 || model->ModelData == null) continue;
            var path = model->FileName.AsSpan();
            foreach (var room in rooms)
                if (Arena.FileMatches(path, room.Suffix))
                {
                    var material = model->GetMaterialFileNameBySlot(0).AsSpan();
                    if (!Arena.Matches(material) && !Arena.FileMatches(material, "skyline_auto.mtrl"u8))
                        material = model->GetMaterialPathBySlot(0).AsSpan();
                    room.Observe(bg, material);
                }
        }
    }

    public void Update(float factor, float dt, long now)
    {
        var world = World.Instance();
        if (world == null || worldId != (nint)world)
        {
            Forget();
            if (world == null) return;
            worldId = (nint)world;
        }
        if (now < nextScan) return;
        Scan(world);
        int found = 0;
        bool moving = false;
        foreach (var room in rooms)
        {
            room.Tick(children, actors, factor, dt, now);
            if (room.Frame.HasValue) found++;
            moving |= room.HasRopes;
        }
        nextScan = moving ? now : now + 100;
        Screen.Observe(rooms[0].ScreenTarget());
        if (!moving) actors.Reset();
        if (now >= nextStatus)
        {
            Status = found == 0 ? "Waiting for Skyline housing" :
                string.Join(" | ", rooms.Where(r => r.Frame.HasValue).Select(r => r.Description));
            nextStatus = now + 500;
        }
    }

    public void Stop()
    {
        if (worldId == 0) return;
        var world = World.Instance();
        if (world != null && (nint)world == worldId)
        {
            Scan(world);
            foreach (var room in rooms) room.Release(children);
        }
        Forget();
    }

    void Forget()
    {
        Screen.Observe(null);
        worldId = 0;
        nextScan = nextStatus = 0;
        actors.Reset();
        children.Clear();
        foreach (var room in rooms) room.Forget();
        Status = "Waiting for GPose";
    }

    sealed class Room(string slot)
    {
        public readonly byte[] Suffix = System.Text.Encoding.ASCII.GetBytes($"fun_b0_m{slot}.mdl");
        readonly ScaleState scale = new();
        nint current, candidate, model, nextModel;
        bool duplicate, auto, seen, matched, recognized;
        public string Detection => duplicate ? "Multiple Arenas. Keep one visible." :
            !matched ? "0756 model not found" : !recognized ? "0756 material not recognized" :
            candidate == 0 ? "0756 hidden" : "Invalid Arena transform";
        Segments? pieces;
        public bool HasRopes => pieces != null;
        public Arena? Frame { get; private set; }
        public TerraFX.Interop.DirectX.ID3D11Texture2D* ScreenTarget()
        {
            if (!Frame.HasValue || !seen || current == 0) return null;
            var resource = ((BgObject*)current)->ModelResourceHandle;
            if ((nint)resource != model || resource == null || resource->LoadState != 7 ||
                resource->MaterialResourceHandles == null || resource->ModelData == null ||
                !Arena.ScreenLayout(new ReadOnlySpan<byte>(resource->ModelData, 384))) return null;
            var material = resource->MaterialResourceHandles[5];
            if (material == null || material->LoadState != 7 || material->Textures == null ||
                material->Strings == null || material->TextureCount != 3 ||
                !material->TexturePath(0).AsSpan().SequenceEqual("bgcommon/hou/indoor/general/0756/texture/screens.tex"u8))
                return null;
            var handle = material->Textures[0].TextureResourceHandle;
            if (handle == null || handle->LoadState != 7 || handle->Texture == null) return null;
            var texture = handle->Texture;
            if (texture->ActualWidth != ScreenTexture.Width || texture->ActualHeight != ScreenTexture.Height ||
                (uint)texture->TextureFormat != 0x1450) return null;
            return (TerraFX.Interop.DirectX.ID3D11Texture2D*)texture->D3D11Texture2D;
        }
        public string Description => slot + " " + (pieces?.Status ?? "static");

        public void Begin()
        {
            candidate = nextModel = 0;
            matched = recognized = duplicate = auto = seen = false;
        }

        public void Observe(BgObject* bg, ReadOnlySpan<byte> material)
        {
            matched = true;
            bool live = slot != "0759" && Arena.FileMatches(material, "skyline_auto.mtrl"u8);
            if (!live && !Arena.Matches(material)) return;
            recognized = true;
            if (current == (nint)bg && model == (nint)bg->ModelResourceHandle) seen = true;
            if (!bg->IsVisible || candidate == (nint)bg) return;
            if (candidate != 0) duplicate = true;
            candidate = (nint)bg;
            nextModel = (nint)bg->ModelResourceHandle;
            auto = live;
        }

        public void Tick(HashSet<nint> children, IActorSource source, float factor, float dt, long now)
        {
            if (duplicate || current != candidate || model != nextModel) Release(children);
            if (duplicate || candidate == 0) return;
            current = candidate;
            model = nextModel;
            seen = true;
            var bg = (BgObject*)current;
            var pose = new Arena(bg->Position, bg->Rotation, bg->Scale);
            if (!pose.Valid) { Release(children); return; }
            var size = scale.Resolve(pose.Scale, factor);
            if (size != pose.Scale) Place(bg, size);
            Frame = pose with { Scale = size };
            if (!auto) return;
            pieces ??= new Segments(slot);
            pieces.Tick(children, new Stage(pose.Origin, pose.Rotation, size), source, dt, now);
        }

        public void Release(HashSet<nint> children)
        {
            pieces?.Clear(children);
            if (seen)
            {
                var bg = (BgObject*)current;
                Vector3 before = bg->Scale;
                var original = scale.Restore(before);
                if (original != before) Place(bg, original);
            }
            Forget();
        }

        public void Forget()
        {
            scale.Restore(default);
            current = model = 0;
            seen = false;
            pieces = null;
            Frame = null;
        }
    }
}
