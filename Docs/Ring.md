# Skyline Boxing 메인 링과 레드 코너 계단

[사용 안내](Guides/ko.md) · [이용 조건](../LICENSE)

> 다시 만들 때는 별도 작업 사본을 사용하세요. 원본과 변환본에서 숨겨진 제작자 표기와 메타데이터가 일치하는지 직접 확인하세요. 아래 자동 검사는 제작자 표기까지 확인하지 않습니다.

## 로프 수동 조절

[Blender 리깅 편집본](../Common/Blender/Rigs/Skyline_MainRing_RedStairs_Rigged.blend)에서 로프를 직접 움직인다. Blender 5.1.1에서 준비했다. 아래 정적 모델과 분리해 저장했다.

1. 파일을 열면 포즈 모드에서 가까운 면의 맨 위 빨간 줄 중앙이 선택된다. 3D 뷰 위에 마우스를 두고 `G`, `Y`, `0.3`, `Enter`를 차례로 누르면 바깥쪽으로 30cm 휜다. 포즈 모드가 아니면 RopeRig를 선택하고 Ctrl+Tab으로 포즈 모드에 들어간다.
2. 청록색 원은 한 줄 전체를 부드럽게 휜다. 노란 마름모는 줄의 한쪽 절반만 추가로 조절한다. 선택 중인 손잡이 색은 달라진다. Shift를 누르고 여러 높이의 중앙 손잡이를 선택하면 동시에 이동할 수 있다.
3. `G Z`로 높이를 조절한다. 바깥쪽 이동은 North(+Y), South(-Y), East(+X), West(-X)다. 길이 방향 이동과 회전, 크기 조절은 잠겨 있다. 손잡이가 겹치면 Armature의 Bone Collections에서 필요한 면만 표시한다.
4. `Alt+G`로 선택한 손잡이의 변위를 초기화한다. 양옆 손잡이는 중앙의 이동도 따라간다. 네 면의 손잡이가 모두 보일 때 `A`, `Alt+G`로 전체를 초기화한다. 포즈는 다른 이름으로 저장한다.

4면 × 4단 × 3개로 손잡이가 48개다. 각 면에서 아래부터 1~4단 순서다. Blender의 CTRL 본이 숨겨진 변형 본을 제어한다. 원본 양끝 고정 위치(중심에서 ±2.94m)와 세로 띠 위치(±1.025m)를 사용했다. 띠는 각 높이의 로프를 따라간다. 물리 시뮬레이션이나 자동 충돌 처리가 없으므로 큰 변위에서는 줄이 서로 교차할 수 있다.

[리깅 GLB](../Common/Models/GLB/Skyline_MainRing_RedStairs_Rigged.glb)는 다른 도구로 옮길 때 사용한다. DEF_East_4_Center 등의 본을 직접 이동한다. Blender의 맞춤 손잡이와 제약이 없는 형식이라 각 점을 독립적으로 움직이도록 가중치를 별도로 만들었다. 같은 휨을 만들려면 양쪽 A, B도 조절한다. Root와 DEF_Anchor는 고정해 둔다.

### 로프 검증과 재생성

