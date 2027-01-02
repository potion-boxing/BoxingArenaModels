using System;
using UnityEngine;

namespace Potion.Boxing
{
    public sealed class RopePanel : MonoBehaviour
    {
        readonly RopeRig[] rigs = new RopeRig[3];
        readonly StudioBodies bodies = new StudioBodies();
        readonly RopeContact[] contacts = new RopeContact[3];
        bool automatic = true;
        readonly RopeDrag[] drags = new RopeDrag[3];
        static readonly string[] Modes = { "Drag rope", "FK bones" };
        int mode, captured;
        bool release;
        static readonly string[] Levels = { "1  Low", "2", "3", "4  High" };
        static readonly Color Active = new Color(.24f, .84f, .79f);
        Rect window = new Rect(20, 60, 344, 474);
        int ring, side, level = 3, handle = 1;
        bool visible;
        string message = "";
        float presetNoticeUntil;
        float refresh;
        GUIStyle heading, label, button;
        Texture2D background;

        public void Toggle()
        {
            if (visible) Finish(false);
            visible = !visible;
            if (visible) Refresh();
        }

        internal RopeRig SceneRig(int index) { return rigs[index]; }

#if HS1
        internal bool Automatic { get { return automatic; } }
        internal RopeDrag SceneDrag(int index) { return drags[index]; }

        internal bool BlocksMenu(Vector2 point)
        {
            float scale = Mathf.Min(1, Screen.width / 352f, Screen.height / 562f);
            return enabled && visible && window.Contains(point / scale);
        }
#endif
        internal static readonly Type Controller = ResolveController();

        static Type ResolveController()
        {
            // StudioNEOV2 may load Studio types separately from the game scripts.
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
#if COM3D2
                Type type=assembly.GetType("UltimateOrbitCamera",false);
#else
                Type type = assembly.GetType("Studio.CameraControl", false);
#endif
                if (type != null && typeof(Behaviour).IsAssignableFrom(type)) return type;
            }
            return null;
        }

#if HS2
        readonly CameraInput input=new CameraInput(Controller);
        void PauseCamera()
        {
            if (Controller==null) return;
            var cam=View();
            var control=cam ? cam.GetComponent(Controller) as Behaviour : null;
            if (!control) control=UnityEngine.Object.FindObjectOfType(Controller) as Behaviour;
            if (control && control.enabled) input.Capture(control);
        }
        void ResumeCamera() { input.Release(); }
#else
        Behaviour paused;
        void PauseCamera()
        {
            if (paused || Controller == null) return;
            var cam = View();
            var ctrl = cam ? cam.GetComponent(Controller) as Behaviour : null;
            if (!ctrl) ctrl = UnityEngine.Object.FindObjectOfType(Controller) as Behaviour;
            if (!ctrl || !ctrl.enabled) return;
            paused = ctrl;
            ctrl.enabled = false;
        }

        void ResumeCamera()
        {
            if (paused) paused.enabled = true;
            paused = null;
        }
#endif

