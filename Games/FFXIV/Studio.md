# GPose Studio

Extract the full ZIP. In this folder run `py -m pip install numpy pillow` once, then `py studio.py` with Python 3 and Tk. Choose an original PMP, a ring and a side. Drag a rope up or down to set its height. Pull right for outward pressure, left for inward. Click a different spot to place the bend there. Free allows up to 2 m per axis. The end posts stay fixed. Save the pose as JSON for later edits.

Export to a **new** PMP. Disable the original and any other mod for that prop, import the copy in Penumbra and choose **Studio** under Rope pose. For a custom Arena light target, also select **Championship** under Lighting. Respawn the Brio prop. The look changes the scenery textures across all poses. Studio stores the edited ropes and spotlight aim. Use Brio for uniform scale.

Changes are baked into the copy. The tool cannot see game actors or change live lighting, camera feeds or collisions. Extreme pulls can cross neighbouring ropes. The preview is a side diagram, not an in-game render.

## 한국어

ZIP 전체를 풀고 Python 3 환경에서 `py -m pip install numpy pillow` 실행 후 `py studio.py`로 편집기를 엽니다. 원본 PMP와 링, 방향을 선택합니다. 로프의 원하는 지점을 위아래로 끌면 높이가 바뀝니다. 오른쪽은 바깥쪽, 왼쪽은 안쪽입니다. Free에서는 축마다 2m까지 움직입니다. 포즈는 JSON으로 저장할 수 있습니다.

새 이름으로 내보낸 뒤 같은 소품의 기존 모드를 끄고 Penumbra에 새 PMP를 불러옵니다. Rope pose에서 Studio를 선택합니다. 아레나의 조명 위치를 바꾼 경우 Lighting에서 Championship을 선택합니다. Brio에서 소품을 다시 생성합니다. 배율은 Brio에서 조절합니다. 색감은 모든 포즈에 적용됩니다. 게임 속 인물을 실시간으로 추적하거나 충돌을 감지하지 않습니다.

**Fit contact marker** fits one side to a sphere. Enter the centre height, position along the rope, inward distance from the ropes and radius in metres. This replaces the four rows on that side. Undo restores the previous shape.

## Optional offline camera

Run `py -m pip install moderngl` and `py monitor.py` (OpenGL 3.3). To use an edited Arena, run `py monitor.py MyArena.pmp --dim` for the darker stands. The upper image is the orbit camera. The lower one shows a monitor in the arena. Pause Orbit and adjust angle, distance, height and field of view. Save a still to a new PMP and select **Custom** under Screens. Only the offline preview moves. Characters and effects added in Brio are absent.

`Fit contact marker`는 높이, 로프를 따라 잰 위치, 링 안쪽으로 떨어진 거리, 반지름을 미터로 입력하면 해당 면의 네 줄을 구체에 맞춥니다. Undo로 되돌릴 수 있습니다.

`py -m pip install moderngl` 설치 후 `py monitor.py`로 별도 전광판 카메라를 엽니다. 편집한 아레나는 `py monitor.py MyArena.pmp --dim`으로 불러올 수 있습니다. 위쪽이 중계 카메라, 아래쪽이 전광판입니다. Orbit을 끄고 구도를 맞춘 뒤 새 PMP로 저장하고 Screens에서 Custom을 선택합니다. 실시간 영상은 편집기에서만 표시됩니다. 게임에는 정지 화면이 적용되며 Brio에서 배치한 인물은 포함되지 않습니다.
