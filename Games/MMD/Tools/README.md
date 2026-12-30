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

The optional effect reads the arena bones and expression values through [MME CONTROLOBJECT](https://httdesu.github.io/docs/MMEReference-zh-cn.pdf) and shades assigned meshes with two pairs of spotlights. Each expression has a single zero vertex offset so it has no visual effect without MME. On Windows, verify.py also compiles the effect using d3dx9_43.dll. In MMD check the screen modes, target tracking, fades, transparent materials and compatibility with any character shaders before publishing. The screen can mirror the main camera or play a recorded angle. These original modes remain available alongside the optional camera accessory.

RingOnly is a native PMX material morph, independent of the 12 MME controls.
The exporter separates ring and rope materials from the stands before
batching. The readback verifies that every background surface has one
multiplicative offset, with unchanged alpha and no offsets on the ring
or ropes. Register RingOnly at 0 and 1 in MMD to check the transition.

## 중계 카메라 검증

[MME 0.37 참조 문서](https://httdesu.github.io/docs/MMEReference-zh-cn.pdf)의 OFFSCREENRENDERTARGET과 CONTROLOBJECT를 사용합니다. 화면 8면은 하나의 1024×576 렌더 타깃을 공유합니다. 수직 화각은 42도입니다. 독립 시점에서 전광판 액세서리 두 종류를 모두 제외해 화면 반복을 막습니다. 기존 메인 화면 캡처와 AVI 기능은 SkylineScreens.x로 유지합니다.

Windows에서 ZIP을 만든 다음 Tools 폴더에서 다음 명령으로 Direct3D 9 두 단계를 검증합니다. Zig 0.14.1과 D3DX9_43 런타임을 사용합니다.

```powershell
zig c++ -target x86-windows-gnu -std=c++17 -O2 verify_broadcast.cpp -o ../Builds/BroadcastTest.exe -luser32 -ld3d9
Push-Location ../Builds/Skyline_Arena
try { & ../BroadcastTest.exe } finally { Pop-Location }
```

검증 프로그램은 단색 사각형을 두 번째 카메라로 렌더링하고 전광판 효과로 다시 그려 픽셀 위치를 비교합니다. MMD의 모델 제출과 MME의 자동 효과 연결은 실제 설치 환경에서 별도로 확인해야 합니다. 카메라 본과 주 카메라를 각각 이동해 중계 구도가 독립적으로 유지되는지 확인합니다. 주 시점에서 벗어난 인물과 반투명 재질, 전용 셰이더에 의존하는 인물의 표시도 확인합니다. 추가 렌더 패스는 프레임 비용을 늘리므로 미사용 시 액세서리를 제거합니다.

Run `python verify_photo.py` after building. Pass `contact` to BroadcastTest.exe in Skyline_Arena for the DX9 joint contact and release test. The test supplies synthetic joints. Check MME material assignments and bone lookup with the actual fighter separately.
