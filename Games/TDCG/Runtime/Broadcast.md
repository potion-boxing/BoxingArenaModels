# XP5 Live camera

When a camera effect draws to two different render targets, the feed keeps separate color and depth buffers for them. It selects a complete arena view, preferring actors with texture sampling, common RGB formats and richer material sampling. This is a heuristic. It cannot separate passes written to the same target.

The log fields `rt0` and `rt1` list D3D format, arena draws, actor draws, textured actor draws and peak texture instructions per actor shader, in that order. `selected` identifies the source selected for the next displayed picture or -1 if no arena was captured. `extra` counts draws ignored beyond two targets. Actor totals cover both sources.

Use the matching Live Studio TAH files and add-on. See [Studio](Studio.md) for installation, camera controls and limitations.

The feed replays map submissions and actor draws using the camera register declared by the active vertex shader. When its name is unavailable, only a unique matching camera transform is accepted. It does not capture menus, recurse through screens or request geometry culled by XP5. Check `feed=1` and `actors=` in the ReShade log. The counter measures matching draws, not characters.

라이브 스튜디오용 TAH와 애드온을 함께 설치합니다. 조작 방법과 제약은 [Studio](Studio.md)에 정리했습니다. ReShade 로그의 `actors`는 중계 카메라에서 다시 그리기 요청이 성공한 횟수입니다. 한 캐릭터가 여러 번 집계될 수 있습니다.

## Reading ReShade.log

After **Ctrl + F11**, check the next status line. In Arena, `feed=1` means the switch is on. A nonzero `camera` identifies a completed feed. `sceneDraws` counts successful background draws for this frame and can be zero between captures at a capped frame rate. `depthOnly` counts skipped passes. `panelTries` counts batches submitted for screen projection. Several screens can share a batch. For XP5 stock shaders, the feed is projected directly onto the screen surface and its decals after the side camera finishes drawing each batch. `displayed=1` confirms draw submission and state restoration. It cannot confirm that the screens were visible from the game camera.

For a captured frame, `actorWvp` counts named camera bindings, `actorMiss` counts draws without a usable camera register and `actorFailed` counts failed submissions. `actors` counts successful submissions, including unnamed fallback matches. These counters do not measure visible pixels.

Character passes run in submission order with the active game shaders, textures, blending, color mask, depth settings and stencil operations. This includes outlines and transparent layers. No pixel shader name selects a special rendering path. The camera projection changes and winding is reversed only when the two projections differ in handedness. The main viewport's scissor rectangle is disabled for the feed.

The camera has a separate depth and stencil buffer. On devices limited to 16-bit depth, draws requiring stencil are skipped and counted in `actorFailed`. Objects excluded by the game, shaders without an identifiable projection, and post-processing applied to the final game image may differ or be absent. Use Ctrl + Shift + V to compare the same viewpoint.

In ReShade.log, `material=game` identifies this mode. `flipped` counts winding corrections and `stencil` counts successful stencil-enabled draws.

During broadcast, the arena uses the same Live geometry for the panel and its surroundings at all four dimmer levels.
