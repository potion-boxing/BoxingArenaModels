# Skyline Boxing · 3D Custom Girl XP5 1.2.2

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

[Download one ZIP](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/xp5-v1.2.2)

**Native DX9** · [Install without ReShade](Runtime/Native.md). Choose Standard (130 cm) or Tall (160 cm) with NativeDX9 in the filename. Use only one ZIP. The instructions below apply to ReShade.

**자체 DX9판** · [ReShade 없이 설치하기](Runtime/Native.md). NativeDX9가 붙은 단신용 또는 장신용 하나만 설치하세요. 아래 설명은 ReShade판용입니다.

| Top rope | ReShade Live Studio |
|---|---|
| 130 cm | `SkylineBoxing-XP5-Standard-Live-Studio-1.2.2.zip` |
| 160 cm | `SkylineBoxing-XP5-Tall-Live-Studio-1.2.2.zip` |

[Live Studio controls](Runtime/Studio.md) · Ctrl + F11 → Ctrl + Shift + W / A / S / D (↑ / ← / ↓ / →)

## ZIP contents

```text
SkylineBoxing-XP5-*.zip
├── arcs/
│   ├── SkylineBoxing_Arena.tah
│   ├── SkylineBoxing_Training.tah
│   ├── SkylineBoxing_WeighIn.tah
│   └── SkylineBoxing_Pose*.tah  (01–17)
├── SkylineBoxing-XP5-Sources/  (20 JSON files)
├── Studio.md
├── SkylineBoxing-XP5-README.md
├── SkylineBoxing-XP5-LICENSE.txt
└── SkylineContact.addon32
```

## Installed files

```text
XP5/
├── ObsDX9.exe
├── arcs/
│   ├── base.tah                (game)
│   └── SkylineBoxing_*.tah     (3 backgrounds + 17 optional poses)
├── d3d9.dll                    (ReShade, installed separately)
└── SkylineContact.addon32
```

