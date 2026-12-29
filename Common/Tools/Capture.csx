// Run as a method body via Unity MCP execute_code in Edit Mode.
var directory = @"D:/UnityProjects/BoxingArenaModels/.work";
var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
if (Application.isPlaying || scene.path != "Assets/Boxing/Scenes/SkylineBoxing.unity" ||
    Application.dataPath != "D:/UnityProjects/SkylineBoxing/Assets")
    throw new InvalidOperationException("Open the original SkylineBoxing scene in Edit Mode.");
var ring = GameObject.Find("/CompetitionRing").transform;
var rope = ring.Find("RopeRig").GetComponent<SkinnedMeshRenderer>();
var stairs = ring.Find("StairsRed_01");
var renderers = new Renderer[] {ring.GetComponent<MeshRenderer>(), rope, stairs.GetComponent<MeshRenderer>()};
var report = new System.Text.StringBuilder();
report.AppendLine("Scene dirty at capture: " + scene.isDirty);
var baked = new Mesh();
try {
    rope.BakeMesh(baked, false);
    using (var stream = new System.IO.BinaryWriter(System.IO.File.Create(directory + "/ring.bin"))) {
        foreach (var r in renderers) {
            var source = r == rope ? rope.sharedMesh : r.GetComponent<MeshFilter>().sharedMesh;
            var mesh = r == rope ? baked : source;
            var transform = r.transform;
            var pos = mesh.vertices;
            var normals = mesh.normals;
            var color = source.colors32;
            var uv = source.uv;
            var uv2 = source.uv2;
            var raw = source.vertices;
            var deviation = 0f;
            if (!r.enabled || !r.gameObject.activeInHierarchy || transform.lossyScale != Vector3.one ||
                mesh.vertexCount != source.vertexCount || mesh.subMeshCount != r.sharedMaterials.Length)
                throw new InvalidOperationException("Unexpected renderer state: " + r.name);
            report.AppendLine(AnimationUtility.CalculateTransformPath(transform,null)+" "+AssetDatabase.GetAssetPath(source)
                +" "+transform.position.ToString("F6")+" "+transform.rotation.ToString("F6"));
            stream.Write(source.name);
            stream.Write(pos.Length);
            for (var i=0; i<pos.Length; i++) {
                var p = transform.TransformPoint(pos[i]);
                var n = transform.TransformDirection(normals[i]).normalized;
                deviation = Mathf.Max(deviation, Vector3.Distance(pos[i],raw[i]));
                stream.Write(p.x); stream.Write(p.y); stream.Write(p.z);
                stream.Write(n.x); stream.Write(n.y); stream.Write(n.z);
                stream.Write(color[i].r); stream.Write(color[i].g); stream.Write(color[i].b); stream.Write(color[i].a);
                stream.Write(uv.Length>0 ? uv[i].x : 0f); stream.Write(uv.Length>0 ? uv[i].y : 0f);
                stream.Write(uv2.Length>0 ? uv2[i].x : 0f); stream.Write(uv2.Length>0 ? uv2[i].y : 0f);
            }
            report.AppendLine("Local max deformation: " + deviation.ToString("G8"));
            stream.Write(mesh.subMeshCount);
            for (var j=0; j<mesh.subMeshCount; j++) {
                var mat = r.sharedMaterials[j];
                var tint = mat.HasProperty("_Color") ? mat.GetColor("_Color") : Color.white;
                var indices = mesh.GetTriangles(j);
                stream.Write(mat.name);
                stream.Write(tint.r); stream.Write(tint.g); stream.Write(tint.b);
                stream.Write(mat.HasProperty("_Glossiness") ? mat.GetFloat("_Glossiness") : .21f);
                stream.Write(mat.HasProperty("_Metallic") ? mat.GetFloat("_Metallic") : 0f);
                stream.Write(indices.Length);
                var codes = new System.Collections.Generic.HashSet<byte>();
                foreach (int index in indices) {stream.Write(index); codes.Add(color[index].a);}
                report.AppendLine(mat.name+" "+indices.Length/3+" alpha="+string.Join(",", codes));
            }
        }
    }
} finally { UnityEngine.Object.DestroyImmediate(baked); }
return report.ToString();
