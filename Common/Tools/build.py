"""Rebuild the static studio asset. Run with Blender 5.1 in background mode."""

import json
import struct
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

COMMON = Path(__file__).resolve().parents[1]
ROOT = COMMON.parent
OUT = COMMON / "Blender/Rings"
WORK = ROOT / ".work"
ATLAS = ROOT.parent / "SkylineBoxing/Assets/Boxing/Art/Textures/Type.png"
NAME = "Skyline_MainRing_RedStairs"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.view_settings.view_transform = 'Standard'
OUT.mkdir(parents=True, exist_ok=True)


def logo_mask():
    # The only sampled cells are the first three in row 0 of a 4 x 16 atlas.
    src = bpy.data.images.load(str(ATLAS))
    w, h = src.size
    assert w % 4 == h % 16 == 0
    pixels = np.empty(w * h * 4, dtype='f')
    src.pixels.foreach_get(pixels)
    row = pixels.reshape(h, w, 4)[-h // 16 :, : 3 * w // 4].copy()
    bpy.data.images.remove(src)
    row[:, :, :3] = 1
    dest = COMMON / 'Textures'
    dest.mkdir(exist_ok=True)
    tex = bpy.data.images.new("Skyline_Ink", row.shape[1], row.shape[0], alpha=True)
    tex.pixels.foreach_set(row.ravel())
    tex.filepath_raw = str(dest / 'Skyline_Ink.png')
    tex.file_format = 'PNG'
    tex.save()
    tex.pack()
    return tex


ink = logo_mask()


def material(name, gloss, metal):
    mat = bpy.data.materials.new('M_' + name)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs['Roughness'].default_value = 1 - gloss
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Specular IOR Level'].default_value = 0.28
    vertex = tree.nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = 'Color'
    vertex.location = (-550, 340)
    tree.links.new(vertex.outputs[0], shader.inputs['Base Color'])
    if name == 'Logos':
        tex = tree.nodes.new('ShaderNodeTexImage')
        tex.image = ink
        tex.location = (-820, 70)
        clip = tree.nodes.new('ShaderNodeMath')
        clip.operation = 'GREATER_THAN'
        clip.inputs[1].default_value = 0.42
        clip.location = (-480, 70)
        tree.links.new(tex.outputs['Alpha'], clip.inputs[0])
        tree.links.new(clip.outputs[0], shader.inputs['Alpha'])
    return mat


def read_mesh(f):
    def read(fmt):
        return struct.unpack('<' + fmt, f.read(struct.calcsize('<' + fmt)))

    def string():
        # BinaryWriter uses a one-byte length for these short UTF-8 names.
        (length,) = read('B')
        assert length < 128
        return f.read(length).decode()

    name = string()
    data = [read('6f4B4f') for _ in range(read('i')[0])]
    groups = defaultdict(list)
    finishes = {}
    for _ in range(read('i')[0]):
        mat = string()
        r, g, b, gloss, metal = read('5f')
        indices = read(f"{read('i')[0]}i")
        for i in range(0, len(indices), 3):
            a, bidx, c = indices[i : i + 3]
            code = data[a][9]
            tint = None
            smooth = gloss
            if name == 'StairsRed':
                group = 'RedStairs'
            elif name == 'RingStrands':
                group = 'Ropes' if data[a][12] else 'Spacers'
                if group == 'Spacers':
                    smooth = 0.32
            elif mat == 'SKYLINE_ROPES_Architecture':
                group = {0: 'Logos', 55: 'Trim', 255: 'Platform'}[code]
            elif mat == 'RING_RopeSet':
                group = {253: 'RopeBends', 254: 'Turnbuckles'}[code]
                if code == 254:
                    smooth = 0.25
            else:
                group = {
                    'RING_Steel_Charcoal': 'Posts',
                    'RING_PadCover_Red': 'RedPad',
                    'RING_PadCover_Blue': 'BluePad',
                    'RING_PadCover_Ivory': 'NeutralPads',
                }[mat]
                tint = (r, g, b)
            if group == 'Platform':
                # Unity's clipped foot plates and apron contain sub-micron slivers.
                p, q, s = [Vector(data[k][:3]) for k in (a, bidx, c)]
                longest = max((p - q).length, (p - s).length, (q - s).length)
                if (q - p).cross(s - p).length <= 1e-6 * longest:
                    continue
            if group == 'RedStairs' and (a, bidx, c) in [(1, 17, 18), (1, 18, 9)]:
                # Orient the small closure strip to match the adjacent riser.
                bidx, c = c, bidx
            finishes[group] = (smooth, metal, tint, mat)
            # The Y/Z exchange changes handedness. Reverse winding once.
            groups[group].append((a, c, bidx))
    return name, data, groups, finishes


def make_part(name, records, group, faces, finish):
    gloss, metal, tint, source_material = finish
    keys = sorted({i for tri in faces for i in tri})
    remap = {k: i for i, k in enumerate(keys)}
    rows = [records[i] for i in keys]
    xyz = [(v[0], v[2], v[1]) for v in rows]
    normals = [(v[3], v[5], v[4]) for v in rows]
    origin = Vector((-4.135289, 4.135289, 0)) if group == 'RedStairs' else Vector()
    mesh = bpy.data.meshes.new(group)
    mesh.from_pydata([Vector(p) - origin for p in xyz], [], [tuple(remap[k] for k in t) for t in faces])
    mesh.update()
    assert not mesh.validate(verbose=True), group
    obj = bpy.data.objects.new(group, mesh)
    scene.collection.objects.link(obj)
    obj.location = origin
    obj['source_mesh'] = name
    obj['source_material'] = source_material
    mesh.polygons.foreach_set('use_smooth', [True] * len(faces))
    mesh.normals_split_custom_set_from_vertices(normals)
    colors = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='POINT')
    for p, v in zip(colors.data, rows):
        p.color_srgb = (*(tint or [c / 255 for c in v[6:9]]), 1)
    # Retain original Unity RGBA bytes for later re-shading, without using
    # the shader's surface IDs as opacity in glTF.
    raw = mesh.color_attributes.new(name='UnityRGBA', type='BYTE_COLOR', domain='POINT')
    for p, v in zip(raw.data, rows):
        p.color_srgb = tuple(c / 255 for c in v[6:10])
    if group == 'Logos':
        uv = mesh.uv_layers.new(name='Ink')
        for loop in mesh.loops:
            v = rows[loop.vertex_index]
            uv.data[loop.index].uv = (v[10] * 4 / 3, v[11] * 16 - 15)
    if name == 'RingStrands':
        for field, ix in [('Side', 12), ('Level', 13)]:
            attr = mesh.attributes.new(field, 'INT', 'POINT')
            attr.data.foreach_set('value', [int(v[ix]) for v in rows])
    mesh.materials.append(material(group, gloss, metal))
    print(group, len(faces), 'triangles', np.min(xyz, axis=0), np.max(xyz, axis=0))


