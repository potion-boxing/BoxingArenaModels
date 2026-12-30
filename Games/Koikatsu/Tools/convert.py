"""Bake the verified GLBs into layer-switchable Koikatsu Studio sets.

Run with Python 3 and NumPy. No game assets or Blender installation required.
"""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import struct
import numpy as np

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME.parents[1]
OUT = GAME / 'Builds/stage/BepInEx/plugins/SkylineBoxing'
SETS = {'Arena': (1118, 619574), 'Training': (71, 289723), 'WeighIn': (25, 34616)}
MAX_VERTS = 32000  # Leave room for back faces in Unity 5's 16-bit mesh.
REFLECT = np.diag([1., 1., -1., 1.])


def audit_capture():
    """Cross-check the current isolated Unity capture against the placement manifests."""
    items = json.loads((ROOT / '.work/maps/scene.json').read_text('utf8'))['items']
    seen = defaultdict(list)
    for name, phases in zip(SETS, (range(1, 6), (7,), (8,))):
        path = ROOT / 'Common/Blender/Maps' / name / ('Skyline_' + name + '.json')
        rows = json.loads(path.read_text('utf8'))
        keys = set()
        for row in rows:
            i = int(row['name'].split('_')[0])
            item = items[i]
            assert row['phase'] in phases and row['phase'] == item['phase']
            assert row['source'] == item['path'] and row['asset'] == item['asset'], row['name']
            assert row['unityMatrix'] == item['matrix'] and row['active'] == item['active']
            key = row['source'], row['mesh'], tuple(row['unityMatrix'])
            assert key not in keys, key
            keys.add(key)
            seen[i].append(row['name'])
    excluded = {i for i, item in enumerate(items)
                if item['path'].startswith('TrainingRoom/GloveCabinets/') or item['mesh'].startswith('GloveShared')}
    assert set(seen) == set(range(len(items))) - excluded
    for i, parts in seen.items():
        if items[i]['mesh'] in ('GlassHall', 'TrainingStructure', 'WeighIn'):
            assert len(parts) == 3 and all(any(p.endswith(s) for p in parts)
                                           for s in ('Ceiling', 'Walls', 'Floor'))
        else:
            assert len(parts) == 1, parts
    print('PASS Unity capture:', len(seen), 'renderers, no missing or duplicate placements')


def matrix(obj):
    if 'matrix' in obj:
        return np.array(obj['matrix']).reshape(4, 4).T
    x, y, z, w = obj.get('rotation', [0, 0, 0, 1])
    rot = np.array([[1-2*y*y-2*z*z, 2*x*y-2*z*w, 2*x*z+2*y*w],
                    [2*x*y+2*z*w, 1-2*x*x-2*z*z, 2*y*z-2*x*w],
                    [2*x*z-2*y*w, 2*y*z+2*x*w, 1-2*x*x-2*y*y]])
    out = np.eye(4)
    out[:3, :3] = rot * obj.get('scale', [1, 1, 1])
    out[:3, 3] = obj.get('translation', [0, 0, 0])
    return out


def srgb(x):
    c = np.clip(x, 0., 1.)
    return np.where(c <= .0031308, c * 12.92, 1.055*c**(1/2.4)-.055)


def rope_sections(name, world, xyz, faces, ties):
    # Training combines the ropes and ties into a single mesh. Work in ring
    # space so that vertex order, winding and palette changes do not matter.
    center = world[:3, 3]
    ring = 'Main' if name in ('Ropes', 'Spacers') else ('West' if center[0] < 0 else 'East')
    expected = {'Main': (0, 0, 0), 'West': (-5.65, 0, 14.15), 'East': (5.65, 0, 14.15)}
    assert np.allclose(center, expected[ring], atol=1e-5)
    x, y, z = (xyz - center).T
    side = np.column_stack((x, z, -x, -z)).argmax(axis=1)
    level = np.rint((y - 1.4) / .3).astype(int)
    radius = np.hypot(np.maximum(abs(x), abs(z)) - 3.075, y - (1.4 + .3*level))
    used = np.unique(faces)
    if ties:
        assert np.all(abs(np.minimum(abs(x[used]), abs(z[used])) - 1.025) < .022)
    else:
        assert np.all(abs(radius[used] - .025) < 1e-5)
    assert np.all((level[used] >= 0) & (level[used] <= 3))
    ids = (side*5 + (4 if ties else level))[faces]
    assert np.all(ids == ids[:, :1]), 'Triangle crosses rope sections'
    for section in np.unique(ids):
        direction, tier = divmod(section, 5)
        part = faces[ids[:, 0] == section]
        assert len(part) == (2208 if tier == 4 else 1628)
        yield f'Rope_{ring}_{direction}_{tier}', part


