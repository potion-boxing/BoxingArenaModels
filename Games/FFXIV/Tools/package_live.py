"""Ship standard props, the offline editor and the optional GPose plugin in one archive."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

GAME = Path(__file__).resolve().parents[1]
OUT = GAME / 'Builds'
DLL = GAME / 'Live/bin/Release/net10.0-windows'
LICENSE = GAME.parents[1] / 'LICENSE'
VERSION = '0.5.0'


def validate_prop(path, ring=None):
    with ZipFile(path) as pmp:
        assert not pmp.testzip()
        meta = json.loads(pmp.read('meta.json'))
        source = json.loads(pmp.read('SkylineSource.json'))
        assert meta['Version'] == VERSION and meta['FileVersion'] == 3
        assert source['project'] == 'potion-boxing/BoxingArenaModels'
        assert source.get('liveRing') == ring
        assert pmp.read('LICENSE.txt').decode().splitlines() == LICENSE.read_text('utf8').splitlines()


def package():
    items = {
        'README.md': GAME / 'README.md',
        'Studio.md': GAME / 'Studio.md',
        'LICENSE.txt': LICENSE,
        'Live/README.md': GAME / 'Live/README.md',
    }
    for tool in ('studio', 'monitor', 'native', 'preview', 'show', 'screen', 'check_feed'):
        items[tool + '.py'] = GAME / 'Tools' / (tool + '.py')
    manifest = json.loads((DLL / 'SkylineLive.json').read_text('utf8'))
    assert manifest == json.loads((GAME / 'Live/SkylineLive.json').read_text('utf8'))
    assert manifest['DalamudApiLevel'] == 15 and manifest['InternalName'] == 'SkylineLive'
    assert (DLL / 'SkylineLive.dll').read_bytes()[:2] == b'MZ'
    for ext in ('dll', 'json'):
        items['Live/Plugin/SkylineLive.' + ext] = DLL / ('SkylineLive.' + ext)
    for title in ('Arena', 'Training', 'WeighIn'):
        path = OUT / f'SkylineBoxing-FFXIV-{title}.pmp'
        validate_prop(path)
        items[path.name] = path
    for ring in ('Main', 'West', 'East'):
        path = OUT / 'Live' / f'SkylineLive-{ring}.pmp'
        validate_prop(path, ring)
        items['Live/PMP/' + path.name] = path

    target = OUT / f'SkylineBoxing-FFXIV-GPose-{VERSION}.zip'
    with TemporaryDirectory(dir=OUT) as folder:
        temp = Path(folder) / target.name
        with ZipFile(temp, 'w') as archive:
            for name, path in items.items():
                archive.write(path, name, compress_type=ZIP_STORED if name.endswith('.pmp') else ZIP_DEFLATED)
        with ZipFile(temp) as archive:
            assert not archive.testzip() and sorted(archive.namelist()) == sorted(items)
            for name, path in items.items():
                assert archive.read(name) == path.read_bytes()
        temp.replace(target)
    print('PASS', target, len(items), 'files', target.stat().st_size, 'bytes')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions for release packaging')
    package()
