using System;
using System.Collections.Generic;
using UnityEngine;

namespace Potion.Boxing
{
    public static class PhotoRig
    {
        public static readonly Type ActorType = Resolve();
        static readonly System.Reflection.PropertyInfo visibility =
            ActorType == null ? null : ActorType.GetProperty("Visible");

        static Type Resolve()
        {
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var type = assembly.GetType("Maid", false);
                if (type != null && typeof(Component).IsAssignableFrom(type)) return type;
            }
            return null;
        }

        public static bool Visible(Component owner)
        {
            return visibility == null || visibility.PropertyType != typeof(bool) ||
                (bool)visibility.GetValue(owner, null);
        }

        public static Dictionary<string, Transform> Index(Component actor)
        {
            var bones = new Dictionary<string, Transform>(StringComparer.OrdinalIgnoreCase);
            foreach (Transform t in actor.GetComponentsInChildren<Transform>(true))
            {
                if (!t.name.StartsWith("Bip01 ", StringComparison.OrdinalIgnoreCase)) continue;
                string name = t.name.Substring(6);
                if (!bones.ContainsKey(name)) bones.Add(name, t);
            }
            return bones;
        }

        public static Transform Find(Dictionary<string, Transform> bones, params string[] names)
        {
            Transform bone;
            foreach (string name in names)
                if (bones.TryGetValue(name, out bone)) return bone;
            return null;
        }
    }
}
