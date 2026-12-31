"""Build housing sets separately from the weapon-based GPose bundle."""

import argparse
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import GAME, HOUSING, HOUSING_VERSION, OUT, ROOT, build


def export(probe, boards=False):
    if not __debug__:
        raise RuntimeError('Assertions required')
    OUT.mkdir(parents=True, exist_ok=True)
    reader = runpy.run_path(str(ROOT / 'Common/Tools/Unity/skymap.py'))['pack_map']
    with TemporaryDirectory(dir=OUT) as tmp:
        folder = Path(tmp)
        packages = []
        for title in (['Arena'] if probe else HOUSING):
            info = reader(title, True, split_arena=title == 'Arena', output=folder)
            packages.append(build(title, folder, info, housing=True, probe=probe))
        if not probe:
            bundle = folder / f'SkylineBoxing-FFXIV-Housing-{HOUSING_VERSION}.zip'
            with ZipFile(bundle, 'w') as z:
                for p in packages:
                    z.write(p, p.name)
                z.write(GAME / 'Housing.md', 'README.md')
                z.write(GAME / 'Tools/screen.py', 'screen.py')
                if boards:
                    plugin = GAME / 'Boards/bin/Release/net10.0-windows'
                    for name in ('SkylineBoards.dll', 'SkylineBoards.json'):
                        z.write(plugin / name, 'Boards/' + name)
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
    parser.add_argument('--boards', action='store_true', help='Include the optional prebuilt Dalamud overlay')
    args = parser.parse_args()
    export(args.probe, args.boards)
