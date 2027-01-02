# Skyline Boxing for Custom Order Maid 3D 2.5 · 1.3.3

**Live feed · Ctrl + Shift** — Enable Live feed in Arena with the B panel. Hold W/A/S/D to pan, arrows to orbit and tilt, Page Up/Down to zoom in/out. Home restores the Side shot. Manual movement switches Auto to Custom. Choose Auto to resume automatic cuts. The panel can be hidden.

**중계 카메라 · Ctrl + Shift** — 아레나에서 B로 패널을 열고 Live feed를 켜세요. WASD로 상하좌우 이동, 방향키로 회전과 기울기, Page Up/Down으로 확대·축소, Home으로 Side 구도를 복원합니다. 조작하면 Custom으로 전환됩니다. 자동 전환을 재개하려면 Auto를 선택하세요. 패널을 숨겨도 조작할 수 있습니다.

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

```text
SkylineBoxing-COM3D25-1.3.3.zip
├── BepInEx/plugins/SkylineBoxingCOM3D25/
│   ├── SkylineCore.dll
│   ├── SkylineRopes.dll
│   ├── SkylineLighting.dll
│   ├── SkylineBroadcast.dll
│   ├── Arena.skymap
│   ├── Training.skymap
│   └── WeighIn.skymap
├── Mod/SkylineBoxing/
│   ├── skyline_boxing_ring.menu + .model + _i.tex
│   ├── skyline_boxing_venue.menu + .model + _i.tex
│   ├── skyline_boxing_arena.menu + .model + _i.tex
│   ├── skyline_boxing_training.menu + .model + _i.tex
│   └── skyline_boxing_weighin.menu + .model + _i.tex
├── SkylineBoxingCOM3D25-README.md
└── SkylineBoxingCOM3D25-LICENSE.txt
```

```text
COM3D2.5/
├── COM3D2x64.exe / COM3D2OHx64.exe
├── BepInEx/
│   └── plugins/
│       └── SkylineBoxingCOM3D25/
│           ├── SkylineCore.dll
│           ├── SkylineRopes.dll
│           ├── SkylineLighting.dll
│           ├── SkylineBroadcast.dll
│           ├── Arena.skymap
│           ├── Training.skymap
│           └── WeighIn.skymap
├── Mod/SkylineBoxing/
│   ├── skyline_boxing_ring.menu + .model + _i.tex
│   ├── skyline_boxing_venue.menu + .model + _i.tex
│   ├── skyline_boxing_arena.menu + .model + _i.tex
│   ├── skyline_boxing_training.menu + .model + _i.tex
│   └── skyline_boxing_weighin.menu + .model + _i.tex
├── SkylineBoxingCOM3D25-README.md
└── SkylineBoxingCOM3D25-LICENSE.txt
```

| Ctrl + Shift + | English | 한국어 | 日本語 | 简体中文 | 繁體中文 | Deutsch |
|---|---|---|---|---|---|---|
| 1 | Arena | 아레나 | アリーナ | 主赛场 | 主場館 | Arena |
| 2 | Training Room | 훈련실 | 練習場 | 训练馆 | 訓練館 | Trainingsraum |
| 3 | Weigh-In | 계체장 | 計量会場 | 称重区 | 過磅區 | Wiegen |
| Backspace | Remove set | 배경 제거 | 背景を外す | 移除背景 | 移除背景 | Kulisse entfernen |
| R | Rope controls | 로프 조작창 | ロープ操作 | 围绳面板 | 圍繩面板 | Ringseile |
| L | Lighting | 조명 | 照明 | 灯光 | 燈光 | Beleuchtung |
| B | Broadcast | 중계 화면 | 中継画面 | 转播画面 | 轉播畫面 | Übertragung |
| K | Crowd | 관중 | 観客 | 观众 | 觀眾 | Publikum |
| 5 | Ceiling | 천장 | 天井 | 天花板 | 天花板 | Decke |
| 6 | Walls | 벽 | 壁 | 墙壁 | 牆面 | Wände |
| 7 | Focus / origin | 촬영 위치 / 원점 | 撮影位置 / 原点 | 拍摄位置 / 原点 | 拍攝位置 / 原點 | Aufnahmeort / Ursprung |
| − / = | Smaller / larger | 축소 / 확대 | 縮小 / 拡大 | 缩小 / 放大 | 縮小 / 放大 | Kleiner / größer |
| 8 | 1× / 10× | 배율 전환 | 倍率切替 | 切换比例 | 切換比例 | Maßstab |
| 9 | Reset placement | 배치 초기화 | 配置をリセット | 重置位置和比例 | 重設位置與比例 | Position und Größe zurücksetzen |

## English

### First installation

