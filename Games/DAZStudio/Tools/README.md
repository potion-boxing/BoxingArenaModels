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

## 실시간 전광판 검증

DAZ Studio 4.24에서 두 번째 뷰포트의 카메라를 전광판 8면에 연결합니다.
[DzViewportMgr](https://docs.daz3d.com/public/software/dazstudio/4/referenceguide/scripting/api_reference/object_index/viewportmgr_dz)에서
두 뷰를 찾고 [Dz3DViewport.captureImage](https://docs.daz3d.com/public/software/dazstudio/4/referenceguide/scripting/api_reference/object_index/3dviewport_dz)로
두 번째 뷰의 프레임을 읽습니다. 중앙을 16:9로 잘라 최대 640×360의 임시 JPEG 한 장에 덮어 쓰고
[DzTexture.refresh](https://docs.daz3d.com/public/software/dazstudio/4/referenceguide/scripting/api_reference/object_index/texture_dz)로 갱신합니다.
DAZ Studio에서 이미지 바이트 변환을 지원하면 직전 JPEG와 내용이 같은 프레임은 파일 쓰기와 텍스처 갱신을 건너뜁니다.
약 100ms 간격을 목표로 하며 실제 속도는 장면과 GPU에 따라 달라집니다.
이 스크립트는 뷰포트 배치나 사용자의 카메라를 바꾸지 않습니다.

두 칸의 폭을 충분히 확보합니다. 두 번째 뷰에 그리드나 전광판이 보이면 중계 화면에도 나옵니다.
배경 작업 표시줄의 취소 버튼 또는 Skyline Screens 숨기기로 중지합니다.
종료 시 이전 텍스처를 복원하고 임시 JPG를 삭제하므로, 저장이나 렌더링 전에는 중계를 중지합니다.
최종 렌더링에는 Show_Frame 또는 Show_Animation을 권장합니다.

검증 스크립트는 전용 인스턴스에서만 실행합니다. 새 폴더에 ZIP을 풀고
SkylineBoxing 폴더 옆에 verify_live.dsa를 복사합니다. DAZStudio.exe에
`-instanceName SkylineFeedQA -noDefaultScene -noPrompt`와 검증 스크립트 절대 경로를 전달합니다.
빈 장면인지 확인한 후 두 번째 카메라를 Wide → Corner → Wide로 바꾸고
첫 번째 카메라가 유지되는지, 갱신 번호가 증가하는지, 숨김 시 상태가 복구되는지 검사합니다.
feedcheck.log와 main3/6/9.png, feed3/6/9.png를 기록하고 이 전용 인스턴스를 종료합니다.

검증용 새 폴더에 패키지를 풀고 `verify_studio.dsa`를 SkylineBoxing 폴더 옆에 복사합니다. DAZStudio.exe에 `-instanceName SkylineArtistQAE -noDefaultScene -noPrompt`와 검증 스크립트 절대 경로를 전달합니다. 빈 전용 인스턴스에서 실행한 결과는 check.log에 남습니다. 스크립트는 임시 종아리 노드로 접촉과 복귀를 검사하며, 손잡이를 이동해 수동 조작과 저장, 복원을 확인합니다. 전용 인스턴스만 종료합니다. 실제 캐릭터의 피부와 옷, 마우스 입력은 별도 확인이 필요합니다.
