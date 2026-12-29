using System;
using System.IO;
using BepInEx;
using UnityEngine;

namespace Potion.Boxing
{
    [BepInPlugin("potion.boxing.skyline.studio", "Skyline Boxing Studio", "0.1.0")]
    [BepInProcess("CharaStudio.exe")]
    public sealed class StudioPlugin : BaseUnityPlugin
    {
        SkylineSet active;
        bool focus = true;
        float scale = 1f;

        void Clear()
        {
            if (active != null) active.Dispose();
            active = null;
        }

        void OnDestroy() { Clear(); }

        void Show(string name)
        {
            string path = Path.Combine(Path.GetDirectoryName(Info.Location), name + ".skymap");
            try
            {
                SkylineSet next = SkylineSet.Load(path);
                Clear();
                active = next;
                active.Root.transform.SetParent(transform, false);
                active.Place(focus, scale);
                Logger.LogInfo("Skyline Boxing " + name + " loaded");
            }
            catch (Exception error) { Logger.LogError(error); }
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
                else if (Input.GetKeyDown(KeyCode.Minus)) scale = Mathf.Max(.1f, scale / 1.1f);
                else if (Input.GetKeyDown(KeyCode.Equals)) scale = Mathf.Min(20f, scale * 1.1f);
                else if (Input.GetKeyDown(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
                else if (Input.GetKeyDown(KeyCode.Alpha9)) { scale = 1f; focus = true; }
                else return;
                active.Place(focus, scale);
            }
        }
    }
}
