using SkylineLive;
using System;
using System.Numerics;
using SkylineBoards;

Lifecycle.Run();
if (!Arena.Candidate(@"D:\mods\poses\FUN_B0_M0756.MDL"u8)
    || !Arena.Matches("files\\SKYLINE_00.MTRL\0"u8)
    || !Arena.Candidate("|collection|fun_b0_m0756.mdl\0padding"u8)
    || !Arena.Matches("|collection|skyline_00.mtrl"u8)
    || Arena.Matches("other_skyline_00.mtrl"u8)
    || Arena.Candidate("other_fun_b0_m0756.mdl"u8))
    throw new Exception("redirected model or material name");
Vector2[] q = [new(.1f,.1f), new(.8f,.2f), new(.8f,.8f), new(.1f,.9f)];
if (!Layout.Valid(q)) throw new Exception("perspective panel");
(q[1], q[2]) = (q[2], q[1]);
if (Layout.Valid(q)) throw new Exception("self intersection");
q[1] = q[0];
if (Layout.Valid(q)) throw new Exception("duplicate");
foreach (var size in new Vector2[] { new(1920,1080), new(3440,1440), new(1280,1024) })
{
    var uv = Layout.Crop(size);
    var visible = size * (Vector2.One - 2 * uv);
    if (Math.Abs(visible.X / visible.Y - 16f/9) > .0001f || Math.Min(uv.X, uv.Y) != 0)
        throw new Exception("viewport crop");
}
Console.WriteLine("PASS board geometry and centred crops");

var arena = new Arena(Vector3.Zero, Quaternion.Identity, Vector3.One);
if (Arena.Candidate("fun_b0_m0758.mdl"u8) || Arena.Matches("generic.mtrl"u8)
    || new Arena(Vector3.Zero, Quaternion.Identity, Vector3.Zero).Valid)
    throw new Exception("unrelated model or invalid pose");
if (args.Length == 1)
{
    using var zip = System.IO.Compression.ZipFile.OpenRead(args[0]);
    using (var stream = zip.GetEntry("files/skyline_screens.mtrl")!.Open())
    {
        using var memory = new MemoryStream();
        stream.CopyTo(memory);
        var material = memory.ToArray();
        if (material[12] != 3 || !material.AsSpan(32).StartsWith("bgcommon/hou/indoor/general/0756/texture/screens.tex\0"u8))
            throw new Exception("screen material diffuse path");
    }
    for (int option = 0; option < 4; option++)
    {
        using var tex = zip.GetEntry($"screens/{option}.tex")!.Open();
        var header = new byte[80];
        tex.ReadExactly(header);
        if (BitConverter.ToUInt32(header, 4) != 0x1450 || BitConverter.ToUInt16(header, 8) != 768 ||
            BitConverter.ToUInt16(header, 10) != 432 || header[14] != 1)
            throw new Exception("screen texture");
    }
    Console.WriteLine("PASS screen diffuse path and all four BGRA8 texture options");
    int poses = 0;
    foreach (var entry in zip.Entries)
    {
        if (!entry.FullName.StartsWith("poses/") || !entry.FullName.EndsWith(".mdl")) continue;
        using var data = new System.IO.MemoryStream();
        using var stream = entry.Open();
        stream.CopyTo(data);
        var bytes = data.ToArray();
        if (!Arena.Candidate(System.Text.Encoding.UTF8.GetBytes(entry.Name))) throw new Exception("model");
        int strings = 68 + BitConverter.ToInt32(bytes, 4);
        if (!Arena.ScreenLayout(bytes.AsSpan(strings, 384)) || Arena.ScreenLayout(bytes.AsSpan(strings, 32)))
            throw new Exception("screen material table");
        var invalid = bytes.AsSpan(strings, 384).ToArray();
        invalid[0] = 5;
        if (Arena.ScreenLayout(invalid)) throw new Exception("foreign model");
        int table = strings + 8;
        var first = bytes.AsSpan(table);
        if (!Arena.Matches(first[..first.IndexOf((byte)0)]) && !first[..first.IndexOf((byte)0)].EndsWith("/skyline_auto.mtrl"u8)) throw new Exception("material");
        int meshes = table + BitConverter.ToInt32(bytes, strings + 4) + 236;
        int screens = meshes + 36 * 3;
        if (BitConverter.ToUInt16(bytes, screens + 8) != 5) throw new Exception("screen slot");
        if (BitConverter.ToUInt16(bytes, screens) != 32) throw new Exception("panel mesh");
        int start = BitConverter.ToInt32(bytes, 16) + BitConverter.ToInt32(bytes, screens + 20);
        for (int i = 0; i < 32; i++)
        {
            int at = start + 40 * i;
            var actual = new Vector3(BitConverter.ToSingle(bytes, at), BitConverter.ToSingle(bytes, at + 4),
                                     BitConverter.ToSingle(bytes, at + 8));
            if (Vector3.Distance(actual, arena.Corner(i / 4, new[]{0,3,2,1}[i%4])) > .0001f)
                throw new Exception($"panel mismatch {i}");
        }
        poses++;
    }
    if (poses != 7) throw new Exception("poses");
    Console.WriteLine("PASS seven models, signatures and 224 corners");
}
var panels = new Vector2[8][];
for (int i = 0; i < 8; i++) panels[i] = new Vector2[4];
var offset = new Vector2(100, 50);
var viewport = new Vector2(1920, 1080);
foreach (float scale in new[] {.1f, 1, 3})
{
    var pose = new Arena(new(12, -7, 33), Quaternion.CreateFromYawPitchRoll(.5f,.2f,.1f), new(scale));
    for (int index = 0; index < 8; index++)
    {
        var center = (pose.Corner(index, 0) + pose.Corner(index, 2)) / 2;
        var up = Vector3.Normalize(pose.Corner(index, 0) - pose.Corner(index, 3));
        var right = Vector3.Normalize(pose.Corner(index, 1) - pose.Corner(index, 0));
        var eye = center + Vector3.Cross(right, up) * (10 * scale);
        bool Project(Vector3 point, out Vector2 pixel)
        {
            var view = Matrix4x4.CreateLookAt(eye, center, up);
            var local = Vector3.Transform(point, view);
            pixel = offset + viewport / 2 + new Vector2(local.X, -local.Y) * (800 / -local.Z);
            return local.Z < 0;
        }
        bool Centered()
        {
            int n = pose.Visible(Project, offset, viewport, panels);
            for (int i = 0; i < n; i++)
                if (Vector2.Distance(panels[i][0] + panels[i][2], Vector2.One) < .0001f) return true;
            return false;
        }
        if (!Centered()) throw new Exception($"missing {index}");
        eye += right * scale;
        center += right * scale;
        if (Centered()) throw new Exception("stale projection");
    }
}
Console.WriteLine("PASS orbit, offset viewport, transformed panels, camera movement");

