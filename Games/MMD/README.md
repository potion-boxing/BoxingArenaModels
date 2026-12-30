# Skyline Boxing for MikuMikuDance

Extract the entire ZIP before opening a stage. Use the model panel's Load
button to select a PMX file. Keep its PNG files in the same folder.

[Stage scale · 배율 · 拡大縮小 · 缩放 · 縮放 · Maßstab](Scale.md)

### Lighting and rope contact in MME

In **Effect Mapping**, assign the stage folder's `Photo_Default.fx`, `Photo_Match.fx`, `Photo_Entrance.fx`, `Photo_Training.fx` or `Photo_Cinematic.fx` to the stage. Applying one to a character replaces its current effect. Keep a copy of your project. To follow an actor on the entrance walkway use **Outside Parent** on BlueAim or RedAim.

For contact, use one standard Japanese rig named `Fighter.pmx` or edit that filename in the effects using Shift-JIS. Expand Arena or Training into material subsets. Assign the matching `RopeContact_*.fx` **only** to the `Rope_` materials, including the straps. For the arena monitor's SkylineFeed pass, repeat both assignments with their `_Feed.fx` versions. To turn contact off, assign the photo effect again. Keep the stage upright and unrotated. The effect follows eight joints, cannot detect clothing or save its motion as VMD, and may miss fast or deep intersections. Use the PMX translation handles directly to key a free pose.

### MME 촬영 조명과 로프 접촉

**Effect Mapping**에서 해당 맵 폴더에 있는 `Photo_*.fx`를 무대에 적용합니다. Default는 기본 조명, Match는 링 중심, Entrance는 입장 연출, Training은 넓은 범위, Cinematic은 따뜻한 색감입니다. 캐릭터에 적용하면 기존 효과가 교체됩니다. 입장 조명은 BlueAim 또는 RedAim의 **Outside Parent**를 인물 상체에 연결하면 따라갑니다.

1. 표준 일본어 본을 쓰는 캐릭터 한 명을 `Fighter.pmx`로 불러옵니다. 파일명이 다르면 사용할 효과 파일의 `Fighter.pmx`를 실제 이름으로 바꾸고 Shift-JIS로 저장합니다.
2. 아레나나 훈련실을 재질별로 펼친 뒤 세로 띠를 포함한 **`Rope_` 재질에만** 같은 프리셋의 `RopeContact_*.fx`를 적용합니다. 해제할 때는 `Photo_*.fx`를 다시 적용합니다.
3. 아레나 전광판에도 표시하려면 **SkylineFeed** 탭에서 무대와 로프에 각각 대응하는 `_Feed.fx` 파일을 지정합니다.

무대를 회전하지 않은 상태에서 사용합니다. 몸통, 손목, 무릎과 발목의 위치를 따라 렌더링할 때 로프가 휩니다. 의상 두께와 깊게 관통한 자세는 감지하지 못할 수 있습니다. 자동 변형은 VMD에 저장되지 않습니다. 자유 조작은 PMX 로프 본을 선택하고 이동 도구로 직접 드래그한 뒤 키프레임을 등록합니다.

| Model | Standing position at the origin |
| --- | --- |
| Skyline_Arena/Skyline_Arena.pmx | Centre of the main ring |
| Skyline_Training/Skyline_Training.pmx | Centre of the west ring |
| Skyline_WeighIn/Skyline_WeighIn.pmx | Weigh-in platform |

Move Root to reposition the entire set. The conversion uses
10 MMD units per metre. Adjust the camera's clipping range if distant
parts of the arena disappear in your viewer.

The converter uses PMX 2.0 materials with diffuse PNGs and colour palettes.
It preserves the source normal maps with the other PNGs for reference.
PMX does not apply these maps or recreate the original lighting effects.
Leave creator markings and source metadata intact. See the included LICENSE
for usage terms.

### Posing ropes

In bone mode, choose a side in the display frames. Select `Main+X_1_3` and use Move along X to pull the middle of the lowest rope on the +X side. Register the bone to save a keyframe. Return its translation to zero to release the rope.

