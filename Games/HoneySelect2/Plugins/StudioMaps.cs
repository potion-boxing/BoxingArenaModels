using System;
using System.Collections;
using System.Reflection;
using UnityEngine;

namespace Potion.Boxing
{
    // Extend Studio's existing list without putting plug-in-only IDs into scene saves.
    internal sealed class StudioMaps
    {
        static readonly string[] Keys={"Arena","Training","WeighIn"};
        static readonly string[] Labels={"Skyline Boxing / Arena","Skyline Boxing / Training Room","Skyline Boxing / Weigh-In"};
        const BindingFlags Flags=BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
        readonly Type listType=Type.GetType("Studio.MapList, Assembly-CSharp");
        readonly Type mapType=Type.GetType("Studio.Map, Assembly-CSharp");
        readonly Action<string> load;
        readonly Action clear;
        readonly Component[] entries=new Component[3];
        readonly int[] ids=new int[3];
        Component list;
        FieldInfo selected;
        float next;
        bool failed;
        int current=-1;
        GameObject background;
        Transform mount;

        public StudioMaps(Action<string> show, Action release) { load=show; clear=release; }

        public void Poll()
        {
            if (failed || Time.unscaledTime<next) return;
            next=Time.unscaledTime+1;
            try
            {
                if (listType==null) throw new TypeLoadException("Studio.MapList");
                if (!list) list=UnityEngine.Object.FindObjectOfType(listType) as Component;
                if (list && list.gameObject.activeInHierarchy) Register(list);
            }
            catch (Exception e)
            {
                failed=true;
                Debug.LogWarning("Skyline map list unavailable. Use Ctrl+Shift+1/2/3. "+e);
            }
        }

        public void Register(Component menu)
        {
            var type=menu.GetType();
            if (!(bool)type.GetField("isInit",Flags).GetValue(menu)) return;
            var nodes=(IDictionary)type.GetField("dicNode",Flags).GetValue(menu);
            var add=type.GetMethod("AddNode",Flags);
            selected=type.GetField("select",Flags);
            if (selected==null || add==null || nodes==null) throw new MissingMemberException("Studio map list");
            list=menu;
            for (int i=0;i<entries.Length;++i)
            {
                if (entries[i] && ReferenceEquals(nodes[ids[i]],entries[i])) continue;
                int key=1700380000+i;
                while (nodes.Contains(key)) key+=Keys.Length;
                add.Invoke(menu,new object[]{key,Labels[i]});
                var node=(Component)nodes[key];
                try
                {
                    var set=node.GetType().GetMethod("SetButtonAction",Flags);
                    int slot=i;
                    Action click=delegate { load(Keys[slot]); };
                    var action=Delegate.CreateDelegate(set.GetParameters()[0].ParameterType,click.Target,click.Method);
                    set.Invoke(node,new object[]{action});
                    entries[i]=node;
                    ids[i]=key;
                }
                catch
                {
                    nodes.Remove(key);
                    if (node) UnityEngine.Object.Destroy(node.gameObject);
                    throw;
                }
            }
        }

        public void Attach(string key, Transform root)
        {
            mount=new GameObject("Skyline map placement").transform;
            root.SetParent(mount,false);
            current=Array.IndexOf(Keys,key);
            if (mapType!=null)
            {
                var map=UnityEngine.Object.FindObjectOfType(mapType);
                var property=mapType.GetProperty("MapRoot",Flags);
                var original=map && property!=null ? property.GetValue(map,null) as GameObject : null;
                // Preserve Studio's original map and its scene record for restoration.
                if (original && original.activeSelf && original!=((Component)map).gameObject)
                {
                    background=original;
                    background.SetActive(false);
                }
            }
            if (list && selected!=null && entries[current])
            {
                var nodes=(IDictionary)list.GetType().GetField("dicNode",Flags).GetValue(list);
                int old=(int)selected.GetValue(list);
                if (nodes.Contains(old)) Highlight(nodes[old],false);
                selected.SetValue(list,ids[current]);
                Highlight(entries[current],true);
            }
            Sync();
        }

        static void Highlight(object node,bool state)
        {
            var p=node.GetType().GetProperty("select",Flags);
            if (p!=null && p.CanWrite) p.SetValue(node,state,null);
        }

        public void Sync()
        {
            if (current<0) return;
            if (!mount || (list && entries[current] && selected!=null && (int)selected.GetValue(list)!=ids[current]))
            {
                clear();
                return;
            }
            if (!background) return;
            mount.position=background.transform.position;
            mount.rotation=background.transform.rotation;
        }

        public void Detach()
        {
            if (current>=0 && list && entries[current] && selected!=null &&
                (int)selected.GetValue(list)==ids[current])
            {
                Highlight(entries[current],false);
                selected.SetValue(list,-1);
            }
            if (background) background.SetActive(true);
            background=null;
            if (mount) UnityEngine.Object.Destroy(mount.gameObject);
            mount=null;
            current=-1;
        }

        public void Dispose()
        {
            Detach();
            if (!list || selected==null) return;
            var nodes=(IDictionary)list.GetType().GetField("dicNode",Flags).GetValue(list);
            for (int i=0;i<entries.Length;++i)
                if (entries[i] && ReferenceEquals(nodes[ids[i]],entries[i]))
                {
                    nodes.Remove(ids[i]);
                    UnityEngine.Object.Destroy(entries[i].gameObject);
                }
        }
    }
}
