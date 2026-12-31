# Building the GPose sets

Run from the repository root with Python 3.11 or later, Blender 5.1 on PATH (or the default Windows install), NumPy, Pillow and the .NET 10 SDK.

```powershell
python -B Games/FFXIV/Tools/build.py
python -B Games/FFXIV/Tools/check_presets.py
dotnet run --project Games/FFXIV/Tools/Verify
```

The converter reads the three shared GLBs through the existing scene reader. It restores the right-handed, Y-up basis and source winding, keeps metre units, and shifts the origin to the shooting surface. Masked textures retain their alpha. Arena uses a 32 by 32 swatch sheet so the ring and stands can use separate slots for identical colours. Other sets use 16 by 16. Repeated textures use vertex tints. The exporter computes packed bitangents from UV derivatives and uses an orthogonal axis for constant UVs. Each mesh uses 16-bit indices. Each set has one rigid LOD.

The Arena build uses Blender in the background to render two static, unlit views from a temporary undecorated model. The final model keeps all source triangles, packs three non-tiling textures together, and adds eight outward or inward facing screen quads plus four masked spotlight effects. Lighting and Screens each replace a single dedicated diffuse TEX via a separate Penumbra group. Custom initially mirrors Ringside. The bundled screen.py replaces only that entry in a new package. Normal and Off use transparent masks to reveal the original scenery.

The Arena **Ring only** group swaps diffuse textures independently of the pose, lights and screens. Off binds the original textures. On scales the crowd RGB to 1.8% and the venue RGB to 5.5%, preserving alpha, canvas, ropes and corner pads. These factors apply to texture bytes before game lighting. The preview check also writes `Arena-ring-only.png` for comparison with `Arena-albedo.png`.

The three PMP archives and the combined ZIP go in `Games/FFXIV/Builds/`. Each PMP contains Penumbra metadata, a default file map, a rigid MDL for each pose, shared MTRL and TEX files, the license and `SkylineSource.json` with the original source metadata. Preserve these credits when editing.

The [single selection group](https://github.com/xivdev/Penumbra/blob/testing/Penumbra/Mods/Groups/SingleModGroup.cs) maps one model at a time. Arena has six choices and Training has thirteen. Weigh-In uses its default model. Ropes and spacer ties follow a smooth displacement with fixed ends. The inverse transpose of the warp updates normals. For imported faces with conflicting average normals, the exporter duplicates just the affected triangle corners and assigns the geometric normal without changing winding. The final ZIP check verifies positive face alignment, isolated movement, post attachment and four levels for every bent side.

The builder compares the final vertex streams and indices with the staged geometry. The independent Lumina check follows each model's material and texture references and rejects conflicting resource paths. The [Brio catalog](https://github.com/Etheirys/Brio/blob/main/Brio/Resources/Embedded/Data/Props.json) supplies the slot names. The [Penumbra importer](https://github.com/xivdev/Penumbra/blob/testing/Penumbra/Import/Models/Import/ModelImporter.cs) limits material slots to ten.

For an in-game check, spawn each prop with and without its collection enabled. Check the ring logo, signage cutouts, rope colours, camera clipping, scale and frame rate. The game supplies the lighting and bg.shpk shader. Original animated screens, collision, live rope controls and physical interactions are outside this static export.

## Check the exported props

After the two build commands above, run this check with Blender 5.1 from the repository root.

```powershell
blender -b --factory-startup --python-exit-code 1 --python Games/FFXIV/Tools/preview.py
```

The check opens each PMP inside the final ZIP. It reads the MDL vertex buffers, material references and diffuse TEX files, then casts rays through the decoded triangles. It writes three unlit `*-albedo.png` previews under `Games/FFXIV/Builds/`. Inspect the ring logos, rope colours, entrances and podium backdrop. The previews use nearest sampling and omit game lighting, shader effects and backface culling. Fine patterns may appear jagged.

At scale 1 the standing surface must match the prop origin within 1 mm at all five probes. The layered ring print stays within 0.9 mm of the mat. The weigh-in podium uses a 0.20 m source height, measured at the top surface. All five podium probes must agree within 1 mm.

The offline checks cover the package and its geometry. In-game Brio spawning, collection routing, frame rate and shader appearance still require a client test.

[Independent camera test (한국어)](IndependentFeed.md) covers the offline two-camera check and GPose integration limits.
## Housing sets

The full Housing Arena build uses `fast-simplification==0.2.0` at export time only. The 0.2.0 Arena had 19 meshes, with rope PVC at index 11 and effects at 17 and 18. The compact build targets the nine meshes and six materials observed on Training. These are regression budgets, not verified engine limits. Inspect the match and screen previews in addition to testing an actual furnishing reload. The offline renderer does not simulate game lighting or culling.

See [Housing installation and controls](../Housing.md). Build independently from the GPose weapon package. Check all three PMP files, their option combinations and the two screen previews.

```powershell
dotnet build Games/FFXIV/Boards/SkylineBoards.csproj -c Release
python -B Games/FFXIV/Tools/housing.py
dotnet run --project Games/FFXIV/Tools/Verify -- --housing
python -B Games/FFXIV/Tools/check_presets.py Games/FFXIV/Builds/SkylineBoxing-FFXIV-Housing-0.2.3.zip
blender -b --factory-startup --python-exit-code 1 --python Games/FFXIV/Tools/preview.py -- --housing
```

## Separate housing test for Arena

Run these commands from the repository root. This test is deliberately outside the GPose release.

```powershell
python -B Games/FFXIV/Tools/housing.py --probe
dotnet run --project Games/FFXIV/Tools/Verify -- --probe
blender -b --factory-startup --python-exit-code 1 --python Games/FFXIV/Tools/preview.py -- --probe
```

Import only `SkylineBoxing-FFXIV-Housing-0756-Test.pmp` into Penumbra. Disable Punching Bag and any other replacements for **Level Checker Replica** (item 24504, indoor model 0756) in the active housing collection first. Enable the test and re-enter the room with the furnishing placed. Check from a distance. The canvas is at the furnishing origin. Disable the test and re-enter to restore the original view.

This static probe maps `bgcommon/hou/indoor/general/0756/bgparts/fun_b0_m0756.mdl` directly in Default. It uses full material paths, straight ropes and no Live plugin or option groups. Gigantic Meol is unaffected. A Changed Items entry alone cannot establish visibility. If the arena is missing, capture the Resource Logger lines for `0756` during loading and the result with this mod disabled.
