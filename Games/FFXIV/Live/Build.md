# Building the GPose bundle

Run in PowerShell from the repository root with .NET 10, the API 15 developer DLLs, Python 3, NumPy and Pillow. The renderer also needs ModernGL. The first step builds the baseline props and uses Blender 5.1. Use the versioned `Builds/SkylineBoxing-FFXIV-GPose-0.5.0.zip` from the final step for releases. The unversioned ZIP only contains the standard props and tools.

```powershell
$game = 'Games/FFXIV'
$dev = "$env:APPDATA/XIVLauncher/addon/Hooks/dev"
python -B "$game/Tools/build.py"
python -B "$game/Tools/live_pmp.py" "$game/Builds" "$game/Builds/Live"
dotnet build "$game/Live/SkylineLive.csproj" -p:DalamudLibPath="$dev" -c Release
dotnet run --project "$game/Live/Test/Test.csproj" -p:DalamudLibPath="$dev" -c Release -- "$game/Builds/Live" "$game/Builds/frames.json"
python -B "$game/Tools/live_preview.py" "$game/Builds/Live/SkylineLive-Main.pmp" "$game/Builds/frames.json" "$game/Builds/contact.gif"
python -B "$game/Tools/package_live.py"
```

The console test feeds synthetic points to the same Ring class as the plugin. It uses Lumina to load all model materials and their textures. The offline renderer uses the recorded endpoints and actual PMP meshes. The teal spheres are test inputs. The GIF does not demonstrate in-game compatibility.

Runtime assumptions to check in GPose include mapping of the stage and auxiliary props in the same Penumbra collection, visibility of the Brio stage as a direct child of the scene, availability of human skeleton samples, nonuniform scaling of individual rods and cleanup on GPose exit. The map must use uniform scale. No native game executable or assets are bundled.

References for the adapter include [Brio actor IPC](https://github.com/Etheirys/Brio.API/blob/85489a6d36637237330911ad6e25fdca05be4a24/Brio.API/IPC/Actor.cs), [Brio prop transforms](https://github.com/Etheirys/Brio/blob/0faec96b85cf41664955d19f9a24e8af6e02983d/Brio/Game/WorldObjects/Objects/BrioPropObject.cs) and [scene types](https://github.com/aers/FFXIVClientStructs/tree/996502744f041bcdef47e3b57498bca4a8fe7518/FFXIVClientStructs/FFXIV/Client/Graphics/Scene).
