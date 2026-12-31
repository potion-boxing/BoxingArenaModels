"""Build the original Custom Maid 3D 2 overlay against Unity 5.3.5."""

import argparse
import sys
from pathlib import Path

game = Path(__file__).resolve().parents[1]
root = game.parents[1]
sys.path.insert(0, str(root / 'Common/Tools'))
from Unity import studio  # noqa: E402
from Unity.items import generate  # noqa: E402

stage = root / '.work/cm3d2/stage'
plugin = 'SkylineBoxingCM3D2'
filename = 'SkylineBoxing-CM3D2-1.0.1.zip'


def modules():
    sources = studio.maid_modules()
    # PhotoHooks depends on the sequel's PhotoBGData and BgMgr.
    sources['Core'].remove(studio.maid / 'PhotoHooks.cs')
    sources['Core'].append(root / 'Games/HoneySelect/Plugins/LegacyTangents.cs')
    return sources


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    parser = argparse.ArgumentParser()
    for name in ('unity', 'bep', 'net'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    refs = [args.net / (name + '.dll') for name in ('mscorlib', 'System', 'System.Core')]
    refs.extend([args.unity, args.bep])
    dlls = studio.compile_modules(stage, refs, modules(), 'COM3D2;CM3D2')
    studio.package(game, stage, dlls, plugin, filename, generate(stage / 'Mod'), split_all=True)