[ReShade with full add-on support](https://reshade.me/) · Direct3D 9 · 32-bit

## English

### First installation

1. **Live Studio** · Standard (130 cm) / Tall (160 cm) · Choose one ZIP.
2. Close XP5. Back up saves, settings and any older Skyline files outside the installation folder. Move any old `SkylineBoxing_ArenaNight.tah` outside `arcs/`.
3. Run [ReShade · Full Add-On Support](https://reshade.me/#download). Select ObsDX9.exe, not the launcher, then DirectX 9. On **Select effects to install**, click **Skip**. No shader pack or preset is required. Do not overwrite an existing d3d9.dll.
4. Place SkylineContact.addon32 next to the 32-bit d3d9.dll, outside arcs/.
5. Copy the extracted Skyline TAHs beside arcs/base.tah. Select Arena. In Live, Ctrl + F11 toggles the screens and Ctrl + F10 toggles contact. Live Studio only — Ctrl + Shift + left drag adjusts a rope. With Ctrl + Shift held, F toggles Free mode, L cycles lighting and B dims the stands in Arena.

**If something is missing**

Open Arena from the Live Studio ZIP. The 17 Pose backgrounds have fixed ropes. Press **Home** and check **Add-ons** for `SkylineContact`. If missing, set the add-on search path to the folder containing `ObsDX9.exe` and `SkylineContact.addon32`, then restart XP5.

If **Print Screen** also saves a copy in the game folder, click the screenshot key in ReShade **Settings** and press **Backspace**. XP5 will still save its own snapshots.

**Update or uninstall**

Close the game and move only these Skyline files or folders out of the game directory. Keep other mods and loaders. For updates, install the new complete ZIP after this step.

- `arcs/SkylineBoxing_*.tah`
- `SkylineContact.addon32` (Live Studio)

### Controls and details

| Live Studio 1.2.2 | How to use it |
|---|---|
| Ring only | Arena · **Ctrl + Shift + B** · 0% → 50% → 70% → 90% → 0% |
| 17 rope poses | Choose a highlighted edge in Backgrounds. LEAN pushes the ropes out and DOWN lowers them. MAIN is the arena, WEST and EAST are the training rings, BOTH moves both. |
| Live | Contact works in Arena and in Training. The 17 poses stay fixed, so position your character by hand. |

Close XP5. Back up the old Skyline Boxing TAH files outside `arcs/`. Pick one ZIP and put its TAH files beside `base.tah`. You can omit any Pose files. Leave other mods in place.

For Live, install ReShade with full add-on support first. Keep any existing D3D9 wrapper safe. Place `SkylineContact.addon32` beside `d3d9.dll`. Move towards the ropes from inside the ring. **Ctrl + F10** toggles contact, initially on. This experimental feature uses visible surfaces. Clothing can trigger it and contact can drop out of frame.

## 한국어

### 처음 설치하기

1. **Live Studio** · Standard (130 cm) / Tall (160 cm) · ZIP 하나만 선택합니다.
2. XP5 실행을 종료하고 세이브, 설정, 기존 Skyline 파일을 설치 폴더 밖에 복사해 둡니다. 기존 `SkylineBoxing_ArenaNight.tah`는 `arcs/` 밖으로 옮깁니다.
3. [ReShade · Full Add-On Support](https://reshade.me/#download) 설치 프로그램에서 런처 대신 ObsDX9.exe를 고르고 DirectX 9를 선택합니다. **Select effects to install** 화면은 **Skip**을 누릅니다. 효과 팩이나 프리셋은 필요 없습니다. 기존 d3d9.dll은 덮어쓰지 마십시오.
4. 32비트 d3d9.dll 옆에 SkylineContact.addon32를 둡니다. arcs/ 밖입니다.
5. 압축을 푼 Skyline TAH를 arcs/base.tah 옆에 넣고 배경에서 Arena를 고릅니다. Live에서 Ctrl + F11은 전광판, Ctrl + F10은 자동 접촉 전환입니다. Live Studio에서 Ctrl + Shift를 누른 채 왼쪽 버튼으로 로프를 끕니다. 같은 조합에 F는 Free 모드, L은 조명 전환, B는 일반 아레나의 관중석 암전입니다.

**문제가 생기면**

Live Studio ZIP에 있는 Arena를 선택합니다. 포즈 배경 17종은 로프가 고정돼 있습니다. **Home**을 눌러 **애드온** 탭에서 `SkylineContact`를 찾습니다. 목록에 없으면 애드온 검색 경로를 `ObsDX9.exe`와 `SkylineContact.addon32`가 함께 있는 폴더로 지정하고 게임을 다시 실행합니다.

**Print Screen**을 눌렀을 때 게임 폴더에도 사진이 생기면 ReShade **설정**에서 스크린샷 단축키 칸을 클릭하고 **Backspace**를 누릅니다. 게임에서 찍은 사진은 계속 문서 폴더에 저장됩니다.

**업데이트와 삭제**

게임 종료 후 아래 Skyline 항목만 게임 폴더 밖으로 옮깁니다. 다른 모드와 로더는 유지합니다. 업데이트할 때는 그다음 새 ZIP 전체를 설치합니다.

- `arcs/SkylineBoxing_*.tah`
- `SkylineContact.addon32` (Live Studio)

### 조작법과 세부 설정

| Live Studio 1.2.2 | 사용법 |
|---|---|
| 관중석 암전 | Arena · **Ctrl + Shift + B** · 0% → 50% → 70% → 90% → 0% |
| 로프 포즈 17종 | 아이콘에서 색으로 표시된 쪽이 바깥으로 밀리거나(LEAN) 아래로 내려갑니다(DOWN). MAIN은 아레나, WEST와 EAST는 훈련실의 서쪽과 동쪽 링, BOTH는 양쪽 링입니다. |
| Live | 아레나와 훈련실에서 접촉에 따라 로프가 휩니다. 포즈 17종은 고정 배경이므로 캐릭터 위치를 직접 맞춥니다. |

XP5를 종료하고 기존 Skyline Boxing TAH 파일만 `arcs/` 밖으로 옮깁니다. 단신용(Standard 130cm) 또는 장신용(Tall 160cm) ZIP 하나를 골라 `base.tah` 옆에 TAH 파일을 넣습니다. Pose 파일은 원하는 것만 설치할 수 있습니다.

Live는 ReShade의 full add-on support 버전을 설치한 뒤 `d3d9.dll` 옆에 `SkylineContact.addon32`를 넣습니다. 링 안에서 로프 쪽으로 이동합니다. **Ctrl + F10**으로 자동 접촉을 켜고 끕니다. 기본값은 켜짐입니다. 화면에 보이는 부분으로 접촉을 추정하는 실험 기능이라 옷에 반응하거나 화면 밖에서 풀릴 수 있습니다.

## 日本語

### 初めての導入

1. **Live Studio** · Standard (130 cm) / Tall (160 cm) · どちらか一つを選びます。
2. XP5 を終了し、セーブデータ、設定、旧版の Skyline ファイルを別の場所にバックアップします。 旧版の `SkylineBoxing_ArenaNight.tah` を `arcs/` の外に移します。
3. [ReShade · Full Add-On Support](https://reshade.me/#download) でランチャーではなく ObsDX9.exe、次に DirectX 9 を選びます。**Select effects to install** では **Skip** を押します。エフェクトとプリセットは不要です。既存の d3d9.dll は上書きしないでください。
4. 32ビットの d3d9.dll と同じ場所に SkylineContact.addon32 を置きます。arcs/ の外です。
5. 展開した Skyline の TAH を arcs/base.tah の隣に置き、Arena を選びます。Live では Ctrl + F11 で中継、Ctrl + F10 で接触を切り替えます。 Live Studio では Ctrl + Shift を押しながら左ドラッグでロープを調節します。同じキーを押したまま F で Free、L で照明、B で通常アリーナの客席を暗くします。

**うまくいかないとき**

Live Studio の ZIP に入っている Arena を選びます。ポーズ用の背景17種ではロープは動きません。**Home** を押し、**Add-ons** に `SkylineContact` がなければ、検索先を `ObsDX9.exe` と `SkylineContact.addon32` があるフォルダーに変更し、XP5 を再起動します。

**Print Screen** でゲームフォルダーにも画像が保存される場合は、ReShade の設定でスクリーンショットのキー欄をクリックし、**Backspace** を押します。ゲーム側の保存機能はそのまま使えます。

**更新と削除**

終了後、以下の Skyline 項目だけをゲーム外に移します。他の MOD やローダーは残します。更新時は続けて新版の ZIP 全体を導入します。

- `arcs/SkylineBoxing_*.tah`
- `SkylineContact.addon32` (Live Studio)

### 操作と設定

| Live Studio 1.2.2 | 使い方 |
|---|---|
| 客席の暗転 | Arena · **Ctrl + Shift + B** · 0% → 50% → 70% → 90% → 0% |
| ロープのポーズ17種 | 色の付いた辺が外側（LEAN）または下（DOWN）に曲がります。MAIN はアリーナ、WEST と EAST は練習場の西と東のリング、BOTH は両方です。 |
| Live | アリーナと練習場で接触に反応します。17種の固定ポーズでは人物の位置を手動で合わせます。 |

XP5を終了し、旧版の Skyline Boxing の TAH だけを `arcs/` の外に移します。Standard（130cm）か Tall（160cm）の ZIP を一つ選び、TAH を `base.tah` の隣に置きます。Pose は必要なものだけで構いません。

Live は ReShade の full add-on support 版を導入し、`SkylineContact.addon32` を `d3d9.dll` の隣に置きます。リング内からロープに近づけます。**Ctrl + F10** で切り替えます（初期設定はオン）。画面内の形状を使う実験機能のため、衣装に反応したり、画面外で接触が切れたりします。

## 简体中文

### 首次安装

1. **Live Studio** · Standard (130 cm) / Tall (160 cm) · 只选一个压缩包。
2. 关闭 XP5，将存档、设置和旧版 Skyline 文件备份到安装目录外。 将旧版 `SkylineBoxing_ArenaNight.tah` 移到 `arcs/` 外。
3. 运行 [ReShade · Full Add-On Support](https://reshade.me/#download)，选择 ObsDX9.exe 而非启动器，然后选 DirectX 9。在 **Select effects to install** 点击 **Skip**。无需效果包或预设。请勿覆盖已有的 d3d9.dll。
4. 将 SkylineContact.addon32 放在 32 位 d3d9.dll 旁边，放在 arcs/ 外。
5. 将解压出的 Skyline TAH 放在 arcs/base.tah 旁，选择 Arena。Live 中 Ctrl + F11 切换大屏，Ctrl + F10 切换自动接触。 仅 Live Studio 支持按住 Ctrl + Shift 左键拖动围绳。保持按键，F 切换 Free，L 切换灯光，B 调暗普通主赛场的观众席。

**常见问题**

请选择 Live Studio 压缩包中的 Arena。17 种姿势背景的围绳是固定的。按 **Home** 打开 **Add-ons**。如果找不到 `SkylineContact`，请将插件搜索路径设为存放 `ObsDX9.exe` 和 `SkylineContact.addon32` 的文件夹，然后重启 XP5。

如果按 **Print Screen** 后游戏文件夹里也会多出一张截图，请在 ReShade 设置中点击截图快捷键栏，按 **Backspace** 清除绑定。游戏本身仍会保存截图。

**更新与卸载**

退出游戏后，只移出以下 Skyline 项目，保留其他模组和加载器。更新时再安装新版完整 ZIP。

- `arcs/SkylineBoxing_*.tah`
- `SkylineContact.addon32` (Live Studio)

### 操作和设置

| Live Studio 1.2.2 | 使用方法 |
|---|---|
| 观众席暗场 | Arena · **Ctrl + Shift + B** · 0% → 50% → 70% → 90% → 0% |
| 17 种围绳造型 | 图标中高亮的一侧向外推（LEAN）或向下压（DOWN）。MAIN 为主场馆，WEST 和 EAST 为训练室西侧和东侧拳台，BOTH 同时作用于两座拳台。 |
| Live | 主场馆和训练室均支持接触变形。17 种固定造型需要手动对齐角色。 |

退出 XP5，将旧版 Skyline Boxing 的 TAH 文件移到 `arcs/` 外。选择一个 Standard（130 厘米）或 Tall（160 厘米）压缩包，把 TAH 放到 `base.tah` 旁边。Pose 文件按需安装。

Live 需要 ReShade 的 full add-on support 版。将 `SkylineContact.addon32` 放在 `d3d9.dll` 旁。从拳台内靠近围绳，按 **Ctrl + F10** 切换接触功能，默认开启。这项实验功能根据画面中的物体判断接触，衣物也可能触发，移出画面后可能失效。

## 繁體中文

### 首次安裝

1. **Live Studio** · Standard (130 cm) / Tall (160 cm) · 只選一個壓縮檔。
2. 關閉 XP5，將存檔、設定和舊版 Skyline 檔案備份到安裝目錄外。 將舊版 `SkylineBoxing_ArenaNight.tah` 移到 `arcs/` 外。
3. 執行 [ReShade · Full Add-On Support](https://reshade.me/#download)，選擇 ObsDX9.exe 而非啟動器，再選 DirectX 9。在 **Select effects to install** 點選 **Skip**。無須效果包或預設。請勿覆寫已有的 d3d9.dll。
4. 將 SkylineContact.addon32 放在 32 位元 d3d9.dll 旁邊，放在 arcs/ 外。
5. 將解壓縮的 Skyline TAH 放在 arcs/base.tah 旁，選取 Arena。Live 中 Ctrl + F11 切換大螢幕，Ctrl + F10 切換自動接觸。 僅 Live Studio 支援按住 Ctrl + Shift 以左鍵拖曳圍繩。保持按鍵，F 切換 Free，L 切換燈光，B 調暗一般主場館的觀眾席。

**常見問題**

請選擇 Live Studio 壓縮檔中的 Arena。17 種姿勢背景的圍繩固定不動。按 **Home** 開啟 **Add-ons**。若找不到 `SkylineContact`，請將外掛搜尋路徑設為存放 `ObsDX9.exe` 和 `SkylineContact.addon32` 的資料夾，再重新啟動 XP5。

若按 **Print Screen** 後遊戲資料夾也多了一張截圖，請在 ReShade 設定中點選截圖快捷鍵欄位，按 **Backspace** 清除綁定。遊戲本身仍會儲存截圖。

**更新與移除**

結束遊戲後，僅移出以下 Skyline 項目，保留其他模組和載入器。更新時再安裝新版完整 ZIP。

- `arcs/SkylineBoxing_*.tah`
- `SkylineContact.addon32` (Live Studio)

### 操作與設定

| Live Studio 1.2.2 | 使用方式 |
|---|---|
| 觀眾席暗場 | Arena · **Ctrl + Shift + B** · 0% → 50% → 70% → 90% → 0% |
| 17 種圍繩造型 | 圖示中亮起的那一側會向外推（LEAN）或向下壓（DOWN）。MAIN 為主場館，WEST 和 EAST 為訓練室西側與東側拳台，BOTH 同時套用到兩座拳台。 |
| Live | 主場館與訓練室均支援接觸變形。17 種固定造型需要手動對齊角色。 |

關閉 XP5，將舊版 Skyline Boxing 的 TAH 檔案移到 `arcs/` 外。選一個 Standard（130 公分）或 Tall（160 公分）壓縮檔，把 TAH 放在 `base.tah` 旁。Pose 檔案可按需安裝。

Live 需要 ReShade 的 full add-on support 版。將 `SkylineContact.addon32` 放在 `d3d9.dll` 旁。從拳台內靠近圍繩，按 **Ctrl + F10** 切換接觸功能，預設開啟。這項實驗功能依畫面內的物件判斷接觸，衣物也可能觸發，移出畫面後可能失效。

## Deutsch

### Erste Installation

1. **Live Studio** · Standard (130 cm) / Tall (160 cm) · Wähle eine ZIP.
2. Schließe XP5. Sichere Spielstände, Einstellungen und vorhandene Skyline-Dateien außerhalb des Installationsordners. Verschiebe die alte Datei `SkylineBoxing_ArenaNight.tah` aus `arcs/`.
3. Wähle in [ReShade · Full Add-On Support](https://reshade.me/#download) die ObsDX9.exe statt des Launchers und dann DirectX 9. Klicke bei **Select effects to install** auf **Skip**. Du brauchst keine Effekte oder Presets. Überschreibe keine vorhandene d3d9.dll.
4. Lege SkylineContact.addon32 neben die 32-Bit-Datei d3d9.dll, außerhalb von arcs/.
5. Kopiere die entpackten Skyline-TAHs neben arcs/base.tah. Wähle Arena. In Live schaltet Strg + F11 die Bildschirme um, Strg + F10 den Kontakt. Nur Live Studio — Halte Strg + Umschalt und ziehe ein Seil mit der linken Maustaste. Mit denselben Zusatztasten schaltet F den Free-Modus um, L wechselt das Licht und B dimmt die Tribüne in der normalen Arena.

**Fehlersuche**

Öffne Arena aus dem Live-Studio-Paket. Bei den 17 Posen sind die Seile fest. Drücke **Home** und suche unter **Add-ons** nach `SkylineContact`. Fehlt der Eintrag, wähle als Suchpfad den Ordner mit `ObsDX9.exe` und `SkylineContact.addon32` und starte XP5 neu.

Speichert **Druck** (Print Screen) eine zweite Aufnahme im Spielordner, klicke in den ReShade-Einstellungen auf das Feld für die Screenshot-Taste und drücke **Backspace**. XP5 speichert weiterhin eigene Aufnahmen.

**Update und Deinstallation**

Beende das Spiel und verschiebe nur die folgenden Skyline-Dateien und Ordner aus dem Spielordner. Behalte andere Mods und Loader. Für ein Update installiere anschließend die neue vollständige ZIP.

- `arcs/SkylineBoxing_*.tah`
- `SkylineContact.addon32` (Live Studio)

### Bedienung und Einstellungen

| Live Studio 1.2.2 | Bedienung |
|---|---|
| Abgedunkelte Tribünen | Arena · **Ctrl + Shift + B** · 0% → 50% → 70% → 90% → 0% |
| 17 Seilposen | Die markierte Seite weicht nach außen (LEAN) oder unten (DOWN) aus. MAIN steht für die Arena, WEST und EAST für die Trainingsringe, BOTH für beide. |
| Live | Arena und der Trainingsraum reagieren auf Berührung. Bei den 17 festen Posen die Figur von Hand ausrichten. |

XP5 schließen und nur die bisherigen TAH-Dateien von Skyline Boxing außerhalb von `arcs/` sichern. Ein ZIP wählen, Standard (130 cm) oder Tall (160 cm). Die TAH-Dateien neben `base.tah` kopieren. Die Pose-Dateien sind optional.

Für Live zuerst ReShade mit full add-on support installieren und `SkylineContact.addon32` neben `d3d9.dll` legen. Die Figur im Ring auf die Seile zubewegen. **Strg + F10** schaltet die Erkennung ein und aus (anfangs aktiv). Die experimentelle Erkennung nutzt sichtbare Flächen. Kleidung kann sie auslösen und außerhalb des Bildes kann der Kontakt abreißen.
