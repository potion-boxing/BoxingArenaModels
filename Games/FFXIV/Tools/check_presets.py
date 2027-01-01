"""Read the final ZIP independently. Check face orientation, side isolation and post anchors."""

import json
import sys
from io import BytesIO
from itertools import product
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

import numpy as np

OUT = Path(__file__).resolve().parents[1] / 'Builds'


def check_walkouts(triangles):
    # Trace lines of sight from inside each tunnel through the opening.
    for side in (-1, 1):
        x, y, z = triangles.transpose(2, 0, 1)
        depth = side * (x + z) / np.sqrt(2)
        wall = np.isclose(depth, 27.84).all(1) | np.isclose(depth, 27.88).all(1)
        across = side * (x[wall] - z[wall]) / np.sqrt(2)
        points = np.stack((across, y[wall]), axis=2)
        assert len(points) == 4, len(points)
        edges = np.roll(points, -1, axis=1) - points
        for offset in (-1.99, -1, 0, 1, 1.99):
            for height in (-0.99, 0.5, 1.5, 3.49):
                delta = [offset, height] - points
                cross = edges[:, :, 0] * delta[:, :, 1] - edges[:, :, 1] * delta[:, :, 0]
                assert (cross <= 1e-5).all(1).any(), (side, offset, height, 'inside')
                assert (cross >= -1e-5).all(1).any(), (side, offset, height, 'outside')


def model(raw, arena=False):
    stack, _, count, _, vo, io = unpack_from('<IIHHI8xI', raw, 4)
    meshes = 68 + stack + 8 + unpack_from('<I', raw, 68 + stack + 4)[0] + 56 + 180
    sections = []
    triangles = []
    for i in range(count):
        n, size, material, first, off = unpack_from('<H2xIH6xII', raw, meshes + i * 36)
        rows = np.frombuffer(raw, 'u1', n * 40, vo + off).reshape(n, 40)
        v = rows[:, :24].view('<f4').astype('f8')
        f = np.frombuffer(raw, '<u2', size, io + first * 2).reshape(-1, 3)
        a, b, c = v[f.T, :3]
        cross = np.cross(b - a, c - a)
        assert (np.sum(cross * v[f, 3:6].mean(1), axis=1) > 0).all(), i
        assert np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=0.002)
        sections.append(v[:, :3])
        if arena and material == 0:
            triangles.append(v[f, :3])
    if arena:
        check_walkouts(np.vstack(triangles))
    return np.vstack(sections)


