# Run from any folder in PowerShell 7 on Windows.
param(
    [Parameter(Mandatory)][string]$Editor,
    [Parameter(Mandatory)][string]$BepInEx,
    [string]$Python = 'python',
    [switch]$Audit
)
$ErrorActionPreference = 'Stop'
$game = Split-Path -Parent $PSScriptRoot
$root = (Resolve-Path "$game/../..").Path
$runtime = Join-Path $root 'Common/Runtime/Unity'
$qa = Join-Path $root 'Common/Tools/Unity'
$net = Join-Path $Editor 'Data\Mono\lib\mono\2.0'
$engine = Join-Path $Editor 'Data\Managed\UnityEngine.dll'
$stage = Join-Path $game 'Builds\stage\BepInEx\plugins\SkylineBoxing'
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$version = (Get-Item -LiteralPath "$Editor\Unity.exe").VersionInfo.ProductVersion
if ($version -notlike '5.6.2*') { throw "Expected Unity 5.6.2, got $version" }
$arguments = @("$PSScriptRoot\convert.py")
if ($Audit) { $arguments += '--audit' }
& $Python @arguments
if ($LASTEXITCODE) { throw 'Conversion failed' }
& $compiler -nologo -noconfig -nostdlib -langversion:3 -target:library -optimize+ `
    "-r:$net\mscorlib.dll" "-r:$net\System.dll" "-r:$net\System.Core.dll" "-r:$engine" "-r:$BepInEx" `
    "-out:$stage\SkylineBoxing.dll" "$runtime\SkylineSet.cs" "$game\Plugins\StudioPlugin.cs"
if ($LASTEXITCODE) { throw 'Plugin compilation failed' }
$destination = Join-Path $game 'Builds\SkylineBoxing-KK-Studio-0.1.0.zip'
$temp = "$destination.partial"
$files = [ordered]@{
    'SkylineBoxing-README.md' = "$game\README.md"
    'SkylineBoxing-LICENSE.txt' = "$root\LICENSE"
}
foreach ($file in @('SkylineBoxing.dll','Arena.skymap','Training.skymap','WeighIn.skymap')) {
    $files["BepInEx/plugins/SkylineBoxing/$file"] = Join-Path $stage $file
}
$stream = [IO.File]::Open($temp, 'Create', 'Write', 'None')
try {
    $zip = [IO.Compression.ZipArchive]::new($stream,'Create')
    try {
        foreach ($key in $files.Keys) {
            [void][IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,$files[$key],$key,'Optimal')
        }
    } finally { $zip.Dispose() }
} finally { $stream.Dispose() }
$check = [IO.Compression.ZipFile]::OpenRead($temp)
try {
    if ($check.Entries.Count -ne $files.Count) { throw 'Unexpected package size' }
    foreach ($key in $files.Keys) {
        $entry = $check.GetEntry($key).Open()
        try {
            if ((Get-FileHash -InputStream $entry).Hash -ne (Get-FileHash -LiteralPath $files[$key]).Hash) {
                throw "Package verification failed for $key"
            }
        } finally { $entry.Dispose() }
    }
} finally { $check.Dispose() }
[IO.File]::Move($temp,$destination,$true)
Get-FileHash $destination | Format-List Path,Hash
