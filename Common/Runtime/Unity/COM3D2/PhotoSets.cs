using System;
using System.Collections.Generic;
using UnityEngine;

namespace Potion.Boxing
{
    public sealed class PhotoSets
    {
        readonly string directory;
        readonly Dictionary<Transform, SkylineSet> attached = new Dictionary<Transform, SkylineSet>();
        readonly List<Transform> expired = new List<Transform>();
        Transform background;
        string layout;
        float next;

        public PhotoSets(string path) { directory = path; }

        public static void PlaceBackground(SkylineSet set, string name, bool focus, float scale)
        {
            set.Place(focus, scale);
#if CM3D2
            if (focus && name == "Venue")
                set.Root.transform.localPosition = Vector3.up * (.01f * scale);
#elif COM3D25
            // The empty venue floor is 1 cm below the source origin.
            if (focus && name=="Venue")
                set.Root.transform.localPosition=Vector3.up*(.01f*scale);
            if (focus && name=="WeighIn")
                set.Root.transform.localPosition=new Vector3(0,-.20f,-2.50f)*scale;
#endif
        }

        public static string Kind(string name)
        {
            switch (name)
            {
                case "skyline_boxing_ring_anchor": return "Ring";
                case "skyline_boxing_venue_anchor": return "Venue";
                case "skyline_boxing_arena_anchor": return "Arena";
                case "skyline_boxing_training_anchor": return "Training";
                case "skyline_boxing_weighin_anchor": return "WeighIn";
                default: return null;
            }
        }

        public static SkylineSet Load(string path, string kind, int layer)
        {
            if (kind == "Training" || kind == "WeighIn") return StudioSet.Load(path, kind, layer);
            var set = StudioSet.Load(path, "Arena", layer);
            var root = set.Root.transform;
            if (!root.Find("Ring")) { set.Dispose(); throw new InvalidOperationException("Install the matching Arena.skymap"); }
            foreach (Transform group in root)
            {
                bool ring = group.name == "Ring" || group.name.StartsWith("Rope_Main_", StringComparison.Ordinal);
                if ((ring && kind == "Venue") || (!ring && kind == "Ring")) group.gameObject.SetActive(false);
            }
            return set;
        }

        public void Background(Transform root, string name)
        {
            background = root;
            layout = name;
            Publish();
        }

        void Publish()
        {
            Transform room = background;
            string name = layout;
            Transform venue = name == "Arena" || name == "Venue" ? room : null;
            foreach (var entry in attached)
            {
                string kind = Kind(entry.Key.name);
                if (kind == "Venue" || kind == "Arena") venue = entry.Value.Root.transform;
                if ((kind != "Venue" && kind != "WeighIn") || !room) { room = entry.Value.Root.transform; name = kind; }
            }
            StudioCore.Venue = venue;
            StudioCore.SetRoom(room, name);
        }

        public void Poll()
        {
            StudioCore.Poll();
            if (Time.unscaledTime < next) return;
            next = Time.unscaledTime + .5f;
            Scan(UnityEngine.Object.FindObjectsOfType<SkinnedMeshRenderer>());
        }

        public void Scan(SkinnedMeshRenderer[] renderers)
        {
            expired.Clear();
            foreach (var entry in attached) expired.Add(entry.Key);
            bool dirty = false;
            foreach (var renderer in renderers)
            {
                if (!renderer || !renderer.enabled || !renderer.gameObject.activeInHierarchy) continue;
                var anchor = renderer.transform;
                var kind = Kind(anchor.name);
                if (kind == null) continue;
                if (attached.ContainsKey(anchor)) { expired.Remove(anchor); continue; }
                var item = Load(directory, kind, renderer.gameObject.layer);
                item.Root.transform.SetParent(anchor, false);
                // Anchor the new items at the same shooting surface as their backgrounds.
                PlaceBackground(item, kind, kind == "Training" || kind == "WeighIn", 1);
                attached.Add(anchor, item);
                dirty = true;
            }
            foreach (var anchor in expired)
            {
                attached[anchor].Dispose();
                attached.Remove(anchor);
                dirty = true;
            }
            if (dirty) Publish();
        }

        public void Clear()
        {
            foreach (var item in attached.Values) item.Dispose();
            attached.Clear();
            Background(null, null);
        }
    }
}
