"""Build the manual rope rig from the previously extracted ring in Blender 5.1."""

from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Vector

COMMON = Path(__file__).resolve().parents[1]
NAME = "Skyline_MainRing_RedStairs"
OUTPUT = COMMON / "Blender/Rigs" / (NAME + "_Rigged")
GLB = COMMON / "Models/GLB" / (OUTPUT.name + ".glb")
SIDES = ("East", "North", "West", "South")
WIDTH = 2.94
TIE = 1.025
PARTS = ("A", "Center", "B")
Z = Vector((0, 0, 1))


def axes(side):
    normal = Vector(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))[side])
    return normal, Z.cross(normal)


def location(side, level, x):
    normal, tangent = axes(side)
    return normal * 3.075 + tangent * x + Z * (1.4 + 0.3 * level)


def tag(side, level, part):
    return f"{SIDES[side]}_{level + 1}_{part}"


def falloff(distance):
    # A center displacement produces a cosine bell. A side displacement
    # adds a second bell confined to that half. Both vanish at the posts.
    h = cos(0.5 * pi * min(1, abs(distance) / WIDTH)) ** 2
    return h, 4 * h * (1 - h)


def weights(side, level, x, portable):
    end = 'A' if x < 0 else 'B'
    mid = tag(side, level, 'Center')
    outer = tag(side, level, end)
    if portable:
        # glTF has no Copy Location constraints. Give each joint a smooth
        # direct influence, shared between the span and the spacer.
        t = min(2, abs(x) * 2 / WIDTH)
        left, right = (mid, outer) if t <= 1 else (outer, 'Anchor')
        t = t if t <= 1 else t - 1
        s = t * t * (3 - 2 * t)
        return {left: 1 - s, right: s}
    h, local = falloff(x)
    # Outer deformation bones carry half of center travel plus twice
    # the handle offset. These quadratic weights form a partition of unity.
    return {mid: h * h, outer: local / 2, 'Anchor': (1 - h) ** 2}


def skin(rig, portable):
    for name in ('Ropes', 'Spacers'):
        ob = bpy.data.objects[name]
        ob.parent = rig
        modifier = ob.modifiers.new("Rope skin", 'ARMATURE')
        modifier.object = rig
        groups = {}
        for v in ob.data.vertices:
            if name == 'Ropes':
                side = ob.data.attributes['Side'].data[v.index].value - 1
                level = ob.data.attributes['Level'].data[v.index].value
                x = round(v.co.dot(axes(side)[1]), 4)
                mix = weights(side, level, x, portable)
            else:
                side = max(range(4), key=lambda i: v.co.dot(axes(i)[0]))
                sign = -1 if v.co.dot(axes(side)[1]) < 0 else 1
                # The spacer is centered on a dedicated rope section at +/-1.025m.
                z = min(3, max(0, round((v.co.z - 1.4) / 0.3, 4)))
                low = min(2, int(z))
                z = low + min(1, max(0, ((z - low) * 0.3 - 0.052) / 0.196))
                mix = {}
                for level in range(4):
                    amount = max(0, 1 - abs(level - z))
                    if portable:
                        values = weights(side, level, sign * TIE, True)
                    else:
                        values = {tag(side, level, 'TieA' if sign < 0 else 'TieB'): 1}
                    for key, value in values.items():
                        mix[key] = mix.get(key, 0) + amount * value
            mix = {k: w for k, w in mix.items() if w > 1e-6}
            assert 1 <= len(mix) <= 4
            total = sum(mix.values())
            for key, value in mix.items():
                bone = 'DEF_' + key
                if bone not in groups:
                    groups[bone] = ob.vertex_groups.new(name=bone)
                groups[bone].add([v.index], value / total, 'REPLACE')


def widget(side, center):
    # Wire symbols have no renderable geometry. Bone axes match world XYZ.
    normal, tangent = axes(side)
    size = 0.098 if center else 0.077
    n = 24 if center else 4
    points, edges = [], []
    for second in (Z, normal):
        start = len(points)
        for i in range(n):
            a = i * 2 * pi / n
            points.append(size * (cos(a) * tangent + sin(a) * second))
            edges.append((start + i, start + (i + 1) % n))
    mesh = bpy.data.meshes.new("Handle")
    mesh.from_pydata(points, edges, [])
    return bpy.data.objects.new("Handle", mesh)


