@echo off
setlocal
cd /d "%~dp0" || exit /b 1
echo DAW Learning 2.0 - http://127.0.0.1:8765
".venv\Scripts\python.exe" -m api.preview %*
exit /b %errorlevel%
