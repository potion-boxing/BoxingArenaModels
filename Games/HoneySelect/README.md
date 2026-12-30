# Skyline Boxing · Honey Select StudioNEO

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

## English

### First installation

1. Under [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/hs1-v1.0.0), download `SkylineBoxing-HS1-StudioNEO-1.0.0.zip`. Skip the source archives.
2. Close StudioNEO. Back up saves, settings and any older Skyline files outside the installation folder.
3. Use the folder containing `StudioNEO_64.exe / StudioNEO_32.exe`. If BepInEx 5 works, keep it. Otherwise extract the matching Windows x64 / x86 ZIP from [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) here. Launch once and exit. Check for `BepInEx/config/BepInEx.cfg` before continuing. If another loader owns winhttp.dll, check compatibility first.
4. Extract the Skyline ZIP beside `StudioNEO_64.exe / StudioNEO_32.exe`. Merge matching folders. Check this path relative to the executable
   - `BepInEx/plugins/SkylineBoxingHS1/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingHS1/Arena.skymap`
5. In StudioNEO, open Arena with **Ctrl + Shift + 1**. Press Ctrl + Shift + R. The rope panel should open.

**If something is missing**

If the panel is missing, look for a nested BepInEx/BepInEx folder and check BepInEx/LogOutput.log for Skyline errors.

**Update or uninstall**

Close the game and move only these Skyline files or folders out of the game directory. Keep other mods and loaders. For updates, install the new complete ZIP after this step.

- `BepInEx/plugins/SkylineBoxingHS1/`

### Controls and details

In the rope panel, turn on **Free mode** to drag farther up, down or sideways and extend the FK and offset ranges. The posts stay fixed. Each ring has separate normal and free pose slots. Turn it off to return to your normal pose.

On any map, open **Ctrl + Shift + L → Photo**, turn on **Photo lights** and choose Default / Match / Entrance / Training / Cinematic. Moving a slider switches to Custom. Turn Photo lights off to restore the previous lighting. In Arena, use **Ring only** independently or switch to **Entrances** for the walkway lights.

Close StudioNEO. With BepInEx 5 working in the original Honey Select, extract the full ZIP beside `StudioNEO_64.exe` or `StudioNEO_32.exe`. To reinstall, remove only `BepInEx/plugins/SkylineBoxingHS1/` first.

Open an empty scene. Hold **Ctrl + Shift** and press **1** for the arena, **2** for training or **3** for the weigh-in. These sets load by shortcut and must be selected again after reopening the scene. The ring mat or scale sits at the origin. Existing characters stay where you placed them.

With the same modifiers, **R** opens rope controls. Drag a rope or choose FK. **L** opens entrance lights and **B** opens the live feed in the arena.

## 한국어

### 처음 설치하기

1. [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/hs1-v1.0.0)에서 `SkylineBoxing-HS1-StudioNEO-1.0.0.zip` 파일을 받습니다. Source code는 필요 없습니다.
2. StudioNEO 실행을 종료하고 세이브, 설정, 기존 Skyline 파일을 설치 폴더 밖에 복사해 둡니다.
3. `StudioNEO_64.exe / StudioNEO_32.exe` 파일이 있는 폴더가 기준입니다. BepInEx 5가 이미 작동하면 그대로 사용합니다. 처음이라면 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)에서 Windows x64 / x86 ZIP을 받아 이 폴더에 풉니다. 게임을 한 번 실행하고 종료한 뒤 `BepInEx/config/BepInEx.cfg` 파일을 확인합니다. 다른 로더의 winhttp.dll은 덮어쓰지 마십시오.
4. Skyline ZIP을 `StudioNEO_64.exe / StudioNEO_32.exe` 옆에 풀고 이름이 같은 폴더끼리 합칩니다. 실행 파일 위치에서 다음 경로를 확인합니다
   - `BepInEx/plugins/SkylineBoxingHS1/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingHS1/Arena.skymap`
5. StudioNEO에서 **Ctrl + Shift + 1** 항목으로 아레나를 불러옵니다. Ctrl + Shift + R로 로프 창이 열리는지 확인합니다.

