"""Check the installed package against an isolated Unity 2022.3 editor."""

import argparse
import os
import subprocess
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from build import filename, game, plugin, stage, studio

work = stage.parent
project = work / 'PanelQA'
assets = project / 'Assets'


def run(editor):
    with TemporaryDirectory(dir=work, prefix='Extracted-') as folder:
        _verify(editor, Path(folder))


def _verify(editor, unpacked):
    with zipfile.ZipFile(game / 'Builds' / filename) as package:
        assert package.testzip() is None
        for key in package.namelist():
            if key.endswith('.skymap') or key.startswith('Mod/SkylineBoxing/'):
                package.extract(key, unpacked)
        prefix = f'BepInEx/plugins/{plugin}/'
        expected = {prefix + f'Skyline{name}.dll' for name in studio.maid_modules()}
        actual = [k for k in package.namelist() if k.endswith('.dll')]
        assert sorted(actual) == sorted(expected), actual
        assert {prefix + name + '.skymap' for name in ('Arena', 'Training', 'WeighIn')} <= set(
            package.namelist()
        )
        assert len([k for k in package.namelist() if k.startswith('Mod/')]) == 15
    env = dict(
        os.environ, SKYLINE_CAPTURES=str(work), SKYLINE_ROOT=str(unpacked / 'BepInEx/plugins' / plugin)
    )

    def unity(args, name):
        log = work / (name + '.log')
        result = subprocess.run(
            [editor / 'Unity.exe', '-batchmode', '-quit', *args, '-logFile', log],
            check=False,
            timeout=240,
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        lines = log.read_text('utf8', errors='replace')
        print('\n'.join(line for line in lines.splitlines() if 'SKYLINE ' in line or 'error CS' in line))
        if result.returncode or (name == 'check' and 'SKYLINE COM25 PASS' not in lines):
            raise RuntimeError(str(log))

    if not project.exists():
        unity(['-createProject', project], 'create')
    assert '2022.3.' in (project / 'ProjectSettings/ProjectVersion.txt').read_text('utf8')
    assets.mkdir(exist_ok=True)
    for src in studio.test_sources(studio.maid_modules()) + [
        studio.qa / 'VerifyBroadcastMotion.cs',
        studio.qa / 'VerifyContact.cs',
        studio.qa / 'VerifyExtraItems.cs',
        studio.qa / 'VerifyRingOnly.cs',
        studio.maid / 'PhotoHooks.cs',
        game / 'Tools/Check25.cs',
        game / 'Tools/VerifyShadows.cs',
    ]:
        (assets / src.name).write_text(
            '#define COM3D2\n#define COM3D25\n#define SKYLINE_TEST\n' + src.read_text('utf8'), 'utf8'
        )
    unity(['-projectPath', project, '-executeMethod', 'Check25.Run'], 'check')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--editor', type=Path, required=True)
    run(parser.parse_args().editor)
