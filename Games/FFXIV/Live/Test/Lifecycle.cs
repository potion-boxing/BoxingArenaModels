using System.Numerics;
using SkylineLive;

static class Lifecycle
{
    sealed class FakeScene : ILiveScene
    {
        public int Count { get; private set; }
        public int Writes;
        public bool Visible = true;
        public Stage Frame = new(Vector3.Zero, Quaternion.Identity, Vector3.One);
        readonly RodCache cache = new();
        public bool TryGetStage(string mode, out Stage stage) { stage = Frame; return Visible; }
        public void Apply(Stage stage, ReadOnlySpan<Rod> rods, long deadline)
        {
            Count = rods.Length;
            for (int i = 0; i < Count; i++)
                if (cache.Changed(i, stage, rods[i])) { Writes++; cache.Record(i, stage, rods[i]); }
        }
        public void Clear() { cache.Clear(); Count = 0; }
    }
    sealed class FakeActors : IActorSource
    {
        public bool Push;
        public int Collect(Stage stage, List<Body> points)
        {
            if (Push) points.Add(new Body(new Vector3(Ring.Edge, .4f, 0), .1f));
            return Push ? 1 : 0;
        }
        public void Reset() => Push = false;
    }
    public static void Run()
    {
        if (!MaterialName.Matches("folder/Mt_SKYRod.MTRL"u8, "_skyrod.mtrl"u8)
            || MaterialName.Matches("rod"u8, "_skyrod.mtrl"u8)
            || MaterialName.Matches("_skyrod.mtrl.bak"u8, "_skyrod.mtrl"u8))
            throw new Exception("material name");
        var scene = new FakeScene();
        var actors = new FakeActors();
        var session = new LiveSession(scene, actors);
        session.Begin("main", true, 0);
        actors.Push = true;
        if (!session.Tick(1, .016f)!.Contains("touching 1") || scene.Writes != 0 || session.Active) throw new Exception("probe");
        session.Begin("west", false, 1);
        for (int i = 0; i < 600; i++) session.Tick(i, .016f);
        if (scene.Writes != 72) throw new Exception("redundant transforms");
        actors.Push = true;
        session.Tick(601, .016f);
        if (scene.Writes != 77) throw new Exception("one rope plus adjacent ties");
        scene.Frame = scene.Frame with { Origin = Vector3.UnitX };
        session.Tick(602, .016f);
        if (scene.Writes != 149) throw new Exception("stage moved");
        scene.Visible = false;
        try { session.Tick(603, .016f); throw new Exception("lost stage"); }
        catch (InvalidOperationException) { session.Stop(); }
        session.Begin("east", false, 700);
        if (session.Tick(800, .016f) != null) throw new Exception("waiting");
        try { session.Tick(16000, .016f); throw new Exception("timeout"); }
        catch (InvalidOperationException) { session.Stop(); }
        if (scene.Count != 0 || session.Active) throw new Exception("cleanup");
        Console.WriteLine("PASS probe, 600 static frames (72 writes), partial update (5), stage move, loss, timeout and cleanup");
    }
}
