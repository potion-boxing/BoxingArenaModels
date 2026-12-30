# Skyline Live · FF14 GPose PoC

**Local test only.** Requires Dalamud API 15, Brio with GetAllActors V3 and Penumbra. This experiment uses native scene objects. Save your work first. Use a separate test collection. An incompatible game build could crash the client. The DLL has been compiled but has not run in FF14.

1. Extract the ZIP. Load `Plugin/SkylineLive.dll` as a local development plugin in Dalamud. Keep its manifest beside it.
2. Disable the prior Skyline PMP for the prop. Import and enable **only one** matching Live PMP for the collection used by Brio. Never combine the West and East replacements.
3. Enter GPose. Spawn the listed prop in Brio at uniform scale 1. The selected ring starts without ropes. Place a visible human character in the ring.
4. Run the probe. It checks the stage marker and Brio skeleton samples without spawning segments. If it reports zero rigs, check that the actor is visible and has a human skeleton. Use the start command only after a successful probe.
5. Approach a rope from inside, then step away. Run `/skyrope status` to see the segment, rig and contact counts. The working ring has 72 segments. The opposite training ring stays static.
6. Run `/skyrope off` before hiding or removing the prop, changing collections, reloading Brio or leaving GPose. Disable the Live PMP and respawn the original prop to restore the original set.

| File | Brio prop | Probe | Start |
|---|---|---|---|
| SkylineLive-Main.pmp | Gigantic Meol (9001,269,1) | `/skyrope probe main` | `/skyrope main` |
| SkylineLive-West.pmp | Il Mheg Looking Grass (9001,268,1) | `/skyrope probe west` | `/skyrope west` |
| SkylineLive-East.pmp | Il Mheg Looking Grass (9001,268,1) | `/skyrope probe east` | `/skyrope east` |

This also replaces Royal Bracelet, Green Gem and Large Ronkan Disc (9001,263–265,1) with white, blue and red rods in the selected collection. Do not enable it globally. The plugin moves its own rod props. It does not rewrite a loaded mesh. Three segments form each rope, and the ties follow the four heights. Joints approximate the body. Thick clothes, non-human rigs and deep intersections can miss. Pressure is outward only. Multiple contacts on a row share a flat section. No manual pose presets are active in this build.

## 한국어

**실게임 미검증 테스트용입니다.** 게임 버전이나 플러그인 조합에 따라 종료 오류가 발생할 수 있습니다. 먼저 작업을 저장하고 별도 촬영용 컬렉션을 사용합니다.

1. 압축을 풀고 Dalamud API 15에서 `Plugin/SkylineLive.dll`을 로컬 개발 플러그인으로 불러옵니다. JSON 파일은 DLL 옆에 둡니다.
2. 기존 Skyline PMP를 끄고 위 표에서 원하는 PMP 하나만 Penumbra에 적용합니다. 흰색·파란색·빨간색 로프용으로 소품 263~265도 교체됩니다.
3. GPose에서 Brio로 표에 있는 소품을 균일 배율 1로 생성합니다. 선택한 링에는 처음에 로프가 없습니다. 훈련실의 반대쪽 링은 고정 상태입니다.
4. 인물을 배치하고 표의 Probe 명령을 실행합니다. 소품을 생성하지 않고 맵과 본 인식을 확인합니다. 인물이 감지되면 Start 명령을 실행합니다.
5. 링 안쪽에서 로프에 기댄 뒤 떨어집니다. `/skyrope status`에서 조각 72개와 인물 수, 접촉한 줄 수를 확인합니다.
6. 맵 삭제, 컬렉션 변경, GPose 종료 전에는 `/skyrope off`로 정리합니다. Live PMP를 끄고 원본 소품을 다시 생성하면 복구됩니다.

세 조각이 한 줄을 이루며 몸이 닿는 높이에서 바깥쪽으로 밀립니다. 의상 두께와 피부 형상은 반영하지 않습니다. 여러 명이 같은 줄을 밀면 접촉 지점 사이가 평평해집니다. 이 버전에서는 수동 포즈를 사용할 수 없습니다.
