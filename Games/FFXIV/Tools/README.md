# Building FFXIV Housing

Run from the repository root with Python 3.11 or later, Blender 5.1 on PATH (or the default Windows install), NumPy, Pillow and the .NET 10 SDK.

Use Dalamud API 15 for Skyline Boards. Set DalamudLibPath to the SDK directory if needed.

## Housing sets

The full Housing Arena build uses `fast-simplification==0.2.0` at export time only. The 0.2.0 Arena had 19 meshes, with rope PVC at index 11 and effects at 17 and 18. The compact build targets the nine meshes and six materials observed on Training. These are regression budgets, not verified engine limits. Inspect the match and screen previews in addition to testing an actual furnishing reload. The offline renderer does not simulate game lighting or culling.

See [Housing installation and controls](../Housing.md). Check all three PMP files, their option combinations and the two screen previews.

```powershell
dotnet build Games/FFXIV/Boards/SkylineBoards.csproj -c Release
python -B Games/FFXIV/Tools/housing.py
dotnet run --project Games/FFXIV/Boards/Test -- Games/FFXIV/Builds/SkylineBoxing-FFXIV-Housing-Arena.pmp
dotnet run --project Games/FFXIV/Tools/Verify -- --housing
python -B Games/FFXIV/Tools/check_presets.py Games/FFXIV/Builds/SkylineBoxing-FFXIV-Housing-0.3.2.zip
blender -b --factory-startup --python-exit-code 1 --python Games/FFXIV/Tools/preview.py -- --housing
```

## Separate housing test for Arena

Run these commands from the repository root.

```powershell
python -B Games/FFXIV/Tools/housing.py --probe
dotnet run --project Games/FFXIV/Tools/Verify -- --probe
blender -b --factory-startup --python-exit-code 1 --python Games/FFXIV/Tools/preview.py -- --probe
```

Import only `SkylineBoxing-FFXIV-Housing-0756-Test.pmp` into Penumbra. Disable Punching Bag and any other replacements for **Level Checker Replica** (item 24504, indoor model 0756) in the active housing collection first. Enable the test and re-enter the room with the furnishing placed. Check from a distance. The canvas is at the furnishing origin. Disable the test and re-enter to restore the original view.

This static probe maps `bgcommon/hou/indoor/general/0756/bgparts/fun_b0_m0756.mdl` directly in Default. It uses full material paths, straight ropes and no plugin or option groups. A Changed Items entry alone cannot establish visibility. If the arena is missing, capture the Resource Logger lines for `0756` during loading and the result with this mod disabled.
