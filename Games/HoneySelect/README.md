# Skyline Boxing · Honey Select StudioNEO

**Live feed · Ctrl + Shift** — Enable Live feed in Arena with the B panel. Hold W/A/S/D to pan, arrows to orbit and tilt, Page Up/Down to zoom in/out. Home restores the Side shot. Manual movement switches Auto to Custom. Choose Auto to resume automatic cuts. The panel can be hidden.

**중계 카메라 · Ctrl + Shift** — 아레나에서 B로 패널을 열고 Live feed를 켜세요. WASD로 상하좌우 이동, 방향키로 회전과 기울기, Page Up/Down으로 확대·축소, Home으로 Side 구도를 복원합니다. 조작하면 Custom으로 전환됩니다. 자동 전환을 재개하려면 Auto를 선택하세요. 패널을 숨겨도 조작할 수 있습니다.

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

**Scene saves · 장면 저장**

**Scene saving and loading requires HSExtSave for HS1. It is not bundled.** You can still open maps manually without it.

[HSExtSave for HS1 — official download by Joan6694](https://joan6694.bitbucket.io/#HSExtSave)

Open **Modding resources → HSExtSave → Download → Version 1.0.1 (Mega)**. Close StudioNEO, put `HSExtSave.dll` in the game's `Plugins` folder beside `SkylineBoxingHS1.dll`, then restart StudioNEO.

[HSExtSave 공식 다운로드](https://joan6694.bitbucket.io/#HSExtSave)에서 **HSExtSave → Download → Version 1.0.1 (Mega)**를 선택하세요. StudioNEO를 종료하고 `Plugins/SkylineBoxingHS1.dll` 옆에 `HSExtSave.dll`을 넣은 뒤 다시 실행하세요. 장면 저장·복원에만 필요하며 ZIP에는 포함되지 않습니다.

Check the StudioNEO output log for `[Skyline HS1] HSExtSave scene settings ready`. Everyone opening the scene needs the map files and both plugins. Save a new copy of an older scene after setting up the arena. Live contacts and tracked actor references are recalculated.

StudioNEO 로그에서 위 문구가 보이면 연결된 상태입니다. 장면을 공유받는 쪽에도 맵과 두 플러그인이 필요합니다. 기존 장면은 아레나를 설정한 후 새 파일로 저장하세요. 실시간 접촉과 추적 대상은 다시 계산합니다.

## English

> **Use only with working IPA in StudioNEO. Do not patch the game or change loaders. Move the old Skyline plugin outside the game before upgrading.**
>
> 1.0.0 → 1.2.2 · `BepInEx/plugins/SkylineBoxingHS1/` → 📁 outside the game

### First installation

1. `SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip` (IPA)
2. Close StudioNEO. Back up saves, settings and any older Skyline files outside the installation folder.
3. Use only with working IPA in StudioNEO. Do not patch the game or change loaders. Move the old Skyline plugin outside the game before upgrading.
4. Extract the Skyline ZIP beside `StudioNEO_64.exe / StudioNEO_32.exe`. Merge matching folders. Check this path relative to the executable
   - `Plugins/SkylineBoxingHS1.dll`
   - `Plugins/SkylineBoxingHS1/Arena.skymap`
5. In StudioNEO, open Arena with **Ctrl + Shift + 1**. Press Ctrl + Shift + R. The rope panel should open.

**If something is missing**

If the panel is missing, look for a nested Plugins/Plugins folder and check `StudioNEO_64_Data/output_log.txt` / `StudioNEO_32_Data/output_log.txt` for Skyline errors.

**Update or uninstall**

Close the game and move only these Skyline files or folders out of the game directory. Keep other mods and loaders. For updates, install the new complete ZIP after this step.

- `Plugins/SkylineBoxingHS1.dll`
- `Plugins/SkylineBoxingHS1/`

### Controls and details

In the rope panel, turn on **Free mode** to drag farther up, down or sideways and extend the FK and offset ranges. The posts stay fixed. Each ring has separate normal and free pose slots. Turn it off to return to your normal pose.

**Hold bend** freezes automatic contact on the selected ring. **Release bend** removes it and keeps manual edits. **Save ring pose** saves the visible bend even during live contact, one preset per ring and mode. **Load ring pose** restores saved contact as held.

On any map, open **Ctrl + Shift + L → Photo**, turn on **Photo lights** and choose Default / Match / Entrance / Training / Cinematic. Moving a slider switches to Custom. Turn Photo lights off to restore the previous lighting. In Arena, use **Ring only** independently or switch to **Entrances** for the walkway lights.

Open an empty scene. Hold **Ctrl + Shift** and press **1** for the arena, **2** for training or **3** for the weigh-in. With HSExtSave for HS1 installed in Plugins, use StudioNEO Save and Load normally. The scene stores the set, placement, visibility, lighting, broadcast camera, manual rope poses, held bends and the automatic contact switch. Import keeps the current set. Without HSExtSave, select the set again by shortcut. The ring mat or scale sits at the origin. Existing characters stay where you placed them.

With the same modifiers, **R** opens rope controls. Drag a rope or choose FK. **L** opens entrance lights and **B** opens the live feed in the arena.

## 한국어

> **IPA가 이미 작동하는 StudioNEO 전용입니다. 게임 패치나 로더 교체는 하지 마세요. 구버전 Skyline 플러그인은 게임 밖으로 옮기세요.**
>
> 1.0.0 → 1.2.2 · `BepInEx/plugins/SkylineBoxingHS1/` → 📁 게임 폴더 밖

### 처음 설치하기

1. `SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip` (IPA)
2. StudioNEO 실행을 종료하고 세이브, 설정, 기존 Skyline 파일을 설치 폴더 밖에 복사해 둡니다.
3. IPA가 이미 작동하는 StudioNEO 전용입니다. 게임 패치나 로더 교체는 하지 마세요. 구버전 Skyline 플러그인은 게임 밖으로 옮기세요.
4. Skyline ZIP을 `StudioNEO_64.exe / StudioNEO_32.exe` 옆에 풀고 이름이 같은 폴더끼리 합칩니다. 실행 파일 위치에서 다음 경로를 확인합니다
   - `Plugins/SkylineBoxingHS1.dll`
   - `Plugins/SkylineBoxingHS1/Arena.skymap`
5. StudioNEO에서 **Ctrl + Shift + 1** 항목으로 아레나를 불러옵니다. Ctrl + Shift + R로 로프 창이 열리는지 확인합니다.

**문제가 생기면**

창이 열리지 않으면 Plugins/Plugins처럼 폴더가 중복됐는지 확인하고 `StudioNEO_64_Data/output_log.txt` / `StudioNEO_32_Data/output_log.txt`에서 Skyline 오류를 찾습니다.

**업데이트와 삭제**

게임 종료 후 아래 Skyline 항목만 게임 폴더 밖으로 옮깁니다. 다른 모드와 로더는 유지합니다. 업데이트할 때는 그다음 새 ZIP 전체를 설치합니다.

- `Plugins/SkylineBoxingHS1.dll`
- `Plugins/SkylineBoxingHS1/`

### 조작법과 세부 설정

로프 패널에서 **Free mode**를 켜면 위아래와 안팎으로 더 멀리 당길 수 있고 FK 각도와 오프셋 범위도 넓어집니다. 양 끝은 기둥에 고정됩니다. 링마다 두 모드의 포즈를 따로 저장하며, 끄면 일반 모드의 포즈로 돌아갑니다.

**Hold bend**로 선택한 링의 자동 휘어짐을 고정하면 캐릭터를 옮겨도 유지됩니다. **Release bend**로 풀어도 수동 편집은 남습니다. **Save ring pose**는 고정하지 않아도 현재 휘어짐을 링과 모드별로 한 개씩 저장합니다. **Load ring pose**로 불러오면 저장된 자동 휘어짐이 고정됩니다.

세 맵에서 **Ctrl + Shift + L → Photo**를 열고 **Photo lights**를 켠 뒤 Default / Match / Entrance / Training / Cinematic 중 하나를 선택합니다. 슬라이더를 움직이면 Custom으로 전환됩니다. Photo lights를 끄면 이전 조명으로 돌아갑니다. 아레나의 **Ring only**는 따로 켤 수 있습니다. 입장로 조명은 **Entrances**에서 조절합니다.

빈 장면에서 **Ctrl + Shift**를 누른 채 **1**은 아레나, **2**는 훈련실, **3**은 계체장을 선택합니다. Plugins에 HS1용 HSExtSave가 있으면 StudioNEO에서 평소처럼 저장하고 열면 됩니다. 맵 종류·크기·배치, 표시 상태, 조명·암전, 중계 카메라, 수동 로프 포즈, 고정한 휘어짐과 자동 접촉 설정이 장면에 저장됩니다. 가져오기(Import)는 현재 맵을 유지합니다. HSExtSave가 없으면 단축키로 다시 불러오세요. 링 바닥이나 체중계 윗면이 원점에 맞춰지며 기존 캐릭터 위치는 유지됩니다.

같은 조합에서 **R**을 누르면 로프를 드래그하거나 FK로 조절할 수 있습니다. 아레나에서는 **L**로 입장 조명, **B**로 중계 화면을 설정합니다.

## 日本語

> **IPA が動作中の StudioNEO 専用です。ゲームのパッチやローダー変更は不要です。旧 Skyline プラグインはゲーム外へ移してください。**
>
> 1.0.0 → 1.2.2 · `BepInEx/plugins/SkylineBoxingHS1/` → 📁 ゲーム外

### 初めての導入

1. `SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip` (IPA)
2. StudioNEO を終了し、セーブデータ、設定、旧版の Skyline ファイルを別の場所にバックアップします。
3. IPA が動作中の StudioNEO 専用です。ゲームのパッチやローダー変更は不要です。旧 Skyline プラグインはゲーム外へ移してください。
4. Skyline の ZIP を `StudioNEO_64.exe / StudioNEO_32.exe` と同じ場所に展開し、同名フォルダーを統合します。実行ファイルから見た確認先は次のとおりです
   - `Plugins/SkylineBoxingHS1.dll`
   - `Plugins/SkylineBoxingHS1/Arena.skymap`
5. StudioNEO で **Ctrl + Shift + 1** を使いアリーナを開きます。Ctrl + Shift + R でロープパネルが開けば成功です。

**うまくいかないとき**

パネルが開かない場合は Plugins/Plugins の二重配置と `StudioNEO_64_Data/output_log.txt` / `StudioNEO_32_Data/output_log.txt` の Skyline エラーを確認します。

**更新と削除**

終了後、以下の Skyline 項目だけをゲーム外に移します。他の MOD やローダーは残します。更新時は続けて新版の ZIP 全体を導入します。

- `Plugins/SkylineBoxingHS1.dll`
- `Plugins/SkylineBoxingHS1/`

### 操作と設定

ロープパネルの **Free mode** をオンにすると、上下や内外に大きく引っ張れます。FK とオフセットの調整範囲も広がります。両端は固定です。ポーズはリングごとに通常用と自由操作用に分けて保存され、オフにすると通常のポーズに戻ります。

**Hold bend** で選択中のリングの接触変形を固定します。**Release bend** で解除しても手動調整は残ります。**Save ring pose** は固定前でも現在の変形をリングとモードごとに1件保存し、**Load ring pose** は接触変形を固定して復元します。

どのマップでも **Ctrl + Shift + L → Photo** で **Photo lights** をオンにし、Default / Match / Entrance / Training / Cinematic から選びます。スライダーを動かすと Custom に切り替わります。オフにすると元の照明に戻ります。アリーナの **Ring only** は独立して使えます。入場照明は **Entrances** で調整します。

空のシーンで **Ctrl + Shift** を押しながら **1** でアリーナ、**2** で練習室、**3** で計量会場を読み込みます。HS1用HSExtSaveをPluginsに入れると、通常のシーン保存・読み込みでマップと設定を復元できます。未導入の場合は再選択してください。リングのマットや体重計の上面が原点に合い、キャラクターの位置は変わりません。

同じ組み合わせで **R** を押すと、ドラッグや FK でロープを動かせます。アリーナでは **L** で入場照明、**B** で中継映像を設定できます。

## 简体中文

> **仅适用于已有 IPA 正常运行的 StudioNEO。请勿修补游戏或更改加载器。请先将旧版 Skyline 插件移到游戏目录外。**
>
> 1.0.0 → 1.2.2 · `BepInEx/plugins/SkylineBoxingHS1/` → 📁 游戏目录外

### 首次安装

1. `SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip` (IPA)
2. 关闭 StudioNEO，将存档、设置和旧版 Skyline 文件备份到安装目录外。
3. 仅适用于已有 IPA 正常运行的 StudioNEO。请勿修补游戏或更改加载器。请先将旧版 Skyline 插件移到游戏目录外。
4. 将 Skyline ZIP 解压到 `StudioNEO_64.exe / StudioNEO_32.exe` 所在目录，合并同名文件夹。检查以下相对路径
   - `Plugins/SkylineBoxingHS1.dll`
   - `Plugins/SkylineBoxingHS1/Arena.skymap`
5. 在 StudioNEO 中用 **Ctrl + Shift + 1** 打开主赛场。按 Ctrl + Shift + R 确认围绳面板出现。

**常见问题**

若没有面板，检查是否多了一层 Plugins/Plugins，并查看 `StudioNEO_64_Data/output_log.txt` / `StudioNEO_32_Data/output_log.txt` 中的 Skyline 错误。

**更新与卸载**

退出游戏后，只移出以下 Skyline 项目，保留其他模组和加载器。更新时再安装新版完整 ZIP。

- `Plugins/SkylineBoxingHS1.dll`
- `Plugins/SkylineBoxingHS1/`

### 操作和设置

在绳索面板中打开 **Free mode**，可向上、下、内、外拉得更远，FK 和偏移量的调节范围也会扩大。绳索两端保持固定。每个擂台的两种模式各自保存姿势，关闭后恢复普通模式的姿势。

**Hold bend** 锁定当前拳台的接触变形。**Release bend** 解除锁定并保留手动调整。**Save ring pose** 可直接保存当前变形，每个拳台和模式各一组。**Load ring pose** 载入并锁定已保存的接触变形。

在任意地图按 **Ctrl + Shift + L → Photo**，打开 **Photo lights** 并选择 Default / Match / Entrance / Training / Cinematic。拖动滑块会切换到 Custom。关闭后恢复原有灯光。主场馆的 **Ring only** 可单独开关。入场灯光在 **Entrances** 中调节。

在空场景中按住 **Ctrl + Shift**，按 **1** 加载竞技场、**2** 加载训练室、**3** 加载称重区。将 HS1 版 HSExtSave 放入 Plugins 后，正常保存并加载场景即可恢复地图和设置。未安装时请用快捷键重新加载。拳台台面或体重秤表面会对齐原点，角色位置保持不变。

按住同样的组合键并按 **R**，即可拖动围绳或使用 FK 调整。在竞技场中，按 **L** 调整入场灯光，按 **B** 设置直播画面。

## 繁體中文

> **僅適用於已有 IPA 正常運作的 StudioNEO。請勿修補遊戲或更換載入器。請先將舊版 Skyline 外掛移到遊戲目錄外。**
>
> 1.0.0 → 1.2.2 · `BepInEx/plugins/SkylineBoxingHS1/` → 📁 遊戲目錄外

### 首次安裝

1. `SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip` (IPA)
2. 關閉 StudioNEO，將存檔、設定和舊版 Skyline 檔案備份到安裝目錄外。
3. 僅適用於已有 IPA 正常運作的 StudioNEO。請勿修補遊戲或更換載入器。請先將舊版 Skyline 外掛移到遊戲目錄外。
4. 將 Skyline ZIP 解壓縮至 `StudioNEO_64.exe / StudioNEO_32.exe` 所在資料夾，合併同名資料夾。檢查以下相對路徑
   - `Plugins/SkylineBoxingHS1.dll`
   - `Plugins/SkylineBoxingHS1/Arena.skymap`
5. 在 StudioNEO 中用 **Ctrl + Shift + 1** 開啟主場館。按 Ctrl + Shift + R 確認圍繩面板出現。

**常見問題**

若沒有面板，檢查是否多了一層 Plugins/Plugins，並查看 `StudioNEO_64_Data/output_log.txt` / `StudioNEO_32_Data/output_log.txt` 中的 Skyline 錯誤。

**更新與移除**

結束遊戲後，僅移出以下 Skyline 項目，保留其他模組和載入器。更新時再安裝新版完整 ZIP。

- `Plugins/SkylineBoxingHS1.dll`
- `Plugins/SkylineBoxingHS1/`

### 操作與設定

在繩索面板開啟 **Free mode**，可往上、下、內、外拉得更遠，FK 和偏移量的調整範圍也會擴大。繩索兩端保持固定。每個擂台的兩種模式各自儲存姿勢，關閉後會還原一般模式的姿勢。

**Hold bend** 鎖定目前拳台的接觸變形。**Release bend** 解除鎖定並保留手動調整。**Save ring pose** 可直接儲存目前變形，每個拳台和模式各一組。**Load ring pose** 載入並鎖定已儲存的接觸變形。

在任一地圖按 **Ctrl + Shift + L → Photo**，開啟 **Photo lights** 並選擇 Default / Match / Entrance / Training / Cinematic。拖曳滑桿會切換到 Custom。關閉後恢復原有燈光。主場館的 **Ring only** 可單獨開關。入場燈光在 **Entrances** 中調整。

在空白場景按住 **Ctrl + Shift**，按 **1** 載入競技場、**2** 載入訓練室、**3** 載入過磅區。將 HS1 版 HSExtSave 放入 Plugins 後，儲存並載入場景即可還原地圖和設定。未安裝時請用快速鍵重新載入。擂台墊或體重計表面會對齊原點，角色位置保持不變。

按住相同的組合鍵再按 **R**，即可拖曳圍繩或使用 FK 調整。在競技場按 **L** 調整進場燈光，按 **B** 設定轉播畫面。

## Deutsch

> **Nur für StudioNEO mit funktionierendem IPA. Kein Spiel-Patch oder Loaderwechsel. Verschiebe das alte Skyline-Plugin aus dem Spielordner.**
>
> 1.0.0 → 1.2.2 · `BepInEx/plugins/SkylineBoxingHS1/` → 📁 außerhalb des Spiels

### Erste Installation

1. `SkylineBoxing-HS1-StudioNEO-IPA-1.2.2.zip` (IPA)
2. Schließe StudioNEO. Sichere Spielstände, Einstellungen und vorhandene Skyline-Dateien außerhalb des Installationsordners.
3. Nur für StudioNEO mit funktionierendem IPA. Kein Spiel-Patch oder Loaderwechsel. Verschiebe das alte Skyline-Plugin aus dem Spielordner.
4. Entpacke die Skyline-ZIP neben `StudioNEO_64.exe / StudioNEO_32.exe` und führe gleichnamige Ordner zusammen. Prüfe diesen Pfad im Spielordner
   - `Plugins/SkylineBoxingHS1.dll`
   - `Plugins/SkylineBoxingHS1/Arena.skymap`
5. Öffne in StudioNEO die Arena über **Ctrl + Shift + 1**. Mit Strg + Umschalt + R sollte sich das Seilmenü öffnen.

**Fehlersuche**

Fehlt das Menü, prüfe, ob Plugins/Plugins doppelt angelegt wurde. Suche in `StudioNEO_64_Data/output_log.txt` / `StudioNEO_32_Data/output_log.txt` nach Skyline-Fehlern.

**Update und Deinstallation**

Beende das Spiel und verschiebe nur die folgenden Skyline-Dateien und Ordner aus dem Spielordner. Behalte andere Mods und Loader. Für ein Update installiere anschließend die neue vollständige ZIP.

- `Plugins/SkylineBoxingHS1.dll`
- `Plugins/SkylineBoxingHS1/`

### Bedienung und Einstellungen

Im Seilmenü erweitert **Free mode** den Spielraum beim Ziehen sowie für FK und Versatz. Die Enden bleiben an den Pfosten befestigt. Jeder Ring speichert beide Posen getrennt. Beim Ausschalten kehrst du zur normalen Pose zurück.

**Hold bend** fixiert die Kontaktverformung am gewählten Ring. **Release bend** löst sie und behält manuelle Änderungen bei. **Save ring pose** speichert die sichtbare Form auch bei laufendem Kontakt pro Ring und Modus. **Load ring pose** stellt die Kontaktverformung fixiert wieder her.

Öffne auf einer beliebigen Karte **Ctrl + Shift + L → Photo**, aktiviere **Photo lights** und wähle eine der Vorlagen Default / Match / Entrance / Training / Cinematic. Ein Reglerwechsel aktiviert Custom. Schalte Photo lights aus, um das vorige Licht wiederherzustellen. In der Arena funktioniert **Ring only** unabhängig davon. Die Einzugslichter findest du unter **Entrances**.

Halte in einer leeren Szene **Strg + Umschalt** gedrückt. **1** lädt die Arena, **2** den Trainingsraum und **3** den Wiegebereich. Mit HSExtSave für HS1 im Ordner Plugins werden Kulisse und Einstellungen mit der Szene gespeichert und geladen. Ohne HSExtSave bitte die Kulisse erneut per Tastenkürzel laden. Die Ringmatte oder die Oberfläche der Waage liegt am Ursprung. Figuren bleiben an ihrer Position.

Mit denselben Zusatztasten öffnet **R** die Seilsteuerung für Maus und FK. In der Arena öffnet **L** die Einlaufbeleuchtung und **B** die Liveübertragung.

## Ctrl + Shift

| Key | English | 한국어 | 日本語 | 简体中文 | 繁體中文 | Deutsch |
|---|---|---|---|---|---|---|
| Backspace / 0 / Num 0 | Unload | 세트 제거 | セットを外す | 移除场地 | 移除場地 | Kulisse entfernen |
| 4 | Crowd | 관중 | 観客 | 观众 | 觀眾 | Publikum |
| 5 | Ceiling | 천장 | 天井 | 天花板 | 天花板 | Decke |
| 6 | Walls | 벽 | 壁 | 墙壁 | 牆壁 | Wände |
| 7 | Focus / original | 촬영 위치 / 원본 | 撮影位置 / 元の位置 | 拍摄位置 / 原位置 | 拍攝位置 / 原位置 | Aufnahme / Original |
| 8 | 1× / 10× | 배율 전환 | 倍率切替 | 切换比例 | 切換比例 | Maßstab |
| 9 | Reset placement (1×) | 위치·배율 초기화 | 配置をリセット | 重置位置和比例 | 重設位置與比例 | Position und Größe zurücksetzen |
| − / = | Resize | 배율 조절 | サイズ調整 | 调整大小 | 調整大小 | Größe ändern |

Slider drag locks the camera until release. · 슬라이더를 드래그하는 동안 카메라가 잠깁니다.

StudioNEO reset uses an existing Harmony hook when available. Without it, only replacement of the scene data is detected. If the map remains, press **Ctrl + Shift + Backspace**. No loader changes are needed.

기존 Harmony가 없으면 장면 데이터가 교체될 때만 초기화를 감지합니다. 맵이 남으면 **Ctrl + Shift + Backspace**를 누르세요. 로더를 변경할 필요는 없습니다.

## Installed files

IPA startup log · `[Skyline HS1] IPA ready 1.2.2`

```text
Honey Select/
├── StudioNEO_64.exe  (already installed)
├── SkylineBoxingHS1-README.md
├── SkylineBoxingHS1-LICENSE.txt
├── Plugins/SkylineBoxingHS1.dll
└── Plugins/SkylineBoxingHS1/
    ├── Arena.skymap
    ├── Training.skymap
    └── WeighIn.skymap
```
