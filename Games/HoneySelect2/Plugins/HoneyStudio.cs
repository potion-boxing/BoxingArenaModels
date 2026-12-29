using BepInEx;
using System;
using System.IO;
using UnityEngine;

namespace Potion.Boxing
{
#if COM3D2
    [BepInPlugin(StudioCore.Id, "Skyline Core for COM3D2", StudioCore.Version)]
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
    public sealed class PhotoStudio : BaseUnityPlugin
#else
    [BepInPlugin(StudioCore.Id, "Skyline Core for HS2", StudioCore.Version)]
    [BepInProcess("StudioNEOV2.exe")]
    public sealed class HoneyStudio : BaseUnityPlugin
#endif
    {
        SkylineSet active;
#if COM3D2
        const float DefaultScale=1f;
        PhotoSets sets;
        void Awake()
        {
            sets=new PhotoSets(Path.GetDirectoryName(Info.Location));
            PhotoHooks.Install(delegate(string name) { Show(name); return active==null ? null : active.Root; },Clear);
        }
#else
        const float DefaultScale=10f;
        StudioMaps maps;
        void Awake() { maps=new StudioMaps(Show,Clear); }
        void LateUpdate() { maps.Sync(); }
#endif
        float scale = DefaultScale;
        bool focus = true;

        void Clear()
        {
#if COM3D2
            if (sets!=null) sets.Background(null,null);
#else
            StudioCore.SetRoom(null,null);
#endif
            if (active != null) active.Dispose();
            active=null;
#if !COM3D2
            if (maps!=null) maps.Detach();
#endif
        }

        void OnDestroy()
        {
            Clear();
#if !COM3D2
            if (maps!=null) maps.Dispose();
#else
            PhotoHooks.Uninstall();
#endif
        }
#if COM3D2
        void OnEnable() { UnityEngine.SceneManagement.SceneManager.activeSceneChanged += SceneChanged; }
        void OnDisable()
        {
            UnityEngine.SceneManagement.SceneManager.activeSceneChanged -= SceneChanged;
            if (sets!=null) sets.Clear();
            Clear();
        }
        void SceneChanged(UnityEngine.SceneManagement.Scene oldScene, UnityEngine.SceneManagement.Scene newScene)
        {
            sets.Clear();
            Clear();
        }
#endif

        void Show(string name)
        {
            SkylineSet next = null;
            try
            {
                int layer = LayerMask.NameToLayer("Map");
                if (layer < 0 || (Camera.main && (Camera.main.cullingMask & (1 << layer)) == 0))
                    layer = 0;
#if COM3D2
                if (name=="Venue" || name=="Arena")
                    next=PhotoSets.Load(Path.GetDirectoryName(Info.Location),name,layer);
                else
#endif
                next = StudioSet.Load(Path.GetDirectoryName(Info.Location), name, layer);
                next.Place(focus, scale);
                Clear();
                active = next;
#if COM3D2
                active.Root.transform.SetParent(transform, true);
#else
                maps.Attach(name,active.Root.transform);
#endif
#if COM3D2
                sets.Background(active.Root.transform,name);
#else
                StudioCore.SetRoom(active.Root.transform,name);
#endif
                Logger.LogInfo("Skyline Boxing loaded " + name);
            }
            catch (Exception e)
            {
                if (next != null) Clear();
                Logger.LogError(e);
            }
        }

        void Update()
        {
#if COM3D2
            sets.Poll();
#else
            if (active!=null) StudioCore.Poll();
            maps.Poll();
#endif
            if (!(Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) ||
                !(Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) return;
            if (Input.GetKeyDown(KeyCode.Alpha0)) Clear();
            else if (Input.GetKeyDown(KeyCode.Alpha1)) Show("Arena");
            else if (Input.GetKeyDown(KeyCode.Alpha2)) Show("Training");
            else if (Input.GetKeyDown(KeyCode.Alpha3)) Show("WeighIn");
            else if (active != null && active.Root)
            {
                if (Input.GetKeyDown(KeyCode.Alpha4)) active.Toggle("Crowd");
                else if (Input.GetKeyDown(KeyCode.Alpha5)) active.Toggle("Ceiling");
                else if (Input.GetKeyDown(KeyCode.Alpha6)) active.Toggle("Walls");
                else if (Input.GetKeyDown(KeyCode.Alpha7)) focus = !focus;
                else if (Input.GetKeyDown(KeyCode.Minus)) scale = Mathf.Max(.1f, scale/1.1f);
                else if (Input.GetKeyDown(KeyCode.Equals)) scale = Mathf.Min(20f, scale*1.1f);
                else if (Input.GetKeyDown(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
                else if (Input.GetKeyDown(KeyCode.Alpha9)) { scale=DefaultScale; focus=true; }
                else return;
                active.Place(focus, scale);
            }
        }
    }
}
