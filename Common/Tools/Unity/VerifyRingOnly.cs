using Potion.Boxing;
using UnityEngine;

public static class VerifyRingOnly
{
    public static void CheckPhoto(Transform room, string map, bool accessory = false)
    {
        var photo = new PhotoLights();
        var originalSun = room.parent ? room.parent.Find("Directional Light_01") : null;
        var sun = originalSun ? originalSun.GetComponent<Light>() : null;
        float saved = sun ? sun.intensity : -1;
        photo.Tick(0);
        if (!photo.Ready || photo.Enabled || photo.Spot || photo.Map != map)
            throw new System.Exception("Photo setup");
        if (map == "Arena")
        {
            photo.RingOnly = true;
            photo.Tick(.1f);
            if (!photo.CanDim || !photo.RingOnly) throw new System.Exception("Independent arena toggle");
        }
        photo.Enabled = true;
        for (int i = 0; i < 5; i++)
        {
            photo.Select(i);
            photo.Tick(1 + i);
            if (accessory && (photo.Spot.transform.localPosition + room.localPosition - 7 * Vector3.up).sqrMagnitude > .00001f)
                throw new System.Exception("Accessory light misses shooting mark " + map);
            if (!photo.Spot.enabled || Mathf.Abs(photo.Spot.range - 22.68f * room.lossyScale.x) > .001f ||
                photo.Spot.cullingMask != (1 << room.gameObject.layer) ||
                photo.Spot.intensity != photo.SpotPower || (photo.East != null) != (map == "Training") ||
                (sun && !Mathf.Approximately(sun.intensity, photo.MapPower)))
                throw new System.Exception("Photo preset " + i + " " + map);
        }
        photo.Select(5);
        photo.SpotPower = 0;
        photo.Tick(6);
        if (photo.Spot.enabled) throw new System.Exception("Custom power");
        photo.Enabled = false;
        photo.Tick(7);
        if (photo.Key.enabled || photo.Spot.enabled || (photo.East && photo.East.enabled) ||
            (sun && !Mathf.Approximately(sun.intensity, saved))) throw new System.Exception("Light restore");
        photo.Clear();
        if (photo.Ready) throw new System.Exception("Light cleanup");
        Debug.Log("SKYLINE PHOTO PRESETS PASS " + map);
    }

    public static void Test(Transform room)
    {
        var mode = new RingOnly();
        var crowd = room.Find("Crowd").GetComponentInChildren<Renderer>();
        var ring = room.Find("Ring").GetComponentInChildren<Renderer>(true);
        var original = new MaterialPropertyBlock();
        crowd.GetPropertyBlock(original);
        var block = new MaterialPropertyBlock();
        block.SetFloat("_SkylineTest", .63f);
        crowd.SetPropertyBlock(block);
        var before = new MaterialPropertyBlock();
        ring.GetPropertyBlock(before);
        mode.Bind(room);
        for (int i = 0; i < 2; i++)
        {
            mode.Set(true);
            mode.Bind(room);
            crowd.GetPropertyBlock(block);
            if (!mode.Enabled || block.GetVector("_Color").w <= 0 || block.GetVector("_Color").x > .04f)
                throw new System.Exception("Crowd blackout");
            ring.GetPropertyBlock(block);
            if (block.isEmpty != before.isEmpty || block.GetVector("_Color") != before.GetVector("_Color"))
                throw new System.Exception("Ring modified");
            if (i == 0) mode.Set(false);
            else mode.Bind(null);
            crowd.GetPropertyBlock(block);
            if (mode.Enabled || block.GetFloat("_SkylineTest") != .63f || block.GetVector("_Color") != Vector4.zero)
                throw new System.Exception("Restore Studio overrides");
        }
        crowd.SetPropertyBlock(original.isEmpty ? null : original);
        Debug.Log("SKYLINE RING ONLY PASS");
    }
}
