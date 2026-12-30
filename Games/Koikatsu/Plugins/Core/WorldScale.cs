using UnityEngine;

namespace Potion.Boxing
{
    // Map stays under Studio control. Its local origin is the shooting mark.
    public sealed class WorldScale
    {
        static readonly string[] Maps = { "Arena", "Training", "WeighIn" };
        Transform room;
        Vector3 position, size;
        float factor = 1;

        public void Poll()
        {
            if (StudioCore.Pressed(KeyCode.Minus)) Apply(KeyCode.Minus);
            else if (StudioCore.Pressed(KeyCode.Equals)) Apply(KeyCode.Equals);
            else if (StudioCore.Pressed(KeyCode.Alpha8)) Apply(KeyCode.Alpha8);
            else if (StudioCore.Pressed(KeyCode.Alpha9)) Apply(KeyCode.Alpha9);
        }

        static Transform FindRoom()
        {
            foreach (var light in Object.FindObjectsOfType<Light>())
            {
                if (light.name != "Sunlight") continue;
                var map = light.transform.parent;
                if (!map) continue;
                foreach (var title in Maps)
                {
                    if (!map.Find("Skyline Boxing | potion-boxing | " + title)) continue;
                    var candidate = map.Find("Room");
                    if (candidate && candidate.gameObject.activeInHierarchy) return candidate;
                }
            }
            return null;
        }

        public void Apply(KeyCode key)
        {
            if (!room || !room.gameObject.activeInHierarchy)
            {
                Clear();
                room = FindRoom();
                if (!room) return;
                position = room.localPosition;
                size = room.localScale;
            }
            switch (key)
            {
                case KeyCode.Minus: factor = Mathf.Max(.1f, factor / 1.1f); break;
                case KeyCode.Equals: factor = Mathf.Min(20f, factor * 1.1f); break;
                case KeyCode.Alpha8: factor = factor > 5f ? 1f : 10f; break;
                case KeyCode.Alpha9: Clear(); return;
                default: return;
            }
            room.localScale = size * factor;
            room.localPosition = position * factor;
        }

        public void Clear()
        {
            if (room)
            {
                room.localScale = size;
                room.localPosition = position;
            }
            room = null;
            factor = 1;
        }
    }
}
