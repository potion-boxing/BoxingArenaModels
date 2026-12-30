"""Package only owned assets and the development plugin. Never include the SDK."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

game = Path(__file__).resolve().parents[1]
out = game / 'Builds'
dll = game / 'Live/bin/Release/net10.0-windows'
items = {'README.md': game / 'Live/README.md', 'LICENSE.txt': game.parents[1] / 'LICENSE'}
for ext in ('dll', 'json'):
    items['Plugin/SkylineLive.' + ext] = dll / ('SkylineLive.' + ext)
for ring in ('Main', 'West', 'East'):
    name = f'SkylineLive-{ring}.pmp'
    items['PMP/' + name] = out / 'Live' / name
    with ZipFile(items['PMP/' + name]) as z:
        assert not z.testzip()
        meta = json.loads(z.read('SkylineSource.json'))
        assert meta['liveRing'] == ring and meta['project'] == 'potion-boxing/BoxingArenaModels'
        assert z.read('LICENSE.txt').replace(b'\r', b'') == items['LICENSE.txt'].read_bytes().replace(
            b'\r', b''
        )
bundle = out / 'SkylineLive-FFXIV-GPose-PoC.zip'
with ZipFile(bundle, 'w') as z:
    for name, p in items.items():
        z.write(p, name, compress_type=ZIP_STORED if name.endswith('.pmp') else ZIP_DEFLATED)
with ZipFile(bundle) as z:
    assert not z.testzip() and set(z.namelist()) == set(items)
    for name, p in items.items():
        assert z.read(name) == p.read_bytes()
print('PASS', bundle, bundle.stat().st_size)
