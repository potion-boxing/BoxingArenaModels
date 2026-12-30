using System;
using System.Collections.Generic;
using Potion.Boxing;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Studio
{
    public class Map : MonoBehaviour
    {
        public GameObject MapRoot { get; set; }
        public int no { get; set; }
        public bool isLoading { get; set; }
    }
    public class Info : MonoBehaviour
    {
        public class Entry { public string bundlePath; }
        public Dictionary<int, Entry> dicMapLoadInfo = new Dictionary<int, Entry>();
    }
    public class Studio : MonoBehaviour
    {
        public int requested;
        public void AddMap(int id, bool close, bool wait, bool coroutine) { requested = id; }
    }
}
public static class VerifyMapList
{
    public static void Run()
    {
        var host = new GameObject("Studio");
        var map = host.AddComponent<Studio.Map>();
        var studio = host.AddComponent<Studio.Studio>();
        var info = host.AddComponent<Studio.Info>();
        info.dicMapLoadInfo[851] = new Studio.Info.Entry { bundlePath = "other.unity3d" };
        info.dicMapLoadInfo[12345] = new Studio.Info.Entry { bundlePath = "map/scene/skyline_boxing_arena.unity3d" };
        map.no = 851;
        map.MapRoot = host;
        SkylineSet active = null;
        var maps = new StudioMaps(delegate (SkylineSet set) { active = set; });
        if (maps.Select(-1) || maps.Select(1) || !maps.Select(0) || studio.requested != 12345)
            throw new Exception("Sideloader remap");
        var room = new GameObject("Skyline_Arena");
        room.transform.SetParent(host.transform, false);
        var credit = new GameObject("Skyline Boxing | potion-boxing | Arena");
        credit.transform.SetParent(room.transform, false);
        credit.SetActive(false);
        map.isLoading = true;
        maps.Sync();
        if (active != null) throw new Exception("premature bind");
        map.isLoading = false;
        map.no = 12345;
        maps.Sync();
        if (active == null || active.Root != room || !maps.Select(-1) || studio.requested != 851)
            throw new Exception("bind / restore");
        Object.DestroyImmediate(room);
        maps.Sync();
        if (active != null || !host.activeSelf) throw new Exception("stale Studio binding");
        Object.DestroyImmediate(host);
        Debug.Log("SKYLINE HS2 NATIVE MAP PASS");
    }
}
