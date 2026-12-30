using BepInEx;
using System;
using UnityEngine;

namespace Potion.Boxing
{
    [BepInPlugin(StudioCore.Id, "Skyline Core for HS2", StudioCore.Version)]
    [BepInProcess("StudioNEOV2.exe")]
    public sealed class HoneyStudio : BaseUnityPlugin
    {
        SkylineSet active;
        StudioMaps maps;
        float scale;
        bool focus;

        void Awake() { maps = new StudioMaps(Bind); }
        void OnDestroy() { Bind(null); }

        void Bind(SkylineSet set)
        {
            active = set;
            scale = 10f;
            focus = true;
            StudioCore.SetRoom(set == null ? null : set.Root.transform, set == null ? null : set.Name);
        }

        void Update()
        {
            maps.Poll();
            if (active != null && active.Root) StudioCore.Poll();
            if (!(Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) ||
                !(Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) return;
            for (int i = 0; i <= 3; i++)
            {
                if (!Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha0 + i))) continue;
                try
                {
                    if (!maps.Select(i - 1) && i != 0)
                        Logger.LogWarning("Skyline map unavailable. Check HS2 Sideloader and the Skyline ZIPMOD.");
                }
                catch (Exception e) { Logger.LogError(e); }
                return;
            }
            if (active == null || !active.Root) return;
            if (Input.GetKeyDown(KeyCode.Alpha4)) active.Toggle("Crowd");
            else if (Input.GetKeyDown(KeyCode.Alpha5)) active.Toggle("Ceiling");
            else if (Input.GetKeyDown(KeyCode.Alpha6)) active.Toggle("Walls");
            else if (Input.GetKeyDown(KeyCode.Alpha7)) focus = !focus;
            else if (Input.GetKeyDown(KeyCode.Minus)) scale = Mathf.Max(.1f, scale / 1.1f);
            else if (Input.GetKeyDown(KeyCode.Equals)) scale = Mathf.Min(20f, scale * 1.1f);
            else if (Input.GetKeyDown(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
            else if (Input.GetKeyDown(KeyCode.Alpha9)) { scale = 10f; focus = true; }
            else return;
            active.Place(focus, scale);
        }
    }
}
