# Legacy keyboard plug-in for Koikatsu Studio

For the native map list see [Studio maps 1.3.0](README.md).

**Experimental build 0.1.0** for the original Windows CharaStudio with BepInEx 5. The loader was compiled against Unity 5.6.2f1 and BepInEx 5.4.23.2. All three sets were rendered in an isolated Unity 2022.3 editor test. CharaStudio itself, keyboard shortcuts in game, character scale and Sunshine compatibility are unverified.

## First shot

1. Close Studio. If BepInEx 5 is already installed, extract the ZIP to a temporary directory and copy only the `SkylineBoxing` folder from `BepInEx/plugins` to your game's `BepInEx/plugins` folder. Keep the DLL and three .skymap files together. BepInEx is a separate prerequisite.
2. Start CharaStudio and open an empty scene. Switch off any existing map. Add a character at the origin.
3. Hold **Ctrl + Shift** and press **1** on the top row. The ring canvas should meet the character’s feet. Use Studio's usual camera and lighting controls.

This is a BepInEx plug-in. Leave the ZIP out of the mods folder. The sets are loaded with shortcuts and have no entry in Studio’s map list. After reopening a saved scene, load the set again. Ropes are fixed in this version.

## Controls

Hold **Ctrl + Shift** for every key below. Only the scenery moves.

| Key | Action |
|---|---|
| 1 | Arena, centered on the main ring |
| 2 | Training room, centered on the western practice ring |
| 3 | Weigh-in, centered on the podium |
| 4 | Show or hide the Arena crowd |
| 5 / 6 | Toggle the ceiling / walls |
| 7 | Switch between the shooting position and the room origin |
| 8 | Switch between 1× and 10× scale |
| - / = | Reduce or enlarge the set by a factor of 1.1 |
| 9 | Reset scale and shooting position |
| 0 | Unload the set |

If nothing appears, check `BepInEx/LogOutput.log` for Skyline Boxing messages and make sure Studio has focus. To remove this package, close Studio and remove only its `BepInEx/plugins/SkylineBoxing` folder.

## 한국어

원작 코이카츠 스튜디오와 BepInEx 5가 필요해요. 스튜디오를 종료한 뒤 압축을 풀고 `BepInEx/plugins/SkylineBoxing` 폴더를 게임의 같은 위치에 복사하세요. 빈 씬에서 기존 맵을 끄고 캐릭터를 원점에 놓으세요. 숫자패드 대신 키보드 윗줄 숫자를 사용해요.

**Ctrl + Shift**를 누른 채 **1**은 아레나, **2**는 훈련실, **3**은 계체장을 열어요. **4**는 관중, **5**는 천장, **6**은 벽을 켜고 꺼요. **7**은 촬영 위치와 방 원점을 전환하고 **8**은 1배와 10배를 전환해요. **- / =**로 배율을 조절하고 **9**로 크기와 위치를 초기화하세요. **0**은 맵을 내립니다.

스튜디오의 맵 목록에 등록되지 않으므로 저장한 씬을 다시 열면 단축키로 맵을 다시 불러오세요. 로프는 고정 상태예요. 실제 게임에서의 작동과 캐릭터 비율은 아직 확인하지 못했습니다.

## Use

Keep the embedded creator information intact. You can sell finished images and videos without a credit. Keep original and modified files private, including the plug-in and map data. See the accompanying SkylineBoxing-LICENSE.txt or the repository LICENSE.
