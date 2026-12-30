using System;
using System.Collections.Generic;
using UnityEngine;

namespace Potion.Boxing
{
    // Studio adapters own map discovery and actor selection. Optional modules only read this state.
    public static class StudioCore
    {
#if HS1 || HS2 || COM3D2
#if HS1
        public const string Id = "potion.boxing.skyline.hs1";
        public const string Version = "1.0.0";
        static readonly Type actorType = typeof(Animator);
#elif HS2
        public const string Id = "potion.boxing.skyline.hs2";
        public const string Version = "1.5.0";
        static readonly Type actorType = ResolveActor();

        static Type ResolveActor()
        {
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var type=assembly.GetType("AIChara.ChaControl",false);
                if (type!=null && typeof(Component).IsAssignableFrom(type)) return type;
            }
            return null;
        }
#else
        public const string Id = "potion.boxing.skyline.com3d2";
        public const string Version = "1.1.0";
        static readonly Type actorType = PhotoRig.ActorType;
#endif
        public static Type ActorType { get { return actorType; } }
        public static event Action<Transform,string> RoomChanged;
        public static Transform Room { get; private set; }
        public static string MapName { get; private set; }
        public static void SetRoom(Transform room,string name)
        {
            Room=room;
            MapName=name;
            Refresh();
            var notify=RoomChanged;
            if (notify!=null) notify(room,name);
        }
#if COM3D2
        public static Transform Venue;
#endif
        public static Transform Arena
        {
            get
            {
#if COM3D2
                if (Venue && Venue.gameObject.activeInHierarchy) return Venue;
#endif
                return MapName=="Arena" && Room && Room.gameObject.activeInHierarchy ? Room : null;
            }
        }
#else
        public const string Id = "potion.boxing.skyline.core";
        public const string Version = "1.5.0";
        static readonly GameObject[] roots = new GameObject[3];
        static readonly string[] markers = { "SkylineRopes_Main", "SkylineRopes_West", "SkylineRopes_East" };
        static readonly Type actorType = Type.GetType("ChaControl, Assembly-CSharp");
#endif
        static readonly Dictionary<Component, Transform> chests = new Dictionary<Component, Transform>();
        static readonly List<Component> expired = new List<Component>();
        static readonly List<Transform> actors = new List<Transform>();
        static float refresh;
#if !HS1 && !HS2 && !COM3D2
        public static GameObject Ring(int index) { return roots[index]; }
        public static Transform Arena
        {
            get { return roots[0] && roots[0].activeInHierarchy ? roots[0].transform : null; }
        }
#endif
        public static bool Pressed(KeyCode key)
        {
            return Input.GetKeyDown(key) && (Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl))
                && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift));
        }

        public static void Refresh()
        {
#if !HS1 && !HS2 && !COM3D2
            for (int i = 0; i < roots.Length; ++i) roots[i] = GameObject.Find(markers[i]);
#endif
            actors.Clear();
            if (!Arena || actorType == null) { chests.Clear(); return; }
            expired.Clear();
            foreach (var pair in chests)
                if (!pair.Key || !pair.Value || !pair.Value.IsChildOf(pair.Key.transform))
                    expired.Add(pair.Key);
            foreach (var owner in expired) chests.Remove(owner);
            foreach (Component owner in UnityEngine.Object.FindObjectsOfType(actorType))
            {
#if COM3D2
                if (!PhotoRig.Visible(owner)) continue;
#endif
                Transform cached;
                if (chests.TryGetValue(owner, out cached))
                {
                    if (cached.gameObject.activeInHierarchy) actors.Add(cached);
                    continue;
                }
#if COM3D2
                var bones=PhotoRig.Index(owner);
                Transform chest=PhotoRig.Find(bones,"Spine1a","Spine1");
                Transform spine=PhotoRig.Find(bones,"Spine");
#else
                Transform chest = null, spine = null;
                foreach (Transform t in owner.GetComponentsInChildren<Transform>())
                {
                    string key = t.name;
                    if (Bone(key, "cf_j_spine03", "cm_j_spine03")) { chest = t; break; }
                    if (Bone(key, "cf_j_spine02", "cm_j_spine02")) spine = t;
                }
#endif
                if (chest) chests[owner] = chest;
                if (chest || spine) actors.Add(chest ? chest : spine);
            }
            actors.Sort(Compare);
        }

        static bool Bone(string key, string female, string male)
        {
            return key.Equals(female, StringComparison.OrdinalIgnoreCase) ||
                   key.Equals(male, StringComparison.OrdinalIgnoreCase);
        }
        static int Compare(Transform a, Transform b) { return a.GetInstanceID().CompareTo(b.GetInstanceID()); }
        public static void Poll()
        {
            if (Time.unscaledTime < refresh) return;
            refresh = Time.unscaledTime + 1;
            Refresh();
        }
        public static Transform Next(Transform current)
        {
            int next = actors.IndexOf(current) + 1;
            return next < actors.Count ? actors[next] : null;
        }
        public static bool Available(Transform t) { return t && t.gameObject.activeInHierarchy && actors.Contains(t); }
        public static int Number(Transform t) { return actors.IndexOf(t) + 1; }

        // Blue and red entrances follow the original local diagonal walkways.
        public static int Entrance(Vector3 chest)
        {
            float along = (chest.x - chest.z) * .5f;
            if (Mathf.Abs(chest.x + chest.z) >= 2.4f || Mathf.Abs(along) < 3.5f ||
                Mathf.Abs(along) > 18.25f || chest.y < .3f || chest.y > 3.2f) return -1;
            return along > 0 ? 0 : 1;
        }
        public static Transform Walker(int side)
        {
            Transform room = Arena;
            if (!room) return null;
            foreach (var t in actors)
                if (t && t.gameObject.activeInHierarchy && Entrance(room.InverseTransformPoint(t.position)) == side) return t;
            return null;
        }
    }
}
