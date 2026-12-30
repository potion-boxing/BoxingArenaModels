"""Build StudioNEO modules against the Unity 5.3.5 API and .NET 3.5."""
import argparse
import os
from pathlib import Path
import runpy
import subprocess

game=Path(__file__).resolve().parents[1]
root=game.parents[1]
shared=runpy.run_path(str(game.parent/'HoneySelect2/Tools/build.py'))
work=root/'.work/hs1'
stage=work/'stage'
plugin='SkylineBoxingHS1'
filename='SkylineBoxing-HS1-StudioNEO-1.0.0.zip'
counts={'Arena':(1118,619574), 'Training':(71,289723), 'WeighIn':(25,34616)}

def modules():
    sources=shared['module_sources']()
    sources['Core']=[p for p in sources['Core'] if p.name not in ('HoneyStudio.cs','StudioMaps.cs')]
    sources['Core']+=sorted((game/'Plugins').glob('*.cs'))
    sources['Ropes']=[p for p in sources['Ropes'] if p.name!='CameraInput.cs']
    lighting=game.parent/'Koikatsu/Plugins/Lighting'
    sources['Lighting']=[lighting/'EntranceLights.cs',lighting/'LightingPlugin.cs',
        lighting/'PhotoLights.cs',game.parent/'COM3D2/Plugins/RingOnly.cs']
    return sources

def compile_modules(args):
    stage.mkdir(parents=True,exist_ok=True)
    csc=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    refs=[args.net/(name+'.dll') for name in ('mscorlib','System','System.Core')]
    refs.extend([args.unity,args.bep])
    dlls=[]
    for name,inputs in modules().items():
        dll=stage/('Skyline'+name+'.dll')
        libraries=refs+([stage/'SkylineCore.dll'] if name!='Core' else [])
        subprocess.run([csc,'-nologo','-noconfig','-nostdlib','-langversion:3','-define:HS1',
                        '-target:library','-optimize+','-out:'+str(dll),
                        *['-r:'+str(f) for f in libraries],*inputs],check=True)
        dlls.append(dll)
    return dlls

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    parser=argparse.ArgumentParser()
    for name in ('unity','bep','net'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--source-root',type=Path,default=root)
    args=parser.parse_args()
    shared['package'](game,stage,compile_modules(args),plugin,filename,
                      source_root=args.source_root.resolve(),counts=counts)
