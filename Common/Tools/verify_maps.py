"""Run headless under Blender. No access to the Unity project is required."""

import json
import struct
from collections import Counter
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

COMMON = Path(__file__).resolve().parents[1]


def snapshot():
    result = {}
    meshes = {}
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        mesh = o.data
        if mesh not in meshes:
            assert mesh.materials and all(mesh.materials), o.name
            pts = np.empty(len(mesh.vertices) * 3, dtype='f')
            mesh.vertices.foreach_get('co', pts)
            pts = pts.reshape(-1, 3)
            assert np.isfinite(pts).all() and len(pts) > 0
            assert len(mesh.loop_triangles) > 0
            meshes[mesh] = pts
        matrix = np.array(o.matrix_world)
        xyz = meshes[mesh] @ matrix[:3, :3].T + matrix[:3, 3]
        result[o.name] = len(mesh.loop_triangles), np.stack((xyz.min(0), xyz.max(0)))
    return result


def check_walkouts():
    # Cast in world space against the corridor itself, ignoring scenery beyond it.
    for side, name in ((-1, '1097_RedWalk'), (1, '1100_BlueWalk')):
        obj = bpy.data.objects[name]
        local = obj.matrix_world.inverted()
        outward = Vector((side, -side, 0)).normalized()
        across = Vector((side, side, 0)).normalized()
        for offset in (-1.99, -1, 0, 1, 1.99):
            for height in (0.01, 1.5, 2.5, 4.49):
                center = outward * 27.86 + across * offset + Vector((0, 0, height))
                for direction in (outward, -outward):
                    origin = local @ (center - direction * 0.025)
                    ray = local.to_3x3() @ direction
                    hit, point, normal, _ = obj.ray_cast(origin, ray, distance=0.05)
                    assert hit and normal.dot(ray) < -0.99, (name, offset, height, direction)
                    assert abs((point - origin).length - 0.005) < 0.001, (name, offset, height)


def test(title, phases):
    base = COMMON / 'Blender/Maps' / title / ('Skyline_' + title)
    manifest = json.loads(base.with_suffix('.json').read_text(encoding='utf8'))
    assert {x['phase'] for x in manifest} == set(phases)
    bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
    blocked = ('gloveshared', 'glovecabinets', 'winning_lace', 'trainingcabinet')
    for sources in (bpy.data.meshes, bpy.data.objects, bpy.data.collections, bpy.data.images):
        assert not any(word in item.name.lower() for word in blocked for item in sources)
    expected = snapshot()
    if title == 'Arena':
        check_walkouts()
    # Navigation decals are absent in photo sets. Team door labels stay intact.
    for row in manifest:
        path = row['source']
        if path in (
            'TrainingRoom/Door58W300Sky_01',
            'WeighIn/Door6W250Sky_01',
            'WeighIn/Door3W165Red_01',
            'WeighIn/Door4W165Blue_01',
        ):
            mesh = bpy.data.objects[row['name']].data
            ink = sum(mesh.materials[f.material_index].name == 'M_Ink' for f in mesh.polygons)
            assert ink == (2 if 'W165' in path else 0), path
    for row in manifest:
        ob = bpy.data.objects[row['name']]
        assert ob['unityPath'] == row['source']
        assert expected[ob.name][0] == row['triangles']
        assert np.allclose(np.array(row['unityMatrix'])[[3, 11, 7]], ob.matrix_world.translation, atol=1e-5)
    tex = {
        n.image
        for m in bpy.data.materials
        if m.users and m.node_tree
        for n in m.node_tree.nodes
        if n.type == 'TEX_IMAGE'
    }
    assert tex and all(im and im.packed_file and im.size[0] > 0 for im in tex)
    names = Counter(o['source'].split('/')[0] for o in manifest)
    if title == 'Arena':
        assert names['Grandstand0'] and names['Grandstand3'] and names['BlueWalk'] and names['RedWalk']
        assert not names['TrainingRoom'] and not names['WeighIn']
        assert len(bpy.data.collections['Crowd'].objects) == 6
        assert (
            sum(o.data.name.startswith('SeatShared') for o in bpy.context.scene.objects if o.type == 'MESH')
            == 920
        )
        rig = bpy.data.objects['RopeRig']
        assert len([b for b in rig.pose.bones if b.name.startswith('CTRL_') and b.custom_shape]) == 48

        def positions():
            bpy.context.view_layer.update()
            ob = bpy.data.objects['Ropes'].evaluated_get(bpy.context.evaluated_depsgraph_get())
            return np.array([v.co[:] for v in ob.data.vertices])

        rest = positions()
        control = rig.pose.bones['CTRL_North_4_Center']
        control.location.y = 0.3
        assert abs((positions() - rest)[:, 1].max() - 0.3) < 0.00001
        control.location.y = 0
        assert np.allclose(positions(), rest, atol=1e-5)
    elif title == 'Training':
        assert len(expected) == 71 and len(tex) == 5
        assert not any('GloveCabinets' in row['source'] for row in manifest)
        assert set(names) == {'TrainingRoom'}
        assert sum(x['source'].endswith('CompetitionRing/RopeRig') for x in manifest) == 2
    else:
        assert set(names) == {'WeighIn'}
        for name in ['Scale_01', 'HeightGauge_01', 'SkylinePhotoStage', 'FiveRaisedGoldPlates']:
            assert any(name in x['source'] for x in manifest)
    with (COMMON / 'Models/GLB' / (base.name + '.glb')).open('rb') as f:
        magic, version, _size, length, kind = struct.unpack('<4sIII4s', f.read(20))
        assert magic == b'glTF' and version == 2 and kind == b'JSON'
        doc = json.loads(f.read(length))
        assert not any(word in json.dumps(doc).lower() for word in blocked)
        assert all('bufferView' in im for im in doc['images'])
        assert all('uri' not in b for b in doc['buffers'])
        assert bool(doc.get('skins')) == (title == 'Arena')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(
        filepath=str(COMMON / 'Models/GLB' / (base.name + '.glb')), disable_bone_shape=True
    )
    actual = snapshot()
    if title == 'Arena':
        check_walkouts()
    assert expected.keys() == actual.keys(), sorted(expected.keys() ^ actual.keys())[:20]
    error = 0
    for name, (count, box) in expected.items():
        number, bounds = actual[name]
        assert count == number, (name, count, number)
        delta = abs(bounds - box).max()
        assert delta < 0.0001, (name, delta)
        error = max(error, delta)
    print(
        'PASS',
        title,
        len(actual),
        'mesh objects,',
        sum(v[0] for v in expected.values()),
        'triangles,',
        len(tex),
        'images, max extent error (m)',
        error,
        flush=True,
    )


test('Arena', range(1, 6))
test('Training', [7])
test('WeighIn', [8])
