"""Build StudioNEO IPA plugin against the Unity 5.3.5 API and .NET 3.5."""

import argparse
import sys
from pathlib import Path

game = Path(__file__).resolve().parents[1]
root = game.parents[1]
sys.path.insert(0, str(root / 'Common/Tools'))
from Unity import studio  # noqa: E402 - shared tools path is configured above

work = root / '.work/hs1'
stage = work / 'stage'
plugin = 'SkylineBoxingHS1'
filename = 'SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip'
counts = {'Arena': (1118, 619598), 'Training': (71, 289723), 'WeighIn': (25, 34616)}


def modules():
    sources = studio.honey_modules()
    sources['Core'] += sorted((game / 'Plugins').glob('*.cs'))
    return sources


def compile_modules(args):
    refs = [args.net / (name + '.dll') for name in ('mscorlib', 'System', 'System.Core', 'System.Xml')]
    refs.extend([args.unity, args.ipa])
    sources = [p for group in modules().values() for p in group]
    return studio.compile_modules(stage, refs, {'BoxingHS1': sources}, 'HS1')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    parser = argparse.ArgumentParser()
    for name in ('unity', 'ipa', 'net'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--source-root', type=Path, default=root)
    args = parser.parse_args()
    studio.package(
        game,
        stage,
        compile_modules(args),
        plugin,
        filename,
        source_root=args.source_root.resolve(),
        counts=counts,
        ipa=True,
    )
