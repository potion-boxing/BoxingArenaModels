"""Build additive Studio scenes and a Sideloader map list. No game assets required."""

import os
import subprocess
import xml.etree.ElementTree as ET
import zipfile

from Unity.studio import runtime

KEYS = ('Arena', 'Training', 'WeighIn')
VERSION = '1.5.0'


def native_maps(editor, stage, game, legacy):
    work = stage.parent
    version = '5.6.2f1' if legacy else '2018.4.11f1'
    project = work / ('Native' + version)

    def run(label, *args):
        log = work / (label + '.log')
        subprocess.run(
            [editor, '-batchmode', '-quit', *args, '-logFile', log],
            env=dict(os.environ, SKYLINE_STAGE=str(stage)),
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=600,
        )
        return log.read_text('utf8', errors='replace')

    if not project.exists():
        run('createNative', '-createProject', project)
    assert version in (project / 'ProjectSettings/ProjectVersion.txt').read_text()
    scripts = project / 'Assets/Editor'
    scripts.mkdir(exist_ok=True)
    for source in (
        runtime / 'SkylineSet.cs',
        runtime / 'RopeRig.cs',
        runtime / 'StudioRopes.cs',
        runtime / 'HoneySelect/StudioSet.cs',
        game / 'Tools/BuildHoneyMaps.cs',
    ):
        text = source.read_text('utf8')
        (scripts / source.name).write_text('#define HS2\n' + text, encoding='utf8')
    log = run('buildNative', '-projectPath', project, '-executeMethod', 'BuildHoneyMaps.Build')
    assert 'SKYLINE NATIVE BUNDLES PASS' in log
    archive = stage / ('SkylineBoxing-HS2-Studio-' + VERSION + '.zipmod')
    manifest = ET.Element('manifest', {'schema-ver': '1'})
    for key, value in [
        ('guid', 'potion.boxing.skyline.hs2.maps'),
        ('name', 'Skyline Boxing'),
        ('version', VERSION),
        ('author', 'potion-boxing'),
        ('game', 'Honey Select 2'),
    ]:
        ET.SubElement(manifest, key).text = value
    rows = ['MAPMOD,,,'] * 2
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_STORED) as z:
        z.writestr('manifest.xml', ET.tostring(manifest, encoding='utf-8'))
        for idx, (key, label) in enumerate(zip(KEYS, ('Arena', 'Training Room', 'Weigh-In')), 851):
            slug = 'skyline_boxing_' + key.lower()
            path = 'map/scene/' + slug + '.unity3d'
            rows.append(f'{idx},Skyline Boxing / {label},{path},{slug},abdata')
            z.write(stage / 'bundles' / path, 'abdata/' + path)
        z.writestr('abdata/studio/info/skyline_boxing/Map_skyline_boxing.csv', '\n'.join(rows) + '\n')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist()) == 5
        for row in rows[2:]:
            with z.open('abdata/' + row.split(',')[2]) as f:
                header = f.read(80)
                assert header.startswith(b'UnityFS') and version.encode() in header
    return archive
