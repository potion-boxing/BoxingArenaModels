using System;
using System.Reflection;
using System.Xml;
using UnityEngine;

namespace Potion.Boxing
{
    // Optional IPA integration. HSExtSave owns scene IO and the enclosing XML element.
    public sealed partial class NeoStudio
    {
        MethodInfo unregister;
        bool pendingLoad;
        string pendingJson;

        void OnEnable()
        {
#if VENUE_PACKS
            NativePicker.Install(venues, MapDirectory, Show, Clear);
#endif
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var api = assembly.GetType("HSExtSave.HSExtSave", false);
                if (api == null) continue;
                try
                {
                    var remove = api.GetMethod("UnregisterHandler", new[] { typeof(string) });
                    if (remove == null) continue;
                    foreach (var method in api.GetMethods(BindingFlags.Public | BindingFlags.Static))
                    {
                        var p = method.GetParameters();
                        if (method.Name != "RegisterHandler" || p.Length < 6 ||
                            p[3].ParameterType.Name != "ExtSaveSceneReadHandler" ||
                            p[5].ParameterType.Name != "ExtSaveSceneWriteHandler") continue;
                        var args = new object[p.Length];
                        args[0] = StudioCore.Id;
                        args[3] = Delegate.CreateDelegate(p[3].ParameterType, this, "ReadScene");
                        // Leave import unset so merging actors never replaces the active venue.
                        args[5] = Delegate.CreateDelegate(p[5].ParameterType, this, "WriteScene");
                        if (!true.Equals(method.Invoke(null, args))) continue;
                        unregister = remove;
                        Debug.Log("[Skyline HS1] HSExtSave scene settings ready");
                        return;
                    }
                }
                catch (Exception e) { Debug.LogWarning("[Skyline HS1] Scene registration: " + e.Message); }
            }
            Debug.LogWarning("[Skyline HS1] Scene settings unavailable. Check HSExtSave for StudioNEO.");
        }

        void Disconnect()
        {
            pendingLoad = false;
            pendingJson = null;
            if (unregister == null) return;
            try { unregister.Invoke(null, new object[] { StudioCore.Id }); }
            catch (Exception e) { Debug.LogWarning("[Skyline HS1] Scene disconnect: " + e.Message); }
            unregister = null;
        }

        void ReadScene(string path, XmlNode node)
        {
            // Defer map creation until Studio has finished resetting its scene.
            pendingLoad = true;
            pendingJson = node == null ? null : node.InnerText;
        }

        RopePanel ActivePanel()
        {
            // Destroy() leaves disabled panels attached until the end of the frame.
            foreach (var panel in GetComponents<RopePanel>()) if (panel.enabled) return panel;
            return null;
        }

        void WriteScene(string path, XmlTextWriter writer)
        {
            try
            {
                if (pendingLoad || current == null || !current.Root || reset.Changed()) return;
                var state = new VenueSettings();
#if VENUE_PACKS
                state.venue = venues.Selected;
#endif
                state.Capture(current, focus, scale, GetComponent<LightingPlugin>(),
                    GetComponent<BroadcastPlugin>(), ActivePanel());
                writer.WriteString(JsonUtility.ToJson(state));
            }
            catch (Exception e) { Debug.LogWarning("[Skyline HS1] Scene save: " + e.Message); }
        }

        void RestoreScene()
        {
            pendingLoad = false;
            string json = pendingJson;
            pendingJson = null;
            Clear();
            focus = true;
            scale = DefaultScale;
            try
            {
#if VENUE_PACKS
                venues.Selected = "";
#endif
                if (String.IsNullOrEmpty(json)) return;
                if (json.Length > 524288) throw new FormatException("Oversized settings");
                var state = JsonUtility.FromJson<VenueSettings>(json);
                state.Validate();
                focus = state.focus;
                scale = state.scale;
#if VENUE_PACKS
                venues.Selected = state.venue ?? "";
#endif
                Show(state.map);
                if (current != null) state.Apply(current, GetComponent<LightingPlugin>(),
                    GetComponent<BroadcastPlugin>(), ActivePanel());
            }
            catch (Exception e)
            {
                Clear();
                focus = true;
                scale = DefaultScale;
                Debug.LogWarning("[Skyline HS1] Invalid scene settings: " + e.Message);
            }
        }
    }
}
