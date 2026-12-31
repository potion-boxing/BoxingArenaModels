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

## Install additional venues alongside Skyline

```powershell
py -3.13 pipeline.py init Harbor
# Place models or edit Maps/Harbor/manifest.json before continuing.
py -3.13 pipeline.py pin Harbor
py -3.13 pipeline.py build Harbor --target daz
```

Use a unique PascalCase identifier. Supply Arena.glb, Training.glb and WeighIn.glb or point individual source entries to unchanged repository GLBs. Paths start at the repository root. Pin measures indexed triangles and mesh instances in the active scene, validates geometry and writes the hashes after all slots convert. Review the diff before committing. Later builds reject unpinned source edits.

Keep the [shared converter](../Common/Tools/Unity/skymap.py) contract. Use the original units, axes, ring centers and rope topology. Preserve the named ring parts, crowd, walls, ceiling, camera targets, board UVs and material semantics. The isolated build copies tracked tools from Common and Games and adapts known legacy count assertions in that copy. Native feature checks still apply. Changes to rig layout, material slots, anchors or tool assertions can require exporter work. Inspect variant-specific output in each host.

Keep the generated **slot.json** beside the manifest and commit both. First pin allocates a free number from 1–999. Keep names and slot numbers stable across updates, including retired packs. Allocate from one shared checkout. Reconcile parallel branches before distribution. Each build checks the selected game's original ZIP against its pinned digest, then checks the new map ZIP for overlapping paths and registrations. Keep the private exporter output in .work/maps out of releases. Distribute only the candidate in .work/packages/<venue>/<target>.

| Target | How to switch while running |
| --- | --- |
| KK, KKS, HS2 | Install only the additional zipmod alongside the base version. Select the named entry in the Studio map list. The original plugins recognize shared room and rope markers. HS2 number shortcuts still select Skyline. |
| HS1, CM3D2, COM3D2, COM3D2.5 | Back up the original DLL outside the host. Install the one-time matching update from .work/packages/VenueCatalog/<target>, then extract each venue ZIP to the game root. Restart the host. Use StudioNEO → Map for HS1 (Arena, Training, Weigh-In) or Photo Mode → Background for Maid (also Venue and Ring). Each entry includes the venue name. The catalog replaces the old map shortcuts. PageUp and PageDown remain camera controls. HS1 HSExtSave stores the venue key and older scenes use Skyline. Legacy clothing item anchors keep loading the original Skyline geometry. |
| XP5 | Install one matching height for each venue and retain the single SkylineContact add-on. Pick the additional entries in Backgrounds. Supply tdcg_sources in .work/ports.json pointing to a flat directory with the seven C# dependencies listed in [the packer guide](../Games/TDCG/Tools/README.md). Use distinct preview icons for each set. The TAH menu, icon and model IDs are namespaced. Verify that edited geometry still matches the installed add-on's rope and panel signatures. |
| MMD, DAZ Studio | Open the PMX or DSA from the venue-specific folder using the application's file browser. Preserve the directory structure. |
| FF14 | Import the three individually named Housing PMPs and retain one Boards installation. In Penumbra disable the previous replacement for the same furnishing, enable the desired venue in the same collection, then reload that furnishing. These mods share the game's three furniture targets. Do not enable two versions of the same furnishing together. |

The HS1 catalog needs Harmony loaded by the IPA environment. CM3D2 uses the host BepInEx Harmony. Keep the catalog DLL and the matching venues together, including each Venues/&lt;name&gt;/slot.txt. Rebuild development packs that predate this marker. If the list is empty, check the host log for [VenueCatalog] and restore the original DLL if necessary. The HS1 and CM3D2 integrations are experimental until verified in retail clients. Check selection of each layout, stock map replacement, scene reset, and re-entry. The original standalone Skyline releases retain their original controls.

For isolated regression checks, compile Pipeline/TestCatalog.cs as a console application. Run it once per catalog DLL with the DLL path and the path to BepInEx 0Harmony.dll. Place UnityEngine and Harmony dependencies beside the executable. The fixture models StudioNEO and CM3D2 registration and switching. Real client checks remain separate.

Use a single active venue at a time. Controls and manually saved rope presets are shared by the installed runtime. Loading two arenas into one scene is outside this workflow. To audit several trusted packages for one host, run `py -3.13 -m Pipeline.addons Skyline.zip Harbor.zip Hall.zip` using actual ZIP paths and only one XP5 height. Run this on data packs, excluding the intentional catalog DLL update.

Codex users can invoke [$boxing-map-porting](../.agents/skills/boxing-map-porting/SKILL.md) for the same workflow.
