# Skyline Boxing · FFXIV Housing 0.2.3

**Required for the supported installation — Penumbra, Dalamud API 15 and the included Skyline Boards 1.1.0.**

Extract the entire ZIP to a permanent folder. In Dalamud Settings → Experimental → Dev Plugin Locations, add `Boards/SkylineBoards.dll`. Keep the JSON beside it. Enable Skyline Boards in the plugin installer. If upgrading, disable the old plugin and replace its files together. Keep only one registration.

Then import the PMP for your room in Penumbra. To verify automatic broadcast, load one Arena and enter GPose with a panel in view. Check the Skyline Boards settings gear for a projected count above zero. No command or F8 is needed. See [Boards guide](Boards/README.md) for troubleshooting.

| Room | Furnishing to place | Item | Model |
| --- | --- | --- | --- |
| Arena | Level Checker Replica | 24504 | 0756 |
| Training | Fat Cat Bank | 24506 | 0758 |
| Weigh-In | Tree Slice Tower | 24507 | 0759 |

1. Disable Housing Test 0756, Punching Bag and other replacements for the same furnishing. The older GPose weapon PMPs and Skyline Live are unnecessary here.
2. Import the matching Housing PMP. Enable it in the collection used for housing. Place the furnishing or reload an existing one. Every instance of that furnishing in the collection may change.
3. Step back to see the room. The mat or podium is at the furnishing origin. After changing an option, reload the furnishing or re-enter the room.
4. To revert, disable the PMP, restore previous replacements and reload the room.

Arena includes 6 rope poses, 5 lighting looks, Ring only for a darker audience, and 8 screens. Skyline Boards mirrors the current GPose view on Arena only. Without the overlay the PMP can still load and display stills. Screens defaults to Ringside. Try Overhead for a top view or Off to show the original boards. The stills show the empty ring. Lighting uses textures and does not illuminate characters. Training has 13 rope poses for its two rings. Weigh-In is static.

Optional custom still: keep screen.py next to the Housing Arena PMP in its own extracted folder. With Python 3 and Pillow installed, run `python screen.py photo.png Arena-Custom.pmp`. Import the resulting PMP in place of Housing Arena and select Screens → Custom. Keep the original for rollback.

**Arena 0.2.3** · Replace the previous Arena PMP and reload Level Checker Replica. Lighting now changes the lamp heads only. Long opaque beams and floor patches have been removed. Add GPose lights to illuminate the ring and actors. The overlay has no independent camera or depth occlusion. In-game verification is pending.

## 한국어

**필수 설치 항목은 Penumbra, Dalamud API 15, 동봉된 Skyline Boards 1.1.0입니다.**

ZIP 전체를 계속 사용할 폴더에 풀고 Dalamud 설정 → Experimental → Dev Plugin Locations에 `Boards/SkylineBoards.dll`을 등록하세요. JSON을 같은 폴더에 두고 플러그인 목록에서 활성화하세요. 업데이트할 때는 이전 플러그인을 끄고 DLL과 JSON을 함께 교체하세요. 중복 등록하지 마세요.

그다음 위 표에서 원하는 맵의 PMP만 Penumbra로 가져오세요. 기존 Housing Test 0756과 Punching Bag 등 같은 가구를 교체하는 모드는 먼저 꺼 주세요. 하우징에 적용되는 컬렉션에서 활성화한 뒤 해당 가구를 배치하거나 다시 불러오세요. 같은 가구가 여러 개라면 전부 바뀔 수 있습니다. 원상 복구하려면 모드를 끄고 방에 다시 들어가세요.

아레나는 로프 6종, 조명 연출 5종, 관중석 암전과 전광판 8면을 지원합니다. Screens 기본값은 Ringside이며 Overhead는 위에서 본 화면입니다. 아레나 한 개를 불러오고 GPose에서 전광판을 바라보세요. 명령어 없이 현재 게임 화면이 표시되며 설정에서 감지된 면 수를 확인할 수 있습니다. 독립 카메라와 깊이 가림은 지원하지 않습니다. 플러그인이 없어도 맵은 로드될 수 있지만 전광판에는 정지 이미지만 표시됩니다. 조명은 텍스처 효과입니다. 훈련장은 로프 13종, 계체장은 고정형입니다. 옵션을 바꾸면 가구를 다시 불러오세요.

**0.2.3** · 기존 아레나 PMP를 끄고 교체한 뒤 가구를 다시 불러오세요. 검은 판으로 보이던 빛줄기와 바닥 사각형을 제거했습니다. Lighting은 등기구의 색만 바꿉니다. 인물과 링은 GPose 조명으로 비추세요. 문제가 있으면 Boards/README.md를 확인하세요. 게임 내 검증 전입니다.
