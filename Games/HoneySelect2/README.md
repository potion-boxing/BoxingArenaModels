# Skyline Boxing for Honey Select 2 · StudioNEOV2 · 1.3.0

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

```text
SkylineBoxing-HS2-Studio-1.3.0.zip
├── BepInEx/plugins/SkylineBoxingHS2/
│   ├── SkylineCore.dll
│   ├── SkylineRopes.dll
│   ├── SkylineLighting.dll
│   ├── SkylineBroadcast.dll
│   ├── Arena.skymap
│   ├── Training.skymap
│   └── WeighIn.skymap
├── SkylineBoxingHS2-README.md
└── SkylineBoxingHS2-LICENSE.txt
```

```text
HoneySelect2/
├── StudioNEOV2.exe
├── BepInEx/
│   └── plugins/
│       └── SkylineBoxingHS2/
│           ├── SkylineCore.dll
│           ├── SkylineRopes.dll
│           ├── SkylineLighting.dll
│           ├── SkylineBroadcast.dll
│           ├── Arena.skymap
│           ├── Training.skymap
│           └── WeighIn.skymap
├── SkylineBoxingHS2-README.md
└── SkylineBoxingHS2-LICENSE.txt
```

| Ctrl + Shift + | English | 한국어 | 日本語 | 简体中文 | 繁體中文 | Deutsch |
|---|---|---|---|---|---|---|
| 1 | Arena | 아레나 | アリーナ | 主赛场 | 主場館 | Arena |
| 2 | Training Room | 훈련실 | 練習場 | 训练馆 | 訓練館 | Trainingsraum |
| 3 | Weigh-In | 계체장 | 計量会場 | 称重区 | 過磅區 | Wiegen |
| 0 | Remove set | 배경 제거 | 背景を外す | 移除背景 | 移除背景 | Kulisse entfernen |
| R | Rope controls | 로프 조작창 | ロープ操作 | 围绳面板 | 圍繩面板 | Ringseile |
| L | Entrance lights | 입장 조명 | 入場照明 | 入场灯光 | 入場燈光 | Einzugslicht |
| B | Broadcast | 중계 화면 | 中継画面 | 转播画面 | 轉播畫面 | Übertragung |
| 4 | Crowd | 관중 | 観客 | 观众 | 觀眾 | Publikum |
| 5 | Ceiling | 천장 | 天井 | 天花板 | 天花板 | Decke |
| 6 | Walls | 벽 | 壁 | 墙壁 | 牆面 | Wände |
| 7 | Focus / origin | 촬영 위치 / 원점 | 撮影位置 / 原点 | 拍摄位置 / 原点 | 拍攝位置 / 原點 | Aufnahmeort / Ursprung |
| − / = | Smaller / larger | 축소 / 확대 | 縮小 / 拡大 | 缩小 / 放大 | 縮小 / 放大 | Kleiner / größer |
| 8 | 1× / 10× | 배율 전환 | 倍率切替 | 切换比例 | 切換比例 | Maßstab |
| 9 | Reset placement | 배치 초기화 | 配置をリセット | 重置位置和比例 | 重設位置與比例 | Position und Größe zurücksetzen |

## English

Close Studio. If you already have Skyline Boxing, remove only `BepInEx/plugins/SkylineBoxingHS2/`. Keep BepInEx 5 and your other plug-ins. Install BepInEx 5 if needed, then extract the full ZIP beside `StudioNEOV2.exe`. Choose **Skyline Boxing** in the Studio map list or use **Ctrl + Shift + 1 / 2 / 3** on the number row. The default scale is 10×. Hold **Ctrl + Shift** and press **− / =** to resize, **8** for 1× or 10×, or **9** to reset to 10×. The plug-in adds these entries at runtime. Select the set again after loading a scene.

Keep **SkylineCore.dll** and the three map files. You can remove **SkylineRopes.dll**, **SkylineLighting.dll** or **SkylineBroadcast.dll** if you do not use that feature. Use only DLLs from this game’s ZIP.

In Arena, **Ctrl + Shift + L** controls the blue and red entrance lights. Choose an entrance, then cycle through characters with **Next target**. Auto follows the first character detected on that walkway. RGB is per entrance. Intensity, radius and range affect both. Turn on **Ring only** to dim the audience and venue while keeping the ring lit. Turn it off to restore the original brightness.

