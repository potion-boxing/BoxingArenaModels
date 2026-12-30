# StudioNEOV2 build

Run from the repository root on Windows with Python 3, NumPy and the .NET Framework 4 compiler.
Point the two arguments at the net45 folder from UnityEngine.Modules 2018.4.11 and BepInEx 5.

```powershell
python Games/HoneySelect2/Tools/build.py --refs .work/hs2/refs/lib/net45 --bep .work/kk/bep/BepInEx/core/BepInEx.dll --unity .work/kk/unity562/Editor/Unity.exe --unity562
python Games/HoneySelect2/Tools/verify.py .work/kk/unity562/Editor/Unity.exe
```

The converter shares the mesh format and rope implementation with the Koikatsu port. Core loads the maps and registers them in Studio. Ropes, Lighting and Broadcast are optional modules. The ZIP contains no Unity or game assemblies.

The optional isolated Unity 5.6.2f1 player exercises the map list, camera input, rope contact, lighting and broadcast code against a mock character. It cannot verify StudioNEOV2 input, lighting or actual character detection. A nonzero player exit fails verification even after the checks complete.
