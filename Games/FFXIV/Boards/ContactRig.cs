using System.Numerics;
using System.Runtime.InteropServices;
using SkylineLive;

namespace SkylineBoards;

internal sealed class ScaleState
{
    Vector3 baseline;
    Vector3 applied;
    bool assigned;

    public Vector3 Resolve(Vector3 current, float factor)
    {
        if (!assigned || Vector3.DistanceSquared(current, applied) > 1e-10f) baseline = current;
        assigned = true;
        return applied = baseline * factor;
    }

    public Vector3 Restore(Vector3 current)
    {
        var result = assigned && Vector3.DistanceSquared(current, applied) <= 1e-10f ? baseline : current;
        assigned = false;
        return result;
    }
}

internal sealed class ContactRig(bool training)
{
    readonly Ring first = new();
    readonly Ring? east = training ? new() : null;
    readonly List<Body> samples = new(256);
    public int Count => east == null ? Ring.Count : 2 * Ring.Count;
    public int Contacts => first.Touching + (east?.Touching ?? 0);
    public int Actors { get; private set; }
    public static readonly Vector3 EastOffset = new(11.3f, 0, 0);
    public Rod Get(int i)
    {
        if (i < Ring.Count) return first.Rods[i];
        var rod = east!.Rods[i - Ring.Count];
        return rod with { A = rod.A + EastOffset, B = rod.B + EastOffset };
    }

    public void Step(Stage stage, IActorSource? source, float dt)
    {
        samples.Clear();
        Actors = source?.Collect(stage, samples) ?? 0;
        var points = CollectionsMarshal.AsSpan(samples);
        first.Step(points, dt);
        if (east == null) return;
        for (int i = 0; i < points.Length; i++)
            points[i] = points[i] with { Point = points[i].Point - EastOffset };
        east.Step(points, dt);
    }
}
