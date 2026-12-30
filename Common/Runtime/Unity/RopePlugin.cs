#if !HS1
using BepInEx;
#endif

namespace Potion.Boxing
{
#if HS1
    public sealed class RopePlugin : UnityEngine.MonoBehaviour
#else
    [BepInPlugin("potion.boxing.skyline.ropes", "Skyline Rope Controls", StudioCore.Version)]
    [BepInDependency(StudioCore.Id, StudioCore.Version)]
#if HS2
    [BepInProcess("StudioNEOV2.exe")]
#elif COM3D2
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
#else
    [BepInProcess("CharaStudio.exe")]
#endif
    public sealed class RopePlugin : BaseUnityPlugin
#endif
    {
#if HS1 || HS2 || COM3D2
        readonly RoomRopes binding=new RoomRopes();
        void OnEnable() { binding.Start(gameObject); }
        void OnDisable() { binding.Stop(); }
#else
        void Awake() { gameObject.AddComponent<RopePanel>(); }
#endif
    }
}
