# Run from the repository root in PowerShell 7, with SkylineBoxing beside it.
$ErrorActionPreference='Stop'
if (!(Test-Path 'Common/Tools/StudioReader.cs') -or !(Test-Path '../SkylineBoxing/Assets/Boxing/Scenes/SkylineBoxing.unity')) {
    throw 'Expected a sibling SkylineBoxing project and the BoxingArenaModels working directory.'
}
$p='.work/StudioReader'
New-Item -ItemType Directory -Force -Path "$p/Assets/Editor","$p/Packages","$p/ProjectSettings",".work/maps" | Out-Null
'{"dependencies":{"com.unity.modules.animation":"1.0.0","com.unity.modules.physics":"1.0.0","com.unity.modules.audio":"1.0.0","com.unity.modules.particlesystem":"1.0.0","com.unity.modules.ui":"1.0.0","com.unity.modules.video":"1.0.0"}}' | Set-Content "$p/Packages/manifest.json" -Encoding utf8
Copy-Item ../SkylineBoxing/ProjectSettings/ProjectVersion.txt "$p/ProjectSettings/"
foreach($dir in @('Art','Prefabs','Shaders','Scenes')){
robocopy "../SkylineBoxing/Assets/Boxing/$dir" "$p/Assets/Boxing/$dir" /E /XF *.cs *.dll *.cs.meta *.dll.meta /R:1 /W:1 /NFL /NDL /NJH /NJS /NP
if($LASTEXITCODE -ge 8){throw 'copy failed'}
}
Copy-Item Common/Tools/StudioReader.cs "$p/Assets/Editor/StudioReader.cs" -Force
$project=Join-Path $PWD '.work\StudioReader'
$exe='C:\Program Files\Unity\Hub\Editor\2022.3.22f1\Editor\Unity.exe'
$proc=Start-Process -FilePath $exe -ArgumentList @('-batchmode','-nographics','-quit','-projectPath',('"'+$project+'"'),'-executeMethod','StudioReader.Run','-logFile',('"'+$project+'\reader.log"')) -WindowStyle Hidden -Wait -PassThru
if($proc.ExitCode -ne 0){throw "Unity extraction failed. See $project\reader.log"}
Get-Content "$project\reader.log" | Select-String 'error CS|Exception:|STUDIO |Aborting' | Select-Object -Last 14 -ExpandProperty Line
