# Compare KKS scene scripts against public reference metadata, without loading the game.
param([Parameter(Mandatory)][string]$Reference,
      [Parameter(Mandatory)][string]$BepInEx,
      [string]$Project = '.work/kks/Native562')
$ErrorActionPreference = 'Stop'
Add-Type -Path (Join-Path (Split-Path (Resolve-Path $BepInEx)) 'Mono.Cecil.dll')
function Get-SceneFields($Module, $Name) {
    $type = $Module.GetType($Name)
    if (!$type) { throw "Missing $Name" }
    foreach ($field in $type.Fields) {
        # Reference packages can publicize private members. Compare names, types, attributes and enum values.
        if (!$field.IsStatic -or $field.IsLiteral) {
            $serialized = 'UnityEngine.SerializeField' -in $field.CustomAttributes.AttributeType.FullName
            "$serialized $($field.FieldType.FullName) $($field.Name) $($field.Constant)"
        }
    }
}
$game = [Mono.Cecil.AssemblyDefinition]::ReadAssembly((Resolve-Path $Reference).Path)
$local = [Mono.Cecil.AssemblyDefinition]::ReadAssembly((Resolve-Path "$Project/Library/ScriptAssemblies/Assembly-CSharp.dll").Path)
try {
    foreach ($name in 'ChaControl','Studio.CameraControl') {
        if (!$game.MainModule.GetType($name)) { throw "Missing $name" }
    }
    foreach ($name in 'SunLightInfo','SunLightInfo/Info','SunLightInfo/Info/Type','Illusion.Component.UI.BackGroundParam') {
        $expected = @(Get-SceneFields $game.MainModule $name)
        $actual = @(Get-SceneFields $local.MainModule $name)
        if (!$expected.Count -or ($expected -join '|') -cne ($actual -join '|')) { throw "Schema mismatch $name" }
        Write-Output "$name PASS $($actual.Count) fields"
    }
} finally {
    $game.Dispose()
    $local.Dispose()
}
