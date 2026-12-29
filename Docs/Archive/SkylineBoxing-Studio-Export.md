# Skyline Boxing 촬영용 맵 이식 인수인계

**현재 상태**　원본 구조와 제작 도구를 조사했다. 모델 추출, 패키지 제작, 게임 내 로딩은 아직 실행하지 않았다.

**목표**　Skyline Boxing의 외형을 여러 게임의 스튜디오에서 촬영용 3D 배경으로 사용한다. 원본 VRChat 월드는 유지한다. 경기 로직, 네트워크, 조작 메뉴, 실시간 중계는 이식 범위에서 제외한다.

## 다음 세션에서 시작할 일

1. 사용할 게임과 에디션을 확인한다. 코이카츠는 원작 기준이며 선샤인은 별도 확인이 필요하다. 3DCG는 이 문서에서 3D 커스텀 소녀로 가정한다.
2. 아래 원본에서 현재 브랜치·커밋·미커밋 변경을 확인한다. 기록 시점보다 최신 버전이면 어떤 구역이 바뀌었는지 확인한 뒤 작업 기준을 기록한다.
3. 원본과 별도인 작업 폴더에서 **메인 링 한 개와 레드 코너 계단**부터 시험한다. 링 바닥 중심, 로프 간격, 계단 높이, 로고 방향을 원본과 대조한다.
4. 선택한 게임의 스튜디오에서 시험 맵을 열고 캐릭터를 세운다. 발이 캔버스에 닿는지, 로프와 머리 높이가 자연스러운지 확인한다. 여기까지 통과한 후 관중석과 실내 전체를 이식한다.

첫 대상은 미정이다. 별도 선호가 없다면 맵 예제가 있는 코이카츠 원작이나 허니셀렉트 2 스튜디오를 권한다.

## 원본과 작업 위치

| 항목 | 확인한 값 |
|---|---|
| Unity 프로젝트 | `D:\UnityProjects\SkylineBoxing` |
| 기준 Git | 로컬 `main` · `f5a395ee876350b52a285133aad311a1ec53ee67` |
| 원격과 차이 | 조사 시점 로컬이 12커밋 앞섬. 원격 복제본으로 시작할 때는 기준 커밋 포함 여부 확인 |
| 에디터 | Unity `2022.3.22f1` |
| 기준 씬 | `Assets/Boxing/Scenes/SkylineBoxing.unity` |
| 작업 폴더 제안 | `D:\UnityProjects\SkylineBoxingStudio` · 아직 생성하지 않음 |

`SkylineBoxing-CrowdOnly`는 구버전 워크트리다. `SkylineBoxing-Resources`에는 과거 백업이 있다. 현재 외형을 가져올 때는 위 기준 씬을 사용한다. 원본을 구버전 Unity로 열거나 씬을 덮어쓰지 않는다. Unity 확인은 가능한 한 MCP로 진행한다.

## 구역별 원본 찾기

아래는 `Assets/Boxing/Prefabs/Scene/`의 프리팹 이름이다. 씬 인스턴스의 회전·배율·오버라이드를 우선한다. 자동화 도구에서는 명시적으로 참조한 오브젝트나 GUID를 사용한다.

| 촬영 세트 | 구성 프리팹 | 주의점 |
|---|---|---|
| 메인 링 | `CompetitionRing`, `CornerAndBell` | 링 루트는 (0, 0, 0). 실제 캔버스 윗면을 측정해 발 위치 기준을 잡는다. |
| 아레나 | `Ringside`, `Grandstand0`~`3`, `CrownAndScoreboards`, `GlassHall` | 네 방향 관중석과 펜스·통로가 이어지는지 검사한다. 관중은 별도 레이어로 분리한다. |
| 입장로·야경 | `RedWalk`, `BlueWalk`, `MidnightSkyline` | 코너색 발광과 유리 반사를 재현한다. 야경은 카메라의 원거리 표시 범위에서 확인한다. |
| 훈련실 | `TrainingRoom` | 루트가 (0, -16, 0)이다. 내부에 연습 링이 있어 메인 링과 중복 배치하지 않는다. 창밖 배경은 씬의 실제 연결을 확인한다. |
| 선수 대기실 | `RedSuite`, `BlueSuite` | 라커룸·샤워실·글러브 진열장 포함 범위를 확인한다. 거울은 대상 게임에 맞춰 재구성한다. |
| 페이스오프 | `WeighIn` | 루트가 (13, 4.5, -42.5)이다. 포토월, 단상, 계체 장비, 벨트 전시대를 확인한다. |
| 입장룸·로비 | `Arrivals`, `Concourse` | 원할 때 추가한다. 약관, 접속자 목록, 실시간 중계는 제외한다. |

소품은 `Assets/Boxing/Prefabs/` 아래에서 찾는다. `Props/`에 스툴·생수·스포츠보틀·벨트·라운드 보드, `Arena/`에 계단·벨·의자·조명, `Training/`에 운동 기구가 있다. `Gloves/`와 `Medical/`도 별도 확인한다. 씬에 포함된 소품과 별도 배치용 소품이 중복되지 않게 한다.

## 공통 원본 제작

