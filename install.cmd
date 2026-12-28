@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONUTF8=1"
set "PIP_DISABLE_PIP_VERSION_CHECK=1"
set "PY=.venv\Scripts\python.exe"
if exist "wheels" if not exist "offline.lock" (
    echo Thieu offline.lock. Hay giai nen lai goi ZIP day du.
    goto failed
)
if exist "%PY%" goto verify
if exist ".venv" (
    echo Thu muc .venv chua hoan chinh. Xem muc sua loi trong README.md.
    goto failed
)
echo [1/3] Tao moi truong Python 3.11 64-bit...
py -3.11 -c "import sys; sys.exit(sys.version_info[:2] != (3,11) or sys.maxsize <= 2**32)" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -m venv .venv
    if errorlevel 1 goto failed
    goto verify
)
python -c "import sys; sys.exit(sys.version_info[:2] != (3,11) or sys.maxsize <= 2**32)" >nul 2>&1
if errorlevel 1 (
    echo Can Python 3.11 64-bit. Cai Python kem pip va Tcl/Tk, roi chay lai install.cmd.
    goto failed
)
python -m venv .venv
if errorlevel 1 goto failed
:verify
"%PY%" -c "import sys; sys.exit(sys.version_info[:2] != (3,11) or sys.maxsize <= 2**32 or sys.prefix == sys.base_prefix)"
if errorlevel 1 (
    echo Moi truong .venv khong dung Python 3.11 64-bit. Xem README.md.
    goto failed
)
echo [2/3] Cai dat thu vien DAW Learning...
if exist "offline.lock" (
    echo Dung goi ngoai tuyen da khoa SHA-256...
    "%PY%" -m pip --isolated install --disable-pip-version-check --no-input --no-index --find-links wheels --only-binary=:all: --require-hashes -r offline.lock
) else (
    "%PY%" -m pip install --no-input -c requirements-win311.lock -e ".[test]"
)
if errorlevel 1 goto failed
echo [3/3] Kiem tra thu vien, audio va tai lieu...
"%PY%" -m pip check
if errorlevel 1 goto failed
"%PY%" -m coach.check_install
if errorlevel 1 goto failed
if exist pc15.json (
    echo Cai dat thanh cong. Mo start-v2.cmd de bat dau.
) else if exist pc14.json (
    echo Cai dat thanh cong. Mo start-v2.cmd de bat dau.
) else (
    echo Cai dat thanh cong. Mo start.cmd de bat dau.
)
if /i not "%~1"=="--no-pause" pause
exit /b 0
:failed
echo Cai dat chua hoan tat. Xem thong bao phia tren va README.md.
if /i not "%~1"=="--no-pause" pause
exit /b 1