**Ctrl + Shift + B** opens Broadcast. Turn on **Live feed** to show the same picture on eight screens. Auto follows an entrance, then cycles through three ring views. **Use current Studio view** saves the current perspective as Custom for this session. Hide closes the panel. Turn off Live feed to stop rendering.

**Ctrl + Shift + R** opens the panel in Arena and Training Room. Drag a rope in either practice ring. Use **West / East** to select a ring for FK edits. **Auto contact** reacts to characters on both rings. In **Drag rope**, left-drag the turquoise marker. From straight ahead, drag right to push out or left to pull in. You can press or release Shift mid-drag. With Shift held, drag up to push out or down to pull in. Esc cancels. Use **FK bones** for individual joints. **Save ring pose** stores one manual preset per ring. **Load ring pose** recalls it.

## 한국어

스튜디오를 종료합니다. 이전 버전이 있다면 `BepInEx/plugins/SkylineBoxingHS2/` 폴더만 삭제합니다. BepInEx 5와 다른 플러그인은 그대로 둡니다. BepInEx 5가 없다면 먼저 설치한 뒤 `StudioNEOV2.exe`가 있는 폴더에 전체 ZIP을 풉니다. 스튜디오 맵 목록에서 **Skyline Boxing** 항목을 선택하거나 키보드 윗줄의 **Ctrl + Shift + 1 / 2 / 3**으로 불러옵니다. 기본 배율은 10배입니다. **Ctrl + Shift**를 누른 채 **− / =**로 크기를 조절하고 **8**로 1배와 10배를 전환합니다. **9**를 누르면 위치와 배율이 초기화됩니다. 플러그인이 실행 중에만 목록에 추가하므로 저장한 씬을 열면 맵을 다시 선택합니다.

**SkylineCore.dll**과 맵 파일 세 개는 필수입니다. 로프·조명·중계 중 쓰지 않는 기능은 해당 DLL만 삭제할 수 있습니다. 파일명이 같아도 다른 게임용 DLL과 섞지 마십시오.

아레나에서 **Ctrl + Shift + L**로 조명 창을 엽니다. 입장로를 고른 뒤 **Next target**으로 캐릭터를 지정합니다. Auto는 해당 입장로에서 감지한 첫 캐릭터를 따라갑니다. 색상은 입장로별로, 밝기·반경·거리는 양쪽에 함께 적용됩니다. **Ring only**를 켜면 링 밝기는 유지되고 관중석과 배경이 어두워집니다. 끄면 원래 밝기로 돌아옵니다.

**Ctrl + Shift + B**를 누른 뒤 **Live feed**를 켜면 전광판 8면에 같은 영상이 나옵니다. Auto는 입장 장면을 따라가다가 링 구도 세 개를 번갈아 보여줍니다. **Use current Studio view**는 현재 원근 카메라 구도를 Custom에 임시로 복사합니다. Hide는 창만 닫습니다. 중계를 멈추려면 Live feed를 끕니다.

아레나와 훈련실에서 **Ctrl + Shift + R**로 로프 조작창을 엽니다. 훈련실에서는 양쪽 링의 로프를 바로 드래그할 수 있습니다. FK를 조절할 때는 **West / East**로 링을 선택합니다. **Auto contact**는 두 링 모두에서 작동합니다.

**Drag rope**에서 민트색 표시를 마우스 왼쪽 버튼으로 당깁니다. 정면에서는 오른쪽으로 끌면 바깥쪽으로, 왼쪽으로 끌면 안쪽으로 움직입니다. 드래그 중에도 Shift를 누르거나 뗄 수 있습니다. Shift를 누른 채 위로 끌면 링 바깥쪽으로, 아래로 끌면 안쪽으로 움직입니다. Esc로 취소합니다. **FK bones**에서 개별 본을 조절할 수 있습니다. **Save ring pose**는 링마다 수동 포즈 한 개를 저장하며 **Load ring pose**로 불러옵니다.

## 日本語

BepInEx 5 が必要です。スタジオを終了します。旧版がある場合は `BepInEx/plugins/SkylineBoxingHS2/` だけを削除し、BepInEx と他のプラグインは残します。`StudioNEOV2.exe` と同じフォルダーに ZIP を展開して既存の BepInEx フォルダーに統合します。マップ一覧の **Skyline Boxing** から選ぶか、キーボード上段の **Ctrl + Shift + 1 / 2 / 3** で開きます。初期倍率は10倍です。**Ctrl + Shift** を押しながら **− / =** で拡大縮小、**8** で1倍と10倍の切り替え、**9** で初期化できます。プラグインが実行時に追加するため、シーンを開いた後にマップを選び直してください。

