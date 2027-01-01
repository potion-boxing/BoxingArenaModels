# Skyline Boxing · FFXIV Housing 0.3.3

**Required for the supported installation — Penumbra, Dalamud API 15 and the included Skyline Boards 1.2.2.**

For automatic contact also enable Brio with Brio.GetAllActors.V3. Disable the old Skyline Live plugin and weapon PMPs before switching. Keep old files outside the game for rollback. Use one instance of each furnishing. Housing uses different objects from the legacy GPose weapon props. Saved weapon scenes are not converted.

Open `/xlsettings` → Experimental → Custom Plugin Repositories. Paste `https://potion-boxing.github.io/BoxingArenaModels/dalamud/repo.json`, click **+**, enable the repository and save. In `/xlplugins`, find **Skyline Boards** and install it. Developer Mode is optional. If you registered the DLL under Dev Plugin Locations, disable and remove that registration before switching. Install the map PMPs separately in Penumbra.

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

## GPose controls

- **Ropes** · In Penumbra choose Rope pose → Auto contact on Arena or Training. Reload the furnishing, enter GPose and move a Brio human actor against a rope. No chat command is needed. Check the Skyline Boards settings for actor and contact counts. Training uses both rings. Only **Straight** and other fixed presets include permanent rope geometry. Auto contact replaces it with temporary segments, so ropes can disappear outside GPose or if loading fails. Switch back to Straight and reload to recover.
- **Stage scale** · During GPose open the Skyline Boards settings gear. The 0.1–20× multiplier applies to all detected Skyline rooms around their own origins. Reset scale restores the initial size. Leaving GPose clears temporary ropes and scale. This does not change collision, actor size or saved furniture.
- **Screens** · Automatic GPose broadcast controls the Arena overlay independently from ropes and scale. Only the current game view is mirrored.
- **Check before using** · Client verification is pending. Test with a single furnishing first. If you see “Check Brio V3”, enable compatible Brio. If segments fail to load, confirm that the Housing collection resolves the private skyrod models and reload the furnishing. Avoid duplicate copies of a room.

Arena includes 6 rope poses, 5 lighting looks, Ring only for a darker audience, and 8 screens. Skyline Boards mirrors the current GPose view on Arena only. Without the overlay the PMP can still load and display stills. Screens defaults to Ringside. Try Overhead for a top view or Off to show the original boards. The stills show the empty ring. Lighting uses textures and does not illuminate characters. Training has 13 rope poses for its two rings. Weigh-In is static.

Optional custom still: keep screen.py next to the Housing Arena PMP in its own extracted folder. With Python 3 and Pillow installed, run `python screen.py photo.png Arena-Custom.pmp`. Import the resulting PMP in place of Housing Arena and select Screens → Custom. Keep the original for rollback.

**Arena 0.3.3** replaces the two canvas prints with solid lettering. Update both the Arena PMP and the Boards DLL/JSON, then reload the furnishing. During GPose the settings gear shows the live crop even while waiting for 0756. If detection fails, choose Place live board and tap F8 over each corner clockwise from top left. Keep the camera still. Capture with Dalamud visible. In-game verification pending.

## 한국어

**필수 설치 항목은 Penumbra, Dalamud API 15, 동봉된 Skyline Boards 1.2.2입니다.**

자동 접촉에는 Brio.GetAllActors.V3를 지원하는 Brio도 필요합니다. 기존 GPose 무기형 PMP와 Skyline Live는 끄고 복구용으로 보관하세요. 기존 무기 소품이 하우징 가구로 자동 변환되지는 않습니다.

`/xlsettings` → Experimental → Custom Plugin Repositories에 `https://potion-boxing.github.io/BoxingArenaModels/dalamud/repo.json`을 붙여 넣고 **+**를 누르세요. 저장소를 활성화하고 저장한 뒤 `/xlplugins`에서 **Skyline Boards**를 검색해 설치하세요. 개발자 모드는 필요 없습니다. 기존에 Dev Plugin Locations로 설치했다면 해당 플러그인을 끄고 기존 DLL 등록을 해제한 뒤 전환하세요. 맵 PMP는 Penumbra에서 따로 설치하세요.

그다음 위 표에서 원하는 맵의 PMP만 Penumbra로 가져오세요. 기존 Housing Test 0756과 Punching Bag 등 같은 가구를 교체하는 모드는 먼저 꺼 주세요. 하우징에 적용되는 컬렉션에서 활성화한 뒤 해당 가구를 배치하거나 다시 불러오세요. 같은 가구가 여러 개라면 전부 바뀔 수 있습니다. 원상 복구하려면 모드를 끄고 방에 다시 들어가세요.

### GPose 조작법

- **자동 접촉** · Penumbra에서 아레나 또는 훈련장의 Rope pose → Auto contact를 선택하고 가구를 다시 불러오세요. GPose에서 Brio 인물 캐릭터를 로프에 밀착하면 자동으로 계산합니다. 훈련장은 양쪽 링을 지원합니다. 플러그인 설정에서 Actors와 contacts를 확인하세요.
- **로프가 안 보일 때** · 기본값은 Straight입니다. Auto contact는 고정 로프를 제거하므로 GPose 밖이거나 임시 로프 생성에 실패하면 로프가 보이지 않을 수 있습니다. Straight로 되돌린 뒤 가구를 다시 불러오세요.
- **크기** · GPose에서 Skyline Boards 설정의 Stage scale을 조절하세요. 중복 없이 배치한 세 맵에 각각의 원점 기준으로 0.1~20배가 적용됩니다. Reset scale 또는 GPose 종료로 복원합니다. 캐릭터와 실제 가구 충돌 범위에는 영향이 없습니다.
- **중계** · Automatic GPose broadcast는 로프와 크기 조절에 영향을 주지 않습니다. 게임 내 검증 전이므로 가구를 한 개씩 먼저 테스트하세요.

아레나는 로프 6종, 조명 연출 5종, 관중석 암전과 전광판 8면을 지원합니다. Screens 기본값은 Ringside이며 Overhead는 위에서 본 화면입니다. 아레나 한 개를 불러오고 GPose에서 전광판을 바라보세요. 명령어 없이 현재 게임 화면이 표시되며 설정에서 감지된 면 수를 확인할 수 있습니다. 독립 카메라와 깊이 가림은 지원하지 않습니다. 플러그인이 없어도 맵은 로드될 수 있지만 전광판에는 정지 이미지만 표시됩니다. 조명은 텍스처 효과입니다. 훈련장은 로프 13종, 계체장은 고정형입니다. 옵션을 바꾸면 가구를 다시 불러오세요.

**0.3.3** 링 바닥 글자를 모델로 만들었습니다. 아레나 PMP와 Boards DLL 및 JSON을 함께 교체하고 가구를 다시 불러오세요. GPose에서 설정을 열면 감지 대기 중에도 중계 화면을 확인할 수 있습니다. 자동 배치가 안 되면 카메라를 고정하고 Place live board를 누른 뒤 전광판 왼쪽 위부터 시계 방향으로 모서리마다 F8을 누르세요. Dalamud가 보이는 방식으로 캡처하세요. 게임 내 검증 전입니다.
