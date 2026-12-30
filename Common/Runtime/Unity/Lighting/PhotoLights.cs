#if HS1 || HS2 || COM3D2
#define STUDIO_ROOM
#endif
using UnityEngine;
using System.Collections.Generic;
using Object = UnityEngine.Object;

namespace Potion.Boxing
{
    // The host owns its character light, environment and post effects.
    // The only borrowed component is the sun shipped in this map.
    public sealed class PhotoLights
    {
        public static readonly string[] Names = { "Default", "Match", "Entrance", "Training", "Cinematic", "Custom" };
#if STUDIO_ROOM
        readonly RingOnly dim=new RingOnly();
        bool ownSun;
        static System.Type Actor { get { return StudioCore.ActorType; } }
        public bool Enabled;
        public bool CanDim { get { return dim.Available; } }
        int MapMask { get { return 1<<room.gameObject.layer; } }
#else
        static readonly string[] Maps = { "Arena", "Training", "WeighIn" };
        static readonly System.Type Actor = System.Type.GetType("ChaControl, Assembly-CSharp");
        public bool Enabled = true;
        public bool CanDim { get { return Ready && Map == "Arena" && room.Find("Ring"); } }
        int MapMask { get { return 1 << 11; } }
#endif
        public int Preset { get; private set; }
        public string Map { get; private set; }
        public float MapPower = 1, SpotPower = 1.45f, ActorPower = .96f, Pitch = 24, Yaw = 311;
        public Color Tint = Color.white;
        public bool RingOnly;
        float lastPower;
        Color lastTint;
        Quaternion lastAngle;
        public bool Ready { get { return room && room.gameObject.activeInHierarchy && sun; } }
        public bool HasActors { get; private set; }
        public bool SharedLayer { get { return HasActors && actorMask == 0; } }
        public Light Key { get; private set; }
        public Light Spot { get; private set; }
        public Light East { get; private set; }
        Transform room;
        Light sun;
        float next, originalPower, existing;
        Color originalColor;
        Quaternion originalAngle;
        int actorMask;
        bool applied, manual;
#if !STUDIO_ROOM
        readonly Dictionary<Renderer, MaterialPropertyBlock> saved = new Dictionary<Renderer, MaterialPropertyBlock>();

#endif
        public void Select(int mode)
        {
            Preset = mode;
            manual = true;
            if (mode == 5) return;
            MapPower = new float[] { 1, 1.12f, .42f, 1.15f, .56f }[mode];
            SpotPower = new float[] { 1.45f, 2.15f, .55f, 1.22f, 1.75f }[mode];
            ActorPower = new float[] { .96f, 1.12f, .86f, 1, 1.04f }[mode];
            Pitch = mode == 4 ? 38 : 24;
            Yaw = mode == 4 ? 235 : 311;
            Tint = mode == 4 ? new Color(1, .83f, .67f) : mode == 2 ? new Color(.72f, .82f, 1) : Color.white;
        }

