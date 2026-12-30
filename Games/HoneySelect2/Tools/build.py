"""Build with Python 3 + numpy, BepInEx 5 and UnityEngine.Modules 2018.4.11 (net45)."""
import argparse
from pathlib import Path
import runpy
import hashlib
import json
import struct
import subprocess
import zipfile
import os

game = Path(__file__).resolve().parents[1]
root = game.parents[1]
kk = game.parent / 'Koikatsu'
stage = root / '.work/hs2/stage'
def module_sources():
    shared = kk/'Plugins'
    local = game/'Plugins'
    core = [shared/'SkylineSet.cs', shared/'Core/StudioCore.cs', shared/'Core/StudioWindow.cs',
            local/'StudioSet.cs', local/'HoneyStudio.cs']
    ropes = [shared/name for name in ('RopePlugin.cs','RopeRig.cs','RopePanel.cs','RopeDrag.cs',
                                     'RopePhysics/RopeContact.cs','RopePhysics/StudioBodies.cs')]
    ropes.extend([kk/'Tools/Native/StudioRopes.cs',local/'RoomRopes.cs'])
    core.append(local/'StudioMaps.cs')
    ropes.append(local/'CameraInput.cs')
    return {'Core':core, 'Ropes':ropes, 'Lighting':[shared/'Lighting/EntranceLights.cs',
            game.parent/'COM3D2/Plugins/LightingPlugin.cs',game.parent/'COM3D2/Plugins/RingOnly.cs'],
            'Broadcast':sorted((shared/'Broadcast').glob('*.cs'))}


def test_sources():
    return [p for group in module_sources().values() for p in group
            if p.name!='HoneyStudio.cs' and not p.name.endswith('Plugin.cs')]


def compile_modules(output,refs):
    output.mkdir(parents=True,exist_ok=True)
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    flags=['-define:HS2']
    dlls=[]
    for name,inputs in module_sources().items():
        dll=output/('Skyline'+name+'.dll')
        libraries=refs+([output/'SkylineCore.dll'] if name!='Core' else [])
        subprocess.run([compiler,'-nologo',*flags,'-target:library','-optimize+','-out:'+str(dll),
                        *['-r:'+str(f) for f in libraries],*inputs],check=True)
        dlls.append(dll)
    return dlls


def build(refs, bep, editor, legacy):
    modules = ['','CoreModule','ImageConversionModule','AnimationModule','IMGUIModule',
               'InputModule','JSONSerializeModule','TextRenderingModule','PhysicsModule']
    libs = [refs / ('UnityEngine'+('.'+m if m else '')+'.dll') for m in modules]
    dlls = compile_modules(stage,[f for f in libs if f.is_file()]+[bep])
    package(game,stage,dlls,'SkylineBoxingHS2','SkylineBoxing-HS2-Studio-1.4.0.zip', native_editor=editor, legacy=legacy)


def package(game, stage, dlls, plugin, filename, extras=None, source_root=root, counts=None, native_editor=None, legacy=False):
    converter = runpy.run_path(str(kk/'Tools/convert.py'))
    pack = converter['pack_map']
    pack.__globals__['OUT'] = stage
    pack.__globals__['ROOT'] = source_root
    if counts is not None:
        pack.__globals__['SETS'] = counts
    files = list(dlls)
    adjust_print = None
    if game.name == 'COM3D25':
        adjust_print = runpy.run_path(str(root/'Common/Tools/photo_placement.py'))['reduce_print']
    for name in counts or converter['SETS']:
        info = pack(name, True, split_arena=name=='Arena' or game.name in ('COM3D2','COM3D25'),
                    adjust_print=adjust_print)
        path = stage/(name+'.skymap')
        with path.open('rb') as stream:
            assert stream.read(8)==b'SKYKK002'
            size, = struct.unpack('<I',stream.read(4))
            credit = json.loads(stream.read(size))
        assert credit['project']=='potion-boxing/BoxingArenaModels'
        assert credit['sha256']==hashlib.sha256((source_root/'Common/Models/GLB'/('Skyline_'+name+'.glb')).read_bytes()).hexdigest()
        assert info['mapSHA256']==hashlib.sha256(path.read_bytes()).hexdigest()
        if not native_editor:
            files.append(path)
    if native_editor:
        from native_maps import native_maps
        archive = native_maps(native_editor,stage,game,legacy)
        extras={'mods/'+archive.name:archive}
    items = {'BepInEx/plugins/'+plugin+'/'+f.name:f for f in files}
    items.update({plugin+'-README.md':game/'README.md',plugin+'-LICENSE.txt':root/'LICENSE'})
    if extras: items.update(extras)
    if native_editor and legacy:
        filename=filename.replace('.zip','-compat-test.zip')
        note=stage/'SkylineBoxingHS2-README.md'
        note.write_text('**HS2 compatibility test - Unity 5.6.2f1**\n\n'+
                        (game/'README.md').read_text('utf8').replace('1.4.0.zip\n','1.4.0-compat-test.zip\n'),encoding='utf8')
        items[plugin+'-README.md']=note
    output=game/'Builds'/filename
    output.parent.mkdir(exist_ok=True)
    temp=stage/'package.partial'
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
        for key, path in items.items():
            archive.write(path,key)
    with zipfile.ZipFile(temp) as archive:
        assert archive.testzip() is None and len(archive.namelist())==len(items)
        for key, path in items.items():
            assert archive.read(key)==path.read_bytes()
    temp.replace(output)
    print(plugin,'PACKAGE PASS',output,hashlib.sha256(output.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--refs',type=Path,required=True)
    parser.add_argument('--bep',type=Path,required=True)
    parser.add_argument('--unity',type=Path,required=True)
    parser.add_argument('--legacy-test',action='store_true',help='Use 5.6.2f1 for local compatibility tests only')
    args=parser.parse_args()
    build(args.refs,args.bep,args.unity,args.legacy_test)
