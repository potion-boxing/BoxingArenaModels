using System;
using System.IO;
using UnityEngine;
using Potion.Boxing;
using Object = UnityEngine.Object;

static class VerifyExtraItems
{
    static void Require(bool ok, string label)
    {
        if (!ok) throw new Exception("Accessory " + label);
    }

    public static void Run(string path)
    {
        var items = new PhotoSets(path);
        var ropes = new RoomRopes();
        var host = new GameObject("Accessory controls");
        ropes.Start(host);
        foreach (string name in new[] { "Training", "WeighIn" })
        {
            var key = "skyline_boxing_" + name.ToLowerInvariant();
            var folder = Path.Combine(path, "../../../Mod/SkylineBoxing");
            using (var menu = new BinaryReader(File.OpenRead(Path.Combine(folder, key + ".menu"))))
            {
                Require(menu.ReadString() == "CM3D2_MENU" && menu.ReadInt32() == 1000, "header");
                menu.ReadString();
                Require(menu.ReadString() == "Skyline - " + (name == "Training" ? "Training Room" : "Weigh-In"), "title");
                Require(menu.ReadString() == "accsenaka", "category");
                menu.ReadString();
                Require(menu.ReadInt32() == menu.BaseStream.Length - menu.BaseStream.Position, "length");
                bool model = false, icon = false;
                int n;
                while ((n = menu.ReadByte()) != 0)
                {
                    var row = new string[n];
                    for (int i = 0; i < n; i++) row[i] = menu.ReadString();
                    if (row[0] == "additem") model = row[1] == key + ".model" && row[2] == "accSenaka";
                    if (row[0] == "icons") icon = row[1] == key + "_i.tex" && File.Exists(Path.Combine(folder, row[1]));
                }
                Require(model && icon, "links");
            }
            string anchor;
            using (var model = new BinaryReader(File.OpenRead(Path.Combine(folder, key + ".model"))))
            {
                Require(model.ReadString() == "CM3D2_MESH" && model.ReadInt32() == 1000 && model.ReadString() == key, "model");
                anchor = model.ReadString();
                Require(PhotoSets.Kind(anchor) == name, "anchor");
            }
            var holder = new GameObject(anchor);
            holder.transform.position = new Vector3(2, 3, 4);
            holder.transform.localScale = Vector3.one * 2;
            var item = holder.AddComponent<SkinnedMeshRenderer>();
            items.Scan(new[] { item });
            var room = StudioCore.Room;
            Require(room && room.parent == holder.transform && StudioCore.MapName == name && !StudioCore.Arena, "routing");
            Require(room.Find("Skyline Boxing | potion-boxing | " + name), "credit");
            Require(room.GetComponentsInChildren<Renderer>().Length > 0, "geometry");
            items.Scan(new[] { item });
            Require(holder.transform.childCount == 1, "duplicate");
            if (name == "Training")
            {
                Require((room.localPosition - new Vector3(5.65f, -1, -14.15f)).sqrMagnitude < .00001f, "canvas");
                foreach (var side in new[] { "West", "East" })
                    Require(room.Find("SkylineRopes_" + side + "/" + RopeRig.Section(0, 3) + "/IK_Center"), side);
            }
            else
            {
#if COM3D25
                float y=-.20f;
#else
                float y = -.16f;
#endif
                Require((room.localPosition - new Vector3(0, y, -2.5f)).sqrMagnitude < .00001f, "podium");
                Require(!room.Find("SkylineRopes_West") && !room.Find("SkylineRopes_Main"), "unexpected ropes");
            }
            VerifyRingOnly.CheckPhoto(room, name, true);
            item.enabled = false;
            items.Scan(new[] { item });
            Require(!StudioCore.Room && !StudioCore.Arena, "remove");
            Object.DestroyImmediate(holder);
            Debug.Log("SKYLINE ACCESSORY PASS " + name);
        }
        ropes.Stop();
        items.Clear();
        Object.DestroyImmediate(host);
    }
}
