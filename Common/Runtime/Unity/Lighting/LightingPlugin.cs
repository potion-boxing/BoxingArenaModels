using UnityEngine;
#if !HS1
using BepInEx;
#endif

namespace Potion.Boxing
{
#if HS1
    public sealed class LightingPlugin : UnityEngine.MonoBehaviour
#else
    [BepInPlugin("potion.boxing.skyline.lighting", "Skyline Lighting", StudioCore.Version)]
    [BepInDependency(StudioCore.Id, StudioCore.Version)]
#if HS2
    [BepInProcess("StudioNEOV2.exe")]
#elif COM3D2
#if CM3D2
    [BepInProcess("CM3D2x64.exe")]
    [BepInProcess("CM3D2x86.exe")]
#else
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
#endif
#else
    [BepInProcess("CharaStudio.exe")]
#endif
    public sealed class LightingPlugin : BaseUnityPlugin
#endif
    {
        readonly StudioWindow panel = new StudioWindow(714481, "Skyline   /   Lighting", 380, 425);
        readonly PhotoLights photo = new PhotoLights();
        static readonly string[] Pages = { "Photo", "Entrances" };
        int page;
        readonly EntranceLights rig = new EntranceLights();
        static readonly string[] Entrances = { "Blue entrance", "Red entrance" };
        int side;
#if HS1
        internal PhotoLights Photo { get { return photo; } }
        internal EntranceLights EntrancesRig { get { return rig; } }
#endif
        void Update() { if (StudioCore.Pressed(KeyCode.L)) panel.Open = !panel.Open; }
        void LateUpdate()
        {
            rig.Tick(Time.unscaledDeltaTime);
            photo.Tick(Time.unscaledTime);
        }
        void OnDisable()
        {
            panel.Close();
            rig.Clear();
            photo.Clear();
        }
        float Adjust(int y, string name, float value, float max)
        {
            float result = StudioWindow.Slider(y, name + "  " + value.ToString("0.##"), value, 0, max);
            if (!Mathf.Approximately(value, result)) photo.Select(5);
            return result;
        }
        void DrawPhoto()
        {
            photo.Enabled = GUI.Toggle(new Rect(14, 85, 145, 24), photo.Enabled, "Photo lights");
            bool active = GUI.enabled;
#if SKYLINE_KK
            GUI.enabled=active && photo.Enabled && photo.CanDim;
#else
            GUI.enabled = active && photo.CanDim;
#endif
            photo.RingOnly = GUI.Toggle(new Rect(174, 85, 150, 24), photo.RingOnly, "Ring only");
            GUI.enabled = active && photo.Enabled;
            int mode = GUI.SelectionGrid(new Rect(14, 113, 315, 50), photo.Preset, PhotoLights.Names, 3);
            if (mode != photo.Preset) photo.Select(mode);
            photo.MapPower = Adjust(170, "Map", photo.MapPower, 3);
            photo.SpotPower = Adjust(196, "Spot", photo.SpotPower, 5);
            photo.ActorPower = Adjust(222, "Actor target", photo.ActorPower, 3);
            photo.Pitch = Adjust(248, "Pitch", photo.Pitch, 90);
            photo.Yaw = Adjust(274, "Yaw", photo.Yaw, 360);
            photo.Tint.r = Adjust(300, "Red", photo.Tint.r, 1);
            photo.Tint.g = Adjust(326, "Green", photo.Tint.g, 1);
            photo.Tint.b = Adjust(352, "Blue", photo.Tint.b, 1);
            GUI.enabled = active;
            GUI.Label(new Rect(14, 386, 315, 25), !photo.Enabled ? "Photo lights off" : !photo.HasActors ? "No character detected" :
                photo.SharedLayer ? "Map and character share a layer" :
                photo.Key && photo.Key.enabled ? "Character fill active" : "Using Studio character light");
        }
        void OnGUI() { panel.Draw(Draw); }
        void Draw(int id)
        {
            if (!panel.Header(photo.Ready ? photo.Map : "Load a Skyline map.", photo.Ready)) return;
            page = GUI.Toolbar(new Rect(14, 52, 315, 27), page, Pages);
            if (page == 0) { DrawPhoto(); return; }
            if (!StudioCore.Arena) { GUI.Label(new Rect(14, 90, 314, 28), "Entrances require Arena."); return; }
            GUI.BeginGroup(new Rect(0, 34, 344, 340));
            DrawEntrance();
            GUI.EndGroup();
        }
        void DrawEntrance()
        {
            rig.Enabled = GUI.Toggle(new Rect(15, 52, 300, 24), rig.Enabled, "Entrance lights");
            side = GUI.Toolbar(new Rect(14, 80, 315, 27), side, Entrances);
            var t = rig.Selected[side];
            string status = t ? "Character " + StudioCore.Number(t) :
                (StudioCore.Walker(side) ? "Auto / tracking" : "Auto / waiting");
            if (GUI.Button(new Rect(14, 112, 315, 26), status + "    >    Next target"))
                rig.Selected[side] = StudioCore.Next(t);
            Color color = rig.Colors[side];
            color.r = StudioWindow.Slider(145, "Red", color.r, 0, 1);
            color.g = StudioWindow.Slider(170, "Green", color.g, 0, 1);
            color.b = StudioWindow.Slider(195, "Blue", color.b, 0, 1);
            rig.Colors[side] = color;
            rig.Power = StudioWindow.Slider(227, "Intensity  " + rig.Power.ToString("0.0"), rig.Power, 0, 8);
            rig.Radius = StudioWindow.Slider(255, "Radius  " + rig.Radius.ToString("0.0") + " m", rig.Radius, .3f, 4);
            rig.Range = StudioWindow.Slider(283, "Range  " + rig.Range.ToString("0") + " m", rig.Range, 8, 50);
        }
    }
}
