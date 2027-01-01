# Unity package builds

Use Windows with the .NET Framework 4 C# compiler, PowerShell 7 on PATH, Python 3 with NumPy and Pillow, and locally activated Unity editors with Windows player support. Supply one settings object per target. Paths can be absolute or relative to the source checkout used for the build. Keep machine paths and third-party assemblies in ignored local storage.

| Target | Settings for the build | Additional settings for verification |
| --- | --- | --- |
| kk | `unity` is Unity 5.6.2f1 Unity.exe, `tools` is the KoikatsuModdingTools checkout, `bep` | None |
| kks | Same Unity 5.6.2f1 bundle editor, `tools` is the KoikatsuSunshineModdingTools checkout, `sunshine` is Unity 2019.4.9f1 Unity.exe for plugin references, `bep` | Optional `reference` is KKS Assembly-CSharp.dll for checking scene field definitions |
| hs1 | `unity` is UnityEngine.dll 5.3.5, `net` is Mono/lib/mono/2.0, `ipa` is IPA/Data/Managed/IllusionPlugin.dll | `player` is Unity 5.6.2f1 Unity.exe |
| hs2 | `unity` is Unity 5.6.2f1 Unity.exe for scene bundles, `refs` is UnityEngine.Modules 2018.4.11 lib/net45, `bep` | None |
| cm3d2 | `unity` is UnityEngine.dll 5.3.5, `net` is Mono/lib/mono/2.0, `bep` | `player` is Unity 5.6.4f1 Unity.exe |
| com3d2 | `editor` is the Unity 5.6.4f1 Editor directory, `assembly` is COM3D2.GameLibs 2.44.1-r.0 lib/net35/Assembly-CSharp.dll, `bep` | None |
| com3d25 | `editor` is the Unity 2022.3 Editor directory, `refs` is COM3D2.GameLibs 3.46.1-r.0 lib/net35, `bep` | None |

Use the BepInEx 5 core directory's BepInEx.dll for `bep`. Leave the matching 0Harmony.dll and Mono.Cecil.dll alongside it. The COM3D2 builder reads its reference from `.work/com3d2/refs/lib/net35/Assembly-CSharp.dll`, so the adapter copies the supplied file there. Third-party references stay out of the package.

For example, a local settings file for one target could contain

```json
{
  "hs2": {
    "unity": "D:/Unity562/Editor/Unity.exe",
    "refs": "D:/References/Unity2018/lib/net45",
    "bep": "D:/BepInEx/core/BepInEx.dll",
    "verify": true
  }
}
```

The builders check the package contents on every build. Set `verify` to `true` to also run the isolated Unity checks. They use a test player for six targets and the Unity editor for COM3D2.5. A nonzero player exit fails verification even if all assertions completed. These checks do not exercise installed games or their actual loaders.

The adapter returns the newly written install ZIP from the game's Builds directory. KK and KKS also generate a standalone zipmod and include it in that ZIP. Test projects, logs and captures stay in `.work/<target>` (`.work/com25` for COM3D2.5).
