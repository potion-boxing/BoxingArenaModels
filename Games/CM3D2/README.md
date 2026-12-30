# Skyline Boxing for Custom Maid 3D 2 · 1.0.0

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

[BepInEx 5 · Windows x64 / x86](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) · [Installation](https://docs.bepinex.dev/articles/user_guide/installation/index.html)

```text
SkylineBoxing-CM3D2-1.0.0.zip
├── BepInEx/plugins/SkylineBoxingCM3D2/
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
├── SkylineBoxingCM3D2-README.md
└── SkylineBoxingCM3D2-LICENSE.txt
```

| Ctrl + Shift + | English | 한국어 | 日本語 | 简体中文 | 繁體中文 | Deutsch |
|---|---|---|---|---|---|---|
| 1 | Arena | 아레나 | アリーナ | 主赛场 | 主場館 | Arena |
| 2 | Training Room | 훈련실 | 練習場 | 训练馆 | 訓練館 | Trainingsraum |
| 3 | Weigh-In | 계체장 | 計量会場 | 称重区 | 過磅區 | Wiegen |
| I | Ring only | 링 단독 | リングのみ | 仅拳台 | 僅擂台 | Nur Ring |
| V | Venue without ring | 링 없는 경기장 | リングなし | 无拳台场馆 | 無擂台場館 | Halle ohne Ring |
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

Use the original CM3D2 package with [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). ReShade is unnecessary. If BepInEx is already working, keep it. For a clean installation, extract the Windows x64 or x86 ZIP beside the matching game executable. Launch the game once, exit and check for `BepInEx/config/BepInEx.cfg` before adding Skyline. If another loader already supplies `winhttp.dll`, check compatibility before replacing anything.

Copy the ZIP’s `BepInEx/plugins/SkylineBoxingCM3D2/` folder into the same location under the game folder beside `CM3D2x64.exe` or `CM3D2x86.exe`.

In Photo Mode, hide the existing background and press **Ctrl + Shift + 1**. Skyline adds a separate set and leaves the game's background list unchanged. **Ctrl + Shift + Backspace** removes the set. For the optional five back accessories, copy the contents of `Mod/SkylineBoxing/` into your CM3D2 mod loader’s data folder. They need SkylineCore. Avoid loading the same set twice.

Keep **SkylineCore.dll** and the three map files. You can remove **SkylineRopes.dll**, **SkylineLighting.dll** or **SkylineBroadcast.dll** if you do not use that feature. Use only DLLs from this game’s ZIP.

After the first launch, close the game and edit `BepInEx/config/potion.boxing.skyline.cm3d2.cfg`. Change the last key for each Ctrl + Shift shortcut under `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`). Use None to disable a shortcut.

**Ctrl + Shift + R** opens the panel in Arena and Training Room. Drag a rope in either practice ring. Use **West / East** to select a ring for FK edits. **Auto contact** reacts to characters on both rings. In **Drag rope**, left-drag the turquoise marker. From straight ahead, drag right to push out or left to pull in. You can press or release Shift mid-drag. With Shift held, drag up to push out or down to pull in. Esc cancels. Use **FK bones** for individual joints. **Save ring pose** stores one manual preset per ring. **Load ring pose** recalls it.

In the rope panel, turn on **Free mode** to drag farther up, down or sideways and extend the FK and offset ranges. The posts stay fixed. Each ring has separate normal and free pose slots. Turn it off to return to your normal pose.

On any map, open **Ctrl + Shift + L → Photo**, turn on **Photo lights** and choose Default / Match / Entrance / Training / Cinematic. Moving a slider switches to Custom. Turn Photo lights off to restore the previous lighting. In Arena, use **Ring only** independently or switch to **Entrances** for the walkway lights.

In Arena, **Ctrl + Shift + L** controls the blue and red entrance lights. Choose an entrance, then cycle through characters with **Next target**. Auto follows the first character detected on that walkway. RGB is per entrance. Intensity, radius and range affect both. Turn on **Ring only** to dim the audience and venue while keeping the ring lit. Turn it off to restore the original brightness.

**Ctrl + Shift + B** opens Broadcast. Turn on **Live feed** to show the same picture on eight screens. Auto follows an entrance, then cycles through three ring views. **Use current Studio view** saves the current perspective as Custom for this session. Hide closes the panel. Turn off Live feed to stop rendering.

## 한국어