1. Under [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/com3d25-v1.3.3), download `SkylineBoxing-COM3D25-1.3.3.zip`. Skip the source archives.
2. Close COM3D2.5. Back up saves, settings and any older Skyline files outside the installation folder.
3. Use the folder containing `COM3D2x64.exe / COM3D2OHx64.exe`. If BepInEx 5 works, keep it. Otherwise extract the matching Windows x64 ZIP from [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) here. Launch once and exit. Check for `BepInEx/config/BepInEx.cfg` before continuing. If another loader owns winhttp.dll, check compatibility first.
4. Extract the Skyline ZIP beside `COM3D2x64.exe / COM3D2OHx64.exe`. Merge matching folders. Check this path relative to the executable
   - `BepInEx/plugins/SkylineBoxingCOM3D25/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingCOM3D25/Arena.skymap`
   - `Mod/SkylineBoxing/skyline_boxing_arena.menu`
5. In COM3D2.5, open Arena with **Ctrl + Shift + 1**. Press Ctrl + Shift + R. The rope panel should open.

**If something is missing**

If the panel is missing, look for a nested BepInEx/BepInEx folder and check BepInEx/LogOutput.log for Skyline errors.

**Update or uninstall**

Close the game and move only these Skyline files or folders out of the game directory. Keep other mods and loaders. For updates, install the new complete ZIP after this step.

- `BepInEx/plugins/SkylineBoxingCOM3D25/`
- `Mod/SkylineBoxing/`

### Controls and details

In the rope panel, turn on **Free mode** to drag farther up, down or sideways and extend the FK and offset ranges. The posts stay fixed. Each ring has separate normal and free pose slots. Turn it off to return to your normal pose.

On any map, open **Ctrl + Shift + L → Photo**, turn on **Photo lights** and choose Default / Match / Entrance / Training / Cinematic. Moving a slider switches to Custom. Turn Photo lights off to restore the previous lighting. In Arena, use **Ring only** independently or switch to **Entrances** for the walkway lights.

Use **Ctrl + Shift + K** to show or hide the crowd. On the first launch after updating, the old C shortcut moves to K unless K already removes the background.

After the first launch, close the game and edit `BepInEx/config/potion.boxing.skyline.com3d2.cfg`. Change the last key for each Ctrl + Shift shortcut under `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`). Use None to disable a shortcut.

Close COM3D2.5 (3.x, Unity 2022.3). Install BepInEx 5. Remove the old `BepInEx/plugins/SkylineBoxingCOM3D25/` and `Mod/SkylineBoxing/` folders if present. Unzip the full package into the game folder.

If you installed the COM3D2 build in this game, remove its `BepInEx/plugins/SkylineBoxingCOM3D2/` folder first. **Training** and **Weigh-In** are also in the background list. **Ctrl + Shift + 9** places the mat or podium under a character at the origin. Your pose stays in place.

In Photo Mode, choose **Skyline Boxing - Arena** for the full set or **Skyline Boxing - Venue** for the empty venue. With SkylineCore installed, open Back Accessories to add Ring, Arena without ring, Arena with ring, Training Room or Weigh-In. Choose one source for each part to avoid duplicates. Use a shadow-casting light and enable shadows in the game. The rope rig provides FK pivots and IK targets (A, Center, B).

Keep **SkylineCore.dll** and the three map files. You can remove **SkylineRopes.dll**, **SkylineLighting.dll** or **SkylineBroadcast.dll** if you do not use that feature. Use only DLLs from this game’s ZIP.

In Arena, **Ctrl + Shift + L** controls the blue and red entrance lights. Choose an entrance, then cycle through characters with **Next target**. Auto follows the first character detected on that walkway. RGB is per entrance. Intensity, radius and range affect both. Turn on **Ring only** to dim the audience and venue while keeping the ring lit. Turn it off to restore the original brightness.

**Ctrl + Shift + B** opens Broadcast. Turn on **Live feed** to show the same picture on eight screens. Auto follows an entrance, then cycles through three ring views. **Use current Studio view** saves the current perspective as Custom for this session. Hide closes the panel. Turn off Live feed to stop rendering.

**Ctrl + Shift + R** opens the panel in Arena and Training Room. Drag a rope in either practice ring. Use **West / East** to select a ring for FK edits. **Auto contact** reacts to characters on both rings. In **Drag rope**, left-drag the turquoise marker. From straight ahead, drag right to push out or left to pull in. You can press or release Shift mid-drag. With Shift held, drag up to push out or down to pull in. Esc cancels. Use **FK bones** for individual joints. **Hold bend** freezes automatic contact on the selected ring. **Release bend** removes it and keeps manual edits. **Save ring pose** saves the visible bend even during live contact, one preset per ring and mode. **Load ring pose** restores saved contact as held.

## 한국어

### 처음 설치하기