**문제가 생기면**

창이 열리지 않으면 BepInEx/BepInEx처럼 폴더가 중복됐는지 확인하고 BepInEx/LogOutput.log에서 Skyline 오류를 찾습니다.

**업데이트와 삭제**

게임 종료 후 아래 Skyline 항목만 게임 폴더 밖으로 옮깁니다. 다른 모드와 로더는 유지합니다. 업데이트할 때는 그다음 새 ZIP 전체를 설치합니다.

- `BepInEx/plugins/SkylineBoxingHS1/`

### 조작법과 세부 설정

로프 패널에서 **Free mode**를 켜면 위아래와 안팎으로 더 멀리 당길 수 있고 FK 각도와 오프셋 범위도 넓어집니다. 양 끝은 기둥에 고정됩니다. 링마다 두 모드의 포즈를 따로 저장하며, 끄면 일반 모드의 포즈로 돌아갑니다.

세 맵에서 **Ctrl + Shift + L → Photo**를 열고 **Photo lights**를 켠 뒤 Default / Match / Entrance / Training / Cinematic 중 하나를 선택합니다. 슬라이더를 움직이면 Custom으로 전환됩니다. Photo lights를 끄면 이전 조명으로 돌아갑니다. 아레나의 **Ring only**는 따로 켤 수 있습니다. 입장로 조명은 **Entrances**에서 조절합니다.

허니셀렉트 1에 BepInEx 5가 설치되어 있어야 합니다. 스튜디오를 종료하고 `StudioNEO_64.exe` 또는 `StudioNEO_32.exe`가 있는 폴더에 ZIP 전체를 풉니다. 재설치할 때는 먼저 `BepInEx/plugins/SkylineBoxingHS1/`만 삭제합니다.

빈 장면에서 **Ctrl + Shift**를 누른 채 **1**은 아레나, **2**는 훈련실, **3**은 계체장을 선택합니다. 장면을 다시 열 때도 단축키로 세트를 불러옵니다. 링 바닥이나 체중계 윗면이 원점에 맞춰지며 기존 캐릭터 위치는 유지됩니다.

같은 조합에서 **R**을 누르면 로프를 드래그하거나 FK로 조절할 수 있습니다. 아레나에서는 **L**로 입장 조명, **B**로 중계 화면을 설정합니다.

## 日本語

### 初めての導入

1. [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/hs1-v1.0.0) から `SkylineBoxing-HS1-StudioNEO-1.0.0.zip` をダウンロードします。ソースコードは不要です。
2. StudioNEO を終了し、セーブデータ、設定、旧版の Skyline ファイルを別の場所にバックアップします。
3. `StudioNEO_64.exe / StudioNEO_32.exe` のあるフォルダーを使います。BepInEx 5 が動いていれば再導入は不要です。初回は [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) の Windows x64 / x86 版をここに展開します。一度起動して終了し、`BepInEx/config/BepInEx.cfg` ができたか確認します。別のローダーの winhttp.dll は上書きしないでください。
4. Skyline の ZIP を `StudioNEO_64.exe / StudioNEO_32.exe` と同じ場所に展開し、同名フォルダーを統合します。実行ファイルから見た確認先は次のとおりです
   - `BepInEx/plugins/SkylineBoxingHS1/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingHS1/Arena.skymap`
5. StudioNEO で **Ctrl + Shift + 1** を使いアリーナを開きます。Ctrl + Shift + R でロープパネルが開けば成功です。

**うまくいかないとき**

パネルが開かない場合は BepInEx/BepInEx の二重配置と BepInEx/LogOutput.log の Skyline エラーを確認します。

**更新と削除**

終了後、以下の Skyline 項目だけをゲーム外に移します。他の MOD やローダーは残します。更新時は続けて新版の ZIP 全体を導入します。

- `BepInEx/plugins/SkylineBoxingHS1/`

### 操作と設定

