"""Build the unified Housing package."""

import argparse
import json
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import GAME, HOUSING, HOUSING_VERSION, OUT, ROOT, build


def required_boards(plugin):
    files = [plugin / name for name in ('SkylineBoards.dll', 'SkylineBoards.json')]
    for path in files:
        if not path.is_file() or not path.stat().st_size:
            raise FileNotFoundError(f'Build SkylineBoards in Release mode before packaging. Missing {path}')
    manifest = json.loads(files[1].read_text('utf-8'))
    if manifest.get('AssemblyVersion') != '1.2.1.0' or manifest.get('InternalName') != 'SkylineBoards':
        raise ValueError('Housing 0.3.1 requires Skyline Boards 1.2.1')
    return files


def export(probe):
    if not __debug__:
        raise RuntimeError('Assertions required')
    boards = [] if probe else required_boards(GAME / 'Boards/bin/Release/net10.0-windows')
    OUT.mkdir(parents=True, exist_ok=True)
    reader = runpy.run_path(str(ROOT / 'Common/Tools/Unity/skymap.py'))['pack_map']
    with TemporaryDirectory(dir=OUT) as tmp:
        folder = Path(tmp)
        packages = []
        for title in (['Arena'] if probe else HOUSING):
            info = reader(title, True, split_arena=title == 'Arena', output=folder)
            packages.append(build(title, folder, info, probe=probe))
        if not probe:
            bundle = folder / f'SkylineBoxing-FFXIV-Housing-{HOUSING_VERSION}.zip'
            with ZipFile(bundle, 'w') as z:
                for p in packages:
                    z.write(p, p.name)
                z.write(GAME / 'Housing.md', 'README.md')
                z.write(GAME / 'Tools/screen.py', 'screen.py')
                for path in boards:
                    z.write(path, 'Boards/' + path.name)
                z.write(GAME / 'Boards/README.md', 'Boards/README.md')
                z.write(ROOT / 'LICENSE', 'LICENSE.txt')
            with ZipFile(bundle) as z:
                assert z.testzip() is None
            packages.append(bundle)
        for p in packages:
            p.replace(OUT / p.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true', help='Build the original static 0756 test only')
    export(parser.parse_args().probe)
