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
shared = ['SkylineSet.cs','RopeRig.cs','RopeDrag.cs','RopePanel.cs',
          'RopePhysics/RopeContact.cs','RopePhysics/StudioBodies.cs']
sources = [kk/'Plugins'/f for f in shared] + [kk/'Tools/Native/StudioRopes.cs', game/'Plugins/StudioSet.cs']


def build(refs, bep):
    stage.mkdir(parents=True, exist_ok=True)
    compiler = Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    dll = stage/'SkylineBoxingHS2.dll'
    modules = ['','CoreModule','ImageConversionModule','AnimationModule','IMGUIModule',
               'InputModule','JSONSerializeModule','TextRenderingModule']
    libs = [refs / ('UnityEngine'+('.'+m if m else '')+'.dll') for m in modules]
    subprocess.run([compiler, '-nologo','-target:library','-optimize+','-out:'+str(dll),
                    *['-r:'+str(f) for f in libs+[bep] if f.is_file()], *sources,
                    game/'Plugins/HoneyStudio.cs'], check=True)
    package(game, stage, dll, "SkylineBoxingHS2", "SkylineBoxing-HS2-Studio-1.0.3.zip")


def package(game, stage, dll, plugin, filename, extras=None):
    converter = runpy.run_path(str(kk/'Tools/convert.py'))
    pack = converter['pack_map']
    pack.__globals__['OUT'] = stage
    files = list(dll) if isinstance(dll,list) else [dll]
    for name in converter['SETS']:
        info = pack(name, True, split_arena=game.name=="COM3D2")
        path = stage/(name+'.skymap')
        with path.open('rb') as stream:
            assert stream.read(8)==b'SKYKK002'
            size, = struct.unpack('<I',stream.read(4))
            credit = json.loads(stream.read(size))
        assert credit['project']=='potion-boxing/BoxingArenaModels'
        assert credit['sha256']==hashlib.sha256((root/'Common/Models/GLB'/('Skyline_'+name+'.glb')).read_bytes()).hexdigest()
        assert info['mapSHA256']==hashlib.sha256(path.read_bytes()).hexdigest()
        files.append(path)
    items = {'BepInEx/plugins/'+plugin+'/'+f.name:f for f in files}
    items.update({plugin+'-README.md':game/'README.md',plugin+'-LICENSE.txt':root/'LICENSE'})
    if extras: items.update(extras)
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
    args=parser.parse_args()
    build(args.refs,args.bep)
