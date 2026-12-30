using System.Numerics;
using System.IO.Compression;
using System.Text.Json;
using System.Text;
using Lumina.Data;
using Lumina.Data.Files;
using SkylineLive;

static void Check(bool condition, string msg)
{
    if (!condition) throw new InvalidDataException(msg);
}
static string Name(byte[] bytes, uint start) =>
    Encoding.ASCII.GetString(bytes, (int)start, Array.IndexOf(bytes, (byte)0, (int)start) - (int)start);

foreach (string title in new[] { "Main", "West", "East" })
{
    using var zip = ZipFile.OpenRead(Path.Combine(args[0], $"SkylineLive-{title}.pmp"));
    byte[] Read(string key)
    {
        using var src = zip.GetEntry(key)!.Open();
        using var dst = new MemoryStream();
        src.CopyTo(dst);
        return dst.ToArray();
    }
    var files = JsonDocument.Parse(Read("default_mod.json")).RootElement.GetProperty("Files")
        .EnumerateObject().ToDictionary(p => p.Name, p => p.Value.GetString()!);
    foreach (var item in zip.Entries.Where(e => e.Name.StartsWith("group_")))
        foreach (var p in JsonDocument.Parse(Read(item.Name)).RootElement.GetProperty("Options")[0].GetProperty("Files").EnumerateObject())
            files.Add(p.Name, p.Value.GetString()!);
    T Parse<T>(string path) where T : FileResource, new()
    {
        var bytes = Read(files[path]);
        using var r = new LuminaBinaryReader(bytes);
        var f = new T();
        typeof(FileResource).GetProperty("Reader")!.SetValue(f, r);
        typeof(FileResource).GetProperty("Data")!.SetValue(f, bytes);
        f.LoadFile();
        if (f is MdlFile m)
        {
            Check(m.FileHeader.VertexOffset[0] == r.BaseStream.Position, path);
            Check(m.Lods[0].IndexDataOffset + m.Lods[0].IndexBufferSize == bytes.Length, path);
        }
        return f;
    }
    var models = files.Keys.Where(p => p.EndsWith(".mdl")).ToList();
    Check(models.Count == 4, title);
    foreach (string model in models)
    {
        var m = Parse<MdlFile>(model);
        var dir = model.Split("/model/")[0];
        var first = Name(m.Strings, m.MaterialNameOffsets[0]);
        Check(first.EndsWith(files[model] == "live/stage.mdl" ? "_live_" + title.ToLowerInvariant() + ".mtrl" : "_skyrod.mtrl"), first);
        foreach (var offset in m.MaterialNameOffsets)
        {
            var mat = Parse<MtrlFile>(dir + "/material/v0001" + Name(m.Strings, offset));
            foreach (var sampler in mat.Samplers)
            {
                var tex = Parse<TexFile>(Name(mat.Strings, mat.TextureOffsets[sampler.TextureIndex].Offset));
                Check(tex.ImageData.Length == tex.Header.Width * tex.Header.Height * 4, model);
            }
        }
    }
    Console.WriteLine($"PASS Lumina {title}: 4 models and material/texture bindings");
}

var normals = new[] { Vector3.UnitX, -Vector3.UnitZ, -Vector3.UnitX, Vector3.UnitZ };
int cases = 0;
foreach (var center in new[] { 0f, -2.85f, 1.12f, 2.83f })
    for (int side = 0; side < 4; side++)
        for (int tier = 0; tier < 4; tier++)
        {
            var ring = new Ring();
            ring.Step([], 1f / 60);
            var rest = ring.Rods.ToArray();
            var n = normals[side];
            var tangent = side % 2 == 0 ? Vector3.UnitZ : Vector3.UnitX;
            var point = n * (Ring.Edge - .03f) + Vector3.UnitY * (.4f + .3f * tier) + tangent * center;
            ring.Step([new Body(point, .1f)], 1f / 60);
            Check(ring.Touching == 1, "contact count");
            int start = side * 18 + tier * 3;
            Check(rest[start].A == ring.Rods[start].A && rest[start + 2].B == ring.Rods[start + 2].B, "post");
            Check(ring.Rods[start].B == ring.Rods[start + 1].A && ring.Rods[start + 1].B == ring.Rods[start + 2].A, "joint");
            Check(Math.Abs(Vector3.Dot(ring.Rods[start + 1].A - point, n) - .12f) < .00001f, "clearance");
            for (int i = 0; i < 72; i++)
            {
                var r = ring.Rods[i];
                if (i / 18 != side || (i % 18 < 12 && i % 18 / 3 != tier)) Check(r == rest[i], "isolation");
                var q = Quaternion.CreateFromYawPitchRoll(.73f, -.27f, .1f);
                foreach (float factor in new[] { .1f, 1f, 10f })
                {
                    var origin = new Vector3(-15, 1, 26);
                    var t = r.Transform(origin, q, new Vector3(factor));
                    Vector3 end = t.Position + Vector3.Transform(Vector3.UnitY * t.Scale.Y * .5f, t.Rotation);
                    Check(Vector3.Distance(end, origin + Vector3.Transform(r.B * factor, q)) < .005f * factor + .00001f, "rod transform");
                }
            }
            for (int i = 0; i < 50; i++) ring.Step([], 1f / 60);
            Check(rest.SequenceEqual(ring.Rods), "release");
            cases++;
        }
var scene = new Ring();
var frames = new List<float[][]>();
for (int i = 0; i < 120; i++)
{
    float depth = 2.78f + .36f * Math.Min(1, i / 40f);
    Body[] pose = i < 70 ? [new(new(depth,.4f,.5f),.07f),new(new(depth,.7f,.4f),.1f),
        new(new(depth,1,.35f),.14f),new(new(depth,1.3f,.3f),.16f)] : [];
    scene.Step(pose, 1f / 60);
    if (i == 50) Check(scene.Touching == 4, "all tiers");
    frames.Add(scene.Rods.Select(r => new float[] { r.Id, r.A.X, r.A.Y, r.A.Z, r.B.X, r.B.Y, r.B.Z, r.Width }).ToArray());
}
Check(scene.Touching == 0, "release all");
if (args.Length > 1) File.WriteAllText(args[1], JsonSerializer.Serialize(frames));
Console.WriteLine($"PASS {cases} contacts, isolation, post anchors, rotated/scaled rods, release, 120 frames");

Lifecycle.Run();
