"""Build the arena, gym and weigh-in stage separately with Blender 5.1."""

import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

COMMON = Path(__file__).resolve().parents[1]
ROOT = COMMON.parent
RAW = ROOT / ".work/maps"
SOURCE = ROOT / ".work/StudioReader"
OUT = COMMON / "Blender/Maps"
(COMMON / 'Models/GLB').mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(COMMON / "Tools"))
import rig_ropes  # noqa: E402 - Blender needs the script path above.

ITEMS = json.loads((RAW / 'scene.json').read_text())['items']
SWAP = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
ZONES = {
    1: '01 Corner equipment',
    2: '02 Ringside',
    3: '03 Grandstands',
    4: '04 Hall and overhead rig',
    5: '05 Entrances and skyline',
    7: '07 Training room',
    8: '08 Weigh-in',
}
MAPS = {'Arena': range(1, 6), 'Training': [7], 'WeighIn': [8]}
CACHE, MATS, TEX, COLS = {}, {}, {}, {}


def collection(key):
    if not key:
        return bpy.context.scene.collection
    if key not in COLS:
        parent, _, name = key.rpartition('/')
        col = bpy.data.collections.new(name)
        collection(parent).children.link(col)
        COLS[key] = col
    return COLS[key]


def pixels(src):
    im = bpy.data.images.load(str(SOURCE / src))
    w, h = im.size
    a = np.empty(h * w * 4, 'f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def texture(src):
    if src in TEX:
        return TEX[src]
    if src == 'Facade':
        # A repeating, static window field in the city shader's metre scale.
        rng = np.random.default_rng(408)
        k = rng.random((64, 64))
        a = np.full((1024, 1024, 4), (0.009, 0.019, 0.05, 1), dtype='f')
        lamp = np.where((k > 0.93)[:, :, None], (1, 0.62, 0.29), (0.23, 0.51, 1))
        light = np.where((k > 0.60)[:, :, None], lamp * (0.16 + 0.7 * k[:, :, None]), a[0, 0, :3])
        a.reshape(64, 16, 64, 16, 4)[:, 5:11, :, 3:13, :3] = light[:, None, :, None, :]
    elif src == 'Ribbon':
        arr = pixels('Assets/Boxing/Art/Textures/Type.png')
        h, w = arr.shape[:2]
        a = np.ones((h // 16, int(w * 0.35), 4), dtype='f')
        a[:, :, 3] = 0
        ink = arr[int(0.9402 * h) : int(0.9973 * h), int(0.5022 * w) : int(0.7478 * w), 3]
        y, x = (a.shape[0] - len(ink)) // 2, (a.shape[1] - ink.shape[1]) // 2
        a[y : y + len(ink), x : x + ink.shape[1], 3] = ink
    elif src.endswith('BML.png'):
        a = pixels(src)
        a[:, :, :3] = a[:, :, :3] * a[:, :, 3:] + 0.005 * (1 - a[:, :, 3:])
        a[:, :, 3] = 1
    elif src.endswith('Plate_Albedo.png'):
        a = pixels(src)
        seal = pixels('Assets/Boxing/Art/FaceoffBelt/BML.png')
        h, w = a.shape[:2]
        y, x = np.mgrid[:h, :w]
        u, v = (x / w * 1942 - 972) / 334, (y / h * 809 - 404) / 234
        mask = u * u + v * v <= 1.02
        logo = seal[
            ((v[mask] * 0.461 + 0.494) * len(seal)).astype(int),
            ((u[mask] * 0.432 + 0.495) * seal.shape[1]).astype(int),
        ]
        a[mask, :3] = logo[:, :3] * logo[:, 3:] + (0.62, 0.36, 0.09) * (1 - logo[:, 3:])
    else:
        im = bpy.data.images.load(str(SOURCE / src))
        im.pack()
        im.filepath = '//Textures/' + Path(src).name
        TEX[src] = im
        return im
    im = bpy.data.images.new(Path(src).stem, a.shape[1], a.shape[0], alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(a, 'f').ravel())
    im.filepath_raw = str(RAW / (Path(src).stem + '.png'))
    im.file_format = 'PNG'
    im.save()
    im.pack()
    im.filepath = '//Textures/' + Path(src).stem + '.png'
    TEX[src] = im
    return im


def material(kind, src='', gloss=0.24, metal=0, emission=None):
    key = kind, src, gloss, metal, emission
    if key in MATS:
        return MATS[key]
    mat = bpy.data.materials.new('M_' + kind)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    p = nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = max(0.12, 1 - gloss)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = 0.20
    if src:
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = texture(src)
        tex.location = (-790, 190)
        if src.endswith('BML.png'):
            tex.extension = 'EXTEND'
    if kind in ('Ink', 'Ribbon') or not src:
        attr = nodes.new('ShaderNodeVertexColor')
        attr.layer_name = 'Color'
        attr.location = (-510, 370)
        link(attr.outputs['Color'], p.inputs['Base Color'])
        if src:
            clip = nodes.new('ShaderNodeMath')
            clip.operation = 'GREATER_THAN'
            clip.inputs[1].default_value = 0.42
            clip.location = (-450, 80)
            link(tex.outputs['Alpha'], clip.inputs[0])
            link(clip.outputs[0], p.inputs['Alpha'])
    else:
        link(tex.outputs[0], p.inputs['Base Color'])
    if emission:
        p.inputs['Emission Color'].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = 1.3
    if kind == 'City':
        link(tex.outputs[0], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 0.9
    MATS[key] = mat
    return mat


def finish(m, code, rgb):
    shader, name, src = m['shader'], m['name'], m.get('texture', '')
    if shader == 'Skyline/Architecture':
        if code == 190 and name == 'Judges':
            return material('Judges', 'Assets/Boxing/Art/Materials/Judges.png')
        if m['surface'] == 2 or code == 190:
            return material('Equipment', 'Assets/Boxing/Art/Textures/Equipment.png')
        if code in (0, 21):
            return material('Ink', src)
        if code == 12:
            return material('Ribbon', 'Ribbon')
        if code == 99:
            return material('City', 'Facade')
        if code == 146:
            return material('Dusk', emission=(0.024, 0.05, 0.13))
        if code in (55, 70) and max(rgb) > 145:
            glow = tuple(round((float(x) / 255) ** 2.2, 3) for x in rgb)
            return material('Light', emission=glow)
        return material('Architecture')
    if shader == 'Skyline/Glove':
        raise ValueError('Excluded material in photo map')
    if shader == 'Boxing/League Belt':
        return material('Championship', src, 0.58, 0.55)
    if shader == 'Boxing/Spectator Silhouette':
        return material('Crowd', gloss=0)
    if shader == 'Boxing/TrainingSevenSegment':
        return material('Timer')
    return material(name, src, max(0, min(0.9, m['gloss'])), m['metal'])


def mesh_data(item):
    with (RAW / f"{item['id']}.bin").open('rb') as f:
        n = int.from_bytes(f.read(4), 'little')
        d = np.fromfile(f, dtype=[('a', '<f4', 13), ('rgba', 'u1', 4)], count=n)
        sub = []
        for _m in item['materials']:
            length = int.from_bytes(f.read(4), 'little')
            sub.append(np.fromfile(f, '<i4', length).reshape(-1, 3))
        assert not f.read(1)
    return d['a'].copy(), d['rgba'].copy(), sub


# Only the two navigation decals. Keep the door panels and team signs.
LOBBY_DECALS = {'TrainingRoom/Door58W300Sky_01': 58, 'WeighIn/Door6W250Sky_01': 6}


def walkout_wall(item):
    # A 4 cm thick end wall across the outer threshold, in Unity metres.
    side = -1 if item['mesh'] == 'RedWalk' else 1
    outward = np.array([side, 0, -side]) / math.sqrt(2)
    up = np.array([0, 1, 0])
    across = np.cross(up, outward)
    origin = np.array(item['matrix']).reshape(4, 4)[:3, 3]
    center = 27.86 * outward + 2.25 * up - origin
    axes = [2.15 * across, 2.35 * up, 0.02 * outward]
    vertices, normals, faces = [], [], []
    for i, axis in enumerate(axes):
        for sign in (-1, 1):
            u, v = axes[(i + 1) % 3] * sign, axes[(i + 2) % 3]
            start = len(vertices)
            for delta in (-u - v, u - v, u + v, v - u):
                vertices.append(center + sign * axis + delta)
                normals.append(sign * axis / np.linalg.norm(axis))
            faces.extend(((start, start + 1, start + 2), (start, start + 2, start + 3)))
    return np.array(vertices), np.array(normals), np.array(faces)


def build_mesh(item, part=''):
    key = part, item['id'], tuple(m['name'] for m in item['materials'])
    if key in CACHE:
        return CACHE[key]
    name = item['mesh']
    a, col, sub = mesh_data(item)
    pos, norm, uv = a[:, :3], a[:, 3:6], a[:, 6:8]
    if name.endswith('Crowd'):
        # Static, upright silhouettes anchored at the original seat + 27 cm.
        f = a[:, 11:13]
        assert np.allclose(np.linalg.norm(f, axis=1), 1, atol=0.001)
        right = np.stack((-f[:, 1], np.zeros(len(f)), f[:, 0]), axis=1)
        p = a[:, 8:11] + right * pos[:, :1]
        p[:, 1] += pos[:, 1]
        p[:, [0, 2]] += f * 0.27
        pos = p
    code = col[:, 3].copy()
    faces, slots, indices = [], [], []
    for m, tris in zip(item['materials'], sub):
        cell = LOBBY_DECALS.get(item['path'])
        if cell is not None and m.get('texture', '').endswith('/Type.png'):
            # Source UVs start at the bottom of the 4 x 16 lettering atlas.
            u, v = uv[tris].mean(axis=1).T
            tile = np.floor(u * 4) + 4 * np.floor((1 - v) * 16)
            decal = (code[tris[:, 0]] == 0) & (tile == cell)
            if decal.sum() != 2:
                raise ValueError('Unexpected doorway lettering: ' + item['path'])
            tris = tris[~decal]
        ids = np.unique(tris)
        paint = np.rint(np.clip(m['color'][:3], 0, 1) * 255).astype('u1')
        shader = m['shader']
        if shader == 'Skyline/Architecture':
            white = ids[(col[ids, :3] == 255).all(axis=1)]
            col[white, :3] = paint
            if m['surface'] == 1:
                code[ids] = 255
            if m['surface'] == 4:
                city = ids[code[ids] == 99]
                uv[city, 0] = np.where(abs(norm[city, 0]) > 0.6, pos[city, 2], pos[city, 0]) * 1.25 / 64
                uv[city, 1] = pos[city, 1] * 1.52 / 64
        elif m['name'] != 'RING_RopeSet':
            col[ids, :3] = paint
            if shader == 'Boxing/TrainingSevenSegment':
                col[ids, :3] = (8, 12, 16)
            if shader == 'Boxing/Spectator Silhouette':
                col[ids, :3] = (9, 12, 19)
            if m.get('texture'):
                uv[ids] = uv[ids] * m['st'][:2] + m['st'][2:]
        # Group triangle materials by their original surface code and LED tint.
        lookup = {}
        for tri in tris:
            v = tri[0]
            k = int(code[v]) if shader == 'Skyline/Architecture' else 255
            signature = k, tuple(col[v, :3]) if k in (55, 70) else ()
            if signature not in lookup:
                mat = finish(m, k, col[v, :3])
                if mat not in slots:
                    slots.append(mat)
                lookup[signature] = slots.index(mat)
            indices.append(lookup[signature])
        faces.append(tris)
    if name in ('RedWalk', 'BlueWalk'):
        wall, normals, triangles = walkout_wall(item)
        faces.append(triangles + len(pos))
        indices.extend([next(i for i, mat in enumerate(slots) if mat.name == 'M_Architecture')] * len(triangles))
        pos = np.vstack((pos, wall))
        norm = np.vstack((norm, normals))
        uv = np.vstack((uv, np.zeros((len(wall), 2))))
        col = np.vstack((col, np.tile([15, 21, 32, 255], (len(wall), 1))))
    tri = np.concatenate(faces)[:, [0, 2, 1]]
    xyz = pos[:, [0, 2, 1]]
    assert np.isfinite(xyz).all() and np.isfinite(uv).all()
    # Omit clipped slivers below a micron, with the same criterion as the ring.
    p, q, r = xyz[tri].astype('d').transpose(1, 0, 2)
    cross = np.cross(q - p, r - p)
    area = np.linalg.norm(cross, axis=1)
    # Some mirrored panels in Desk360 and the walkways are wound against
    # the Unity normals. Only flip if all three vertices strongly agree.
    direction = np.einsum('ijk,ik->ij', norm[tri][:, :, [0, 2, 1]], cross)
    flip = (direction < -0.80 * area[:, None]).all(axis=1)
    if name == 'Desk360':
        # Keep every connected patch consistently wound, also along bevels.
        from collections import defaultdict

        edges = defaultdict(list)
        graph = defaultdict(list)
        for i, (a0, b0, c0) in enumerate(tri):
            for u, v in ((a0, b0), (b0, c0), (c0, a0)):
                edges[min(u, v), max(u, v)].append((i, u < v))
        for pair in edges.values():
            if len(pair) == 2:
                (u, x), (v, y) = pair
                graph[u].append((v, x == y))
                graph[v].append((u, x == y))
        seen = set()
        for i in range(len(tri)):
            if i in seen:
                continue
            block = {i: False}
            stack = [i]
            while stack:
                u = stack.pop()
                for v, same in graph[u]:
                    if v not in block:
                        block[v] = bool(same) ^ block[u]
                        stack.append(v)
            seen.update(block)
            reverse = sum(direction[j].mean() * (-1 if rev else 1) for j, rev in block.items()) < 0
            for j, rev in block.items():
                flip[j] = rev ^ reverse
    tri[flip] = tri[flip][:, [0, 2, 1]]
    if name == 'SkylinePhotoStage':
        # Trim the underside against the rear kickboard, under the platform.
        bottom = (xyz[tri, 2].max(axis=1) < 0.0001) & (xyz[tri, 1].min(axis=1) < 1.25)
        edge = np.unique(tri[bottom])
        xyz[edge, 1] = np.minimum(xyz[edge, 1], 4.355)
    keep = area > 1e-6 * np.maximum.reduce([np.linalg.norm(v, axis=1) for v in (q - p, r - p, q - r)])
    if part:
        height = {'GlassHall': 16.3, 'TrainingStructure': 4.84, 'WeighIn': 3.84}[name]
        ceiling = xyz[tri, 2].min(axis=1) >= height
        floor = xyz[tri, 2].max(axis=1) < 0.03
        keep &= {'Ceiling': ceiling, 'Walls': ~(ceiling | floor), 'Floor': floor}[part]
        if not keep.any():
            return None
    tri = tri[keep]
    used, inverse = np.unique(tri, return_inverse=True)
    mesh = bpy.data.meshes.new(name + part)
    mesh.from_pydata(xyz[used].tolist(), [], inverse.reshape(-1, 3).tolist())
    mesh.update()
    for mat in slots:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index', np.array(indices, dtype='i')[keep])
    if np.any(norm):
        mesh.polygons.foreach_set('use_smooth', np.ones(len(tri), dtype=bool))
        mesh.normals_split_custom_set_from_vertices(norm[used][:, [0, 2, 1]].tolist())
    if any(n.type == 'TEX_IMAGE' for mat in slots for n in mat.node_tree.nodes):
        layer = mesh.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv', np.ascontiguousarray(uv[tri.ravel()]).ravel())
    col[:, 3] = 255
    attr = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='POINT')
    attr.data.foreach_set('color_srgb', (col[used].astype('f') / 255).ravel())
    assert not mesh.validate(verbose=True), name
    CACHE[key] = mesh
    return mesh


def group(item):
    root, *children = item['path'].split('/')
    zone = ZONES[item['phase']]
    if item['mesh'].endswith('Crowd'):
        return zone + '/Crowd'
    if item['phase'] == 3:
        return zone + '/' + (root if root != 'Ringside' else children[0])
    if root in ('TrainingRoom', 'WeighIn', 'CornerAndBell'):
        return zone + '/' + (children or ['Structure'])[0]
    return zone + '/' + root


def label(item, matrix):
    curve = bpy.data.curves.new('Lettering', 'FONT')
    curve.body = item['text']
    curve.align_x = curve.align_y = 'CENTER'
    curve.size = 0.10 if curve.body == 'ROUND' else 0.42
    curve.offset = 0.0025
    ob = bpy.data.objects.new(curve.body, curve)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = matrix @ Matrix.Rotation(math.pi / 2, 4, 'X')
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mat = bpy.data.materials.new('M_Number')
    mat.use_nodes = True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.003, 0.007, 0.015, 1)
    if item['text'] == '03:00':
        p = mat.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value = (1, 0.07, 0.02, 1)
        p.inputs['Emission Strength'].default_value = 2
    mesh.materials.append(mat)
    result = mesh, ob.matrix_world.copy()
    bpy.data.objects.remove(ob, do_unlink=True)
    return result


def training_strands():
    # Keep the original practice-ring transform and provenance, but use the
    # same PVC surface and wrapped straps as the portable main ring.
    if 'training_strands' in CACHE:
        return CACHE['training_strands']
    bpy.ops.object.select_all(action='DESELECT')
    source = COMMON / 'Blender/Rings' / (rig_ropes.NAME + '.blend')
    with bpy.data.libraries.load(str(source)) as (_, data):
        data.meshes = ['Ropes', 'Spacers']
    rope, ties = [bpy.data.objects.new(m.name, m) for m in data.meshes]
    for ob in (rope, ties):
        bpy.context.scene.collection.objects.link(ob)
        ob.select_set(True)
    bpy.context.view_layer.objects.active = rope
    bpy.ops.object.join()
    mesh = rope.data
    mesh.name = 'RingStrands'
    CACHE['training_strands'] = mesh
    bpy.data.objects.remove(rope, do_unlink=True)
    return mesh


def place(item, number, part=""):
    m = SWAP @ Matrix(np.array(item['matrix']).reshape(4, 4)) @ SWAP
    if item['text']:
        mesh, m = label(item, m)
    else:
        mesh = training_strands() if item['mesh'] == 'RingStrands' else build_mesh(item, part)
        if mesh is None:
            return None
    ob = bpy.data.objects.new(f"{number:04d}_" + item['path'].split('/')[-1] + part, mesh)
    collection(group(item)).objects.link(ob)
    ob.matrix_world = m
    ob['unityPath'] = item['path']
    ob['phase'] = item['phase']
    if item['path'].endswith('/Countdown'):
        # Original digits are produced exclusively by the runtime shader.
        stamp = Matrix.Translation((0.90, 20.748, 3.55))
        digits, transform = label({'text': '03:00'}, stamp)
        timer = bpy.data.objects.new('Clock digits', digits)
        collection(group(item)).objects.link(timer)
        timer.matrix_world = transform
    return ob


VIEWS = {
    'Arena': [((-7, 13, 6.5), (0, 0, 1.66), 26), ((-4.8, 5.6, 1.8), (-16, 16, 3.7), 23)],
    'Training': [((10, -8.45, 3.6), (-4.6, 5.4, 1.8), 20), ((0, 16, 2.6), (0, 3, 1.5), 24)],
    'WeighIn': [((-3.8, -4.25, 1.65), (0.55, 3, 1.72), 24), ((1, -3.9, 1.65), (5, 2.7, 1.2), 27)],
}


def studio(title):
    sc = bpy.context.scene
    setup = collection('Studio lighting and camera')
    sc.world = bpy.data.worlds.new('Studio')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value = (0.08, 0.116, 0.20, 1)
    sc.view_settings.view_transform = 'AgX'
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 16
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 800, 100

    def area(pos, power, size, color=(0.82, 0.90, 1), target=None):
        data = bpy.data.lights.new('Softbox', 'AREA')
        data.energy = power
        data.size = size
        data.color = color
        o = bpy.data.objects.new('Softbox', data)
        setup.objects.link(o)
        o.location = pos
        if target:
            o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()

    if title == 'Arena':
        area((0, 0, 10), 3800, 7)
        for sign in (-1, 1):
            for x, y in [(0, sign * 14), (sign * 14, 0)]:
                area((x, y, 13), 1100, 11, (0.35, 0.57, 1))
            area((sign * 13, -sign * 13, 7), 900, 6, (0.06, 0.23, 1) if sign > 0 else (1, 0.07, 0.11))
            area((sign * 5.4, sign * 5.4, 5.7), 480, 4, target=(0, 0, 1))
    elif title == 'Training':
        for x in (-6, 6):
            for y in (-4, 4, 14):
                area((x, y, 4.72), 650, 5)
    else:
        for x in (-5, 0, 5):
            area((x, -0.6, 3.73), 340, 3, (1, 0.91, 0.81), (x, 3, 1.4))
            area((x, 1.6, 3.72), 140, 2, (0.64, 0.78, 1), (x, -3, 1))
    cam = bpy.data.objects.new('Studio camera', bpy.data.cameras.new('Studio'))
    setup.objects.link(cam)
    sc.camera = cam
    view(cam, VIEWS[title][0])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.shading.type = 'MATERIAL'
                space.shading.use_scene_lights = True
                space.shading.use_scene_world = True
                space.overlay.show_overlays = False
                space.clip_end = 500
                space.region_3d.view_location = VIEWS[title][0][1]
                space.region_3d.view_rotation = cam.rotation_euler.to_quaternion()
                space.region_3d.view_distance = 10
                space.region_3d.view_perspective = 'CAMERA'


def view(cam, settings):
    eye, target, lens = settings
    cam.data.lens = lens
    cam.data.clip_end = 500
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()


def glb_rig():
    # Reuse the portable ring weights after saving the native control rig.
    rig = bpy.data.objects['RopeRig']
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    for pb in rig.pose.bones:
        for c in list(pb.constraints):
            pb.constraints.remove(c)
    bpy.ops.object.mode_set(mode='EDIT')
    bones = rig.data.edit_bones
    for b in list(bones):
        if b.name.startswith(('CTRL_', 'FOLLOW_')) or '_Tie' in b.name:
            bones.remove(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.collections['Internal'].is_visible = True
    for key in ['Ropes', 'Spacers']:
        ob = bpy.data.objects[key]
        ob.vertex_groups.clear()
        ob.modifiers.clear()
    rig_ropes.skin(rig, True)
    bpy.context.view_layer.update()


def build(title):
    for d in (MATS, TEX, COLS, CACHE):
        d.clear()
    if title == 'Arena':
        bpy.ops.wm.open_mainfile(filepath=str(rig_ropes.OUTPUT.with_suffix('.blend')))
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in list(bpy.context.scene.objects):
            collection('00 Main ring').objects.link(o)
            bpy.context.scene.collection.objects.unlink(o)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    records = []
    assemblies = {}
    counts = {}
    total = 0
    for i, item in enumerate(ITEMS):
        if item['phase'] not in MAPS[title]:
            continue
        path = item['path']
        if path.startswith('TrainingRoom/GloveCabinets/') or item['mesh'].startswith('GloveShared'):
            continue
        total += 1
        parts = (
            ('Ceiling', 'Walls', 'Floor')
            if item['mesh'] in ('GlassHall', 'TrainingStructure', 'WeighIn')
            else ('',)
        )
        for part in parts:
            o = place(item, i, part)
            if o is None:
                continue
            records.append(
                {
                    "name": o.name,
                    "source": path,
                    "asset": item['asset'],
                    "phase": item['phase'],
                    "mesh": o.data.name,
                    "active": item['active'],
                    "unityMatrix": item['matrix'],
                }
            )
            # Link movable multi-piece props to a common transform.
            pieces = path.split('/')
            parent = None
            if path.startswith('CornerAndBell/InteractiveEquipment/'):
                key = pieces[2]
                if key in ('WaterBottle', 'Bucket') and pieces[3] in (
                    'FrostedWaterPET',
                    'RedPolymer',
                    'BluePolymer',
                ):
                    counts[key] = counts.get(key, 0) + 1
                parent = key + str(counts.get(key, ''))
            elif path.startswith('Ringside/RoundBoard/'):
                parent = 'Round board'
            elif '/BroadcastGlobalMicrophone/' in path:
                parent = 'Announcer microphone'
            elif path.startswith('WeighIn/BeltDisplay_01'):
                parent = 'Belt and stand'
            elif path.startswith('TrainingRoom/Sparring/'):
                parent = 'Ring East' if o.location.x > 0 else 'Ring West'
            if parent:
                if parent not in assemblies:
                    pivot = bpy.data.objects.new(parent, None)
                    pivot.empty_display_size = 0.1
                    pivot.location = o.location
                    o.users_collection[0].objects.link(pivot)
                    assemblies[parent] = pivot
                o.parent = assemblies[parent]
                o.location -= o.parent.location
    if title == 'Training':
        # The saved gym looks out onto the same world skyline from 16m below.
        sky = next(row for row in ITEMS if row['mesh'] == 'MidnightSkyline')
        outside = bpy.data.objects.new('Window skyline', build_mesh(sky))
        outside.location.z = 16
        collection('07 Training room/Window backdrop').objects.link(outside)
        outside['unityPath'] = 'MidnightSkyline'
    bpy.context.view_layer.update()
    for row in records:
        mat = SWAP @ Matrix(np.array(row['unityMatrix']).reshape(4, 4)) @ SWAP
        actual = bpy.data.objects[row['name']].matrix_world
        assert np.max(abs(np.array(mat.translation) - np.array(actual.translation))) < 1e-5, row['name']
    for row in records:
        o = bpy.data.objects[row['name']]
        row['triangles'] = sum(len(f.vertices) - 2 for f in o.data.polygons)
    studio(title)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.name = title
    base = OUT / title / ('Skyline_' + title)
    base.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    print('MAP', title, total, len(records), len(CACHE), 'meshes', len(TEX), 'textures', flush=True)
    base.with_suffix('.json').write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding='utf8')
    bpy.ops.wm.save_as_mainfile(filepath=str(base.with_suffix('.blend')), compress=True)
    if title == 'Arena':
        glb_rig()
    bpy.ops.export_scene.gltf(
        filepath=str(COMMON / 'Models/GLB' / (base.name + '.glb')),
        export_format='GLB',
        export_skins=True,
        export_animations=False,
        export_lights=False,
        export_cameras=False,
        export_vertex_color='MATERIAL',
        export_all_vertex_colors=False,
        export_extras=True,
    )


if __name__ == '__main__':
    for title in sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else MAPS:
        build(title)
