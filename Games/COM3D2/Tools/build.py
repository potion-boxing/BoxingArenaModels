"""Build a standalone COM3D2 photo plug-in with the shared Studio map packer."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

game = Path(__file__).resolve().parents[1]
root = game.parents[1]
sys.path.insert(0, str(root / 'Common/Tools'))
from Unity import studio  # noqa: E402 - shared tools path is configured above
from Unity.items import generate  # noqa: E402 - shared tools path is configured above

stage = root / '.work/com3d2/stage'
plugin = 'SkylineBoxingCOM3D2'
filename = 'SkylineBoxing-COM3D2-1.3.3.zip'

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('--editor', type=Path, required=True)
    parser.add_argument('--bep', type=Path, required=True)
    args = parser.parse_args()
    version = subprocess.check_output(
        [
            'powershell.exe',
            '-NoProfile',
            '-Command',
            '(Get-Item -LiteralPath $env:SKYLINE_UNITY).VersionInfo.ProductVersion',
        ],
        env=dict(os.environ, SKYLINE_UNITY=str(args.editor / 'Unity.exe')),
        text=True,
    )
    if not version.startswith('5.6.4.'):
        raise RuntimeError('Use Unity 5.6.4 for COM3D2')
    stage.mkdir(parents=True, exist_ok=True)
    net = args.editor / 'Data/Mono/lib/mono/2.0'
    refs = [net / (name + '.dll') for name in ['mscorlib', 'System', 'System.Core']]
    refs.extend([args.editor / 'Data/Managed/UnityEngine.dll', args.bep])
    refs.extend([args.bep.parent / '0Harmony.dll', stage.parent / 'refs/lib/net35/Assembly-CSharp.dll'])
    extras = generate(stage / 'Mod')
    dlls = studio.compile_modules(stage, refs, studio.maid_modules(), 'COM3D2')
    studio.package(game, stage, dlls, plugin, filename, extras, split_all=True)