1. [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/com3d25-v1.3.3)에서 `SkylineBoxing-COM3D25-1.3.3.zip` 파일을 받습니다. Source code는 필요 없습니다.
2. COM3D2.5 실행을 종료하고 세이브, 설정, 기존 Skyline 파일을 설치 폴더 밖에 복사해 둡니다.
3. `COM3D2x64.exe / COM3D2OHx64.exe` 파일이 있는 폴더가 기준입니다. BepInEx 5가 이미 작동하면 그대로 사용합니다. 처음이라면 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)에서 Windows x64 ZIP을 받아 이 폴더에 풉니다. 게임을 한 번 실행하고 종료한 뒤 `BepInEx/config/BepInEx.cfg` 파일을 확인합니다. 다른 로더의 winhttp.dll은 덮어쓰지 마십시오.
4. Skyline ZIP을 `COM3D2x64.exe / COM3D2OHx64.exe` 옆에 풀고 이름이 같은 폴더끼리 합칩니다. 실행 파일 위치에서 다음 경로를 확인합니다
   - `BepInEx/plugins/SkylineBoxingCOM3D25/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingCOM3D25/Arena.skymap`
   - `Mod/SkylineBoxing/skyline_boxing_arena.menu`
5. COM3D2.5에서 **Ctrl + Shift + 1** 항목으로 아레나를 불러옵니다. Ctrl + Shift + R로 로프 창이 열리는지 확인합니다.

**문제가 생기면**

창이 열리지 않으면 BepInEx/BepInEx처럼 폴더가 중복됐는지 확인하고 BepInEx/LogOutput.log에서 Skyline 오류를 찾습니다.

**업데이트와 삭제**

게임 종료 후 아래 Skyline 항목만 게임 폴더 밖으로 옮깁니다. 다른 모드와 로더는 유지합니다. 업데이트할 때는 그다음 새 ZIP 전체를 설치합니다.

- `BepInEx/plugins/SkylineBoxingCOM3D25/`
- `Mod/SkylineBoxing/`

### 조작법과 세부 설정

로프 패널에서 **Free mode**를 켜면 위아래와 안팎으로 더 멀리 당길 수 있고 FK 각도와 오프셋 범위도 넓어집니다. 양 끝은 기둥에 고정됩니다. 링마다 두 모드의 포즈를 따로 저장하며, 끄면 일반 모드의 포즈로 돌아갑니다.

세 맵에서 **Ctrl + Shift + L → Photo**를 열고 **Photo lights**를 켠 뒤 Default / Match / Entrance / Training / Cinematic 중 하나를 선택합니다. 슬라이더를 움직이면 Custom으로 전환됩니다. Photo lights를 끄면 이전 조명으로 돌아갑니다. 아레나의 **Ring only**는 따로 켤 수 있습니다. 입장로 조명은 **Entrances**에서 조절합니다.

**Ctrl + Shift + K**로 관중을 표시하거나 숨깁니다. 업데이트 후 첫 실행 시 기존 C가 K로 바뀝니다. 배경 제거에 K를 사용 중이면 기존 설정을 유지합니다.

첫 실행 후 게임을 종료하고 `BepInEx/config/potion.boxing.skyline.com3d2.cfg`의 `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`)에서 Ctrl + Shift와 함께 누를 키를 변경합니다. None으로 지정하면 해당 단축키가 꺼집니다.

커오메 2.5(3.x, Unity 2022.3)을 종료하고 BepInEx 5를 설치합니다. 이전 버전이 있다면 `BepInEx/plugins/SkylineBoxingCOM3D25/`와 `Mod/SkylineBoxing/` 폴더를 삭제한 뒤 게임 폴더에 ZIP을 풉니다.

이 게임에 커오메 2용 플러그인을 설치했다면 `BepInEx/plugins/SkylineBoxingCOM3D2/` 폴더도 제거합니다. 배경 목록에는 **Training**과 **Weigh-In**도 있습니다. **Ctrl + Shift + 9**를 누르면 캐릭터의 포즈를 유지한 채 링 매트나 계체 단상이 원점에 맞춰집니다.

기본 포토 모드의 배경 목록에서 **Skyline Boxing - Arena**를 선택하면 링이 포함됩니다. 링을 빼려면 **Skyline Boxing - Venue**를 선택합니다. SkylineCore를 설치하면 등 액세서리에서 링, 링 없는 경기장, 링이 있는 경기장, 훈련실(Training Room), 계체장(Weigh-In)을 각각 선택할 수 있습니다. 같은 부품을 배경과 액세서리로 동시에 불러오면 겹칩니다. 그림자는 게임 설정과 광원에서 모두 켜야 합니다. 각 로프에는 FK 본과 IK 타깃(A, Center, B)이 있습니다.

**SkylineCore.dll**과 맵 파일 세 개는 필수입니다. 로프·조명·중계 중 쓰지 않는 기능은 해당 DLL만 삭제할 수 있습니다. 파일명이 같아도 다른 게임용 DLL과 섞지 마십시오.

