// Compile against TDCGExplorer's TAHCompact and TBNFile sources (see README).
using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using TAHCompact;
using TDCG;

class PackBackground
{
    static int Main(string[] args)
    {
        try { Pack(args); return 0; }
        catch (Exception ex) { Console.Error.WriteLine(ex.Message); return 1; }
    }

    static void Pack(string[] args)
    {
        if (args.Length != 3)
            throw new ArgumentException("PackBackground Skyline_Arena.tso new-output.tah icon.psd");
        var ids = new Dictionary<string, string> { { "Skyline_ArenaNight", "SKYBOXN1" }, { "Skyline_Arena", "SKYBOXA1" }, { "Skyline_Training", "SKYBOXT1" }, { "Skyline_WeighIn", "SKYBOXW1" }, { "Skyline_Probe", "SKYBOXP1" }, { "Skyline_Color", "SKYBOXC1" } };
        string stem = Path.GetFileNameWithoutExtension(args[0]);
        // Follow the NnnnXXXX_Z00 menu convention without changing model paths.
        var slots = new Dictionary<string, string> {
            {"SKYBOXN1","N864SKYN_Z00"}, {"SKYBOXA1","N861SKYA_Z00"}, {"SKYBOXT1","N862SKYT_Z00"}, {"SKYBOXW1","N863SKYW_Z00"},
            {"SKYBOXP1","N865SKYP_Z00"}, {"SKYBOXC1","N866SKYC_Z00"}
        };
        for (int i = 1; i <= 17; i++)
        {
            string code = "SKYRP" + i.ToString("D3");
            ids.Add("Skyline_Pose" + i.ToString("D2"), code);
            slots.Add(code, "N" + (870 + i) + "SKYR_Z00");
        }
        string key = ids[stem];
        string slot = slots[key];
        var data = new Dictionary<string, byte[]>(StringComparer.OrdinalIgnoreCase);
        var icon = File.ReadAllBytes(args[2]);
        // Validate the exact raw, single-layer layout emitted by backgrounds.py.
        const int plane = 128 * 128;
        const int layerStart = 122;
        const int composite = layerStart + 4 * (plane + 2) + 6;
        if (icon.Length != composite + 4 * plane ||
            Encoding.ASCII.GetString(icon, 0, 4) != "8BPS" ||
            BitConverter.ToString(icon, 12, 14) != "00-04-00-00-00-80-00-00-00-80-00-08-00-03" ||
            icon[42] != 255 || icon[43] != 255 ||
            Encoding.ASCII.GetString(icon, 111, 10) != "background" ||
            icon.Skip(composite + 3 * plane).Any(b => b != 255))
            throw new InvalidDataException("Expected 128x128 RGBA PSD with a background layer");
        string model = "data/bgmodel/" + key + ".tso";
        data.Add("script/backgrounds/" + slot + ".tbn", SkylineScript.Compile(model));
        data.Add("data/icon/backgrounds/" + slot + ".psd", icon);
        byte[] tso = File.ReadAllBytes(args[0]);
        if (Encoding.ASCII.GetString(tso, 0, 4) != "TSO1") throw new InvalidDataException("Expected TSO1");
        data.Add(model, tso);
        var writer = new TAHWriter();
        foreach (string path in data.Keys) writer.Add(path);
        writer.Data = delegate (string path) { return data[path]; };
        using (var stream = new FileStream(args[1], FileMode.CreateNew, FileAccess.ReadWrite))
            if (!writer.Write(stream)) throw new IOException("Writer failed");
        using (var file = new TAHFile(args[1]))
        {
            file.LoadEntries();
            if (file.Header.Version != writer.Version) throw new IOException("Version mismatch");
            if (file.EntrySet.Count != data.Count) throw new IOException("Entry count mismatch");
            foreach (var e in file.EntrySet.Entries)
            {
                if (!data[e.FileName].SequenceEqual(file.LoadContent(file.Reader, e).Data))
                    throw new IOException("Round trip failed for " + e.FileName);
                data.Remove(e.FileName);
            }
            if (data.Count != 0) throw new IOException("Missing entries");
        }
        Console.WriteLine("TAH round trip OK " + args[1] + " " + model);
    }
}