- `Main`, `West` and `East` identify the rings. The side is `+X`, `+Z`, `-X` or `-Z` in the stage's local axes.
- The first digit counts up from the bottom rope (1–4). The second selects a handle (1–5), from negative to positive along the rope. For a broad bend, move 2 and 4 about half as far as 3.
- The straps follow handles 2 and 4. Posts stay fixed. The PMX works by hand. For automatic bending during rendering, use the MME rope effect described above.

### Arena monitors and entrance lights

**Separate camera (MME preview)** — Load the new `Skyline_Arena.pmx` and just one monitor accessory. For the live angle, attach `SkylineBroadcast.x` to `Root` with position and rotation 0, scale 1. Keep the FX files beside it. Under **Broadcast**, move and keyframe `FeedCamera` and `FeedAim` to position and aim the shot. Hide the accessory to switch off the panels. The feed uses its own shader, so character materials can look different. If a model is missing, check its assignment to `SkylineFeed.fx` in **Effect Mapping → SkylineFeed**. Leave the screens hidden in this tab.

Load `SkylineScreens.x` from **Accessories** and attach it to the arena’s `Root` at zero translation and rotation, scale 1. In **Background → Screen capture**, select **Mode 1** to mirror the main view on all eight panels. If a panel is in shot, it can repeat inside itself. For a separate angle, render it first, load that 16:9 AVI as the background, turn off background AVI display and select **Mode 3**. Hide the accessory to restore the original boards.

For spotlights, keep the filename `Skyline_Arena.pmx`. In MikuMikuEffect (MME), assign `SkylineLights.fx` under **Effect Mapping → Main** to the arena and any performers to be lit. Leave the screens alone. This replaces the selected objects’ main shaders, including any custom toon or sphere effects.

- In `EntranceLights`, move `BlueLamp` and `RedLamp` to position the lights. Move `BlueAim` and `RedAim` to aim them. To follow a performer, set the corresponding Aim bone’s **Outside Parent** to the performer’s upper body, align the offset and register it.
- Under **Other** expressions, each side has `Dim` (1 turns it off), `Boost` (1 doubles power), `Wide` (1 doubles radius) and `CutR/G/B` (reduce each colour channel). For example, set `BlueCutR` to 1 to remove red from the blue entrance light. Register the bones and sliders to animate them.

In the Arena model, choose **RingOnly** under Other expressions. Set it to 1 to darken the stands or 0 to restore them. Register both values on different frames to fade between them. The ring and ropes stay bright. No MME effect is required.

## 한국어

ZIP을 전부 풀고 모델 조작 패널의 불러오기 버튼으로 원하는 맵의 PMX 파일을 엽니다. PNG는 PMX와 같은 폴더에 둡니다. 캐릭터의 발을 원점에 맞추면 아레나의 메인 링, 훈련실의 서쪽 링 또는 계체장 단상에 섭니다. 구도를 바꾸려면 맵의 Root 본을 움직입니다.

본 조작에서 `Main+X_1_3`을 선택하고 X축으로 옮기면 메인 링 +X 쪽 맨 아랫줄의 중앙이 움직입니다. 위치를 등록하면 키프레임이 저장됩니다. 이동값을 0으로 돌리면 원래 위치로 돌아갑니다.

`Main / West / East`는 링, `±X / ±Z`는 방향입니다. 첫 숫자는 아래부터 1~4번째 줄, 둘째 숫자는 줄을 따라 배치된 손잡이 1~5번입니다. 3번을 당긴 뒤 2번과 4번을 절반만큼 옮기면 넓게 휩니다. 연결끈은 2번과 4번을 따라갑니다. PMX만 불러오면 직접 조절합니다. 렌더링 중 자동으로 휘게 하려면 위의 MME 로프 효과를 적용합니다.

### 아레나 전광판과 입장 조명

