# Skyline Boxing · 3D Custom Girl XP5 1.1.0

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

[Download one ZIP](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/xp5-v1.1.0)

| Top rope | Standard installation | With automatic rope contact |
|---|---|---|
| 130 cm | `SkylineBoxing-XP5-Standard-1.1.0.zip` | `SkylineBoxing-XP5-Standard-Live-Studio-1.1.0.zip` |
| 160 cm | `SkylineBoxing-XP5-Tall-1.1.0.zip` | `SkylineBoxing-XP5-Tall-Live-Studio-1.1.0.zip` |

## ZIP contents

```text
SkylineBoxing-XP5-*.zip
├── arcs/
│   ├── SkylineBoxing_Arena.tah
│   ├── SkylineBoxing_ArenaNight.tah
│   ├── SkylineBoxing_Training.tah
│   ├── SkylineBoxing_WeighIn.tah
│   └── SkylineBoxing_Pose*.tah  (01–17)
├── SkylineBoxing-XP5-Sources/  (21 JSON files)
├── SkylineBoxing-XP5-README.md
├── SkylineBoxing-XP5-LICENSE.txt
└── SkylineContact.addon32      (Live only)
```

## Installed files

```text
XP5/
├── ObsDX9.exe
├── arcs/
│   ├── base.tah                (game)
│   └── SkylineBoxing_*.tah     (4 backgrounds + 17 optional poses)
├── d3d9.dll                    (ReShade, Live only, installed separately)
└── SkylineContact.addon32      (Live only)
```

