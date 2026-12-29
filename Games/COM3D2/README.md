# Skyline Boxing for Custom Order Maid 3D 2 · 1.0.0

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

```text
SkylineBoxing-COM3D2-1.0.0.zip
├── BepInEx/plugins/SkylineBoxingCOM3D2/
│   ├── SkylineBoxingCOM3D2.dll
│   ├── Arena.skymap
│   ├── Training.skymap
│   └── WeighIn.skymap
├── SkylineBoxingCOM3D2-README.md
└── SkylineBoxingCOM3D2-LICENSE.txt
```

```text
COM3D2/
├── COM3D2x64.exe / COM3D2OHx64.exe
├── BepInEx/
│   └── plugins/
│       └── SkylineBoxingCOM3D2/
│           ├── SkylineBoxingCOM3D2.dll
│           ├── Arena.skymap
│           ├── Training.skymap
│           └── WeighIn.skymap
├── SkylineBoxingCOM3D2-README.md
└── SkylineBoxingCOM3D2-LICENSE.txt
```

| Ctrl + Shift + | English | 한국어 | 日本語 | 简体中文 | 繁體中文 | Deutsch |
|---|---|---|---|---|---|---|
| 1 | Arena | 아레나 | アリーナ | 主赛场 | 主場館 | Arena |
| 2 | Training Room | 훈련실 | 練習場 | 训练馆 | 訓練館 | Trainingsraum |
| 3 | Weigh-In | 계체장 | 計量会場 | 称重区 | 過磅區 | Wiegen |
| 0 | Remove set | 배경 제거 | 背景を外す | 移除背景 | 移除背景 | Kulisse entfernen |
| R | Rope controls | 로프 조작창 | ロープ操作 | 围绳面板 | 圍繩面板 | Ringseile |
| 4 | Crowd | 관중 | 観客 | 观众 | 觀眾 | Publikum |
| 5 | Ceiling | 천장 | 天井 | 天花板 | 天花板 | Decke |
| 6 | Walls | 벽 | 壁 | 墙壁 | 牆面 | Wände |
| 7 | Focus / origin | 촬영 위치 / 원점 | 撮影位置 / 原点 | 拍摄位置 / 原点 | 拍攝位置 / 原點 | Aufnahmeort / Ursprung |
| − / = | Smaller / larger | 축소 / 확대 | 縮小 / 拡大 | 缩小 / 放大 | 縮小 / 放大 | Kleiner / größer |
| 8 | 1× / 10× | 배율 전환 | 倍率切替 | 切换比例 | 切換比例 | Maßstab |
| 9 | Reset placement | 배치 초기화 | 配置をリセット | 重置位置和比例 | 重設位置與比例 | Position und Größe zurücksetzen |

## English

Close the game. Install BepInEx 5 if needed. If you have an older copy, remove only `BepInEx/plugins/SkylineBoxingCOM3D2/`. Extract the full ZIP into the game folder. In photo mode, choose an empty background and press **Ctrl + Shift + 1** on the number row. The set loads by hotkey and is cleared on scene changes. Reload it after opening a photo scene.

**Ctrl + Shift + R** opens the panel in Arena and Training Room. Drag a rope in either practice ring. Use **West / East** to select a ring for FK edits. **Auto contact** reacts to characters on both rings. In **Drag rope**, left-drag the turquoise marker. From straight ahead, drag right to push out or left to pull in. You can press or release Shift mid-drag. With Shift held, drag up to push out or down to pull in. Esc cancels. Use **FK bones** for individual joints. **Save ring pose** stores one manual preset per ring. **Load ring pose** recalls it.

## 한국어

게임을 종료합니다. BepInEx 5가 없다면 먼저 설치합니다. 이전 버전이 있다면 `BepInEx/plugins/SkylineBoxingCOM3D2/` 폴더만 삭제한 뒤 게임 폴더에 전체 ZIP을 풉니다. 포토 모드에서 배경을 비우고 키보드 윗줄의 숫자 키로 **Ctrl + Shift + 1**을 누르면 아레나가 열립니다. 배경은 단축키로 불러오며 씬이 바뀌면 해제됩니다. 저장한 씬을 열 때 배경도 다시 불러옵니다.

아레나와 훈련실에서 **Ctrl + Shift + R**로 로프 조작창을 엽니다. 훈련실에서는 양쪽 링의 로프를 바로 드래그할 수 있습니다. FK를 조절할 때는 **West / East**로 링을 선택합니다. **Auto contact**는 두 링 모두에서 작동합니다.

