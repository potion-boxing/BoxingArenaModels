using System.Numerics;

namespace SkylineLive;

public readonly record struct Body(Vector3 Point, float Radius);
public readonly record struct Rod(ushort Id, Vector3 A, Vector3 B, float Width)
{
    public (Vector3 Position, Quaternion Rotation, Vector3 Scale) Transform(
        Vector3 origin, Quaternion orientation, Vector3 size)
    {
        Vector3 d = (B - A) * size;
        float length = d.Length();
        Vector3 axis = d / length;
        var rotation = Quaternion.Normalize(new Quaternion(Vector3.Cross(Vector3.UnitY, axis), 1 + axis.Y));
        var center = origin + Vector3.Transform((A + B) * size * .5f, orientation);
        float width = Width * Math.Min(size.X, Math.Min(size.Y, size.Z));
        return (center, orientation * rotation, new(width, length + .009f * width, width));
    }
}

public sealed class Ring
{
    public const float End = 2.94f, Edge = 3.075f;
    public const int Count = 72;
    public readonly Rod[] Rods = new Rod[Count];
    readonly float[] bow = new float[16], left = new float[16], right = new float[16];
    static readonly Vector3[] normals = [Vector3.UnitX, -Vector3.UnitZ, -Vector3.UnitX, Vector3.UnitZ];
    public int Touching { get; private set; }

    public void Step(ReadOnlySpan<Body> samples, float dt)
    {
        int idx = 0;
        Touching = 0;
        float release = MathF.Exp(-18 * Math.Clamp(dt, 0, .1f));
        Span<Vector3> ties = stackalloc Vector3[8];
        for (int side = 0; side < 4; ++side)
        {
            Vector3 outward = normals[side], tangent = side % 2 == 0 ? Vector3.UnitZ : Vector3.UnitX;
            for (int tier = 0; tier < 4; ++tier)
            {
                int k = side * 4 + tier;
                Vector3 center = Edge * outward + Vector3.UnitY * (.4f + .3f * tier);
                float push = 0, lo = End, hi = -End;
                foreach (var sample in samples)
                {
                    var offset = sample.Point - center;
                    float depth = Vector3.Dot(offset, outward), along = Vector3.Dot(offset, tangent);
                    float r = sample.Radius + .02f;
                    if (!(r > .02f && r < 2 && Math.Abs(along) < End - .05f && Math.Abs(offset.Y) < r && depth < r + .12f)) continue;
                    float reach = MathF.Sqrt(r * r - offset.Y * offset.Y);
                    if (!(depth + reach > 0)) continue;
                    lo = Math.Min(lo, along - reach);
                    hi = Math.Max(hi, along + reach);
                    push = Math.Max(push, Math.Min(.75f, depth + reach));
                }
                if (push > 0)
                {
                    Touching++;
                    left[k] = Math.Clamp(lo, -End + .03f, End - .07f);
                    right[k] = Math.Clamp(hi, left[k] + .04f, End - .03f);
                }
                bow[k] = Math.Max(push, bow[k] * release);
                if (bow[k] < .0001f) { bow[k] = 0; left[k] = -.95f; right[k] = .95f; }
                var a = center - tangent * End;
                var b = center + tangent * left[k] + outward * bow[k];
                var c = center + tangent * right[k] + outward * bow[k];
                var d = center + tangent * End;
                ushort id = (ushort)(tier switch { 1 => 264, 3 => 265, _ => 263 });
                Rods[idx++] = new(id, a, b, 1);
                Rods[idx++] = new(id, b, c, 1);
                Rods[idx++] = new(id, c, d, 1);
                for (int t = 0; t < 2; t++)
                {
                    float s = t == 0 ? -1.025f : 1.025f;
                    float w = Math.Min(1, Math.Min((End + s) / (End + left[k]), (End - s) / (End - right[k])));
                    ties[tier * 2 + t] = center + tangent * s + outward * (w * bow[k]);
                }
            }
            for (int i = 0; i < 6; ++i) Rods[idx++] = new(263, ties[i], ties[i + 2], .58f);
        }
    }
}