아레나에서 **Ctrl + Shift + L**로 조명 창을 엽니다. 입장로를 고른 뒤 **Next target**으로 캐릭터를 지정합니다. Auto는 해당 입장로에서 감지한 첫 캐릭터를 따라갑니다. 색상은 입장로별로, 밝기·반경·거리는 양쪽에 함께 적용됩니다. **Ring only**를 켜면 링 밝기는 유지되고 관중석과 배경이 어두워집니다. 끄면 원래 밝기로 돌아옵니다.

**Ctrl + Shift + B**를 누른 뒤 **Live feed**를 켜면 전광판 8면에 같은 영상이 나옵니다. Auto는 입장 장면을 따라가다가 링 구도 세 개를 번갈아 보여줍니다. **Use current Studio view**는 현재 원근 카메라 구도를 Custom에 임시로 복사합니다. Hide는 창만 닫습니다. 중계를 멈추려면 Live feed를 끕니다.

아레나와 훈련실에서 **Ctrl + Shift + R**로 로프 조작창을 엽니다. 훈련실에서는 양쪽 링의 로프를 바로 드래그할 수 있습니다. FK를 조절할 때는 **West / East**로 링을 선택합니다. **Auto contact**는 두 링 모두에서 작동합니다.

**Drag rope**에서 민트색 표시를 마우스 왼쪽 버튼으로 당깁니다. 정면에서는 오른쪽으로 끌면 바깥쪽으로, 왼쪽으로 끌면 안쪽으로 움직입니다. 드래그 중에도 Shift를 누르거나 뗄 수 있습니다. Shift를 누른 채 위로 끌면 링 바깥쪽으로, 아래로 끌면 안쪽으로 움직입니다. Esc로 취소합니다. **FK bones**에서 개별 본을 조절할 수 있습니다. **Hold bend**로 선택한 링의 자동 휘어짐을 고정하면 캐릭터를 옮겨도 유지됩니다. **Release bend**로 풀어도 수동 편집은 남습니다. **Save ring pose**는 고정하지 않아도 현재 휘어짐을 링과 모드별로 한 개씩 저장합니다. **Load ring pose**로 불러오면 저장된 자동 휘어짐이 고정됩니다.

## 日本語

### 初めての導入

1. [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/com3d25-v1.3.3) から `SkylineBoxing-COM3D25-1.3.3.zip` をダウンロードします。ソースコードは不要です。
2. COM3D2.5 を終了し、セーブデータ、設定、旧版の Skyline ファイルを別の場所にバックアップします。
3. `COM3D2x64.exe / COM3D2OHx64.exe` のあるフォルダーを使います。BepInEx 5 が動いていれば再導入は不要です。初回は [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) の Windows x64 版をここに展開します。一度起動して終了し、`BepInEx/config/BepInEx.cfg` ができたか確認します。別のローダーの winhttp.dll は上書きしないでください。
4. Skyline の ZIP を `COM3D2x64.exe / COM3D2OHx64.exe` と同じ場所に展開し、同名フォルダーを統合します。実行ファイルから見た確認先は次のとおりです
   - `BepInEx/plugins/SkylineBoxingCOM3D25/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingCOM3D25/Arena.skymap`
   - `Mod/SkylineBoxing/skyline_boxing_arena.menu`
5. COM3D2.5 で **Ctrl + Shift + 1** を使いアリーナを開きます。Ctrl + Shift + R でロープパネルが開けば成功です。

**うまくいかないとき**

パネルが開かない場合は BepInEx/BepInEx の二重配置と BepInEx/LogOutput.log の Skyline エラーを確認します。

**更新と削除**

終了後、以下の Skyline 項目だけをゲーム外に移します。他の MOD やローダーは残します。更新時は続けて新版の ZIP 全体を導入します。

- `BepInEx/plugins/SkylineBoxingCOM3D25/`
- `Mod/SkylineBoxing/`

### 操作と設定

ロープパネルの **Free mode** をオンにすると、上下や内外に大きく引っ張れます。FK とオフセットの調整範囲も広がります。両端は固定です。ポーズはリングごとに通常用と自由操作用に分けて保存され、オフにすると通常のポーズに戻ります。

どのマップでも **Ctrl + Shift + L → Photo** で **Photo lights** をオンにし、Default / Match / Entrance / Training / Cinematic から選びます。スライダーを動かすと Custom に切り替わります。オフにすると元の照明に戻ります。アリーナの **Ring only** は独立して使えます。入場照明は **Entrances** で調整します。

**Ctrl + Shift + K** で観客の表示を切り替えます。更新後の初回起動時に C から K に変わります。背景の削除に K を割り当てている場合は変更されません。

