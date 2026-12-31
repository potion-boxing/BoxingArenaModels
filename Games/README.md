# Games and posing tools

The [Koikatsu Studio zipmod](Koikatsu/README.md) contains all three sets for Sideloader. The optional BepInEx 5 plug-in bends ropes when characters lean on them and lets you pose them manually in the main and practice rings. The [Honey Select 2 plug-in](HoneySelect2/README.md) loads the three sets in StudioNEOV2 with keyboard shortcuts. The [COM3D2 plug-in](COM3D2/README.md) loads the same three sets for photo sessions with BepInEx 5. For Blender, see the [shared scenes](../README.md).

[All latest releases](https://potion-boxing.github.io/BoxingArenaModels/latest/) · Bookmark a game's **Latest** link to follow its highest stable version. GitHub Actions refreshes these links on release changes and every six hours.

- [Koikatsu](Koikatsu/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/kk/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/kk/download/)
- [Koikatsu Sunshine](KoikatsuSunshine/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/kks/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/kks/download/)
- [Honey Select](HoneySelect/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/hs1/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/hs1/download/)
- [Honey Select 2](HoneySelect2/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/hs2/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/hs2/download/)
- [CM3D2](CM3D2/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/cm3d2/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/cm3d2/download/) · [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)
- [COM3D2](COM3D2/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d2/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d2/download/)
- [COM3D2.5](COM3D25/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d25/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d25/download/)
- [3D Custom Girl XP5](TDCG/Standalone.md) · [Latest release and both Live Studio builds](https://potion-boxing.github.io/BoxingArenaModels/latest/xp5/)
- [MikuMikuDance](MMD/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/mmd/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/mmd/download/)
- [DAZ Studio](DAZStudio/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/daz/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/daz/download/)
- [FFXIV Housing](FFXIV/Housing.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv/download/) · [Required Boards setup](FFXIV/Boards/README.md)
- [Final Fantasy XIV](FFXIV/README.md) · [Latest release](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv-gpose/) · [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv-gpose/download/) · [Skyline Live](FFXIV/Live/README.md)

## Where files belong

Keep shared source files in [Common](../Common/). In each program’s folder, use `Project` for the native project and `Maps` for Arena, Training and WeighIn. Each map keeps its props in place. Only put materials, textures or tools here if they are specific to that program.

`Plugins/RopePhysics` holds the code for contact-based rope movement. `Builds` is for local output and stays out of Git.

Before converting an asset, check where the creator information is stored. Reopen the result and verify that all marks and metadata survived the conversion. Keep working files private under the [license](../LICENSE).
