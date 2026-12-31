using System;
using UnityEngine;
using Potion.Boxing;

public static class VerifyBroadcastMotion
{
    static void Check(bool ok, string label)
    {
        if (!ok) throw new Exception("Broadcast motion: " + label);
    }

    public static void Run()
    {
        var room = new GameObject("Broadcast motion test").transform;
        var cam = new GameObject("Feed").AddComponent<Camera>();
        cam.enabled = false;
        cam.transform.SetParent(room, false);
        try
        {
            var d = new ShotDirector();
            room.rotation = Quaternion.Euler(0, 38, 0);
            foreach (float scale in new float[] { .1f, 1, 10, 20 })
            {
                room.localScale = Vector3.one * scale;
                d.Mode = ShotDirector.Shot.Auto;
                d.Compose(cam, room, 0, null);
                Vector3 eye = cam.transform.localPosition;
                Quaternion rotation = cam.transform.localRotation;
                d.Move(cam, Vector2.zero, Vector2.zero, 0, .05f);
                Check(d.Mode == ShotDirector.Shot.Auto, "idle auto");
                d.Move(cam, Vector2.right, Vector2.zero, 0, .05f);
                d.Compose(cam, room, 12, null);
                Vector3 step = Quaternion.Inverse(rotation) * (cam.transform.localPosition - eye);
                Check(d.Mode == ShotDirector.Shot.Custom && step.x > .01f && Mathf.Abs(step.y) < .0001f &&
                    Mathf.Abs(step.z) < .0001f && Quaternion.Dot(rotation, cam.transform.localRotation) > .9999f, "pan right");
                d.Move(cam, -Vector2.right, Vector2.zero, 0, .05f);
                d.Move(cam, Vector2.up, Vector2.zero, 0, .05f);
                Check(Vector3.Dot(d.Eye - eye, rotation * Vector3.up) > .01f, "pan up");
                d.Move(cam, -Vector2.up, Vector2.zero, 0, .05f);
                Check(Vector3.Distance(eye, d.Eye) < .0001f, "pan reversal");
                Vector3 target = d.Target;
                float radius = Vector3.Distance(d.Eye, target);
                d.Move(cam, Vector2.zero, Vector2.one, 1, .05f);
                d.Compose(cam, room, 15, null);
                Check(d.Target == target && Mathf.Abs(Vector3.Distance(d.Eye, target) - radius) < .001f &&
                    Mathf.Abs(Quaternion.Dot(rotation, cam.transform.localRotation)) < .9999f && cam.fieldOfView < 46, "orbit zoom");
                for (int i=0;i<50;i++) d.Move(cam, Vector2.zero, Vector2.up, 1, .1f);
                Check(d.Fov == 15 && Vector3.Cross(d.Target-d.Eye,Vector3.up).magnitude > .01f, "upper bound");
                for (int i=0;i<50;i++) d.Move(cam, Vector2.zero, -Vector2.up, -1, .1f);
                Check(d.Fov == 100, "lower bound");
                d.ResetView();
                d.Compose(cam, room, 20, null);
                Check(d.Mode == ShotDirector.Shot.Ringside && cam.fieldOfView == 39 &&
                    cam.transform.localPosition == new Vector3(-5.8f,2.85f,.5f), "home");
                Check(d.Capture(room, cam), "capture");
                Vector3 original = cam.transform.position;
                d.Move(cam, Vector2.one, Vector2.zero, 1, .05f);
                Check(cam.transform.position == original && d.Fov < 39, "source unchanged");
            }
            Debug.Log("SKYLINE CAMERA MOTION PASS pan orbit zoom home auto custom scale");
        }
        finally { UnityEngine.Object.DestroyImmediate(room.gameObject); }
    }
}
