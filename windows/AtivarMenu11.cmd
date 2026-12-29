@echo off
setlocal
cd /d "%~dp0"
if not exist "%LocalAppData%\SamuelOCR\alpha1\launch.py" (
 echo Instale primeiro o Samuel OCR com Instalar.cmd.
 pause
 exit /b 1
)
echo OPCIONAL - Menu do Windows 11 x64 em fase alfa, ainda sem assinatura digital.
echo Use apenas em ambiente de teste. O menu classico funciona sem esta extensao.
echo A instalacao do pacote pode afetar outros usuarios deste computador.
choice /M "Ativar o menu moderno"
if errorlevel 2 exit /b 0
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; Add-AppxPackage -Path (Resolve-Path -LiteralPath '.\SamuelMenu.msix').Path -AllowUnsigned; if (!(Get-AppxPackage -Name SamuelOCR.Menu.Test)) {throw 'Registro ausente'}"
if errorlevel 1 (
 echo Falha. Confira a mensagem acima. O menu classico continua disponivel.
 pause
 exit /b 1
)
echo Menu registrado. Se necessario, saia e entre novamente no Windows.
pause