with (WORK / 'ring.bin').open('rb') as f:
    for expected in ['RingFrame', 'RingStrands', 'StairsRed']:
        source, vertices, parts, settings = read_mesh(f)
        assert source == expected
        for part, tris in parts.items():
            make_part(source, vertices, part, tris, settings[part])
    assert not f.read(1)

bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.type = 'MATERIAL'
            space.overlay.show_overlays = False
            space.region_3d.view_location = (0, 0, 1)
            space.region_3d.view_distance = 14
            space.region_3d.view_rotation = Vector((7, -14.5, -7.5)).to_track_quat('-Z', 'Y')

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (NAME + '.blend')), compress=True)

path = COMMON / 'Models/GLB' / (NAME + '.glb')
path.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(path),
    export_format='GLB',
    export_yup=True,
    export_vertex_color='MATERIAL',
    export_all_vertex_colors=False,
    export_animations=False,
    export_skins=False,
)
with path.open('rb') as f:
    magic, version, size, chunk, kind = struct.unpack('<4sIII4s', f.read(20))
    assert (magic, version, size, kind) == (b'glTF', 2, path.stat().st_size, b'JSON')
    doc = json.loads(f.read(chunk))
print('Export:', len(doc['meshes']), 'meshes', len(doc.get('images', [])), 'images')
for mesh in doc['meshes']:
    (prim,) = mesh['primitives']
    mat = doc['materials'][prim['material']]
    print(mesh['name'], prim['attributes'], mat.get('alphaMode'), mat.get('pbrMetallicRoughness'))
    assert 'COLOR_0' in prim['attributes']
    assert doc['accessors'][prim['indices']]['count'] == 3 * len(bpy.data.objects[mesh['name']].data.polygons)
    if mesh['name'] == 'Logos':
        assert mat.get('alphaMode') == 'MASK' and 'baseColorTexture' in mat['pbrMetallicRoughness']
