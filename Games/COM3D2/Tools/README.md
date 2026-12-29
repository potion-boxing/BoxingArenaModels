# COM3D2 photo sets

Build from the repository root with Python 3, NumPy, a Unity 5.6.2 editor, the .NET Framework compiler and BepInEx 5.

```powershell
python Games/COM3D2/Tools/build.py --editor .work/kk/unity562/Editor --bep .work/kk/bep/BepInEx/core/BepInEx.dll
python Games/HoneySelect2/Tools/verify.py .work/kk/unity562/Editor/Unity.exe --com3d2
```

The COM3D2 build uses the shared Studio loader, rope solver and map converter. The COM3D2 compilation symbol selects the photo host, orbit camera and Bip01 bindings. The DLL and three maps go into one ZIP under Builds. Game assemblies are not shipped.

The isolated player loads the packaged maps and uses a stand-in Maid and UltimateOrbitCamera. Check real input, camera and character detection in the game separately. The verifier treats a nonzero exit as a failure even after the last assertion.
