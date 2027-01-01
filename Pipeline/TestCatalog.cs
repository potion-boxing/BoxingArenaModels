// Compile this console fixture separately. Run once per built catalog DLL.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.CompilerServices;

namespace Studio
{
    public class Info
    {
        public static Info Instance = new Info();
        public class MapLoadInfo { public string name; public int no; }
        public Dictionary<int, MapLoadInfo> dicMapLoadInfo = new Dictionary<int, MapLoadInfo>
        {
            { 1, new MapLoadInfo { name = "Base" } }, { 20005, new MapLoadInfo { name = "Foreign" } }
        };
    }

    public class Studio
    {
        public int stock;
        [MethodImpl(MethodImplOptions.NoInlining)]
        public void AddMap(int id) { stock++; }
    }
}

public class PhotoBGData
{
    public string category, name, id, create_prefab_name;
    public static Dictionary<string, List<PhotoBGData>> category_list = new Dictionary<string, List<PhotoBGData>>();
    [MethodImpl(MethodImplOptions.NoInlining)]
    public static void Create()
    {
        category_list["Studio"] = new List<PhotoBGData> {
            new PhotoBGData { category = "Studio", id = "931726", create_prefab_name = "Foreign" }
        };
    }
}
public class BgMgr
{
    public string m_strBGName;
    public int stock, deletes;
    [MethodImpl(MethodImplOptions.NoInlining)]
    public void ChangeBg(string prefab) { stock++; }
    [MethodImpl(MethodImplOptions.NoInlining)]
    public void DeleteBg() { deletes++; }
}

public static class TestCatalog
{
    static void Check(bool ok) { if (!ok) throw new Exception("Unexpected venue selection"); }
    public static void Main(string[] args)
    {
        var assembly = Assembly.LoadFrom(args[0]);
        var type = assembly.GetType("Potion.Boxing.VenueCatalog", true);
        var catalog = Activator.CreateInstance(type, true);
        var selected = type.GetField("Selected");
        string root = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N"));
        Func<string> directory = () => (string)type.GetMethod("DirectoryFor").Invoke(catalog, new object[] { root });
        Check(directory() == root);
        int slot = 0;
        foreach (var name in new[] { "West", "East", "Incomplete" })
        {
            string path = Path.Combine(Path.Combine(root, "Venues"), name);
            Directory.CreateDirectory(path);
            File.WriteAllText(Path.Combine(path, "slot.txt"), (++slot).ToString());
            foreach (var map in new[] { "Arena", "Training", "WeighIn" })
            {
                if (name == "Incomplete" && map == "Training") continue;
                File.WriteAllText(Path.Combine(path, map + ".skymap"), name);
            }
        }
        bool hs = args[0].Contains("HS1");
        type.GetMethod("Scan").Invoke(catalog, new object[] { root });
        var entries = (IList)type.GetField("Entries").GetValue(catalog);
        Check(entries.Count == (hs ? 9 : 15));
        var picker = assembly.GetType("Potion.Boxing.NativePicker");
        if (picker != null)
        {
            Assembly.LoadFrom(args[1]);
            string last = "";
            Action<string> show = layout => last = selected.GetValue(catalog) + "/" + layout;
            Action clear = () => last = "";
            picker.GetMethod("Install").Invoke(null, new object[] { catalog, root, show, clear });
            PhotoBGData.Create();
            picker.GetMethod("Refresh").Invoke(null, null);
            if (hs)
            {
                var host = new Studio.Studio();
                var maps = Studio.Info.Instance.dicMapLoadInfo;
                Check(maps.Count == 10 && maps[20005].name == "Foreign");
                host.AddMap(20011);
                Check(last == "East/Training" && host.stock == 0);
                host.AddMap(20007);
                Check(last == "West/WeighIn");
                host.AddMap(20000);
                Check(last == "/Arena" && directory() == root);
                host.AddMap(20005);
                Check(last == "" && host.stock == 1);
            }
            else
            {
                var host = new BgMgr();
                Check(PhotoBGData.category_list["Studio"].Count == 15);
                host.ChangeBg("East - Training");
                Check(last == "East/Training" && host.stock == 0);
                host.ChangeBg("West - Ring");
                Check(last == "West/Ring");
                host.ChangeBg("Skyline Boxing - Arena");
                Check(last == "/Arena" && directory() == root);
                host.ChangeBg("Foreign");
                Check(last == "" && host.stock == 1);
                PhotoBGData.Create();
                Check(PhotoBGData.category_list["Studio"].Count == 15);
            }
        }
        selected.SetValue(catalog, "../Outside");
        try { directory(); throw new Exception("Accepted invalid scene key"); }
        catch (TargetInvocationException e) { Check(e.InnerException is IOException); }
        Directory.Delete(root, true);
        Console.WriteLine("Catalog PASS " + args[0]);
    }
}
