using System;
using System.IO;
using UnityEngine;

namespace Potion.Boxing
{
    public static class StudioSet
    {
        public static SkylineSet Load(string directory, string name, int layer)
        {
            SkylineSet scene = SkylineSet.Load(Path.Combine(directory, name + ".skymap"), true);
            try
            {
                var room = scene.Root.transform;
                var credit = new GameObject("Skyline Boxing | potion-boxing | " + name);
                credit.SetActive(false);
                credit.transform.SetParent(room, false);
                foreach (Transform t in room.GetComponentsInChildren<Transform>(true))
                    t.gameObject.layer = layer;
                // Leave these surfaces visible and receiving shadows. Studio
                // light must reach the ring through the building and video rig.
                foreach (Transform group in room)
                    if (group.name == "Ceiling" || group.name == "Walls" || group.name == "Backdrop")
                        foreach (var renderer in group.GetComponentsInChildren<Renderer>(true))
                            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                return scene;
            }
            catch { scene.Dispose(); throw; }
        }
    }
}