def check_show(archive):
    def images(group):
        options = json.loads(archive.read(group))['Options']
        for opt in options:
            raw = archive.read(next(iter(opt['Files'].values())))
            w, h = unpack_from('<HH', raw, 8)
            yield np.frombuffer(raw, 'u1', offset=80).reshape(h, w, 4)

    groups = [json.loads(archive.read(p)) for p in sorted(archive.namelist()) if p.startswith('group_')]
    choices = [g['Options'] for g in groups]
    auto = choices[0][-1]['Name'] == 'Auto contact'
    assert list(map(len, choices)) == [6 + int(auto), 5, 4, 2]
    default = json.loads(archive.read('default_mod.json'))['Files']
    for combo in product(*choices):
        keys = set(default)
        for idx, option in enumerate(combo):
            mapping = option['Files']
            assert not keys.intersection(mapping)
            if option['Name'] == 'Auto contact':
                assert mapping.keys() > choices[idx][0]['Files'].keys()
            else:
                assert mapping.keys() == choices[idx][0]['Files'].keys()
            assert all(entry in archive.NameToInfo for entry in mapping.values())
            keys.update(mapping)
    assert groups[-1]['Name'] == 'Ring only' and groups[-1]['DefaultSettings'] == 0
    off, on = choices[-1]
    info = json.loads(archive.read('SkylineSource.json'))
    lamps = info.get('fixtureLights', False)
    compact = 'originalTriangles' in info
    assert [off['Name'], on['Name']] == ['Off', 'On']
    assert len(off['Files']) >= (3 if compact else 4)
    if compact:
        assert info['meshes'] <= 9 and info['materials'] <= 6
        assert len(info['ropeSpans']) == 20
        for _, _, tier, ranges in info['ropeSpans']:
            assert ranges and all(i == (0 if tier == 4 else 1) for i, _, _ in ranges)
        for opt in choices[0]:
            raw = archive.read(next(iter(opt['Files'].values())))
            stack, _, count, mats, vo, io = unpack_from('<IIHHI8xI', raw, 4)
            assert count == info['meshes'] and mats == info['materials']
            assert io - vo < 320000 * 40 and len(raw) - io < 2**21
            base = 68 + stack + 8 + unpack_from('<I', raw, 72 + stack)[0] + 236
            # First five draws must include both the rope bodies and the two effects.
            head = [unpack_from('<H2xIH', raw, base + 36 * k) for k in range(5)]
            assert [mid for _, _, mid in head] == [0, 2, 1, 5, 4]
            assert head[3][:2] == (32, 48) and head[4][:2] == ((512, 768) if lamps else (80, 120))
            if info.get('canvasStrokes'):
                n = 4 * info['canvasStrokes']
                block = base + 36 * (count - 1)
                nv, _, mid = unpack_from('<H2xIH', raw, block)
                offset = unpack_from('<I', raw, block + 20)[0]
                assert mid == 0 and nv >= n >= 400
                ink = np.frombuffer(raw, 'u1', nv * 40, vo + offset).reshape(nv, 40)[-n:]
                xyz = ink[:, :12].view('<f4')
                assert np.allclose(xyz[:, 1], .0005, atol=.0001)
                assert max(np.ptp(xyz[:, [0, 2]], axis=0)) > 2
            if lamps:
                offset = unpack_from('<I', raw, base + 36 * 4 + 20)[0]
                rows = np.frombuffer(raw, 'u1', 512 * 40, vo + offset).reshape(512, 40)
                heights = rows[:, 4:8].view('<f4')
                assert heights.min() > 5.5 and heights.max() < 13.2
    checked_ink = False
    for key, path in off['Files'].items():
        a, b = [
            np.frombuffer(archive.read(p), 'u1', offset=80).reshape(-1, 4) for p in (path, on['Files'][key])
        ]
        assert np.array_equal(a[:, 3], b[:, 3]) and np.all(b <= a) and np.any(b < a)
        if compact and len(a) == 4096**2:
            for atlas in (a, b):
                ink = atlas.reshape(4096, 4096, 4)[2064:2192, 8:2056]
                for word in np.split(ink, 2, axis=1):
                    assert (word[:, :, 3] == 255).all()
                    for bgra in ([57, 34, 16, 255], [185, 169, 145, 255]):
                        assert np.all(word == bgra, axis=2).sum() > 10000
            checked_ink = True
    assert not compact or checked_ink
    print('Arena', len(choices[0]) * 40, 'combinations and blackout textures passed')

    masks = list(images('group_002_lighting.json'))
    assert len(masks) == 5
    for pixels, active in zip(masks, [(), (0,), (1,), (0, 1), (0, 1, 2)]):
        if lamps:
            assert (pixels[:, :, 3] == 255).all()
            for i, tile in enumerate(np.split(pixels, 4, axis=1)):
                assert (not np.array_equal(tile, masks[0][:, i * 512:(i + 1) * 512])) == (i in active)
            continue
        for half in np.split(pixels[:, :, 3], 2):
            for i, tile in enumerate(np.split(half, 4, axis=1)):
                assert (tile > 127).any() == (i in active)
    off, side, high, custom = images('group_003_screens.json')
    assert not off[:, :, 3].any() and np.array_equal(side, custom)
    assert not np.array_equal(side, high)
    for still in (side, high):
        assert still.shape == (432, 768, 4) and (still[:, :, 3] == 255).all() and still[:, :, :3].std() > 15
    meta = json.loads(archive.read('SkylineSource.json'))
    assert meta['triangles'] == meta['sourceTriangles'] + 8 * 2 + (4 * 16 * 4 if lamps else 4 * 10)
    print('Arena lighting masks and stills passed')