ロープパネルの **Free mode** をオンにすると、上下や内外に大きく引っ張れます。FK とオフセットの調整範囲も広がります。両端は固定です。ポーズはリングごとに通常用と自由操作用に分けて保存され、オフにすると通常のポーズに戻ります。

どのマップでも **Ctrl + Shift + L → Photo** で **Photo lights** をオンにし、Default / Match / Entrance / Training / Cinematic から選びます。スライダーを動かすと Custom に切り替わります。オフにすると元の照明に戻ります。アリーナの **Ring only** は独立して使えます。入場照明は **Entrances** で調整します。

初代 Honey Select で BepInEx 5 が動作することを確認し、StudioNEO を終了します。再インストールの場合は `BepInEx/plugins/SkylineBoxingHS1/` だけを削除し、`StudioNEO_64.exe` または `StudioNEO_32.exe` と同じフォルダーに ZIP を展開します。

空のシーンで **Ctrl + Shift** を押しながら **1** でアリーナ、**2** で練習室、**3** で計量会場を読み込みます。シーンを開き直したら、もう一度選択してください。リングのマットや体重計の上面が原点に合い、キャラクターの位置は変わりません。

同じ組み合わせで **R** を押すと、ドラッグや FK でロープを動かせます。アリーナでは **L** で入場照明、**B** で中継映像を設定できます。

## 简体中文

### 首次安装

1. 在 [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/hs1-v1.0.0) 下载 `SkylineBoxing-HS1-StudioNEO-1.0.0.zip`，无需下载源码。
2. 关闭 StudioNEO，将存档、设置和旧版 Skyline 文件备份到安装目录外。
3. 找到 `StudioNEO_64.exe / StudioNEO_32.exe` 所在目录。已有可用的 BepInEx 5 可直接沿用。首次安装请将 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) 的 Windows x64 / x86 版解压至此。启动并退出游戏，确认已生成 `BepInEx/config/BepInEx.cfg`。请勿覆盖其他加载器的 winhttp.dll。
4. 将 Skyline ZIP 解压到 `StudioNEO_64.exe / StudioNEO_32.exe` 所在目录，合并同名文件夹。检查以下相对路径
   - `BepInEx/plugins/SkylineBoxingHS1/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingHS1/Arena.skymap`
5. 在 StudioNEO 中用 **Ctrl + Shift + 1** 打开主赛场。按 Ctrl + Shift + R 确认围绳面板出现。

**常见问题**

若没有面板，检查是否多了一层 BepInEx/BepInEx，并查看 BepInEx/LogOutput.log 中的 Skyline 错误。

**更新与卸载**

退出游戏后，只移出以下 Skyline 项目，保留其他模组和加载器。更新时再安装新版完整 ZIP。

- `BepInEx/plugins/SkylineBoxingHS1/`

### 操作和设置

在绳索面板中打开 **Free mode**，可向上、下、内、外拉得更远，FK 和偏移量的调节范围也会扩大。绳索两端保持固定。每个擂台的两种模式各自保存姿势，关闭后恢复普通模式的姿势。

在任意地图按 **Ctrl + Shift + L → Photo**，打开 **Photo lights** 并选择 Default / Match / Entrance / Training / Cinematic。拖动滑块会切换到 Custom。关闭后恢复原有灯光。主场馆的 **Ring only** 可单独开关。入场灯光在 **Entrances** 中调节。

确认初代 Honey Select 已安装 BepInEx 5，关闭 StudioNEO。重新安装时只需先删除 `BepInEx/plugins/SkylineBoxingHS1/`。将整个 ZIP 解压到 `StudioNEO_64.exe` 或 `StudioNEO_32.exe` 所在的目录。

在空场景中按住 **Ctrl + Shift**，按 **1** 加载竞技场、**2** 加载训练室、**3** 加载称重区。每次重新打开场景后，请用快捷键再次加载。拳台台面或体重秤表面会对齐原点，角色位置保持不变。

按住同样的组合键并按 **R**，即可拖动围绳或使用 FK 调整。在竞技场中，按 **L** 调整入场灯光，按 **B** 设置直播画面。

## 繁體中文

