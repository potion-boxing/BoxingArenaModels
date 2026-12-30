# Skyline Boxing

[English](../../README.md) · [한국어](ko.md) · **日本語** · [简体中文](zh-Hans.md) · [繁體中文](zh-Hant.md) · [Deutsch](de.md)

ボクシングのシーンを撮影するために、メインアリーナ、練習場、計量会場の3つのマップを作りました。リングだけ使いたい方向けに、赤コーナーの階段とセットにしたモデルも用意しています。Blender で選手がロープにもたれるポーズを作るなら、「リング単体（ロープ可動）」を選んでください。

## ダウンロード

**[コイカツ！スタジオ用 Skyline Boxing 1.6.0 をダウンロード（ZIP）](https://github.com/potion-boxing/BoxingArenaModels/releases/download/koikatsu-v1.6.0/SkylineBoxing-KK-Studio-1.6.0.zip)** · [導入方法とショートカット](../../Games/Koikatsu/README.md#日本語)

**[Honey Select StudioNEO 1.0.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/hs1-v1.0.0/SkylineBoxing-HS1-StudioNEO-1.0.0.zip)**

**[ハニーセレクト2 StudioNEOV2 用 Skyline Boxing 1.5.0 をダウンロード（ZIP）](https://github.com/potion-boxing/BoxingArenaModels/releases/download/hs2-v1.5.0/SkylineBoxing-HS2-Studio-1.5.0.zip)** · [導入方法とショートカット](../../Games/HoneySelect2/README.md#日本語)

**[COM3D2 用 Skyline Boxing 1.3.0 をダウンロード（ZIP）](https://github.com/potion-boxing/BoxingArenaModels/releases/download/com3d2-v1.3.0/SkylineBoxing-COM3D2-1.3.0.zip)** · [導入方法とショートカット](../../Games/COM3D2/README.md#日本語)

**[COM3D2.5 用 Skyline Boxing 1.3.0 をダウンロード（ZIP）](https://github.com/potion-boxing/BoxingArenaModels/releases/download/com3d25-v1.3.0/SkylineBoxing-COM3D25-1.3.0.zip)** · [導入方法とショートカット](../../Games/COM3D25/README.md#日本語)

[3D Custom Girl XP5 1.1.0 · Standard / Tall · Live Studio](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/xp5-v1.1.0)

[MikuMikuDance 1.1.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/mmd-v1.1.0/SkylineBoxing-MMD-1.1.0.zip) · [DAZ Studio 1.1.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/dazstudio-v1.1.0/SkylineBoxing-DAZStudio-Show-1.1.0.zip) · [FFXIV GPose 0.4.0 (ZIP)](https://github.com/potion-boxing/BoxingArenaModels/releases/download/ffxiv-v0.4.0/SkylineBoxing-FFXIV-GPose-0.4.0.zip)

ZIP にはマップ3点とロープ用プラグインが入っています。マウスでロープを引っ張れるほか、キャラクターがもたれるとロープが自然にたわみます。

**Blender** では `.blend` を開いてください。3つのマップにはカメラと照明を配置してあります。ほかの glTF 対応ソフトでは `.glb` を読み込み、カメラと照明を設定してください。

| モデル | 内容 | ファイル |
|---|---|---|
| メインアリーナ | メインリング、観客席、両サイドの入場通路、街の夜景 | [Blender](../../Common/Blender/Maps/Arena/Skyline_Arena.blend) · [GLB](../../Common/Models/GLB/Skyline_Arena.glb) |
| 練習場 | 練習用リング2台、サンドバッグ、トレーニング器具 | [Blender](../../Common/Blender/Maps/Training/Skyline_Training.blend) · [GLB](../../Common/Models/GLB/Skyline_Training.glb) |
| 計量会場 | 撮影用バックパネル、ステージ、体重計、チャンピオンベルト | [Blender](../../Common/Blender/Maps/WeighIn/Skyline_WeighIn.blend) · [GLB](../../Common/Models/GLB/Skyline_WeighIn.glb) |
| リング単体（ロープ固定） | メインリングと赤コーナーの階段 | [Blender](../../Common/Blender/Rings/Skyline_MainRing_RedStairs.blend) · [GLB](../../Common/Models/GLB/Skyline_MainRing_RedStairs.glb) |
| リング単体（ロープ可動） | メインリング、赤コーナーの階段、ロープ操作用ハンドル48個 | [Blender](../../Common/Blender/Rigs/Skyline_MainRing_RedStairs_Rigged.blend) · [GLB](../../Common/Models/GLB/Skyline_MainRing_RedStairs_Rigged.glb) |

## Blender での撮影メモ

Blender 5.1 でマップを開き、テンキーの `0` を押すとカメラ視点に切り替わります。メインアリーナではリングの床が `Z = 1 m` の高さにあるので、キャラクターの足の裏をそこに合わせてください。無観客で撮る場合は、`03 Grandstands → Crowd` をビューポートとレンダーの両方で非表示にします。

ロープ可動版では `RopeRig` を選んでポーズモードに入ります。`G` で中央のハンドルを動かし、左右のハンドルでたわみ具合を調整します。選択したハンドルを元の位置に戻すには `Alt+G` を押してください。

## 利用条件

- 完成したスクリーンショット、レンダリング画像、動画は公開・販売できます。収益化や有償依頼での利用も可能です。商用でもクレジット表記や作者へのメンションは不要です。
- 個人で使う範囲での改変や形式変換は自由です。ファイル内の作者情報は、見えないところにあるサインも含めてそのまま残してください。画面に映す必要はありません。
- **元データも改変したデータも再配布は禁止です。** 無料配布、一部を切り出しての配布、シーンや MOD への同梱も含みます。依頼主には完成した画像や動画だけをお渡しください。

第三者の素材にはそれぞれの利用条件が適用されます。[ライセンス全文](../../LICENSE)

---

[ほかの対応ソフト](../../Games/)
