# XP5 CustomCamera startup test

Use a copy of your game where CustomCamera works without Skyline's d3d9.dll. Check that baseline first. If it fails, stop and report that. Keep your working d3dx9_32.dll, camera files, effects and Skyline TAHs unchanged throughout. Keep ReShade and SkylineContact.addon32 out of the test folder.

Close XP5 before each change. Back up any existing d3d9.dll and old logs outside the game folder. Do not install anything in Windows. Copy only ONE d3d9.dll at a time next to ObsDX9.exe.

1. Try live/d3d9.dll. This is the full Skyline build with extra startup logging. If XP5 opens and CustomCamera takes a photo, try Ctrl + F11 in the Live Arena and take a second photo. If both work, stop.
2. If live fails, try wrapper/d3d9.dll. This keeps the device wrapper with Skyline rendering and input disabled. Check launch and CustomCamera only.
3. If wrapper fails too, try system/d3d9.dll. This returns the original Direct3D API. Only a mode line is expected in SkylineContact.log. Check launch and CustomCamera only.

After EACH run, before restarting, copy SkylineContact.log, out.txt and err.txt to a separate folder named for the test. Note any missing or unchanged logs, tell us which tests opened and which saved photos, and include any error message. Redact personal paths if needed.

To restore the baseline, close the game and remove only the test d3d9.dll. Keep your original CustomCamera files. These are diagnostic builds, not a verified compatibility fix.
