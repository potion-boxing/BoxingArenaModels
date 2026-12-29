using BepInEx;
namespace Potion.Boxing
{
    [BepInPlugin(StudioCore.Id,"Skyline Core",StudioCore.Version)]
    [BepInProcess("CharaStudio.exe")]
    public sealed class CorePlugin : BaseUnityPlugin
    {
        void Awake() { StudioCore.Refresh(); }
        void Update() { StudioCore.Poll(); }
    }
}
