# XP5 Live · Arena camera

## English

This optional test build needs **Skyline Boxing XP5 1.1.0 Standard Live or Tall Live** and 32-bit ReShade with full add-on support for Direct3D 9. Close XP5 and back up your original `SkylineContact.addon32` outside the game folder. Put the replacement next to `d3d9.dll`. Keep the existing Live backgrounds.

Choose Arena or Arena Night. **Ctrl + F11** switches the eight screens between their signs and one fixed side camera. **Ctrl + F10** controls rope contact independently. To revert, close XP5 and restore the original add-on. Training, Weigh-In and the 17 static rope poses do not carry the live feed.

The 640 × 360 camera redraws submitted geometry one frame behind, without overlays or recursive screens. XP5 may omit off-camera geometry. Character shaders with a different camera transform can leave parts or entire figures out of the feed. Check `feed=1` and `actors=` in ReShade's log. The latter counts matching draws, not people. The independent camera has been tested on a Direct3D 9 test device. XP5 gameplay still needs confirmation.

## 한국어

**XP5 1.1.0 Standard Live 또는 Tall Live**와 Direct3D 9용 32비트 ReShade 전체 애드온 지원판이 필요합니다. 게임을 종료하고 기존 `SkylineContact.addon32`를 게임 폴더 밖에 백업한 뒤, 새 파일을 `d3d9.dll` 옆에 넣습니다. 기존 Live 배경은 그대로 사용합니다.

일반 또는 암전 아레나에서 **Ctrl + F11**을 누르면 전광판 8면에 같은 링 측면 시점이 표시됩니다. 다시 누르면 원래 간판으로 돌아갑니다. **Ctrl + F10**은 로프 자동 접촉을 별도로 전환합니다. 복구하려면 게임을 종료하고 백업한 애드온을 되돌립니다. 훈련실, 계체장과 고정 포즈 17종은 중계를 지원하지 않습니다.

카메라는 게임이 그리도록 제출한 장면을 640 × 360으로 다시 렌더링합니다. 전광판에는 한 프레임 전 영상이 표시되며 조작창이나 전광판 속 반복 화면은 제외됩니다. 게임이 시야 밖 물체를 그리기 전에 제외하거나 캐릭터 셰이더의 변환 행렬이 다르면 인물이나 의상 일부가 빠질 수 있습니다. ReShade 로그의 `feed=1`은 중계가 켜진 상태이며 `actors`는 다시 그린 캐릭터 관련 그리기 호출 수입니다. 독립 D3D9 환경에서 검증했으며 XP5 실게임 검증은 남아 있습니다.
