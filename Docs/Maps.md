# Skyline Boxing 촬영 맵

[사용 안내](Guides/ko.md) · [이용 조건](../LICENSE)

> 다시 만들 때는 별도 작업 사본을 사용하세요. 원본과 변환본에서 숨겨진 제작자 표기와 메타데이터가 일치하는지 직접 확인하세요. 아래 자동 검사는 제작자 표기까지 확인하지 않습니다.

| 맵 | 편집본 | 교환용 | 메시 오브젝트 | 삼각형 | 내장 이미지 |
|---|---|---|---:|---:|---:|
| 1~5 메인 아레나 | [Blender](../Common/Blender/Maps/Arena/Skyline_Arena.blend) | [GLB](../Common/Models/GLB/Skyline_Arena.glb) | 1,118 | 619,574 | 9 |
| 7 훈련실 | [Blender](../Common/Blender/Maps/Training/Skyline_Training.blend) | [GLB](../Common/Models/GLB/Skyline_Training.glb) | 71 | 289,725 | 5 |
| 8 계체장 | [Blender](../Common/Blender/Maps/WeighIn/Skyline_WeighIn.blend) | [GLB](../Common/Models/GLB/Skyline_WeighIn.glb) | 25 | 34,618 | 4 |

세 파일은 각자 독립적인 촬영 세트다. 1단위는 1m이고 높이는 Blender에서 Z축, GLB에서 Y축이다. 조명과 카메라는 Blender에만 둔다. GLB는 정점 색과 알파 마스크를 지원하는 뷰어에서 조명과 함께 연다.

## 촬영

- 아레나는 00 메인 링, 01 코너 장비와 벨, 02 링사이드, 03 관중석, 04 홀과 전광판, 05 양쪽 입장로와 야경 순서로 구성했다. 모서리 두 구역을 포함해 의자 920개, 실루엣 478명이 있다. 관중만 빼려면 03 아래 Crowd 컬렉션을 뷰포트와 렌더에서 모두 끈다. 병, 버킷, 라운드 보드, 벨트 전시는 상위 오브젝트로 옮긴다.
- 아레나의 캔버스는 높이 1m다. Blender에서 로프를 움직이려면 뷰포트 오른쪽 위의 오버레이 표시를 켜고 00 Main ring의 RopeRig를 선택한다. 포즈 모드에서 중앙과 양옆 손잡이를 사용한다. [조절 방법](Ring.md)을 참고한다. GLB는 간소화된 변형 본을 사용한다.
- 훈련실에는 연습 링 두 개와 운동 기구, 샌드백, 거울, 벨, 타이머가 있다. 연습 링은 고정 상태다. 창밖에는 같은 씬의 MidnightSkyline을 원래 상대 높이로 복제했다. Window backdrop 컬렉션에서 끌 수 있다.
- 계체장은 포토월과 단상, 측정 기구, 챔피언 벨트, 벤치, 진행 테이블과 장비 케이스를 포함한다. 다른 방으로 연결되는 두 문은 원본의 비활성 슬라이딩 문짝을 사용해 닫힌 상태로 두었다.
- 촬영 구도에 따라 이름이 Ceiling 또는 Walls로 끝나는 오브젝트를 숨긴다. 천장 조명과 구조물 일부는 별도 오브젝트다. Blender 카메라 뷰는 숫자패드 0으로 전환한다.

## 출처와 범위

2026-12-28 원본 SkylineBoxing 로컬 main의 f5a395e와 디스크의 미커밋 씬을 기준으로 했다. 씬 파일 SHA-256은 `680b6e7a558a885e34b41853524c2bf60b8818a7d576bb9c9bd3eadb502572ab`이다. Unity 2022.3.22f1 격리 사본에서 렌더러 1,233개를 읽었다. 메인 링과 빨간 계단은 기존 리깅 편집본을 사용했다. 각 맵의 JSON은 이번 추출 오브젝트별 Unity 경로, 원본 에셋, 방 기준 변환 행렬, 메시와 삼각형 수를 기록한다. 방 기준점은 Unity 좌표로 아레나 (0,0,0), 훈련실 (0,-16,0), 계체장 (13,4.5,-42.5)이다.

정적 모델은 상세 단계 하나만 사용했다. 관중은 원본 좌석과 방향을 적용한 고정 실루엣이며 표지판과 타이머도 고정했다. 라운드 보드 글씨는 기본 폰트로 재구성했다. 도시 창문, 광택, 글러브 세부 무늬, 반사, 발광과 조명은 원본 셰이더와 차이가 있다. Udon, 메뉴, 물리 충돌, 입장 시 화면 효과, 입자, 오디오, 네트워크와 실시간 영상은 포함하지 않는다. 게임별 설치와 캐릭터 테스트는 아직 진행하지 않았다.

## 검증과 재생성

Blender 5.1.1에서 편집본과 GLB를 다시 열어 오브젝트별 삼각형 수와 경계를 비교했다. 최대 경계 차이는 0.002mm 미만이다. 심판석의 뒤집힌 면과 단상 하부 겹침을 수정했다. 심판석·러닝머신·단상의 표본 검사에서 정점 분리와 내부 접촉면은 원래 모서리와 부품 경계를 유지하려고 남겼다. 모든 면의 충돌을 검사한 것은 아니다.

저장소 루트에서 마지막 명령만 실행하면 원본 Unity 프로젝트 없이 검증할 수 있다. 첫 두 명령은 작업 사본과 결과물을 갱신하므로 직접 편집한 결과는 따로 보관한다. Unity 원본이 이 저장소와 같은 상위 폴더의 SkylineBoxing이어야 한다. Common/Tools/StudioReader.cs는 격리 사본에서만 실행한다.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
./Common/Tools/capture_maps.ps1
& $blender --background --factory-startup --python-exit-code 1 -P Common/Tools/build_maps.py
& $blender --background --factory-startup --python-exit-code 1 -P Common/Tools/verify_maps.py
```
