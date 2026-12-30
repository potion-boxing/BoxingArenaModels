"""Build and run the isolated Unity 5.6 Studio player from test sources."""

import os
import subprocess
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from . import studio


def run(unity, game, stage, plugin, filename, modules, symbol, checks):
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    with TemporaryDirectory(dir=stage.parent, prefix='Extracted-') as folder:
        _verify(unity, game, stage, plugin, filename, modules, symbol, checks, Path(folder))


def _verify(unity, game, stage, plugin, filename, modules, symbol, checks, unpacked):
    work = stage.parent
    project = work / ('QA564' if symbol == 'COM3D2' else 'QA')
    assets = project / 'Assets'
    player = work / 'Player'
    shots = work / 'Captures'
    env = dict(
        os.environ,
        SKYLINE_PLAYER=str(player),
        SKYLINE_TEST_ROOT=str(unpacked / 'BepInEx/plugins' / plugin),
        SKYLINE_CAPTURES=str(shots),
        SKYLINE_EMPTY_CHECK='0',
        SKYLINE_TEST_PROJECT=str(project),
        SKYLINE_TEST_PRODUCT='Skyline' + plugin + 'Test',
    )

    def launch(exe, args, title, marker=''):
        log = work / (title + '.log')
        result = subprocess.run(
            [exe, *args, '-logFile', log],
            check=False,
            env=env,
            timeout=180,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        lines = log.read_text('utf8', errors='replace')
        print('\n'.join(row for row in lines.splitlines() if 'SKYLINE ' in row or 'error CS' in row))
        if result.returncode or marker not in lines:
            raise RuntimeError(f'{title} exit {result.returncode:X}, see {log}')

    if not project.exists():
        launch(unity, ['-batchmode', '-quit', '-createProject', project], 'create')
    version = '5.6.4f1' if symbol == 'COM3D2' else '5.6.2f1'
    assert version in (project / 'ProjectSettings/ProjectVersion.txt').read_text(encoding='utf8')
    shots.mkdir(exist_ok=True)
    with zipfile.ZipFile(game / 'Builds' / filename) as z:
        if symbol == 'HS1':
            for key in z.namelist():
                if key.startswith('Plugins/'):
                    z.extract(key, unpacked)
            env['SKYLINE_TEST_ROOT'] = str(unpacked / 'Plugins' / plugin)
        elif symbol == 'HS2':
            mod = next(key for key in z.namelist() if key.endswith('.zipmod'))
            assert not any(key.endswith('.skymap') for key in z.namelist())
            with zipfile.ZipFile(z.extract(mod, unpacked)) as maps:
                rows = (
                    maps.read('abdata/studio/info/skyline_boxing/Map_skyline_boxing.csv')
                    .decode()
                    .splitlines()[2:]
                )
                assert len(rows) == 3
                for row in rows:
                    maps.extract('abdata/' + row.split(',')[2], unpacked)
            env['SKYLINE_TEST_ROOT'] = str(unpacked / 'abdata/map/scene')
        else:
            for name in ('Arena', 'Training', 'WeighIn'):
                z.extract('BepInEx/plugins/' + plugin + '/' + name + '.skymap', unpacked)
            for key in z.namelist():
                if key.startswith('Mod/SkylineBoxing/'):
                    z.extract(key, unpacked)
    (assets / 'Editor').mkdir(exist_ok=True)

    def install(source, folder=assets):
        defines = '#define ' + symbol + '\n'
        if game.name == 'CM3D2':
            defines += '#define CM3D2\n'
        if source.name == 'PhotoHooks.cs':
            defines += '#define SKYLINE_TEST\n'
        (folder / source.name).write_text(defines + source.read_text('utf8'), encoding='utf8')

    install(studio.qa / 'BuildStudioTest.cs', assets / 'Editor')
    for source in (
        studio.test_sources(modules)
        + checks
        + [
            studio.qa / 'VerifyContact.cs',
            studio.qa / 'VerifyRingOnly.cs',
            studio.qa / 'VerifyStudioMaps.cs',
            (game.parent / 'COM3D2' if game.name == 'CM3D2' else game) / 'Tools/VerifyMaps.cs',
        ]
    ):
        install(source)
    launch(
        unity,
        ['-batchmode', '-quit', '-projectPath', project, '-executeMethod', 'BuildStudioTest.Run'],
        'build',
        'SKYLINE PLAYER PASS',
    )
    launch(
        player / 'SkylineCheck.exe',
        [
            '-screen-width',
            '1280',
            '-screen-height',
            '720',
            '-screen-fullscreen',
            '0',
            # HS1 uses the player's default graphics backend. Forcing D3D11
            # crashes both the old and new 5.6.2 test players on shutdown.
            *([] if symbol == 'HS1' else ['-force-d3d11', '-force-d3d11-singlethreaded']),
        ],
        'check',
        'SKYLINE QA COMPLETE',
    )
