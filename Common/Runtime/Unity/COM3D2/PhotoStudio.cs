using BepInEx;
using BepInEx.Configuration;
using System;
using System.IO;
using UnityEngine;

namespace Potion.Boxing
{
#if CM3D2
    [BepInPlugin(StudioCore.Id, "Skyline Core for CM3D2", StudioCore.Version)]
    [BepInProcess("CM3D2x64.exe")]
    [BepInProcess("CM3D2x86.exe")]
#else
    [BepInPlugin(StudioCore.Id, "Skyline Core for COM3D2", StudioCore.Version)]
    [BepInProcess("COM3D2x64.exe")]
    [BepInProcess("COM3D2OHx64.exe")]
#endif
    public sealed class PhotoStudio : BaseUnityPlugin
    {
#if VENUE_PACKS
        readonly VenueCatalog venues = new VenueCatalog();
#endif
        SkylineSet active;
        const float DefaultScale = 1f;
        PhotoSets sets;
        ConfigEntry<KeyCode> removeBackground, toggleCrowd;

        void Awake()
        {
            removeBackground = Config.Bind<KeyCode>("Shortcuts", "RemoveBackground", KeyCode.Backspace,
                "Ctrl + Shift + this key removes the Skyline background. None disables the shortcut.");
            toggleCrowd = Config.Bind<KeyCode>("Shortcuts", "ToggleCrowd", KeyCode.K,
                "Ctrl + Shift + this key toggles the arena crowd. None disables the shortcut.");
#if !CM3D2
            // BepInEx persists defaults too. Migrate once so a later explicit C survives.
            var migrated = Config.Bind<bool>("Migration", "CrowdKey121", false,
                "Tracks the one-time change of the default crowd shortcut from C to K.");
            if (!migrated.Value)
            {
                if (toggleCrowd.Value == KeyCode.C && removeBackground.Value != KeyCode.K)
                    toggleCrowd.Value = KeyCode.K;
                migrated.Value = true;
            }
#endif
            sets = new PhotoSets(Path.GetDirectoryName(Info.Location));
#if !CM3D2
            PhotoHooks.Install(delegate (string name) { Show(name); return active == null ? null : active.Root; }, Clear);
#endif
        }
        string layout;
        float scale = DefaultScale;
        bool focus = true;

        void Clear()
        {
            if (sets != null) sets.Background(null, null);
            if (active != null) active.Dispose();
            active = null;
        }

#if CM3D2
        // Original Maid uses a separate overlay. Never replace or delete the host background.
        void Shortcut(string name)
        {
            if (name == null) Clear();
            else Show(name);
        }

        void OnLevelWasLoaded(int level) { OnStageExit(); }
        void OnDisable() { OnStageExit(); }
        void OnStageExit()
        {
            Clear();
            if (sets != null) sets.Clear();
        }
#else
        void Shortcut(string name) { PhotoHooks.Shortcut(name); }

        void OnDestroy()
        {
            PhotoHooks.Shortcut(null);
            PhotoHooks.Uninstall();
        }
        void OnEnable() { UnityEngine.SceneManagement.SceneManager.activeSceneChanged += SceneChanged; }
        void OnDisable()
        {
            UnityEngine.SceneManagement.SceneManager.activeSceneChanged -= SceneChanged;
            PhotoHooks.Shortcut(null);
            if (sets != null) sets.Clear();
        }
        void SceneChanged(UnityEngine.SceneManagement.Scene oldScene, UnityEngine.SceneManagement.Scene newScene)
        {
            PhotoHooks.Shortcut(null);
            sets.Clear();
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
#if VENUE_PACKS
                next = PhotoSets.Load(venues.DirectoryFor(Path.GetDirectoryName(Info.Location)), name, layer);
#else
                if (name == "Venue" || name == "Arena" || name == "Ring")
                    next = PhotoSets.Load(Path.GetDirectoryName(Info.Location), name, layer);
                else
                    next = StudioSet.Load(Path.GetDirectoryName(Info.Location), name, layer);
#endif
                PhotoSets.PlaceBackground(next, name, focus, scale);
                layout = name;
                Clear();
                active = next;
                active.Root.transform.SetParent(transform, true);
                sets.Background(active.Root.transform, name);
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
            sets.Poll();
            if (!(Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) ||
                !(Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) return;
#if VENUE_PACKS
            if (Input.GetKeyDown(KeyCode.PageDown) || Input.GetKeyDown(KeyCode.PageUp))
            {
                var old = active;
                string previous = venues.Selected;
                venues.Cycle(Path.GetDirectoryName(Info.Location), Input.GetKeyDown(KeyCode.PageUp) ? -1 : 1);
                Shortcut(active != null && active.Root ? layout : "Arena");
                if (active == old) venues.Selected = previous;
                return;
            }
#endif
            if (removeBackground.Value != KeyCode.None && Input.GetKeyDown(removeBackground.Value)) Shortcut(null);
            else if (Input.GetKeyDown(KeyCode.Alpha1)) Shortcut("Arena");
            else if (Input.GetKeyDown(KeyCode.Alpha2)) Shortcut("Training");
            else if (Input.GetKeyDown(KeyCode.Alpha3)) Shortcut("WeighIn");
#if CM3D2
            else if (Input.GetKeyDown(KeyCode.V)) Shortcut("Venue");
            else if (Input.GetKeyDown(KeyCode.I)) Shortcut("Ring");
#endif
            else if (active != null && active.Root)
            {
                if (toggleCrowd.Value != KeyCode.None && Input.GetKeyDown(toggleCrowd.Value)) active.Toggle("Crowd");
                else if (Input.GetKeyDown(KeyCode.Alpha5)) active.Toggle("Ceiling");
                else if (Input.GetKeyDown(KeyCode.Alpha6)) active.Toggle("Walls");
                else if (Input.GetKeyDown(KeyCode.Alpha7)) focus = !focus;
                else if (Input.GetKeyDown(KeyCode.Minus)) scale = Mathf.Max(.1f, scale / 1.1f);
                else if (Input.GetKeyDown(KeyCode.Equals)) scale = Mathf.Min(20f, scale * 1.1f);
                else if (Input.GetKeyDown(KeyCode.Alpha8)) scale = scale > 5f ? 1f : 10f;
                else if (Input.GetKeyDown(KeyCode.Alpha9)) { scale = DefaultScale; focus = true; }
                else return;
                PhotoSets.PlaceBackground(active, layout, focus, scale);
            }
        }
    }
}
