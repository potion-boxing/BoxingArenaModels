using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System.IO;
using System.Linq;
using System.Collections.Generic;

public static class StudioReader
{
    static string Out = Path.GetFullPath(Application.dataPath + "/../../maps");
    static string PathOf(Transform t) => AnimationUtility.CalculateTransformPath(t, null);
    public static void Run()
    {
        if (!Application.dataPath.Replace('\\', '/').EndsWith("/.work/StudioReader/Assets"))
            throw new System.Exception("Run in the isolated StudioReader project");
        Directory.CreateDirectory(Out);
        var scene = EditorSceneManager.OpenScene("Assets/Boxing/Scenes/SkylineBoxing.unity");
        var roots = scene.GetRootGameObjects();
        using (var list = new StreamWriter(Out + "/inventory.tsv"))
        {
            foreach (var root in roots)
            {
                Debug.Log("STUDIO " + root.name + " " + root.transform.position);
                foreach (var r in root.GetComponentsInChildren<Renderer>(true))
                {
                    var filter = r.GetComponent<MeshFilter>();
                    var m = r is SkinnedMeshRenderer sr ? sr.sharedMesh : filter ? filter.sharedMesh : null;
                    list.WriteLine(string.Join("\t", PathOf(r.transform), r.enabled && r.gameObject.activeInHierarchy, r.GetType().Name, m?.name, m?.vertexCount, m?.subMeshCount,
                        string.Join("|", r.sharedMaterials.Select(mat => mat ? mat.name + ":" + mat.shader.name : "-")), r.bounds.center.ToString("F2"), r.bounds.size.ToString("F2")));
                }
            }
        }
        var plan = new[] {
            "CompetitionRing CornerAndBell", "Ringside RuntimeFoundation",
            "Grandstand0 Grandstand1 Grandstand2 Grandstand3",
            "GlassHall CrownAndScoreboards", "RedWalk BlueWalk MidnightSkyline",
            "TrainingRoom", "WeighIn"
        };
        var doc = new Document();
        var lower = new HashSet<Renderer>(roots.SelectMany(o => o.GetComponentsInChildren<LODGroup>(true))
            .SelectMany(g => g.GetLODs().Skip(1)).SelectMany(l => l.renderers));
        var saved = new Dictionary<Mesh, int>();
        for (int i = 0; i < plan.Length; i++)
        {
            foreach (var rootName in plan[i].Split(' '))
            {
                var root = roots.Single(o => o.name == rootName);
                Vector3 origin = i >= 5 ? root.transform.position : Vector3.zero;
                foreach (var r in root.GetComponentsInChildren<Renderer>(true))
                {
                    string path = PathOf(r.transform);
                    if (path.StartsWith("TrainingRoom/GloveCabinets/")) continue;
                    bool isDoor = path.StartsWith("WeighIn/") && path.Contains("/SlidingPair/");
                    if (!(r is MeshRenderer || r is SkinnedMeshRenderer) || lower.Contains(r) ||
                        (!isDoor && !(r.enabled && r.gameObject.activeInHierarchy))) continue;
                    if (rootName == "RuntimeFoundation" && !path.StartsWith("RuntimeFoundation/RingRoles/Results/")) continue;
                    if (rootName == "CompetitionRing" && !path.Contains("StairsBlue") && !path.Contains("StairsWhite")) continue;
                    if (path.EndsWith("/RingsideRoles") || path.EndsWith("/EntranceFade")) continue;
                    int phase = i < 5 ? i + 1 : i + 2;
                    if (path.Contains("/NeutralTiers")) phase = 3;
                    var filter = r.GetComponent<MeshFilter>();
                    var mesh = filter ? filter.sharedMesh : null;
                    var sk = r as SkinnedMeshRenderer;
                    if (sk)
                    {
                        mesh = new Mesh { name = sk.sharedMesh.name };
                        sk.BakeMesh(mesh, false);
                        mesh.colors32 = sk.sharedMesh.colors32;
                    }
                    var tm = r.GetComponent<TextMesh>();
                    if (!mesh && !tm && !path.EndsWith("/Label")) throw new System.Exception(path);
                    var item = new Item
                    {
                        path = path,
                        phase = phase,
                        mesh = mesh ? mesh.name : "Text",
                        asset = mesh ? AssetDatabase.GetAssetPath(sk ? sk.sharedMesh : mesh) : "",
                        text = tm ? tm.text : !mesh ? (r.transform.position.y > 1.2f ? "ROUND" : "1") : "",
                        active = r.enabled && r.gameObject.activeInHierarchy
                    };
                    var matrix = Matrix4x4.Translate(-origin) * r.localToWorldMatrix;
                    for (int k = 0; k < 16; k++) item.matrix[k] = matrix[k / 4, k % 4];
                    if (mesh)
                    {
                        if (!saved.ContainsKey(mesh))
                        {
                            saved[mesh] = saved.Count;
                            Write(mesh, saved[mesh]);
                        }
                        item.id = saved[mesh];
                        foreach (var mat in r.sharedMaterials) item.materials.Add(Describe(mat));
                        if (item.materials.Count != mesh.subMeshCount) throw new System.Exception("Material slots " + path);
                    }
                    doc.items.Add(item);
                }
            }
        }
        doc.items = doc.items.OrderBy(x => x.phase).ToList();
        File.WriteAllText(Out + "/scene.json", JsonUtility.ToJson(doc));
        Debug.Log("STUDIO captured " + doc.items.Count + " renderers and " + saved.Count + " meshes");
    }

