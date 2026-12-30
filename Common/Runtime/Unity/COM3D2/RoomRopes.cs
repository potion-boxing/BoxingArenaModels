using UnityEngine;

namespace Potion.Boxing
{
    // Core loads the ordinary mesh. Only this optional module turns it into a skin.
    internal sealed class RoomRopes
    {
        GameObject host;
        RopePanel panel;
        Transform bound;
        string layout;

        public void Start(GameObject owner)
        {
            host = owner;
            StudioCore.RoomChanged += Bind;
            Bind(StudioCore.Room, StudioCore.MapName);
        }
        public void Stop()
        {
            StudioCore.RoomChanged -= Bind;
            Bind(null, null);
            host = null;
        }
        void Bind(Transform room, string name)
        {
            // A venue accessory can change without replacing the ring.
            if (room && room == bound && name == layout && panel && panel.enabled) return;
            bound = room;
            layout = name;
            if (panel)
            {
                panel.enabled = false;
                if (Application.isPlaying) Object.Destroy(panel);
                else Object.DestroyImmediate(panel);
                panel = null;
            }
            if (!room || name == "WeighIn") return;
            if (name == "Venue") return;
            if (name == "Ring") name = "Arena";
            var marker = name == "Arena" ? "SkylineRopes_Main" : "SkylineRopes_West";
            if (!room.Find(marker)) StudioRopes.Build(room, name);
            panel = host.AddComponent<RopePanel>();
            panel.SceneryLayer = room.gameObject.layer;
            panel.Refresh();
        }
    }
}
