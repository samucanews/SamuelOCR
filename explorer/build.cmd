@echo off
setlocal
cd /d "%~dp0"
for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VS=%%i"
call "%VS%\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64 || exit /b 1
cd /d "%~dp0"
if not exist stage mkdir stage
set "FLAGS=/nologo /std:c++17 /EHsc /MT /O2 /utf-8"
cl %FLAGS% /LD menu.cpp /Fe:stage\Menu.dll /link /DEF:menu.def /IMPLIB:menu.lib ole32.lib shell32.lib shlwapi.lib uuid.lib runtimeobject.lib || exit /b 1
cl %FLAGS% test.cpp ole32.lib shell32.lib shlwapi.lib uuid.lib runtimeobject.lib || exit /b 1
test.exe || exit /b 1
cl %FLAGS% info.cpp user32.lib /Fe:stage\MenuInfo.exe /link /SUBSYSTEM:WINDOWS || exit /b 1
python ..\build.py --manifest || exit /b 1
powershell -NoProfile -Command "Add-Type -AssemblyName System.Drawing; foreach($n in 44,50,150){$b=New-Object System.Drawing.Bitmap($n,$n);$g=[Drawing.Graphics]::FromImage($b);$g.Clear([Drawing.Color]::MidnightBlue);$f=New-Object System.Drawing.Font('Arial',($n*0.46));$g.DrawString('M',$f,[Drawing.Brushes]::White,($n*0.13),($n*0.10));$b.Save((Join-Path $pwd ('stage/'+@{44='Small';50='Logo';150='Tile'}[$n]+'.png')),[Drawing.Imaging.ImageFormat]::Png);$g.Dispose();$b.Dispose()}" || exit /b 1
MakeAppx pack /d stage /p ..\windows\SamuelMenu.msix /o || exit /b 1