def check_redirections(archive, title):
    # Follow the split-file import gate in Penumbra 1.7.2.1 ModDeserialization.MigrateGroups.
    meta = json.loads(archive.read('meta.json'))
    assert meta['FileVersion'] == 3, 'Split PMP must declare FileVersion 3'
    groups = [
        json.loads(archive.read(n))
        for n in sorted(archive.namelist())
        if n.startswith('group_') and n.endswith('.json')
    ]
    assert len(groups) == {'Arena': 4, 'Training': 1, 'WeighIn': 0}[title]
    default = json.loads(archive.read('default_mod.json'))['Files']
    used = set(default.values())
    selected = dict(default)
    for group in groups:
        assert group['Type'] == 'Single'
        selected.update(group['Options'][group['DefaultSettings']]['Files'])
        for option in group['Options']:
            used.update(option['Files'].values())
    assets = {n for n in archive.namelist() if n.endswith(('.mdl', '.tex', '.mtrl'))}
    assert used == assets, (used - assets, assets - used)
    info = json.loads(archive.read('SkylineSource.json'))
    slot = {'Arena': '0756', 'Training': '0758', 'WeighIn': '0759'}[title]
    assert info['housingModel'] == f'bgcommon/hou/indoor/general/{slot}/bgparts/fun_b0_m{slot}.mdl'
    assert info['housingModel'] in selected
    prefix = info['housingModel'].split('/bgparts/')[0] + '/'
    assert all(key.startswith(prefix) for key in selected)
    if title == 'Arena':
        assert selected[prefix + 'texture/screens.tex'] == 'screens/1.tex'
    print(title, len(used), 'assets referenced,', len(groups), 'groups')


def check(archive, title):
    if title == 'Arena':
        check_show(archive)
    if title == 'WeighIn':
        files = json.loads(archive.read('default_mod.json'))['Files']
        model(archive.read(next(v for k, v in files.items() if k.endswith('.mdl'))))
        print(title, 'normals passed')
        return
    group = json.loads(archive.read('group_001_rope_pose.json'))
    for i, option in enumerate(group['Options']):
        name = option['Name']
        pos = model(archive.read(next(iter(option['Files'].values()))), arena=title == 'Arena')
        if name == 'Auto contact':
            info = json.loads(archive.read('SkylineSource.json'))
            original = archive.read(next(iter(group['Options'][0]['Files'].values())))
            stack = unpack_from('<I', original, 4)[0]
            at = 68 + stack + 8 + unpack_from('<I', original, 72 + stack)[0] + 236
            lengths = [unpack_from('<H', original, at + 36*j)[0] for j in range(info['meshes'])]
            keep = np.ones(len(base), bool)
            for _, _, _, ranges in info['ropeSpans']:
                for mesh, a, b in ranges:
                    offset = sum(lengths[:mesh])
                    keep[offset+a:offset+b] = False
            assert (~keep).any() and np.array_equal(base[keep], pos)
            assert len(option['Files']) == 17
            for path in option['Files'].values():
                if path.startswith('auto/') and path.endswith('.mdl'):
                    rod = model(archive.read(path))
                    assert len(rod) == 26 and np.isclose(np.ptp(rod[:, 1]), 1)
            print(title, 'contact mesh preserved all non-rope vertices')
            continue
        if not i:
            assert name == 'Straight'
            base = pos
            continue
        delta = pos - base
        changed = np.linalg.norm(delta, axis=1) > 1e-5
        axis = 0 if name.endswith('X') else 2
        sign = 1 if name[-2] == '+' else -1
        centres = [11.3] if 'East' in name else [0, 11.3] if 'Both' in name else [0]
        covered = np.zeros(len(pos), bool)
        for centre in centres:
            local = base - [centre, 0, 0]
            along = abs(local[:, 2 - axis])
            side = abs(local[:, axis] * sign - 3.075) < 0.03
            allowed = side & (along < 2.9399) & (base[:, 1] > 0.37) & (base[:, 1] < 1.33)
            moved = allowed & changed
            assert moved.sum() > 3000
            assert abs(delta[moved, 2 - axis]).max() < 1e-6
            assert (delta[moved, axis] * sign > 0).all()
            assert abs(delta[moved, 1].min() - (-0.24 if 'Press' in name else -0.045)) < 0.002
            for y in (0.4, 0.7, 1.0, 1.3):
                assert (moved & (abs(base[:, 1] - y) < 0.026) & (along < 0.06)).any()
            assert (moved & (abs(along - 1.025) < 0.023) & (abs(base[:, 1] - 0.85) < 0.15)).any()
            covered |= allowed
        assert not changed[~covered].any()
        print(title, name, changed.sum(), 'vertices moved')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    bundle_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / 'SkylineBoxing-FFXIV-Housing-0.3.3.zip'
    with ZipFile(bundle_path) as bundle:
        for title in ('Arena', 'Training', 'WeighIn'):
            with ZipFile(BytesIO(bundle.read(f'SkylineBoxing-FFXIV-Housing-{title}.pmp'))) as archive:
                check_redirections(archive, title)
                check(archive, title)