初回起動後にゲームを終了し、`BepInEx/config/potion.boxing.skyline.com3d2.cfg` の `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) で Ctrl + Shift と組み合わせるキーを変更できます。None で無効になります。

COM3D2.5（3.x, Unity 2022.3）を終了し、BepInEx 5 を導入します。旧版の `BepInEx/plugins/SkylineBoxingCOM3D25/` と `Mod/SkylineBoxing/` があれば削除し、ゲームフォルダーに ZIP を展開します。

同じゲームに旧COM3D2版を入れていた場合は、`BepInEx/plugins/SkylineBoxingCOM3D2/` も削除してください。背景一覧には **Training** と **Weigh-In** もあります。**Ctrl + Shift + 9** でポーズを変えずにマットや計量台を原点に合わせます。

公式撮影モードでは、背景の **Skyline Boxing - Arena** がリング付き、**Skyline Boxing - Venue** が会場のみです。SkylineCore を導入すると、背中アクセサリーからリング、会場、リング付き会場、練習場（Training Room）、計量会場（Weigh-In）を個別に選べます。背景と同じものを重ねずに使ってください。影はゲーム設定と光源の両方で有効にします。各ロープに FK ボーンと IK ターゲット（A、Center、B）があります。

**SkylineCore.dll** と3つのマップは必須です。ロープ・照明・中継は不要な機能の DLL を外せます。同名でも他のゲーム用の DLL は使えません。

アリーナで **Ctrl + Shift + L** を押し、入場口を選びます。**Next target** で追尾する人物を指定できます。Auto では入場路で最初に検出した人物を追います。色は入場口ごとに、明るさ・半径・距離は両側まとめて調整します。 **Ring only** をオンにするとリングの明るさを保ったまま客席と背景が暗くなります。オフで元に戻ります。

**Ctrl + Shift + B** で **Live feed** をオンにすると、8面に同じ映像が映ります。Auto は入場を追い、通常はリングの3つの画角を切り替えます。**Use current Studio view** で現在の透視カメラの構図を一時的に Custom に取り込めます。Hide はパネルだけを閉じます。停止は Live feed をオフにします。

**Ctrl + Shift + R** でロープを操作します。練習場ではどちらのリングでもロープを直接ドラッグできます。FKの調整は **West / East** でリングを選びます。**Auto contact** は両方のリングで有効です。**Drag rope** で水色の印を左ドラッグします。正面では右に引くと外側、左に引くと内側に動きます。ドラッグ中でも Shift を切り替えられます。押したまま上に引くと外側、下に引くと内側に動きます。Esc で取り消します。**FK bones** で個別に調整します。**Hold bend** で選択中のリングの接触変形を固定します。**Release bend** で解除しても手動調整は残ります。**Save ring pose** は固定前でも現在の変形をリングとモードごとに1件保存し、**Load ring pose** は接触変形を固定して復元します。

## 简体中文

### 首次安装

1. 在 [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/com3d25-v1.3.3) 下载 `SkylineBoxing-COM3D25-1.3.3.zip`，无需下载源码。
2. 关闭 COM3D2.5，将存档、设置和旧版 Skyline 文件备份到安装目录外。
3. 找到 `COM3D2x64.exe / COM3D2OHx64.exe` 所在目录。已有可用的 BepInEx 5 可直接沿用。首次安装请将 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) 的 Windows x64 版解压至此。启动并退出游戏，确认已生成 `BepInEx/config/BepInEx.cfg`。请勿覆盖其他加载器的 winhttp.dll。
4. 将 Skyline ZIP 解压到 `COM3D2x64.exe / COM3D2OHx64.exe` 所在目录，合并同名文件夹。检查以下相对路径
   - `BepInEx/plugins/SkylineBoxingCOM3D25/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingCOM3D25/Arena.skymap`
   - `Mod/SkylineBoxing/skyline_boxing_arena.menu`
5. 在 COM3D2.5 中用 **Ctrl + Shift + 1** 打开主赛场。按 Ctrl + Shift + R 确认围绳面板出现。

**常见问题**

若没有面板，检查是否多了一层 BepInEx/BepInEx，并查看 BepInEx/LogOutput.log 中的 Skyline 错误。

**更新与卸载**

退出游戏后，只移出以下 Skyline 项目，保留其他模组和加载器。更新时再安装新版完整 ZIP。

- `BepInEx/plugins/SkylineBoxingCOM3D25/`
- `Mod/SkylineBoxing/`

### 操作和设置

在绳索面板中打开 **Free mode**，可向上、下、内、外拉得更远，FK 和偏移量的调节范围也会扩大。绳索两端保持固定。每个擂台的两种模式各自保存姿势，关闭后恢复普通模式的姿势。

在任意地图按 **Ctrl + Shift + L → Photo**，打开 **Photo lights** 并选择 Default / Match / Entrance / Training / Cinematic。拖动滑块会切换到 Custom。关闭后恢复原有灯光。主场馆的 **Ring only** 可单独开关。入场灯光在 **Entrances** 中调节。

按 **Ctrl + Shift + K** 显示或隐藏观众。更新后首次启动时，原来的 C 会改为 K。如果已用 K 移除背景，则保留原设置。

首次启动后退出游戏，在 `BepInEx/config/potion.boxing.skyline.com3d2.cfg` 的 `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) 下修改与 Ctrl + Shift 搭配的按键。设为 None 可禁用。