**별도 중계 카메라(MME 시험판)** — 새 `Skyline_Arena.pmx`를 불러오고 전광판 액세서리는 한 가지만 사용합니다. 실시간 중계는 `SkylineBroadcast.x`를 `Root`에 연결하고 위치와 회전은 0, 배율은 1로 맞춥니다. FX 파일은 같은 폴더에 둡니다. **Broadcast**의 `FeedCamera`는 카메라 위치, `FeedAim`은 바라볼 지점입니다. 두 본을 옮기고 키프레임을 등록합니다. 액세서리를 숨기면 중계 화면이 사라집니다. 별도 셰이더를 사용하므로 인물의 재질이 다르게 보일 수 있습니다. 인물이 빠지면 **Effect Mapping → SkylineFeed**에서 해당 모델에 `SkylineFeed.fx`를 지정하고 전광판은 이 탭에서 숨겨 둡니다.

액세서리에서 `SkylineScreens.x`를 불러와 아레나의 `Root`에 연결합니다. 위치와 회전은 0, 배율은 1입니다. **배경 → 스크린 캡처 → 모드 1**을 선택하면 전광판 8개에 현재 화면이 나옵니다. 전광판이 카메라에 잡히면 화면이 반복될 수 있습니다. 다른 각도를 쓰려면 미리 촬영한 16:9 AVI를 배경으로 불러온 뒤 배경 AVI 표시를 끄고 **모드 3**을 선택합니다. 액세서리를 숨기면 원래 전광판으로 돌아갑니다.

입장 조명은 MikuMikuEffect(MME)가 필요합니다. `Skyline_Arena.pmx` 파일명을 유지하고 **Effect Mapping → Main**에서 아레나와 조명을 받을 캐릭터에만 `SkylineLights.fx`를 지정합니다. 해당 모델의 기존 메인 셰이더가 교체됩니다.

`EntranceLights`에서 `BlueLamp / RedLamp`로 광원 위치를, `BlueAim / RedAim`으로 비출 지점을 조절합니다. 캐릭터를 따라가려면 Aim 본의 외부 부모를 캐릭터 상체 본으로 지정하고 위치를 맞춘 뒤 등록합니다. 표정의 **기타**에서 각 색상별로 `Dim`을 1로 올리면 꺼지고 `Boost`와 `Wide`를 1로 올리면 각각 밝기와 반경이 두 배가 됩니다. `CutR/G/B`로 빨강·초록·파랑을 줄일 수 있습니다. 본과 표정은 각각 키프레임을 등록합니다.

아레나의 기타 표정에서 **RingOnly**를 선택합니다. 1로 올리면 링과 로프의 밝기를 유지하면서 관중석이 어두워집니다. 0으로 내리면 원래대로 돌아옵니다. 두 값을 다른 프레임에 등록하면 서서히 전환됩니다. MME 없이도 작동합니다.

## 日本語

ZIP をすべて展開し、モデル操作パネルの「読込」からステージの PMX を開きます。PNG は PMX と同じフォルダーに置いてください。原点に足元を合わせると、メインリング、練習室の西側リング、または計量台の上に立てます。ステージ全体は Root ボーンで移動できます。

ボーン操作で `Main+X_1_3` を選び、X 軸に沿って動かすと、メインリングの +X 側の最下段が中央から曲がります。登録するとキーが残ります。移動量をゼロに戻すと元の位置に戻ります。

`Main / West / East` はリング、`±X / ±Z` は方向です。最初の数字は下から数えた段（1～4）、次は操作点（1～5）です。中央の 3 に合わせて 2 と 4 を半分ほど動かすと、広くしなります。縦のベルトは 2 と 4 に追従します。PMX単体では手動で調整します。自動でしならせる場合は、MMEで「Rope_」の材質に「RopeContact_*.fx」を割り当てます。

### アリーナのスクリーンと入場照明

