"""Compare a fresh glTF import against the Blender asset and measured Unity dimensions."""

from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

COMMON = Path(__file__).resolve().parents[1]
BASE = COMMON / 'Blender/Rings' / 'Skyline_MainRing_RedStairs'


def world_vertices(obj):
    return np.array([obj.matrix_world @ v.co for v in obj.data.vertices])


def snapshot():
    bpy.context.view_layer.update()
    result = {}
    for ob in bpy.context.scene.objects:
        assert ob.type == 'MESH'
        xyz = world_vertices(ob)
        assert np.isfinite(xyz).all()
        assert len(ob.data.materials) == 1 and ob.data.color_attributes
        result[ob.name] = (len(ob.data.polygons), np.stack((xyz.min(0), xyz.max(0))))
    return result


def check_landmarks():
    objects = bpy.context.scene.objects
    platform = objects['Platform']
    # The center stripe sits 13 mm above the physical canvas.
    for x, height in [(0, 1.013), (-1.5, 1), (1.5, 1)]:
        hit, point, normal, _index = platform.ray_cast(Vector((x, 0, 3)), Vector((0, 0, -1)))
        print('Surface', point)
        assert hit and abs(point.z - height) < 1e-5 and normal.z > 0.99
    ropes = world_vertices(objects['Ropes'])
    levels = np.unique(np.round(ropes[:, 2], 1))
    assert np.allclose(levels, [1.4, 1.7, 2, 2.3])
    for level in levels:
        band = ropes[np.abs(ropes[:, 2] - level) < 0.04]
        assert np.allclose(band.min(0), [-3.1, -3.1, level - 0.025], atol=1e-5)
        assert np.allclose(band.max(0), [3.1, 3.1, level + 0.025], atol=1e-5)
    print('Rope levels', levels)
    stairs = objects['RedStairs']
    # Check the highest horizontal surface per tread, including grip strips.
    surfaces = [
        (stairs.matrix_world @ p.center).z
        for p in stairs.data.polygons
        if p.normal.z > 0.999 and abs(p.center.x + p.center.y) < 0.5
    ]
    tops = [round(max(z for z in surfaces if abs(z - h) < 0.1), 5) for h in (0.25, 0.50, 0.75, 1)]
    print('Treads', tops)
    assert len(tops) == 4 and np.allclose(tops, [0.25234, 0.50156, 0.75078, 1], atol=0.00002)
    assert len(objects['Logos'].data.uv_layers) == 1


bpy.ops.wm.open_mainfile(filepath=str(BASE.with_suffix('.blend')))
expected = snapshot()
assert len(expected) == 12
assert bpy.data.images['Skyline_Ink'].packed_file
check_landmarks()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(COMMON / 'Models/GLB' / (BASE.name + '.glb')))
actual = snapshot()
assert actual.keys() == expected.keys()
for name, (count, bounds) in actual.items():
    expected_count, expected_bounds = expected[name]
    assert count == expected_count and np.allclose(bounds, expected_bounds, atol=1e-5, rtol=0)
    print(name, count, 'max bound error', abs(bounds - expected_bounds).max())
check_landmarks()
print('Total triangles', sum(x[0] for x in actual.values()))
