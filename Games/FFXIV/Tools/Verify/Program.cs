using System.IO.Compression;
using System.Text;
using System.Text.Json;
using Lumina.Data;
using Lumina.Data.Files;

static void Check(bool ok, string message)
{
    if (!ok) throw new InvalidDataException(message);
}

static string NameAt(byte[] buf, uint start)
{
    int i = checked((int)start);
    return Encoding.ASCII.GetString(buf, i, Array.IndexOf(buf, (byte)0, i) - i);
}

var paths = new HashSet<string>();
bool probe = args.Contains("--probe");
bool housing = probe || args.Contains("--housing");
foreach (var title in probe ? new[] { "Housing-0756-Test" } : new[] { "Arena", "Training", "WeighIn" })
{
    string labelPrefix = housing && !probe ? "Housing-" : "";
    using var zip = ZipFile.OpenRead($"Games/FFXIV/Builds/SkylineBoxing-FFXIV-{labelPrefix}{title}.pmp");
    byte[] Read(string name)
    {
        using var src = zip.GetEntry(name)!.Open();
        using var dst = new MemoryStream();
        src.CopyTo(dst);
        return dst.ToArray();
    }

    var source = JsonDocument.Parse(Read("SkylineSource.json")).RootElement;
    var map = JsonDocument.Parse(Read("default_mod.json")).RootElement.GetProperty("Files");
    var files = map.EnumerateObject().ToDictionary(p => p.Name, p => p.Value.GetString()!);
    var seen = new HashSet<string>();
    T Load<T>(string path) where T : FileResource, new()
    {
        var raw = Read(files[path]);
        var file = new T();
        using var reader = new LuminaBinaryReader(raw);
        typeof(FileResource).GetProperty("Reader")!.SetValue(file, reader);
        typeof(FileResource).GetProperty("Data")!.SetValue(file, raw);
        file.LoadFile();
        if (file is MdlFile mdl)
        {
            Check(reader.BaseStream.Position == mdl.FileHeader.VertexOffset[0], path);
            Check(mdl.Lods[0].IndexDataOffset + mdl.Lods[0].IndexBufferSize == raw.Length, path);
        }
        if (file is MtrlFile) Check(reader.BaseStream.Position == raw.Length, path);
        seen.Add(path);
        return file;
    }

    int body = housing ? 0 : source.GetProperty("body").GetInt32();
    string slot = title switch { "Training" => "0758", "WeighIn" => "0759", _ => "0756" };
    string dir = housing ? $"bgcommon/hou/indoor/general/{slot}" : $"chara/weapon/w9001/obj/body/b{body:D4}";
    string target = housing ? $"{dir}/bgparts/fun_b0_m{slot}.mdl" : $"{dir}/model/w9001b{body:D4}.mdl";
    if (housing)
    {
        Check(source.GetProperty("housingModel").GetString() == target, "housing target");
        Check(files.Keys.All(k => k.StartsWith(dir + "/")), "external dependency");
        if (probe) Check(zip.Entries.All(e => !e.FullName.StartsWith("group_")), "unexpected groups");
    }
    var poses = source.GetProperty("ropeOptions").EnumerateArray().Select(x => x.GetString()).ToArray();
    Check(poses.Length == (title == "Arena" ? 6 : title == "Training" ? 13 : 0), "pose count");
    var variants = new List<string>();
    if (poses.Length == 0)
        variants.Add(files[target]);
    else
    {
        var group = JsonDocument.Parse(Read("group_001_rope_pose.json")).RootElement;
        Check(group.GetProperty("Type").GetString() == "Single" && group.GetProperty("DefaultSettings").GetInt32() == 0,
            "single select group");
        Check(!files.ContainsKey(target), "duplicate default");
        foreach (var opt in group.GetProperty("Options").EnumerateArray())
        {
            Check(opt.GetProperty("Name").GetString() == poses[variants.Count], "option name");
            variants.Add(opt.GetProperty("Files").GetProperty(target).GetString()!);
        }
        Check(variants.Distinct().Count() == poses.Length && variants.Count == poses.Length, "missing model");
    }
    if (title == "Arena")
    {
        var dim = JsonDocument.Parse(Read("group_004_ring_only.json")).RootElement;
        var states = dim.GetProperty("Options");
        Check(dim.GetProperty("Type").GetString() == "Single" && dim.GetProperty("DefaultSettings").GetInt32() == 0
              && states.GetArrayLength() == 2, "blackout options");
        foreach (var normal in states[0].GetProperty("Files").EnumerateObject())
        {
            var key = normal.Name;
            Check(files.TryAdd(key, normal.Value.GetString()!), "duplicate blackout resource");
            var original = Load<TexFile>(key);
            files[key] = states[1].GetProperty("Files").GetProperty(key).GetString()!;
            var dark = Load<TexFile>(key);
            Check(original.Header.Width == dark.Header.Width && original.Header.Height == dark.Header.Height &&
                  dark.ImageData.Length == original.ImageData.Length, "blackout texture");
            files[key] = normal.Value.GetString()!;
        }
        foreach (var (index, label, count, width, height) in new[] {
            (2,"lighting",5,2048,1024), (3,"screens",4,768,432) })
        {
            string key = $"{dir}/texture/{label}.tex";
            var group = JsonDocument.Parse(Read($"group_{index:D3}_{label}.json")).RootElement;
            int selected = housing && label == "screens" ? 1 : 0;
            Check(group.GetProperty("Type").GetString() == "Single" &&
                  group.GetProperty("DefaultSettings").GetInt32() == selected && !files.ContainsKey(key), label);
            var options = group.GetProperty("Options");
            Check(options.GetArrayLength() == count, label);
            var entries = new HashSet<string>();
            foreach (var option in options.EnumerateArray())
            {
                var bindings = option.GetProperty("Files");
                string entry = bindings.GetProperty(key).GetString()!;
                Check(bindings.EnumerateObject().Count() == 1 && entries.Add(entry), entry);
                files[key] = entry;
                var tex = Load<TexFile>(key);
                Check(tex.Header.Width == width && tex.Header.Height == height &&
                      tex.ImageData.Length == width * height * 4, entry);
            }
            files[key] = options[selected].GetProperty("Files").GetProperty(key).GetString()!;
            Console.WriteLine($"{label}: {entries.Count} independent options");
        }
    }
    foreach (var variant in variants)
    {
        files[target] = variant;
        seen.Clear();
        var model = Load<MdlFile>(target);
        Check(model.Meshes.Length == source.GetProperty("meshes").GetInt32(), title);
        Check(model.MaterialNameOffsets.Length <= 10, "material slots");
        Check(model.Lods[0].MeshCount == model.Meshes.Length, "LOD");
        long triangles = 0;
        foreach (var mesh in model.Meshes)
        {
            Check(mesh.BoneTableIndex == 255 && mesh.VertexBufferStride[0] == 40, "rigid stream");
            Check(mesh.MaterialIndex < model.MaterialNameOffsets.Length, "material");
            Check(mesh.StartIndex + mesh.IndexCount <= model.Lods[0].IndexBufferSize / 2, "indices");
            Check(mesh.VertexBufferOffset[0] + mesh.VertexCount * mesh.VertexBufferStride[0]
                  <= model.Lods[0].VertexBufferSize, "vertices");
            triangles += mesh.IndexCount / 3;
        }
        Check(triangles == source.GetProperty("triangles").GetInt32(), title);
        foreach (var offset in model.MaterialNameOffsets)
        {
            string path = (housing ? "" : dir + "/material/v0001") + NameAt(model.Strings, offset);
            var mat = Load<MtrlFile>(path);
            Check(NameAt(mat.Strings, mat.FileHeader.ShaderPackageNameOffset) == "bg.shpk", path);
            foreach (var sampler in mat.Samplers)
            {
                string key = NameAt(mat.Strings, mat.TextureOffsets[sampler.TextureIndex].Offset);
                if (seen.Contains(key)) continue;
                var tex = Load<TexFile>(key);
                Check(tex.ImageData.Length == tex.Header.Width * tex.Header.Height * 4, key);
            }
        }
        Check(seen.Count == files.Count && !paths.Overlaps(seen), title);
        Console.WriteLine($"{title} {variant}: {triangles} triangles, {seen.Count} resources");
    }
    paths.UnionWith(seen);
}