**SkylineCore.dll** と3つのマップは必須です。ロープ・照明・中継は不要な機能の DLL を外せます。同名でも他のゲーム用の DLL は使えません。

アリーナで **Ctrl + Shift + L** を押し、入場口を選びます。**Next target** で追尾する人物を指定できます。Auto では入場路で最初に検出した人物を追います。色は入場口ごとに、明るさ・半径・距離は両側まとめて調整します。 **Ring only** をオンにするとリングの明るさを保ったまま客席と背景が暗くなります。オフで元に戻ります。

**Ctrl + Shift + B** で **Live feed** をオンにすると、8面に同じ映像が映ります。Auto は入場を追い、通常はリングの3つの画角を切り替えます。**Use current Studio view** で現在の透視カメラの構図を一時的に Custom に取り込めます。Hide はパネルだけを閉じます。停止は Live feed をオフにします。

**Ctrl + Shift + R** でロープを操作します。練習場ではどちらのリングでもロープを直接ドラッグできます。FKの調整は **West / East** でリングを選びます。**Auto contact** は両方のリングで有効です。**Drag rope** で水色の印を左ドラッグします。正面では右に引くと外側、左に引くと内側に動きます。ドラッグ中でも Shift を切り替えられます。押したまま上に引くと外側、下に引くと内側に動きます。Esc で取り消します。**FK bones** で個別に調整し、**Save ring pose / Load ring pose** で各リングに手動ポーズを1つ保存・復元できます。

## 简体中文

需要 BepInEx 5。关闭工作室。如果装过旧版，只删除 `BepInEx/plugins/SkylineBoxingHS2/` 文件夹，保留 BepInEx 和其他插件。将完整 ZIP 解压到 `StudioNEOV2.exe` 所在目录，合并同名的 BepInEx 文件夹。从地图列表中选择 **Skyline Boxing**，也可以按 **Ctrl + Shift + 1 / 2 / 3**。默认倍率为10倍。按住 **Ctrl + Shift**，用 **− / =** 调整大小，**8** 切换1倍和10倍，**9** 重置。插件仅在运行时添加这些地图，打开场景后请重新选择。

请保留 **SkylineCore.dll** 和三个地图文件。围绳、灯光、转播功能可按需删除对应的 DLL。请勿混用其他游戏的同名 DLL。

在主赛场按 **Ctrl + Shift + L** 选择入场通道。用 **Next target** 指定角色。Auto 会跟随通道上最先检测到的角色。两侧颜色可分别设置，亮度、半径和距离共用。 开启 **Ring only** 可调暗观众席和背景，拳台亮度保持不变。关闭即可恢复。

按 **Ctrl + Shift + B** 并开启 **Live feed**，八块屏幕会同步显示画面。Auto 跟拍入场过程，平时轮换三个拳台机位。**Use current Studio view** 将当前透视视角临时复制到 Custom。Hide 只隐藏面板，关闭 Live feed 才会停止转播。

按 **Ctrl + Shift + R** 打开围绳面板。两个训练拳台的围绳都可以直接拖动。调整 FK 时，用 **West / East** 选择拳台。**Auto contact** 对两个拳台都有效。选择 **Drag rope**，用鼠标左键拖动浅绿色标记。正对围绳时，向右拖可推向台外，向左拖可拉向台内。拖动时可随时按下或松开 Shift。按住时，向上拖到拳台外侧，向下拖到内侧，按 Esc 取消。**FK bones** 可调整单个骨骼。使用 **Save ring pose / Load ring pose** 可为每座拳台保存或读取一套手动姿势。

## 繁體中文

需要 BepInEx 5。關閉工作室。若裝過舊版，只刪除 `BepInEx/plugins/SkylineBoxingHS2/` 資料夾，保留 BepInEx 和其他外掛。將完整 ZIP 解壓縮到 `StudioNEOV2.exe` 所在的資料夾，合併同名的 BepInEx 資料夾。從地圖清單選擇 **Skyline Boxing**，也可以按 **Ctrl + Shift + 1 / 2 / 3**。預設倍率為10倍。按住 **Ctrl + Shift**，用 **− / =** 調整大小，**8** 切換1倍和10倍，**9** 重設。外掛僅在執行時加入這些地圖，開啟場景後請重新選擇。

