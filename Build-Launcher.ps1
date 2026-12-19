$ErrorActionPreference = 'Stop'
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (!(Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
if (!(Test-Path -LiteralPath $compiler)) { throw 'The .NET Framework C# compiler was not found.' }

$source = Join-Path $PSScriptRoot 'launcher\Launcher.cs'
$output = Join-Path $PSScriptRoot 'Launcher Jackass The Game.exe'
$qr = Join-Path $PSScriptRoot 'launcher\discord-qr.png'
$artwork = Join-Path $PSScriptRoot 'launcher\skatepark.png'
& $compiler "/resource:$qr,discord-qr.png" "/resource:$artwork,skatepark.png" /nologo /target:winexe /optimize+ /codepage:65001 "/out:$output" /reference:System.Windows.Forms.dll /reference:System.Drawing.dll $source
if ($LASTEXITCODE -ne 0) { throw 'Launcher compilation failed.' }
