# FF14 독립 중계 카메라 실험

## 확인한 범위

GPose 0.4.0 설치 ZIP에 들어 있는 아레나 PMP에서 모델과 재질을 다시 읽었다. 별도 GPU 렌더러에서 링 옆 카메라로 찍은 영상을 768×432 텍스처에 기록하고 전광판 여덟 면이 같은 텍스처를 읽게 했다. 중계용 카메라에서는 전광판 덧판을 제외해 화면이 반복되지 않는다.

일반 아레나와 관중석 암전 상태 모두 다음 검사를 통과했다.

- 주 카메라를 고정하고 중계 카메라를 반대쪽으로 옮기면 화면 내용이 바뀐다.
- 초록색 표식을 60프레임 동안 옮긴 다음 중계 장면에서만 표식을 반대편으로 움직이면 여덟 면 모두 새 위치를 표시한다.
- 중계를 끄면 같은 주 카메라에서 원래 전광판과 픽셀 단위로 일치한다.

표식은 테스트용 도형이다. 게임 캐릭터와 GPose의 효과는 포함되지 않는다. 출력 속도는 외부 렌더러에서 측정한 값으로 게임 성능을 예측하는 데 쓸 수 없다.

## 게임 안에서 필요한 기능

1. 플레이어 카메라를 바꾸지 않고 캐릭터와 소품을 포함한 두 번째 장면을 그려야 한다. 확인한 [Brio VirtualCameraManager](https://github.com/Etheirys/Brio/blob/0faec96b85cf41664955d19f9a24e8af6e02983d/Brio/Game/Camera/VirtualCameraManager.cs)는 현재 카메라를 비활성화하고 다른 카메라를 활성화한다.
2. 두 번째 장면의 GPU 텍스처를 아레나의 screens 재질에 연결해야 한다. [Penumbra 임시 모드 API](https://github.com/Ottermandias/Penumbra.Api/blob/77b5b82ea5f9adbb1ca9d497a4d5050d0ad8ff62/Api/Temporary.cs)는 파일 경로를 매핑한다. [Dalamud ITextureProvider](https://dalamud.dev/api/Dalamud.Plugin.Services/Interfaces/ITextureProvider/)에서 제공하는 ImGui 뷰포트 캡처는 별도 시점의 장면을 만들지 않는다.

조사한 공개 인터페이스에서는 두 조건을 충족하는 경로를 찾지 못했다. FF14 클라이언트에서 실행한 실험은 없으며 설치 ZIP의 Screens 옵션은 기존 정지 이미지 방식이다. 소품 미표시 문제도 별도로 남아 있다.

## 재현

Python 3.13, NumPy, Pillow, ModernGL 5.12.0, OpenGL 3.3 이상이 필요하다. 저장소 루트에서 다음 명령을 실행한다. 사전 생성된 GPose 0.4.0 ZIP의 실제 경로를 사용한다.

```powershell
$zip = 'Games/FFXIV/Builds/SkylineBoxing-FFXIV-GPose.zip'
python -B Games/FFXIV/Tools/check_feed.py $zip --capture Games/FFXIV/Builds/feed.png
python -B Games/FFXIV/Tools/check_feed.py $zip --dim --capture Games/FFXIV/Builds/feed-dim.png
```

위쪽은 중계 카메라 원본이고 아래쪽은 주 카메라에서 본 전광판이다. 두 검사는 게임 파일이나 PMP를 변경하지 않는다.
