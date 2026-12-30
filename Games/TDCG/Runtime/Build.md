# Building the XP5 contact add-on

Use the ReShade 6.9.1 headers (API 21), Zig 0.14.1, Windows x86 Direct3D 9 and the June 2010 DirectX runtime. Build PackBackground.exe and the verified XP5 previews as described in ../Tools/README.md. Run from the repository root. Keep SDK headers outside the repository.

```powershell
$flags = @('-target','x86-windows-gnu','-std=c++17','-O2','-I.work/sdk691','-fms-extensions','-Wno-ignored-attributes')
zig c++ @flags -shared Games/TDCG/Runtime/Plugin.cpp -o .work/SkylineContact.addon32 -luser32
python -B Games/TDCG/Runtime/maps.py .work/PackBackground.exe .work/tdcg/preview
zig c++ @flags Games/TDCG/Runtime/Test.cpp -o .work/Test.exe -luser32 -ld3d9
.work/Test.exe
```

Test.cpp reads .work/tdcg/ContactStandard and .work/tdcg/ContactTall shader sources from maps.py. Its hidden D3D9 device exercises character depth replay, projection, state restoration, four independent tiers, and the actual rendered displacement. ReShade and XP5 integration still require an in-game check. Do not infer that XP5 supplies the same vertex declarations or shader names from the standalone test.

The live TAH files retain their original menu slots. Integer UV offsets select sides and rings in the vertex shader. c0-c3 hold the map WVP, c96-c191 hold three manual displacements per strand, c192-c194 carry scale and lighting, and c200-c231 hold one contact per strand. The add-on replays candidate skinned draws into two low-resolution depth views, unprojects each sample, and updates the next frame's contact vectors. No executable patches or game assemblies are used.

After both static size builds in [Tools](../Tools/README.md), run the following commands sequentially from the same checkout. Map and pose generation share the conversion staging directory.

```powershell
python -B Games/TDCG/Tools/rope_presets.py .work/PackBackground.exe
python -B Games/TDCG/Tools/release.py .work/SkylineContact.addon32
```

The four ZIPs in Games/TDCG/Builds each include 17 static poses and four background entries. In Live, ArenaNight uses the same vertex shader and contact ID as Arena. The 17 optional poses use static shaders. WeighIn uses the Live lighting and scale controls without rope offsets.

## Arena camera

See [Broadcast](Broadcast.md) for the optional Live add-on. The same Test.cpp also draws a moving proxy below the main view and checks its changing location on the side-camera monitor. It rejects mismatched and ambiguous character matrices.
