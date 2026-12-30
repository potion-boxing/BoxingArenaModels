using System.Collections.Generic;
using UnityEngine;

namespace Potion.Boxing
{
    // Preserve each renderer's property overrides, including overrides made by Studio.
    public sealed class RingOnly
    {
        readonly Dictionary<Renderer, MaterialPropertyBlock> saved = new Dictionary<Renderer, MaterialPropertyBlock>();
        Transform arena;
        public bool Enabled { get { return saved.Count != 0; } }
        public bool Available { get; private set; }

        public void Bind(Transform next)
        {
            if (arena == next && next) return;
            if (!arena && !next && !Available && !Enabled) return;
            Clear();
            arena = next;
            // Earlier HS2 packages batch parts of the ring into the venue.
            Available = arena && arena.Find("Ring") && arena.Find("Crowd");
        }

        public void Set(bool enabled)
        {
            if (enabled == Enabled) return;
            if (!enabled)
            {
                foreach (var pair in saved)
                    if (pair.Key) pair.Key.SetPropertyBlock(pair.Value.isEmpty ? null : pair.Value);
                saved.Clear();
                return;
            }
            if (!Available || !arena) return;
            foreach (Transform group in arena)
            {
                if (group.name != "Crowd" && group.name != "Backdrop" && group.name != "Set" &&
                    group.name != "Ceiling" && group.name != "Walls") continue;
                float ratio = group.name == "Crowd" ? .018f : .055f;
                foreach (var r in group.GetComponentsInChildren<Renderer>(true))
                {
                    var mat = r.sharedMaterial;
                    if (!mat || !mat.HasProperty("_Color")) continue;
                    var original = new MaterialPropertyBlock();
                    r.GetPropertyBlock(original);
                    saved.Add(r, original);
                    var dim = new MaterialPropertyBlock();
                    r.GetPropertyBlock(dim);
                    Color c = mat.color;
                    dim.SetColor("_Color", new Color(c.r * ratio, c.g * ratio, c.b * ratio, c.a));
                    if (mat.HasProperty("_EmissionColor"))
                        dim.SetColor("_EmissionColor", mat.GetColor("_EmissionColor") * ratio);
                    r.SetPropertyBlock(dim);
                }
            }
        }

        public void Clear()
        {
            Set(false);
            arena = null;
            Available = false;
        }
    }
}