- Blender 편집본을 다시 열고 GLB를 별도 장면에 가져와 각각 손잡이 48개를 개별적으로 수평 36cm와 수직 9.5cm 이동했다. 해당 점의 이동량과 양끝 고정, 다른 줄의 독립성, 세로 띠 접점, 초기화, 정점당 최대 네 개의 가중치와 가중치 합을 검사했다. 게임 내 동작은 미검증이다.
- 메시 수와 삼각형 수는 아래 정적 모델과 같다. 기본 자세와 여러 줄을 함께 움직인 자세에서 형상 검사를 통과했다. 기존 분할 정점과 로프 끝 마감면은 그대로 유지했다.
- 정적 편집본에서 리깅 파일 두 개를 다시 만들려면 아래 명령을 실행한다. 첫 명령은 같은 이름의 리깅 파일을 덮어쓴다. 검증만 하려면 두 번째 명령을 실행한다.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' --background --factory-startup --python-exit-code 1 -P Common/Tools/rig_ropes.py
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' --background --factory-startup --python-exit-code 1 -P Common/Tools/verify_ropes.py
```

## 정적 모델

[Blender 편집본](../Common/Blender/Rings/Skyline_MainRing_RedStairs.blend)과 [GLB](../Common/Models/GLB/Skyline_MainRing_RedStairs.glb)는 각각 로고 텍스처를 내장한다. Blender에서 재질 미리보기로 확인한다. 일반 솔리드 모드에서는 정점 색과 로고가 표시되지 않을 수 있다. 장면에는 촬영용 조명이나 카메라를 넣지 않았다.

## 기준

- 2026-12-28, Unity 2022.3.22f1, Blender 5.1.1. 원본은 D:/UnityProjects/SkylineBoxing의 main, f5a395ee876350b52a285133aad311a1ec53ee67. 원본 Git 변경 없음. Unity 씬에 미저장 표시가 있어 열려 있던 편집 모드 상태에서 읽고 저장하지 않았다.
- Assets/Boxing/Scenes/SkylineBoxing.unity의 최상위 CompetitionRing(RingFrame), RopeRig(RingStrands), StairsRed_01(StairsRed)만 추출했다. 로프는 BakeMesh로 고정했다. 변형 전과 최대 차이는 약 0.000000584m였다. 훈련실 링, 다른 계단, 코너용품, 충돌체 및 런타임 기능은 제외했다.
- 1단위는 1m. Unity (x,y,z)를 Blender (x,z,y)와 glTF (x,y,-z)로 변환했다. 원점은 링 중심 아래 경기장 바닥이다. RedStairs의 Blender 원점은 (-4.135289, 4.135289, 0)이다.

## 측정과 검증

| 항목 | 값 |
|---|---|
| 캔버스 상면 | 경기장 바닥에서 1.000m. 중앙 로고 글씨는 1.009m, 구분선은 1.013m |
| 로프 | 맞은편 중심선 간격 6.20m. 캔버스에서 중심 높이 0.40, 0.70, 1.00, 1.30m |
| 레드 계단 | 미끄럼 방지 띠 윗면 기준 0.25234, 0.50156, 0.75078, 1.00000m |
| 포스트 | 최고점 2.48m |
| 형상 | 12개 메시, 55,652 삼각형. GLB 재임포트 후 각 메시의 삼각형 수와 월드 좌표 경계가 편집본과 일치 |

캐릭터의 발은 캔버스 높이에 맞춘다. 로고와 구분선은 장식이므로 향후 충돌체로 쓰지 않는다.

| 메시 | 삼각형 수 |
|---|---:|
| Platform | 3,332 |
| Trim | 96 |
| Logos | 12 |
| Posts | 1,632 |
| RedPad | 300 |
| BluePad | 300 |
| NeutralPads | 600 |
| Turnbuckles | 5,120 |
| RopeBends | 12,736 |
| Ropes | 26,048 |
| Spacers | 4,512 |
| RedStairs | 964 |

- Unity 원본 메시 55,685개 삼각형에서 고도가 1µm 이하인 플랫폼 삼각형 33개를 제외하고 계단 마감면 2개의 방향을 정리했다.
- Blender 형상 검사에서 면 겹침 기준 0.2mm를 적용했다. 2mm 접촉 기준에서 분리된 로고와 계단 측면 볼트가 검출됐다. 원래 배치를 유지하고 장식 간격을 포함한 24mm 기준에서 재검사했다. 분할 법선과 색을 보존하기 위해 같은 위치의 정점을 유지했다. 로프와 곡선 연결부의 맞닿은 마감면은 개별 숨김을 위해 유지했다.
- 색은 정점 색과 Principled 재질로 옮겼다. 로고는 Type.png 첫 줄의 세 셀에서 알파 마스크를 추출했다. Blender에는 UnityRGBA와 로프 Side, Level도 남겼다. 원본의 셰이더 조명, 가죽 결, 주름 및 방송 시 반투명 처리는 재현하지 않았다.
- Unity 임시 프리뷰 씬과 GLB 재임포트 렌더의 로고 방향과 코너 배치를 비교했다. 게임별 로딩과 캐릭터 실측은 아직 확인하지 않았다.

## 다시 만들기

검증만 하려면 저장소 루트에서 마지막 명령만 실행한다. 다시 만들면 같은 이름의 산출물을 덮어쓰므로 직접 편집한 파일은 먼저 보존한다.

1. 저장소 루트에 .work 하위 폴더를 만든다. 원본 프로젝트에서 기준 씬을 편집 모드로 열고 Common/Tools/Capture.csx 본문을 Unity MCP execute_code로 실행한다. 캡처 위치는 D:/UnityProjects/BoxingArenaModels/.work/ring.bin이다.
2. 이 저장소 옆의 SkylineBoxing에서 원본 Type.png를 읽을 수 있는 상태로 아래 명령을 실행한다.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
& $blender --background --factory-startup --python-exit-code 1 -P Common/Tools/build.py
& $blender --background --factory-startup --python-exit-code 1 -P Common/Tools/verify.py
```
