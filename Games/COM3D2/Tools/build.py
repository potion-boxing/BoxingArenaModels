"""Build a standalone COM3D2 photo plug-in with the shared Studio map packer."""
from pathlib import Path
import argparse
import os
import runpy
import subprocess

game=Path(__file__).resolve().parents[1]
studio=game.parent/'HoneySelect2'
common=runpy.run_path(str(studio/'Tools/build.py'))
stage=common['root']/'.work/com3d2/stage'
sources=common['sources']+[game/'Plugins/PhotoRig.cs']
plugin='SkylineBoxingCOM3D2'
filename='SkylineBoxing-COM3D2-1.0.0.zip'

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--editor',type=Path,required=True)
    parser.add_argument('--bep',type=Path,required=True)
    args=parser.parse_args()
    stage.mkdir(parents=True,exist_ok=True)
    net=args.editor/'Data/Mono/lib/mono/2.0'
    refs=[net/(name+'.dll') for name in ['mscorlib','System','System.Core']]
    refs.extend([args.editor/'Data/Managed/UnityEngine.dll',args.bep])
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    dll=stage/(plugin+'.dll')
    subprocess.run([compiler,'-nologo','-noconfig','-nostdlib','-langversion:3','-define:COM3D2',
                    '-target:library','-optimize+','-out:'+str(dll),*['-r:'+str(f) for f in refs],
                    *sources,studio/'Plugins/HoneyStudio.cs'],check=True)
    common['package'](game,stage,dll,plugin,filename)
