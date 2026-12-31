// Standalone smoke test against the actual catalog assembly in an isolated installation.
using System;
using System.IO;
using System.Reflection;

public static class TestCatalog
{
    static void Check(bool ok) { if (!ok) throw new Exception("Unexpected venue selection"); }

    public static void Main(string[] args)
    {
        var type = Assembly.LoadFrom(args[0]).GetType("Potion.Boxing.VenueCatalog", true);
        var catalog = Activator.CreateInstance(type, true);
        var selected = type.GetField("Selected");
        string root = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N"));
        Func<string> directory = () => (string)type.GetMethod("DirectoryFor").Invoke(catalog, new object[] { root });
        Action<int> cycle = step => type.GetMethod("Cycle").Invoke(catalog, new object[] { root, step });
        Check(directory() == root);
        cycle(1);
        Check(directory() == root);
        foreach (var name in new[] { "West", "East", "Incomplete" })
        {
            string path = Path.Combine(Path.Combine(root, "Venues"), name);
            Directory.CreateDirectory(path);
            foreach (var map in new[] { "Arena", "Training", "WeighIn" })
            {
                if (name == "Incomplete" && map == "Training") continue;
                File.WriteAllText(Path.Combine(path, map + ".skymap"), name);
            }
        }
        cycle(1);
        Check(Path.GetFileName(directory()) == "East");
        cycle(1);
        Check(Path.GetFileName(directory()) == "West");
        cycle(1);
        Check(directory() == root);
        cycle(-1);
        Check(Path.GetFileName(directory()) == "West");
        selected.SetValue(catalog, "../Outside");
        try { directory(); throw new Exception("Accepted invalid scene key"); }
        catch (TargetInvocationException e) { Check(e.InnerException is IOException); }
        Directory.Delete(root, true);
        Console.WriteLine("Catalog PASS " + args[0]);
    }
}
