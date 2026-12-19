@echo off
setlocal
cd /d "%~dp0"
set "PS2APP_NO_UPDATE_CHECK=1"
set "PS2_SCALE=3"
set "PS2_SHARP_2D=2"
set "PS2_GPU_BACKEND=dx12"
set "PS2_TEX_OVERRIDES=0"
"build\native-jackass-pc\ps2run.exe" "games\jackass-pc\patched\SLES_546.63" --disc "games\jackass-pc\disc.iso" --game-dir "games\jackass-pc" --memcard "games\jackass-pc\jackass-pc.ps2" --pal --window --widescreen
if errorlevel 1 pause
