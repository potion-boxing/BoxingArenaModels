# Skyline Boards · GPose experiment

This optional Dalamud API 15 plugin displays the current game viewport over up to eight manually marked panels. It captures a centered 16:9 crop before drawing Dalamud. Game HUD elements may appear. Hide the game HUD for clean shots. It does not create another camera, edit the PMP, or write screenshots to disk.

1. Extract to a permanent folder. In Dalamud Settings → Experimental → Dev Plugin Locations, add SkylineBoards.dll. Keep SkylineBoards.json beside it. Enable Skyline Boards in the plugin installer. No Skyline Live or Brio dependency.
2. Enter GPose, frame the scene and keep the camera fixed. Run /skyboard setup. Hover over the inside corners of one screen and tap F8 at each in order, top left, top right, bottom right, bottom left. Repeat setup for other screens.
3. Run /skyboard live to mirror the current view. Only characters and props visible in the crop appear. For a different angle, first compose a close shot and run /skyboard still. Wait a moment, move the camera to the final angle, then mark the panel with setup.
4. Use /skyboard hide to release the capture and keep the corners. Use /skyboard off to clear everything before reframing. Leaving GPose also clears the overlay. Disable the plugin and remove its dev entry to uninstall.

This overlay draws over foreground objects. Keep the panels unobstructed. Use a capture method that includes Dalamud overlays. In-game verification is pending.

## 한국어

압축을 풀고 Dalamud API 15 설정 → Experimental → Dev Plugin Locations에 SkylineBoards.dll을 추가하세요. JSON은 옆에 두고 플러그인 목록에서 Skyline Boards를 켜세요.

GPose에서 카메라를 고정하고 /skyboard setup 입력 후 전광판 안쪽 좌상단 → 우상단 → 우하단 → 좌하단 순서로 마우스를 올려 F8을 각각 누르세요. 여러 면은 setup을 반복하세요. /skyboard live는 현재 화면 중앙 16:9 영역을 비춥니다. 다른 각도 사진은 먼저 /skyboard still로 잡고 잠시 후 촬영 구도로 이동해 setup을 실행하세요. /skyboard hide는 화면만 끄고 /skyboard off는 위치까지 지웁니다.

독립 카메라나 맵 재질 교체 기능은 없습니다. 앞을 가리는 물체 위에도 표시되므로 전광판이 잘 보이는 구도에서 사용하세요. 게임 UI가 찍힐 수 있으며 Dalamud 오버레이가 포함되는 방식으로 캡처해야 합니다.
