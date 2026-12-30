using System.Numerics;
using System.Runtime.InteropServices;

namespace SkylineLive;

internal static class MaterialName
{
    public static bool Matches(ReadOnlySpan<byte> name, ReadOnlySpan<byte> suffix) =>
        name.Length >= suffix.Length && System.Text.Ascii.EqualsIgnoreCase(name[^suffix.Length..], suffix);
}

internal readonly record struct Stage(Vector3 Origin, Quaternion Rotation, Vector3 Scale);

internal interface IActorSource
{
    int Collect(Stage stage, List<Body> samples);
    void Reset();
}

internal interface ILiveScene
{
    bool TryGetStage(string mode, out Stage stage);
    int Count { get; }
    void Apply(Stage stage, ReadOnlySpan<Rod> rods, long deadline);
    void Clear();
}

internal sealed class LiveSession(ILiveScene scene, IActorSource source)
{
    readonly List<Body> samples = new(128);
    Ring ring = new();
    int actors;
    long deadline;
    bool probe;
    string mode = "";
    public bool Active => mode != "";
    public string Status => $"Skyline {mode} | pieces {scene.Count}/{Ring.Count}, actors {actors}, contacts {ring.Touching}";

    public void Begin(string name, bool inspect, long now)
    {
        Stop();
        mode = name;
        probe = inspect;
        deadline = now + 15000;
    }

    public string? Tick(long now, float dt)
    {
        if (!Active) return null;
        if (!scene.TryGetStage(mode, out var stage))
        {
            if (scene.Count != 0 || now > deadline)
                throw new InvalidOperationException("Live stage missing or hidden. Check PMP and Brio prop.");
            return null;
        }
        samples.Clear();
        actors = source.Collect(stage, samples);
        ring.Step(CollectionsMarshal.AsSpan(samples), dt);
        if (probe)
        {
            var result = $"Skyline {mode} verified | human rigs {actors}, samples {samples.Count}, touching {ring.Touching}. No segments spawned.";
            Stop();
            return result;
        }
        bool loading = scene.Count < Ring.Count;
        scene.Apply(stage, ring.Rods, deadline);
        return loading && scene.Count == Ring.Count ? "Skyline ropes ready. /skyrope status or /skyrope off" : null;
    }

    public void Stop()
    {
        mode = "";
        actors = 0;
        ring = new();
        samples.Clear();
        source.Reset();
        scene.Clear();
    }
}

// Only commit a transform to the cache after the native update succeeds.
internal sealed class RodCache
{
    readonly Rod[] previous = new Rod[Ring.Count];
    readonly Stage[] stages = new Stage[Ring.Count];
    public bool Changed(int i, Stage stage, Rod rod) => previous[i] != rod || stages[i] != stage;
    public void Record(int i, Stage stage, Rod rod)
    {
        previous[i] = rod;
        stages[i] = stage;
    }
    public void Clear() => Array.Clear(previous);
}