var initial = new Vector3(1.25f);
var scaleState = new ScaleState();
var current = initial;
foreach (float factor in new[] { .1f, 1f, 2f, 20f, 2f })
{
    current = scaleState.Resolve(current, factor);
    if (current != initial * factor || scaleState.Resolve(current, factor) != current)
        throw new Exception("compounding scale");
}
if (scaleState.Restore(current) != initial) throw new Exception("scale restore");
scaleState.Resolve(initial, 2);
if (scaleState.Restore(Vector3.One) != Vector3.One) throw new Exception("external scale override");
foreach (float factor in new[] { .1f, 1, 2, 20 })
{
    var stage = new Stage(new Vector3(4,1,2), Quaternion.CreateFromYawPitchRoll(.7f,.2f,.1f), new(factor));
    foreach (int ringIndex in new[] { 0, 1 })
    {
        var training = new ContactRig(true);
        var single = new ContactRig(false);
        var original = new Ring();
        var probe = new Probe();
        for (int side = 0; side < 4; side++)
        for (int tier = 0; tier < 4; tier++)
        {
            var normal = new[] { Vector3.UnitX, -Vector3.UnitZ, -Vector3.UnitX, Vector3.UnitZ }[side];
            var point = normal * Ring.Edge + Vector3.UnitY * (.4f + .3f * tier);
            probe.Point = point;
            single.Step(stage, probe, .016f);
            original.Step([new Body(point, .12f)], .016f);
            probe.Point += ringIndex * ContactRig.EastOffset;
            training.Step(stage, probe, .016f);
            if (training.Contacts != 1 || single.Contacts != 1) throw new Exception("tier contact");
            for (int i = 0; i < Ring.Count; i++)
            {
                var expected = original.Rods[i];
                if (single.Get(i) != expected) throw new Exception("legacy parity");
                var actual = training.Get(i + ringIndex * Ring.Count);
                if (Vector3.Distance(actual.A, expected.A + ringIndex * ContactRig.EastOffset) > .0001f ||
                    Vector3.Distance(actual.B, expected.B + ringIndex * ContactRig.EastOffset) > .0001f)
                    throw new Exception("training offset");
                var t = actual.Transform(stage.Origin, stage.Rotation, stage.Scale);
                if (!float.IsFinite(t.Position.LengthSquared()) || Math.Abs(t.Rotation.LengthSquared() - 1) > .001f)
                    throw new Exception("non-finite transform");
            }
        }
        for (int i = 0; i < 60; i++) training.Step(stage, null, .016f);
        if (training.Contacts != 0) throw new Exception("release");
    }
}
Console.WriteLine("PASS 128 contact cases, GPose parity, training isolation, scale and restoration");

sealed class Probe : IActorSource
{
    public Vector3 Point;
    public int Collect(Stage stage, List<Body> samples) { samples.Add(new Body(Point, .12f)); return 1; }
    public void Reset() { }
}
