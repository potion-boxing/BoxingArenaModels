# Build and verify Daz Studio sets

Use Python 3.10 or later with NumPy and Pillow. Run from the repository root.

```powershell
python Games/DAZStudio/Tools/build.py
python Games/DAZStudio/Tools/verify.py
```

If the checked-out common models predate the lobby sign edits, pass `--source`
with the path to a checkout containing the revised `Common/Models/GLB` files.
The converter rejects the older triangle counts. It uses the shared Koikatsu
decoder in memory and exports right-handed, Y-up OBJ geometry in centimetres.
The standing planes are at 1 m in both rings and 0.20 m on the weigh-in
platform before recentering. The centre ink and stripe sit less than 1 mm
above each mat to keep shoes clear of the raised logo.

The `SkylineBoxing-DAZStudio-Show.zip` package under `Games/DAZStudio/Builds` includes Daz scripts, OBJ/MTL files,
original texture PNGs, alpha masks, vertex colour palettes and creator data.
The scripts import via the built-in Wavefront importer. See the [Daz Studio
import example](https://docs.daz3d.com/public/software/dazstudio/4/referenceguide/scripting/api_reference/samples/file_io/import_obj_silent/start).
The material conversion approximates surface colour and gloss. Source lighting
and emissive shaders do not transfer.

The DSA creates DzMorph modifiers from the packaged sparse vertex weights
in ropes.json. The three pull points use a rounded tension curve with zero
displacement at the posts. Strap collars track the selected rope. Each
training ring has independent controls. Keep OBJ vertex order unchanged.

The exporter gives triangles whose average normal points against winding
(dot below -0.1) their own face normals. UVs, winding and neighbouring
smooth normals remain intact. The verifier checks these values on the
delivered OBJ along with anchors, control peaks, monotonicity and strap
attachment for every handle. Test contact manually in Daz Studio.

Run Show_Setup after Skyline_Arena. Four adjustable ring lights and two entrance
spots point at three target nodes. Three cameras share the ring target. The
optional screen mesh sits 2 cm in front of each board to avoid z-fighting.
Show_Frame uses the selected scene camera (default Skyline Wide) for one
960 x 540 render, with screens hidden during capture. Show_Animation repeats
the capture and renders the current viewport camera for each playback frame.
This is an offline two-pass workflow. Render time depends on the active
renderer and its settings. Test a short playback range first. Keep the
Broadcast_* directories alongside saved projects that reference these maps.

For a Daz Studio check, extract the ZIP you built and put
`verify_ring_only.dsa` beside the extracted `SkylineBoxing` folder. Run
it in an empty scene. It executes the local loader and both switches,
checks all 96 diffuse colours, repeats each switch to check idempotence,
removes the test prop and writes `ringcheck.log`. The switches use the
[DzMaterial diffuse colour methods](https://docs.daz3d.com/public/software/dazstudio/4/referenceguide/scripting/api_reference/object_index/material_dz)
and a hidden [DzStringProperty](https://docs.daz3d.com/public/software/dazstudio/4/referenceguide/scripting/api_reference/object_index/stringproperty_dz)
on the arena to remember the previous colours. Restore the colours before
editing surfaces or changing their names.
