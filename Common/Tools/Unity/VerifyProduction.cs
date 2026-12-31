using UnityEngine;
using Potion.Boxing;
using Object = UnityEngine.Object;

public static class VerifyProduction
{
    static void Check(bool ok, string name)
    {
        if (!ok) throw new System.Exception("Production: " + name);
    }

    static Transform Actor(Transform room, float along)
    {
#if COM3D2
        var actor=new GameObject("Walk test").AddComponent<Maid>();
        var chest=new GameObject("Bip01 Spine1a").transform;
#elif HS1
        var actor=new GameObject("Walk test").AddComponent<Animator>();
        var chest=new GameObject(along>0 ? "cf_J_Spine03" : "cm_J_Spine03").transform;
#elif HS2
        var actor=new GameObject("Walk test").AddComponent<AIChara.ChaControl>();
        var chest=new GameObject(along>0 ? "cf_J_Spine03" : "cm_J_Spine03").transform;
#else
        var actor = new GameObject("Walk test").AddComponent<ChaControl>();
        var chest = new GameObject("cf_j_spine03").transform;
#endif
        actor.transform.SetParent(room, false);
        chest.SetParent(actor.transform, false);
        chest.localPosition = new Vector3(along, 1.3f, -along);
        return chest;
    }

    public static void Run(Camera cam, Transform room)
    {
        var blue = Actor(room, 10);
        var red = Actor(room, -8);
        StudioCore.Refresh();
        Check(StudioCore.Walker(0) == blue && StudioCore.Walker(1) == red, "two walkways");
        Check(StudioCore.Entrance(new Vector3(3.49f, 1, -3.49f)) == -1, "boundary");
#if COM3D2
        var maid=blue.GetComponentInParent<Maid>();
        maid.Visible=false;
        StudioCore.Refresh();
        Check(!StudioCore.Walker(0) && StudioCore.Walker(1)==red,"hidden maid excluded");
        maid.Visible=true;
        StudioCore.Refresh();
#endif
        var lights = new EntranceLights();
        lights.Tick(1);
        for (int i = 0; i < 4; ++i)
        {
            var lamp = lights.Lamp(i);
            var target = i < 2 ? blue : red;
            Check(lamp && lamp.enabled && lamp.type == LightType.Spot &&
                Vector3.Dot(lamp.transform.forward, (target.position - lamp.transform.position).normalized) > .999f, "aim");
        }
        VerifyStudioMaps.Capture(cam, room.TransformPoint(new Vector3(4, 4, -3)), blue.position, "EntranceLights");
        blue.localPosition = Vector3.up * 2;
        lights.Tick(2);
        Check(!lights.Lamp(0).enabled && lights.Lamp(2).enabled, "independent fade");
        lights.Selected[0] = blue;
        lights.Tick(1);
        Check(lights.Lamp(0).enabled, "manual");
        lights.Clear();
        Object.DestroyImmediate(blue.parent.gameObject);
        Object.DestroyImmediate(red.parent.gameObject);
        StudioCore.Refresh();
        Check(!StudioCore.Walker(0), "despawn");
        VerifyBroadcastMotion.Run();
        var feed = new ArenaFeed();
        feed.Tick(0);
        Check(!feed.Picture, "off by default");
        feed.Enabled = true;
        feed.Tick(1);
        Check(feed.Picture && feed.Camera && !feed.Camera.enabled, "manual rendering " + feed.Error);
        foreach (var panel in feed.Screens)
            Check(panel.enabled && panel.sharedMaterial.mainTexture == feed.Picture, "screen target");
        var first = feed.Camera.transform.position;
        feed.Tick(1.001f);
        Check(feed.Frames == 1, "frame cap");
        feed.Tick(8);
        Check(Vector3.Distance(first, feed.Camera.transform.position) > 1, "automatic cut");
        feed.Width = 640;
        feed.Tick(9);
        Check(feed.Picture && feed.Picture.width == 640, "resize");
        VerifyStudioMaps.Capture(cam, room.TransformPoint(new Vector3(0, 3, 10)),
            room.TransformPoint(new Vector3(0, 8.75f, 3.91f)), "Broadcast");
        var wall = feed.Screens[4].transform;
        VerifyStudioMaps.Capture(cam, wall.position - wall.forward * 13 * room.lossyScale.x,
            wall.position, "BroadcastWall");
        Check(feed.Director.Capture(room, cam), "copy shot");
        feed.Tick(10);
        Check(Vector3.Distance(cam.transform.position, feed.Camera.transform.position) < .001f, "custom pose");
        room.gameObject.SetActive(false);
        feed.Tick(10.5f);
        Check(!feed.Picture, "inactive room");
        room.gameObject.SetActive(true);
        feed.Tick(10.8f);
        Check(feed.Picture, "reactivated room");
        feed.Enabled = false;
        feed.Tick(11);
        Check(!feed.Camera && !feed.Picture && !feed.Screens[0], "release");
        Debug.Log("SKYLINE PRODUCTION PASS 4 lights, 8 screens, fade, cut, custom, resize, stop");
    }
}
