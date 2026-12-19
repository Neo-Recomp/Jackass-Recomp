param(
    [Parameter(Mandatory)][string]$Iso,
    [Parameter(Mandatory)][string]$DataPath,
    [ValidateSet('window', 'fullscreen')][string]$Display = 'window',
    [ValidateSet('dx12', 'vulkan')][string]$Renderer = 'dx12'
)

$ErrorActionPreference = 'Stop'
try {
    $data = [IO.Path]::GetFullPath($DataPath)
    $disc = Get-Item -LiteralPath $Iso
    $work = Join-Path $data 'work'
    $profile = Join-Path $data 'profile'
    $game = Join-Path $work 'games/jackass-pc'
    $runner = Join-Path $work 'build/native-jackass-pc/ps2run.exe'
    $ready = Join-Path $data 'jackass-ready.txt'
    if (!(Test-Path -LiteralPath $ready -PathType Leaf) -or
        [IO.File]::ReadAllText($ready) -ine $disc.FullName -or
        !(Test-Path -LiteralPath $runner -PathType Leaf)) {
        throw 'Run Easy Setup with the selected ISO before playing.'
    }

    $elf = Join-Path $game 'patched/SLES_546.63'
    if (!(Test-Path -LiteralPath $elf -PathType Leaf)) { $elf = Join-Path $game 'disc/SLES_546.63' }
    if (!(Test-Path -LiteralPath $elf -PathType Leaf)) { throw 'The extracted PS2 boot file is missing. Run Easy Setup again.' }

    $env:PS2APP_NO_UPDATE_CHECK = '1'
    $env:PS2_GPU_BACKEND = $Renderer
    $env:PS2_SCALE = '3'
    $env:PS2_SHARP_2D = '2'
    $env:PS2_KEYS = Join-Path $profile 'keys.ini'
    $env:PS2_VU_CXX = Join-Path $work 'tools/portable/llvm-mingw/bin/clang++.exe'
    $env:PS2_TEX_OVERRIDE_DIR = Join-Path $game 'textures'
    $env:PS2_TEX_OVERRIDE_ALL = '1'
    if ($env:RECOMPLAUNCHER_MODE -eq 'bigpicture') { $Display = 'fullscreen' }
    $runnerArgs = @($elf, '--disc', $disc.FullName, '--game-dir', $game, '--quick-dir', $profile,
        '--memcard', (Join-Path $profile 'jackass-pc.ps2'), '--pal', "--$Display", '--widescreen')
    $patches = Join-Path $game 'patches.txt'
    if (Test-Path -LiteralPath $patches -PathType Leaf) { $runnerArgs += @('--patches', $patches) }
    $quoted = ($runnerArgs | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $process = Start-Process -FilePath $runner -ArgumentList $quoted -WorkingDirectory $profile -PassThru -Wait
    exit $process.ExitCode
} catch {
    Write-Output "Could not start Jackass: The Game. $($_.Exception.Message)"
    exit 1
}
