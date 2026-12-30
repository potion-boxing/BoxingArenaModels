# PowerShell 7. Use a local checkout of IllusionMods/KoikatsuModdingTools.
param(
    [Parameter(Mandatory)][string]$UnityExe,
    [Parameter(Mandatory)][string]$ModdingTools,
    [string]$Python = 'python',
    [string]$BepInEx,
    [switch]$Verify
)
$ErrorActionPreference='Stop'
$game = (Resolve-Path "$PSScriptRoot/../..").Path
$root = (Resolve-Path "$game/../..").Path
$kk = Join-Path $root '.work/kk'
$project = Join-Path $kk 'Native562'
$exe = (Resolve-Path -LiteralPath $UnityExe).Path
if ((Get-Item -LiteralPath $exe).VersionInfo.ProductVersion -notlike '5.6.2.*') {throw 'Use Unity 5.6.2f1'}
New-Item -ItemType Directory -Force -Path $kk | Out-Null

function Invoke-SkylineEditor([string]$Name, [string]$Method) {
    $log = Join-Path $kk "$Name.log"
    $arguments = @('-batchmode','-quit','-logFile',('"' + $log + '"'))
    if ($Method) {
        $arguments += @('-projectPath',('"' + $project + '"'),'-executeMethod',$Method)
    } else {
        $arguments += @('-createProject',('"' + $project + '"'))
    }
    $p = Start-Process -FilePath $exe -WindowStyle Hidden -Wait -PassThru -ArgumentList $arguments
    Select-String -Path $log -Pattern 'SKYLINE |error CS|Exception:|Aborting' | Select-Object -ExpandProperty Line
    if ($p.ExitCode -ne 0) {throw "Unity failed. See $log"}
}

if (!(Test-Path -LiteralPath $project)) {Invoke-SkylineEditor 'create562' ''}
if (!(Select-String -Path "$project/ProjectSettings/ProjectVersion.txt" -Pattern '5\.6\.2f1')) {
    throw 'Only use a dedicated Unity 5.6.2f1 project'
}
New-Item -ItemType Directory -Force -Path "$project/Assets/Editor","$project/Assets/KK" | Out-Null
Copy-Item -LiteralPath "$ModdingTools/ProjectSettings/TagManager.asset" -Destination "$project/ProjectSettings" -Force
Copy-Item -LiteralPath "$ModdingTools/Assets/Scripts/Map/BackGroundParam.cs","$ModdingTools/Assets/Scripts/Map/SunLightInfo.cs" -Destination "$project/Assets/KK" -Force
Copy-Item -LiteralPath "$game/Plugins/SkylineSet.cs","$PSScriptRoot/StudioBundleBuilder.cs","$PSScriptRoot/StudioRopes.cs" -Destination "$project/Assets/Editor" -Force
Copy-Item -LiteralPath "$game/Plugins/RopeRig.cs","$game/Plugins/RopePanel.cs","$game/Plugins/RopeDrag.cs","$game/Plugins/RopePhysics/RopeContact.cs","$game/Plugins/RopePhysics/StudioBodies.cs" -Destination "$project/Assets" -Force
& $Python "$game/Tools/convert.py" --rigged
if ($LASTEXITCODE) {throw 'Map conversion failed'}
$env:SKYLINE_STAGE = Join-Path $kk 'RigStage'
$env:SKYLINE_BUNDLES = Join-Path $kk 'Bundles562'
Invoke-SkylineEditor 'build562' 'StudioBundleBuilder.Build'
if (!(Select-String -Path "$kk/build562.log" -Pattern 'SKYLINE BUNDLES PASS')) {throw 'Bundle validation failed'}
if ($BepInEx) {
    $editor = Split-Path -Parent $exe
    $net = "$editor\Data\Mono\lib\mono\2.0"
    $bep = (Resolve-Path -LiteralPath $BepInEx).Path
    $compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    $references = @("-r:$net\mscorlib.dll","-r:$net\System.dll","-r:$net\System.Core.dll","-r:$editor\Data\Managed\UnityEngine.dll","-r:$bep")
    $sources = @("$game\Plugins\RopeRig.cs","$game\Plugins\RopePanel.cs","$game\Plugins\RopePlugin.cs","$game\Plugins\RopeDrag.cs","$game\Plugins\RopePhysics\RopeContact.cs","$game\Plugins\RopePhysics\StudioBodies.cs")
    function Build-SkylineModule([string]$Name, [string[]]$Files) {
        $refs = $references
        if ($Name -ne 'Core') { $refs += "-r:$kk\SkylineCore.dll" }
        & $compiler -nologo -noconfig -nostdlib -langversion:3 -define:SKYLINE_KK -target:library -optimize+ @refs "-out:$kk\Skyline$Name.dll" @Files
        if ($LASTEXITCODE) {throw "Skyline$Name compilation failed"}
    }
    Build-SkylineModule Core (Get-ChildItem "$game/Plugins/Core/*.cs").FullName
    Build-SkylineModule Ropes $sources
    Build-SkylineModule Lighting (Get-ChildItem "$game/Plugins/Lighting/*.cs").FullName
    Build-SkylineModule Broadcast (Get-ChildItem "$game/Plugins/Broadcast/*.cs").FullName
    & $Python "$PSScriptRoot/pack.py" --controls
} else {
    & $Python "$PSScriptRoot/pack.py"
}
if ($LASTEXITCODE) {throw 'Packing failed'}

