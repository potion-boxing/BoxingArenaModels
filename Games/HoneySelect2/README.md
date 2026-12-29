# Skyline Boxing for Honey Select 2 · StudioNEOV2 · 1.0.3

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

```text
SkylineBoxing-HS2-Studio-1.0.3.zip
├── BepInEx/plugins/SkylineBoxingHS2/
│   ├── SkylineBoxingHS2.dll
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
│           ├── SkylineBoxingHS2.dll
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
| 4 | Crowd | 관중 | 観客 | 观众 | 觀眾 | Publikum |
| 5 | Ceiling | 천장 | 天井 | 天花板 | 天花板 | Decke |
| 6 | Walls | 벽 | 壁 | 墙壁 | 牆面 | Wände |
| 7 | Focus / origin | 촬영 위치 / 원점 | 撮影位置 / 原点 | 拍摄位置 / 原点 | 拍攝位置 / 原點 | Aufnahmeort / Ursprung |
| − / = | Smaller / larger | 축소 / 확대 | 縮小 / 拡大 | 缩小 / 放大 | 縮小 / 放大 | Kleiner / größer |
| 8 | 1× / 10× | 배율 전환 | 倍率切替 | 切换比例 | 切換比例 | Maßstab |
| 9 | Reset placement | 배치 초기화 | 配置をリセット | 重置位置和比例 | 重設位置與比例 | Position und Größe zurücksetzen |

## English

Close Studio. If you already have Skyline Boxing, remove only `BepInEx/plugins/SkylineBoxingHS2/`. Keep BepInEx 5 and your other plug-ins. Install BepInEx 5 if needed, then extract the full ZIP beside `StudioNEOV2.exe`. Start with an empty background and press **Ctrl + Shift + 1**. Use the number row. These sets load through hotkeys and stay separate from the map list and scene saves. Reload the set after opening a scene.

**Ctrl + Shift + R** opens the panel in Arena and Training Room. Drag a rope in either practice ring. Use **West / East** to select a ring for FK edits. **Auto contact** reacts to characters on both rings. In **Drag rope**, left-drag the turquoise marker. From straight ahead, drag right to push out or left to pull in. You can press or release Shift mid-drag. With Shift held, drag up to push out or down to pull in. Esc cancels. Use **FK bones** for individual joints. **Save ring pose** stores one manual preset per ring. **Load ring pose** recalls it.

## 한국어

스튜디오를 종료합니다. 이전 버전이 있다면 `BepInEx/plugins/SkylineBoxingHS2/` 폴더만 삭제합니다. BepInEx 5와 다른 플러그인은 그대로 둡니다. BepInEx 5가 없다면 먼저 설치한 뒤 `StudioNEOV2.exe`가 있는 폴더에 전체 ZIP을 풉니다. 배경을 비운 상태에서 **Ctrl + Shift + 1**을 누르면 아레나가 열립니다. 숫자는 키보드 윗줄을 사용합니다. 배경은 단축키로 불러오며 맵 목록이나 씬 파일에는 저장되지 않습니다. 씬을 다시 열 때 배경도 다시 불러옵니다.

아레나와 훈련실에서 **Ctrl + Shift + R**로 로프 조작창을 엽니다. 훈련실에서는 양쪽 링의 로프를 바로 드래그할 수 있습니다. FK를 조절할 때는 **West / East**로 링을 선택합니다. **Auto contact**는 두 링 모두에서 작동합니다.

**Drag rope**에서 민트색 표시를 마우스 왼쪽 버튼으로 당깁니다. 정면에서는 오른쪽으로 끌면 바깥쪽으로, 왼쪽으로 끌면 안쪽으로 움직입니다. 드래그 중에도 Shift를 누르거나 뗄 수 있습니다. Shift를 누른 채 위로 끌면 링 바깥쪽으로, 아래로 끌면 안쪽으로 움직입니다. Esc로 취소합니다. **FK bones**에서 개별 본을 조절할 수 있습니다. **Save ring pose**는 링마다 수동 포즈 한 개를 저장하며 **Load ring pose**로 불러옵니다.

## 日本語

BepInEx 5 が必要です。スタジオを終了します。旧版がある場合は `BepInEx/plugins/SkylineBoxingHS2/` だけを削除し、BepInEx と他のプラグインは残します。`StudioNEOV2.exe` と同じフォルダーに ZIP を展開して既存の BepInEx フォルダーに統合します。背景を外し、キーボード上段の数字で **Ctrl + Shift + 1** を押すとアリーナが開きます。背景はマップ一覧には登録されず、シーンにも保存されません。シーンを開いた後にもう一度呼び出してください。

**Ctrl + Shift + R** でロープを操作します。練習場ではどちらのリングでもロープを直接ドラッグできます。FKの調整は **West / East** でリングを選びます。**Auto contact** は両方のリングで有効です。**Drag rope** で水色の印を左ドラッグします。正面では右に引くと外側、左に引くと内側に動きます。ドラッグ中でも Shift を切り替えられます。押したまま上に引くと外側、下に引くと内側に動きます。Esc で取り消します。**FK bones** で個別に調整し、**Save ring pose / Load ring pose** で各リングに手動ポーズを1つ保存・復元できます。

## 简体中文

需要 BepInEx 5。关闭工作室。如果装过旧版，只删除 `BepInEx/plugins/SkylineBoxingHS2/` 文件夹，保留 BepInEx 和其他插件。将完整 ZIP 解压到 `StudioNEOV2.exe` 所在目录，合并同名的 BepInEx 文件夹。清空背景后，使用键盘上方的数字键按 **Ctrl + Shift + 1** 打开主赛场。背景不会出现在地图列表中，也不会随场景保存。重新打开场景后，请用快捷键加载背景。

按 **Ctrl + Shift + R** 打开围绳面板。两个训练拳台的围绳都可以直接拖动。调整 FK 时，用 **West / East** 选择拳台。**Auto contact** 对两个拳台都有效。选择 **Drag rope**，用鼠标左键拖动浅绿色标记。正对围绳时，向右拖可推向台外，向左拖可拉向台内。拖动时可随时按下或松开 Shift。按住时，向上拖到拳台外侧，向下拖到内侧，按 Esc 取消。**FK bones** 可调整单个骨骼。使用 **Save ring pose / Load ring pose** 可为每座拳台保存或读取一套手动姿势。

## 繁體中文

需要 BepInEx 5。關閉工作室。若裝過舊版，只刪除 `BepInEx/plugins/SkylineBoxingHS2/` 資料夾，保留 BepInEx 和其他外掛。將完整 ZIP 解壓縮到 `StudioNEOV2.exe` 所在的資料夾，合併同名的 BepInEx 資料夾。清空背景後，使用鍵盤上排的數字鍵按 **Ctrl + Shift + 1** 開啟主場館。背景不會列在地圖清單裡，也不會隨場景儲存。重新開啟場景後，請用快速鍵載入背景。

按 **Ctrl + Shift + R** 開啟圍繩面板。兩座訓練拳台的圍繩都能直接拖曳。調整 FK 時，用 **West / East** 選擇拳台。**Auto contact** 對兩座拳台都有效。選擇 **Drag rope**，用滑鼠左鍵拖曳淺綠色標記。正對圍繩時，往右拖可推向台外，往左拖可拉向台內。拖曳時可隨時按下或放開 Shift。按住時，往上拖到拳台外側，往下拖到內側，按 Esc 取消。**FK bones** 可調整個別骨骼。使用 **Save ring pose / Load ring pose** 可為每座拳台儲存或讀取一組手動姿勢。

## Deutsch

Installiere BepInEx 5 und schließe das Studio. Entferne bei einer früheren Installation nur den Ordner `BepInEx/plugins/SkylineBoxingHS2/`. Behalte BepInEx und alle anderen Plug-ins. Entpacke das vollständige ZIP im Ordner mit `StudioNEOV2.exe` und führe die beiden BepInEx-Ordner zusammen. Entferne den bisherigen Hintergrund und drücke **Strg + Umschalt + 1** in der oberen Zahlenreihe. Die Kulissen erscheinen nicht in der Kartenliste. Lade sie nach dem Öffnen einer Szene erneut per Tastenkürzel.

Mit **Strg + Umschalt + R** öffnest du das Bedienfeld. In beiden Trainingsringen kannst du die Seile direkt ziehen. Für FK wählst du den Ring mit **West / East** aus. **Auto contact** wirkt auf beide Ringe. Ziehe unter **Drag rope** die türkise Markierung mit der linken Maustaste. Von vorn ziehst du das Seil nach rechts aus dem Ring und nach links in den Ring. Du kannst die Umschalttaste auch beim Ziehen drücken und loslassen. Halte sie gedrückt und ziehe nach oben für außen oder nach unten für innen. Esc bricht den Vorgang ab. **FK bones** steuert einzelne Gelenke. Mit **Save ring pose / Load ring pose** speicherst und lädst du pro Ring eine manuelle Pose.
