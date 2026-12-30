using UnityEngine;

namespace Potion.Boxing
{
    public sealed class EntranceLights
    {
        public bool Enabled = true;
        public float Power = 1.65f, Radius = 1.55f, Range = 30;
        public readonly Color[] Colors = { new Color(.75f, .86f, 1), new Color(1, .8f, .73f) };
        public readonly Transform[] Selected = new Transform[2];
        readonly Vector3[] aim = new Vector3[2];
        readonly float[] levels = new float[2];
        readonly Light[] lamps = new Light[4];
        Transform room;
        public Light Lamp(int index) { return lamps[index]; }
        public void Clear()
        {
            for (int i = 0; i < lamps.Length; ++i)
            {
                if (lamps[i]) { lamps[i].enabled = false; Object.Destroy(lamps[i].gameObject); }
                lamps[i] = null;
            }
            for (int i = 0; i < 2; ++i) { levels[i] = 0; Selected[i] = null; }
            room = null;
        }
        Light Create(int index)
        {
            var lamp = new GameObject("Skyline walk light").AddComponent<Light>();
            lamp.enabled = false;
            lamp.transform.SetParent(room, false);
            lamp.type = LightType.Spot;
#if COM3D2
            lamp.shadows=index%2==0 ? LightShadows.Soft : LightShadows.None;
#else
            lamp.shadows = LightShadows.None;
#endif
            lamp.renderMode = LightRenderMode.ForcePixel;
            return lamps[index] = lamp;
        }
        public void Tick(float dt)
        {
            var next = StudioCore.Arena;
            if (room != next || (!next && lamps[0])) Clear();
            room = next;
            if (!room) return;
            for (int side = 0; side < 2; ++side)
            {
                if (!StudioCore.Available(Selected[side])) Selected[side] = null;
                var actor = Selected[side] ? Selected[side] : StudioCore.Walker(side);
                bool active = Enabled && actor;
                if (active)
                {
                    Vector3 p = room.InverseTransformPoint(actor.position);
                    aim[side] = levels[side] == 0 || (p - aim[side]).sqrMagnitude > 9 ? p :
                        Vector3.Lerp(aim[side], p, 1 - Mathf.Exp(-10 * dt));
                }
                levels[side] = Enabled ? Mathf.MoveTowards(levels[side], active ? 1 : 0, dt * (active ? 1.6f : .9f)) : 0;
                for (int j = 0; j < 2; ++j) Aim(side, j, Mathf.SmoothStep(0, 1, levels[side]));
            }
        }
        void Aim(int side, int kind, float level)
        {
            int index = 2 * side + kind;
            var lamp = lamps[index];
            if (level <= 0) { if (lamp) lamp.enabled = false; return; }
            if (!lamp) lamp = Create(index);
            var p = aim[side];
            var front = Vector3.ProjectOnPlane(-p, Vector3.up).normalized;
            float sign = side == 0 ? 1 : -1;
            var origin = kind == 0 ? new Vector3(11.31f * sign, 6.90f, -18.91f * sign) :
                p + front * 2.6f + Vector3.up * .85f;
            var delta = p - origin;
            lamp.transform.localPosition = origin;
            lamp.transform.localRotation = Quaternion.LookRotation(delta);
            lamp.range = (kind == 0 ? Range : 7) * Mathf.Abs(room.lossyScale.x);
            lamp.spotAngle = Mathf.Clamp(2 * Mathf.Atan(Radius / Mathf.Max(1, delta.magnitude)) * Mathf.Rad2Deg, 9, 55);
            lamp.intensity = level * Power * (kind == 0 ? 1 : .81818f);
            lamp.color = Colors[side];
            lamp.enabled = true;
        }
    }
}