請保留 **SkylineCore.dll** 和三個地圖檔。圍繩、燈光、轉播功能可依需求刪除對應的 DLL。請勿混用其他遊戲的同名 DLL。

在主場館按 **Ctrl + Shift + L** 選擇入場通道。用 **Next target** 指定角色。Auto 會跟隨通道上最先偵測到的角色。兩側顏色可分別設定，亮度、半徑和距離共用。 開啟 **Ring only** 可調暗觀眾席和背景，拳台亮度保持不變。關閉即可還原。

按 **Ctrl + Shift + B** 並開啟 **Live feed**，八面螢幕會同步顯示畫面。Auto 跟拍入場過程，平時輪替三個拳台鏡位。**Use current Studio view** 會將目前的透視視角暫存到 Custom。Hide 只會隱藏面板，關閉 Live feed 才會停止轉播。

按 **Ctrl + Shift + R** 開啟圍繩面板。兩座訓練拳台的圍繩都能直接拖曳。調整 FK 時，用 **West / East** 選擇拳台。**Auto contact** 對兩座拳台都有效。選擇 **Drag rope**，用滑鼠左鍵拖曳淺綠色標記。正對圍繩時，往右拖可推向台外，往左拖可拉向台內。拖曳時可隨時按下或放開 Shift。按住時，往上拖到拳台外側，往下拖到內側，按 Esc 取消。**FK bones** 可調整個別骨骼。使用 **Save ring pose / Load ring pose** 可為每座拳台儲存或讀取一組手動姿勢。

## Deutsch

Installiere BepInEx 5 und schließe das Studio. Entferne bei einer früheren Installation nur den Ordner `BepInEx/plugins/SkylineBoxingHS2/`. Behalte BepInEx und alle anderen Plug-ins. Entpacke das vollständige ZIP im Ordner mit `StudioNEOV2.exe` und führe die beiden BepInEx-Ordner zusammen. Wähle **Skyline Boxing** in der Kartenliste oder drücke **Strg + Umschalt + 1 / 2 / 3**. Die Karte startet in zehnfacher Größe. Halte **Strg + Umschalt** gedrückt und passe die Größe mit **− / =** an. Mit **8** wechselst du zwischen 1× und 10×. Mit **9** setzt du die Platzierung zurück. Das Plug-in ergänzt die Liste zur Laufzeit. Wähle die Karte nach dem Laden einer Szene erneut aus.

**SkylineCore.dll** und die drei Kartendateien sind erforderlich. Die DLLs für Seile, Licht und Übertragung sind optional. Verwende nur die DLLs aus dem ZIP für dieses Spiel.

Öffne in der Arena mit **Strg + Umschalt + L** die Beleuchtung. Wähle einen Eingang und mit **Next target** eine Figur. Auto folgt der ersten erkannten Figur auf dem jeweiligen Weg. Die Farbe gilt pro Eingang, Helligkeit, Radius und Reichweite für beide. Mit **Ring only** bleiben Ring und Seile hell, während die Tribünen und der Hintergrund dunkler werden. Schalte die Option aus, um die vorherige Helligkeit wiederherzustellen.

Aktiviere unter **Strg + Umschalt + B** den **Live feed** für alle acht Bildschirme. Auto folgt dem Einzug und wechselt sonst zwischen drei Ringansichten. **Use current Studio view** übernimmt die aktuelle Perspektive für diese Sitzung als Custom. Hide schließt nur das Fenster. Schalte zum Beenden den Live feed aus.

Mit **Strg + Umschalt + R** öffnest du das Bedienfeld. In beiden Trainingsringen kannst du die Seile direkt ziehen. Für FK wählst du den Ring mit **West / East** aus. **Auto contact** wirkt auf beide Ringe. Ziehe unter **Drag rope** die türkise Markierung mit der linken Maustaste. Von vorn ziehst du das Seil nach rechts aus dem Ring und nach links in den Ring. Du kannst die Umschalttaste auch beim Ziehen drücken und loslassen. Halte sie gedrückt und ziehe nach oben für außen oder nach unten für innen. Esc bricht den Vorgang ab. **FK bones** steuert einzelne Gelenke. Mit **Save ring pose / Load ring pose** speicherst und lädst du pro Ring eine manuelle Pose.
