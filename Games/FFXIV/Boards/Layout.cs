using System.Collections.Generic;
using System.Numerics;
namespace SkylineBoards;

internal static class Layout
{
    public static bool Valid(IReadOnlyList<Vector2> points)
    {
        if (points.Count != 4) return false;
        for (int i = 0; i < 4; ++i)
        {
            var a = points[(i + 1) % 4] - points[i];
            var b = points[(i + 2) % 4] - points[(i + 1) % 4];
            if (!(a.X * b.Y - a.Y * b.X > 0.00001f)) return false;
        }
        return true;
    }

    public static Vector2 Crop(Vector2 size)
    {
        float ratio = size.X * 9 / (size.Y * 16);
        return ratio > 1 ? new Vector2((1 - 1 / ratio) / 2, 0) : new Vector2(0, (1 - ratio) / 2);
    }
}