### 首次安裝

1. 在 [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/hs1-v1.0.0) 下載 `SkylineBoxing-HS1-StudioNEO-1.0.0.zip`，無須下載原始碼。
2. 關閉 StudioNEO，將存檔、設定和舊版 Skyline 檔案備份到安裝目錄外。
3. 找到 `StudioNEO_64.exe / StudioNEO_32.exe` 所在資料夾。已有可用的 BepInEx 5 可直接沿用。首次安裝請將 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) 的 Windows x64 / x86 版解壓縮至此。啟動並結束遊戲，確認已產生 `BepInEx/config/BepInEx.cfg`。請勿覆寫其他載入器的 winhttp.dll。
4. 將 Skyline ZIP 解壓縮至 `StudioNEO_64.exe / StudioNEO_32.exe` 所在資料夾，合併同名資料夾。檢查以下相對路徑
   - `BepInEx/plugins/SkylineBoxingHS1/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingHS1/Arena.skymap`
5. 在 StudioNEO 中用 **Ctrl + Shift + 1** 開啟主場館。按 Ctrl + Shift + R 確認圍繩面板出現。

**常見問題**

若沒有面板，檢查是否多了一層 BepInEx/BepInEx，並查看 BepInEx/LogOutput.log 中的 Skyline 錯誤。

**更新與移除**

結束遊戲後，僅移出以下 Skyline 項目，保留其他模組和載入器。更新時再安裝新版完整 ZIP。

- `BepInEx/plugins/SkylineBoxingHS1/`

### 操作與設定

在繩索面板開啟 **Free mode**，可往上、下、內、外拉得更遠，FK 和偏移量的調整範圍也會擴大。繩索兩端保持固定。每個擂台的兩種模式各自儲存姿勢，關閉後會還原一般模式的姿勢。

在任一地圖按 **Ctrl + Shift + L → Photo**，開啟 **Photo lights** 並選擇 Default / Match / Entrance / Training / Cinematic。拖曳滑桿會切換到 Custom。關閉後恢復原有燈光。主場館的 **Ring only** 可單獨開關。入場燈光在 **Entrances** 中調整。

確認初代 Honey Select 已安裝 BepInEx 5，關閉 StudioNEO。重新安裝時只需先刪除 `BepInEx/plugins/SkylineBoxingHS1/`。將整個 ZIP 解壓縮至 `StudioNEO_64.exe` 或 `StudioNEO_32.exe` 所在的資料夾。

在空白場景按住 **Ctrl + Shift**，按 **1** 載入競技場、**2** 載入訓練室、**3** 載入過磅區。重新開啟場景後，請用快速鍵再次載入。擂台墊或體重計表面會對齊原點，角色位置保持不變。

按住相同的組合鍵再按 **R**，即可拖曳圍繩或使用 FK 調整。在競技場按 **L** 調整進場燈光，按 **B** 設定轉播畫面。

## Deutsch

### Erste Installation

1. Lade unter [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/hs1-v1.0.0) `SkylineBoxing-HS1-StudioNEO-1.0.0.zip` herunter. Den Quellcode brauchst du nicht.
2. Schließe StudioNEO. Sichere Spielstände, Einstellungen und vorhandene Skyline-Dateien außerhalb des Installationsordners.
3. Öffne den Ordner mit `StudioNEO_64.exe / StudioNEO_32.exe`. Falls BepInEx 5 noch fehlt, entpacke dort die Windows-Version x64 / x86 von [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). Starte und beende das Spiel einmal und prüfe, ob `BepInEx/config/BepInEx.cfg` existiert. Überschreibe keine winhttp.dll eines anderen Loaders.
4. Entpacke die Skyline-ZIP neben `StudioNEO_64.exe / StudioNEO_32.exe` und führe gleichnamige Ordner zusammen. Prüfe diesen Pfad im Spielordner
   - `BepInEx/plugins/SkylineBoxingHS1/SkylineCore.dll`
   - `BepInEx/plugins/SkylineBoxingHS1/Arena.skymap`
