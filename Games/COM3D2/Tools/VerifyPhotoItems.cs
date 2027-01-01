using System;
using UnityEngine;
using Potion.Boxing;

using System.Collections.Generic;
using System.IO;
using System.Reflection;

#if !CM3D2
// Stand-ins for the two host APIs used by the background picker.
class PhotoBGData
{
    public string id, category, name, create_prefab_name;
    public static List<PhotoBGData> bg_data_ = new List<PhotoBGData>();
    public static Dictionary<string, List<PhotoBGData>> category_list_ = new Dictionary<string, List<PhotoBGData>>();
}
class BgMgr
{
    public GameObject Parent = new GameObject("Background");
    public GameObject m_goBg;
    public string m_strBGName;
    public void DeleteBg()
    {
        PhotoHooks.Release(this);
        if (m_goBg) UnityEngine.Object.Destroy(m_goBg);
    }
}

#endif
static class VerifyPhotoItems
{
    static void Require(bool value, string label)
    {
        if (!value) throw new Exception("COM3D2 " + label);
    }

    public static void Run(string path, GameObject host)
    {
        var items = new PhotoSets(path);
        var ropes = new RoomRopes();
        ropes.Start(host);
#if CM3D2
        foreach (var layout in new[] { "Arena", "Venue", "Ring", "Training", "WeighIn" })
        {
            using (var set = PhotoSets.Load(path, layout, 11))
            {
                PhotoSets.PlaceBackground(set, layout, true, 2f);
                var room = set.Root.transform;
                items.Background(room, layout);
                Require(StudioCore.Room == room && StudioCore.MapName == layout, "overlay");
                Require((bool)StudioCore.Arena == (layout == "Arena" || layout == "Venue"), "broadcast");
                if (layout == "Venue") Require(!room.Find("Ring").gameObject.activeSelf, "no ring");
                if (layout == "Ring") Require(!room.Find("Crowd").gameObject.activeSelf, "no venue");
                if (layout == "Ring" || layout == "Arena")
                    Require(room.Find("SkylineRopes_Main") && room.localPosition.y == -2f, "ring at origin");
                items.Background(null, null);
                Require(!StudioCore.Room && !StudioCore.Arena, "clear overlay");
            }
        }
        Debug.Log("SKYLINE CM3D2 PASS five overlay layouts and cleanup");
#else
        var manager = new BgMgr();
        var seed = new PhotoBGData { category = "Studio", name = "Base" };
        PhotoBGData.bg_data_.Add(seed);
        PhotoBGData.category_list_.Add(seed.category, new List<PhotoBGData> { seed });
        SkylineSet active = null;
#if VENUE_PACKS
        var venues = new VenueCatalog();
        venues.Scan(path);
        venues.Entries.Add(new VenueCatalog.Entry { Id = 932000, Key = "Harbor", Title = "Harbor - Ring", Layout = "Ring" });
        PhotoHooks.Configure(venues);
        PhotoHooks.Install(delegate (string name) {
            active = PhotoSets.Load(path, name, 11);
            return active.Root;
        }, delegate { active.Dispose(); active = null; });
        PhotoHooks.Register();
        Require(PhotoBGData.bg_data_.Count == 7 && PhotoBGData.category_list_["Studio"].Count == 7, "catalog");
        Require(!PhotoHooks.Select(manager, "Harbor - Ring") && venues.Selected == "Harbor", "additional venue");
        Require(!PhotoHooks.Select(manager, "Skyline Boxing - Training") && venues.Selected == "", "original venue");
        Require(PhotoHooks.Select(manager, "ordinary") && active == null, "leave catalog");
        manager.DeleteBg();
        PhotoHooks.Uninstall();
        PhotoHooks.Configure(null);
        PhotoBGData.bg_data_.RemoveRange(1, 6);
        PhotoBGData.category_list_["Studio"].RemoveRange(1, 6);
        Debug.Log("SKYLINE NATIVE CATALOG PASS select ring, training, stock");
#endif
        PhotoHooks.Install(delegate (string name)
        {
            active = PhotoSets.Load(path, name, 11);
            items.Background(active.Root.transform, name);
            return active.Root;
        }, delegate { items.Background(null, null); active.Dispose(); active = null; });
        PhotoHooks.Register();
        Require(PhotoBGData.bg_data_.Count == 3 && PhotoBGData.category_list_["Studio"].Count == 3, "registration");
        for (int i = 1; i < 3; ++i)
        {
            var prefab = PhotoBGData.bg_data_[i].create_prefab_name;
            Require(!PhotoHooks.Select(manager, prefab) && manager.m_goBg == active.Root.transform.parent.gameObject, "select");
            Require(StudioCore.Arena && (StudioCore.Room.Find("SkylineRopes_Main") != null) == (i == 1), "background ropes");
        }
        Require(PhotoHooks.Select(manager, "ordinary") && active == null && !StudioCore.Room, "switch out");
        manager.DeleteBg();
        UnityEngine.Object.Destroy(manager.Parent);
        PhotoHooks.Uninstall();
        Debug.Log("SKYLINE PHOTO PASS mock registry, switch, release");
#endif
        foreach (string kind in new[] { "venue", "ring", "arena" })
        {
            string key = "skyline_boxing_" + kind;
            var folder = Path.Combine(path, "../../../Mod/SkylineBoxing");
            string bone = null;
            using (var r = new BinaryReader(File.OpenRead(Path.Combine(folder, key + ".menu"))))
            {
                Require(r.ReadString() == "CM3D2_MENU" && r.ReadInt32() == 1000, "menu header");
                r.ReadString(); r.ReadString();
                Require(r.ReadString() == "accsenaka", "back slot");
                r.ReadString();
                int length = r.ReadInt32();
                Require(length == r.BaseStream.Length - r.BaseStream.Position, "menu size");
                bool model = false, icon = false;
                int count;
                while ((count = r.ReadByte()) != 0)
                {
                    string[] args = new string[count];
                    for (int i = 0; i < count; ++i) args[i] = r.ReadString();
                    if (args[0] == "additem") model = args[1] == key + ".model" && args[2] == "accSenaka";
                    if (args[0] == "icons") icon = File.Exists(Path.Combine(folder, args[1]));
                }
                Require(model && icon, "item links");
            }
            using (var r = new BinaryReader(File.OpenRead(Path.Combine(folder, key + ".model"))))
            {
                Require(r.ReadString() == "CM3D2_MESH" && r.ReadInt32() == 1000 && r.ReadString() == key, "mesh header");
                bone = r.ReadString();
                Require(bone == key + "_anchor", "mesh root");
            }
            var holder = new GameObject(bone);
            holder.transform.position = new Vector3(7, 1, 3);
            var renderer = holder.AddComponent<SkinnedMeshRenderer>();
            items.Scan(new[] { renderer });
            var room = StudioCore.Room;
            Require(room && room.parent == holder.transform, "anchor");
            Require(room.Find("Ring").gameObject.activeInHierarchy == (kind != "venue"), "platform");
            Require(room.Find("Walls").gameObject.activeInHierarchy == (kind != "ring"), "walls");
            Require((StudioCore.Arena != null) == (kind != "ring"), "production");
            Require((room.Find("SkylineRopes_Main") != null) == (kind != "venue"), "rig");
            Require(room.Find("Rope_Main_0_0").gameObject.activeInHierarchy == (kind != "venue"), "rope mesh");
            bool shadow = false;
            foreach (var r in room.GetComponentsInChildren<Renderer>())
                if (r.shadowCastingMode == UnityEngine.Rendering.ShadowCastingMode.On && r.receiveShadows) shadow = true;
            Require(shadow, "shadow");
            foreach (string group in new[] { "Backdrop", "Ceiling", "Walls" })
                foreach (var r in room.Find(group).GetComponentsInChildren<Renderer>(true))
                    Require(r.shadowCastingMode == UnityEngine.Rendering.ShadowCastingMode.Off, "light obstruction " + group);
            if (kind != "venue")
            {
                bool ringShadow = false;
                foreach (var r in room.Find("Ring").GetComponentsInChildren<Renderer>())
                    if (r.shadowCastingMode == UnityEngine.Rendering.ShadowCastingMode.On && r.receiveShadows) ringShadow = true;
                Require(ringShadow, "ring caster");
            }
            if (kind != "venue")
            {
                var rig = new RopeRig(room.Find("SkylineRopes_Main"));
                var t = rig.Root.Find(RopeRig.Section(0, 3) + "/IK_Center");
                var start = rig.Point(0, 3, 1);
                t.localPosition += Vector3.right * .23f;
                rig.SyncTargets();
                Require(Vector3.Distance(start + Vector3.right * .23f, rig.Point(0, 3, 1)) < .001f, "IK");
                rig.Set(0, 3, 1, new Vector4(0, 0, 5, 0));
                rig.SyncTargets();
                Require(Vector3.Distance(t.position, rig.Point(0, 3, 1)) < .001f, "FK sync");
            }
            renderer.enabled = false;
            items.Scan(new[] { renderer });
            Require(!StudioCore.Room && !StudioCore.Arena, "unequip");
            UnityEngine.Object.Destroy(holder);
        }
        ropes.Stop();
        items.Clear();
        Debug.Log("SKYLINE ITEMS PASS venue ring arena shadows IK FK unequip");
    }
}
