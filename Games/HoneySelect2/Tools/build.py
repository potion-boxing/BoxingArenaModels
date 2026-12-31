"""Build with Python 3 + numpy, BepInEx 5 and UnityEngine.Modules 2018.4.11 (net45)."""

import argparse
import sys
from pathlib import Path

game = Path(__file__).resolve().parents[1]
root = game.parents[1]
sys.path.insert(0, str(root / 'Common/Tools'))
from native_maps import native_maps  # noqa: E402 - shared tools path is configured above
from Unity import studio  # noqa: E402 - shared tools path is configured above

stage = root / '.work/hs2/stage'
plugin = 'SkylineBoxingHS2'
filename = 'SkylineBoxing-HS2-Studio-1.5.1.zip'


def modules():
    sources = studio.honey_modules()
    sources['Core'].extend([game / 'Plugins/HoneyStudio.cs', game / 'Plugins/StudioMaps.cs'])
    sources['Ropes'].append(game / 'Plugins/CameraInput.cs')
    return sources


def build(refs, bep, editor, legacy):
    libraries = [
        '',
        'CoreModule',
        'ImageConversionModule',
        'AnimationModule',
        'IMGUIModule',
        'InputModule',
        'JSONSerializeModule',
        'TextRenderingModule',
        'PhysicsModule',
    ]
    libs = [refs / ('UnityEngine' + ('.' + m if m else '') + '.dll') for m in libraries]
    dlls = studio.compile_modules(stage, [f for f in libs if f.is_file()] + [bep], modules(), 'HS2')
    studio.package(
        game, stage, dlls, plugin, filename, bundle_builder=lambda: native_maps(editor, stage, game, legacy)
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('--refs', type=Path, required=True)
    parser.add_argument('--bep', type=Path, required=True)
    parser.add_argument('--unity', type=Path, required=True)
    parser.add_argument(
        '--unity562', action='store_true', help='Build the 1.5.1 scene bundles with Unity 5.6.2f1'
    )
    args = parser.parse_args()
    build(args.refs, args.bep, args.unity, args.unity562)
