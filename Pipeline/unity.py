"""Delegate Skyline builds to the existing Windows Studio and photo tools."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

GAMES = {
    'kk': 'Koikatsu',
    'kks': 'KoikatsuSunshine',
    'hs1': 'HoneySelect',
    'hs2': 'HoneySelect2',
    'cm3d2': 'CM3D2',
    'com3d2': 'COM3D2',
    'com3d25': 'COM3D25',
}
FLAGS = {
    'hs1': ('unity', 'ipa', 'net'),
    'hs2': ('unity', 'refs', 'bep'),
    'cm3d2': ('unity', 'bep', 'net'),
    'com3d2': ('editor', 'bep'),
    'com3d25': ('editor', 'refs', 'bep'),
}


def build(target: str, root: Path, settings: dict) -> list[Path]:
    """Build the complete install ZIP and optionally run isolated Unity checks."""
    env = os.environ.copy()
    env.pop('PYTHONOPTIMIZE', None)
    root = root.resolve()
    game = root / 'Games' / GAMES[target]
    native = root / 'Games/Koikatsu/Tools/Native'
    verify = settings.get('verify', False)

    def path(key):
        if not settings.get(key):
            raise ValueError(f'{target} requires a path for {key}')
        return (root / settings[key]).resolve(strict=True)

    def run(*args):
        subprocess.run(args, cwd=root, env=env, check=True)

    output = game / 'Builds'

    def packages():
        stamps = {}
        for p in output.glob('SkylineBoxing-*.zip*'):
            if p.suffix in ('.zip', '.zipmod'):
                stat = p.stat()
                stamps[p] = (stat.st_ino, stat.st_mtime_ns, stat.st_size)
        return stamps

    before = packages()
    if target in ('kk', 'kks'):
        extra = ['-SunshineEditor', path('sunshine')] if target == 'kks' else []
        if verify:
            extra.append('-Verify')
        run(
            'pwsh',
            '-NoProfile',
            '-File',
            native / 'build.ps1',
            '-UnityExe',
            path('unity'),
            '-ModdingTools',
            path('tools'),
            '-Python',
            sys.executable,
            '-BepInEx',
            path('bep'),
            *extra,
        )
        if target == 'kks' and verify and settings.get('reference'):
            run(
                'pwsh',
                '-NoProfile',
                '-File',
                game / 'Tools/verify_reference.ps1',
                '-Reference',
                path('reference'),
                '-BepInEx',
                path('bep'),
            )
    else:
        if target == 'com3d2':
            # The existing builder reads the game reference from this fixed local path.
            ref = root / '.work/com3d2/refs/lib/net35/Assembly-CSharp.dll'
            src = path('assembly')
            if src != ref.resolve():
                ref.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, ref)
        args = [arg for key in FLAGS[target] for arg in ('--' + key, path(key))]
        if target == 'hs2':
            args.append('--unity562')
        run(sys.executable, game / 'Tools/build.py', *args)
        if verify:
            if target in ('com3d2', 'hs2'):
                run(
                    'pwsh',
                    '-NoProfile',
                    '-File',
                    native / 'verify_modules.ps1',
                    '-BepInEx',
                    path('bep'),
                    '-Game',
                    target,
                )
            checks = {
                'hs1': lambda: [path('player'), path('ipa').parent],
                'hs2': lambda: [path('unity')],
                'cm3d2': lambda: [path('player')],
                'com3d2': lambda: [path('editor') / 'Unity.exe'],
                'com3d25': lambda: ['--editor', path('editor')],
            }
            run(sys.executable, game / 'Tools/verify.py', *checks[target]())
    fresh = sorted(p for p, stamp in packages().items() if before.get(p) != stamp)
    expected = ['.zip', '.zipmod'] if target in ('kk', 'kks') else ['.zip']
    if sorted(p.suffix for p in fresh) != expected:
        raise RuntimeError(f'{target} produced unexpected archives: {fresh}')
    return [p for p in fresh if p.suffix == '.zip']
