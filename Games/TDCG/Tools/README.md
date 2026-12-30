# XP5 background export

Run from the repository root on Windows with Python 3, NumPy, Pillow and Blender 5.1.

```powershell
$env:SKYLINE_QA = 'C:/Local/blender-asset-qa/scripts'
python Games/TDCG/Tools/build.py Arena ArenaNight Training WeighIn
& "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python-exit-code 1 --python Games/TDCG/Tools/preview.py -- Arena ArenaNight Training WeighIn
python Games/TDCG/Tools/package.py
python Games/TDCG/Tools/kit.py
```

Build 1.1.0 at scale 10 with no lift. The packer checks the bare canvas and photo platform at zero, with less than 1 mm of print relief. The optional grid-cover experiment changes standing height and is rejected by the release packer.

The converter stages the existing three GLBs using the shared geometry reader, normalizes the floor at the selected shooting position and writes one static TSO1 per menu entry, including the separately lit ArenaNight. It compares oriented triangle indices before and after strip construction, then checks positions, UVs, normals, weights, texture bytes and the embedded credit by reading each file back. Each strip stays below 65,536 vertices. Keep the JSON files with the models. They record source metadata, texture hashes and the scale used.

The starting scale of 10 units per metre is provisional. To recalibrate all maps, run the first command with `--scale 8` or another measured value and repeat the remaining commands. Preserve the same scale across maps. TSO previews use diffuse colour and alpha. PVC normal maps, dynamic lighting, camera feeds and rope physics are outside this export. Each TSO embeds the original Skyline.cgfx effect. The Windows builder compiles the embedded source with d3dx9_43.dll (DirectX June 2010 runtime). Textures use power-of-two dimensions up to 512 pixels per side. Material entries use the cgfxShader identifier and 18 ordered parameters. The preview reader verifies the material identifier, count and texture references. Blender uses a fixed camera reference of ten units per metre and samples the embedded shading ramp with a fixed direction. The renderer approximates XP5. Verify actual scale, backfaces, lighting and transparency in the game.

The build removes edges at or below three micrometres by omitting their sliver triangles. It separates sampled coplanar overlaps in steps of 0.25 mm, with a 2 mm safety limit. Edge texels extend outside clamped UVs and masks use the GLB cutoff. The converter stops for unsupported mixed thresholds.

The preview stage requires Blender's external `qa_check.py` and its helper modules. All scenes run the whole-map inspection with a 30 micrometre plane tolerance. A second geometric check distinguishes angled contact from coplanar interiors. Sampling cannot detect every overlap. The baseline in `scene-parts.json` lists detached source details by mesh, vertex count and centre at the default scale. Recheck this list against the source after changing scale or geometry. Failed, missing, incomplete and stale inspections block packaging. Keep the source metadata with the models.

The two archives under `Games/TDCG/Builds/` contain the same static models in different containers. The background PNG writer follows [PngBack](https://github.com/lordscales91/TDCGExplorer/blob/b20f7a05372a17ca2a0b848a645799732b3e1171/tsoview/TAHBackground/PngBack.cs) and [PNGWriter](https://github.com/lordscales91/TDCGExplorer/blob/b20f7a05372a17ca2a0b848a645799732b3e1171/tsoview/TDCG/PNGWriter.cs). It validates each PNG chunk and compares the decompressed FTSO payload byte for byte with the model.

## Local TAH build

Use a separate checkout of [TDCGExplorer](https://github.com/lordscales91/TDCGExplorer/tree/b20f7a05372a17ca2a0b848a645799732b3e1171). The code below uses its archive API and TBN reader. No third-party binaries or game data are included in the output ZIPs.

```powershell
$compiler = "$env:WINDIR/Microsoft.NET/Framework64/v4.0.30319/csc.exe"
$tools = (Resolve-Path Games/TDCG/Tools).Path
$td = (Resolve-Path .work/TDCGExplorer).Path
& $compiler /nologo /platform:x64 /optimize+ /out:.work\PackBackground.exe "$tools\PackBackground.cs" "$td\tsoview\TDCG\TBNFile.cs" "$td\TAHCompact\TAHWriter.cs" "$td\TAHCompact\TAHFile.cs" "$td\TAHCompact\TAHUtil.cs" "$td\TAHCompact\TAHCryptStream.cs" "$td\TAHCompact\mt19937.cs" "$td\TAHCompact\LZSS.cs"
python Games/TDCG/Tools/backgrounds.py .work/PackBackground.exe
```

The build generates one [standalone](../Standalone.md) TBN per set. The emitter encodes an original, straight-line program with a relocated string pointer, one model load, a static pose, visibility settings and a return. It uses the XP5 VM instruction layout inferred from the public reader and observed file conventions. The snow control has loaded in XP5. Verify custom models separately in the game. The TBN reader checks file structure and resolves the model string. It cannot test game behavior.

Use `kit.py` to prepare the [standalone build kit](BuildKit.md).

To check extracted scripts, run `python Games/TDCG/Tools/test_standalone.py path/to/script/backgrounds`. This exercises a simulated host and rejects corrupted lengths and model references.

## Size options

Package all four Standard backgrounds first. Then rebuild just the arena and training room with `build.py --tall Arena ArenaNight Training`. Run the same Blender check with `-- Arena ArenaNight Training` after the preview script and add `--tall` to the backgrounds.py command. These intermediate archives go to `.work/tdcg/Static`. Each ZIP includes the same weigh-in set. The packer checks all four rope heights on each side of all three rings and rejects mismatched sizes.

Follow the [Live and pose build instructions](../Runtime/Build.md) to assemble all four install ZIPs.
