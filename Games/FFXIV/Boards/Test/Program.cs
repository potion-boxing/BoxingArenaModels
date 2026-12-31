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