**独立カメラ（MME 試験版）** — 新しい `Skyline_Arena.pmx` を読み込み、スクリーン用アクセサリは一つだけ使います。生中継には `SkylineBroadcast.x` を `Root` に接続し、位置と回転を 0、倍率を 1 にします。FX は同じフォルダーに置きます。**Broadcast** の `FeedCamera` で位置、`FeedAim` で注視点を決めて登録します。アクセサリを非表示にすると元の看板に戻ります。専用シェーダーのため質感が異なる場合があります。人物が映らない場合は **Effect Mapping → SkylineFeed** で人物に `SkylineFeed.fx` を割り当て、このタブではスクリーンを非表示にします。

アクセサリ操作で `SkylineScreens.x` を読み込み、アリーナの `Root` に付けます。位置と回転は 0、倍率は 1 です。「背景」→「スクリーン用キャプチャ」でモード 1 を選ぶと、8 面に現在の映像が映ります。画面内にスクリーンが入ると映像が繰り返し映ります。別アングルを使う場合は、事前に出力した 16:9 の AVI を背景に読み込み、背景 AVI の表示を切ってモード 3 にします。アクセサリを非表示にすると元の看板に戻ります。

照明には MikuMikuEffect（MME）を使います。`Skyline_Arena.pmx` の名前は変えず、エフェクト割当の Main でアリーナと照らすモデルだけに `SkylineLights.fx` を指定します。選んだモデルのメインシェーダーが置き換わります。

`EntranceLights` の `BlueLamp / RedLamp` で光源を、`BlueAim / RedAim` で照射先を動かします。人物を追う場合は Aim の外部親を人物の上半身ボーンに設定し、位置を合わせて登録します。表情の「その他」で各色の `Dim` を 1 にすると消灯し、`Boost` は明るさ、`Wide` は半径が 1 で 2 倍になります。`CutR/G/B` で赤・緑・青を個別に弱められます。ボーンと表情をそれぞれ登録してください。

アリーナの表情操作で「その他」から **RingOnly** を選びます。1 で客席が暗くなり、0 で元に戻ります。リングとロープの明るさは変わりません。MME は不要です。

## 简体中文

完整解压 ZIP，在模型操作面板中载入场景的 PMX 文件。请将 PNG 保留在同一文件夹中。把角色脚底对准原点，即可站在主擂台、训练室西侧擂台或称重台上。移动 Root 骨骼可调整整个场景的位置。

在骨骼操作中选择 `Main+X_1_3` 并沿 X 轴移动，即可拉动主擂台 +X 侧最下层围绳的中点。注册骨骼以保存关键帧，位移归零即可复位。

`Main / West / East` 表示擂台，`±X / ±Z` 表示方向。第一个数字是从下往上的层数（1–4），第二个是控制点（1–5）。拉动中间的 3 号点，再将 2 和 4 移动一半的距离，弯曲范围会更大。连接带跟随 2 和 4。单独加载 PMX 时需要手动调整。如需自动弯曲，请在 MME 中为 Rope_ 材质指定 RopeContact_*.fx。

### 主场馆的屏幕和入场灯光

**独立机位（MME 试用版）** — 载入新版 `Skyline_Arena.pmx`，两种屏幕配件只选一种。实时转播请将 `SkylineBroadcast.x` 绑定到 `Root`，位置和旋转设为 0，缩放设为 1。FX 文件留在同一目录。移动 **Broadcast** 中的 `FeedCamera` 和 `FeedAim` 来调整机位和目标，分别注册关键帧。隐藏配件即可恢复原来的看板。转播使用独立着色器，人物材质可能有差异。若人物未显示，在 **Effect Mapping → SkylineFeed** 中为其指定 `SkylineFeed.fx`，并在此页隐藏屏幕。

在饰品面板载入 `SkylineScreens.x`，绑定到场馆的 `Root`，位置和旋转设为 0，缩放设为 1。在背景菜单的屏幕捕捉中选择模式 1，八块屏幕会同步显示当前画面。屏幕入镜时可能出现画面嵌套。若要播放另一个机位的画面，先把它导出为 16:9 AVI，载入背景 AVI 后关闭背景视频显示，再选模式 3。隐藏饰品即可恢复原来的看板。

