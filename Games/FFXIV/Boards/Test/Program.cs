using System;
using System.Numerics;
using SkylineBoards;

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
    int poses = 0;
    foreach (var entry in zip.Entries)
    {
        if (!entry.FullName.EndsWith(".mdl")) continue;
        using var data = new System.IO.MemoryStream();
        using var stream = entry.Open();
        stream.CopyTo(data);
        var bytes = data.ToArray();
        if (!Arena.Candidate(System.Text.Encoding.UTF8.GetBytes(entry.Name))) throw new Exception("model");
        int strings = 68 + BitConverter.ToInt32(bytes, 4);
        int table = strings + 8;
        var first = bytes.AsSpan(table);
        if (!Arena.Matches(first[..first.IndexOf((byte)0)])) throw new Exception("material");
        int meshes = table + BitConverter.ToInt32(bytes, strings + 4) + 236;
        int screens = meshes + 36 * 3;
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
    if (poses != 6) throw new Exception("poses");
    Console.WriteLine("PASS six models, signatures and 192 corners");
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
