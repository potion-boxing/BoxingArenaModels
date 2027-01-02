# Skyline Boxing for Koikatsu Studio

**Live feed · Ctrl + Shift** — Enable Live feed in Arena with the B panel. Hold W/A/S/D to pan, arrows to orbit and tilt, Page Up/Down to zoom in/out. Home restores the Side shot. Manual movement switches Auto to Custom. Choose Auto to resume automatic cuts. The panel can be hidden.

**중계 카메라 · Ctrl + Shift** — 아레나에서 B로 패널을 열고 Live feed를 켜세요. WASD로 상하좌우 이동, 방향키로 회전과 기울기, Page Up/Down으로 확대·축소, Home으로 Side 구도를 복원합니다. 조작하면 Custom으로 전환됩니다. 자동 전환을 재개하려면 Auto를 선택하세요. 패널을 숨겨도 조작할 수 있습니다.

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

**Ctrl + Shift** · **R** Ropes · **L** Lighting · **B** Broadcast · v1.6.2

### ZIP contents

```text
SkylineBoxing-KK-Studio-1.6.2.zip
├── mods/
│   └── SkylineBoxing-KK-Studio-1.6.2.zipmod
├── BepInEx/
│   └── plugins/
│       └── SkylineBoxing/
│           ├── SkylineCore.dll
│           ├── SkylineRopes.dll
│           ├── SkylineLighting.dll
│           └── SkylineBroadcast.dll
├── SkylineRopes-README.md
└── SkylineRopes-LICENSE.txt
```

### Installed files

```text
Koikatsu/
├── CharaStudio.exe
├── mods/
│   └── SkylineBoxing-KK-Studio-1.6.2.zipmod
├── BepInEx/
│   └── plugins/
│       └── SkylineBoxing/
│           ├── SkylineCore.dll
│           ├── SkylineRopes.dll
│           ├── SkylineLighting.dll
│           └── SkylineBroadcast.dll
├── SkylineRopes-README.md
└── SkylineRopes-LICENSE.txt
```

## English

### First installation

