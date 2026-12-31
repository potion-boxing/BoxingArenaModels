"""Assemble Standard/Tall install archives for Live Studio only."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

from build import CREDIT, FOCUS, GAME, ROOT, STAGE
from rope_presets import POSES, SIZES

VERSION = '1.2.1'
SOURCES = 'SkylineBoxing-XP5-Sources/'


def assemble(size, maps, poses, addon):
    top = 1.6 if size == 'Tall' else 1.3
    target = GAME / 'Builds' / f'SkylineBoxing-XP5-{size}-Live-Studio-{VERSION}.zip'
    target.parent.mkdir(exist_ok=True, parents=True)
    assert addon.name == 'SkylineContact.addon32' and addon.read_bytes()[:2] == b'MZ'
    files = {
        'SkylineBoxing-XP5-README.md': (GAME / 'Standalone.md').read_text('utf8').replace(
            '(Runtime/Studio.md)', '(Studio.md)'
        ).encode('utf8'),
        'SkylineBoxing-XP5-LICENSE.txt': ROOT / 'LICENSE',
        'Studio.md': GAME / 'Runtime/Studio.md',
        addon.name: addon,
    }
    hashes = {
        k: sha256((ROOT / f'Common/Models/GLB/Skyline_{k}.glb').read_bytes()).hexdigest() for k in FOCUS
    }

    def register(key, filename, scene, raw, tah):
        data = json.loads(raw)
        assert data['source'] == scene and data['project'] == CREDIT and data['sha256'] == hashes[scene]
        assert data['scale'] == 10 and tuple(data['focus']) == FOCUS[scene]
        if scene != 'WeighIn':
            assert data.get('ringTopMetres', 1.3) == top
        assert data.get('lighting') != 'Ring only'
        assert (data.get('runtime') == 'SkylineContact') == (key in FOCUS)
        digest = sha256(tah).hexdigest()
        assert data.get('tahSHA256', digest) == digest
        data['tahSHA256'] = digest
        files[SOURCES + f'Skyline_{key}.json'] = json.dumps(data, ensure_ascii=False, indent=2).encode('utf8')
        files[f'arcs/SkylineBoxing_{filename}.tah'] = tah
        return data

    folder = maps / ('Contact' + size)
    for title in FOCUS:
        raw = (folder / f'Skyline_{title}.json').read_bytes()
        tah = (folder / f'SkylineBoxing_{title}.tah').read_bytes()
        register(title, title, title, raw, tah)
    for n, (title, label, rings, side, pose) in enumerate(POSES, 1):
        ring = 'Both' if len(rings) == 2 else rings[0]
        move = 'Lean' if pose == 'lean' else 'Down'
        direction = ('+X', '-Z', '-X', '+Z')[side]
        key = f'Pose{n:02d}'
        src = poses / ('Presets' + size) / ('Skyline_' + key)
        info = register(
            key,
            f'{key}_{ring}_{move}_{direction}',
            title,
            src.with_suffix('.json').read_bytes(),
            src.with_suffix('.tah').read_bytes(),
        )
        assert info['ropePose'] == label and info['menuSlot'] == f'N{870 + n}SKYR_Z00'
    assert len(files) == 44
    partial = target.with_suffix('.partial')

    def payload(v):
        return v if isinstance(v, bytes) else v.read_bytes()

    with ZipFile(partial, 'w', ZIP_STORED) as z:
        for name, v in files.items():
            z.writestr(name, payload(v))
    with ZipFile(partial) as z:
        assert len(z.namelist()) == len(files) and z.testzip() is None
        assert all(z.read(name) == payload(v) for name, v in files.items())
    partial.replace(target)
    print('Verified', target, sha256(target.read_bytes()).hexdigest(), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('addon', type=Path)
    parser.add_argument('--maps', type=Path, default=STAGE)
    parser.add_argument('--poses', type=Path, default=STAGE)
    args = parser.parse_args()
    for size in SIZES:
        assemble(size, args.maps, args.poses, args.addon)