원작 CM3D2에는 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)가 필요합니다. ReShade는 설치하지 않아도 됩니다. 이미 BepInEx가 작동한다면 그대로 사용합니다. 처음 설치할 때는 실행 파일에 맞는 Windows x64 또는 x86 ZIP을 게임 폴더에 풉니다. 게임을 한 번 실행하고 종료한 뒤 `BepInEx/config/BepInEx.cfg`가 생겼는지 확인하고 Skyline을 설치합니다. 다른 로더가 설치한 `winhttp.dll`이 있으면 덮어쓰지 말고 호환 여부부터 확인합니다.

`CM3D2x64.exe` 또는 `CM3D2x86.exe`가 있는 게임 폴더를 기준으로 ZIP 속 `BepInEx/plugins/SkylineBoxingCM3D2/`를 같은 경로에 복사합니다. 기존 BepInEx 설정은 유지합니다.

촬영 모드에서 기존 배경을 숨기고 **Ctrl + Shift + 1**을 누르면 아레나가 나타납니다. 게임 배경 목록은 그대로 유지됩니다. **Ctrl + Shift + Backspace**로 불러온 세트를 제거합니다. 등 액세서리 5종도 사용하려면 `Mod/SkylineBoxing/` 안의 파일을 CM3D2 모드 로더의 데이터 폴더에 복사합니다. 액세서리에도 SkylineCore가 필요합니다. 같은 세트를 단축키와 액세서리로 중복 배치하지 마십시오.

**SkylineCore.dll**과 맵 파일 세 개는 필수입니다. 로프·조명·중계 중 쓰지 않는 기능은 해당 DLL만 삭제할 수 있습니다. 파일명이 같아도 다른 게임용 DLL과 섞지 마십시오.

첫 실행 후 게임을 종료하고 `BepInEx/config/potion.boxing.skyline.cm3d2.cfg`의 `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`)에서 Ctrl + Shift와 함께 누를 키를 변경합니다. None으로 지정하면 해당 단축키가 꺼집니다.

아레나와 훈련실에서 **Ctrl + Shift + R**로 로프 조작창을 엽니다. 훈련실에서는 양쪽 링의 로프를 바로 드래그할 수 있습니다. FK를 조절할 때는 **West / East**로 링을 선택합니다. **Auto contact**는 두 링 모두에서 작동합니다.

**Drag rope**에서 민트색 표시를 마우스 왼쪽 버튼으로 당깁니다. 정면에서는 오른쪽으로 끌면 바깥쪽으로, 왼쪽으로 끌면 안쪽으로 움직입니다. 드래그 중에도 Shift를 누르거나 뗄 수 있습니다. Shift를 누른 채 위로 끌면 링 바깥쪽으로, 아래로 끌면 안쪽으로 움직입니다. Esc로 취소합니다. **FK bones**에서 개별 본을 조절할 수 있습니다. **Save ring pose**는 링마다 수동 포즈 한 개를 저장하며 **Load ring pose**로 불러옵니다.

로프 패널에서 **Free mode**를 켜면 위아래와 안팎으로 더 멀리 당길 수 있고 FK 각도와 오프셋 범위도 넓어집니다. 양 끝은 기둥에 고정됩니다. 링마다 두 모드의 포즈를 따로 저장하며, 끄면 일반 모드의 포즈로 돌아갑니다.

세 맵에서 **Ctrl + Shift + L → Photo**를 열고 **Photo lights**를 켠 뒤 Default / Match / Entrance / Training / Cinematic 중 하나를 선택합니다. 슬라이더를 움직이면 Custom으로 전환됩니다. Photo lights를 끄면 이전 조명으로 돌아갑니다. 아레나의 **Ring only**는 따로 켤 수 있습니다. 입장로 조명은 **Entrances**에서 조절합니다.

아레나에서 **Ctrl + Shift + L**로 조명 창을 엽니다. 입장로를 고른 뒤 **Next target**으로 캐릭터를 지정합니다. Auto는 해당 입장로에서 감지한 첫 캐릭터를 따라갑니다. 색상은 입장로별로, 밝기·반경·거리는 양쪽에 함께 적용됩니다. **Ring only**를 켜면 링 밝기는 유지되고 관중석과 배경이 어두워집니다. 끄면 원래 밝기로 돌아옵니다.

**Ctrl + Shift + B**를 누른 뒤 **Live feed**를 켜면 전광판 8면에 같은 영상이 나옵니다. Auto는 입장 장면을 따라가다가 링 구도 세 개를 번갈아 보여줍니다. **Use current Studio view**는 현재 원근 카메라 구도를 Custom에 임시로 복사합니다. Hide는 창만 닫습니다. 중계를 멈추려면 Live feed를 끕니다.

## 日本語

