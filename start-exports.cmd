@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo Chay install.cmd de cai dat, sau do mo lai start-exports.cmd.
    pause
    exit /b 1
)
set "PYTHONUTF8=1"
if /i "%~1"=="--console" goto console
".venv\Scripts\python.exe" launch_exports.py
if errorlevel 1 (
    pause
    exit /b 1
)
exit /b 0
:console
".venv\Scripts\python.exe" launch_exports.py --console
exit /b %errorlevel%
