# Skyline Boards · GPose experiment

## Material feed test build

In diagnostic build 1.2.2.2, logging starts on load. Reproduce the problem for at least 15 seconds in GPose, open Settings to check the preview, then exit GPose. Type `/skyboard log` to see the location of `SkylineBoards.log`. Share that file and note whether the character appeared in the preview. If file access failed, check the Dalamud log for Skyline Boards entries. Keep only one plugin copy enabled.

Progress counters accumulate since plugin load. A capture is a viewport wrapper with automatic updates. Copies count GPU submissions, not confirmed visibility. The log contains status and numeric metadata only, rotates at 512 KiB and retains one previous file.

This build changes **automatic** GPose broadcast only. It updates the existing 768 × 432 diffuse texture on the eight Arena panels at up to 24 fps. The game draws the panel meshes with scene depth and lighting. A screen visible in the camera may show an earlier frame inside the feed. Manual F8 placement still uses an overlay.

Use the Housing 0.3.3 Arena PMP and a single Level Checker Replica. Enable Automatic GPose broadcast, enter GPose and move an actor across a screen. Check for `Live material` in settings. Exit GPose and confirm the original screen returns. If the target is missing or read-only, the plugin leaves the still in place. Send the exact status and a screenshot. The public repository instructions below install the stable version until a test update is published.

Run `dotnet run --project Test/Gpu -c Release -p:DalamudLibPath=PATH_TO_SDK` from the Boards directory on Windows for the Direct3D 11 WARP depth and restoration test.

Skyline Boards is required for the supported Housing setup. This Dalamud API 15 plugin displays the current game viewport on up to eight panels. It captures a centered 16:9 crop before drawing Dalamud. Game HUD elements may appear. Hide the game HUD for clean shots. It does not create another camera, edit the PMP, or write screenshots to disk.

1. Open `/xlsettings` → Experimental → Custom Plugin Repositories. Paste `https://potion-boxing.github.io/BoxingArenaModels/dalamud/repo.json`, click **+**, enable the repository and save. In `/xlplugins`, find **Skyline Boards** and install it. Developer Mode is optional. If you registered the DLL under Dev Plugin Locations, disable and remove that registration before switching. Install the map PMPs separately in Penumbra. Enable Brio for rope contact.
2. Enable the Housing Arena PMP in Penumbra. Load one Level Checker Replica (0756) and enter GPose. No commands or F8 are needed for automatic operation. Use the settings gear to toggle Automatic GPose broadcast. It defaults to on and remembers the choice.
3. Move the camera. Front-facing panels follow the view. The settings window shows the projected count. If it keeps waiting, check the collection, remove duplicate arenas, reload the furnishing, and check that the model is visible. The plugin looks for a loaded Skyline Housing model in the scene, including up to eight nested levels. With settings open, compare the Skyline feed preview with the boards. A static empty ring is a bundled still, not proof that the live overlay is running. For screenshots use a capture method that includes Dalamud.
4. With automatic broadcast enabled, opening settings keeps a live preview even without a match. For manual overlay placement, lock your camera, click Place live board and press F8 over each inside corner clockwise from top left. Repeat per panel. Resume automatic placement clears manual panels. Closing settings without an arena stops automatic capture. Only the current game view is available. In-game testing is pending.

## GPose ropes and scale

Select Rope pose → Auto contact in the Arena or Training PMP and reload. Brio V3 supplies human pose samples. The settings gear shows loading, actor and contact counts. Stage scale applies to Arena, Training and Weigh-In. Exit GPose to restore scale. See the main installation guide for troubleshooting.

## Optional manual fallback

1. Enter GPose, frame the scene and keep the camera fixed. Run /skyboard setup. Hover over the inside corners of one screen and tap F8 at each in order, top left, top right, bottom right, bottom left. Repeat setup for other screens.
2. Run /skyboard live to mirror the current view. Only characters and props visible in the crop appear. For a different angle, first compose a close shot and run /skyboard still. Wait a moment, move the camera to the final angle, then mark the panel with setup.
3. Use /skyboard hide to release the capture and keep the corners. Use /skyboard off to clear everything before reframing. Use /skyboard auto to return to the saved setting. Leaving GPose also clears the overlay. Disable the plugin and remove its dev entry to uninstall.

This overlay draws over foreground objects. Keep the panels unobstructed. Use a capture method that includes Dalamud overlays. In-game verification is pending.

## 한국어

`/xlsettings` → Experimental → Custom Plugin Repositories에 `https://potion-boxing.github.io/BoxingArenaModels/dalamud/repo.json`을 붙여 넣고 **+**를 누르세요. 저장소를 활성화하고 저장한 뒤 `/xlplugins`에서 **Skyline Boards**를 검색해 설치하세요. 개발자 모드는 필요 없습니다. 기존에 Dev Plugin Locations로 설치했다면 해당 플러그인을 끄고 기존 DLL 등록을 해제한 뒤 전환하세요. 맵 PMP는 Penumbra에서 따로 설치하세요.

Penumbra에서 Housing Arena를 활성화하고 Level Checker Replica(0756)를 하나만 불러온 뒤 GPose에 진입하세요. 기본 자동 모드에서는 명령어나 F8 없이 카메라를 따라 최대 8면에 표시됩니다. Dalamud 플러그인 설정의 Automatic GPose broadcast로 켜고 끌 수 있습니다. 설정이 열려 있으면 맵 감지 대기 중에도 미리보기가 유지됩니다. GPose 종료 시 캡처가 끝납니다.

감지 대기가 계속되면 해당 컬렉션과 아레나 중복을 확인하고 가구를 다시 불러오세요. 실제 클라이언트에서 자동 감지는 검증 전입니다. 최대 8단계까지 중첩된 가구를 찾습니다. 설정창에서 Skyline feed preview와 전광판을 비교하세요. 빈 링이 고정되어 보이면 기본 정지 이미지일 수 있습니다. 스크린샷에는 Dalamud 오버레이가 포함되어야 합니다.

명령어 없이 수동 배치하려면 설정의 Place live board를 누르고 아래 순서로 F8을 누르세요. Resume automatic placement로 자동 배치에 복귀합니다.

수동 모드에서만 GPose에서 카메라를 고정하고 /skyboard setup 입력 후 전광판 안쪽 좌상단 → 우상단 → 우하단 → 좌하단 순서로 마우스를 올려 F8을 각각 누르세요. 여러 면은 setup을 반복하세요. /skyboard live는 현재 화면 중앙 16:9 영역을 비춥니다. 다른 각도 사진은 먼저 /skyboard still로 잡고 잠시 후 촬영 구도로 이동해 setup을 실행하세요. /skyboard hide는 화면만 끄고 /skyboard off는 위치까지 지웁니다. /skyboard auto로 자동 설정에 복귀합니다.

테스트 빌드의 자동 중계는 전광판의 원본 텍스처에 현재 화면을 복사합니다. GPose에서 설정에 `Live material`이 표시되는지, 캐릭터가 화면 앞을 지날 때 가림이 유지되는지, 종료 후 원본이 복원되는지 확인하세요. 수동 F8 배치는 기존 오버레이 방식이라 앞에 있는 물체를 덮을 수 있습니다. 독립 카메라는 없으며 게임 UI가 찍힐 수 있습니다.
