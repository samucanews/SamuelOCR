"""Monta pacotes apenas a partir dos arquivos do aplicativo."""
import sys, shutil, zipfile
from core.versao import VERSION
from pathlib import Path
BASE=Path(__file__).resolve().parent
def build(platform):
    assert platform in ('macos','windows')
    name=f'SamuelOCR-{VERSION}-'+platform
    dst=BASE/'dist'/name
    if dst.exists():shutil.rmtree(dst)
    shutil.copytree(BASE/platform,dst,ignore=shutil.ignore_patterns('*.pyc','__pycache__','.DS_Store'))
    if platform=='windows' and not (dst/'SamuelMenu.msix').exists():
        if sys.platform=='win32':raise RuntimeError('Execute explorer/build.cmd antes de montar o ZIP.')
        print('Teste sem MSIX. O menu moderno exige a compilação do Windows.')
        (dst/'AtivarMenu11.cmd').unlink()
    for doc in ('LICENSE','THIRD_PARTY_NOTICES.txt'):
        shutil.copy2(BASE/doc,dst/doc)
    for cmd in dst.glob('*.cmd'):
        cmd.write_bytes(cmd.read_text().replace('\n','\r\n').encode('ascii'))
    modules=dst/'Recursos'
    modules.mkdir(exist_ok=True)
    for f in (BASE/'core').glob('*.py'):shutil.copy2(f,modules)
    with zipfile.ZipFile(dst.parent/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(dst.rglob('*')):
            if f.is_file():z.write(f,f.relative_to(dst.parent))
        print(z.filename)
if __name__=='__main__':
    for platform in sys.argv[1:] or ['macos','windows']:build(platform)