[ReShade with full add-on support](https://reshade.me/) · Direct3D 9 · 32-bit

## English

Only Live Studio needs [ReShade](https://reshade.me/#download). Back up your game and saves first. In the **Full Add-On Support** installer, select `ObsDX9.exe` instead of the launcher and choose **DirectX 9**. If `d3d9.dll` already exists, check which mod uses it before continuing. Do not overwrite it.

| New in 1.1.0 | How to use it |
|---|---|
| Ring only | Pick the dark arena thumbnail to dim the stands. Select the regular arena to bring them back. |
| 17 rope poses | Choose a highlighted edge in Backgrounds. LEAN pushes the ropes out and DOWN lowers them. MAIN is the arena, WEST and EAST are the training rings, BOTH moves both. |
| Live | Contact works in either arena and in Training. The 17 poses stay fixed, so position your character by hand. |

Close XP5. Back up the old Skyline Boxing TAH files outside `arcs/`. Pick one ZIP and put its TAH files beside `base.tah`. You can omit any Pose files. Leave other mods in place. The regular ZIPs need no plug-in.

For Live, install ReShade with full add-on support first. Keep any existing D3D9 wrapper safe. Place `SkylineContact.addon32` beside `d3d9.dll`. Move towards the ropes from inside the ring. **Ctrl + F10** toggles contact, initially on. This experimental feature uses visible surfaces. Clothing can trigger it and contact can drop out of frame. Remove the add-on when returning to a regular ZIP.

## 한국어

Live Studio에만 [ReShade](https://reshade.me/#download)가 필요합니다. 게임 폴더와 별도 저장 데이터부터 백업합니다. **Full Add-On Support** 설치 프로그램에서 런처 대신 `ObsDX9.exe`를 선택한 뒤 **DirectX 9**를 고릅니다. 기존 `d3d9.dll`이 있으면 덮어쓰지 말고 어떤 모드가 사용하는지 확인합니다.

| 1.1.0 변경 사항 | 사용법 |
|---|---|
| 관중석 암전 | 배경에서 어두운 아레나를 선택합니다. 일반 아레나를 선택하면 관중석이 다시 밝아집니다. |
| 로프 포즈 17종 | 아이콘에서 색으로 표시된 쪽이 바깥으로 밀리거나(LEAN) 아래로 내려갑니다(DOWN). MAIN은 아레나, WEST와 EAST는 훈련실의 서쪽과 동쪽 링, BOTH는 양쪽 링입니다. |
| Live | 일반·암전 아레나와 훈련실에서 접촉에 따라 로프가 휩니다. 포즈 17종은 고정 배경이므로 캐릭터 위치를 직접 맞춥니다. |

XP5를 종료하고 기존 Skyline Boxing TAH 파일만 `arcs/` 밖으로 옮깁니다. 단신용(Standard 130cm) 또는 장신용(Tall 160cm) ZIP 하나를 골라 `base.tah` 옆에 TAH 파일을 넣습니다. Pose 파일은 원하는 것만 설치할 수 있습니다. 일반판은 플러그인이 필요 없습니다.

Live는 ReShade의 full add-on support 버전을 설치한 뒤 `d3d9.dll` 옆에 `SkylineContact.addon32`를 넣습니다. 링 안에서 로프 쪽으로 이동합니다. **Ctrl + F10**으로 자동 접촉을 켜고 끕니다. 기본값은 켜짐입니다. 화면에 보이는 부분으로 접촉을 추정하는 실험 기능이라 옷에 반응하거나 화면 밖에서 풀릴 수 있습니다. 일반판으로 돌아갈 때는 애드온도 제거합니다.

## 日本語

[ReShade](https://reshade.me/#download) が必要なのは Live Studio のみです。ゲームとセーブデータをバックアップし、**Full Add-On Support** 版のインストーラーでランチャーではなく `ObsDX9.exe` と **DirectX 9** を選びます。既存の `d3d9.dll` は上書きせず、使用中の MOD を確認してください。

| 1.1.0 の変更点 | 使い方 |
|---|---|
| 客席の暗転 | 暗いアリーナのサムネイルを選びます。通常のアリーナに戻すと客席が明るくなります。 |
| ロープのポーズ17種 | 色の付いた辺が外側（LEAN）または下（DOWN）に曲がります。MAIN はアリーナ、WEST と EAST は練習場の西と東のリング、BOTH は両方です。 |
| Live | 通常・暗転の両アリーナと練習場で接触に反応します。17種の固定ポーズでは人物の位置を手動で合わせます。 |

XP5を終了し、旧版の Skyline Boxing の TAH だけを `arcs/` の外に移します。Standard（130cm）か Tall（160cm）の ZIP を一つ選び、TAH を `base.tah` の隣に置きます。Pose は必要なものだけで構いません。通常版にプラグインは不要です。

Live は ReShade の full add-on support 版を導入し、`SkylineContact.addon32` を `d3d9.dll` の隣に置きます。リング内からロープに近づけます。**Ctrl + F10** で切り替えます（初期設定はオン）。画面内の形状を使う実験機能のため、衣装に反応したり、画面外で接触が切れたりします。通常版に戻す際はアドオンを外します。

## 简体中文

仅 Live Studio 需要 [ReShade](https://reshade.me/#download)。请先备份游戏和存档。在 **Full Add-On Support** 安装程序中选择 `ObsDX9.exe` 和 **DirectX 9**，不要选择启动器。若已有 `d3d9.dll`，请先确认哪个模组在使用它，切勿覆盖。

| 1.1.0 更新 | 使用方法 |
|---|---|
| 观众席暗场 | 选择较暗的主场馆缩略图。选回普通主场馆即可恢复亮度。 |
| 17 种围绳造型 | 图标中高亮的一侧向外推（LEAN）或向下压（DOWN）。MAIN 为主场馆，WEST 和 EAST 为训练室西侧和东侧拳台，BOTH 同时作用于两座拳台。 |
| Live | 普通主场馆、暗场主场馆和训练室均支持接触变形。17 种固定造型需要手动对齐角色。 |

退出 XP5，将旧版 Skyline Boxing 的 TAH 文件移到 `arcs/` 外。选择一个 Standard（130 厘米）或 Tall（160 厘米）压缩包，把 TAH 放到 `base.tah` 旁边。Pose 文件按需安装。普通版无需插件。

Live 需要 ReShade 的 full add-on support 版。将 `SkylineContact.addon32` 放在 `d3d9.dll` 旁。从拳台内靠近围绳，按 **Ctrl + F10** 切换接触功能，默认开启。这项实验功能根据画面中的物体判断接触，衣物也可能触发，移出画面后可能失效。换回普通版时请移除附加组件。

## 繁體中文

只有 Live Studio 需要 [ReShade](https://reshade.me/#download)。請先備份遊戲和存檔。在 **Full Add-On Support** 安裝程式中選擇 `ObsDX9.exe` 和 **DirectX 9**，不要選啟動器。若已有 `d3d9.dll`，請先確認哪個模組正在使用，切勿覆寫。

| 1.1.0 更新 | 使用方式 |
|---|---|
| 觀眾席暗場 | 選擇較暗的主場館縮圖。選回一般主場館即可恢復亮度。 |
| 17 種圍繩造型 | 圖示中亮起的那一側會向外推（LEAN）或向下壓（DOWN）。MAIN 為主場館，WEST 和 EAST 為訓練室西側與東側拳台，BOTH 同時套用到兩座拳台。 |
| Live | 一般主場館、暗場主場館與訓練室均支援接觸變形。17 種固定造型需要手動對齊角色。 |

關閉 XP5，將舊版 Skyline Boxing 的 TAH 檔案移到 `arcs/` 外。選一個 Standard（130 公分）或 Tall（160 公分）壓縮檔，把 TAH 放在 `base.tah` 旁。Pose 檔案可按需安裝。一般版不需要外掛。

Live 需要 ReShade 的 full add-on support 版。將 `SkylineContact.addon32` 放在 `d3d9.dll` 旁。從拳台內靠近圍繩，按 **Ctrl + F10** 切換接觸功能，預設開啟。這項實驗功能依畫面內的物件判斷接觸，衣物也可能觸發，移出畫面後可能失效。換回一般版時請移除附加元件。

## Deutsch

Nur Live Studio braucht [ReShade](https://reshade.me/#download). Sichere vorher Spiel und Spielstände. Wähle im Installer mit **Full Add-On Support** die Datei `ObsDX9.exe` anstelle des Launchers und dann **DirectX 9**. Falls `d3d9.dll` schon vorhanden ist, prüfe zuerst, welche Mod sie verwendet. Überschreibe sie nicht.

| Neu in 1.1.0 | Bedienung |
|---|---|
| Abgedunkelte Tribünen | In der Hintergrundauswahl das dunkle Arenabild wählen. Die normale Arena stellt die Helligkeit wieder her. |
| 17 Seilposen | Die markierte Seite weicht nach außen (LEAN) oder unten (DOWN) aus. MAIN steht für die Arena, WEST und EAST für die Trainingsringe, BOTH für beide. |
| Live | Beide Arenavarianten und der Trainingsraum reagieren auf Berührung. Bei den 17 festen Posen die Figur von Hand ausrichten. |

XP5 schließen und nur die bisherigen TAH-Dateien von Skyline Boxing außerhalb von `arcs/` sichern. Ein ZIP wählen, Standard (130 cm) oder Tall (160 cm). Die TAH-Dateien neben `base.tah` kopieren. Die Pose-Dateien sind optional. Die normale Ausgabe braucht kein Plug-in.

Für Live zuerst ReShade mit full add-on support installieren und `SkylineContact.addon32` neben `d3d9.dll` legen. Die Figur im Ring auf die Seile zubewegen. **Strg + F10** schaltet die Erkennung ein und aus (anfangs aktiv). Die experimentelle Erkennung nutzt sichtbare Flächen. Kleidung kann sie auslösen und außerhalb des Bildes kann der Kontakt abreißen. Beim Wechsel zur normalen Ausgabe das Add-on entfernen.
