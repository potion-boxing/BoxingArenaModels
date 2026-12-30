# XP5 Live camera

Use the matching Live Studio TAH files and add-on. See [Studio](Studio.md) for installation, camera controls and limitations.

The feed replays map submissions and actor draws using the camera register declared by the active vertex shader. When its name is unavailable, only a unique matching camera transform is accepted. It does not capture menus, recurse through screens or request geometry culled by XP5. Check `feed=1` and `actors=` in the ReShade log. The counter measures matching draws, not characters.

라이브 스튜디오용 TAH와 애드온을 함께 설치합니다. 조작 방법과 제약은 [Studio](Studio.md)에 정리했습니다. ReShade 로그의 `actors`는 중계 카메라에서 다시 그리기 요청이 성공한 횟수입니다. 한 캐릭터가 여러 번 집계될 수 있습니다.

## Reading ReShade.log

After **Ctrl + F11**, check the next status line. In Arena, `feed=1` means the switch is on. A nonzero `camera` identifies a completed feed. `sceneDraws` counts successful background draws for this frame and can be zero between captures at a capped frame rate. `depthOnly` counts skipped passes. `panelTries` counts batches submitted for screen projection. Several screens can share a batch. For XP5 stock shaders, the feed is projected directly onto the screen surface and its decals after the side camera finishes drawing each batch. `displayed=1` confirms draw submission and state restoration. It cannot confirm that the screens were visible from the game camera.

For a captured frame, `actorWvp` counts named camera bindings, `actorMiss` counts draws without a usable camera register and `actorFailed` counts failed submissions. `actors` counts successful submissions, including unnamed fallback matches. These counters do not measure visible pixels.

The side camera skips the stock XP5 solid outline pass so the expanded outline cannot cover clothing and skin. The original character material still shades the feed. The game camera retains its outlines. `inkSkipped` counts the excluded outline draws per captured frame.

During broadcast, the arena uses the same Live geometry for the panel and its surroundings at all four dimmer levels. The dimmer changes the surrounding brightness.

Character draws reuse the vertex and pixel shaders, textures and pixel constants bound by XP5, including custom toon materials. Only the vertex camera matrix is replaced for the new viewpoint. The feed draws both sides into its own depth buffer (24-bit when available, otherwise 16-bit). Screen-space effects applied after the character draws are not copied.

In ReShade.log, `material=game` identifies this replay mode. `toon` counts successful draws with a named `ShadeTex` sampler. Other names work too, so zero does not imply a missing shader. Compare the same angle with Ctrl + Shift + V before moving the game camera.
