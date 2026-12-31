namespace Potion.Boxing
{
    using System;
    using System.IO;
    using System.Collections;
    using System.Collections.Generic;
    using System.Reflection;

    internal sealed class VenueCatalog
    {
        internal sealed class Entry
        {
            public string Key, Title, Layout;
            public int Id;
        }
        public string Selected = "";
        public readonly List<Entry> Entries = new List<Entry>();

        static bool Valid(string id)
        {
            if (id.Length < 1 || id.Length > 48 || id[0] < 'A' || id[0] > 'Z') return false;
            foreach (char c in id)
                if (!(c >= 'A' && c <= 'Z' || c >= 'a' && c <= 'z' || c >= '0' && c <= '9' || c == '_'))
                    return false;
            return true;
        }

        public string DirectoryFor(string root)
        {
            if (String.IsNullOrEmpty(Selected)) return root;
            if (!Valid(Selected)) throw new IOException("Invalid venue identifier");
            return Path.Combine(Path.Combine(root, "Venues"), Selected);
        }

        public void Scan(string root)
        {
            Entries.Clear();
            Add("", 0);
            var directory = Path.Combine(root, "Venues");
            if (!Directory.Exists(directory)) return;
            var paths = Directory.GetDirectories(directory);
            Array.Sort(paths, StringComparer.Ordinal);
            var used = new Dictionary<int, string>();
            foreach (var path in paths)
            {
                var key = Path.GetFileName(path);
                var marker = Path.Combine(path, "slot.txt");
                int slot;
                if (!Valid(key) || !File.Exists(marker) ||
                    !File.Exists(Path.Combine(path, "Arena.skymap")) ||
                    !File.Exists(Path.Combine(path, "Training.skymap")) ||
                    !File.Exists(Path.Combine(path, "WeighIn.skymap")) ||
                    !Int32.TryParse(File.ReadAllText(marker), out slot) || slot < 1 || slot > 999 ||
                    used.ContainsKey(slot)) continue;
                used.Add(slot, key);
                Add(key, slot);
            }
        }

        void Add(string key, int slot)
        {
#if HS1
            const int first = 20000;
            string[] layouts = { "Arena", "Training", "WeighIn" };
#else
            const int first = 931721;
            string[] layouts = { "Arena", "Venue", "Training", "WeighIn", "Ring" };
#endif
            foreach (var layout in layouts)
            {
                var label = layout == "WeighIn" ? "Weigh-In" : layout;
                Entries.Add(new Entry { Key = key, Layout = layout,
                    Title = (key == "" ? "Skyline Boxing" : key) + " - " + label,
                    Id = first + slot * 5 + Array.IndexOf(layouts, layout) });
            }
        }
    }

#if HS1 || CM3D2
    // Neither legacy build links against a particular retail Assembly-CSharp.
    internal static class NativePicker
    {
        const BindingFlags Flags = BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public |
            BindingFlags.NonPublic | BindingFlags.FlattenHierarchy;
        static VenueCatalog catalog;
        static Action<string> show;
        static Action clear;
        static Type info;
        static bool installed;
        static readonly Dictionary<object, VenueCatalog.Entry> rows = new Dictionary<object, VenueCatalog.Entry>();
        static readonly Dictionary<object, object> owned = new Dictionary<object, object>();

        static Type Find(string name)
        {
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var type = assembly.GetType(name, false);
                if (type != null) return type;
            }
            return null;
        }

        static object Read(Type type, object instance, string name)
        {
            var field = type.GetField(name, Flags);
            if (field != null) return field.GetValue(instance);
            var prop = type.GetProperty(name, Flags);
            return prop == null ? null : prop.GetValue(instance, null);
        }

        static bool Write(object instance, string name, object value)
        {
            var type = instance.GetType();
            var field = type.GetField(name, Flags);
            var prop = type.GetProperty(name, Flags);
            if (field == null && (prop == null || !prop.CanWrite)) return false;
            var target = field == null ? prop.PropertyType : field.FieldType;
            var converted = Convert.ChangeType(value, target, System.Globalization.CultureInfo.InvariantCulture);
            if (field != null) field.SetValue(instance, converted);
            else prop.SetValue(instance, converted, null);
            return true;
        }

        static void Patch(Type type, string name, Type first, string callback, bool after)
        {
            var harmony = Find("HarmonyLib.Harmony") ?? Find("Harmony.HarmonyInstance");
            if (harmony == null) throw new InvalidOperationException("Load Harmony before the venue catalog");
            var method = harmony.Assembly.GetType(harmony.Namespace + ".HarmonyMethod", true);
            var id = new object[] { "potion.venues.native" };
            var owner = harmony.Namespace == "HarmonyLib" ? Activator.CreateInstance(harmony, id)
                : harmony.GetMethod("Create").Invoke(null, id);
            foreach (var patch in harmony.GetMethods())
            {
                var parameters = patch.GetParameters();
                if (patch.Name != "Patch" || patch.IsStatic || parameters.Length < 3 ||
                    parameters[0].ParameterType != typeof(MethodBase) || parameters[1].ParameterType != method) continue;
                bool found = false;
                foreach (var target in type.GetMethods(Flags))
                {
                    var args = target.GetParameters();
                    if (target.Name != name || (first == null ? args.Length != 0 :
                        args.Length == 0 || args[0].ParameterType != first)) continue;
                    var values = new object[parameters.Length];
                    values[0] = target;
                    values[after ? 2 : 1] = Activator.CreateInstance(method,
                        new object[] { typeof(NativePicker).GetMethod(callback, Flags) });
                    patch.Invoke(owner, values);
                    found = true;
                }
                if (found) return;
            }
            throw new MissingMethodException(type.FullName, name);
        }

        public static void Install(VenueCatalog venues, string root, Action<string> load, Action remove)
        {
            try
            {
                venues.Scan(root);
                if (!installed)
                {
#if HS1
                    info = Find("Studio.Info");
                    var host = Find("Studio.Studio");
                    if (info == null || host == null) throw new TypeLoadException("Studio.Info / Studio.Studio");
                    Patch(host, "AddMap", typeof(int), "Select", false);
#else
                    info = Find("PhotoBGData");
                    var host = Find("BgMgr");
                    if (info == null || host == null) throw new TypeLoadException("PhotoBGData / BgMgr");
                    Patch(host, "ChangeBg", typeof(string), "Select", false);
                    Patch(host, "DeleteBg", null, "Release", false);
                    Patch(info, "Create", null, "Refresh", true);
#endif
                    installed = true;
                }
                catalog = venues;
                show = load;
                clear = remove;
                Refresh();
            }
            catch (Exception ex) { UnityEngine.Debug.LogWarning("[VenueCatalog] " + ex); }
        }

        public static void Detach()
        {
            catalog = null;
            show = null;
            clear = null;
        }

        static void Release() { if (clear != null) clear(); }
        static void Load(VenueCatalog.Entry entry)
        {
            catalog.Selected = entry.Key;
            show(entry.Layout);
        }

#if HS1
        static bool Select(int __0)
        {
            VenueCatalog.Entry entry;
            if (!rows.TryGetValue(__0, out entry)) { Release(); return true; }
            if (show == null) return false;
            var map = Find("Studio.Map");
            if (map != null)
            {
                var instance = Read(map, null, "Instance");
                var release = map.GetMethod("Release", Flags, null, Type.EmptyTypes, null);
                if (instance != null && release != null) release.Invoke(instance, null);
            }
            Load(entry);
            return false;
        }

        static void Register()
        {
            var instance = Read(info, null, "Instance");
            if (instance == null) return;
            var list = Read(info, instance, "dicMapLoadInfo") as IDictionary;
            if (list == null || list.Count == 0) return;
            var type = list.GetType().GetGenericArguments()[1];
            foreach (var item in catalog.Entries)
            {
                if (list.Contains(item.Id))
                {
                    object previous;
                    if (!owned.TryGetValue(item.Id, out previous) || previous != list[item.Id])
                        rows.Remove(item.Id);
                    continue;
                }
                var row = Activator.CreateInstance(type, true);
                if (!Write(row, "name", item.Title)) throw new MissingFieldException(type.Name, "name");
                Write(row, "no", item.Id);
                list.Add(item.Id, row);
                owned[item.Id] = row;
                rows[item.Id] = item;
            }
        }
#else
        static bool Select(object __instance, string __0)
        {
            VenueCatalog.Entry entry;
            if (__0 == null || !rows.TryGetValue(__0, out entry)) { Release(); return true; }
            if (show == null) return false;
            __instance.GetType().GetMethod("DeleteBg", Flags, null, Type.EmptyTypes, null).Invoke(__instance, null);
            Load(entry);
            Write(__instance, "m_strBGName", __0);
            return false;
        }

        static void Register()
        {
            var groups = (Read(info, null, "category_list_") ?? Read(info, null, "category_list")) as IDictionary;
            var all = Read(info, null, "bg_data_") as IList;
            if (groups == null || groups.Count == 0) return;
            var index = new Dictionary<string, object>();
            IList list = null;
            string category = null;
            foreach (DictionaryEntry group in groups)
            {
                var data = group.Value as IList;
                if (data == null || data.Count == 0) continue;
                if (list == null) { list = data; category = (string)group.Key; }
                foreach (var row in data)
                {
                    index["#" + Read(info, row, "id")] = row;
                    index["@" + Read(info, row, "create_prefab_name")] = row;
                }
            }
            if (list == null) return;
            foreach (var item in catalog.Entries)
            {
                object previous, row;
                if (index.TryGetValue("#" + item.Id, out row) || index.TryGetValue("@" + item.Title, out row))
                {
                    if (!owned.TryGetValue(item.Title, out previous) || previous != row) rows.Remove(item.Title);
                    continue;
                }
                row = Activator.CreateInstance(info, true);
                if (!Write(row, "name", item.Title) || !Write(row, "id", item.Id) ||
                    !Write(row, "category", category) || !Write(row, "create_prefab_name", item.Title))
                    throw new MissingFieldException("PhotoBGData row");
                list.Add(row);
                if (all != null && all != list) all.Add(row);
                owned[item.Title] = row;
                rows[item.Title] = item;
            }
        }
#endif
        public static void Refresh()
        {
            if (catalog == null) return;
            try { Register(); }
            catch (Exception ex) { UnityEngine.Debug.LogWarning("[VenueCatalog] " + ex); Detach(); }
        }
    }
#endif
}