灯光需要 MikuMikuEffect（MME）。保留文件名 `Skyline_Arena.pmx`，在 **Effect Mapping → Main** 中只给场馆和需要照明的角色指定 `SkylineLights.fx`。这会替换所选模型的主着色器。

在 `EntranceLights` 中移动 `BlueLamp / RedLamp` 调整灯位，移动 `BlueAim / RedAim` 调整照射目标。要跟随角色，可将 Aim 的外部父骨骼设为角色的上半身骨骼，调整偏移后注册。在表情的“其他”中，两侧各有一组滑块。`Dim` 调到 1 即可关灯，`Boost` 和 `Wide` 调到 1 可分别将亮度和半径加倍。`CutR/G/B` 可分别减弱红、绿、蓝通道。请分别注册骨骼和表情的关键帧。

在主赛场的「其他」表情中选择 **RingOnly**。设为 1 可调暗观众席，设为 0 可恢复原亮度。拳台和围绳亮度不变，无需 MME。

## 繁體中文

完整解壓縮 ZIP，在模型操作面板載入場景的 PMX 檔。請將 PNG 留在同一資料夾。將角色腳底對準原點，即可站在主擂台、訓練室西側擂台或過磅台上。移動 Root 骨骼即可調整整個場景的位置。

在骨骼操作中選擇 `Main+X_1_3` 並沿 X 軸移動，即可拉動主擂台 +X 側最下層圍繩的中點。登錄骨骼以儲存關鍵影格，位移歸零即可復位。

`Main / West / East` 表示擂台，`±X / ±Z` 表示方向。第一個數字是由下往上的層數（1–4），第二個是控制點（1–5）。拉動中間的 3 號點，再將 2 和 4 移動一半的距離，彎曲範圍會更大。連接帶跟隨 2 和 4。單獨載入 PMX 時需手動調整。如需自動彎曲，請在 MME 中為 Rope_ 材質指定 RopeContact_*.fx。

### 主場館的螢幕和進場燈光

**獨立機位（MME 試用版）** — 載入新版 `Skyline_Arena.pmx`，兩種螢幕配件只選一種。即時轉播請將 `SkylineBroadcast.x` 連到 `Root`，位置和旋轉設為 0，縮放設為 1。FX 檔案留在同一資料夾。移動 **Broadcast** 中的 `FeedCamera` 和 `FeedAim` 調整機位和目標，分別登錄關鍵影格。隱藏配件即可恢復原本的看板。轉播使用獨立著色器，人物材質可能有差異。若人物未顯示，在 **Effect Mapping → SkylineFeed** 中為其指定 `SkylineFeed.fx`，並在此頁隱藏螢幕。

在配件面板載入 `SkylineScreens.x`，連到場館的 `Root`，位置和旋轉設為 0，縮放設為 1。在背景選單的螢幕擷取中選擇模式 1，八面螢幕會同步顯示目前畫面。螢幕入鏡時可能出現重複的畫面。若要播放另一個角度，先將該鏡頭匯出成 16:9 AVI，載入背景 AVI 後關閉背景影片顯示，再選模式 3。隱藏配件即可恢復原本的看板。

燈光需要 MikuMikuEffect（MME）。保留檔名 `Skyline_Arena.pmx`，在 **Effect Mapping → Main** 中只為場館和需要照明的角色指定 `SkylineLights.fx`。這會取代所選模型的主著色器。

在 `EntranceLights` 中移動 `BlueLamp / RedLamp` 調整燈位，移動 `BlueAim / RedAim` 調整照射目標。若要跟隨角色，將 Aim 的外部父骨骼設為角色的上半身骨骼，調整偏移後登錄。在表情的「其他」中，兩側各有一組滑桿。`Dim` 調到 1 即可關燈，`Boost` 和 `Wide` 調到 1 可分別將亮度和半徑加倍。`CutR/G/B` 可分別減弱紅、綠、藍色頻道。請分別登錄骨骼和表情的關鍵影格。

在主場館的「其他」表情中選擇 **RingOnly**。設為 1 可調暗觀眾席，設為 0 可恢復原本的亮度。拳台和圍繩亮度不變，無需 MME。

