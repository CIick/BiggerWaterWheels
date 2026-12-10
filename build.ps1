# Builds Bigger Water Wheels: runs the shape scaler tests, scales the game's 3 m water wheel shape to
# 5 m and 7 m, and packs artifacts\biggerwaterwheels_<version>.zip.
#   .\build.ps1                 test, scale, zip
#   .\build.ps1 -InstallClient  ... then copy the zip into this PC's client Mods folder
# Universal mod: the server and every player need it. The shapes come from the local game install
# (-GameDir, default %APPDATA%\Vintagestory) and are not kept in the repository.
param(
    [switch]$InstallClient,
    [string]$GameDir = "$env:APPDATA\Vintagestory"
)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$modid = "biggerwaterwheels"
$sizes = 5, 7
# Windows has "python"; Linux runners often only "python3".
$python = if (Get-Command python3 -ErrorAction SilentlyContinue -CommandType Application |
        Where-Object Source -notlike "*WindowsApps*") { "python3" } else { "python" }

& $python -I -m unittest discover -s "$root/tools"
if ($LASTEXITCODE) { throw "Shape scaler tests failed" }

$stage = "$root/artifacts/stage"
Remove-Item $stage -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory $stage | Out-Null
Copy-Item "$root/modinfo.json" $stage
Copy-Item "$root/assets" $stage -Recurse

$source = "$GameDir/assets/survival/shapes/block/wood/mechanics/waterwheel3m.json"
if (-not (Test-Path $source)) { throw "Game shape not found: $source (pass -GameDir)" }
$shapes = "$stage/assets/$modid/shapes/block"
New-Item -ItemType Directory $shapes -Force | Out-Null
foreach ($size in $sizes) {
    & $python -I "$root/tools/scale_shape.py" $source "$shapes/waterwheel${size}m.json" $size
    if ($LASTEXITCODE) { throw "Scaling the shape to $size m failed" }
}

$version = (Get-Content "$root/modinfo.json" -Raw | ConvertFrom-Json).version
$zipName = "${modid}_$version.zip"
$zip = "$root/artifacts/$zipName"
Remove-Item $zip -ErrorAction SilentlyContinue
# Entry names must use forward slashes: a Linux server does not find assets\x\... entries.
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$archive = [System.IO.Compression.ZipFile]::Open($zip, "Create")
try {
    Get-ChildItem $stage -Recurse -File | ForEach-Object {
        $entry = $_.FullName.Substring((Resolve-Path $stage).Path.Length + 1).Replace("\", "/")
        [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive, $_.FullName, $entry, "Optimal")
    }
} finally { $archive.Dispose() }
Write-Host "Packed $zip"

if ($InstallClient) {
    $clientMods = "$env:APPDATA\VintagestoryData\Mods"
    Get-ChildItem $clientMods -Filter "${modid}_*.zip" | Where-Object Name -ne $zipName | Remove-Item
    Copy-Item $zip $clientMods -Force
    Write-Host "Installed $zipName into $clientMods"
}
