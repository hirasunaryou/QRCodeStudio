@echo off
setlocal
pushd "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" goto checkenv
py -3 -c "import sys;sys.exit(sys.version_info < (3,12))" >nul 2>&1
if not errorlevel 1 (
    py -3 -m venv .venv
) else (
    python -c "import sys;sys.exit(sys.version_info < (3,12))" >nul 2>&1
    if errorlevel 1 goto missing
    python -m venv .venv
)
if errorlevel 1 goto fail
:checkenv
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import tkinter, PIL.ImageTk, reportlab.graphics.barcode.qrencoder; import sys;sys.exit(sys.version_info < (3,12))" >nul 2>&1
if not errorlevel 1 goto run
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
:run
"%PY%" app.py
if errorlevel 1 goto fail
popd
exit /b 0
:missing
echo Install Python 3.12 or later for Windows, including Tcl/Tk and pip.
:fail
echo Setup or launch failed. See the message above and README.md.
pause
popd
exit /b 1
