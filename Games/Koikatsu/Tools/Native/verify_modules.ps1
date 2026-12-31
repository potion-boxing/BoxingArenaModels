param([Parameter(Mandatory)][string]$BepInEx,
      [ValidateSet('kk','kks','hs2','com3d2')][string]$Game='kk')
$ErrorActionPreference='Stop'
$dir=(Resolve-Path "$PSScriptRoot/../../../../.work/$Game").Path
if ($Game -notin 'kk','kks') { $dir=Join-Path $dir 'stage' }
$processNames=@{kks='CharaStudio.exe';kk='CharaStudio.exe';hs2='StudioNEOV2.exe';com3d2='COM3D2OHx64.exe,COM3D2x64.exe'}
$coreId=if ($Game -in 'kk','kks') {'potion.boxing.skyline.core'} else {"potion.boxing.skyline.$Game"}
Add-Type -Path (Join-Path (Split-Path (Resolve-Path $BepInEx)) 'Mono.Cecil.dll')
$modules=@('SkylineCore','SkylineRopes','SkylineLighting','SkylineBroadcast')
$refs=@{}
$guids=@{}
foreach ($name in $modules) {
    $assembly=[Mono.Cecil.AssemblyDefinition]::ReadAssembly((Join-Path $dir "$name.dll"))
    try {
        $main=$assembly.MainModule
        $refs[$name]=@($main.AssemblyReferences.Name | Where-Object {$_ -like 'Skyline*'})
        $plugin=@($main.Types | Where-Object {$_.BaseType.FullName -eq 'BepInEx.BaseUnityPlugin'})
        if ($plugin.Count -ne 1) {throw "Expected one plugin in $name"}
        $attrs=$plugin[0].CustomAttributes
        $meta=$attrs | Where-Object {$_.AttributeType.Name -eq 'BepInPlugin'}
        $guid=$meta.ConstructorArguments[0].Value
        if (!$guid -or $guids.ContainsKey($guid)) {throw "Duplicate or missing plugin ID: $name"}
        $guids[$guid]=$true
        $process=$attrs | Where-Object {$_.AttributeType.Name -eq 'BepInProcess'} | ForEach-Object {$_.ConstructorArguments[0].Value} | Sort-Object
        if (($process -join ',') -ne $processNames[$Game]) {throw "Wrong process: $name"}
        $deps=@($attrs | Where-Object {$_.AttributeType.Name -eq 'BepInDependency'})
        if ($name -eq 'SkylineCore') {
            if ($guid -ne $coreId -or $deps.Count -or $refs[$name].Count) {throw 'Core must not require feature modules'}
        } elseif ($deps.Count -ne 1 -or $deps[0].ConstructorArguments[0].Value -ne $coreId -or
                  ($refs[$name] -join ',') -ne 'SkylineCore') {throw "Invalid dependencies: $name"}
    } finally { $assembly.Dispose() }
}
foreach ($mask in 0..7) {
    $set=@('SkylineCore')
    foreach ($i in 0..2) { if ($mask -band (1 -shl $i)) { $set+=$modules[$i+1] } }
    foreach ($module in $set) {
        foreach ($ref in $refs[$module]) { if ($ref -notin $set) {throw "Missing $ref for $module"} }
    }
}
Write-Output "SKYLINE $Game DEPENDENCIES PASS 8 installation combinations"
