param([string]$Output = (Join-Path $PSScriptRoot 'dist/Jackass-Recomp-v0.1.0-windows-x64.zip'))

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
$rootFiles = @('CMakeLists.txt', 'README.md', 'recomplauncher.json', 'Prepare.cmd', 'Prepare.ps1', 'Play.cmd', 'Play.ps1')
$directories = @('cmake', 'host', 'recomp', 'runtime', 'scripts', 'tests', 'web', 'games/jackass-pc')
$relativeFiles = @(& git -C $PSScriptRoot -c core.quotepath=false ls-files -- $directories)
if ($LASTEXITCODE -ne 0 -or !$relativeFiles) { throw 'Git could not list the release source files.' }
$relativeFiles = $relativeFiles | Where-Object { $_ -notin @('scripts/port_win.py', 'scripts/apply_patches_win.py', 'scripts/check_crt.py') }
$entries = $rootFiles + $relativeFiles
$blocked = $entries | Where-Object { $_ -match '(?i)\.(iso|chd|elf|exe|dll|ps2|bin|zip|log)$|^games/[^/]+/(disc|patched|states|vu0|vu1)/' }
if ($blocked) { throw "Unexpected files: $($blocked -join ', ')" }

$path = [IO.Path]::GetFullPath($Output)
[IO.Directory]::CreateDirectory((Split-Path -Parent $path)) | Out-Null
$stream = [IO.File]::Open($path, [IO.FileMode]::CreateNew)
try {
    $archive = [IO.Compression.ZipArchive]::new($stream, [IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($entry in $entries) {
            [IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
                $archive, (Join-Path $PSScriptRoot $entry), $entry, [IO.Compression.CompressionLevel]::Optimal
            ) | Out-Null
        }
    } finally { $archive.Dispose() }
} finally { $stream.Dispose() }
Write-Output $path
