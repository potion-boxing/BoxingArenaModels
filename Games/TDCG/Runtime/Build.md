# Building the XP5 contact add-on

Use the ReShade 6.9.1 headers (API 21), Zig 0.14.1, Windows x86 Direct3D 9 and the June 2010 DirectX runtime. Build PackBackground.exe and the verified XP5 previews as described in ../Tools/README.md. Run from the repository root. Keep SDK headers outside the repository.

```powershell
$flags = @('-target','x86-windows-gnu','-std=c++17','-O2','-I.work/sdk691','-I.work','-fms-extensions','-Wno-ignored-attributes')
python -B Games/TDCG/Runtime/maps.py .work/PackBackground.exe .work/tdcg/preview
python -B Games/TDCG/Runtime/mesh_keys.py .work/tdcg .work/MeshData.inc
zig c++ @flags -shared Games/TDCG/Runtime/Plugin.cpp -o .work/SkylineContact.addon32 -luser32
python -B Games/TDCG/Runtime/panel_fixture.py .work/tdcg .work
zig c++ @flags Games/TDCG/Runtime/Test.cpp -o .work/Test.exe -luser32 -ld3d9
.work/Test.exe
```

The build uses Windows D3DCompiler 47 to compile replacement shaders and reads the generated TSO files to index triangle strips by length, first position and UV. Regenerate the local include after any mesh or shader change. Only the add-on is needed at runtime.

When the original Live shader is absent, the add-on narrows the possible maps using matching strips. Shared ropes alone cannot distinguish the west ring from the arena. The fallback requires stream 0 with float3 positions and float2 UVs, in the exported strip order. It uses a named camera matrix when available, otherwise c0 or fixed-function transforms. Changed layouts, bone transforms and texture bindings require in-game verification. In ReShade.log, compare candidate, sampled, mesh, ropes and bound. A successful fallback can have live=0 and a nonzero map.

The panel test extracts local fixtures from the same Arena and Arena Night TSOs. It also replays all 144 regular Arena strips with a one-sided actor proxy under both winding orders and lighting modes. It checks canvas ink, actor pixels and restoration of the original culling state. It renders the original screen faces, stripes and logo geometry with alternating split-color frames, then checks both halves of all eight screens. Keep the fixtures in the build folder.

Test.cpp reads .work/tdcg/ContactStandard and .work/tdcg/ContactTall shader sources from maps.py. Its hidden D3D9 device exercises character depth replay, projection, state restoration, four independent tiers, and the actual rendered displacement. The color regression test swaps the gray 256x4 SkyShade ramp and a red texture between slots 0 and 1. It checks the rendered color, rope movement and restoration of texture and sampler state. In the log, paintSwap counts redirected draws and paintMissing counts draws with no usable color texture.

An XP5 tester confirmed rope movement in the arena and restored colors after the material fix. The independent feed and lighting checks above are local tests. Lower-leg clipping remains open.

The live TAH files retain their original menu slots. Integer UV offsets select sides and rings in the vertex shader. c0-c3 hold the map WVP, c96-c191 hold three manual displacements per strand, c192-c194 carry scale and lighting, and c200-c231 hold one contact per strand. The add-on replays candidate skinned draws into two low-resolution depth views, unprojects each sample, and updates the next frame's contact vectors. No executable patches or game assemblies are used.

After both static size builds in [Tools](../Tools/README.md), run the following commands sequentially from the same checkout. Map and pose generation share the conversion staging directory.

```powershell
python -B Games/TDCG/Tools/rope_presets.py .work/PackBackground.exe
python -B Games/TDCG/Tools/release.py .work/SkylineContact.addon32
```

The four ZIPs in Games/TDCG/Builds each include 17 static poses and four background entries. In Live, ArenaNight uses the same vertex shader and contact ID as Arena. The 17 optional poses use static shaders. WeighIn uses the Live lighting and scale controls without rope offsets.

## Arena camera

See [Broadcast](Broadcast.md) for the optional Live add-on. The same Test.cpp also draws a moving proxy below the main view and checks its changing location on the side-camera monitor. It rejects mismatched and ambiguous character matrices.
