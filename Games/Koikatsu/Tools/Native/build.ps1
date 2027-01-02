# PowerShell 7. Use a local checkout of IllusionMods/KoikatsuModdingTools.
param(
    [Parameter(Mandatory)][string]$UnityExe,
    [Parameter(Mandatory)][string]$ModdingTools,
    [string]$Python = 'python',
    [string]$BepInEx,
    [string]$SunshineEditor,
    [switch]$Verify
)
$ErrorActionPreference='Stop'
$game = (Resolve-Path "$PSScriptRoot/../..").Path
$root = (Resolve-Path "$game/../..").Path
$runtime = Join-Path $root 'Common/Runtime/Unity'
$qa = Join-Path $root 'Common/Tools/Unity'
$target = if ($SunshineEditor) { 'kks' } else { 'kk' }
$kk = Join-Path $root ".work/$target"
$package = if ($SunshineEditor) { "$root/Games/KoikatsuSunshine" } else { $game }
$options = @()
if ($SunshineEditor) {
    $SunshineEditor = (Resolve-Path -LiteralPath $SunshineEditor).Path
    if ((Get-Item $SunshineEditor).VersionInfo.ProductVersion -notlike '2019.4.9f1*') {throw 'Use Unity 2019.4.9f1 for KKS'}
    $sunScript = Join-Path $ModdingTools 'Assets/Scripts/Map/SunLightInfo.cs'
    if (!(Select-String -Path $sunScript -SimpleMatch 'ambientSkyColor')) {throw 'KKS requires KoikatsuSunshineModdingTools'}
    $options += '--sunshine'
}
$modern = $SunshineEditor -and (Resolve-Path $UnityExe).Path -eq $SunshineEditor
$engine = if ($modern) { '2019' } else { '562' }
if ($modern) { $options += '--unity2019' }
$project = Join-Path $kk "Native$engine"
$exe = (Resolve-Path -LiteralPath $UnityExe).Path
if (!$modern -and (Get-Item -LiteralPath $exe).VersionInfo.ProductVersion -notlike '5.6.2.*') {throw 'Use Unity 5.6.2f1'}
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

if (!(Test-Path -LiteralPath $project)) {Invoke-SkylineEditor "create$engine" ''}
$expected = if ($modern) { '2019.4.9f1' } else { '5.6.2f1' }
if (!(Select-String -Path "$project/ProjectSettings/ProjectVersion.txt" -SimpleMatch $expected)) {
    throw "Need an isolated Unity $expected project"
}
New-Item -ItemType Directory -Force -Path "$project/Assets/Editor","$project/Assets/KK" | Out-Null
Copy-Item -LiteralPath "$ModdingTools/ProjectSettings/TagManager.asset" -Destination "$project/ProjectSettings" -Force
Copy-Item -LiteralPath "$ModdingTools/Assets/Scripts/Map/BackGroundParam.cs","$ModdingTools/Assets/Scripts/Map/SunLightInfo.cs" -Destination "$project/Assets/KK" -Force
if ($SunshineEditor -and !$modern) {
    # The two-argument HDR inspector attribute is newer than 5.6. Preserve every serialized field.
    $sun = "$project/Assets/KK/SunLightInfo.cs"
    [IO.File]::WriteAllText($sun, [IO.File]::ReadAllText($sun).Replace('[ColorUsage(false, true)]', ''))
}
Copy-Item -LiteralPath "$runtime/SkylineSet.cs","$PSScriptRoot/StudioBundleBuilder.cs","$runtime/StudioRopes.cs" -Destination "$project/Assets/Editor" -Force
Copy-Item -LiteralPath "$runtime/RopeRig.cs","$runtime/RopePanel.cs","$runtime/RopeDrag.cs","$runtime/RopePhysics/RopeContact.cs","$runtime/RopePhysics/StudioBodies.cs" -Destination "$project/Assets" -Force
& $Python "$game/Tools/convert.py" --rigged @options
if ($LASTEXITCODE) {throw 'Map conversion failed'}
$env:SKYLINE_STAGE = Join-Path $kk 'RigStage'
$env:SKYLINE_BUNDLES = Join-Path $kk "Bundles$engine"
Invoke-SkylineEditor "build$engine" 'StudioBundleBuilder.Build'
if (!(Select-String -Path "$kk/build$engine.log" -Pattern 'SKYLINE BUNDLES PASS')) {throw 'Bundle validation failed'}
if ($BepInEx) {
    $editor = Split-Path -Parent $exe
    $net = "$editor\Data\Mono\lib\mono\2.0"
    $bep = (Resolve-Path -LiteralPath $BepInEx).Path
    $compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
    $references = @("-r:$net\mscorlib.dll","-r:$net\System.dll","-r:$net\System.Core.dll","-r:$editor\Data\Managed\UnityEngine.dll","-r:$bep")
    if ($SunshineEditor) {
        $managed = Join-Path (Split-Path $SunshineEditor) 'Data'
        $net = "$managed/MonoBleedingEdge/lib/mono/4.7.1-api"
        $references = @("-r:$net/mscorlib.dll","-r:$net/System.dll","-r:$net/System.Core.dll","-r:$bep")
        $references += Get-ChildItem "$managed/Managed/UnityEngine/UnityEngine*.dll" | ForEach-Object { "-r:$($_.FullName)" }
    }
    $sources = @("$runtime\RopeRig.cs","$runtime\RopePanel.cs","$runtime\RopePlugin.cs","$runtime\RopeDrag.cs","$runtime\RopePhysics\RopeContact.cs","$runtime\RopePhysics\StudioBodies.cs")
    function Build-SkylineModule([string]$Name, [string[]]$Files) {
        $refs = $references
        if ($Name -ne 'Core') { $refs += "-r:$kk\SkylineCore.dll" }
        & $compiler -nologo -noconfig -nostdlib -langversion:3 -define:SKYLINE_KK -target:library -optimize+ @refs "-out:$kk\Skyline$Name.dll" @Files
        if ($LASTEXITCODE) {throw "Skyline$Name compilation failed"}
    }
    Build-SkylineModule Core (Get-ChildItem "$runtime/Core/*.cs","$game/Plugins/Core/*.cs").FullName
    Build-SkylineModule Ropes $sources
    Build-SkylineModule Lighting (Get-ChildItem "$runtime/Lighting/*.cs" -Exclude RingOnly.cs).FullName
    Build-SkylineModule Broadcast (Get-ChildItem "$runtime/Broadcast/*.cs").FullName
    & $Python "$PSScriptRoot/pack.py" @options --controls
} else {
    & $Python "$PSScriptRoot/pack.py" @options
}
if ($LASTEXITCODE) {throw 'Packing failed'}