5. Öffne in StudioNEO die Arena über **Ctrl + Shift + 1**. Mit Strg + Umschalt + R sollte sich das Seilmenü öffnen.

**Fehlersuche**

Fehlt das Menü, prüfe, ob BepInEx/BepInEx doppelt angelegt wurde. Suche in BepInEx/LogOutput.log nach Skyline-Fehlern.

**Update und Deinstallation**

Beende das Spiel und verschiebe nur die folgenden Skyline-Dateien und Ordner aus dem Spielordner. Behalte andere Mods und Loader. Für ein Update installiere anschließend die neue vollständige ZIP.

- `BepInEx/plugins/SkylineBoxingHS1/`

### Bedienung und Einstellungen

Im Seilmenü erweitert **Free mode** den Spielraum beim Ziehen sowie für FK und Versatz. Die Enden bleiben an den Pfosten befestigt. Jeder Ring speichert beide Posen getrennt. Beim Ausschalten kehrst du zur normalen Pose zurück.

Öffne auf einer beliebigen Karte **Ctrl + Shift + L → Photo**, aktiviere **Photo lights** und wähle eine der Vorlagen Default / Match / Entrance / Training / Cinematic. Ein Reglerwechsel aktiviert Custom. Schalte Photo lights aus, um das vorige Licht wiederherzustellen. In der Arena funktioniert **Ring only** unabhängig davon. Die Einzugslichter findest du unter **Entrances**.

Prüfe, ob BepInEx 5 im ersten Honey Select läuft, und schließe StudioNEO. Entferne bei einer Neuinstallation zuerst nur `BepInEx/plugins/SkylineBoxingHS1/`. Entpacke die gesamte ZIP-Datei in den Ordner mit `StudioNEO_64.exe` oder `StudioNEO_32.exe`.

Halte in einer leeren Szene **Strg + Umschalt** gedrückt. **1** lädt die Arena, **2** den Trainingsraum und **3** den Wiegebereich. Lade die Kulisse nach dem Öffnen der Szene erneut per Tastenkürzel. Die Ringmatte oder die Oberfläche der Waage liegt am Ursprung. Figuren bleiben an ihrer Position.

Mit denselben Zusatztasten öffnet **R** die Seilsteuerung für Maus und FK. In der Arena öffnet **L** die Einlaufbeleuchtung und **B** die Liveübertragung.

## Ctrl + Shift

| Key | English | 한국어 | 日本語 | 简体中文 | 繁體中文 | Deutsch |
|---|---|---|---|---|---|---|
| 0 | Unload | 세트 제거 | セットを外す | 移除场地 | 移除場地 | Kulisse entfernen |
| 4 | Crowd | 관중 | 観客 | 观众 | 觀眾 | Publikum |
| 5 | Ceiling | 천장 | 天井 | 天花板 | 天花板 | Decke |
| 6 | Walls | 벽 | 壁 | 墙壁 | 牆壁 | Wände |
| 7 | Focus / original | 촬영 위치 / 원본 | 撮影位置 / 元の位置 | 拍摄位置 / 原位置 | 拍攝位置 / 原位置 | Aufnahme / Original |
| 8 | 1× / 10× | 배율 전환 | 倍率切替 | 切换比例 | 切換比例 | Maßstab |
| 9 | Reset placement | 위치·배율 초기화 | 配置をリセット | 重置位置和比例 | 重設位置與比例 | Position und Größe zurücksetzen |
| − / = | Resize | 배율 조절 | サイズ調整 | 调整大小 | 調整大小 | Größe ändern |

## Installed files

```text
Honey Select/
├── StudioNEO_64.exe  (already installed)
├── SkylineBoxingHS1-README.md
├── SkylineBoxingHS1-LICENSE.txt
└── BepInEx/plugins/SkylineBoxingHS1/
    ├── SkylineCore.dll
    ├── SkylineRopes.dll
    ├── SkylineLighting.dll
    ├── SkylineBroadcast.dll
    ├── Arena.skymap
    ├── Training.skymap
    └── WeighIn.skymap
```
