"""Prepare offline build inputs only. No installed game or TBN required."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from backgrounds import icon
from build import CREDIT, FOCUS, GAME, OUT, ROOT, STAGE
from gate import check, digest


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    folder = STAGE / 'preview'
    kit = OUT.parent / 'SkylineBoxing-XP5-Standalone-BuildKit.zip'
    sources = [
        GAME / 'Tools/BuildKit.md',
        GAME / 'Standalone.md',
        ROOT / 'LICENSE',
        GAME / 'Tools/Build.ps1',
        GAME / 'Tools/PackBackground.cs',
    ]
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        scales = set()
        for name in FOCUS:
            model = OUT / ('Skyline_' + name + '.tso')
            meta = check(name, model, folder)
            assert meta['project'] == CREDIT and meta['sha256'] == digest(
                ROOT / 'Common/Models/GLB' / model.with_suffix('.glb').name
            )
            scales.add(meta['scale'])
            psd = Path(tmp) / model.with_suffix('.psd').name
            psd.write_bytes(icon(folder / (name + '.png')))
            sources.extend([model, model.with_suffix('.json'), psd])
        assert len(scales) == 1
        temp = Path(tmp) / kit.name
        with ZipFile(temp, 'w', compression=ZIP_DEFLATED, compresslevel=5) as z:
            for path in sources:
                z.write(path, path.name)
        with ZipFile(temp) as z:
            assert len(z.namelist()) == 14 and all(z.read(path.name) == path.read_bytes() for path in sources)
        temp.replace(kit)
        print('Verified independent build inputs', kit)


if __name__ == '__main__':
    main()
