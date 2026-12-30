# Games and posing tools

The [Koikatsu Studio zipmod](Koikatsu/README.md) contains all three sets for Sideloader. The optional BepInEx 5 plug-in bends ropes when characters lean on them and lets you pose them manually in the main and practice rings. The [Honey Select 2 plug-in](HoneySelect2/README.md) loads the three sets in StudioNEOV2 with keyboard shortcuts. The [COM3D2 plug-in](COM3D2/README.md) loads the same three sets for photo sessions with BepInEx 5. For Blender, see the [shared scenes](../README.md).

- [Koikatsu](Koikatsu/README.md) · [CharaStudio 1.5.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/koikatsu-v1.5.0/SkylineBoxing-KK-Studio-1.5.0.zip)
- [Honey Select 2](HoneySelect2/README.md) · [StudioNEOV2 1.4.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/hs2-v1.4.0/SkylineBoxing-HS2-Studio-1.4.0.zip)
- [COM3D2](COM3D2/README.md) · [Custom Order Maid 3D 2 1.2.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/com3d2-v1.2.1/SkylineBoxing-COM3D2-1.2.1.zip)
- [COM3D2.5](COM3D25/README.md) · [Custom Order Maid 3D 2.5 1.2.1 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/com3d25-v1.2.1/SkylineBoxing-COM3D25-1.2.1.zip)
- [3D Custom Girl XP5](TDCG/README.md) · [Standalone backgrounds](TDCG/Standalone.md) · [Standard 1.0.8](https://github.com/potion-boxing/BoxingArenaModels/releases/download/xp5-v1.0.8/SkylineBoxing-XP5-Standard-1.0.8.zip) · [Tall 1.0.8](https://github.com/potion-boxing/BoxingArenaModels/releases/download/xp5-v1.0.8/SkylineBoxing-XP5-Tall-1.0.8.zip) · Static TSO and HSAV previews · [Build guide](TDCG/Tools/README.md)
- [MikuMikuDance](MMD/README.md) · [MikuMikuDance 1.1.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/mmd-v1.1.0/SkylineBoxing-MMD-1.1.0.zip)
- [DAZ Studio](DAZStudio/README.md) · [DAZ Studio 1.1.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/dazstudio-v1.1.0/SkylineBoxing-DAZStudio-Show-1.1.0.zip)
- [Final Fantasy XIV](FFXIV/README.md) · [FFXIV GPose 0.4.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/ffxiv-v0.4.0/SkylineBoxing-FFXIV-GPose-0.4.0.zip)

## Where files belong

Keep shared source files in [Common](../Common/). In each program’s folder, use `Project` for the native project and `Maps` for Arena, Training and WeighIn. Each map keeps its props in place. Only put materials, textures or tools here if they are specific to that program.

`Plugins/RopePhysics` holds the code for contact-based rope movement. `Builds` is for local output and stays out of Git.

Before converting an asset, check where the creator information is stored. Reopen the result and verify that all marks and metadata survived the conversion. Keep working files private under the [license](../LICENSE).