def pack_map(title, rigged=False, split_arena=False, adjust_print=None):
    raw = (ROOT / 'Common/Models/GLB' / ('Skyline_' + title + '.glb')).read_bytes()
    magic, version, size, n, kind = struct.unpack_from('<4sIII4s', raw)
    assert (magic, version, size, kind) == (b'glTF', 2, len(raw), b'JSON')
    doc = json.loads(raw[20:20+n])
    if any(x in raw[20:20+n].lower() for x in (b'gloveshared', b'glovecabinets', b'winning_lace', b'm_gloves')):
        raise ValueError('Excluded display geometry in '+title)
    blob = memoryview(raw)[28+n:]

    def view(i):
        v = doc['bufferViews'][i]
        assert v['buffer'] == 0 and 'byteStride' not in v
        offset = v.get('byteOffset', 0)
        return blob[offset:offset+v['byteLength']]

    def values(i):
        a = doc['accessors'][i]
        assert 'sparse' not in a and not a.get('normalized')
        dtype = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']]
        cols = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
        return np.frombuffer(view(a['bufferView']), dtype=dtype, count=a['count']*cols,
                             offset=a.get('byteOffset', 0)).reshape(-1, cols)

    # Preserve names, paths, authored extras and packed PNGs, including hidden marks.
    provenance = dict(project='potion-boxing/BoxingArenaModels', source=title,
                      sha256=hashlib.sha256(raw).hexdigest(), asset=doc['asset'],
                      nodes=[(o['name'], o.get('extras', {})) for o in doc['nodes']],
                      meshes=[(m['name'], m.get('extras', {})) for m in doc['meshes']])
    normal_images = {doc['textures'][m['normalTexture']['index']]['source']
                     for m in doc['materials'] if 'normalTexture' in m}
    images = []
    for im in doc['images']:
        assert im['mimeType'] == 'image/png'
        images.append(view(im['bufferView']))

    batches = defaultdict(list)
    kinds = Counter()
    counts = [0, 0]
    bounds = []
    transforms = {}
    def visit(i, parent):
        node = doc['nodes'][i]
        assert i not in transforms
        world = parent @ matrix(node)
        transforms[i] = world
        for child in node.get('children', []):
            visit(child, world)
    for root in doc['scenes'][doc.get('scene', 0)]['nodes']:
        visit(root, REFLECT)

    for idx, world in transforms.items():
        node = doc['nodes'][idx]
        if 'mesh' not in node:
            continue
        name = node['name']
        group = next((g for g in ('Crowd', 'Ceiling', 'Walls') if name.endswith(g)), 'Set')
        if split_arena and title == 'Arena' and name in {
                'Platform','Trim','Logos','Posts','RedPad','BluePad','NeutralPads','Turnbuckles',
                'RopeBends','RedStairs','0000_StairsBlue_01','0001_StairsWhite_01'}:
            group = 'Ring'
        # COM3D2 uses external studio lights. Separate overhead scenery before
        # batching so it cannot eclipse the subjects or disable prop shadows.
        if split_arena and (name == 'Window skyline' or name.endswith('_MidnightSkyline')
                            or name.partition('_')[2].startswith(('CrownAndScoreboards', 'Scoreboard_', 'Screen_', 'Light', 'FollowSpot'))):
            group = 'Backdrop'
        kinds[group] += 1
        counts[0] += 1
        basis = world[:3, :3]
        for prim in doc['meshes'][node['mesh']]['primitives']:
            assert prim.get('mode', 4) == 4
            attrs = prim['attributes']
            xyz = values(attrs['POSITION']) @ basis.T + world[:3, 3]
            norm = values(attrs['NORMAL']) @ np.linalg.inv(basis)
            norm /= np.maximum(np.linalg.norm(norm, axis=1, keepdims=True), 1.e-8)
            assert np.isfinite(xyz).all() and np.isfinite(norm).all()
            bounds.append((xyz.min(0), xyz.max(0)))
            faces = values(prim['indices']).reshape(-1, 3)
            assert faces.max() < len(xyz)
            if np.linalg.det(basis) < 0:
                faces = faces[:, ::-1]
            counts[1] += len(faces)
            mat = doc['materials'][prim['material']]
            pbr = mat['pbrMetallicRoughness']
            tint = np.array(pbr.get('baseColorFactor', (1, 1, 1, 1))[:3])
            strength = mat.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1)
            glow = tuple(np.array(mat.get('emissiveFactor', [0]*3))*strength)
            metal = pbr.get('metallicFactor', 1.)
            smooth = 1. - pbr.get('roughnessFactor', 1.)
            cut = mat.get('alphaMode') == 'MASK'
            color = values(attrs['COLOR_0']) if 'COLOR_0' in attrs else np.ones_like(xyz)
            tex = pbr.get('baseColorTexture')
            bump = mat.get('normalTexture')
            if bump:
                assert tex is None and np.isclose(bump['scale'], .85) and np.isclose(smooth, .71)
                # A solid tint leaves UV0 available for the PVC normal map.
                image = doc['textures'][bump['index']]['source']
                uv = values(attrs['TEXCOORD_0']).copy()
                uv[:, 1] = 1. - uv[:, 1]
                strands = name == 'Ropes' or name.endswith('_RopeRig')
                sections = rope_sections(name, world, xyz, faces, False) if rigged and strands else [(group, faces)]
                for section, part in sections:
                    for shade in np.unique(color[part[:, 0]], axis=0):
                        subset = part[np.all(color[part[:, 0]] == shade, axis=1)]
                        used, indices = np.unique(subset.ravel(), return_inverse=True)
                        assert np.all(color[used] == shade)
                        key = (section, image, False, False, tuple(srgb(tint*shade)), metal, smooth, glow)
                        batches[key].append((xyz[used], norm[used], uv[used], indices))
            elif tex:
                info = doc['textures'][tex['index']]
                image = info['source']
                clamp = doc['samplers'][info['sampler']].get('wrapS') == 33071
                uv = values(attrs['TEXCOORD_0']).copy()
                uv[:, 1] = 1. - uv[:, 1]
                # Logos use several ink colours on one transparent sheet.
                swatches, ids = np.unique(color[faces[:, 0]], axis=0, return_inverse=True)
                for j, swatch in enumerate(swatches):
                    f = faces[ids.ravel() == j]
                    used, indices = np.unique(f.ravel(), return_inverse=True)
                    key = (group, image, clamp, cut, tuple(srgb(tint*swatch)), metal, smooth, glow)
                    batches[key].append((xyz[used], norm[used], uv[used], indices))
            else:
                # The Standard shader ignores vertex colours. Bake them into a point
                # palette per batch. Keep each triangle on a single palette entry.
                base = srgb((color[faces[:, 0]]+color[faces[:, 1]]+color[faces[:, 2]])*tint/3.)
                rgb = np.rint(base*255).astype('u1')
                key = (group, -1, False, False, (1., 1., 1.), metal, smooth, glow)
                if rigged and (name in ('Ropes', 'Spacers') or name.endswith('_RopeRig')):
                    assert mat['name'] == 'M_Spacers'
                    for section, part in rope_sections(name, world, xyz, faces, True):
                        used, indices = np.unique(part.ravel(), return_inverse=True)
                        palette = np.rint(srgb(color[used]*tint)*255).astype('u1')
                        assert np.all(palette[indices.reshape(-1, 3)] == palette[indices.reshape(-1, 3)[:, :1]])
                        batches[(section,) + key[1:]].append((xyz[used], norm[used], palette, indices))
                elif np.array_equal(color[faces[:, 0]], color[faces[:, 1]]) and np.array_equal(color[faces[:, 0]], color[faces[:, 2]]):
                    batches[key].append((xyz, norm, np.rint(srgb(color*tint)*255).astype('u1'), faces.ravel()))
                else:
                    # Retain hard colour boundaries even where vertices are shared.
                    ix = faces.ravel()
                    batches[key].append((xyz[ix], norm[ix], np.repeat(rgb, 3, axis=0), np.arange(len(ix))))
    assert tuple(counts) == SETS[title], counts
    assert kinds['Ceiling'] == kinds['Walls'] == 1
    if title == 'Arena':
        assert kinds['Crowd'] == 6
        if split_arena: assert kinds['Ring'] == 12
    if adjust_print is not None:
        for key, chunks in batches.items():
            batches[key] = [(adjust_print(title, pos), norm, uv, tri)
                            for pos, norm, uv, tri in chunks]
    return save(title, provenance, images, normal_images, batches, counts, kinds, bounds)