    [System.Serializable] class Document { public List<Item> items = new List<Item>(); }
    [System.Serializable]
    class Item
    {
        public string path, mesh, asset, text;
        public int id = -1, phase;
        public bool active;
        public float[] matrix = new float[16];
        public List<Finish> materials = new List<Finish>();
    }
    [System.Serializable]
    class Finish
    {
        public string name, shader, texture;
        public float[] color, st;
        public float surface, metal, gloss;
    }
    static Finish Describe(Material m)
    {
        if (!m) return new Finish { name = "Mirror", shader = "Mirror", color = new[] { .55f, .65f, .78f, 1f }, metal = 1, gloss = .94f };
        var c = m.HasProperty("_Paint") ? m.GetVector("_Paint") : m.HasProperty("_Color") ? (Vector4)m.GetColor("_Color") : Vector4.one;
        var key = m.HasProperty("_Surface") && Mathf.RoundToInt(m.GetFloat("_Surface")) == 2 ? "_Equipment" : "_MainTex";
        var tex = m.HasProperty(key) ? m.GetTexture(key) : null;
        var st = tex ? m.GetTextureScale(key) : Vector2.one;
        var offset = tex ? m.GetTextureOffset(key) : Vector2.zero;
        return new Finish
        {
            name = m.name,
            shader = m.shader.name,
            texture = tex ? AssetDatabase.GetAssetPath(tex) : "",
            color = new[] { c.x, c.y, c.z, c.w },
            st = new[] { st.x, st.y, offset.x, offset.y },
            surface = m.HasProperty("_Surface") ? m.GetFloat("_Surface") : 0,
            metal = m.HasProperty("_Metallic") ? m.GetFloat("_Metallic") : 0,
            gloss = m.HasProperty("_Glossiness") ? m.GetFloat("_Glossiness") : m.HasProperty("_Gloss") ? m.GetFloat("_Gloss") : .24f
        };
    }

    static void Write(Mesh m, int id)
    {
        using (var bw = new BinaryWriter(File.Create(Out + "/" + id + ".bin")))
        {
            var pos = m.vertices; var ns = m.normals; var cs = m.colors32; var uv = m.uv;
            var seats = new List<Vector3>(); m.GetUVs(2, seats);
            var facing = new List<Vector2>(); m.GetUVs(3, facing);
            bw.Write(pos.Length);
            for (int i = 0; i < pos.Length; i++)
            {
                var p = pos[i]; var n = ns.Length > 0 ? ns[i] : Vector3.zero;
                var c = cs.Length > 0 ? cs[i] : new Color32(255, 255, 255, 255);
                var t = uv.Length > 0 ? uv[i] : Vector2.zero;
                var s = seats.Count > 0 ? seats[i] : Vector3.zero;
                var f = facing.Count > 0 ? facing[i] : Vector2.zero;
                foreach (float v in new[] { p.x, p.y, p.z, n.x, n.y, n.z, t.x, t.y, s.x, s.y, s.z, f.x, f.y }) bw.Write(v);
                bw.Write(c.r); bw.Write(c.g); bw.Write(c.b); bw.Write(c.a);
            }
            for (int j = 0; j < m.subMeshCount; j++)
            {
                var tri = m.GetTriangles(j);
                bw.Write(tri.Length);
                foreach (int k in tri) bw.Write(k);
            }
        }
    }
}
