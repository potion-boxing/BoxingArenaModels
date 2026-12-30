# Skyline Live · FFXIV GPose 0.5.0

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

| Ring | Live/PMP/ | Brio prop | ① Probe | ② Start |
|---|---|---|---|---|
| Arena | `SkylineLive-Main.pmp` | Gigantic Meol (9001, 269, 1) | `/skyrope probe main` | `/skyrope main` |
| Training West | `SkylineLive-West.pmp` | Il Mheg Looking Grass (9001, 268, 1) | `/skyrope probe west` | `/skyrope west` |
| Training East | `SkylineLive-East.pmp` | Il Mheg Looking Grass (9001, 268, 1) | `/skyrope probe east` | `/skyrope east` |

**Dalamud API 15** · **Brio** (`Brio.GetAllActors.V3`) · **Penumbra** · [Dalamud setup](https://dalamud.dev/faq/getting-started/)

```text
SkylineBoxing-FFXIV-GPose-0.5.0.zip
├── README.md, Studio.md, LICENSE.txt
├── SkylineBoxing-FFXIV-{Arena,Training,WeighIn}.pmp
├── studio.py, monitor.py, native.py, show.py, screen.py, preview.py, check_feed.py
└── Live/
    ├── README.md
    ├── Plugin/
    │   ├── SkylineLive.dll
    │   └── SkylineLive.json
    └── PMP/
        ├── SkylineLive-Main.pmp
        ├── SkylineLive-West.pmp
        └── SkylineLive-East.pmp
```

## English

**Experimental.** The plugin has passed simulated contact tests but has not been run in FF14. Save your scene first. An incompatible client can crash. For fixed poses or Weigh-In, skip the plugin and follow the [standard guide](../README.md#english).

1. Extract the entire ZIP to a permanent folder. In Dalamud Settings → Experimental → Dev Plugin Locations, add `Live/Plugin/SkylineLive.dll`. Keep the JSON beside it. Enable Skyline Live in the plugin installer.
2. Use a separate Penumbra collection for Brio props. Disable the standard Arena and Training PMPs and import **one** PMP from the table. Never enable West and East together. Live also replaces Royal Bracelet, Green Gem and Large Ronkan Disc (9001, 263–265, 1) with rope pieces. Keep these replacements out of your global collection.
3. Enter GPose and spawn the matching Brio prop once at uniform scale 1. The selected ring starts without ropes. Place a visible human figure inside it. Run ①. If `human rigs` is zero, check visibility and the skeleton. If the stage is missing, check the collection, PMP and prop, then respawn it.
4. When the probe detects a rig, run ②. Check `/skyrope status` for `pieces 72/72`. Lean into a rope from inside the ring and move away. The ropes return as contact ends. Joint positions approximate the body, so thick clothing can clip. The other training ring stays fixed. Manual presets are available in standard mode.
5. Run `/skyrope off` before changing collections, removing the prop, reloading Brio or leaving GPose. To switch back, disable the Live PMP, enable the standard PMP and respawn the prop.

## 한국어

**실험 기능입니다.** 모의 접촉 검사를 통과했으며 실제 FF14에서는 아직 확인하지 못했습니다. 클라이언트 버전이 맞지 않으면 게임이 종료될 수 있으므로 장면을 먼저 저장합니다. 고정 포즈나 계체장은 플러그인 없이 [기본 설치법](../README.md#한국어)을 따릅니다.

1. ZIP 전체를 계속 사용할 폴더에 풉니다. Dalamud 설정 → Experimental → Dev Plugin Locations에서 `Live/Plugin/SkylineLive.dll`을 추가합니다. JSON은 DLL 옆에 두고 플러그인 설치 창에서 Skyline Live를 켭니다.
2. Brio 소품용 Penumbra 컬렉션을 따로 만듭니다. 기본 아레나와 훈련실 PMP를 끄고 위 표에서 **한 개만** 가져와 켭니다. West와 East는 동시에 켤 수 없습니다. 소품 263~265도 로프 조각으로 바뀌므로 전체 컬렉션에는 적용하지 않습니다.
3. GPose에서 표에 있는 Brio 소품을 균일 배율 1로 한 번만 생성합니다. 선택한 링에는 처음에 로프가 없습니다. 링 안에 사람형 캐릭터를 배치하고 ①을 입력합니다. `human rigs`가 0이면 캐릭터 표시 상태와 본을 확인합니다. 맵을 찾지 못하면 컬렉션과 PMP를 확인한 후 소품을 다시 생성합니다.
4. 캐릭터가 감지되면 ②를 입력합니다. `/skyrope status`에 `pieces 72/72`가 표시되면 링 안쪽에서 로프에 기댔다가 떨어져 봅니다. 본 위치로 접촉을 계산하므로 두꺼운 옷은 로프를 통과할 수 있습니다. 훈련실 반대편 링은 고정됩니다. 수동 포즈는 기본판에서 사용합니다.
5. 컬렉션 변경, 소품 삭제, Brio 재시작, GPose 종료 전에 `/skyrope off`를 입력합니다. 기본판으로 돌아가려면 Live PMP를 끄고 기본 PMP를 켠 뒤 소품을 다시 생성합니다.

## 日本語

**実験機能です。** 実機での動作は未確認です。互換性のない環境ではゲームが終了することがあるため、先にシーンを保存してください。固定ポーズと計量会場は[通常版](../README.md#日本語)を使います。

1. ZIP をすべて展開し、Dalamud 設定 → Experimental → Dev Plugin Locations に `Live/Plugin/SkylineLive.dll` を追加します。JSON は DLL の隣に置き、Skyline Live を有効にします。
2. Brio 用の Penumbra コレクションで通常版のアリーナと練習場を無効にし、表の PMP を一つだけ有効にします。小物 263～265 も置き換わるため、全体には適用しないでください。
3. GPose で表の小物を均等倍率 1 で一つ配置します。最初はロープがありません。人型キャラクターをリングに入れ、①で `human rigs` が 1 以上なら②を実行します。
4. `/skyrope status` で `pieces 72/72` を確認し、内側からロープにもたれて離れます。反対側の練習リングは固定です。
5. 小物の削除、コレクション変更、Brio の再起動、GPose 終了前に `/skyrope off` を実行します。通常版に戻すには PMP を切り替えて小物を再配置します。

## 简体中文

**实验功能，尚未在游戏内验证。** 版本不兼容可能导致游戏崩溃，请先保存场景。固定姿势和称重台请使用[普通版](../README.md#简体中文)。

1. 完整解压 ZIP，在 Dalamud 设置 → Experimental → Dev Plugin Locations 添加 `Live/Plugin/SkylineLive.dll`。JSON 和 DLL 放在一起，启用 Skyline Live。
2. 在 Brio 专用的 Penumbra 收藏集中停用普通版场馆和训练室，只启用上表中的一个 PMP。道具 263–265 也会被替换，请勿全局启用。
3. 进入 GPose，用 Brio 以统一缩放 1 生成一个对应道具。拳台起初没有围绳。将人形角色放到台上，运行①，确认 `human rigs` 大于 0 后运行②。
4. 输入 `/skyrope status`，看到 `pieces 72/72` 后从拳台内侧靠上围绳再离开。训练室的另一座拳台保持固定。
5. 删除道具、切换收藏集、重启 Brio 或退出 GPose 前输入 `/skyrope off`。切回普通版 PMP 后重新生成道具即可恢复。

## 繁體中文

**實驗功能，尚未在遊戲內驗證。** 版本不相容可能導致遊戲當機，請先儲存場景。固定姿勢及過磅區請使用[一般版](../README.md#繁體中文)。

1. 完整解壓縮 ZIP，在 Dalamud 設定 → Experimental → Dev Plugin Locations 加入 `Live/Plugin/SkylineLive.dll`。JSON 和 DLL 放在同一資料夾，啟用 Skyline Live。
2. 在 Brio 專用的 Penumbra 收藏集中停用一般版場館和訓練室，只啟用上表的一個 PMP。道具 263–265 也會被替換，請勿全域啟用。
3. 進入 GPose，用 Brio 以等比縮放 1 建立一個對應道具。擂台起初沒有圍繩。將人形角色放上擂台，執行①，確認 `human rigs` 大於 0 後執行②。
4. 輸入 `/skyrope status`，看到 `pieces 72/72` 後從擂台內側靠上圍繩再離開。訓練室的另一座擂台保持固定。
5. 刪除道具、切換收藏集、重新啟動 Brio 或離開 GPose 前輸入 `/skyrope off`。切回一般版 PMP 後重新建立道具即可還原。

## Deutsch

**Experimentell und noch nicht im Spiel geprüft.** Speichere zuerst die Szene. Eine inkompatible Spielversion kann abstürzen. Für feste Posen und die Wiegebühne reicht die [Standardversion](../README.md#deutsch).

1. Entpacke das gesamte ZIP. Füge in den Dalamud-Einstellungen unter Experimental → Dev Plugin Locations die Datei `Live/Plugin/SkylineLive.dll` hinzu. Lass die JSON-Datei neben der DLL liegen und aktiviere Skyline Live.
2. Deaktiviere die normale Arena und den Trainingsraum in einer eigenen Penumbra-Sammlung für Brio. Aktiviere genau eine PMP aus der Tabelle. Sie ersetzt auch die Objekte 263–265. Aktiviere sie daher nicht global.
3. Platziere in GPose das passende Brio-Objekt einmal mit einheitlicher Skalierung 1. Die Seile fehlen zunächst. Stelle eine sichtbare menschliche Figur in den Ring. Führe ① aus und starte ② erst, wenn `human rigs` mindestens 1 anzeigt.
4. Prüfe mit `/skyrope status`, ob `pieces 72/72` erscheint. Lehne die Figur von innen gegen die Seile und bewege sie wieder weg. Der andere Trainingsring bleibt unverändert.
5. Führe `/skyrope off` aus, bevor du das Objekt entfernst, die Sammlung wechselst, Brio neu lädst oder GPose verlässt. Für die Standardversion wechsle die PMP und platziere das Objekt erneut.
