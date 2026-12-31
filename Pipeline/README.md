# Boxing venue pipeline

Run from the BoxingArenaModels Git checkout on Windows with Python 3.11+ (tested with 3.13), NumPy, Pillow, Git and PowerShell 7. Install UnityPy 1.26.2 in the audit interpreter for Unity bundle comparisons. Use GitHub CLI for missing reference ZIPs and lock updates. Never run the asset validators with Python optimization enabled.

Configure only your selected targets in ignored files [.work/unity.json](unity.md) and [.work/ports.json](ports.md) using the linked schemas. Prefer absolute paths. Passing one or more `--config path.json` replaces the default file list. The last object for a given target wins. The CLI enables Unity verification by default. Setting `"verify": false` skips player/editor checks.

## Check Skyline against published releases

```powershell
py -3.13 pipeline.py run --target kk --target hs1
py -3.13 pipeline.py run
```

Omit target flags for all 11. The driver processes selected targets sequentially because several exporters share scratch directories. A build failure stops the run. A comparison failure is reported and returns a nonzero status. Only matching targets are copied by `run` to fresh candidate folders under `.work/packages/SkylineBoxing`. Nothing is published.

| Command | Purpose |
| --- | --- |
| `baseline` | Fetch missing ZIPs in .work/baseline and verify every SHA-256 against [the release lock](../Maps/SkylineBoxing/releases.json). An existing bad file stops the command. |
| `prepare` | Check the three pinned GLBs and convert to rigged skymap files in .work/maps. |
| `build` | Prepare, call the native exporters, check the fresh install ZIPs and stage candidates without requiring an exact release match. |
| `test` | Compare existing Games/*/Builds ZIPs against cached releases. No rebuild. |
| `run` | Fetch and verify baselines, build and compare the fresh outputs in one pass. |

Read `.work/parity-all.json` or the selected `.work/parity-<targets>.json` after a completed comparison. [Comparison rules](parity.md) explain metadata and bundle normalization. Check both XP5 sizes. Compare only trusted archives. Install separately to test the actual loaders, scale, map clearing, scene persistence, rope controls, lighting and moving actors/props on boards where supported. The [feature table](../README.md) defines per-game expectations.

To update baseline versions, run `py -3.13 -m Pipeline.latest`. Review `.work/releases.proposed.json` against the checked-in lock and the intended release tags before replacing it. It uses the GitHub Pages stable version selector. Run `py -3.13 -m unittest discover -s Pipeline -t .` for offline tests.

## Build a replacement set

```powershell
py -3.13 pipeline.py init Harbor
# Place models or edit Maps/Harbor/manifest.json before continuing.
py -3.13 pipeline.py pin Harbor
py -3.13 pipeline.py build Harbor --target daz
```

Use a unique PascalCase identifier. Supply Arena.glb, Training.glb and WeighIn.glb or point individual source entries to unchanged repository GLBs. Paths start at the repository root. Pin measures indexed triangles and mesh instances in the active scene, validates geometry and writes the hashes after all slots convert. Review the diff before committing. Later builds reject unpinned source edits.

Keep the [shared converter](../Common/Tools/Unity/skymap.py) contract. Use the original units, axes, ring centers and rope topology. Preserve the named ring parts, crowd, walls, ceiling, camera targets, board UVs and material semantics. The isolated build copies tracked tools from Common and Games and adapts known legacy count assertions in that copy. Native feature checks still apply. Changes to rig layout, material slots, anchors or tool assertions can require exporter work. Inspect variant-specific output in each host.

**Replacement sets reuse Skyline package names, IDs and settings.** Keep them separate from installed Skyline packages. A side-by-side release needs new IDs, paths, scene keys, documentation and an independent baseline. The CLI has no publishing command.

Codex users can invoke [$boxing-map-porting](../.agents/skills/boxing-map-porting/SKILL.md) for the same workflow.
