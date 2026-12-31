using System;
using System.IO;
using UnityEngine;

namespace Potion.Boxing
{
    public sealed partial class NeoStudio : MonoBehaviour
    {
#if VENUE_PACKS
        readonly VenueCatalog venues = new VenueCatalog();
        static string MapDirectory { get { return Path.Combine(Path.GetDirectoryName(typeof(NeoStudio).Assembly.Location), "SkylineBoxingHS1"); } }
#endif
        SkylineSet current;
        SceneReset reset;
        const float DefaultScale = 1f;
        float scale = DefaultScale;
        Behaviour pausedCamera;

        void CaptureMenu(Vector2 point)
        {
            var panel = GetComponent<RopePanel>();
            if (!StudioWindow.Blocks(point) && !(panel && panel.BlocksMenu(point))) return;
            var type = RopePanel.Controller;
            if (type == null || pausedCamera) return;
            var camera = Camera.main;
            var controller = camera ? camera.GetComponent(type) as Behaviour : null;
            if (!controller) controller = UnityEngine.Object.FindObjectOfType(type) as Behaviour;
            if (!controller || !controller.enabled) return;
            pausedCamera = controller;
            controller.enabled = false;
        }

        void ReleaseMenu()
        {
            if (pausedCamera) pausedCamera.enabled = true;
            pausedCamera = null;
        }

        void OnApplicationFocus(bool focused)
        {
            if (!focused) ReleaseMenu();
        }

        bool focus = true;

        void Clear()
        {
            ReleaseMenu();
            try { StudioCore.SetRoom(null, null); }
            finally
            {
                if (current != null) current.Dispose();
                current = null;
                reset = null;
            }
        }

        void OnDisable() { Disconnect(); Clear(); }

        void Show(string name)
        {
            SkylineSet next = null;
            try
            {
                int layer = LayerMask.NameToLayer("Map");
                var camera = Camera.main;
                if (layer < 0 || (camera && (camera.cullingMask & (1 << layer)) == 0)) layer = 0;
#if VENUE_PACKS
                next = StudioSet.Load(venues.DirectoryFor(MapDirectory), name, layer);
#else
                var plugins = Path.GetDirectoryName(typeof(NeoStudio).Assembly.Location);
                next = StudioSet.Load(Path.Combine(plugins, "SkylineBoxingHS1"), name, layer);
#endif
                next.Place(focus, scale);
                Clear();
                current = next;
                reset = new SceneReset();
                StudioCore.SetRoom(current.Root.transform, name);
                Debug.Log("[Skyline HS1] Loaded " + name);
            }
            catch (Exception e)
            {
                Debug.LogException(e);
                if (next != null && next == current) Clear();
                else if (next != null) next.Dispose();
            }
        }

        void Update()
        {
            if (pendingLoad) RestoreScene();
            if (StudioCore.Pressed(KeyCode.Backspace) || StudioCore.Pressed(KeyCode.Alpha0) ||
                StudioCore.Pressed(KeyCode.Keypad0))
            {
                if (current != null)
                {
                    Clear();
                    Debug.Log("[Skyline HS1] Map cleared");
                }
                return;
            }
            if (!Input.GetMouseButton(0)) ReleaseMenu();
            else if (Input.GetMouseButtonDown(0))
            {
                var mouse = Input.mousePosition;
                CaptureMenu(new Vector2(mouse.x, Screen.height - mouse.y));
            }
            if (current != null)
            {
                if (!current.Root || reset.Changed()) Clear();
                else StudioCore.Poll();
            }
#if VENUE_PACKS
            if (StudioCore.Pressed(KeyCode.PageDown) || StudioCore.Pressed(KeyCode.PageUp))
            {
                var old = current;
                string previous = venues.Selected;
                venues.Cycle(MapDirectory, StudioCore.Pressed(KeyCode.PageUp) ? -1 : 1);
                Show(current == null ? "Arena" : StudioCore.MapName);
                if (current == old) venues.Selected = previous;
                return;
            }
#endif
            if (StudioCore.Pressed(KeyCode.Alpha1)) Show("Arena");
            else if (StudioCore.Pressed(KeyCode.Alpha2)) Show("Training");
            else if (StudioCore.Pressed(KeyCode.Alpha3)) Show("WeighIn");
            else if (current != null)
            {
                if (StudioCore.Pressed(KeyCode.Alpha4)) current.Toggle("Crowd");
                else if (StudioCore.Pressed(KeyCode.Alpha5)) current.Toggle("Ceiling");
                else if (StudioCore.Pressed(KeyCode.Alpha6)) current.Toggle("Walls");
                else if (StudioCore.Pressed(KeyCode.Alpha7)) focus = !focus;
                else if (StudioCore.Pressed(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
                else if (StudioCore.Pressed(KeyCode.Alpha9)) { scale = DefaultScale; focus = true; }
                else if (StudioCore.Pressed(KeyCode.Minus)) scale = Mathf.Max(.1f, scale / 1.1f);
                else if (StudioCore.Pressed(KeyCode.Equals)) scale = Mathf.Min(20f, scale * 1.1f);
                else return;
                current.Place(focus, scale);
            }
        }
    }
}
