@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONPATH="
if not defined DAW_OPEN_BROWSER set "DAW_OPEN_BROWSER=1"
if not exist ".venv\Scripts\python.exe" (
    echo Chay install.cmd va cai thu vien V2 theo README.md.
    pause
    exit /b 1
)
echo DAW Learning 3.0 - http://127.0.0.1:8765
".venv\Scripts\python.exe" -m api.preview %*
if errorlevel 1 (
    if not "%DAW_OPEN_BROWSER%"=="0" pause
    exit /b 1
)
exit /b %errorlevel%