## Deutsch

Entpacke das gesamte ZIP-Archiv und lade die PMX-Datei über die Modellsteuerung. Lass die PNG-Dateien im selben Ordner. Am Ursprung stehen die Füße der Figur auf dem Hauptring, dem westlichen Trainingsring oder dem Wiegepodest. Über den Root-Knochen kannst du die ganze Kulisse verschieben.

Wähle in der Knochensteuerung `Main+X_1_3` und verschiebe den Knochen entlang der X-Achse. So ziehst du am Mittelpunkt des untersten Seils auf der +X-Seite des Hauptrings. Registriere die Position als Keyframe. Setze die Verschiebung auf null, um das Seil zurückzusetzen.

`Main / West / East` bezeichnet den Ring, `±X / ±Z` die Seite. Die erste Ziffer zählt die Seile von unten (1–4), die zweite die Griffpunkte (1–5). Für einen breiteren Bogen verschiebe 2 und 4 halb so weit wie 3. Die Verbindungsbänder folgen 2 und 4. Mit der PMX allein stellst du den Kontakt von Hand ein. Für die automatische Biegung weise den Rope_-Materialien in MME den passenden Effekt RopeContact_*.fx zu.

### Bildschirme und Einlauflicht in der Arena

**Separate Kamera (MME-Vorschau)** — Lade die neue `Skyline_Arena.pmx` und nur eines der beiden Monitorobjekte. Für die Liveansicht verbindest du `SkylineBroadcast.x` mit `Root` (Position und Drehung 0, Skalierung 1). Lass die FX-Dateien im selben Ordner. Verschiebe unter **Broadcast** die Knochen `FeedCamera` und `FeedAim` für Position und Blickziel. Registriere beide als Keyframes. Blende das Zubehör aus, um die Tafeln wieder zu sehen. Der eigene Shader kann Materialien anders darstellen. Fehlt eine Figur, weise ihr unter **Effect Mapping → SkylineFeed** die Datei `SkylineFeed.fx` zu. Lass die Monitore in diesem Reiter ausgeblendet.

Lade `SkylineScreens.x` als Zubehör und verbinde es mit `Root` der Arena. Belasse Position und Drehung bei 0 und die Skalierung bei 1. Wähle im Hintergrundmenü für die Bildschirmaufnahme Modus 1. Alle acht Bildschirme zeigen die aktuelle Ansicht. Kommt ein Bildschirm ins Bild, kann sich sein Inhalt wiederholen. Für eine zweite Perspektive lade eine vorab gerenderte 16:9-AVI als Hintergrund, schalte die Hintergrundanzeige der AVI aus und wähle Modus 3. Blende das Zubehör für die ursprünglichen Tafeln aus.

Für das Licht brauchst du MikuMikuEffect (MME). Behalte den Dateinamen `Skyline_Arena.pmx` bei. Weise unter **Effect Mapping → Main** nur der Arena und den zu beleuchtenden Figuren `SkylineLights.fx` zu. Damit ersetzt du deren bisherige Hauptshader.

Verschiebe unter `EntranceLights` die Lichtquellen `BlueLamp / RedLamp` und die Zielpunkte `BlueAim / RedAim`. Für ein Verfolgerlicht wähle am Aim-Knochen unter **Outside Parent** den Oberkörperknochen der Figur, passe den Versatz an und registriere ihn. Unter **Other** findest du für beide Seiten eigene Regler. Bei 1 schaltet `Dim` das Licht aus, `Boost` verdoppelt die Helligkeit und `Wide` den Radius. Mit `CutR/G/B` verringerst du den Rot-, Grün- oder Blauanteil. Registriere Knochen und Regler getrennt als Keyframes.

Wähle in der Arena unter den sonstigen Gesichtsausdrücken **RingOnly**. Mit 1 dunkelst du die Tribünen ab, mit 0 stellst du die Helligkeit wieder her. Ring und Seile bleiben hell. Du brauchst dafür kein MME.