初代 CM3D2 には [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) が必要です。ReShade は不要です。 BepInEx が動作している場合はそのまま使えます。初回はゲームに合う Windows x64 または x86 版の ZIP を実行ファイルと同じ場所に展開します。一度起動して終了し、`BepInEx/config/BepInEx.cfg` を確認してから Skyline を追加します。別のローダーの `winhttp.dll` がある場合は上書きせず、互換性を確認してください。

実行ファイルのあるフォルダーを基準に、ZIP の `BepInEx/plugins/SkylineBoxingCM3D2/` を同じ場所にコピーします。

撮影モードで元の背景を隠し、**Ctrl + Shift + 1** でアリーナを表示します。背景一覧は変わりません。**Ctrl + Shift + Backspace** で撤去できます。背中アクセサリー5種を使う場合は `Mod/SkylineBoxing/` の中身を MOD ローダーのデータフォルダーに入れます。SkylineCore が必要です。同じセットを二重に配置しないでください。

**SkylineCore.dll** と3つのマップは必須です。ロープ・照明・中継は不要な機能の DLL を外せます。同名でも他のゲーム用の DLL は使えません。

初回起動後にゲームを終了し、`BepInEx/config/potion.boxing.skyline.cm3d2.cfg` の `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) で Ctrl + Shift と組み合わせるキーを変更できます。None で無効になります。

**Ctrl + Shift + R** でロープを操作します。練習場ではどちらのリングでもロープを直接ドラッグできます。FKの調整は **West / East** でリングを選びます。**Auto contact** は両方のリングで有効です。**Drag rope** で水色の印を左ドラッグします。正面では右に引くと外側、左に引くと内側に動きます。ドラッグ中でも Shift を切り替えられます。押したまま上に引くと外側、下に引くと内側に動きます。Esc で取り消します。**FK bones** で個別に調整し、**Save ring pose / Load ring pose** で各リングに手動ポーズを1つ保存・復元できます。

ロープパネルの **Free mode** をオンにすると、上下や内外に大きく引っ張れます。FK とオフセットの調整範囲も広がります。両端は固定です。ポーズはリングごとに通常用と自由操作用に分けて保存され、オフにすると通常のポーズに戻ります。

どのマップでも **Ctrl + Shift + L → Photo** で **Photo lights** をオンにし、Default / Match / Entrance / Training / Cinematic から選びます。スライダーを動かすと Custom に切り替わります。オフにすると元の照明に戻ります。アリーナの **Ring only** は独立して使えます。入場照明は **Entrances** で調整します。

アリーナで **Ctrl + Shift + L** を押し、入場口を選びます。**Next target** で追尾する人物を指定できます。Auto では入場路で最初に検出した人物を追います。色は入場口ごとに、明るさ・半径・距離は両側まとめて調整します。 **Ring only** をオンにするとリングの明るさを保ったまま客席と背景が暗くなります。オフで元に戻ります。

**Ctrl + Shift + B** で **Live feed** をオンにすると、8面に同じ映像が映ります。Auto は入場を追い、通常はリングの3つの画角を切り替えます。**Use current Studio view** で現在の透視カメラの構図を一時的に Custom に取り込めます。Hide はパネルだけを閉じます。停止は Live feed をオフにします。

## 简体中文

原版 CM3D2 需要 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)，无需安装 ReShade。 已有可用的 BepInEx 可直接沿用。首次安装时，将与游戏匹配的 Windows x64 或 x86 版 ZIP 解压到游戏执行文件所在目录。启动并退出游戏，确认生成 `BepInEx/config/BepInEx.cfg` 后再安装 Skyline。若已有其他加载器的 `winhttp.dll`，请先确认兼容性，避免覆盖。

以游戏执行文件所在目录为根目录，将 ZIP 中的 `BepInEx/plugins/SkylineBoxingCM3D2/` 复制到相同路径。

在摄影模式隐藏原背景，按 **Ctrl + Shift + 1** 显示主赛场，按 **Ctrl + Shift + Backspace** 移除。游戏背景列表保持不变。如需五种背部饰品，请将 `Mod/SkylineBoxing/` 中的文件复制到 MOD 加载器的数据目录。饰品需要 SkylineCore，请勿重复放置同一场景。

请保留 **SkylineCore.dll** 和三个地图文件。围绳、灯光、转播功能可按需删除对应的 DLL。请勿混用其他游戏的同名 DLL。

首次启动后退出游戏，在 `BepInEx/config/potion.boxing.skyline.cm3d2.cfg` 的 `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) 下修改与 Ctrl + Shift 搭配的按键。设为 None 可禁用。

