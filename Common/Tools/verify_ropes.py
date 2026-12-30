"""Run with Blender in background mode to exercise every handle on both models."""

from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

COMMON = Path(__file__).resolve().parents[1]
BASE = COMMON / 'Blender/Rigs' / 'Skyline_MainRing_RedStairs_Rigged'
SIDES = ['East', 'North', 'West', 'South']


def evaluated(obj):
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    coords = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get('co', coords)
    return coords.reshape(-1, 3)


def check(portable):
    if portable:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(
            filepath=str(COMMON / 'Models/GLB' / (BASE.name + '.glb')), disable_bone_shape=True
        )
    else:
        bpy.ops.wm.open_mainfile(filepath=str(BASE.with_suffix('.blend')))
    objs = bpy.context.scene.objects
    (rig,) = [o for o in objs if o.type == 'ARMATURE']
    prefix = 'DEF_' if portable else 'CTRL_'
    if not portable:
        print('Saved mode:', rig.mode, 'active:', rig.data.bones.active.name)
        assert rig.mode == 'POSE'
        assert len(bpy.context.visible_pose_bones) == 48
        assert all(b.custom_shape for b in bpy.context.visible_pose_bones)
        assert [b.name for b in bpy.context.selected_pose_bones] == ['CTRL_North_4_Center']
    ropes, straps = objs['Ropes'], objs['Spacers']
    for ob in [ropes, straps]:
        assert ob.modifiers[0].object == rig
        assert all(
            0 < len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < 1e-5
            for v in ob.data.vertices
        )
    assert sum(len(p.vertices) - 2 for o in objs if o.type == 'MESH' for p in o.data.polygons) == 59972
    rest, ties = evaluated(ropes), evaluated(straps)
    for obj, xyz in [(ropes, rest), (straps, ties)]:
        assert np.max(abs(xyz - np.array([v.co[:] for v in obj.data.vertices]))) < 3e-6
    # Use measured positions, independent of the builder's attributes or vertex order.
    normals = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]])
    rside = (rest @ normals.T).argmax(1)
    tside = (ties @ normals.T).argmax(1)
    heights = np.round((rest[:, 2] - 1.4) / 0.3)
    count = 0
    for s, side in enumerate(SIDES):
        along = rest @ normals[(s + 1) % 4]
        across = ties @ normals[(s + 1) % 4]
        for i in range(4):
            span = (rside == s) & (heights == i)
            for label, x in [('A', -1.47), ('Center', 0), ('B', 1.47)]:
                bone = rig.pose.bones[f'{prefix}{side}_{i + 1}_{label}']
                delta = 0.36 * normals[s] + np.array([0, 0, 0.095 * (-1) ** i])
                if portable:
                    world = bone.matrix.copy()
                    world.translation += rig.matrix_world.to_3x3().inverted() @ Vector(delta)
                    bone.matrix = world
                else:
                    bone.location = delta
                bpy.context.view_layer.update()
                d = evaluated(ropes) - rest
                ds = evaluated(straps) - ties
                center = span & (abs(along - x) < 0.0001)
                assert center.any() and np.max(abs(d[center] - delta)) < 5e-6, (bone.name, d[center][:1])
                assert np.max(abs(d[~span])) < 5e-6
                assert np.max(abs(d[span & (abs(along) > 2.939)])) < 5e-6
                assert np.max(abs(ds[tside != s])) < 5e-6
                for sign in (-1, 1):
                    tied = (tside == s) & (across * sign > 0) & (abs(ties[:, 2] - (1.4 + 0.3 * i)) < 0.005)
                    band = span & (abs(along - sign * 1.025) < 0.0001)
                    assert tied.any() and band.any()
                    assert np.max(abs(ds[tied] - d[band].mean(0))) < 5e-6, bone.name
                if not portable:
                    t = abs(along[span]) / 2.94
                    factor = (
                        np.cos(t * np.pi / 2) ** 2
                        if x == 0
                        else np.sin(t * np.pi) ** 2 * (along[span] * x > 0)
                    )
                    assert np.max(abs(d[span] - factor[:, None] * delta)) < 1e-5
                bone.location = (0, 0, 0)
                bpy.context.view_layer.update()
                count += 1
    assert np.max(abs(evaluated(ropes) - rest)) < 5e-6
    assert np.max(abs(evaluated(straps) - ties)) < 5e-6
    print('PASS', 'GLB' if portable else 'BLEND', count, 'controls, anchored ends, ties, isolation, reset')


check(False)
check(True)
