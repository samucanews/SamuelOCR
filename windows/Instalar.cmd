@echo off
setlocal
pushd "%~dp0"
set "PY=%LocalAppData%\Programs\Python\Python312\python.exe"
if exist "%PY%" goto install
py -3.12 -V >nul 2>&1
if not errorlevel 1 goto launcher
echo Instalando Python 3.12 pelo WinGet...
winget install --exact --id Python.Python.3.12 --source winget --scope user
if not exist "%PY%" goto fail
:install
"%PY%" setup_windows.py
if errorlevel 1 goto fail
goto done
:launcher
py -3.12 setup_windows.py
if errorlevel 1 goto fail
goto done
:fail
echo Instalacao incompleta. Confira o erro acima e se o WinGet esta instalado.
popd
pause
exit /b 1
:done
popd
pause