def save(title, provenance, images, normal_images, batches, counts, kinds, bounds):
    path = OUT / (title + '.skymap')
    parts = []
    for key, entries in batches.items():
        for pos, normals, coords, tri in entries:
            parts_for_key = parts[-1] if parts and parts[-1][0] == key else None
            # Large single meshes and combined seats must stay within 16-bit limits.
            if len(pos) > MAX_VERTS:
                for start in range(0, len(tri), 30000):
                    used, sub = np.unique(tri[start:start+30000], return_inverse=True)
                    parts.append([key, len(used), [(pos[used], normals[used], coords[used], sub)]])
            else:
                if not parts_for_key or parts_for_key[1] + len(pos) > MAX_VERTS:
                    parts_for_key = [key, 0, []]
                    parts.append(parts_for_key)
                parts_for_key[2].append((pos, normals, coords, tri + parts_for_key[1]))
                parts_for_key[1] += len(pos)
    assert sum(len(t) for _, _, chunk in parts for _, _, _, t in chunk) == counts[1]*3
    with path.open('wb') as f:
        def put(fmt, *args):
            f.write(struct.pack('<'+fmt, *args))
        def block(data):
            put('i', len(data))
            f.write(data)
        f.write(b'SKYKK002')
        block(json.dumps(provenance, ensure_ascii=False).encode())
        put('i', len(images))
        for i, data in enumerate(images):
            put('?', i in normal_images)
            block(data)
        put('i', len(parts))
        for (group, image, clamp, cut, tint, metal, smooth, glow), count, chunk in parts:
            block(group.encode())
            put('i??8f', image, clamp, cut, *tint, metal, smooth, *glow)
            pos, normals, uv, tri = (np.concatenate(col) for col in zip(*chunk))
            if image == -1:
                unique, ids = np.unique(uv, axis=0, return_inverse=True)
                width = min(256, len(unique))
                height = (len(unique)+width-1)//width
                rgba = np.full((height*width, 4), 255, 'u1')
                rgba[:len(unique), :3] = unique
                put('ii', width, height)
                f.write(rgba.tobytes())
                uv = np.column_stack(((ids % width + .5)/width, (ids // width + .5)/height))
            assert count == len(pos) <= MAX_VERTS and tri.max() < count
            assert np.isfinite(uv).all()
            put('ii', count, len(tri))
            f.write(np.column_stack([pos, normals, uv]).astype('<f4').tobytes())
            f.write(tri.astype('<u2').tobytes())
        f.write(b'END!')
    info = dict(objects=counts[0], triangles=counts[1], batches=len(parts), groups=kinds,
                min=np.min(bounds, axis=(0, 1)).tolist(), max=np.max(bounds, axis=(0, 1)).tolist(),
                textures=len(images), sourceSHA256=provenance['sha256'],
                mapSHA256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(title, info)
    return info


if __name__ == '__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Validation needs asserts enabled')
    if '--audit' in sys.argv:
        audit_capture()
    rigged = '--rigged' in sys.argv
    if rigged:
        OUT = ROOT / '.work/kk/RigStage'
    OUT.mkdir(parents=True, exist_ok=True)
    report = {name: pack_map(name, rigged, split_arena=rigged and name == "Arena") for name in SETS}
    ((OUT if rigged else GAME / 'Builds') / 'audit.json').write_text(json.dumps(report, indent=2), encoding='utf8')
