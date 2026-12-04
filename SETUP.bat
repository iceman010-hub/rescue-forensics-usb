@echo off
rem Double-click to build the rescue + forensics USB. See setup.ps1 for what it does.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
echo.
pause
