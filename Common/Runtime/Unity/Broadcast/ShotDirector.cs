using UnityEngine;

namespace Potion.Boxing
{
    public sealed class ShotDirector
    {
        public enum Shot { Auto, Wide, Ringside, Corner, Custom }
        public Shot Mode;
        public float Interval = 6, Fov = 46;
        public Vector3 Eye = new Vector3(0, 4, -9), Target = new Vector3(0, 2, 0);
        public bool Capture(Transform room, Camera source)
        {
            if (!room || !source || source.targetTexture || source.orthographic) return false;
            Eye = room.InverseTransformPoint(source.transform.position);
            Target = room.InverseTransformPoint(source.transform.position + source.transform.forward);
            Fov = source.fieldOfView;
            Mode = Shot.Custom;
            return true;
        }
        public void Compose(Camera cam, Transform room, float seconds, Transform walker)
        {
            Vector3 eye, look = new Vector3(0, 2, 0);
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
                else if (shot == Shot.Ringside) { eye = new Vector3(-5.8f, 2.85f, .5f); angle = 39; }
                else if (shot == Shot.Corner) eye = new Vector3(5.8f, 4.8f, 5.8f);
                else eye = new Vector3(0, 5.1f, -9.8f);
            }
            cam.transform.localPosition = eye;
            cam.transform.localRotation = Quaternion.LookRotation(look - eye);
            cam.fieldOfView = angle;
        }
    }
}
