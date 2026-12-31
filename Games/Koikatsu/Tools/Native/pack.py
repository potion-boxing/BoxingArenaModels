"""Package native KK Studio scenes without editor manifests or plugin binaries."""

import csv
import hashlib
import io
import json
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

GAME = Path(__file__).resolve().parents[2]
ROOT = GAME.parents[1]
SUNSHINE = '--sunshine' in sys.argv
if SUNSHINE:
    GAME = ROOT / 'Games/KoikatsuSunshine'
PLATFORM = 'Koikatsu Sunshine' if SUNSHINE else 'Koikatsu'
WORK = ROOT / ('.work/kks' if SUNSHINE else '.work/kk')
BUNDLES = WORK / ('Bundles2019' if '--unity2019' in sys.argv else 'Bundles562')
PREFIX = 'KKS' if SUNSHINE else 'KK'
OUTPUT = GAME / f'Builds/SkylineBoxing-{PREFIX}-Studio-1.6.2.zipmod'
STAGE = WORK / 'RigStage'
LIST = 'abdata/studio/info/potion_boxing_skyline/Skyline/Map_Skyline.csv'
MANIFEST = f"""<?xml version="1.0" encoding="utf-8"?>
<manifest schema-ver="1">
  <guid>potion.boxing.skyline</guid>
  <name>Skyline Boxing Studio Maps</name>
  <version>1.6.2</version>
  <author>potion-boxing</author>
  <description>Arena, training room and weigh-in stage for Studio.</description>
  <website>https://github.com/potion-boxing/BoxingArenaModels</website>
  <game>{PLATFORM}</game>
</manifest>
"""


def pack():
    if not __debug__:
        raise RuntimeError('Run without Python optimization')
    names = {'Arena': 'Arena', 'Training': 'Training Room', 'WeighIn': 'Weigh-In'}
    listing = io.StringIO(newline='')
    listing.write('Map\t\t\t\t\t\t  Colliders\r\n')
    rows = csv.writer(listing)
    rows.writerow(['ID', 'Name', 'Bundle Path', 'File Path', 'Manifest', 'Bundle Path', 'File Path'])
    files = {
        'LICENSE.txt': ROOT / 'LICENSE',
        'h/list/potion_skyline.unity3d': BUNDLES / 'h/list/potion_skyline.unity3d',
    }
    for key, (name, label) in enumerate(names.items(), 58210):
        ab = 'map/scene/potion_skyline_' + name.lower() + '.unity3d'
        rows.writerow(
            [key, 'Skyline Boxing - ' + label, ab, 'Skyline' + name, '', 'h/list/', 'map_col_' + str(key)]
        )
        files[ab] = BUNDLES / ab
        credits = BUNDLES / (name + '.json')
        data = json.loads(credits.read_text('utf-8-sig'))
        glb = (ROOT / 'Common/Models/GLB' / ('Skyline_' + name + '.glb')).read_bytes()
        assert data['sha256'] == hashlib.sha256(glb).hexdigest()
        with (STAGE / (name + '.skymap')).open('rb') as stream:
            assert stream.read(8) == b'SKYKK002'
            (length,) = struct.unpack('<I', stream.read(4))
            assert json.loads(stream.read(length)) == data
        files['Credits/' + name + '.json'] = credits
    temp = OUTPUT.with_suffix('.partial')
    with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_STORED) as z:
        z.writestr('manifest.xml', MANIFEST)
        z.writestr(LIST, listing.getvalue())
        for key, path in files.items():
            if key.endswith('.unity3d'):
                with path.open('rb') as f:
                    assert f.read(8) == b'UnityFS\0', path
                key = 'abdata/' + key
            z.write(path, key)
    with zipfile.ZipFile(temp) as z:
        assert z.testzip() is None and len(z.namelist()) == 10
        assert ET.fromstring(z.read('manifest.xml')).findtext('game') == PLATFORM
        entries = list(csv.reader(z.read(LIST).decode().splitlines()[2:]))
        assert len(entries) == len({e[0] for e in entries}) == 3
        for row in entries:
            assert 'abdata/' + row[2] in z.namelist() and row[6].endswith(row[0])
        for key in z.namelist():
            if key.endswith('.unity3d'):
                assert z.read(key) == (BUNDLES / key[len('abdata/') :]).read_bytes()
    temp.replace(OUTPUT)
    print('SKYLINE ZIP PASS', OUTPUT, OUTPUT.stat().st_size, hashlib.sha256(OUTPUT.read_bytes()).hexdigest())


def controls():
    target = OUTPUT.with_suffix('.zip')
    temp = target.with_suffix('.zip.partial')
    files = {
        'mods/' + OUTPUT.name: OUTPUT,
        **{
            f'BepInEx/plugins/SkylineBoxing/Skyline{name}.dll': BUNDLES.parent / f'Skyline{name}.dll'
            for name in ('Core', 'Ropes', 'Lighting', 'Broadcast')
        },
        'SkylineRopes-LICENSE.txt': ROOT / 'LICENSE',
    }
    # Replace repository-only links with the license bundled beside the guide.
    guide = (ROOT / 'Games/Koikatsu/README.md').read_text('utf-8').partition('<!-- repository links -->')[0]
    if SUNSHINE:
        guide = guide.replace('Koikatsu Studio', 'Koikatsu Sunshine Studio').replace('Koikatsu/', 'Koikatsu Sunshine/')
        guide = guide.replace('KK', 'KKS')
        guide = '\n'.join('1. `' + target.name + '`' if '/releases/tag/koikatsu-v' in line else line
                          for line in guide.splitlines()) + '\n'
        if '--unity2019' not in sys.argv:
            notes = (GAME / 'README.md').read_text('utf-8').split('<!-- package notes -->')[1]
            guide = notes + '\n' + guide
        assert 'SkylineBoxing-KK-' not in guide and OUTPUT.name in guide and 'KKS Sideloader' in guide
    guide = (guide + '[License · 이용 조건](SkylineRopes-LICENSE.txt)\n').encode('utf-8')
    readme = 'SkylineRopes-README.md'
    with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_STORED) as z:
        z.writestr(readme, guide)
        for key, path in files.items():
            z.write(path, key)
    with zipfile.ZipFile(temp) as z:
        assert z.testzip() is None and set(z.namelist()) == (set(files) | {readme})
        assert z.read(readme) == guide
        for key, path in files.items():
            assert z.read(key) == path.read_bytes()
    temp.replace(target)
    print('SKYLINE CONTROLS ZIP PASS', target, target.stat().st_size)


if __name__ == '__main__':
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pack()
    if '--controls' in sys.argv:
        controls()
