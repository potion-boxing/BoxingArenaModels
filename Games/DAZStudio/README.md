# Skyline Boxing for Daz Studio

[English](#english) · [한국어](#한국어) · [日本語](#日本語) · [简体中文](#简体中文) · [繁體中文](#繁體中文) · [Deutsch](#deutsch)

## English

If an action cannot start, follow the dialog for that script. Use **Ropes_Stop.dsa** before switching tools or saving. It ends Ropes_Drag, Ropes_Contact or Show_LiveContact without cancelling unrelated tasks.

### First installation

1. Under [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/dazstudio-v1.1.1), download `SkylineBoxing-DAZStudio-Show-1.1.1.zip`. Skip the source archives.
2. Close DAZ Studio. Back up saves, settings and any older Skyline files outside the installation folder.
3. Extract the entire ZIP to its own permanent folder. Keep relative paths intact.
4. No plug-in is required. Drag `SkylineBoxing/Skyline_Arena.dsa` into the viewport. Select the arena in Scene and check Parameters → Skyline Ropes.

**If something is missing**

If controls are missing, load the DSA instead of the OBJ. For missing textures, restore the original folder and reopen the scene.

**Update or uninstall**

For updates, extract to a new folder and test a copy of the scene. To uninstall, remove the set from the scene first. Keep the old folder while any saved project still uses it. Remove only the unused Skyline folder.

### Controls and details

Extract the whole ZIP. In Daz Studio, drag one script from the `SkylineBoxing` folder into the viewport. Leave the folders next to the scripts in place, even after saving a scene. Daz Studio still needs the textures.

| Script | Where to put your figure's feet at X, Y, Z = 0 cm |
| --- | --- |
| `Skyline_Arena.dsa` | Main ring, centre of the canvas |
| `Skyline_Training.dsa` | West ring, centre of the canvas |
| `Skyline_WeighIn.dsa` | Top of the weigh-in platform |

Each script adds one prop and leaves existing figures in place. Use the Scene pane to remove the previous set before loading another. Keep the creator markings intact. See the [license](https://github.com/potion-boxing/BoxingArenaModels/blob/main/LICENSE).

Select the set in Scene. Open **Parameters → Skyline Ropes**, then choose Main, West or East, a side and a rope (1 bottom, 4 top). Choose Center or either quarter point. **Out** bends outward up to 35 cm and **Up** raises the rope up to 12 cm. Negative values reverse the direction. Return the sliders to zero to reset. Straps follow the ropes. Combine small adjustments to avoid crossing adjacent ropes. Open the DSA, as the OBJ alone has no controls.

Load `Skyline_Arena.dsa`, then run **Show_Setup.dsa**. Move the Blue and Red Targets to aim the entrance spots or set each light's Point At to a figure's chest. Adjust Color, Luminous Flux and Spread Angle in Parameters.

Select Skyline Wide, Ringside or Corner in Scene and run **Show_Frame.dsa** to render one image onto all eight screens. Move Ring Target to reframe. **Show_Off.dsa** hides the feed. For animation, set the viewport to your final camera and run **Show_Animation.dsa**. Each frame in the playback range takes two renders. Keep the new `Broadcast_*` folder next to the scripts. It holds the screen textures (`feed_*`) and final frames (`shot_*`).

After loading the Arena, run **RingOnly_On.dsa** to darken the stands. **RingOnly_Off.dsa** restores their previous colours. The scripts leave the ring, ropes, figures and lights alone. Run Show_Setup.dsa if you also want spotlights.

For a live preview after **Show_Setup.dsa**, split the viewport into two stacked panes. Keep your shot above and select a different camera (e.g. Skyline Wide) below. Use Texture Shaded in both panes. Run **Show_Live.dsa**. Eight screens follow the lower pane’s central 16:9 area. Keep screens out of the lower shot to avoid nested images. Hide **Skyline Screens** in Scene to stop and restore the previous map. Stop before saving or rendering.

### Studio controls

- Load one set. Use `Scale_1x` or `Scale_10x` for stage size. For other sizes adjust the prop's **Scale**. Actors keep their own size.
- Run `Photo_Default`, `Photo_Match`, `Photo_Entrance`, `Photo_Training` or `Photo_Cinematic`. Select a chest bone and run `Photo_Track` to follow it. Run the preset again to centre the lights. `Photo_Off` hides these lights. The existing Show lights remain independent.
- Run `Ropes_Free` for ten times the slider range. `Ropes_Normal` clamps values back to normal limits. `Ropes_Reset` clears the current pose. Run `Ropes_Drag`, select a **Skyline Pull** null in Scene and drag with Translate. The suffix is ring, side (0 +X, 1 −Z, 2 −X, 3 +Z), level 1–4 and handle (0, 147 or 294). Use the vertical or outward axis. Run **Ropes_Stop.dsa** to keep the pose and remove the handles. Use Ropes_Reset only to straighten the ropes.
- Stop dragging or use Fit before saving. `Ropes_Save` replaces the current stage's one local `Skyline_<stage>.pose.json` next to the scripts. Keep this folder writable. Run `Ropes_Load` after reopening the same set. For an extended pose run Free before loading.
- Select the figure root. `Ropes_Fit` adjusts the current pose once. `Ropes_Contact` follows the figure while you pose it. `Show_LiveContact` also updates the Arena screens with the same two-pane setup as Show_Live. Run **Ropes_Stop.dsa** to stop Contact or LiveContact and restore the original pull. Keep the timeline still and stop before saving. Bone names and approximate radii determine contact. Check loose clothing, extreme poses and nonstandard rigs manually.

## 한국어

실행 조건이 맞지 않으면 해당 스크립트의 안내 창을 확인하세요. 도구를 바꾸거나 저장하기 전에 **Ropes_Stop.dsa**로 Ropes_Drag, Ropes_Contact, Show_LiveContact를 종료하세요. 다른 작업은 취소되지 않습니다.

### 처음 설치하기

1. [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/dazstudio-v1.1.1)에서 `SkylineBoxing-DAZStudio-Show-1.1.1.zip` 파일을 받습니다. Source code는 필요 없습니다.
2. DAZ Studio 실행을 종료하고 세이브, 설정, 기존 Skyline 파일을 설치 폴더 밖에 복사해 둡니다.
3. ZIP 전체를 전용 폴더에 풀고 폴더 구조와 위치를 유지합니다.
4. 플러그인 설치 없이 `SkylineBoxing/Skyline_Arena.dsa` 파일을 뷰포트에 끌어 놓습니다. Scene에서 아레나를 선택하고 Parameters → Skyline Ropes가 보이는지 확인합니다.

**문제가 생기면**

로프 조절이 안 보이면 OBJ 대신 DSA를 엽니다. 텍스처가 사라졌다면 폴더를 원래 위치로 복원한 뒤 장면을 다시 엽니다.

**업데이트와 삭제**

업데이트는 새 폴더에 풀어 장면 사본에서 확인합니다. 삭제하려면 먼저 장면에서 세트를 제거합니다. 기존 작품이 참조하는 폴더는 보관하고 더 이상 쓰지 않는 Skyline 폴더만 지웁니다.

### 조작법과 세부 설정

ZIP을 모두 푼 뒤 `SkylineBoxing` 폴더의 `.dsa` 파일 하나를 DAZ Studio 뷰포트로 끌어 놓습니다. 기존 캐릭터는 움직이지 않습니다. 발바닥을 원점에 맞추면 Arena는 메인 링 중앙, Training은 서쪽 링 중앙, WeighIn은 계체대 위에 섭니다.

다른 맵을 불러오기 전에 Scene 탭에서 이전 맵을 삭제합니다. 씬 저장 후에도 텍스처 폴더는 그대로 둡니다.

Scene에서 맵을 선택한 뒤 **Parameters → Skyline Ropes**에서 링(Main, West, East), 방향, 로프 번호(아래부터 1~4)를 고릅니다. 중앙(Center) 또는 양쪽 ¼ 지점에서 **Out**은 바깥으로 최대 35cm, **Up**은 위로 최대 12cm 움직입니다. 음수는 반대 방향이며 0으로 돌리면 원상 복구됩니다. 연결끈은 함께 움직입니다. 여러 조절값을 합치면 로프가 교차할 수 있으니 조금씩 조절합니다. OBJ만 열면 조절 기능이 없으므로 DSA를 실행합니다.

아레나를 불러온 뒤 **Show_Setup.dsa**를 실행합니다. Blue Target과 Red Target을 옮기면 입장로 조명이 따라갑니다. 인물을 비추려면 조명의 Point At에 가슴 본을 지정합니다. Parameters에서 색상(Color), 광량(Luminous Flux), 조사각(Spread Angle)을 조절합니다.

Scene에서 Skyline Wide, Ringside, Corner 중 하나를 선택하고 **Show_Frame.dsa**를 실행하면 해당 시점의 현재 프레임이 전광판 8면에 표시됩니다. Ring Target을 옮겨 구도를 바꾸고 **Show_Off.dsa**로 화면을 끕니다. 애니메이션은 뷰포트를 최종 촬영 카메라로 맞춘 뒤 **Show_Animation.dsa**를 실행합니다. 재생 구간을 프레임당 두 번 렌더링합니다. 스크립트 옆에 생성되는 `Broadcast_*` 폴더에는 전광판 이미지(`feed_*`)와 최종 촬영본(`shot_*`)이 저장되므로 그대로 둡니다.

아레나를 불러온 뒤 **RingOnly_On.dsa**를 실행하면 관중석이 어두워집니다. **RingOnly_Off.dsa**로 이전 색상을 복원합니다. 링과 로프, 캐릭터, 조명 설정은 유지됩니다. 스포트라이트도 필요하면 Show_Setup.dsa를 실행합니다.

**Show_Setup.dsa** 실행 후 뷰포트를 위아래 두 칸으로 나눕니다. 위쪽에는 촬영 구도를 유지하고 아래쪽에는 Skyline Wide 등 다른 카메라를 선택합니다. 두 뷰를 Texture Shaded로 설정한 뒤 **Show_Live.dsa**를 실행하면 아래 화면의 중앙 16:9 영역이 전광판 8면에 실시간으로 나옵니다. 화면 안에 화면이 반복되면 아래쪽 구도에서 전광판을 제외합니다. 저장하거나 렌더링하기 전에 Scene에서 **Skyline Screens**를 숨겨 중계를 끝내고 이전 텍스처를 복원합니다.

### 촬영과 로프 조작

- 맵 하나를 불러온 뒤 `Scale_1x`나 `Scale_10x`로 크기를 바꿉니다. 중간값은 무대의 **Scale**에서 조절합니다. 캐릭터 배율은 유지됩니다.
- `Photo_Default`, `Photo_Match`, `Photo_Entrance`, `Photo_Training`, `Photo_Cinematic` 중 하나를 실행합니다. 캐릭터의 가슴 본을 선택하고 `Photo_Track`을 실행하면 조명이 따라갑니다. 프리셋을 다시 실행하면 중앙을 비춥니다. `Photo_Off`는 이 조명만 끕니다. Show 조명은 따로 관리합니다.
- `Ropes_Free`는 조절 범위를 10배로 늘립니다. `Ropes_Normal`은 범위를 벗어난 값도 기본 한도 안으로 줄입니다. `Ropes_Reset`으로 자세를 초기화합니다.
- `Ropes_Drag` 실행 후 Scene에서 **Skyline Pull**을 선택해 이동 도구로 위아래나 링 안팎으로 끕니다. 이름은 링, 방향(0 +X, 1 −Z, 2 −X, 3 +Z), 아래부터 높이 1~4, 손잡이 번호(0, 147, 294) 순입니다. **Ropes_Stop.dsa**를 실행하면 모양은 남고 손잡이는 사라집니다. 로프를 펴려면 Ropes_Reset을 실행하세요.
- 드래그 종료 후 또는 Fit 적용 후 `Ropes_Save`를 실행하면 스크립트 폴더의 `Skyline_<맵>.pose.json`에 맵별 로프 자세 한 개를 덮어씁니다. 쓰기 가능한 폴더에서 실행합니다. 같은 맵을 다시 불러오고 `Ropes_Load`로 복원합니다. 기본 한도를 넘는 자세는 먼저 Free를 켭니다.
- 캐릭터 루트를 선택하고 `Ropes_Fit`을 실행하면 현재 자세에 맞춰 한 번 조정합니다. `Ropes_Contact`는 자세를 바꿀 때 계속 갱신합니다. 아레나에서는 Show_Live와 같은 두 화면을 준비한 뒤 `Show_LiveContact`로 전광판과 접촉을 함께 켤 수 있습니다. **Ropes_Stop.dsa**를 실행하면 접촉 추적과 연동된 중계가 종료되고 기존 로프 자세로 돌아갑니다. 실행 중에는 타임라인을 고정하고 저장 전에 종료합니다. 본 이름과 추정 반경을 사용하므로 두꺼운 의상, 특수 체형과 과도한 관통은 수동 보정이 필요할 수 있습니다.

## 日本語

スクリプトを開始できない場合はダイアログの案内に従ってください。**Ropes_Stop.dsa** でドラッグを終了するとロープの形が残ります。自動接触を終了すると元の形に戻ります。

### 初めての導入

1. [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/dazstudio-v1.1.1) から `SkylineBoxing-DAZStudio-Show-1.1.1.zip` をダウンロードします。ソースコードは不要です。
2. DAZ Studio を終了し、セーブデータ、設定、旧版の Skyline ファイルを別の場所にバックアップします。
3. ZIP 全体を専用フォルダーに展開し、階層と保存場所を維持します。
4. プラグインは不要です。`SkylineBoxing/Skyline_Arena.dsa` をビューポートにドラッグします。Scene でアリーナを選び、Parameters → Skyline Ropes を確認します。

**うまくいかないとき**

操作項目が出ない場合は OBJ ではなく DSA を開きます。テクスチャがない場合はフォルダーを元の場所に戻し、シーンを開き直します。

**更新と削除**

更新時は別フォルダーに展開し、シーンのコピーで確認します。削除時は先にシーンからセットを外します。他の作品から参照されていない Skyline フォルダーだけを削除します。

### 操作と設定

ZIP をすべて展開し、`SkylineBoxing` フォルダーから使いたい `.dsa` をビューポートにドラッグします。既存のフィギュアは移動しません。足裏を原点に合わせると、Arena はメインリング中央、Training は西側のリング中央、WeighIn は計量台の上に立てます。

別のセットに替えるときは、先に Scene ペインで前のセットを削除してください。保存後もテクスチャの場所は変えないでください。

Scene でセットを選び、**Parameters → Skyline Ropes** でリング（Main、West、East）、方向、段（下から 1～4）を選択します。中央（Center）と両端から ¼ の位置で **Out** は外側へ最大 35 cm、**Up** は上へ最大 12 cm 動きます。負の値は逆方向、0 で元に戻ります。ベルトも連動します。ロープが交差しないよう少しずつ調整してください。OBJ 単体には操作機能がないため DSA を実行してください。

アリーナを読み込み、**Show_Setup.dsa** を実行します。Blue Target と Red Target を動かすと入場口の照明が追従します。人物を追う場合はライトの Point At に胸のボーンを指定します。Parameters で Color、Luminous Flux、Spread Angle を調整できます。

Scene で Skyline Wide、Ringside、Corner のいずれかを選び、**Show_Frame.dsa** を実行すると現在のフレームが8面に映ります。Ring Target で構図を変え、**Show_Off.dsa** で非表示にします。動画ではビューポートを本番のカメラに切り替え、**Show_Animation.dsa** を実行します。再生範囲の各フレームを2回レンダリングします。スクリプトの隣の `Broadcast_*` フォルダにはスクリーン用画像（`feed_*`）と本番画像（`shot_*`）が入るため、移動しないでください。

アリーナを読み込み、**RingOnly_On.dsa** で客席を暗くします。**RingOnly_Off.dsa** で元の色に戻します。リング、ロープ、人物、照明の設定は変わりません。

**Show_Setup.dsa** の実行後、ビューを上下に分割します。上は撮影用に残し、下に Skyline Wide など別のカメラを指定します。両方を Texture Shaded にして **Show_Live.dsa** を実行すると、下の中央 16:9 が 8 面に映ります。映像の繰り返しを避けるには下の画角からスクリーンを外します。保存やレンダリングの前に Scene の **Skyline Screens** を非表示にすると、中継が終了して元のテクスチャに戻ります。

## 简体中文

脚本无法启动时，请按对话框提示操作。运行 **Ropes_Stop.dsa** 停止拖动会保留围绳形状，停止自动接触会恢复原来的形状。

### 首次安装

1. 在 [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/dazstudio-v1.1.1) 下载 `SkylineBoxing-DAZStudio-Show-1.1.1.zip`，无需下载源码。
2. 关闭 DAZ Studio，将存档、设置和旧版 Skyline 文件备份到安装目录外。
3. 将整个 ZIP 解压到单独的固定目录，保留目录结构。
4. 无需插件。把 `SkylineBoxing/Skyline_Arena.dsa` 拖入视口，在 Scene 选中主赛场，确认 Parameters → Skyline Ropes 出现。

**常见问题**

若无控制项，请打开 DSA 而非 OBJ。若缺贴图，请恢复原目录后重新打开场景。

**更新与卸载**

更新时解压到新目录，用场景副本测试。卸载前先从场景移除布景，只删除不再被任何项目引用的 Skyline 目录。

### 操作和设置

完整解压 ZIP，将 `SkylineBoxing` 文件夹中的一个 `.dsa` 文件拖到视口中。脚本不会移动现有角色。将脚底对准原点，角色就会站在主擂台中央（Arena）、西侧训练擂台中央（Training）或称重台上（WeighIn）。

更换场景前，请在 Scene 面板删除原来的场景模型。保存后请保留纹理文件的原有位置。

在 Scene 中选择场景，打开 **Parameters → Skyline Ropes**，依次选择擂台（Main、West、East）、方向和绳索（从下到上 1–4）。在中点（Center）或距两端各 ¼ 处，**Out** 可向外拉动最多 35 厘米，**Up** 可上移最多 12 厘米。负值反向，归零复位。连接带随绳索移动。多项叠加时请小幅调整，以免绳索交叉。请运行 DSA，单独载入 OBJ 没有这些控制项。

载入主场馆后运行 **Show_Setup.dsa**。移动 Blue Target 和 Red Target 即可调整入场灯的方向，也可将灯光的 Point At 设为人物胸部骨骼。在 Parameters 中调整 Color、Luminous Flux 和 Spread Angle。

在 Scene 中选择 Skyline Wide、Ringside 或 Corner，运行 **Show_Frame.dsa** 将当前帧显示在八块屏幕上。移动 Ring Target 调整构图，用 **Show_Off.dsa** 关闭画面。制作动画时，将视口切换至最终拍摄相机，运行 **Show_Animation.dsa**。播放范围内的每帧会渲染两次。请保留脚本旁的 `Broadcast_*` 文件夹，其中包含屏幕贴图（`feed_*`）及成片序列（`shot_*`）。

载入主赛场后，运行 **RingOnly_On.dsa** 调暗观众席，运行 **RingOnly_Off.dsa** 恢复原色。拳台、围绳、角色和灯光保持不变。

运行 **Show_Setup.dsa** 后将视口上下分屏。上方保留拍摄视角，下方选择另一台相机，例如 Skyline Wide。两边都选 Texture Shaded，再运行 **Show_Live.dsa**，八块屏幕会实时显示下方视口中央的 16:9 画面。为避免画面嵌套，请勿让下方相机拍到屏幕。保存或渲染前，在 Scene 中隐藏 **Skyline Screens** 即可停止直播并恢复原贴图。

## 繁體中文

腳本無法啟動時，請依對話框提示操作。執行 **Ropes_Stop.dsa** 停止拖曳會保留圍繩形狀，停止自動接觸會恢復原來的形狀。

### 首次安裝

1. 在 [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/dazstudio-v1.1.1) 下載 `SkylineBoxing-DAZStudio-Show-1.1.1.zip`，無須下載原始碼。
2. 關閉 DAZ Studio，將存檔、設定和舊版 Skyline 檔案備份到安裝目錄外。
3. 將完整 ZIP 解壓縮到獨立的固定資料夾，保留資料夾結構。
4. 無須外掛。將 `SkylineBoxing/Skyline_Arena.dsa` 拖入檢視區，在 Scene 選取主場館，確認 Parameters → Skyline Ropes 出現。

**常見問題**

若無控制項，請開啟 DSA 而非 OBJ。若缺貼圖，請還原原資料夾後重新開啟場景。

**更新與移除**

更新時解壓縮至新資料夾，用場景副本測試。移除前先從場景移除佈景，僅刪除已無任何專案使用的 Skyline 資料夾。

### 操作與設定

完整解壓縮 ZIP，將 `SkylineBoxing` 資料夾中的一個 `.dsa` 檔案拖曳到視窗中。腳本會保留現有角色的位置。將腳底對齊原點，角色就會站在主擂台中央（Arena）、西側訓練擂台中央（Training）或過磅台上（WeighIn）。

切換場景前，請先在 Scene 面板移除原本的場景模型。儲存後請勿移動貼圖資料夾。

在 Scene 選取場景，開啟 **Parameters → Skyline Ropes**，依序選擇擂台（Main、West、East）、方向及繩索（由下往上 1–4）。在中央（Center）或距兩端各 ¼ 處，**Out** 可向外拉動最多 35 公分，**Up** 可上移最多 12 公分。負值反向，歸零復位。連接帶會隨繩索移動。請小幅調整，避免繩索交叉。請執行 DSA，單獨載入 OBJ 沒有這些控制項。

載入主場館後執行 **Show_Setup.dsa**。移動 Blue Target 和 Red Target 即可調整進場燈的方向，也可將燈光的 Point At 設為角色的胸部骨骼。在 Parameters 中調整 Color、Luminous Flux 和 Spread Angle。

在 Scene 選擇 Skyline Wide、Ringside 或 Corner，執行 **Show_Frame.dsa** 將目前影格顯示在八面螢幕上。移動 Ring Target 調整構圖，以 **Show_Off.dsa** 關閉畫面。製作動畫時，將視窗切換至最終拍攝攝影機，執行 **Show_Animation.dsa**。播放範圍內的每個影格都會算圖兩次。請保留腳本旁的 `Broadcast_*` 資料夾，內含螢幕貼圖（`feed_*`）和成片序列（`shot_*`）。

載入主場館後，執行 **RingOnly_On.dsa** 調暗觀眾席，執行 **RingOnly_Off.dsa** 恢復原色。拳台、圍繩、角色和燈光保持不變。

執行 **Show_Setup.dsa** 後將檢視區上下分割。上方保留拍攝視角，下方選擇另一台攝影機，例如 Skyline Wide。兩邊都選 Texture Shaded，再執行 **Show_Live.dsa**，八面螢幕就會即時顯示下方檢視區中央的 16:9 畫面。請避免讓下方攝影機拍到螢幕，以免畫面反覆出現。儲存或算圖前，在 Scene 隱藏 **Skyline Screens** 即可停止轉播並還原貼圖。

## Deutsch

Falls eine Aktion nicht startet, folge den Hinweisen im Dialog. **Ropes_Stop.dsa** beendet die Seilsteuerung. Beim Ziehen bleibt die Form erhalten. Bei automatischem Kontakt wird die vorherige Form wiederhergestellt.

### Erste Installation

1. Lade unter [Assets](https://github.com/potion-boxing/BoxingArenaModels/releases/tag/dazstudio-v1.1.1) `SkylineBoxing-DAZStudio-Show-1.1.1.zip` herunter. Den Quellcode brauchst du nicht.
2. Schließe DAZ Studio. Sichere Spielstände, Einstellungen und vorhandene Skyline-Dateien außerhalb des Installationsordners.
3. Entpacke die ganze ZIP in einen eigenen, festen Ordner. Behalte die Ordnerstruktur bei.
4. Du brauchst kein Plug-in. Ziehe `SkylineBoxing/Skyline_Arena.dsa` ins Ansichtsfenster. Wähle die Arena in Scene und prüfe Parameters → Skyline Ropes.

**Fehlersuche**

Fehlen die Regler, öffne die DSA statt der OBJ. Fehlen Texturen, stelle den ursprünglichen Ordner wieder her und öffne die Szene erneut.

**Update und Deinstallation**

Teste Updates in einem neuen Ordner mit einer Szenenkopie. Entferne das Set zuerst aus der Szene. Lösche nur Skyline-Ordner, auf die kein Projekt mehr zugreift.

### Bedienung und Einstellungen

Entpacke das gesamte ZIP-Archiv. Ziehe eine `.dsa`-Datei aus `SkylineBoxing` in den Ansichtsbereich. Vorhandene Figuren bleiben an ihrem Platz. Liegen die Fußsohlen am Ursprung, steht die Figur in der Mitte des Hauptrings (Arena), im Zentrum des westlichen Trainingsrings (Training) oder auf dem Wiegepodest (WeighIn).

Entferne das bisherige Set im Bereich Scene, bevor du ein anderes lädst. Lass die Texturen auch nach dem Speichern am selben Ort.

Wähle das Set in Scene und öffne **Parameters → Skyline Ropes**. Wähle Ring (Main, West oder East), Seite und Seil (1 unten, 4 oben). In der Mitte (Center) oder an den beiden Viertelpunkten zieht **Out** das Seil bis zu 35 cm nach außen und **Up** bis zu 12 cm nach oben. Negative Werte kehren die Richtung um. Null stellt die Ausgangslage wieder her. Die Gurte folgen den Seilen. Kombiniere kleine Werte, damit sich die Seile nicht kreuzen. Lade die DSA-Datei, denn das OBJ allein enthält keine Regler.

Lade die Arena und starte **Show_Setup.dsa**. Verschiebe Blue Target und Red Target, um die Spots am Einlauf auszurichten. Mit Point At kannst du einen Spot auch auf den Brustknochen einer Figur richten. Unter Parameters findest du Color, Luminous Flux und Spread Angle.

Wähle in Scene Skyline Wide, Ringside oder Corner und starte **Show_Frame.dsa**. Das aktuelle Bild erscheint auf allen acht Bildschirmen. Mit Ring Target änderst du den Bildausschnitt, mit **Show_Off.dsa** blendest du das Bild aus. Für Animationen stellst du im Ansichtsfenster die Aufnahmekamera ein und startest **Show_Animation.dsa**. Jedes Bild im Wiedergabebereich wird zweimal gerendert. Lass den Ordner `Broadcast_*` neben den Skripten liegen. Er enthält die Bildschirmtexturen (`feed_*`) und die fertigen Bilder (`shot_*`).

Starte nach dem Laden der Arena **RingOnly_On.dsa**, um die Tribünen abzudunkeln. **RingOnly_Off.dsa** stellt die bisherigen Farben wieder her. Ring, Seile, Figuren und Licht bleiben unverändert.

Teile nach **Show_Setup.dsa** die Ansicht horizontal. Behalte oben deine Aufnahme und wähle unten eine andere Kamera, etwa Skyline Wide. Stelle beide Ansichten auf Texture Shaded und starte **Show_Live.dsa**. Alle acht Tafeln zeigen live den mittleren 16:9-Ausschnitt der unteren Ansicht. Halte die Tafeln aus diesem Bild, um Wiederholungen zu vermeiden. Blende vor dem Speichern oder Rendern **Skyline Screens** unter Scene aus. Das beendet die Übertragung und stellt die vorige Textur wieder her.
