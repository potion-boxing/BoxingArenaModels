#if !HS1
using BepInEx;
#endif
using UnityEngine;

namespace Potion.Boxing
{
#if HS1
    public sealed class BroadcastPlugin : UnityEngine.MonoBehaviour
#else
    [BepInPlugin("potion.boxing.skyline.broadcast", "Skyline Broadcast", StudioCore.Version)]
    [BepInDependency(StudioCore.Id, StudioCore.Version)]
#if HS2
    [BepInProcess("StudioNEOV2.exe")]
#elif COM3D2
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
#else
    [BepInProcess("CharaStudio.exe")]
#endif
    public sealed class BroadcastPlugin : BaseUnityPlugin
#endif
    {
        readonly StudioWindow panel = new StudioWindow(714482, "Skyline   /   Broadcast", 740, 400);
        readonly ArenaFeed feed = new ArenaFeed();
        static readonly string[] shots = { "Auto", "Wide", "Side", "Corner", "Custom" };
        static readonly string[] sizes = { "640", "960", "1280" };
        static readonly string[] rates = { "12 fps", "24 fps", "30 fps" };
        static readonly int[] fps = { 12, 24, 30 };
        int size = 1, rate = 1;
        bool unavailable;
#if HS1
        internal ArenaFeed Feed { get { return feed; } }
        internal void SetQuality(int width, int frames)
        {
            size = Mathf.Clamp((width - 640) / 320, 0, 2);
            rate = System.Array.IndexOf(fps, frames);
            if (rate < 0) rate = 1;
            feed.Width = 640 + size * 320;
            feed.Fps = fps[rate];
        }
#endif
        void Update()
        {
            if (StudioCore.Pressed(KeyCode.B)) panel.Open = !panel.Open;
            feed.PollControls();
        }
#if HS1
        // Studio IK may still change bones in LateUpdate. Sample the finished pose
        // immediately before the Studio camera culls this frame's scene.
        int sampledFrame = -1;
        void OnEnable() { Camera.onPreCull += BeforeStudioCull; }

        void BeforeStudioCull(Camera view)
        {
            if (!feed.Enabled || sampledFrame == Time.frameCount || view == feed.Camera) return;
            var main = Camera.main;
            if (main ? view != main : view.targetTexture || view.cameraType != CameraType.Game) return;
            sampledFrame = Time.frameCount;
            feed.Tick(Time.unscaledTime);
        }

        void LateUpdate()
        {
            if (feed.Camera && (!feed.Enabled || !StudioCore.Arena)) feed.Stop();
        }

        void OnDisable()
        {
            Camera.onPreCull -= BeforeStudioCull;
            panel.Close();
            feed.Stop();
        }
#else
        void LateUpdate() { feed.Tick(Time.unscaledTime); }
        void OnDisable() { panel.Close(); feed.Stop(); }
#endif
        void OnGUI() { panel.Draw(Draw); }
        void Draw(int id)
        {
            if (!panel.Header()) return;
            feed.Enabled = GUI.Toggle(new Rect(14, 52, 310, 24), feed.Enabled, "Live feed   /   8 screens");
            var shotsControl = feed.Director;
            shotsControl.Mode = (ShotDirector.Shot)GUI.Toolbar(new Rect(14, 79, 315, 26), (int)shotsControl.Mode, shots);
            if (GUI.Button(new Rect(14, 112, 315, 26), "Use current Studio view"))
                unavailable = !shotsControl.Capture(StudioCore.Arena, Camera.main);
            if (shotsControl.Mode == ShotDirector.Shot.Custom)
                shotsControl.Fov = StudioWindow.Slider(146, "Field of view", shotsControl.Fov, 15, 100);
            if (shotsControl.Mode == ShotDirector.Shot.Auto)
                shotsControl.Interval = StudioWindow.Slider(146, "Cut every " + shotsControl.Interval.ToString("0") + " s", shotsControl.Interval, 2, 20);
            size = GUI.Toolbar(new Rect(14, 174, 155, 26), size, sizes);
            rate = GUI.Toolbar(new Rect(172, 174, 157, 26), rate, rates);
            feed.Width = 640 + 320 * size;
            feed.Fps = fps[rate];
            if (feed.Picture) GUI.DrawTexture(new Rect(22, 211, 300, 169), feed.Picture);
            if (feed.Error != null || unavailable)
                GUI.Box(new Rect(14, 225, 315, 55), unavailable ? "No perspective Studio camera found." : feed.Error);
        }
    }
}