        static Light Make(Transform parent, string name, LightType type)
        {
            var obj = new GameObject("Skyline photo " + name);
            obj.transform.SetParent(parent, false);
            var light = obj.AddComponent<Light>();
            light.enabled = false;
            light.type = type;
            light.renderMode = LightRenderMode.ForcePixel;
            light.shadows = LightShadows.Soft;
            light.shadowStrength = type == LightType.Spot ? .8f : 1;
            light.shadowBias = type == LightType.Spot ? .002f : .05f;
            light.shadowNormalBias = type == LightType.Spot ? .8f : .4f;
            light.shadowNearPlane = type == LightType.Spot ? .1f : .2f;
            return light;
        }

#if STUDIO_ROOM
        // StudioNEOV2 packages contain their own directional light next to the map.
        // Background items without a map light use a private one while enabled.
        void Bind()
        {
            Transform current=StudioCore.Room;
            if (!current || !current.gameObject.activeInHierarchy) current=null;
            if (current!=room || Map!=null && (!current || Map!=StudioCore.MapName || !sun)) Clear();
            if (!current) return;
            dim.Bind(StudioCore.Arena);
            if (!Ready)
            {
                room=current;
                Map=StudioCore.MapName;
#if HS2
                Transform source=room.parent ? room.parent.Find("Directional Light_01") : null;
                if(source && room.Find("Skyline Boxing | potion-boxing | "+Map))
                    sun=source.GetComponent<Light>();
#endif
                ownSun=!sun;
                if(ownSun) sun=Make(room,"map",LightType.Directional);
                if(!manual){Select(Map=="Training"?3:0);manual=false;}
            }
            if (!dim.Available) RingOnly=false;
            dim.Set(RingOnly);
        }
#else
        void Discover()
        {
            foreach (var light in Object.FindObjectsOfType<Light>())
            {
                if (light.name != "Sunlight" || light.type != LightType.Directional) continue;
                var map = light.transform.parent;
                if (!map) continue;
                foreach (string title in Maps)
                {
                    if (!map.Find("Skyline Boxing | potion-boxing | " + title)) continue;
                    var set = map.Find("Room");
                    if (!set || !set.gameObject.activeInHierarchy) continue;
                    room = set;
                    sun = light;
                    Map = title;
                    if (!manual) { Select(title == "Training" ? 3 : 0); manual = false; }
                    RingOnly = false;
                    return;
                }
            }
        }

#endif
        void ScanActors()
        {
            actorMask = 0;
            existing = 0;
            HasActors = false;
            if (Actor == null) return;
            foreach (Component actor in Object.FindObjectsOfType(Actor))
            {
#if COM3D2
                if (!PhotoRig.Visible(actor)) continue;
#endif
                foreach (var r in actor.GetComponentsInChildren<SkinnedMeshRenderer>())
                    if (r.enabled) actorMask |= 1 << r.gameObject.layer;
            }
            HasActors = actorMask != 0;
            // Never add a second directional light to layers shared by actors and the map.
            actorMask &= ~(MapMask | (1 << 5));
            if (actorMask == 0) return;
            foreach (var light in Object.FindObjectsOfType<Light>())
                if (light != Key && light.isActiveAndEnabled && light.type == LightType.Directional &&
                    (light.cullingMask & actorMask) != 0)
                    existing = Mathf.Max(existing, light.intensity * light.color.maxColorComponent);
        }

