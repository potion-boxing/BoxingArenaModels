"""Assemble Standard/Tall install archives with optional Live contact."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

from build import CREDIT, FOCUS, GAME, ROOT, STAGE
from rope_presets import POSES, SIZES

VERSION = '1.1.0'
SOURCES = 'SkylineBoxing-XP5-Sources/'


def assemble(size, base, poses, addon=None):
    live = addon is not None
    top = 1.6 if size == 'Tall' else 1.3
    stem = f'SkylineBoxing-XP5-{size}'
    shared = base / f'{stem}-{VERSION}.zip'
    if live:
        stem += '-Live-Studio'
    target = GAME / 'Builds' / f'{stem}-{VERSION}.zip'
    target.parent.mkdir(exist_ok=True, parents=True)
    assert target.resolve() != shared.resolve()
    static = {}
    with ZipFile(shared) as original:
        assert original.testzip() is None and len(original.namelist()) == 10
        for title in (*FOCUS, 'ArenaNight'):
            static[title] = (
                original.read(SOURCES + f'Skyline_{title}.json'),
                original.read(f'arcs/SkylineBoxing_{title}.tah'),
            )
    files = {
        'SkylineBoxing-XP5-README.md': GAME / 'Standalone.md',
        'SkylineBoxing-XP5-LICENSE.txt': ROOT / 'LICENSE',
    }
    if live:
        assert addon.name == 'SkylineContact.addon32' and addon.read_bytes()[:2] == b'MZ'
        files[addon.name] = addon
        files['Studio.md'] = GAME / 'Runtime/Studio.md'
        guide = files['SkylineBoxing-XP5-README.md'].read_text('utf8')
        guide = guide.replace('-Live-1.1.0.zip', '-Live-Studio-1.1.0.zip')
        guide = guide.replace('## ZIP contents', '[Live Studio controls](Studio.md)\n\n## ZIP contents')
        guide = guide.replace(
            '├── SkylineBoxing-XP5-README.md', '├── SkylineBoxing-XP5-README.md\n├── Studio.md'
        )
        files['SkylineBoxing-XP5-README.md'] = guide.encode('utf8')
    hashes = {
        k: sha256((ROOT / f'Common/Models/GLB/Skyline_{k}.glb').read_bytes()).hexdigest() for k in FOCUS
    }

    def register(key, filename, scene, raw, tah):
        data = json.loads(raw)
        assert data['source'] == scene and data['project'] == CREDIT and data['sha256'] == hashes[scene]
        assert data['scale'] == 10 and tuple(data['focus']) == FOCUS[scene]
        if scene != 'WeighIn':
            assert data.get('ringTopMetres', 1.3) == top
        assert (data.get('lighting') == 'Ring only') == (key == 'ArenaNight')
        assert (data.get('runtime') == 'SkylineContact') == (
            live and key in ('Arena', 'ArenaNight', 'Training', 'WeighIn')
        )
        digest = sha256(tah).hexdigest()
        assert data.get('tahSHA256', digest) == digest
        data['tahSHA256'] = digest
        files[SOURCES + f'Skyline_{key}.json'] = json.dumps(data, ensure_ascii=False, indent=2).encode('utf8')
        files[f'arcs/SkylineBoxing_{filename}.tah'] = tah
        return data

    for title, (raw, tah) in static.items():
        if live:
            folder = STAGE / ('Contact' + size)
            raw = (folder / f'Skyline_{title}.json').read_bytes()
            tah = (folder / f'SkylineBoxing_{title}.tah').read_bytes()
        register(title, title, 'Arena' if title == 'ArenaNight' else title, raw, tah)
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
    assert len(files) == 44 + 2 * int(live)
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
    parser.add_argument('--base', type=Path, default=STAGE / 'Static')
    parser.add_argument('--poses', type=Path, default=STAGE)
    args = parser.parse_args()
    for size in SIZES:
        for addon in (None, args.addon):
            assemble(size, args.base, args.poses, addon)