退出 COM3D2.5（3.x, Unity 2022.3）并安装 BepInEx 5。删除旧版的 `BepInEx/plugins/SkylineBoxingCOM3D25/` 和 `Mod/SkylineBoxing/` 文件夹，然后将整个 ZIP 解压到游戏目录。

如果在此游戏中装过 COM3D2 版，请先删除 `BepInEx/plugins/SkylineBoxingCOM3D2/`。背景列表还包括 **Training** 和 **Weigh-In**。按 **Ctrl + Shift + 9** 可将拳台或称重台对准原点，角色姿势保持不变。

在官方摄影模式的背景列表中，**Skyline Boxing - Arena** 包含拳台，**Skyline Boxing - Venue** 只保留场馆。安装 SkylineCore 后，可在背部饰品中分别选择拳台、空场馆、带拳台的场馆、训练室（Training Room）和称重区（Weigh-In）。避免重复加载相同部件。请在游戏和光源设置中开启阴影。每条围绳都有 FK 骨骼和 IK 目标（A、Center、B）。

请保留 **SkylineCore.dll** 和三个地图文件。围绳、灯光、转播功能可按需删除对应的 DLL。请勿混用其他游戏的同名 DLL。

在主赛场按 **Ctrl + Shift + L** 选择入场通道。用 **Next target** 指定角色。Auto 会跟随通道上最先检测到的角色。两侧颜色可分别设置，亮度、半径和距离共用。 开启 **Ring only** 可调暗观众席和背景，拳台亮度保持不变。关闭即可恢复。

按 **Ctrl + Shift + B** 并开启 **Live feed**，八块屏幕会同步显示画面。Auto 跟拍入场过程，平时轮换三个拳台机位。**Use current Studio view** 将当前透视视角临时复制到 Custom。Hide 只隐藏面板，关闭 Live feed 才会停止转播。

按 **Ctrl + Shift + R** 打开围绳面板。两个训练拳台的围绳都可以直接拖动。调整 FK 时，用 **West / East** 选择拳台。**Auto contact** 对两个拳台都有效。选择 **Drag rope**，用鼠标左键拖动浅绿色标记。正对围绳时，向右拖可推向台外，向左拖可拉向台内。拖动时可随时按下或松开 Shift。按住时，向上拖到拳台外侧，向下拖到内侧，按 Esc 取消。**FK bones** 可调整单个骨骼。**Hold bend** 锁定当前拳台的接触变形。**Release bend** 解除锁定并保留手动调整。**Save ring pose** 可直接保存当前变形，每个拳台和模式各一组。**Load ring pose** 载入并锁定已保存的接触变形。

## 繁體中文

### 首次安裝

1. 在 [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/com3d25-v1.3.3) 下載 `SkylineBoxing-COM3D25-1.3.3.zip`，無須下載原始碼。
2. 關閉 COM3D2.5，將存檔、設定和舊版 Skyline 檔案備份到安裝目錄外。
3. 找到 `COM3D2x64.exe / COM3D2OHx64.exe` 所在資料夾。已有可用的 BepInEx 5 可直接沿用。首次安裝請將 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) 的 Windows x64 版解壓縮至此。啟動並結束遊戲，確認已產生 `BepInEx/config/BepInEx.cfg`。請勿覆寫其他載入器的 winhttp.dll。
4. 將 Skyline ZIP 解壓縮至 `COM3D2x64.exe / COM3D2OHx64.exe` 所在資料夾，合併同名資料夾。檢查以下相對路徑
   - `BepInEx/plugins/SkylineBoxingCOM3D25/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingCOM3D25/Arena.skymap`
   - `Mod/SkylineBoxing/skyline_boxing_arena.menu`
5. 在 COM3D2.5 中用 **Ctrl + Shift + 1** 開啟主場館。按 Ctrl + Shift + R 確認圍繩面板出現。

**常見問題**

若沒有面板，檢查是否多了一層 BepInEx/BepInEx，並查看 BepInEx/LogOutput.log 中的 Skyline 錯誤。

**更新與移除**

結束遊戲後，僅移出以下 Skyline 項目，保留其他模組和載入器。更新時再安裝新版完整 ZIP。

- `BepInEx/plugins/SkylineBoxingCOM3D25/`
- `Mod/SkylineBoxing/`

### 操作與設定

在繩索面板開啟 **Free mode**，可往上、下、內、外拉得更遠，FK 和偏移量的調整範圍也會擴大。繩索兩端保持固定。每個擂台的兩種模式各自儲存姿勢，關閉後會還原一般模式的姿勢。

