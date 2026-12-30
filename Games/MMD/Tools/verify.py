"""Independent PMX readback against the source before packing."""

import json
from hashlib import sha256

import numpy as np
from build import FOCUS, OUT, place, stages
from PIL import Image
from pymeshio.pmx import reader


def check(title):
    name = 'Skyline_' + title
    folder = OUT / name
    filename = folder / (name + '.pmx')
    m = reader.read_from_file(str(filename))
    meta, images, normal, batches, triangles = stages(title)
    record = json.loads((folder / 'source.json').read_text(encoding='utf8'))
    assert record['pmxSHA256'] == sha256(filename.read_bytes()).hexdigest()
    assert m.comment == meta['project'] + ' ' + meta['sha256']
    assert record['sha256'] == meta['sha256']
    for i, data in enumerate(images):
        assert (folder / (f"source{i:02d}.png")).read_bytes() == data
    assert m.textures == record['textures']
    assert all((folder / t).is_file() for t in m.textures)
    assert len(m.materials) == len(batches)
    ncontrols = {'Arena': 80, 'Training': 160, 'WeighIn': 0}[title]
    assert (
        len(m.bones) == 1 + ncontrols + (6 if title == "Arena" else 0) and record['ropeControls'] == ncontrols
    )
    assert len({b.name for b in m.bones}) == len(m.bones)
    assert [ref for slot in m.display_slots for ref in slot.references if ref[0] == 0] == [
        (0, i) for i in range(len(m.bones))
    ]
    if title == 'Arena':
        from verify_show import check_show

        check_show(m, folder)
    else:
        assert len(m.morphs) == 0
    for bone in m.bones[1:]:
        assert bone.parent_index == 0 and bone.flag == 28
        assert len(bone.name.encode('cp932')) <= 15
    assert len(m.indices) == 3 * triangles
    vertices = np.array([(v.position.x, v.position.y, v.position.z) for v in m.vertices])
    indices = np.array(m.indices)
    nv = ni = 0
    seen = set()
    for mat, (key, chunks) in zip(m.materials, batches.items()):
        group, image, _, masked = key[:4]
        if image >= 0 and image not in normal:
            path = folder / m.textures[mat.texture_index]
            if masked:
                assert path.name == f"source{image:02d}.png"
            else:
                with Image.open(path) as used, Image.open(folder / (f"source{image:02d}.png")) as src:
                    assert used.convert('RGBA').getchannel('A').getextrema() == (255, 255)
                    assert used.convert('RGB').tobytes() == src.convert('RGB').tobytes()
        start = nv
        for xyz, _, _, faces in chunks:
            assert np.allclose(vertices[nv : nv + len(xyz)], place(title, xyz) * 10, atol=1e-5)
            assert np.array_equal(indices[ni : ni + faces.size] - nv, faces.ravel())
            nv += len(xyz)
            ni += faces.size
        subset = m.vertices[start:nv]
        if not group.startswith('Rope_'):
            assert all(v.deform.index0 == 0 and not hasattr(v.deform, 'index1') for v in subset)
            continue
        _, ring, side, tier = group.split('_')
        axis = ('+X', '+Z', '-X', '-Z')[int(side)]
        x, y, z = vertices[start:nv].T / 10
        along = z if axis[1] == 'X' else x - (11.3 if ring == 'East' else 0.0)
        ids = np.array([(v.deform.index0, v.deform.index1) for v in subset])
        a = np.array([v.deform.weight0 for v in subset])
        assert (a >= 0).all() and (a <= 1).all()
        weights = np.column_stack((a, 1 - a))
        names = {m.bones[i].name for i in np.unique(ids[weights > 0]) if i}
        if tier == '4':
            assert names == {f'{ring}{axis}_{k}_{j}' for k in range(1, 5) for j in (2, 4)}
            for j in (2, 4):
                for k in range(1, 5):
                    mask = (abs(y - (0.4 + 0.3 * (k - 1))) < 0.03) & ((along < 0) == (j == 2))
                    assert mask.any()
                    assert {m.bones[i].name for i in ids[mask][weights[mask] > 0]} == {
                        f'{ring}{axis}_{k}_{j}'
                    }
        else:
            assert names == {f'{ring}{axis}_{int(tier) + 1}_{j}' for j in range(1, 6)}
            seen.update(names)
            post = abs(along) > 2.9399
            assert post.any() and not np.any(ids[post][weights[post] > 0])
            for name in names:
                index = next(i for i, b in enumerate(m.bones) if b.name == name)
                pull = (weights * (ids == index)).sum(axis=1)
                assert pull.max() > 0.97 and np.any((pull > 0.1) & (pull < 0.9))
    assert len(seen) == ncontrols
    assert nv == len(vertices) and ni == len(indices)
    print('Verified', title, nv, ni // 3, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    for title in FOCUS:
        check(title)
