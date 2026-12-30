# Build for Custom Order Maid 3D 2.5

Use Unity 2022.3 on Windows, BepInEx 5 with its matching 0Harmony.dll, Python 3, NumPy, Pillow and the .NET Framework compiler. Extract [COM3D2.GameLibs 3.46.1-r.0](https://nuget.bepinex.dev/v3/package/com3d2.gamelibs/3.46.1-r.0/com3d2.gamelibs.3.46.1-r.0.nupkg) to `.work/com25/refs`. The reference package puts Unity 2022 game assemblies in `lib/net35`. The builder checks the actual Unity module reference.

Run from the repository root with the three GLBs from the lobby lettering removal. To use a separate checkout for the models, add `--model-root <checkout>` to the build command.

```powershell
$editor = 'C:/Program Files/Unity/Hub/Editor/2022.3.22f1/Editor'
python Games/COM3D25/Tools/build.py --editor $editor --bep .work/kk/bep/BepInEx/core/BepInEx.dll --refs .work/com25/refs/lib/net35
python Games/COM3D25/Tools/verify.py --editor $editor
```

The build checks each map against the source GLB hash and verifies all archived files. The editor check loads the packaged maps with a stand-in background manager, checks meshes at both feet, switches four layouts and inspects the rope targets. Game runtime hooks, accessory attachment and controls still need a game session. Game assemblies stay outside the ZIP.
