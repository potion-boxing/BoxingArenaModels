using UnityEngine;

namespace Potion.Boxing
{
    public sealed class StudioWindow
    {
        readonly int id;
        readonly string title;
        Rect rect;
        public bool Open;
        static readonly System.Collections.Generic.List<StudioWindow> windows = new System.Collections.Generic.List<StudioWindow>();
        public static bool Blocks(Vector2 point)
        {
            foreach (var window in windows)
                if (window.Open && window.rect.Contains(point / window.Scale)) return true;
            return false;
        }
        float Scale { get { return Mathf.Min(1, Screen.width / 352f, Screen.height / (rect.height + 8)); } }
        public void Close() { Open = false; windows.Remove(this); }
        public StudioWindow(int key, string caption, float x, float height)
        {
            id = key;
            title = caption;
            rect = new Rect(x, 60, 344, height);
        }
        public void Draw(GUI.WindowFunction content)
        {
            if (!Open) return;
            Matrix4x4 old = GUI.matrix;
            if (!windows.Contains(this)) windows.Add(this);
            float scale = Scale;
            rect.x = Mathf.Clamp(rect.x, 0, Screen.width / scale - rect.width);
            rect.y = Mathf.Clamp(rect.y, 0, Screen.height / scale - rect.height);
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));
            rect = GUI.Window(id, rect, content, title);
            GUI.matrix = old;
        }
        public bool Header()
        {
            return Header(StudioCore.Arena ? "Arena" : "Load Skyline Arena to use this panel.", StudioCore.Arena);
        }
        public bool Header(string status, bool ready)
        {
            GUI.DragWindow(new Rect(0, 0, 270, 24));
            if (GUI.Button(new Rect(276, 2, 62, 21), "Hide")) Open = false;
            Color old = GUI.color;
            GUI.color = new Color(.24f, .84f, .79f);
            GUI.Label(new Rect(14, 28, 315, 24), status);
            GUI.color = old;
            return ready;
        }
        public static float Slider(int y, string label, float value, float min, float max)
        {
            GUI.Label(new Rect(14, y, 132, 24), label);
            return GUI.HorizontalSlider(new Rect(150, y + 5, 176, 22), value, min, max);
        }
    }
}
