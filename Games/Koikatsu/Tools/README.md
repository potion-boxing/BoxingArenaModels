# Koikatsu Studio build and checks

## Native Studio zipmod

Run PowerShell 7 from the repository root with Python 3, NumPy, an activated Unity 5.6.2f1 Windows editor and a local checkout of [KoikatsuModdingTools](https://github.com/IllusionMods/KoikatsuModdingTools). Adjust the example paths. The script uses the editor only in the dedicated `.work/kk/Native562` project.

```powershell
./Games/Koikatsu/Tools/Native/build.ps1 -UnityExe 'D:\Unity562\Editor\Unity.exe' -ModdingTools 'D:\KoikatsuModdingTools' -Python 'C:\Python313\python.exe'
```

The build imports the Map layer and Sun tag from TagManager and uses the SunLightInfo and BackGroundParam serialization definitions from the [MIT-licensed tools](https://github.com/IllusionMods/KoikatsuModdingTools/blob/master/LICENSE). It writes the scene bundles, a masking list with no active triggers, matching Studio CSV entries, embedded attribution and a copy of the license into `Builds/SkylineBoxing-KK-Studio-1.3.2.zipmod`. Only the standard game component contract is referenced by the scenes. No test player scripts or DLLs are included. The generated files stay local.

### Optional rope controls

Add `-BepInEx 'D:\BepInEx\core\BepInEx.dll'` to compile the CharaStudio DLL with the Windows .NET Framework 4 C# compiler and BepInEx 5.4.23.2. The resulting `SkylineBoxing-KK-Studio-1.3.2.zip` includes the zipmod, DLL, detailed guide and license. Open `SkylineRopes-README.md` at the top of the ZIP for hotkeys and controls in English, Korean, Japanese, Simplified Chinese, Traditional Chinese and German. It contains no BepInEx runtime.

The native converter uses `--rigged` and stages its inputs separately in `.work/kk/RigStage`. Each ring has 16 skinned strands and four skinned groups of vertical straps. Each strand retains the three FK controls. It has 23 movable skin joints at 24.5 cm intervals and two fixed endpoints. The plug-in projects the posed segments into the active camera, finds the closest point on screen and distributes each pull across the span. The grip stays on the selected span while the mouse moves. The driver combines FK and pull offsets before updating the skin. The straps interpolate between adjacent heights. The maps contain standard Unity transforms and skinned meshes, so the user can load them without the controls installed.

### Tension in 1.2.1

The drag tool uses the held shape from SkylineRopes and ElasticRingRopes. The linear pull from the grip to each corner contributes 75% and the local contact curve contributes 25%. The default spread is 0.85 m. The plug-in limits new drag loads to 0.30 m across the rope and 0.12 m vertically. It locks longitudinal movement and reduces the maximum near a post to account for the finer joint spacing. Repeated pulls blend towards a bounded shape. Releasing the mouse holds the pose for shooting.

The player checks centred, quarter-span and off-grid pulls against the two worlds' nine reference positions to within 0.1 mm on all 48 spans. It also checks repeated pulls, vertical and horizontal limits, axial movement, post behaviour and cursor tracking below the limit. The 1.2.0 map bundles are unchanged and the new DLL works with that version.

### Character contact in 1.3.2

The plug-in looks for active ChaControl components and samples joints in LateUpdate. The expected paths follow the [Koikatsu skeleton reference](https://github.com/IllusionMods/KKManager/blob/71d7c85178e427d59343e83579c28bdc2e6d6aab/src/libs/SB3UGS/p_cf_body_00-Constraints.txt). The character remains under Studio control. Small spheres along the body and limbs press against the manually posed ropes. Each joint takes the strongest outward and downward loads and uses the arena spring and damping values (190 and 15). Automatic offsets stay separate from manual presets.

VerifyContact uses a test-only ChaControl stand-in. It checks detection with the panel hidden, delayed arm loading, overlapping and hidden bodies, isolation between practice rings, arm pressure, torso contact, release and the off switch. All 48 spans are checked for restoration of combined FK and drag poses and for exclusion of contact from saved presets. In CharaStudio, check a visible character against each side from inside the ring, rest a forearm on the top rope and move away. Repeat with two characters, a hidden actor, a moved map and a reopened scene. Compare the pose with Auto contact off.

### Verification

Add `-Verify` to build a Windows test player and extract the generated zipmod into a fresh test folder. The player reads its CSV and loads each scene by bundle path and scene name. The test checks the Map root, light, layer 11, hidden credit, expected renderers, materials, textures and focus height. It captures two views per set and unloads each scene. It also captures the neutral ropes, FK poses, mouse drag result and control panel. The test runs the shared panel and rig source in the player. It does not load BepInEx or exercise game input. It uses the local serialization definitions, so it cannot verify Sideloader's own registration or game code.

All three scenes reopened in Unity 5.6.2f1. The player logged all three map checks. For all 144 FK controls the checks measured the baked mesh before and after FK rotations and tip offsets. They covered downstream transforms, adjacent sides and heights, fixed endpoints, moving straps, resets, reattaching to a posed ring and per-ring pose round trips. The two practice rigs were also checked for isolation. Simulated pointer tests exercised 1,104 movable joints across the three rings, selection between joints, screen and depth movement, neighbouring strands, straps, undo, cancellation, release and restoration. An additional test loaded the 1.1 preset format. CharaStudio mouse input and camera interaction still need a game check. After the completion marker it exited with Windows exception 0xC0000005. This also reproduced in an empty control run with `SKYLINE_EMPTY_CHECK=1` and no bundles loaded. The script reports a nonzero exit as a failure. The final player log also reported a JobTempAlloc lifetime warning. The cause remains unresolved. CharaStudio, game-specific lighting, character size, ID conflicts and Studio save/load have not been tested.

## Legacy 0.1.0 plug-in

The optional BepInEx plug-in loads the same backdrops through keyboard shortcuts. Its ZIP uses a separate installation method described in [LegacyPlugin.md](../LegacyPlugin.md).

### Rebuild the keyboard plug-in on Windows

Use PowerShell 7, Python 3 with NumPy, the Windows .NET Framework 4 C# compiler, [Unity 5.6.2f1](https://unity.com/releases/editor/whats-new/5.6.2f1) reference libraries and [BepInEx 5.4.23.2](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). Adjust the paths in this example.

```powershell
./Games/Koikatsu/Tools/build.ps1 -Editor 'D:\Unity562\Editor' -BepInEx 'D:\BepInEx\core\BepInEx.dll' -Python 'C:\Python313\python.exe'
```

The script reads the three shared GLBs and writes `Builds/SkylineBoxing-KK-Studio-0.1.0.zip` beside this Tools folder. It compares every ZIP entry with its input before replacing the local package. To include the placement audit, first run [the isolated Unity capture](../../../Docs/Maps.md) from the repository root and add `-Audit` to the build command.

## What was checked

The isolated source capture at SkylineBoxing `211eeab` matched the prior map capture for all 1,233 renderer records and 124 mesh files. The three room shells each split into floor, walls and ceiling. All placement matrices, source paths, phases and enabled flags matched. No duplicate source, mesh and transform combinations were found. The arena's separately captured ring, ropes and red stairs retained their vertex positions, normals, UVs, vertex colors and indices. Differences in three material tints were below 0.00000006.

Blender 5.1.1 reopened the editable files and imported the GLBs. All bounds matched within 0.002 mm. The separate ring rig retained its 48 controls. The conversion uses the rest pose, reflects the glTF Z axis, corrects winding, bakes static batches and uses Unity layer 11. One source metre starts at one Unity unit. The plug-in offers scale adjustment pending character measurements.

| Set | Source objects | Front triangles | PNGs | Mesh batches | Focus point in metres |
|---|---:|---:|---:|---:|---|
| Arena | 1,118 | 615,254 | 8 | 81 | (0, 1, 0) |
| Training | 71 | 281,085 | 4 | 38 | (-5.65, 1, 14.15) |
| WeighIn | 25 | 34,618 | 4 | 28 | (0, 0.16, 2.5) |

Unity Standard uses a palette for vertex colors, with a single averaged color on triangles with gradients. Lighting, reflections and tinted surfaces can differ from Blender. The loader doubles the faces for two-sided visibility and keeps each batch below 65,535 vertices. Each file carries the project credit, source hash, node and mesh names, extras and original image bytes. The ZIP check found all 16 PNGs identical to the GLB images and matching node and mesh records. No separately named hidden signature was identified in Blender. Visually confirm any original hidden marks before distribution.

## Repeat the editor test

Create a separate empty Unity 2022.3 project with image conversion enabled. Copy `Plugins/SkylineSet.cs` and `Tools/TestSkyline.cs` into its `Assets/Editor` folder. Set `SKYLINE_STAGE` to the absolute path of `Builds/stage/BepInEx/plugins/SkylineBoxing` and `SKYLINE_QA` to a writable output folder. Launch the editor with `-batchmode -quit -projectPath <test-project> -executeMethod TestSkyline.Run -logFile <log-path>` and graphics enabled.

Unity 2022.3.22f1 loaded Arena, Training, WeighIn and Arena again. The test checked texture decoding, material availability, layer, mesh size, triangle counts, focus, scale, toggling and cleanup. Six views were rendered. This runs the map reader source. Loading the DLL in CharaStudio, shortcuts, game lighting, character scale and performance still require the game.
