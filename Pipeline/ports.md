# DAZ Studio, MMD, FFXIV and XP5 package builds

Run on Windows with Python 3.11 or newer, NumPy and Pillow. Keep tool paths in a local JSON file. Each target takes one object. Paths are absolute or relative to the build checkout. The optional `pythonpath` prepends a dependency directory to the child processes' Python search path.

```json
{
  "daz": {},
  "mmd": {"pythonpath": "D:/Dependencies/pymeshio"},
  "ffxiv": {"dalamud": "D:/SDK/Dalamud/dev", "pythonpath": "D:/Dependencies/ffxiv"},
  "xp5": {
    "packer": ".work/PackBackground.exe",
    "preview": ".work/tdcg/preview",
    "sdk": "D:/SDK/ReShade/include",
    "zig": "D:/Tools/zig/zig.exe"
  }
}
```

| Target | Additional inputs | Checks run before returning the ZIPs |
| --- | --- | --- |
| [daz](../Games/DAZStudio/Tools/README.md) | None | Read back OBJ geometry, textures, morphs and show controls |
| [mmd](../Games/MMD/Tools/README.md) | pymeshio 3.0.1 and DirectX June 2010 runtime | Read back PMX, check rope weights, compile effects and verify photo and show assets |
| [ffxiv](../Games/FFXIV/Tools/README.md) | Blender 5.1, fast-simplification 0.2.0, .NET 10 SDK with Lumina 8.0.1 available for restore, Dalamud API 15 | Build Boards in Release mode, run Boards tests and Housing model and preset checks |
| [xp5](../Games/TDCG/Runtime/Build.md) | Blender 5.1, ReShade 6.9.1 headers, Zig 0.14.1, DirectX June 2010 runtime and a working D3D9 device | Generate both Live map sets and 17 poses per size, compile the add-on, run its native D3D9 tests and verify both archives |

FFXIV honors the existing `DalamudLibPath` or the project default if `dalamud` is omitted. XP5 defaults to `zig` on PATH. Supply a local [PackBackground build and preview folder](../Games/TDCG/Tools/README.md) containing the four menu icons as Arena.png, ArenaNight.png, Training.png and WeighIn.png. Set the environment variable `BLENDER` for XP5 if Blender is outside its standard location.

Run one build of a given target at a time per checkout. XP5 shares conversion scratch files in `.work/tdcg` between the Live and pose steps. The adapter runs them sequentially and keeps the native build in `.work/port`. Each build returns the newly written install ZIPs in its game's Builds directory after CRC verification. Installed game and application checks are separate.

## Comparing the Boards DLL

The comparator reads the original and rebuilt archives without modifying them. After the standard PE metadata checks, it accounts for the checkout path in the Roslyn debug record and the matching 40-character Git suffix on the informational and product versions. The version number, compiled instructions and other resources must match. Unknown layouts or differences that move other section data fail the comparison and require inspection.
