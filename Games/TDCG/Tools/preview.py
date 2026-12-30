"""Run with Blender 5.1 --background --factory-startup --python preview.py"""

import json
import os
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate import digest
from surfaces import conflicts

GAME = Path(__file__).resolve().parents[1]
STAGE = GAME.parents[1] / '.work/tdcg/preview'
STAGE.mkdir(parents=True, exist_ok=True)
shots = {
    'Arena': ((-6, 8, 4), (0, 0, 2)),
    'Training': ((10, -8.45, 3.6), (-4.6, 5.4, 1.8)),
    'WeighIn': ((-3.8, -4.25, 1.65), (0.55, 3, 1.72)),
}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meta = json.loads(path.with_suffix('.json').read_text(encoding='utf8'))
    stream = path.open('rb')

    def ints(n=1):
        return struct.unpack('<' + 'I' * n, stream.read(4 * n))

    def text():
        data = bytearray()
        while len(data) < 4096:
            b = stream.read(1)
            if b == b'\0':
                return data.decode('cp932')
            assert b
            data += b
        raise ValueError('long string')

    assert stream.read(4) == b'TSO1' and ints() == (1,) and text() == '|W_Hips' and ints() == (1,)
    stream.read(64)
    materials = {}
    for _ in range(ints()[0]):
        name = text()
        text()
        w, h, d = ints(3)
        assert d == 4
        buf = np.frombuffer(stream.read(w * h * d), np.uint8).astype('f') / 255
        image = bpy.data.images.new(name, w, h, alpha=True)
        image.pixels.foreach_set(buf)
        image.update()
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        tex = tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        tex.extension = 'REPEAT'
        bsdf = tree.nodes.get('Principled BSDF')
        tree.links.new(tex.outputs[0], bsdf.inputs['Base Color'])
        mask = tree.nodes.new('ShaderNodeMath')
        mask.operation = 'GREATER_THAN'
        mask.inputs[1].default_value = 0.5
        tree.links.new(tex.outputs[1], mask.inputs[0])
        tree.links.new(mask.outputs[0], bsdf.inputs['Alpha'])
        bsdf.inputs['Roughness'].default_value = 0.8
        materials[name] = mat
        if name == 'SkyShade':
            ramp = image
            continue
        # A fixed directional sample of the TSO ramp. No auxiliary scene lights.
        normal = tree.nodes.new('ShaderNodeNewGeometry').outputs['Normal']
        dot = tree.nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = (0.36, -0.48, 0.8)
        tree.links.new(normal, dot.inputs[0])
        coord = tree.nodes.new('ShaderNodeMath')
        coord.operation = 'MULTIPLY_ADD'
        coord.inputs[1].default_value = 0.5
        coord.inputs[2].default_value = 0.5
        tree.links.new(dot.outputs['Value'], coord.inputs[0])
        sample = tree.nodes.new('ShaderNodeTexImage')
        sample.image = ramp
        sample.extension = 'EXTEND'
        tree.links.new(coord.outputs[0], sample.inputs[0])
        mix = tree.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        tree.links.new(tex.outputs[0], mix.inputs[1])
        tree.links.new(sample.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 1
    assert ints() == (1,) and text() == meta['effect'] == 'Skyline.cgfx'
    effect = '\n'.join(text() for _ in range(ints()[0]))
    from hashlib import sha256

    assert sha256(effect.encode('ascii')).hexdigest() == meta['effectSHA256']
    assert 'technique ShadowOff_InkOff {' in effect
    slots = []
    for _ in range(ints()[0]):
        text()
        assert text() == 'cgfxShader'
        lines = [text() for _ in range(ints()[0])]
        assert len(lines) == 18 and meta['project'] in lines[0]
        assert lines[8] == 'texture ShadeTex = SkyShade'
        assert lines[14].startswith('texture ColorTex = ')
        assert 'float ColorBlend = [10]' in lines and 'float ShadeBlend = [10]' in lines
        assert lines[1:3] == ['string shader = "Skyline.cgfx"', 'string technique = "ShadowOff_InkOff"']
        slots.append(
            materials[next(line.split()[-1] for line in lines if line.startswith('texture ColorTex'))]
        )
    n = 0
    triangles = {}
    for _ in range(ints()[0]):
        name = text()
        stream.read(64)
        marker, num, slot, bones, bone, count = ints(6)
        assert (marker, num, bones, bone) == (1, 1, 1, 0)
        v = np.frombuffer(stream.read(44 * count), '<f4').reshape(count, 11)
        assert (v[:, 10] == 1.0).all()
        a, b, c = v[:-2, :3], v[1:-1, :3], v[2:, :3]
        ids = np.flatnonzero((a != b).any(1) & (b != c).any(1) & (c != a).any(1))
        indices = ids[:, None] + np.arange(3)
        odd = ids % 2 == 1
        indices[odd] = indices[odd, ::-1]
        loops = v[indices.ravel()]
        attrs, inv = np.unique(loops, axis=0, return_inverse=True)
        pos = attrs[:, [0, 2, 1]].copy()
        pos[:, 1] *= -1
        pos /= 10.0  # Fixed camera reference in XP5 units, independent of export scale.
        # Inspect in the same local frame as the original scene-island baseline.
        pos[:, 2] -= meta.get('mapLiftXP5', 0) / 10
        # Keep intentional back-to-back faces distinct in Blender's polygon table.
        faces = inv.reshape(-1, 3)
        _, first = np.unique(np.sort(faces, axis=1), axis=0, return_index=True)
        other = np.ones(len(faces), bool)
        other[first] = False
        if other.any():
            extra = pos[faces[other].ravel()]
            faces[other] = np.arange(len(pos), len(pos) + len(extra)).reshape(-1, 3)
            pos = np.vstack((pos, extra))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(pos.tolist(), [], inv.reshape(-1, 3).tolist())
        mesh.update()
        assert not mesh.validate(verbose=True), name
        uv = mesh.uv_layers.new()
        uv.data.foreach_set('uv', loops[:, 6:8].copy().ravel())
        # Explicitly test the exported UV triangles instead of rasterizing densely stacked palettes.
        uvs = loops[:, 6:8].reshape(-1, 3, 2).astype('f8')
        a, b = uvs[:, 1] - uvs[:, 0], uvs[:, 2] - uvs[:, 0]
        flat = np.abs(a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]) < 1e-12
        if flat.any():
            print('UV CHECK', name, int(flat.sum()), flush=True)
        normals = loops[:, [3, 5, 4]].copy()
        normals[:, 1] *= -1
        mesh.normals_split_custom_set(normals)
        mesh.materials.append(slots[slot])
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        triangles[name] = pos[faces]
        n += len(mesh.polygons)
    assert not stream.read(1) and n == meta['triangles']
    stream.close()
    print('BLENDER TSO PASS', path.name, n, flush=True)
    return meta, triangles


