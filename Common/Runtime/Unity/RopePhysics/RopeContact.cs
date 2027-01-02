using System;
using UnityEngine;

namespace Potion.Boxing
{
    // All calculations use the posed ring's local metres. Sample the manual
    // line, not last frame's compressed skin, to avoid contact chatter.
    internal sealed class RopeContact
    {
        const int Count = RopeRig.Spans + 1;
        readonly RopeRig rig;
        readonly Vector2[] target = new Vector2[16 * Count];
        // A fast pose edit can travel farther than the spring in one frame.
        // Constrain the joints bracketing the body, damp the free span/release.
        const float MaxContact = RopeRig.MaxContact;
        readonly float[] minimum = new float[16 * Count];
        readonly Vector2[] position = new Vector2[16 * Count];
        readonly Vector2[] velocity = new Vector2[16 * Count];
        readonly Bounds[] bounds = new Bounds[16];
        int active, loaded, revision;
        public int Loaded { get; private set; }

        public RopeContact(RopeRig rig) { this.rig = rig; }

        public void Begin()
        {
            // Discard spring momentum from the previous pose before sampling.
            if (revision != rig.ContactRevision)
            {
                revision = rig.ContactRevision;
                ResetMotion();
            }
            Array.Clear(target, 0, target.Length);
            Array.Clear(minimum, 0, minimum.Length);
            loaded = Loaded = 0;
            for (int line = 0; line < 16; ++line)
            {
                Bounds box = new Bounds(rig.BasePoint(line, 0), Vector3.zero);
                for (int j = 1; j < Count; ++j) box.Encapsulate(rig.BasePoint(line, j));
                bounds[line] = box;
            }
        }

        // Sphere samples span the torso, upper arms, forearms and hands.
        // The hips / feet reference excludes people standing outside the ring.
        public void Sample(Vector3 center, float radius, Vector3 inside, bool arm)
        {
            float r = radius + .032f;
            for (int line = 0; line < 16; ++line)
            {
                if (bounds[line].SqrDistance(center) > MaxContact * MaxContact) continue;
                int side = line / 4;
                Vector3 n = RopeRig.Normal[side];
                if (Vector3.Dot(inside, n) > 3.075f) continue;
                Vector3 axis = Vector3.Cross(n, Vector3.up);
                float along = Vector3.Dot(center, axis);
                if (Mathf.Abs(along) >= 2 * RopeRig.Step) continue;
                // Bracket the contact using the actual FK and drag positions.
                int lo = 0, hi = RopeRig.Spans;
                while (hi - lo > 1)
                {
                    int mid = (hi + lo) / 2;
                    if (Vector3.Dot(rig.BasePoint(line, mid), axis) < along) lo = mid;
                    else hi = mid;
                }
                Vector3 a = rig.BasePoint(line, lo), b = rig.BasePoint(line, hi);
                float f = Mathf.InverseLerp(Vector3.Dot(a, axis), Vector3.Dot(b, axis), along);
                Vector3 d = center - Vector3.Lerp(a, b, f);
                float x = Vector3.Dot(d, n), y = d.y;
#if HS2
                // The broad phase also sees limbs on the far side of the rope.
                // Require contact with the posed line before resolving outward
                // or downward. Testing each axis separately admits diagonal gaps.
                if (x*x+y*y >= r*r) continue;
#endif
                bool down = arm && Mathf.Abs(x) < r && y >= -r && y < r &&
                    (y >= Mathf.Abs(x) || Mathf.Abs(x) < r * .65f);
                float force;
                if (down)
                {
                    float depth = Mathf.Sqrt(Mathf.Max(0, r * r - x * x)) - y;
                    force = Mathf.Min(RopeRig.MaxUp, depth);
                }
                else
                {
                    if (Mathf.Abs(y) >= r || x > MaxContact - radius) continue;
                    force = Mathf.Min(MaxContact, x + Mathf.Sqrt(Mathf.Max(0, r * r - y * y)));
                }
                if (force <= .00001f) continue;
                if ((loaded & (1 << line)) == 0) ++Loaded;
                loaded |= 1 << line;
                float grip = (lo + f) * RopeRig.Pitch;
                // Normalize at the fractional grip so interpolation between
                // two skin joints cannot reduce the requested clearance.
                float left = lo == 0 ? 0 : RopeDrag.Tension(lo, grip, .85f * .85f);
                float right = hi == RopeRig.Spans ? 0 : RopeDrag.Tension(hi, grip, .85f * .85f);
                float gain = Mathf.Lerp(left, right, f);
                if (gain < .0001f) continue;
                force = Mathf.Min(down ? RopeRig.MaxUp : MaxContact, force / gain);
                for (int j = 1; j < RopeRig.Spans; ++j)
                {
                    bool bracket = j == lo || j == hi;
                    float profile = RopeDrag.Tension(j, grip, .85f * .85f);
                    // Spread the immediate correction along the taut span.
                    float load = force * profile;
                    int id = line * Count + j;
                    // Adjacent spheres and multiple actors never sum forces.
                    if (down) target[id].y = Mathf.Min(target[id].y, -load);
                    else
                    {
                        target[id].x = Mathf.Max(target[id].x, load);
                        minimum[id] = Mathf.Max(minimum[id], bracket ? load : load * .92f);
                    }
                }
            }
        }

        public void Step(float dt)
        {
            if (rig.Held) return;
            dt = Mathf.Clamp(dt, 0, .067f);
            int steps = Mathf.Max(1, Mathf.CeilToInt(dt * 120));
            float h = dt / steps;
            active |= loaded;
            for (int line = 0; line < 16; ++line)
            {
                if ((active & (1 << line)) == 0) continue;
                bool moving = false;
                for (int j = 1; j < RopeRig.Spans; ++j)
                {
                    int id = line * Count + j;
                    Vector2 p = position[id], v = velocity[id], goal = target[id];
                    for (int sub = 0; sub < steps; ++sub)
                    {
                        v += (190f * (goal - p) - 15f * v) * h;
                        v.x = Mathf.Clamp(v.x, -2, 2);
                        v.y = Mathf.Clamp(v.y, -2, 2);
                        p += v * h;
                        if (p.x < 0 || p.x > MaxContact) { p.x = Mathf.Clamp(p.x, 0, MaxContact); v.x = 0; }
                        if (p.y > 0 || p.y < -RopeRig.MaxUp) { p.y = Mathf.Clamp(p.y, -RopeRig.MaxUp, 0); v.y = 0; }
                    }
                    if (p.x < minimum[id]) { p.x = minimum[id]; v.x = 0; }
                    if ((goal - p).sqrMagnitude < 1e-8f && v.sqrMagnitude < 1e-6f)
                    { p = goal; v = Vector2.zero; }
                    else moving = true;
                    if (position[id].x != p.x || position[id].y != p.y) rig.Contact(line, j, p);
                    position[id] = p;
                    velocity[id] = v;
                }
                if (!moving && (loaded & (1 << line)) == 0) active &= ~(1 << line);
            }
        }

        public void Clear()
        {
            if (rig.Root && !rig.Held)
                for (int line = 0; line < 16; ++line)
                    if ((active & (1 << line)) != 0)
                        for (int j = 1; j < RopeRig.Spans; ++j) rig.Contact(line, j, Vector2.zero);
            ResetMotion();
        }

        void ResetMotion()
        {
            Array.Clear(position, 0, position.Length);
            Array.Clear(velocity, 0, velocity.Length);
            active = loaded = Loaded = 0;
        }
    }
}
