# Skyline Boxing for FFXIV GPose

[Skyline Live](Live/README.md) · [English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

| Set | Penumbra file | Brio prop | Model, body, variant | Origin |
|---|---|---|---|---|
| Arena | `SkylineBoxing-FFXIV-Arena.pmp` | Gigantic Meol | 9001, 269, 1 | Main ring canvas |
| Training | `SkylineBoxing-FFXIV-Training.pmp` | Il Mheg Looking Grass | 9001, 268, 1 | West ring canvas |
| Weigh-In | `SkylineBoxing-FFXIV-WeighIn.pmp` | Alcohol Mixer | 9001, 267, 1 | Podium |

[GPose Studio](Studio.md) · Drag ropes, aim lights and save a camera still to a separate PMP. / 로프 드래그, 조명 위치 설정, 전광판 정지 화면 저장

## English

**[Skyline Live · Automatic rope contact](Live/README.md#english)**

Use the bundled Skyline Live plugin for automatic contact. The standard PMPs below use fixed poses. Choose one mode per ring.

### Standard PMPs

Unzip the download once. Import the `.pmp` for your set into Penumbra and enable it in the collection used for props. In GPose, spawn the matching prop in Brio. Start at scale 1 and place the origin at the character’s feet. Move, rotate or scale the whole set with the prop.

Each set replaces the appearance of the listed prop wherever that collection applies. Disable the mod and spawn the prop again to restore its original appearance.

In Penumbra, choose **Rope pose** before spawning the prop. **Straight** resets the ropes. **Lean** bows all four ropes outward on the selected side. **Press down** lowers the +Z side. Directions follow the prop even when you rotate it. In Training, pick **West**, **East** or **Both**. Respawn the prop after changing poses. Place your character by hand. Contact does not move the ropes.

In Arena, turn **Ring only** **On** in Penumbra to darken the crowd and venue. Select **Off** to restore them. Respawn the prop after each change. Ring, ropes and screen options stay independent. This swaps scenery textures. Adjust character lighting in GPose.

In **Arena**, choose **Lighting** and **Screens** separately from the ropes, then respawn the prop. **Normal** leaves the set unchanged. **Red Entrance**, **Blue Entrance** and **Both** add beams and pools of light along the entrance paths. **Championship** adds gold beams over the ring. These effects do not light characters.

All eight screens show the same still. **Off** restores the signs. **Ringside** and **Overhead** show the empty ring. **Custom** starts with the ringside view. To show your own photo, run the commands below in the extracted folder, import the new PMP in place of Arena and select **Custom**. Photos are centre-cropped to 16:9. There is no live camera feed.

```powershell
python -m pip install Pillow
python screen.py "photo.jpg" Arena-Custom.pmp
```

## 한국어

**[Skyline Live · 로프 자동 접촉](Live/README.md#한국어)**

자동 접촉은 동봉된 Skyline Live 플러그인과 전용 PMP를 함께 사용합니다. 아래 기본 PMP는 고정 포즈용입니다. 같은 링에는 한 가지 방식만 적용합니다.

### 기본 PMP 사용법

다운로드한 ZIP을 한 번만 풉니다. 촬영할 맵의 `.pmp`를 Penumbra로 가져와 소품에 적용되는 컬렉션에서 활성화합니다. GPose에서 Brio를 열고 표에 적힌 소품을 생성합니다. 배율은 1에서 시작하고 소품의 기준점을 캐릭터 발밑에 맞춥니다. 소품을 이동하거나 회전하면 맵 전체가 함께 움직입니다.

같은 컬렉션에서는 해당 소품이 모두 이 맵으로 표시됩니다. 원래 외형으로 돌리려면 모드를 끄고 소품을 다시 생성합니다.

소품을 생성하기 전에 Penumbra의 **Rope pose**에서 모양을 고릅니다. **Straight**는 기본 상태, **Lean**은 선택한 방향의 네 줄이 바깥으로 휘는 자세, **Press down**은 +Z 쪽 로프를 아래로 누른 자세입니다. 방향은 소품과 함께 회전합니다. 훈련실은 **West**(서쪽), **East**(동쪽), **Both**(양쪽) 중에서 고릅니다. 모양을 바꾸면 소품을 다시 생성합니다. 자동 접촉은 지원하지 않으므로 캐릭터 위치를 직접 맞춥니다.

아레나에서 Penumbra의 **Ring only**를 **On**으로 설정하면 관중석과 경기장 배경이 어두워집니다. **Off**로 되돌릴 수 있습니다. 설정을 바꿀 때마다 소품을 다시 생성합니다. 링과 로프, 전광판 설정은 유지됩니다. 배경 텍스처만 바뀌므로 캐릭터 조명은 GPose에서 조절합니다.

**아레나**에서는 로프와 별개로 **Lighting**과 **Screens**를 선택한 뒤 소품을 다시 생성합니다. **Normal**은 기본 상태입니다. **Red Entrance**, **Blue Entrance**, **Both**는 각각 레드, 블루, 양쪽 입장로에 빛줄기와 바닥 조명 효과를 더합니다. **Championship**은 링 위에도 금빛 조명을 더합니다. 캐릭터 밝기는 변하지 않습니다.

전광판 8면에는 같은 정지 이미지가 표시됩니다. **Off**는 원래 간판으로 돌아갑니다. **Ringside**와 **Overhead**는 빈 링을 옆과 위에서 촬영한 화면입니다. **Custom**의 기본값은 링사이드 사진입니다. 직접 찍은 사진을 쓰려면 압축을 푼 폴더에서 아래 명령을 실행하고 기존 아레나 대신 새 PMP를 가져와 **Custom**을 선택합니다. 사진은 중앙을 기준으로 16:9로 잘립니다. 실시간 중계는 지원하지 않습니다.

```powershell
python -m pip install Pillow
python screen.py "photo.jpg" Arena-Custom.pmp
```

## 日本語

**[Skyline Live · ロープの自動接触](Live/README.md#日本語)**

自動接触には同梱の Skyline Live と専用 PMP を使います。以下の通常版 PMP は固定ポーズ用です。同じリングで併用しないでください。

### 通常版 PMP の使い方

ダウンロードした ZIP を一度だけ展開します。撮影に使うセットの `.pmp` を Penumbra に取り込み、小物に適用するコレクションで有効にします。グループポーズで Brio を開き、表の小物を呼び出します。倍率を 1 にして原点をキャラクターの足元に合わせ、小物の移動・回転・拡大縮小で構図を調整します。

このコレクションでは該当する小物の外見がすべて変わります。元に戻すには MOD を無効にして小物を呼び出し直します。

小物を呼び出す前に Penumbra の **Rope pose** で形を選びます。**Straight** で元に戻り、**Lean** で指定した側のロープ4本が外にたわみ、**Press down** で +Z 側が下がります。方向は小物の回転に合わせて変わります。練習室では **West**（西）、**East**（東）、**Both**（両方）を選べます。変更後は小物を再度呼び出してください。接触には反応しないので、キャラクターの位置は手動で合わせます。

アリーナでは Penumbra の **Ring only** を **On** にすると客席と背景が暗くなり、**Off** で元に戻ります。切り替えるたびに小道具を再生成してください。リング、ロープ、モニターの設定はそのままです。背景のテクスチャだけが変わるため、人物の照明は GPose で調整してください。

**Arena** ではロープとは別に **Lighting** と **Screens** を選び、小物を呼び出し直します。**Normal** は通常表示です。**Red Entrance**、**Blue Entrance**、**Both** で赤、青、両方の入場路に光の筋と床の光だまりを加えます。**Championship** ではリングにも金色の光が入ります。キャラクターの明るさは変わりません。

8 面すべてに同じ静止画が映ります。**Off** で元の看板に戻ります。**Ringside** と **Overhead** は無人のリングを横と上から見た画像です。**Custom** の初期画像はリングサイドです。写真を使うには展開先で以下のコマンドを実行し、Arena の代わりに新しい PMP を読み込んで **Custom** を選びます。写真は中央から 16:9 に切り取られます。ライブ映像には対応していません。

```powershell
python -m pip install Pillow
python screen.py "photo.jpg" Arena-Custom.pmp
```

## 简体中文

**[Skyline Live · 围绳自动接触](Live/README.md#简体中文)**

自动接触需要使用随附的 Skyline Live 插件和专用 PMP。下方普通版 PMP 使用固定姿势，同一拳台只能启用一种模式。

### 普通版 PMP

将下载的 ZIP 解压一次，把所选场景的 `.pmp` 导入 Penumbra，在应用于道具的集合中启用。进入集体动作模式，在 Brio 中创建表中对应的道具。先把缩放比例设为 1，将道具原点对准角色脚下，再移动、旋转或缩放整个场景。

该集合中的同款道具都会显示为这个场景。要恢复原貌，请停用模组并重新创建道具。

创建道具前，在 Penumbra 的 **Rope pose** 中选择围绳形状。**Straight** 恢复原状，**Lean** 让所选方向的四条围绳向外弯曲，**Press down** 下压 +Z 侧的围绳。方向随道具旋转。训练室可选 **West**（西侧）、**East**（东侧）或 **Both**（两侧）。更改后请重新创建道具。围绳不会随接触自动变形，请手动调整角色位置。

在 Penumbra 中将主赛场的 **Ring only** 设为 **On** 可调暗观众席和背景，设为 **Off** 即可恢复。每次切换后请重新生成道具。拳台、围绳和屏幕设置保持不变。此选项仅替换背景贴图，角色照明请在 GPose 中调整。

在 **Arena** 中，可以单独选择 **Lighting** 和 **Screens**，然后重新生成道具。**Normal** 恢复原状。**Red Entrance**、**Blue Entrance** 和 **Both** 分别为红方、蓝方或双方的入场通道添加光束和地面光斑。**Championship** 还会在拳台上添加金色光束。角色亮度不变。

八块屏幕显示同一张静态图片。**Off** 恢复原有招牌。**Ringside** 和 **Overhead** 分别展示空拳台的侧面和俯视画面。**Custom** 默认使用场边视角。要换成自己的照片，请在解压目录运行下方命令，导入生成的 PMP 替换 Arena，再选择 **Custom**。照片会居中裁剪为 16:9。不支持实时转播。

```powershell
python -m pip install Pillow
python screen.py "photo.jpg" Arena-Custom.pmp
```

## 繁體中文

**[Skyline Live · 圍繩自動接觸](Live/README.md#繁體中文)**

自動接觸需搭配隨附的 Skyline Live 外掛和專用 PMP。下方一般版 PMP 使用固定姿勢，同一擂台只能啟用一種模式。

### 一般版 PMP

將下載的 ZIP 解壓縮一次，把所選場景的 `.pmp` 匯入 Penumbra，並在套用於道具的集合中啟用。進入 GPose，在 Brio 中建立表內對應的道具。先將縮放比例設為 1，把道具原點對準角色腳下，再移動、旋轉或縮放整個場景。

這個集合中的同款道具都會顯示為該場景。若要還原外觀，請停用模組並重新建立道具。

建立道具前，在 Penumbra 的 **Rope pose** 選擇圍繩形狀。**Straight** 回復原狀，**Lean** 讓所選方向的四條圍繩向外彎曲，**Press down** 下壓 +Z 側的圍繩。方向會隨道具旋轉。訓練室可選 **West**（西側）、**East**（東側）或 **Both**（兩側）。變更後請重新建立道具。圍繩不會隨接觸自動變形，請手動調整角色位置。

在 Penumbra 將主場館的 **Ring only** 設為 **On** 可調暗觀眾席和背景，設為 **Off** 即可還原。每次切換後請重新生成道具。拳台、圍繩和螢幕設定維持不變。此選項只會更換背景貼圖，角色照明請在 GPose 調整。

在 **Arena** 中，可以單獨選擇 **Lighting** 和 **Screens**，再重新建立道具。**Normal** 恢復原狀。**Red Entrance**、**Blue Entrance** 和 **Both** 分別在紅方、藍方或雙方的入場通道加上光束和地面光斑。**Championship** 還會在擂台上加上金色光束。角色亮度不變。

八面螢幕顯示同一張靜態圖片。**Off** 恢復原有招牌。**Ringside** 和 **Overhead** 分別呈現無人擂台的側面和俯視畫面。**Custom** 預設使用場邊視角。若要換成自己的照片，請在解壓縮資料夾執行下方指令，匯入產生的 PMP 取代 Arena，再選擇 **Custom**。照片會以中央為準裁切為 16:9。不支援即時轉播。

```powershell
python -m pip install Pillow
python screen.py "photo.jpg" Arena-Custom.pmp
```

## Deutsch

**[Skyline Live · Automatischer Seilkontakt](Live/README.md#deutsch)**

Für automatischen Kontakt brauchst du das mitgelieferte Plugin Skyline Live und die passende Live-PMP. Die normalen PMPs verwenden feste Posen. Wähle pro Ring nur eine Variante.

### Standard-PMPs

Entpacke die ZIP-Datei einmal. Importiere die gewünschte `.pmp` in Penumbra und aktiviere sie in der Sammlung für Requisiten. Öffne Brio im Gruppenfoto-Modus und wähle die passende Requisite aus der Tabelle. Beginne mit dem Maßstab 1 und richte den Ursprung an den Füßen der Figur aus. Über die Requisite kannst du die gesamte Kulisse verschieben, drehen und skalieren.

Die Änderung gilt für alle Exemplare dieser Requisite in der Sammlung. Um das ursprüngliche Aussehen wiederherzustellen, deaktiviere die Mod und erzeuge die Requisite erneut.

Wähle in Penumbra unter **Rope pose** eine Form, bevor du die Requisite erzeugst. **Straight** spannt die Seile wieder gerade. Bei **Lean** biegen sich alle vier Seile der gewählten Seite nach außen. **Press down** drückt die Seile an der +Z-Seite nach unten. Die Achsen drehen sich mit der Requisite. Im Trainingsraum wählst du **West**, **East** (Ost) oder **Both** (beide). Erzeuge die Requisite nach jeder Änderung erneut. Bei Berührung bewegen sich die Seile nicht. Richte die Figur von Hand aus.

Stelle in Penumbra für die Arena **Ring only** auf **On**, um Tribünen und Umgebung abzudunkeln. **Off** stellt die ursprüngliche Helligkeit wieder her. Erzeuge das Requisit nach jedem Wechsel neu. Ring, Seile und Bildschirme bleiben unverändert. Die Option wechselt nur die Hintergrundtexturen. Stelle das Licht für Figuren in GPose ein.

In der **Arena** kannst du **Lighting** und **Screens** unabhängig von den Seilen wählen. Erzeuge die Requisite anschließend erneut. **Normal** zeigt die ursprüngliche Kulisse. **Red Entrance**, **Blue Entrance** und **Both** legen Lichtstrahlen und Lichtkegel auf den roten, den blauen oder beide Einmarschwege. **Championship** ergänzt goldene Strahlen über dem Ring. Die Figuren werden dabei nicht beleuchtet.

Alle acht Bildschirme zeigen dasselbe Standbild. **Off** stellt die Beschilderung wieder her. **Ringside** und **Overhead** zeigen den leeren Ring von der Seite und von oben. **Custom** zeigt zunächst die Seitenansicht. Für ein eigenes Foto führe die folgenden Befehle im entpackten Ordner aus. Importiere die neue PMP anstelle der Arena und wähle **Custom**. Das Bild wird mittig auf 16:9 zugeschnitten. Es gibt keine Liveübertragung.

```powershell
python -m pip install Pillow
python screen.py "photo.jpg" Arena-Custom.pmp
```
