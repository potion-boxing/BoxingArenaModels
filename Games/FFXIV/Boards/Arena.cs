using System;
using System.Numerics;

namespace SkylineBoards;

internal readonly record struct Arena(Vector3 Origin, Quaternion Rotation, Vector3 Scale)
{
    public static bool FileMatches(ReadOnlySpan<byte> path, ReadOnlySpan<byte> file)
    {
        int end = path.IndexOf((byte)0);
        if (end >= 0) path = path[..end];
        return System.Text.Ascii.EqualsIgnoreCase(path[(path.LastIndexOfAny((byte)'/', (byte)'\\', (byte)'|') + 1)..], file);
    }

    public static bool Candidate(ReadOnlySpan<byte> path) => FileMatches(path, "fun_b0_m0756.mdl"u8);
    public static bool Matches(ReadOnlySpan<byte> material) => FileMatches(material, "skyline_00.mtrl"u8);

    // Housing 0.3.3 has six material slots, including the Auto Contact variant.
    public static bool ScreenLayout(ReadOnlySpan<byte> data)
    {
        if (data.Length < 8 || BitConverter.ToUInt32(data) != 6) return false;
        int size = BitConverter.ToInt32(data[4..]);
        return size is 360 or 364 && data.Length >= 8 + size + 12 &&
            BitConverter.ToUInt16(data[(8 + size + 10)..]) == 6 &&
            data.Slice(8, size).TrimEnd((byte)0).EndsWith("/0756/material/skyline_screens.mtrl"u8);
    }

    public bool Valid => float.IsFinite(Origin.LengthSquared()) &&
        MathF.Abs(Rotation.LengthSquared() - 1) < .01f &&
        float.IsFinite(Scale.LengthSquared()) && Scale.X > 0 && Scale.Y > 0 && Scale.Z > 0;

    // Match show.panels in Housing model space. Wall panels face inward.
    static readonly Vector3[][] Local = Build();
    static Vector3[][] Build()
    {
        var panels = new Vector3[8][];
        for (int i = 0; i < panels.Length; i++)
        {
            float angle = i * MathF.PI / 4;
            var radial = new Vector3(MathF.Cos(angle), 0, MathF.Sin(angle));
            bool wall = i % 2 != 0;
            var (radius, height, width) = wall ? (27.29f, 11.42f, 12.6f) : (3.91f, 7.75f, 7.32f);
            var center = radius * radial + height * Vector3.UnitY;
            var right = Vector3.Cross(Vector3.UnitY, wall ? -radial : radial) * width * .5f;
            var up = Vector3.UnitY * width * (9f / 32);
            panels[i] = [center - right + up, center + right + up, center + right - up, center - right - up];
        }
        return panels;
    }

    public Vector3 Corner(int board, int corner) =>
        Origin + Vector3.Transform(Local[board][corner] * Scale, Rotation);

    public delegate bool Project(Vector3 point, out Vector2 screen);

    public int Visible(Project project, Vector2 origin, Vector2 size, Vector2[][] output)
    {
        if (!Valid || size.X <= 0 || size.Y <= 0) return 0;
        int count = 0;
        for (int i = 0; i < Local.Length; i++)
        {
            var q = output[count];
            int j = 0;
            for (; j < 4; j++)
            {
                if (!project(Corner(i, j), out var point)) break;
                q[j] = (point - origin) / size;
            }
            if (j != 4 || !Layout.Valid(q)) continue;
            var min = Vector2.Min(Vector2.Min(q[0], q[1]), Vector2.Min(q[2], q[3]));
            var max = Vector2.Max(Vector2.Max(q[0], q[1]), Vector2.Max(q[2], q[3]));
            if (max.X > 0 && max.Y > 0 && min.X < 1 && min.Y < 1) count++;
        }
        return count;
    }
}
