using BepInEx;

namespace Potion.Boxing
{
    [BepInPlugin("potion.boxing.skyline.ropes", "Skyline Rope Controls", "1.3.3")]
    [BepInProcess("CharaStudio.exe")]
    public sealed class RopePlugin : BaseUnityPlugin
    {
        void Awake() { gameObject.AddComponent<RopePanel>(); }
    }
}
