using BepInEx;

namespace Potion.Boxing
{
    [BepInPlugin("potion.boxing.skyline.ropes", "Skyline Rope Controls", StudioCore.Version)]
    [BepInDependency(StudioCore.Id, StudioCore.Version)]
#if CM3D2
    [BepInProcess("CM3D2x64.exe")]
    [BepInProcess("CM3D2x86.exe")]
#else
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
#endif
    public sealed class RopePlugin : BaseUnityPlugin
    {
        readonly RoomRopes binding = new RoomRopes();
        void OnEnable() { binding.Start(gameObject); }
        void OnDisable() { binding.Stop(); }
    }
}