按 **Ctrl + Shift + R** 打开围绳面板。两个训练拳台的围绳都可以直接拖动。调整 FK 时，用 **West / East** 选择拳台。**Auto contact** 对两个拳台都有效。选择 **Drag rope**，用鼠标左键拖动浅绿色标记。正对围绳时，向右拖可推向台外，向左拖可拉向台内。拖动时可随时按下或松开 Shift。按住时，向上拖到拳台外侧，向下拖到内侧，按 Esc 取消。**FK bones** 可调整单个骨骼。使用 **Save ring pose / Load ring pose** 可为每座拳台保存或读取一套手动姿势。

在绳索面板中打开 **Free mode**，可向上、下、内、外拉得更远，FK 和偏移量的调节范围也会扩大。绳索两端保持固定。每个擂台的两种模式各自保存姿势，关闭后恢复普通模式的姿势。

在任意地图按 **Ctrl + Shift + L → Photo**，打开 **Photo lights** 并选择 Default / Match / Entrance / Training / Cinematic。拖动滑块会切换到 Custom。关闭后恢复原有灯光。主场馆的 **Ring only** 可单独开关。入场灯光在 **Entrances** 中调节。

在主赛场按 **Ctrl + Shift + L** 选择入场通道。用 **Next target** 指定角色。Auto 会跟随通道上最先检测到的角色。两侧颜色可分别设置，亮度、半径和距离共用。 开启 **Ring only** 可调暗观众席和背景，拳台亮度保持不变。关闭即可恢复。

按 **Ctrl + Shift + B** 并开启 **Live feed**，八块屏幕会同步显示画面。Auto 跟拍入场过程，平时轮换三个拳台机位。**Use current Studio view** 将当前透视视角临时复制到 Custom。Hide 只隐藏面板，关闭 Live feed 才会停止转播。

## 繁體中文

原版 CM3D2 需要 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)，無須安裝 ReShade。 已有可用的 BepInEx 可直接沿用。首次安裝時，將符合遊戲位元數的 Windows x64 或 x86 版 ZIP 解壓到遊戲執行檔所在資料夾。啟動並結束遊戲，確認已產生 `BepInEx/config/BepInEx.cfg` 後再安裝 Skyline。若已有其他載入器的 `winhttp.dll`，請先確認相容性，避免覆寫。

以遊戲執行檔所在資料夾為根目錄，將 ZIP 中的 `BepInEx/plugins/SkylineBoxingCM3D2/` 複製到相同路徑。

在攝影模式隱藏原有背景，按 **Ctrl + Shift + 1** 顯示主場館，按 **Ctrl + Shift + Backspace** 移除。遊戲背景清單維持不變。若要使用五種背部飾品，請將 `Mod/SkylineBoxing/` 的檔案複製到 MOD 載入器的資料目錄。飾品需要 SkylineCore，請勿重複放置同一場景。

請保留 **SkylineCore.dll** 和三個地圖檔。圍繩、燈光、轉播功能可依需求刪除對應的 DLL。請勿混用其他遊戲的同名 DLL。

