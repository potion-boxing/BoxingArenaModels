using FFXIVClientStructs.FFXIV.Client.Graphics.Scene;

namespace SkylineBoards;

internal static unsafe class Housing
{
    // Only copy a pose on the framework thread. Never retain game pointers.
    public static Arena? Find()
    {
        var world = World.Instance();
        if (world == null) return null;
        Arena? found = null;
        foreach (var child in world->ChildObjects)
        {
            if (child->GetObjectType() != ObjectType.BgObject) continue;
            var bg = (BgObject*)child;
            var model = bg->ModelResourceHandle;
            if (model == null || model->LoadState != 7 || model->ModelData == null || !bg->IsVisible ||
                !Arena.Candidate(model->FileName.AsSpan())) continue;
            if (!Arena.Matches(model->GetMaterialFileNameBySlot(0).AsSpan())) continue;
            var pose = new Arena(child->Position, child->Rotation, child->Scale);
            if (!pose.Valid) continue;
            if (found.HasValue) return null;
            found = pose;
        }
        return found;
    }
}
