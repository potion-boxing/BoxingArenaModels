param([Parameter(Mandatory)][string]$SunshineEditor,
      [Parameter(Mandatory)][string]$BepInEx)
$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path (Split-Path (Resolve-Path $BepInEx)) 'Mono.Cecil.dll')
$editor = Split-Path (Resolve-Path $SunshineEditor)
$player = "$editor/Data/PlaybackEngines/windowsstandalonesupport/Variations/win64_nondevelopment_mono/Data/Managed"
$modules = Resolve-Path "$PSScriptRoot/../../../.work/kks"
$resolver = New-Object Mono.Cecil.DefaultAssemblyResolver
$player = (Resolve-Path $player).Path
$resolver.AddSearchDirectory($player)
$resolver.AddSearchDirectory("$editor/Data/MonoBleedingEdge/lib/mono/4.7.1-api")
$params = New-Object Mono.Cecil.ReaderParameters
$params.AssemblyResolver = $resolver
try {
    foreach ($name in 'Core','Lighting','Ropes','Broadcast') {
        $dll = [Mono.Cecil.AssemblyDefinition]::ReadAssembly("$modules/Skyline$name.dll", $params)
        try {
            $count = 0
            foreach ($member in $dll.MainModule.GetMemberReferences()) {
                if ($member.DeclaringType.Scope.Name -notlike 'UnityEngine.*Module') { continue }
                $definition = $member.Resolve()
                if (!$definition -or !$definition.Module.FileName.StartsWith($player, [StringComparison]::OrdinalIgnoreCase)) {
                    throw "Missing player member $member ($($definition.Module.FileName))"
                }
                ++$count
            }
            if (!$count) { throw "No modular Unity references on $name" }
            Write-Output "Skyline$name PASS $count player references"
        } finally { $dll.Dispose() }
    }
} finally { $resolver.Dispose() }
