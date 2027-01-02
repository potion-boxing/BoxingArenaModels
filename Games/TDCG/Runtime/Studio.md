# XP5 Live Studio

Use **one** Standard or Tall Live Studio ZIP. Close XP5. Back up any previous Skyline files outside the game folder. Copy the new `arcs/SkylineBoxing_*.tah` into `arcs/` and `SkylineContact.addon32` beside the 32-bit ReShade `d3d9.dll` with full add-on support. Keep the TAHs and add-on from the same ZIP. To remove, close XP5 and remove only those Skyline files. Leave ReShade and unrelated mods untouched.

Move any old `SkylineBoxing_ArenaNight.tah` outside `arcs/` before starting XP5. Open Arena, Training or Weigh-In. The 17 additional pose backgrounds are fixed. **Ctrl + F10** toggles automatic rope contact (on by default). **Ctrl + F11** toggles the eight arena screens (off by default).

Hold **Ctrl + Shift** for the following controls.

| Key | Action |
|---|---|
| Left drag or Space + mouse movement over a rope | Horizontal pulls across the rope, vertical raises or lowers it. Try Space if the game moves the camera. |
| H | Hold the current automatic bend in live Arena or Training. Press again to release. |
| F · Z · Backspace | Toggle Free limits · undo/redo · clear manual and held bends |
| 1 / 2 / 3 · F5 · O | Select slot · save current bends, lights and scale · load. A saved contact bend stays held until released. |
| − / = · 8 · 9 | Scale the set (0.1–20×) · switch 1×/10× · reset scale |
| L · T | Cycle neutral, bright, warm, cool and dark · switch light pool off, centre, tracked, east (Training only) |
| J / K · U / I | Pool radius · pool and entrance strength |
| B | Arena stands cycle through Off → 50% → 70% → 90% → Off. Older presets with dimming enabled load at 90%. |
| E | Entrance lights cycle through blue, red, both, off. |
| 0 | Reset manual edits, scale and lighting |
| Home / G / C / R / V | Side / wide / corner / orbit / freeze current game viewpoint as feed camera |
| A / W / S / D | Hold to pan left / up / down / right. Home resets the view. |
| Arrows · Page Up / Down | Orbit and tilt · zoom |
| Q · P | 640 / 960 / 1280 px wide · uncapped / 12 / 24 / 30 fps |

F5 captures contact even without H and leaves live mode unchanged. Use a spare slot. Old poses still load, but saved contact bends require this build. ReShade slots remain separate from Native DX9.

Lighting affects the scenery. Tracking estimates the centre of visible skinned geometry, including clothing. The camera redraws submitted geometry with a matching transform. Culled objects and incompatible actors can disappear. The feed excludes menus and feedback loops.

## 한국어

단신용(Standard)과 장신용(Tall) 중 **한 종류**만 설치합니다. 게임을 종료하고 이전 Skyline 파일을 게임 폴더 밖에 백업합니다. 새 ZIP의 `arcs/SkylineBoxing_*.tah`를 `arcs/`에 넣고 `SkylineContact.addon32`는 32비트 ReShade 전체 애드온 지원판의 `d3d9.dll` 옆에 둡니다. 배경과 애드온은 같은 ZIP에서 꺼내야 합니다. 제거할 때는 게임을 종료하고 해당 Skyline 파일만 지웁니다.

**Ctrl + F10**은 자동 접촉(기본 켜짐), **Ctrl + F11**은 아레나 전광판 8면(기본 꺼짐)을 전환합니다. 아레나, 훈련실, 계체장에서 각각 해당하는 기능을 사용합니다. 별도 포즈 배경 17종의 로프와 조명은 고정입니다.

아래 조작은 **Ctrl + Shift**를 누른 채 사용합니다.

| 키 | 기능 |
|---|---|
| 로프 위에서 왼쪽 드래그 또는 Space를 누르고 마우스 이동 | 좌우로 밀거나 당기고 위아래로 높이를 맞춥니다. 카메라까지 움직이면 Space 방식을 사용합니다. |
| H | 라이브 아레나·훈련실에서 현재 자동 접촉 모양 고정 또는 해제 |
| F · Z · Backspace | Free 전환 · 실행 취소 및 다시 실행 · 수동 변형과 고정 해제 |
| 1 / 2 / 3 · F5 · O | 슬롯 선택 · 자동 접촉과 수동 변형, 조명, 배율 저장 · 불러오기. 저장한 접촉 모양은 고정됩니다. |
| − / = · 8 · 9 | 배경 크기 조절(0.1~20배) · 1배와 10배 전환 · 기본 배율 |
| L · T | 기본, 밝게, 따뜻하게, 차갑게, 어둡게 순환 · 집중 조명 끄기, 중앙, 추적, 동쪽 링(훈련실만) 순환 |
| J / K · U / I | 집중 조명 반경 · 집중 조명과 입장로 밝기 |
| B | 아레나 관중석 암전은 꺼짐 → 50% → 70% → 90% → 꺼짐 순으로 전환됩니다. 이전 프리셋의 암전 켜짐은 90%로 불러옵니다. |
| E | 입장로 조명은 파랑 → 빨강 → 양쪽 → 꺼짐 순으로 전환됩니다. |
| 0 | 수동 포즈, 고정, 배율, 조명 초기화 |
| Home / G / C / R / V | 중계 카메라 측면 / 광각 / 코너 / 자동 회전 / 현재 게임 시점 고정 |
| A / W / S / D | 누르는 동안 왼쪽 / 위 / 아래 / 오른쪽으로 중계 카메라 이동. Home으로 구도 초기화 |
| 방향키 · Page Up / Down | 중계 각도 · 확대와 축소 |
| Q · P | 가로 640 / 960 / 1280픽셀 · 프레임 제한 해제 / 12 / 24 / 30fps |

H를 누르지 않아도 F5로 현재 자동 접촉 모양을 저장할 수 있습니다. 기존 슬롯도 읽을 수 있지만 자동 변형이 저장된 슬롯은 이 버전이 필요하므로 빈 슬롯을 사용하세요. 자체 DX9판과 저장소는 별개입니다.

각 로프에는 최대 세 지점을 잡을 수 있습니다. 끝은 고정되며 네 번째부터는 가까운 기존 조절점을 움직입니다. 기본 모드는 지점마다 좌우 60cm와 상하 14cm, Free는 각각 2.4m까지 허용합니다. 여러 지점의 변형과 자동 접촉이 합산됩니다. 수동 배치만 남기려면 자동 접촉을 끕니다. 이전 버전의 SkylineBoxing_ArenaNight.tah는 게임 폴더 밖으로 옮기고 일반 아레나에서 Ctrl + Shift + B로 암전을 조절합니다.

집중 조명은 배경 표면에만 적용됩니다. 여러 인물과 의상이 보이면 화면에 잡힌 표면의 평균 위치를 따라갑니다. 중계는 게임이 그리도록 제출한 물체를 다른 각도에서 다시 그립니다. 게임이 화면 밖 물체를 제외하거나 캐릭터에 다른 카메라 변환을 쓰면 중계에 일부가 누락될 수 있습니다. 조작창과 전광판 속 반복 화면은 제외됩니다.
