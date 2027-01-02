from pathlib import Path
import os,sys,subprocess,shutil,urllib.request,tempfile
import winreg as reg
if sys.version_info[:2]!=(3,12) or sys.maxsize<=2**32:
    raise RuntimeError('Use Python 3.12 x64')
SRC=Path(__file__).resolve().parent
ROOT=Path(os.environ['LOCALAPPDATA'])/'SamuelOCR'/'alpha1'
PY=ROOT/'env'/'Scripts'/'python.exe'
MENU={'save':'Converter para Markdown','copy':'Copiar como Markdown','smart':'Criar Markdown Inteligente','organize':'Organizar arquivos com SamuelOCR'}
KEY=r'Software\Classes\*\shell\SamuelOCR4_'
def run(*args):
    subprocess.run(args,check=True)
def menus(remove=False):
    # Enviar para recebe a seleção completa em um único processo, inclusive no Windows 10.
    for action in ('smart','organize'):
        send_to=Path(os.environ['APPDATA'])/'Microsoft/Windows/SendTo'
        link=send_to/(MENU[action]+'.lnk')
        if remove:
            link.unlink(missing_ok=True)
            continue
        link.parent.mkdir(parents=True,exist_ok=True)
        script = """import sys,win32com.client
shortcut=win32com.client.Dispatch('WScript.Shell').CreateShortcut(sys.argv[1])
shortcut.TargetPath=sys.argv[2]
shortcut.Arguments='"'+sys.argv[3]+'" '+sys.argv[4]
shortcut.Save()
"""
        run(PY,'-c',script,link,PY.with_name('pythonw.exe'),ROOT/'launch.py',action)
    for mode,label in MENU.items():
        key=KEY+mode
        if remove:
            for k in [key+r'\command',key]:
                try:reg.DeleteKey(reg.HKEY_CURRENT_USER,k)
                except FileNotFoundError:pass
            continue
        with reg.CreateKey(reg.HKEY_CURRENT_USER,key) as h:
            reg.SetValueEx(h,None,0,reg.REG_SZ,label)
            reg.SetValueEx(h,'MultiSelectModel',0,reg.REG_SZ,'Single')
            with reg.CreateKey(h,'command') as cmd:
                reg.SetValueEx(cmd,None,0,reg.REG_SZ,f'"{PY.with_name("pythonw.exe")}" "{ROOT/"launch.py"}" {mode} "%1"')
def locate():
    for folder in [Path(os.environ['ProgramFiles'])/'Tesseract-OCR',Path(os.environ['LOCALAPPDATA'])/'Programs'/'Tesseract-OCR']:
        if (folder/'tesseract.exe').is_file():return folder
    exe=shutil.which('tesseract.exe')
    if exe:return Path(exe).parent
def install():
    ROOT.mkdir(parents=True,exist_ok=True)
    if not locate():
        run('winget','install','--id','tesseract-ocr.tesseract','--exact','--source','winget')
    path=locate()
    if not path:raise RuntimeError('Tesseract não localizado. Reabra o instalador.')
    (ROOT/'ocr-path.txt').write_text(str(path),encoding='utf8')
    data=ROOT/'tessdata'
    data.mkdir(exist_ok=True)
    for lang in ('eng','por'):
        name=lang+'.traineddata'
        local=path/'tessdata'/name
        out=data/name
        if local.exists():shutil.copy2(local,out)
        elif not out.exists():
            tmp=out.with_suffix('.tmp')
            urllib.request.urlretrieve('https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/master/'+name,tmp)
            if tmp.stat().st_size<100000:raise RuntimeError('Modelo de idioma incompleto.')
            tmp.replace(out)
    if not PY.exists():run(sys.executable,'-m','venv',ROOT/'env')
    run(PY,'-m','pip','install','markitdown[pdf,docx,pptx,xls,xlsx,outlook]==0.1.10','pypdfium2','pillow','numpy','pillow-heif','pywin32')
    try:run(PY,'-m','pip','install','rapidocr-onnxruntime==1.4.4')
    except subprocess.CalledProcessError:print('RapidOCR indisponível. Prosseguindo com Tesseract.')
    core=ROOT/'Recursos'
    core.mkdir(exist_ok=True)
    for p in (SRC/'Recursos').glob('*.py'):shutil.copy2(p,core)
    shutil.copy2(SRC/'second.py',core)
    shutil.copy2(SRC/'launch.py',ROOT)
    run(PY,core/'testes.py')
    run(PY,SRC/'smoke.py',ROOT)
    menus()
    from Recursos.versao import APP_TITLE
    print(f'{APP_TITLE} instalado. Menu clássico em Mostrar mais opções.')
    if sys.getwindowsversion().build>=22000 and (SRC/'SamuelMenu.msix').exists():
        print('Opcional: menu moderno em fase alfa, sem assinatura digital. Para testar, execute AtivarMenu11.cmd como administrador.')
if __name__=='__main__':
    if '--remove' in sys.argv:
        if sys.getwindowsversion().build>=22000:
            run('powershell.exe','-NoProfile','-Command',
                "$ErrorActionPreference='Stop'; Get-AppxPackage -Name SamuelOCR.Menu.Test | Remove-AppxPackage")
        menus(True)
        for name in ('Recursos','tessdata'):
            if (ROOT/name).is_dir():shutil.rmtree(ROOT/name)
        for name in ('ocr-path.txt','launch.py'):(ROOT/name).unlink(missing_ok=True)
    else:install()
