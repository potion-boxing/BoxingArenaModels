# Skyline Boxing for Koikatsu Sunshine Studio

**Live feed · Ctrl + Shift** — Enable Live feed in Arena with the B panel. Hold W/A/S/D to pan, arrows to orbit and tilt, Page Up/Down to zoom in/out. Home restores the Side shot. Manual movement switches Auto to Custom. Choose Auto to resume automatic cuts. The panel can be hidden.

**중계 카메라 · Ctrl + Shift** — 아레나에서 B로 패널을 열고 Live feed를 켜세요. WASD로 상하좌우 이동, 방향키로 회전과 기울기, Page Up/Down으로 확대·축소, Home으로 Side 구도를 복원합니다. 조작하면 Custom으로 전환됩니다. 자동 전환을 재개하려면 Auto를 선택하세요. 패널을 숨겨도 조작할 수 있습니다.

**Compatibility build · 호환성 테스트판**

Install only in the Sunshine directory containing CharaStudio.exe. Use BepInEx 5 and the KKS edition of BepisPlugins (Sideloader). Close Studio and back up any existing Skyline files outside the game. Extract SkylineBoxing-KKS-Studio-1.6.2.zip beside CharaStudio.exe, leaving the zipmod intact. Never install the KK and KKS versions together in one game folder.

선샤인 CharaStudio.exe 폴더에 BepInEx 5와 KKS용 BepisPlugins(Sideloader)가 필요합니다. 스튜디오를 종료하고 기존 Skyline 파일은 게임 밖에 백업하세요. ZIP만 실행 파일 옆에 풀고 mods 안의 zipmod는 압축 상태로 둡니다. 원작용과 선샤인용을 같은 게임에 중복 설치하지 마세요.

Select Skyline Boxing in the Studio map list. Hold Ctrl + Shift and press R for ropes, L for lighting, B for broadcast, minus/equal to resize or 9 to reset scale. The ZIP includes the full multilingual control guide.

**Hold bend** freezes automatic contact on the selected ring. **Release bend** removes it and keeps manual edits. **Save ring pose** saves the visible bend even during live contact, one preset per ring and mode. **Load ring pose** restores saved contact as held.

**Hold bend**로 선택한 링의 자동 휘어짐을 고정하면 캐릭터를 옮겨도 유지됩니다. **Release bend**로 풀어도 수동 편집은 남습니다. **Save ring pose**는 고정하지 않아도 현재 휘어짐을 링과 모드별로 한 개씩 저장합니다. **Load ring pose**로 불러오면 저장된 자동 휘어짐이 고정됩니다.

## Build and check

Run PowerShell 7 at the repository root with Python 3, NumPy, a checkout of [Sunshine Modding Tools](https://github.com/IllusionMods/KoikatsuSunshineModdingTools) and BepInEx 5. Use the Unity 2019.4.9f1 executable for both editor arguments for a native build. To build the compatibility edition set only `-UnityExe` to Unity 5.6.2f1. Both paths compile all four modules against 2019.4.9 and preserve the KK control scheme.

```powershell
./Games/Koikatsu/Tools/Native/build.ps1 -UnityExe $bundleEditor -SunshineEditor $unity2019 -ModdingTools $kksTools -BepInEx $bepDll -Verify
./Games/KoikatsuSunshine/Tools/verify_reference.ps1 -Reference $kksReference -BepInEx $bepDll -Project .work/kks/Native562
```

For native builds use `.work/kks/Native2019` in the second command. Use Assembly-CSharp.dll from IllusionLibs.KoikatsuSunshine.Assembly-CSharp 2021.9.17 as the reference. The standalone player uses mock actors. Test real character contact, camera control, screen playback and scene reload in CharaStudio separately.

<!-- package notes -->
### Sunshine compatibility

The compatibility package uses the Sunshine map components with Unity 5.6.2 scene bundles and plugins compiled against Unity 2019.4.9. Check all three maps in Sunshine before saving a scene. Report missing maps, shader errors or input issues with BepInEx/LogOutput.log.

이 호환성 패키지는 선샤인 맵 구성 요소를 사용해 Unity 5.6.2에서 맵을 만들고 2019.4.9 API로 DLL을 컴파일했습니다. 실제 선샤인에서 세 맵을 확인한 후 장면을 저장하세요. 문제가 있으면 BepInEx/LogOutput.log를 확인하세요.
