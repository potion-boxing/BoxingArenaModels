# COM3D2 photo sets

Extract COM3D2.GameLibs 2.44.1-r.0 from the BepInEx NuGet feed to `.work/com3d2/refs/` (retain `lib/net35/`). Use the matching 0Harmony.dll beside BepInEx.dll. Build from the repository root with Python 3, NumPy, Pillow, Unity 5.6.4f1, the .NET Framework compiler and BepInEx 5.

```powershell
python Games/COM3D2/Tools/build.py --editor .work/com3d2/unity564/Editor --bep .work/kk/bep/BepInEx/core/BepInEx.dll
python Games/HoneySelect2/Tools/verify.py .work/com3d2/unity564/Editor/Unity.exe --com3d2
```

The COM3D2 build uses the shared Studio loader, rope solver and map converter. The COM3D2 compilation symbol selects the photo host, orbit camera and Bip01 bindings. Four DLLs, three maps and the back accessories go into one ZIP under Builds. Game assemblies are not shipped.

The isolated player loads the packaged maps and uses a stand-in Maid and UltimateOrbitCamera. Check real input, camera and character detection in the game separately. The verifier treats a nonzero exit as a failure even after the last assertion.
