"""Build a standalone COM3D2 photo plug-in with the shared Studio map packer."""
from pathlib import Path
import argparse
import runpy
import os
import subprocess

game=Path(__file__).resolve().parents[1]
studio=game.parent/'HoneySelect2'
common=runpy.run_path(str(studio/'Tools/build.py'))
stage=common['root']/'.work/com3d2/stage'
kk=common['kk']
shared=kk/'Plugins'
local=game/'Plugins'
modules={
    'Core':[shared/'SkylineSet.cs',shared/'Core/StudioWindow.cs']+
           [local/name for name in ('StudioCore.cs','StudioSet.cs','PhotoStudio.cs','PhotoHooks.cs','PhotoRig.cs','PhotoSets.cs')],
    'Ropes':[shared/name for name in ('RopeRig.cs','RopePanel.cs','RopeDrag.cs','RopePhysics/RopeContact.cs',
            'RopePhysics/StudioBodies.cs')]+[local/'RoomRopes.cs',local/'RopePlugin.cs',kk/'Tools/Native/StudioRopes.cs'],
    'Lighting':[shared/'Lighting/EntranceLights.cs',shared/'Lighting/LightingPlugin.cs',
                shared/'Lighting/PhotoLights.cs',local/'RingOnly.cs'],
    'Broadcast':[shared/'Broadcast/ArenaFeed.cs',shared/'Broadcast/ShotDirector.cs',local/'BroadcastPlugin.cs']
}
sources=[p for group in modules.values() for p in group
         if p.name not in ('PhotoStudio.cs','PhotoHooks.cs') and not p.name.endswith('Plugin.cs')]

def compile_modules(output,refs,modern=False):
    output.mkdir(parents=True,exist_ok=True)
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    flags=['-noconfig','-nostdlib','-langversion:3','-define:COM3D2']
    if modern: flags[-1]='-define:COM3D2,COM3D25'
    dlls=[]
    for name,inputs in modules.items():
        dll=output/('Skyline'+name+'.dll')
        libraries=refs+([output/'SkylineCore.dll'] if name!='Core' else [])
        subprocess.run([compiler,'-nologo',*flags,'-target:library','-optimize+','-out:'+str(dll),
                        *['-r:'+str(f) for f in libraries],*inputs],check=True)
        dlls.append(dll)
    return dlls



plugin='SkylineBoxingCOM3D2'
filename='SkylineBoxing-COM3D2-1.3.0.zip'

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks require Python assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--editor',type=Path,required=True)
    parser.add_argument('--bep',type=Path,required=True)
    args=parser.parse_args()
    version=subprocess.check_output(['powershell.exe','-NoProfile','-Command',
        '(Get-Item -LiteralPath $env:SKYLINE_UNITY).VersionInfo.ProductVersion'],
        env=dict(os.environ,SKYLINE_UNITY=str(args.editor/'Unity.exe')),text=True)
    if not version.startswith('5.6.4.'):
        raise RuntimeError('Use Unity 5.6.4 for COM3D2')
    stage.mkdir(parents=True,exist_ok=True)
    net=args.editor/'Data/Mono/lib/mono/2.0'
    refs=[net/(name+'.dll') for name in ['mscorlib','System','System.Core']]
    refs.extend([args.editor/'Data/Managed/UnityEngine.dll',args.bep])
    refs.extend([args.bep.parent/'0Harmony.dll',stage.parent/'refs/lib/net35/Assembly-CSharp.dll'])
    extras=runpy.run_path(str(game/'Tools/items.py'))['generate'](stage/'Mod')
    dlls=compile_modules(stage,refs)
    common['package'](game,stage,dlls,plugin,filename,extras)
