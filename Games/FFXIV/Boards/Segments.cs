using FFXIVClientStructs.FFXIV.Client.Graphics.Scene;
using SkylineLive;

namespace SkylineBoards;

internal sealed unsafe class Segments(string slot)
{
    readonly ContactRig rig = new(slot == "0758");
    readonly nint[] pointers = new nint[2 * Ring.Count];
    readonly nint[] handles = new nint[2 * Ring.Count];
    readonly RodCache[] cache = [new(), new()];
    readonly string[] paths = [.. Enumerable.Range(263, 3).Select(i =>
        $"bgcommon/hou/indoor/general/{slot}/bgparts/skyrod{i}.mdl")];
    int count, ready;
    long deadline, retry;
    string? error;
    public string Status => error ?? (ready < rig.Count ? $"Loading {ready}/{rig.Count}" :
        retry != 0 ? "Check Brio V3" : $"Actors {rig.Actors}, contacts {rig.Contacts}");

    bool Owned(int i, HashSet<nint> children)
    {
        if (!children.Contains(pointers[i])) return false;
        var model = ((BgObject*)pointers[i])->ModelResourceHandle;
        return model != null && (nint)model == handles[i];
    }

    public void Tick(HashSet<nint> children, Stage frame, IActorSource source, float dt, long now)
    {
        if (error != null) return;
        if (count == 0) deadline = now + 20000;
        if (now >= retry)
        {
            try { rig.Step(frame, source, dt); retry = 0; }
            catch (Exception) { retry = now + 3000; rig.Step(frame, null, dt); }
        }
        else rig.Step(frame, null, dt);

        ready = 0;
        for (int i = 0; i < count; i++)
        {
            if (!Owned(i, children)) { error = "Segment lost. Reload furniture."; break; }
            var bg = (BgObject*)pointers[i];
            var model = bg->ModelResourceHandle;
            if (model->LoadState != 7 || model->ModelData == null) continue;
            var rod = rig.Get(i);
            var entries = cache[i / Ring.Count];
            int index = i % Ring.Count;
            if (entries.Changed(index, frame, rod))
            {
                var t = rod.Transform(frame.Origin, frame.Rotation, frame.Scale);
                bg->Position = t.Position;
                bg->Rotation = t.Rotation;
                Housing.Place(bg, t.Scale);
                entries.Record(index, frame, rod);
            }
            ready++;
        }
        if (now > deadline && ready < rig.Count) error = "Load failed. Select Straight and reload.";
        if (error != null) { Clear(children); return; }
        // Confirm the first four tiers load before adding the remaining pieces.
        if (ready < count) return;
        int end = Math.Min(count + 12, rig.Count);
        while (count < end)
        {
            var rod = rig.Get(count);
            var bg = BgObject.Create(paths[rod.Id - 263], string.Empty);
            if (bg == null || bg->ModelResourceHandle == null)
            {
                if (bg != null) { bg->CleanupRender(); bg->Dtor(1); }
                error = "Creation failed. Select Straight and reload.";
                Clear(children);
                return;
            }
            pointers[count] = (nint)bg;
            handles[count++] = (nint)bg->ModelResourceHandle;
            children.Add((nint)bg);
            var t = rod.Transform(frame.Origin, frame.Rotation, frame.Scale);
            bg->Position = t.Position;
            bg->Rotation = t.Rotation;
            bg->Scale = t.Scale;
            bg->IsTransformChanged = true;
        }
    }

    public void Clear(HashSet<nint> children)
    {
        while (count > 0)
        {
            int i = --count;
            if (!Owned(i, children)) continue;
            children.Remove(pointers[i]);
            var bg = (BgObject*)pointers[i];
            bg->CleanupRender();
            bg->Dtor(1);
        }
    }
}