在任一地圖按 **Ctrl + Shift + L → Photo**，開啟 **Photo lights** 並選擇 Default / Match / Entrance / Training / Cinematic。拖曳滑桿會切換到 Custom。關閉後恢復原有燈光。主場館的 **Ring only** 可單獨開關。入場燈光在 **Entrances** 中調整。

按 **Ctrl + Shift + K** 顯示或隱藏觀眾。更新後首次啟動時，原本的 C 會改為 K。若已用 K 移除背景，則保留原設定。

首次啟動後關閉遊戲，在 `BepInEx/config/potion.boxing.skyline.com3d2.cfg` 的 `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) 下變更與 Ctrl + Shift 搭配的按鍵。設為 None 即可停用。

結束 COM3D2.5（3.x, Unity 2022.3）並安裝 BepInEx 5。刪除舊版的 `BepInEx/plugins/SkylineBoxingCOM3D25/` 和 `Mod/SkylineBoxing/` 資料夾，再將完整 ZIP 解壓縮至遊戲目錄。

如果曾在此遊戲安裝 COM3D2 版，請先刪除 `BepInEx/plugins/SkylineBoxingCOM3D2/`。背景清單也有 **Training** 和 **Weigh-In**。按 **Ctrl + Shift + 9** 可將擂台或過磅台對準原點，角色姿勢維持不變。

在官方攝影模式的背景清單中，**Skyline Boxing - Arena** 包含拳台，**Skyline Boxing - Venue** 只保留場館。安裝 SkylineCore 後，可在背部飾品中分別選擇拳台、空場館、含拳台的場館、訓練室（Training Room）與過磅區（Weigh-In）。避免重複載入相同部件。請在遊戲和光源設定中開啟陰影。每條圍繩都有 FK 骨骼與 IK 目標（A、Center、B）。

請保留 **SkylineCore.dll** 和三個地圖檔。圍繩、燈光、轉播功能可依需求刪除對應的 DLL。請勿混用其他遊戲的同名 DLL。

在主場館按 **Ctrl + Shift + L** 選擇入場通道。用 **Next target** 指定角色。Auto 會跟隨通道上最先偵測到的角色。兩側顏色可分別設定，亮度、半徑和距離共用。 開啟 **Ring only** 可調暗觀眾席和背景，拳台亮度保持不變。關閉即可還原。

按 **Ctrl + Shift + B** 並開啟 **Live feed**，八面螢幕會同步顯示畫面。Auto 跟拍入場過程，平時輪替三個拳台鏡位。**Use current Studio view** 會將目前的透視視角暫存到 Custom。Hide 只會隱藏面板，關閉 Live feed 才會停止轉播。

按 **Ctrl + Shift + R** 開啟圍繩面板。兩座訓練拳台的圍繩都能直接拖曳。調整 FK 時，用 **West / East** 選擇拳台。**Auto contact** 對兩座拳台都有效。選擇 **Drag rope**，用滑鼠左鍵拖曳淺綠色標記。正對圍繩時，往右拖可推向台外，往左拖可拉向台內。拖曳時可隨時按下或放開 Shift。按住時，往上拖到拳台外側，往下拖到內側，按 Esc 取消。**FK bones** 可調整個別骨骼。**Hold bend** 鎖定目前拳台的接觸變形。**Release bend** 解除鎖定並保留手動調整。**Save ring pose** 可直接儲存目前變形，每個拳台和模式各一組。**Load ring pose** 載入並鎖定已儲存的接觸變形。

## Deutsch

### Erste Installation

1. Lade unter [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/com3d25-v1.3.3) `SkylineBoxing-COM3D25-1.3.3.zip` herunter. Den Quellcode brauchst du nicht.
2. Schließe COM3D2.5. Sichere Spielstände, Einstellungen und vorhandene Skyline-Dateien außerhalb des Installationsordners.
3. Öffne den Ordner mit `COM3D2x64.exe / COM3D2OHx64.exe`. Falls BepInEx 5 noch fehlt, entpacke dort die Windows-Version x64 von [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). Starte und beende das Spiel einmal und prüfe, ob `BepInEx/config/BepInEx.cfg` existiert. Überschreibe keine winhttp.dll eines anderen Loaders.
4. Entpacke die Skyline-ZIP neben `COM3D2x64.exe / COM3D2OHx64.exe` und führe gleichnamige Ordner zusammen. Prüfe diesen Pfad im Spielordner
   - `BepInEx/plugins/SkylineBoxingCOM3D25/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingCOM3D25/Arena.skymap`
   - `Mod/SkylineBoxing/skyline_boxing_arena.menu`
5. Öffne in COM3D2.5 die Arena über **Ctrl + Shift + 1**. Mit Strg + Umschalt + R sollte sich das Seilmenü öffnen.

**Fehlersuche**

Fehlt das Menü, prüfe, ob BepInEx/BepInEx doppelt angelegt wurde. Suche in BepInEx/LogOutput.log nach Skyline-Fehlern.

**Update und Deinstallation**

Beende das Spiel und verschiebe nur die folgenden Skyline-Dateien und Ordner aus dem Spielordner. Behalte andere Mods und Loader. Für ein Update installiere anschließend die neue vollständige ZIP.

- `BepInEx/plugins/SkylineBoxingCOM3D25/`
- `Mod/SkylineBoxing/`

### Bedienung und Einstellungen

Im Seilmenü erweitert **Free mode** den Spielraum beim Ziehen sowie für FK und Versatz. Die Enden bleiben an den Pfosten befestigt. Jeder Ring speichert beide Posen getrennt. Beim Ausschalten kehrst du zur normalen Pose zurück.

Öffne auf einer beliebigen Karte **Ctrl + Shift + L → Photo**, aktiviere **Photo lights** und wähle eine der Vorlagen Default / Match / Entrance / Training / Cinematic. Ein Reglerwechsel aktiviert Custom. Schalte Photo lights aus, um das vorige Licht wiederherzustellen. In der Arena funktioniert **Ring only** unabhängig davon. Die Einzugslichter findest du unter **Entrances**.

Mit **Strg + Umschalt + K** blendest du das Publikum ein oder aus. Beim ersten Start nach dem Update wechselt C zu K, sofern K nicht schon den Hintergrund entfernt.

Beende das Spiel nach dem ersten Start. In `BepInEx/config/potion.boxing.skyline.com3d2.cfg` unter `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) kannst du die Taste für Strg + Umschalt ändern. None deaktiviert das Kürzel.

