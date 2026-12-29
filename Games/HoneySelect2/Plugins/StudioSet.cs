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
                StudioRopes.Build(room, name);
                var credit = new GameObject("Skyline Boxing | potion-boxing | " + name);
                credit.SetActive(false);
                credit.transform.SetParent(room, false);
                foreach (Transform t in room.GetComponentsInChildren<Transform>(true))
                    t.gameObject.layer = layer;
                return scene;
            }
            catch { scene.Dispose(); throw; }
        }
    }
}
