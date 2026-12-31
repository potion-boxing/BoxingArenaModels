using UnityEngine;
using Object = UnityEngine.Object;

namespace Potion.Boxing
{
    public sealed class ArenaFeed
    {
        public readonly ShotDirector Director = new ShotDirector();
        public int Width = 960, Fps = 24;
        public bool Enabled;
        public string Error;
        public Camera Camera { get; private set; }
        public RenderTexture Picture { get; private set; }
        public int Frames { get; private set; }
        public readonly MeshRenderer[] Screens = new MeshRenderer[8];
        Transform room;
        Material surface;
        float next, start;

        public void Stop()
        {
            if (Camera) { Camera.targetTexture = null; Object.Destroy(Camera.gameObject); }
            if (Picture) { Picture.Release(); Object.Destroy(Picture); }
            for (int i = 0; i < Screens.Length; ++i)
            {
                if (Screens[i]) { Screens[i].enabled = false; Object.Destroy(Screens[i].gameObject); }
                Screens[i] = null;
            }
            if (surface) Object.Destroy(surface);
            surface = null;
            Camera = null;
            Picture = null;
            room = null;
            next = 0;
        }
        void Create(Transform arena, float now)
        {
            room = arena;
            start = now;
            var shader = Shader.Find("Unlit/Texture");
            if (!shader || !shader.isSupported) shader = Shader.Find("Sprites/Default");
            if (!shader || !shader.isSupported) throw new System.InvalidOperationException("No display shader");
            Picture = new RenderTexture(Width, Width * 9 / 16, 24);
            if (!Picture.Create()) throw new System.InvalidOperationException("Cannot allocate video texture");
            surface = new Material(shader);
            surface.mainTexture = Picture;
            Camera = new GameObject("Skyline broadcast camera").AddComponent<Camera>();
            Camera.enabled = false;
            Camera.transform.SetParent(room, false);
            Camera.targetTexture = Picture;
            Camera.aspect = 16f / 9;
            Camera.clearFlags = CameraClearFlags.SolidColor;
            Camera.backgroundColor = Color.black;
            Camera.useOcclusionCulling = false;
            for (int i = 0; i < Screens.Length; ++i) Screens[i] = Display(i);
        }
        MeshRenderer Display(int index)
        {
            // Same four outward-facing center panels and four inward-facing wall screens as Skyline.
            bool wall = index >= 4;
            Vector3 axis = Quaternion.Euler(0, index * 90 + (wall ? 45 : 0), 0) * Vector3.forward;
            float width = wall ? 12.6f : 7.32f;
            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.name = "Skyline program " + index;
            quad.layer = room.gameObject.layer;
            var collider = quad.GetComponent<Collider>();
            if (collider) { collider.enabled = false; Object.Destroy(collider); }
            quad.transform.SetParent(room, false);
            quad.transform.localPosition = axis * (wall ? 27.29f : 3.91f) + Vector3.up * (wall ? 12.42f : 8.75f);
            quad.transform.localRotation = Quaternion.LookRotation(wall ? axis : -axis);
            quad.transform.localScale = new Vector3(width, width * 9 / 16, 1);
            var display = quad.GetComponent<MeshRenderer>();
            display.sharedMaterial = surface;
            display.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            display.receiveShadows = false;
            return display;
        }
        static int Axis(KeyCode positive, KeyCode negative)
        {
            return (Input.GetKey(positive) ? 1 : 0) - (Input.GetKey(negative) ? 1 : 0);
        }

        public void PollControls()
        {
            if (!Enabled || !Camera || !room || room != StudioCore.Arena ||
                !(Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) ||
                !(Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) return;
            if (Input.GetKey(KeyCode.Home)) { Director.ResetView(); return; }
            Director.Move(Camera,
                new Vector2(Axis(KeyCode.D, KeyCode.A), Axis(KeyCode.W, KeyCode.S)),
                new Vector2(Axis(KeyCode.LeftArrow, KeyCode.RightArrow), Axis(KeyCode.UpArrow, KeyCode.DownArrow)),
                Axis(KeyCode.PageUp, KeyCode.PageDown), Time.unscaledDeltaTime);
        }

        public void Tick(float now)
        {
            var arena = StudioCore.Arena;
            if (!Enabled || !arena || arena != room || (Picture && Picture.width != Width))
                if (Picture || Camera || surface) Stop();
            if (!Enabled || !arena || now < next) return;
            try
            {
                if (!Camera) Create(arena, now);
                var actor = StudioCore.Walker(0);
                Director.Compose(Camera, room, now - start, actor ? actor : StudioCore.Walker(1));
                float scale = Mathf.Abs(room.lossyScale.x);
                Camera.nearClipPlane = .04f * scale;
                Camera.farClipPlane = 350 * scale;
                var view = UnityEngine.Camera.main;
                Camera.cullingMask = (view ? view.cullingMask : ~0) & ~(1 << 5);
                // Never sample the render target while writing to it.
                foreach (var screen in Screens) screen.enabled = false;
                try { Camera.Render(); }
                finally { foreach (var screen in Screens) if (screen) screen.enabled = true; }
                next = now + 1f / Mathf.Max(1, Fps);
                ++Frames;
                Error = null;
            }
            catch (System.Exception ex)
            {
                Error = ex.Message;
                Enabled = false;
                Stop();
                Debug.LogException(ex);
            }
        }
    }
}
