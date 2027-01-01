using System;
using UnityEngine;

namespace Potion.Boxing
{
    [Serializable]
    internal sealed class VenueSettings
    {
        [Serializable]
        public sealed class Ring
        {
            public bool free;
            public float radius;
            public string normal, unrestricted;
        }

        public int version, preset, shot, width, fps;
        public string map;
#if VENUE_PACKS
        public string venue;
#endif
        public float scale, power, spot, actor, pitch, yaw, intensity, radius, range, fov, interval;
        public bool focus, crowd, ceiling, walls, photo, ringOnly, entrances, live, automatic;
        public Color tint, red, blue;
        public Vector3 eye, target;
        // Unity 5 skips arrays of nested plugin types in dynamically loaded IPA assemblies.
        public string firstRing, secondRing;
        int RingCount { get { return map == "Arena" ? 1 : map == "Training" ? 2 : 0; } }

        static bool Visible(SkylineSet set, string name)
        {
            var group = set.Root.transform.Find(name);
            return group && group.gameObject.activeSelf;
        }

        public void Capture(SkylineSet set, bool centered, float size, LightingPlugin lights,
            BroadcastPlugin broadcast, RopePanel panel)
        {
            version = 1;
            map = StudioCore.MapName;
            scale = size;
            focus = centered;
            crowd = Visible(set, "Crowd");
            ceiling = Visible(set, "Ceiling");
            walls = Visible(set, "Walls");
            var p = lights.Photo;
            photo = p.Enabled;
            ringOnly = p.RingOnly;
            preset = p.Preset;
            power = p.MapPower;
            spot = p.SpotPower;
            actor = p.ActorPower;
            tint = p.Tint;
            yaw = p.Yaw;
            pitch = p.Pitch;
            var e = lights.EntrancesRig;
            entrances = e.Enabled;
            intensity = e.Power;
            radius = e.Radius;
            range = e.Range;
            blue = e.Colors[0];
            red = e.Colors[1];
            var feed = broadcast.Feed;
            live = feed.Enabled;
            width = feed.Width;
            fps = feed.Fps;
            var d = feed.Director;
            shot = (int)d.Mode;
            eye = d.Eye;
            target = d.Target;
            fov = d.Fov;
            interval = d.Interval;
            automatic = panel && panel.Automatic;
            for (int i = 0; i < RingCount; i++)
            {
                int index = map == "Arena" ? 0 : i + 1;
                var rig = panel.SceneRig(index);
                var settings = new Ring { free = rig.Free, radius = panel.SceneDrag(index).Radius,
                    normal = rig.ScenePose(false), unrestricted = rig.ScenePose(true) };
                if (i == 0) firstRing = JsonUtility.ToJson(settings);
                else secondRing = JsonUtility.ToJson(settings);
            }
        }

        static bool Within(float value, float min, float max) { return value >= min && value <= max; }
        static bool Valid(Color c)
        {
            return Within(c.r, 0, 1) && Within(c.g, 0, 1) && Within(c.b, 0, 1);
        }

        public void Validate()
        {
            if (version != 1 || (map != "Arena" && map != "Training" && map != "WeighIn") ||
                !Within(scale, .1f, 20) || !Within(preset, 0, 5) || !Within(shot, 0, 4) ||
                !Within(power, 0, 3) || !Within(spot, 0, 5) || !Within(actor, 0, 3) ||
                !Within(pitch, 0, 90) || !Within(yaw, 0, 360) || !Valid(tint) || !Valid(blue) || !Valid(red) ||
                !Within(intensity, 0, 8) || !Within(radius, .3f, 4) || !Within(range, 8, 50) ||
                !Within(fov, .01f, 179.99f) || !Within(interval, 2, 20) ||
                !Within((eye - target).sqrMagnitude, .000001f, 1e12f) ||
                (RingCount > 0 && String.IsNullOrEmpty(firstRing)) ||
                (RingCount > 1 && String.IsNullOrEmpty(secondRing)))
                throw new FormatException("Unknown scene version or invalid values");
        }

        public void Apply(SkylineSet set, LightingPlugin lights, BroadcastPlugin broadcast, RopePanel panel)
        {
            if (crowd != Visible(set, "Crowd")) set.Toggle("Crowd");
            if (ceiling != Visible(set, "Ceiling")) set.Toggle("Ceiling");
            if (walls != Visible(set, "Walls")) set.Toggle("Walls");
            for (int i = 0; i < RingCount; i++)
            {
                int index = map == "Arena" ? 0 : i + 1;
                var rig = panel.SceneRig(index);
                var saved = JsonUtility.FromJson<Ring>(i == 0 ? firstRing : secondRing);
                if (!Within(saved.radius, .4f, 1.7f)) throw new FormatException("Invalid rope radius");
                panel.SceneDrag(index).Radius = saved.radius;
                rig.ReadPose(saved.normal);
                if (!String.IsNullOrEmpty(saved.unrestricted))
                {
                    rig.SetFree(true);
                    rig.ReadPose(saved.unrestricted);
                    rig.SetFree(saved.free);
                }
            }
            if (panel) panel.SetAutomatic(automatic);
            var p = lights.Photo;
            p.Tick(Time.unscaledTime); // Bind the new room before restoring blackout.
            p.Select(preset);
            p.Enabled = photo;
            p.RingOnly = ringOnly;
            p.MapPower = power;
            p.SpotPower = spot;
            p.ActorPower = actor;
            p.Tint = tint;
            p.Yaw = yaw;
            p.Pitch = pitch;
            var e = lights.EntrancesRig;
            e.Enabled = entrances;
            e.Power = intensity;
            e.Radius = radius;
            e.Range = range;
            e.Colors[0] = blue;
            e.Colors[1] = red;
            broadcast.SetQuality(width, fps);
            broadcast.Feed.Enabled = live;
            var d = broadcast.Feed.Director;
            d.Mode = (ShotDirector.Shot)shot;
            d.Eye = eye;
            d.Target = target;
            d.Fov = fov;
            d.Interval = interval;
        }
    }
}