1. `SkylineBoxing-KK-Studio-1.6.2.zip`
2. Close CharaStudio. Back up saves, settings and any older Skyline files outside the installation folder.
3. Use the folder containing `CharaStudio.exe`. If BepInEx 5 works, keep it. Otherwise extract the matching Windows x64 ZIP from [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) here. Launch once and exit. Check for `BepInEx/config/BepInEx.cfg` before continuing. If another loader owns winhttp.dll, check compatibility first.
4. If Sideloader is missing, install [ConfigurationManager](https://github.com/BepInEx/BepInEx.ConfigurationManager/releases) for BepInEx 5, then extract the KK package from [BepisPlugins](https://github.com/IllusionMods/BepisPlugins/releases) beside `CharaStudio.exe`. Keep the Skyline .zipmod intact in mods/.
5. Extract the Skyline ZIP beside `CharaStudio.exe`. Merge matching folders. Check this path relative to the executable
   - `BepInEx/plugins/SkylineBoxing/SkylineCore.dll`
   - `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
6. In CharaStudio, open Arena with **Map list → Skyline Boxing**. Press Ctrl + Shift + R. The rope panel should open.

**If something is missing**

If the panel is missing, look for a nested BepInEx/BepInEx folder and check BepInEx/LogOutput.log for Skyline errors. If the map is missing, check Sideloader, the game prefix and duplicate ZIPMODs.

**Update or uninstall**

Close the game and move only these Skyline files or folders out of the game directory. Keep other mods and loaders. For updates, install the new complete ZIP after this step.

- `BepInEx/plugins/SkylineBoxing/`
- `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
- `BepInEx/plugins/SkylineRopes/ (legacy)`

### Controls and details

In the rope panel, turn on **Free mode** to drag farther up, down or sideways and extend the FK and offset ranges. The posts stay fixed. Each ring has separate normal and free pose slots. Turn it off to return to your normal pose.

Hold **Ctrl + Shift** and press **− / =** on the number row to shrink or enlarge the map (0.1× to 20×). **8** switches between 1× and 10×. **9** resets the map to 1×. Characters stay in place. Reloading the map resets the scale.

Keep **SkylineCore.dll**. The other three DLLs are optional. Remove the old SkylineRopes folder before installing.

Open **Ctrl + Shift + L → Photo** on any map. Choose Default, Match, Entrance, Training or Cinematic. Moving a slider switches to Custom. In Arena, turn **Ring only** on to dim the stands and off to restore them. **Photo lights** switches the whole setup off. Actor target adds light only when the existing directional light falls short. Use **Entrances** for the walkway lights.

In Arena, **Ctrl + Shift + L** controls the blue and red entrance lights. Choose an entrance, then cycle through characters with **Next target**. Auto follows the first character detected on that walkway. RGB is per entrance. Intensity, radius and range affect both.

**Ctrl + Shift + B** opens Broadcast. Turn on **Live feed** to show the same picture on eight screens. Auto follows an entrance, then cycles through three ring views. **Use current Studio view** saves the current perspective as Custom for this session. Hide closes the panel. Turn off Live feed to stop rendering.

| Control | Action |
|---|---|
| `Ctrl + Shift + R` | Show or hide the panel. Hiding it keeps the pose. |
| Left drag · **Drag rope** | Grab a rope at the turquoise marker and release to keep the shape. |
| `Shift` + Left drag | You can press or release Shift mid-drag. Drag up to pull outward or down to pull inward. |
| `Esc` | Cancel the current drag. |

`Koikatsu/` stands for the folder that already contains `CharaStudio.exe`. Merge `mods` and `BepInEx` into the existing folders of the same names. Skip any extra wrapper folder.

Close CharaStudio. If Skyline Boxing is already installed, remove its old `.zipmod` files from `mods/` and delete only `BepInEx/plugins/SkylineBoxing/` and `BepInEx/plugins/SkylineRopes/`. Keep your other mods. Make sure BepInEx 5 and KK Sideloader are installed. Extract the full ZIP beside `CharaStudio.exe`. Leave the `.zipmod` packed. Pick **Skyline Boxing** in the Studio map list.

| Map | Character at the origin | Adjustable rings |
|---|---|---|
| Arena | Main ring | Main |
| Training Room | Western practice ring | West and East |
| Weigh-In | Podium | None |

### Lean against a rope

**Auto contact** starts on. Move a character from inside the ring until the back or waist touches the ropes. A forearm or hand placed on top of a rope pushes it down. Move the character away and the ropes settle back to your hand-posed shape. This also works with the panel hidden.

Press **Ctrl + Shift + R** to see the number of detected rigs and the number of loaded ropes on the selected ring. **Auto contact** switches the response on or off for all rings. If the panel shows **No rig detected**, wait a second for the character to load and check that the body is visible. The plug-in estimates contact from bone positions. Loose clothing, unusual proportions and custom skeletons may need a manual adjustment.

The contact tests used a stand-in skeleton in a Unity 5.6.2 player.

### Pose a rope

Press **Ctrl + Shift + R** to show the panel. Drag a rope in either practice ring. Use **West / East** to select a ring for FK edits.

1. In **Drag rope**, hover over any straight span of the chosen ring. A turquoise marker shows the grip, side and height. If ropes overlap on screen, change the camera angle.
2. Hold the left mouse button and drag. Release to keep the pose. Hold **Shift** at any point during the drag to pull outward by dragging up or inward by dragging down. When you face the rope straight on, drag right to push it out or left to bring it in. The pull runs to both corners. A fresh drag is limited to 30 cm in or out and 12 cm up or down. You can pull less near a post.
3. **Contact width** adjusts the bend around your grip. Try the default 0.85 m for the arena feel. **Esc** cancels an active drag. **Undo pull** reverses the last drag on this ring. **Clear pulls on rope** removes all pulls from the selected span while keeping its FK settings.
4. Older presets keep their original curves. To reshape one, grab the rope, use **Clear pulls on rope** and drag again. Click **Hide** before shooting. The pose stays in place. To use the same pose after changing maps, save it first.

### FK and presets

Switch to **FK bones**. Choose a side and height. Select a bone in the panel or click its label if the main camera shows one. Height 1 is the bottom rope and 4 is the top. East faces +X and North faces +Z in the map's local coordinates. Looking in from outside the ring, A is on your left and B is on your right.

- Start on **Center**. Try **FK Inward / Outward** at +5 degrees. The next joint follows the rotation. A drives Center and B, Center drives B, and B adjusts the last section. Both corners stay fixed.
- Use **Offset** to move just one control. The vertical straps follow the ropes. Strong combined adjustments can make adjacent ropes cross.
- **Reset bone** clears the selected joint and offset. **Reset side** clears all four ropes on that side.
- **Hold bend** freezes automatic contact on the selected ring. **Release bend** removes it and keeps manual edits. **Save ring pose** saves the visible bend even during live contact, one preset per ring and mode. **Load ring pose** restores saved contact as held.
- **Hide** or the same shortcut hides the panel and leaves the pose in place for shooting.

The plug-in provides its own FK controls. It does not register Studio item FK handles. To uninstall, close Studio and remove the two files from step 2.

## 한국어

### 처음 설치하기

1. `SkylineBoxing-KK-Studio-1.6.2.zip`
2. CharaStudio 실행을 종료하고 세이브, 설정, 기존 Skyline 파일을 설치 폴더 밖에 복사해 둡니다.
3. `CharaStudio.exe` 파일이 있는 폴더가 기준입니다. BepInEx 5가 이미 작동하면 그대로 사용합니다. 처음이라면 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2)에서 Windows x64 ZIP을 받아 이 폴더에 풉니다. 게임을 한 번 실행하고 종료한 뒤 `BepInEx/config/BepInEx.cfg` 파일을 확인합니다. 다른 로더의 winhttp.dll은 덮어쓰지 마십시오.
4. Sideloader가 없다면 BepInEx 5용 [ConfigurationManager](https://github.com/BepInEx/BepInEx.ConfigurationManager/releases) 설치 후 [BepisPlugins](https://github.com/IllusionMods/BepisPlugins/releases)의 KK 패키지를 `CharaStudio.exe` 옆에 풉니다. Skyline .zipmod는 풀지 않고 mods/에 둡니다.
5. Skyline ZIP을 `CharaStudio.exe` 옆에 풀고 이름이 같은 폴더끼리 합칩니다. 실행 파일 위치에서 다음 경로를 확인합니다
   - `BepInEx/plugins/SkylineBoxing/SkylineCore.dll`
   - `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
6. CharaStudio에서 **맵 목록 → Skyline Boxing** 항목으로 아레나를 불러옵니다. Ctrl + Shift + R로 로프 창이 열리는지 확인합니다.

**문제가 생기면**

창이 열리지 않으면 BepInEx/BepInEx처럼 폴더가 중복됐는지 확인하고 BepInEx/LogOutput.log에서 Skyline 오류를 찾습니다. 맵이 없으면 Sideloader, 게임별 접두사, 중복 ZIPMOD를 확인합니다.

**업데이트와 삭제**

게임 종료 후 아래 Skyline 항목만 게임 폴더 밖으로 옮깁니다. 다른 모드와 로더는 유지합니다. 업데이트할 때는 그다음 새 ZIP 전체를 설치합니다.

- `BepInEx/plugins/SkylineBoxing/`
- `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
- `BepInEx/plugins/SkylineRopes/ (legacy)`

### 조작법과 세부 설정

로프 패널에서 **Free mode**를 켜면 위아래와 안팎으로 더 멀리 당길 수 있고 FK 각도와 오프셋 범위도 넓어집니다. 양 끝은 기둥에 고정됩니다. 링마다 두 모드의 포즈를 따로 저장하며, 끄면 일반 모드의 포즈로 돌아갑니다.

**Ctrl + Shift**를 누른 채 숫자열의 **− / =**로 맵을 축소하거나 확대합니다(0.1~20배). **8**은 1배와 10배를 전환하고 **9**는 기본 크기로 복원합니다. 캐릭터 위치와 크기는 유지됩니다. 맵을 다시 불러오면 1배로 돌아갑니다.

**SkylineCore.dll**은 유지하고 나머지 세 DLL은 필요한 기능만 설치합니다. 기존 SkylineRopes 폴더를 먼저 삭제합니다.

세 맵 모두 **Ctrl + Shift + L → Photo**에서 Default, Match, Entrance, Training, Cinematic 중 하나를 고릅니다. 슬라이더를 움직이면 Custom으로 전환됩니다. 아레나에서 **Ring only**를 켜면 관중석이 어두워지고 끄면 원래 밝기로 돌아옵니다. **Photo lights**를 끄면 촬영 조명이 모두 꺼집니다. Actor target은 기존 방향광이 설정값보다 약할 때만 부족한 만큼 보충합니다. 입장로 조명은 **Entrances** 탭에서 조절합니다.

아레나에서 **Ctrl + Shift + L**로 조명 창을 엽니다. 입장로를 고른 뒤 **Next target**으로 캐릭터를 지정합니다. Auto는 해당 입장로에서 감지한 첫 캐릭터를 따라갑니다. 색상은 입장로별로, 밝기·반경·거리는 양쪽에 함께 적용됩니다.

**Ctrl + Shift + B**를 누른 뒤 **Live feed**를 켜면 전광판 8면에 같은 영상이 나옵니다. Auto는 입장 장면을 따라가다가 링 구도 세 개를 번갈아 보여줍니다. **Use current Studio view**는 현재 원근 카메라 구도를 Custom에 임시로 복사합니다. Hide는 창만 닫습니다. 중계를 멈추려면 Live feed를 끕니다.

| 조작 | 기능 |
|---|---|
| `Ctrl + Shift + R` | 조작창 표시 또는 숨기기. 창을 숨겨도 로프 모양은 유지됩니다. |
| 마우스 왼쪽 드래그 · **Drag rope** | 로프 위의 민트색 표시를 끌어 원하는 위치에 놓습니다. |
| `Shift` + 왼쪽 드래그 | 드래그 중에도 Shift를 누르거나 뗄 수 있습니다. 누른 채 위로 끌면 링 바깥쪽으로, 아래로 끌면 안쪽으로 당깁니다. |
| `Esc` | 진행 중인 드래그를 취소합니다. |

### 설치

스튜디오를 종료합니다. 이전 버전이 있다면 `mods/`에서 Skyline Boxing의 `.zipmod` 파일을 삭제하고 `BepInEx/plugins/SkylineBoxing/`와 `BepInEx/plugins/SkylineRopes/` 폴더도 삭제합니다. 다른 모드는 그대로 둡니다. BepInEx 5와 KK Sideloader가 설치되어 있는지 확인한 뒤 `CharaStudio.exe`가 있는 폴더에 전체 ZIP을 풉니다. `.zipmod`는 압축을 풀지 않습니다. 스튜디오 맵 목록에서 **Skyline Boxing**을 선택합니다.

### 캐릭터가 로프에 기댈 때

기본 설정에서는 **Auto contact**가 켜져 있습니다. 링 안에서 캐릭터의 등이나 허리가 로프에 닿으면 해당 로프가 바깥쪽으로 밀립니다. 팔이나 손을 올리면 아래로 눌립니다. 캐릭터가 로프에서 떨어지면 수동으로 잡아 둔 모양으로 돌아갑니다. 조작창을 숨겨도 접촉은 감지됩니다.

**Ctrl + Shift + R**로 조작창을 열면 감지된 캐릭터 수와 선택한 링에서 눌린 로프 수를 확인할 수 있습니다. **Auto contact**를 꺼도 고정한 모양은 유지됩니다.

**No rig detected**가 계속 표시되면 캐릭터 로딩이 끝났는지, 몸이 화면에 보이는 상태인지 확인합니다. 접촉 지점은 본 위치를 기준으로 계산하므로 옷이 두껍거나 체형이 특이한 경우에는 직접 조정해야 할 수 있습니다.

Unity 5.6.2에서 테스트용 골격으로 로프의 접촉 반응을 확인했습니다.

### 마우스로 로프 조절하기

아레나나 훈련실을 열고 **Ctrl + Shift + R**을 누릅니다. 훈련실에서는 양쪽 링의 로프를 바로 드래그할 수 있습니다. FK를 조절할 때는 **West / East**로 링을 선택합니다.

1. **Drag rope**에서 로프에 마우스를 올리면 잡을 위치에 민트색 표시가 나타납니다. 여러 줄이 겹쳐 보이면 카메라 각도를 바꿉니다.
2. 마우스 왼쪽 버튼으로 로프를 끌었다 놓으면 양쪽 코너까지 이어진 줄 전체가 휩니다. 로프를 정면에서 볼 때는 오른쪽으로 끌면 바깥쪽으로, 왼쪽으로 끌면 안쪽으로 움직입니다. 처음 당길 때는 안팎으로 최대 30cm, 위아래로 최대 12cm까지 움직입니다. 기둥에 가까울수록 움직이는 폭이 작아집니다.
3. **Contact width**로 잡은 지점 주변이 얼마나 넓게 휘는지 조절합니다. 기본값은 0.85m입니다.

**Undo pull**은 마지막으로 당긴 동작을 되돌립니다. **Clear pulls on rope**는 선택한 줄에서 마우스로 조정한 부분만 모두 지우고 FK 설정은 유지합니다. 이전 버전에서 저장한 포즈에 새 장력을 적용하려면 해당 줄을 선택한 뒤 **Clear pulls on rope**를 누르고 다시 당깁니다.

### FK와 프리셋

**FK bones**에서 링의 방향과 로프 높이를 선택합니다. 1번이 맨 아래, 4번이 맨 위입니다. 링 바깥에서 보면 왼쪽부터 **A**, **Center**, **B** 순서입니다. 화면에 표시된 본 이름을 클릭해도 선택할 수 있습니다.

**Center**의 FK 각도를 먼저 5도 정도 조절하면 뒤쪽 본이 함께 움직이는 모습을 확인할 수 있습니다. **Offset**은 선택한 지점만 안팎이나 위아래로 옮깁니다. 여러 값을 크게 조절하면 로프끼리 교차할 수 있습니다.

- **Reset bone**은 선택한 본만, **Reset side**는 선택한 면의 로프 네 줄을 초기화합니다.
- **Hide**를 누르면 로프 모양을 유지한 채 조작창만 숨깁니다.
- **Hold bend**로 선택한 링의 자동 휘어짐을 고정하면 캐릭터를 옮겨도 유지됩니다. **Release bend**로 풀어도 수동 편집은 남습니다. **Save ring pose**는 고정하지 않아도 현재 휘어짐을 링과 모드별로 한 개씩 저장합니다. **Load ring pose**로 불러오면 저장된 자동 휘어짐이 고정됩니다.
- 프리셋은 스튜디오 씬과 별도로 저장됩니다. 맵을 다시 열었을 때는 **Load ring pose**로 불러옵니다.

## 日本語

### 初めての導入

1. `SkylineBoxing-KK-Studio-1.6.2.zip`
2. CharaStudio を終了し、セーブデータ、設定、旧版の Skyline ファイルを別の場所にバックアップします。
3. `CharaStudio.exe` のあるフォルダーを使います。BepInEx 5 が動いていれば再導入は不要です。初回は [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) の Windows x64 版をここに展開します。一度起動して終了し、`BepInEx/config/BepInEx.cfg` ができたか確認します。別のローダーの winhttp.dll は上書きしないでください。
4. Sideloader がない場合は BepInEx 5 用の [ConfigurationManager](https://github.com/BepInEx/BepInEx.ConfigurationManager/releases) を入れ、[BepisPlugins](https://github.com/IllusionMods/BepisPlugins/releases) の KK 版を `CharaStudio.exe` と同じ場所に展開します。Skyline の .zipmod は展開せず mods/ に置きます。
5. Skyline の ZIP を `CharaStudio.exe` と同じ場所に展開し、同名フォルダーを統合します。実行ファイルから見た確認先は次のとおりです
   - `BepInEx/plugins/SkylineBoxing/SkylineCore.dll`
   - `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
6. CharaStudio で **マップ一覧 → Skyline Boxing** を使いアリーナを開きます。Ctrl + Shift + R でロープパネルが開けば成功です。

**うまくいかないとき**

パネルが開かない場合は BepInEx/BepInEx の二重配置と BepInEx/LogOutput.log の Skyline エラーを確認します。マップが出ない場合は Sideloader、ゲームの接頭辞、ZIPMOD の重複を確認します。

**更新と削除**

終了後、以下の Skyline 項目だけをゲーム外に移します。他の MOD やローダーは残します。更新時は続けて新版の ZIP 全体を導入します。

- `BepInEx/plugins/SkylineBoxing/`
- `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
- `BepInEx/plugins/SkylineRopes/ (legacy)`

### 操作と設定

ロープパネルの **Free mode** をオンにすると、上下や内外に大きく引っ張れます。FK とオフセットの調整範囲も広がります。両端は固定です。ポーズはリングごとに通常用と自由操作用に分けて保存され、オフにすると通常のポーズに戻ります。

**Ctrl + Shift** を押しながら数字列の **− / =** でマップを縮小・拡大します（0.1～20倍）。**8** で1倍と10倍を切り替え、**9** で1倍に戻します。キャラクターの位置と大きさは変わりません。マップを読み直すと1倍に戻ります。

**SkylineCore.dll** は必須です。他の3つの DLL は必要なものだけ残せます。旧版の SkylineRopes フォルダーは先に削除します。

全マップ共通で **Ctrl + Shift + L → Photo** からプリセットを選べます。スライダーを動かすと Custom に切り替わります。アリーナでは **Ring only** で客席を暗くし、オフにすると元の明るさに戻せます。撮影用照明全体は **Photo lights**、入場口の照明は **Entrances** で切り替えます。

アリーナで **Ctrl + Shift + L** を押し、入場口を選びます。**Next target** で追尾する人物を指定できます。Auto では入場路で最初に検出した人物を追います。色は入場口ごとに、明るさ・半径・距離は両側まとめて調整します。

**Ctrl + Shift + B** で **Live feed** をオンにすると、8面に同じ映像が映ります。Auto は入場を追い、通常はリングの3つの画角を切り替えます。**Use current Studio view** で現在の透視カメラの構図を一時的に Custom に取り込めます。Hide はパネルだけを閉じます。停止は Live feed をオフにします。

| 操作 | 動作 |
|---|---|
| `Ctrl + Shift + R` | パネルの表示を切り替えます。非表示にしてもポーズは維持されます。 |
| 左ドラッグ · **Drag rope** | 水色の印をドラッグし、離して確定します。正面では右に引くと外側、左に引くと内側に動きます。 |
| `Shift` + 左ドラッグ | ドラッグ中でも Shift を切り替えられます。押したまま上に引くとリングの外側、下に引くと内側に動きます。 |
| `Esc` | ドラッグ中の操作を取り消します。 |

`Koikatsu/` は `CharaStudio.exe` がすでにあるフォルダーを指します。新しいフォルダーを挟まず、`mods` と `BepInEx` をそれぞれ既存の同名フォルダーに統合してください。

スタジオを終了します。旧版がある場合は、`mods/` 内の Skyline Boxing の `.zipmod` と `BepInEx/plugins/SkylineBoxing/` と `BepInEx/plugins/SkylineRopes/` フォルダーだけを削除します。BepInEx 5 と KK Sideloader が入っていることを確認し、`CharaStudio.exe` と同じフォルダーに ZIP を展開します。`.zipmod` は展開しません。

Skyline BoxingのArenaかTraining Roomを開きます。練習場ではどちらのリングでもロープを直接ドラッグできます。FKの調整は **West / East** でリングを選びます。

**Auto contact**は初期状態でONです。背中や腕を離すと手動のポーズに戻ります。

パネルを隠しても動作します。**Undo pull**で直前の操作を戻せます。

**Clear pulls on rope**は選択中のロープのFK設定を残してドラッグ分を解除します。

**Contact width**で曲がる幅を調整します。**FK bones**で方向、段（下から1〜4）、A、Center、Bを選びます。

**Reset bone**は選択したボーン、**Reset side**はその面の4本すべてをリセットします。

**Hold bend** で選択中のリングの接触変形を固定します。**Release bend** で解除しても手動調整は残ります。**Save ring pose** は固定前でも現在の変形をリングとモードごとに1件保存し、**Load ring pose** は接触変形を固定して復元します。

プリセットはStudioのシーンとは別に保存されます。

## 简体中文

### 首次安装

1. `SkylineBoxing-KK-Studio-1.6.2.zip`
2. 关闭 CharaStudio，将存档、设置和旧版 Skyline 文件备份到安装目录外。
3. 找到 `CharaStudio.exe` 所在目录。已有可用的 BepInEx 5 可直接沿用。首次安装请将 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) 的 Windows x64 版解压至此。启动并退出游戏，确认已生成 `BepInEx/config/BepInEx.cfg`。请勿覆盖其他加载器的 winhttp.dll。
4. 若缺少 Sideloader，先安装适配 BepInEx 5 的 [ConfigurationManager](https://github.com/BepInEx/BepInEx.ConfigurationManager/releases)，再将 [BepisPlugins](https://github.com/IllusionMods/BepisPlugins/releases) 的 KK 版解压到 `CharaStudio.exe` 所在目录。Skyline 的 .zipmod 保持原样放入 mods/。
5. 将 Skyline ZIP 解压到 `CharaStudio.exe` 所在目录，合并同名文件夹。检查以下相对路径
   - `BepInEx/plugins/SkylineBoxing/SkylineCore.dll`
   - `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
6. 在 CharaStudio 中用 **地图列表 → Skyline Boxing** 打开主赛场。按 Ctrl + Shift + R 确认围绳面板出现。

**常见问题**

若没有面板，检查是否多了一层 BepInEx/BepInEx，并查看 BepInEx/LogOutput.log 中的 Skyline 错误。若地图缺失，检查 Sideloader、游戏前缀及重复的 ZIPMOD。

**更新与卸载**

退出游戏后，只移出以下 Skyline 项目，保留其他模组和加载器。更新时再安装新版完整 ZIP。

- `BepInEx/plugins/SkylineBoxing/`
- `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
- `BepInEx/plugins/SkylineRopes/ (legacy)`

### 操作和设置

在绳索面板中打开 **Free mode**，可向上、下、内、外拉得更远，FK 和偏移量的调节范围也会扩大。绳索两端保持固定。每个擂台的两种模式各自保存姿势，关闭后恢复普通模式的姿势。

按住 **Ctrl + Shift**，用数字行的 **− / =** 缩小或放大地图（0.1 至 20 倍）。**8** 在 1 倍和 10 倍之间切换，**9** 恢复原始大小。角色的位置和大小保持不变。重新加载地图后恢复 1 倍。

保留 **SkylineCore.dll**，其余三个 DLL 可按需安装。请先删除旧版 SkylineRopes 文件夹。

在任意地图按 **Ctrl + Shift + L**，在 **Photo** 中选择预设。拖动滑块会切换到 Custom。主赛场的 **Ring only** 可调暗观众席，关闭后恢复原亮度。**Photo lights** 控制整组拍摄灯光。入口灯光在 **Entrances** 中调整。

在主赛场按 **Ctrl + Shift + L** 选择入场通道。用 **Next target** 指定角色。Auto 会跟随通道上最先检测到的角色。两侧颜色可分别设置，亮度、半径和距离共用。

按 **Ctrl + Shift + B** 并开启 **Live feed**，八块屏幕会同步显示画面。Auto 跟拍入场过程，平时轮换三个拳台机位。**Use current Studio view** 将当前透视视角临时复制到 Custom。Hide 只隐藏面板，关闭 Live feed 才会停止转播。

| 操作 | 效果 |
|---|---|
| `Ctrl + Shift + R` | 显示或隐藏面板。隐藏面板后仍会保留姿势。 |
| 左键拖动 · **Drag rope** | 拖动浅绿色标记，松开即可固定。正对围绳时，向右拖可推向台外，向左拖可拉向台内。 |
| `Shift` + 左键拖动 | 拖动时可随时按下或松开 Shift。按住时，向上拖到拳台外侧，向下拖到内侧。 |
| `Esc` | 取消正在进行的拖动。 |

`Koikatsu/` 指已有 `CharaStudio.exe` 的游戏目录。将 `mods` 和 `BepInEx` 分别合并到已有的同名文件夹中，不要多套一层文件夹。

关闭工作室。如果安装过旧版，只删除 `mods/` 中 Skyline Boxing 的 `.zipmod` 文件和 `BepInEx/plugins/SkylineBoxing/` 和 `BepInEx/plugins/SkylineRopes/` 文件夹。确认已安装 BepInEx 5 和 KK Sideloader，再将完整 ZIP 解压到 `CharaStudio.exe` 所在的文件夹。请勿解压 `.zipmod`。

打开 Skyline Boxing 的 Arena 或 Training Room。两个训练拳台的围绳都可以直接拖动。调整 FK 时，用 **West / East** 选择拳台。

**Auto contact** 默认开启。角色用背部或手臂接触围绳时，围绳会弯曲，离开后恢复手动姿势。

隐藏面板后仍然生效。**Undo pull** 撤销上一次拖动。**Clear pulls on rope** 清除选中围绳的拖动效果，保留 FK。

**Contact width** 调整弯曲范围。进入 **FK bones**，选择方向、高度（从下到上为 1 至 4）和 A、Center 或 B。

**Reset bone** 重置选中的骨骼。**Reset side** 重置该侧的四根围绳。

**Hold bend** 锁定当前拳台的接触变形。**Release bend** 解除锁定并保留手动调整。**Save ring pose** 可直接保存当前变形，每个拳台和模式各一组。**Load ring pose** 载入并锁定已保存的接触变形。

预设与 Studio 场景分开保存。

## 繁體中文

### 首次安裝

1. `SkylineBoxing-KK-Studio-1.6.2.zip`
2. 關閉 CharaStudio，將存檔、設定和舊版 Skyline 檔案備份到安裝目錄外。
3. 找到 `CharaStudio.exe` 所在資料夾。已有可用的 BepInEx 5 可直接沿用。首次安裝請將 [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2) 的 Windows x64 版解壓縮至此。啟動並結束遊戲，確認已產生 `BepInEx/config/BepInEx.cfg`。請勿覆寫其他載入器的 winhttp.dll。
4. 若缺少 Sideloader，先安裝適用於 BepInEx 5 的 [ConfigurationManager](https://github.com/BepInEx/BepInEx.ConfigurationManager/releases)，再將 [BepisPlugins](https://github.com/IllusionMods/BepisPlugins/releases) 的 KK 版解壓縮至 `CharaStudio.exe` 所在資料夾。Skyline 的 .zipmod 保持原樣放入 mods/。
5. 將 Skyline ZIP 解壓縮至 `CharaStudio.exe` 所在資料夾，合併同名資料夾。檢查以下相對路徑
   - `BepInEx/plugins/SkylineBoxing/SkylineCore.dll`
   - `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
6. 在 CharaStudio 中用 **地圖清單 → Skyline Boxing** 開啟主場館。按 Ctrl + Shift + R 確認圍繩面板出現。

**常見問題**

若沒有面板，檢查是否多了一層 BepInEx/BepInEx，並查看 BepInEx/LogOutput.log 中的 Skyline 錯誤。若地圖未出現，檢查 Sideloader、遊戲前綴及重複的 ZIPMOD。

**更新與移除**

結束遊戲後，僅移出以下 Skyline 項目，保留其他模組和載入器。更新時再安裝新版完整 ZIP。

- `BepInEx/plugins/SkylineBoxing/`
- `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
- `BepInEx/plugins/SkylineRopes/ (legacy)`

### 操作與設定

在繩索面板開啟 **Free mode**，可往上、下、內、外拉得更遠，FK 和偏移量的調整範圍也會擴大。繩索兩端保持固定。每個擂台的兩種模式各自儲存姿勢，關閉後會還原一般模式的姿勢。

按住 **Ctrl + Shift**，用數字列的 **− / =** 縮小或放大地圖（0.1 至 20 倍）。**8** 可切換 1 倍和 10 倍，**9** 恢復原始大小。角色的位置和大小不變。重新載入地圖後恢復 1 倍。

保留 **SkylineCore.dll**，其餘三個 DLL 可依需求安裝。請先刪除舊版 SkylineRopes 資料夾。

在任一地圖按 **Ctrl + Shift + L**，在 **Photo** 選擇預設。拖曳滑桿會切換至 Custom。主場館的 **Ring only** 可調暗觀眾席，關閉後恢復原本的亮度。**Photo lights** 控制整組拍攝燈光。入口燈光在 **Entrances** 調整。

在主場館按 **Ctrl + Shift + L** 選擇入場通道。用 **Next target** 指定角色。Auto 會跟隨通道上最先偵測到的角色。兩側顏色可分別設定，亮度、半徑和距離共用。

按 **Ctrl + Shift + B** 並開啟 **Live feed**，八面螢幕會同步顯示畫面。Auto 跟拍入場過程，平時輪替三個拳台鏡位。**Use current Studio view** 會將目前的透視視角暫存到 Custom。Hide 只會隱藏面板，關閉 Live feed 才會停止轉播。

| 操作 | 效果 |
|---|---|
| `Ctrl + Shift + R` | 顯示或隱藏面板。隱藏面板後仍會保留姿勢。 |
| 滑鼠左鍵拖曳 · **Drag rope** | 拖曳淺綠色標記，放開即可固定。面對圍繩時，往右拖可推向台外，往左拖可拉向台內。 |
| `Shift` + 滑鼠左鍵拖曳 | 拖曳時可隨時按下或放開 Shift。按住時，向上拖到拳台外側，向下拖到內側。 |
| `Esc` | 取消正在進行的拖曳。 |

`Koikatsu/` 指原本就有 `CharaStudio.exe` 的遊戲資料夾。請將 `mods` 和 `BepInEx` 分別合併到現有的同名資料夾，避免多包一層資料夾。

關閉工作室。若裝過舊版，只刪除 `mods/` 中 Skyline Boxing 的 `.zipmod` 檔案和 `BepInEx/plugins/SkylineBoxing/` 和 `BepInEx/plugins/SkylineRopes/` 資料夾。確認已安裝 BepInEx 5 和 KK Sideloader，再將完整 ZIP 解壓縮至 `CharaStudio.exe` 所在的資料夾。請勿解壓縮 `.zipmod`。

開啟 Skyline Boxing 的 Arena 或 Training Room。兩座訓練拳台的圍繩都能直接拖曳。調整 FK 時，用 **West / East** 選擇拳台。

**Auto contact** 預設開啟。角色用背部或手臂碰到圍繩時，圍繩會彎曲，離開後恢復手動姿勢。

隱藏面板後仍然有效。**Undo pull** 復原上次拖曳。**Clear pulls on rope** 清除所選圍繩的拖曳效果，保留 FK。

**Contact width** 調整彎曲範圍。進入 **FK bones**，選擇方向、高度（由下往上為 1 至 4）和 A、Center 或 B。

**Reset bone** 重設選取的骨骼。**Reset side** 重設該側的四條圍繩。

**Hold bend** 鎖定目前拳台的接觸變形。**Release bend** 解除鎖定並保留手動調整。**Save ring pose** 可直接儲存目前變形，每個拳台和模式各一組。**Load ring pose** 載入並鎖定已儲存的接觸變形。

預設姿勢與 Studio 場景分開儲存。

## Deutsch

### Erste Installation

1. `SkylineBoxing-KK-Studio-1.6.2.zip`
2. Schließe CharaStudio. Sichere Spielstände, Einstellungen und vorhandene Skyline-Dateien außerhalb des Installationsordners.
3. Öffne den Ordner mit `CharaStudio.exe`. Falls BepInEx 5 noch fehlt, entpacke dort die Windows-Version x64 von [BepInEx 5](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). Starte und beende das Spiel einmal und prüfe, ob `BepInEx/config/BepInEx.cfg` existiert. Überschreibe keine winhttp.dll eines anderen Loaders.
4. Fehlt Sideloader, installiere [ConfigurationManager](https://github.com/BepInEx/BepInEx.ConfigurationManager/releases) für BepInEx 5 und entpacke dann das Paket KK von [BepisPlugins](https://github.com/IllusionMods/BepisPlugins/releases) neben `CharaStudio.exe`. Lass die Skyline-Datei .zipmod in mods/ gepackt.
5. Entpacke die Skyline-ZIP neben `CharaStudio.exe` und führe gleichnamige Ordner zusammen. Prüfe diesen Pfad im Spielordner
   - `BepInEx/plugins/SkylineBoxing/SkylineCore.dll`
   - `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
6. Öffne in CharaStudio die Arena über **Kartenliste → Skyline Boxing**. Mit Strg + Umschalt + R sollte sich das Seilmenü öffnen.

**Fehlersuche**

Fehlt das Menü, prüfe, ob BepInEx/BepInEx doppelt angelegt wurde. Suche in BepInEx/LogOutput.log nach Skyline-Fehlern. Fehlt die Karte, prüfe Sideloader, das Spielkürzel und doppelte ZIPMODs.

**Update und Deinstallation**

Beende das Spiel und verschiebe nur die folgenden Skyline-Dateien und Ordner aus dem Spielordner. Behalte andere Mods und Loader. Für ein Update installiere anschließend die neue vollständige ZIP.

- `BepInEx/plugins/SkylineBoxing/`
- `mods/SkylineBoxing-KK-Studio-1.6.2.zipmod`
- `BepInEx/plugins/SkylineRopes/ (legacy)`

### Bedienung und Einstellungen

Im Seilmenü erweitert **Free mode** den Spielraum beim Ziehen sowie für FK und Versatz. Die Enden bleiben an den Pfosten befestigt. Jeder Ring speichert beide Posen getrennt. Beim Ausschalten kehrst du zur normalen Pose zurück.

Halte **Strg + Umschalt** und drücke **− / =** in der Zahlenreihe, um die Karte zu verkleinern oder zu vergrößern (0,1× bis 20×). **8** wechselt zwischen 1× und 10×. **9** oder erneutes Laden setzt die Größe auf 1× zurück. Position und Größe der Figuren bleiben gleich.

**SkylineCore.dll** muss installiert bleiben. Die drei anderen DLLs sind optional. Lösche zuerst den alten Ordner SkylineRopes.

Öffne auf jeder Karte mit **Strg + Umschalt + L** den Reiter **Photo** und wähle eine Vorlage. Sobald du einen Regler bewegst, wechselt die Auswahl zu Custom. **Ring only** dunkelt in der Arena die Tribünen ab. Schalte die Option aus, um die ursprüngliche Helligkeit wiederherzustellen. **Photo lights** schaltet die gesamte Fotobeleuchtung aus. Die Einzüge steuerst du unter **Entrances**.

Öffne in der Arena mit **Strg + Umschalt + L** die Beleuchtung. Wähle einen Eingang und mit **Next target** eine Figur. Auto folgt der ersten erkannten Figur auf dem jeweiligen Weg. Die Farbe gilt pro Eingang, Helligkeit, Radius und Reichweite für beide.

Aktiviere unter **Strg + Umschalt + B** den **Live feed** für alle acht Bildschirme. Auto folgt dem Einzug und wechselt sonst zwischen drei Ringansichten. **Use current Studio view** übernimmt die aktuelle Perspektive für diese Sitzung als Custom. Hide schließt nur das Fenster. Schalte zum Beenden den Live feed aus.

| Steuerung | Funktion |
|---|---|
| `Ctrl + Shift + R` | Blendet das Bedienfeld ein oder aus. Die Pose bleibt erhalten. Auf deutscher Tastatur Strg + Umschalt + R. |
| Mit links ziehen · **Drag rope** | Ziehe die türkisfarbene Markierung und lass los, um die Pose zu halten. Von vorn ziehst du das Seil mit einer Bewegung nach rechts aus dem Ring und nach links in den Ring. |
| `Shift` + Mit links ziehen | Du kannst die Umschalttaste auch beim Ziehen drücken und loslassen. Halte sie gedrückt und ziehe nach oben, um das Seil nach außen zu bewegen, oder nach unten, um es in den Ring zu ziehen. |
| `Esc` | Bricht das Ziehen ab. |

`Koikatsu/` steht für den Ordner, in dem `CharaStudio.exe` bereits liegt. Führe `mods` und `BepInEx` mit den vorhandenen Ordnern zusammen. Lege keinen zusätzlichen Unterordner an.

Schließe CharaStudio. Entferne bei einer früheren Installation nur die `.zipmod`-Dateien von Skyline Boxing aus `mods/` und den Ordner `BepInEx/plugins/SkylineBoxing/` und `BepInEx/plugins/SkylineRopes/`. Prüfe, ob BepInEx 5 und KK Sideloader installiert sind. Entpacke das vollständige ZIP im Ordner mit `CharaStudio.exe`. Lass die `.zipmod` gepackt. Öffne unter Skyline Boxing die Arena oder den Training Room. In beiden Trainingsringen kannst du die Seile direkt ziehen. Für FK wählst du den Ring mit **West / East** aus.

**Auto contact** ist standardmäßig aktiv, auch bei ausgeblendetem Bedienfeld. Lehne die Figur an die Seile oder lege einen Arm darauf. Sobald die Figur die Seile nicht mehr berührt, kehren sie zur manuellen Pose zurück.

**Undo pull** macht den letzten Zug rückgängig. **Clear pulls on rope** entfernt die Züge am gewählten Seil und erhält die FK-Einstellungen. **Contact width** passt die Breite der Biegung an. Wähle in **FK bones** die Seite, die Höhe (1 unten, 4 oben) und A, Center oder B. **Reset bone** setzt den gewählten Knochen zurück, **Reset side** alle vier Seile auf dieser Seite.

**Hold bend** fixiert die Kontaktverformung am gewählten Ring. **Release bend** löst sie und behält manuelle Änderungen bei. **Save ring pose** speichert die sichtbare Form auch bei laufendem Kontakt pro Ring und Modus. **Load ring pose** stellt die Kontaktverformung fixiert wieder her.

---

<!-- repository links -->
[이용 조건](https://github.com/potion-boxing/BoxingArenaModels/blob/main/LICENSE) · [빌드와 테스트 범위](https://github.com/potion-boxing/BoxingArenaModels/blob/main/Games/Koikatsu/Tools/README.md) · [이전 단축키 플러그인](https://github.com/potion-boxing/BoxingArenaModels/blob/main/Games/Koikatsu/LegacyPlugin.md)
