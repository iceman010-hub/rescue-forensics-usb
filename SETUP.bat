@echo off
rem Double-click to build the rescue + forensics USB. See setup.ps1 for what it does.

rem Opened from inside the zip? Windows copies only this one file to Temp, so setup.ps1 is missing.
if not exist "%~dp0setup.ps1" (
    echo.
    echo  STOPPED: unzip first. Nothing was changed.
    echo.
    echo    1. Right-click the zip, pick "Extract All"
    echo    2. Open the new folder
    echo    3. Double-click SETUP.bat there
    echo.
    pause
    exit /b 1
)

rem Smart App Control (Windows 11) blocks unsigned tools like Ventoy2Disk.exe.
rem State 1 = On (blocks). 0 = Off, 2 = Evaluation (does not block).
reg query "HKLM\SYSTEM\CurrentControlSet\Control\CI\Policy" /v VerifiedAndReputablePolicyState 2>nul | find "0x1" >nul
if not errorlevel 1 (
    echo.
    echo  STOPPED: Smart App Control is ON. It blocks Ventoy and the tools.
    echo  Nothing was changed.
    echo.
    echo  Turn it off:
    echo    1. Start, type "Smart App Control", open it
    echo    2. Pick "Off"
    echo    3. Run SETUP.bat again
    echo.
    echo  When the USB is done, turn it back on the same way.
    echo  ^(Older Windows 11 builds can't turn it back on without a reset.^)
    echo.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
echo.
pause