        void Pool(Light lamp, Vector3 center)
        {
            lamp.transform.localPosition = center + 7 * Vector3.up;
            lamp.transform.localRotation = Quaternion.Euler(90, 0, 0);
            lamp.range = 22.68f * Mathf.Abs(room.lossyScale.x);
            lamp.spotAngle = RingOnly ? 72 : 136;
            lamp.cullingMask = MapMask;
            lamp.color = Tint;
            lamp.intensity = SpotPower;
            lamp.enabled = SpotPower > 0;
        }

#if !STUDIO_ROOM
        void House(bool dim)
        {
            if (!dim)
            {
                foreach (var entry in saved)
                    if (entry.Key) entry.Key.SetPropertyBlock(entry.Value.isEmpty ? null : entry.Value);
                saved.Clear();
                return;
            }
            if (saved.Count != 0) return;
            foreach (Transform group in room)
            {
                if (group.name != "Set" && group.name != "Crowd" && group.name != "Backdrop" &&
                    group.name != "Ceiling" && group.name != "Walls") continue;
                foreach (var r in group.GetComponentsInChildren<Renderer>(true))
                {
                    var mat = r.sharedMaterial;
                    if (!mat || !mat.HasProperty("_Color")) continue;
                    var original = new MaterialPropertyBlock();
                    r.GetPropertyBlock(original);
                    saved.Add(r, original);
                    var dark = new MaterialPropertyBlock();
                    r.GetPropertyBlock(dark);
                    float ratio = group.name == "Crowd" ? .018f : .055f;
                    Color c = mat.color;
                    dark.SetColor("_Color", new Color(c.r * ratio, c.g * ratio, c.b * ratio, c.a));
                    if (mat.HasProperty("_EmissionColor"))
                        dark.SetColor("_EmissionColor", mat.GetColor("_EmissionColor") * ratio);
                    r.SetPropertyBlock(dark);
                }
            }
        }

#endif
        public void Tick(float now)
        {
#if STUDIO_ROOM
            Bind();
            if (!Ready || !Enabled) { Restore();return; }
            if (ownSun)
            {
                sun.cullingMask=MapMask;
                sun.enabled=true;
            }
            if (!applied || now>=next)
            {
                next=now+.5f;
                ScanActors();
            }
#else
            if (!Ready && (applied || Map != null)) Clear();
            if (now >= next)
            {
                next = now + .5f;
                if (!Ready) Discover();
                if (Ready) ScanActors();
            }
            if (!Ready) return;
            if (!Enabled) { Restore(); return; }
#endif
            if (!applied)
            {
                lastPower = -1;
                lastTint = Color.clear;
                lastAngle = new Quaternion();
                originalPower = sun.intensity;
                originalColor = sun.color;
                originalAngle = sun.transform.localRotation;
                applied = true;
            }
            if (!Key) Key = Make(room, "character", LightType.Directional);
            if (!Spot) Spot = Make(room, "main", LightType.Spot);
            if (Map == "Training" && !East) East = Make(room, "east", LightType.Spot);
#if !STUDIO_ROOM
            if (Map != "Arena" || !room.Find("Ring")) RingOnly = false;
            House(RingOnly);
#endif
            var angle = Quaternion.Euler(Pitch, Yaw, 0);
            if (lastTint != Tint) sun.color = lastTint = Tint;
            if (lastPower != MapPower) sun.intensity = lastPower = MapPower;
            if (lastAngle != angle) sun.transform.localRotation = lastAngle = angle;
            Key.cullingMask = actorMask;
            Key.color = Tint;
            Key.intensity = Mathf.Max(0, ActorPower - existing);
            Key.transform.localRotation = sun.transform.localRotation;
            Key.enabled = actorMask != 0 && Key.intensity > .001f;
#if COM3D25 || HS1
            const float stand=.20f;
#else
            const float stand = .16f;
#endif
            Pool(Spot, Map == "WeighIn" ? new Vector3(0, stand, 2.5f) : Map == "Training" ?
                new Vector3(-5.65f, 1, 14.15f) : Vector3.up);
            if (East) Pool(East, new Vector3(5.65f, 1, 14.15f));
        }

        void Restore()
        {
            if (!applied) return;
#if STUDIO_ROOM
            if (ownSun && sun) sun.enabled=false;
#else
            House(false);
#endif
            if (sun)
            {
                if (Mathf.Approximately(sun.intensity, lastPower)) sun.intensity = originalPower;
                if (sun.color == lastTint) sun.color = originalColor;
                if (sun.transform.localRotation == lastAngle) sun.transform.localRotation = originalAngle;
            }
            if (Key) Key.enabled = false;
            if (Spot) Spot.enabled = false;
            if (East) East.enabled = false;
            applied = false;
        }
        static void Release(Light lamp)
        {
            if (!lamp) return;
            if (Application.isPlaying) Object.Destroy(lamp.gameObject);
            else Object.DestroyImmediate(lamp.gameObject);
        }

        public void Clear()
        {
            Restore();
#if STUDIO_ROOM
            if (ownSun) Release(sun);
            dim.Clear();
            RingOnly=false;
            ownSun=false;
#endif
            foreach (var lamp in new[] { Key, Spot, East }) Release(lamp);
            Key = Spot = East = sun = null;
            room = null;
            Map = null;
            actorMask = 0;
            HasActors = false;
            next = 0;
        }
    }
}
