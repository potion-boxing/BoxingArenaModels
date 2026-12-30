"""Produce isolated live-test PMP copies. No edits to the original PMPs."""

import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from native import mdl, mtrl, tex
from studio import POSE, decode


def cylinder():
    # Unit length along local Y, diameter 4 cm. Duplicate the UV seam.
    points, faces = [], []
    for i in range(13):
        a = i * np.pi / 6
        x, z = np.cos(a), np.sin(a)
        for y in (-0.5, 0.5):
            points.append((0.02 * x, y, 0.02 * z, x, 0, z, i / 12, y + 0.5))
        if i:
            j = i * 2 - 2
            faces.extend(((j, j + 1, j + 2), (j + 2, j + 1, j + 3)))
    return mdl_part(points, faces)


def mdl_part(points, faces):
    return (np.array(points, '<f4'), np.array(faces, '<u2'), 0, np.full((len(points), 4), 255, 'u1'))


def remove_ropes(parts, spans, ring):
    result = []
    for i, (v, f, mid, c) in enumerate(parts):
        keep = np.ones(len(v), bool)
        for name, _side, _tier, ranges in spans:
            if name == ring:
                for mesh, a, b in ranges:
                    if mesh == i:
                        keep[a:b] = False
        if not keep.any():
            continue
        mask = keep[f]
        assert np.all(mask.any(axis=1) == mask.all(axis=1))
        indices = np.cumsum(keep) - 1
        result.append((v[keep], indices[f[mask.all(axis=1)]].astype('<u2'), mid, c[keep]))
    return result


def build(src, out, ring):
    with ZipFile(src) as z:
        data = {k: z.read(k) for k in z.namelist() if not k.startswith('poses/')}
        info = json.loads(data['SkylineSource.json'])
        assert 'studio' not in info
        assert (info['body'], ring) in ((269, 'Main'), (268, 'West'), (268, 'East'))
        spans = info.pop('ropeSpans')
        assert sum(s[0] == ring for s in spans) == 20
        pose = json.loads(data.pop(POSE))
        target, rest = next(iter(pose['Options'][0]['Files'].items()))
        parts, mats = decode(z.read(rest))
        result = remove_ropes(parts, spans, ring)
        mod = json.loads(data['default_mod.json'])
        mapping = mod['Files']
        old = next(k for k in mapping if k.endswith('/' + mats[0]))
        mats[0] = mats[0].replace('_sky00.', f'_live_{ring.lower()}.')
        assert '_live_' in mats[0]
        mapping[old.rsplit('/', 1)[0] + '/' + mats[0]] = mapping.pop(old)
        mapping[target] = 'live/stage.mdl'
        data[mapping[target]] = mdl(result, mats)
        info.update(
            ropeOptions=[], liveRing=ring, meshes=len(result), triangles=sum(len(f) for _, f, _, _ in result)
        )
        for body, rgb in [(263, (224, 227, 229)), (264, (25, 58, 158)), (265, (180, 23, 30))]:
            stem = f'w9001b{body:04d}'
            prefix = f'chara/weapon/w9001/obj/body/b{body:04d}/'
            mat = 'mt_' + stem + '_skyrod.mtrl'
            model = prefix + 'model/' + stem + '.mdl'
            material = prefix + 'material/v0001/' + mat
            paths = []
            for suffix, color in [('d', rgb), ('n', (128, 128, 255)), ('s', (42, 42, 42))]:
                key = prefix + 'texture/' + stem + '_skyrod_' + suffix + '.tex'
                paths.append(key)
                mapping[key] = 'live/' + Path(key).name
                data[mapping[key]] = tex(np.full((8, 8, 4), (*color, 255), 'u1'))
            mapping[model] = 'live/' + stem + '.mdl'
            mapping[material] = 'live/' + mat
            data[mapping[material]] = mtrl(paths, False, True)
            data[mapping[model]] = mdl([cylinder()], [mat])
        meta = json.loads(data['meta.json'])
        meta.update(
            Name='Skyline Live - ' + ring,
            Description='Automatic rope contact for GPose. Enable one Live set only. Requires Skyline Live.',
        )
        for key, value in [('default_mod.json', mod), ('SkylineSource.json', info), ('meta.json', meta)]:
            data[key] = json.dumps(value, indent=2).encode()
        for name in sorted(data):
            if name.startswith('group_'):
                assert all(
                    not mapping.keys() & opt['Files'].keys() for opt in json.loads(data[name])['Options']
                )
        assert all(p in data for p in mapping.values())
        with ZipFile(out, 'w', ZIP_DEFLATED, compresslevel=2) as dst:
            for k, v in data.items():
                dst.writestr(k, v)
    with ZipFile(out) as check:
        assert not check.testzip()
        new, names = decode(check.read('live/stage.mdl'))
        assert names == mats and len(new) == len(result)
        for a, b in zip(new, result):
            assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
        z_names = [k for k in check.namelist() if k.endswith('.mdl')]
        assert len(z_names) == 4
        print(ring, info['triangles'], z_names)


if __name__ == '__main__':
    src, dest = map(Path, sys.argv[1:])
    dest.mkdir(parents=True, exist_ok=True)
    for stage, ring in [('Arena', 'Main'), ('Training', 'West'), ('Training', 'East')]:
        build(src / f'SkylineBoxing-FFXIV-{stage}.pmp', dest / f'SkylineLive-{ring}.pmp', ring)