Beende COM3D2.5 (3.x, Unity 2022.3) und installiere BepInEx 5. Entferne die alten Ordner `BepInEx/plugins/SkylineBoxingCOM3D25/` und `Mod/SkylineBoxing/`, falls vorhanden. Entpacke das ZIP im Spielordner.

Falls du die COM3D2-Version in diesem Spiel installiert hast, entferne auch `BepInEx/plugins/SkylineBoxingCOM3D2/`. In der Hintergrundliste findest du außerdem **Training** und **Weigh-In**. Mit **Ctrl + Shift + 9** richtest du die Matte oder das Podest am Ursprung aus. Die Pose bleibt erhalten.

Im Fotomodus enthält **Skyline Boxing - Arena** den Ring. **Skyline Boxing - Venue** zeigt nur die Halle. Mit SkylineCore stehen unter Rückenzubehör der Ring, die Halle mit oder ohne Ring, der Trainingsraum (Training Room) und der Wiegebereich (Weigh-In) zur Auswahl. Lade dieselben Teile nur einmal. Aktiviere Schatten im Spiel und an der Lichtquelle. Jedes Seil hat FK-Gelenke und IK-Ziele (A, Center, B).

**SkylineCore.dll** und die drei Kartendateien sind erforderlich. Die DLLs für Seile, Licht und Übertragung sind optional. Verwende nur die DLLs aus dem ZIP für dieses Spiel.

Öffne in der Arena mit **Strg + Umschalt + L** die Beleuchtung. Wähle einen Eingang und mit **Next target** eine Figur. Auto folgt der ersten erkannten Figur auf dem jeweiligen Weg. Die Farbe gilt pro Eingang, Helligkeit, Radius und Reichweite für beide. Mit **Ring only** bleiben Ring und Seile hell, während die Tribünen und der Hintergrund dunkler werden. Schalte die Option aus, um die vorherige Helligkeit wiederherzustellen.

Aktiviere unter **Strg + Umschalt + B** den **Live feed** für alle acht Bildschirme. Auto folgt dem Einzug und wechselt sonst zwischen drei Ringansichten. **Use current Studio view** übernimmt die aktuelle Perspektive für diese Sitzung als Custom. Hide schließt nur das Fenster. Schalte zum Beenden den Live feed aus.

Mit **Strg + Umschalt + R** öffnest du das Bedienfeld. In beiden Trainingsringen kannst du die Seile direkt ziehen. Für FK wählst du den Ring mit **West / East** aus. **Auto contact** wirkt auf beide Ringe. Ziehe unter **Drag rope** die türkise Markierung mit der linken Maustaste. Von vorn ziehst du das Seil nach rechts aus dem Ring und nach links in den Ring. Du kannst die Umschalttaste auch beim Ziehen drücken und loslassen. Halte sie gedrückt und ziehe nach oben für außen oder nach unten für innen. Esc bricht den Vorgang ab. **FK bones** steuert einzelne Gelenke. **Hold bend** fixiert die Kontaktverformung am gewählten Ring. **Release bend** löst sie und behält manuelle Änderungen bei. **Save ring pose** speichert die sichtbare Form auch bei laufendem Kontakt pro Ring und Modus. **Load ring pose** stellt die Kontaktverformung fixiert wieder her.
