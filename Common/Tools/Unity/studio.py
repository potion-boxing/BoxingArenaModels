"""Shared module manifests, compiler and validated Studio package writer."""

import hashlib
import json
import os
import struct
import subprocess
import zipfile
from pathlib import Path

from .skymap import SETS, pack_map

root = Path(__file__).resolve().parents[3]
runtime = root / 'Common/Runtime/Unity'
qa = Path(__file__).resolve().parent
maid = runtime / 'COM3D2'


def honey_modules():
    shared = runtime
    local = runtime / 'HoneySelect'
    core = [
        shared / 'SkylineSet.cs',
        shared / 'Core/StudioCore.cs',
        shared / 'Core/StudioWindow.cs',
        local / 'StudioSet.cs',
    ]
    ropes = [
        shared / name
        for name in (
            'RopePlugin.cs',
            'RopeRig.cs',
            'RopePanel.cs',
            'RopeDrag.cs',
            'RopePhysics/RopeContact.cs',
            'RopePhysics/StudioBodies.cs',
        )
    ]
    ropes.extend([shared / 'StudioRopes.cs', local / 'RoomRopes.cs'])
    return {
        'Core': core,
        'Ropes': ropes,
        'Lighting': [
            shared / 'Lighting/EntranceLights.cs',
            shared / 'Lighting/LightingPlugin.cs',
            shared / 'Lighting/PhotoLights.cs',
            shared / 'Lighting/RingOnly.cs',
        ],
        'Broadcast': sorted((shared / 'Broadcast').glob('*.cs')),
    }


def maid_modules():
    shared = runtime
    local = maid
    return {
        'Core': [shared / 'SkylineSet.cs', shared / 'Core/StudioWindow.cs']
        + [
            local / name
            for name in (
                'StudioCore.cs',
                'StudioSet.cs',
                'PhotoStudio.cs',
                'PhotoHooks.cs',
                'PhotoRig.cs',
                'PhotoSets.cs',
            )
        ],
        'Ropes': [
            shared / name
            for name in (
                'RopeRig.cs',
                'RopePanel.cs',
                'RopeDrag.cs',
                'RopePhysics/RopeContact.cs',
                'RopePhysics/StudioBodies.cs',
            )
        ]
        + [local / 'RoomRopes.cs', local / 'RopePlugin.cs', shared / 'StudioRopes.cs'],
        'Lighting': [
            shared / 'Lighting/EntranceLights.cs',
            shared / 'Lighting/LightingPlugin.cs',
            shared / 'Lighting/PhotoLights.cs',
            shared / 'Lighting/RingOnly.cs',
        ],
        'Broadcast': [
            shared / 'Broadcast/ArenaFeed.cs',
            shared / 'Broadcast/ShotDirector.cs',
            local / 'BroadcastPlugin.cs',
        ],
    }


def test_sources(modules):
    return [
        p
        for group in modules.values()
        for p in group
        if p.name not in ('HoneyStudio.cs', 'NeoStudio.cs', 'PhotoStudio.cs', 'PhotoHooks.cs')
        and not p.name.endswith('Plugin.cs')
    ]


def compile_modules(output, refs, modules, symbols):
    output.mkdir(parents=True, exist_ok=True)
    compiler = Path(os.environ['WINDIR']) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    flags = [] if symbols == 'HS2' else ['-noconfig', '-nostdlib', '-langversion:3']
    flags.append('-define:' + symbols)
    dlls = []
    for name, inputs in modules.items():
        dll = output / ('Skyline' + name + '.dll')
        libraries = refs + ([output / 'SkylineCore.dll'] if name != 'Core' and 'Core' in modules else [])
        subprocess.run(
            [
                compiler,
                '-nologo',
                *flags,
                '-target:library',
                '-optimize+',
                '-out:' + str(dll),
                *['-r:' + str(f) for f in libraries],
                *inputs,
            ],
            check=True,
        )
        dlls.append(dll)
    return dlls


def package(
    game,
    stage,
    dlls,
    plugin,
    filename,
    extras=None,
    source_root=root,
    counts=SETS,
    bundle_builder=None,
    adjust_print=None,
    split_all=False,
    ipa=False,
):
    files = list(dlls)
    for name in counts:
        info = pack_map(
            name,
            True,
            split_arena=name == 'Arena' or split_all,
            adjust_print=adjust_print,
            output=stage,
            source_root=source_root,
            expected=counts,
        )
        path = stage / (name + '.skymap')
        with path.open('rb') as stream:
            assert stream.read(8) == b'SKYKK002'
            (size,) = struct.unpack('<I', stream.read(4))
            credit = json.loads(stream.read(size))
        assert credit['project'] == 'potion-boxing/BoxingArenaModels'
        assert (
            credit['sha256']
            == hashlib.sha256(
                (source_root / 'Common/Models/GLB' / ('Skyline_' + name + '.glb')).read_bytes()
            ).hexdigest()
        )
        assert info['mapSHA256'] == hashlib.sha256(path.read_bytes()).hexdigest()
        if not bundle_builder:
            files.append(path)
    if bundle_builder:
        archive = bundle_builder()
        extras = {'mods/' + archive.name: archive}
    if ipa:
        items = {'Plugins/' + f.name: f for f in dlls}
        items.update({'Plugins/' + plugin + '/' + f.name: f for f in files if f.suffix == '.skymap'})
    else:
        items = {'BepInEx/plugins/' + plugin + '/' + f.name: f for f in files}
    items.update({plugin + '-README.md': game / 'README.md', plugin + '-LICENSE.txt': root / 'LICENSE'})
    if extras:
        items.update(extras)
    output = game / 'Builds' / filename
    output.parent.mkdir(exist_ok=True)
    temp = stage / 'package.partial'
    with zipfile.ZipFile(temp, 'w', zipfile.ZIP_DEFLATED, compresslevel=5) as archive:
        for key, path in items.items():
            archive.write(path, key)
    with zipfile.ZipFile(temp) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == len(items)
        for key, path in items.items():
            assert archive.read(key) == path.read_bytes()
    temp.replace(output)
    print(plugin, 'PACKAGE PASS', output, hashlib.sha256(output.read_bytes()).hexdigest())
