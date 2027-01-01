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
.work/Test.exe --d24s8
```

The build uses Windows D3DCompiler 47 to compile replacement shaders and reads the generated TSO files to index triangle strips by length, first position and UV. Regenerate the local include after any mesh or shader change. Only the add-on is needed at runtime.

When the original Live shader is absent, the add-on narrows the possible maps using matching strips. Shared ropes alone cannot distinguish the west ring from the arena. The fallback requires stream 0 with float3 positions and float2 UVs, in the exported strip order. It uses a named camera matrix when available, otherwise c0 or fixed-function transforms. Changed layouts, bone transforms and texture bindings require in-game verification. In ReShade.log, compare candidate, sampled, mesh, ropes and bound. A successful fallback can have live=0 and a nonzero map.

The panel test extracts local fixtures from the same Arena and Arena Night TSOs. It also replays all 144 regular Arena strips with a one-sided actor proxy under both winding orders and lighting modes. It checks canvas ink, actor pixels and restoration of the original culling state. It renders the original screen faces, stripes and logo geometry with alternating split-color frames, then checks both halves of all eight screens. Keep the fixtures in the build folder.

Test.cpp reads .work/tdcg/ContactStandard and .work/tdcg/ContactTall shader sources from maps.py. Its hidden D3D9 device exercises character depth replay, projection, state restoration, four independent tiers, and the actual rendered displacement. The color regression test swaps the gray 256x4 SkyShade ramp and a red texture between slots 0 and 1. It checks the rendered color, rope movement and restoration of texture and sampler state. In the log, paintSwap counts redirected draws and paintMissing counts draws with no usable color texture.

An XP5 tester confirmed rope movement in the arena and restored colors after the material fix. The independent feed and lighting checks above are local tests. Lower-leg clipping remains open.

The live TAH files retain their original menu slots. Integer UV offsets select sides and rings in the vertex shader. c0-c3 hold the map WVP, c96-c191 hold three manual displacements per strand, c192-c194 carry scale and lighting, and c200-c231 hold one contact per strand. The add-on replays candidate skinned draws into two low-resolution depth views, unprojects each sample, and updates the next frame's contact vectors. No executable patches or game assemblies are used.

After generating both Live sizes, run the following commands sequentially from the same checkout. Map and pose generation share the conversion staging directory.

```powershell
python -B Games/TDCG/Tools/rope_presets.py .work/PackBackground.exe
python -B Games/TDCG/Tools/release.py .work/SkylineContact.addon32
```

Publish only the two Live Studio ZIPs (Standard and Tall). Each includes Arena, Training and Weigh-In. Keep ArenaNight as a legacy test fixture only. The 17 optional poses use static shaders. WeighIn uses the Live lighting and scale controls without rope offsets.

## Arena camera

See [Broadcast](Broadcast.md) for the bundled Live add-on. The same Test.cpp also draws a moving proxy below the main view and checks its changing location on the side-camera monitor. It rejects mismatched and ambiguous character matrices.

## Optional native XP5 host

Use the same generated mesh include and fixtures as above. The native build does not use ReShade headers. Use a fresh scratch directory under .work for the client. The test executable is named ObsDX9.exe to exercise the process-name guard. Never copy the test executable to a game or distribution.

```powershell
$r = 'Games/TDCG/Runtime'
$flags = @('-target','x86-windows-gnu','-std=c++17','-O2','-I.work','-fms-extensions','-Wno-ignored-attributes')
New-Item -ItemType Directory .work/probe
zig c++ @flags -shared "$r/Native.cpp" "$r/NativeDevice.cpp" "$r/Native.def" -s -o .work/probe/d3d9.dll -luser32 -ldxguid -luuid
zig c++ @flags -DSKYLINE_NATIVE "$r/Test.cpp" -o .work/Native.exe -luser32 -ld3d9
.work/Native.exe
.work/Native.exe --d24s8
zig c++ @flags "$r/NativeTest.cpp" -o .work/probe/ObsDX9.exe -luser32 -ld3d9
.work/probe/ObsDX9.exe
```

Native.exe exercises the common core against the system runtime, including an isolated INI round trip. The second client uses the local DLL, system D3DX9_32 sprite and effect creation, device reset, indexed and unindexed draws and pixel readback. Expect Native D3DX32 capture PASS and map codes 2 through 5 with live=1 in .work/probe/SkylineContact.log. This does not verify third-party CustomCamera or real game input. Package only d3d9.dll, Native.md as README.md and LICENSE. See [test procedure](Native.md).

The direct host returns the system API and device pointers unchanged. A per-instance D3D9 dispatch table observes the first factory and primary device. The host leaves resource identity, QueryInterface and device ownership with the runtime. Internal replay draws skip Skyline processing. The private table retains a bounded opaque extension because the tested Windows runtime also uses methods beyond the public COM slots during Reset and SetStreamSource. This extension is implementation-specific. Recheck on other runtimes.

The capture client checks buffer and render-target device identity, D3DX43 PNG encoding, device recreation, and the first displayed frame. The legacy wrapper fails the buffer identity assertion. For in-game reports collect SkylineContact.log starting at mode=direct-state, out.txt and err.txt before another launch. Never package the test executable or a third-party camera DLL.

The Windows D3D9 runtime changes device setters during state-block recording. NativeDevice.cpp mirrors these transitions only for slots still owned by the runtime. The capture test records disabled color writes without applying them. The previous direct host leaks that setting into the visible pass, yielding zero nonblack pixels. Verify nonblack output on every pass and check explicit playback separately. This synthetic regression does not require the third-party camera DLL.

The default test device uses D16. Run each core test again with `--d24s8` to check the 24-bit perspective case. Regenerate MeshData.inc with mesh_keys.py before building either host. The replacement shader uses c194.w only on the identified arena canvas batch to offset the horizontal support faces in clip depth. The canvas, printed logo and original TAH files keep their positions.

Keep legacy_arena.csv beside mesh_keys.py. It contains the additional strip signatures from the Standard and Tall Arena and ArenaNight exports before the entrance walls changed. To test an older installation, generate its fixtures with panel_fixture.py in a separate directory and set SKYLINE_FIXTURES to that directory for the test executable. Keep MeshData.inc built from the current exports. Run both depth formats for both hosts. Expect 144 matched strips per pass on the old Arena, 145 on the current Arena, two lower surfaces and six panel batches on both. Clear SKYLINE_FIXTURES for the default fixtures.
