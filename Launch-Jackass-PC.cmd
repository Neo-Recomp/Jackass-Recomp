@echo off
setlocal
cd /d "%~dp0"

echo 1. 1080p DX12 (default)
echo 2. 1080p DX12 fullscreen
echo 3. 1080p Vulkan
echo 4. 1440p / 4K
echo 5. 30 FPS cap
echo 6. 60 Hz test
echo 7. Widescreen
echo 8. PS2 controller prompts
echo Q. Quit
if /i "%~1"=="--help" exit /b 0
if not exist "build\native-jackass-pc\ps2run.exe" goto missing
if not exist "games\jackass-pc\disc.iso" goto missing
if not exist "games\jackass-pc\disc\SLES_546.63" goto missing
choice /c 12345678Q /n /m "Select a preset: "
set "selection=%errorlevel%"
if "%selection%"=="9" exit /b 0
if "%selection%"=="1" call "Play-Jackass-PC-1080p.cmd"
if "%selection%"=="2" call "Play-Jackass-PC-1080p-Fullscreen.cmd"
if "%selection%"=="3" call "Play-Jackass-PC-1080p-Vulkan.cmd"
if "%selection%"=="4" call "Play-Jackass-PC-1440p-4K.cmd"
if "%selection%"=="5" call "Play-Jackass-PC-30fps-Cap.cmd"
if "%selection%"=="6" call "Play-Jackass-PC-60Hz-Test.cmd"
if "%selection%"=="7" call "Play-Jackass-PC-Widescreen.cmd"
if "%selection%"=="8" call "Play-Jackass-PC-PS2-Controller.cmd"
exit /b %errorlevel%

:missing
echo ERROR: The runner, disc image, or extracted game executable is missing. See README.md.
pause
exit /b 1
