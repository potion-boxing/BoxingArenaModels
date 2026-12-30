"""Assemble a local test ZIP from an explicit list of stage files."""

import json
from hashlib import sha256
from zipfile import ZIP_DEFLATED, ZipFile

import photo
import show
from build import FOCUS, GAME, OUT, stages


def package():
    files = {'README.md': GAME / 'README.md', 'LICENSE': GAME.parents[1] / 'LICENSE'}
    files.update({'Scale.md': GAME / 'Scale.md', 'scale_stage.py': GAME / 'Tools/scale_stage.py'})
    for title in FOCUS:
        name = 'Skyline_' + title
        folder = OUT / name
        meta = json.loads((folder / 'source.json').read_text(encoding='utf8'))
        source, images, _, _, _ = stages(title)
        assert source['sha256'] == meta['sha256']
        assert sha256((folder / (name + '.pmx')).read_bytes()).hexdigest() == meta['pmxSHA256']
        names = {name + '.pmx', 'source.json', *meta['textures']}
        names.update(f"source{i:02d}.png" for i in range(len(images)))
        for filename, data in photo.files(title).items():
            assert (folder / filename).read_bytes() == data
            names.add(filename)
        if title == 'Arena':
            for filename, data in show.files().items():
                assert (folder / filename).read_bytes() == data
                names.add(filename)
        for f in sorted(names):
            assert (folder / f).name == f
            files[name + '/' + f] = folder / f
    target = OUT / 'SkylineBoxing-MMD.zip'
    with ZipFile(target, 'w', ZIP_DEFLATED) as z:
        for name, path in files.items():
            z.write(path, name)
    with ZipFile(target) as z:
        assert len(z.namelist()) == len(files) and z.testzip() is None
        for name, path in files.items():
            assert z.read(name) == path.read_bytes()
    print(target, len(files), sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    package()