if ($Verify) {
    if ($BepInEx) { & "$PSScriptRoot/verify_modules.ps1" -BepInEx $bep -Game $target }
    if ($BepInEx -and $SunshineEditor) {
        & "$package/Tools/verify_player.ps1" -SunshineEditor $SunshineEditor -BepInEx $bep
    }
    $env:SKYLINE_PLAYER = Join-Path $kk "Verify$engine"
    $env:SKYLINE_CAPTURES = Join-Path $kk "Shots$engine"
    $test = Join-Path $kk ('QA-' + [guid]::NewGuid().ToString('N'))
    $env:SKYLINE_TEST_ROOT = Join-Path $test 'abdata'
    [IO.Compression.ZipFile]::ExtractToDirectory("$package/Builds/SkylineBoxing-$($target.ToUpperInvariant())-Studio-1.6.3.zipmod",$test)
    New-Item -ItemType Directory -Force -Path $env:SKYLINE_CAPTURES | Out-Null
    Copy-Item -LiteralPath "$qa/BuildStudioTest.cs" -Destination "$project/Assets/Editor" -Force
    Copy-Item -LiteralPath "$qa/VerifyStudioMaps.cs","$qa/VerifyContact.cs","$qa/VerifyBroadcastMotion.cs" -Destination "$project/Assets" -Force
    Copy-Item -LiteralPath "$runtime/Core/StudioCore.cs","$game/Plugins/Core/WorldScale.cs","$runtime/Core/StudioWindow.cs","$runtime/Lighting/EntranceLights.cs","$runtime/Broadcast/ArenaFeed.cs","$runtime/Broadcast/ShotDirector.cs","$runtime/Lighting/PhotoLights.cs","$PSScriptRoot/VerifyPhotoLights.cs","$qa/VerifyProduction.cs" -Destination "$project/Assets" -Force
    Invoke-SkylineEditor "player$engine" 'BuildStudioTest.Run'
    if (!(Select-String -Path "$kk/player$engine.log" -Pattern 'SKYLINE PLAYER PASS')) {throw 'Player build failed'}
    $env:SKYLINE_EMPTY_CHECK = '0'
    $log = Join-Path $kk "verify$engine.log"
    $p = Start-Process -FilePath "$env:SKYLINE_PLAYER/SkylineCheck.exe" -WindowStyle Hidden -PassThru -ArgumentList @('-screen-width','1280','-screen-height','720','-screen-fullscreen','0','-logFile',('"' + $log + '"'))
    if (!$p.WaitForExit(90000)) {throw 'Verification player timeout'}
    Select-String -Path $log -Pattern 'SKYLINE ' | Select-Object -ExpandProperty Line
    if ($p.ExitCode -ne 0 -or !(Select-String -Path $log -Pattern 'SKYLINE QA COMPLETE')) {
        throw "Verification player exited with $($p.ExitCode). See $log"
    }
}
