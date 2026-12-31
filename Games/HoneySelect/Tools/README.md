# Build for Honey Select StudioNEO

Run from the repository root on Windows with Python 3, NumPy and the .NET Framework C# compiler. Point `--source-root` to a checkout with the lobby labels removed from the three common GLBs. The converter checks mesh and triangle counts. The archive keeps the source hashes and embedded credits.

```powershell
python Games/HoneySelect/Tools/build.py --unity "refs/UnityEngine.Modules.5.3.5/lib/net35/UnityEngine.dll" --ipa "refs/IPA/Data/Managed/IllusionPlugin.dll" --net "refs/Mono/lib/mono/2.0" --source-root .
python Games/HoneySelect/Tools/verify.py "C:/Unity562/Editor/Unity.exe" "refs/IPA/Data/Managed"
```

Use UnityEngine.Modules 5.3.5 from the [BepInEx package feed](https://nuget.bepinex.dev/), IPA 3.3 and the Mono 2.0 profile including System.Core. None of these dependencies belong in the ZIP. The [StudioNEO process names](https://github.com/IllusionMods/IllusionLaunchers/blob/master/src/HoneySelect/MainWindow.xaml.cs) limit loading to the original game's NEO editor.

The second command builds an isolated Unity 5.6.2f1 player and exercises the packed maps against simulated character rigs and camera controls. A StudioNEO check still needs the actual loader, studio camera, character skeletons and shaders. Check the character at the origin on the main canvas, west canvas and scale. Switch rooms, reload a scene and remove the set with Ctrl + Shift + Backspace, 0 or Num 0.
