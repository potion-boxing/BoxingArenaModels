# XP5 Live camera

Use the matching Live Studio TAH files and add-on. See [Studio](Studio.md) for installation, camera controls and limitations.

The feed replays map submissions and actor draws with a unique matching camera transform. It does not capture menus, recurse through screens or request geometry culled by XP5. A mismatched or ambiguous actor transform is skipped. Check `feed=1` and `actors=` in the ReShade log. The counter measures matching draws, not characters.

라이브 스튜디오용 TAH와 애드온을 함께 설치합니다. 조작 방법과 제약은 [Studio](Studio.md)에 정리했습니다. ReShade 로그의 `actors`는 카메라 변환이 일치하는 그리기 호출 횟수입니다. 한 캐릭터가 여러 번 집계될 수 있습니다.

## Reading ReShade.log

After **Ctrl + F11**, check the next status line. In Arena, `feed=1` means the switch is on. A nonzero `camera` identifies a completed feed. `sceneDraws` counts successful background draws for this frame and can be zero between captures at a capped frame rate. `depthOnly` counts skipped passes. `panelTries` counts batches submitted for screen projection. Several screens can share a batch. For XP5 stock shaders, the feed is projected directly onto the screen surface and its decals after the side camera finishes drawing each batch. `displayed=1` confirms draw submission and state restoration. It cannot confirm that the screens were visible from the game camera.
