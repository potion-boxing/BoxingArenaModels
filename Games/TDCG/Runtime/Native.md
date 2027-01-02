# XP5 Native DX9 test patch for Live Studio 1.2.2

**Patch only.** Close XP5. Back up the existing Skyline Native d3d9.dll and SkylineContact.ini outside the game folder. Replace only d3d9.dll beside ObsDX9.exe. Keep the existing Standard or Tall maps and CustomCamera files. Do not install this patch over ReShade. The full installation notes below describe the base release.

Hold **Ctrl + Shift** for these keys in the live Arena or Training room.

- **H** holds the current automatic rope deflection. Move the character away. Press H again to release. If the ropes are straight there is no contact to hold.
- **1 / 2 / 3** selects a slot. **F5** saves the visible automatic deflection and manual edits without changing live mode. **O** restores a saved bend and holds it. H releases only the automatic bend. Backspace clears both. Z undoes the last edit.
- Use a spare slot. Old poses still load. Slots saved with held contact require this build. To revert, restore the backed-up DLL and INI.

**한국어** 게임을 끄고 기존 자체 DX9판의 d3d9.dll과 SkylineContact.ini를 게임 폴더 밖에 백업하세요. ObsDX9.exe 옆 d3d9.dll만 교체합니다. 단신·장신 공용이며 기존 TAH와 CustomCamera 파일은 유지합니다. ReShade판에는 설치하지 마세요.

라이브 아레나와 훈련장에서 Ctrl + Shift를 누른 채 H로 자동 접촉 모양을 고정하거나 해제합니다. 1/2/3으로 빈 슬롯을 선택하고 F5로 현재 모양을 저장하세요. O로 불러오면 저장한 자동 변형이 고정됩니다. Backspace는 수동 변형까지 지웁니다. 이전 버전으로 돌아갈 때 DLL과 INI를 모두 복원하세요.

## Base release reference

Choose one ZIP. Standard has a 130 cm top rope and Tall has a 160 cm top rope. Native DX9 includes the maps and a dedicated d3d9.dll. CustomCamera is optional and supplied separately. No ReShade, effect packs or SkylineContact.addon32 are needed.

1. Close XP5. Back up your previous Skyline TAHs (including ArenaNight), SkylineContact.addon32 and any ReShade d3d9.dll outside the game folder. Keep your presets. If another mod requires the d3d9.dll filename, do not overwrite it.
2. Copy the 20 SkylineBoxing_*.tah files from arcs into the game’s arcs folder. Keep all unrelated files. Place only this ZIP’s d3d9.dll next to ObsDX9.exe. Never copy it to Windows or System32. Keep the original d3dx9_32.dll, D3DX9_43.dll, CustomCamera files and .fx files unchanged.
3. Launch XP5 normally. No Home overlay is expected. Check SkylineContact.log for mode=direct-state and Native DX9 device ready. Open Arena, Training or Weigh-In. Use the main Arena for automatic contact and screens.
4. To revert, close XP5, remove only this package’s files and restore your backups. Native slots use SkylineContact.ini. ReShade presets remain separate.

## 한국어 설치

단신용 Standard(최상단 로프 130cm) 또는 장신용 Tall(160cm) 중 하나만 설치하세요. 자체 DX9판은 ReShade가 필요 없습니다. CustomCamera는 선택 사항이며 별도입니다.

1. 게임을 종료하고 기존 Skyline TAH(ArenaNight 포함), SkylineContact.addon32, ReShade의 d3d9.dll을 게임 폴더 밖으로 백업하세요. 다른 모드가 d3d9.dll을 사용한다면 덮어쓰지 마세요.
2. arcs 안의 SkylineBoxing_*.tah 20개만 게임의 arcs에 복사하고 동봉된 d3d9.dll을 ObsDX9.exe 옆에 두세요. 기존 d3dx9_32.dll, D3DX9_43.dll, CustomCamera 파일과 .fx는 그대로 두세요.
3. 실행 후 Home 메뉴 없이 기본 아레나에서 Ctrl+F10으로 자동 접촉, Ctrl+F11로 전광판을 전환합니다. 초기값은 접촉 켜짐, 전광판 꺼짐입니다. 고정 포즈 맵은 로프가 움직이지 않습니다.
4. 복구하려면 게임 종료 후 이 패키지의 파일만 빼고 백업을 복원하세요. 슬롯은 SkylineContact.ini에 별도로 저장됩니다.

## Controls

Ctrl + F10 toggles automatic contact (starts on). Ctrl + F11 toggles the arena screens (starts off). Static pose variants are fixed. Hold Ctrl + Shift for the following keys.

- Left drag or Space + mouse over a rope. F toggles Free. Z undoes or redoes. Backspace clears manual poses.
- 1/2/3 select a slot. F5 saves and O loads. Minus/equals change scale, 8 switches 1x/10x, 9 resets scale.
- L cycles lighting. T cycles spotlight mode. J/K adjust radius and U/I strength. B cycles blackout, E entrance lights. 0 resets manual edits, scale and lights.
- WASD pans the feed, arrows rotate, Page Up/Down zoom. Home resets. G wide, C corner, R orbit, V freeze viewpoint, Q resolution, P frame rate.

## Limits

CustomCamera worked in a user test. The game and its resources now use the same original device. This build uses device-specific dispatch for the primary D3D9 device. Other runtimes may behave differently. Extra swap chains and D3D9Ex are unsupported. Unsupported or culled geometry may be missing from the feed. No ReShade effects or screenshot shortcuts are provided.
