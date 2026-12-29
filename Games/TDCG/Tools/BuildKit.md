# XP5 standalone build kit

Extract this kit to an empty folder outside XP5. Use Windows PowerShell and the [TDCGExplorer sources](https://github.com/lordscales91/TDCGExplorer/tree/b20f7a05372a17ca2a0b848a645799732b3e1171) for archive I/O and TBN validation. No game, Python or Blender is needed to repack these verified models.

```powershell
.\Build.ps1 -TDCGExplorer C:\Local\TDCGExplorer
```

The script creates a new `arcs` folder alongside this file. See [installation and test notes](Standalone.md). This kit contains no compiled third-party tools.
