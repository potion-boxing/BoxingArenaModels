param(
    [Parameter(Mandatory=$true)][string]$TDCGExplorer
)
$ErrorActionPreference = 'Stop'
$td = (Resolve-Path -LiteralPath $TDCGExplorer).Path
$output = Join-Path $PSScriptRoot 'arcs'
if (Test-Path -LiteralPath $output) { throw 'Output arcs already exists. Use a fresh work folder.' }
$stage = Join-Path $PSScriptRoot ([Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
$exe = Join-Path $stage 'PackBackground.exe'
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $compiler /nologo /platform:x64 /optimize+ "/out:$exe" "$PSScriptRoot\PackBackground.cs" "$td\tsoview\TDCG\TBNFile.cs" "$td\TAHCompact\TAHWriter.cs" "$td\TAHCompact\TAHFile.cs" "$td\TAHCompact\TAHUtil.cs" "$td\TAHCompact\TAHCryptStream.cs" "$td\TAHCompact\mt19937.cs" "$td\TAHCompact\LZSS.cs"
if ($LASTEXITCODE) { throw 'Failed to build packer' }
foreach ($name in 'Arena','Training','WeighIn') {
    $base = Join-Path $PSScriptRoot "Skyline_$name"
    $meta = Get-Content -LiteralPath "$base.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($meta.source -ne $name -or (Get-FileHash -LiteralPath "$base.tso").Hash -ne $meta.tsoSHA256) { throw "Invalid model $name" }
    & $exe "$base.tso" "$stage\SkylineBoxing_$name.tah" "$base.psd"
    if ($LASTEXITCODE) { throw "Failed to register $name" }
}
Remove-Item -LiteralPath $exe
Rename-Item -LiteralPath $stage -NewName 'arcs'
Write-Output $output
