using System;
using System.Collections.Generic;
using System.Reflection;
#if !SKYLINE_TEST
using HarmonyLib;
#endif
using UnityEngine;

namespace Potion.Boxing
{
    // Both Photo Mode and MeidoPhotoStudio obtain their COM3D2 list from PhotoBGData.
    internal static class PhotoHooks
    {
        const string Full="Skyline Boxing - Arena";
        const string Empty="Skyline Boxing - Venue";
        static Func<string,GameObject> load;
        static Action clear;
        static BgMgr owner;
        const BindingFlags Fields=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Static|BindingFlags.Instance;
#if !SKYLINE_TEST
        static Harmony patches;
#endif

        public static void Install(Func<string,GameObject> show,Action remove)
        {
            load=show;
            clear=remove;
#if !SKYLINE_TEST
            patches=new Harmony(StudioCore.Id+".backgrounds");
            patches.Patch(AccessTools.Method(typeof(PhotoBGData),"Create"),null,new HarmonyMethod(typeof(PhotoHooks),"Register"));
            patches.Patch(AccessTools.Method(typeof(BgMgr),"ChangeBg",new Type[]{typeof(string)}),new HarmonyMethod(typeof(PhotoHooks),"Select"));
            patches.Patch(AccessTools.Method(typeof(BgMgr),"DeleteBg"),new HarmonyMethod(typeof(PhotoHooks),"Release"));
#endif
            Register();
        }

        public static void Uninstall()
        {
#if !SKYLINE_TEST
            if (patches!=null) patches.UnpatchSelf();
            patches=null;
#endif
            owner=null;
            load=null;
            clear=null;
        }

        internal static void Register()
        {
            // Reference assemblies can expose fields that are private in retail builds.
            var list=typeof(PhotoBGData).GetField("bg_data_",Fields);
            var byCategory=typeof(PhotoBGData).GetField("category_list_",Fields);
            if (list==null || byCategory==null) return;
            var data=list.GetValue(null) as List<PhotoBGData>;
            var groups=byCategory.GetValue(null) as Dictionary<string,List<PhotoBGData>>;
            if (data==null || groups==null || data.Count==0) return;
            var group=data.Find(delegate(PhotoBGData d) { return !String.IsNullOrEmpty(d.category) && groups.ContainsKey(d.category); });
            if (group==null) return;
            foreach (string name in new[]{Full,Empty})
            {
                var row=data.Find(delegate(PhotoBGData d) { return d.create_prefab_name==name; });
                if (row==null)
                {
                    row=new PhotoBGData { name=name, id=name==Full?"931721":"931722", category=group.category, create_prefab_name=name };
                    data.Add(row);
                }
                if (!groups[group.category].Contains(row)) groups[group.category].Add(row);
            }
        }

        internal static void Release(BgMgr __instance)
        {
            if (owner!=__instance) return;
            owner=null;
            clear();
        }

        internal static bool Select(BgMgr __instance,string __0)
        {
            if (__0!=Full && __0!=Empty) { Release(__instance); return true; }
            __instance.DeleteBg();
            var room=load(__0==Full?"Arena":"Venue");
            if (!room) return false;
            var holder=new GameObject(__0);
            if (__instance.Parent) holder.transform.SetParent(__instance.Parent.transform,false);
            room.transform.SetParent(holder.transform,false);
            typeof(BgMgr).GetField("m_goBg",Fields).SetValue(__instance,holder);
            typeof(BgMgr).GetField("m_strBGName",Fields).SetValue(__instance,__0);
            owner=__instance;
            return false;
        }
    }
}
