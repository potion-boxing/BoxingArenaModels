using System;
using System.IO;
#if HS1 || COM3D2 || (HS2 && UNITY_5_6)
using InvalidDataException = System.IO.IOException;
#endif
using System.Text;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Potion.Boxing
{
    // Unity 5.6 and .NET 3.5. One instance owns exactly one set of native resources.
    public sealed class SkylineSet : IDisposable
    {
        readonly List<Object> assets = new List<Object>();
        public GameObject Root { get; private set; }
        public string Name { get; private set; }
        public int Triangles { get; private set; }
        public int Batches { get; private set; }
        public string Credits { get; private set; }

        T Own<T>(T value) where T : Object { assets.Add(value); return value; }

        public void Dispose()
        {
            if (Root) { Root.SetActive(false); Release(Root); }
            Root = null;
            for (int i = assets.Count - 1; i >= 0; --i) Release(assets[i]);
            assets.Clear();
        }

        static void Release(Object value)
        {
            if (!value) return;
            if (Application.isPlaying) Object.Destroy(value);
            else Object.DestroyImmediate(value);
        }

        static int Count(BinaryReader r, int max)
        {
            int n = r.ReadInt32();
            if (n < 1 || n > max) throw new InvalidDataException("Skyline count out of range");
            return n;
        }

        static byte[] Bytes(BinaryReader r, int size)
        {
            byte[] bytes = r.ReadBytes(size);
            if (bytes.Length != size) throw new EndOfStreamException();
            return bytes;
        }

        static string Text(BinaryReader r, int limit)
        {
            return Encoding.UTF8.GetString(Bytes(r, Count(r, limit)));
        }

        static Color RGB(BinaryReader r)
        {
            return new Color(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), 1f);
        }

        public static SkylineSet Load(string path)
        {
            return Load(path, false);
        }

        public static SkylineSet Load(string path, bool runtimeDecals)
        {
            SkylineSet result = new SkylineSet();
            try
            {
                result.Name = Path.GetFileNameWithoutExtension(path);
                using (BinaryReader reader = new BinaryReader(File.OpenRead(path)))
                    result.Read(reader, runtimeDecals);
                result.Place(true, 1f);
                result.Root.SetActive(true);
                return result;
            }
            catch { result.Dispose(); throw; }
        }

#if HS2
        // Studio owns the loaded scene. This view is never disposed by the plug-in.
        public static SkylineSet View(GameObject room, string name)
        {
            return new SkylineSet {Root=room, Name=name};
        }
#endif

        public void Place(bool focus, float scale)
        {
            // Shift only the scenery. The studio camera and characters are untouched.
            Vector3 offset = Vector3.zero;
            if (focus)
            {
                if (Name == "Arena") offset = Vector3.down;
                if (Name == "Training") offset = new Vector3(5.65f, -1f, -14.15f);
#if HS1
                // Stand on the scale, 4 cm above the podium.
                if (Name == "WeighIn") offset = new Vector3(0, -.20f, -2.50f);
#else
                if (Name == "WeighIn") offset = new Vector3(0, -.16f, -2.50f);
#endif
            }
            Root.transform.localScale = Vector3.one * scale;
            Root.transform.localPosition = offset * scale;
        }

        public bool Toggle(string name)
        {
            Transform group = Root.transform.Find(name);
            if (!group) return false;
            group.gameObject.SetActive(!group.gameObject.activeSelf);
            return true;
        }

        void Read(BinaryReader r, bool runtimeDecals)
        {
            string version = Encoding.ASCII.GetString(Bytes(r, 8));
            if (version != "SKYKK002" && version != "SKYKK001") throw new InvalidDataException("Invalid Skyline file");
            Credits = Text(r, 1048576);
            Root = new GameObject("Skyline Boxing - " + Name);
            Root.layer = 11;
            Root.SetActive(false);
            Shader shader = Shader.Find("Standard");
            if (!shader || !shader.isSupported) shader = Shader.Find("Legacy Shaders/Diffuse");
            if (!shader || !shader.isSupported) shader = Shader.Find("Unlit/Texture");
            if (!shader || !shader.isSupported) shader = Shader.Find("Sprites/Default");
            if (!shader || !shader.isSupported) throw new InvalidOperationException("No compatible map shader");
            // A host player can strip the Standard alpha-test variant. The
            // built-in sprite pass samples PNG alpha without that keyword.
            Shader decal = runtimeDecals ? Shader.Find("Sprites/Default") : null;
            Texture2D[] images = new Texture2D[Count(r, 32)];
            bool[] normal = new bool[images.Length];
            Texture2D white = null;
            for (int i = 0; i < images.Length; ++i)
            {
                normal[i] = version == "SKYKK002" && r.ReadBoolean();
                Texture2D tex = Own(new Texture2D(2, 2, TextureFormat.RGBA32, true, normal[i]));
                if (!tex.LoadImage(Bytes(r, Count(r, 33554432)), !Application.isEditor && !normal[i]))
                    throw new InvalidDataException("Image decode failed");
                if (normal[i])
                {
                    // Unity Standard on desktop reads tangent-space X from alpha.
                    Color32[] pixels = tex.GetPixels32();
                    for (int j = 0; j < pixels.Length; ++j)
                    {
                        pixels[j].a = pixels[j].r;
                        pixels[j].r = 255;
                    }
                    tex.SetPixels32(pixels);
                    tex.Apply(true, !Application.isEditor);
                }
                images[i] = tex;
            }
            Batches = Count(r, 256);
            for (int b = 0; b < Batches; ++b)
            {
                string group = Text(r, 32);
                Transform parent = Root.transform.Find(group);
                if (!parent)
                {
                    parent = new GameObject(group).transform;
                    parent.gameObject.layer = 11;
                    parent.SetParent(Root.transform, false);
                }
                int index = r.ReadInt32();
                bool clamp = r.ReadBoolean(), cut = r.ReadBoolean();
                Color tint = RGB(r);
                float metallic = r.ReadSingle(), gloss = r.ReadSingle();
                Color glow = RGB(r);
                Texture2D image;
                if (index == -1)
                {
                    int w = Count(r, 256), h = Count(r, 256);
                    image = Own(new Texture2D(w, h, TextureFormat.RGBA32, false));
                    image.LoadRawTextureData(Bytes(r, w * h * 4));
                    image.filterMode = FilterMode.Point;
                    image.Apply(false, !Application.isEditor);
                }
                else image = images[index];
                image.wrapMode = clamp || index < 0 ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
                bool blend = cut && decal && decal.isSupported;
                Material mat = Own(new Material(blend ? decal : shader));
                mat.name = "Skyline " + group + " " + b;
                bool pvc = index >= 0 && normal[index];
                if (pvc)
                {
                    if (!white)
                    {
                        white = Own(new Texture2D(1, 1, TextureFormat.RGBA32, false));
                        white.SetPixel(0, 0, Color.white);
                        white.Apply();
                    }
                    mat.mainTexture = white;
                    if (mat.HasProperty("_BumpMap"))
                    {
                        mat.SetTexture("_BumpMap", image);
                        mat.SetFloat("_BumpScale", .85f);
                        mat.EnableKeyword("_NORMALMAP");
                    }
                }
                else mat.mainTexture = image;
                mat.color = new Color(.86f * tint.r, .86f * tint.g, .86f * tint.b, 1f);
                if (mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic", metallic * .65f);
                if (mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness", Mathf.Clamp(gloss, .05f, .72f));
                if (cut && !blend && mat.HasProperty("_Cutoff"))
                {
                    mat.SetFloat("_Mode", 1);
                    mat.SetFloat("_Cutoff", .42f);
                    mat.SetOverrideTag("RenderType", "TransparentCutout");
                    mat.EnableKeyword("_ALPHATEST_ON");
                    mat.renderQueue = 2450;
                }
                // Give dark sets a minimum exposure without changing studio lighting.
                // LED and clock faces emit their own colour independently of dark paint.
                if (mat.HasProperty("_EmissionMap") && (index >= 0 || glow.maxColorComponent == 0)) mat.SetTexture("_EmissionMap", image);
                if (mat.HasProperty("_EmissionColor")) mat.SetColor("_EmissionColor", new Color(.19f * tint.r + glow.r, .19f * tint.g + glow.g,
                                                        .19f * tint.b + glow.b, 1));
                if (mat.HasProperty("_EmissionColor")) mat.EnableKeyword("_EMISSION");
                Mesh mesh = ReadMesh(r, group.StartsWith("Rope_", StringComparison.Ordinal), blend, pvc);
                mesh.name = mat.name;
                GameObject part = new GameObject(mesh.name);
                part.layer = 11;
                part.transform.SetParent(parent, false);
                part.AddComponent<MeshFilter>().sharedMesh = mesh;
                MeshRenderer renderer = part.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = mat;
#if COM3D2
                renderer.shadowCastingMode = blend ? ShadowCastingMode.Off : ShadowCastingMode.On;
#else
                renderer.shadowCastingMode = ShadowCastingMode.Off;
#endif
                renderer.receiveShadows = true;
            }
            if (Encoding.ASCII.GetString(Bytes(r, 4)) != "END!" || r.BaseStream.Position != r.BaseStream.Length)
                throw new InvalidDataException("Skyline trailing data");
        }

        Mesh ReadMesh(BinaryReader r, bool keepReadable, bool blend, bool pvc)
        {
            int n = Count(r, 32000), k = Count(r, 3000000);
            if (k % 3 != 0) throw new InvalidDataException("Triangle count");
            Triangles += k / 3;
            Vector3[] p = new Vector3[n * 2], normals = new Vector3[n * 2];
            Vector2[] uv = new Vector2[n * 2];
            int[] indices = new int[k * 2];
            // The GLBs use double-sided materials. Duplicate backs with opposite normals
            // because Unity 5 Standard culls them and has no material cull switch.
            for (int i = 0; i < n; ++i)
            {
                p[i + n] = p[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                normals[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                normals[i + n] = -normals[i];
                uv[i + n] = uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
            }
            for (int i = 0; i < k; ++i)
            {
                int j = r.ReadUInt16();
                if (j >= n) throw new InvalidDataException("Mesh index");
                indices[i] = j;
                indices[k * 2 - 1 - i] = j + n;
            }
            Mesh mesh = Own(new Mesh());
            mesh.vertices = p;
            mesh.normals = normals;
            mesh.uv = uv;
            if (blend)
            {
                // Sprites/Default already draws both faces. Do not blend twice.
                Array.Resize(ref indices, k);
                var colors = new Color32[p.Length];
                for (int i = 0; i < colors.Length; ++i) colors[i] = new Color32(255, 255, 255, 255);
                mesh.colors32 = colors;
            }
            mesh.triangles = indices;
#if HS1 || CM3D2
            if (pvc) mesh.tangents=LegacyTangents.Build(p,normals,uv,indices);
#else
            if (pvc) mesh.RecalculateTangents();
#endif
            mesh.RecalculateBounds();
            // Runtime skinning needs the vertices until the bind poses are installed.
            if (!Application.isEditor && !keepReadable) mesh.UploadMeshData(true);
            return mesh;
        }
    }
}

#if VENUE_PACKS
namespace Potion.Boxing
{
    // The empty key always resolves to the original installation, including old HS1 scenes.
    internal sealed class VenueCatalog
    {
        public string Selected = "";

        static bool Valid(string id)
        {
            if (id.Length < 1 || id.Length > 48 || id[0] < 'A' || id[0] > 'Z') return false;
            foreach (char c in id)
                if (!(c >= 'A' && c <= 'Z' || c >= 'a' && c <= 'z' || c >= '0' && c <= '9' || c == '_'))
                    return false;
            return true;
        }

        public string DirectoryFor(string root)
        {
            if (String.IsNullOrEmpty(Selected)) return root;
            if (!Valid(Selected)) throw new IOException("Invalid venue identifier");
            return Path.Combine(Path.Combine(root, "Venues"), Selected);
        }

        public void Cycle(string root, int delta)
        {
            var keys = new List<string>();
            keys.Add("");
            var directory = Path.Combine(root, "Venues");
            if (Directory.Exists(directory))
                foreach (var path in Directory.GetDirectories(directory))
                {
                    string id = Path.GetFileName(path);
                    if (Valid(id) && File.Exists(Path.Combine(path, "Arena.skymap")) &&
                        File.Exists(Path.Combine(path, "Training.skymap")) &&
                        File.Exists(Path.Combine(path, "WeighIn.skymap"))) keys.Add(id);
                }
            keys.Sort(StringComparer.Ordinal);
            int index = Math.Max(0, keys.IndexOf(Selected));
            Selected = keys[(index + delta + keys.Count) % keys.Count];
        }
    }
}
#endif
