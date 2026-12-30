# Games and posing tools

The [Koikatsu Studio zipmod](Koikatsu/README.md) contains all three sets for Sideloader. The optional BepInEx 5 plug-in bends ropes when characters lean on them and lets you pose them manually in the main and practice rings. The [Honey Select 2 plug-in](HoneySelect2/README.md) loads the three sets in StudioNEOV2 with keyboard shortcuts. The [COM3D2 plug-in](COM3D2/README.md) loads the same three sets for photo sessions with BepInEx 5. For Blender, see the [shared scenes](../README.md).

- [Koikatsu](Koikatsu/README.md)
- [Honey Select 2](HoneySelect2/README.md)
- [COM3D2](COM3D2/README.md)
- [3D Custom Girl XP5](TDCG/README.md) · [Standalone backgrounds](TDCG/Standalone.md) · [Standard 1.0.8](https://github.com/potion-boxing/BoxingArenaModels/releases/download/xp5-v1.0.8/SkylineBoxing-XP5-Standard-1.0.8.zip) · [Tall 1.0.8](https://github.com/potion-boxing/BoxingArenaModels/releases/download/xp5-v1.0.8/SkylineBoxing-XP5-Tall-1.0.8.zip) · Static TSO and HSAV previews · [Build guide](TDCG/Tools/README.md)
- [MikuMikuDance](MMD/README.md)
- [Final Fantasy XIV](FFXIV/README.md)

## Where files belong

Keep shared source files in [Common](../Common/). In each program’s folder, use `Project` for the native project and `Maps` for Arena, Training and WeighIn. Each map keeps its props in place. Only put materials, textures or tools here if they are specific to that program.

`Plugins/RopePhysics` holds the code for contact-based rope movement. `Builds` is for local output and stays out of Git.

Before converting an asset, check where the creator information is stored. Reopen the result and verify that all marks and metadata survived the conversion. Keep working files private under the [license](../LICENSE).
