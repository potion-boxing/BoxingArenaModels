using BepInEx;
using System;
using System.IO;
using UnityEngine;

namespace Potion.Boxing
{
#if COM3D2
    [BepInPlugin("potion.boxing.skyline.com3d2", "Skyline Boxing for COM3D2", "1.0.0")]
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
    public sealed class PhotoStudio : BaseUnityPlugin
#else
    [BepInPlugin("potion.boxing.skyline.hs2", "Skyline Boxing for HS2", "1.0.2")]
    [BepInProcess("StudioNEOV2.exe")]
    public sealed class HoneyStudio : BaseUnityPlugin
#endif
    {
        SkylineSet active;
        RopePanel panel;
        float scale = 1f;
        bool focus = true;

        void Clear()
        {
            if (panel) { panel.enabled=false; Destroy(panel); }
            panel = null;
            if (active != null) active.Dispose();
            active=null;
        }

        void OnDestroy() { Clear(); }
#if COM3D2
        void OnEnable() { UnityEngine.SceneManagement.SceneManager.activeSceneChanged += SceneChanged; }
        void OnDisable()
        {
            UnityEngine.SceneManagement.SceneManager.activeSceneChanged -= SceneChanged;
            Clear();
        }
        void SceneChanged(UnityEngine.SceneManagement.Scene oldScene, UnityEngine.SceneManagement.Scene newScene)
        {
            Clear();
        }
#endif

        void Show(string name)
        {
            SkylineSet next = null;
            try
            {
                int layer = LayerMask.NameToLayer("Map");
                if (layer < 0 || (Camera.main && (Camera.main.cullingMask & (1 << layer)) == 0))
                    layer = 0;
                next = StudioSet.Load(Path.GetDirectoryName(Info.Location), name, layer);
                next.Place(focus, scale);
                Clear();
                active = next;
                active.Root.transform.SetParent(transform, true);
                if (name != "WeighIn")
                {
                    panel = gameObject.AddComponent<RopePanel>();
                    panel.SceneryLayer = layer;
                    panel.Refresh();
                }
                Logger.LogInfo("Skyline Boxing loaded " + name);
            }
            catch (Exception e)
            {
                if (next != null) Clear();
                Logger.LogError(e);
            }
        }

        void Update()
        {
            if (!(Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) ||
                !(Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) return;
            if (Input.GetKeyDown(KeyCode.Alpha0)) Clear();
            else if (Input.GetKeyDown(KeyCode.Alpha1)) Show("Arena");
            else if (Input.GetKeyDown(KeyCode.Alpha2)) Show("Training");
            else if (Input.GetKeyDown(KeyCode.Alpha3)) Show("WeighIn");
            else if (active != null && active.Root)
            {
                if (Input.GetKeyDown(KeyCode.Alpha4)) active.Toggle("Crowd");
                else if (Input.GetKeyDown(KeyCode.Alpha5)) active.Toggle("Ceiling");
                else if (Input.GetKeyDown(KeyCode.Alpha6)) active.Toggle("Walls");
                else if (Input.GetKeyDown(KeyCode.Alpha7)) focus = !focus;
                else if (Input.GetKeyDown(KeyCode.Minus)) scale = Mathf.Max(.1f, scale/1.1f);
                else if (Input.GetKeyDown(KeyCode.Equals)) scale = Mathf.Min(20f, scale*1.1f);
                else if (Input.GetKeyDown(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
                else if (Input.GetKeyDown(KeyCode.Alpha9)) { scale=1f; focus=true; }
                else return;
                active.Place(focus, scale);
            }
        }
    }
}