if ($Verify) {
    $env:SKYLINE_PLAYER = Join-Path $kk 'Verify562'
    $env:SKYLINE_CAPTURES = Join-Path $kk 'Shots562'
    $test = Join-Path $kk ('QA-' + [guid]::NewGuid().ToString('N'))
    $env:SKYLINE_TEST_ROOT = Join-Path $test 'abdata'
    [IO.Compression.ZipFile]::ExtractToDirectory("$game/Builds/SkylineBoxing-KK-Studio-1.5.0.zipmod",$test)
    New-Item -ItemType Directory -Force -Path $env:SKYLINE_CAPTURES | Out-Null
    Copy-Item -LiteralPath "$PSScriptRoot/BuildStudioTest.cs" -Destination "$project/Assets/Editor" -Force
    Copy-Item -LiteralPath "$PSScriptRoot/VerifyStudioMaps.cs","$PSScriptRoot/VerifyContact.cs" -Destination "$project/Assets" -Force
    Copy-Item -LiteralPath "$game/Plugins/Core/StudioCore.cs","$game/Plugins/Core/WorldScale.cs","$game/Plugins/Core/StudioWindow.cs","$game/Plugins/Lighting/EntranceLights.cs","$game/Plugins/Broadcast/ArenaFeed.cs","$game/Plugins/Broadcast/ShotDirector.cs","$game/Plugins/Lighting/PhotoLights.cs","$PSScriptRoot/VerifyPhotoLights.cs","$PSScriptRoot/VerifyProduction.cs" -Destination "$project/Assets" -Force
    Invoke-SkylineEditor 'player562' 'BuildStudioTest.Run'
    if (!(Select-String -Path "$kk/player562.log" -Pattern 'SKYLINE PLAYER PASS')) {throw 'Player build failed'}
    $env:SKYLINE_EMPTY_CHECK = '0'
    $log = Join-Path $kk 'verify562.log'
    $p = Start-Process -FilePath "$env:SKYLINE_PLAYER/SkylineCheck.exe" -WindowStyle Hidden -PassThru -ArgumentList @('-screen-width','1280','-screen-height','720','-screen-fullscreen','0','-force-d3d11','-logFile',('"' + $log + '"'))
    if (!$p.WaitForExit(90000)) {throw 'Verification player timeout'}
    Select-String -Path $log -Pattern 'SKYLINE ' | Select-Object -ExpandProperty Line
    if ($p.ExitCode -ne 0 -or !(Select-String -Path $log -Pattern 'SKYLINE QA COMPLETE')) {
        throw "Verification player exited with $($p.ExitCode). See $log"
    }
}