**Drag rope**에서 민트색 표시를 마우스 왼쪽 버튼으로 당깁니다. 정면에서는 오른쪽으로 끌면 바깥쪽으로, 왼쪽으로 끌면 안쪽으로 움직입니다. 드래그 중에도 Shift를 누르거나 뗄 수 있습니다. Shift를 누른 채 위로 끌면 링 바깥쪽으로, 아래로 끌면 안쪽으로 움직입니다. Esc로 취소합니다. **FK bones**에서 개별 본을 조절할 수 있습니다. **Save ring pose**는 링마다 수동 포즈 한 개를 저장하며 **Load ring pose**로 불러옵니다.

## 日本語

ゲームを終了し、BepInEx 5 が入っていることを確認します。旧版がある場合は `BepInEx/plugins/SkylineBoxingCOM3D2/` だけを削除して、ゲームフォルダーに ZIP を展開します。スタジオモードで背景を外し、キーボード上段の数字で **Ctrl + Shift + 1** を押すとアリーナが開きます。シーンが切り替わると背景は消えるので、読み込み後にもう一度呼び出してください。

**Ctrl + Shift + R** でロープを操作します。練習場ではどちらのリングでもロープを直接ドラッグできます。FKの調整は **West / East** でリングを選びます。**Auto contact** は両方のリングで有効です。**Drag rope** で水色の印を左ドラッグします。正面では右に引くと外側、左に引くと内側に動きます。ドラッグ中でも Shift を切り替えられます。押したまま上に引くと外側、下に引くと内側に動きます。Esc で取り消します。**FK bones** で個別に調整し、**Save ring pose / Load ring pose** で各リングに手動ポーズを1つ保存・復元できます。

## 简体中文

退出游戏，确认已安装 BepInEx 5。如果装过旧版，只删除 `BepInEx/plugins/SkylineBoxingCOM3D2/` 文件夹，再将完整 ZIP 解压到游戏目录。在摄影模式下清空背景，用键盘上方的数字键按 **Ctrl + Shift + 1** 加载主赛场。切换场景后背景会清除，请用快捷键重新加载。

按 **Ctrl + Shift + R** 打开围绳面板。两个训练拳台的围绳都可以直接拖动。调整 FK 时，用 **West / East** 选择拳台。**Auto contact** 对两个拳台都有效。选择 **Drag rope**，用鼠标左键拖动浅绿色标记。正对围绳时，向右拖可推向台外，向左拖可拉向台内。拖动时可随时按下或松开 Shift。按住时，向上拖到拳台外侧，向下拖到内侧，按 Esc 取消。**FK bones** 可调整单个骨骼。使用 **Save ring pose / Load ring pose** 可为每座拳台保存或读取一套手动姿势。

## 繁體中文

退出遊戲，確認已安裝 BepInEx 5。若裝過舊版，只刪除 `BepInEx/plugins/SkylineBoxingCOM3D2/` 資料夾，再將完整 ZIP 解壓縮至遊戲資料夾。在攝影模式下清空背景，用鍵盤上排的數字鍵按 **Ctrl + Shift + 1** 載入主場館。切換場景後背景會清除，請用快速鍵重新載入。

按 **Ctrl + Shift + R** 開啟圍繩面板。兩座訓練拳台的圍繩都能直接拖曳。調整 FK 時，用 **West / East** 選擇拳台。**Auto contact** 對兩座拳台都有效。選擇 **Drag rope**，用滑鼠左鍵拖曳淺綠色標記。正對圍繩時，往右拖可推向台外，往左拖可拉向台內。拖曳時可隨時按下或放開 Shift。按住時，往上拖到拳台外側，往下拖到內側，按 Esc 取消。**FK bones** 可調整個別骨骼。使用 **Save ring pose / Load ring pose** 可為每座拳台儲存或讀取一組手動姿勢。

## Deutsch

Schließe das Spiel und installiere bei Bedarf BepInEx 5. Entferne bei einer älteren Installation nur `BepInEx/plugins/SkylineBoxingCOM3D2/`. Entpacke das gesamte ZIP im Spielordner. Wähle im Fotomodus einen leeren Hintergrund und drücke **Strg + Umschalt + 1** mit der oberen Zahlenreihe. Bei einem Szenenwechsel wird die Kulisse entfernt. Lade sie danach per Tastenkürzel erneut.

Mit **Strg + Umschalt + R** öffnest du das Bedienfeld. In beiden Trainingsringen kannst du die Seile direkt ziehen. Für FK wählst du den Ring mit **West / East** aus. **Auto contact** wirkt auf beide Ringe. Ziehe unter **Drag rope** die türkise Markierung mit der linken Maustaste. Von vorn ziehst du das Seil nach rechts aus dem Ring und nach links in den Ring. Du kannst die Umschalttaste auch beim Ziehen drücken und loslassen. Halte sie gedrückt und ziehe nach oben für außen oder nach unten für innen. Esc bricht den Vorgang ab. **FK bones** steuert einzelne Gelenke. Mit **Save ring pose / Load ring pose** speicherst und lädst du pro Ring eine manuelle Pose.
