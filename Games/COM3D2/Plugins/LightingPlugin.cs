using UnityEngine;
using BepInEx;

namespace Potion.Boxing
{
    [BepInPlugin("potion.boxing.skyline.lighting","Skyline Lighting",StudioCore.Version)]
    [BepInDependency(StudioCore.Id,StudioCore.Version)]
#if HS2
    [BepInProcess("StudioNEOV2.exe")]
#else
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
#endif
    public sealed class LightingPlugin : BaseUnityPlugin
    {
        readonly StudioWindow panel=new StudioWindow(714481,"Skyline   /   Lighting",380,330);
        readonly EntranceLights rig=new EntranceLights();
        static readonly string[] Entrances={"Blue entrance","Red entrance"};
        readonly RingOnly dim=new RingOnly();
        int side;
        void Update() { if (StudioCore.Pressed(KeyCode.L)) panel.Open=!panel.Open; }
        void LateUpdate() { dim.Bind(StudioCore.Arena); rig.Tick(Time.unscaledDeltaTime); }
        void OnDisable() { panel.Close(); dim.Clear(); rig.Clear(); }
        void OnGUI() { panel.Draw(Draw); }
        void Draw(int id)
        {
            if (!panel.Header()) return;
            rig.Enabled=GUI.Toggle(new Rect(15,52,160,24),rig.Enabled,"Entrance lights");
            if (dim.Available) dim.Set(GUI.Toggle(new Rect(180,52,149,24),dim.Enabled,"Ring only"));
            side=GUI.Toolbar(new Rect(14,80,315,27),side,Entrances);
            var t=rig.Selected[side];
            string status=t ? "Character "+StudioCore.Number(t) :
                (StudioCore.Walker(side) ? "Auto / tracking" : "Auto / waiting");
            if (GUI.Button(new Rect(14,112,315,26),status+"    >    Next target"))
                rig.Selected[side]=StudioCore.Next(t);
            Color color=rig.Colors[side];
            color.r=StudioWindow.Slider(145,"Red",color.r,0,1);
            color.g=StudioWindow.Slider(170,"Green",color.g,0,1);
            color.b=StudioWindow.Slider(195,"Blue",color.b,0,1);
            rig.Colors[side]=color;
            rig.Power=StudioWindow.Slider(227,"Intensity  "+rig.Power.ToString("0.0"),rig.Power,0,8);
            rig.Radius=StudioWindow.Slider(255,"Radius  "+rig.Radius.ToString("0.0")+" m",rig.Radius,.3f,4);
            rig.Range=StudioWindow.Slider(283,"Range  "+rig.Range.ToString("0")+" m",rig.Range,8,50);
        }
    }
}