// Original single-model TBN emitter. Host calls and register roles are
// inferred from XP-format conventions and still need testing in the game.
static class SkylineScript
{
    const uint Always = 7u << 7;
    const uint Pointer = 1, Int = 2, Float = 3, PC = 7;
    const uint StageHandle = 0x80000098;

    sealed class Program
    {
        readonly List<uint> words = new List<uint>();
        public int Position { get { return words.Count; } }
        public void Emit(params uint[] data) { words.AddRange(data); }
        public void Patch(int offset, int value) { words[offset] = checked((uint)value); }

        public void Literal(uint bank, uint register, uint value)
        {
            Emit(0x10050 | Always | (bank << 10) | (register << 13), value);
        }
        public void Native(uint group, uint function)
        {
            Emit((group << 26) | (function << 16) | Always | 0x10);
        }
        public void Stage(uint operation)
        {
            // Integer argument zero is the host's background object.
            Literal(Pointer, 5, StageHandle);
            Emit((5u << 16) | (Int << 10) | Always | 0x20);
            Native(5, operation);
        }
        public void Text(string text)
        {
            byte[] bytes = Encoding.ASCII.GetBytes(text + "\0");
            Array.Resize(ref bytes, (bytes.Length + 3) & ~3);
            for (int i = 0; i < bytes.Length; i += 4) Emit(BitConverter.ToUInt32(bytes, i));
        }
        public byte[] Finish()
        {
            Patch(2, Position);
            using (var stream = new MemoryStream())
            using (var writer = new BinaryWriter(stream))
            {
                foreach (uint word in words) writer.Write(word);
                return stream.ToArray();
            }
        }
    }

    public static byte[] Compile(string model)
    {
        if (!BitConverter.IsLittleEndian || !Regex.IsMatch(model, @"^data/bgmodel/(?:SKYBOX[ANTWPC]1|SKYRP0(?:0[1-9]|1[0-7]))\.tso$"))
            throw new InvalidDataException("Invalid model for Skyline TBN");
        var p = new Program();
        p.Emit(0x42424242, 0x3f800000, 0, 1, 8, 0, 0, 0, 9);
        p.Emit(0x10051 | Always, 0); // return sentinel
        int jump = p.Position;
        p.Literal(PC, 0, 0);
        p.Emit(new uint[256]); // reserved area
        p.Patch(jump + 1, p.Position);
        int path = p.Position;
        p.Literal(Pointer, 0, 0);
        p.Native(3, 1); // request TSO
        p.Emit(0x10000 | (Int << 10) | Always); // save model handle
        p.Emit(0x20001 | (Int << 10) | Always); // restore as argument one
        p.Stage(7); // attach model
        p.Literal(Int, 1, 0);
        p.Stage(8); // no animation
        p.Literal(Float, 0, 0);
        p.Stage(6); // initial time
        p.Literal(Float, 0, 0x3f800000);
        p.Stage(18); // full opacity
        p.Literal(Int, 1, 1);
        p.Stage(17); // enable
        p.Emit(0x10001 | (PC << 10) | Always); // return, no polling loop
        p.Emit(0, 0);
        int address = p.Position;
        p.Patch(path + 1, address);
        p.Text(model);
        p.Text("potion-boxing/BoxingArenaModels");
        p.Emit(0, 0);
        byte[] result = p.Finish();
        var reader = new TBNFile();
        reader.Load(new MemoryStream(result));
        var strings = reader.GetStringDictionary();
        if (!strings.ContainsKey((uint)address) || strings[(uint)address] != model ||
            strings.Values.Count(s => s.EndsWith(".tso", StringComparison.OrdinalIgnoreCase)) != 1)
            throw new InvalidDataException("TBN reader could not resolve model");
        return result;
    }
}