def build(portable=False):
    bpy.ops.wm.open_mainfile(filepath=str(COMMON / "Blender/Rings" / (NAME + ".blend")))
    scene = bpy.context.scene
    arm = bpy.data.armatures.new("RopeRig")
    rig = bpy.data.objects.new("RopeRig", arm)
    scene.collection.objects.link(rig)
    rig.show_in_front = True
    arm.display_type = 'WIRE'
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    hidden = arm.collections.new('Internal')
    controls = [arm.collections.new(s) for s in SIDES] if not portable else []
    bpy.ops.object.mode_set(mode='EDIT')

    def bone(key, point, parent=None):
        b = arm.edit_bones.new(key)
        b.head, b.tail = point, point + Vector((0, 0.1, 0))
        b.use_deform = key.startswith('DEF_')
        if parent:
            b.parent = arm.edit_bones[parent]

    bone('Root', Vector())
    bone('DEF_Anchor', Vector(), 'Root')
    for side in range(4):
        for level in range(4):
            for part, x in zip(PARTS, (-WIDTH / 2, 0, WIDTH / 2)):
                key = tag(side, level, part)
                p = location(side, level, x)
                bone('DEF_' + key, p, 'Root')
                if not portable:
                    if part != 'Center':
                        bone('FOLLOW_' + key, p, 'Root')
                        bone(
                            'DEF_' + tag(side, level, 'Tie' + part),
                            location(side, level, -TIE if x < 0 else TIE),
                            'Root',
                        )
                    bone('CTRL_' + key, p, 'Root' if part == 'Center' else 'FOLLOW_' + key)
    bpy.ops.object.mode_set(mode='OBJECT')
    skin(rig, portable)
    bpy.context.view_layer.update()
    if portable:
        bpy.ops.export_scene.gltf(
            filepath=str(GLB),
            export_format='GLB',
            export_skins=True,
            export_animations=False,
            export_vertex_color='MATERIAL',
            export_all_vertex_colors=False,
        )
        return

    def follow(owner, target, amount):
        c = rig.pose.bones[owner].constraints.new('COPY_LOCATION')
        c.target, c.subtarget = rig, target
        c.owner_space = c.target_space = 'LOCAL'
        c.use_offset = True
        c.influence = amount

    symbols = {(s, c): widget(s, c) for s in range(4) for c in (True, False)}
    for b in arm.bones:
        if not b.name.startswith('CTRL_'):
            hidden.assign(b)
            b.hide_select = True
            continue
        _, side_name, level, part = b.name.split('_')
        side = SIDES.index(side_name)
        controls[side].assign(b)
        pb = rig.pose.bones[b.name]
        pb.custom_shape = symbols[side, part == 'Center']
        pb.use_custom_shape_bone_size = False
        pb.custom_shape_wire_width = 2.5
        pb.lock_rotation = pb.lock_scale = (True, True, True)
        pb.lock_rotation_w = True
        pb.lock_location = (side % 2 == 1, side % 2 == 0, False)
        b.color.palette = 'CUSTOM'
        colors = b.color.custom
        colors.normal = (0.15, 0.88, 1) if part == 'Center' else (1, 0.7, 0.11)
        colors.select = (1, 0.32, 0.07)
        colors.active = (1, 1, 1)
        key = b.name[5:]
        center = 'CTRL_' + tag(side, int(level) - 1, 'Center')
        if part == 'Center':
            follow('DEF_' + key, center, 1)
        else:
            follow('FOLLOW_' + key, center, 0.5)
            follow('DEF_' + key, center, 0.5)
            for _ in range(2):
                follow('DEF_' + key, b.name, 1)
            tie = 'DEF_' + tag(side, int(level) - 1, 'Tie' + part)
            h, local = falloff(TIE)
            follow(tie, center, h)
            follow(tie, b.name, local)

    hidden.is_visible = False
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            space.overlay.show_overlays = True
            space.overlay.show_floor = space.overlay.show_cursor = False
            space.overlay.show_axis_x = space.overlay.show_axis_y = False
            space.overlay.show_relationship_lines = False
            space.overlay.show_bones = True
            space.region_3d.view_distance = 12
            space.region_3d.view_location = (0, 0, 1.15)
            space.region_3d.view_rotation = Vector((0.32, -1, -0.45)).to_track_quat('-Z', 'Y')
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='DESELECT')
    active = rig.pose.bones['CTRL_North_4_Center']
    arm.bones.active = active.bone
    active.select = True
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT.with_suffix('.blend')), compress=True)


if __name__ == '__main__':
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    GLB.parent.mkdir(parents=True, exist_ok=True)
    build()
    build(portable=True)
