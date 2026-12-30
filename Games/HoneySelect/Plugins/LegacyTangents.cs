using UnityEngine;

namespace Potion.Boxing
{
    // Unity 5.3 lacks Mesh.RecalculateTangents. Preserve the PVC normal maps.
    internal static class LegacyTangents
    {
        internal static Vector4[] Build(Vector3[] p, Vector3[] n, Vector2[] uv, int[] indices)
        {
            var s = new Vector3[p.Length];
            var t = new Vector3[p.Length];
            for (int i = 0; i < indices.Length; i += 3)
            {
                int a = indices[i], b = indices[i + 1], c = indices[i + 2];
                Vector2 u = uv[b] - uv[a], v = uv[c] - uv[a];
                float det = u.x * v.y - u.y * v.x;
                if (Mathf.Abs(det) < 1e-10f) continue;
                Vector3 e = p[b] - p[a], f = p[c] - p[a];
                Vector3 ds = (v.y * e - u.y * f) / det, dt = (u.x * f - v.x * e) / det;
                s[a] += ds; s[b] += ds; s[c] += ds;
                t[a] += dt; t[b] += dt; t[c] += dt;
            }
            var result = new Vector4[p.Length];
            for (int i = 0; i < p.Length; ++i)
            {
                Vector3 axis = Vector3.ProjectOnPlane(s[i], n[i]).normalized;
                if (axis.sqrMagnitude < .5f)
                    axis = Vector3.Cross(n[i], Mathf.Abs(n[i].y) < .9f ? Vector3.up : Vector3.right).normalized;
                float hand = Vector3.Dot(Vector3.Cross(n[i], axis), t[i]) < 0 ? -1 : 1;
                result[i] = new Vector4(axis.x, axis.y, axis.z, hand);
            }
            return result;
        }
    }
}
