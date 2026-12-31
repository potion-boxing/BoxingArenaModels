# Games and posing tools

The [Koikatsu Studio zipmod](Koikatsu/README.md) contains all three sets for Sideloader. The optional BepInEx 5 plug-in bends ropes when characters lean on them and lets you pose them manually in the main and practice rings. The [Honey Select 2 plug-in](HoneySelect2/README.md) loads the three sets in StudioNEOV2 with keyboard shortcuts. The [COM3D2 plug-in](COM3D2/README.md) loads the same three sets for photo sessions with BepInEx 5. For Blender, see the [shared scenes](../README.md).

- [Koikatsu](Koikatsu/README.md) · [CharaStudio 1.6.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/koikatsu-v1.6.1/SkylineBoxing-KK-Studio-1.6.1.zip)
- [Koikatsu Sunshine](KoikatsuSunshine/README.md) · [CharaStudio 1.6.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/kks-v1.6.1/SkylineBoxing-KKS-Studio-1.6.1.zip)
- [Honey Select](HoneySelect/README.md) · [StudioNEO 1.1.2 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/hs1-v1.1.2/SkylineBoxing-HS1-StudioNEO-IPA-1.1.2.zip)
- [Honey Select 2](HoneySelect2/README.md) · [StudioNEOV2 1.5.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/hs2-v1.5.1/SkylineBoxing-HS2-Studio-1.5.1.zip)
- [CM3D2](CM3D2/README.md) · [Custom Maid 3D 2 1.0.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/cm3d2-v1.0.1/SkylineBoxing-CM3D2-1.0.1.zip) · [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)
- [COM3D2](COM3D2/README.md) · [Custom Order Maid 3D 2 1.3.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/com3d2-v1.3.1/SkylineBoxing-COM3D2-1.3.1.zip)
- [COM3D2.5](COM3D25/README.md) · [Custom Order Maid 3D 2.5 1.3.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/com3d25-v1.3.1/SkylineBoxing-COM3D25-1.3.1.zip)
- [3D Custom Girl XP5](TDCG/Standalone.md) · [3D Custom Girl XP5 1.1.0 · Standard / Tall · Live Studio](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/xp5-v1.1.0)
- [MikuMikuDance](MMD/README.md) · [MikuMikuDance 1.1.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/mmd-v1.1.0/SkylineBoxing-MMD-1.1.0.zip)
- [DAZ Studio](DAZStudio/README.md) · [DAZ Studio 1.1.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/dazstudio-v1.1.0/SkylineBoxing-DAZStudio-Show-1.1.0.zip)
- [FFXIV Housing](FFXIV/Housing.md) · [Housing 0.2.2 + Boards (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/ffxiv-housing-v0.2.2/SkylineBoxing-FFXIV-Housing-0.2.2-Auto.zip) · [Skyline Boards 1.1.0 only (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/ffxiv-housing-v0.2.2/SkylineBoards-1.1.0.zip)
- [Final Fantasy XIV](FFXIV/README.md) · [FFXIV GPose 0.5.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/ffxiv-v0.5.0/SkylineBoxing-FFXIV-GPose-0.5.0.zip) · [Skyline Live](FFXIV/Live/README.md)

## Where files belong

Keep shared source files in [Common](../Common/). In each program’s folder, use `Project` for the native project and `Maps` for Arena, Training and WeighIn. Each map keeps its props in place. Only put materials, textures or tools here if they are specific to that program.

`Plugins/RopePhysics` holds the code for contact-based rope movement. `Builds` is for local output and stays out of Git.

Before converting an asset, check where the creator information is stored. Reopen the result and verify that all marks and metadata survived the conversion. Keep working files private under the [license](../LICENSE).
