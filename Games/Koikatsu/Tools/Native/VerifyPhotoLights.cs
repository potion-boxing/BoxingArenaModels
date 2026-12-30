using Potion.Boxing;
using UnityEngine;

public static class VerifyPhotoLights
{
    static void Check(bool ok, string why)
    {
        if (!ok) throw new System.Exception("Photo lights " + why);
    }

    static void ScaleCheck(Transform room, PhotoLights photo, Transform actor)
    {
        var scale = new WorldScale();
        var start = room.localPosition;
        var size = room.localScale;
        var anchor = room.InverseTransformPoint(room.parent.position);
        actor.position = new Vector3(1, 2, 3);
        var feed = new ArenaFeed();
        if (photo.Map == "Arena")
        {
            StudioCore.Refresh();
            feed.Enabled = true;
            feed.Director.Mode = ShotDirector.Shot.Wide;
            feed.Tick(0);
        }
        scale.Apply(KeyCode.Equals);
        Check(Mathf.Abs(room.localScale.x - 1.1f) < .001f, "increase");
        scale.Apply(KeyCode.Minus);
        Check(Mathf.Abs(room.localScale.x - 1) < .001f, "decrease");
        scale.Apply(KeyCode.Alpha8);
        photo.Tick(1.1f);
        Check(room.localScale == size * 10 && actor.position == new Vector3(1, 2, 3) &&
            actor.localScale == Vector3.one, "10x / actor");
        Check(Vector3.Distance(room.TransformPoint(anchor), room.parent.position) < .001f, "standing mark");
        Check(Mathf.Abs(photo.Spot.range - 226.8f) < .01f, "spot range");
        if (feed.Enabled)
        {
            feed.Tick(1);
            Check(feed.Camera && feed.Picture && feed.Error == null &&
                Mathf.Abs(feed.Camera.farClipPlane - 3500) < .1f &&
                Vector3.Distance(feed.Camera.transform.position, room.TransformPoint(new Vector3(0, 5.1f, -9.8f))) < .01f, "scaled broadcast");
            feed.Enabled = false;
            feed.Tick(2);
        }
        if (photo.Map != "WeighIn")
        {
            var root = room.Find(photo.Map == "Arena" ? "SkylineRopes_Main" : "SkylineRopes_West");
            var rig = new RopeRig(root);
            var top = rig.Node(3, 12);
            var hips = new GameObject("cf_j_hips").transform;
            var chest = new GameObject("cf_j_spine03").transform;
            hips.SetParent(actor, false);
            chest.SetParent(actor, false);
            var bodies = new StudioBodies();
            bodies.Refresh();
            var contact = new RopeContact(rig);
            foreach (float distance in new[] { 1.1f, .2f })
            {
                chest.position = top - Vector3.right * distance;
                hips.position = chest.position - Vector3.up * .42f;
                contact.Begin();
                bodies.Sample(contact, root);
                contact.Step(1f / 60);
                Check(contact.Loaded == (distance > 1 ? 0 : 1), "10x contact " + distance);
                contact.Clear();
            }
            Object.DestroyImmediate(hips.gameObject);
            Object.DestroyImmediate(chest.gameObject);
        }
        scale.Apply(KeyCode.Alpha8);
        Check(room.localScale == size, "1x");
        for (int i = 0; i < 60; i++) scale.Apply(KeyCode.Minus);
        Check(room.localScale == size * .1f, "minimum");
        for (int i = 0; i < 70; i++) scale.Apply(KeyCode.Equals);
        Check(room.localScale == size * 20, "maximum");
        scale.Apply(KeyCode.Alpha9);
        photo.Tick(1.2f);
        Check(room.localScale == size && room.localPosition == start, "reset");
        Debug.Log("SKYLINE SCALE PASS " + photo.Map);
    }

    public static void Run(Camera cam, Transform room, string title)
    {
        var photo = new PhotoLights();
        var sun = room.parent.Find("Sunlight").GetComponent<Light>();
        var before = sun.transform.localRotation;
        var actor = new GameObject("Lighting stand-in");
        actor.layer = 10;
        actor.AddComponent<ChaControl>();
        actor.AddComponent<SkinnedMeshRenderer>();
        var other = actor.AddComponent<Light>();
        other.type = LightType.Directional;
        other.cullingMask = 1 << 10;
        other.intensity = .35f;
        photo.Tick(1);
        ScaleCheck(room, photo, actor.transform);
        Check(photo.Ready && photo.Map == title && photo.HasActors, "map / actor");
        Check(photo.Key.enabled && photo.Key.cullingMask == (1 << 10) && Mathf.Abs(photo.Key.intensity + .35f - photo.ActorPower) < .001f, "actor supplement");
        Check(photo.Spot.cullingMask == 1 << 11 && (photo.East != null) == (title == "Training"), "coverage");
        Vector3 eye = new Vector3(-2.5f, 1.6f, -3.5f), aim = Vector3.up;
        VerifyStudioMaps.Capture(cam, eye, aim, title + "Default");
        other.intensity = 2;
        for (int i = 0; i < 6; i++)
        {
            photo.Select(i);
            photo.Tick(2 + i);
            Check(!photo.Key.enabled && photo.Preset == i && photo.Spot.enabled, "preset");
        }
        photo.Select(0);
        photo.RingOnly = true;
        photo.Tick(8);
        Check(photo.RingOnly == (title == "Arena"), "ring availability");
        if (title == "Arena")
        {
            var crowd = room.Find("Crowd").GetComponentInChildren<Renderer>();
            var block = new MaterialPropertyBlock();
            crowd.GetPropertyBlock(block);
            Check(!block.isEmpty && photo.Spot.spotAngle < 80, "blackout");
            VerifyStudioMaps.Capture(cam, eye, aim, title + "RingOnly");
            photo.RingOnly = false;
            photo.Tick(9);
            crowd.GetPropertyBlock(block);
            Check(block.isEmpty && photo.Spot.spotAngle > 130, "restore crowd");
            VerifyStudioMaps.Capture(cam, eye, aim, title + "Restored");
        }
        photo.Enabled = false;
        photo.Tick(10);
        Check(!photo.Spot.enabled && !photo.Key.enabled && Quaternion.Angle(before, sun.transform.localRotation) < .1f && other.intensity == 2, "restore");
        photo.Clear();
        actor.SetActive(false);
        Object.Destroy(actor);
        Debug.Log("SKYLINE PHOTO PASS " + title);
    }
}