        // Hover, camera capture and mouse-down use the same ring selection.
        bool PickRing(Camera cam, Vector2 mouse, out int target, out RopeDrag.Hit hit)
        {
            target = -1;
            hit = new RopeDrag.Hit();
            if (ring == 0)
            {
                target = 0;
                return RopeDrag.Pick(cam, rigs[0], mouse, out hit);
            }
            for (int i = 1; i < rigs.Length; ++i)
            {
                var rig = rigs[i];
                RopeDrag.Hit candidate;
                if (rig == null || !rig.Root || !rig.Root.gameObject.activeInHierarchy ||
                    !RopeDrag.Pick(cam, rig, mouse, out candidate)) continue;
                if (target >= 0 && (candidate.distance > hit.distance + .01f ||
                    (Mathf.Abs(candidate.distance - hit.distance) < .01f && candidate.depth >= hit.depth))) continue;
                target = i;
                hit = candidate;
            }
            return target >= 0;
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.R) &&
                (Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) &&
                (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) Toggle();
            if ((visible || automatic) && Time.unscaledTime >= refresh) Refresh();
            // Studio reads mouse state in LateUpdate before IMGUI takes capture.
            if (Current != null && Current.Active)
            {
                if (!rigs[ring].Root || (captured != 0 && !Input.GetMouseButton(0) && !Input.GetMouseButtonUp(0))) Finish(true);
            }
            else
            {
                ResumeCamera();
                if (!visible || mode != 0 || Current == null || !Input.GetMouseButtonDown(0)) return;
                Vector2 mouse = Input.mousePosition;
                float scale = Mathf.Min(1, Screen.width / 352f, Screen.height / 562f);
                RopeDrag.Hit hit;
                int target;
#if SKYLINE_KK || HS1 || HS2 || COM3D2
                if (StudioWindow.Blocks(new Vector2(mouse.x,Screen.height-mouse.y))) return;
#endif
                if (!window.Contains(new Vector2(mouse.x, Screen.height - mouse.y) / scale) &&
                    PickRing(View(), mouse, out target, out hit)) PauseCamera();
            }
        }

        public void SetAutomatic(bool value)
        {
            automatic = value;
            if (value) Refresh();
            else foreach (var c in contacts) if (c != null) c.Clear();
        }

        void LateUpdate()
        {
#if COM3D2
            foreach (var rig in rigs) if (rig!=null && rig.Root) rig.SyncTargets();
#endif
            Simulate(Time.unscaledDeltaTime);
        }

        public void Simulate(float dt)
        {
            if (!automatic) return;
            for (int i = 0; i < rigs.Length; ++i)
            {
                if (contacts[i] == null || rigs[i].Held || !rigs[i].Root || !rigs[i].Root.gameObject.activeInHierarchy) continue;
                contacts[i].Begin();
                bodies.Sample(contacts[i], rigs[i].Root);
                contacts[i].Step(dt);
            }
        }

        public void Refresh()
        {
            refresh = Time.unscaledTime + 1;
            for (int i = 0; i < rigs.Length; ++i)
            {
#if SKYLINE_KK
                var go = StudioCore.Ring(i);
#elif HS1 || COM3D2
                var marker=StudioCore.Room ? StudioCore.Room.Find("SkylineRopes_"+RopeRig.Rings[i]) : null;
                var go=marker ? marker.gameObject : null;
#else
                var go = GameObject.Find("SkylineRopes_" + RopeRig.Rings[i]);
#endif
                if (rigs[i] != null && rigs[i].Root && rigs[i].Root.gameObject == go) continue;
                if (rigs[i] == null && !go) continue;
                if (i == ring) Finish(false);
                if (contacts[i] != null) contacts[i].Clear();
                contacts[i] = null;
                drags[i] = null;
                rigs[i] = null;
                message = "";
                if (!go) continue;
                try
                {
                    rigs[i] = new RopeRig(go.transform);
                    drags[i] = new RopeDrag(rigs[i]);
                    contacts[i] = new RopeContact(rigs[i]);
                }
                catch (InvalidOperationException ex) { message = ex.Message; }
            }
            if (automatic && (rigs[0] != null || rigs[1] != null || rigs[2] != null)) bodies.Refresh();
            if (rigs[ring] == null) ring = rigs[1] != null ? 1 : rigs[2] != null ? 2 : 0;
        }

        void OnDestroy()
        {
            if (background) Destroy(background);
        }

        RopeDrag Current { get { return drags[ring]; } }
        void Finish(bool cancel)
        {
            ResumeCamera();
            if (Current != null && Current.Active) Current.End(cancel);
            release = true;
        }

        void OnApplicationFocus(bool focus) { if (!focus) Finish(true); }
        void OnDisable()
        {
            Finish(true);
            foreach (var c in contacts) if (c != null) c.Clear();
        }

        public int SceneryLayer = 11;

        Camera View()
        {
            Camera cam = Camera.main;
            if (cam && (cam.cullingMask & (1 << SceneryLayer)) != 0 && !cam.targetTexture) return cam;
            Camera best = null;
            foreach (Camera c in Camera.allCameras)
                if (!c.targetTexture && (c.cullingMask & (1 << SceneryLayer)) != 0 &&
                    (!best || c.pixelWidth * c.pixelHeight > best.pixelWidth * best.pixelHeight)) best = c;
            return best;
        }

        // Route only a press on the visible ring or an already captured drag.
        // The event coordinates are physical screen pixels, before GUI scaling.
        public bool Pointer(Camera cam, EventType type, Vector2 mouse, bool shift, bool blocked)
        {
            var drag = Current;
            var rig = rigs[ring];
            if (drag == null || !rig.Root || mode != 0) return false;
            if (drag.Active)
            {
                if (type != EventType.MouseDrag && type != EventType.MouseUp) return false;
                drag.Move(cam, mouse, shift);
                if (type == EventType.MouseUp) Finish(false);
                return true;
            }
            if (type != EventType.MouseDown || blocked) return false;
            RopeDrag.Hit hit;
            int target;
            if (!PickRing(cam, mouse, out target, out hit)) return false;
            ring = target;
            drag = Current;
            side = hit.line / 4;
            level = hit.line % 4;
            message = "";
            drag.Begin(cam, hit, mouse, shift);
            PauseCamera();
            return true;
        }

        void InputArea(float scale)
        {
            var drag = Current;
            if (drag == null || !rigs[ring].Root || mode != 0) return;
            Event e = Event.current;
            int control = GUIUtility.GetControlID(12893741, FocusType.Passive);
            if (drag.Active && e.type == EventType.KeyDown && e.keyCode == KeyCode.Escape)
            {
                Finish(true);
                e.Use();
                return;
            }
            if (drag.Active && e.rawType == EventType.MouseUp && e.button == 0 && !e.isMouse)
            {
                Finish(false);
                return;
            }
            if (!e.isMouse && e.type != EventType.Repaint) return;
            Camera cam = View();
            Vector2 mouse = new Vector2(e.mousePosition.x, Screen.height - e.mousePosition.y);
            bool blocked = window.Contains(e.mousePosition / scale) || GUIUtility.hotControl != 0;
#if SKYLINE_KK || HS1 || HS2 || COM3D2
            blocked |= StudioWindow.Blocks(e.mousePosition);
#endif
            if (e.isMouse && e.button == 0 && Pointer(cam, e.type, mouse, e.shift, blocked))
            {
                if (Current.Active) { captured = control; GUIUtility.hotControl = control; }
                e.Use();
                return;
            }
            if (!cam || e.type != EventType.Repaint) return;
            RopeDrag.Hit hit = drag.Grab;
            int target = ring;
            if (!drag.Active && (blocked || !PickRing(cam, mouse, out target, out hit))) return;
            var p = cam.WorldToScreenPoint(hit.Point(rigs[target]));
            float x = p.x, y = Screen.height - p.y;
            Color old = GUI.color;
            GUI.color = Color.black;
            GUI.DrawTexture(new Rect(x - 6, y - 6, 12, 12), Texture2D.whiteTexture);
            GUI.color = Active;
            GUI.DrawTexture(new Rect(x - 4, y - 4, 8, 8), Texture2D.whiteTexture);
            GUI.color = old;
            GUI.Box(new Rect(x + 12, y - 32, 108, 25), RopeRig.Sides[hit.line / 4] + "  /  " + (hit.line % 4 + 1));
        }

        void ReleaseMouse()
        {
            if (!release) return;
            if (captured != 0 && GUIUtility.hotControl == captured) GUIUtility.hotControl = 0;
            captured = 0;
            release = false;
        }

        void Points(float scale)
        {
            var rig = rigs[ring];
            if (rig == null || !rig.Root) return;
            var cam = View();
            if (!cam || (cam.cullingMask & (1 << SceneryLayer)) == 0) return;
            for (int i = 0; i < 3; ++i)
            {
                var p = cam.WorldToScreenPoint(rig.Point(side, level, i));
                if (p.z <= cam.nearClipPlane) continue;
                float width = i == 1 ? 58 : 32;
                var area = new Rect(p.x / scale - width / 2, (Screen.height - p.y) / scale - 13, width, 26);
                if (window.Overlaps(area)) continue;
                var old = GUI.color;
                if (i == handle) GUI.color = Active;
                if (GUI.Button(area, RopeRig.Handles[i], button)) { handle = i; message = ""; }
                GUI.color = old;
            }
        }

        void OnGUI()
        {
            ReleaseMouse();
            if (!visible) return;
            if (!background)
            {
                background = new Texture2D(1, 1);
                background.SetPixel(0, 0, new Color(.065f, .09f, .115f, .97f));
                background.Apply();
                label = new GUIStyle(GUI.skin.label) { fontSize = 13, alignment = TextAnchor.MiddleLeft };
                label.normal.textColor = new Color(.9f, .94f, .96f);
                heading = new GUIStyle(label) { fontSize = 15, fontStyle = FontStyle.Bold };
                button = new GUIStyle(GUI.skin.button) { fontSize = 13 };
            }
            var old = GUI.matrix;
            float scale = Mathf.Min(1, Screen.width / 352f, Screen.height / 562f);
            window.height = rigs[ring] == null || !rigs[ring].Root ? 140 : mode == 0 ? 402 : 554;
            window.x = Mathf.Clamp(window.x, 0, Screen.width / scale - window.width);
            window.y = Mathf.Clamp(window.y, 0, Screen.height / scale - window.height);
            InputArea(scale);
            ReleaseMouse();
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));
            if (mode == 1) Points(scale);
            window = GUI.Window(GetInstanceID(), window, Draw, "", GUIStyle.none);
            GUI.matrix = old;
        }

        void Row(string title, string[] names, int first, int count, ref int selected, float y)
        {
            GUI.Label(new Rect(14, y, 61, 30), title, label);
            float width = 256f / count;
            for (int n = 0; n < count; ++n)
            {
                int id = first + n;
                Rect area = new Rect(76 + n * width, y, width - 3, 30);
                if (GUI.Button(area, names[id], button)) { selected = id; message = ""; }
                if (selected == id)
                {
                    var color = GUI.color;
                    GUI.color = Active;
                    GUI.DrawTexture(new Rect(area.x + 4, y + 27, area.width - 8, 3), Texture2D.whiteTexture);
                    GUI.color = color;
                }
            }
        }

        float Slider(string title, float value, float limit, float y, bool angle)
        {
            GUI.Label(new Rect(14, y, 200, 22), title, label);
            GUI.Label(new Rect(250, y, 86, 22), (angle ? value : 100 * value).ToString("+0.0;-0.0;0.0") + (angle ? " deg" : " cm"), label);
            return GUI.HorizontalSlider(new Rect(16, y + 26, 310, 18), value, -limit, limit);
        }

        void Draw(int id)
        {
            GUI.DrawTexture(new Rect(0, 0, window.width, window.height), background);
            GUI.Label(new Rect(14, 7, 140, 26), "Skyline   /   Ropes", heading);
            if (GUI.Button(new Rect(269, 6, 61, 28), "Hide", button)) visible = false;
            GUI.DragWindow(new Rect(0, 0, 149, 36));
            if (rigs[ring] == null || !rigs[ring].Root)
            {
                GUI.Label(new Rect(14, 48, 316, 76), message != "" ? message :
                    "No adjustable ring found.\nOpen Skyline Arena or Training Room v1.2.\nChecking for a ring automatically.", label);
                return;
            }
            if (ring == 0) GUI.Label(new Rect(14, 42, 310, 30), "Arena    /    Main ring", label);
            else if (rigs[1] != null && rigs[2] != null) Row("Ring", RopeRig.Rings, 1, 2, ref ring, 42);
            var rig = rigs[ring];
            if (!rig.Root) return;
            if (GUI.Button(new Rect(150, 6, 113, 28), rig.Free ? "Free mode ON" : "Free mode OFF", button))
            {
                Current.End(true);
                Current.Forget();
                rig.SetFree(!rig.Free);
                message = rig.Free ? "Free pose slot" : "Normal pose slot";
            }
            Row("Mode", Modes, 0, 2, ref mode, 78);
            GUI.BeginGroup(new Rect(0, 38, 344, 516));
            int bottom;
            if (mode == 0)
            {
                var drag = Current;
                GUI.Label(new Rect(14, 78, 320, 23), "Drag any rope. Shift + drag for depth.", label);
                GUI.Label(new Rect(14, 102, 320, 23), "Release to keep the pose. Esc cancels.", label);
                GUI.Label(new Rect(14, 132, 320, 24), RopeRig.Sides[side] + "   /   Height " + (level + 1) +
                    (drag.Active ? "    •    Pulling" : ""), heading);
                GUI.Label(new Rect(14, 165, 210, 22), "Contact width", label);
                GUI.Label(new Rect(265, 165, 65, 22), drag.Radius.ToString("0.00") + " m", label);
                drag.Radius = GUI.HorizontalSlider(new Rect(16, 193, 310, 18), drag.Radius, .4f, 1.7f);
                bool before = GUI.enabled;
                GUI.enabled = before && drag.CanUndo;
                if (GUI.Button(new Rect(14, 219, 152, 28), "Undo pull", button)) { drag.Undo(); message = ""; }
                GUI.enabled = before;
                if (GUI.Button(new Rect(174, 219, 156, 28), "Clear pulls on rope", button))
                {
                    rig.ResetPull(side * 4 + level);
                    drag.Forget();
                    message = "";
                }
                bottom = 256;
            }
            else
            {
                DrawFK(rig);
                bottom = 414;
            }
            if (presetNoticeUntil > 0 && Time.unscaledTime >= presetNoticeUntil)
            {
                message = "";
                presetNoticeUntil = 0;
            }
            Presets(rig, bottom);
            if (GUI.Button(new Rect(14, bottom + 60, 152, 29), automatic ? "Auto contact   ON" : "Auto contact   OFF", button))
                SetAutomatic(!automatic);
            bool previous = GUI.enabled;
            GUI.enabled = previous && (rig.Held || rig.HasContact);
            if (GUI.Button(new Rect(174, bottom + 60, 156, 29), rig.Held ? "Release bend" : "Hold bend", button))
            {
                if (rig.Held) rig.Release();
                else rig.Hold();
                message = "";
            }
            GUI.enabled = previous;
            string status = rig.Held ? "Bend held on this ring" : !automatic ? "Manual pose" : !bodies.Available ? "Studio unavailable" :
                bodies.Count == 0 ? "No rig detected" : bodies.Count + " rig(s)   /   " + contacts[ring].Loaded + " rope(s)";
            GUI.Label(new Rect(14, bottom + 31, 320, 23), message != "" ? message : status, label);
            GUI.EndGroup();
        }

        void DrawFK(RopeRig rig)
        {
            Row("Side", RopeRig.Sides, 0, 4, ref side, 78);
            Row("Height", Levels, 0, 4, ref level, 114);
            Row("Bone", RopeRig.Handles, 0, 3, ref handle, 150);
            var p = rig.Get(side, level, handle);
            float yaw = Slider("FK    Inward   /   Outward", p.z, rig.YawRange, 188, true);
            float pitch = Slider("FK    Down   /   Up", p.w, rig.PitchRange, 236, true);
            float x = Slider("Offset    Inward   /   Outward", p.x, rig.OutRange, 284, false);
            float y = Slider("Offset    Down   /   Up", p.y, rig.UpRange, 332, false);
            if (x != p.x || y != p.y || yaw != p.z || pitch != p.w)
            {
                rig.Set(side, level, handle, new Vector4(x, y, yaw, pitch));
                message = "";
            }
            if (GUI.Button(new Rect(14, 381, 152, 28), "Reset bone", button))
            {
                rig.Set(side, level, handle, Vector4.zero);
                message = "";
            }
            if (GUI.Button(new Rect(174, 381, 156, 28), "Reset side", button))
            {
                rig.Reset(side);
                Current.Forget();
                message = "";
            }
        }

        void Presets(RopeRig rig, int y)
        {
            try
            {
                if (GUI.Button(new Rect(14, y, 152, 28), "Save ring pose", button))
                {
                    rig.Save();
                    message = "Stored locally for this ring.";
                    presetNoticeUntil = Time.unscaledTime + 3;
                }
                bool enabledBefore = GUI.enabled;
                GUI.enabled = enabledBefore && rig.HasPose;
                bool load = GUI.Button(new Rect(174, y, 156, 28), "Load ring pose", button);
                GUI.enabled = enabledBefore;
                if (load)
                {
                    rig.Load();
                    Current.Forget();
                    message = rig.Held ? "Loaded pose with bend held." : "Loaded manual pose.";
                    presetNoticeUntil = Time.unscaledTime + 3;
                }
            }
            catch (Exception ex)
            {
                presetNoticeUntil = 0;
                message = "Pose operation failed. Check the log.";
                Debug.LogWarning("Skyline ropes: " + ex);
            }
        }
    }
}
