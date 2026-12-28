@echo off
setlocal
"%LocalAppData%\SamuelOCR\alpha1\env\Scripts\python.exe" "%~dp0setup_windows.py" --remove
if errorlevel 1 goto error
rmdir /s /q "%LocalAppData%\SamuelOCR\alpha1\env"
echo Dependencias compartilhadas do Windows foram mantidas.
goto end
:error
echo Verifique a instalacao antes de tentar novamente.
:end
pause
