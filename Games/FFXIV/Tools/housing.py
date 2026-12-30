"""Build one standalone housing test. Never include it in the GPose release ZIP."""

import runpy
from tempfile import TemporaryDirectory
from pathlib import Path

from build import OUT, ROOT, build


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    OUT.mkdir(parents=True, exist_ok=True)
    reader = runpy.run_path(str(ROOT / 'Common/Tools/Unity/skymap.py'))['pack_map']
    with TemporaryDirectory(dir=OUT) as tmp:
        folder = Path(tmp)
        info = reader('Arena', True, split_arena=True, output=folder)
        package = build('Arena', folder, info, housing=True)
        package.replace(OUT / package.name)
