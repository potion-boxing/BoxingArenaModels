"""Independent PMX and accessory readback for an extracted original and resized copy."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from pymeshio.pmx import reader


def points(items):
    return np.array([(p.x, p.y, p.z) for p in items])


def model(folder):
    m = reader.read_from_file(str(folder / (folder.name + '.pmx')))
    return (
        m.comment,
        [b.name for b in m.bones],
        points(b.position for b in m.bones),
        points(b.tail_position for b in m.bones),
        points(v.position for v in m.vertices),
        np.array(m.indices),
    )


def screens(path):
    lines = path.read_text('ascii').split('Mesh SkylineScreens {')[1].strip().splitlines()
    assert lines[0] == '32;'
    return np.array([line.split(';')[:3] for line in lines[1:33]], dtype=float)


def check(source, output, factor):
    for name in ('Skyline_Arena', 'Skyline_Training', 'Skyline_WeighIn'):
        src, dst = source / name, output / name
        a, b = model(src), model(dst)
        assert a[:2] == b[:2] and np.array_equal(a[5], b[5])
        for before, after in zip(a[2:5], b[2:5]):
            np.testing.assert_allclose(after, before * factor, rtol=1e-6, atol=1e-6)
        if name == 'Skyline_Arena':
            assert {'FeedCamera', 'FeedAim', 'BlueLamp', 'RedLamp'} <= set(b[1])
            for accessory in ('SkylineBroadcast.x', 'SkylineScreens.x'):
                np.testing.assert_allclose(
                    screens(dst / accessory), screens(src / accessory) * factor, atol=1e-6
                )
        meta = json.loads((dst / 'source.json').read_text('utf8'))
        assert meta['stageScale'] == factor and meta['sha256'] in b[0]
        assert meta['pmxSHA256'] == sha256((dst / (name + '.pmx')).read_bytes()).hexdigest()
        count = 0
        for file in src.glob('*.fx'):
            initial, scaled = file.read_bytes(), (dst / file.name).read_bytes()
            marker = b'#define SKYLINE_STAGE_SCALE 1.0'
            replacement = f'#define SKYLINE_STAGE_SCALE {factor:.9f}'.encode('ascii')
            assert scaled == initial.replace(marker, replacement)
            count += initial.count(marker)
        print(name, len(b[1]), 'bones,', len(b[4]), 'vertices,', count, 'scaled effects PASS', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check(Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]))