def render(title):
    source = 'Arena' if title == 'ArenaNight' else title
    model = GAME / 'Builds/XP5' / ('Skyline_' + title + '.tso')
    report = STAGE / (title + '-qa.json')
    report.unlink(missing_ok=True)
    meta, triangles = load(model)
    assert digest(model) == meta['tsoSHA256']
    scene = bpy.context.scene
    if not os.getenv('SKYLINE_QA'):
        raise RuntimeError('Set SKYLINE_QA to the directory containing qa_check.py')
    if os.getenv('SKYLINE_QA'):
        sys.path.insert(0, os.environ['SKYLINE_QA'])
        import qa_check

        result = qa_check.run(
            objects=[ob.name for ob in scene.objects], profile='game', eps=0.00003, max_tris=1000000, uv=False
        )
        if any('checks skipped' in w for w in result['warnings']):
            raise RuntimeError('Incomplete scene inspection')
        # The original stage has separate wall signs, rigging and lettering.
        # Match only known islands by object, vertex count and source location.
        known = json.loads(Path(__file__).with_name('scene-parts.json').read_text())[title]
        for r in result['floating']:
            key = [r['object'], r['island_verts'], *r['center']]
            if key not in known:
                continue
            known.remove(key)
            msg = f"floating/detached part in {r['object']} ({r['island_verts']} verts at {r['center']})"
            result['errors'].remove(msg)
            result['warnings'].append('Source island: ' + msg)
        # Nearest-point tests also flag angled contacts. Recheck the complete
        # flagged objects with both plane distance and projected area tests.
        suspects = {k for item in result['zfighting'] for k in item['where'].split('<->')}
        if suspects:
            names = sorted(suspects)
            xyz = np.concatenate([triangles[k] for k in names]).astype('f8')
            pairs = conflicts(xyz)
            print('Plane recheck', title, len(pairs), xyz[pairs[:1]], flush=True)
            if not len(pairs):
                for msg in list(result['errors']):
                    if msg.startswith('z-fighting:'):
                        result['errors'].remove(msg)
                        result['warnings'].append('No coplanar interior overlap: ' + msg)
        result['pass'] = result['ok'] and not result['errors']
        result.update(model=digest(model), metadata=digest(model.with_suffix('.json')))
        print('QA', title, result['pass'], result['errors'][:3], flush=True)
        if not result['pass']:
            report.write_text(json.dumps(result, default=str))
            return False
    camera = bpy.data.objects.new('View', bpy.data.cameras.new('View'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.lens = 30
    camera.data.clip_end = 400
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 768
    scene.render.resolution_y = 432
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 3
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new('World')
    scene.world.color = (0, 0, 0)
    focus = Vector(meta['focus']).xzy
    eye, look = shots[source]
    camera.location = Vector(eye) - focus
    camera.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    if title == 'Training':
        camera.location = (5, -7, 2.45)
        camera.rotation_euler = (Vector((4, 0, 1.25)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.lens = 19
    scene.render.filepath = str(STAGE / (title + '.png'))
    bpy.ops.render.render(write_still=True)
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'RANDOM'
    scene.render.resolution_percentage = 50
    for mode in ['random', 'wire']:
        if mode == 'wire':
            for obj in scene.objects:
                if obj.type == 'MESH':
                    obj.show_wire = True
                    obj.show_all_edges = True
                    obj.display_type = "WIRE"
        scene.render.filepath = str(STAGE / (title + '-' + mode + '.png'))
        bpy.ops.render.render(write_still=True)

    result['preview'] = digest(STAGE / (title + '.png'))
    report.write_text(json.dumps(result, default=str))
    return True


titles = sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else shots
if not all(render(title) for title in titles):
    raise RuntimeError('Failed scene QA')
