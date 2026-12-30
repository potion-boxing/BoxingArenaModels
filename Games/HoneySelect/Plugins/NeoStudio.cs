using System;
using System.IO;
using BepInEx;
using UnityEngine;

namespace Potion.Boxing
{
    [BepInPlugin(StudioCore.Id, "Skyline Boxing for StudioNEO", StudioCore.Version)]
    [BepInProcess("StudioNEO_64.exe")]
    [BepInProcess("StudioNEO_32.exe")]
    public sealed class NeoStudio : BaseUnityPlugin
    {
        SkylineSet current;
        float scale = 10f;
        bool focus = true;

        void Clear()
        {
            try { StudioCore.SetRoom(null, null); }
            finally
            {
                if (current != null) current.Dispose();
                current = null;
            }
        }

        void OnDisable() { Clear(); }

        void Show(string name)
        {
            SkylineSet next = null;
            try
            {
                int layer = LayerMask.NameToLayer("Map");
                var camera = Camera.main;
                if (layer < 0 || (camera && (camera.cullingMask & (1 << layer)) == 0)) layer = 0;
                next = StudioSet.Load(Path.GetDirectoryName(Info.Location), name, layer);
                next.Place(focus, scale);
                Clear();
                current = next;
                StudioCore.SetRoom(current.Root.transform, name);
                Logger.LogInfo("Loaded " + name);
            }
            catch (Exception e)
            {
                Logger.LogError(e);
                if (next != null && next == current) Clear();
                else if (next != null) next.Dispose();
            }
        }

        void Update()
        {
            if (current != null)
            {
                if (!current.Root) Clear();
                else StudioCore.Poll();
            }
            if (StudioCore.Pressed(KeyCode.Alpha0)) Clear();
            else if (StudioCore.Pressed(KeyCode.Alpha1)) Show("Arena");
            else if (StudioCore.Pressed(KeyCode.Alpha2)) Show("Training");
            else if (StudioCore.Pressed(KeyCode.Alpha3)) Show("WeighIn");
            else if (current != null)
            {
                if (StudioCore.Pressed(KeyCode.Alpha4)) current.Toggle("Crowd");
                else if (StudioCore.Pressed(KeyCode.Alpha5)) current.Toggle("Ceiling");
                else if (StudioCore.Pressed(KeyCode.Alpha6)) current.Toggle("Walls");
                else if (StudioCore.Pressed(KeyCode.Alpha7)) focus = !focus;
                else if (StudioCore.Pressed(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
                else if (StudioCore.Pressed(KeyCode.Alpha9)) { scale = 10f; focus = true; }
                else if (StudioCore.Pressed(KeyCode.Minus)) scale = Mathf.Max(.1f, scale / 1.1f);
                else if (StudioCore.Pressed(KeyCode.Equals)) scale = Mathf.Min(20f, scale * 1.1f);
                else return;
                current.Place(focus, scale);
            }
        }
    }
}
