using UnityEngine;

namespace Potion.Boxing
{
    public sealed class ShotDirector
    {
        public enum Shot { Auto, Wide, Ringside, Corner, Custom }
        public Shot Mode;
        public float Interval = 6, Fov = 46;
        public Vector3 Eye = new Vector3(0, 4, -9), Target = new Vector3(0, 2, 0);
        static readonly Vector3 Center = new Vector3(0, 2, 0);
        static readonly Vector3 SideEye = new Vector3(-5.8f, 2.85f, .5f);
        const float SideFov = 39;

        public void ResetView()
        {
            Mode = Shot.Ringside;
            Eye = SideEye;
            Target = Center;
            Fov = SideFov;
        }

        // Use the last displayed frame for automatic shots, including entrance tracking.
        public void Move(Camera feed, Vector2 pan, Vector2 orbit, float zoom, float dt)
        {
            if (!feed || dt <= 0 || (pan == Vector2.zero && orbit == Vector2.zero && zoom == 0)) return;
            if (Mode != Shot.Custom)
            {
                Eye = feed.transform.localPosition;
                Vector3 forward = feed.transform.localRotation * Vector3.forward;
                Target = Eye + forward * Mathf.Max(1, Vector3.Dot(Center - Eye, forward));
                Fov = feed.fieldOfView;
                Mode = Shot.Custom;
            }
            Vector3 axis = Target - Eye;
            float radius = axis.magnitude;
            if (radius < .0001f) return;
            dt = Mathf.Min(.1f, dt);
            Fov = Mathf.Clamp(Fov - 40 * zoom * dt, 15, 100);
            if (orbit != Vector2.zero)
            {
                float yaw = Mathf.Atan2(axis.x, axis.z) * Mathf.Rad2Deg;
                float pitch = Mathf.Asin(Mathf.Clamp(-axis.y / radius, -1, 1)) * Mathf.Rad2Deg;
                yaw += orbit.x * 60 * dt;
                pitch = Mathf.Clamp(pitch + orbit.y * 60 * dt, -85, 85);
                axis = Quaternion.Euler(pitch, yaw, 0) * Vector3.forward * radius;
                Eye = Target - axis;
            }
            if (pan != Vector2.zero)
            {
                // Half a frame height per second in local space, independent of map scale.
                float step = radius * Mathf.Tan(.5f * Fov * Mathf.Deg2Rad) * dt;
                Vector3 delta = Quaternion.LookRotation(axis) * new Vector3(pan.x, pan.y, 0).normalized * step;
                Eye += delta;
                Target += delta;
            }
        }

        public bool Capture(Transform room, Camera source)
        {
            if (!room || !source || source.targetTexture || source.orthographic) return false;
            Eye = room.InverseTransformPoint(source.transform.position);
            Vector3 direction = room.InverseTransformDirection(source.transform.forward);
            Target = Eye + direction * Mathf.Max(1, Vector3.Dot(Center - Eye, direction));
            Fov = source.fieldOfView;
            Mode = Shot.Custom;
            return true;
        }
        public void Compose(Camera cam, Transform room, float seconds, Transform walker)
        {
            Vector3 eye, look = Center;
            float angle = 46;
            Shot shot = Mode;
            if (shot == Shot.Auto && walker)
            {
                look = room.InverseTransformPoint(walker.position);
                Vector3 direction = Vector3.ProjectOnPlane(-look, Vector3.up).normalized;
                eye = look + direction * 3.8f + Vector3.Cross(direction, Vector3.up) * 1.25f + Vector3.up * .45f;
                angle = 36;
            }
            else
            {
                if (shot == Shot.Auto) shot = (Shot)(1 + Mathf.FloorToInt(seconds / Mathf.Max(1, Interval)) % 3);
                if (shot == Shot.Custom) { eye = Eye; look = Target; angle = Fov; }
                else if (shot == Shot.Ringside) { eye = SideEye; angle = SideFov; }
                else if (shot == Shot.Corner) eye = new Vector3(5.8f, 4.8f, 5.8f);
                else eye = new Vector3(0, 5.1f, -9.8f);
            }
            cam.transform.localPosition = eye;
            cam.transform.localRotation = Quaternion.LookRotation(look - eye);
            cam.fieldOfView = angle;
        }
    }
}
