# Skyline Boxing XP5 - CustomCamera black-screen test

This test patch needs the existing XP5 Live Studio TAHs (Standard OR Tall). No ReShade, shader packs or SkylineContact.addon32 required. This ZIP contains no game, camera mod or map files.

## Test without risking your current setup

1. Close XP5. Use a separate copy of the game where CustomCamera already works. Take a baseline photo. If it fails, restore your working camera setup before continuing.
2. Move any previous test d3d9.dll, ReShade d3d9.dll or SkylineContact.addon32 out of the test game directory for backup. Keep ReShade.ini. If a different mod already requires the d3d9.dll name, stop here. Never overwrite that file.
3. Leave d3dx9_32.dll, D3DX9_43.dll, the camera files and .fx files exactly as they were in the working setup. Copy only this build's d3d9.dll next to ObsDX9.exe. Never install it in Windows or System32.
4. Launch XP5 normally. The game process must be ObsDX9.exe (32-bit). There is no overlay or Home tutorial. Check SkylineContact.log beside the executable for a new "mode=direct-state" line followed by "Native DX9 device ready". A local D3DX9_32 message identifies the library location only.
5. Open the main Live Arena. Take another photo with CustomCamera. Check rope contact, then press Ctrl + F11 and repeat with the screens on. Verify camera movement and the saved image. Close XP5 and send SkylineContact.log and, if available, out.txt and err.txt after a failure, before restarting the game. Mention whether it happened on startup, opening the camera or saving a photo. Remove personal paths as needed.
6. To undo, close XP5, remove only this test d3d9.dll and restore your backups. Native slots are stored separately in SkylineContact.ini. Existing ReShade presets are not imported.

## Controls

Ctrl + F10 toggles automatic contact (starts on). Ctrl + F11 toggles the arena screens (starts off). Static pose variants are fixed. Hold Ctrl + Shift for the following keys.

- Left drag or Space + mouse over a rope. F toggles Free. Z undoes or redoes. Backspace clears manual poses.
- 1/2/3 select a slot. F5 saves and O loads. Minus/equals change scale, 8 switches 1x/10x, 9 resets scale.
- L cycles lighting. T cycles spotlight mode. J/K adjust radius and U/I strength. B cycles blackout, E entrance lights. 0 resets manual edits, scale and lights.
- WASD pans the feed, arrows rotate, Page Up/Down zoom. Home resets. G wide, C corner, R orbit, V freeze viewpoint, Q resolution, P frame rate.

## Limits

Experimental single-device D3D9 build. Tested with system D3DX9_32 and a separate capture client. Actual XP5 and third-party CustomCamera compatibility remain unverified. The game and its resources now use the same original device. This build uses device-specific dispatch for the primary D3D9 device. Other runtimes may behave differently. Extra swap chains and D3D9Ex are unsupported. Unsupported or culled geometry may be missing from the feed. No ReShade effects or screenshot shortcuts are provided.
