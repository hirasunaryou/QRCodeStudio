@echo off
setlocal
chcp 65001 >nul
title QR Code Studio
pushd "%~dp0" || exit /b 1
if exist "App\app.py" cd /d "App"
if not exist "app.py" goto incomplete
echo QR Code Studio - 起動準備中 / Starting / Iniciando...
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
echo 初回セットアップ中です。 / Installing dependencies / Instalando dependencias...
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
:run
if "%~1"=="--smoke-test" goto smoke
"%PY%" app.py
if errorlevel 1 goto fail
popd
exit /b 0
:smoke
"%PY%" windows_app.py --smoke-test
if errorlevel 1 goto fail
popd
exit /b 0
:incomplete
echo ZIPをすべて展開し、Start.bat と App フォルダを同じ場所に置いてください。
echo Extract the entire ZIP. Keep Start.bat and App together.
echo Extraiga todo el ZIP. Mantenga Start.bat y App en la misma carpeta.
goto fail
:missing
echo Python 3.12以降が必要です。社内で利用できるPythonを準備して再実行してください。
echo Instale Python 3.12 o posterior con Tcl/Tk y pip.
echo Install Python 3.12 or later for Windows, including Tcl/Tk and pip.
:fail
echo 準備または起動に失敗しました。上のメッセージをご確認ください。
echo Setup or launch failed. See the message above.
echo No se pudo iniciar. Revise el mensaje anterior.
if not "%~1"=="--smoke-test" pause
popd
exit /b 1
