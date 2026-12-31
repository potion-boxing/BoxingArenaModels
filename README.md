# Skyline Boxing

**English** · [한국어](Docs/Guides/ko.md) · [日本語](Docs/Guides/ja.md) · [简体中文](Docs/Guides/zh-Hans.md) · [繁體中文](Docs/Guides/zh-Hant.md) · [Deutsch](Docs/Guides/de.md)

I built an arena, a training room and a weigh-in stage for boxing screenshots and videos. You can also download the ring on its own, complete with the red corner steps. For a shot of a boxer leaning against the ropes in Blender, choose **Ring with adjustable ropes**.

## Downloads

[All latest releases](https://potion-boxing.github.io/BoxingArenaModels/latest/) · Bookmark a game's **Latest** link to follow its highest stable version. GitHub Actions refreshes these links on release changes and every six hours.

| Games and apps | Latest release | Download | Guide |
|---|---|---|---|
| Koikatsu Studio | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/kk/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/kk/download/) | [Setup and controls](Games/Koikatsu/README.md#english) |
| Koikatsu Sunshine Studio (compatibility build) | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/kks/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/kks/download/) | [Setup and test limits](Games/KoikatsuSunshine/README.md) |
| Honey Select StudioNEO | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/hs1/) | [IPA ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/hs1/download/) | [Existing IPA setup and controls](Games/HoneySelect/README.md#english) |
| Honey Select 2 StudioNEOV2 | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/hs2/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/hs2/download/) | [Setup and controls](Games/HoneySelect2/README.md#english) |
| Custom Maid 3D 2 (CM3D2) | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/cm3d2/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/cm3d2/download/) | [Setup and controls](Games/CM3D2/README.md#english) |
| Custom Order Maid 3D 2 (COM3D2) | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d2/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d2/download/) | [Setup and controls](Games/COM3D2/README.md#english) |
| Custom Order Maid 3D 2.5 (COM3D2.5) | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d25/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/com3d25/download/) | [Setup and controls](Games/COM3D25/README.md#english) |
| MikuMikuDance | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/mmd/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/mmd/download/) | [Setup and controls](Games/MMD/README.md) |
| DAZ Studio | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/daz/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/daz/download/) | [Setup and controls](Games/DAZStudio/README.md#english) |
| FFXIV Housing | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv/download/) | [Setup and furnishings](Games/FFXIV/Housing.md) |
| FFXIV GPose | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv-gpose/) | [ZIP](https://potion-boxing.github.io/BoxingArenaModels/latest/ffxiv-gpose/download/) | [Setup and controls](Games/FFXIV/README.md#english) |
| 3D Custom Girl XP5 | [Latest](https://potion-boxing.github.io/BoxingArenaModels/latest/xp5/) | Standard · [Live Studio](https://potion-boxing.github.io/BoxingArenaModels/latest/xp5/standard/)<br>Tall · [Live Studio](https://potion-boxing.github.io/BoxingArenaModels/latest/xp5/tall/) | [Setup and controls](Games/TDCG/Standalone.md#english) |

**CM3D2** · Use the original CM3D2 package with [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). ReShade is unnecessary.

**XP5** · The table shows XP5 with the **Live Studio** ZIP. It includes `SkylineContact.addon32`. Install 32-bit [ReShade](https://reshade.me/#download) with full add-on support separately. Choose Standard for a 130 cm top rope or Tall for 160 cm. Install just one ZIP.

## Features by platform

All editions include Arena, Training Room and Weigh-In. Rope controls apply to the main and training rings. The stands and screens are in Arena. A dash means the feature is unavailable.

| Platform | Rope controls | Auto contact | Lighting | Dim stands | Arena screens | Stage scale |
|---|---|---|---|---|---|---|
| Koikatsu Studio | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| Koikatsu Sunshine Studio (compatibility build) | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| Honey Select StudioNEO | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| Honey Select 2 StudioNEOV2 | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| CM3D2 | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| COM3D2 | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| COM3D2.5 | Drag · FK · Free | Yes | Presets · Spot | Ring only | Live | 0.1–20× |
| 3D Custom Girl XP5 (Live Studio) | Drag · Free · 17 poses | Yes | Presets · Spot | Arena · Ctrl + Shift + B | Live | 0.1–20× |
| MikuMikuDance | Bones | MME · Fighter.pmx | MME | `RingOnly` | Live (MME) | `scale_stage.py` |
| DAZ Studio | Drag · Free | `Ropes_Contact` | Presets · Spot | `RingOnly_On` / `RingOnly_Off` | Second viewport | Scale |
| FFXIV Housing | 6 Arena / 13 Training presets | No | Fixture colors | Ring only | GPose viewport overlay (Boards required) | Fixed |
| FFXIV GPose | Presets · `studio.py` | [Skyline Live](Games/FFXIV/Live/README.md#english) | Textures | Ring only | Still image | Brio |

- **MMD** · MME provides contact and camera effects. `RingOnly` also works without MME.
- **DAZ Studio** · Run `Ropes_Contact` for one figure or `Show_LiveContact` to update the screens at the same time.
- **FFXIV** · [Automatic rope contact](Games/FFXIV/Live/README.md#english) · Use the bundled Skyline Live plugin for automatic contact. The standard PMPs use fixed poses. Choose one mode per ring. Experimental in GPose. The standard PMPs show still images. The supported Housing setup requires the bundled [Skyline Boards](Games/FFXIV/Boards/README.md), an experimental overlay of the current GPose view for Arena 0756. Use the full Housing ZIP and install the plugin before importing the PMPs. It has no independent camera or depth occlusion.

## Blender and glTF

**Blender and other 3D apps** · Open the `.blend` file in Blender. Each of the three full scenes has a camera and lights set up. If your app imports glTF, use the `.glb` file and set up your own camera and lighting.

| Model | What’s included | Files |
|---|---|---|
| Arena | Main ring, stands, two entrance ramps and the city skyline at night | [Blender](Common/Blender/Maps/Arena/Skyline_Arena.blend) · [GLB](Common/Models/GLB/Skyline_Arena.glb) |
| Training room | Two practice rings, heavy bags and gym equipment | [Blender](Common/Blender/Maps/Training/Skyline_Training.blend) · [GLB](Common/Models/GLB/Skyline_Training.glb) |
| Weigh-in | Backdrop, podium, scale and championship belts | [Blender](Common/Blender/Maps/WeighIn/Skyline_WeighIn.blend) · [GLB](Common/Models/GLB/Skyline_WeighIn.glb) |
| Ring with fixed ropes | Main ring and red corner steps | [Blender](Common/Blender/Rings/Skyline_MainRing_RedStairs.blend) · [GLB](Common/Models/GLB/Skyline_MainRing_RedStairs.glb) |
| Ring with adjustable ropes | Main ring, red corner steps and 48 rope controls | [Blender](Common/Blender/Rigs/Skyline_MainRing_RedStairs_Rigged.blend) · [GLB](Common/Models/GLB/Skyline_MainRing_RedStairs_Rigged.glb) |

## Blender tips

In Blender 5.1, press `Numpad 0` to look through the camera in any of the three scenes. The canvas in the arena sits at `Z = 1 m`. Line up the soles of your character’s feet with that height. For empty stands, hide `03 Grandstands → Crowd` in both the viewport and the render.

On the standalone rigged ring, select `RopeRig` and switch to Pose Mode. Use `G` to move the middle control, then fine-tune the bend with the two side controls. `Alt+G` resets the selected controls.

## Usage

- You can post, monetize and sell finished screenshots, renders and videos, including commissioned work. Credit and tags are optional, even for paid work.
- You can edit the models and convert them for your own use. Keep the creator information and hidden marks intact. They don’t need to appear in your shot.
- **Please don’t redistribute the files**, including edits, conversions or individual parts, even for free or bundled with a scene or mod. Send clients only the finished images or videos.

Third-party assets have their own terms. [Full license](LICENSE)

---

[Other apps](Games/)
