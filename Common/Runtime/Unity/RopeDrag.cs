using UnityEngine;

namespace Potion.Boxing
{
    // Screen coordinates use the Unity camera convention (origin at bottom left).
    public sealed class RopeDrag
    {
        public struct Hit
        {
            public int line;
            public float index;
            internal float distance, depth;
            public Vector3 Point(RopeRig rig)
            {
                int j = Mathf.Min(RopeRig.Spans - 1, Mathf.FloorToInt(index));
                return Vector3.Lerp(rig.Node(line, j), rig.Node(line, j + 1), index - j);
            }
        }

        public static bool Pick(Camera cam, RopeRig rig, Vector2 cursor, out Hit hit)
        {
            hit = new Hit();
            if (!cam || !rig.Root || !cam.pixelRect.Contains(cursor)) return false;
            float best = float.PositiveInfinity, depth = float.PositiveInfinity;
            float pixels = Mathf.Abs(cam.projectionMatrix.m11) * cam.pixelHeight * .5f;
            float radius = rig.Root.TransformVector(Vector3.up * .025f).magnitude;
            for (int line = 0; line < 16; ++line)
            {
                Vector3 b = cam.WorldToScreenPoint(rig.Node(line, 0));
                for (int j = 1; j <= RopeRig.Spans; ++j)
                {
                    Vector3 a = b;
                    b = cam.WorldToScreenPoint(rig.Node(line, j));
                    if (Mathf.Min(a.z, b.z) <= cam.nearClipPlane || Mathf.Max(a.z, b.z) > cam.farClipPlane) continue;
                    Vector2 chord = b - a;
                    float u = Mathf.Clamp01(Vector2.Dot(cursor - (Vector2)a, chord) / Mathf.Max(.00001f, chord.sqrMagnitude));
                    // Projective correction for an oblique rope at close range.
                    float f = cam.orthographic ? u : u * a.z / Mathf.Lerp(b.z, a.z, u);
                    float z = Mathf.Lerp(a.z, b.z, f);
                    float dist = Vector2.Distance(cursor, (Vector2)a + u * chord);
                    float tolerance = Mathf.Max(8, 3 + radius * pixels / (cam.orthographic ? 1 : z));
                    if (dist > tolerance || dist > best + .01f || (Mathf.Abs(dist - best) < .01f && z >= depth)) continue;
                    best = dist;
                    depth = z;
                    hit.distance = dist;
                    hit.depth = z;
                    hit.line = line;
                    hit.index = j - 1 + f;
                }
            }
            return best < float.PositiveInfinity;
        }

        public Hit Grab { get; private set; }
        public bool Active { get; private set; }
        public bool CanUndo { get { return previous != null && !Active; } }
        // Skyline and Underground use the same loaded rope profile.
        public float Radius = .85f;
        internal const float OutLimit = .30f, UpLimit = .12f;
        readonly Vector3[] result = new Vector3[RopeRig.Spans + 1];
        Vector3 atGrip;
        float response, nearPost;
        readonly RopeRig rig;
        Vector3[] prior, previous, original;
        int previousLine;
        Vector2 start, last;
        Vector3 anchor;
        bool frontal;
        bool outward, moved;
        readonly float[] weight = new float[RopeRig.Spans + 1];

        public RopeDrag(RopeRig target) { rig = target; }

        internal static float Tension(int j, float grip, float spread2)
        {
            float length = RopeRig.Spans * RopeRig.Pitch;
            float x = j * RopeRig.Pitch;
            float tension = x <= grip ? x / Mathf.Max(.001f, grip) :
                (length - x) / Mathf.Max(.001f, length - grip);
            float dx = x - grip;
            return .75f * tension + .25f * Mathf.Exp(-dx * dx / spread2);
        }

        public void Begin(Camera cam, Hit hit, Vector2 mouse, bool shift)
        {
            Grab = hit;
            original = prior = rig.Snapshot(hit.line);
            anchor = hit.Point(rig);
            Vector3 tangent = rig.Root.TransformDirection(Vector3.Cross(RopeRig.Normal[hit.line / 4], Vector3.up));
            frontal = Mathf.Abs(Vector3.Dot(cam.ScreenPointToRay(cam.WorldToScreenPoint(anchor)).direction, tangent)) < .18f;
            last = mouse;
            start = mouse;
            outward = shift;
            moved = false;
            Active = true;
            // Use the settled, loaded shape from both arena rigs. The straps
            // follow the whole span and must never act as extra anchors.
            float length = RopeRig.Spans * RopeRig.Pitch;
            float grip = hit.index * RopeRig.Pitch;
            // The original nine-control rig has no free joint within
            // 1/8 span of a post. Bound the slope at our finer resolution.
            nearPost = Mathf.Clamp01(Mathf.Min(grip, length - grip) / (length / 8));
            float spread2 = Mathf.Max(.01f, Radius * Radius);
            for (int j = 1; j < RopeRig.Spans; ++j)
            {
                float distance = j * RopeRig.Pitch - grip;
                weight[j] = rig.Free ? Mathf.Exp(-distance * distance / spread2) : Tension(j, grip, spread2);
            }
            int left = Mathf.Min(RopeRig.Spans - 1, Mathf.FloorToInt(hit.index));
            float f = hit.index - left;
            response = Mathf.Lerp(weight[left], weight[left + 1], f);
            atGrip = Vector3.Lerp(prior[left], prior[left + 1], f);
        }

