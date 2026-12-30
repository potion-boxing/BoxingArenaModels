using BepInEx;
namespace Potion.Boxing
{
    [BepInPlugin(StudioCore.Id, "Skyline Core", StudioCore.Version)]
    [BepInProcess("CharaStudio.exe")]
    public sealed class CorePlugin : BaseUnityPlugin
    {
        readonly WorldScale world = new WorldScale();
        void OnDisable() { world.Clear(); }
        void Awake() { StudioCore.Refresh(); }
        void Update() { StudioCore.Poll(); world.Poll(); }
    }
}
