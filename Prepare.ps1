param(
    [Parameter(Mandatory)][string]$Iso,
    [Parameter(Mandatory)][string]$DataPath
)

$ErrorActionPreference = 'Stop'
try {
    if (!(Test-Path -LiteralPath $Iso -PathType Leaf) -or [IO.Path]::GetExtension($Iso) -ine '.iso') {
        Write-Output 'wrong-input game Select a European Jackass: The Game PS2 ISO (SLES-54663).'
        exit 2
    }
    $disc = (Get-Item -LiteralPath $Iso).FullName
    $data = [IO.Path]::GetFullPath($DataPath)
    $work = Join-Path $data 'work'
    $profile = Join-Path $data 'profile'
    $ready = Join-Path $data 'jackass-ready.txt'
    $game = Join-Path $work 'games/jackass-pc'
    $portable = Join-Path $work 'tools/portable'
    foreach ($folder in @($work, $profile)) { [IO.Directory]::CreateDirectory($folder) | Out-Null }

    Write-Output 'progress 0.08 Preparing the Windows build tools'
    foreach ($name in @('CMakeLists.txt', 'cmake', 'host', 'recomp', 'runtime', 'scripts', 'tests', 'web')) {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot $name) -Destination $work -Recurse -Force
    }
    $tools = @('env.ps1', 'python/python.exe', 'mingit/usr/bin/bash.exe',
        'llvm-mingw/bin/clang++.exe', 'cmake/bin/cmake.exe', 'ninja/ninja.exe', 'busybox/busybox.exe')
    if ($tools | Where-Object { !(Test-Path -LiteralPath (Join-Path $portable $_) -PathType Leaf) }) {
        & (Join-Path $work 'scripts/portable.ps1') -Dir $portable
    }
    . (Join-Path $portable 'env.ps1') -Quiet
    $python = Join-Path $portable 'python/python.exe'
    $bash = Join-Path $portable 'mingit/usr/bin/bash.exe'

    Write-Output 'progress 0.25 Validating the PS2 disc'
    $verify = Join-Path $data 'verify-disc'
    [IO.Directory]::CreateDirectory($verify) | Out-Null
    $cnf = Join-Path $verify 'SYSTEM.CNF'
    [IO.File]::Delete($cnf)
    & $python -I (Join-Path $work 'scripts/disc.py') extract $disc $verify 'SYSTEM.CNF'
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $cnf -PathType Leaf) -or
        (Get-Content -LiteralPath $cnf -Raw) -notmatch '(?im)^\s*BOOT2\s*=\s*cdrom0:[\\/]+SLES_546\.63(?:;\d+)?\s*$') {
        Write-Output 'wrong-input game This ISO must boot SLES_546.63 from the European PS2 edition.'
        exit 2
    }

    [IO.File]::Delete($ready)
    if (Test-Path -LiteralPath (Join-Path $game 'disc.iso') -PathType Leaf) {
        [IO.File]::Delete((Join-Path $game 'disc.iso'))
    }
    [IO.Directory]::CreateDirectory((Split-Path -Parent $game)) | Out-Null
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'games/jackass-pc') -Destination (Split-Path -Parent $game) -Recurse -Force
    $keys = Join-Path $profile 'keys.ini'
    if (!(Test-Path -LiteralPath $keys -PathType Leaf)) { Copy-Item -LiteralPath (Join-Path $game 'keys.ini') -Destination $keys }
    $patch = Join-Path $game 'patches/SLES-54663_CA3FFDCE.pnach'

    Write-Output 'progress 0.40 Building the game on this PC'
    & $bash ((Join-Path $work 'scripts/port.sh').Replace('\', '/')) 'jackass-pc' ($disc.Replace('\', '/')) --native-only --no-explore --widescreen --pnach ($patch.Replace('\', '/'))
    if ($LASTEXITCODE -ne 0) { throw "The build failed with exit code $LASTEXITCODE." }

    $runner = Join-Path $work 'build/native-jackass-pc/ps2run.exe'
    $elf = Join-Path $game 'patched/SLES_546.63'
    if (!(Test-Path -LiteralPath $elf -PathType Leaf)) { $elf = Join-Path $game 'disc/SLES_546.63' }
    if (!(Test-Path -LiteralPath $runner -PathType Leaf) -or !(Test-Path -LiteralPath $elf -PathType Leaf)) {
        throw 'Preparation did not produce the runner and boot files.'
    }

    [IO.File]::WriteAllText($ready, $disc)
    Write-Output 'progress 1 Ready to play'
} catch {
    Write-Output "Preparation failed. $($_.Exception.Message)"
    exit 1
}
