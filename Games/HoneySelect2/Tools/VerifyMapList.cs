using System;
using System.Collections.Generic;
using Potion.Boxing;
using UnityEngine;
using Object=UnityEngine.Object;

// Studio contract doubles, compiled only in the isolated regression player.
namespace Studio
{
    public class ListNode : MonoBehaviour
    {
        public bool select {get;set;}
        public Action click;
        public void SetButtonAction(Action action) { click=action; }
    }
    public class MapList : MonoBehaviour
    {
        public bool isInit=true;
        public int select=-1;
        public Dictionary<int,ListNode> dicNode=new Dictionary<int,ListNode>();
        public void AddNode(int id,string label)
        {
            var node=new GameObject(label).AddComponent<ListNode>();
            node.transform.SetParent(transform,false);
            dicNode.Add(id,node);
        }
    }
    public class Map : MonoBehaviour { public GameObject MapRoot {get;set;} }
}
public static class VerifyMapList
{
    public static void Run()
    {
        var menu=new GameObject("Maps").AddComponent<Studio.MapList>();
        var map=menu.gameObject.AddComponent<Studio.Map>();
        map.MapRoot=new GameObject("Original");
        map.MapRoot.transform.position=new Vector3(8,3,0);
        menu.AddNode(1700380000,"Existing");
        StudioMaps maps=null;
        var names=new HashSet<string>();
        Transform active=null;
        maps=new StudioMaps(delegate(string key) {
            maps.Detach();
            names.Add(key);
            active=new GameObject(key).transform;
            maps.Attach(key,active);
        },delegate {maps.Detach();});
        maps.Register(menu);
        maps.Register(menu);
        if (menu.dicNode.Count!=4) throw new Exception("Duplicate or missing Studio map");
        foreach (var item in menu.dicNode.Values)
        {
            if (item.click==null) continue;
            item.click();
            if (!item.select || active.position!=map.MapRoot.transform.position || map.MapRoot.activeSelf)
                throw new Exception("Selection or placement");
        }
        menu.select=1700380000;
        maps.Sync();
        if (!map.MapRoot.activeSelf || names.Count!=3) throw new Exception("Restore");
        maps.Dispose();
        if (menu.dicNode.Count!=1) throw new Exception("List cleanup");
        Object.DestroyImmediate(map.MapRoot);
        Object.DestroyImmediate(menu.gameObject);
        Debug.Log("SKYLINE HS2 MAP LIST PASS 3 entries, collision, re-open, switch, restore");
    }
}
