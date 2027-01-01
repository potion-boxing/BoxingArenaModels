---
name: boxing-map-porting
description: Prepare a new boxing venue set, rebuild individual game mods, or verify all 11 Skyline Boxing releases against pinned packages in BoxingArenaModels. Use for cross-game map ports, native install archives, and feature parity reviews. Exclude unrelated VRChat world uploads and standalone avatar edits.
---

# Boxing map ports

Locate the BoxingArenaModels checkout containing pipeline.py, Maps/SkylineBoxing and Games. Work at that root. Read AGENTS.md where present, Pipeline/README.md and the relevant Pipeline/unity.md or Pipeline/ports.md. Keep private tool paths under .work. Check the branch and working tree before writing. Preserve existing changes.

## Select the work

- For a published Skyline regression, run `py -3.13 pipeline.py run`. Omit target flags for all 11, or repeat `--target kk --target hs1`. Use `baseline` then `test` only for already built packages and identify them as such. Check the lock against the intended stable tags before calling them current. Never repin to a candidate to erase a mismatch.
- For a new set, run `py -3.13 pipeline.py init VenueName` once. Edit its manifest to reference three repository GLBs, reusing unchanged Skyline slots explicitly. Count visible scene mesh instances and indexed triangles per slot. Check floor height, dimensions, axis orientation, origin, material and node names, rope topology, screen orientation and camera anchors against Common/Tools/Unity/skymap.py. Preserve both Training rings. If the design changes the rig or interaction layout, adapt and test the affected exporters and runtime first.
- Run `py -3.13 pipeline.py pin VenueName` after reviewing intentional source changes. Check the manifest diff. Run `py -3.13 pipeline.py prepare VenueName` on subsequent passes. Build one requested target first with `py -3.13 pipeline.py build VenueName --target daz`, then expand to the requested matrix. Keep the permanent slot.json allocated by pin with its map manifest. Never renumber a shipped venue. Use only .work/packages/<venue>/<target> candidates. Install the one-time VenueCatalog DLL upgrade separately for HS1 and the three Maid ports. Preserve the rest of Skyline. Keep one copy of each shared plugin. Check all candidate map ZIPs together with the original using python -m Pipeline.addons. Preserve slot.txt in each catalog pack. Test HS1 with loaded Harmony. Never add venue-switch hotkeys. Keep XP5 heights separate. Test selection inside each host and switching back to the original. Use Studio map lists, Photo Mode background lists, XP5 backgrounds, the host file browser or Penumbra as described in Pipeline/README.md. FF14 shares housing slots, so enable just one venue per furnishing. Do not promise multiple arenas in a single scene.

## Inspect results

Read the actual comparison JSON and native test logs. Investigate changed members, missing XP5 sizes, plugin metadata and unexpected dependencies. Rebuild after fixes. Avoid simultaneous writers to a checkout's shared build folders. Keep generated ZIPs, local settings, test fixtures, captured images and proprietary SDKs out of commits.

Use the feature table in README.md for each target. Check scale and clear/reset, map variants, contact, manual pulls, lights, board actors/props, pan/zoom/rotation/reset, settings persistence and dependency instructions wherever supported. Separate archive comparisons, isolated native tests and actual in-game observations. List missing checks and exact package locations. Only publish when explicitly requested.
