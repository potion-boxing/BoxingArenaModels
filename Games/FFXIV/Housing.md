# Skyline Boxing · FFXIV Housing 0.2.1

Extract this ZIP first. Import only the PMP for the room you want in Penumbra.

| Room | Furnishing to place | Item | Model |
| --- | --- | --- | --- |
| Arena | Level Checker Replica | 24504 | 0756 |
| Training | Fat Cat Bank | 24506 | 0758 |
| Weigh-In | Tree Slice Tower | 24507 | 0759 |

1. Disable Housing Test 0756, Punching Bag and other replacements for the same furnishing. The older GPose weapon PMPs and Skyline Live are unnecessary here.
2. Import the matching Housing PMP. Enable it in the collection used for housing. Place the furnishing or reload an existing one. Every instance of that furnishing in the collection may change.
3. Step back to see the room. The mat or podium is at the furnishing origin. After changing an option, reload the furnishing or re-enter the room.
4. To revert, disable the PMP, restore previous replacements and reload the room.

Arena includes 6 rope poses, 5 lighting looks, Ring only for a darker audience, and 8 screens sharing a still image. Screens defaults to Ringside. Try Overhead for a top view or Off to show the original boards. The stills show the empty ring. Lighting uses textures and does not illuminate characters. Training has 13 rope poses for its two rings. Weigh-In is static.

Optional custom still: keep screen.py next to the Housing Arena PMP in its own extracted folder. With Python 3 and Pillow installed, run `python screen.py photo.png Arena-Custom.pmp`. Import the resulting PMP in place of Housing Arena and select Screens → Custom. Keep the original for rollback.

**Arena 0.2.1 visibility check** · Disable the previous Arena PMP and import the new one. You can keep Training and Weigh-In from 0.2.0. Choose Lean +X, Championship and Overhead, then reload Level Checker Replica. Check for four coloured rope tiers, the mat logo, gold beams and the overhead still. Normal intentionally has no beams. Use GPose lights to brighten characters.

This revision uses a lighter crowd and scenery mesh. Game verification is pending. If something is missing, send a screenshot and Resource Logger entries filtered by the model number above while reloading.

## 한국어

ZIP을 푼 뒤 위 표에서 원하는 맵의 PMP만 Penumbra로 가져오세요. 기존 Housing Test 0756과 Punching Bag 등 같은 가구를 교체하는 모드는 먼저 꺼 주세요. 하우징에 적용되는 컬렉션에서 활성화한 뒤 해당 가구를 배치하거나 다시 불러오세요. 같은 가구가 여러 개라면 전부 바뀔 수 있습니다. 원상 복구하려면 모드를 끄고 방에 다시 들어가세요.

아레나는 로프 6종, 조명 연출 5종, 관중석 암전과 전광판 8면을 지원합니다. Screens 기본값은 Ringside이며 Overhead는 위에서 본 화면입니다. 전광판에는 빈 링의 정지 이미지가 나오며 캐릭터 실시간 중계는 지원하지 않습니다. 조명은 텍스처 효과입니다. 훈련장은 로프 13종, 계체장은 고정형입니다. 옵션을 바꾸면 가구를 다시 불러오세요.

**0.2.1 확인 방법** · 이전 Arena를 끄고 새 Arena PMP만 가져옵니다. 기존 훈련장과 계체장은 그대로 사용해도 됩니다. Lean +X, Championship, Overhead를 선택하고 가구를 다시 불러온 뒤 로프 4단, 바닥 로고, 금색 조명 효과와 전광판을 확인하세요. Normal은 빛줄기가 없는 설정입니다. 인물 조명은 GPose에서 추가하세요. 관중석과 배경을 경량화한 이번 버전은 게임 내 검증 전입니다.
