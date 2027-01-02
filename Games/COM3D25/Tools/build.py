"""Build the COM3D2.5 3.x package using Unity 2022.3 and the modular game references."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

game = Path(__file__).resolve().parents[1]
root = game.parents[1]
sys.path.insert(0, str(root / 'Common/Tools'))
from photo_placement import reduce_print  # noqa: E402 - shared tools path is configured above
from Unity import studio  # noqa: E402 - shared tools path is configured above
from Unity.items import generate  # noqa: E402 - shared tools path is configured above

stage = root / '.work/com25/stage'
plugin = 'SkylineBoxingCOM3D25'
filename = 'SkylineBoxing-COM3D25-1.3.3.zip'


def build(editor, bep, refs, model_root):
    version = subprocess.check_output(
        [
            'powershell.exe',
            '-NoProfile',
            '-Command',
            '(Get-Item -LiteralPath $env:SKYLINE_UNITY).VersionInfo.ProductVersion',
        ],
        env=dict(os.environ, SKYLINE_UNITY=str(editor / 'Unity.exe')),
        text=True,
    )
    if not version.startswith('2022.3.'):
        raise RuntimeError('Expected Unity 2022.3')
    mono = editor / 'Data/MonoBleedingEdge/lib/mono/unityjit-win32'
    unity = editor / 'Data/Managed/UnityEngine'
    assembly = refs / 'Assembly-CSharp.dll'
    if b'UnityEngine.CoreModule' not in assembly.read_bytes():
        raise ValueError('Use COM3D2.GameLibs 3.x for COM3D2.5')
    libraries = [
        mono / (name + '.dll') for name in ['mscorlib', 'System', 'System.Core', 'Facades/netstandard']
    ]
    libraries += [
        unity / ('UnityEngine.' + name + '.dll')
        for name in (
            'CoreModule',
            'ImageConversionModule',
            'AnimationModule',
            'IMGUIModule',
            'InputLegacyModule',
            'JSONSerializeModule',
            'TextRenderingModule',
            'PhysicsModule',
        )
    ]
    libraries += [unity / 'UnityEngine.dll', bep, bep.parent / '0Harmony.dll', assembly]
    dlls = studio.compile_modules(stage, libraries, studio.maid_modules(), 'COM3D2,COM3D25')
    items = generate(stage / 'Mod')
    # Reject older maps with lobby signs even when built from a separate worktree.
    expected = {'Arena': (1118, 619598), 'Training': (71, 289723), 'WeighIn': (25, 34616)}
    studio.package(
        game,
        stage,
        dlls,
        plugin,
        filename,
        items,
        model_root,
        expected,
        adjust_print=reduce_print,
        split_all=True,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('--editor', type=Path, required=True)
    parser.add_argument('--bep', type=Path, required=True)
    parser.add_argument('--refs', type=Path, required=True)
    parser.add_argument('--model-root', type=Path, default=root)
    args = parser.parse_args()
    build(args.editor, args.bep, args.refs, args.model_root)
