@echo off
setlocal
chcp 65001 >nul
title QR Code Studio
pushd "%~dp0" || exit /b 1
if not exist "App\offline_setup.py" goto incomplete
cd /d "App"
echo QR Code Studio - 起動準備中 / Starting / Iniciando...
set "PY=.venv\Scripts\python.exe"
set "CHECK=import sys,sysconfig,tkinter,ensurepip; sys.exit(not (sys.implementation.name=='cpython' and sysconfig.get_platform()=='win-amd64' and not sysconfig.get_config_var('Py_GIL_DISABLED') and (3,12)<=sys.version_info[:2]<=(3,15)))"
if exist "%PY%" goto checkenv
python -c "%CHECK%" >nul 2>&1
if not errorlevel 1 goto pathpython
for %%V in (3.15 3.14 3.13 3.12) do (
    py -%%V -c "%CHECK%" >nul 2>&1
    if not errorlevel 1 (
        py -%%V -m venv .venv
        if errorlevel 1 goto fail
        goto checkenv
    )
)
goto missing
:pathpython
python -m venv .venv
if errorlevel 1 goto fail
:checkenv
"%PY%" -c "%CHECK%" >nul 2>&1
if errorlevel 1 goto missing
"%PY%" offline_setup.py
if errorlevel 1 goto fail
if "%~1"=="--smoke-test" goto smoke
"%PY%" app.py
goto done
:smoke
"%PY%" windows_app.py --smoke-test
:done
if errorlevel 1 goto fail
popd
exit /b 0
:incomplete
echo ZIPをすべて展開し、Start.bat と App フォルダを同じ場所に置いてください。
echo Extract the entire release ZIP. Keep Start.bat and App together.
echo Extraiga todo el ZIP de distribucion. Mantenga Start.bat y App juntos.
goto fail
:missing
echo 承認済みの標準版 CPython 3.12～3.15（Windows x64、Tcl/Tk・venv・pip付き）が必要です。
echo Use approved standard CPython 3.12-3.15 for Windows x64 with Tcl/Tk, venv and pip.
echo Use CPython estandar autorizado 3.12-3.15 para Windows x64 con Tcl/Tk, venv y pip.
:fail
echo 起動できません。上のエラー、展開先への書込権限、配布ZIPの完全性を確認してください。
echo Check the error above, folder write access and the integrity of the release ZIP.
echo Revise el error anterior, los permisos de escritura y la integridad del ZIP.
if not "%~1"=="--smoke-test" pause
popd
exit /b 1
