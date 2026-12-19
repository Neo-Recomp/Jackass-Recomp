@echo off
setlocal
cd /d "%~dp0"
python -u "scripts\update_vu_win.py"
echo.
pause