        // Blend towards the full load, instead of adding a bump on each drag.
        // At the fractional grip the response is linear until the load limit.
        float Fraction(float change, float current, float limit)
        {
            if (limit == 0 || Mathf.Abs(change) < .000001f) return 0;
            float room = limit * response - Mathf.Sign(change) * current;
            return room <= .00001f ? 0 : Mathf.Clamp01(Mathf.Abs(change) / room);
        }

        public void Move(Camera cam, Vector2 cursor)
        {
            Move(cam, cursor, outward);
        }

        public void Move(Camera cam, Vector2 cursor, bool shift)
        {
            if (!Active || !rig.Root || !cam) return;
            if (shift != outward)
            {
                // Start a new segment without reinterpreting earlier mouse travel.
                Vector3[] saved = original;
                Begin(cam, Grab, last, shift);
                original = saved;
            }
            last = cursor;
            Vector3 n = RopeRig.Normal[Grab.line / 4];
            Vector3 screen = cam.WorldToScreenPoint(anchor);
            Vector2 travel = cursor - start;
            Vector3 world = cam.ScreenToWorldPoint(screen + new Vector3(travel.x, travel.y, 0)) - cam.ScreenToWorldPoint(screen);
            float unit = rig.Root.TransformVector(n).magnitude;
            float vertical = travel.y == 0 ? 0 : Vector3.Dot(world, cam.transform.up);
            // At a face-on view the screen projection is singular. Right means
            // outward and left means inward. Shift always uses vertical travel.
            Vector3 delta = outward ? n * (vertical / unit) :
                n * (Vector3.Dot(world, cam.transform.right) / unit) +
                Vector3.up * (vertical / rig.Root.TransformVector(Vector3.up).magnitude);
            if (!outward && !frontal)
            {
                // Intersect the cursor ray with the fixed cross section through
                // the grip. This also preserves the click offset between joints.
                Vector3 axis = rig.Root.TransformDirection(Vector3.Cross(n, Vector3.up));
                Ray ray = cam.ScreenPointToRay(screen + new Vector3(travel.x, travel.y, 0));
                float denom = Vector3.Dot(ray.direction, axis);
                if (Mathf.Abs(denom) > .001f)
                {
                    float t = Vector3.Dot(anchor - ray.origin, axis) / denom;
                    if (t > 0) delta = rig.Root.InverseTransformVector(ray.GetPoint(t) - anchor);
                }
            }
            if (travel.sqrMagnitude < .0001f) delta = Vector3.zero;
            moved = false;
            float lateral = Vector3.Dot(delta, n);
            float dx = Fraction(lateral, Vector3.Dot(atGrip, n), OutLimit * nearPost);
            float dy = Fraction(delta.y, atGrip.y, UpLimit * nearPost);
            for (int j = 1; j < RopeRig.Spans; ++j)
            {
                if (rig.Free)
                {
                    // Add a local bend without flattening earlier pulls. Both posts stay fixed.
                    float scale = response > .0001f ? weight[j] / Mathf.Max(.25f, response) : 0;
                    result[j] = Vector3.ClampMagnitude(prior[j] + (n * lateral + Vector3.up * delta.y) * scale, RopeRig.FreeLimit);
                    if ((result[j] - original[j]).sqrMagnitude > 1e-10f) moved = true;
                    continue;
                }
                float x = Vector3.Dot(prior[j], n);
                float y = prior[j].y;
                // No sliding along the rope. Preserve legacy offsets on load,
                // phasing any longitudinal component out as the grip changes.
                Vector3 oldSlide = prior[j] - n * x - Vector3.up * y;
                result[j] = Vector3.ClampMagnitude(n * Mathf.Lerp(x, Mathf.Sign(lateral) * OutLimit * nearPost * weight[j], dx)
                    + Vector3.up * Mathf.Lerp(y, Mathf.Sign(delta.y) * UpLimit * nearPost * weight[j], dy)
                    + oldSlide * (1 - Mathf.Max(dx, dy)), RopeRig.LegacyPullLimit);
                if ((result[j] - original[j]).sqrMagnitude > 1e-10f) moved = true;
            }
            rig.Restore(Grab.line, result);
        }

        public void End(bool cancel)
        {
            if (!Active) return;
            if (cancel || !moved)
            {
                if (rig.Root) rig.Restore(Grab.line, original);
            }
            else { previous = original; previousLine = Grab.line; }
            Active = false;
        }

        public void Undo()
        {
            if (CanUndo) rig.Restore(previousLine, previous);
            previous = null;
        }

        public void Forget() { previous = null; }
    }
}
