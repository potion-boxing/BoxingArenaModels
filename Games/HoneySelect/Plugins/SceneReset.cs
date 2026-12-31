using System;
using System.Reflection;
using UnityEngine;

namespace Potion.Boxing
{
    // StudioNEO can reset its data without unloading the Unity scene.
    internal sealed class SceneReset
    {
        const BindingFlags Members = BindingFlags.Public | BindingFlags.NonPublic;
        static int generation;
        static bool hooked;
        int initialGeneration;
        object studio, scene;
        FieldInfo field;
        PropertyInfo property;

        static void AfterReset() { ++generation; }

        static Type Find(string name)
        {
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var type = assembly.GetType(name, false);
                if (type != null) return type;
            }
            return null;
        }

        // Use the host's already loaded Harmony if available. Never ship or load another version.
        static bool Hook(Type studioType)
        {
            var target = studioType.GetMethod("InitScene", Members | BindingFlags.Instance,
                null, new[] { typeof(bool) }, null);
            var harmony = Find("HarmonyLib.Harmony") ?? Find("Harmony.HarmonyInstance");
            if (target == null || harmony == null) return false;
            var method = harmony.Assembly.GetType(harmony.Namespace + ".HarmonyMethod", true);
            var callback = typeof(SceneReset).GetMethod("AfterReset", BindingFlags.NonPublic | BindingFlags.Static);
            foreach (var patch in harmony.GetMethods())
            {
                if (patch.Name != "Patch" || patch.IsStatic) continue;
                var parameters = patch.GetParameters();
                if (parameters.Length < 3 || parameters[0].ParameterType != typeof(MethodBase) ||
                    parameters[2].ParameterType != method) continue;
                var id = new object[] { StudioCore.Id };
                var owner = harmony.Namespace == "HarmonyLib" ? Activator.CreateInstance(harmony, id)
                    : harmony.GetMethod("Create").Invoke(null, id);
                var args = new object[parameters.Length];
                args[0] = target;
                args[2] = Activator.CreateInstance(method, new object[] { callback });
                patch.Invoke(owner, args);
                return true;
            }
            return false;
        }

        public SceneReset()
        {
            initialGeneration = generation;
            var type = Find("Studio.Studio");
            if (type == null) return;
            if (!hooked)
            {
                try { hooked = Hook(type); }
                catch (Exception e) { Debug.LogWarning("[Skyline HS1] InitScene hook: " + e.Message); }
            }
            if (hooked) return;
            try
            {
                var instance = type.GetProperty("Instance", Members | BindingFlags.Static | BindingFlags.FlattenHierarchy);
                if (instance != null) studio = instance.GetValue(null, null);
                field = type.GetField("sceneInfo", Members | BindingFlags.Instance);
                property = type.GetProperty("sceneInfo", Members | BindingFlags.Instance);
                scene = Read();
            }
            catch (Exception e) { Debug.LogWarning("[Skyline HS1] sceneInfo: " + e.Message); }
            Debug.Log("[Skyline HS1] InitScene hook unavailable. Watching scene replacement only.");
        }

        object Read()
        {
            if (studio == null) return null;
            if (field != null) return field.GetValue(studio);
            return property == null ? null : property.GetValue(studio, null);
        }

        public bool Changed()
        {
            if (generation != initialGeneration) return true;
            if (scene == null) return false;
            if (studio is UnityEngine.Object && !(UnityEngine.Object)studio) return true;
            try { return !ReferenceEquals(scene, Read()); }
            catch (Exception e)
            {
                scene = null;
                Debug.LogWarning("[Skyline HS1] Scene tracking disabled: " + e.Message);
                return false;
            }
        }
    }
}