首次啟動後關閉遊戲，在 `BepInEx/config/potion.boxing.skyline.cm3d2.cfg` 的 `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) 下變更與 Ctrl + Shift 搭配的按鍵。設為 None 即可停用。

按 **Ctrl + Shift + R** 開啟圍繩面板。兩座訓練拳台的圍繩都能直接拖曳。調整 FK 時，用 **West / East** 選擇拳台。**Auto contact** 對兩座拳台都有效。選擇 **Drag rope**，用滑鼠左鍵拖曳淺綠色標記。正對圍繩時，往右拖可推向台外，往左拖可拉向台內。拖曳時可隨時按下或放開 Shift。按住時，往上拖到拳台外側，往下拖到內側，按 Esc 取消。**FK bones** 可調整個別骨骼。使用 **Save ring pose / Load ring pose** 可為每座拳台儲存或讀取一組手動姿勢。

在繩索面板開啟 **Free mode**，可往上、下、內、外拉得更遠，FK 和偏移量的調整範圍也會擴大。繩索兩端保持固定。每個擂台的兩種模式各自儲存姿勢，關閉後會還原一般模式的姿勢。

在任一地圖按 **Ctrl + Shift + L → Photo**，開啟 **Photo lights** 並選擇 Default / Match / Entrance / Training / Cinematic。拖曳滑桿會切換到 Custom。關閉後恢復原有燈光。主場館的 **Ring only** 可單獨開關。入場燈光在 **Entrances** 中調整。

在主場館按 **Ctrl + Shift + L** 選擇入場通道。用 **Next target** 指定角色。Auto 會跟隨通道上最先偵測到的角色。兩側顏色可分別設定，亮度、半徑和距離共用。 開啟 **Ring only** 可調暗觀眾席和背景，拳台亮度保持不變。關閉即可還原。

按 **Ctrl + Shift + B** 並開啟 **Live feed**，八面螢幕會同步顯示畫面。Auto 跟拍入場過程，平時輪替三個拳台鏡位。**Use current Studio view** 會將目前的透視視角暫存到 Custom。Hide 只會隱藏面板，關閉 Live feed 才會停止轉播。

## Deutsch

Für das ursprüngliche CM3D2 brauchst du [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). ReShade ist optional und für Skyline nicht erforderlich. Wenn BepInEx bereits läuft, behalte die Installation. Ansonsten entpacke die passende Windows-ZIP (x64 oder x86) neben der Spiel-EXE. Starte und beende das Spiel einmal. Prüfe vor der Installation von Skyline, ob `BepInEx/config/BepInEx.cfg` vorhanden ist. Überschreibe keine `winhttp.dll` eines anderen Loaders, ohne die Kompatibilität zu prüfen.

Kopiere `BepInEx/plugins/SkylineBoxingCM3D2/` aus der ZIP mit derselben Ordnerstruktur ins Spielverzeichnis.

Blende im Fotomodus den bisherigen Hintergrund aus. **Strg + Umschalt + 1** lädt die Arena, **Strg + Umschalt + Rücktaste** entfernt sie. Die Hintergrundliste bleibt unverändert. Für die fünf Rückenaccessoires kopierst du den Inhalt von `Mod/SkylineBoxing/` in den Datenordner deines Mod-Loaders. Sie brauchen SkylineCore. Lade dieselbe Kulisse nur einmal.

**SkylineCore.dll** und die drei Kartendateien sind erforderlich. Die DLLs für Seile, Licht und Übertragung sind optional. Verwende nur die DLLs aus dem ZIP für dieses Spiel.

Beende das Spiel nach dem ersten Start. In `BepInEx/config/potion.boxing.skyline.cm3d2.cfg` unter `[Shortcuts]` (`RemoveBackground`, `ToggleCrowd`) kannst du die Taste für Strg + Umschalt ändern. None deaktiviert das Kürzel.

Mit **Strg + Umschalt + R** öffnest du das Bedienfeld. In beiden Trainingsringen kannst du die Seile direkt ziehen. Für FK wählst du den Ring mit **West / East** aus. **Auto contact** wirkt auf beide Ringe. Ziehe unter **Drag rope** die türkise Markierung mit der linken Maustaste. Von vorn ziehst du das Seil nach rechts aus dem Ring und nach links in den Ring. Du kannst die Umschalttaste auch beim Ziehen drücken und loslassen. Halte sie gedrückt und ziehe nach oben für außen oder nach unten für innen. Esc bricht den Vorgang ab. **FK bones** steuert einzelne Gelenke. Mit **Save ring pose / Load ring pose** speicherst und lädst du pro Ring eine manuelle Pose.

Im Seilmenü erweitert **Free mode** den Spielraum beim Ziehen sowie für FK und Versatz. Die Enden bleiben an den Pfosten befestigt. Jeder Ring speichert beide Posen getrennt. Beim Ausschalten kehrst du zur normalen Pose zurück.

Öffne auf einer beliebigen Karte **Ctrl + Shift + L → Photo**, aktiviere **Photo lights** und wähle eine der Vorlagen Default / Match / Entrance / Training / Cinematic. Ein Reglerwechsel aktiviert Custom. Schalte Photo lights aus, um das vorige Licht wiederherzustellen. In der Arena funktioniert **Ring only** unabhängig davon. Die Einzugslichter findest du unter **Entrances**.

Öffne in der Arena mit **Strg + Umschalt + L** die Beleuchtung. Wähle einen Eingang und mit **Next target** eine Figur. Auto folgt der ersten erkannten Figur auf dem jeweiligen Weg. Die Farbe gilt pro Eingang, Helligkeit, Radius und Reichweite für beide. Mit **Ring only** bleiben Ring und Seile hell, während die Tribünen und der Hintergrund dunkler werden. Schalte die Option aus, um die vorherige Helligkeit wiederherzustellen.

Aktiviere unter **Strg + Umschalt + B** den **Live feed** für alle acht Bildschirme. Auto folgt dem Einzug und wechselt sonst zwischen drei Ringansichten. **Use current Studio view** übernimmt die aktuelle Perspektive für diese Sitzung als Custom. Hide schließt nur das Fenster. Schalte zum Beenden den Live feed aus.
