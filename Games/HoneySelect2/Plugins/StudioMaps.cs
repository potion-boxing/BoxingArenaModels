using System;
using System.Collections;
using System.Reflection;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Potion.Boxing
{
    // Sideloader owns map IDs and Studio owns the scene, its hierarchy and materials.
    internal sealed class StudioMaps
    {
        static readonly string[] Keys = { "Arena", "Training", "WeighIn" };
        const BindingFlags Flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        readonly Type mapType = Type.GetType("Studio.Map, Assembly-CSharp");
        readonly Type studioType = Type.GetType("Studio.Studio, Assembly-CSharp");
        readonly Type infoType = Type.GetType("Studio.Info, Assembly-CSharp");
        readonly Action<SkylineSet> bind;
        readonly PropertyInfo root, loading, number;
        Object map;
        GameObject last;
        Transform room;
        int previous = -1;
        float next;

        public StudioMaps(Action<SkylineSet> changed)
        {
            bind = changed;
            if (mapType == null) return;
            root = mapType.GetProperty("MapRoot", Flags);
            loading = mapType.GetProperty("isLoading", Flags);
            number = mapType.GetProperty("no", Flags);
        }

        bool Ready()
        {
            if (root == null || number == null || loading == null) return false;
            if (!map) map = Object.FindObjectOfType(mapType);
            return map && !(bool)loading.GetValue(map, null);
        }

        public void Poll()
        {
            if (Time.unscaledTime < next) return;
            next = Time.unscaledTime + .2f;
            Sync();
        }

        public void Sync()
        {
            if (!Ready() && map) return;
            var current = map ? root.GetValue(map, null) as GameObject : null;
            if (current && current == last && room && room.IsChildOf(current.transform)) return;
            Transform found = null;
            string key = null;
            if (current)
                foreach (var k in Keys)
                {
                    var name = "Skyline_" + k;
                    var t = current.transform.Find(name) ?? current.transform.Find("Map/" + name);
                    if (!t || !t.Find("Skyline Boxing | potion-boxing | " + k)) continue;
                    found = t;
                    key = k;
                    break;
                }
            last = current;
            if (ReferenceEquals(found, room)) return;
            room = found;
            if (!room) previous = -1;
            bind(room ? SkylineSet.View(room.gameObject, key) : null);
        }

        static object Instance(Type type)
        {
            var property = type.GetProperty("Instance", BindingFlags.Static | BindingFlags.Public | BindingFlags.FlattenHierarchy);
            return property != null ? property.GetValue(null, null) : Object.FindObjectOfType(type);
        }

        public bool Select(int slot)
        {
            if (!Ready() || infoType == null || studioType == null) return false;
            Sync();
            if (slot < 0 && !room) return false;
            var studio = Instance(studioType);
            var info = Instance(infoType);
            if (studio == null || info == null) return false;
            var list = (IDictionary)infoType.GetField("dicMapLoadInfo", Flags).GetValue(info);
            int id = previous;
            if (slot >= 0)
            {
                // Resolve the remapped ID at runtime, even if another mod uses the same CSV number.
                string slug = "skyline_boxing_" + Keys[slot].ToLowerInvariant();
                id = -1;
                foreach (DictionaryEntry row in list)
                {
                    if (row.Value == null) continue;
                    var field = row.Value.GetType().GetField("bundlePath", Flags);
                    if (field != null && String.Equals(field.GetValue(row.Value) as string,
                        "map/scene/" + slug + ".unity3d", StringComparison.OrdinalIgnoreCase))
                    { id = (int)row.Key; break; }
                }
                if (id < 0) return false;
                if (!room) previous = (int)number.GetValue(map, null);
            }
            else if (!list.Contains(id)) id = -1;
            var add = studioType.GetMethod("AddMap", Flags, null,
                new Type[] { typeof(int), typeof(bool), typeof(bool), typeof(bool) }, null);
            if (add == null) return false;
            add.Invoke(studio, new object[] { id, false, true, true });
            return true;
        }
    }
}
