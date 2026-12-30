## Local build

From the repository root, run these commands with Python 3, NumPy, Pillow
and pymeshio 3.0.1 installed.

```powershell
python Games/MMD/Tools/build.py
python Games/MMD/Tools/verify.py
python Games/MMD/Tools/package.py
```

The output is in `Games/MMD/Builds`. The independent reader compares vertex
positions, triangle indices, original image bytes and creator information.

For an additional import check, set `MMD_TOOLS_DIR` to the parent of the
`mmd_tools` package and `OPENCC_DIR` to the directory containing its extracted
OpenCC dependency. Run Blender 5.1 with the MMD Tools checkout at
`6ec6f0ee4f33b548b92528f9d8d797705c89fbf2`.

```powershell
blender -b --factory-startup --python-exit-code 1 --python Games/MMD/Tools/verify_import.py
```

Check stage scale, transparency around printed logos and camera framing in
MikuMikuDance before publishing. The automated checks do not run MMD or MME.

The Blender check samples the imported canvas of each ring and the podium at five points per surface. All points must lie within 1 mm of the ground plane.

The output ZIP is SkylineBoxing-MMD.zip. Every ring has 80 translation handles, five per rope. BDEF2 weights interpolate between adjacent controls with a cubic falloff, attaching the endpoints to Root. The straps follow two adjacent tiers near handles 2 and 4. The readback test checks the bone frames, endpoint pinning, control coverage and strap weights. The Blender test pulls and restores a rope by 25 cm on each ring. Non-masked materials with transparent source pixels use separate RGB copies. Retain the original PNGs as well.

## Arena show controls

The optional accessory uses the [native screen.bmp convention](https://donburiroom.blog8.fc2.com/blog-entry-170.html). MMD supplies the screen texture. Do not pack a bitmap in its place. The eight 16:9 rectangles mirror the stage layout in ArenaFeed.cs. The Blender test checks the backing surface behind the centre and four corners of each panel.

The optional effect reads the arena bones and expression values through [MME CONTROLOBJECT](https://httdesu.github.io/docs/MMEReference-zh-cn.pdf) and shades assigned meshes with two pairs of spotlights. Each expression has a single zero vertex offset so it has no visual effect without MME. On Windows, verify.py also compiles the effect using d3dx9_43.dll. In MMD check the screen modes, target tracking, fades, transparent materials and compatibility with any character shaders before publishing. The screen can mirror the main camera or play a recorded angle. The effect does not render an independent camera or shadows.

RingOnly is a native PMX material morph, independent of the 12 MME controls.
The exporter separates ring and rope materials from the stands before
batching. The readback verifies that every background surface has one
multiplicative offset, with unchanged alpha and no offsets on the ring
or ropes. Register RingOnly at 0 and 1 in MMD to check the transition.
