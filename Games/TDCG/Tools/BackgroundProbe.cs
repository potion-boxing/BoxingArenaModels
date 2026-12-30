// Diagnostic only. Build alongside PackBackground.cs with /main:BackgroundProbe.
// Input: the standalone Skyline ZIP with layered PSDs. No game assets are copied.
using System;
using System.IO;
using System.IO.Compression;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using TAHCompact;
using TDCG;

class BackgroundProbe
{
    const string Model = "data/bgmodel/Yuki_ASA.tso";
    const string Slot = "N864SKYC_Z00";

    static byte[] Read(ZipArchive zip, string path)
    {
        using (var src = zip.GetEntry(path).Open())
        using (var dst = new MemoryStream())
        {
            src.CopyTo(dst);
            return dst.ToArray();
        }
    }

    static Dictionary<string, byte[]> Entries(byte[] bytes)
    {
        var result = new Dictionary<string, byte[]>();
        using (var file = new TAHFile(new MemoryStream(bytes)))
        {
            file.LoadEntries();
            foreach (var e in file.EntrySet.Entries)
                result.Add(e.FileName, file.LoadContent(file.Reader, e).Data);
        }
        return result;
    }

    static void Put(ZipArchive zip, string name, byte[] bytes)
    {
        using (var s = zip.CreateEntry(name, CompressionLevel.NoCompression).Open())
            s.Write(bytes, 0, bytes.Length);
    }

    static void Main(string[] args)
    {
        if (args.Length != 2) throw new ArgumentException("BackgroundProbe input.zip new-probe.zip");
        const string arenaPath = "arcs/SkylineBoxing_Arena.tah";
        const string controlPath = "arcs/SkylineDiagnostic_Snow.tah";
        using (var source = ZipFile.OpenRead(args[0]))
        {
            var arena = Read(source, arenaPath);
            var original = Entries(arena)["script/backgrounds/N861SKYA_Z00.tbn"];
            const string before = "data/bgmodel/SKYBOXA1.tso";
            if (!original.SequenceEqual(SkylineScript.Compile(before)) || Model.Length != before.Length)
                throw new InvalidDataException("Different script layout");
            var reader = new TBNFile();
            reader.Load(new MemoryStream(original));
            var address = reader.GetStringDictionary().Single(pair => pair.Value == before).Key;
            var script = (byte[])original.Clone();
            Encoding.ASCII.GetBytes(Model).CopyTo(script, checked((int)address * 4));
            var check = new TBNFile();
            check.Load(new MemoryStream(script));
            if (check.GetStringDictionary()[address] != Model) throw new InvalidDataException("Reference");
            var icon = Entries(Read(source, "arcs/SkylineBoxing_WeighIn.tah"))["data/icon/backgrounds/N863SKYW_Z00.psd"];
            if (icon[13] != 4) throw new InvalidDataException("Layered icons required");
            var entries = new Dictionary<string, byte[]> {
                {"script/backgrounds/"+Slot+".tbn",script},
                {"data/icon/backgrounds/"+Slot+".psd",icon}
            };
            var w = new TAHWriter();
            foreach (var key in entries.Keys) w.Add(key);
            w.Data = key => entries[key];
            byte[] control;
            using (var buffer = new MemoryStream())
            {
                if (!w.Write(buffer)) throw new IOException("TAH");
                control = buffer.ToArray();
            }
            var back = Entries(control);
            if (back.Count != 2 || entries.Any(p => !back[p.Key].SequenceEqual(p.Value)))
                throw new InvalidDataException("Control round trip");
            const string guide = @"# XP5 background diagnostic

Close XP5. Move all previous SkylineBoxing and SkylineDiagnostic TAHs out of arcs.
Restart and check whether the three blank slots disappear. Confirm that the
normal daytime snow scene works, then close the game again.

Place both supplied TAHs directly in arcs next to base.tah. Restart XP5.
Start from a different working background before each test.

- Weigh-in photo wall icon (control) should show the game's daytime snow scene.
- Ring icon (Arena) should show the boxing arena.

Please report which icons appear and what each click shows. If the icons
are blank, try each TAH separately to identify its slot. Remove both test
TAHs after testing. Do not remove or replace any built-in game files.";
            using (var dest = ZipFile.Open(args[1], ZipArchiveMode.Create))
            {
                Put(dest, arenaPath, arena);
                Put(dest, controlPath, control);
                Put(dest, "README.md", Encoding.UTF8.GetBytes(guide));
                foreach (var path in new[] { "SkylineBoxing-XP5-LICENSE.txt", "SkylineBoxing-XP5-Sources/Skyline_Arena.json", "SkylineBoxing-XP5-Sources/Skyline_WeighIn.json" })
                    Put(dest, path, Read(source, path));
            }
            using (var verify = ZipFile.OpenRead(args[1]))
                if (!Read(verify, arenaPath).SequenceEqual(arena) || !Read(verify, controlPath).SequenceEqual(control))
                    throw new InvalidDataException("ZIP");
            Console.WriteLine("Verified Arena and control, no bundled snow model.");
        }
    }
}
