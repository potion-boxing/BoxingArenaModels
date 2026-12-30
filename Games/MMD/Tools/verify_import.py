"""Blender --background --factory-startup --python-exit-code 1 --python verify_import.py"""

import json
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, os.environ['MMD_TOOLS_DIR'])
if os.getenv('OPENCC_DIR'):
    sys.path.insert(0, os.environ['OPENCC_DIR'])
import mmd_tools

mmd_tools.register()
root = Path(__file__).resolve().parents[1] / 'Builds'
for title in ('Arena', 'Training', 'WeighIn'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = 'Skyline_' + title
    folder = root / name
    meta = json.loads((folder / 'source.json').read_text(encoding='utf8'))
    result = bpy.ops.mmd_tools.import_model(
        filepath=str(folder / (name + '.pmx')),
        scale=0.1,
        clean_model=False,
        remove_doubles=False,
        log_level='ERROR',
    )
    assert result == {'FINISHED'}
    objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    faces = sum(len(o.data.polygons) for o in objects)
    materials = sum(len(o.data.materials) for o in objects)
    images = {Path(bpy.path.abspath(i.filepath)).name for i in bpy.data.images if min(i.size) > 0}
    print('MMD IMPORT', title, faces, materials, len(images), flush=True)
    assert faces == meta['triangles'] and materials == meta['materials']
    assert set(meta['textures']) <= images, set(meta['textures']) - images
    (arm,) = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
    assert len(arm.data.bones) == 1 + meta['ropeControls'] + (6 if title == 'Arena' else 0)
    if title == 'Arena':
        for key in ('BlueLamp', 'BlueAim', 'RedLamp', 'RedAim', 'FeedCamera', 'FeedAim'):
            assert not any(arm.pose.bones[key].lock_location)
    # Imported PMX uses Blender metres with Z up. Check the bare mat, print
    # and both sides of the standing area on each ring.
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    if title == 'Arena':
        from mathutils import Vector

        data = (folder / 'SkylineScreens.x').read_text('ascii').splitlines()
        start = data.index('32;') + 1
        points = []
        for row in data[start : start + 32]:
            x, y, z = map(float, row.rstrip(';,').split(';'))
            points.append(Vector((x, z, y)) * 0.1)
        for k in range(8):
            corners = points[k * 4 : k * 4 + 4]
            center = sum(corners, Vector()) / 4
            n = Vector((center.x, center.y, 0)).normalized()
            if k >= 4:
                n = -n
            distances = []
            for pos in [center] + [center.lerp(v, 0.94) for v in corners]:
                hit, point, *_ = bpy.context.scene.ray_cast(deps, pos + n * 0.25, -n, distance=0.75)
                distances.append(round((pos - point).dot(n), 4) if hit else None)
            target = 0.0693 if k < 4 else 0.1894
            assert all(d and abs(d - target) < 0.001 for d in distances), (k, distances)
            print("PANEL", k, distances)
    for centre in (0, 11.30) if title == 'Training' else (0,):
        heights = []
        for offset in (-1.0, -0.12, 0.0, 0.12, 1.0):
            hit, point, *_ = bpy.context.scene.ray_cast(
                deps, (centre + offset, 0, 0.1), (0, 0, -1), distance=0.2
            )
            assert hit and abs(point.z) < 0.001, (title, centre, offset, hit, point)
            heights.append(round(point.z, 6))
        print('MMD footing', title, centre, heights, flush=True)

    # Pose actual imported bones and ray-cast the rope at its new location.
    # Verify the reset restores this span. Tier isolation is checked in verify.py.
    for ring, cx in {'Arena': [('Main', 0)], 'Training': [('West', 0), ('East', 11.3)], 'WeighIn': []}[title]:
        bone = arm.pose.bones[ring + '+X_1_3']
        assert not any(bone.lock_location)

        def surface(deps=deps, cx=cx, ring=ring, bone=bone):
            hit, pos, *_ = bpy.context.scene.ray_cast(deps, (cx + 3.75, 0, 0.4), (-1, 0, 0), distance=1)
            assert hit, (ring, bone.name)
            return pos.x - cx

        original = surface()
        assert abs(original - 3.1) < 0.002, original
        bone.location.x = 0.25
        bpy.context.view_layer.update()
        delta = surface() - original
        assert abs(delta - 0.25) < 0.002, (ring, delta)
        bone.location.x = 0.0
        bpy.context.view_layer.update()
        assert abs(surface() - original) < 1e-5
        print('MMD pull and reset', ring, delta, flush=True)