- **원본 기록**　링 정면, 코너 근접, 관중석 전경을 같은 카메라 설정으로 남긴다. 각 세트의 위치·회전·배율과 기준 치수를 기록한다.
- **형상**　`Assets/Boxing/Art/Models/Scene/`의 메시와 씬에서 참조하는 모델을 함께 확인한다. `Art/Models/Source/BoxingRing_v08.fbx` 하나로 현재 링의 외형이 모두 재현된다고 가정하지 않는다.
- **분리**　공통 편집본은 Blender에서 1단위를 1m로 유지한다. 벽·천장·로프·포스트·관중·전광판은 카메라를 가릴 때 선택적으로 숨길 수 있게 분리한다. 게임에서 개별 숨김이 지원되지 않으면 빈 경기장과 관중 포함 버전으로 나눈다.
- **기능 제거**　복제본에서 UdonSharp, VRC SDK, 픽업, 네트워크 동기화, ProTV, HUD, 진단, 오디오를 제외한다. 스크립트가 최종 모양을 결정하는 요소는 화면에 보이는 자세와 배치를 먼저 고정한다.
- **재질**　`Assets/Boxing/Shaders/Architecture.shader`는 정점 색과 여러 텍스처를 사용한다. 움직이는 간판 문구는 읽기 좋은 시점으로 고정한다. `SpectatorSilhouette.shader`는 UV 채널의 좌석·방향 정보를 쓰므로 관중이 한곳에 뭉치거나 사라지지 않는지 확인한다. 필요하면 정적 형상으로 변환한다.
- **조명**　로프·글러브의 광택과 LED 발광을 별도로 맞춘다. 화면은 교체 가능한 정지 이미지로 만들고 실제 영상 출력은 제거한다. 그림자를 텍스처에 구웠다면 대상 게임의 그림자와 중복되는지 확인한다.
- **공용 파일**　편집본은 `.blend`, 중간 전달용 모델은 대상 도구에 따라 FBX 또는 GLB, 텍스처는 별도 폴더로 정리한다. 게임별 크기 배율과 좌표축 변환은 내보내기 단계에 기록한다.

## 대상별 제작 경로

각 항목은 제작 도구 문서에 근거한 후보 경로다. 게임별 설치 버전과 로더를 먼저 확인한다.

| 대상 | 경로와 검증 포인트 |
|---|---|
| 코이카츠 원작 | [KoikatsuModdingTools](https://github.com/IllusionMods/KoikatsuModdingTools)의 Unity 5.6.2 프로젝트와 Map Example 활용. 스튜디오용 맵과 개별 소품을 구분하고 `.zipmod`로 패키징한다. |
| 허니셀렉트 2 | [Studio Maps](https://github.com/hooh-hooah/hooh-hooah.github.io/blob/master/tutorials/studio-map.md)의 장면 구성과 Map 레이어 11을 확인한다. [HS2 전용 변환](https://github.com/hooh-hooah/hooh-hooah.github.io/blob/master/tutorials/hs2-map.md)은 본편용 절차이며 스튜디오 촬영이 목표라면 별도로 진행할 필요가 없다. |
| COM3D2 | [ModLoader 제작 문서](https://github.com/Neerhom/COM3D2.ModLoader/wiki/Creating-.asset_bg-files)의 Unity 5.6.4 기준으로 별도 프로젝트에서 프리팹을 번들로 만들어 `.asset_bg`로 시험한다. [MaidLoader](https://github.com/Pain-Brioche/COM3D2.MaidLoader) 사용 시 `PhotoBG_NEI`의 목록 등록을 확인한다. |
| 3D 커스텀 소녀 | [TDCGExplorer](https://github.com/lordscales91/TDCGExplorer)에서 TSO 확인과 TAH 편집 가능. Blender에서 TSO로 내보낼 도구와 배경 등록 방식은 추가 검증이 필요하다. 링만 먼저 시험한다. |
| MMD | [Blender MMD Tools](https://github.com/MMD-Blender/blender_mmd_tools)로 PMX 스테이지를 시험한다. 투명 유리의 그리기 순서, 외곽선과 스케일을 확인한다. |
| FF14 G-Pose | [공식 G-Pose](https://na.finalfantasyxiv.com/uiguide/photo/gpose/gpose_what.html)에서 외부 맵을 직접 가져오는 경로는 확인하지 못했다. [공식 정책](https://na.finalfantasyxiv.com/lodestone/topics/detail/68f4c4d3bdea34f732ee8db3425122b8b8d6ec3b)은 제삼자 도구 사용을 금지한다. 게임 내 이식은 보류하고 외부 3D 렌더링용 배경을 대안으로 둔다. |

## 완료 판정

- [ ] 대상 게임의 스튜디오에서 맵을 선택하고 저장 후 다시 열 수 있다.
- [ ] 캐릭터 발바닥·계단·로프 높이가 맞고 로고가 좌우 반전되지 않는다.
- [ ] 관중 유무를 선택할 수 있고 링 안팎에서 촬영할 때 카메라를 가리는 파츠를 처리할 수 있다.
- [ ] 누락된 재질, 뒤집힌 면, 깜빡임, 다른 방이 창밖에 비치는 문제가 없다.
- [ ] 원본과 같은 구도로 비교 이미지를 남기고 로딩 시간, 프레임, 테스트한 게임·도구 버전을 기록한다.
- [ ] 배포 전 외부 모델·텍스처·폰트의 타 게임 사용 및 원본 재배포 허용 범위를 확인한다.
- [ ] 원본 VRChat 프로젝트에 의도하지 않은 변경이 남지 않았는지 확인한다.

## 다음 세션에 전달할 요청 예시

> 이 문서를 읽고 Skyline Boxing의 촬영용 맵 제작을 시작해. 원본 Unity 프로젝트는 보존하고, 별도 작업 폴더에서 메인 링과 레드 코너 계단을 먼저 변환해. 대상 게임에서 로딩과 캐릭터 크기를 확인한 뒤 같은 구도의 비교 이미지를 보여줘. 실제로 확인한 항목과 아직 테스트하지 못한 항목을 구분해 줘.
